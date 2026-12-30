# Python · test_recovery.py · PySide6 / Python 3.12 · Windows and Linux
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from pagesx import Reader, DEMO, start, QApplication, Qt, QTextCursor, QTimer
from engine import Book
from history import History, KEEP, snapshot
from recovery import Versions
from PySide6.QtTest import QTest

app = QApplication.instance() or start()


def child(path):
    w = Reader(Path(path) / "original.pages", True, Path(path) / "draft.db")
    w.paper.moveCursor(QTextCursor.Start)
    w.paper.insertPlainText("Résumé 🧊 Тест\n")
    c = w.paper.textCursor()
    c.setPosition(0)
    c.setPosition(6, QTextCursor.KeepAnchor)
    w.paper.setTextCursor(c)
    w.format("u")
    # Exit via the OS after the timer, without closeEvent, cleanup or explicit flush.
    QTimer.singleShot(2800, lambda: os._exit(47 if w.history.list() else 48))
    app.exec()


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = self.root / "draft.db"
        self.w = Reader(None, True, self.db)
        self.w.setAttribute(Qt.WA_DontShowOnScreen)
        self.w.show()
        app.processEvents()

    def tearDown(self):
        self.w.paper.document().setModified(False)
        self.w.close()
        self.w.history.db.close()
        self.w.deleteLater()
        app.processEvents()
        self.temp.cleanup()

    def test_crash_and_missing_original(self):
        original = self.root / "original.pages"
        original.write_bytes(DEMO.read_bytes())
        proc = subprocess.run(
            [sys.executable, __file__, "crash", self.temp.name], timeout=55
        )
        self.assertEqual(proc.returncode, 47)
        self.assertEqual(original.read_bytes(), DEMO.read_bytes())
        original.rename(self.root / "moved.pages")
        w = self.w
        w.update_recovery()
        self.assertIn("Восстановить", w.home.history.text())
        dlg = Versions(w)
        self.assertIn("Résumé", dlg.preview.toPlainText())
        self.assertTrue(w.restore_version(dlg.selected))
        self.assertTrue(w.paper.document().isModified())
        self.assertTrue(w.paper.toPlainText().startswith("Résumé 🧊 Тест\n"))
        self.assertEqual(len(w.paper.images), 2)
        self.assertEqual(w.paper.textCursor().position(), 6)
        self.assertTrue(list(w.paper.markup())[0][5])
        dest = self.root / "restored.pages"
        dest.write_bytes(w.paper.pages())
        result = Book(dest).read()
        self.assertEqual(result.text, w.paper.toPlainText())
        self.assertEqual(result.objects, Book(DEMO).read().objects)
        self.assertTrue(result.styles[0][4])
        self.assertEqual(sum(r["pending"] for r in w.history.list()), 1)
        w.archive_session()
        self.assertEqual(sum(r["pending"] for r in w.history.list()), 0)

    def test_versions(self):
        w = self.w
        w.open(None)
        key = w.session
        w.paper.insertPlainText("α😀")
        self.assertTrue(w.checkpoint())
        self.assertTrue(w.checkpoint())
        self.assertEqual(len(w.history.list(key)), 1)
        for i in range(KEEP + 4):
            w.paper.insertPlainText(str(i))
            w.checkpoint()
        versions = w.history.list(key)
        self.assertEqual(len(versions), KEEP)
        w.paper.document().setModified(False)
        w.show_home()
        self.assertTrue(w.restore_version(versions[-1]["id"]))
        self.assertEqual(w.paper.toPlainText(), "α😀01234")
        self.assertFalse(w.history.list(key)[0]["pending"])
        w.history.remove(key)
        self.assertEqual(w.history.list(key), [])
        self.assertTrue(w.history.load(w.history.list()[0]["id"]))

    def test_pause_resume_and_undo(self):
        w = self.w
        w.open(None)
        w.set_autosave(False)
        w.paper.insertPlainText("Private")
        self.assertFalse(w.idle.isActive())
        self.assertFalse(w.checkpoint())
        self.assertFalse(w.history.list())
        w.set_autosave(True)
        self.assertTrue(w.idle.isActive() and w.limit.isActive())
        w.limit.start(25)
        QTest.qWait(120)
        self.assertTrue(w.history.list()[0]["pending"])
        w.paper.undo()
        w.checkpoint()
        self.assertFalse(w.history.list()[0]["pending"])

    def test_corrupt_snapshot(self):
        w = self.w
        w.open(None)
        w.paper.insertPlainText("a")
        w.checkpoint()
        w.paper.insertPlainText("b")
        w.checkpoint()
        latest, first = w.history.list(w.session)
        w.history.db.execute(
            "UPDATE versions SET payload=x'01' WHERE id=?", (latest["id"],)
        )
        with self.assertRaises(ValueError):
            w.history.load(latest["id"])
        self.assertEqual(w.history.state(first["id"])["text"], "a")

    def test_storage_error(self):
        w = self.w
        w.open(None)
        w.paper.insertPlainText("unsaved")
        w.history.db.execute("PRAGMA query_only=ON")
        self.assertFalse(w.checkpoint())
        self.assertIn("не сохранён", w.status.text())
        self.assertTrue(w.paper.document().isModified())
        w.history.db.execute("PRAGMA query_only=OFF")
        self.assertTrue(w.checkpoint())

    def test_package_and_preservation(self):
        source = self.root / "Example.pages"
        source.mkdir()
        with ZipFile(DEMO) as z:
            z.extractall(source)
        w = self.w
        self.assertTrue(w.open(source))
        self.assertEqual(w.paper.toPlainText(), Book(DEMO).read().text)
        self.assertEqual(w.paper.pages(), w.book.source)
        w.paper.insertPlainText("Hello ")
        with ZipFile(io.BytesIO(w.paper.pages())) as z:
            self.assertTrue(z.testzip() is None)
            self.assertEqual(
                z.read(
                    "Data/"
                    + next(
                        iter(k for k in w.book.media if (source / "Data" / k).is_file())
                    )
                ),
                (
                    source
                    / "Data"
                    / next(
                        iter(k for k in w.book.media if (source / "Data" / k).is_file())
                    )
                ).read_bytes(),
            )
        with self.assertRaises(ValueError):
            w.write(source / "index.xml", b"data")

    def test_compare_and_replace(self):
        w = self.w
        w.open(None)
        w.paper.insertPlainText("Море и море")
        w.checkpoint()
        w.query.setText("Море")
        w.replacement.setText("Небо")
        w.replace_mode()
        w.next_match()
        w.replace_one()
        self.assertEqual(w.paper.toPlainText(), "Небо и море")
        w.checkpoint()
        dlg = Versions(w)
        dlg.compare.setChecked(True)
        self.assertIn("-Море и море", dlg.preview.toPlainText())
        self.assertIn("+Небо и море", dlg.preview.toPlainText())
        dlg.reject()
        w.read_view()
        w.replace_one()
        self.assertEqual(w.paper.toPlainText(), "Небо и море")

    def test_legacy_pdf_and_gzip_xml(self):
        import gzip

        src = self.root / "legacy.pages"
        with ZipFile(src, "w") as z:
            z.writestr("index.xml.gz", gzip.compress("<r><p>История</p></r>".encode()))
            z.writestr("QuickLook/Preview.pdf", self.w.paper.pdf())
        book = Book(src).read()
        self.assertEqual(book.text, "История")
        self.assertTrue(book.pdf_preview.startswith(b"%PDF-"))
        self.w.open(src)
        self.w.select(1)
        self.assertEqual(self.w.stack.currentIndex(), 1)

    def test_document_integrity(self):
        w = self.w
        w.open(DEMO)
        self.assertEqual(w.paper.pages(), DEMO.read_bytes())
        pos = w.paper.document().find("\ufffc")
        self.assertTrue(pos.hasSelection())
        pos.removeSelectedText()
        with self.assertRaises(ValueError):
            w.paper.pages()
        w.paper.undo()
        self.assertEqual(w.paper.pages(), DEMO.read_bytes())

    def test_rich_paragraph(self):
        from pages import Document
        from pages.api import WD_PARAGRAPH_ALIGNMENT
        from docx import Document as Word

        doc = Document()
        doc._replace_text(0, 0, "Тестовая строка")
        doc.paragraphs[0].paragraph_format.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        src = self.root / "center.pages"
        doc.save(src)
        self.w.open(src)
        self.assertIn("text-align:center", self.w.paper.html_export().decode())
        self.assertEqual(
            Word(io.BytesIO(self.w.paper.docx())).paragraphs[0].alignment, 1
        )
        self.w.paper.insertPlainText("A")
        self.w.checkpoint()
        key = self.w.session
        self.w.paper.document().setModified(False)
        self.w.show_home()
        self.w.restore_version(self.w.history.list(key)[0]["id"])
        self.assertIn("text-align:center", self.w.paper.html_export().decode())

    def test_nested_index(self):
        path = self.root / "nested.pages"
        buf = io.BytesIO()
        with ZipFile(DEMO) as z, ZipFile(path, "w") as out:
            with ZipFile(buf, "w") as index:
                for n in z.namelist():
                    (index if n.startswith("Index/") else out).writestr(n, z.read(n))
            out.writestr("Index.zip", buf.getvalue())
        self.w.open(path)
        self.w.paper.insertPlainText("📖 ")
        dest = self.root / "copy.pages"
        dest.write_bytes(self.w.paper.pages())
        with ZipFile(dest) as z:
            self.assertIn("Index.zip", z.namelist())
        self.assertEqual(Book(dest).read().text, self.w.paper.toPlainText())


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "crash":
        child(sys.argv[2])
    else:
        unittest.main()
