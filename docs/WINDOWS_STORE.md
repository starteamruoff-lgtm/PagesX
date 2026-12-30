# Подпись PagesX и Microsoft Store

Установка пакета MSIX через Microsoft Store избавляет от предупреждения SmartScreen о репутации загрузки. Microsoft подписывает пакет после сертификации. Отдельно скачанный EXE остаётся с исходной подписью.

## Публикация через Microsoft Store

1. Создайте [индивидуальный аккаунт разработчика](https://learn.microsoft.com/en-us/windows/apps/publish/whats-new-individual-developer) в поддерживаемом регионе и пройдите проверку личности. Посмотрите условия регистрации для своей страны.
2. В [Partner Center](https://partner.microsoft.com/dashboard) зарезервируйте название для приложения MSIX. В разделе Product identity скопируйте значения Package/Identity/Name, Package/Identity/Publisher и Package/Properties/PublisherDisplayName. Не подставляйте имя учётной записи или локальный сертификат.
3. Установите Windows SDK с MakeAppx и SignTool. В среде проекта выполните [сборку EXE](BUILD.md) без параметра Thumbprint. Из корня проекта соберите пакет для отправки.

~~~powershell
.\packaging\windows\build_msix.ps1 -IdentityName (Read-Host 'Package/Identity/Name') -Publisher (Read-Host 'Package/Identity/Publisher') -PublisherDisplayName (Read-Host 'Package/Properties/PublisherDisplayName') -DisplayName (Read-Host 'Reserved product name')
~~~

4. Проверьте пакет на тестовом ПК. Загрузите dist/PagesX-1.1.0.0-Store-x64.msix в Partner Center. Приложение использует runFullTrust для запуска классического редактора Qt, открытия локальных файлов, экспорта и печати. Опишите это при подаче. Заполните карточку, требования к конфиденциальности и возрастную анкету, приложите снимки и отправьте приложение на сертификацию. Проверка и одобрение ещё предстоят.
5. После публикации разместите на GitHub ссылку на карточку Store. Если при очередной отправке требуется повысить версию пакета, передайте, например, -Version 1.1.1.0.

## Локальная проверка

Параметр -PreviewThumbprint вместо реквизитов Store создаёт отдельную сборку PagesX.LocalPreview с локальной подписью SHA-256. Нужен отпечаток личного сертификата подписи кода с доступным закрытым ключом. Пакет с пометкой LocalPreview предназначен для проверки упаковки. Он не подтверждает личность издателя и не предназначен для отправки в магазин. Сценарий не меняет доверенные сертификаты системы.

## EXE для прямого скачивания

[SignPath Foundation](https://signpath.org/terms) рассматривает заявки активных проектов с открытым кодом и лицензией, одобренной OSI. Для заявки нужны лицензия самого проекта, защищённые учётные записи, проверяемая сборка и политика подписи. Лицензии зависимостей этого не заменяют. Даже действительная подпись EXE не гарантирует отсутствия предупреждений о репутации файла.

[Варианты подписи Microsoft](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options) · [Репутация SmartScreen](https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation)
