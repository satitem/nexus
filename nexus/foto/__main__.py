"""python -m nexus.foto "kedi fotoğrafı" [--adet 4] [--tohum N] [--cikti yol/ad] [--kural] [--kucuk]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nexus.foto",
                                 description="nexus-foto: Türkçe istemden fotoğraf (kendi sinir ağı, PNG)")
    ap.add_argument("istem", nargs="+", help="fotoğraf istemi")
    ap.add_argument("--adet", type=int, help="fotoğraf sayısı (1-9, varsayılan istemden ya da 4)")
    ap.add_argument("--tohum", type=int, help="rastgelelik tohumu")
    ap.add_argument("--cikti", help="uzantısız çıktı yolu")
    ap.add_argument("--kural", action="store_true", help="sinir ağını kullanma (kurallı sahne çizimi)")
    ap.add_argument("--kucuk", action="store_true", help="4K'ya büyütme (eski küçük boyut: 256 / 640×360)")
    a = ap.parse_args(argv)
    from . import generate

    def prog(i: int, n: int) -> None:
        print("\r  piksel %d/%d" % (i, n), end="", file=sys.stderr, flush=True)

    res = generate(" ".join(a.istem), n=a.adet, seed=a.tohum, out_stem=Path(a.cikti) if a.cikti else None,
                   use_net=not a.kural, progress=prog, uhd=not a.kucuk)
    print(file=sys.stderr)
    print("%s · %d fotoğraf · %d×%d · %s · %.1f sn"
          % (res.subject or "sahne", res.count, res.width, res.height,
             "sinir ağı" if res.neural else "kurallı sahne", res.elapsed))
    for k, p in res.files.items():
        print("  %-5s %s" % (k, p))
    for n in res.notes:
        print("  not: " + n)
    return 0 if res.files else 1


if __name__ == "__main__":
    raise SystemExit(main())
