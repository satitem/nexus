"""python -m nexus.webgen "kafem için menü sitesi yap" [--cikti YOL] [--tur TÜR] [--ac] [--turler]"""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from . import generate, kinds, open_in_browser, parse


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nexus.webgen",
                                 description="nexus webgen: Türkçe istemden tek dosyalık web sayfası üretir.")
    ap.add_argument("istem", nargs="*", help="sayfa tarifi, ör. \"kırmızı temalı portföy sitesi yap\"")
    ap.add_argument("--cikti", help="çıktı dosyası ya da klasörü (varsayılan: nexus-ciktilar/web)")
    ap.add_argument("--tur", help="türü zorla (ör. todo, game_snake); liste için --turler")
    ap.add_argument("--ac", action="store_true", help="üretince tarayıcıda aç")
    ap.add_argument("--turler", action="store_true", help="desteklenen türleri listele")
    a = ap.parse_args(argv)
    if a.turler:
        for key, desc in kinds():
            print("%-16s %s" % (key, desc))
        return 0
    text = " ".join(a.istem).strip()
    if not text and not a.tur:
        ap.print_help()
        return 2
    spec = parse(text or a.tur, force=True)
    if spec is None:
        print("İstem anlaşılamadı.", file=sys.stderr)
        return 1
    if a.tur:
        keys = [k for k, _ in kinds()]
        if a.tur not in keys:
            print("Bilinmeyen tür: %s (liste için --turler)" % a.tur, file=sys.stderr)
            return 2
        if spec.kind != a.tur:
            from .spec import KIND_BY_KEY
            info = KIND_BY_KEY[a.tur]
            spec.kind, spec.title, spec.subtitle = a.tur, (spec.title if text else info.title), info.subtitle
            spec.accent, spec.theme = info.accent, info.theme
    res = generate(spec, out_path=a.cikti)
    if res is None:
        print("Sayfa üretilemedi.", file=sys.stderr)
        return 1
    path, s, html = res
    print("Web sayfası hazır: %s  [%s, %.1f KB]" % (s.title, s.kind, len(html.encode("utf-8")) / 1024))
    print(str(path))
    for note in s.extra.get("notes") or []:
        print("Not: " + note)
    if a.ac and not open_in_browser(path):
        print("Tarayıcı açılamadı; dosyayı elle açın.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
