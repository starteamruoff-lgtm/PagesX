# Python · home.py · PySide6 · Windows/Linux
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QPainter, QColor, QRadialGradient, QPixmap
from PySide6.QtWidgets import QVBoxLayout, QWidget, QLabel
from ui import ROOT, box, button, label


class Home(QWidget):
    def __init__(self, reader, demo):
        super().__init__()
        self.setObjectName("home")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 26)
        layout.setSpacing(0)

        def center(widget):
            layout.addWidget(widget, 0, Qt.AlignHCenter)

        layout.addStretch(4)
        logo = QLabel()
        logo.setPixmap(
            QPixmap(str(ROOT / "icon.png")).scaled(
                168, 168, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )
        pix = logo.pixmap()
        pix.setDevicePixelRatio(2)
        logo.setPixmap(pix)
        center(logo)
        layout.addSpacing(14)
        center(label("PagesX", "welcome"))
        layout.addSpacing(8)
        center(label("Перетащите сюда файл .pages или .txt", "dropHint"))
        layout.addSpacing(32)
        row, buttons = box(False, spacing=12)
        self.open_file = button(
            "folder",
            "  Открыть файл",
            reader.choose,
            "Открыть файл   Ctrl+O",
            "primary",
        )
        self.create = button(
            "plus",
            "  Новый документ",
            lambda: reader.open(None),
            "Новый документ   Ctrl+N",
            "newDoc",
        )
        for b in [self.open_file, self.create]:
            b.setFixedSize(196, 48)
            b.setFocusPolicy(Qt.StrongFocus)
            buttons.addWidget(b)
        center(row)
        layout.addSpacing(14)
        row, links = box(False, spacing=8)
        self.recent = button(
            "clock",
            "  Недавние",
            reader.recent_menu,
            "Недавние документы   Ctrl+Shift+O",
            "link",
        )
        self.demo = button(
            "paper",
            "  Открыть пример",
            lambda: reader.open(demo),
            "Открыть пример",
            "link",
        )
        for b in [self.recent, self.demo]:
            b.setFocusPolicy(Qt.StrongFocus)
            b.setFixedHeight(38)
            links.addWidget(b)
        center(row)
        self.history = button(
            "clock",
            "  История изменений",
            reader.versions,
            "История изменений   Ctrl+Alt+H",
            "link",
        )
        self.history.setFixedHeight(38)
        self.history.setFocusPolicy(Qt.StrongFocus)
        center(self.history)
        layout.addStretch(5)
        center(label("Файлы остаются на вашем устройстве", "small"))

    def paintEvent(self, e):
        p = QPainter(self)
        dark = self.window().dark
        p.fillRect(self.rect(), QColor("#192333" if dark else "#ffffff"))
        for x, y, color in [(0.21, 0.62, "#3d9bff"), (0.79, 0.42, "#9472ff")]:
            g = QRadialGradient(
                QPointF(self.width() * x, self.height() * y), self.height() * 0.64
            )
            c = QColor(color)
            c.setAlpha(32 if dark else 24)
            g.setColorAt(0, c)
            c.setAlpha(0)
            g.setColorAt(1, c)
            p.fillRect(self.rect(), g)
        p.end()
