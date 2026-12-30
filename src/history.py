# Python · history.py · Python 3.12 / SQLite · Windows and Linux
from i18n import tr_text

"""Atomic local drafts. No document paths are dereferenced during recovery."""

import hashlib
import json
import sqlite3
import time
import uuid
import zlib
from dataclasses import replace
from pathlib import Path
from engine import Book, ANCHOR, RGBColor

KEEP = 40


def snapshot(paper):
    from document import blocks, fragments

    runs = []
    links = []
    paragraphs = []
    images = []
    for block in blocks(paper.document()):
        fmt = block.blockFormat()
        alignment = {1: 0, 2: 1, 4: 2, 8: 3}.get(fmt.alignment().value, 0)
        paragraphs.append(
            [
                block.position(),
                alignment,
                *[
                    x * 0.75
                    for x in (
                        fmt.leftMargin(),
                        fmt.rightMargin(),
                        fmt.textIndent(),
                        fmt.topMargin(),
                        fmt.bottomMargin(),
                    )
                ],
                bool(fmt.pageBreakPolicy().value & 1),
            ]
        )
        for f in fragments(block):
            a = f.charFormat()
            if a.isImageFormat():
                images.append(int(a.toImageFormat().name().split("image")[-1]))
                continue
            if a.anchorHref():
                links.append((f.position(), f.position() + f.length(), a.anchorHref()))
            runs.append(
                [
                    f.position(),
                    f.length(),
                    a.fontPointSize() or 12,
                    a.fontWeight() >= 600,
                    a.fontItalic(),
                    a.fontUnderline(),
                    list(a.foreground().color().getRgb()[:3]),
                    (a.fontFamilies() or ["Inter"])[0],
                ]
            )
    state = {
        "links": links,
        "paragraphs": paragraphs,
        "text": paper.toPlainText(),
        "runs": runs,
        "images": images,
        "cursor": paper.textCursor().position(),
        "changes": list(paper.markup()),
    }
    return zlib.compress(
        json.dumps(state, ensure_ascii=False, separators=(",", ":")).encode(), 3
    )


def rebuild(paper, original, state):
    from document import DIRTY
    from PySide6.QtGui import QTextCursor, QTextCharFormat

    images = [
        original.objects[i] if i < len(original.objects) else ("other", None)
        for i in state["images"]
    ]
    if state["text"].count(ANCHOR) != len(images):
        raise ValueError(tr_text("Повреждена карта вложений в черновике"))
    styles = [
        (pos, sz, b, i, u, RGBColor(*rgb))
        for pos, n, sz, b, i, u, rgb, family in state["runs"]
    ]
    paper.fill(
        replace(
            original,
            text=state["text"],
            styles=styles,
            objects=images,
            paragraphs=state["paragraphs"],
            links=state["links"],
        )
    )
    paper.book = original
    cursor = QTextCursor(paper.document())
    for start, length, _, _, _, _, _, name in state["runs"]:
        cursor.setPosition(start)
        cursor.setPosition(start + length, QTextCursor.KeepAnchor)
        fmt = QTextCharFormat()
        fmt.setFontFamilies([name])
        cursor.mergeCharFormat(fmt)
    for start, end, *_ in state["changes"]:
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.KeepAnchor)
        fmt = QTextCharFormat()
        fmt.setProperty(DIRTY, True)
        cursor.mergeCharFormat(fmt)
    paper.document().clearUndoRedoStacks()
    cursor.setPosition(min(state["cursor"], paper.document().characterCount() - 1))
    paper.setTextCursor(cursor)
    paper.document().setModified(True)


class History:
    def __init__(self, path):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = sqlite3.connect(path, timeout=1.5)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA foreign_keys=ON;
        PRAGMA secure_delete=ON;
        PRAGMA synchronous=FULL;
        CREATE TABLE IF NOT EXISTS originals(
            hash TEXT PRIMARY KEY, source BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS documents(
            id TEXT PRIMARY KEY, title TEXT NOT NULL, path TEXT, base TEXT NOT NULL REFERENCES originals(hash),
            pending INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS versions(
            id INTEGER PRIMARY KEY AUTOINCREMENT, doc TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
            created REAL NOT NULL, label TEXT, payload BLOB NOT NULL, digest TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS per_doc ON versions(doc,id);
        """)

    def store(self, key, title, book, payload, pending=True, label="Автосохранение"):
        digest = hashlib.sha256(payload).hexdigest()
        with self.db:
            row = self.db.execute(
                "SELECT id,digest FROM versions WHERE doc=? ORDER BY id DESC LIMIT 1",
                (key,),
            ).fetchone()
            if row is None:
                base = hashlib.sha256(book.source).hexdigest()
                self.db.execute(
                    "INSERT OR IGNORE INTO originals VALUES(?,?)", (base, book.source)
                )
                path = str(book.path.absolute()) if book.path else None
                self.db.execute(
                    "INSERT INTO documents VALUES(?,?,?,?,?)",
                    (key, title, path, base, pending),
                )
            else:
                self.db.execute(
                    "UPDATE documents SET pending=? WHERE id=?", (pending, key)
                )
                if row["digest"] == digest:
                    if label != "Автосохранение":
                        self.db.execute(
                            "UPDATE versions SET label=? WHERE id=?", (label, row["id"])
                        )
                    return row["id"]
            action = self.db.execute(
                "INSERT INTO versions(doc,created,label,payload,digest) VALUES(?,?,?,?,?)",
                (key, time.time(), label, payload, digest),
            )
            self.db.execute(
                "DELETE FROM versions WHERE doc=? AND id IN (SELECT id FROM versions WHERE doc=? ORDER BY id DESC LIMIT -1 OFFSET ?)",
                (key, key, KEEP),
            )
            return action.lastrowid

    def close_session(self, key):
        with self.db:
            self.db.execute("UPDATE documents SET pending=0 WHERE id=?", (key,))

    def remove(self, key):
        with self.db:
            self.db.execute("DELETE FROM documents WHERE id=?", (key,))
            self.db.execute(
                "DELETE FROM originals WHERE NOT EXISTS (SELECT 1 FROM documents WHERE base=originals.hash)"
            )

    def list(self, key=None):
        sql = """SELECT d.id AS session, d.title,d.path,d.pending,v.created,v.label,v.id
            FROM documents d JOIN versions v ON v.doc=d.id """
        if key is not None:
            sql += "WHERE d.id=? "
            args = (key,)
        else:
            sql += "WHERE v.id=(SELECT max(id) FROM versions WHERE doc=d.id) "
            args = ()
        return self.db.execute(sql + "ORDER BY pending DESC,v.id DESC", args).fetchall()

    def state(self, id):
        row = self.db.execute(
            "SELECT payload,digest FROM versions WHERE id=?", (id,)
        ).fetchone()
        if row is None or hashlib.sha256(row["payload"]).hexdigest() != row["digest"]:
            raise ValueError(
                tr_text("Не удалось проверить версию. Выберите более раннюю.")
            )
        return json.loads(zlib.decompress(row["payload"]))

    def load(self, id):
        state = self.state(id)
        row = self.db.execute(
            """SELECT d.*, o.source FROM versions v JOIN documents d ON d.id=v.doc
                              JOIN originals o ON o.hash=d.base WHERE v.id=?""",
            (id,),
        ).fetchone()
        if hashlib.sha256(row["source"]).hexdigest() != row["base"]:
            raise ValueError(tr_text("Повреждена сохранённая копия исходника."))
        book = Book(Path(row["path"]) if row["path"] else None).read(row["source"])
        return book, state, row["title"], row["id"]

    @staticmethod
    def new():
        return uuid.uuid4().hex
