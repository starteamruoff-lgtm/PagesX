# Python · visual.py · Qt 6.8 · Windows and Linux
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QPainterPath, QPixmap, QColor, QLinearGradient
from pathlib import Path


def draw_side(side):
    w, h = side.width(), side.height()
    design = getattr(side.window(), "design", "windows")
    p = QPainter(side)
    p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
    rect = QRectF(0, 0, w, h)
    clip = QPainterPath()
    radius = {"macos": 19, "linux": 12, "windows": 0}[design]
    clip.addRoundedRect(rect, radius, radius)
    p.setClipPath(clip)
    p.fillRect(rect, QColor("#101d32"))
    height = min(365, max(180, h - 500))
    if not hasattr(side, "landscape"):
        side.landscape = QPixmap(
            str(Path(__file__).resolve().parent / "assets" / "aurora.png")
        )
    im = side.landscape
    if not im.isNull():
        src_width = im.height() * w / height
        area = QRectF(0, h - height, w, height)
        p.drawPixmap(
            area, im, QRectF((im.width() - src_width) * 0.64, 0, src_width, im.height())
        )
        g = QLinearGradient(0, h - height, 0, h)
        for t, alpha in [
            (0, 255),
            (0.24, 190),
            (0.56, 45),
            (0.74, 74),
            (0.94, 222),
            (1, 249),
        ]:
            g.setColorAt(t, QColor(16, 29, 50, alpha))
        p.fillRect(area, g)
    if design == "macos":
        p.strokePath(clip, QColor(255, 255, 255, 80))
    p.end()


def polish(dark, design):
    base = "#192333" if dark else "#ffffff"
    text = "#e5eeff" if dark else "#18263c"
    badge = "#293b52" if dark else "#edf2fc"
    muted = "#bfcee2" if dark else "#657898"
    accent = "#744adc" if design == "linux" else "#3764ec"
    return (
        """
    QLabel#welcome{font-size:48px;color:@text;letter-spacing:-2px;font-weight:700}
    QLabel#dropHint{color:@muted;font-size:16px}
    QPushButton#newDoc{background:@badge;color:@text;border-radius:10px;font-weight:600}
    QPushButton#newDoc:hover,QPushButton#link:hover{background:@badge;border:1px solid #8eafff}
    QPushButton#link{color:@muted;border:1px solid transparent;padding:0 12px;font-size:13px;border-radius:9px}
    QWidget#home QPushButton:focus{border:2px solid #80adff}
    QWidget{font-family:"Inter";font-size:14px}
    QFrame#header {background:@base;border-radius:0px}
    QFrame#side QLabel#brand{color:#ffffff;font-size:22px;font-weight:700}
    QFrame#side QLabel#section{color:#9baecc;font-size:11px;font-weight:600;letter-spacing:1px}
    QFrame#side QPushButton{color:#e0eafa}
    QFrame#side QPushButton#soft{background:transparent;border:none}
    QFrame#side QPushButton:hover,QFrame#side QPushButton#nav:hover:!checked,QFrame#side QPushButton#soft:hover{background:#263e5f;border-radius:9px}
    QFrame#side QPushButton#nav{border-radius:9px;font-weight:500;padding-left:13px;text-align:left}
    QFrame#side QPushButton#nav:checked{background:#263e5f;color:white;border:none;padding-left:13px;font-weight:600}
    QFrame#side QFrame#rule{background:#30425a}
    QFrame#side QPushButton#primary,QPushButton#primary{background:@accent;color:white;font-weight:600;border-radius:10px;border:none;padding:0 10px}
    QFrame#side QPushButton#primary:hover,QPushButton#primary:hover{background:#5783ff;border-radius:10px}
    QPushButton#primary:pressed{background:#2a49af}
    QListWidget#outline{border:none;background:transparent;color:#dae6fa;font-size:13px;outline:none}
    QListWidget#outline::item{height:34px;padding-left:11px;padding-right:4px;border:none;border-radius:8px}
    QListWidget#outline::item:selected{color:#a7d1ff;font-weight:600;background:#1a3352}
    QListWidget#outline::item:hover{background:rgba(93,143,212,42)}
    QListWidget#outline::item:disabled{color:#adc0d6}
    QLabel#badge{padding:4px 8px;color:@muted;background:@badge;font-size:12px;border-radius:6px}
    QDialog#versions {background:@base;color:@text}
    QDialog#versions QCheckBox{color:@text;font-size:13px}
    QDialog#versions QComboBox#versionsBox{color:@text;background:@badge;padding:6px 12px;border-radius:8px;font-weight:600}
    QDialog#versions QPlainTextEdit {background:@badge;color:@text;padding:12px;border:none;border-radius:10px;font-size:14px}
    QDialog#versions QListWidget{outline:none;border:none;background:transparent;color:@muted;font-size:13px}
    QDialog#versions QListWidget::item{border-radius:8px;padding:11px 9px}
    QDialog#versions QListWidget::item:hover{background:@badge;color:@text}
    QDialog#versions QListWidget::item:selected{background:@accent;color:white}
    QDialog#versions QPushButton:disabled{background:@badge;color:@muted}
    QLabel#name{color:@text;font-size:15px;font-weight:600}
    QLabel#small{font-size:12px}
    QComboBox{font-size:13px;background:transparent;border:0;padding:5px 8px;color:@text}
    QComboBox:hover{background:@badge}
    QComboBox::drop-down{width:24px;border:0}
    QFrame#tools QPushButton{border-radius:6px}
    QFrame#tools QPushButton#type{font-size:15px}
    QFrame#tools QPushButton:checked{background:@badge;color:#4384fc}
    QFrame#tools QPushButton:disabled{color:@muted}
    """.replace("@base", base)
        .replace("@text", text)
        .replace("@badge", badge)
        .replace("@muted", muted)
        .replace("@accent", accent)
    )
