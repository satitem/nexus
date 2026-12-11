"""nexus/vocab.py — disk indeksli, dev sözlük (kelime bankası).

Neden ayrı bir modül?
---------------------
`lexicon.py` içine yüz binlerce kelimeyi düz metin olarak gömmek hem
import süresini hem de RAM kullanımını patlatır (her kelime Python `str`
nesnesi olarak ~60-90 bayt yer kaplar; 500 bin kelime ~45 MB, 5 milyon
kelime ~450 MB ve üstüne sözlük/liste yapıları biner).

Bu modül kelimeleri **SQLite** dosyasında tutar:
  * RAM'de yalnızca küçük bir sayfa önbelleği kalır (`PRAGMA cache_size`),
  * arama B-tree indeksiyle diskten yapılır (mikrosaniyeler),
  * 2 GB RAM sınırı olan bir makinede milyonlarca kelime sorunsuz durur.

Kelime kaynağı
--------------
1. `morphology.ROOTS` içindeki doğrulanmış kökler (etiketli: N/V),
2. bu köklere `morphology._TR_SUFFIX_TABLE` şablonları uygulanarak üretilen
   biçimbilimsel olarak geçerli çekim/türetim biçimleri (ünsüz yumuşaması,
   ünlü uyumu, kaynaştırma ünsüzü `realize()` ile aynen uygulanır),
3. İngilizce kökler için önek + sonek kombinasyonları.

Üretilen biçimler "attested" (gerçekten kullanımda görülmüş) değil,
"well-formed" (kurallara uygun) biçimlerdir. Bu ayrım `kind` alanında
tutulur: `root` / `gen` / `en`.

Kullanım
--------
    python -m nexus.vocab build --target 500000
    python -m nexus.vocab stats
    python -m nexus.vocab lookup evlendirecekler
    python -m nexus.vocab search --prefix kitap --limit 20
"""

from __future__ import annotations

import os
import sqlite3
import time
from typing import Dict, Iterator, List, Optional, Tuple

from . import morphology as MO

# ---------------------------------------------------------------------------
# Yapılandırma
# ---------------------------------------------------------------------------
DEFAULT_DB = os.path.join(
    os.environ.get("NEXUS_HOME", os.path.join(os.path.expanduser("~"), ".nexus")),
    "vocab.db",
)

# SQLite'ın RAM'de tutacağı sayfa önbelleği (negatif = KiB). 8 MB yeterli.
CACHE_KIB = 8192
MAX_WORD_LEN = 26

_SCHEMA = """
CREATE TABLE IF NOT EXISTS words (
    id     INTEGER PRIMARY KEY,
    w      TEXT NOT NULL UNIQUE,
    lemma  TEXT NOT NULL,
    kind   TEXT NOT NULL,          -- root | gen | en
    state  TEXT NOT NULL DEFAULT '', -- N, V, P, C, T, S, A
    depth  INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_words_w ON words(w);
CREATE INDEX IF NOT EXISTS idx_words_lemma ON words(lemma);
CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT);
"""


