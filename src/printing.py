# Python · printing.py · Qt 6.8 / Windows and Linux
from i18n import tr_text

"""Paginate a snapshot so preview, print and PDF never change the open document."""

from pathlib import Path
from tempfile import TemporaryDirectory
from PySide6.QtCore import (
    QMarginsF,
    QRectF,
    QSizeF,
    Qt,
    QUrl,
    QBuffer,
    QIODevice,
    QStandardPaths,
)
from PySide6.QtGui import (
    QPageSize,
    QPageLayout,
    QPainter,
    QTextCursor,
    QTextDocument,
    QPdfWriter,
    QColor,
    QPalette,
    QAbstractTextDocumentLayout,
    QImage,
)
from PySide6.QtPrintSupport import (
    QPrinter,
    QPrintDialog,
    QPrintPreviewWidget,
    QAbstractPrintDialog,
)
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QVBoxLayout,
    QMessageBox,
    QFileDialog,
)
from PySide6.QtGui import QTextFormat

from ui import button, label


def configure(device, title):
    device.setPageSize(QPageSize(QPageSize.A4))
    device.setPageMargins(QMarginsF(16, 16, 16, 16), QPageLayout.Millimeter)
    device.setCreator("PagesX")
    device.setDocName(title)


class PrintLayout:
    def __init__(self, paper):
        from document import blocks, fragments

        self.doc = paper.document().clone()
        self.doc.setUndoRedoEnabled(False)
        self.doc.setDocumentMargin(2)
        self.metrics = QImage(1, 1, QImage.Format_RGB32)
        self.metrics.setDotsPerMeterX(3780)
        self.metrics.setDotsPerMeterY(3780)
        self.doc.documentLayout().setPaintDevice(self.metrics)
        self.pictures = []
        self.headings = []
        self.breaks = []
        for block in blocks(self.doc):
            first = next(fragments(block), None)
            if (
                first
                and first.charFormat().fontPointSize() >= 16
                and len(block.text()) < 150
                and block.next().isValid()
            ):
                self.headings.append(block)
            for f in fragments(block):
                if not f.charFormat().isImageFormat():
                    continue
                fmt = f.charFormat().toImageFormat()
                if fmt.name() in paper.images:
                    im = paper.images[fmt.name()][0]
                    self.doc.addResource(
                        QTextDocument.ImageResource, QUrl(fmt.name()), im
                    )
                self.pictures.append((f.position(), fmt.width(), fmt.height()))
        self.size = None

    def paginate(self, device):
        dpi = device.logicalDpiX()
        size = QSizeF(
            device.width() * 96 / dpi, device.height() * 96 / device.logicalDpiY()
        )
        if size.width() <= 20 or size.height() <= 20:
            raise ValueError(
                tr_text(
                    "Недостаточно места для печати. Проверьте поля и размер бумаги."
                )
            )
        if size != self.size:
            for block, original in self.breaks:
                QTextCursor(block).setBlockFormat(original)
            self.breaks.clear()
            self.doc.setPageSize(size)
            for pos, w, h in self.pictures:
                if min(w, h) <= 0:
                    continue
                c = QTextCursor(self.doc)
                c.setPosition(pos)
                c.setPosition(pos + 1, QTextCursor.KeepAnchor)
                fmt = c.charFormat().toImageFormat()
                ratio = min(1, (size.width() - 8) / w, (size.height() - 18) / h)
                fmt.setWidth(w * ratio)
                fmt.setHeight(h * ratio)
                c.setCharFormat(fmt)
            # Keep short headings with the following paragraph or illustration.
            layout = self.doc.documentLayout()
            for block in self.headings:
                rect = layout.blockBoundingRect(block)
                below = layout.blockBoundingRect(block.next())
                if (
                    int(rect.top() / size.height()) < int(below.top() / size.height())
                    or (
                        block.next().text() == "\ufffc"
                        and int(rect.top() / size.height())
                        < int(below.bottom() / size.height())
                    )
                ) and rect.top() % size.height() > size.height() * 0.48:
                    self.breaks.append((block, block.blockFormat()))
                    fmt = block.blockFormat()
                    fmt.setPageBreakPolicy(QTextFormat.PageBreak_AlwaysBefore)
                    QTextCursor(block).setBlockFormat(fmt)
            self.size = size
        return self.doc.pageCount()

    def render(self, device, printing=False):
        count = self.paginate(device)
        pages = list(range(1, count + 1))
        if printing:
            if device.printRange() == QPrinter.PageRange:
                ranges = device.pageRanges()
                if not ranges.isEmpty():
                    pages = [i for i in pages if ranges.contains(i)]
                elif device.fromPage():
                    pages = [
                        i for i in pages if device.fromPage() <= i <= device.toPage()
                    ]
            if device.pageOrder() == QPrinter.LastPageFirst:
                pages.reverse()
            if not device.supportsMultipleCopies():
                copies = max(1, device.copyCount())
                pages = (
                    pages * copies
                    if device.collateCopies()
                    else [p for p in pages for _ in range(copies)]
                )
        if not pages:
            raise ValueError(tr_text("В выбранном диапазоне нет страниц."))
        painter = QPainter()
        if not painter.begin(device):
            raise OSError(
                tr_text("Не удалось начать печать. Проверьте выбранный принтер.")
            )
        try:
            for n, page in enumerate(pages):
                if n and not device.newPage():
                    raise OSError(tr_text("Принтер не принял следующую страницу."))
                painter.save()
                try:
                    painter.scale(
                        device.width() / self.size.width(),
                        device.height() / self.size.height(),
                    )
                    y = (page - 1) * self.size.height()
                    painter.translate(0, -y)
                    ctx = QAbstractTextDocumentLayout.PaintContext()
                    ctx.palette.setColor(QPalette.Text, QColor("#181921"))
                    ctx.clip = QRectF(0, y, self.size.width(), self.size.height())
                    painter.setClipRect(ctx.clip)
                    self.doc.documentLayout().draw(painter, ctx)
                finally:
                    painter.restore()
        except Exception:
            if printing:
                device.abort()
            if painter.isActive():
                painter.end()
            raise
        if not painter.end():
            raise OSError(tr_text("Ошибка при завершении печати."))
        return len(pages)

    def pdf(self, layout):
        buf = QBuffer()
        buf.open(QIODevice.WriteOnly)
        writer = QPdfWriter(buf)
        writer.setPageLayout(layout)
        writer.setResolution(300)
        self.render(writer)
        del writer
        return bytes(buf.data())


