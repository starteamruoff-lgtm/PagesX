# Python · i18n.py · Python 3.12 / Windows and Linux
"""Translate interface strings only. Document contents and filenames stay untouched."""

from PySide6.QtCore import QLocale

EN = {
    "Быстрые команды": "Quick commands",
    "Найти действие…": "Search commands…",
    "↑ ↓   Выбрать      Enter   Выполнить      Esc   Закрыть": "↑ ↓   Select      Enter   Run      Esc   Close",
    "Открыть файл": "Open file",
    "Новый документ": "New document",
    "Открыть папку .pages": "Open .pages folder",
    "История и восстановление": "History and recovery",
    "Настройки оформления": "Appearance settings",
    "Сменить тему": "Switch theme",
    "На главную": "Home",
    "Печать документа": "Print document",
    "Сохранить копию": "Save a copy",
    "Выбрать формат экспорта": "Choose export format",
    "Найти в документе": "Find in document",
    "Завершить чтение": "Exit reading mode",
    "Режим чтения": "Reading mode",
    "Переключить боковую панель": "Toggle sidebar",
    "Поиск и замена": "Find and replace",
    "Редактор": "Editor",
    "Оригинал": "Original",
    "Изображения": "Images",
    "Таблицы": "Tables",
    "Нет совпадений. Попробуйте другое слово.": "No matches. Try a different word.",
    "Ирис": "Iris",
    "Океан": "Ocean",
    "Нефрит": "Jade",
    "Коралл": "Coral",
    "Графит": "Graphite",
    "Настройки PagesX": "PagesX settings",
    "Оформление": "Appearance",
    "Расположение кнопок окна": "Window controls",
    "Цветовая тема": "Theme",
    "Светлая": "Light",
    "Как в системе": "System",
    "Тёмная": "Dark",
    "Цвет акцента": "Accent color",
    "Пейзаж на боковой панели": "Show landscape in the sidebar",
    "Оставлять бумагу белой в тёмной теме": "Keep paper white in dark mode",
    "По умолчанию": "Reset to defaults",
    "Отмена": "Cancel",
    "Готово": "Done",
    "Системная рамка Windows и кнопки окна справа.": "Windows frame with controls on the right.",
    "Круглые кнопки справа и оформление в стиле GNOME.": "Round controls on the right in the GNOME style.",
    "Цветные кнопки слева и полупрозрачные панели.": "Colored controls on the left and translucent panels.",
    "Свернуть": "Minimize",
    "Развернуть или восстановить": "Maximize or restore",
    "Закрыть": "Close",
    "Не удалось записать изображение": "Could not write the image",
    "Встроенный объект": "Embedded object",
    '<img alt="Вложение" src="data:image/png;base64,': '<img alt="Attachment" src="data:image/png;base64,',
    "Нужен файл или папка .pages размером до 192 МиБ.": "Choose a .pages file or folder up to 192 MiB.",
    "Ссылки внутри пакета не поддерживаются.": "Links inside packages are not supported.",
    "Недопустимый элемент пакета.": "Invalid package entry.",
    "Слишком большой пакет Pages.": "This Pages package is too large.",
    "Пакет превышает лимит в 192 МиБ или 6000 файлов.": "The package exceeds 192 MiB or 6,000 files.",
    "Документ защищён паролем. Откройте в Pages копию без пароля.": "This document is password protected. Open an unencrypted copy from Apple Pages.",
    "Слишком много вложенных архивов.": "Too many nested archives.",
    "Слишком большой XML.": "The XML file is too large.",
    "Да": "Yes",
    "Нет": "No",
    "Таблица слишком велика для просмотра": "This table is too large to display",
    "Файл не является архивом Pages или повреждён.": "The file is damaged or is not a Pages archive.",
    "Pages ’09 · импорт текста": "Pages ’09 · text import",
    "В пакете не найден документ Pages.": "No Pages document found in the package.",
    "Текстовых блоков не найдено.": "No text blocks found.",
    "Макет · импорт отдельных блоков": "Layout · imported text blocks",
    "Верхний колонтитул": "Header",
    "Нижний колонтитул": "Footer",
    "Первая страница · верх": "First page · header",
    "Первая страница · низ": "First page · footer",
    "Чётные страницы · верх": "Even pages · header",
    "Чётные страницы · низ": "Even pages · footer",
    "Комментарий · ": "Comment · ",
    "Ссылка · ": "Link · ",
    "Фрагмент исходного документа": "Original document excerpt",
    "Часть таблиц не прочитана": "Some tables could not be read",
    "Часть вложений доступна только в оригинале": "Some attachments are only available in the original",
    "Упрощённое оформление": "Simplified formatting",
    "Число встроенных объектов изменилось. Отмените удаление или экспортируйте в DOCX.": "The number of embedded objects changed. Undo the deletion or export to DOCX.",
    "Копия не прошла проверку текста.": "The copy failed text verification.",
    "Не удалось проверить пакет Pages.": "Could not verify the Pages package.",
    "Вложение изменилось при сохранении.": "An attachment changed while saving.",
    "Повреждена карта вложений в черновике": "The draft attachment map is damaged",
    "Автосохранение": "Autosave",
    "Не удалось проверить версию. Выберите более раннюю.": "This version could not be verified. Choose an earlier one.",
    "Повреждена сохранённая копия исходника.": "The saved copy of the original is damaged.",
    "Документы": "Documents",
    "Перетащите сюда файл .pages или .txt": "Drop a .pages or .txt file here",
    "  Открыть файл": "  Open file",
    "Открыть файл   Ctrl+O": "Open file   Ctrl+O",
    "  Создать": "  Create",
    "Новый документ   Ctrl+N": "New document   Ctrl+N",
    "Быстрый доступ": "Quick access",
    "История изменений": "Version history",
    "Версии и восстановление": "Compare and restore",
    "Папка .pages": ".pages folder",
    "Открыть пакет с Mac": "Open a Mac package",
    "Открыть пример": "Open sample",
    "Путевые заметки": "Travel journal",
    "Недавние": "Recent",
    "  Все недавние": "  All recent",
    "Меню недавних   Ctrl+Shift+O": "Recent files   Ctrl+Shift+O",
    "  Файлы хранятся на устройстве": "  Files stay on this device",
    "О приложении": "About",
    "Развернуть": "Maximize",
    "На главную   Ctrl+Shift+H": "Home   Ctrl+Shift+H",
    "ДОКУМЕНТ": "DOCUMENT",
    "Боковая панель   Ctrl+\\": "Sidebar   Ctrl+\\",
    "Пример": "Sample",
    " К правкам": " Edit",
    "Закончить чтение   F9": "Exit reading mode   F9",
    "Найти   Ctrl+F": "Find   Ctrl+F",
    "Сохранить копию .pages   Ctrl+S": "Save a .pages copy   Ctrl+S",
    " Сохранить": " Save",
    "Печать документа   Ctrl+P": "Print document   Ctrl+P",
    " Экспорт": " Export",
    "Экспорт документа": "Export document",
    "О PagesX": "About PagesX",
    "  Команды    Ctrl+K": "  Commands    Ctrl+K",
    "Быстрые команды   Ctrl+K": "Quick commands   Ctrl+K",
    "Сменить тему   Ctrl+Shift+D": "Switch theme   Ctrl+Shift+D",
    " Настройки": " Settings",
    "Настройки   Ctrl+,": "Settings   Ctrl+,",
    "Отменить   Ctrl+Z": "Undo   Ctrl+Z",
    "Повторить   Ctrl+Y": "Redo   Ctrl+Y",
    "Обычный текст": "Body",
    "Название": "Title",
    "Заголовок": "Heading",
    "Подзаголовок": "Subheading",
    "Подпись": "Caption",
    "Стиль абзаца": "Paragraph style",
    " пт": " pt",
    "Полужирный   Ctrl+B": "Bold   Ctrl+B",
    "Курсив   Ctrl+I": "Italic   Ctrl+I",
    "Подчёркнутый   Ctrl+U": "Underline   Ctrl+U",
    "Цвет текста": "Text color",
    " Чтение": " Read",
    "Режим чтения   F9": "Reading mode   F9",
    "Заменить на": "Replace with",
    "Заменить": "Replace",
    "Заменить и найти далее": "Replace and find next",
    "Назад": "Previous",
    "Вперёд": "Next",
    " История": " History",
    "История изменений   Ctrl+Alt+H": "Version history   Ctrl+Alt+H",
    "На устройстве": "On device",
    "PagesX   •   1.2.0\n\nДокументы обрабатываются на этом компьютере. Перетащите файл .pages в окно или нажмите Ctrl+O.\n\nCtrl+S сохраняет отдельную копию. Сложная вёрстка, формулы и шрифты могут отличаться. «Оригинал» показывает встроенную миниатюру, если она есть.\n\nPySide6 / Qt 6.8.3 (LGPLv3), python-pages (MIT, Yuki Tamura), python-docx. Лицензии включены в комплект.": "PagesX   •   1.2.0\n\nPagesX processes documents on this computer. Drop a .pages file here or press Ctrl+O.\n\nCtrl+S saves a separate copy. Complex layouts, formulas, and fonts may differ. Original shows the embedded preview when available.\n\nPySide6 / Qt 6.8.3 (LGPLv3), python-pages (MIT, Yuki Tamura), python-docx. Licenses included.",
    "Выделите только текст": "Select text only",
    "Слов {0}    ·    Знаков {1}": "Words {0}    ·    Characters {1}",
    "Есть изменения": "Unsaved changes",
    "Копия в памяти": "Copy in memory",
    "Открыто локально": "Opened locally",
    "Сохранить изменения в отдельной копии?": "Save changes in a separate copy?",
    "Сохранить": "Save",
    "Не сохранять": "Don't save",
    "Выберите папку .pages": "Choose a .pages folder",
    "Выберите пакет с расширением .pages.": "Choose a package with the .pages extension.",
    "Открыть документ": "Open document",
    "Документы (*.pages *.PAGES *.txt)": "Documents (*.pages *.PAGES *.txt)",
    "Не удалось завершить операцию": "Could not complete the operation",
    "Документ превышает лимит в 1,5 млн знаков.": "This document exceeds the limit of 1.5 million characters.",
    "Исландия.pages": "Iceland.pages",
    "Без названия": "Untitled",
    "Текстовый документ": "Text document",
    "В файле нет встроенной миниатюры.": "This file has no embedded preview.",
    "Встроенное превью из файла. Правки редактора здесь не отображаются.": "Embedded preview of the original. Edits are visible in the editor.",
    "Сохранить оригинал PDF": "Save original PDF",
    " Сохранить встроенный PDF": " Save embedded PDF",
    "Дополнительный текст оригинала": "Additional text in the original",
    "В документе нет доступных изображений.": "No images are available in this document.",
    "Нет миниатюры": "No preview",
    "{0} × {1}   ·   {2:.1f} КБ": "{0} × {1}   ·   {2:.1f} KB",
    " Извлечь": " Extract",
    "В документе нет доступных таблиц.": "No tables are available in this document.",
    "Таблица {0}": "Table {0}",
    "Экспорт CSV": "Export CSV",
    "Копия Apple Pages": "Apple Pages copy",
    "Веб-страница": "Web page",
    "Простой текст": "Plain text",
    "Печать документа    Ctrl+P": "Print document    Ctrl+P",
    "Извлечь файл": "Extract file",
    "Выберите другое имя. Исходный документ защищён от перезаписи.": "Choose another name. The editor protects the original from being overwritten.",
    "Сохранено  ·  ": "Saved  ·  ",
    "Проверка экспорта": "Check export",
    "Импорт выполнен с ограничениями. Сложные объекты и оформление могут отличаться. Создать копию?": "Some elements could not be imported. Complex objects and layouts may differ. Create a copy?",
    " — копия.": " — copy.",
    "Проверьте расширение файла. Ожидается .": "Check the file extension. Expected .",
    "Копия сохранена": "Copy saved",
    "PagesX · тест восстановления": "PagesX · recovery test",
    "Недостаточно места для печати. Проверьте поля и размер бумаги.": "Not enough space to print. Check the margins and paper size.",
    "В выбранном диапазоне нет страниц.": "No pages in the selected range.",
    "Не удалось начать печать. Проверьте выбранный принтер.": "Could not start printing. Check the selected printer.",
    "Принтер не принял следующую страницу.": "The printer could not accept the next page.",
    "Ошибка при завершении печати.": "Could not finish printing.",
    "Печать · ": "Print · ",
    "Печать": "Print",
    " Книжная": " Portrait",
    "Повернуть лист": "Rotate page",
    " По ширине": " Fit width",
    "Изменить масштаб": "Change zoom",
    " Сохранить PDF": " Save PDF",
    " Выбрать принтер…": " Select printer…",
    " Весь лист": " Fit page",
    " Альбомная": " Landscape",
    "Выберите принтер": "Select printer",
    "Сохранить PDF": "Save PDF",
    "Сравнить с предыдущей": "Compare with previous",
    "Выбрать документ": "Choose document",
    "Здесь будет текст выбранной версии": "The selected version will appear here",
    "Очистить историю документа": "Clear document history",
    "Открыть копию": "Open copy",
    "Восстановление   ·   ": "Recovery   ·   ",
    "Версии хранятся на этом устройстве. Оригинал останется без изменений.": "Versions are stored on this device. Your original stays unchanged.",
    "Версий пока нет. Они появятся после редактирования документа.": "No versions yet. Edit the document to create one.",
    " [Объект] ": " [Object] ",
    "Предыдущая": "Previous",
    "Выбранная": "Selected",
    "Текст совпадает. Оформление и положение курсора могут различаться.": "Text is identical. Formatting and cursor position may differ.",
    "Для сравнения доступны документы до 150 000 знаков.": "Compare documents with up to 150,000 characters.",
    "Удалить версии?": "Delete versions?",
    "Удалить все локальные версии выбранного документа? Это действие нельзя отменить. Исходный файл останется на диске.": "Delete all local versions of this document? This cannot be undone. The original will stay on disk.",
    "Автосохранение недоступно": "Autosave unavailable",
    "Черновик сохранён  ·  ": "Draft saved  ·  ",
    "Черновик не сохранён": "Could not save draft",
    "  Восстановить черновики ({0})": "  Recover drafts ({0})",
    "  История изменений": "  Version history",
    "  История недоступна": "  History unavailable",
    "Восстановлено": "Recovered",
    "Копия восстановлена  ·  Ctrl+S": "Copy restored  ·  Ctrl+S",
    "Светлая тема": "Light theme",
    "Тёмная тема": "Dark theme",
    "Переключить цвет бумаги   Ctrl+Shift+P": "Toggle paper color   Ctrl+Shift+P",
    "СОДЕРЖАНИЕ": "OUTLINE",
    "Недавние документы   Ctrl+Shift+O": "Recent files   Ctrl+Shift+O",
    "  Настройки": "  Settings",
    "Открыть папку .pages    Ctrl+Alt+O": "Open .pages folder    Ctrl+Alt+O",
    "История изменений    Ctrl+Alt+H": "Version history    Ctrl+Alt+H",
    "Недавние документы": "Recent files",
    "На главную    Ctrl+Shift+H": "Home    Ctrl+Shift+H",
    "Исландия.pages  ·  пример": "Iceland.pages  ·  sample",
    "Очистить список": "Clear list",
    "Без заголовков": "No headings",
    "Задайте строке стиль «Заголовок», чтобы добавить её в содержание.": "Apply the Heading style to include a paragraph in the outline.",
    "Выберите абзац без изображения": "Select a paragraph without images",
    "Язык интерфейса": "Language",
    "Отправить отзыв": "Give feedback",
}

