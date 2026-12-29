# Python · test_pagesx.py · Python 3.12 · Windows / Linux
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
from docx import Document
from pagesx import Reader, start, DEMO, Qt, QTextCursor
from engine import Book

app = start()


class PagesXTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.path = Path(self.temp.name) / "copy.pages"
        self.w = Reader(DEMO, True)
        self.w.setAttribute(Qt.WA_DontShowOnScreen)
        self.w.show()
        app.processEvents()

    def tearDown(self):
        self.w.paper.document().setModified(False)
        self.w.close()
        self.temp.cleanup()

    def test_color_does_not_modify_document(self):
        w = self.w
        p = w.paper
        p.moveCursor(QTextCursor.Start)
        p.insertPlainText("Вечер ")
        before = p.html_export()
        position = p.textCursor().position()
        for mode in ("light", "dark", "auto", "dark"):
            w.schemes[mode].click()
            app.processEvents()
            self.assertEqual(w.choice, mode)
            self.assertEqual(p.html_export(), before)
            self.assertEqual(p.textCursor().position(), position)
            self.assertTrue(p.document().isModified())
        self.assertTrue(p.extraSelections())
        w.sheet_color.click()
        self.assertFalse(p.extraSelections())
        self.assertEqual(before, p.html_export())
        p.undo()
        self.assertEqual(p.toPlainText(), w.book.text)
        self.assertFalse(p.document().isModified())

    def test_title_and_navigation(self):
        w = self.w
        for mode in ("dark", "light"):
            w.set_theme(mode)
            w.toggle()
            app.processEvents()
            self.assertTrue(w.lights.isVisible())
            w.toggle()
            for i in [1, 2, 3, 0]:
                w.select(i)
                app.processEvents()
                self.assertEqual(w.stack.currentIndex(), i)
            self.assertFalse(w.paper.document().isModified())

    def test_roundtrip(self):
        w = self.w
        original = DEMO.read_bytes()
        self.assertTrue(w.book.media)
        self.assertTrue(w.book.preview)
        for i in [1, 2, 3, 0]:
            w.select(i)
            app.processEvents()
            self.assertEqual(w.stack.currentIndex(), i)
        p = w.paper
        p.moveCursor(QTextCursor.Start)
        p.insertPlainText("Тест 🌞 ")
        p.undo()
        self.assertEqual(p.toPlainText(), w.book.text)
        p.redo()
        w.find()
        w.query.setText("Тест")
        w.next_match()
        self.assertEqual(p.textCursor().selectedText(), "Тест")
        w.format("size", 20)
        w.format("u")
        self.path.write_bytes(p.pages())
        result = Book(self.path).read()
        self.assertEqual(result.text, p.toPlainText())
        self.assertEqual(result.styles[0][1], 20)
        self.assertTrue(result.styles[0][4])
        self.assertEqual(w.book.objects, result.objects)
        self.assertEqual(original, DEMO.read_bytes())
        with self.assertRaises(ValueError):
            w.write(DEMO, b"")

    def test_export(self):
        p = self.w.paper
        d = Document(BytesIO(p.docx()))
        self.assertIn("Исландии", d.paragraphs[1].text)
        self.assertEqual(len(d.inline_shapes), 1)
        self.assertIn(b"data:image/png;base64,", p.html_export())
        self.assertIn("Исландии", p.export("txt").decode())
        self.assertTrue(p.pdf().startswith(b"%PDF-"))

    def test_new(self):
        self.w.open(None)
        self.w.paper.insertPlainText("Чистый лист\nТекст 123")
        self.path.write_bytes(self.w.paper.pages())
        self.assertEqual(Book(self.path).read().text, "Чистый лист\nТекст 123")

    def test_xml_and_invalid(self):
        self.path.write_bytes(b"not pages")
        with self.assertRaises(ValueError):
            Book(self.path).read()
        with ZipFile(self.path, "w") as archive:
            archive.writestr(
                "index.xml",
                "<doc><p>Тест <span>формата</span></p><p>09</p></doc>".encode(),
            )
        self.w.open(self.path)
        self.assertEqual(self.w.paper.toPlainText(), "Тест формата\n09")
        self.assertFalse(self.w.book.native)

    def test_escaped(self):
        self.w.open(None)
        self.w.paper.insertPlainText("<script> & привет")
        self.assertIn(b"&lt;script&gt; &amp;", self.w.paper.html_export())


if __name__ == "__main__":
    unittest.main()
