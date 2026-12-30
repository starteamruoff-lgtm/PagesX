# Python · home.py · PySide6 · Windows/Linux
from i18n import tr_text
from pathlib import Path
from PySide6.QtCore import Qt, QRectF, QSize, QRect, QEvent
from PySide6.QtGui import (
    QPainter,
    QPainterPath,
    QPixmap,
    QColor,
    QPen,
    QFont,
    QFontMetrics,
)
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QLabel,
    QAbstractButton,
    QSizePolicy,
    QFrame,
)
from ui import ROOT, button, label, icon
from landscape import Panorama


class Entry(QAbstractButton):
    def __init__(self, key, title, subtitle, callback, shortcut=""):
        super().__init__()
        self.key = key
        self.subtitle = subtitle
        self.shortcut = shortcut
        self.setText(title)
        self.setAccessibleName(title)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setToolTip(title + ("   " + shortcut if shortcut else ""))
        self.clicked.connect(lambda _: callback())
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self.setFixedHeight(94)
        self.setMouseTracking(True)
        self.thumb = None
        if key == "gallery":
            self.thumb = QPixmap(str(ROOT / "aurora.png")).scaled(
                210, 144, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
            )

    def paintEvent(self, event):
        d = self.window().dark
        hover = self.underMouse() or self.hasFocus()
        w, h = self.width(), self.height()
        p = QPainter(self)
        p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        emphasis = self.objectName() == "primary"
        from design import ACCENTS

        border = (
            ACCENTS[self.window().accent][5 if d else 1]
            if hover or emphasis
            else ("#373846" if d else "#e1e2eb")
        )
        p.setPen(QPen(QColor(border), 1.6 if hover else 1))
        p.setBrush(
            QColor(
                ("#303044" if d else "#f0effe")
                if self.isDown()
                else ("#232433" if d else "#ffffff")
            )
        )
        p.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 16, 16)
        p.setPen(Qt.NoPen)
        compact = w < 306
        left = 13 if compact else 20
        size = 38 if compact or h < 82 else 50
        y = (h - size) // 2
        area = QRectF(left, y, size, size)
        key = self.key
        if self.thumb is not None:
            p.save()
            clip = QPainterPath()
            clip.addRoundedRect(area, 10, 10)
            p.setClipPath(clip)
            px = self.thumb
            p.drawPixmap(
                area,
                px,
                QRectF((px.width() - px.height()) * 0.53, 0, px.height(), px.height()),
            )
            p.restore()
        else:
            c, bg = {
                "clock": ("#7350c9", "#eee7ff"),
                "folder": ("#b9632e", "#ffecde"),
                "paper": ("#187986", "#daf4f3"),
            }[key]
            p.setBrush(QColor(c).darker(200) if d else QColor(bg))
            p.drawRoundedRect(area, 12, 12)
            k = 22 if compact else 25
            icon(key, bg if d else c, k).paint(
                p, QRect(left + (size - k) // 2, (h - k) // 2, k, k)
            )
        x = left + size + (10 if compact else 15)
        available = w - x - (12 if compact else 35)

        def text(value, top, bold):
            font = QFont("Inter")
            font.setPixelSize(
                (13 if compact else 15) if bold else (11 if compact else 12)
            )
            font.setWeight(QFont.DemiBold if bold else QFont.Normal)
            p.setFont(font)
            p.setPen(
                QColor(
                    ("#f6f6ff" if d else "#22233b")
                    if bold
                    else ("#b1b2c7" if d else "#6c7087")
                )
            )
            p.drawText(
                QRect(x, top, available, 20),
                Qt.AlignVCenter | Qt.AlignLeft,
                QFontMetrics(font).elidedText(value, Qt.ElideMiddle, available),
            )

        text(self.text().strip(), h // 2 - 21, True)
        text(self.subtitle, h // 2 + 2, False)
        if not compact:
            icon("forward", "#8474ef" if hover else "#9195ad").paint(
                p, QRect(w - 32, h // 2 - 8, 16, 16)
            )
        p.end()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.click()
        else:
            super().keyPressEvent(event)

    def enterEvent(self, e):
        self.update()

    def leaveEvent(self, e):
        self.update()

    def focusInEvent(self, e):
        super().focusInEvent(e)
        self.update()

    def focusOutEvent(self, e):
        super().focusOutEvent(e)
        self.update()


class Home(QWidget):
    def __init__(self, reader, demo):
        super().__init__()
        self.reader = reader
        self.setObjectName("home")
        self.setAttribute(Qt.WA_StyledBackground, True)
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        wrap = QWidget()
        wrap.setMaximumWidth(1450)
        outer.addWidget(wrap)
        self.main = QVBoxLayout(wrap)
        self.main.setSpacing(0)
        self.hero = Panorama()
        self.banner = QVBoxLayout(self.hero)
        self.banner.setSpacing(0)
        self.banner.addStretch(1)
        self.title = label(tr_text("Документы"), "welcome")
        self.banner.addWidget(self.title)
        self.banner.addSpacing(9)
        self.hint = label(tr_text("Перетащите сюда файл .pages или .txt"), "dropHint")
        self.banner.addWidget(self.hint)
        self.banner.addSpacing(29)
        actions = QHBoxLayout()
        actions.setSpacing(11)
        self.open_file = button(
            "folder",
            tr_text("  Открыть файл"),
            reader.choose,
            tr_text("Открыть файл   Ctrl+O"),
            "primary",
        )
        self.create = button(
            "plus",
            tr_text("  Создать"),
            lambda: reader.open(None),
            tr_text("Новый документ   Ctrl+N"),
            "newDoc",
        )
        for b in (self.open_file, self.create):
            b.setIconSize(QSize(21, 21))
            b.setFocusPolicy(Qt.StrongFocus)
            actions.addWidget(b)
        actions.addStretch()
        self.banner.addLayout(actions)
        self.banner.addStretch(1)
        self.main.addWidget(self.hero)
        self.space = QFrame()
        self.main.addWidget(self.space)
        self.main.addWidget(label(tr_text("Быстрый доступ"), "shelf"))
        self.main.addSpacing(12)
        tiles = QHBoxLayout()
        tiles.setSpacing(14)
        self.history = Entry(
            "clock",
            tr_text("История изменений"),
            tr_text("Версии и восстановление"),
            reader.versions,
            "Ctrl+Alt+H",
        )
        self.package = Entry(
            "folder",
            tr_text("Папка .pages"),
            tr_text("Открыть пакет с Mac"),
            reader.choose_package,
            "Ctrl+Alt+O",
        )
        self.demo = Entry(
            "gallery",
            tr_text("Открыть пример"),
            tr_text("Путевые заметки"),
            lambda: reader.open(demo),
        )
        self.tiles = [self.history, self.package, self.demo]
        for b in self.tiles:
            tiles.addWidget(b, 1)
        self.main.addLayout(tiles)
        self.recents = QFrame()
        recent = QVBoxLayout(self.recents)
        recent.setContentsMargins(0, 14, 0, 0)
        recent.setSpacing(7)
        head = QHBoxLayout()
        head.addWidget(label(tr_text("Недавние"), "shelf"))
        head.addStretch()
        self.recent = button(
            "clock",
            tr_text("  Все недавние"),
            reader.recent_menu,
            tr_text("Меню недавних   Ctrl+Shift+O"),
            "link",
        )
        head.addWidget(self.recent)
        recent.addLayout(head)
        self.files = QHBoxLayout()
        self.files.setSpacing(14)
        recent.addLayout(self.files)
        self.main.addWidget(self.recents)
        self.main.addStretch()
        self.bottom = QHBoxLayout()
        self.bottom.setContentsMargins(0, 6, 0, 0)
        self.bottom.addWidget(
            button(
                "shield",
                tr_text("  Файлы хранятся на устройстве"),
                reader.info,
                tr_text("О приложении"),
                "link",
            )
        )
        self.bottom.addStretch()
        self.bottom.addWidget(
            button("", tr_text("Отправить отзыв"), reader.feedback, name="link")
        )
        self.bottom.addSpacing(15)
        self.bottom.addWidget(label("PagesX   /   1.2", "small"))
        self.main.addLayout(self.bottom)
        self.refresh()

    def refresh(self):
        while self.files.count():
            item = self.files.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()
        for value in self.reader.recent[:3]:
            path = Path(value)
            self.recent.show()
            tile = Entry(
                "paper",
                path.name,
                str(path.parent),
                lambda checked=False, path=path: self.reader.open(path),
            )
            tile.setToolTip(str(path))
            tile.setFixedHeight(66)
            self.files.addWidget(tile, 1)
        if len(self.reader.recent) < 3:
            self.files.addStretch(3 - len(self.reader.recent))
        self.recents.setVisible(bool(self.reader.recent))
        self.arrange()

    def arrange(self):
        w, h = self.width(), self.height()
        pad = max(24, min(62, int(w * 0.05)))
        short = h < 640
        compact = w < 990
        self.main.setContentsMargins(pad, 6 if short else 20, pad, 10 if short else 21)
        with_files = bool(self.reader.recent)
        cap = h - (335 if short else 390) if with_files else h - (211 if short else 265)
        self.hero.setFixedHeight(
            max(196, min(cap, 460, round(h * (0.50 if with_files else 0.56))))
        )
        self.space.setFixedHeight(17 if short else 34)
        for tile in self.tiles:
            tile.setFixedHeight(72 if short else 94)
        self.banner.setContentsMargins(30 if compact else 56, 0, 0, 0)
        self.title.setStyleSheet(
            'font-family:"PT Serif";font-size:%dpx;font-weight:700;letter-spacing:-1px;'
            % (39 if compact or short else 55)
        )
        self.hint.setStyleSheet("font-size:%dpx;" % (14 if compact else 16))
        self.open_file.setFixedSize(156 if compact else 182, 42 if short else 48)
        self.create.setFixedSize(116 if compact else 135, 42 if short else 48)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.arrange()

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()
