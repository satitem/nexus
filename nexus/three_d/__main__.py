"""nexus-3d komut satırı.

    python -m nexus.three_d "kırmızı bir ev ve iki ağaç" [--cikti KLASÖR] [--bicim obj,stl,...] [--ac]
    python -m nexus.three_d --sekiller
"""

from __future__ import annotations

import argparse
import sys
import time
import webbrowser
from pathlib import Path
from typing import List, Optional


def main(argv: Optional[List[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except Exception:
            pass
    ap = argparse.ArgumentParser(prog="python -m nexus.three_d",
                                 description="nexus-3d: Türkçe metinden 3B model (OBJ, STL, glTF, PNG, HTML).")
    ap.add_argument("istem", nargs="*", help="ör. \"kırmızı bir ev ve iki ağaç\"")
    ap.add_argument("--cikti", "-o", help="çıktı klasörü (varsayılan: NEXUS_OUT/3d ya da ~/nexus-ciktilar/3d)")
    ap.add_argument("--bicim", "-b", default="obj,stl,gltf,html,png", help="virgülle biçimler: obj,stl,gltf,html,png")
    ap.add_argument("--tohum", type=int, default=None, help="rastgelelik tohumu (labirent, şehir, arazi)")
    ap.add_argument("--ac", action="store_true", help="HTML görüntüleyiciyi tarayıcıda aç")
    ap.add_argument("--sekiller", action="store_true", help="bilinen şekilleri listele")
    a = ap.parse_args(argv)
    from . import build_scene, export, shapes, capabilities
    from ..paths import slugify
    if a.sekiller:
        print(capabilities())
        print()
        for key, desc in shapes():
            print("  %-14s %s" % (key, desc))
        return 0
    text = " ".join(a.istem).strip()
    if not text:
        ap.print_help()
        return 2
    t0 = time.time()
    scene = build_scene(text, a.tohum)
    if scene is None:
        print("nexus-3d: bu istemde bilinen bir 3B şekil bulamadım. Liste için: python -m nexus.three_d --sekiller")
        return 1
    formats = [f.strip() for f in a.bicim.split(",") if f.strip()]
    stem = None
    if a.cikti:
        d = Path(a.cikti).expanduser()
        d.mkdir(parents=True, exist_ok=True)
        stem = d / slugify(scene.title, default="nexus-3d")
    try:
        files = export(scene, stem, formats)
    except ValueError as exc:
        print("nexus-3d: %s" % exc)
        return 2
    dt = time.time() - t0
    sx, sy, sz = scene.size()
    print("nexus-3d · %s" % scene.title)
    print("Anladıklarım: " + " · ".join(scene.understood))
    if scene.unknown:
        print("Anlamadıklarım: " + ", ".join(scene.unknown))
    for n in scene.notes:
        print("Not: " + n)
    print("Parça: %d · Üçgen: %d · Boyut: %.1f × %.1f × %.1f birim · %.2f sn"
          % (len(scene.parts), scene.tri_count(), sx, sy, sz, dt))
    for k, p in files.items():
        print("  %-5s %s" % (k, p))
    if a.ac and "html" in files:
        try:
            webbrowser.open(Path(files["html"]).resolve().as_uri())
        except Exception as exc:
            print("Tarayıcı açılamadı: %s" % exc)
    return 0


if __name__ == "__main__":
    sys.exit(main())
