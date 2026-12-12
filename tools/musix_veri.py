"""SymbTr (Türk makam müziği nota derlemi) -> nexus-musix eğitim metni.

    python tools/musix_veri.py --kaynak symbtr-txt.tgz --cikti veri/

Kaynak: SymbTr txt klasörü ya da bu klasörü içeren .tgz (MTG/SymbTr, CC BY-NC-SA 4.0 — bkz.
DATA_LICENSES.md). Her eser nexus/music/score.py biçimine çevrilir:

    ♪ makam:hicaz form:sarki usul:aksak tempo:76
    # ZEMİN
    327 8 Bir
    ...

Çıktılar:
  musix.txt          eğitim metni (eserler boş satırla ayrılır)
  musix-sinama.txt   ayrı tutulan eserler (~%3; ağın ezberleyip ezberlemediğini ölçmek için)
  musix-ozet.json    makam / usul / form sayıları
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import sys
import tarfile
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import median
from typing import Iterator, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from nexus.music.score import MAX_DUR, MIN_DUR, Note, Score, encode  # noqa: E402

NOTE_CODES = {"9"}          # SymbTr "Kod" 9: nota / sus
USUL_CODE = "51"            # Kod 51: usul adı (Soz1)
_UPPER_TR = str.maketrans("iı", "İI")


def is_label(s: str) -> bool:
    """Büyük harfli bölüm etiketi mi (ZEMİN, NAKARAT, SAZ, ARANAĞME ...)?"""
    t = s.strip().rstrip(".:")
    letters = [c for c in t if c.isalpha()]
    return len(letters) >= 3 and all(c.isupper() for c in letters)


def syllable(raw: str) -> str:
    """SymbTr hecesini biçime çevirir: "ha" -> "ha-", "ber " -> "ber", "ler_" -> "ler_"."""
    if not raw or raw.strip() in ("", ".", "-"):
        return ""
    core = raw.strip().replace(" ", "")
    if not core:
        return ""
    if raw.endswith(" "):
        return core
    if core.endswith("_"):
        return core
    return core + "-"


def parse_name(name: str) -> Tuple[str, str, str]:
    """"hicaz--sarki--aksak--ad--besteci.txt" -> (makam, form, usul)."""
    parts = Path(name).stem.split("--")
    parts += [""] * (3 - len(parts))
    return parts[0], parts[1], parts[2]


def convert(name: str, text: str) -> Optional[Score]:
    makam, form, usul = parse_name(name)
    rows = list(csv.reader(io.StringIO(text), delimiter="\t"))
    if len(rows) < 2:
        return None
    head = [h.strip() for h in rows[0]]
    try:
        ci = {k: head.index(k) for k in ("Kod", "Koma53", "Pay", "Payda", "Ms", "Soz1")}
    except ValueError:
        return None
    sc = Score(makam=makam, usul=usul, form=form)
    ms_per_whole: List[float] = []
    label = ""
    for r in rows[1:]:
        if len(r) <= max(ci.values()):
            continue
        kod = r[ci["Kod"]].strip()
        soz = r[ci["Soz1"]]
        if kod not in NOTE_CODES:
            continue
        try:
            k = int(r[ci["Koma53"]])
            d = Fraction(int(r[ci["Pay"]]), int(r[ci["Payda"]]))
        except (ValueError, ZeroDivisionError):
            continue
        if not (MIN_DUR <= d <= MAX_DUR):
            continue
        syl = ""
        if soz.strip() and is_label(soz):
            label = soz.strip().rstrip(".:").translate(_UPPER_TR)[:24]
        else:
            syl = syllable(soz)
        pitch = None if k < 0 else k
        sc.notes.append(Note(pitch, d, syl if pitch is not None else "", label))
        label = ""
        try:
            ms = float(r[ci["Ms"]])
            if ms > 0:
                ms_per_whole.append(ms / float(d))
        except ValueError:
            pass
    if len(sc.notes) < 8:
        return None
    if ms_per_whole:
        whole = median(ms_per_whole)
        sc.tempo = int(round(240000.0 / whole / 2.0) * 2) if whole > 0 else 72
        sc.tempo = max(30, min(240, sc.tempo))
    return sc


def iter_sources(src: Path, exclude: Optional[Path] = None) -> Iterator[Tuple[str, str]]:
    if src.is_dir():
        ex = exclude.resolve() if exclude else None
        for p in sorted(src.rglob("*.txt")):
            if ex is not None and ex in p.resolve().parents:
                continue                                # çıktı klasörü kaynağın içindeyse kendini okumasın
            yield p.name, p.read_text(encoding="utf-8", errors="replace")
        return
    with tarfile.open(src, "r:*") as tf:
        for m in sorted(tf.getmembers(), key=lambda m: m.name):
            if not m.isfile() or not m.name.endswith(".txt") or "/txt/" not in "/" + m.name:
                continue
            f = tf.extractfile(m)
            if f is not None:
                yield os.path.basename(m.name), f.read().decode("utf-8", errors="replace")


def held_out(name: str, every: int = 33) -> bool:
    return int(hashlib.md5(name.encode("utf-8")).hexdigest()[:8], 16) % every == 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SymbTr -> nexus-musix eğitim metni")
    ap.add_argument("--kaynak", required=True, help="SymbTr txt klasörü ya da .tgz")
    ap.add_argument("--cikti", required=True, help="çıktı klasörü (sinir_veri ile aynı)")
    ap.add_argument("--sinama-her", type=int, default=33, help="her N eserden biri sınamaya (~%%3)")
    a = ap.parse_args(argv)
    out = Path(a.cikti)
    out.mkdir(parents=True, exist_ok=True)
    stats = {"makam": Counter(), "usul": Counter(), "form": Counter()}
    n_ok = n_bad = n_val = notes = 0
    with open(out / "musix.txt", "w", encoding="utf-8", newline="\n") as ft, \
            open(out / "musix-sinama.txt", "w", encoding="utf-8", newline="\n") as fv:
        for name, text in iter_sources(Path(a.kaynak), out):
            sc = convert(name, text)
            if sc is None:
                n_bad += 1
                continue
            val = held_out(name, a.sinama_her)
            (fv if val else ft).write(encode(sc) + "\n")
            n_ok += 1
            n_val += int(val)
            notes += len(sc.notes)
            for k in stats:
                stats[k][getattr(sc, k)] += 1
    summary = {"eser": n_ok, "atlanan": n_bad, "sinama_eser": n_val, "nota": notes,
               "kaynak": "SymbTr (MTG, CC BY-NC-SA 4.0)",
               **{k: dict(v.most_common()) for k, v in stats.items()}}
    (out / "musix-ozet.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    size = (out / "musix.txt").stat().st_size / 1e6
    print(f"musix: {n_ok} eser ({n_val} sınama), {n_bad} atlandı, {notes:,} nota · musix.txt {size:.1f} MB · "
          f"{len(stats['makam'])} makam, {len(stats['usul'])} usul", flush=True)
    return 0 if n_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
