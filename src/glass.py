# Python · glass.py · Qt 6.8 · Windows and Linux
"""Cached wallpaper and translucent lenses rendered entirely inside the window."""

from PySide6.QtCore import Qt, QPointF, QRectF, QPoint, QRect
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPainterPath,
    QLinearGradient,
    QRadialGradient,
    QPixmap,
    QPen,
)
from PySide6.QtWidgets import QFrame


def wash(p, x, y, r, tint):
    g = QRadialGradient(QPointF(x, y), r)
    c = QColor(tint)
    g.setColorAt(0, c)
    c.setAlpha(0)
    g.setColorAt(1, c)
    p.fillRect(QRectF(x - r, y - r, 2 * r, 2 * r), g)


def fade(x, y, u, v, *colors):
    g = QLinearGradient(x, y, u, v)
    for i, c in enumerate(colors):
        g.setColorAt(i / (len(colors) - 1), QColor(c))
    return g


class Canvas(QFrame):
    dark = False
    key = None

    def artwork(self):
        key = (self.size(), self.dark, self.devicePixelRatioF())
        if self.key == key:
            return
        self.key = key
        w, h = self.width(), self.height()
        d = self.dark
        scale = key[2]
        self.scene = QPixmap(int(w * scale), int(h * scale))
        self.scene.setDevicePixelRatio(scale)
        self.scene.fill(QColor("#0d1226" if d else "#d2e6fe"))
        p = QPainter(self.scene)
        p.setRenderHint(QPainter.Antialiasing)
        p.scale(w / 1200, h / 840)
        wash(p, 260, 120, 680, "#384383" if d else "#f7ffff")
        wash(p, 1130, 150, 540, "#115291" if d else "#72cffc")
        wash(p, 20, 766, 508, "#753296" if d else "#f5adfa")
        wash(p, 1120, 736, 632, "#473493" if d else "#9694ff")
        p.setPen(Qt.NoPen)
        # Layered translucent folds leave a sharp rim outside the glass.
        for points, colors in [
            (
                (-80, 260, 238, 364, 82, 810, 560, 870),
                ("#007576ff", "#c9764be6", "#793b86ff")
                if d
                else ("#00e7cefe", "#bd8990ff", "#beeeacfd"),
            ),
            (
                (-80, 760, 310, 735, 100, 330, 770, 165),
                ("#d58b39c5", "#ac3c8bff", "#004858ed")
                if d
                else ("#ece895ec", "#ab82c2ff", "#009dfafa"),
            ),
            (
                (1240, 210, 1090, 282, 1235, 553, 780, 636),
                ("#a763eaff", "#b45277f8", "#07555ae6")
                if d
                else ("#76ffffff", "#d284ccff", "#108284ff"),
            ),
            (
                (1260, 442, 1040, 524, 1220, 736, 855, 862),
                ("#e6ad89ff", "#af6e48ee", "#102d54ed")
                if d
                else ("#c4fce5ff", "#b3d593ff", "#006b66fe"),
            ),
        ]:
            x, y, *rest = points
            path = QPainterPath(QPointF(x, y))
            path.cubicTo(*rest)
            edge = QPainterPath(path)
            path.lineTo(x, 905)
            path.closeSubpath()
            p.fillPath(path, fade(x, y, rest[-2], rest[-1], *colors))
            p.strokePath(edge, QPen(QColor(255, 255, 255, 28 if d else 70), 1.2))
        p.end()
        self.frost = self.scene.scaled(
            max(2, w // 28),
            max(2, h // 28),
            Qt.IgnoreAspectRatio,
            Qt.SmoothTransformation,
        )

    def paintEvent(self, event):
        style = getattr(self.window(), "design", "macos")
        if style != "macos":
            p = QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(Qt.NoPen)
            if style == "windows":
                p.fillRect(self.rect(), QColor("#111822" if self.dark else "#ebeff5"))
            else:
                p.setBrush(QColor("#151821" if self.dark else "#eeedf4"))
                rad = 0 if self.window().isMaximized() else 13
                p.drawRoundedRect(self.rect(), rad, rad)
            p.end()
            return
        self.artwork()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.6, 0.6, -0.6, -0.6)
        radius = 0 if self.window().isMaximized() else 24
        clip = QPainterPath()
        clip.addRoundedRect(r, radius, radius)
        p.setClipPath(clip)
        p.drawPixmap(0, 0, self.scene)
        p.strokePath(clip, QPen(QColor(255, 255, 255, 65 if self.dark else 180), 1.8))
        p.end()


class Lens(QFrame):
    def __init__(self):
        super().__init__()
        self.hot = None
        self.setMouseTracking(True)

    def mouseMoveEvent(self, event):
        self.hot = event.position()
        self.update()

    def leaveEvent(self, event):
        self.hot = None
        self.update()

    def paintEvent(self, event):
        if self.objectName() == "side":
            from visual import draw_side

            draw_side(self)
            return
        root = self.window().centralWidget()
        if not isinstance(root, Canvas):
            return
        style = getattr(self.window(), "design", "macos")
        if style != "macos":
            p = QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            win = style == "windows"
            if self.objectName() == "side":
                bg = (
                    ("#292b30" if root.dark else "#fcfdff")
                    if win
                    else ("#342f3d" if root.dark else "#faf9fc")
                )
            elif self.objectName() == "actionbar":
                p.end()
                return
            else:
                bg = (
                    ("#2d3036" if root.dark else "#ffffff")
                    if win
                    else ("#35333e" if root.dark else "#faf9fc")
                )
            p.setBrush(QColor(bg))
            p.setPen(QPen(QColor(132, 137, 156, 40), 1))
            radius = 0 if win else 10
            p.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), radius, radius)
            p.end()
            return
        root.artwork()
        d = root.dark
        pos = self.mapTo(root, QPoint())
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(0.7, 0.7, -0.7, -0.7)
        rad = min(20, r.height() / 2)
        clip = QPainterPath()
        clip.addRoundedRect(r, rad, rad)
        p.setClipPath(clip)
        p.drawPixmap(
            QRect(-pos.x() - 4, -pos.y() - 4, root.width() + 8, root.height() + 8),
            root.frost,
        )
        colors = (
            ("#a5182034", "#a113172c", "#84232045")
            if d
            else ("#a6ffffff", "#8af6f9ff", "#8ffcfaff")
        )
        p.fillPath(clip, fade(0, 0, r.width(), r.height(), *colors))
        if self.hot is not None:
            wash(p, self.hot.x(), self.hot.y(), 100, "#24ffffff" if d else "#4cffffff")
        shine = fade(
            0,
            0,
            r.width(),
            r.height(),
            *(
                ("#88fafaff", "#18ffffff", "#40dddfff")
                if d
                else ("#ffffffff", "#66ffffff", "#cce6eeff")
            ),
        )
        p.strokePath(clip, QPen(shine, 2.1))
        p.end()


