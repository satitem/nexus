from __future__ import annotations

import gzip
import json
import re
import urllib.request
from pathlib import Path
from typing import Dict, Iterable, List

from nexus import morphology as MO

TARGET = 150_000
CHUNK_SIZE = 10_000
SRC_URL = "https://kaikki.org/dictionary/Turkish/kaikki.org-dictionary-Turkish.jsonl"
OUT_DIR = Path("/home/ubuntu/github_repos/nexus/nexus/data/wordbank")

TR_WORD = re.compile(r"^[A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîû]+$")

POS_MAP = {
    "noun": "isim",
    "verb": "fiil",
    "adjective": "sıfat",
    "adverb": "zarf",
    "pronoun": "zamir",
    "interjection": "ünlem",
    "conjunction": "bağlaç",
    "postposition": "edat",
    "preposition": "edat",
    "numeral": "sayı",
    "proper noun": "özel isim",
    "character": "karakter",
}


def norm_word(w: str) -> str:
    w = (w or "").strip()
    if not w:
        return ""
    w = w.replace("’", "'")
    w = w.split("/")[0].strip()
    w = w.strip("'\".,;:!?()[]{}")
    return MO.tr_lower(w)


def valid_word(w: str) -> bool:
    return bool(w) and 2 <= len(w) <= 32 and TR_WORD.fullmatch(w) is not None


def to_record(word: str, lemma: str, pos: str) -> Dict[str, str]:
    m = MO.analyze_turkish(word)
    if m.morphemes:
        root = m.morphemes[0].surface
        chain = "-".join(x.surface for x in m.morphemes)
    else:
        root = lemma or word
        if word.startswith(root) and word != root and len(word) > len(root):
            chain = root + "-" + word[len(root):]
        else:
            chain = word

    t = POS_MAP.get((pos or "").lower(), "bilinmiyor")
    if root in MO.ROOTS:
        t = "fiil" if MO.ROOTS[root] == "V" else "isim"

    return {
        "kelime": word,
        "kök": root,
        "ekler": chain,
        "tür": t,
    }


def flush_chunk(records: List[Dict[str, str]], idx: int) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"wordbank_{idx:03d}.json.gz"
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, separators=(",", ":"))
    return path


def build() -> None:
    seen = set()
    root_seen = set()
    chunk = []
    files = []
    total = 0
    idx = 1

    with urllib.request.urlopen(SRC_URL, timeout=60) as resp:
        for raw in resp:
            try:
                obj = json.loads(raw)
            except Exception:
                continue

            lemma = norm_word(obj.get("word", ""))
            pos = obj.get("pos", "")

            cands = []
            if valid_word(lemma):
                cands.append((lemma, lemma, pos))

            for frm in obj.get("forms") or []:
                form = norm_word((frm or {}).get("form", ""))
                if valid_word(form):
                    cands.append((form, lemma or form, pos))

            for word, root, p in cands:
                if word in seen:
                    continue
                seen.add(word)
                rec = to_record(word, root, p)
                chunk.append(rec)
                total += 1
                root_seen.add(rec["kök"])

                if len(chunk) >= CHUNK_SIZE:
                    files.append(str(flush_chunk(chunk, idx)))
                    idx += 1
                    chunk = []

                if total >= TARGET:
                    break
            if total >= TARGET:
                break

    if chunk:
        files.append(str(flush_chunk(chunk, idx)))

    meta = {
        "sürüm": "1.4.3",
        "kayıt_sayısı": total,
        "benzersiz_kök_sayısı": len(root_seen),
        "parça_sayısı": len(files),
        "parça_boyutu": CHUNK_SIZE,
        "kaynak": {
            "ad": "Kaikki.org Turkish Wiktionary JSONL",
            "url": SRC_URL,
            "lisans": "Wiktionary verisi CC BY-SA 3.0 / GFDL"
        },
        "dosyalar": files,
    }
    (OUT_DIR / "metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    build()
