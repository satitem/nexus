"""nexus/web.py — bilgi tabanında karşılığı olmayan sorular için web katmanı.

Sadece standart kütüphane (urllib). API anahtarı, hesap, kayıt yok.
Ağ yoksa veya istek başarısız olursa sessizce None döner; motor normal
davranışına devam eder. Sonuçlar küçük bir bellekiçi önbellekte tutulur.
"""

from __future__ import annotations

import html
import json
import re
import urllib.parse
import urllib.request
from typing import Dict, Optional, Tuple

_UA = {"User-Agent": "nexus/1.4.2 (+https://github.com/satitem/nexus)"}
_TIMEOUT = 6.0
_CACHE: Dict[str, Optional[str]] = {}
_CACHE_MAX = 64

_MISS_MARKERS = ("hazır bir kaydım yok", "hazir bir kaydim yok")

_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")
_LETTER = "0-9A-Za-zÇĞİÖŞÜçğıöşü"

_QWORDS = ("nedir", "kimdir", "ne demek", "ne anlama gelir", "nasıl", "neden", "niçin",
           "ne zaman", "hakkında", "bilgi ver", "anlat", "açıkla", "nerede",
           "hangisi", "mi", "mı", "mu", "mü", "what is", "who is", "tell me about")


def _fold(text: str) -> str:
    return (text or "").lower().translate(_FOLD)


def _get(url: str, timeout: float = _TIMEOUT) -> str:
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def _clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _core(query: str) -> str:
    """Soru eklerini atıp arama için çekirdek ifadeyi bırakır."""
    q = re.sub(r"[?!.,;:]+", " ", query or "").strip()
    for word in _QWORDS:
        q = re.sub(r"(?<![%s])%s(?![%s])" % (_LETTER, re.escape(word), _LETTER),
                   " ", q, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", q).strip() or (query or "").strip()


def _summary(lang: str, title: str) -> Optional[Tuple[str, str, str]]:
    url = "https://%s.wikipedia.org/api/rest_v1/page/summary/%s" % (
        lang, urllib.parse.quote(title.replace(" ", "_")))
    try:
        data = json.loads(_get(url))
    except Exception:
        return None
    if data.get("type") == "disambiguation":
        return None
    extract = _clean(data.get("extract") or "")
    if not extract:
        return None
    page = ((data.get("content_urls") or {}).get("desktop") or {}).get("page") or ""
    return (data.get("title") or title), extract, page


def _search(lang: str, query: str, limit: int = 3):
    params = urllib.parse.urlencode({
        "action": "query", "list": "search", "srsearch": query,
        "format": "json", "srlimit": limit, "srprop": "snippet",
    })
    try:
        data = json.loads(_get("https://%s.wikipedia.org/w/api.php?%s" % (lang, params)))
    except Exception:
        return []
    hits = (data.get("query") or {}).get("search") or []
    return [h.get("title") for h in hits if h.get("title")]


def _wikipedia(query: str) -> Optional[Tuple[str, str, str]]:
    q = _core(query)
    for lang in ("tr", "en"):
        found = _summary(lang, q)
        if found:
            return found

    tokens = [t for t in _fold(q).split() if len(t) >= 4]
    for lang in ("tr", "en"):
        hits = _search(lang, q)
        for title in hits:
            found = _summary(lang, title)
            if not found:
                continue
            if not tokens or any(t in _fold(title) for t in tokens):
                return found
        if hits:
            found = _summary(lang, hits[0])
            if found:
                return found
    return None


def _duckduckgo(query: str) -> Optional[Tuple[str, str, str]]:
    params = urllib.parse.urlencode({
        "q": query, "format": "json", "no_html": 1, "skip_disambig": 1,
    })
    try:
        data = json.loads(_get("https://api.duckduckgo.com/?" + params, timeout=4.0))
    except Exception:
        return None
    abstract = _clean(data.get("AbstractText") or "")
    if abstract:
        return (data.get("Heading") or query), abstract, (data.get("AbstractURL") or "")
    for item in data.get("RelatedTopics") or []:
        if isinstance(item, dict) and item.get("Text"):
            link = item.get("FirstURL") or ""
            name = link.rsplit("/", 1)[-1].replace("_", " ") or query
            return name, _clean(item["Text"]), link
    return None


def lookup(query: str) -> Optional[str]:
    """Web'den kısa bir cevap çeker. Bulamazsa None döner."""
    key = _core(query).lower()
    if not key:
        return None
    if key in _CACHE:
        return _CACHE[key]

    found = _wikipedia(query) or _duckduckgo(_core(query))
    answer: Optional[str] = None
    if found:
        title, body, url = found
        answer = "**%s** \u2014 web'den" % title
        answer += "\n" + body
        if url:
            answer += "\n\nKaynak: " + url

    if len(_CACHE) >= _CACHE_MAX:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = answer
    return answer


def is_miss(reply: str) -> bool:
    """Motorun 'kaydım yok' dediği cevap mı?"""
    low = (reply or "").lower()
    return any(marker in low for marker in _MISS_MARKERS)
