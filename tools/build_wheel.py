"""tools/build_wheel.py — nexus için çevrimdışı wheel (.whl) üretir.

İnternet gerektirmez (hatchling indirmeden, yalnızca standart kütüphaneyle): `nexus/` paketindeki
tüm dosyaları + dist-info (METADATA, WHEEL, entry_points.txt, RECORD) bir zip'e yazar.

    python tools/build_wheel.py                  # dist/nexus_ai-<sürüm>-py3-none-any.whl
    python -m pip install --user --no-deps --no-index --force-reinstall dist/nexus_ai-1.9.0-py3-none-any.whl
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import re
import sys
import zipfile
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"__pycache__"}
SKIP_SUFFIXES = {".pyc", ".pyo"}


def _version() -> str:
    text = (ROOT / "nexus" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', text)
    if not m:
        raise SystemExit("nexus/__init__.py içinde __version__ bulunamadı")
    return m.group(1)


def _pyproject_field(name: str, default: str = "") -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^%s\s*=\s*"([^"]*)"' % re.escape(name), text, re.M)
    return m.group(1) if m else default


def _deps() -> List[str]:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r"^dependencies\s*=\s*\[(.*?)\]", text, re.S | re.M)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else []


def _hash(data: bytes) -> str:
    return "sha256=" + base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode("ascii")


def _package_files() -> List[Tuple[str, Path]]:
    out = []
    for p in sorted((ROOT / "nexus").rglob("*")):
        if not p.is_file() or p.suffix in SKIP_SUFFIXES or SKIP_DIRS & set(p.parts):
            continue
        out.append((p.relative_to(ROOT).as_posix(), p))
    return out


def build(out_dir: Path) -> Path:
    version = _version()
    name = "nexus-ai"
    dist = "nexus_ai-%s" % version
    info = "%s.dist-info" % dist
    readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""
    meta = ["Metadata-Version: 2.1", "Name: %s" % name, "Version: %s" % version,
            "Summary: %s" % _pyproject_field("description"), "License: CC0-1.0",
            "Requires-Python: %s" % _pyproject_field("requires-python", ">=3.8")]
    meta += ["Requires-Dist: %s" % d for d in _deps()]
    meta += ["Description-Content-Type: text/markdown", "", readme]
    extra = {
        info + "/METADATA": "\n".join(meta).encode("utf-8"),
        info + "/WHEEL": ("Wheel-Version: 1.0\nGenerator: nexus-tools-build_wheel\n"
                          "Root-Is-Purelib: true\nTag: py3-none-any\n").encode("utf-8"),
        info + "/entry_points.txt": b"[console_scripts]\nnexus = nexus.main:main\n",
    }
    for name in ("LICENSE", "DATA_LICENSES.md"):
        lic = ROOT / name
        if lic.exists():
            extra[info + "/" + name] = lic.read_bytes()
    out_dir.mkdir(parents=True, exist_ok=True)
    whl = out_dir / ("%s-py3-none-any.whl" % dist)
    record = []
    with zipfile.ZipFile(whl, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arc, path in _package_files():
            data = path.read_bytes()
            zf.writestr(arc, data)
            record.append("%s,%s,%d" % (arc, _hash(data), len(data)))
        for arc, data in extra.items():
            zf.writestr(arc, data)
            record.append("%s,%s,%d" % (arc, _hash(data), len(data)))
        record.append("%s/RECORD,," % info)
        zf.writestr(info + "/RECORD", "\n".join(record) + "\n")
    return whl


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="nexus için çevrimdışı wheel üretir")
    ap.add_argument("--out", default=str(ROOT / "dist"), help="çıktı klasörü (varsayılan: dist/)")
    args = ap.parse_args(argv)
    whl = build(Path(args.out))
    n = len(zipfile.ZipFile(whl).namelist())
    print("Wheel hazır: %s (%d dosya, %.1f KB)" % (whl, n, whl.stat().st_size / 1024))
    print("Kurmak için: %s -m pip install --user --no-deps --no-index --force-reinstall \"%s\""
          % (Path(sys.executable).name, whl))
    return 0


if __name__ == "__main__":
    sys.exit(main())
