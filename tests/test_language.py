# Python · test_language.py · Python 3.12 / Windows and Linux
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt, QTimer
from pagesx import Reader, start
from i18n import language, set_language, switch_language
from commands import Commands

app = QApplication.instance() or start()


class LanguageTests(unittest.TestCase):
    def setUp(self):
        self.w = Reader(None, True)
        self.w.setAttribute(Qt.WA_DontShowOnScreen)
        self.w.show()
        app.processEvents()

    def tearDown(self):
        self.w.paper.document().setModified(False)
        self.w.close()
        set_language("ru")

    def test_bilingual_sample_and_commands(self):
        w = self.w
        switch_language(w, "en")
        self.assertEqual(w.home.title.text(), "Documents")
        w.home.demo.click()
        self.assertIn("Edge of Iceland", w.paper.toPlainText())
        self.assertEqual(len(w.book.media), 2)
        dlg = Commands(w)
        dlg.query.setText("print")
        self.assertEqual(dlg.list.count(), 1)
        dlg.reject()
        switch_language(w, "ru")
        self.assertIn("Edge of Iceland", w.paper.toPlainText())
        self.assertEqual(w.nav[0].text(), "Редактор")

    def test_preferences_leave_document_untouched(self):
        w = self.w
        with TemporaryDirectory() as d:
            path = Path(d) / "Документы.txt"
            path.write_text("Документы\nОткрыть файл", encoding="utf8")
            w.open(path)
            w.paper.insertPlainText("Правка ")
            text = w.paper.html_export()
            pos = w.paper.textCursor().position()

            def select():
                dlg = app.activeModalWidget()
                dlg.languages.buttons()[0].click()
                dlg.accept()

            QTimer.singleShot(15, select)
            w.preferences()
            self.assertEqual(language(), "en")
            self.assertEqual(w.title, path.name)
            self.assertEqual(w.kind.itemText(2), "Heading")
            self.assertTrue(w.paper.document().isModified())
            self.assertEqual(w.paper.html_export(), text)
            self.assertEqual(w.paper.textCursor().position(), pos)
            self.assertTrue(w.paper.document().isUndoAvailable())
            w.paper.undo()
            self.assertEqual(w.paper.toPlainText(), "Документы\nОткрыть файл")

    def test_feedback_opens_only_on_request(self):
        with patch("pagesx.QDesktopServices.openUrl") as launch:
            switch_language(self.w, "en")
            dlg = Commands(self.w)
            dlg.query.setText("feedback")
            self.assertEqual(dlg.list.count(), 1)
            dlg.execute()
            launch.assert_not_called()
            dlg.chosen()
            self.assertEqual(
                launch.call_args.args[0].toString(),
                "https://github.com/starteamruoff-lgtm/PagesX/issues/new/choose",
            )

    def test_language_persists(self):
        with TemporaryDirectory() as d:
            from PySide6.QtCore import QSettings

            settings = QSettings(d + "/settings.ini", QSettings.IniFormat)
            self.w.settings = settings
            self.w.testing = False
            try:
                switch_language(self.w, "en")
                self.assertEqual(settings.value("language"), "en")
            finally:
                self.w.testing = True