RU = {english: russian for russian, english in EN.items()}
_language = "ru"


def language():
    return _language


def set_language(code):
    global _language
    _language = (
        code
        if code in ("ru", "en")
        else ("ru" if QLocale.system().language() == QLocale.Russian else "en")
    )


def tr_text(source):
    return EN.get(source, source) if _language == "en" else RU.get(source, source)


def switch_language(w, code):
    from PySide6.QtWidgets import QAbstractButton, QLabel, QLineEdit
    from ui import ROOT

    DEMO = ROOT / "Iceland.pages"
    if code == language():
        return
    set_language(code)
    if not w.testing:
        w.settings.setValue("language", code)
    if w.book.path in (DEMO, ROOT / "en" / "Iceland.pages") or (
        not w.book.path and w.title in ("Untitled", "Без названия")
    ):
        w.title = tr_text(w.title)
    for widget in (
        w.findChildren(QAbstractButton)
        + w.findChildren(QLabel)
        + w.findChildren(QLineEdit)
    ):
        if widget is w.name or w.home.recents.isAncestorOf(widget):
            continue
        if w.stack.isAncestorOf(widget) and not w.home.isAncestorOf(widget):
            continue
        if isinstance(widget, QLineEdit):
            widget.setPlaceholderText(tr_text(widget.placeholderText()))
        elif widget.text() and widget.text() != tr_text(widget.text()):
            widget.setText(tr_text(widget.text()))
        widget.setAccessibleName(tr_text(widget.accessibleName()))
        widget.setToolTip(tr_text(widget.toolTip()))
    for tile in w.home.tiles:
        tile.subtitle = tr_text(tile.subtitle)
        tile.setToolTip(tile.text() + ("   " + tile.shortcut if tile.shortcut else ""))
    for combo in (w.kind, w.sizebox):
        for i in range(combo.count()):
            text = combo.itemText(i)
            if combo is w.sizebox:
                text = text.split()[0] + tr_text(" пт")
            combo.setItemText(i, tr_text(text))
    for b in w.nav:
        if b.count:
            b.set_count(b.count)
    w.home.refresh()
    w.update_recovery()
    if not w.at_home:
        w.update_status()
        w.outline()
        if w.stack.currentIndex():
            w.select(w.stack.currentIndex())
    w.update()
