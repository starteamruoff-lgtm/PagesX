# Python · engine.py · Python 3.11+ · Windows / Linux
from i18n import tr_text
from dataclasses import dataclass, field
from decimal import Decimal
from difflib import SequenceMatcher
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from datetime import datetime, timedelta
import struct, re, gzip, posixpath
from defusedxml import ElementTree as XML
from pages import Document
from pages.pages import PagesDocument
from pages.text import (
    parse_attribute_table,
    parse_reference,
    utf16_length,
)
from pages.protobuf import Message
from pages.stylesheet import (
    CharacterProperties,
    RGBColor,
    character_style_properties,
    paragraph_style_properties,
)

LIMIT = 192 * 1024**2
ANCHOR = "\ufffc"
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tif", ".tiff", ".heic"}


def plain(text):
    return (
        text.replace("\r", "\n")
        .replace("\u2028", "\n")
        .replace("\u2029", "\n")
        .replace("\xa0", " ")
    )


def read_source(path):
    if path.is_file() and path.stat().st_size <= LIMIT:
        return path.read_bytes()
    if not path.is_dir() or path.suffix.lower() != ".pages":
        raise ValueError(tr_text("Нужен файл или папка .pages размером до 192 МиБ."))
    buf = BytesIO()
    total = 0
    with ZipFile(buf, "w") as archive:
        for i, item in enumerate(path.rglob("*"), 1):
            if item.is_symlink() or item.is_junction():
                raise ValueError(tr_text("Ссылки внутри пакета не поддерживаются."))
            if item.is_dir():
                continue
            if not item.is_file():
                raise ValueError(tr_text("Недопустимый элемент пакета."))
            total += item.stat().st_size
            if total > LIMIT or i > 6000:
                raise ValueError(tr_text("Слишком большой пакет Pages."))
            archive.write(item, item.relative_to(path).as_posix())
    return buf.getvalue()


def checked(z, nested=False):
    items = z.infolist()
    if len(items) > 6000 or sum(i.file_size for i in items) > LIMIT:
        raise ValueError(tr_text("Пакет превышает лимит в 192 МиБ или 6000 файлов."))
    if any(i.flag_bits & 1 or i.filename.endswith(".iwpv2") for i in items):
        raise ValueError(
            tr_text("Документ защищён паролем. Откройте в Pages копию без пароля.")
        )
    for i in items:
        if i.filename.lower().endswith("index.zip"):
            if nested:
                raise ValueError(tr_text("Слишком много вложенных архивов."))
            with ZipFile(BytesIO(z.read(i))) as inner:
                checked(inner, True)


def xml_content(data):
    if data.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=BytesIO(data)) as f:
            data = f.read(24 * 1024**2 + 1)
    if len(data) > 24 * 1024**2:
        raise ValueError(tr_text("Слишком большой XML."))
    root = XML.fromstring(data)
    local = lambda node: node.tag.split("}")[-1]
    flows = [
        e
        for e in root.iter()
        if local(e) == "text-storage" and "body" in e.attrib.values()
    ]
    lines = []
    for flow in flows or [root]:
        for p in flow.iter():
            if local(p) == "p":
                lines.append("".join(p.itertext()))
    return "\n".join(lines)


def ref(obj, number):
    return parse_reference(obj.one(number).value)


def cells(table, objects):
    store = table._store
    rich = {}
    if store.data_store.one(17):
        for entry in objects[ref(store.data_store, 17)].message.get(3):
            try:
                meta = Message.parse(entry.value)
                item = objects[ref(meta, 9)]
                rich[meta.one(1).value] = PagesDocument.text(
                    objects[ref(item.message, 1)]
                )
            except (KeyError, ValueError, AttributeError):
                pass

    def cell(r, c):
        item = store.cell_storage(r, c)
        if item is None:
            return ""
        if item.string_id is not None:
            return store.string(item.string_id)
        if item.rich_text_id is not None:
            return rich.get(item.rich_text_id, "…")
        flags = int.from_bytes(item.raw[8:12], "little")
        val = item.raw[12:]
        if flags & 1:
            raw = int.from_bytes(val[:16], "little")
            x = Decimal(raw & ((1 << 113) - 1)).scaleb(((raw >> 113) & 16383) - 6176)
            return str(-x if raw >> 127 else x)
        if flags & 2:
            x = struct.unpack_from("<d", val)[0]
            return (
                (tr_text("Да") if x else tr_text("Нет"))
                if item.cell_type == 6
                else f"{x:.14g}"
            )
        if flags & 4:
            return str(
                datetime(2001, 1, 1)
                + timedelta(seconds=struct.unpack_from("<d", val)[0])
            )
        return "" if not item.cell_type else "…"

    if store.rows * store.columns > 300000 or max(store.rows, store.columns) > 100000:
        raise ValueError(tr_text("Таблица слишком велика для просмотра"))
    return [[cell(r, c) for c in range(store.columns)] for r in range(store.rows)]


