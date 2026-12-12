"""tools/build_wiki.py — Türkçe Vikipedi dökümünü nexus'un yerel bilgi bankasına çevirir.

    python tools/build_wiki.py yerel_veri/trwiki-latest-pages-articles.xml.bz2

Çıktılar (varsayılan `yerel_veri/`):
  * vikipedi.db                 — SQLite: madde başlıkları, sıkıştırılmış düz metin, yönlendirmeler
                                  ve katlanmış (ASCII) metin üzerinde FTS5 tam metin dizini
  * vikipedi_kelimeler.tsv.gz   — madde metinlerindeki kelime sıklıkları (kelime<TAB>sayı, en sık önce)
Ayrıca `~/.nexus/config.json` içine veritabanının yolu yazılır (pip ile kurulu `nexus` da bulsun).

Bellek: döküm akış hâlinde okunur; temizleme işçi süreçlerinde yapılır; kelime sayacı belirli
bir boyutu aşınca nadir kelimeler budanır (yaklaşık sayım, en az 3 geçenler korunur).
Vikipedi içeriği CC BY-SA 4.0'dır; bu veri repoya konmaz.
"""

from __future__ import annotations

import argparse
import bz2
import gzip
import html
import json
import os
import re
import sqlite3
import sys
import time
import zlib
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

_FOLD = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛI", "cgiosuaiuCGIOSUAIUI")
_WORD = re.compile(r"[a-zçğıöşüâîû]{2,30}")

# ------------------------------------------------------------------ viki işaretlemesi temizleme
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_REF = re.compile(r"<ref[^>/]*?/>|<ref[^>]*?>.*?</ref>", re.S | re.I)
_TAGBLOCK = re.compile(r"<(gallery|math|score|timeline|graph|mapframe|syntaxhighlight|source|code|pre|table)"
                       r"[^>]*>.*?</\1>", re.S | re.I)
_TEMPLATE = re.compile(r"\{\{[^{}]*\}\}")
_TABLE = re.compile(r"\{\|[^{}]*?\|\}", re.S)
_FILELINK = re.compile(r"\[\[(?:dosya|file|resim|image|kategori|category|ortam|media|vikipedi|wikipedia|"
                       r"yardım|help|şablon|template|portal|wp)\s*:[^\[\]]*(?:\[\[[^\[\]]*\]\][^\[\]]*)*\]\]",
                       re.I)
_INTERWIKI = re.compile(r"\[\[[a-z\-]{2,12}:[^\]]*\]\]")
_LINK = re.compile(r"\[\[([^\[\]|]*\|)?([^\[\]]*)\]\]")
_EXTLINK = re.compile(r"\[(?:https?:)?//[^\s\]]+\s*([^\]]*)\]")
_URL = re.compile(r"https?://\S+")
_TAG = re.compile(r"</?[a-zA-Z][^>]*>")
_HEADING = re.compile(r"^(=+)\s*(.*?)\s*\1\s*$", re.M)
_QUOTES = re.compile(r"'{2,5}")
_SPACES = re.compile(r"[ \t ]+")
_BLANKS = re.compile(r"\n{3,}")
_EMPTY_PAREN = re.compile(r"\(\s*[,;:–-]*\s*\)")
_SPACE_PUNCT = re.compile(r"\s+([,.;:!?])")
_DISAMBIG = re.compile(r"\{\{\s*(?:anlam ayrımı|anlam ayrimi|disambig|ad ayrımı|soyadı|kişi adı ayrımı)", re.I)


def _strip_nested(text: str, rx: "re.Pattern[str]", rounds: int = 12) -> str:
    for _ in range(rounds):
        new = rx.sub("", text)
        if new == text:
            return new
        text = new
    return text


