"""python -m nexus.video "istem" — komut satırından video üretir."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional


def _size(s: str):
    try:
        w, h = s.lower().replace("×", "x").split("x")
        return int(w), int(h)
    except ValueError:
        raise argparse.ArgumentTypeError("boyut GENxYÜK biçiminde olmalı, ör. 480x270")


def main(argv: Optional[List[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    from . import capabilities, generate
    from ..paths import slugify

    ap = argparse.ArgumentParser(prog="python -m nexus.video",
                                 description="nexus-video: prosedürel metinden videoya (MP4, istenirse GIF)")
    ap.add_argument("istem", nargs="*", help="video istemi, ör. \"gece yağmurlu şehir\"")
    ap.add_argument("--saniye", type=float, help="süre (en çok 12)")
    ap.add_argument("--fps", type=int, help="kare/saniye (en çok 24)")
    ap.add_argument("--boyut", type=_size, help="GENxYÜK, ör. 480x270 (en çok 640x360)")
    ap.add_argument("--gif", action="store_true", help="MP4'e ek olarak GIF de üret")
    ap.add_argument("--mp4", action="store_true", help=argparse.SUPPRESS)   # eski seçenek: MP4 artık varsayılan
    ap.add_argument("--kareler", action="store_true", help="her kareyi PNG olarak da kaydet")
    ap.add_argument("--kucuk", action="store_true", help="4K'ya büyütme (MP4 ve afiş çizim boyutunda kalır)")
    ap.add_argument("--cikti", help="çıktı klasörü (varsayılan: nexus-ciktilar/video)")
    ap.add_argument("--tohum", type=int, help="rastgelelik tohumu (aynı tohum = aynı video)")
    ap.add_argument("--yetenekler", action="store_true", help="anladığı her şeyi listele")
    args = ap.parse_args(argv)

    if args.yetenekler:
        print(capabilities())
        return 0
    text = " ".join(args.istem).strip()
    if not text:
        ap.print_usage()
        print("Bir istem yaz, ör.: python -m nexus.video \"gün batımında denizde tekne\"")
        return 2
    formats = ["mp4", "png"] + (["gif"] if args.gif else []) + (["frames"] if args.kareler else [])
    out_stem = None
    if args.cikti:
        folder = Path(args.cikti).expanduser()
        folder.mkdir(parents=True, exist_ok=True)
        out_stem = folder / slugify(text)

    def progress(i: int, n: int) -> None:
        bar = int(24 * i / max(1, n))
        sys.stdout.write("\r  [%s%s] %d/%d kare" % ("#" * bar, "." * (24 - bar), i, n))
        sys.stdout.flush()

    print("nexus-video: %s" % text)
    res = generate(text, seconds=args.saniye, fps=args.fps, size=args.boyut, formats=formats,
                   out_stem=out_stem, seed=args.tohum, progress=progress, uhd=not args.kucuk)
    print()
    spec = res.spec
    print("Başlık      : %s" % spec.title)
    if spec.understood:
        print("Anladıklarım: %s" % ", ".join(spec.understood))
    if spec.unknown:
        print("Anlamadıklarım: %s" % ", ".join(spec.unknown))
    print("Video       : %g sn · %s · %d kare · %d fps · %.1f sn'de üretildi"
          % (res.seconds, res.size_text, res.frames, res.fps, res.elapsed))
    for k, p in res.files.items():
        print("  %-6s %s" % (k, p))
    for n in res.notes:
        print("  not: %s" % n)
    return 0 if res.files else 1


if __name__ == "__main__":
    sys.exit(main())
