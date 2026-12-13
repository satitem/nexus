#!/usr/bin/env python3
"""tools/sinir_veri.py — nexus sinir ağları için eğitim verisi hazırlar.

Çıktılar (--cikti klasörüne):
  wiki.txt          Türkçe Vikipedi düz metni (nexus-core, nexus-deep)
  wiki-giris.txt    her maddenin giriş paragrafı (nexus-mini)
  kod.txt           kaynak kod: bu makinedeki Python dosyaları + nexus'un 135 dil paketindeki örnekler (nexus-code)
  video-kelime.tsv  "kelime<TAB>etiket" örnekleri (nexus-video)
  3d-kelime.tsv     "kelime<TAB>etiket" örnekleri (nexus-3d)

Vikipedi kaynağı: --dump (trwiki-...-pages-articles.xml.bz2) ya da --db (tools/build_wiki.py
ile kurulmuş vikipedi.db). Kelime örnekleri nexus'un kendi video/3B sözlüklerinden kurallı
üretilir (yazım hataları, ASCII yazım, Türkçe ekler) — dışarıdan veri gerekmez.

Örnek:
    python tools/sinir_veri.py --cikti sinir-veri --dump trwiki-latest-pages-articles.xml.bz2 --isci 8
    python tools/sinir_veri.py --cikti sinir-veri --db yerel_veri/vikipedi.db --wiki-mb 20 --kod-mb 5
"""

from __future__ import annotations

import argparse
import hashlib
import os
import random
import re
import sqlite3
import sys
import sysconfig
import time
import zlib
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from nexus.neural import NONE_LABEL  # noqa: E402
from nexus.textutil import fold_word, tr_lower  # noqa: E402

_HEAD = re.compile(r"^#+ *", re.M)