@dataclass
class Book:
    path: Path | None = None
    text: str = ""
    note: str = ""
    preview: bytes = b""
    media: dict = field(default_factory=dict)
    tables: list = field(default_factory=list)
    objects: list = field(default_factory=list)
    styles: list = field(default_factory=list)
    native: bool = False
    source: bytes = b""
    extras: list = field(default_factory=list)
    paragraphs: list = field(default_factory=list)
    fonts: dict = field(default_factory=dict)
    links: list = field(default_factory=list)
    pdf_preview: bytes = b""

    def read(self, source=None):
        if not self.path:
            return self
        path = self.path
        self.source = source if source is not None else read_source(path)
        if path.suffix.lower() == ".txt":
            self.text = plain(
                self.source.decode("utf-8-sig").replace("\r\n", "\n")
            ).replace(ANCHOR, "")
            return self
        try:
            z = ZipFile(BytesIO(self.source), metadata_encoding="utf-8")
        except BadZipFile:
            raise ValueError(tr_text("Файл не является архивом Pages или повреждён."))
        with z:
            checked(z)
            files = z.namelist()
            for f in files:
                name = posixpath.basename(f)
                if f.lower() == "quicklook/preview.pdf" and z.read(f)[:5] == b"%PDF-":
                    self.pdf_preview = z.read(f)
                if f in ("preview.jpg", "preview.png") or (
                    not self.preview
                    and f
                    in (
                        "QuickLook/Thumbnail.jpg",
                        "QuickLook/Thumbnail.png",
                        "preview-web.jpg",
                        "preview-micro.jpg",
                    )
                ):
                    self.preview = z.read(f)
                if (
                    (f.startswith("Data/") or "/" not in f)
                    and Path(name).suffix.lower() in IMAGE_EXT
                    and not re.search(r"-small-\d+\.png$", name)
                    and not name.startswith(
                        ("preview", "template-placeholder", "PresetImageFill")
                    )
                ):
                    self.media[name] = z.read(f)
                if (
                    name.startswith("template-placeholder")
                    and z.getinfo(f).file_size > 2000
                ):
                    self.media["Iceland.png"] = z.read(f)
            xml = next(
                (f for f in ("index.xml", "index.xml.gz", "index.apxl") if f in files),
                None,
            )
            if xml:
                self.text = plain(xml_content(z.read(xml))).replace(ANCHOR, "")
                self.note = tr_text("Pages ’09 · импорт текста")
                return self
            if not any(f.endswith(("Document.iwa", "Index.zip")) for f in files):
                raise ValueError(tr_text("В пакете не найден документ Pages."))
        try:
            d = Document(BytesIO(self.source))
        except ValueError as exc:
            if "no BODY" not in str(exc):
                raise
            package = PagesDocument.load(BytesIO(self.source))
            texts = [
                package.text(o).strip()
                for o in package.object_messages()
                if o.info.type_id == 2001
            ]
            self.text = plain("\n".join(t for t in texts if t)).replace(ANCHOR, "")
            if not self.text and not self.preview:
                raise ValueError(tr_text("Текстовых блоков не найдено."))
            self.note = tr_text("Макет · импорт отдельных блоков")
            return self
        self.native = True
        self.text = plain(d._text)
        objs = d._package.objects()
        # Auxiliary text is kept separate so the main storage never gains a second copy.
        seen = set()
        try:
            sections = d.sections
        except (ValueError, KeyError, AttributeError, IndexError):
            sections = []
        for section in sections[:200]:
            for attr, caption in (
                ("header", tr_text("Верхний колонтитул")),
                ("footer", tr_text("Нижний колонтитул")),
                ("first_page_header", tr_text("Первая страница · верх")),
                ("first_page_footer", tr_text("Первая страница · низ")),
                ("even_page_header", tr_text("Чётные страницы · верх")),
                ("even_page_footer", tr_text("Чётные страницы · низ")),
            ):
                try:
                    value = getattr(section, attr).text.strip()
                except (KeyError, ValueError, IndexError, AttributeError):
                    continue
                if value and value not in seen:
                    seen.add(value)
                    self.extras.append((caption, value))
        try:
            for comment in d.comments:
                self.extras.append(
                    (tr_text("Комментарий · ") + comment.author, comment.text)
                )
        except (AttributeError, ValueError, KeyError, IndexError, TypeError):
            pass
        try:
            for link in d.hyperlinks:
                self.links.append((link._start_utf16, link._end_utf16, link.url))
                self.extras.append((tr_text("Ссылка · ") + link.text, link.url))
        except (AttributeError, ValueError, KeyError, IndexError, TypeError):
            pass
        for o in objs.values():
            if o.info.type_id != 2001 or o is d._storage:
                continue
            kind = o.message.one(1)
            if kind is not None and kind.value in (0, 5):
                continue
            value = plain(d._package.text(o)).strip()
            if value and value not in seen and value != self.text.strip():
                self.extras.append((tr_text("Фрагмент исходного документа"), value))
                seen.add(value)
        try:
            for t in d.tables:
                matrix = cells(t, objs)
                self.tables.append(matrix)
        except Exception:
            self.note = tr_text("Часть таблиц не прочитана")
        linked = {}
        try:
            img = iter(d.inline_shapes)
            table_index = 0
            linked = {}
            links = d._storage.message.one(9)
            for run in parse_attribute_table(links.value) if links else []:
                a = objs.get(run.object_id)
                if not a or a.info.type_id != 2003:
                    continue
                obj = objs[ref(a.message, 1)]
                if obj.info.type_id == 3005:
                    shape = next(img)
                    linked[run.character_index] = ("image", shape.blob)
                elif obj.info.type_id == 6000:
                    linked[run.character_index] = ("table", table_index)
                    table_index += 1
        except Exception:
            self.note = tr_text("Часть вложений доступна только в оригинале")
        for match in re.finditer(ANCHOR, self.text):
            self.objects.append(
                linked.get(utf16_length(self.text[: match.start()]), ("other", None))
            )
        try:
            attrs = {}
            for key, items in [("p", d._paragraph_runs()), ("c", d._character_runs())]:
                for run in items:
                    attrs.setdefault(run.character_index, {})[key] = run.object_id
            base = override = CharacterProperties()
            for offset, changes in sorted(attrs.items()):
                if "p" in changes:
                    base = character_style_properties(objs.get(changes["p"]))
                    props = paragraph_style_properties(objs.get(changes["p"]))
                    self.paragraphs.append(
                        (
                            offset,
                            props.alignment,
                            props.left_indent,
                            props.right_indent,
                            props.first_line_indent,
                            props.space_before,
                            props.space_after,
                            props.page_break_before,
                        )
                    )
                if "c" in changes:
                    override = character_style_properties(objs.get(changes["c"]))

                def prop(key):
                    v = getattr(override, key)
                    return getattr(base, key) if v is None else v

                if prop("font_name"):
                    self.fonts[offset] = prop("font_name")
                self.styles.append(
                    (
                        offset,
                        prop("font_size"),
                        prop("bold"),
                        prop("italic"),
                        prop("underline"),
                        prop("color"),
                    )
                )
        except Exception:
            self.note = self.note or tr_text("Упрощённое оформление")
        return self

    def write(self, text, formats, previews):
        if self.native and self.text == text and not formats:
            return self.source
        d = Document(BytesIO(self.source)) if self.native else Document()
        if self.native and self.text.count(ANCHOR) != text.count(ANCHOR):
            raise ValueError(
                tr_text(
                    "Число встроенных объектов изменилось. Отмените удаление или экспортируйте в DOCX."
                )
            )
        if not self.native:
            d._replace_text(0, utf16_length(d._text), text.replace(ANCHOR, ""))
        elif text != self.text:
            # Diff between attachment anchors, so text replacements cannot swallow media.
            old = self.text.split(ANCHOR)
            new = text.split(ANCHOR)
            changes = []
            pos = 0
            for before, after in zip(old, new):
                if before != after:
                    i = 0
                    while i < min(len(before), len(after)) and before[i] == after[i]:
                        i += 1
                    j = 0
                    while (
                        j < min(len(before), len(after)) - i
                        and before[-j - 1] == after[-j - 1]
                    ):
                        j += 1
                    left, right = before[i : len(before) - j], after[i : len(after) - j]
                    start = pos + utf16_length(before[:i])
                    ops = (
                        SequenceMatcher(None, left, right, autojunk=True).get_opcodes()
                        if max(len(left), len(right)) < 12000
                        else [("replace", 0, len(left), 0, len(right))]
                    )
                    for tag, a, b, c, e in ops:
                        if tag != "equal":
                            changes.append(
                                (
                                    start + utf16_length(left[:a]),
                                    start + utf16_length(left[:b]),
                                    right[c:e],
                                )
                            )
                pos += utf16_length(before) + 1
            for change in reversed(changes):
                d._replace_text(*change)
            if not d._text and not d._storage.message.get(3):
                d._storage.message.add_bytes(3, b"")
        for start, end, size, bold, italic, underline, rgb in formats:
            props = CharacterProperties(
                bold=bold,
                italic=italic,
                underline=underline,
                font_size=size,
                color=RGBColor(*rgb),
            )
            d._apply_properties(start, end, props)
        for name, data in previews.items():
            d._package.set_package_data(name, data)
        out = BytesIO()
        d.save(out)
        result = out.getvalue()
        verify = Document(BytesIO(result))
        if plain(verify._text) != text:
            raise ValueError(tr_text("Копия не прошла проверку текста."))
        if self.native:
            with ZipFile(BytesIO(self.source)) as src, ZipFile(BytesIO(result)) as dst:
                if dst.testzip() is not None:
                    raise ValueError(tr_text("Не удалось проверить пакет Pages."))
                for name in src.namelist():
                    if name.startswith("Data/") and src.read(name) != dst.read(name):
                        raise ValueError(tr_text("Вложение изменилось при сохранении."))
        return result
