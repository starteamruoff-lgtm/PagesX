"""Container-level Pages document loader/saver."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .iwa import IWAFile
from .metadata import (
    PACKAGE_LAST_OBJECT_IDENTIFIER,
    TYPE_PACKAGE_METADATA,
)
from .protobuf import Message
from .stylesheet import CharacterProperties, ParagraphProperties, Stylesheet
from .document import DocumentLayout, SectionRange, TYPE_SECTION
from .text import (
    CHAR_BOLD,
    CHAR_FONT_NAME,
    DEFAULT_BOLD_FONT_NAME,
    STYLE_CHAR_PROPERTIES,
    STYLE_SUPER,
    STORAGE_TABLE_CHAR_STYLE,
    STORAGE_TABLE_SECTION,
    STORAGE_TEXT,
    TYPE_CHARACTER_STYLE,
    TYPE_STORAGE,
    AttributeRun,
    LocatedObject,
    add_object_reference,
    codepoint_to_utf16,
    encode_attribute_table,
    parse_attribute_table,
    replace_style_range,
    style_at,
    utf16_length,
)


@dataclass
class StoredEntry:
    info: ZipInfo
    data: bytes | IWAFile


class ObjectIndex(dict[int, LocatedObject]):
    """Object-ID index retaining every payload in multi-message segments."""

    def __init__(self, objects: list[LocatedObject]):
        grouped: dict[int, list[LocatedObject]] = {}
        for obj in objects:
            grouped.setdefault(obj.segment.identifier, []).append(obj)
        super().__init__((identifier, messages[0]) for identifier, messages in grouped.items())
        self._grouped = grouped

    def all(self, identifier: int) -> tuple[LocatedObject, ...]:
        return tuple(self._grouped.get(identifier, ()))

    def messages(self) -> tuple[LocatedObject, ...]:
        return tuple(obj for messages in self._grouped.values() for obj in messages)


class PagesDocument:
    def __init__(self, entries: list[StoredEntry], source: Path):
        self.entries = entries
        self.source = source
        self._stylesheet: Stylesheet | None = None

    @classmethod
    def load(cls, path: str | Path) -> "PagesDocument":
        source = path if hasattr(path, "read") else Path(path)
        entries: list[StoredEntry] = []
        with ZipFile(source, "r", metadata_encoding="utf-8") as outer:
            bad = outer.testzip()
            if bad:
                raise ValueError(f"bad outer ZIP member: {bad}")
            for info in outer.infolist():
                blob = outer.read(info)
                if info.filename.lower().endswith("index.zip"):
                    nested = BytesIO(blob)
                    with ZipFile(nested, "r", metadata_encoding="utf-8") as index:
                        for nested_info in index.infolist():
                            nested_blob = index.read(nested_info)
                            item = IWAFile.parse(nested_blob) if nested_info.filename.endswith(".iwa") else nested_blob
                            synthetic = ZipInfo("@INDEXZIP@/" + nested_info.filename, nested_info.date_time)
                            synthetic.compress_type = nested_info.compress_type
                            entries.append(StoredEntry(synthetic, item))
                else:
                    item = IWAFile.parse(blob) if info.filename.endswith(".iwa") else blob
                    entries.append(StoredEntry(info, item))
        return cls(entries, source)

    @property
    def iwa_files(self) -> dict[str, IWAFile]:
        return {entry.info.filename: entry.data for entry in self.entries if isinstance(entry.data, IWAFile)}

    def save(self, path: str | Path) -> None:
        path = path if hasattr(path, "write") else Path(path)
        nested_entries = [e for e in self.entries if e.info.filename.startswith("@INDEXZIP@/")]
        direct_entries = [e for e in self.entries if not e.info.filename.startswith("@INDEXZIP@/")]
        if nested_entries:
            nested_buf = BytesIO()
            with ZipFile(nested_buf, "w", ZIP_DEFLATED) as nested:
                for entry in nested_entries:
                    name = entry.info.filename.removeprefix("@INDEXZIP@/")
                    blob = entry.data.encode() if isinstance(entry.data, IWAFile) else entry.data
                    nested.writestr(name, blob)
            direct_entries.append(StoredEntry(ZipInfo("Index.zip"), nested_buf.getvalue()))
        with ZipFile(path, "w", ZIP_DEFLATED) as outer:
            for entry in direct_entries:
                blob = entry.data.encode() if isinstance(entry.data, IWAFile) else entry.data
                info = ZipInfo(entry.info.filename, entry.info.date_time)
                info.external_attr = entry.info.external_attr
                info.comment = entry.info.comment
                info.extra = entry.info.extra
                info.flag_bits = entry.info.flag_bits
                info.compress_type = ZIP_DEFLATED
                outer.writestr(info, blob)

    def validate(self) -> dict[str, int]:
        reparsed = 0
        segments = 0
        for iwa in self.iwa_files.values():
            fresh = IWAFile.parse(iwa.encode())
            reparsed += 1
            segments += len(fresh.segments)
        return {"iwa_files": reparsed, "segments": segments}

    def package_data(self, name: str) -> bytes | None:
        """Return a non-IWA package member, or ``None`` when it is absent."""
        for entry in self.entries:
            if entry.info.filename == name:
                if isinstance(entry.data, IWAFile):
                    raise TypeError(f"{name} is an IWA member")
                return entry.data
        return None

    def set_package_data(self, name: str, data: bytes) -> None:
        """Add or replace a non-IWA member without disturbing package peers."""
        for entry in self.entries:
            if entry.info.filename != name:
                continue
            if isinstance(entry.data, IWAFile):
                raise TypeError(f"{name} is an IWA member")
            entry.data = data
            return
        self.entries.append(StoredEntry(ZipInfo(name), data))

    def object_messages(self) -> list[LocatedObject]:
        """Return every MessageInfo/payload, including multi-message segments."""
        result: list[LocatedObject] = []
        for filename, iwa in self.iwa_files.items():
            for segment in iwa.segments:
                for info, message in zip(segment.infos, segment.payloads):
                    result.append(LocatedObject(filename, segment, info, message))
        return result

    def objects(self) -> ObjectIndex:
        return ObjectIndex(self.object_messages())

    def body_storage(self, storage_id: int | None = None) -> LocatedObject:
        candidates: list[LocatedObject] = []
        for obj in self.objects().values():
            if obj.info.type_id != TYPE_STORAGE or not obj.message.get(STORAGE_TEXT):
                continue
            if storage_id is not None and obj.segment.identifier == storage_id:
                return obj
            kind = obj.message.one(1)
            if kind is not None and int(kind.value) == 0:
                candidates.append(obj)
        if storage_id is not None:
            raise KeyError(
                f"TSWP.StorageArchive {storage_id} was not found or has no text payload"
            )
        if not candidates:
            storage_count = sum(
                obj.info.type_id == TYPE_STORAGE for obj in self.object_messages()
            )
            raise ValueError(
                "no BODY TSWP.StorageArchive with text was found "
                f"({storage_count} storage object(s) parsed)"
            )
        return max(candidates, key=lambda obj: len(self.text(obj)))

    @staticmethod
    def text(storage: LocatedObject) -> str:
        return "".join(bytes(field.value).decode("utf-8") for field in storage.message.get(STORAGE_TEXT))

    def find_bold_character_style(self) -> LocatedObject:
        named: list[LocatedObject] = []
        anonymous: list[LocatedObject] = []
        for obj in self.objects().values():
            if obj.info.type_id != TYPE_CHARACTER_STYLE:
                continue
            props_field = obj.message.one(STYLE_CHAR_PROPERTIES)
            if props_field is None:
                continue
            props = Message.parse(bytes(props_field.value))
            bold = props.one(CHAR_BOLD)
            if bold is None or int(bold.value) != 1:
                continue
            # A bold-only style is safest: it leaves font, color and size inherited.
            if len(props.fields) != 1:
                continue
            super_field = obj.message.one(STYLE_SUPER)
            super_message = Message.parse(bytes(super_field.value)) if super_field else Message()
            name_field = super_message.one(1)
            if name_field and bytes(name_field.value).decode("utf-8", "replace") == "Emphasis":
                named.append(obj)
            else:
                anonymous.append(obj)
        choices = named or anonymous
        if not choices:
            raise ValueError("document has no reusable bold-only CharacterStyleArchive")
        return choices[0]

    def find_anonymous_character_style_template(self) -> LocatedObject:
        """Return an anonymous type-2021 style, preferring a bold-only one."""
        anonymous: list[tuple[bool, LocatedObject]] = []
        for obj in self.objects().values():
            if obj.info.type_id != TYPE_CHARACTER_STYLE:
                continue
            super_field = obj.message.one(STYLE_SUPER)
            props_field = obj.message.one(STYLE_CHAR_PROPERTIES)
            if super_field is None or props_field is None:
                continue
            super_message = Message.parse(bytes(super_field.value))
            anonymous_marker = super_message.one(4)
            if anonymous_marker is None or int(anonymous_marker.value) != 1:
                continue
            props = Message.parse(bytes(props_field.value))
            bold = props.one(CHAR_BOLD)
            bold_only = bold is not None and int(bold.value) == 1 and len(props.fields) == 1
            anonymous.append((bold_only, obj))
        if not anonymous:
            raise ValueError("document has no anonymous CharacterStyleArchive template")
        anonymous.sort(key=lambda item: (not item[0], item[1].segment.identifier))
        return anonymous[0][1]

    def package_metadata(self) -> LocatedObject:
        matches = [obj for obj in self.objects().values() if obj.info.type_id == TYPE_PACKAGE_METADATA]
        if len(matches) != 1:
            raise ValueError(f"expected one TSP.PackageMetadata, found {len(matches)}")
        return matches[0]

    def allocate_object_identifier(self) -> int:
        package = self.package_metadata()
        last_field = package.message.one(PACKAGE_LAST_OBJECT_IDENTIFIER)
        if last_field is None:
            raise ValueError("PackageMetadata lacks last_object_identifier")
        identifier = max(int(last_field.value), max(self.objects())) + 1
        last_field.set_varint(identifier)
        return identifier

    def stylesheet(self) -> Stylesheet:
        if self._stylesheet is None:
            self._stylesheet = Stylesheet(self)
        return self._stylesheet

    def section_ranges(self, storage_id: int | None = None) -> list[SectionRange]:
        """Return UTF-16 ranges and TP.SectionArchive objects for a body storage."""
        storage = self.body_storage(storage_id)
        field = storage.message.one(STORAGE_TABLE_SECTION)
        if field is None:
            raise ValueError("body storage has no section attribute table")
        runs = parse_attribute_table(bytes(field.value))
        total = utf16_length(self.text(storage))
        if not runs or runs[0].character_index != 0:
            raise ValueError("section attribute table must start at character 0")
        if len({run.character_index for run in runs}) != len(runs):
            raise ValueError("section attribute table has duplicate character boundaries")
        objects = self.objects()
        result: list[SectionRange] = []
        for position, run in enumerate(runs):
            if run.character_index < 0 or run.character_index > total:
                raise ValueError("section boundary is outside body text")
            if run.object_id is None:
                raise ValueError("section attribute entry has no TP.SectionArchive reference")
            section = objects.get(run.object_id)
            if section is None or section.info.type_id != TYPE_SECTION:
                raise ValueError(
                    f"section attribute entry references missing TP.SectionArchive {run.object_id}"
                )
            end = runs[position + 1].character_index if position + 1 < len(runs) else total
            if end < run.character_index:
                raise ValueError("section boundaries are not ordered")
            result.append(SectionRange(run.character_index, end, section))
        return result

    def _section_object(self, section: LocatedObject | int) -> LocatedObject:
        identifier = (
            section.segment.identifier if isinstance(section, LocatedObject) else section
        )
        if not isinstance(identifier, int) or isinstance(identifier, bool):
            raise TypeError("section must be a TP.SectionArchive or object ID")
        obj = self.objects().get(identifier)
        if obj is None or obj.info.type_id != TYPE_SECTION:
            raise KeyError(f"TP.SectionArchive {identifier} was not found")
        return obj

    def clone_section(self, section: LocatedObject | int) -> LocatedObject:
        """Clone one TP.SectionArchive, retaining its shared template references."""
        from .components import clone_object_graph

        source = self._section_object(section)
        return clone_object_graph(
            self,
            source.segment.identifier,
            include=lambda _obj: False,
        ).root

    @staticmethod
    def _paragraph_boundaries(text: str) -> set[int]:
        result = {0}
        units = 0
        for character in text:
            units += 2 if ord(character) > 0xFFFF else 1
            if character in ("\n", "\r"):
                result.add(units)
        result.add(units)
        return result

    def _section_runs(self, storage: LocatedObject) -> list[AttributeRun]:
        field = storage.message.one(STORAGE_TABLE_SECTION)
        if field is None:
            raise ValueError("body storage has no section attribute table")
        return parse_attribute_table(bytes(field.value))

    def _set_section_runs(
        self, storage: LocatedObject, runs: list[AttributeRun]
    ) -> None:
        compact: list[AttributeRun] = []
        for run in sorted(runs, key=lambda item: item.character_index):
            if compact and compact[-1].object_id == run.object_id:
                continue
            compact.append(run)
        storage.message.one(STORAGE_TABLE_SECTION).set_bytes(
            encode_attribute_table(compact)
        )

    def insert_section_break(
        self,
        position: int,
        *,
        storage_id: int | None = None,
        section: LocatedObject | int | None = None,
    ) -> SectionRange:
        """Insert a section boundary at a UTF-16 paragraph boundary."""
        storage = self.body_storage(storage_id)
        text = self.text(storage)
        total = utf16_length(text)
        if position not in self._paragraph_boundaries(text) or position in (0, total):
            raise ValueError(
                "section break position must be an internal paragraph boundary"
            )
        runs = self._section_runs(storage)
        if any(run.character_index == position for run in runs):
            raise ValueError("a section break already exists at this position")
        previous_id = style_at(runs, position - 1)
        if section is None:
            if previous_id is None:
                raise ValueError(
                    "section table has no section before the requested position"
                )
            target = self.clone_section(previous_id)
        else:
            target = self._section_object(section)
        if target.segment.identifier == previous_id:
            raise ValueError("section break must select a different section")
        runs.append(AttributeRun(position, target.segment.identifier))
        self._set_section_runs(storage, runs)
        add_object_reference(storage.info, target.segment.identifier)
        return next(
            item
            for item in self.section_ranges(storage.segment.identifier)
            if item.start_utf16 == position
        )

    def assign_section_range(
        self,
        start: int,
        end: int,
        *,
        storage_id: int | None = None,
        section: LocatedObject | int | None = None,
    ) -> SectionRange:
        """Assign a UTF-16 paragraph range to a new or existing section."""
        storage = self.body_storage(storage_id)
        text = self.text(storage)
        total = utf16_length(text)
        boundaries = self._paragraph_boundaries(text)
        if start not in boundaries or end not in boundaries or end < start:
            raise ValueError("section range must be ordered on paragraph boundaries")
        if start == end and start != total:
            raise ValueError("section range must contain at least one paragraph")
        runs = self._section_runs(storage)
        source_id = style_at(runs, start if not total else 0)
        if section is None:
            if source_id is None:
                raise ValueError("section table has no section at the requested range")
            target = self.clone_section(source_id)
        else:
            target = self._section_object(section)
        if start == end == 0:
            updated = [AttributeRun(0, target.segment.identifier)]
        elif start == end:
            updated = [run for run in runs if run.character_index != start]
            updated.append(AttributeRun(start, target.segment.identifier))
        else:
            restore_id = style_at(runs, end)
            has_end_boundary = any(run.character_index == end for run in runs)
            updated = [
                run for run in runs if not (start <= run.character_index < end)
            ]
            updated = [
                run for run in updated if run.character_index not in (start, end)
            ]
            updated.append(AttributeRun(start, target.segment.identifier))
            if end < total or has_end_boundary:
                updated.append(AttributeRun(end, restore_id))
        self._set_section_runs(storage, updated)
        add_object_reference(storage.info, target.segment.identifier)
        ranges = self.section_ranges(storage.segment.identifier)
        return next(
            item
            for item in reversed(ranges)
            if item.start_utf16 <= start
            and (start < item.end_utf16 or start == total)
        )

    def document_layout(
        self,
        body_storage: LocatedObject | None = None,
        section: LocatedObject | None = None,
    ) -> DocumentLayout:
        return DocumentLayout(
            self, body_storage or self.body_storage(), section=section
        )

    def synthesize_character_style(
        self,
        props: CharacterProperties,
        *,
        experimental_allow_paragraph_background: bool = False,
    ) -> tuple[LocatedObject, dict[str, int | str | bool]]:
        return self.stylesheet().synthesize_character_style(
            props,
            experimental_allow_paragraph_background=(
                experimental_allow_paragraph_background
            ),
        )

    def synthesize_paragraph_style(
        self,
        parent_identifier: int,
        props: ParagraphProperties,
        *,
        character_properties: bytes = b"",
    ) -> tuple[LocatedObject, dict[str, int | str | bool]]:
        return self.stylesheet().synthesize_paragraph_style(
            parent_identifier,
            props,
            character_properties=character_properties,
        )

    def synthesize_bold_character_style(
        self, font_name: str = DEFAULT_BOLD_FONT_NAME
    ) -> tuple[LocatedObject, dict[str, int | str]]:
        """Compatibility wrapper around generalized style synthesis."""
        style, result = self.synthesize_character_style(
            CharacterProperties(bold=True, font_name=font_name)
        )
        return style, result | {
            "bold_style_id": style.segment.identifier,
            "font_name": font_name,
            "referencing_component": "Document",
        }

    def make_bold(
        self,
        start: int,
        length: int,
        *,
        storage_id: int | None = None,
        coordinates: str = "codepoint",
        font_name: str | None = DEFAULT_BOLD_FONT_NAME,
    ) -> dict[str, int | str]:
        storage = self.body_storage(storage_id)
        text = self.text(storage)
        if start < 0 or length <= 0 or start + length > len(text):
            raise ValueError("requested range is outside body text")
        if coordinates == "codepoint":
            wire_start = codepoint_to_utf16(text, start)
            wire_end = codepoint_to_utf16(text, start + length)
        elif coordinates == "utf16":
            wire_start, wire_end = start, start + length
        else:
            raise ValueError("coordinates must be 'codepoint' or 'utf16'")
        table_field = storage.message.one(STORAGE_TABLE_CHAR_STYLE)
        if table_field is None:
            table_field = storage.message.add_bytes(STORAGE_TABLE_CHAR_STYLE, b"")
        runs = parse_attribute_table(bytes(table_field.value))
        props = CharacterProperties(bold=True, font_name=font_name)
        bold, creation = self.synthesize_character_style(props)
        creation = creation | {"font_name": font_name or "inherited"}
        updated = replace_style_range(runs, wire_start, wire_end, bold.segment.identifier)
        table_field.set_bytes(encode_attribute_table(updated))
        add_object_reference(storage.info, bold.segment.identifier)
        return creation | {
            "storage_id": storage.segment.identifier,
            "bold_style_id": bold.segment.identifier,
            "start_utf16": wire_start,
            "end_utf16": wire_end,
            "runs_before": len(runs),
            "runs_after": len(updated),
        }

    def make_substring_bold(
        self,
        substring: str,
        *,
        occurrence: int = 1,
        storage_id: int | None = None,
        font_name: str | None = DEFAULT_BOLD_FONT_NAME,
    ) -> dict[str, int | str]:
        storage = self.body_storage(storage_id)
        text = self.text(storage)
        if occurrence < 1:
            raise ValueError("occurrence is one-based")
        start = -1
        search_from = 0
        for _ in range(occurrence):
            start = text.find(substring, search_from)
            if start < 0:
                raise ValueError(f"substring occurrence {occurrence} not found")
            search_from = start + len(substring)
        return self.make_bold(
            start,
            len(substring),
            storage_id=storage.segment.identifier,
            font_name=font_name,
        )
