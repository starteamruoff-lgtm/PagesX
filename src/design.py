# Python · design.py · PySide6 · Windows / Linux
from i18n import tr_text
import sys
from PySide6.QtCore import Qt, QRectF, QPointF
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPen,
    QLinearGradient,
    QKeySequence,
    QShortcut,
)
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QPushButton,
    QCheckBox,
    QButtonGroup,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QAbstractButton,
    QSizePolicy,
    QFrame,
)
from ui import button, box, label, icon
from PySide6.QtWidgets import QApplication

STYLES = {"windows": "Windows", "linux": "Linux", "macos": "macOS"}
DEFAULT = (
    "windows"
    if sys.platform == "win32"
    else "macos"
    if sys.platform == "darwin"
    else "linux"
)


ACCENTS = {
    "iris": ("Ирис", "#6454dc", "#5743bf", "#e9e6ff", "#39335c", "#c6bdff"),
    "ocean": ("Океан", "#2463c4", "#154ea7", "#e0ecff", "#263962", "#aacaff"),
    "jade": ("Нефрит", "#07786e", "#046a63", "#d7f3ed", "#13463f", "#89e0cc"),
    "coral": ("Коралл", "#b64758", "#a4394b", "#ffe3e5", "#59313e", "#ffb5c3"),
    "ink": ("Графит", "#42475d", "#353b54", "#e5e7ee", "#3a4052", "#d5d9f3"),
}


class Swatch(QAbstractButton):
    def __init__(self, key):
        super().__init__()
        self.key = key
        self.setCheckable(True)
        self.setToolTip(tr_text(ACCENTS[key][0]))
        self.setAccessibleName(self.toolTip())
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(38, 38)

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        tint = QColor(ACCENTS[self.key][1])
        p.setPen(Qt.NoPen)
        p.setBrush(tint)
        p.drawEllipse(QPointF(19, 19), 13, 13)
        if self.isChecked():
            p.setPen(QPen(QColor("white"), 2.2, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(13, 19, 17, 23)
            p.drawLine(17, 23, 25, 15)
        if self.hasFocus() or self.isChecked():
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(tint, 1.8))
            p.drawEllipse(QPointF(19, 19), 16.7, 16.7)
        p.end()


class Sample(QAbstractButton):
    """Small vector preview of the layout, with actual control positions."""

    def __init__(self, key):
        super().__init__()
        self.key = key
        self.setText(STYLES[key])
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(160, 131)
        self.setAccessibleName(self.text())

    def paintEvent(self, event):
        d = self.window().sample_dark
        mac = self.key == "macos"
        win = self.key == "windows"
        accent = ACCENTS[self.window().sample_accent][5 if d else 1]
        fg = "#eff4ff" if d else "#19233b"
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        def panel(x, y, w, h, r, c):
            p.setPen(Qt.NoPen)
            p.setBrush(c if isinstance(c, QLinearGradient) else QColor(c))
            p.drawRoundedRect(QRectF(x, y, w, h), r, r)

        grad = QLinearGradient(0, 0, 160, 103)
        for t, c in enumerate(
            ("#c3dffe", "#debafa")
            if mac
            else ("#d5e9ff", "#bbd6fa")
            if win
            else ("#f0d7e9", "#d9c8fd")
        ):
            grad.setColorAt(t, QColor(c))
        panel(2, 2, 156, 98, 12, grad)
        radius = 3 if win else 8
        panel(15, 14, 130, 78, radius, "#273147" if d else "#f9fbff")
        panel(17, 29, 126, 60, radius, "#161d2e" if d else "#e1e9fa")
        panel(17, 29, 35, 60, radius, "#344662" if d else "#f1f6fc")
        panel(20, 35, 28, 8, 2, ACCENTS[self.window().sample_accent][1])
        for y in range(49, 70, 7):
            panel(21, y, 20, 2, 1, "#98aacc")
        panel(66, 35, 61, 51, 3, "#445067" if d else "white")
        panel(72, 41, 29, 3, 1, "#8c9fc1")
        panel(72, 48, 49, 21, 2, grad)
        for y in (73, 78):
            panel(72, y, 43, 2, 1, "#98aacc")
        if mac:
            for j, color in enumerate(("#fe625c", "#ffbd48", "#2bc747")):
                panel(20 + j * 8, 19, 5, 5, 2.5, color)
        else:
            if not win:
                for x in [112, 124, 136]:
                    panel(x - 4.5, 17, 9, 9, 4.5, "#a4abc9")
            p.setPen(QPen(QColor(fg), 1))
            p.drawLine(110, 22, 114, 22)
            p.drawRect(122, 19, 4, 4)
            p.drawLine(134, 19, 138, 23)
            p.drawLine(138, 19, 134, 23)
        if self.isChecked() or self.hasFocus() or self.underMouse():
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(accent), 2.6 if self.isChecked() else 1))
            p.drawRoundedRect(QRectF(1.5, 1.5, 157, 99), 12, 12)
        p.setPen(QColor(accent if self.isChecked() else fg))
        font = p.font()
        font.setBold(self.isChecked())
        p.setFont(font)
        p.drawText(QRectF(0, 102, 160, 27), Qt.AlignCenter, self.text())
        p.end()


