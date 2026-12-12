"""nexus/wiki.py — yerel Türkçe Vikipedi bilgi bankası (internetsiz).

`tools/build_wiki.py` Türkçe Vikipedi dökümünden `vikipedi.db` kurar (madde metinleri sıkıştırılmış,
FTS5 tam metin dizini). Bu modül veritabanını salt-okunur açar ve tüm modeller için soru yanıtlar.

Veritabanı yolu sırası: NEXUS_WIKI_DB ortam değişkeni → ~/.nexus/config.json ("wiki_db") →
<repo>/yerel_veri/vikipedi.db → ~/nexus-veri/vikipedi.db. Bulunamazsa `available()` False döner ve
her şey sessizce devre dışı kalır.

Bellek: SQLite sayfa önbelleği küçük tutulur (2 MB); madde metni yalnız gösterileceği zaman açılır.
Vikipedi içeriği CC BY-SA 4.0'dır; yanıtlarda kaynak belirtilir.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import threading
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from .artifacts import Reply
from .textutil import tr_lower

_FOLD_TABLE = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛI", "cgiosuaiuCGIOSUAIUI")


def fold(s: str) -> str:
    """tools/build_wiki.py ile aynı katlama: küçük harf + ASCII, noktalama korunur."""
    return (s or "").replace("İ", "i").replace("I", "ı").lower().translate(_FOLD_TABLE)

_LOCAL = threading.local()
_PATH: Optional[str] = None
_PATH_CHECKED = False
_LOCK = threading.Lock()

_Q_PATTERNS = [
    re.compile(r"^(?:vikipedi|wikipedia|viki)(?:\s*[:'’]?\s*(?:de|da|ye|ya|den|dan))?\s*[:,]?\s+(?P<t>.+?)\s*\??$", re.I),
    re.compile(r"^(?P<t>.+?)\s+(?:vikipedi(?:de|den|ye)?|wikipedia(?:da|dan)?)(?:\s+ne diyor)?\s*\??$", re.I),
    re.compile(r"^(?P<t>.+?)\s+(?:nedir|kimdir|ne demek(?:tir)?|ne anlama gelir|neresidir|nerededir|"
               r"nerede|ne zaman(?: kuruldu| doğdu| öldü)?|kaç yaşında|hakkında bilgi(?: ver)?|"
               r"hakkında ne biliyorsun|kim(?:dir)?)\s*\??$", re.I),
    re.compile(r"^(?:what is|who is|who was|tell me about)\s+(?P<t>.+?)\s*\??$", re.I),
]
_EXPLICIT = re.compile(r"\b(?:vikipedi|wikipedia|viki)\b", re.I)
_STRIP_SUFFIX = re.compile(r"['’](?:nın|nin|nun|nün|ın|in|un|ün|ya|ye|a|e|da|de|ta|te|dan|den|tan|ten|ı|i|u|ü)$")


@dataclass
class WikiHit:
    title: str
    summary: str
    score: float
    exact: bool


# ---------------------------------------------------------------------- veritabanı
def db_path() -> Optional[str]:
    """Kullanılacak veritabanı yolu; yoksa None."""
    global _PATH, _PATH_CHECKED
    if _PATH_CHECKED:
        return _PATH
    with _LOCK:
        cands = []
        env = os.environ.get("NEXUS_WIKI_DB")
        if env:
            cands.append(Path(env).expanduser())
        cfg = Path.home() / ".nexus" / "config.json"
        if cfg.exists():
            try:
                val = json.loads(cfg.read_text(encoding="utf-8")).get("wiki_db")
                if val:
                    cands.append(Path(val))
            except (OSError, ValueError):
                pass
        cands.append(Path(__file__).resolve().parents[1] / "yerel_veri" / "vikipedi.db")
        cands.append(Path.home() / "nexus-veri" / "vikipedi.db")
        _PATH = next((str(p) for p in cands if p.is_file() and p.stat().st_size > 0), None)
        _PATH_CHECKED = True
    return _PATH


def reset() -> None:
    """Yol önbelleğini sıfırlar (testler için)."""
    global _PATH, _PATH_CHECKED
    with _LOCK:
        _PATH, _PATH_CHECKED = None, False
    con = getattr(_LOCAL, "con", None)
    if con is not None:
        try:
            con.close()
        except sqlite3.Error:
            pass
        _LOCAL.con = None


def _con() -> Optional[sqlite3.Connection]:
    path = db_path()
    if not path:
        return None
    con = getattr(_LOCAL, "con", None)
    if con is not None and getattr(_LOCAL, "path", None) == path:
        return con
    try:
        uri = Path(path).resolve().as_uri() + "?mode=ro"
        con = sqlite3.connect(uri, uri=True, check_same_thread=False)
        con.execute("PRAGMA cache_size=-2000")       # 2 MB: RAM'de büyük önbellek tutma
        con.execute("PRAGMA query_only=1")
    except sqlite3.Error:
        return None
    _LOCAL.con, _LOCAL.path = con, path
    return con


def available() -> bool:
    return _con() is not None


def stats() -> dict:
    con = _con()
    if con is None:
        return {}
    try:
        return {k: v for k, v in con.execute("SELECT key, value FROM meta")}
    except sqlite3.Error:
        return {}


def _body(con: sqlite3.Connection, rowid: int) -> Tuple[str, str]:
    row = con.execute("SELECT title, body FROM pages WHERE id=?", (rowid,)).fetchone()
    if not row:
        return "", ""
    return row[0], zlib.decompress(row[1]).decode("utf-8", "replace")


def _summary(text: str, max_chars: int = 900) -> str:
    """Giriş bölümünden (ilk başlıktan önce) en çok `max_chars` karakterlik özet."""
    lead = text.split("\n## ", 1)[0].strip() or text
    paras = [p.strip() for p in lead.split("\n") if p.strip()]
    out = ""
    for p in paras:
        if len(out) + len(p) > max_chars and out:
            break
        out = (out + "\n\n" + p).strip()
    if len(out) > max_chars:
        cut = out[:max_chars]
        end = max(cut.rfind(". "), cut.rfind(".\n"))
        out = cut[:end + 1] if end > max_chars * 0.4 else cut.rstrip() + "…"
    return out


def _clean_topic(topic: str) -> str:
    t = (topic or "").strip().strip("\"'“”‘’`?!.,")
    t = _STRIP_SUFFIX.sub("", t)
    t = re.sub(r"^(?:bana|lütfen|acaba)\s+", "", t, flags=re.I)
    return t.strip()


def find(topic: str, limit: int = 3) -> List[WikiHit]:
    """Konu için madde(ler): önce tam başlık / yönlendirme, sonra tam metin araması."""
    con = _con()
    topic = _clean_topic(topic)
    if con is None or not topic or len(topic) > 120:
        return []
    tf = fold(topic)
    hits: List[WikiHit] = []
    seen = set()
    try:
        rows = con.execute("SELECT id FROM pages WHERE title_f=? LIMIT 2", (tf,)).fetchall()
        if not rows:
            red = con.execute("SELECT target FROM redirects WHERE title_f=?", (tf,)).fetchone()
            if red:
                rows = con.execute("SELECT id FROM pages WHERE title_f=? LIMIT 1", (fold(red[0]),)).fetchall()
        for (rid,) in rows:
            title, text = _body(con, rid)
            hits.append(WikiHit(title, _summary(text), 100.0, True))
            seen.add(rid)
        if len(hits) < limit:
            terms = [w for w in re.findall(r"[a-z0-9]+", tf) if len(w) >= 2][:8]
            if terms:
                q = " ".join('"%s"' % w for w in terms)
                for rid, score in con.execute(
                        "SELECT rowid, bm25(fts) FROM fts WHERE fts MATCH ? ORDER BY bm25(fts) LIMIT ?",
                        (q, limit * 12)):
                    if rid in seen:
                        continue
                    title, text = _body(con, rid)
                    tt = fold(title)
                    # başlık sorgu kelimelerini içermiyorsa alakasız olabilir: yalnız güçlü eşleşme
                    title_hit = all(re.search(r"(?<![a-z0-9])%s" % re.escape(w), tt) for w in terms)
                    if not title_hit:
                        continue                 # yanlış madde göstermektense sus (web yedeği var)
                    # başlığı konuyla başlayan ve kısa olan madde öne ("Galatasaray (futbol takımı)"
                    # > "Galatasaray (futbol takımı) 1995-96 sezonu")
                    bonus = 20 + (15 if tt.startswith(tf) else 0) - len(tt) / 8.0
                    hits.append(WikiHit(title, _summary(text), -score + bonus, False))
                    seen.add(rid)
                    if len(hits) >= limit * 3:
                        break
    except sqlite3.Error:
        return hits
    hits.sort(key=lambda h: (-h.exact, -h.score))
    return hits[:limit]


def topic_of(text: str) -> Optional[str]:
    """Soru kalıbından konu çıkarır ("Mustafa Kemal Atatürk kimdir" -> "Mustafa Kemal Atatürk")."""
    t = (text or "").strip()
    for rx in _Q_PATTERNS:
        m = rx.match(t)
        if m:
            topic = _clean_topic(m.group("t"))
            if topic and len(topic) <= 120:
                return topic
    return None


def _reply(hit: WikiHit, more: List[WikiHit]) -> Reply:
    lines = ["**%s**" % hit.title, "", hit.summary, ""]
    if more:
        lines.append("_İlgili maddeler: %s_" % ", ".join(h.title for h in more))
    lines.append("_Kaynak: Vikipedi (yerel kopya, CC BY-SA 4.0)_")
    return Reply("\n".join(lines), source="wiki")


def lookup(text: str, require_exact: bool = False) -> Optional[Reply]:
    """Soru için yerel Vikipedi cevabı; bulunamazsa None."""
    topic = topic_of(text)
    if not topic:
        return None
    hits = find(topic, limit=3)
    if not hits:
        return None
    if require_exact and not hits[0].exact:
        return None
    return _reply(hits[0], [h for h in hits[1:] if h.title != hits[0].title])


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Açık Vikipedi istekleri ("vikipedi Ankara", "Ankara vikipedi") — yerel kopya varsa."""
    if not isinstance(text, str) or not _EXPLICIT.search(text) or not available():
        return None
    return lookup(text)


def fallback(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Yerel motor cevap bulamadığında: soru kalıbındaysa yerel Vikipedi'ye bakar."""
    if not available():
        return None
    return lookup(text)
