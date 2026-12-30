# Проверка сборок PagesX 1.0

В [релизе](https://github.com/starteamruoff-lgtm/PagesX/releases/tag/v1.0.0) скачайте нужный файл и файл с таким же именем и суффиксом .sig. Подписаны EXE, AppImage, архив PagesX-1.0.0-Source.zip и список SHA256SUMS.txt. Автоматические архивы GitHub «Source code» формирует сам GitHub. Для проверки используйте именной ZIP проекта.

В EXE также встроена подпись Authenticode. Сертификат проекта самоподписанный. Windows может показывать неизвестного издателя или недоверенную цепочку. Не добавляйте сертификат проекта в доверенные корневые центры. Ключ подтверждает целостность относительно опубликованного сертификата. Независимой проверки личности издателя центром сертификации нет.

## Отпечаток сертификата SHA-256

~~~text
C34E32A6413ACBC4B804DFBF085D1CFA76E5BB56CA7911C3586630EB83048FFB
~~~

[Публичный сертификат DER](signing/PagesX.cer) · [Открытый ключ PEM](signing/PagesX.pem)

Сверьте отпечаток с известной вам копией. Для OpenSSL можно получить ключ прямо из проверенного сертификата.

~~~sh
openssl dgst -sha256 PagesX.cer
openssl x509 -inform DER -in PagesX.cer -pubkey -noout -out PagesX.pem
openssl dgst -sha256 -verify PagesX.pem -signature PagesX-1.0.0-Linux-x86_64.AppImage.sig PagesX-1.0.0-Linux-x86_64.AppImage
~~~

Ожидаемый результат — Verified OK. Для других сборок подставьте соответствующие имена файла и подписи. Используется RSA-3072 с PKCS#1 v1.5 и SHA-256. В Linux подпись отдельная. Оболочка AppImage её автоматически не проверяет.

## Windows PowerShell

Скачайте EXE, его .sig и PagesX.cer в одну папку и выполните команды в ней.

~~~powershell
$file = (Resolve-Path .\PagesX-1.0.0-Windows-x64.exe).Path
$certPath = (Resolve-Path .\PagesX.cer).Path
$expected = 'C34E32A6413ACBC4B804DFBF085D1CFA76E5BB56CA7911C3586630EB83048FFB'
if ((Get-FileHash $certPath -Algorithm SHA256).Hash -ne $expected) { throw 'Wrong certificate' }
$cert = [Security.Cryptography.X509Certificates.X509Certificate2]::new($certPath)
$rsa = [Security.Cryptography.X509Certificates.RSACertificateExtensions]::GetRSAPublicKey($cert)
$signature = [IO.File]::ReadAllBytes("$file.sig")
$data = [IO.File]::OpenRead($file)
try {
    $ok = $rsa.VerifyData($data, $signature, [Security.Cryptography.HashAlgorithmName]::SHA256, [Security.Cryptography.RSASignaturePadding]::Pkcs1)
    if (!$ok) { throw 'Signature mismatch' }
    'Verified OK'
} finally {
    $data.Dispose()
    $rsa.Dispose()
}
Get-AuthenticodeSignature -FilePath $file | Select-Object Status, SignerCertificate
~~~

Последняя команда выводит отдельно состояние доверия Windows к встроенной подписи. Если открытый ключ не совпадает, подпись не проверяется или файл повреждён, скачайте файлы той же версии повторно и проверьте их до запуска.

## Проверка всех загрузок

В каталоге с тремя основными файлами, списком, его подписью и проверенным ключом выполните команды.

~~~sh
openssl dgst -sha256 -verify PagesX.pem -signature PagesX-1.0.0-SHA256SUMS.txt.sig PagesX-1.0.0-SHA256SUMS.txt && sha256sum -c PagesX-1.0.0-SHA256SUMS.txt
~~~

Подробности доступны в документации [OpenSSL dgst](https://docs.openssl.org/3.0/man1/openssl-dgst/) и [Microsoft SignTool](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool).
