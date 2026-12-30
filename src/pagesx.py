# Python · pagesx.py · PySide6 / Python 3.11+ · Windows / Linux
from i18n import tr_text
import sys, csv, io, re, traceback
from pathlib import Path
from ui import *
from engine import Book, ANCHOR
from commands import palette
from landscape import logo as logo_pixmap

DEMO = ROOT / "Iceland.pages"
SAMPLES = (DEMO, ROOT / "en" / "Iceland.pages")


class TitleLabel(QLabel):
    def __init__(self):
        super().__init__()
        self.setTextFormat(Qt.PlainText)

    def minimumSizeHint(self):
        return QSize(60, 24)

    def sizeHint(self):
        return QSize(
            min(370, self.fontMetrics().horizontalAdvance(self.text()) + 3), 24
        )

    def paintEvent(self, e):
        p = QPainter(self)
        p.setPen(self.palette().color(QPalette.WindowText))
        p.drawText(
            self.rect(),
            Qt.AlignLeft | Qt.AlignVCenter,
            self.fontMetrics().elidedText(self.text(), Qt.ElideMiddle, self.width()),
        )
        p.end()


class Header(QFrame):
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.window().windowHandle().startSystemMove()

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.window().maximize()


from theme import Appearance
from design import Layouts, DEFAULT, STYLES, Preferences, ACCENTS


from workspace import Workspace


from recovery import Recovery, Versions, History, rebuild