def clean(wikitext: str) -> Tuple[str, List[str]]:
    """Viki metnini düz metne çevirir. Dönüş: (metin, bölüm başlıkları)."""
    t = _COMMENT.sub("", wikitext)
    t = _REF.sub("", t)
    t = _TAGBLOCK.sub("", t)
    t = _strip_nested(t, _TEMPLATE)
    t = _strip_nested(t, _TABLE)
    t = _strip_nested(t, _FILELINK, 4)
    t = _INTERWIKI.sub("", t)
    t = _LINK.sub(lambda m: m.group(2), t)
    t = _EXTLINK.sub(lambda m: m.group(1), t)
    t = _URL.sub("", t)
    t = _TAG.sub("", t)
    t = _QUOTES.sub("", t)
    t = html.unescape(t)
    heads: List[str] = []
    lines = []
    for line in t.split("\n"):
        s = line.strip()
        if not s:
            lines.append("")
            continue
        m = _HEADING.match(s)
        if m:
            h = m.group(2).strip()
            if h.lower() in ("kaynakça", "kaynaklar", "dış bağlantılar", "ayrıca bakınız", "notlar",
                             "dipnotlar", "ek okumalar", "ileri okumalar"):
                break                                   # sondaki kaynak bölümleri bilgi taşımaz
            heads.append(h)
            lines.append("\n## " + h)
            continue
        if s.startswith(("{|", "|}", "|-", "!", "|", "{{", "}}", "__")):
            continue
        s = s.lstrip("*#:; ").strip()
        s = _SPACE_PUNCT.sub(r"\1", _EMPTY_PAREN.sub("", s))
        if s:
            lines.append(_SPACES.sub(" ", s))
    text = _BLANKS.sub("\n\n", "\n".join(lines)).strip()
    return text, heads


