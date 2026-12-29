# Python · make_demo.py · Python 3.12 · build-time artwork for PagesX
import math, random
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import *
from PySide6.QtCore import *
from pages import Document
from pages.text import utf16_length
from pages.stylesheet import CharacterProperties, RGBColor
from PIL import Image


def gradient(y, h, *colors):
    g = QLinearGradient(0, y, 0, y + h)
    for i, c in enumerate(colors):
        g.setColorAt(i / (len(colors) - 1), QColor(c))
    return QBrush(g)


def art():
    im = QImage(2160, 816, QImage.Format_ARGB32)
    im.fill(0)
    p = QPainter(im)
    p.scale(2, 2)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)

    def rect(x, y, w, h, brush):
        p.fillRect(
            QRectF(x, y, w, h), QColor(brush) if isinstance(brush, str) else brush
        )

    def poly(s, color):
        p.setBrush(QColor(color) if isinstance(color, str) else color)
        p.drawPolygon(QPolygonF([QPointF(*v) for v in s]))

    def circle(x, y, r, color):
        p.setBrush(QColor(color))
        p.drawEllipse(QPointF(x, y), r, r)

    path = QPainterPath()
    path.addRoundedRect(0, 0, 1080, 408, 16, 16)
    p.setClipPath(path)
    rect(0, 0, 1080, 254, gradient(0, 254, "#647ada", "#b9acfa", "#ffc0ad", "#ffdaab"))
    circle(720, 159, 61, "#fff1c8")
    rng = random.Random(23)
    for _ in range(34):
        x = rng.randint(0, 1080)
        y = rng.randint(62, 222)
        w = rng.randint(17, 140)
        poly(
            [(x, y), (x + w * 0.34, y - 2), (x + w, y), (x + w * 0.6, y + 1)],
            "#42fff5da",
        )

    def edge(vertices, rough):
        curve = []
        for (x, y), (u, v) in zip(vertices, vertices[1:]):
            n = max(1, int(math.hypot(u - x, v - y) / 4))
            curve += [
                (x + (u - x) * j / n, y + (v - y) * j / n + rng.uniform(-rough, rough))
                for j in range(n)
            ]
        return curve + [vertices[-1]]

    poly(
        edge(
            [
                (0, 90),
                (102, 100),
                (228, 149),
                (264, 127),
                (335, 164),
                (431, 145),
                (540, 193),
                (579, 180),
                (621, 202),
                (720, 218),
                (855, 160),
                (946, 149),
                (1080, 95),
            ],
            3,
        )
        + [(1080, 270), (0, 270)],
        "#b093c8",
    )
    poly(
        edge(
            [
                (0, 42),
                (79, 81),
                (142, 63),
                (166, 77),
                (184, 73),
                (262, 110),
                (316, 94),
                (350, 123),
                (371, 124),
                (430, 168),
                (471, 171),
                (561, 221),
                (690, 253),
            ],
            3,
        )
        + [(0, 260)],
        gradient(64, 186, "#5256a2", "#9884c3"),
    )
    for ridge in [
        [
            (85, 84),
            (143, 62),
            (167, 78),
            (183, 73),
            (260, 111),
            (206, 95),
            (220, 107),
            (173, 88),
            (157, 95),
            (160, 86),
            (147, 83),
            (126, 96),
            (136, 81),
        ],
        [(270, 110), (316, 94), (362, 133), (310, 109), (314, 117), (301, 110)],
    ]:
        poly(edge(ridge, 2), "#ffd7cf")
    poly(
        edge(
            [
                (0, 91),
                (40, 104),
                (130, 124),
                (157, 142),
                (208, 147),
                (329, 187),
                (388, 214),
                (505, 251),
            ],
            3,
        )
        + [(0, 265)],
        "#4c559a",
    )
    poly(
        edge(
            [
                (770, 251),
                (817, 213),
                (868, 197),
                (939, 140),
                (972, 146),
                (1036, 101),
                (1080, 89),
            ],
            3,
        )
        + [(1080, 260)],
        "#776ab2",
    )
    poly(
        edge([(790, 250), (891, 216), (945, 186), (992, 166), (1080, 160)], 2)
        + [(1080, 266)],
        "#514e94",
    )
    rect(
        0,
        249,
        1080,
        159,
        gradient(249, 159, "#e6bace", "#9e9bd7", "#5376bc", "#2858a1"),
    )
    for _ in range(700):
        y = rng.randint(250, 407)
        x = rng.randint(0, 1080)
        rect(
            x,
            y,
            rng.randint(3, 60),
            rng.uniform(0.4, 2),
            "#36f9d1e4" if x < 620 or x > 790 else "#83ffe3be",
        )
    for _ in range(90):
        x = rng.gauss(720, 28)
        y = rng.randint(249, 342)
        rect(x, y, rng.randint(6, 43), rng.uniform(0.6, 2.4), "#aaffdfac")
    poly(
        edge(
            [
                (0, 130),
                (75, 159),
                (84, 174),
                (138, 179),
                (188, 222),
                (240, 228),
                (288, 252),
                (411, 270),
            ],
            2,
        )
        + [(0, 270)],
        "#323d7e",
    )
    poly(
        edge(
            [
                (0, 188),
                (90, 224),
                (130, 235),
                (151, 257),
                (218, 264),
                (251, 286),
                (319, 298),
            ],
            3,
        )
        + [(0, 300)],
        "#253363",
    )
    poly(
        edge(
            [
                (473, 408),
                (521, 367),
                (590, 356),
                (623, 331),
                (720, 316),
                (784, 284),
                (817, 280),
                (850, 248),
                (953, 234),
                (1012, 218),
                (1080, 189),
            ],
            3,
        )
        + [(1080, 408)],
        "#202958",
    )
    poly(
        edge(
            [
                (623, 333),
                (720, 316),
                (784, 284),
                (817, 280),
                (850, 248),
                (953, 234),
                (1012, 218),
                (1080, 189),
            ],
            1,
        )
        + [(1080, 229), (959, 271), (858, 275), (821, 299), (799, 299), (717, 332)],
        "#584585",
    )
    poly([(846, 252), (854, 178), (872, 178), (881, 248)], "#fff0d6")
    poly([(868, 179), (872, 178), (881, 248), (870, 249)], "#d099a9")
    rect(851, 171, 24, 8, "#312958")
    rect(854, 156, 18, 15, "#312958")
    rect(856, 159, 13, 10, "#ffe68b")
    rect(861, 137, 2, 17, "#312958")
    poly([(850, 156), (863, 145), (876, 156)], "#342554")
    for y in [190, 213, 236]:
        rect(860, y, 4, 8, "#443765")
    rect(880, 225, 38, 19, "#ffdea7")
    poly([(875, 225), (886, 214), (912, 214), (922, 225)], "#963c52")
    for x in [887, 900, 909]:
        rect(x, 231, 4, 8, "#54385c")
    for x, y, size in [(512, 92, 17), (549, 80, 10), (478, 113, 9), (532, 120, 7)]:
        path = QPainterPath(QPointF(x - size, y - 4))
        path.quadTo(x - 3, y - 3, x, y + 3)
        path.quadTo(x + 2, y - 3, x + size, y - 5)
        p.setPen(QPen(QColor("#333261"), 1.8))
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)
    p.end()
    im.save("coast.png")


