# PagesX 1.0.0

Открывайте файлы Apple Pages на Windows и Linux без Apple ID. Для запуска нужен один файл. Интерфейс на русском языке.

**[Windows x64 · EXE](https://github.com/starteamruoff-lgtm/PagesX/releases/download/v1.0.0/PagesX-1.0.0-Windows-x64.exe)** · **[Linux x86-64 · AppImage](https://github.com/starteamruoff-lgtm/PagesX/releases/download/v1.0.0/PagesX-1.0.0-Linux-x86_64.AppImage)**

## Главное после 0.4.0

- Автосохранение, восстановление после сбоя, до 40 версий на сеанс и сравнение текста через Ctrl+Alt+H.
- Папки .pages, извлечение встроенного PDF, дополнительные текстовые блоки и улучшенная поддержка стилей абзацев.
- Поиск с заменой, адаптация к узким окнам, светлое и тёмное оформление для трёх вариантов интерфейса.
- Отдельные подписи сборок, именного ZIP и списка SHA-256. В EXE есть встроенная подпись с самоподписанным сертификатом проекта. Windows может показать предупреждение.

## Запуск

В Windows откройте EXE. В Linux разрешите выполнение AppImage в свойствах файла или выполните команды в папке загрузки.

~~~sh
chmod +x PagesX-1.0.0-Linux-x86_64.AppImage
./PagesX-1.0.0-Linux-x86_64.AppImage
~~~

Если FUSE недоступен, добавьте --appimage-extract-and-run. Автосохранение записывает версии и содержимое исходников локально. Его можно отключить в истории. Проверяйте копии со сложной вёрсткой в Apple Pages. Испытания на macOS не проводились.

[Руководство](https://github.com/starteamruoff-lgtm/PagesX/blob/v1.0.0/docs/GUIDE.md) · [Ограничения](https://github.com/starteamruoff-lgtm/PagesX/blob/v1.0.0/docs/COMPATIBILITY.md) · [Проверка подписей](https://github.com/starteamruoff-lgtm/PagesX/blob/v1.0.0/docs/SIGNING.md)