def connect(db_path: str = DEFAULT_DB) -> sqlite3.Connection:
    """Düşük bellekli bağlantı açar; dosya yoksa şemayı kurar."""
    parent = os.path.dirname(os.path.abspath(db_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    con = sqlite3.connect(db_path)
    con.execute(f"PRAGMA cache_size=-{CACHE_KIB}")
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    con.executescript(_SCHEMA)
    return con


# ---------------------------------------------------------------------------
# Biçim üretimi
# ---------------------------------------------------------------------------
def _tr_forms(root: str, typ: str, max_depth: int = 3) -> Iterator[Tuple[str, str, int]]:
    """Bir kökten türeyen tüm geçerli yüzey biçimlerini üretir.

    (yüzey, durum, derinlik) üçlüleri döner. Aynı yüzey birden çok yoldan
    çıkabilir; tekilleştirme çağıran tarafta (SQLite UNIQUE) yapılır.
    """
    stack: List[Tuple[str, str, int]] = [(root, typ, 0)]
    seen = {root}
    while stack:
        surf, state, depth = stack.pop()
        if depth >= max_depth or state == "A":
            continue
        for pattern, src, dst, _short, _desc in MO._TR_SUFFIX_TABLE:
            if state not in src:
                continue
            ek = MO.realize(pattern, surf)
            if not ek:
                continue
            w = surf + ek
            if len(w) > MAX_WORD_LEN:
                continue
            if w in seen:
                continue
            seen.add(w)
            yield w, dst, depth + 1
            stack.append((w, dst, depth + 1))


_EN_PREFIXES = ("un", "re", "in", "im", "dis", "pre", "mis", "over", "under", "out")
_EN_SUFFIXES = ("s", "ed", "ing", "er", "est", "ly", "ness", "ment", "able", "ful",
                "less", "tion", "al", "ity", "ous", "ive", "ize", "ish")


def _en_forms(root: str) -> Iterator[str]:
    yield root
    for p in _EN_PREFIXES:
        yield p + root
        for s in _EN_SUFFIXES:
            yield p + root + s
    for s in _EN_SUFFIXES:
        yield root + s


# ---------------------------------------------------------------------------
# Kurulum (build)
# ---------------------------------------------------------------------------
def _tr_root_forms(root: str, typ: str, depth: int,
                   per_depth: int = 320, frontier_cap: int = 2500
                   ) -> Iterator[Tuple[str, str, int]]:
    """Tek kök için seviye seviye üretim; her seviyeden eşit pay.

    Her ek derinliğinden `per_depth` biçim alınır, böylece kök yalnızca kısa
    çekimlerle dolmaz: 4 ekli biçimler (`ev-len-dir-ecek-ler`) de sözlüğe girer.
    """
    frontier: List[Tuple[str, str]] = [(root, typ)]
    seen = {root}
    for d in range(1, depth + 1):
        nxt: List[Tuple[str, str]] = []
        taken = 0
        for surf, state in frontier:
            if state == "A":
                continue
            for pattern, src, dst, _short, _desc in MO._TR_SUFFIX_TABLE:
                if state not in src:
                    continue
                ek = MO.realize(pattern, surf)
                if not ek:
                    continue
                w = surf + ek
                if len(w) > MAX_WORD_LEN or w in seen:
                    continue
                seen.add(w)
                if taken < per_depth:
                    yield w, dst, d
                    taken += 1
                if len(nxt) < frontier_cap:
                    nxt.append((w, dst))
        frontier = nxt
        if not frontier:
            return


def build(db_path: str = DEFAULT_DB, target: int = 3_000_000,
          max_depth: int = 4, per_depth: int = 320,
          verbose: bool = True) -> Dict[str, int]:
    """Sözlük dosyasını sıfırdan üretir.

    Sıra: kökler → 1 ek → 2 ek → 3 ek → 4 ek. `target` bir üst sınırdır;
    ulaşılınca durur. `target=None` verilirse tüm seviyeler sonuna kadar üretilir.
    """
    t0 = time.time()
    if os.path.exists(db_path):
        os.remove(db_path)
    for suffix in ("-wal", "-shm"):
        p = db_path + suffix
        if os.path.exists(p):
            os.remove(p)

    con = connect(db_path)
    cur = con.cursor()
    batch: List[Tuple[str, str, str, str, int]] = []
    total = 0

    def flush() -> None:
        nonlocal total
        if not batch:
            return
        cur.executemany(
            "INSERT OR IGNORE INTO words (w, lemma, kind, state, depth) VALUES (?,?,?,?,?)",
            batch,
        )
        con.commit()
        total = cur.execute("SELECT COUNT(*) FROM words").fetchone()[0]
        batch.clear()

    tr_roots = list(MO.ROOTS.items())
    en_roots = sorted(MO.EN_ROOTS)

    # 0. seviye: kökler (her zaman tamamı)
    for root, typ in tr_roots:
        batch.append((root, root, "root", typ, 0))
    for root in en_roots:
        batch.append((root, root, "en", "", 0))
    flush()

    # Türkçe: kök başına kotalı BFS (her kök derin biçimlerinden de pay alır)
    for root, typ in tr_roots:
        for w, state, depth in _tr_root_forms(root, typ, max_depth, per_depth):
            batch.append((w, root, "gen", state, depth))
            if len(batch) >= 5000:
                flush()
                if target is not None and total >= target:
                    break
        if len(batch) >= 5000:
            flush()
        if target is not None and total >= target:
            break

    # İngilizce: önek/sonek kombinasyonları (hedef dolmadıysa)
    if target is None or total < target:
        for root in en_roots:
            for w in _en_forms(root):
                batch.append((w, root, "en", "", 1))
                if len(batch) >= 5000:
                    flush()
            if len(batch) >= 5000:
                flush()
            if target is not None and total >= target:
                break
        flush()

    real = cur.execute("SELECT COUNT(*) FROM words").fetchone()[0]
    lemmas = cur.execute("SELECT COUNT(DISTINCT lemma) FROM words").fetchone()[0]
    maxd = cur.execute("SELECT MAX(depth) FROM words").fetchone()[0] or 0
    cur.executemany("INSERT OR REPLACE INTO meta (k, v) VALUES (?,?)", [
        ("built_at", time.strftime("%Y-%m-%d %H:%M:%S")),
        ("target", str(target)),
        ("max_depth", str(maxd)),
        ("count", str(real)),
        ("lemmas", str(lemmas)),
        ("seconds", f"{time.time() - t0:.1f}"),
        ("db_bytes", str(os.path.getsize(db_path))),
    ])
    con.commit()
    con.close()
    if verbose:
        print(f"✓ {real:,} kelime · {lemmas:,} kök · {maxd} ek derinliği "
              f"({time.time() - t0:.1f} sn) → {db_path}")
    return {"count": real, "lemmas": lemmas, "max_depth": maxd}


# ---------------------------------------------------------------------------
# Sorgu arayüzü
# ---------------------------------------------------------------------------
class Vocab:
    """Sözlük dosyasına salt-okunur, düşük bellekli erişim."""

    def __init__(self, db_path: str = DEFAULT_DB, create: bool = False):
        self.db_path = db_path
        self.available = os.path.exists(db_path)
        self._con: Optional[sqlite3.Connection] = None
        if not self.available and create:
            self._con = connect(db_path)
            self.available = True

    # -- bağlantı tembel açılır: import maliyeti sıfır
    @property
    def con(self) -> sqlite3.Connection:
        if self._con is None:
            self._con = connect(self.db_path)
        return self._con

    def close(self) -> None:
        if self._con is not None:
            self._con.close()
            self._con = None

    def __enter__(self) -> "Vocab":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    # -- sorgular
    def count(self) -> int:
        if not self.available:
            return 0
        return self.con.execute("SELECT COUNT(*) FROM words").fetchone()[0]

    def contains(self, word: str) -> bool:
        if not self.available:
            return False
        w = MO.tr_lower(word.strip())
        return self.con.execute("SELECT 1 FROM words WHERE w=? LIMIT 1", (w,)).fetchone() is not None

    def lookup(self, word: str) -> Optional[Dict[str, object]]:
        if not self.available:
            return None
        w = MO.tr_lower(word.strip())
        row = self.con.execute(
            "SELECT w, lemma, kind, state, depth FROM words WHERE w=? LIMIT 1", (w,)
        ).fetchone()
        if not row:
            return None
        return {"word": row[0], "lemma": row[1], "kind": row[2], "state": row[3], "depth": row[4]}

    def prefix(self, pre: str, limit: int = 20) -> List[str]:
        if not self.available:
            return []
        p = MO.tr_lower(pre.strip())
        rows = self.con.execute(
            "SELECT w FROM words WHERE w >= ? AND w < ? ORDER BY w LIMIT ?",
            (p, p + "\uffff", limit),
        ).fetchall()
        return [r[0] for r in rows]

    def derivatives(self, lemma: str, limit: int = 50) -> List[str]:
        if not self.available:
            return []
        rows = self.con.execute(
            "SELECT w FROM words WHERE lemma=? ORDER BY depth, w LIMIT ?",
            (MO.tr_lower(lemma.strip()), limit),
        ).fetchall()
        return [r[0] for r in rows]

    def stats(self) -> Dict[str, object]:
        if not self.available:
            return {"available": False, "count": 0}
        con = self.con
        by_kind = dict(con.execute("SELECT kind, COUNT(*) FROM words GROUP BY kind").fetchall())
        lemmas = con.execute("SELECT COUNT(DISTINCT lemma) FROM words").fetchone()[0]
        meta = dict(con.execute("SELECT k, v FROM meta").fetchall())
        return {
            "available": True,
            "count": self.count(),
            "lemmas": lemmas,
            "by_kind": by_kind,
            "db_bytes": os.path.getsize(self.db_path),
            "meta": meta,
        }


# ---------------------------------------------------------------------------
# RAM tahmini — "2 GB'a kaç kelime sığar?"
# ---------------------------------------------------------------------------
def ram_estimate(budget_mb: int = 2048) -> Dict[str, object]:
    """Kelime başına gerçek maliyeti ölçer ve bütçeye kaç kelime sığdığını verir.

    İki senaryo karşılaştırılır:
      * `set`  : tüm kelimeler Python `set[str]` içinde (klasik yaklaşım)
      * `sqlite`: disk indeksi + 8 MB sayfa önbelleği (bu modülün yaptığı)
    """
    import sys

    sample = [f"kelime{i}" for i in range(20000)]
    base = sys.getsizeof(set())
    s = set(sample)
    per_word_set = (sys.getsizeof(s) - base) / len(sample)
    per_word_str = sum(sys.getsizeof(x) for x in sample) / len(sample)
    total_set = per_word_set + per_word_str

    usable = budget_mb * 1024 * 1024 * 0.6  # %60'ı sözlüğe, gerisi modele/OS'a
    return {
        "budget_mb": budget_mb,
        "bytes_per_word_in_set": round(total_set, 1),
        "words_in_ram_set": int(usable / total_set),
        "sqlite_ram_mb": CACHE_KIB / 1024,
        "sqlite_words": "disk sınırına kadar (RAM sabit ~%d MB)" % (CACHE_KIB // 1024),
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _main(argv: Optional[List[str]] = None) -> int:
    import argparse

    ap = argparse.ArgumentParser(prog="python -m nexus.vocab", description="nexus kelime bankası")
    ap.add_argument("cmd", choices=["build", "stats", "lookup", "search", "derivatives", "ram"])
    ap.add_argument("arg", nargs="?", default="")
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--target", type=int, default=500_000)
    ap.add_argument("--depth", type=int, default=3)
    ap.add_argument("--prefix", default="")
    ap.add_argument("--limit", type=int, default=20)
    a = ap.parse_args(argv)

    if a.cmd == "build":
        build(a.db, target=a.target, max_depth=a.depth)
        return 0
    if a.cmd == "ram":
        for k, v in ram_estimate().items():
            print(f"{k}: {v}")
        return 0

    v = Vocab(a.db)
    if a.cmd == "stats":
        st = v.stats()
        if not st.get("available"):
            print("Sözlük yok. Önce: python -m nexus.vocab build")
            return 1
        print(f"kelime      : {st['count']:,}")
        print(f"kök/lemma   : {st['lemmas']:,}")
        print(f"türler      : {st['by_kind']}")
        print(f"dosya       : {st['db_bytes'] / 1048576:.1f} MB")
        for k, val in st["meta"].items():
            print(f"  {k}: {val}")
    elif a.cmd == "lookup":
        r = v.lookup(a.arg)
        print(r if r else f"'{a.arg}' sözlükte yok")
    elif a.cmd == "search":
        print("\n".join(v.prefix(a.prefix or a.arg, a.limit)))
    elif a.cmd == "derivatives":
        print("\n".join(v.derivatives(a.arg, a.limit)))
    v.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