def fold(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower().translate(_FOLD)


def tr_lower(s: str) -> str:
    return s.replace("İ", "i").replace("I", "ı").lower()


def _process(item: Tuple[int, str, str]) -> Optional[Tuple[int, str, bytes, str, Dict[str, int]]]:
    """İşçi: (sıra, başlık, viki metni) -> (sıra, başlık, sıkıştırılmış metin, dizin metni, kelimeler)."""
    idx, title, raw = item
    if _DISAMBIG.search(raw[:4000]):
        return None
    text, _heads = clean(raw)
    if len(text) < 80:
        return None
    words = Counter(_WORD.findall(tr_lower(text)))
    # Dizine başlık (iki kez: ağırlık) + metnin ilk 4000 karakteri girer; metnin tamamı sıkıştırılıp saklanır.
    doc = fold(title + "\n" + title + "\n" + text[:4000])
    return idx, title, zlib.compress(text.encode("utf-8"), 6), doc, dict(words)


# ------------------------------------------------------------------ döküm okuma
_P_TITLE = re.compile(r"<title>(.*?)</title>", re.S)
_P_NS = re.compile(r"<ns>(\d+)</ns>")
_P_REDIRECT = re.compile(r'<redirect\s+title="([^"]*)"')
_P_TEXT = re.compile(r"<text\b[^>]*?(?:/>|>(.*?)</text>)", re.S)


def _parse_page(block: str) -> Optional[Tuple[str, str, str]]:
    m = _P_NS.search(block)
    if not m or m.group(1) != "0":
        return None
    t = _P_TITLE.search(block)
    if not t:
        return None
    title = html.unescape(t.group(1))
    red = _P_REDIRECT.search(block)
    if red:
        return "redirect", title, html.unescape(red.group(1))
    tx = _P_TEXT.search(block)
    return "page", title, html.unescape(tx.group(1) or "") if tx else ""


def pages(path: str) -> Iterator[Tuple[str, str, str]]:
    """(tür, başlık, metin/hedef) üretir: tür 'page' ya da 'redirect'.

    XML ayrıştırıcı (expat) kullanılmaz: Python 3.14'teki bellek koruması çok büyük dökümlerde
    "out of memory" verebiliyor. Döküm biçimi düzenli olduğu için her <page>…</page> bloğu metin
    olarak kesilip düzenli ifadelerle okunur (bellek: yalnız o anki parça + bir sayfa)."""
    import codecs
    opener = bz2.open if path.endswith(".bz2") else open
    dec = codecs.getincrementaldecoder("utf-8")("replace")
    with opener(path, "rb") as fh:
        buf = ""
        while True:
            chunk = fh.read(1 << 20)
            buf += dec.decode(chunk, final=not chunk)
            pos = 0
            while True:
                end = buf.find("</page>", pos)
                if end == -1:
                    break
                begin = buf.find("<page>", pos, end)
                if begin != -1:
                    res = _parse_page(buf[begin:end])
                    if res is not None:
                        yield res
                pos = end + 7
            buf = buf[pos:]
            if not chunk:
                break


# ------------------------------------------------------------------ veritabanı
SCHEMA = """
PRAGMA journal_mode=OFF;
PRAGMA synchronous=OFF;
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS pages(id INTEGER PRIMARY KEY, title TEXT NOT NULL, title_f TEXT NOT NULL, body BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS redirects(title_f TEXT PRIMARY KEY, target TEXT NOT NULL);
CREATE VIRTUAL TABLE IF NOT EXISTS fts USING fts5(doc, content='', tokenize='unicode61 remove_diacritics 2');
"""


def build(dump: str, out_dir: Path, workers: int = 6, limit: int = 0, keep_words: int = 3) -> Dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    db_path = out_dir / "vikipedi.db"
    tmp_path = out_dir / "vikipedi.db.tmp"
    for p in (tmp_path,):
        if p.exists():
            p.unlink()
    con = sqlite3.connect(str(tmp_path))
    con.executescript(SCHEMA)
    t0 = time.time()
    counts: Counter = Counter()
    n_pages = n_redir = n_skip = 0
    PRUNE_AT = 3_000_000
    batch: List[Tuple[int, str, str]] = []
    redirects: List[Tuple[str, str]] = []

    def flush(pool: "Pool", items: List[Tuple[int, str, str]]) -> None:
        nonlocal n_pages, n_skip
        rows, fts = [], []
        for res in pool.imap_unordered(_process, items, chunksize=16):
            if res is None:
                n_skip += 1
                continue
            idx, title, body, doc, words = res
            rows.append((idx, title, fold(title), body))
            fts.append((idx, doc))
            counts.update(words)
        con.executemany("INSERT INTO pages(id, title, title_f, body) VALUES (?,?,?,?)", rows)
        con.executemany("INSERT INTO fts(rowid, doc) VALUES (?,?)", fts)
        con.commit()
        n_pages += len(rows)

    with Pool(workers) as pool:
        idx = 0
        for kind, title, payload in pages(dump):
            if kind == "redirect":
                redirects.append((fold(title), payload))
                n_redir += 1
                if len(redirects) >= 20000:
                    con.executemany("INSERT OR IGNORE INTO redirects VALUES (?,?)", redirects)
                    redirects = []
                continue
            idx += 1
            batch.append((idx, title, payload))
            if len(batch) >= 2000:
                flush(pool, batch)
                batch = []
                if len(counts) > PRUNE_AT:
                    for w in [w for w, c in counts.items() if c < 2]:
                        del counts[w]
                if n_pages % 20000 < 2000:
                    print("  %d madde · %d yönlendirme · %d kelime türü · %.0f sn"
                          % (n_pages, n_redir, len(counts), time.time() - t0), flush=True)
            if limit and idx >= limit:
                break
        if batch:
            flush(pool, batch)
    if redirects:
        con.executemany("INSERT OR IGNORE INTO redirects VALUES (?,?)", redirects)
    print("  dizinler kuruluyor ...", flush=True)
    con.execute("CREATE INDEX IF NOT EXISTS pages_title_f ON pages(title_f)")
    con.execute("INSERT INTO fts(fts) VALUES('optimize')")
    info = {"kaynak": os.path.basename(dump), "madde": n_pages, "yönlendirme": n_redir,
            "atlanan": n_skip, "kurulum": time.strftime("%Y-%m-%d %H:%M"), "lisans": "CC BY-SA 4.0 (Vikipedi)"}
    con.executemany("INSERT OR REPLACE INTO meta VALUES (?,?)", [(k, str(v)) for k, v in info.items()])
    con.commit()
    con.close()
    if db_path.exists():
        db_path.unlink()
    tmp_path.rename(db_path)
    words_path = out_dir / "vikipedi_kelimeler.tsv.gz"
    with gzip.open(words_path, "wt", encoding="utf-8", compresslevel=6) as fh:
        for w, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):
            if c >= keep_words:
                fh.write("%s\t%d\n" % (w, c))
    info["kelime_dosyası"] = str(words_path)
    info["veritabanı"] = str(db_path)
    info["süre_sn"] = round(time.time() - t0)
    return info


def save_config(db_path: Path) -> Path:
    cfg_dir = Path.home() / ".nexus"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cfg = cfg_dir / "config.json"
    data = {}
    if cfg.exists():
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except ValueError:
            data = {}
    data["wiki_db"] = str(db_path.resolve())
    cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return cfg


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Türkçe Vikipedi dökümünü nexus bilgi bankasına çevirir")
    ap.add_argument("dump", help="trwiki-latest-pages-articles.xml.bz2")
    ap.add_argument("--cikti", default=str(ROOT / "yerel_veri"), help="çıktı klasörü")
    ap.add_argument("--isci", type=int, default=6, help="işçi süreç sayısı")
    ap.add_argument("--sinir", type=int, default=0, help="en çok bu kadar madde (deneme için)")
    ap.add_argument("--config-yazma", action="store_true", help="~/.nexus/config.json'a yol yazma")
    args = ap.parse_args(argv)
    info = build(args.dump, Path(args.cikti), workers=args.isci, limit=args.sinir)
    if not args.config_yazma:
        info["config"] = str(save_config(Path(info["veritabanı"])))
    print(json.dumps(info, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
