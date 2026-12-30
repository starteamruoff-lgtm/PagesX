# PagesX 1.2.0

[Сайт проекта](https://starteamruoff-lgtm.github.io/PagesX/?lang=ru) · [English](README.md) · **Русский**

Открывайте и редактируйте документы Apple Pages на **Windows и Linux**. Приложение работает локально, без Apple ID и загрузки документов в облако. В настройках (Ctrl+,) можно переключать русский и английский без закрытия документа.

**[Скачать для Windows x64](https://github.com/starteamruoff-lgtm/PagesX/releases/download/v1.2.0/PagesX-1.2.0-Windows-x64.exe)** · **[Скачать для Linux x86-64](https://github.com/starteamruoff-lgtm/PagesX/releases/download/v1.2.0/PagesX-1.2.0-Linux-x86_64.AppImage)** · [Все выпуски](https://github.com/starteamruoff-lgtm/PagesX/releases)

![Стартовый экран](docs/screenshots/home-night.png)

## Начало работы

Запустите EXE на Windows. В Linux разрешите выполнение AppImage в свойствах файла. Откройте .pages через Ctrl+O, перетащите файл в окно или создайте пустой документ. На старте ничего не открывается автоматически.

| Возможность | Как воспользоваться |
| --- | --- |
| История и восстановление | Ctrl+Alt+H открывает версии, сравнение текста и настройки автосохранения |
| Печать | Ctrl+P открывает предпросмотр, выбор ориентации и системное окно печати |
| Быстрые команды | Ctrl+K открывает поиск действий по названию |
| Режим чтения | F9 скрывает панели редактирования |
| Поиск и замена | Ctrl+F и Ctrl+H |
| Копия документа | Ctrl+S создаёт отдельную копию .pages |
| Экспорт | Ctrl+Shift+S предлагает Pages, PDF, DOCX, HTML и TXT |
| Оформление | Ctrl+, открывает стили Windows, Linux и macOS, светлую и тёмную темы |

<details>
<summary>Стартовый экран, история изменений и другие оформления</summary>

![Старт](docs/screenshots/start.png)
![Редактор](docs/screenshots/windows-light.png)
![Команды](docs/screenshots/commands.png)
![История](docs/screenshots/history.png)
![Linux](docs/screenshots/linux-dark.png)
![macOS](docs/screenshots/macos-dark.png)

</details>

[Отправить отзыв](https://github.com/starteamruoff-lgtm/PagesX/issues/new/choose) · [Конфиденциальность](https://starteamruoff-lgtm.github.io/PagesX/privacy.html#ru) · [Проверки Windows и Linux](https://github.com/starteamruoff-lgtm/PagesX/actions/workflows/build.yml)

## Лицензия

Собственный код и документация PagesX распространяются по [лицензии MIT](LICENSE). Сторонние библиотеки, шрифты и другие компоненты сохраняют свои лицензии. Подробности приведены в [перечне компонентов](licenses/NOTICE.txt) и [лицензии python-pages](src/pages/LICENSE).

## Документация

- [Запуск, редактирование, восстановление и горячие клавиши](docs/GUIDE.md)
- [Форматы Pages и ограничения](docs/COMPATIBILITY.md)
- [Подготовка пакета Microsoft Store](docs/WINDOWS_STORE.md)
- [Подписи и SHA-256](docs/SIGNING.md)
- [Структура проекта, запуск из исходников и тесты](docs/BUILD.md)
- [Изменения в 1.2](docs/RELEASE.md) · [Сторонние компоненты](licenses/NOTICE.txt) · [Сообщить об ошибке](https://github.com/starteamruoff-lgtm/PagesX/issues)

PagesX предназначен для основного текста и доступных вложений. Сложная вёрстка может измениться. Сохраните оригинал и проверьте важные копии в Apple Pages. Автосохранение включено по умолчанию и хранит локальные копии исходников. Сертификат проекта самоподписанный, Windows может показать предупреждение. Приложение для Windows и Linux разработано независимо от Apple.
