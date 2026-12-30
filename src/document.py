# Python · document.py · PySide6 · Windows / Linux
from i18n import tr_text
import html, re
from io import BytesIO
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *
from engine import ANCHOR, plain, utf16_length
from docx import Document
from docx.shared import Pt, Inches, RGBColor

INK = "#233049"
DIRTY = QTextFormat.UserProperty + 1
FAMILY = "Inter" if "Inter" in QFontDatabase.families() else "DejaVu Sans"


def encode_image(im, kind="PNG"):
    b = QBuffer()
    b.open(QIODevice.WriteOnly)
    if not im.save(b, kind):
        raise ValueError(tr_text("Не удалось записать изображение"))
    return bytes(b.data())


def table_html(data):
    rows = []
    for i, row in enumerate(data):
        cells = []
        for s in row:
            v = html.escape(s).replace("\n", "<br>")
            cells.append(
                '<td bgcolor="'
                + ("#dce9ff" if not i else "#f0f4fa" if i % 2 else "#f9fbfe")
                + '">'
                + ("<b>" + v + "</b>" if not i else v)
                + "</td>"
            )
        rows.append("<tr>" + "".join(cells) + "</tr>")
    return (
        '<table cellspacing="1" cellpadding="6" width="100%">'
        + "".join(rows)
        + "</table>"
    )


def table_image(rows):
    d = QTextDocument()
    d.setDefaultFont(QFont(FAMILY, 10))
    d.setHtml(table_html(rows[:20]) if rows else tr_text("Встроенный объект"))
    d.setTextWidth(620)
    im = QImage(
        min(1600, int(d.size().width()) + 2),
        min(1200, int(d.size().height()) + 3),
        QImage.Format_RGB32,
    )
    im.fill(Qt.white)
    p = QPainter(im)
    d.drawContents(p)
    p.end()
    return im


def fragments(block):
    i = block.begin()
    while not i.atEnd():
        f = i.fragment()
        if f.isValid():
            yield f
        i += 1


def blocks(doc):
    block = doc.begin()
    while block.isValid():
        yield block
        block = block.next()


