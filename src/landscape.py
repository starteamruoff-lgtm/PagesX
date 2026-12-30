# Python · landscape.py · PySide6 · Windows / Linux
"""The PagesX landscape is drawn at the target device resolution."""

import math
from random import Random
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import (
    QPainter,
    QPainterPath,
    QPixmap,
    QPen,
    QColor,
    QPolygonF,
    QLinearGradient,
    QRadialGradient,
)
from PySide6.QtWidgets import QFrame


def gradient(x, y, x2, y2, *colors):
    g = QLinearGradient(x, y, x2, y2)
    for i, c in enumerate(colors):
        g.setColorAt(i / (len(colors) - 1), QColor(c))
    return g


def poly(p, brush, *pts):
    p.setBrush(brush)
    p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(*xy) for xy in pts]))


def glow(p, x, y, r, tint):
    c = QColor(tint)
    g = QRadialGradient(x, y, r)
    g.setColorAt(0, c)
    c.setAlpha(0)
    g.setColorAt(1, c)
    p.setBrush(g)
    p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(x, y), r, r)


def mark(p):
    p.setPen(Qt.NoPen)
    p.setBrush(gradient(14, 0, 85, 98, "#9989ff", "#7163ee", "#4936c4"))
    p.drawRoundedRect(QRectF(1, 1, 98, 98), 26, 26)
    poly(p, QColor("#b2adff"), (14, 27), (43, 38), (46, 78), (19, 63))
    poly(p, QColor("#dedbff"), (23, 20), (51, 33), (51, 79), (28, 66))
    poly(p, QColor("#ffffff"), (42, 34), (80, 18), (73, 66), (46, 79))
    p.setPen(QPen(QColor("#6754de"), 4, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(51, 46, 68, 39)
    p.drawLine(51, 56, 62, 52)


def logo(size):
    px = QPixmap(size, size)
    px.fill(Qt.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size / 100, size / 100)
    mark(p)
    p.end()
    return px


def crane(p, x, y, scale):
    p.save()
    p.translate(x, y)
    p.scale(scale, scale)
    p.rotate(-7)

    def face(c, pts):
        poly(
            p,
            gradient(-45, -90, 26, 81, *c) if isinstance(c, tuple) else QColor(c),
            *pts,
        )

    # Far wing, folded tail and chest.
    face(("#ffffff", "#b4c3fd"), [(-28, 15), (60, -112), (39, -4), (14, 30)])
    face(("#dbdcff", "#797eda"), [(60, -112), (38, 21), (9, 20)])
    face("#e6ecff", [(-150, -14), (-6, 13), (4, 43)])
    face("#8a91da", [(-150, -14), (-11, 27), (4, 43)])
    face(("#fefeff", "#b7bffa"), [(-44, 15), (47, 5), (7, 51)])
    face("#9394df", [(-40, 16), (15, 30), (7, 51)])
    # The long pointed neck is folded back at the beak.
    face(("#fafaff", "#dadffe"), [(8, 24), (96, -44), (63, 4), (7, 51)])
    face("#a3a6e8", [(96, -44), (68, 9), (7, 51)])
    face("#f4f3ff", [(96, -44), (124, -20), (88, -30)])
    face("#8d8dd2", [(88, -30), (124, -20), (87, -25)])
    face(("#ffffff", "#eef1ff"), [(-116, -102), (-6, -32), (15, 30), (-43, 11)])
    face(("#f8f9ff", "#b3baf3"), [(-116, -102), (-43, 11), (-60, 10)])
    face(("#ebecff", "#a3adef"), [(-116, -102), (-4, -31), (15, 30)])
    face("#ffffff", [(-116, -102), (-4, -31), (3, -14)])
    face("#d6dcff", [(-60, 10), (-43, 11), (15, 30)])
    p.restore()


def paint_scene(p, w, h, dark, fade=True):
    rng = Random(1703)
    p.setRenderHint(QPainter.Antialiasing)

    def line(a, b, c, width=1):
        p.setPen(QPen(QColor(c), width, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(*a), QPointF(*b))

    sky = (
        ("#1a1b47", "#4b4799", "#ab84c3", "#efaaa6")
        if dark
        else ("#948be7", "#bfb0f8", "#f4cbe0", "#ffe2c4")
    )
    p.fillRect(QRectF(0, 0, w, h), gradient(w * 0.77, 0, w * 0.7, h * 0.76, *sky))
    cx = w * 0.758
    u = min(h / 365, w / 970)
    cy = h * 0.46
    glow(p, cx, cy, 230 * u, "#bdffb68f" if dark else "#e1ffba8d")
    for i in range(120):
        x, y = rng.uniform(0, w), rng.uniform(0, h * 0.54)
        length = rng.uniform(8, 128) * u
        line(
            (x, y),
            (x + length, y - 4 * u),
            "#08ffffff" if dark else "#12fff3ff",
            rng.uniform(0.5, 2),
        )
    for i in range(160 if dark else 44):
        x, y = rng.uniform(w * 0.31, w), rng.uniform(0, h * 0.5)
        r = rng.uniform(0.35, 1.35)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(255, 249, 228, rng.randrange(75, 218)))
        p.drawEllipse(QPointF(x, y), r, r)
        if i % 18 == 0:
            line((x, y - 5), (x, y + 5), "#acffffff", 0.8)
            line((x - 3, y), (x + 3, y), "#acffffff", 0.8)
    p.setBrush(Qt.NoBrush)
    for radius, alpha in [(123, 105), (128, 45), (169, 88)]:
        p.setPen(QPen(QColor(255, 245, 219, alpha), 0.95))
        p.drawEllipse(QPointF(cx, cy), radius * u, radius * u)
    p.setPen(Qt.NoPen)
    p.setBrush(
        gradient(cx, cy - 92 * u, cx, cy + 94 * u, "#fff8cd", "#ffc394", "#ffa79c")
    )
    p.drawEllipse(QPointF(cx, cy), 91 * u, 91 * u)
    for i in range(19):
        x = cx + rng.uniform(-209, 120) * u
        y = cy + rng.uniform(0, 82) * u
        line(
            (x, y),
            (x + rng.uniform(10, 130) * u, y),
            "#58fff1da",
            rng.uniform(0.7, 3.8) * u,
        )
    horizon = h * 0.795
    lake = ("#a892d2", "#454893") if dark else ("#f5cbdb", "#8786d7")
    p.fillRect(
        QRectF(0, horizon - 1, w, h - horizon + 2), gradient(0, horizon, 0, h, *lake)
    )
    for i in range(310):
        x = cx + rng.gauss(0, 54) * u
        y = rng.uniform(horizon, h)
        line(
            (x, y), (x + rng.uniform(2, 34) * u, y), "#60ffe2bd", rng.uniform(0.3, 1.6)
        )

    def ridge(anchors, bottom, top, base, noise, trees=0):
        points = []
        for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
            n = max(1, int((x1 - x0) * w / 2.5))
            for j in range(n):
                t = j / n
                x = (x0 + (x1 - x0) * t) * w
                y = (y0 + (y1 - y0) * t) * h + (
                    math.sin(x / 8) + math.sin(x / 20) + rng.uniform(-1.3, 1.3)
                ) * noise * u
                points.append((x, y))
        points.append((w, anchors[-1][1] * h))
        poly(
            p,
            gradient(0, h * 0.42, 0, bottom * h, top, base),
            *points,
            (w, bottom * h),
            (0, bottom * h),
        )
        if trees:
            for x, y in points:
                if y >= bottom * h - 3 or rng.random() > 0.52:
                    continue
                height = rng.uniform(0.2, 1.3) * trees * u
                for j in range(3):
                    a = y - height * (1 - j * 0.28)
                    b = a + height * 0.56
                    r = height * (0.085 + j * 0.047)
                    poly(p, QColor(base), (x, a), (x - r, b), (x + r, b))

    ridge(
        [
            (0, 0.5),
            (0.34, 0.59),
            (0.46, 0.51),
            (0.50, 0.57),
            (0.54, 0.51),
            (0.56, 0.54),
            (0.61, 0.45),
            (0.66, 0.59),
            (0.71, 0.61),
            (0.74, 0.67),
            (0.81, 0.567),
            (0.84, 0.59),
            (0.91, 0.42),
            (1, 0.54),
        ],
        0.795,
        "#8d75c2" if dark else "#c69dcf",
        "#cd94b6" if dark else "#ffd7c6",
        2.5,
    )
    ridge(
        [
            (0, 0.65),
            (0.38, 0.62),
            (0.51, 0.68),
            (0.56, 0.57),
            (0.62, 0.67),
            (0.66, 0.66),
            (0.72, 0.74),
            (0.755, 0.75),
            (0.8, 0.71),
            (0.87, 0.64),
            (0.93, 0.51),
            (1, 0.47),
        ],
        0.795,
        "#53479c" if dark else "#9787d6",
        "#b480bc" if dark else "#e8b3cf",
        1.3,
    )
    ridge(
        [
            (0, 0.52),
            (0.4, 0.60),
            (0.52, 0.67),
            (0.60, 0.71),
            (0.67, 0.79),
            (0.7, 0.807),
            (0.79, 0.807),
            (0.84, 0.736),
            (0.86, 0.73),
            (0.91, 0.618),
            (1, 0.523),
        ],
        0.806,
        "#453d8d" if dark else "#817cd1",
        "#7969ae" if dark else "#b1a0df",
        1,
    )
    ridge(
        [
            (0, 0.65),
            (0.46, 0.69),
            (0.525, 0.745),
            (0.63, 0.824),
            (0.685, 0.841),
            (0.82, 0.841),
            (0.88, 0.77),
            (0.95, 0.698),
            (1, 0.61),
        ],
        0.841,
        "#272960" if dark else "#5356ac",
        "#514697" if dark else "#8380c8",
        0.7,
        7,
    )
    for i in range(105):
        x, y = rng.uniform(w * 0.35, w), rng.uniform(horizon, h)
        line((x, y), (x + rng.uniform(4, 51), y), "#36fff7fe", 0.8)
    ridge(
        [
            (0, 0.7),
            (0.48, 0.775),
            (0.56, 0.851),
            (0.595, 0.885),
            (0.654, 0.9),
            (0.832, 0.9),
            (0.899, 0.865),
            (0.968, 0.736),
            (1, 0.712),
        ],
        0.9,
        "#141b4a" if dark else "#373a88",
        "#292c65" if dark else "#5656a7",
        0.54,
        16,
    )
    ridge(
        [
            (0, 0.78),
            (0.46, 0.87),
            (0.58, 0.95),
            (0.63, 1.04),
            (0.79, 1.04),
            (0.901, 0.95),
            (0.96, 0.88),
            (1, 0.8),
        ],
        1.2,
        "#101435" if dark else "#2b286e",
        "#161d49" if dark else "#383e86",
        0.53,
        39,
    )
    for tx, ty, sz in [
        (0.57, 0.30, 8),
        (0.55, 0.35, 5),
        (0.595, 0.275, 4),
        (0.93, 0.29, 5),
        (0.942, 0.33, 3),
    ]:
        x, y = tx * w, ty * h
        line(
            (x - sz, y - sz * 0.37),
            (x, y),
            "#9c343665" if not dark else "#bbedebff",
            1.2,
        )
        line(
            (x, y),
            (x + sz * 0.76, y - sz * 0.62),
            "#9c343665" if not dark else "#bbedebff",
            1.2,
        )
    if fade:
        overlay = QLinearGradient(0, 0, w, 0)
        for t, a in [
            (0, 255),
            (0.19, 249),
            (0.35, 221),
            (0.45, 145),
            (0.57, 35),
            (0.68, 0),
        ]:
            c = QColor("#212344" if dark else "#edeaff")
            c.setAlpha(a)
            overlay.setColorAt(t, c)
        p.fillRect(QRectF(0, 0, w, h), overlay)
    crane(p, cx - 18 * u, cy - 4 * u, u * 1.11)


class Panorama(QFrame):
    def __init__(self):
        super().__init__()
        self.cache = None
        self.setObjectName("panorama")

    def paintEvent(self, event):
        dpr = self.devicePixelRatioF()
        key = self.width(), self.height(), self.window().dark, dpr
        if key != self.cache:
            self.pixmap = QPixmap(round(self.width() * dpr), round(self.height() * dpr))
            self.pixmap.setDevicePixelRatio(dpr)
            self.pixmap.fill(Qt.transparent)
            painter = QPainter(self.pixmap)
            painter.setRenderHint(QPainter.Antialiasing)
            path = QPainterPath()
            path.addRoundedRect(QRectF(self.rect()), 24, 24)
            painter.setClipPath(path)
            paint_scene(painter, *key[:3])
            painter.end()
            self.cache = key
        p = QPainter(self)
        p.drawPixmap(0, 0, self.pixmap)
        p.end()