class Reader(Recovery, Workspace, Layouts, Appearance, QMainWindow):
    def __init__(self, path=None, testing=False, history_path=None):
        super().__init__()
        from document import Paper

        self.testing = testing
        self.at_home = False
        self.settings = QSettings("PagesX", "PagesX")
        from i18n import set_language

        set_language("ru" if testing else self.settings.value("language", "auto"))
        self.recent = [] if testing else self.settings.value("recent", [], type=list)
        self.accent = "iris" if testing else self.settings.value("accent", "iris")
        if self.accent not in ACCENTS:
            self.accent = "iris"
        self.panel_art = (
            True if testing else self.settings.value("panel_art", True, type=bool)
        )
        self.book = Book()
        self.title = "PagesX"
        self.setWindowIcon(QIcon(logo_pixmap(128)))
        self.setWindowFlags(
            Qt.Window
            | Qt.FramelessWindowHint
            | Qt.WindowSystemMenuHint
            | Qt.WindowMinMaxButtonsHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(820, 625)
        geom = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1240, geom.width() - 48), min(880, geom.height() - 52))
        self.setAcceptDrops(True)
        shell, row = box(False, (11, 11, 11, 11), 10, "shell")
        self.setCentralWidget(shell)
        self.side, side = box(True, (13, 0, 13, 10), 0, "side")
        self.side.setFixedWidth(242)
        row.addWidget(self.side)
        lights = Header()
        lights.setFixedHeight(43)
        l = QHBoxLayout(lights)
        l.setContentsMargins(7, 0, 0, 0)
        l.setSpacing(8)
        for color, title, cb, sign in [
            ("#ff6059", tr_text("Закрыть"), self.close, "×"),
            ("#ffbd44", tr_text("Свернуть"), self.showMinimized, "−"),
            ("#2ac840", tr_text("Развернуть"), self.maximize, "+"),
        ]:
            b = button("", sign, cb, title)
            b.setFixedSize(13, 13)
            b.setStyleSheet(
                "QPushButton{padding:0;border-radius:6px;color:transparent;font-size:11px;font-weight:bold;background:"
                + color
                + ";border:1px solid rgba(0,0,0,18)}QPushButton:hover{color:#663333}"
            )
            l.addWidget(b)
        l.addStretch()
        self.lights = lights
        self.side_layout = side
        side.addWidget(lights)
        w, l = box(False, (6, 3, 4, 0), 10)
        brand = button(
            "",
            "  PagesX",
            self.show_home,
            tr_text("На главную   Ctrl+Shift+H"),
            "wordmark",
        )
        brand.setIcon(QIcon(logo_pixmap(96)))
        brand.setIconSize(QSize(33, 33))
        brand.setFixedHeight(42)
        l.addWidget(brand)
        l.addStretch()
        l.addWidget(
            button(
                "plus",
                "",
                lambda: self.open(None),
                tr_text("Новый документ   Ctrl+N"),
                "soft",
            )
        )
        side.addWidget(w)
        side.addSpacing(12)
        op = button(
            "folder",
            tr_text("  Открыть файл"),
            self.choose,
            tr_text("Открыть файл   Ctrl+O"),
            "primary",
            "white",
        )
        op.setFixedHeight(42)
        side.addWidget(op)
        side.addSpacing(19)
        side.addWidget(label(tr_text("ДОКУМЕНТ"), "section"))
        side.addSpacing(7)
        self.nav = []
        grid = QVBoxLayout()
        grid.setSpacing(2)
        side.addLayout(grid)
        for i, (key, name) in enumerate(
            [
                ("paper", tr_text("Редактор")),
                ("preview", tr_text("Оригинал")),
                ("gallery", tr_text("Изображения")),
                ("table", tr_text("Таблицы")),
            ]
        ):
            b = ModeButton(self, key, name)
            b.clicked.connect(lambda _, i=i: self.select(i))
            grid.addWidget(b)
            self.nav.append(b)
        side.addSpacing(12)
        side.addWidget(line())
        side.addSpacing(13)
        self.sidebar_content(side)
        right, column = box(True)
        row.addWidget(right, 1)
        self.header = header = Header()
        header.setFixedHeight(63)
        header.setObjectName("header")
        self.header_layout = bar = QHBoxLayout(header)
        bar.setContentsMargins(11, 0, 8, 0)
        bar.setSpacing(6)
        bar.addWidget(
            button("panel", "", self.toggle, tr_text("Боковая панель   Ctrl+\\"))
        )
        bar.addWidget(
            button("home", "", self.show_home, tr_text("На главную   Ctrl+Shift+H"))
        )
        bar.addSpacing(4)
        bar.addWidget(line(True))
        bar.addSpacing(6)
        self.name = TitleLabel()
        self.name.setObjectName("name")
        self.name.setMinimumWidth(60)
        self.name.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        bar.addWidget(self.name)
        self.name.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        self.badge = label(tr_text("Пример"), "badge")
        self.badge.setFixedHeight(24)
        bar.addWidget(self.badge, 0, Qt.AlignVCenter)
        bar.addStretch(1)
        self.back = button(
            "paper",
            tr_text(" К правкам"),
            self.read_view,
            tr_text("Закончить чтение   F9"),
            "soft",
        )
        bar.addWidget(self.back)
        self.back.hide()
        actionbar, actions = box(False, (5, 4, 4, 4), 4, "actionbar")
        self.search = button("search", "", self.find, tr_text("Найти   Ctrl+F"))
        actions.addWidget(self.search)
        actions.addWidget(
            button(
                "save",
                "",
                lambda: self.save("pages"),
                tr_text("Сохранить копию .pages   Ctrl+S"),
            )
        )
        self.save_button = actions.itemAt(1).widget()
        self.save_button.setText(tr_text(" Сохранить"))
        self.save_button.setFixedWidth(124)
        self.save_button.setObjectName("soft")
        self.save_button.setFixedHeight(37)
        self.print_button = button(
            "printer", "", self.print_document, tr_text("Печать документа   Ctrl+P")
        )
        actions.insertWidget(1, self.print_button)
        actions.addWidget(self.sheet_color)
        actions.addSpacing(2)
        self.export_button = button(
            "export",
            tr_text(" Экспорт"),
            self.menu,
            tr_text("Экспорт документа"),
            "primary",
            BLUE,
        )
        self.export_button.setFixedSize(116, 37)
        actions.addWidget(self.export_button)
        bar.addWidget(actionbar)
        self.edit_header = [
            bar.itemAt(i).widget() for i in range(bar.count()) if bar.itemAt(i).widget()
        ]
        self.home_brand = button(
            "", "  PagesX", self.info, tr_text("О PagesX"), "wordmark"
        )
        self.home_brand.setIcon(QIcon(logo_pixmap(96)))
        self.home_brand.setIconSize(QSize(34, 34))
        self.home_brand.setFixedHeight(45)
        bar.insertWidget(0, self.home_brand)
        self.quick = button(
            "cmd",
            tr_text("  Команды    Ctrl+K"),
            lambda: palette(self),
            tr_text("Быстрые команды   Ctrl+K"),
            "cmd",
        )
        self.quick.setFixedHeight(36)
        self.quick.setFocusPolicy(Qt.TabFocus)
        self.home_switch = button(
            "dark", "", self.flip, tr_text("Сменить тему   Ctrl+Shift+D")
        )
        bar.addWidget(self.quick)
        bar.addSpacing(7)
        bar.addWidget(self.home_switch)
        self.home_items = [self.quick, self.home_switch, self.home_brand]
        for b in self.home_items:
            b.hide()
        self.home_settings = button(
            "settings",
            tr_text(" Настройки"),
            self.preferences,
            tr_text("Настройки   Ctrl+,"),
            "link",
        )
        bar.addWidget(self.home_settings)
        self.home_settings.hide()
        self.add_controls(bar)
        column.addWidget(header)
        column.addSpacing(1)
        self.toolbar, tools = box(False, (12, 0, 16, 0), 3, "tools")
        self.toolbar.setFixedHeight(54)
        self.paper = Paper()
        self.undo = button("undo", "", self.paper.undo, tr_text("Отменить   Ctrl+Z"))
        self.redo = button("redo", "", self.paper.redo, tr_text("Повторить   Ctrl+Y"))
        tools.addWidget(self.undo)
        tools.addWidget(self.redo)
        tools.addSpacing(9)
        tools.addWidget(line(True))
        tools.addSpacing(9)
        self.kind = Drop()
        self.kind.setFixedSize(155, 32)
        self.kind.addItems(
            [
                tr_text("Обычный текст"),
                tr_text("Название"),
                tr_text("Заголовок"),
                tr_text("Подзаголовок"),
                tr_text("Подпись"),
            ]
        )
        self.kind.setToolTip(tr_text("Стиль абзаца"))
        self.kind.textActivated.connect(self.paragraph)
        tools.addWidget(self.kind)
        self.sizebox = Drop()
        self.sizebox.setFixedSize(78, 32)
        self.sizebox.addItems(
            [
                str(x) + tr_text(" пт")
                for x in [
                    8,
                    9,
                    10,
                    11,
                    12,
                    13,
                    14,
                    16,
                    18,
                    20,
                    22,
                    24,
                    28,
                    30,
                    32,
                    36,
                    40,
                    44,
                    48,
                    54,
                    60,
                    72,
                ]
            ]
        )
        self.sizebox.textActivated.connect(
            lambda s: self.format("size", float(s.split()[0]))
        )
        tools.addWidget(self.sizebox)
        tools.addSpacing(6)
        self.typ = []
        for x, key, name, css in [
            ("B", "b", tr_text("Полужирный   Ctrl+B"), "font-weight:700"),
            (
                "I",
                "i",
                tr_text("Курсив   Ctrl+I"),
                "font-style:italic;font-family:Georgia",
            ),
            ("U", "u", tr_text("Подчёркнутый   Ctrl+U"), "text-decoration:underline"),
        ]:
            b = button("", x, lambda key=key: self.format(key), name, "type")
            b.setFixedSize(30, 30)
            b.setStyleSheet("QPushButton{" + css + "}")
            b.setCheckable(True)
            tools.addWidget(b)
            self.typ.append(b)
        tools.addWidget(
            button("color", "", lambda: self.format("color"), tr_text("Цвет текста"))
        )
        tools.addStretch()
        self.mode = label("", "small")
        tools.addWidget(self.mode)
        self.read_btn = button(
            "preview", tr_text(" Чтение"), self.read_view, tr_text("Режим чтения   F9")
        )
        tools.addWidget(self.read_btn)
        self.mode.setMaximumWidth(212)
        column.addWidget(self.toolbar)
        column.addSpacing(1)
        self.finder, fl = box(False, (18, 6, 18, 6), 4)
        fl.addStretch()
        self.query = QLineEdit()
        self.query.setFixedWidth(205)
        self.query.setPlaceholderText(tr_text("Найти в документе"))
        self.query.returnPressed.connect(self.next_match)
        self.query.textChanged.connect(lambda _: self.query.setStyleSheet(""))
        fl.addWidget(self.query)
        self.replacement = QLineEdit()
        self.replacement.setFixedWidth(165)
        self.replacement.setPlaceholderText(tr_text("Заменить на"))
        fl.addWidget(self.replacement)
        self.replace_button = button(
            "",
            tr_text("Заменить"),
            self.replace_one,
            tr_text("Заменить и найти далее"),
            "soft",
        )
        fl.addWidget(self.replace_button)
        self.replacement.returnPressed.connect(self.replace_one)
        for key, cb, tip in [
            ("up", lambda: self.next_match(True), tr_text("Назад")),
            ("down", self.next_match, tr_text("Вперёд")),
            ("close", self.hide_find, tr_text("Закрыть")),
        ]:
            fl.addWidget(button(key, "", cb, tip))
        column.addWidget(self.finder)
        self.finder.hide()
        self.stack = QStackedWidget()
        column.addWidget(self.stack, 1)
        self.scroll = scroller(self.paper)
        self.progress = QProgressBar()
        self.progress.setObjectName("readingProgress")
        self.progress.setFixedHeight(3)
        self.progress.setTextVisible(False)
        self.progress.setRange(0, 1000)
        self.progress.hide()
        column.insertWidget(column.indexOf(self.stack), self.progress)
        self.stack.addWidget(self.scroll)
        for _ in range(3):
            self.stack.addWidget(QWidget())
        foot, fl = box(False, (18, 0, 6, 0), 10, "foot")
        foot.setFixedHeight(35)
        self.count = label("", "small")
        fl.addWidget(self.count)
        fl.addStretch()
        self.status = label("", "small")
        fl.addWidget(self.status)
        fl.addWidget(
            button(
                "clock",
                tr_text(" История"),
                self.versions,
                tr_text("История изменений   Ctrl+Alt+H"),
                "link",
            )
        )
        fl.addWidget(
            button(
                "cmd", "", lambda: palette(self), tr_text("Быстрые команды   Ctrl+K")
            )
        )
        fl.addWidget(self.shield)
        self.local_label = label(tr_text("На устройстве"), "small")
        fl.addWidget(self.local_label)
        fl.addWidget(button("info", "", self.info, tr_text("О PagesX")))
        grip = QSizeGrip(self)
        fl.addWidget(grip, 0, Qt.AlignBottom)
        column.addWidget(foot)
        self.foot = foot
        from home import Home

        self.home = Home(self, DEMO)
        self.stack.addWidget(self.home)
        self.setup_workspace()
        self.setup_history(history_path)
        self.home_key = QShortcut(
            QKeySequence("Ctrl+Shift+H"), self, activated=self.show_home
        )
        self.paper.textChanged.connect(self.update_status)
        self.paper.currentCharFormatChanged.connect(self.sync)
        self.paper.cursorPositionChanged.connect(self.visible_cursor)
        self.paper.undoAvailable.connect(self.undo.setEnabled)
        self.paper.redoAvailable.connect(self.redo.setEnabled)
        self.paper.document().modificationChanged.connect(self.update_status)
        for keys, cb in [
            ("Ctrl+K", lambda: palette(self)),
            ("Ctrl+P", self.print_document),
            ("Ctrl+N", lambda: self.open(None)),
            ("Ctrl+O", self.choose),
            ("Ctrl+Alt+O", self.choose_package),
            ("Ctrl+S", lambda: self.save("pages")),
            ("Ctrl+Shift+S", self.menu),
            ("Ctrl+F", self.find),
            ("Ctrl+H", self.replace_mode),
            ("F3", self.next_match),
            ("Ctrl+\\", self.toggle),
            ("Escape", self.escape_view),
            ("Ctrl+B", lambda: self.format("b")),
            ("Ctrl+I", lambda: self.format("i")),
            ("Ctrl+U", lambda: self.format("u")),
            ("Ctrl+W", self.close),
        ]:
            QShortcut(QKeySequence(keys), self, activated=cb)
        self.apply_preferences(
            DEFAULT if self.testing else self.settings.value("design", DEFAULT),
            "auto" if self.testing else self.settings.value("appearance", "auto"),
            self.white_sheet,
            False,
        )
        self.paper.document().setModified(False)
        if path is None or not self.open(path):
            self.show_home()

    def show_home(self):
        if self.at_home:
            return
        if self.reading:
            self.read_view()
        if not self.open(None):
            return
        if not self.side.isHidden():
            self.toggle()
        self.at_home = True
        self.stack.setCurrentWidget(self.home)
        for w in self.edit_header + [self.toolbar, self.foot]:
            w.hide()
        self.header.setProperty("welcome", True)
        self.header.setFixedHeight(76)
        self.header.style().polish(self.header)
        for b in self.home_items:
            b.show()
        self.centralWidget().update()
        self.home_settings.show()
        self.home.recent.setVisible(bool(self.recent))
        self.setWindowTitle("PagesX")
        self.update_recovery()
        self.home.open_file.setFocus()

    def leave_home(self):
        if not self.at_home:
            return
        self.at_home = False
        self.header.setProperty("welcome", False)
        self.header.setFixedHeight(63)
        self.header.style().polish(self.header)
        for b in self.home_items:
            b.hide()
        for w in self.edit_header + [self.foot]:
            if w is not self.back and w is not self.badge:
                w.show()
        self.centralWidget().update()
        self.home_settings.hide()
        if self.width() >= 1095:
            self.toggle()
        else:
            self.collapsed = True

    def maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def toggle(self):
        if self.at_home:
            return
        self.collapsed = False
        if self.reading:
            self.read_view()
            if not self.side.isHidden():
                return
        show = self.side.isHidden()
        target = self.side_layout if show else self.header_layout
        self.lights.setFixedWidth(168 if show else 79)
        target.insertWidget(0, self.lights)
        self.side.setVisible(show)
        self.lights.setVisible(self.design == "macos")

    def info(self):
        QMessageBox.information(
            self,
            "PagesX 1.2.0",
            tr_text(
                "PagesX   •   1.2.0\n\nДокументы обрабатываются на этом компьютере. Перетащите файл .pages в окно или нажмите Ctrl+O.\n\nCtrl+S сохраняет отдельную копию. Сложная вёрстка, формулы и шрифты могут отличаться. «Оригинал» показывает встроенную миниатюру, если она есть.\n\nPySide6 / Qt 6.8.3 (LGPLv3), python-pages (MIT, Yuki Tamura), python-docx. Лицензии включены в комплект."
            ),
        )

    def sync(self, fmt):
        for w, val in zip(
            self.typ, [fmt.fontWeight() >= 600, fmt.fontItalic(), fmt.fontUnderline()]
        ):
            w.setChecked(val)
        v = int(round(fmt.fontPointSize() or 12))
        s = str(v) + tr_text(" пт")
        if self.sizebox.findText(s) == -1:
            self.sizebox.addItem(s)
        self.sizebox.setCurrentText(s)
        self.kind.setCurrentIndex(
            1 if v >= 30 else 2 if v >= 18 else 3 if v >= 16 else 4 if v <= 10 else 0
        )

    def format(self, kind, value=None):
        if self.reading or self.stack.currentIndex() != 0:
            return
        from document import DIRTY

        c = self.paper.textCursor()
        if ANCHOR in c.selectedText():
            self.status.setText(tr_text("Выделите только текст"))
            self.sync(c.charFormat())
            return
        f = QTextCharFormat()
        cur = c.charFormat()
        if kind == "size":
            f.setFontPointSize(value)
        if kind == "b":
            f.setFontWeight(QFont.Normal if cur.fontWeight() >= 600 else QFont.Bold)
        if kind == "i":
            f.setFontItalic(not cur.fontItalic())
        if kind == "u":
            f.setFontUnderline(not cur.fontUnderline())
        if kind == "color":
            color = QColorDialog.getColor(
                cur.foreground().color(), self, tr_text("Цвет текста")
            )
            if not color.isValid():
                return
            f.setForeground(color)
        f.setProperty(DIRTY, True)
        self.paper.mergeCurrentCharFormat(f)
        self.paper.setFocus()
        self.sync(self.paper.currentCharFormat())

    def visible_cursor(self):
        if self.paper.loading or self.stack.currentIndex() != 0:
            return
        r = self.paper.cursorRect()
        self.scroll.ensureVisible(
            r.x() + self.paper.x(), r.y() + self.paper.y(), 20, 55
        )

    def find(self):
        if self.at_home:
            return
        self.select(0)
        self.finder.show()
        self.replacement.setVisible(not self.reading)
        self.replace_button.setVisible(not self.reading)
        self.query.setFocus()
        self.query.selectAll()

    def hide_find(self):
        self.finder.hide()
        if self.stack.currentIndex() == 0:
            self.paper.setFocus()

    def replace_mode(self):
        if self.at_home or self.reading:
            return
        self.find()
        self.replacement.setFocus()

    def replace_one(self):
        if self.at_home or self.reading:
            return
        selected = self.paper.textCursor()
        if (
            self.query.text()
            and selected.selectedText().casefold() == self.query.text().casefold()
            and ANCHOR not in selected.selectedText()
        ):
            selected.insertText(self.replacement.text().replace(ANCHOR, ""))
            self.paper.setTextCursor(selected)
        self.next_match()

    def next_match(self, back=False):
        if self.at_home:
            return
        if self.finder.isHidden():
            self.find()
        s = self.query.text()
        if not s:
            return
        doc = self.paper.document()
        flags = QTextDocument.FindBackward if back else QTextDocument.FindFlags()
        c = doc.find(s, self.paper.textCursor(), flags)
        if c.isNull():
            c = doc.find(s, doc.characterCount() - 1 if back else 0, flags)
        if c.isNull():
            self.query.setStyleSheet("border:1px solid #ee625b")
        else:
            self.paper.setTextCursor(c)
            self.visible_cursor()

    def remember(self, p):
        if self.testing or not p or p in SAMPLES:
            return
        self.recent = [str(p)] + [v for v in self.recent if v != str(p)][:2]
        self.settings.setValue("recent", self.recent)

    def forget(self):
        self.recent = []
        if not self.testing:
            self.settings.remove("recent")
        self.refresh_history()

    def update_status(self, *_):
        if self.at_home:
            return
        if self.paper.loading:
            return
        s = self.paper.toPlainText().replace(ANCHOR, "")
        words = len(re.findall(r"[\w]+(?:[-’][\w]+)*", s))
        self.count.setText(tr_text("Слов {0}    ·    Знаков {1}").format(words, len(s)))
        dirty = self.paper.document().isModified()
        self.status.setText(
            tr_text("Есть изменения")
            if dirty
            else (
                ""
                if self.book.path in SAMPLES
                else tr_text("Копия в памяти")
                if not self.book.path
                else tr_text("Открыто локально")
            )
        )
        self.name.setToolTip(self.title)
        self.name.setText(self.title + ("   •" if dirty else ""))
        self.setWindowTitle(self.title + " — PagesX 1.2.0")

    def can_leave(self):
        if not self.paper.document().isModified():
            return True
        self.checkpoint()
        m = QMessageBox(self)
        m.setWindowTitle("PagesX")
        m.setText(tr_text("Сохранить изменения в отдельной копии?"))
        save = m.addButton(tr_text("Сохранить"), QMessageBox.AcceptRole)
        discard = m.addButton(tr_text("Не сохранять"), QMessageBox.DestructiveRole)
        back = m.addButton(tr_text("Отмена"), QMessageBox.RejectRole)
        m.setDefaultButton(save)
        m.setEscapeButton(back)
        m.exec()
        return m.clickedButton() == discard or (
            m.clickedButton() == save and self.save("pages")
        )

    def choose_package(self):
        path = QFileDialog.getExistingDirectory(self, tr_text("Выберите папку .pages"))
        if path:
            if Path(path).suffix.lower() != ".pages":
                self.error(ValueError(tr_text("Выберите пакет с расширением .pages.")))
                return
            self.open(Path(path))

    def choose(self):
        fn = QFileDialog.getOpenFileName(
            self,
            tr_text("Открыть документ"),
            "",
            tr_text("Документы (*.pages *.PAGES *.txt)"),
        )[0]
        if fn:
            self.open(Path(fn))

    def error(self, e):
        if self.testing:
            raise e
        m = QMessageBox(self)
        m.setWindowTitle("PagesX")
        m.setIcon(QMessageBox.Warning)
        m.setText(tr_text("Не удалось завершить операцию"))
        m.setInformativeText(str(e)[:320])
        m.setDetailedText(traceback.format_exc())
        m.exec()

    def open(self, path, loaded=None, restore=None):
        from i18n import language

        if path == DEMO and not loaded and language() == "en":
            path = SAMPLES[1]
        if not self.can_leave():
            return False
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            b = loaded if loaded is not None else Book(path).read()
            if len(b.text) > 1500000:
                raise ValueError(tr_text("Документ превышает лимит в 1,5 млн знаков."))
            self.switching = True
            self.archive_session()
            self.session = History.new()
            self.leave_home()
            self.paper.setFixedWidth(min(802, self.width() - 60))
            self.title = (
                tr_text("Исландия.pages")
                if path in SAMPLES
                else path.name
                if path
                else tr_text("Без названия")
            )
            if self.reading:
                self.read_view()
            self.slide.stop()
            if restore:
                state, self.title = restore
                rebuild(self.paper, b, state)
            else:
                self.paper.fill(b)
            self.outline()
            self.badge.setVisible(path in SAMPLES and self.width() >= 1095)
            self.book = b
            if not restore:
                self.remember(path)
            self.refresh_history()
            self.mode.setText(
                b.note
                or (
                    "Apple Pages"
                    if path and path.suffix.lower() == ".pages"
                    else tr_text("Текстовый документ")
                )
            )
            self.mode.setToolTip(self.mode.text())
            self.mode.setVisible(bool(b.note))
            self.nav[2].set_count(len(b.media))
            self.nav[3].set_count(len(b.tables))
            self.select(0)
            self.retint()
            self.hide_find()
            self.sync(self.paper.currentCharFormat())
            self.update_status()
            self.scroll.verticalScrollBar().setValue(0)
            self.track_section()
            self.undo.setEnabled(False)
            self.redo.setEnabled(False)
            return True
        except Exception as e:
            self.error(e)
            return False
        finally:
            self.switching = False
            QApplication.restoreOverrideCursor()

    def select(self, i):
        for idx, b in enumerate(self.nav):
            b.setChecked(idx == i)
        self.toolbar.setVisible(i == 0 and not self.reading)
        self.progress.setVisible(i == 0 and self.reading)
        if i == 0:
            self.stack.setCurrentIndex(0)
            return
        self.finder.hide()
        w, l = box(True, spacing=15)
        w.setFixedWidth(700)
        l.addWidget(
            label(
                ["", tr_text("Оригинал"), tr_text("Изображения"), tr_text("Таблицы")][
                    i
                ],
                "heading",
            )
        )
        book = self.book
        if i == 1:
            im = QPixmap()
            im.loadFromData(book.preview)
            if im.isNull():
                l.addWidget(label(tr_text("В файле нет встроенной миниатюры."), "hint"))
            else:
                l.addWidget(
                    label(
                        tr_text(
                            "Встроенное превью из файла. Правки редактора здесь не отображаются."
                        ),
                        "hint",
                    )
                )
                pic = QLabel()
                pic.setPixmap(im.scaledToWidth(698, Qt.SmoothTransformation))
                l.addWidget(pic)
            if book.pdf_preview:

                def extract_pdf():
                    output = QFileDialog.getSaveFileName(
                        self,
                        tr_text("Сохранить оригинал PDF"),
                        "Preview.pdf",
                        "PDF (*.pdf)",
                    )[0]
                    if output:
                        try:
                            self.write(Path(output), book.pdf_preview)
                        except Exception as exc:
                            self.error(exc)

                l.addWidget(
                    button(
                        "export",
                        tr_text(" Сохранить встроенный PDF"),
                        extract_pdf,
                        name="soft",
                    )
                )
            if book.extras:
                l.addWidget(label(tr_text("Дополнительный текст оригинала"), "heading"))
                notes = QPlainTextEdit()
                notes.setReadOnly(True)
                notes.setFixedHeight(245)
                notes.setPlainText("\n\n".join(k + "\n" + v for k, v in book.extras))
                l.addWidget(notes)
        elif i == 2:
            if not book.media:
                l.addWidget(
                    label(tr_text("В документе нет доступных изображений."), "hint")
                )
            for name, data in book.media.items():
                card, c = box(False, (16, 14, 16, 14), 14, "card")
                im = QImage.fromData(data)
                pic = QLabel()
                pic.setFixedSize(152, 92)
                pic.setAlignment(Qt.AlignCenter)
                if not im.isNull():
                    pic.setPixmap(
                        QPixmap.fromImage(
                            im.scaled(
                                152, 92, Qt.KeepAspectRatio, Qt.SmoothTransformation
                            )
                        )
                    )
                else:
                    pic.setText(tr_text("Нет миниатюры"))
                c.addWidget(pic)
                meta, v = box(True, spacing=7)
                v.addWidget(
                    label(
                        self.fontMetrics().elidedText(name, Qt.ElideMiddle, 325), "name"
                    )
                )
                v.addWidget(
                    label(
                        tr_text("{0} × {1}   ·   {2:.1f} КБ").format(
                            im.width(), im.height(), len(data) / 1024
                        ),
                        "small",
                    )
                )
                c.addWidget(meta, 1)
                c.addWidget(
                    button(
                        "save",
                        tr_text(" Извлечь"),
                        lambda n=name, d=data: self.extract(n, d),
                        name,
                        "soft",
                        BLUE,
                    )
                )
                l.addWidget(card)
        else:
            if not book.tables:
                l.addWidget(label(tr_text("В документе нет доступных таблиц."), "hint"))
            for j, data in enumerate(book.tables):
                if not data:
                    continue
                head, h = box()
                h.addWidget(label(tr_text("Таблица {0}").format(j + 1), "name"))
                h.addStretch()
                h.addWidget(
                    button(
                        "save",
                        " CSV",
                        lambda d=data, n=j: self.save_csv(d, n),
                        tr_text("Экспорт CSV"),
                        "soft",
                        BLUE,
                    )
                )
                l.addWidget(head)
                t = QTableWidget(len(data), len(data[0]))
                t.setAlternatingRowColors(True)
                t.setEditTriggers(QAbstractItemView.NoEditTriggers)
                for r, row in enumerate(data):
                    for c, val in enumerate(row):
                        t.setItem(r, c, QTableWidgetItem(val))
                t.horizontalHeader().setSectionResizeMode(
                    QHeaderView.Stretch if len(data[0]) < 6 else QHeaderView.Interactive
                )
                t.resizeRowsToContents()
                t.setFixedHeight(min(440, t.verticalHeader().length() + 54))
                l.addWidget(t)
        old = self.stack.widget(i)
        self.stack.removeWidget(old)
        old.deleteLater()
        sc = scroller(w)
        self.stack.insertWidget(i, sc)
        self.stack.setCurrentIndex(i)
        self.retint()

    def feedback(self):
        QDesktopServices.openUrl(
            QUrl("https://github.com/starteamruoff-lgtm/PagesX/issues/new/choose")
        )

    def print_document(self):
        if self.at_home:
            return
        try:
            from printing import PrintWindow

            dlg = PrintWindow(self)
            dlg.exec()
            dlg.deleteLater()
        except Exception as exc:
            self.error(exc)

    def menu(self):
        if self.at_home:
            return
        m = QMenu(self)
        for k, title in [
            ("pages", tr_text("Копия Apple Pages")),
            ("pdf", "PDF"),
            ("docx", "Word"),
            ("html", tr_text("Веб-страница")),
            ("txt", tr_text("Простой текст")),
        ]:
            m.addAction(f"{title}  (.{k})", lambda checked=False, k=k: self.save(k))
        m.addSeparator()
        m.addAction(
            icon("printer"), tr_text("Печать документа    Ctrl+P"), self.print_document
        )
        m.exec(self.export_button.mapToGlobal(QPoint(0, 36)))
        m.deleteLater()

    def save_csv(self, rows, n):
        out = io.StringIO()
        csv.writer(out, delimiter=";").writerows(
            [
                [
                    ("'" + s if s.lstrip().startswith(("=", "+", "-", "@")) else s)
                    for s in row
                ]
                for row in rows
            ]
        )
        self.extract("Table-" + str(n + 1) + ".csv", out.getvalue().encode("utf-8-sig"))

    def extract(self, name, data):
        title = re.sub(r"[^\w.() -]", "_", name).strip(". ") or "Image.png"
        out = QFileDialog.getSaveFileName(
            self, tr_text("Извлечь файл"), str(Path.home() / title)
        )[0]
        if not out:
            return
        try:
            self.write(Path(out), data)
        except Exception as e:
            self.error(e)

    def write(self, path, data):
        if self.book.path and (
            path.resolve() == self.book.path.resolve()
            or (
                self.book.path.is_dir()
                and path.resolve().is_relative_to(self.book.path.resolve())
            )
            or (
                path.exists()
                and self.book.path.exists()
                and path.samefile(self.book.path)
            )
        ):
            raise ValueError(
                tr_text("Выберите другое имя. Исходный документ защищён от перезаписи.")
            )
        f = QSaveFile(str(path))
        if (
            not f.open(QIODevice.WriteOnly)
            or f.write(data) != len(data)
            or not f.commit()
        ):
            raise OSError(f.errorString())
        self.status.setText(
            tr_text("Сохранено  ·  ")
            + self.fontMetrics().elidedText(path.name, Qt.ElideMiddle, 220)
        )

    def save(self, kind):
        if self.at_home:
            return
        if kind == "pages" and self.book.note:
            if (
                QMessageBox.question(
                    self,
                    tr_text("Проверка экспорта"),
                    tr_text(
                        "Импорт выполнен с ограничениями. Сложные объекты и оформление могут отличаться. Создать копию?"
                    ),
                )
                != QMessageBox.Yes
            ):
                return False
        base = (
            self.book.path.parent
            if self.book.path and self.book.path not in SAMPLES
            else Path(QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation))
        )
        guess = base / (Path(self.title).stem + tr_text(" — копия.") + kind)
        dialog = QFileDialog(
            self, tr_text("Сохранить копию"), str(base), f"{kind.upper()} (*.{kind})"
        )
        dialog.setAcceptMode(QFileDialog.AcceptSave)
        dialog.setDefaultSuffix(kind)
        dialog.selectFile(guess.name)
        if not dialog.exec():
            return False
        path = Path(dialog.selectedFiles()[0])
        if path.suffix.lower() != "." + kind:
            QMessageBox.warning(
                self,
                "PagesX",
                tr_text("Проверьте расширение файла. Ожидается .") + kind,
            )
            return False
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            data = self.paper.export(kind)
            self.write(path, data)
            if kind == "pages":
                self.checkpoint(False, tr_text("Копия сохранена"))
                self.archive_session()
                self.paper.document().setModified(False)
                self.status.setText(tr_text("Копия сохранена"))
            if kind == "pages":
                self.remember(path)
                self.refresh_history()
            return True
        except Exception as e:
            self.error(e)
            return False
        finally:
            QApplication.restoreOverrideCursor()

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls() and e.mimeData().urls()[0].isLocalFile():
            e.acceptProposedAction()

    def dropEvent(self, e):
        self.open(Path(e.mimeData().urls()[0].toLocalFile()))
        e.acceptProposedAction()

    def closeEvent(self, e):
        if self.can_leave():
            self.archive_session()
            e.accept()
        else:
            e.ignore()


