# Python · test_studio.py · Python 3.12 / Windows and Linux
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from pagesx import Reader, start
from commands import Commands

app = QApplication.instance() or start()


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.w = Reader(None, True)
        self.w.setAttribute(Qt.WA_DontShowOnScreen)
        self.w.resize(820, 625)
        self.w.show()
        app.processEvents()

    def tearDown(self):
        self.w.paper.document().setModified(False)
        self.w.close()

    def choose(self, query):
        cmd = Commands(self.w)
        cmd.setAttribute(Qt.WA_DontShowOnScreen)
        cmd.show()
        cmd.query.setText("zzzzzz")
        self.assertEqual(cmd.list.count(), 0)
        cmd.query.clear()
        QTest.keyClick(cmd.query, Qt.Key_Up)
        self.assertEqual(cmd.list.currentRow(), cmd.list.count() - 1)
        cmd.query.setText(query)
        self.assertEqual(cmd.list.count(), 1)
        QTest.keyClick(cmd.query, Qt.Key_Return)
        self.assertTrue(cmd.result())
        cmd.chosen()
        cmd.deleteLater()

    def test_commands_in_two_contexts(self):
        self.assertTrue(self.w.at_home)
        self.choose("НОВЫЙ док")
        self.assertFalse(self.w.at_home)
        self.assertFalse(self.w.paper.toPlainText().strip())
        self.choose("главную")
        self.assertTrue(self.w.at_home)

    def test_recent_documents(self):
        with TemporaryDirectory() as d:
            paths = [Path(d) / f"Работа {i}.txt" for i in range(3)]
            for p in paths:
                p.write_text(p.stem, encoding="utf-8")
            self.w.recent = list(map(str, paths))
            self.w.home.refresh()
            app.processEvents()
            tile = self.w.home.files.itemAt(1).widget()
            self.assertTrue(tile.isVisible())
            tile.click()
            self.assertEqual(self.w.paper.toPlainText().strip(), paths[1].stem)

    def test_layout(self):
        w = self.w
        w.recent = ["1.txt", "2.txt", "3.txt"]
        w.home.refresh()
        for style in ["macos", "windows", "linux"]:
            for mode in ["light", "dark"]:
                w.apply_preferences(style, mode, False)
                app.processEvents()
                for b in [
                    w.home.open_file,
                    w.home.history,
                    w.home.files.itemAt(2).widget(),
                ]:
                    self.assertTrue(b.isVisible())
                    self.assertTrue(
                        w.rect().contains(b.mapTo(w, b.rect().bottomRight()))
                    )
                self.assertEqual(w.width(), 820)

    def test_preferences_preserve_document(self):
        w = self.w
        w.home.demo.click()
        w.paper.insertPlainText("Правка ")
        text = w.paper.toPlainText()
        initial = w.panel_art

        def select():
            dlg = app.activeModalWidget()
            next(b for b in dlg.accents.buttons() if b.key == "jade").click()
            dlg.panel_art.click()
            dlg.accept()

        QTimer.singleShot(20, select)
        w.preferences()
        self.assertEqual(w.accent, "jade")
        self.assertNotEqual(initial, w.panel_art)
        self.assertTrue(w.paper.document().isModified())
        self.assertEqual(w.paper.toPlainText(), text)
        w.paper.undo()
        self.assertEqual(w.paper.toPlainText(), w.book.text)

    def test_reading_progress(self):
        w = self.w
        w.home.demo.click()
        w.read_view()
        app.processEvents()
        self.assertTrue(w.progress.isVisible())
        self.assertTrue(w.paper.isReadOnly())
        bar = w.scroll.verticalScrollBar()
        self.assertGreater(bar.maximum(), 0)
        bar.setValue(bar.maximum())
        self.assertEqual(w.progress.value(), 1000)
        bar.setValue(0)
        self.assertEqual(w.progress.value(), 0)
        w.read_view()
        self.assertFalse(w.progress.isVisible())
        self.assertFalse(w.paper.isReadOnly())
