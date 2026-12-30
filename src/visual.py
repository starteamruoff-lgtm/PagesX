# Python · visual.py · Qt 6.8 · Windows and Linux
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPixmap, QColor, QLinearGradient, QPen
from landscape import paint_scene


def draw_side(side):
    w, h = side.width(), side.height()
    night = side.window().dark
    mac = side.window().design == "macos"
    p = QPainter(side)
    p.setRenderHint(QPainter.Antialiasing)
    shape = QPainterPath()
    shape.addRoundedRect(QRectF(0, 0, w, h), 18 if mac else 0, 18 if mac else 0)
    p.setClipPath(shape)
    rail = "#222333" if night else "#f7f7fc"
    p.fillRect(side.rect(), QColor(rail))
    if not side.window().panel_art:
        p.end()
        return
    band = min(235, max(100, h - 540))
    key = night, band, w, side.devicePixelRatioF()
    if getattr(side, "cache_key", None) != key:
        side.cache_key = key
        sf = side.devicePixelRatioF()
        side.art = QPixmap(round(620 * sf), round(band * sf))
        side.art.setDevicePixelRatio(sf)
        paint = QPainter(side.art)
        paint_scene(paint, 620, band, night, False)
        paint.end()
    p.setOpacity(0.47 if night else 0.43)
    p.drawPixmap(-333, h - band, side.art)
    p.setOpacity(1)
    g = QLinearGradient(0, h - band, 0, h)
    for pos, a in [
        (0, 255),
        (0.23, 210),
        (0.59, 90),
        (0.74, 114),
        (0.92, 222),
        (1, 255),
    ]:
        c = QColor(rail)
        c.setAlpha(a)
        g.setColorAt(pos, c)
    p.fillRect(QRectF(0, h - band, w, band), g)
    p.setPen(QPen(QColor("#373747" if night else "#e2e2ed"), 1))
    p.drawLine(w - 1, 0, w - 1, h)
    p.end()


