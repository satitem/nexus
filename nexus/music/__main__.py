"""python -m nexus.music "hicaz makamında hüzünlü bir şarkı" [--saniye 60] [--cikti yol/ad] [--kural]"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m nexus.music",
                                 description="nexus-musix: metinden Türkçe şarkı (WAV / MP3 / MIDI / güfte)")
    ap.add_argument("istem", nargs="+", help="şarkı istemi")
    ap.add_argument("--saniye", type=float, help="süre (en çok 180)")
    ap.add_argument("--tohum", type=int, help="rastgelelik tohumu")
    ap.add_argument("--cikti", help="uzantısız çıktı yolu")
    ap.add_argument("--kural", action="store_true", help="sinir ağını kullanma (kural tabanlı besteci)")
    a = ap.parse_args(argv)
    from . import MAKAMS, USULS, generate

    def prog(i: int, n: int) -> None:
        print("\r  ses üretiliyor %d/%d" % (i, n), end="", file=sys.stderr, flush=True)

    res = generate(" ".join(a.istem), seconds=a.saniye, seed=a.tohum,
                   out_stem=Path(a.cikti) if a.cikti else None, use_net=not a.kural, progress=prog)
    print(file=sys.stderr)
    s = res.spec
    print("%s · %s · %s · tempo %d · %.0f sn · %s · %.1f sn"
          % (res.title, MAKAMS[s.makam].name, USULS[s.usul].name, res.score.tempo, res.seconds,
             "sinir ağı" if res.neural else "kural", res.elapsed))
    for k, p in res.files.items():
        print("  %-4s %s" % (k, p))
    for n in res.notes:
        print("  not: " + n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