class PrintWindow(QDialog):
    def __init__(self, w):
        super().__init__(w)
        self.setWindowTitle(tr_text("Печать · ") + w.title)
        self.resize(min(w.width() - 40, 990), min(w.height() - 40, 820))
        self.snapshot = PrintLayout(w.paper)
        self.printer = QPrinter(QPrinter.HighResolution)
        configure(self.printer, w.title)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)
        top = QHBoxLayout()
        top.addWidget(label(tr_text("Печать"), "heading"))
        top.addStretch()
        self.previous = button("", "‹", lambda: self.step(-1), tr_text("Назад"), "soft")
        self.following = button(
            "", "›", lambda: self.step(1), tr_text("Вперёд"), "soft"
        )
        self.page = label("1 / 1")
        self.page.setAlignment(Qt.AlignCenter)
        self.page.setMinimumWidth(75)
        for b in [self.previous, self.following]:
            b.setFixedWidth(36)
            b.setStyleSheet("font-size:20px;padding:0;")
        top.addWidget(self.previous)
        top.addWidget(self.page)
        top.addWidget(self.following)
        top.addStretch()
        self.rotate = button(
            "sheet",
            tr_text(" Книжная"),
            self.orientation,
            tr_text("Повернуть лист"),
            "soft",
        )
        self.zoom = button(
            "search",
            tr_text(" По ширине"),
            self.change_zoom,
            tr_text("Изменить масштаб"),
            "soft",
        )
        top.addWidget(self.rotate)
        top.addWidget(self.zoom)
        layout.addLayout(top)
        self.preview = QPrintPreviewWidget(self.printer, self)
        self.preview.paintRequested.connect(self.paint_pages)
        self.preview.previewChanged.connect(self.sync)
        self.preview.setMinimumSize(400, 270)
        layout.addWidget(self.preview, 1)
        footer = QHBoxLayout()
        footer.addWidget(
            button("export", tr_text(" Сохранить PDF"), self.save_pdf, name="soft")
        )
        footer.addStretch()
        footer.addWidget(button("", tr_text("Отмена"), self.reject, name="soft"))
        self.send = button(
            "printer",
            tr_text(" Выбрать принтер…"),
            self.choose,
            name="primary",
            color="white",
        )
        self.send.setFixedHeight(38)
        footer.addWidget(self.send)
        layout.addLayout(footer)
        self.fit = True
        self.preview.fitInView()
        for b in self.findChildren(type(self.send)):
            b.setAutoDefault(False)

    def paint_pages(self, device):
        try:
            self.snapshot.render(device)
            self.send.setEnabled(True)
        except Exception as exc:
            self.send.setEnabled(False)
            self.page.setText(str(exc))

    def sync(self):
        num = self.preview.currentPage()
        count = self.preview.pageCount()
        self.page.setText(f"{num}  /  {count}")
        self.previous.setEnabled(num > 1)
        self.following.setEnabled(num < count)

    def step(self, delta):
        self.preview.setCurrentPage(self.preview.currentPage() + delta)
        self.sync()

    def change_zoom(self):
        self.fit = not self.fit
        self.zoom.setText(tr_text(" По ширине") if self.fit else tr_text(" Весь лист"))
        if self.fit:
            self.preview.fitInView()
        else:
            self.preview.fitToWidth()

    def orientation(self):
        landscape = self.preview.orientation() == QPageLayout.Portrait
        self.rotate.setText(tr_text(" Альбомная") if landscape else tr_text(" Книжная"))
        self.preview.setOrientation(
            QPageLayout.Landscape if landscape else QPageLayout.Portrait
        )

    def choose(self):
        target = QPrinter(QPrinter.HighResolution)
        configure(target, self.parent().title)
        target.setPageLayout(self.printer.pageLayout())
        dlg = QPrintDialog(target, self)
        dlg.setWindowTitle(tr_text("Выберите принтер"))
        dlg.setMinMax(1, max(1, self.preview.pageCount()))
        dlg.setOption(QAbstractPrintDialog.PrintPageRange, True)
        dlg.setOption(QAbstractPrintDialog.PrintSelection, False)
        dlg.setOption(QAbstractPrintDialog.PrintCurrentPage, False)
        if dlg.exec() != QDialog.Accepted:
            return
        try:
            self.snapshot.render(target, True)
            self.accept()
        except Exception as exc:
            QMessageBox.warning(self, tr_text("Печать"), str(exc))

    def save_pdf(self):
        path = Path(
            QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
        ) / (Path(self.parent().title).stem + ".pdf")
        dlg = QFileDialog(self, tr_text("Сохранить PDF"), str(path), "PDF (*.pdf)")
        dlg.setAcceptMode(QFileDialog.AcceptSave)
        dlg.setDefaultSuffix("pdf")
        if not dlg.exec():
            return
        try:
            self.parent().write(
                Path(dlg.selectedFiles()[0]),
                self.snapshot.pdf(self.printer.pageLayout()),
            )
            self.accept()
        except Exception as exc:
            QMessageBox.warning(self, tr_text("Печать"), str(exc))


def print_test(win):
    with TemporaryDirectory() as folder:
        target = QPrinter(QPrinter.HighResolution)
        target.setOutputFormat(QPrinter.PdfFormat)
        dest = Path(folder) / "test.pdf"
        target.setOutputFileName(str(dest))
        configure(target, "PagesX")
        assert PrintLayout(win.paper).render(target, True) > 0
        assert dest.read_bytes().startswith(b"%PDF")