def _tidy(text: str) -> str:
    text = _HEAD.sub("", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _intro(text: str) -> str:
    para = text.split("\n\n", 1)[0].strip()
    return para if len(para) >= 60 else ""


# ------------------------------------------------------------------ Vikipedi
def _clean_item(item: Tuple[int, str, str]) -> Optional[Tuple[str, str]]:
    import build_wiki as BW
    _idx, title, raw = item
    if BW._DISAMBIG.search(raw[:4000]):
        return None
    text, _ = BW.clean(raw)
    if len(text) < 200:
        return None
    return title, _tidy(text)


def _articles_from_dump(dump: str, workers: int) -> Iterator[Tuple[str, str]]:
    import build_wiki as BW
    from multiprocessing import Pool

    def items():
        for i, (kind, title, raw) in enumerate(BW.pages(dump)):
            if kind == "page" and raw:
                yield i, title, raw

    if workers <= 1:
        for it in items():
            r = _clean_item(it)
            if r:
                yield r
        return
    with Pool(workers) as pool:
        for r in pool.imap(_clean_item, items(), chunksize=32):
            if r:
                yield r


def _articles_from_db(db: str) -> Iterator[Tuple[str, str]]:
    con = sqlite3.connect(db)
    try:
        for title, body in con.execute("SELECT title, body FROM pages ORDER BY id"):
            text = zlib.decompress(body).decode("utf-8", "replace")
            if len(text) >= 200:
                yield title, _tidy(text)
    finally:
        con.close()


def build_wiki(out: Path, articles: Iterable[Tuple[str, str]], max_chars: int, intro_max: int) -> Dict[str, int]:
    """wiki.txt'ye `max_chars`, wiki-giris.txt'ye `intro_max` karaktere kadar yazar."""
    n_w = n_i = arts = 0
    with open(out / "wiki.txt", "w", encoding="utf-8", newline="\n") as fw, \
            open(out / "wiki-giris.txt", "w", encoding="utf-8", newline="\n") as fi:
        for title, text in articles:
            arts += 1
            if n_w < max_chars:
                chunk = text + "\n\n"
                fw.write(chunk)
                n_w += len(chunk)
            intro = _intro(text)
            if intro and n_i < intro_max:
                fi.write(intro + "\n\n")
                n_i += len(intro) + 2
            if n_w >= max_chars and n_i >= intro_max:
                break
            if arts % 20000 == 0:
                print(f"  vikipedi: {arts} madde · wiki {n_w / 1e6:.0f} M · giriş {n_i / 1e6:.0f} M karakter", flush=True)
    return {"madde": arts, "wiki": n_w, "wiki-giris": n_i}


# ------------------------------------------------------------------ kod
def _code_roots() -> List[Path]:
    roots = []
    for key in ("stdlib", "purelib", "platlib"):
        p = sysconfig.get_paths().get(key)
        if p and Path(p).is_dir() and Path(p) not in roots:
            roots.append(Path(p))
    try:
        import site
        for p in site.getsitepackages() + [site.getusersitepackages()]:
            if Path(p).is_dir() and Path(p) not in roots:
                roots.append(Path(p))
    except Exception:
        pass
    return roots


def _lang_examples() -> List[str]:
    """nexus'un 135 dil paketindeki çalışan örnekler (görevler, sözdizimi, ekler)."""
    from nexus import langs
    from nexus.langs._schema import TASKS
    titles = {t.key: t.title for t in TASKS}
    out = []
    for pack in langs.all_packs():
        c = pack.comment or "#"
        for key, code in sorted(pack.snippets.items()):
            out.append(f"{c} {titles.get(key, key)} ({pack.name})\n{code.strip()}\n")
        for attr in ("syntax", "extras"):
            d = getattr(pack, attr, None)
            if isinstance(d, dict):
                for key, val in sorted(d.items()):
                    code = val if isinstance(val, str) else (val[-1] if isinstance(val, (tuple, list)) and val
                                                              and isinstance(val[-1], str) else "")
                    if code.strip():
                        out.append(f"{c} {key} ({pack.name})\n{code.strip()}\n")
    return out


def build_code(out: Path, max_chars: int, roots: Optional[Sequence[Path]] = None) -> Dict[str, int]:
    seen = set()
    n = files = 0
    examples = _lang_examples()
    once = sum(len(ex) + 1 for ex in examples)
    # Dil paketi örnekleri küçük ama değerli: verinin ~%25'i olacak kadar (en az 8 kez) tekrarlanır;
    # yoksa ağ 135 dilin söz dizimini değil, neredeyse yalnızca Python görür.
    reps = max(8, int(max_chars * 0.25) // max(1, once))
    with open(out / "kod.txt", "w", encoding="utf-8", newline="\n") as f:
        for _ in range(reps):
            for ex in examples:
                f.write(ex + "\n")
                n += len(ex) + 1
        for root in (roots or _code_roots()):
            for path in sorted(root.rglob("*.py")):
                if n >= max_chars:
                    break
                try:
                    if path.stat().st_size > 300_000:
                        continue
                    text = path.read_text("utf-8")
                except (OSError, UnicodeDecodeError, ValueError):
                    continue
                h = hashlib.md5(text.encode("utf-8")).digest()
                if h in seen or len(text) < 200:
                    continue
                seen.add(h)
                text = text.replace("\t", "    ").strip() + "\n\n\n"
                f.write(text)
                n += len(text)
                files += 1
    return {"kod": n, "dosya": files, "dil_örneği": len(examples), "tekrar": reps}


# ------------------------------------------------------------------ kelime örnekleri (video / 3B)
_ALPHA_TR = "abcçdefgğhıijklmnoöprsştuüvyz"
_WORD_OK = re.compile(r"^[a-zçğıöşüâîû]{3,24}$")


def _single(words: Iterable[str]) -> List[str]:
    out = []
    for w in words:
        w = tr_lower(str(w)).strip()
        if _WORD_OK.match(w) and w not in out:
            out.append(w)
    return out


def labels_3d() -> List[str]:
    from nexus.three_d import parse as T
    from nexus.three_d.objects import SHAPES
    words: List[str] = []
    for d in SHAPES.values():
        words += list(d.words)
    for table in ("COLORS", "MATERIALS", "SIZES", "NUMBER_WORDS", "PARAM_WORDS", "GON_WORDS",
                  "MEASURES", "UNITS", "RELATIONS", "LAYOUTS", "GROUNDS"):
        words += list(getattr(T, table, {}) or {})
    return _single(words)


def _pattern_words(p: str) -> List[str]:
    if p.startswith("re:"):
        s = p[3:]
        if any(ch in s for ch in "([|"):
            return []
        s = s.replace("\\b", "").replace("\\w*", "").replace("\\w+", "").replace(" ?", "")
        return [s] if re.fullmatch(r"[a-z]{3,24}", s) else []
    return [p] if re.fullmatch(r"[a-z]{3,24}", p) else []


def labels_video() -> List[str]:
    from nexus.video import prompt as P
    words: List[str] = []
    for row in P._VOCAB:
        for p in row[4]:
            words += _pattern_words(p)
    for row in getattr(P, "_SHAPES3D", []):
        for p in row[2]:
            words += _pattern_words(p)
    words += list(P._COLORS) + list(P._NUMBERS) + list(P._SIZE_WORDS)
    return _single(words)


def _harmony(w: str) -> Tuple[bool, bool]:
    for ch in reversed(w):
        if ch in "aıou":
            return True, ch in "ou"
        if ch in "eiöü":
            return False, ch in "öü"
    return False, False


_SUFFIXES = ["lAr", "I", "A", "DA", "DAn", "In", "lA", "lI", "lArI", "lArA", "lArDA", "SI", "sIz", "cIk", "DAki"]


def _suffix(w: str, rng: random.Random) -> str:
    back, rnd = _harmony(w)
    pat = rng.choice(_SUFFIXES)
    vowel_end = w[-1] in "aeıioöuü"
    out = []
    for i, ch in enumerate(pat):
        if ch == "A":
            out.append("a" if back else "e")
        elif ch == "I":
            out.append(("u" if rnd else "ı") if back else ("ü" if rnd else "i"))
        elif ch == "D":
            out.append("t" if (i == 0 and w[-1] in "fstkçşhp") else "d")
        elif ch == "S":
            if vowel_end:
                out.append("s")
        else:
            out.append(ch)
    suf = "".join(out)
    if vowel_end and suf[:1] in "aeıiuü" and pat[0] in "AI":
        suf = ("y" if pat in ("A", "I") else "n") + suf
    return w + suf


def _typo(w: str, rng: random.Random) -> str:
    if len(w) < 3:
        return w
    i = rng.randrange(len(w))
    op = rng.random()
    if op < 0.25 and len(w) > 3:
        return w[:i] + w[i + 1:]
    if op < 0.5:
        return w[:i] + rng.choice(_ALPHA_TR) + w[i:]
    if op < 0.75:
        return w[:i] + rng.choice(_ALPHA_TR) + w[i + 1:]
    if i < len(w) - 1:
        return w[:i] + w[i + 1] + w[i] + w[i + 2:]
    return w + w[-1]


def _variant(w: str, rng: random.Random) -> str:
    if rng.random() < 0.45:
        w = _suffix(w, rng)
    r = rng.random()
    if r < 0.45:
        w = _typo(w, rng)
    elif r < 0.65:
        w = _typo(_typo(w, rng), rng)
    if rng.random() < 0.3:
        w = fold_word(w)
    return w[:31]


def _negatives(labels: Sequence[str]) -> List[str]:
    from nexus import vocab60k as V
    lab_f = {fold_word(l) for l in labels}
    prefixes = {f for f in lab_f if len(f) >= 4}
    out = []
    for w in V._get().words:
        w = tr_lower(w)
        if not _WORD_OK.match(w):
            continue
        f = fold_word(w)
        if f in lab_f or any(f[:k] in prefixes for k in range(4, len(f) + 1)):
            continue
        out.append(w)
    return out


def build_words(out: Path, name: str, labels: Sequence[str], n: int, seed: int) -> Dict[str, int]:
    rng = random.Random(seed)
    neg = _negatives(labels)
    with open(out / f"{name}.tsv", "w", encoding="utf-8", newline="\n") as f:
        for lbl in labels:                      # her etiketin kendisi en az bir kez
            f.write(f"{lbl}\t{lbl}\n")
        for _ in range(n):
            if rng.random() < 0.5:
                lbl = rng.choice(labels)
                f.write(f"{_variant(lbl, rng)}\t{lbl}\n")
            else:
                w = rng.choice(neg)
                if rng.random() < 0.3:
                    w = _variant(w, rng)
                f.write(f"{w}\t{NONE_LABEL}\n")
    return {"etiket": len(labels), "olumsuz_kelime": len(neg), "örnek": n + len(labels)}


# ------------------------------------------------------------------ ana
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="nexus sinir ağları için eğitim verisi hazırlar")
    ap.add_argument("--cikti", required=True, help="çıktı klasörü")
    ap.add_argument("--dump", help="trwiki pages-articles.xml.bz2")
    ap.add_argument("--db", help="tools/build_wiki.py ile kurulmuş vikipedi.db")
    ap.add_argument("--isci", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--wiki-mb", type=float, default=600, help="wiki.txt üst sınırı (milyon karakter)")
    ap.add_argument("--giris-mb", type=float, default=200, help="wiki-giris.txt üst sınırı (milyon karakter)")
    ap.add_argument("--kod-mb", type=float, default=300, help="kod.txt üst sınırı (milyon karakter)")
    ap.add_argument("--kelime-ornek", type=int, default=3_000_000, help="video/3B için örnek sayısı (her biri)")
    ap.add_argument("--sadece", default="wiki,kod,kelime", help="virgüllü: wiki, kod, kelime")
    a = ap.parse_args(argv)
    out = Path(a.cikti)
    out.mkdir(parents=True, exist_ok=True)
    parts = {p.strip() for p in a.sadece.split(",") if p.strip()}
    t0 = time.time()
    if "wiki" in parts:
        if a.dump:
            arts = _articles_from_dump(a.dump, a.isci)
        elif a.db:
            arts = _articles_from_db(a.db)
        else:
            ap.error("wiki için --dump ya da --db gerekli")
        print("vikipedi:", build_wiki(out, arts, int(a.wiki_mb * 1e6), int(a.giris_mb * 1e6)), flush=True)
    if "kod" in parts:
        print("kod:", build_code(out, int(a.kod_mb * 1e6)), flush=True)
    if "kelime" in parts:
        print("video-kelime:", build_words(out, "video-kelime", labels_video(), a.kelime_ornek, 1), flush=True)
        print("3d-kelime:", build_words(out, "3d-kelime", labels_3d(), a.kelime_ornek, 2), flush=True)
    print(f"bitti · {time.time() - t0:.0f} sn · {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
