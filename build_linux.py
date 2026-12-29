# Python · build_linux.py · Linux x86_64 AppImage builder · Python 3.12
"""Assemble a type-2 AppImage using the pinned interpreter and local wheels."""

from pathlib import Path
import argparse, io, tarfile, zipfile, hashlib, subprocess, shutil, tempfile

ROOT = Path(__file__).resolve().parent
RUNTIME_SHA = "482ab7e324d42b0701f9ae88a8a86e9591b84a9a89d69e91d760796474609aad"


def add(t, name, data, mode=0o644):
    entry = tarfile.TarInfo(name)
    entry.mode = mode
    entry.size = len(data)
    t.addfile(entry, io.BytesIO(data))


def make_tar(path, python, wheels):
    if hashlib.sha256(python.read_bytes()).hexdigest() != RUNTIME_SHA:
        raise ValueError("Linux Python archive did not match the expected release")
    with tarfile.open(path, "w", format=tarfile.GNU_FORMAT) as t:
        with tarfile.open(python) as r:
            for m in r:
                if not (m.name.startswith("python/") or m.name == "python"):
                    raise ValueError(m.name)
                t.addfile(m, r.extractfile(m) if m.isfile() else None)
        for wheel in sorted(wheels.glob("*.whl")):
            with zipfile.ZipFile(wheel) as z:
                for item in z.infolist():
                    name = item.filename
                    if item.is_dir():
                        continue
                    if (
                        ".data/" in name
                        or name.startswith("/")
                        or ".." in Path(name).parts
                    ):
                        raise ValueError(name)
                    data = z.read(item)
                    add(
                        t,
                        "python/lib/python3.12/site-packages/" + name,
                        data,
                        0o755 if data.startswith(b"\x7fELF") else 0o644,
                    )
        for key in [
            "AppRun",
            "PagesX.desktop",
            "pagesx.py",
            "theme.py",
            "workspace.py",
            "home.py",
            "visual.py",
            "aurora.png",
            "glass.py",
            "design.py",
            "document.py",
            "engine.py",
            "ui.py",
            "Iceland.pages",
            "icon.png",
            "README.md",
            "requirements.txt",
        ]:
            data = (ROOT / key).read_bytes()
            if key == "AppRun":
                data = data.replace(b"\r\n", b"\n")
            add(t, key, data, 0o755 if key == "AppRun" else 0o644)
        for sub in ["licenses", "pages", "screenshots", "fonts"]:
            for f in (ROOT / sub).rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts:
                    add(t, f.relative_to(ROOT).as_posix(), f.read_bytes())
        for name in ["PagesX.png", ".DirIcon"]:
            add(t, name, (ROOT / "icon.png").read_bytes())


def combine(runtime, squash, out):
    data = runtime.read_bytes()
    if data[:4] != b"\x7fELF" or data[8:11] != b"AI\x02":
        raise ValueError("Expected a type-2 AppImage runtime")
    with squash.open("rb") as payload, out.open("xb") as dest:
        dest.write(data)
        shutil.copyfileobj(payload, dest)
    out.chmod(0o755)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("python", type=Path)
    parser.add_argument("wheels", type=Path)
    parser.add_argument("runtime", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as w:
        tmp = Path(w)
        make_tar(tmp / "app.tar", args.python, args.wheels)
        (tmp / "app").mkdir()
        subprocess.run(["tar", "-xf", tmp / "app.tar", "-C", tmp / "app"], check=True)
        subprocess.run(
            [
                "mksquashfs",
                tmp / "app",
                tmp / "fs",
                "-noappend",
                "-comp",
                "zstd",
                "-Xcompression-level",
                "2",
                "-b",
                "131072",
                "-all-root",
                "-no-xattrs",
            ],
            check=True,
        )
        combine(args.runtime, tmp / "fs", Path("PagesX-0.4.0-Linux-x86_64.AppImage"))