class Paper(QTextEdit):
    def __init__(self):
        super().__init__()
        self.setObjectName("paper")
        self.dimmed = False
        self.relight = QTimer(self)
        self.relight.setSingleShot(True)
        self.relight.timeout.connect(self.night_text)
        self.textChanged.connect(self.queue_relight)
        self.setFrameShape(QFrame.NoFrame)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setAcceptDrops(False)
        self.setAcceptRichText(False)
        self.setStyleSheet(
            "QTextEdit#paper {background:white;color:#233049;border-radius:4px;selection-background-color:#bfd9ff;selection-color:#172337;}"
        )
        self.setFixedWidth(802)
        self.document().setDocumentMargin(53)
        self.document().setDefaultFont(QFont(FAMILY, 12))
        self.document().documentLayout().documentSizeChanged.connect(self.fit)
        self.images = {}
        self.loading = False
        self.scale = 1

    def queue_relight(self):
        if self.dimmed and not self.loading:
            self.relight.start(20)

    def night(self, enabled):
        # Display-only foreground overrides preserve export colors and undo history.
        self.dimmed = enabled
        colors = (
            ("#1c2131", "#edf3ff", "#4565a8", "#ffffff", "#3d4960")
            if enabled
            else ("#ffffff", "#233049", "#bcd7ff", "#172337", "#edf2fc")
        )
        self.setStyleSheet(
            "QTextEdit#paper {background:%s;color:%s;selection-background-color:%s;selection-color:%s;border:1px solid %s;border-radius:9px;}"
            % colors
        )
        self.night_text()

    def night_text(self):
        self.relight.stop()
        marks = []
        if self.dimmed:
            for block in blocks(self.document()):
                for f in fragments(block):
                    style = f.charFormat()
                    if style.isImageFormat():
                        continue
                    source = style.foreground().color()
                    if source.lightnessF() > 0.71:
                        continue
                    if source.saturationF() > 0.67 and source.lightnessF() > 0.26:
                        color = QColor.fromHslF(source.hslHueF(), 0.94, 0.76)
                    elif source.lightnessF() > 0.38:
                        color = QColor("#abb9d4")
                    else:
                        color = QColor(
                            "#f5f7ff" if style.fontWeight() >= 600 else "#d2dbed"
                        )
                    mark = QTextEdit.ExtraSelection()
                    mark.cursor = QTextCursor(self.document())
                    mark.cursor.setPosition(f.position())
                    mark.cursor.setPosition(
                        f.position() + f.length(), QTextCursor.KeepAnchor
                    )
                    mark.format.setForeground(color)
                    marks.append(mark)
        self.setExtraSelections(marks)

    def fit(self, *_):
        if not self.loading:
            self.setFixedHeight(
                max(int(950 * self.scale), int(self.document().size().height()) + 16)
            )

    def wheelEvent(self, e):
        e.ignore()

    def insertFromMimeData(self, mime):
        if mime.hasText():
            self.insertPlainText(mime.text().replace(ANCHOR, ""))

    def fill(self, b):
        self.loading = True
        self.book = b
        self.scale = 1
        self.images = {}
        doc = self.document()
        doc.setDocumentMargin(53)
        self.setPlainText(b.text)
        c = QTextCursor(doc)
        c.select(QTextCursor.Document)
        bf = QTextBlockFormat()
        bf.setBottomMargin(10)
        bf.setLineHeight(118, QTextBlockFormat.ProportionalHeight.value)
        c.setBlockFormat(bf)
        f = QTextCharFormat()
        f.setFont(QFont(FAMILY, 12))
        f.setForeground(QColor(INK))
        c.setCharFormat(f)
        end = doc.characterCount() - 1
        available_fonts = set(QFontDatabase.families())
        styles = b.styles
        for i, (start, size, bold, italic, under, color) in enumerate(styles):
            stop = styles[i + 1][0] if i + 1 < len(styles) else end
            if not 0 <= start < stop <= end:
                continue
            c.setPosition(start)
            c.setPosition(stop, QTextCursor.KeepAnchor)
            fmt = QTextCharFormat()
            fmt.setFontPointSize(max(7, min(size or 12, 72)))
            if b.fonts.get(start) in available_fonts:
                fmt.setFontFamilies([b.fonts[start]])
            elif (size or 12) >= 16 and bold:
                fmt.setFontFamilies(["PT Serif"])
            fmt.setFontWeight(QFont.Bold if bold else QFont.Normal)
            fmt.setFontItalic(bool(italic))
            fmt.setFontUnderline(bool(under))
            if color:
                fmt.setForeground(QColor(color.red, color.green, color.blue))
            c.mergeCharFormat(fmt)
        # A run at the end of a paragraph can reset style for future typing.
        # Select the effective run at each block's start, not at its final cursor.
        runs = iter(b.paragraphs)
        following = next(runs, None)
        active = None
        for block in blocks(doc):
            pos = block.position()
            while following and following[0] <= pos:
                active, following = following, next(runs, None)
            if active is None:
                continue
            _, align, left, right, first, before, after, brk = active
            c.setPosition(pos)
            bf = c.blockFormat()
            bf.setAlignment(
                {
                    0: Qt.AlignLeft,
                    1: Qt.AlignRight,
                    2: Qt.AlignHCenter,
                    3: Qt.AlignJustify,
                }.get(align, Qt.AlignLeft)
            )
            for val, setter in [
                (left, bf.setLeftMargin),
                (right, bf.setRightMargin),
                (first, bf.setTextIndent),
                (before, bf.setTopMargin),
                (after, bf.setBottomMargin),
            ]:
                if val is not None:
                    setter(max(0, min(250, val * 4 / 3)))
            if brk:
                bf.setPageBreakPolicy(QTextFormat.PageBreak_AlwaysBefore)
            c.setBlockFormat(bf)
        for start, stop, url in b.links:
            if 0 <= start < stop <= end and url:
                c.setPosition(start)
                c.setPosition(stop, QTextCursor.KeepAnchor)
                a = QTextCharFormat()
                a.setAnchor(True)
                a.setAnchorHref(url)
                a.setToolTip(url)
                c.mergeCharFormat(a)
        for i, m in enumerate(re.finditer(ANCHOR, b.text)):
            kind, val = b.objects[i] if i < len(b.objects) else ("other", None)
            if kind == "image":
                im = QImage.fromData(val)
            elif kind == "table" and val < len(b.tables):
                im = table_image(b.tables[val])
            else:
                im = table_image([])
            if im.isNull():
                im = table_image([])
            name = f"px:image{i}"
            self.images[name] = (im, kind, val)
            display = im
            if kind == "image" and not im.isNull():
                display = im.scaledToWidth(
                    min(1384, im.width()), Qt.SmoothTransformation
                )
            doc.addResource(QTextDocument.ImageResource, QUrl(name), display)
            fmt = QTextImageFormat()
            fmt.setName(name)
            width = min(692, im.width(), 700 * im.width() / im.height())
            fmt.setWidth(width)
            fmt.setHeight(im.height() * width / im.width())
            start = utf16_length(b.text[: m.start()])
            c.setPosition(start)
            c.setPosition(start + 1, QTextCursor.KeepAnchor)
            c.insertImage(fmt)
            if c.block().text() == ANCHOR:
                bf = c.blockFormat()
                bf.setLineHeight(100, QTextBlockFormat.ProportionalHeight.value)
                c.setBlockFormat(bf)
        self.setTextCursor(QTextCursor(doc))
        if doc.isEmpty():
            self.setCurrentCharFormat(f)
        doc.clearUndoRedoStacks()
        doc.setModified(False)
        self.loading = False
        self.night_text()
        self.fit()

    def markup(self):
        for block in blocks(self.document()):
            for f in fragments(block):
                fmt = f.charFormat()
                if fmt.isImageFormat() or not fmt.property(DIRTY):
                    continue
                yield (
                    f.position(),
                    f.position() + f.length(),
                    fmt.fontPointSize() or 12,
                    fmt.fontWeight() >= 600,
                    fmt.fontItalic(),
                    fmt.fontUnderline(),
                    fmt.foreground().color().getRgb()[:3],
                )

    def previews(self):
        doc = self.document().clone()
        doc.setTextWidth(802)
        image = QImage(802, 1036, QImage.Format_RGB32)
        image.fill(Qt.white)
        p = QPainter(image)
        doc.drawContents(p, QRectF(0, 0, 802, 1036))
        p.end()
        doc.deleteLater()
        return {
            k: encode_image(image.scaledToWidth(w, Qt.SmoothTransformation), "JPG")
            for k, w in (
                ("preview.jpg", 736),
                ("preview-web.jpg", 384),
                ("preview-micro.jpg", 96),
            )
        }

    def pages(self):
        return self.book.write(
            plain(self.toPlainText()), list(self.markup()), self.previews()
        )

    def html_export(self):
        import base64

        body = []
        for block in blocks(self.document()):
            parts = []
            for frag in fragments(block):
                fmt = frag.charFormat()
                if fmt.isImageFormat():
                    im, kind, val = self.images[fmt.toImageFormat().name()]
                    if kind == "table" and val < len(self.book.tables):
                        parts.append(table_html(self.book.tables[val]))
                    else:
                        parts.append(
                            tr_text('<img alt="Вложение" src="data:image/png;base64,')
                            + base64.b64encode(encode_image(im)).decode()
                            + '">'
                        )
                    continue
                css = f"color:{fmt.foreground().color().name()};font-size:{fmt.fontPointSize() or 12}pt;"
                if fmt.fontWeight() >= 600:
                    css += "font-weight:bold;"
                if fmt.fontItalic():
                    css += "font-style:italic;"
                if fmt.fontUnderline():
                    css += "text-decoration:underline;"
                content = (
                    '<span style="' + css + '">' + html.escape(frag.text()) + "</span>"
                )
                if (
                    fmt.anchorHref()
                    .lower()
                    .startswith(("http://", "https://", "mailto:"))
                ):
                    content = (
                        '<a href="'
                        + html.escape(fmt.anchorHref(), quote=True)
                        + '">'
                        + content
                        + "</a>"
                    )
                parts.append(content)
            alignment = {
                Qt.AlignRight: "right",
                Qt.AlignHCenter: "center",
                Qt.AlignJustify: "justify",
            }.get(block.blockFormat().alignment(), "left")
            page_break = (
                "page-break-before:always;"
                if block.blockFormat().pageBreakPolicy()
                & QTextFormat.PageBreak_AlwaysBefore
                else ""
            )
            body.append(
                f'<div style="text-align:{alignment};{page_break}">'
                + ("".join(parts) or "<br>")
                + "</div>"
            )
        return (
            '<!doctype html><html lang="ru"><meta charset="utf-8"><title>PagesX</title><style>body{max-width:740px;margin:5% auto;padding:0 5%;font:16px/1.5 system-ui,sans-serif;color:#233049}img{max-width:100%}div{white-space:pre-wrap;margin:10px 0}table{border-collapse:collapse}td{padding:8px}</style><body>'
            + "".join(body)
            + "</body></html>"
        ).encode()

    def docx(self):
        d = Document()
        for block in blocks(self.document()):
            p = d.add_paragraph()
            from docx.enum.text import WD_ALIGN_PARAGRAPH as Align

            p.alignment = {
                Qt.AlignRight: Align.RIGHT,
                Qt.AlignHCenter: Align.CENTER,
                Qt.AlignJustify: Align.JUSTIFY,
            }.get(block.blockFormat().alignment(), Align.LEFT)
            if (
                block.blockFormat().pageBreakPolicy()
                & QTextFormat.PageBreak_AlwaysBefore
            ):
                p.paragraph_format.page_break_before = True
            for f in fragments(block):
                a = f.charFormat()
                if a.isImageFormat():
                    im, kind, val = self.images[a.toImageFormat().name()]
                    if (
                        kind == "table"
                        and val < len(self.book.tables)
                        and self.book.tables[val]
                    ):
                        data = self.book.tables[val]
                        t = d.add_table(rows=len(data), cols=len(data[0]))
                        t.style = "Table Grid"
                        for row, values in zip(t.rows, data):
                            for cell, s in zip(row.cells, values):
                                cell.text = s
                    else:
                        p.add_run().add_picture(
                            BytesIO(encode_image(im)),
                            width=Inches(min(6, a.toImageFormat().width() / 96)),
                        )
                    continue
                run = p.add_run(re.sub(r"[\x00-\x08\x0b-\x1f]", "", f.text()))
                run.font.name = (a.fontFamilies() or [FAMILY])[0]
                run.font.size = Pt(a.fontPointSize() or 12)
                run.bold = a.fontWeight() >= 600
                run.italic = a.fontItalic()
                run.underline = a.fontUnderline()
                run.font.color.rgb = RGBColor(*a.foreground().color().getRgb()[:3])
        out = BytesIO()
        d.save(out)
        return out.getvalue()

    def pdf(self):
        b = QBuffer()
        b.open(QIODevice.WriteOnly)
        writer = QPdfWriter(b)
        writer.setPageSize(QPageSize(QPageSize.A4))
        writer.setResolution(96)
        writer.setPageMargins(QMarginsF(16, 16, 16, 16))
        doc = QTextDocument()
        doc.setDefaultFont(QFont(FAMILY, 12))
        doc.setHtml(
            self.html_export()
            .decode()
            .replace(
                "max-width:740px;margin:5% auto;padding:0 5%;", "margin:0;padding:0;"
            )
        )
        doc.setPageSize(QSizeF(writer.width(), writer.height()))
        for block in blocks(doc):
            for f in list(fragments(block)):
                if f.charFormat().isImageFormat():
                    fmt = f.charFormat().toImageFormat()
                    img = doc.resource(QTextDocument.ImageResource, QUrl(fmt.name()))
                    if img and not img.isNull():
                        w = min(
                            img.width(),
                            writer.width() - 18,
                            900 * img.width() / img.height(),
                        )
                        fmt.setWidth(w)
                        fmt.setHeight(w * img.height() / img.width())
                        c = QTextCursor(doc)
                        c.setPosition(f.position())
                        c.setPosition(f.position() + 1, QTextCursor.KeepAnchor)
                        c.setCharFormat(fmt)
        doc.print_(writer)
        del writer
        return bytes(b.data())

    def export(self, kind):
        if kind == "txt":
            return self.toPlainText().replace(ANCHOR, "").encode()
        return {
            "html": self.html_export,
            "pdf": self.pdf,
            "docx": self.docx,
            "pages": self.pages,
        }[kind]()
