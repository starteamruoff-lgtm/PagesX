"""Middle-layer access to TP document geometry and header/footer storage."""

from __future__ import annotations

from dataclasses import dataclass
import struct
from typing import TYPE_CHECKING

from .protobuf import Message
from .text import LocatedObject, parse_attribute_table, parse_reference

if TYPE_CHECKING:
    from .pages import PagesDocument


TYPE_DOCUMENT = 10000
TYPE_SECTION = 10011
TYPE_SECTION_TEMPLATE = 10143

DOCUMENT_USES_SINGLE_HEADER_FOOTER = 21
DOCUMENT_PAGE_WIDTH = 30
DOCUMENT_PAGE_HEIGHT = 31
DOCUMENT_LEFT_MARGIN = 32
DOCUMENT_RIGHT_MARGIN = 33
DOCUMENT_TOP_MARGIN = 34
DOCUMENT_BOTTOM_MARGIN = 35
DOCUMENT_HEADER_MARGIN = 36
DOCUMENT_FOOTER_MARGIN = 37
DOCUMENT_PAGE_SCALE = 38
DOCUMENT_ORIENTATION = 42

SECTION_FIRST_PAGE_DIFFERENT = 18
SECTION_EVEN_ODD_DIFFERENT = 19
SECTION_FIRST_TEMPLATE = 23
SECTION_EVEN_TEMPLATE = 24
SECTION_ODD_TEMPLATE = 25

TEMPLATE_HEADERS = 1
TEMPLATE_FOOTERS = 2
STORAGE_TEXT = 3

# These fields have ObjectAttributeTable wire shape in the supplied header and
# footer storage objects. Nonzero boundaries require Stage-C offset rewriting.
HEADER_FOOTER_ATTRIBUTE_TABLES = (5, 6, 7, 8, 9, 11, 12, 14, 24)


def _float_bits(value: float) -> int:
    return int.from_bytes(struct.pack("<f", float(value)), "little")


def _bits_float(value: int) -> float:
    return struct.unpack("<f", int(value).to_bytes(4, "little"))[0]


@dataclass(frozen=True)
class PageGeometry:
    page_width: float | None
    page_height: float | None
    left_margin: float | None
    right_margin: float | None
    top_margin: float | None
    bottom_margin: float | None
    header_margin: float | None
    footer_margin: float | None
    orientation: int


@dataclass(frozen=True)
class SectionRange:
    """A UTF-16 character range backed by one TP.SectionArchive."""

    start_utf16: int
    end_utf16: int
    archive: LocatedObject

    @property
    def object_id(self) -> int:
        return self.archive.segment.identifier