class Preferences(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.night = self.sample_dark = window.dark
        self.sample_accent = window.accent
        self.setWindowTitle(tr_text("Настройки PagesX"))
        self.setWindowFlag(Qt.WindowContextHelpButtonHint, False)
        self.setModal(True)
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(26, 23, 26, 22)
        layout.addWidget(label(tr_text("Оформление"), "heading"))
        layout.addWidget(label(tr_text("Расположение кнопок окна"), "muted"))
        self.designs = QButtonGroup(self)
        samples = QHBoxLayout()
        samples.setSpacing(14)
        for name in STYLES:
            sample = Sample(name)
            self.designs.addButton(sample)
            samples.addWidget(sample)
            sample.setChecked(window.design == name)
        layout.addLayout(samples)
        self.hint = label("", "muted")
        layout.addWidget(self.hint)
        self.designs.buttonClicked.connect(self.describe)
        self.describe()
        layout.addSpacing(6)
        layout.addWidget(label(tr_text("Цветовая тема"), "legend"))
        choices = QHBoxLayout()
        choices.setSpacing(8)
        self.themes = QButtonGroup(self)
        for name, text in (
            ("light", tr_text("Светлая")),
            ("auto", tr_text("Как в системе")),
            ("dark", tr_text("Тёмная")),
        ):
            b = QPushButton(
                icon(name, "#afa4ff" if self.night else "#565873"), "  " + text
            )
            b.setProperty("value", name)
            b.setCheckable(True)
            b.setAutoDefault(False)
            b.setFixedHeight(38)
            self.themes.addButton(b)
            choices.addWidget(b, 1)
            b.setChecked(name == window.choice)
        layout.addLayout(choices)
        self.themes.buttonClicked.connect(self.sample_changed)
        layout.addSpacing(6)
        accents = QHBoxLayout()
        accents.addWidget(label(tr_text("Цвет акцента"), "legend"))
        accents.addStretch()
        self.accents = QButtonGroup(self)
        for key in ACCENTS:
            swatch = Swatch(key)
            self.accents.addButton(swatch)
            swatch.setChecked(window.accent == key)
            accents.addWidget(swatch)
        self.accents.buttonClicked.connect(self.sample_changed)
        layout.addLayout(accents)
        from i18n import language

        lang = QHBoxLayout()
        lang.addWidget(label(tr_text("Язык интерфейса"), "legend"))
        lang.addStretch()
        self.languages = QButtonGroup(self)
        for code, caption in (("en", "English"), ("ru", "Русский")):
            option = QPushButton(caption)
            option.setCheckable(True)
            option.setAutoDefault(False)
            option.setProperty("code", code)
            option.setChecked(language() == code)
            self.languages.addButton(option)
            lang.addWidget(option)
        layout.addLayout(lang)
        self.panel_art = QCheckBox(tr_text("Пейзаж на боковой панели"))
        self.panel_art.setChecked(window.panel_art)
        layout.addWidget(self.panel_art)
        self.paper = QCheckBox(tr_text("Оставлять бумагу белой в тёмной теме"))
        self.paper.setChecked(window.white_sheet)
        layout.addWidget(self.paper)
        layout.addSpacing(10)
        footer = QHBoxLayout()
        layout.addLayout(footer)
        reset = QPushButton(tr_text("По умолчанию"))
        reset.clicked.connect(self.reset)
        reset.setAutoDefault(False)
        footer.addWidget(reset)
        footer.addStretch()
        for text, cb in (
            (tr_text("Отмена"), self.reject),
            (tr_text("Готово"), self.accept),
        ):
            b = QPushButton(text)
            b.clicked.connect(cb)
            b.setFixedSize(98, 36)
            footer.addWidget(b)
            if text == tr_text("Готово"):
                b.setDefault(True)
                b.setObjectName("apply")

        self.sample_changed()

    def sample_changed(self, *args):
        mode = self.themes.checkedButton().property("value")
        self.sample_dark = mode == "dark" or (
            mode == "auto"
            and QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
        )
        self.sample_accent = self.accents.checkedButton().key
        for button_ in self.designs.buttons():
            button_.update()
        fg, sub, bg, fill = (
            ("#f2f1ff", "#b5b6d4", "#1e1f2c", "#2b2d42")
            if self.night
            else ("#222238", "#65657f", "#fafafe", "#eef0f7")
        )
        _, accent, active, tint, shade, light = ACCENTS[self.sample_accent]
        self.setStyleSheet(
            """
            QDialog {background:%bg}
            QLabel,QCheckBox {color:%fg}
            QLabel#muted {color:%sub;font-size:13px}
            QLabel#legend {font-size:15px;font-weight:600}
            QPushButton {border-radius:10px;background:%fill;color:%fg;padding:6px 12px}
            QPushButton:checked {background:%selected;color:%active;border:1px solid %active;font-weight:600}
            QPushButton:hover {border:1px solid %active}
            QPushButton#apply {background:%accent;color:white;font-weight:600}
            QCheckBox::indicator {width:17px;height:17px}
            """.replace("%bg", bg)
            .replace("%fg", fg)
            .replace("%fill", fill)
            .replace("%sub", sub)
            .replace("%selected", shade if self.night else tint)
            .replace("%active", light if self.night else active)
            .replace("%accent", accent)
        )

    def describe(self):
        self.hint.setText(
            {
                "windows": tr_text("Системная рамка Windows и кнопки окна справа."),
                "linux": tr_text("Круглые кнопки справа и оформление в стиле GNOME."),
                "macos": tr_text("Цветные кнопки слева и полупрозрачные панели."),
            }[self.designs.checkedButton().key]
        )

    def reset(self):
        self.designs.buttons()[list(STYLES).index(DEFAULT)].setChecked(True)
        self.themes.buttons()[1].setChecked(True)
        self.paper.setChecked(False)
        self.accents.buttons()[0].setChecked(True)
        self.panel_art.setChecked(True)
        from PySide6.QtCore import QLocale

        self.languages.buttons()[
            int(QLocale.system().language() == QLocale.Russian)
        ].setChecked(True)
        self.describe()
        self.sample_changed()


class Caption(QAbstractButton):
    def __init__(self, action, cb, tip):
        super().__init__()
        self.action = action
        self.setToolTip(tip)
        self.setAccessibleName(tip)
        self.setFocusPolicy(Qt.NoFocus)
        self.clicked.connect(cb)

    def paintEvent(self, e):
        w = self.window()
        d = w.dark
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.translate(self.width() / 2, self.height() / 2)
        hot = self.underMouse() or self.isDown()
        fg = "#eef1f7" if d else "#202432"
        if w.design == "linux":
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(144, 144, 153, 95 if hot else 45))
            p.drawEllipse(QPointF(0, 0), 13, 13)
        elif hot:
            if self.action == "close":
                fg = "#ffffff"
            p.fillRect(
                -23,
                -17,
                46,
                34,
                QColor("#c42b1c")
                if self.action == "close"
                else QColor(128, 128, 128, 55),
            )
        p.setPen(QPen(QColor(fg), 1.5 if w.design == "linux" else 1))
        if self.action == "min":
            p.drawLine(-5, 0, 5, 0)
        elif self.action == "close":
            p.drawLine(-4, -4, 4, 4)
            p.drawLine(-4, 4, 4, -4)
        elif w.isMaximized():
            p.drawRect(-5, -2, 7, 7)
            p.drawPolyline(
                [
                    QPointF(-2, -3),
                    QPointF(-2, -5),
                    QPointF(5, -5),
                    QPointF(5, 2),
                    QPointF(3, 2),
                ]
            )
        else:
            p.drawRect(-4, -4, 8, 8)
        p.end()

    def enterEvent(self, e):
        self.update()

    def leaveEvent(self, e):
        self.update()


