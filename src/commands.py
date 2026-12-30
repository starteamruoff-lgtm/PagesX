# Python · commands.py · Qt 6.8 · Windows and Linux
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
        self.setWindowTitle("Быстрые команды")
        self.setObjectName("commands")
        self.resize(550, 446)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 14)
        layout.setSpacing(10)
        self.query = QLineEdit()
        self.query.setPlaceholderText("Найти действие…")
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
            "↑ ↓   Выбрать      Enter   Выполнить      Esc   Закрыть", "small"
        )
        layout.addWidget(self.note)
        self.choices = [
            ("folder", "Открыть файл", "Ctrl+O", w.choose),
            ("plus", "Новый документ", "Ctrl+N", lambda: w.open(None)),
            ("folder", "Открыть папку .pages", "Ctrl+Alt+O", w.choose_package),
            ("clock", "История и восстановление", "Ctrl+Alt+H", w.versions),
            ("settings", "Настройки оформления", "Ctrl+,", w.preferences),
            ("light" if w.dark else "dark", "Сменить тему", "Ctrl+Shift+D", w.flip),
        ]
        if not w.at_home:
            self.choices[0:0] = [
                ("home", "На главную", "Ctrl+Shift+H", w.show_home),
                ("printer", "Печать документа", "Ctrl+P", w.print_document),
                ("save", "Сохранить копию", "Ctrl+S", lambda: w.save("pages")),
                ("export", "Выбрать формат экспорта", "Ctrl+Shift+S", w.menu),
                ("search", "Найти в документе", "Ctrl+F", w.find),
                (
                    "preview",
                    "Завершить чтение" if w.reading else "Режим чтения",
                    "F9",
                    w.read_view,
                ),
                ("panel", "Переключить боковую панель", "Ctrl+\\", w.toggle),
            ]
            if not w.reading:
                self.choices.append(
                    ("search", "Поиск и замена", "Ctrl+H", w.replace_mode)
                )
                for i, (name, key) in enumerate(
                    [
                        ("Редактор", "paper"),
                        ("Оригинал", "preview"),
                        ("Изображения", "gallery"),
                        ("Таблицы", "table"),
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
            "↑ ↓   Выбрать      Enter   Выполнить      Esc   Закрыть"
            if self.list.count()
            else "Нет совпадений. Попробуйте другое слово."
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
