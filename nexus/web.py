"""nexus/web.py — yerel kayıtta olmayan sorular için web katmanı (yalnız stdlib).

Ağ yoksa sessizce None döner. 1.4.3: Wikipedia REST summary yerine
generator=search + prop=extracts; tek istekte arama + giriş özeti.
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
_CACHE_MAX = 64
_LAST_ERROR: Optional[str] = None
_MISS_MARKERS = ('hazır bir kaydım yok', 'hazir bir kaydim yok')
_FOLD = str.maketrans('çğıöşüâîû', 'cgiosuaiu')
_LETTER = '0-9A-Za-zÇĞİÖŞÜçğıöşü'
_QWORDS = ('nedir', 'kimdir', 'ne demek', 'ne anlama gelir', 'nasıl', 'neden',
           'niçin', 'ne zaman', 'hakkında', 'bilgi ver', 'anlat', 'açıkla',
           'nerede', 'hangisi', 'kaç', 'mi', 'mı', 'mu', 'mü',
           'what is', 'who is', 'tell me about')


@dataclass
class WebResult:
    title: str
    text: str
    url: str
    source: str


def _fold(t):
    return (t or '').lower().translate(_FOLD)


def _describe(exc):
    if isinstance(exc, urllib.error.HTTPError):
        return 'HTTP %s' % exc.code
    if isinstance(exc, urllib.error.URLError):
        return str(getattr(exc, 'reason', exc))
    return '%s: %s' % (type(exc).__name__, exc)


def _note(exc):
    global _LAST_ERROR
    _LAST_ERROR = _describe(exc)


def last_error():
    return _LAST_ERROR


def _get(url, timeout=_TIMEOUT):
    req = urllib.request.Request(url, headers={
        'User-Agent': _UA,
        'Accept': 'application/json, text/html;q=0.8, */*;q=0.5',
        'Accept-Language': 'tr,en;q=0.8',
        'Connection': 'close',
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'replace')


def _json(url, timeout=_TIMEOUT):
    return json.loads(_get(url, timeout))


def _clean(text):
    text = re.sub(r'<[^>]+>', '', text or '')
    return re.sub(r'\s+', ' ', html.unescape(text)).strip()


def _trim(text, limit=900):
    if len(text) <= limit:
        return text
    cut = text[:limit]
    dot = max(cut.rfind('. '), cut.rfind('? '), cut.rfind('! '))
    if dot > limit // 2:
        return cut[:dot + 1].strip()
    return cut.rsplit(' ', 1)[0].strip() + '…'


def _core(query):
    q = re.sub(r'[?!.,;:]+', ' ', query or '').strip()
    for w in _QWORDS:
        q = re.sub(r'(?<![%s])%s(?![%s])' % (_LETTER, re.escape(w), _LETTER),
                   ' ', q, flags=re.IGNORECASE)
    return re.sub(r'\s+', ' ', q).strip() or (query or '').strip()


def _wiki(lang, query):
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
        return WebResult(title, _trim(body), url, 'Wikipedia · %s' % lang)
    return None


def _ddg(query):
    params = urllib.parse.urlencode({'q': query, 'format': 'json',
                                     'no_html': 1, 'skip_disambig': 1})
    try:
        data = _json('https://api.duckduckgo.com/?' + params, timeout=6.0)
    except Exception as exc:
        _note(exc)
        return None
    abstract = _clean(data.get('AbstractText') or '')
    if abstract:
        return WebResult(data.get('Heading') or query, _trim(abstract),
                         data.get('AbstractURL') or '', 'DuckDuckGo')
    for item in data.get('RelatedTopics') or []:
        if isinstance(item, dict) and item.get('Text'):
            link = item.get('FirstURL') or ''
            name = link.rsplit('/', 1)[-1].replace('_', ' ') or query
            return WebResult(name, _trim(_clean(item['Text'])), link, 'DuckDuckGo')
    return None


def lookup(query):
    key = _core(query).lower()
    if not key:
        return None
    if key in _CACHE:
        return _CACHE[key]
    core = _core(query)
    result = None
    for lang in ('tr', 'en'):
        result = _wiki(lang, core)
        if result:
            break
    if result is None:
        result = _ddg(core)
    if len(_CACHE) >= _CACHE_MAX:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = result
    return result


def render(result):
    out = '**%s** — web’den (%s)' % (result.title, result.source)
    out += '\n' + result.text
    if result.url:
        out += '\n\nKaynak: ' + result.url
    return out


def probe():
    tests = (
        ('Wikipedia (tr)', 'https://tr.wikipedia.org/w/api.php?action=query&meta=siteinfo&format=json'),
        ('Wikipedia (en)', 'https://en.wikipedia.org/w/api.php?action=query&meta=siteinfo&format=json'),
        ('DuckDuckGo', 'https://api.duckduckgo.com/?q=test&format=json&no_html=1'),
    )
    lines = []
    for name, url in tests:
        try:
            _get(url, timeout=6.0)
            lines.append('  ✓ %s — erişilebilir' % name)
        except Exception as exc:
            lines.append('  ✗ %s — %s' % (name, _describe(exc)))
    return '\n'.join(lines)


def is_miss(reply):
    low = (reply or '').lower()
    return any(m in low for m in _MISS_MARKERS)
