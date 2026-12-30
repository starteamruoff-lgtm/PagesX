# Python · icons.py · PySide6 / Python 3.12 · Windows and Linux
"""Render the PagesX vector mark as PNG and a multi-resolution Windows icon."""

from pathlib import Path
import struct
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QBuffer, QIODevice

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from landscape import logo

if __name__ == "__main__":
    app = QApplication([])
    assets = root / "src/assets"
    sizes = [16, 24, 32, 48, 64, 128, 256]
    header = struct.pack("<HHH", 0, 1, len(sizes))
    payload = bytearray()
    for size in sizes:
        image = logo(size)
        buf = QBuffer()
        buf.open(QIODevice.WriteOnly)
        if not image.save(buf, "PNG"):
            raise OSError("PNG unavailable")
        data = bytes(buf.data())
        header += struct.pack(
            "<BBBBHHII",
            size % 256,
            size % 256,
            0,
            0,
            1,
            32,
            len(data),
            6 + 16 * len(sizes) + len(payload),
        )
        payload.extend(data)
    (assets / "icon.ico").write_bytes(header + payload)
    assert logo(512).save(str(assets / "icon.png"), "PNG")
    store = root / "packaging/windows/art"
    store.mkdir(exist_ok=True)
    for size in (44, 50, 150, 310):
        assert logo(size).save(str(store / f"Logo{size}.png"), "PNG")
    from PySide6.QtGui import QPixmap, QPainter

    wide = QPixmap(310, 150)
    wide.fill("#ecebff")
    painter = QPainter(wide)
    painter.drawPixmap(99, 19, logo(112))
    painter.end()
    if not wide.save(str(store / "Wide.png"), "PNG"):
        raise OSError("Unable to create the wide tile")
