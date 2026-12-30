# Python · ui.py · PySide6 · Windows / Linux
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtSvg import QSvgRenderer
from pathlib import Path

from glass import Canvas, Lens

ROOT = Path(__file__).resolve().parent / "assets"
BLUE = "#226ff5"
ICONS = {
    "forward": "M9 5L16 12L9 19",
    "home": "M3 11L12 3L21 11V20H15V14H9V20H3Z",
    "history": "M3 12A9 9 0 1 1 5 18M3 5V12H10M12 7V12L16 14",
    "cmd": "M9 9H6A3 3 0 1 1 9 6V18A3 3 0 1 1 6 15H18A3 3 0 1 1 15 18V6A3 3 0 1 1 18 9H9",
    "settings": "M4 7H9M13 7H20M4 17H12M16 17H20 M13 7A2.5 2.5 0 1 1 8 7A2.5 2.5 0 1 1 13 7 M16 17A2.5 2.5 0 1 1 11 17A2.5 2.5 0 1 1 16 17",
    "light": "M16.5 12A4.5 4.5 0 1 1 7.5 12A4.5 4.5 0 1 1 16.5 12M12 2V4M12 20V22M2 12H4M20 12H22M5 5L6.5 6.5M17.5 17.5L19 19M5 19L6.5 17.5M17.5 6.5L19 5",
    "dark": "M20 15.5A9 9 0 0 1 8.5 4A9.1 9.1 0 1 0 20 15.5Z",
    "auto": "M4 4H20Q21 4 21 5V16H3V5Q3 4 4 4M8 20H16M12 16V20",
    "sheet": "M5 3H19V21H5ZM12 3V21M8 6V18",
    "paper": "M6 3H14L19 8V20Q19 21 18 21H6Q5 21 5 20V4Q5 3 6 3 M14 3V8H19 M9 12H15M9 16H15",
    "preview": "M2 12Q12 -3 22 12Q12 27 2 12Z M15 12A3 3 0 1 1 9 12A3 3 0 1 1 15 12",
    "gallery": "M5 4H19Q21 4 21 6V18Q21 20 19 20H5Q3 20 3 18V6Q3 4 5 4 M3 17L9 11L14 16L17 13L21 17 M17 9A1.5 1.5 0 1 1 14 9A1.5 1.5 0 1 1 17 9",
    "table": "M5 4H19Q21 4 21 6V18Q21 20 19 20H5Q3 20 3 18V6Q3 4 5 4 M3 9H21 M3 14.5H21M9 9V20M15 9V20",
    "folder": "M3 19V6Q3 4 5 4H10L12 7H19Q21 7 21 9V10M3 19L5 11H22L20 19Q20 20 18 20H5Q3 20 3 19",
    "plus": "M5 12H19M12 5V19",
    "undo": "M9 5L3 11L9 17M3 11H15Q21 11 21 17V19",
    "redo": "M15 5L21 11L15 17M21 11H9Q3 11 3 17V19",
    "search": "M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10M15 15L21 21",
    "export": "M5 10H4V20Q4 21 5 21H19Q20 21 20 20V10H19M12 15V2M7 7L12 2L17 7",
    "save": "M12 3V15M7 10L12 15L17 10M4 16V20H20V16",
    "panel": "M5 4H19Q21 4 21 6V18Q21 20 19 20H5Q3 20 3 18V6Q3 4 5 4 M9 4V20",
    "down": "M6 9L12 15L18 9",
    "up": "M6 15L12 9L18 15",
    "close": "M6 6L18 18M6 18L18 6",
    "shield": "M12 3L20 6V11Q20 18 12 21Q4 18 4 11V6Z M8.7 12L11 14.3L15.5 9.8",
    "info": "M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M12 11V16M12 7V7.5",
    "clock": "M21 12A9 9 0 1 1 3 12A9 9 0 1 1 21 12M12 7V12L15.5 14",
    "color": "M4 20H20M6 16L12 3L18 16M8 12H16",
    "copy": "M9 8H19V21H9Z M15 5V3H4V16H6",
    "clear": "M4 5H20M9 5V3H15V5M6 5L7 21H17L18 5M10 9V17M14 9V17",
}