def layout_css(design, dark):
    if design == "macos":
        return ""
    win = design == "windows"
    accent = (
        ("#62b8ff" if dark else "#0067b9")
        if win
        else ("#c5a6ff" if dark else "#7041c3")
    )
    hover = "rgba(136,150,182,32)"
    selected = (
        ("#233b51" if dark else "#deefff")
        if win
        else ("#49385b" if dark else "#eae0fa")
    )
    return (
        """
    QPushButton, QPushButton#item,QPushButton#nav,QPushButton#soft,QPushButton#primary,QPushButton#scheme,QFrame#segments,QComboBox,QLineEdit {border-radius:%rpx}
    QPushButton#primary {background:%button;border:none}
    QPushButton#primary:hover {background:%hovercolor}
    QPushButton#nav:checked {background:%selected;color:%accent;border:none;border-left:3px solid %accent;padding-left:10px}
    QPushButton#scheme:checked,QPushButton#type:checked {background:%selected;color:%accent}
    QPushButton#nav:hover:!checked,QPushButton#item:hover {background:%hover}
    QFrame#segments {background:rgba(127,133,156,26);border:1px solid rgba(127,133,156,36)}
    QFrame#rule {background:rgba(127,133,156,43)}
    QLabel#brand {font-size:21px}
    """.replace("%r", "5" if win else "10")
        .replace("%button", "#0067b9" if win else "#7441c3")
        .replace("%hovercolor", "#157bcc" if win else "#8656cd")
        .replace("%hover", hover)
        .replace("%accent", accent)
        .replace("%selected", selected)
    )