def stylesheet(dark):
    fg, muted, accent, base, soft, hover, edge, selected, nav, alt, scroll = (
        (
            "#f5f6ff",
            "#c3cae4",
            "#a8ccff",
            "#202439",
            "rgba(222,232,255,20)",
            "rgba(220,228,255,38)",
            "rgba(234,241,255,48)",
            "#334d84",
            "#284e92",
            "#252c44",
            "#8790b0",
        )
        if dark
        else (
            "#182342",
            "#4c5c7d",
            "#144eaf",
            "#f9fbff",
            "rgba(255,255,255,124)",
            "rgba(255,255,255,196)",
            "rgba(255,255,255,186)",
            "#c7deff",
            "#d0e3ff",
            "#edf3ff",
            "#939db7",
        )
    )
    return (
        """
QWidget {color:%fg;font-size:14px;}
QFrame,QScrollArea,QStackedWidget {border:none;background:transparent}
QDialog,QMessageBox{background:%base}
QFrame#rule{background:%edge}
QPushButton{border:none;border-radius:14px;padding:0 6px;background:transparent;font-weight:500}
QPushButton:hover{background:%hover}
QPushButton:pressed{background:%selected}
QPushButton:checked{background:%selected;color:%accent}
QPushButton:disabled{color:%muted}
QPushButton#primary{background:qlineargradient(x1:0,y1:0,x2:0.65,y2:1,stop:0 #429dff,stop:0.45 #2176fa,stop:1 #4358ea);color:white;border:1px solid rgba(255,255,255,115);border-radius:19px;font-weight:600;padding:0 10px}
QPushButton#primary:hover{background:#3187ff}
QPushButton#primary:pressed{background:#2652db}
QPushButton#soft{background:%soft;border:1px solid %edge;padding:0 10px;font-weight:600;border-radius:15px}
QPushButton#soft:hover{background:%hover}
QPushButton#nav,QPushButton#item{text-align:left;padding-left:13px;font-size:14px;border-radius:17px}
QPushButton#item{font-size:13px;font-weight:400;color:%fg}
QPushButton#nav:checked{background:%nav;color:%accent;font-weight:600;border:1px solid %edge;padding-left:12px}
QPushButton#type{font-size:16px;padding:0}
QPushButton#scheme{border-radius:15px;padding:0}
QPushButton#scheme:checked{background:%base;border:1px solid %edge}
QFrame#segments{background:rgba(78,98,165,33);border:1px solid %edge;border-radius:19px}
QLabel#brand{font-size:23px;font-weight:700;letter-spacing:-.7px;color:%fg}
QLabel#section{font-size:12px;font-weight:600;color:%muted;padding-left:11px}
QLabel#small{font-size:12px;color:%muted}
QLabel#name{font-size:14px;font-weight:600}
QLabel#heading{font-size:24px;font-weight:700;color:%fg}
QLabel#hint{font-size:13px;color:%fg}
QFrame#card{background:%base;border:1px solid %edge;border-radius:14px}
QLineEdit,QComboBox{background:%soft;border:1px solid %edge;border-radius:12px;padding:4px 8px;selection-background-color:#2676f6}
QLineEdit:focus,QComboBox:focus{border:1px solid #5698ff}
QComboBox::drop-down{border:none;width:13px}
QComboBox QAbstractItemView{background:%base;selection-background-color:%selected;selection-color:%fg;border:1px solid %edge}
QMenu{background:%base;color:%fg;border:1px solid %edge;border-radius:12px;padding:6px}
QMenu::item{border-radius:7px;padding:8px 26px 8px 13px}
QMenu::item:selected{background:#2777f5;color:white}
QToolTip{background:#253149;color:white;border:0;padding:4px}
QScrollBar:vertical{background:transparent;width:11px;margin:2px}
QScrollBar:horizontal{background:transparent;height:11px;margin:2px}
QScrollBar::handle{background:%scroll;border-radius:3px;min-height:22px;min-width:22px}
QScrollBar::add-line,QScrollBar::sub-line{width:0;height:0}
QScrollBar::add-page,QScrollBar::sub-page{background:none}
QTableWidget{background:%base;border:1px solid %edge;border-radius:6px;gridline-color:%edge;alternate-background-color:%alt;selection-background-color:%selected;selection-color:%fg}
QHeaderView::section{border:none;background:%selected;color:%fg;padding:5px}
""".replace("%fg", fg)
        .replace("%accent", accent)
        .replace("%muted", muted)
        .replace("%base", base)
        .replace("%soft", soft)
        .replace("%hover", hover)
        .replace("%edge", edge)
        .replace("%nav", nav)
        .replace("%selected", selected)
        .replace("%alt", alt)
        .replace("%scroll", scroll)
    )