def icon(key, color="#454f64", size=20):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24"><path d="{ICONS[key]}" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
    pm = QPixmap(size * 2, size * 2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    QSvgRenderer(svg.encode()).render(p)
    p.end()
    pm.setDevicePixelRatio(2)
    return QIcon(pm)


def box(vertical=False, margin=(0, 0, 0, 0), spacing=0, name=""):
    w = (
        Canvas()
        if name == "shell"
        else Lens()
        if name in ("side", "tools", "foot", "actionbar")
        else QFrame()
    )
    w.setObjectName(name)
    l = QVBoxLayout(w) if vertical else QHBoxLayout(w)
    l.setContentsMargins(*margin)
    l.setSpacing(spacing)
    return w, l


def label(text, name=""):
    w = QLabel(text)
    w.setObjectName(name)
    w.setTextFormat(Qt.PlainText)
    return w


def button(key="", title="", cb=None, tip="", name="", color="#454f64"):
    w = QPushButton(title)
    w.setObjectName(name)
    w.setCursor(Qt.PointingHandCursor)
    w.setFocusPolicy(Qt.TabFocus)
    w.setFixedHeight(32)
    if key:
        w.setProperty("glyph", key)
        w.setIcon(icon(key, color))
        w.setIconSize(QSize(18, 18))
    if cb:
        w.clicked.connect(lambda _: cb())
    if not title:
        w.setFixedWidth(32)
    w.setToolTip(tip or title.strip())
    w.setAccessibleName(tip or title.strip())
    return w


def line(vertical=False):
    w = QFrame()
    if vertical:
        w.setFixedSize(1, 18)
    else:
        w.setFixedHeight(1)
    w.setObjectName("rule")
    return w


def scroller(w, top=25):
    sc = QScrollArea()
    sc.setWidgetResizable(True)
    sc.setFrameShape(QFrame.NoFrame)
    area, l = box(True, (12, top, 12, 20), 12, "desk")
    l.addWidget(w, 0, Qt.AlignHCenter | Qt.AlignTop)
    l.addStretch()
    sc.setWidget(area)
    area.setAutoFillBackground(False)
    sc.viewport().setAutoFillBackground(False)
    sc.setAutoFillBackground(False)
    return sc


def shadow(w):
    effect = QGraphicsDropShadowEffect(w)
    effect.setBlurRadius(31)
    effect.setOffset(0, 4)
    effect.setColor(QColor(39, 38, 90, 29))
    w.setGraphicsEffect(effect)


class Drop(QComboBox):
    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        icon("down", "#8094ad", 16).paint(
            p, QRect(self.width() - 22, (self.height() - 16) // 2, 16, 16)
        )
        p.end()


class ModeButton(QAbstractButton):
    def __init__(self, owner, key, title):
        super().__init__()
        self.owner = owner
        self.key = key
        self.count = 0
        self.setText(title)
        self.setAccessibleName(title)
        self.setCheckable(True)
        self.setFixedHeight(62)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)

    def set_count(self, n):
        self.count = n
        self.setToolTip(self.text() + " · " + str(n))
        self.update()

    def enterEvent(self, e):
        self.update()

    def leaveEvent(self, e):
        self.update()

    def paintEvent(self, e):
        from design import ACCENTS

        _, primary, ink, tint, shade, light = ACCENTS[self.owner.accent]
        d = self.owner.dark
        focus = self.hasFocus() or self.underMouse()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        selected = self.isChecked()
        active = light if d else ink
        fg = active if selected or focus else ("#d5d4e5" if d else "#42475f")
        normal = "#2a2b3c" if d else "#ffffff"
        fill = (shade if d else tint) if selected else normal
        p.setBrush(QColor(fill))
        p.setPen(
            QPen(
                QColor(
                    active
                    if focus
                    else (fill if selected else ("#373849" if d else "#e5e5ee"))
                ),
                1,
            )
        )
        p.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 11, 11)
        icon(self.key, fg, 21).paint(p, QRect((self.width() - 21) // 2, 9, 21, 21))
        f = QFont("Inter")
        f.setPixelSize(12)
        f.setWeight(QFont.DemiBold if selected else QFont.Medium)
        p.setFont(f)
        p.setPen(QColor(fg))
        p.drawText(QRect(0, 32, self.width(), 22), Qt.AlignCenter, self.text())
        if self.count:
            f.setPixelSize(10)
            p.setFont(f)
            p.drawText(
                QRect(self.width() - 30, 6, 25, 17),
                Qt.AlignCenter,
                str(self.count) if self.count < 100 else "99+",
            )
        p.end()
