# Python · theme.py · Qt 6.8 · Windows and Linux
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QPushButton
from PySide6.QtGui import QKeySequence, QShortcut
from glass import stylesheet
from design import layout_css
from ui import icon, box, button


class Appearance:
    def theme_bar(self, side):
        bar, l = box(False, (4, 4, 4, 4), 2, "segments")
        self.schemes = {}
        for key, title in [
            ("light", "Светлая тема"),
            ("auto", "Как в системе"),
            ("dark", "Тёмная тема"),
        ]:
            b = button(key, "", lambda k=key: self.set_theme(k), title, "scheme")
            b.setMinimumWidth(38)
            b.setMaximumWidth(110)
            b.setFixedHeight(31)
            b.setCheckable(True)
            self.schemes[key] = b
            l.addWidget(b, 1)
        side.addWidget(bar)
        side.addSpacing(9)
        self.sheet_color = button(
            "sheet", "", self.toggle_page, "Переключить цвет бумаги   Ctrl+Shift+P"
        )
        self.sheet_color.setCheckable(True)
        self.white_sheet = (
            False
            if self.testing
            else self.settings.value("white_sheet", False, type=bool)
        )
        QShortcut(QKeySequence("Ctrl+Shift+P"), self, activated=self.toggle_page)
        QShortcut(QKeySequence("Ctrl+Shift+D"), self, activated=self.flip)
        QApplication.styleHints().colorSchemeChanged.connect(self.follow_system)

    def flip(self):
        self.set_theme("light" if self.dark else "dark")

    def follow_system(self, *args):
        if getattr(self, "choice", None) == "auto":
            self.set_theme("auto", False)

    def toggle_page(self):
        if not self.dark:
            return
        self.white_sheet = not self.white_sheet
        if not self.testing:
            self.settings.setValue("white_sheet", self.white_sheet)
        self.style_paper()

    def style_paper(self):
        self.sheet_color.setVisible(self.dark)
        self.sheet_color.setChecked(self.dark and self.white_sheet)
        self.paper.night(self.dark and not self.white_sheet)

    def retint(self):
        for b in self.findChildren(QPushButton):
            key = b.property("glyph")
            if not key:
                continue
            highlight = b.objectName() in ("nav", "soft") or (
                b.objectName() == "scheme" and b.isChecked()
            )
            color = (
                ("#a8ccff" if self.dark else "#1d5bc4")
                if highlight
                else ("#e1e9ff" if self.dark else "#354567")
            )
            if highlight and self.design == "linux":
                color = "#d2aeff" if self.dark else "#6c43b5"
            # alternate rail palette
            if self.side.isAncestorOf(b):
                color = "#c0d4f1" if not b.isChecked() else "#8ec2ff"
            b.setIcon(icon(key, "#ffffff" if b.objectName() == "primary" else color))
        self.shield.setPixmap(
            icon("shield", "#accaff" if self.dark else "#3568c7").pixmap(17, 17)
        )

    def set_theme(self, choice, persist=True):
        self.choice = choice if choice in self.schemes else "auto"
        if persist and not self.testing:
            self.settings.setValue("appearance", self.choice)
        for key, b in self.schemes.items():
            b.setChecked(self.choice == key)
        self.dark = self.choice == "dark" or (
            self.choice == "auto"
            and QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
        )
        root = self.centralWidget()
        root.dark = self.dark
        root.update()

        self.flip_button.setProperty("glyph", "light" if self.dark else "dark")
        from visual import polish

        self.setStyleSheet(
            stylesheet(self.dark)
            + layout_css(self.design, self.dark)
            + polish(self.dark, self.design)
        )
        self.retint()
        self.style_paper()
        for w in self.findChildren(type(self.side)):
            w.update()
