# Python · commands.py · Qt 6.8 · Windows and Linux
from i18n import tr_text
from PySide6.QtCore import Qt, QEvent, QSize, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
)
from ui import icon, label


class Commands(QDialog):
    def __init__(self, w):
        super().__init__(w)
        self.setWindowTitle(tr_text("Быстрые команды"))
        self.setObjectName("commands")
        self.resize(550, 446)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 14)
        layout.setSpacing(10)
        self.query = QLineEdit()
        self.query.setPlaceholderText(tr_text("Найти действие…"))
        self.query.setFixedHeight(46)
        self.query.installEventFilter(self)
        self.list = QListWidget()
        self.list.setIconSize(QSize(18, 18))
        self.list.setFocusPolicy(Qt.NoFocus)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setTextElideMode(Qt.ElideRight)
        layout.addWidget(self.query)
        layout.addWidget(self.list)
        self.note = label(
            tr_text("↑ ↓   Выбрать      Enter   Выполнить      Esc   Закрыть"), "small"
        )
        layout.addWidget(self.note)
        self.choices = [
            ("folder", tr_text("Открыть файл"), "Ctrl+O", w.choose),
            ("plus", tr_text("Новый документ"), "Ctrl+N", lambda: w.open(None)),
            ("folder", tr_text("Открыть папку .pages"), "Ctrl+Alt+O", w.choose_package),
            ("clock", tr_text("История и восстановление"), "Ctrl+Alt+H", w.versions),
            ("settings", tr_text("Настройки оформления"), "Ctrl+,", w.preferences),
            (
                "light" if w.dark else "dark",
                tr_text("Сменить тему"),
                "Ctrl+Shift+D",
                w.flip,
            ),
        ]
        self.choices.append(("info", tr_text("Отправить отзыв"), "", w.feedback))
        if not w.at_home:
            self.choices[0:0] = [
                ("home", tr_text("На главную"), "Ctrl+Shift+H", w.show_home),
                ("printer", tr_text("Печать документа"), "Ctrl+P", w.print_document),
                ("save", tr_text("Сохранить копию"), "Ctrl+S", lambda: w.save("pages")),
                ("export", tr_text("Выбрать формат экспорта"), "Ctrl+Shift+S", w.menu),
                ("search", tr_text("Найти в документе"), "Ctrl+F", w.find),
                (
                    "preview",
                    tr_text("Завершить чтение")
                    if w.reading
                    else tr_text("Режим чтения"),
                    "F9",
                    w.read_view,
                ),
                ("panel", tr_text("Переключить боковую панель"), "Ctrl+\\", w.toggle),
            ]
            if not w.reading:
                self.choices.append(
                    ("search", tr_text("Поиск и замена"), "Ctrl+H", w.replace_mode)
                )
                for i, (name, key) in enumerate(
                    [
                        (tr_text("Редактор"), "paper"),
                        (tr_text("Оригинал"), "preview"),
                        (tr_text("Изображения"), "gallery"),
                        (tr_text("Таблицы"), "table"),
                    ]
                ):
                    self.choices.append((key, name, "", lambda i=i: w.select(i)))
        self.chosen = None
        self.query.textChanged.connect(self.filter)
        self.query.returnPressed.connect(self.execute)
        self.list.itemClicked.connect(self.execute)
        self.filter("")
        self.query.setFocus()

    def filter(self, text):
        self.list.clear()
        text = text.strip().casefold()
        for i, (glyph, title, keys, _) in enumerate(self.choices):
            if all(word in (title + " " + keys).casefold() for word in text.split()):
                item = QListWidgetItem(
                    icon(glyph, "#9d90fa" if self.parent().dark else "#6752d2"),
                    "   " + title + ("     ·     " + keys if keys else ""),
                )
                item.setData(Qt.UserRole, i)
                self.list.addItem(item)
        self.list.setCurrentRow(0)
        self.note.setText(
            tr_text("↑ ↓   Выбрать      Enter   Выполнить      Esc   Закрыть")
            if self.list.count()
            else tr_text("Нет совпадений. Попробуйте другое слово.")
        )

    def eventFilter(self, obj, event):
        if (
            event.type() == QEvent.KeyPress
            and event.key() in (Qt.Key_Down, Qt.Key_Up)
            and self.list.count()
        ):
            self.list.setCurrentRow(
                (self.list.currentRow() + (1 if event.key() == Qt.Key_Down else -1))
                % self.list.count()
            )
            return True
        return super().eventFilter(obj, event)

    def execute(self, *_):
        if self.list.currentItem():
            self.chosen = self.choices[self.list.currentItem().data(Qt.UserRole)][3]
            self.accept()


def palette(w):
    dlg = Commands(w)
    result = dlg.exec()
    action = dlg.chosen
    dlg.deleteLater()
    if result and action:
        action()
