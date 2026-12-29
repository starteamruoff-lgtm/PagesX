# PagesX 0.4.0 Beta

Choose the download for your operating system under **Assets**. Each build includes Python and Qt. You can open documents offline without an Apple account.

| System | Download | Start |
| --- | --- | --- |
| Windows 10 or 11, x64 | PagesX-0.4.0-Windows-x64.exe | Double-click the file. The build is unsigned. |
| Linux, x86-64 | PagesX-0.4.0-Linux-x86_64.AppImage | Allow execution in the file properties, then double-click. |

## What's new

- Start with a clean home screen. Open a file, drop it into the window or create a blank document. The Iceland example is optional.
- Navigate with a clickable document outline. Use F9 to read without the editing toolbar and Ctrl+Shift+H to return home.
- Try the redesigned workspace, paragraph styles, Inter and PT Serif, and two new AI-generated landscapes in the sample.


- Open **Настройки** with **Ctrl+,** to choose a Windows, Linux or macOS-style interface. Changes take effect immediately after you click **Готово**.
- Windows defaults to native window controls on Windows. The Linux layout uses round buttons on the right. The macOS layout keeps the glass panels and controls on the left.
- Each layout supports light, dark and system themes. You can keep a white page in dark mode.
- Changing the layout preserves edits, the cursor position and undo history.

## Linux launch

~~~sh
chmod +x PagesX-0.4.0-Linux-x86_64.AppImage
./PagesX-0.4.0-Linux-x86_64.AppImage
~~~

If FUSE is unavailable, add the argument `--appimage-extract-and-run`. A graphical Linux desktop with Qt platform dependencies is required.

## Beta notes

The interface is in Russian. Saving a .pages copy is experimental. Check important documents in Apple Pages before sharing them. Complex layouts, fonts, and tables may differ from the original. Password-protected documents are unsupported.
