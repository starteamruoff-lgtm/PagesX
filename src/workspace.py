# Python · workspace.py · PySide6 · Windows/Linux
from i18n import tr_text
from PySide6.QtCore import Qt, QTimer, QEasingCurve, QPropertyAnimation, QPoint
from PySide6.QtGui import QKeySequence, QShortcut, QTextCharFormat, QTextCursor, QFont
from PySide6.QtWidgets import QMenu, QListWidget, QListWidgetItem, QAbstractItemView
from ui import button, box, label, icon
from pathlib import Path


class Workspace:
    def sidebar_content(self, side):
        side.addSpacing(6)
        row, r = box(False, spacing=1)
        r.addWidget(label(tr_text("СОДЕРЖАНИЕ"), "section"))
        r.addStretch()
        self.hist = button(
            "clock", "", self.recent_menu, tr_text("Недавние документы   Ctrl+Shift+O")
        )
        r.addWidget(self.hist)
        side.addWidget(row)
        side.addSpacing(4)
        self.toc = QListWidget()
        self.toc.setObjectName("outline")
        self.toc.setMinimumHeight(75)
        self.toc.setMaximumHeight(204)
        self.toc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.toc.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.toc.setTextElideMode(Qt.ElideRight)
        self.toc.setFocusPolicy(Qt.StrongFocus)
        self.toc.itemActivated.connect(self.jump)
        self.toc.itemClicked.connect(self.jump)
        side.addWidget(self.toc, 2)
        side.addStretch(1)
        footer, l = box(False, (0, 0, 0, 0), 4)
        self.prefs_button = button(
            "settings",
            tr_text("  Настройки"),
            self.preferences,
            tr_text("Настройки   Ctrl+,"),
            "nav",
        )
        self.prefs_button.setFixedHeight(39)
        l.addWidget(self.prefs_button, 1)
        self.flip_button = button(
            "dark", "", self.flip, tr_text("Сменить тему   Ctrl+Shift+D")
        )
        l.addWidget(self.flip_button)
        side.addWidget(footer)
        self.theme_bar(side)
        self.schemes["auto"].parentWidget().hide()
        self.shield = label("")
        self.reading = False
        self.outline_timer = QTimer(self)
        self.outline_timer.setSingleShot(True)
        self.outline_timer.timeout.connect(self.outline)
        QShortcut(QKeySequence("Ctrl+Shift+O"), self, activated=self.recent_menu)
        QShortcut(QKeySequence("F9"), self, activated=self.read_view)

    def refresh_history(self):
        if self.at_home:
            self.home.refresh()
        self.home.recent.setVisible(bool(self.recent))
        self.hist.setToolTip(tr_text("Недавние документы   Ctrl+Shift+O"))

    def recent_menu(self):
        from ui import ROOT

        DEMO = ROOT / "Iceland.pages"
        menu = QMenu(self)
        menu.addAction(
            icon("folder"),
            tr_text("Открыть папку .pages    Ctrl+Alt+O"),
            self.choose_package,
        )
        menu.addAction(
            icon("clock"), tr_text("История изменений    Ctrl+Alt+H"), self.versions
        )
        menu.addSection(tr_text("Недавние документы"))
        if not self.at_home:
            menu.addAction(
                icon("panel"), tr_text("На главную    Ctrl+Shift+H"), self.show_home
            )
            menu.addSeparator()
        for path in [Path(x) for x in self.recent] + [DEMO]:
            a = menu.addAction(
                icon("paper"),
                tr_text("Исландия.pages  ·  пример")
                if path == DEMO
                else path.name.replace("&", "&&"),
            )
            a.triggered.connect(lambda checked=False, p=path: self.open(p))
        if self.recent:
            menu.addSeparator()
            menu.addAction(tr_text("Очистить список"), self.forget)
        anchor = self.hist if self.hist.isVisible() else self.name
        if self.at_home:
            anchor = self.home.recent if self.recent else self.home.demo
        menu.exec(anchor.mapToGlobal(QPoint(0, anchor.height())))
        menu.deleteLater()

    def outline(self):
        from document import blocks, fragments

        self.outline_timer.stop()
        self.toc.clear()
        for block in blocks(self.paper.document()):
            s = block.text().strip()
            if not s or len(s) > 150:
                continue
            f = next(fragments(block), None)
            if (
                not f
                or f.charFormat().isImageFormat()
                or f.charFormat().fontPointSize() < 16
            ):
                continue
            item = QListWidgetItem(f"{self.toc.count() + 1:02}     " + s)
            item.setData(Qt.UserRole, block.blockNumber())
            item.setToolTip(s)
            self.toc.addItem(item)
        if not self.toc.count():
            item = QListWidgetItem(tr_text("Без заголовков"))
            item.setFlags(Qt.NoItemFlags)
            item.setToolTip(
                tr_text(
                    "Задайте строке стиль «Заголовок», чтобы добавить её в содержание."
                )
            )
            self.toc.addItem(item)
        self.track_section()

    def track_section(self, *_):
        if self.at_home or self.paper.loading:
            return
        scroll = self.scroll.verticalScrollBar()
        self.progress.setValue(
            round(1000 * scroll.value() / scroll.maximum())
            if scroll.maximum()
            else 1000
        )
        offset = scroll.value() + 60
        count = self.toc.count()
        if not count or self.toc.item(0).data(Qt.UserRole) is None:
            return
        row = 0
        if scroll.maximum() and scroll.value() >= scroll.maximum() - 1:
            row = count - 1
        elif scroll.value():
            # Headings are ordered by position. Query only the visible section's neighbours.
            low, high = 0, count
            doc = self.paper.document()
            while low < high:
                mid = (low + high) // 2
                block = doc.findBlockByNumber(self.toc.item(mid).data(Qt.UserRole))
                if (
                    block.isValid()
                    and self.paper.cursorRect(QTextCursor(block)).y() <= offset
                ):
                    low = mid + 1
                else:
                    high = mid
            row = max(0, low - 1)
        if self.toc.currentRow() != row:
            self.toc.setCurrentRow(row)

    def jump(self, item):
        index = item.data(Qt.UserRole)
        if index is None:
            return
        block = self.paper.document().findBlockByNumber(index)
        if not block.isValid():
            return
        self.select(0)
        c = QTextCursor(block)
        scroll = self.scroll.verticalScrollBar()
        value = scroll.value()
        self.paper.setTextCursor(c)
        self.paper.setFocus()
        target = 0 if self.toc.row(item) == 0 else self.paper.cursorRect(c).y() - 14
        scroll.setValue(value)
        self.slide.stop()
        self.slide.setStartValue(value)
        self.slide.setEndValue(max(0, min(target, scroll.maximum())))
        self.slide.start()

    def setup_workspace(self):
        self.slide = QPropertyAnimation(self.scroll.verticalScrollBar(), b"value", self)
        self.slide.setDuration(240)
        self.slide.setEasingCurve(QEasingCurve.OutCubic)
        self.scroll.verticalScrollBar().rangeChanged.connect(self.track_section)
        self.scroll.verticalScrollBar().valueChanged.connect(self.track_section)
        self.scroll.verticalScrollBar().sliderPressed.connect(self.slide.stop)
        self.paper.textChanged.connect(lambda: self.outline_timer.start(240))

    def read_view(self):
        if not self.finder.isHidden():
            self.hide_find()
        if self.at_home:
            return
        if self.reading:
            self.reading = False
            if self.show_side_after:
                self.toggle()
        else:
            self.select(0)
            self.show_side_after = not self.side.isHidden()
            if self.show_side_after:
                self.toggle()
            self.reading = True
        self.progress.setVisible(self.reading)
        self.paper.setReadOnly(self.reading)
        self.toolbar.setVisible(not self.reading)
        self.back.setVisible(self.reading)
        self.paper.setFocus()

    def escape_view(self):
        if not self.finder.isHidden():
            self.hide_find()
        elif self.reading:
            self.read_view()

    def paragraph(self, name):
        from document import DIRTY

        if self.reading:
            return
        cursor = self.paper.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.BlockUnderCursor)
        if "\ufffc" in cursor.selectedText():
            self.status.setText(tr_text("Выберите абзац без изображения"))
            return
        size = {
            tr_text("Название"): 35,
            tr_text("Заголовок"): 21,
            tr_text("Подзаголовок"): 16,
            tr_text("Обычный текст"): 12,
            tr_text("Подпись"): 10,
        }[name]
        fmt = QTextCharFormat()
        fmt.setFontFamilies(["PT Serif"] if size >= 16 else ["Inter"])
        fmt.setFontPointSize(size)
        fmt.setFontWeight(QFont.Bold if size >= 16 else QFont.Normal)
        fmt.setFontItalic(size == 10)
        fmt.setProperty(DIRTY, True)
        if cursor.hasSelection():
            cursor.mergeCharFormat(fmt)
        else:
            self.paper.mergeCurrentCharFormat(fmt)
        self.sync(self.paper.currentCharFormat())
        self.paper.setFocus()
        self.outline()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not hasattr(self, "local_label"):
            return
        self.local_label.setVisible(event.size().width() >= 1060)
        if self.at_home:
            self.narrow = False
            self.collapsed = False
            self.save_button.setText(
                "" if event.size().width() < 1095 else tr_text(" Сохранить")
            )
            self.save_button.setFixedWidth(34 if event.size().width() < 1095 else 124)
            return
        small = event.size().width() < 1095
        self.paper.setFixedWidth(min(802, event.size().width() - 60))
        if small and not self.side.isHidden() and not getattr(self, "narrow", False):
            self.toggle()
            self.collapsed = True
        elif (
            not small
            and getattr(self, "collapsed", False)
            and self.side.isHidden()
            and not self.reading
        ):
            self.toggle()
            self.collapsed = False
        self.narrow = small
        self.save_button.setText("" if small else tr_text(" Сохранить"))
        self.save_button.setFixedWidth(34 if small else 124)
        self.badge.setVisible(
            not small
            and self.book.path is not None
            and self.book.path.name == "Iceland.pages"
        )
