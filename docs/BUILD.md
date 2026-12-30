# Разработка и сборка

Все команды выполняются в корне репозитория. Проект использует Python 3.12.16 и PySide6 Essentials 6.8.3. Файлы дистрибутива не хранятся в Git.

| Путь | Назначение |
| --- | --- |
| src/pagesx.py | Окно редактора, открытие, команды, экспорт |
| src/engine.py, src/document.py | Импорт, форматирование, подготовка копий и проверка пакетов |
| src/pages/ | Библиотека python-pages с локальными изменениями и шаблоном |
| src/history.py, src/recovery.py | Транзакции SQLite, восстановление и сравнение |
| src/printing.py | Предпросмотр и печать через Qt Print Support |
| src/home.py, src/landscape.py, src/commands.py | Стартовый экран, панорама и быстрые команды |
| src/assets/ | Ресурсы, пример, шрифты и лицензии шрифтов |
| tests/ | Автоматические тесты |
| packaging/ | Запуск Linux, значок приложения и сборка Windows |
| scripts/ | Создание примера, AppImage и подписей релиза |
| docs/ | Документация, скриншоты, открытый ключ |
| licenses/ | Сведения о компонентах и их лицензии |

[Сборка MSIX для Microsoft Store](WINDOWS_STORE.md)

## Локальный запуск

Windows PowerShell

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/pagesx.py
~~~

Linux

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/pagesx.py
~~~

Для следующих команд активируйте среду. В PowerShell используйте .\.venv\Scripts\Activate.ps1, в bash — source .venv/bin/activate. Пересоздать пример можно командой python scripts/make_demo.py. Она перезапишет пример в src/assets.

## Проверки

~~~sh
python -m unittest discover -s tests -v
~~~

При отсутствии графического экрана на Linux установите QT_QPA_PLATFORM=offscreen. Проверка сбоя запускает второй процесс с изолированной временной базой и проверяет восстановление после его завершения. Архивы с личными документами для тестов не нужны.

Для проверки собранного приложения передайте --self-test из пустого временного каталога. Тест создаёт восемь PNG в текущем каталоге, проверяет запуск, создание и восстановление черновика, демонстрационный документ, все темы и экспорт в пять форматов. Успех обозначается кодом выхода 0. Стандартная проверка не обращается к пользовательской истории.

## Windows

~~~powershell
python -m pip install pyinstaller==6.16.0 setuptools==80.9.0
.\packaging\windows\build_windows.ps1
~~~

Результат появится в dist. Без параметров сборка не подписывается. Для встроенной подписи используйте PowerShell 7 и параметр -Thumbprint с отпечатком своего сертификата подписи кода в CurrentUser\My. Для подготовки официальных отдельных подписей запустите scripts/sign.ps1 с параметрами -Thumbprint и -Directory для папки с тремя сборками и SHA256SUMS.txt. Этот скрипт проверяет соответствие сертификату в docs/signing и создаёт файлы .sig. Закрытые ключи не включаются в Git и не нужны для запуска.

## Linux

Для сборки на Linux x86-64 нужны Python 3.12, tar, squashfs-tools с поддержкой zstd и [AppImage type 2 runtime](https://github.com/AppImage/type2-runtime/releases/tag/continuous) для x86-64. Сохраните runtime под именем runtime-x86_64, а [автономный Python 3.12.16](https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.12.16%2B20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz) как runtime.tar.gz. Используйте пустую папку wheels для зависимостей.

~~~sh
python3.12 -m pip download --only-binary=:all: --platform manylinux_2_28_x86_64 --platform manylinux_2_26_x86_64 --platform manylinux_2_17_x86_64 --platform manylinux_2_34_x86_64 --platform manylinux2014_x86_64 --dest wheels -r requirements.txt
python3.12 scripts/build_linux.py runtime.tar.gz wheels runtime-x86_64
~~~

Сценарий проверяет SHA-256 архива Python и формат runtime, собирает файловую систему SquashFS и создаёт PagesX-1.1.0-Linux-x86_64.AppImage в текущем каталоге. Упаковка не устанавливает библиотеки в системные каталоги.

## Перед публикацией

1. Выполните тесты из чистой копии. Проверьте запуск без файла, с путём к документу и с опцией самопроверки на обеих системах.
2. Проверьте восстановление несохранённых изменений, три оформления, состояния светлой и тёмной бумаги и документацию.
3. Подпишите итоговый EXE. Соберите архив исходников из той же ревизии. Вычислите SHA-256 файлов после подписания.
4. Создайте отдельные подписи. Проверьте их открытым ключом из репозитория. Проверьте тег, состав релиза и контрольные суммы загруженных файлов.

[Сторонние компоненты](../licenses/NOTICE.txt) · [Проверка подписей](SIGNING.md)
