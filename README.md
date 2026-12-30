# PagesX

**Open, edit, and print Apple Pages documents on Windows and Linux.** PagesX works locally, without an Apple ID or a cloud conversion service. Choose English or Russian in Settings (Ctrl+,). Your document stays open when you switch.

[Website](https://starteamruoff-lgtm.github.io/PagesX/) · **English** · [Русский](README.ru.md) · [Release notes](https://github.com/starteamruoff-lgtm/PagesX/releases/tag/v1.2.0) · [Report an issue](https://github.com/starteamruoff-lgtm/PagesX/issues)

[**Download for Windows x64**](https://github.com/starteamruoff-lgtm/PagesX/releases/download/v1.2.0/PagesX-1.2.0-Windows-x64.exe) · [**Download for Linux x86-64**](https://github.com/starteamruoff-lgtm/PagesX/releases/download/v1.2.0/PagesX-1.2.0-Linux-x86_64.AppImage)

![PagesX displaying a Pages document with an outline, a photograph, and editable text on Windows](docs/screenshots/editor-en.png)

## Try PagesX

**Windows** — Run the portable EXE. Version 1.2.0 uses a self-signed PagesX certificate, so Windows may display an unknown publisher warning. See [Code signing policy](#code-signing-policy) for verification details.

**Linux** — Make the AppImage executable and launch it from your downloads directory.

```sh
chmod +x PagesX-1.2.0-Linux-x86_64.AppImage
./PagesX-1.2.0-Linux-x86_64.AppImage
```

If FUSE is unavailable, run the AppImage with `--appimage-extract-and-run`. Printing to a physical device on Linux requires a configured CUPS printer.

### Explore the included sample

1. Choose **Open sample** on the start screen. PagesX opens a travel journal with photographs and section headings.
2. Select a heading in **Outline** to jump to that section. Edit a sentence or press **F9** for reading mode.
3. Press **Ctrl+P** to preview the pages. Choose **Save PDF** or **Select printer…**.

To work on your own document, drag a `.pages` or UTF-8 `.txt` file into the window. If your Mac saved a `.pages` document as a folder, use **Ctrl+Alt+O** to open the package.

| Action | Shortcut |
| --- | --- |
| Open a file or create a document | Ctrl+O or Ctrl+N |
| Save a separate `.pages` copy | Ctrl+S |
| Export to Pages, PDF, DOCX, HTML, or TXT | Ctrl+Shift+S |
| Find or replace text | Ctrl+F or Ctrl+H |
| Compare versions or recover a draft | Ctrl+Alt+H |
| Search commands | Ctrl+K |
| Change window style, theme, or accent color | Ctrl+, |

<details>
<summary>Start screen, print preview, and appearance settings</summary>

![Start screen in dark mode](docs/screenshots/home-night-en.png)
![Print preview with page navigation](docs/screenshots/print-en.png)
![Window style and color preferences](docs/screenshots/prefs-en.png)

</details>

## What survives editing?

PagesX edits the main text of modern Pages documents and can display embedded images, table data, and available previews. When saving edits to a supported native document, it checks the saved text and compares the original attachments with the copy.

Older Pages ’09 documents and layouts without a main text flow may be imported as simplified text and saved using a new template. Complex layouts, fonts, and formulas can change. Keep the original and check important copies in Apple Pages before sharing them. Password-protected documents require an unencrypted copy.

Autosave is enabled by default. Local recovery history can include copies of original documents. Use **Ctrl+Alt+H** to manage it.

## Run from source

PagesX uses Python 3.12 and PySide6. From a checkout of this repository, create a virtual environment and install the pinned dependencies.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/pagesx.py
```

**Linux**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/pagesx.py
```

### Test and contribute

With the virtual environment active, run the test suite from the repository root.

```sh
python -m unittest discover -s tests -v
```

On a headless Linux machine, set `QT_QPA_PLATFORM=offscreen` first. The suite covers document import and export, recovery, navigation, and print preview.

For a [bug report](https://github.com/starteamruoff-lgtm/PagesX/issues/new/choose), include the OS, PagesX version, steps to reproduce, and expected result. If the problem depends on a document, share a minimal example without private content. For a pull request, include a regression test when practical.

[Give feedback](https://github.com/starteamruoff-lgtm/PagesX/issues/new/choose) · [Privacy](https://starteamruoff-lgtm.github.io/PagesX/privacy.html) · [Windows and Linux builds](https://github.com/starteamruoff-lgtm/PagesX/actions/workflows/build.yml)

GitHub Actions runs tests on both platforms, packages the app, and runs its self-test. Workflow artifacts are unsigned builds for testing. Use the signed files on the release page for normal use.

## Code signing policy

Release 1.2.0 includes detached SHA-256 signatures for the Windows executable, Linux AppImage, source archive, and checksum list. Download the matching `.sig` from the [release assets](https://github.com/starteamruoff-lgtm/PagesX/releases/tag/v1.2.0). To check the Linux build from the repository root with OpenSSL, run the following command with both downloaded files in that directory.

```sh
openssl dgst -sha256 -verify docs/signing/PagesX.pem -signature PagesX-1.2.0-Linux-x86_64.AppImage.sig PagesX-1.2.0-Linux-x86_64.AppImage
```

A successful check confirms that the file matches the signature for the [project key](docs/signing/PagesX.pem). The certificate is self-signed and does not independently verify the publisher's identity.

## Documentation in Russian

[User guide](docs/GUIDE.md) · [File compatibility](docs/COMPATIBILITY.md) · [Build instructions](docs/BUILD.md) · [Signature verification](docs/SIGNING.md) · [Release notes](docs/RELEASE.md)

## License

The original PagesX code and documentation are available under the [MIT License](LICENSE). Third-party libraries, fonts, and other bundled components retain their own licenses. See [third-party notices](licenses/NOTICE.txt) and the [python-pages license](src/pages/LICENSE).

PagesX is an independent project and is not affiliated with Apple Inc.