def logo():
    im = QImage(512, 512, QImage.Format_ARGB32)
    im.fill(0)
    p = QPainter(im)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(gradient(0, 512, "#63cdff", "#2380ff", "#4045dd"))
    p.drawRoundedRect(8, 8, 496, 496, 116, 116)
    p.translate(256, 257)
    p.rotate(-9)
    p.setBrush(QColor("#b1d6ff"))
    p.drawRoundedRect(-144, -139, 239, 297, 29, 29)
    p.rotate(17)
    p.setBrush(Qt.white)
    p.drawRoundedRect(-96, -156, 232, 290, 26, 26)
    p.setPen(QPen(QColor("#4585fb"), 15, Qt.SolidLine, Qt.RoundCap))
    for k in range(3):
        p.drawLine(-51, -92 + k * 37, 91 - k * 19, -92 + k * 37)
    p.setPen(QPen(QColor("#2e63ed"), 23, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(-33, 23, 49, 93)
    p.drawLine(49, 23, -33, 93)
    p.end()
    im.save("icon.png")
    Image.open("icon.png").save(
        "icon.ico",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )


def demo():
    d = Document()

    def line(s, size=12, color="30394C", bold=False, italic=False):
        start = utf16_length(d._text)
        if start:
            d._replace_text(start, start, "\n")
            start += 1
        d._replace_text(start, start, s)
        if s:
            d._apply_properties(
                start,
                start + utf16_length(s),
                CharacterProperties(
                    font_size=size,
                    color=RGBColor(*bytes.fromhex(color)),
                    bold=bold,
                    italic=italic,
                ),
            )

    line("П У Т Е В Ы Е   З А М Е Т К И      /      0 1", 9, "3869DE", True)
    line("На краю Исландии", 30, "152340", True)
    line("Южный берег  ·  63°25′ с. ш.  ·  Сентябрь", 11, "768198")
    from pages.api import append_attachment_run
    from pages.pictures import _set_logical_size
    from pages.text import add_object_reference

    n = utf16_length(d._text)
    d._replace_text(n, n, "\n\ufffc")
    append_attachment_run(d._storage, n + 1, 44986690)
    add_object_reference(d._storage.info, 44986690)
    d.inline_shapes[0].replace("coast.png")
    _set_logical_size(d._package.objects()[44986547].message, 456, 172)
    line("Маяк у мыса Дирхоулаэй. Вечер первого дня.", 10, "72819B", False, True)
    line("Дорога к океану", 18, "16233B", True)
    line(
        "С кольцевой дороги маяк кажется белой точкой. Мы сворачиваем к морю, и через десять минут асфальт кончается. Под колёсами шуршит чёрный гравий. Ветер с Атлантики прижимает траву к земле."
    )
    line(
        "За последним поворотом открывается берег. Здесь хорошо видно, как волна за волной рисует на чёрном песке тонкую белую линию."
    )
    line("Утро в Вике", 18, "16233B", True)
    line(
        "К рассвету дождь стих. На столе у окна остывает кофе, а на карте уже отмечен следующий отрезок пути."
    )
    line("Маршрут на два дня", 16, "16233B", True)
    line("День 1     Рейкьявик   /   Дирхоулаэй   /   Вик")
    line("День 2     Вик   /   Скоугафосс   /   Сельяландсфосс")
    d.save("Iceland.pages")


if __name__ == "__main__":
    app = QApplication([])
    art()
    logo()
    demo()
