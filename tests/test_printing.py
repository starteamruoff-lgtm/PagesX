# Python · test_printing.py · Python 3.12 / Windows and Linux
from pathlib import Path
import sys
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pagesx import Reader, start, DEMO, Qt
from printing import PrintWindow, PrintLayout, QPrinter, configure, QPrintDialog
from PySide6.QtWidgets import QApplication, QDialog
from PySide6.QtGui import QPageLayout

app = QApplication.instance() or start()


class PrintingTests(unittest.TestCase):
    def setUp(self):
        self.w = Reader(DEMO, True)
        self.w.setAttribute(Qt.WA_DontShowOnScreen)
        self.w.show()
        app.processEvents()

    def tearDown(self):
        self.w.paper.document().setModified(False)
        self.w.close()

    def preview(self):
        dialog = PrintWindow(self.w)
        dialog.setAttribute(Qt.WA_DontShowOnScreen)
        dialog.show()
        app.processEvents()
        self.addCleanup(dialog.reject)
        return dialog

    def test_preview_navigation_and_orientation(self):
        w = self.w
        w.paper.insertPlainText("Правка ")
        text = w.paper.toPlainText()
        dlg = self.preview()
        self.assertGreaterEqual(dlg.preview.pageCount(), 2)
        dlg.step(1)
        self.assertEqual(dlg.preview.currentPage(), 2)
        dlg.orientation()
        app.processEvents()
        self.assertEqual(dlg.printer.pageLayout().orientation(), QPageLayout.Landscape)
        data = dlg.snapshot.pdf(dlg.printer.pageLayout())
        self.assertTrue(data.startswith(b"%PDF-"))
        self.assertTrue(w.paper.document().isModified())
        self.assertEqual(text, w.paper.toPlainText())
        self.assertTrue(w.paper.document().isUndoAvailable())

    def test_cancel_does_not_send(self):
        dlg = self.preview()
        with (
            patch.object(QPrintDialog, "exec", return_value=QDialog.Rejected),
            patch.object(dlg.snapshot, "render") as send,
        ):
            dlg.choose()
            send.assert_not_called()

    def test_printer_page_range(self):
        with TemporaryDirectory() as d:
            file = Path(d) / "only_second.pdf"
            target = QPrinter(QPrinter.HighResolution)
            target.setOutputFormat(QPrinter.PdfFormat)
            target.setOutputFileName(str(file))
            configure(target, "Test")
            target.setFromTo(2, 2)
            target.setPrintRange(QPrinter.PageRange)
            self.assertEqual(PrintLayout(self.w.paper).render(target, True), 1)
            self.assertTrue(file.read_bytes().startswith(b"%PDF-"))

    def test_no_full_document_effect(self):
        self.assertIsNone(self.w.paper.graphicsEffect())
        self.assertTrue(self.w.print_button.isVisible())
