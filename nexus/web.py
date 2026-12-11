"""nexus/web.py — yerel kayıtta olmayan sorular için web katmanı (yalnız stdlib).

Akış: tr.wikipedia (generator=search + extracts) → en.wikipedia → DuckDuckGo.
"""
from __future__ import annotations

import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Dict, Optional

_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
       '(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 nexus/1.4.3')
_TIMEOUT = 8.0
_CACHE: Dict[str, Optional['WebResult']] = {}
_LAST_ERROR: Optional[str] = None
_MISS_MARKERS = ('hazır bir kaydım yok', 'hazir bir kaydim yok')
_FOLD = str.maketrans('çğıöşüâîû', 'cgiosuaiu')
_LETTER = '0-9A-Za-zÇĞİÖŞÜçğıöşü'
_QWORDS = ('nedir', 'kimdir', 'ne demek', 'ne anlama gelir', 'nasıl', 'neden',
           'niçin', 'ne zaman', 'hakkında', 'bilgi ver', 'anlat', 'açıkla',
           'nerede', 'hangisi', 'kaç', 'mi', 'mı', 'mu', 'mü',
           'what is', 'who is', 'tell me about')
_SMALL_TALK = {
    'merhaba', 'selam', 'selamlar', 'hey', 'hi', 'hello', 'gunaydin',
    'iyi aksamlar', 'iyi geceler', 'tesekkurler', 'tesekkur ederim', 'sagol',
    'eyvallah', 'thanks', 'thank you', 'evet', 'tamam', 'olur', 'peki', 'ok',
    'okay', 'hayir', 'yok', 'olmaz', 'no', 'gorusuruz', 'hosca kal', 'bye',
    'exit', 'cikis', 'nasilsin', 'naber', 'ne haber', 'iyi misin',
}


@dataclass
class WebResult:
    title: str
    text: str
    url: str
    source: str


def _fold(t: str) -> str:
    return (t or '').lower().translate(_FOLD)


def _describe(exc: Exception) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        return 'HTTP %s' % exc.code
    if isinstance(exc, urllib.error.URLError):
        return str(getattr(exc, 'reason', exc))
    return '%s: %s' % (type(exc).__name__, exc)


def _note(exc: Exception) -> None:
    global _LAST_ERROR
    _LAST_ERROR = _describe(exc)


def last_error() -> Optional[str]:
    return _LAST_ERROR


def _get(url: str, timeout: float = _TIMEOUT) -> str:
    req = urllib.request.Request(url, headers={
        'User-Agent': _UA,
        'Accept': 'application/json, text/html;q=0.8, */*;q=0.5',
        'Accept-Language': 'tr,en;q=0.8',
        'Connection': 'close',
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'replace')


def _json(url: str, timeout: float = _TIMEOUT):
    return json.loads(_get(url, timeout))


def _clean(text: str) -> str:
    text = re.sub(r'<[^>]+>', '', text or '')
    return re.sub(r'\s+', ' ', html.unescape(text)).strip()


def _core(query: str) -> str:
    q = re.sub(r'[?!.,;:]+', ' ', query or '').strip()
    for w in _QWORDS:
        q = re.sub(r'(?<![%s])%s(?![%s])' % (_LETTER, re.escape(w), _LETTER),
                   ' ', q, flags=re.IGNORECASE)
    return re.sub(r'\s+', ' ', q).strip() or (query or '').strip()


def _looks_like_arithmetic(text: str) -> bool:
    t = (text or '').strip()
    return bool(re.fullmatch(r"[\d\s\+\-\*/%\(\)\.,=]+", t)) and any(ch.isdigit() for ch in t)


def should_lookup(query: str) -> bool:
    t = (query or '').strip()
    if len(t) < 4:
        return False
    if _fold(t).strip(' !?.,') in _SMALL_TALK:
        return False
    if _looks_like_arithmetic(t):
        return False
    if _fold(t).startswith(('tesekkur', 'sagol', 'thank')):
        return False
    return True


def _wiki(lang: str, query: str) -> Optional[WebResult]:
    params = urllib.parse.urlencode({
        'action': 'query', 'generator': 'search', 'gsrsearch': query,
        'gsrlimit': '3', 'prop': 'extracts', 'exintro': '1',
        'explaintext': '1', 'exlimit': '3', 'redirects': '1',
        'format': 'json', 'formatversion': '2',
    })
    try:
        data = _json('https://%s.wikipedia.org/w/api.php?%s' % (lang, params))
    except Exception as exc:
        _note(exc)
        return None
    pages = [p for p in ((data.get('query') or {}).get('pages') or [])
             if (p.get('extract') or '').strip()]
    pages.sort(key=lambda p: p.get('index', 99))
    for page in pages:
        body = _clean(page.get('extract') or '')
        if len(body) < 40:
            continue
        title = page.get('title') or query
        url = 'https://%s.wikipedia.org/wiki/%s' % (
            lang, urllib.parse.quote(title.replace(' ', '_')))
        return WebResult(title, body, url, 'Wikipedia · %s' % lang)
    return None


def _ddg(query: str) -> Optional[WebResult]:
    params = urllib.parse.urlencode({'q': query, 'format': 'json',
                                     'no_html': 1, 'skip_disambig': 1})
    try:
        data = _json('https://api.duckduckgo.com/?' + params, timeout=6.0)
    except Exception as exc:
        _note(exc)
        return None
    abstract = _clean(data.get('AbstractText') or '')
    if abstract:
        return WebResult(data.get('Heading') or query, abstract,
                         data.get('AbstractURL') or '', 'DuckDuckGo')
    for item in data.get('RelatedTopics') or []:
        if isinstance(item, dict) and item.get('Text'):
            link = item.get('FirstURL') or ''
            name = link.rsplit('/', 1)[-1].replace('_', ' ') or query
            return WebResult(name, _clean(item['Text']), link, 'DuckDuckGo')
    return None


def lookup(query: str) -> Optional[WebResult]:
    global _LAST_ERROR
    key = _core(query).lower()
    if not key:
        _LAST_ERROR = 'boş sorgu'
        return None
    if not should_lookup(query):
        _LAST_ERROR = 'kısa-devre: web dışı girdi'
        return None
    if key in _CACHE:
        return _CACHE[key]

    _LAST_ERROR = None
    core = _core(query)
    result = _wiki('tr', core)
    if result is None:
        result = _wiki('en', core)
    if result is None:
        result = _ddg(core)
    if result is None and _LAST_ERROR is None:
        _LAST_ERROR = 'sonuç bulunamadı'

    _CACHE[key] = result
    return result


def render(result: WebResult) -> str:
    out = '**%s** — web’den (%s)' % (result.title, result.source)
    out += '\n' + result.text
    if result.url:
        out += '\n\nKaynak: ' + result.url
    return out


def probe() -> str:
    tests = (
        ('Wikipedia (tr)', 'https://tr.wikipedia.org/w/api.php?action=query&meta=siteinfo&format=json'),
        ('Wikipedia (en)', 'https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&format=json'),
        ('DuckDuckGo', 'https://api.duckduckgo.com/?q=test&format=json&no_html=1'),
    )
    lines = []
    for name, url in tests:
        try:
            _get(url, timeout=6.0)
            lines.append('  ✓ %s — erişilebilir (hata: yok)' % name)
        except Exception as exc:
            lines.append('  ✗ %s — hata: %s' % (name, _describe(exc)))
    return '\n'.join(lines)


def is_miss(reply: str) -> bool:
    low = (reply or '').lower()
    return any(m in low for m in _MISS_MARKERS)