class DocumentLayout:
    """Mutation facade for package-wide geometry and one Pages section."""

    def __init__(
        self,
        document: "PagesDocument",
        body_storage: LocatedObject,
        section: LocatedObject | None = None,
    ):
        self.document = document
        roots = [obj for obj in document.object_messages() if obj.info.type_id == TYPE_DOCUMENT]
        if len(roots) != 1:
            raise ValueError(f"expected one TP.DocumentArchive, found {len(roots)}")
        self.root = roots[0]
        ranges = document.section_ranges(body_storage.segment.identifier)
        if section is None:
            self.section = ranges[0].archive
        elif all(item.object_id != section.segment.identifier for item in ranges):
            raise ValueError(
                f"TP.SectionArchive {section.segment.identifier} is not assigned to body storage"
            )
        else:
            self.section = section

    def fixed32(self, number: int) -> float | None:
        field = self.root.message.one(number)
        return None if field is None else _bits_float(int(field.value))

    def set_fixed32(self, number: int, value: float | None) -> None:
        fields = self.root.message.get(number)
        if value is None:
            self.root.message.fields = [field for field in self.root.message.fields if field.number != number]
            return
        if fields:
            fields[0].set_fixed32(_float_bits(value))
            self.root.message.fields = [
                field for field in self.root.message.fields if field.number != number or field is fields[0]
            ]
        else:
            self.root.message.add_fixed32(number, _float_bits(value))

    def varint(self, number: int, default: int = 0) -> int:
        field = self.root.message.one(number)
        return default if field is None else int(field.value)

    def set_varint(self, number: int, value: int | None) -> None:
        fields = self.root.message.get(number)
        if value is None:
            self.root.message.fields = [field for field in self.root.message.fields if field.number != number]
            return
        if fields:
            fields[0].set_varint(value)
            self.root.message.fields = [
                field for field in self.root.message.fields if field.number != number or field is fields[0]
            ]
        else:
            self.root.message.add_varint(number, value)

    @property
    def geometry(self) -> PageGeometry:
        return PageGeometry(
            self.fixed32(DOCUMENT_PAGE_WIDTH),
            self.fixed32(DOCUMENT_PAGE_HEIGHT),
            self.fixed32(DOCUMENT_LEFT_MARGIN),
            self.fixed32(DOCUMENT_RIGHT_MARGIN),
            self.fixed32(DOCUMENT_TOP_MARGIN),
            self.fixed32(DOCUMENT_BOTTOM_MARGIN),
            self.fixed32(DOCUMENT_HEADER_MARGIN),
            self.fixed32(DOCUMENT_FOOTER_MARGIN),
            self.varint(DOCUMENT_ORIENTATION),
        )

    def section_flag(self, number: int, default: bool = False) -> bool:
        field = self.section.message.one(number)
        return default if field is None else bool(field.value)

    def set_section_flag(self, number: int, value: bool) -> None:
        field = self.section.message.one(number)
        if field is None:
            self.section.message.add_varint(number, int(value))
        else:
            field.set_varint(int(value))

    def template(self, kind: str) -> LocatedObject:
        number = {
            "first": SECTION_FIRST_TEMPLATE,
            "even": SECTION_EVEN_TEMPLATE,
            "primary": SECTION_ODD_TEMPLATE,
        }[kind]
        field = self.section.message.one(number)
        identifier = parse_reference(bytes(field.value)) if field is not None else None
        obj = self.document.objects().get(identifier) if identifier is not None else None
        if obj is None or obj.info.type_id != TYPE_SECTION_TEMPLATE:
            raise ValueError(f"section has no {kind} TP.SectionTemplateArchive")
        return obj

    def header_footer_storages(self, kind: str, *, footer: bool) -> list[LocatedObject]:
        template = self.template(kind)
        number = TEMPLATE_FOOTERS if footer else TEMPLATE_HEADERS
        result = []
        for field in template.message.get(number):
            identifier = parse_reference(bytes(field.value))
            obj = self.document.objects().get(identifier) if identifier is not None else None
            if obj is None or obj.info.type_id != 2001:
                raise ValueError(f"{kind} header/footer references a missing storage")
            result.append(obj)
        if not result:
            raise ValueError(f"{kind} header/footer has no storage fragments")
        return result

    @staticmethod
    def storage_text(storage: LocatedObject) -> str:
        return "".join(
            bytes(field.value).decode("utf-8") for field in storage.message.get(STORAGE_TEXT)
        )

    @staticmethod
    def set_storage_text(storage: LocatedObject, value: str) -> None:
        if not isinstance(value, str):
            raise TypeError("header/footer text must be a string")
        for number in HEADER_FOOTER_ATTRIBUTE_TABLES:
            field = storage.message.one(number)
            if field is None:
                continue
            try:
                runs = parse_attribute_table(bytes(field.value))
            except ValueError:
                continue
            if any(run.character_index != 0 for run in runs):
                raise NotImplementedError(
                    "header/footer text with nonzero attribute boundaries requires Stage C"
                )
        text_fields = storage.message.get(STORAGE_TEXT)
        encoded = value.encode("utf-8")
        if text_fields:
            text_fields[0].set_bytes(encoded)
            storage.message.fields = [
                field
                for field in storage.message.fields
                if field.number != STORAGE_TEXT or field is text_fields[0]
            ]
        elif value:
            storage.message.add_bytes(STORAGE_TEXT, encoded)
