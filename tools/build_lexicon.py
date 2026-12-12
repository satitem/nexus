"""tools/build_lexicon.py — nexus'un 500.000 kelimelik ek sözlüğünü yerel kaynaklardan üretir.

    python tools/build_lexicon.py --vikipedi yerel_veri/vikipedi_kelimeler.tsv.gz

Kaynaklar (internet gerekmez; Vikipedi kelime sıklıkları `tools/build_wiki.py` çıktısıdır):
  1. Vosk konuşma tanıma modellerinin sözlükleri (Alpha Cephei, Apache 2.0) — Türkçe ve İngilizce;
     ses modelinin gramer dosyasına (Gr.fst) gömülü kelime tablosundan okunur. Varsayılan yol:
     Phasmophobia oyununun StreamingAssets/LanguageModels klasörü (orada hazır kurulu).
  2. Türkçe Vikipedi kelime sıklıkları (en az 3 kez geçenler), en sıktan başlayarak.
Zaten bilinen kelimeler (60.000'lik sözlük + 150.000'lik kelime bankası) çıkarılır; kalanlardan
tam olarak --hedef (varsayılan 500.000) kelime seçilir. Çıktı belirlenimcidir (gzip mtime=0).
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import re
import struct
import sys
import time
from pathlib import Path
from typing import Dict, Iterator, List, Set, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nexus import textutil, wordbank  # noqa: E402

VOSK_DEFAULT = (r"C:\Program Files (x86)\Steam\steamapps\common\Phasmophobia\Phasmophobia_Data"
                r"\StreamingAssets\LanguageModels")
TRX = re.compile(r"^[a-zçğıöşüâîû]{2,25}$")
ENX = re.compile(r"^[a-z]{2,25}$")
JUNK = re.compile(r"(.)\1\1|^[^aeıioöuüâîû]+$")
# Viki işaretlemesi artıkları (tablo/biçim öznitelikleri) — kelime sayılmaz
MARKUP = set("""colspan rowspan bgcolor valign nowrap cellpadding cellspacing wikitable sortable
collapsible collapsed mw plainlist hlist thumb upright frameless px nbsp ndash mdash align style
width height border class font span div center left right ref references reflist sfn cite
defaultsort displaytitle noinclude includeonly onlyinclude nowiki gallery imagemap""".split())


def vosk_symbols(path: Path) -> List[str]:
    """Kaldi/OpenFst gramer dosyasına gömülü çıkış sembol tablosu (kelimeler)."""
    data = path.read_bytes()
    i = data.find(b"\x05\x00\x00\x00<eps>")
    if i < 8:
        return []
    size = struct.unpack("<q", data[i - 8:i])[0]
    out, p = [], i
    for _ in range(size):
        n = struct.unpack("<i", data[p:p + 4])[0]
        p += 4
        out.append(data[p:p + n].decode("utf-8", "replace"))
        p += n + 8
    return out


def core_words() -> Set[str]:
    have = set()
    raw = gzip.decompress((ROOT / "nexus" / "data" / "vocab60k.tsv.gz").read_bytes()).decode("utf-8")
    for line in raw.splitlines():
        if line:
            have.add(textutil.tr_lower(line.split("\t")[0]))
    return have


def bank_words() -> Set[str]:
    return {textutil.tr_lower(r["kelime"]) for r in wordbank.iter_records()}


def known_words() -> Set[str]:
    return core_words() | bank_words()


def wiki_counts(path: Path) -> Iterator[Tuple[str, int]]:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            w, _, n = line.rstrip("\n").partition("\t")
            if w and n.isdigit():
                yield w, int(n)


def build(vosk_dir: Path, wiki_path: Path, target: int, out_dir: Path) -> Dict[str, object]:
    t0 = time.time()
    have = known_words()
    chosen: Dict[str, Tuple[str, int]] = {}
    counts = {"vosk_tr": 0, "vosk_en": 0, "vikipedi": 0}
    tr_file = vosk_dir / "Turkish" / "Gr.fst"
    en_file = vosk_dir / "English" / "graph" / "Gr.fst"
    for label, src, path, rx, lower in (("vosk_tr", "vt", tr_file, TRX, textutil.tr_lower),
                                        ("vosk_en", "ve", en_file, ENX, str.lower)):
        if not path.exists():
            print("  uyarı: %s yok (%s) — atlandı" % (label, path))
            continue
        for w in vosk_symbols(path):
            w = lower(w.strip("'"))
            if rx.match(w) and not JUNK.search(w) and w not in have and w not in chosen:
                chosen[w] = (src, 0)
                counts[label] += 1
    if len(chosen) > target:
        raise SystemExit("Vosk kelimeleri hedefi aşıyor; hedefi büyüt")
    if wiki_path and wiki_path.exists():
        for w, n in wiki_counts(wiki_path):
            if len(chosen) >= target:
                break
            if n < 3 or w in have or w in chosen or w in MARKUP or not TRX.match(w) or JUNK.search(w):
                continue
            chosen[w] = ("w", n)
            counts["vikipedi"] += 1
    else:
        print("  uyarı: Vikipedi kelime dosyası yok — yalnız Vosk")
    # Kelime bankası (1.4.3) da aynı dosyada aranabilsin: 'wb' kaynağı, 500.000'e sayılmaz.
    core = core_words()
    bank = {w: ("wb", 0) for w in bank_words() if w not in core and w not in chosen and TRX.match(w)}
    rows = sorted(list(chosen.items()) + list(bank.items()), key=lambda kv: kv[0].encode("utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        for w, (src, n) in rows:
            gz.write(("%s\t%s\t%d\n" % (w, src, n)).encode("utf-8"))
    (out_dir / "lexicon500k.tsv.gz").write_bytes(buf.getvalue())
    union_total = len(have | set(chosen))
    meta = {
        "sürüm": "1.5.0",
        "sayılar": {"toplam": len(chosen), **counts, "kelime_bankası_ek": len(bank)},
        "bilinen_önceki": len(have),
        "tüm_sözlük_farklı_kelime": union_total,
        "kaynaklar": {
            "vt/ve": "Vosk konuşma tanıma modelleri sözlüğü (Alpha Cephei, Apache 2.0)",
            "w": "Türkçe Vikipedi kelime sıklıkları, en az 3 geçiş (CC BY-SA 4.0)",
            "wb": "1.4.3 kelime bankası (Kaikki/Vikisözlük, CC BY-SA 3.0) — yalnız aranabilsin diye; 500.000'e sayılmaz",
        },
        "biçim": "kelime<TAB>kaynak<TAB>vikipedi_sayısı · UTF-8 bayt sıralı",
    }
    (out_dir / "metadata.json").write_bytes((json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    meta["süre_sn"] = round(time.time() - t0, 1)
    meta["bayt_gz"] = len(buf.getvalue())
    return meta


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="500.000 kelimelik ek sözlüğü yerel kaynaklardan üretir")
    ap.add_argument("--vosk", default=VOSK_DEFAULT, help="Vosk LanguageModels klasörü")
    ap.add_argument("--vikipedi", default=str(ROOT / "yerel_veri" / "vikipedi_kelimeler.tsv.gz"))
    ap.add_argument("--hedef", type=int, default=500000)
    ap.add_argument("--cikti", default=str(ROOT / "nexus" / "data" / "lexicon"))
    args = ap.parse_args(argv)
    meta = build(Path(args.vosk), Path(args.vikipedi), args.hedef, Path(args.cikti))
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