class Layouts:
    def add_controls(self, bar):
        self.caption, layout = box(False)
        for act, cb, tip in [
            ("min", self.showMinimized, tr_text("Свернуть")),
            ("max", self.maximize, tr_text("Развернуть или восстановить")),
            ("close", self.close, tr_text("Закрыть")),
        ]:
            layout.addWidget(Caption(act, cb, tip))
        bar.addWidget(self.caption)
        QShortcut(QKeySequence("Ctrl+,"), self, activated=self.preferences)

    def preferences(self):
        dlg = Preferences(self)
        if dlg.exec() == QDialog.Accepted:
            from i18n import switch_language

            switch_language(self, dlg.languages.checkedButton().property("code"))
            self.accent = dlg.accents.checkedButton().key
            self.panel_art = dlg.panel_art.isChecked()
            if not self.testing:
                self.settings.setValue("accent", self.accent)
                self.settings.setValue("panel_art", self.panel_art)
            self.apply_preferences(
                dlg.designs.checkedButton().key,
                dlg.themes.checkedButton().property("value"),
                dlg.paper.isChecked(),
            )
        dlg.deleteLater()

    def apply_preferences(self, design, choice, white, persist=True):
        self.design = design if design in STYLES else DEFAULT
        mac = self.design == "macos"
        win = self.design == "windows"
        # Let the OS handle the Windows caption, system menu, borders and Snap.
        native = win and sys.platform == "win32"
        if bool(self.windowFlags() & Qt.FramelessWindowHint) == native:
            shown = self.isVisible()
            maximized = self.isMaximized()
            geometry = self.normalGeometry() if maximized else self.geometry()
            self.setAttribute(Qt.WA_TranslucentBackground, not native)
            self.setWindowFlag(Qt.FramelessWindowHint, not native)
            if geometry.isValid():
                self.setGeometry(geometry)
            if shown:
                self.showMaximized() if maximized else self.show()
        self.lights.setVisible(mac)
        self.caption.setVisible(not mac and not native)
        for b in self.caption.findChildren(Caption):
            b.setFixedSize(46 if win else 32, 34)
        self.caption.layout().setSpacing(0 if win else 4)
        self.side_layout.setContentsMargins(16, 0 if mac else 18, 16, 16)
        margins = 11 if mac else 0
        self.centralWidget().layout().setContentsMargins(
            margins, margins, margins, margins
        )
        self.centralWidget().layout().setSpacing(10 if mac else 0)
        self.header_layout.setContentsMargins(18, 0, 16 if mac or native else 0, 0)
        self.header_layout.setAlignment(
            self.caption, Qt.AlignTop if win else Qt.AlignVCenter
        )
        self.white_sheet = white
        if persist and not self.testing:
            self.settings.setValue("design", self.design)
            self.settings.setValue("white_sheet", white)
        self.set_theme(choice, persist)
        self.update()