def polish(dark, design, accent_key):
    base, text, badge, muted, edge, home, selected, subtle, active = (
        (
            "#1d1e2a",
            "#f1f0fc",
            "#2c2d40",
            "#b7bad0",
            "#38394b",
            "#181923",
            "#39335c",
            "#292a38",
            "#c6bdff",
        )
        if dark
        else (
            "#ffffff",
            "#212438",
            "#f0f1f8",
            "#62667f",
            "#e4e6f0",
            "#f8f9fd",
            "#e9e6ff",
            "#f6f6fb",
            "#5544bc",
        )
    )
    from design import ACCENTS

    _, accent, act, tint, shade, light = ACCENTS[accent_key]
    selected = shade if dark else tint
    active = light if dark else act
    hover = QColor(accent).lighter(112).name()
    pressed = QColor(accent).darker(120).name()
    rules = """
    QWidget {font-family:"Inter";font-size:14px;color:@text}
    QLabel {background:transparent}
    QProgressBar#readingProgress {background:@badge;border:none}\n    QProgressBar#readingProgress::chunk {background:@accent}\n    QFrame#header {background:@base;border-radius:0px}
    QFrame#header[welcome="true"], QWidget#home {background:@home}
    QLabel#welcome {color:@text}
    QLabel#dropHint {color:@muted}
    QLabel#shelf {font-size:20px;letter-spacing:-.4px;font-weight:650;color:@text}
    QLabel#small {font-size:12px;color:@muted}
    QLabel#heading {font-size:24px;letter-spacing:-.4px;font-weight:650}
    QLabel#name {font-size:15px;font-weight:600;color:@text}
    QLabel#badge {font-size:11px;color:@active;background:@selected;padding:0 9px;border-radius:7px;font-weight:500}
    QFrame#rule {background:@edge}
    QPushButton {border:none;border-radius:9px;color:@text;background:transparent;font-weight:500}
    QPushButton:hover {background:@badge}
    QPushButton:pressed {background:@selected}
    QPushButton:disabled {color:@muted}
    QPushButton#wordmark {font-size:21px;font-weight:700;letter-spacing:-.65px;padding-left:4px;padding-right:6px;color:@text;text-align:left;background:transparent}
    QPushButton#wordmark:hover {color:@active}
    QFrame#side QLabel#section {color:@muted;font-size:11px;letter-spacing:1.15px;font-weight:600}
    QFrame#side QPushButton#nav {font-size:14px;padding-left:11px;text-align:left;color:@text;font-weight:500;border-radius:10px}
    QFrame#side QPushButton#nav:hover {background:@badge}
    QFrame#side QPushButton#nav:checked {background:@selected;color:@active;border:none;font-weight:600}
    QPushButton#primary, QFrame#side QPushButton#primary {background:@accent;color:white;font-weight:600;padding:0 12px;border-radius:11px}
    QPushButton#primary:hover,QFrame#side QPushButton#primary:hover {background:@hover}
    QPushButton#primary:pressed,QFrame#side QPushButton#primary:pressed {background:@pressed}
    QPushButton#newDoc {background:@base;color:@text;font-weight:600;border:1px solid @edge;border-radius:11px}
    QPushButton#newDoc:hover {border-color:#9784ed;background:@subtle}
    QPushButton#link {background:transparent;color:@muted;font-size:13px;border-radius:8px;padding:0 9px}
    QPushButton#link:hover {color:@active;background:@badge}
    QPushButton#soft {background:@badge;color:@text;border:none;font-weight:500;padding:0 10px;border-radius:9px}
    QPushButton#soft:hover {color:@active;background:@selected}
    QPushButton#cmd {background:@base;color:@muted;border:1px solid @edge;border-radius:9px;padding:0 12px;font-size:13px}
    QPushButton#cmd:hover {border-color:#9784ed}
    QPushButton:focus {border:1px solid #9687ed}
    QListWidget#outline {background:transparent;border:none;outline:none;color:@muted;font-size:13px}
    QListWidget#outline::item {border-radius:8px;height:34px;padding-left:11px;padding-right:4px}
    QListWidget#outline::item:selected {color:@active;background:@selected;font-weight:600}
    QListWidget#outline::item:hover {background:@badge}
    QListWidget#outline::item:disabled {color:@muted}
    QComboBox,QLineEdit {border:1px solid @edge;background:@subtle;border-radius:8px;color:@text;padding:5px 9px;selection-background-color:@accent;selection-color:white}
    QComboBox:focus,QLineEdit:focus {border-color:#9888ff}
    QComboBox::drop-down {width:23px;border:none}
    QComboBox QAbstractItemView {background:@base;selection-background-color:@selected;selection-color:@active;border:1px solid @edge}
    QFrame#tools QComboBox {font-size:13px}
    QFrame#tools QPushButton#type {font-size:15px}
    QFrame#tools QPushButton:checked {color:@active;background:@selected}
    QFrame#tools QPushButton {border-radius:7px}
    QFrame#card {background:@base;border:1px solid @edge;border-radius:14px}
    QDialog,QMessageBox {background:@base;color:@text}
    QDialog#commands QListWidget {background:transparent;border:none;outline:none}
    QDialog#commands QListWidget::item {height:42px;border-radius:8px;padding-left:12px;color:@text}
    QDialog#commands QListWidget::item:selected {background:@selected;color:@active}
    QDialog#commands QListWidget::item:hover {background:@badge}
    QDialog#commands QLineEdit {font-size:16px;padding:0 14px}
    QDialog#versions QCheckBox {color:@text;font-size:13px}
    QDialog#versions QComboBox#versionsBox {background:@badge;padding:6px 12px;font-weight:600}
    QDialog#versions QPlainTextEdit {background:@subtle;color:@text;padding:14px;border:1px solid @edge;border-radius:10px;font-size:14px}
    QDialog#versions QListWidget {outline:none;border:none;background:transparent;color:@muted;font-size:13px}
    QDialog#versions QListWidget::item {border-radius:9px;padding:11px 9px}
    QDialog#versions QListWidget::item:hover {background:@badge;color:@text}
    QDialog#versions QListWidget::item:selected {background:@selected;color:@active}
    QDialog#versions QPushButton:disabled {background:@badge;color:@muted}
    QMenu {background:@base;color:@text;border:1px solid @edge;padding:6px;border-radius:10px}
    QMenu::item {padding:8px 17px;border-radius:6px}
    QMenu::item:selected {background:@selected;color:@active}
    QToolTip {color:@text;background:@base;border:1px solid @edge;padding:5px}
    """
    palette = locals()
    for key in [
        "base",
        "text",
        "badge",
        "muted",
        "edge",
        "home",
        "selected",
        "subtle",
        "accent",
        "active",
        "hover",
        "pressed",
    ]:
        rules = rules.replace("@" + key, palette[key])
    return rules
