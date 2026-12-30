# Python · recovery.py · PySide6 · Windows/Linux
from i18n import tr_text
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QStandardPaths
from PySide6.QtGui import QShortcut, QKeySequence
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QPlainTextEdit,
    QComboBox,
    QMessageBox,
    QCheckBox,
    QApplication,
)
from history import History, snapshot, rebuild
from ui import label, button, Drop
from difflib import unified_diff


class Versions(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.owner = parent
        self.store = parent.history
        self.setWindowTitle(tr_text("История изменений"))
        self.resize(min(parent.width() - 40, 840), min(parent.height() - 50, 540))
        main = QVBoxLayout(self)
        main.setContentsMargins(25, 22, 25, 22)
        main.setSpacing(12)
        top = QHBoxLayout()
        top.addWidget(label(tr_text("История изменений"), "heading"))
        top.addStretch()
        self.auto = QCheckBox("Автосохранение")
        self.auto.setChecked(parent.autosave)
        self.auto.toggled.connect(parent.set_autosave)
        top.addWidget(self.auto)
        main.addLayout(top)
        self.docs = Drop()
        self.docs.setObjectName("versionsBox")
        self.setObjectName("versions")
        self.compare = QCheckBox(tr_text("Сравнить с предыдущей"))
        self.compare.toggled.connect(
            lambda _: self.show_text(self.entries.currentRow())
        )
        self.docs.setMinimumHeight(36)
        self.docs.setToolTip(tr_text("Выбрать документ"))
        main.addWidget(self.docs)
        body = QHBoxLayout()
        self.entries = QListWidget()
        self.entries.setFixedWidth(235)
        self.entries.setSpacing(3)
        body.addWidget(self.entries)
        self.preview = QPlainTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setPlaceholderText(tr_text("Здесь будет текст выбранной версии"))
        right = QVBoxLayout()
        right.addWidget(self.compare)
        right.addWidget(self.preview, 1)
        body.addLayout(right, 1)
        main.addLayout(body, 1)
        self.info = label("", "small")
        main.addWidget(self.info)
        row = QHBoxLayout()
        self.erase = button(
            "", tr_text("Очистить историю документа"), self.remove, name="link"
        )
        row.addWidget(self.erase)
        row.addStretch()
        row.addWidget(button("", tr_text("Закрыть"), self.reject, name="soft"))
        self.restore = button("", tr_text("Открыть копию"), self.accept, name="primary")
        self.restore.setMinimumWidth(160)
        row.addWidget(self.restore)
        main.addLayout(row)
        self.docs.currentIndexChanged.connect(self.load_doc)
        self.entries.currentRowChanged.connect(self.show_text)
        self.reload()

    def reload(self):
        self.docs.blockSignals(True)
        self.docs.clear()
        for d in self.store.list():
            stamp = datetime.fromtimestamp(d["created"]).strftime("%d.%m.%Y %H:%M")
            tag = tr_text("Восстановление   ·   ") if d["pending"] else ""
            self.docs.addItem(f"{tag}{d['title']}    ·    {stamp}", d["session"])
            self.docs.setItemData(
                self.docs.count() - 1, d["path"] or d["title"], Qt.ToolTipRole
            )
        index = self.docs.findData(self.owner.session)
        if index >= 0 and not self.owner.at_home:
            self.docs.setCurrentIndex(index)
        self.docs.blockSignals(False)
        self.load_doc()

    def load_doc(self, *_):
        key = self.docs.currentData()
        self.entries.clear()
        self.preview.clear()
        self.items = self.store.list(key) if key else []
        self.restore.setEnabled(False)
        self.compare.setEnabled(False)
        self.erase.setEnabled(bool(self.items))
        self.info.setText(
            tr_text(
                "Версии хранятся на этом устройстве. Оригинал останется без изменений."
            )
            if key
            else tr_text(
                "Версий пока нет. Они появятся после редактирования документа."
            )
        )
        for item in self.items:
            stamp = datetime.fromtimestamp(item["created"]).strftime(
                "%d.%m.%Y    %H:%M:%S"
            )
            self.entries.addItem(stamp + "\n" + tr_text(item["label"]))
        if self.items:
            self.entries.setCurrentRow(0)

    def show_text(self, row):
        if row < 0:
            return
        self.restore.setEnabled(False)
        try:
            self.selected = self.items[row]["id"]
            contents = self.store.state(self.selected)["text"].replace(
                "\ufffc", tr_text(" [Объект] ")
            )
            can_compare = row + 1 < len(self.items)
            self.compare.setEnabled(can_compare)
            if not can_compare and self.compare.isChecked():
                self.compare.blockSignals(True)
                self.compare.setChecked(False)
                self.compare.blockSignals(False)
            if can_compare and self.compare.isChecked():
                old = self.store.state(self.items[row + 1]["id"])["text"].replace(
                    "\ufffc", tr_text(" [Объект] ")
                )
                if max(len(old), len(contents)) <= 150000:
                    diff = unified_diff(
                        old.splitlines(),
                        contents.splitlines(),
                        fromfile=tr_text("Предыдущая"),
                        tofile=tr_text("Выбранная"),
                        lineterm="",
                    )
                    contents = "\n".join(diff) or tr_text(
                        "Текст совпадает. Оформление и положение курсора могут различаться."
                    )
                else:
                    contents = tr_text(
                        "Для сравнения доступны документы до 150 000 знаков."
                    )
            self.preview.setPlainText(
                contents[:80000] + ("\n…" if len(contents) > 80000 else "")
            )
            from PySide6.QtWidgets import QTextEdit
            from PySide6.QtGui import QTextCursor, QColor

            marks = []
            if self.compare.isChecked():
                block = self.preview.document().begin()
                while block.isValid():
                    value = block.text()
                    if value.startswith(("+", "-")) and not value.startswith(
                        ("+++", "---")
                    ):
                        item = QTextEdit.ExtraSelection()
                        item.cursor = QTextCursor(block)
                        item.cursor.movePosition(
                            QTextCursor.EndOfBlock, QTextCursor.KeepAnchor
                        )
                        item.format.setBackground(
                            QColor(48, 180, 132, 55)
                            if value[0] == "+"
                            else QColor(232, 85, 97, 55)
                        )
                        marks.append(item)
                    block = block.next()
            self.preview.setExtraSelections(marks)
            self.restore.setEnabled(True)
        except Exception as exc:
            self.preview.setPlainText(str(exc))

    def remove(self):
        key = self.docs.currentData()
        if not key:
            return
        if (
            QMessageBox.question(
                self,
                tr_text("Удалить версии?"),
                tr_text(
                    "Удалить все локальные версии выбранного документа? Это действие нельзя отменить. Исходный файл останется на диске."
                ),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            == QMessageBox.Yes
        ):
            try:
                self.store.remove(key)
                self.reload()
            except Exception as exc:
                self.owner.error(exc)


class Recovery:
    def setup_history(self, path=None):
        self.session = History.new()
        self.switching = False
        self.autosave = (
            True if self.testing else self.settings.value("autosave", True, type=bool)
        )
        self.history = None
        self.idle = QTimer(self)
        self.limit = QTimer(self)
        for t in (self.idle, self.limit):
            t.setSingleShot(True)
            t.timeout.connect(self.checkpoint)
        try:
            if path is None:
                path = (
                    ":memory:"
                    if self.testing
                    else Path(
                        QStandardPaths.writableLocation(
                            QStandardPaths.AppLocalDataLocation
                        )
                    )
                    / "history.sqlite3"
                )
            self.history = History(path)
        except Exception as exc:
            self.storage_error = str(exc)
        self.paper.textChanged.connect(self.queue_snapshot)
        QShortcut(QKeySequence("Ctrl+Alt+H"), self, activated=self.versions)
        QApplication.instance().applicationStateChanged.connect(self.flush_background)

    def flush_background(self, state):
        if state == Qt.ApplicationInactive and self.idle.isActive():
            self.checkpoint()

    def set_autosave(self, enabled):
        self.autosave = enabled
        if not self.testing:
            self.settings.setValue("autosave", enabled)
        if enabled:
            self.queue_snapshot()
        else:
            self.stop_timers()

    def stop_timers(self):
        self.idle.stop()
        self.limit.stop()

    def queue_snapshot(self):
        if self.switching or self.paper.loading or self.at_home or not self.autosave:
            return
        self.idle.start(1800)
        if not self.limit.isActive():
            self.limit.start(15000)

    def checkpoint(self, pending=True, reason="Автосохранение"):
        self.stop_timers()
        if self.at_home or self.switching or not self.autosave:
            return False
        if self.history is None:
            self.status.setText(tr_text("Автосохранение недоступно"))
            self.status.setToolTip(self.storage_error)
            return False
        try:
            if pending and not self.paper.document().isModified():
                self.history.close_session(self.session)
                return True
            self.history.store(
                self.session,
                self.title,
                self.book,
                snapshot(self.paper),
                pending,
                reason,
            )
            if pending:
                self.status.setText(
                    tr_text("Черновик сохранён  ·  ") + datetime.now().strftime("%H:%M")
                )
            self.status.setToolTip("")
            return True
        except Exception as exc:
            self.status.setText(tr_text("Черновик не сохранён"))
            self.status.setToolTip(str(exc))
            return False

    def archive_session(self):
        self.stop_timers()
        if self.history is not None:
            try:
                self.history.close_session(self.session)
            except Exception as exc:
                self.status.setToolTip(str(exc))

    def update_recovery(self):
        try:
            if not self.history:
                raise ValueError(self.storage_error)
            count = sum(row["pending"] for row in self.history.list())
            self.home.history.setText(
                tr_text("  Восстановить черновики ({0})").format(count)
                if count
                else tr_text("  История изменений")
            )
            self.home.history.setAccessibleName(self.home.history.text().strip())
            self.home.history.setToolTip(
                self.home.history.text().strip() + "   Ctrl+Alt+H"
            )
            self.home.history.setObjectName("primary" if count else "link")
            self.home.history.style().unpolish(self.home.history)
            self.home.history.style().polish(self.home.history)
            self.retint()
        except Exception as exc:
            self.home.history.setText(tr_text("  История недоступна"))
            self.home.history.setToolTip(str(exc))

    def versions(self):
        if not self.history:
            self.error(RuntimeError(self.storage_error))
            return
        try:
            if self.idle.isActive():
                self.checkpoint()
            dlg = Versions(self)
            accepted = dlg.exec()
            dlg.deleteLater()
            self.update_recovery()
            if accepted and dlg.restore.isEnabled():
                self.restore_version(dlg.selected)
        except Exception as exc:
            self.error(exc)

    def restore_version(self, version):
        book, state, title, key = self.history.load(version)
        if not self.open(book.path, loaded=book, restore=(state, title)):
            return False
        if self.checkpoint(True, "Восстановлено"):
            self.history.close_session(key)
        self.status.setText(tr_text("Копия восстановлена  ·  Ctrl+S"))
        self.visible_cursor()
        return True