def start():
    app = QApplication(sys.argv)
    app.setApplicationName("PagesX")
    app.setDesktopFileName("PagesX")
    app.setStyle("Fusion")
    for path in (ROOT / "fonts").glob("*.ttf"):
        QFontDatabase.addApplicationFont(str(path))
    from document import FAMILY

    app.setFont(QFont("Inter", 10))
    pal = app.palette()
    for role, value in [
        (QPalette.Window, "#fafbff"),
        (QPalette.WindowText, "#152237"),
        (QPalette.Base, "#ffffff"),
        (QPalette.Text, "#152237"),
        (QPalette.Button, "#f1f3f9"),
        (QPalette.ButtonText, "#202b40"),
        (QPalette.Highlight, "#2877f7"),
        (QPalette.HighlightedText, "#ffffff"),
    ]:
        pal.setColor(role, QColor(value))
    app.setPalette(pal)

    return app


if __name__ == "__main__":
    app = start()
    test = "--self-test" in sys.argv
    win = Reader(None if test or len(sys.argv) < 2 else Path(sys.argv[1]), test)
    if test:
        win.setAttribute(Qt.WA_DontShowOnScreen)
        win.resize(1240, 880)
        win.show()
        app.processEvents()
        assert win.at_home and win.paper.toPlainText() == ""
        win.apply_preferences("windows", "light", False)
        app.processEvents()
        win.grab().save(str(Path.cwd() / "start.png"))
        win.home.create.click()
        win.paper.insertPlainText(tr_text("PagesX · тест восстановления"))
        assert win.checkpoint()
        key = win.session
        entry = win.history.list(key)[0]
        win.paper.document().setModified(False)
        win.show_home()
        assert win.restore_version(entry["id"])
        assert win.paper.toPlainText() == tr_text("PagesX · тест восстановления")
        win.paper.document().setModified(False)
        win.show_home()
        win.home.create.click()
        assert not win.at_home and not win.paper.toPlainText()
        win.show_home()
        win.home.demo.click()
        app.processEvents()
        assert win.book.path == DEMO
        win.apply_preferences("windows", "light", False)
        win.paper.clearFocus()
        for style in STYLES:
            for mode in ("light", "dark"):
                win.apply_preferences(style, mode, False)
                app.processEvents()
                win.grab().save(str(Path.cwd() / (style + "-" + mode + ".png")))
        dlg = Preferences(win)
        dlg.setAttribute(Qt.WA_DontShowOnScreen)
        dlg.show()
        app.processEvents()
        dlg.grab().save(str(Path.cwd() / "settings.png"))
        dlg.reject()
        for i in [1, 2, 3, 0]:
            win.select(i)
            app.processEvents()
        from printing import print_test

        print_test(win)
        for k in ["pages", "docx", "html", "txt", "pdf"]:
            result = win.paper.export(k)
            if not result:
                raise RuntimeError(k)
        from i18n import switch_language

        win.show_home()
        switch_language(win, "en")
        win.home.demo.click()
        app.processEvents()
        assert win.book.path == SAMPLES[1]
        assert "Edge of Iceland" in win.paper.toPlainText()
        sys.exit(0)
    win.show()
    sys.exit(app.exec())
