"""Builds the two downloads in dist/. Run with 64-bit Python on Windows:  py build.py

Each zip carries its own small copy of the Python that ran this script, so the people installing it need nothing else.
"""
import py_compile
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, DIST, PY = ROOT / "src", ROOT / "dist", Path(sys.base_prefix)
APP = ["cablebox.py", "qr.py", "icon.py", "mdns.py", "tv.js", "tv.html", "remote.html", "Start Cable Box.bat",
       "Install.bat", "install.ps1"]
EDITIONS = {"tv": "MDE-Cable-Box-TV-Browser", "wireless": "MDE-Cable-Box-Wireless-Display"}
DLLS = ["_ctypes.pyd", "_hashlib.pyd", "_queue.pyd", "_socket.pyd", "_ssl.pyd", "select.pyd", "unicodedata.pyd",
        "libcrypto-3.dll", "libffi-8.dll", "libssl-3.dll"]
SKIP = {"test", "idlelib", "tkinter", "turtledemo", "ensurepip", "site-packages", "__pycache__", "pydoc_data",
        "sqlite3", "venv", "unittest"}


def runtime(to):
    """A small private Python: the interpreter, the modules it needs, and its license."""
    to.mkdir()
    tag = f"python{sys.version_info.major}{sys.version_info.minor}"
    for f in ["python.exe", f"{tag}.dll", "vcruntime140.dll", "vcruntime140_1.dll", "LICENSE.txt"]:
        shutil.copy(PY / f, to)
    for f in DLLS:
        shutil.copy(PY / "DLLs" / f, to)
    # Look for modules only here and in the app's own folder, never in another Python on the PC.
    (to / f"{tag}._pth").write_text(f"{tag}.zip\n.\n..\n")
    lib = PY / "Lib"
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(to / f"{tag}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        out = Path(tmp) / "m.pyc"
        for f in sorted(lib.rglob("*.py")):
            rel = f.relative_to(lib)
            if SKIP.isdisjoint(rel.parts):
                py_compile.compile(str(f), str(out), dfile=str(rel), doraise=True, optimize=0)
                z.write(out, rel.with_suffix(".pyc").as_posix())


def main():
    if sys.platform != "win32" or sys.maxsize < 2**32:
        sys.exit("Build this with 64-bit Python on Windows.")
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        runtime(Path(tmp) / "runtime")
        for edition, name in EDITIONS.items():
            target = DIST / f"{name}.zip"
            with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
                for f in APP:
                    z.write(SRC / f, f"{name}/{f}")
                z.write(SRC / f"READ ME FIRST ({edition}).txt", f"{name}/READ ME FIRST.txt")
                z.writestr(f"{name}/edition.txt", edition)
                for f in sorted((Path(tmp) / "runtime").iterdir()):
                    z.write(f, f"{name}/runtime/{f.name}")
            print(f"{target.relative_to(ROOT)}  {target.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
