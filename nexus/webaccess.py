"""nexus/webaccess.py — web araması (Vikipedi, DuckDuckGo) ve bağlantı okuma.

nexus çevrimdışı önceliklidir: web yalnızca açık istekte ("internette ara: …",
"vikipedi …", bir bağlantıyı "oku/özetle") ve yerel motor cevap veremediğinde
(`fallback`, web erişimi açıksa) kullanılır.

Güvenlik kuralları:
* Yalnızca http/https, yalnızca GET; çerez, kimlik doğrulama, kullanıcıyı tanıtan başlık yok.
  User-Agent genel: `nexus-ai/<sürüm> (yerel asistan)`.
* Her istekten ve her yönlendirme adımından (en çok 5) önce sunucu adı çözülür;
  loopback, özel, link-local, çoklu yayın, ayrılmış, belirsiz ve CGNAT (100.64/10)
  adresleri reddedilir (IPv4, IPv6, IPv4-eşlemeli IPv6 dahil). Denetim ile bağlantı
  arasındaki DNS yeniden bağlama (rebinding) penceresi masaüstü asistanı için kabul edildi.
* Boyut sınırı (akış hâlinde okunur), zaman aşımı, gzip/deflate çözme (sıkıştırma bombası
  sınırlı), karakter kümesi tespiti, içerik türü denetimi.
* Bağlantı düzeyinde hata olursa 60 sn "çevrimdışı" sayılır (fallback beklemesin);
  küçük bellek önbelleği (≤ 64 kayıt, ≤ 4 MB, 10 dk).

Tüm HTTP tek fonksiyondan geçer: `_http_get` (testler bunu taklit eder); tek bir
isteği `_open_once` yapar, DNS çözümü `_resolve` içindedir.
"""

from __future__ import annotations

import codecs
import html as _html
import ipaddress
import json
import os
import re
import socket
import threading
import time
import zlib
from collections import OrderedDict
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, quote, unquote, urldefrag, urlencode, urljoin, urlsplit, urlunsplit

from .artifacts import Reply
from .textutil import fold, fold_word, tr_lower

__all__ = [
    "WebError", "SearchResult", "PageText",
    "enabled", "set_enabled", "status",
    "wiki_summary", "wiki_search", "ddg_instant", "ddg_search", "search",
    "fetch_text", "html_to_text", "summarize",
    "handle", "fallback", "intent", "extract_topic", "web_command", "clear_cache",
]

# ---------------------------------------------------------------- sabitler

DEFAULT_TIMEOUT = 8.0
FALLBACK_TIMEOUT = 4.0
MAX_REDIRECTS = 5
MAX_TEXT_CHARS = 20000
OFFLINE_MEMO_SECONDS = 60.0
CACHE_MAX_ENTRIES = 64
CACHE_TTL = 600.0
CACHE_MAX_BYTES = 4000000
CACHE_MAX_ITEM = 512000
JSON_MAX_BYTES = 600000

PRIVATE_MSG = "Bu adres yerel/özel ağda; güvenlik nedeniyle açılmıyor."

_OFF_VALUES = ("1", "true", "evet", "yes", "on")
_REDIRECT_CODES = (301, 302, 303, 307, 308)
_CGNAT = ipaddress.ip_network("100.64.0.0/10")
_NAT64 = ipaddress.ip_network("64:ff9b::/96")
_LANG_RE = re.compile(r"^[a-z]{2,3}(?:-[a-z]{2,8})?$")


class WebError(Exception):
    """Kullanıcıya gösterilebilir Türkçe hata.

    `offline`: bağlantı düzeyinde hata (DNS, zaman aşımı, reddedilen bağlantı).
    `status`: HTTP durum kodu (varsa)."""

    def __init__(self, message: str, *, offline: bool = False, status: Optional[int] = None) -> None:
        super().__init__(message)
        self.offline = offline
        self.status = status


@dataclass
class SearchResult:
    """Tek bir arama sonucu."""

    title: str
    url: str
    snippet: str
    source: str                                  # "wikipedia" | "duckduckgo"


@dataclass
class PageText:
    """Bir web sayfasından çıkarılmış okunabilir metin."""

    url: str
    final_url: str
    title: str
    text: str
    headings: List[str] = field(default_factory=list)
    links: List[Tuple[str, str]] = field(default_factory=list)
    truncated: bool = False
    word_count: int = 0


@dataclass
class _Response:
    """`_http_get` çıktısı: çözülmüş (sıkıştırması açılmış) gövde."""

    url: str
    final_url: str
    status: int
    content_type: str                            # "text/html" (parametresiz, küçük harf)
    charset: str                                 # başlıktaki charset ("" = yok)
    body: bytes
    truncated: bool = False


# ---------------------------------------------------------------- durum (küçük, sınırlı)

_LOCK = threading.RLock()
_CACHE: "OrderedDict[Tuple[str, str, int], Tuple[float, _Response]]" = OrderedDict()
_NET: Dict[str, Any] = {"offline_until": 0.0, "last_error": None, "last_ok": None, "cache_bytes": 0}
_OPENER: List[Any] = []


def _now() -> float:
    return time.monotonic()


def clear_cache() -> None:
    """Önbelleği, çevrimdışı hafızasını ve son hata kaydını sıfırlar."""
    with _LOCK:
        _CACHE.clear()
        _NET.update(offline_until=0.0, last_error=None, last_ok=None, cache_bytes=0)


def _env_offline() -> bool:
    return tr_lower(os.environ.get("NEXUS_OFFLINE", "")).strip() in _OFF_VALUES


def enabled(state: Optional[dict] = None) -> bool:
    """Web erişimi açık mı? NEXUS_OFFLINE ayarlıysa ya da sohbette kapatıldıysa False."""
    if _env_offline():
        return False
    if isinstance(state, dict):
        v = state.get("web.enabled")
        if v is not None and not v:
            return False
    return True


def set_enabled(state: dict, on: bool) -> None:
    """Sohbet durumuna web erişimi tercihini yazar."""
    if isinstance(state, dict):
        state["web.enabled"] = bool(on)


def _offline_active() -> bool:
    with _LOCK:
        return _now() < float(_NET["offline_until"])


def _note_error(e: WebError) -> None:
    with _LOCK:
        _NET["last_error"] = (_now(), str(e))
        if e.offline:
            _NET["offline_until"] = _now() + OFFLINE_MEMO_SECONDS


def _note_ok() -> None:
    with _LOCK:
        _NET["last_ok"] = _now()
        _NET["offline_until"] = 0.0


def _ago(seconds: float) -> str:
    s = max(0, int(seconds))
    if s < 60:
        return "%d sn önce" % s
    if s < 3600:
        return "%d dk önce" % (s // 60)
    return "%d sa önce" % (s // 3600)


def status(state: Optional[dict] = None) -> str:
    """Tek satırlık Türkçe durum: açık/kapalı, bağlantı, son hata."""
    if _env_offline():
        parts = ["Web erişimi kapalı (NEXUS_OFFLINE ortam değişkeni ayarlı)"]
    elif not enabled(state):
        parts = ["Web erişimi kapalı (bu sohbette kapatıldı)"]
    else:
        parts = ["Web erişimi açık"]
    with _LOCK:
        now = _now()
        until = float(_NET["offline_until"])
        last_ok = _NET["last_ok"]
        last_err = _NET["last_error"]
    if enabled(state) and now < until:
        parts.append("bağlantı yok gibi görünüyor, %d sn sonra yeniden denenecek" % max(1, int(until - now)))
    if last_ok is not None:
        parts.append("son başarılı istek " + _ago(now - last_ok))
    if last_err is not None:
        parts.append("son hata: %s (%s)" % (last_err[1], _ago(now - last_err[0])))
    else:
        parts.append("son hata: yok")
    return " · ".join(parts)


# ---------------------------------------------------------------- adres denetimi (SSRF)

_SCHEME_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.\-]*):(?!\d)")
_URL_SAFE = "/%:@!$&'()*+,;=-._~"


def _normalize_url(url: str) -> str:
    """Şemasız adrese https ekler, IDN sunucu adını ve ASCII dışı yolu kodlar, #parçayı atar."""
    url = (url or "").strip()
    if not url:
        raise WebError("Adres boş.")
    if not _SCHEME_RE.match(url):
        url = ("https:" + url) if url.startswith("//") else ("https://" + url)
    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https"):
        return urlunsplit((scheme, parts.netloc, parts.path, parts.query, ""))
    try:
        port = parts.port
    except ValueError:
        raise WebError("Adres geçersiz: port numarası hatalı.")
    host = (parts.hostname or "").rstrip(".")
    if host and any(ord(c) > 127 for c in host):
        try:
            host = host.encode("idna").decode("ascii")
        except UnicodeError:
            raise WebError("Adres geçersiz: sunucu adı okunamadı.")
    hostpart = "[%s]" % host if ":" in host else host
    userinfo = parts.netloc.rpartition("@")[0] if "@" in parts.netloc else ""
    netloc = (userinfo + "@" if userinfo else "") + hostpart + (":%d" % port if port is not None else "")
    path = quote(parts.path or "/", safe=_URL_SAFE)
    query = quote(parts.query, safe=_URL_SAFE + "?")
    return urlunsplit((scheme, netloc, path, query, ""))


def _ip_blocked(ip: Any) -> bool:
    """Yerel/özel/ayrılmış adres mi? (IPv4-eşlemeli, 6to4, Teredo, NAT64 içindeki IPv4 de denetlenir)"""
    if ip.version == 6:
        if ip.ipv4_mapped is not None:
            return _ip_blocked(ip.ipv4_mapped)
        if ip.sixtofour is not None and _ip_blocked(ip.sixtofour):
            return True
        if ip.teredo is not None and any(_ip_blocked(x) for x in ip.teredo):
            return True
        if ip in _NAT64 and _ip_blocked(ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)):
            return True
        if ip.is_site_local:
            return True
    elif ip in _CGNAT:
        return True
    return bool(ip.is_loopback or ip.is_private or ip.is_link_local or ip.is_multicast
                or ip.is_reserved or ip.is_unspecified or not ip.is_global)


def _resolve(host: str, port: int) -> List[Any]:
    """Sunucu adını IP adreslerine çözer (IP yazılmışsa DNS'e gitmez)."""
    try:
        return [ipaddress.ip_address(host)]
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM)
    except (socket.gaierror, UnicodeError, OSError):
        raise WebError("'%s' adresi bulunamadı; internet bağlantısı olmayabilir ya da adres yanlış "
                       "yazılmış olabilir." % host, offline=True)
    out = []
    for info in infos:
        addr = info[4][0]
        if isinstance(addr, str):
            addr = addr.split("%", 1)[0]
        try:
            out.append(ipaddress.ip_address(addr))
        except ValueError:
            continue
    if not out:
        raise WebError("'%s' adresi çözülemedi." % host, offline=True)
    return out


def _check_url(url: str) -> None:
    """İstekten önce: şema, kimlik bilgisi, sunucu adı ve çözülen her IP denetlenir."""
    parts = urlsplit(url)
    scheme = parts.scheme.lower()
    if scheme not in ("http", "https"):
        raise WebError("Yalnızca http ve https adresleri açılabilir (file:, ftp:, data: gibi adresler "
                       "desteklenmez).")
    if "@" in parts.netloc:
        raise WebError("Kullanıcı adı veya parola içeren adresler açılmıyor.")
    host = (parts.hostname or "").rstrip(".").lower()
    if not host:
        raise WebError("Adres geçersiz: sunucu adı yok.")
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".lan", ".home.arpa")):
        raise WebError(PRIVATE_MSG)
    try:
        port = parts.port or (443 if scheme == "https" else 80)
    except ValueError:
        raise WebError("Adres geçersiz: port numarası hatalı.")
    for ip in _resolve(host, port):
        if _ip_blocked(ip):
            raise WebError(PRIVATE_MSG)


# ---------------------------------------------------------------- HTTP

def _version() -> str:
    try:
        from . import __version__
        return str(__version__)
    except Exception:
        return "1.7.0"


def _user_agent() -> str:
    return "nexus-ai/%s (yerel asistan)" % _version()


_ACCEPT = {
    "html": "text/html,application/xhtml+xml,text/plain;q=0.9,application/json;q=0.8",
    "json": "application/json",
}


def _headers(accept: str = "html") -> Dict[str, str]:
    """Gönderilen tek başlıklar: genel User-Agent, Accept*, Connection."""
    return {
        "User-Agent": _user_agent(),
        "Accept": _ACCEPT.get(accept, _ACCEPT["html"]),
        "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.7",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "close",
    }


def _get_opener() -> Any:
    """Kendiliğinden yönlendirmeyi kapatan, çerezsiz urllib açıcısı (bir kez kurulur)."""
    if _OPENER:
        return _OPENER[0]
    import urllib.request

    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
            return None                          # 3xx -> HTTPError; elle izlenir

    opener = urllib.request.build_opener(_NoRedirect())
    opener.addheaders = []
    _OPENER.append(opener)
    return opener


def _lower_headers(h: Any) -> Dict[str, str]:
    out: Dict[str, str] = {}
    try:
        items = h.items()
    except Exception:
        return out
    for k, v in items:
        out.setdefault(str(k).lower(), str(v))
    return out


def _open_once(url: str, headers: Dict[str, str], timeout: float) -> Tuple[int, Dict[str, str], Any]:
    """Tek GET isteği, yönlendirme izlemeden: (durum, küçük harfli başlıklar, okunabilir gövde)."""
    import ssl
    import urllib.error
    import urllib.request

    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        resp = _get_opener().open(req, timeout=timeout)
        return int(getattr(resp, "status", None) or resp.getcode() or 200), _lower_headers(resp.headers), resp
    except urllib.error.HTTPError as e:
        return int(e.code), _lower_headers(e.headers), e
    except urllib.error.URLError as e:
        reason = e.reason
        if isinstance(reason, (socket.timeout, TimeoutError)):
            raise WebError("Bağlantı zaman aşımına uğradı.", offline=True)
        if isinstance(reason, ssl.SSLError) or "CERTIFICATE" in str(reason).upper():
            raise WebError(_ssl_message(reason))
        if isinstance(reason, ConnectionRefusedError):
            raise WebError("Sunucu bağlantıyı reddetti.", offline=True)
        if isinstance(reason, socket.gaierror):
            raise WebError("Sunucu adı çözülemedi; internet bağlantısı olmayabilir.", offline=True)
        raise WebError("Bağlantı kurulamadı (%s)." % (reason,), offline=True)
    except (socket.timeout, TimeoutError):
        raise WebError("Bağlantı zaman aşımına uğradı.", offline=True)
    except ssl.SSLError as e:
        raise WebError(_ssl_message(e))
    except (ConnectionError, OSError) as e:
        raise WebError("Bağlantı hatası (%s)." % (e.__class__.__name__,), offline=True)
    except Exception as e:                       # http.client.HTTPException, ValueError ...
        raise WebError("Bağlantı hatası (%s)." % (e.__class__.__name__,))


def _ssl_message(err: Any) -> str:
    """Sertifika hatasını Türkçe açıklar; doğrulama asla kapatılmaz."""
    low = str(getattr(err, "verify_message", "") or err).lower()
    head = "Güvenli bağlantı kurulamadı: "
    tail = " Güvenlik nedeniyle sertifikası doğrulanamayan sitelere bağlanmıyorum."
    if "local issuer" in low or "self-signed" in low or "self signed" in low or "unknown ca" in low:
        return (head + "sitenin sertifika zinciri doğrulanamadı (bu bilgisayarın güvenilir kök sertifikaları "
                "arasında gerekli sertifika yok ya da sertifika kendinden imzalı)." + tail)
    if "hostname" in low or "ip address mismatch" in low:
        return head + "sertifika bu adrese ait değil." + tail
    if "expired" in low:
        return head + "sitenin sertifikasının süresi dolmuş." + tail
    return head + "sertifika/SSL hatası." + tail


def _parse_ctype(value: str) -> Tuple[str, str]:
    """'text/html; charset=UTF-8' -> ('text/html', 'utf-8')"""
    value = value or ""
    mime = value.split(";", 1)[0].strip().lower()
    m = re.search(r"charset\s*=\s*[\"']?([A-Za-z0-9_.:\-]+)", value, re.I)
    return mime, (m.group(1).lower() if m else "")


_JS_TYPES = ("application/javascript", "application/x-javascript", "text/javascript")


def _check_content_type(mime: str, accept: str) -> None:
    """İzin verilenler: text/html, application/xhtml+xml, application/json (+json), her text/* türü."""
    if not mime:
        return                                   # tür yok: gövdeye bakılarak karar verilir
    if mime in ("text/html", "application/xhtml+xml", "application/json") or mime.endswith("+json"):
        return
    if mime.startswith("text/"):
        return
    if accept == "json" and mime in _JS_TYPES:
        return                                   # DuckDuckGo API'si JSON'u bu türle gönderir
    raise WebError("Bu adres metin değil (%s); yalnızca web sayfası, düz metin ve JSON okuyabiliyorum." % mime)


def _read_limited(fp: Any, max_bytes: int, deadline: float) -> Tuple[bytes, bool]:
    """Gövdeyi parça parça okur; `max_bytes` aşılırsa keser (truncated=True)."""
    chunks: List[bytes] = []
    total = 0
    truncated = False
    while True:
        if _now() > deadline:
            raise WebError("Sayfa zamanında gelmedi (zaman aşımı).", offline=True)
        try:
            chunk = fp.read(min(65536, max_bytes + 1 - total))
        except (socket.timeout, TimeoutError):
            raise WebError("Sayfa zamanında gelmedi (zaman aşımı).", offline=True)
        except Exception as e:
            raise WebError("Bağlantı yarıda kesildi (%s)." % (e.__class__.__name__,))
        if not chunk:
            break
        chunks.append(chunk)
        total += len(chunk)
        if total > max_bytes:
            truncated = True
            break
    data = b"".join(chunks)
    return data[:max_bytes], truncated


def _decompress(raw: bytes, encoding: str, max_bytes: int) -> Tuple[bytes, bool]:
    """gzip/deflate çözer; çıktı `max_bytes` ile sınırlı (sıkıştırma bombasına karşı)."""
    enc = (encoding or "").strip().lower()
    if enc in ("", "identity", "none"):
        return raw, False
    if enc in ("gzip", "x-gzip"):
        objs = [zlib.decompressobj(16 + zlib.MAX_WBITS)]
    elif enc == "deflate":
        objs = [zlib.decompressobj(zlib.MAX_WBITS), zlib.decompressobj(-zlib.MAX_WBITS)]
    else:
        raise WebError("Sunucu desteklenmeyen bir sıkıştırma kullandı (%s)." % enc)
    for d in objs:
        try:
            out = d.decompress(raw, max_bytes + 1)
        except zlib.error:
            continue
        truncated = len(out) > max_bytes or bool(d.unconsumed_tail)
        return out[:max_bytes], truncated
    raise WebError("Sayfa verisi bozuk geldi (sıkıştırma hatası).")


def _http_get(url: str, *, timeout: float = DEFAULT_TIMEOUT, max_bytes: int = 2000000,
              accept: str = "html") -> _Response:
    """TEK HTTP giriş noktası: güvenli GET + elle yönlendirme (en çok 5 adım, her adım denetlenir)."""
    deadline = _now() + max(0.5, float(timeout))
    current = _normalize_url(url)
    headers = _headers(accept)
    for _hop in range(MAX_REDIRECTS + 1):
        _check_url(current)
        remaining = deadline - _now()
        if remaining <= 0:
            raise WebError("Bağlantı zaman aşımına uğradı.", offline=True)
        code, hdrs, fp = _open_once(current, headers, remaining)
        try:
            if code in _REDIRECT_CODES:
                loc = hdrs.get("location", "").strip()
                if not loc:
                    raise WebError("Sunucu yönlendirme yaptı ama yeni adresi bildirmedi.", status=code)
                current = _normalize_url(urljoin(current, loc))
                continue
            if code >= 400:
                raise WebError(_http_status_message(code), status=code)
            mime, charset = _parse_ctype(hdrs.get("content-type", ""))
            _check_content_type(mime, accept)
            raw, cut = _read_limited(fp, max_bytes, deadline)
            body, cut2 = _decompress(raw, hdrs.get("content-encoding", ""), max_bytes)
            return _Response(url=url, final_url=current, status=code, content_type=mime,
                             charset=charset, body=body, truncated=cut or cut2)
        finally:
            try:
                fp.close()
            except Exception:
                pass
    raise WebError("Çok fazla yönlendirme var (en fazla %d adım izlenir)." % MAX_REDIRECTS)


def _http_status_message(code: int) -> str:
    if code == 404:
        return "Sayfa bulunamadı (HTTP 404)."
    if code in (401, 403):
        return "Sunucu bu sayfaya erişime izin vermedi (HTTP %d)." % code
    if code == 429:
        return "Sunucu çok fazla istek aldığını söylüyor (HTTP 429); biraz sonra tekrar dene."
    if code >= 500:
        return "Sunucu şu an hata veriyor (HTTP %d)." % code
    return "Sunucu isteği kabul etmedi (HTTP %d)." % code


def _get(url: str, *, timeout: float = DEFAULT_TIMEOUT, max_bytes: int = 2000000,
         accept: str = "html", use_cache: bool = True) -> _Response:
    """`_http_get` sarmalayıcısı: önbellek, çevrimdışı hafızası, son hata kaydı."""
    key = (url, accept, int(max_bytes))
    now = _now()
    if use_cache:
        with _LOCK:
            hit = _CACHE.get(key)
            if hit is not None:
                if now - hit[0] <= CACHE_TTL:
                    _CACHE.move_to_end(key)
                    return hit[1]
                _CACHE.pop(key, None)
                _NET["cache_bytes"] -= len(hit[1].body)
    try:
        resp = _http_get(url, timeout=timeout, max_bytes=max_bytes, accept=accept)
    except WebError as e:
        _note_error(e)
        raise
    except Exception as e:                       # beklenmeyen: kullanıcıya düzgün mesaj
        err = WebError("Beklenmeyen ağ hatası (%s)." % (e.__class__.__name__,))
        _note_error(err)
        raise err
    _note_ok()
    if use_cache and len(resp.body) <= CACHE_MAX_ITEM:
        with _LOCK:
            old = _CACHE.pop(key, None)
            if old is not None:
                _NET["cache_bytes"] -= len(old[1].body)
            _CACHE[key] = (now, resp)
            _NET["cache_bytes"] += len(resp.body)
            while _CACHE and (len(_CACHE) > CACHE_MAX_ENTRIES or _NET["cache_bytes"] > CACHE_MAX_BYTES):
                _k, (_t, r) = _CACHE.popitem(last=False)
                _NET["cache_bytes"] -= len(r.body)
    return resp


def _parallel(fns: List[Callable[[], Any]]) -> List[Tuple[Any, Optional[BaseException]]]:
    """Fonksiyonları kısa ömürlü iş parçacıklarında paralel çalıştırır: [(sonuç, hata)]."""
    def run(f: Callable[[], Any]) -> Tuple[Any, Optional[BaseException]]:
        try:
            return f(), None
        except Exception as e:                   # hata çağırana değer olarak döner
            return None, e

    if len(fns) <= 1:
        return [run(f) for f in fns]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=len(fns)) as ex:
        futs = [ex.submit(run, f) for f in fns]
        return [f.result() for f in futs]


# ---------------------------------------------------------------- karakter kümesi

_META_CHARSET = re.compile(rb"<meta[^>]{0,300}?charset\s*=\s*[\"']?\s*([A-Za-z0-9_.:\-]{1,40})", re.I)
_LATIN_HEADERS = ("iso-8859-1", "latin-1", "latin1", "us-ascii", "ascii", "iso8859-1")


def _try_decode(body: bytes, name: str) -> Optional[str]:
    try:
        return body.decode(name)
    except UnicodeDecodeError as e:
        if e.start >= len(body) - 4 and name in ("utf-8", "utf8"):
            try:                                 # sona kesilmiş yarım karakter
                return body[:e.start].decode(name)
            except UnicodeDecodeError:
                return None
        return None
    except Exception:
        return None


def _cp1254_repair(err: UnicodeError) -> Tuple[str, int]:
    """UTF-8 içindeki geçersiz baytları cp1254 olarak okur (karışık kodlanmış Türkçe metin)."""
    if isinstance(err, UnicodeDecodeError):
        return err.object[err.start:err.end].decode("cp1254", "replace"), err.end
    raise err


codecs.register_error("nexus.cp1254", _cp1254_repair)


def _utf8_quality(body: bytes) -> Tuple[int, int]:
    """(geçerli ASCII dışı karakter, geçersiz dizi) sayıları."""
    s = body.decode("utf-8", "replace")
    bad = s.count("�")
    return sum(1 for c in s if ord(c) > 127) - bad, bad


def _decode(body: bytes, charset: str = "", html_mode: bool = True) -> str:
    """Sıra: BOM -> Content-Type -> <meta charset> -> UTF-8 -> cp1254 -> latin-1.

    UTF-8 bildirilmiş ama arada geçersiz bayt olan gövdede (sık görülen karışık Türkçe kodlama)
    geçersiz baytlar cp1254 olarak onarılır; tüm belge yanlış kodlamaya düşürülmez."""
    if body.startswith(codecs.BOM_UTF8):
        return body[3:].decode("utf-8", "nexus.cp1254")
    if body.startswith(codecs.BOM_UTF16_LE) or body.startswith(codecs.BOM_UTF16_BE):
        return body.decode("utf-16", "replace")
    cands: List[Tuple[str, bool]] = []          # (kodlama, açıkça bildirildi mi)
    hdr = (charset or "").strip().strip("\"'").lower()
    if hdr in _LATIN_HEADERS:
        # sık görülen yanlış varsayılan: gövde geçerli UTF-8 ise onu tercih et
        if any(b > 127 for b in body[:200000]) and _try_decode(body, "utf-8") is not None:
            cands.append(("utf-8", False))
    if hdr:
        cands.append((hdr, True))
    if html_mode:
        m = _META_CHARSET.search(body[:8192])
        if m:
            cands.append((m.group(1).decode("ascii", "ignore"), True))
    cands += [("utf-8", False), ("cp1254", False), ("latin-1", False)]
    seen = set()
    for enc, explicit in cands:
        try:
            name = codecs.lookup(enc.strip().strip("\"'").lower()).name
        except LookupError:
            continue
        if name in seen:
            continue
        seen.add(name)
        out = _try_decode(body, name)
        if out is not None:
            return out
        if name == "utf-8":
            good, bad = _utf8_quality(body)
            if explicit or good >= bad:
                return body.decode("utf-8", "nexus.cp1254")
    return body.decode("latin-1", "replace")


# ---------------------------------------------------------------- HTML -> metin

_SKIP_TAGS = frozenset("script style noscript svg canvas template iframe nav footer aside form button "
                       "select textarea object embed math dialog".split())
_VOID = frozenset("area base br col embed hr img input link meta param source track wbr keygen".split())
_BLOCK = frozenset("p div section article main header li ul ol dl dt dd table thead tbody tfoot tr "
                   "caption blockquote pre figure figcaption address center details summary fieldset "
                   "legend body html h1 h2 h3 h4 h5 h6".split())
_HEADING_TAGS = frozenset("h1 h2 h3 h4 h5 h6".split())
_SKIP_ROLES = frozenset("navigation banner contentinfo complementary search menu menubar dialog "
                        "alertdialog toolbar".split())
_SKIP_CLASSES = frozenset("""
mw-editsection reference references mw-references-wrap reflist refbegin navbox navbox-styles
vertical-navbox noprint metadata mw-jump-link toc catlinks printfooter mw-indicators sistersitebox
hatnote infobox sidebar navbar breadcrumb breadcrumbs cookie cookies cookie-banner cookie-consent
cookie-notice consent gdpr advert advertisement ads ad share sharing social social-share
newsletter popup skip-link sr-only visually-hidden screen-reader-text mw-cite-backlink
shortdescription mw-empty-elt site-header site-footer mainmenu main-menu vector-header
vector-main-menu vector-toc vector-page-toolbar vector-menu vector-dropdown vector-sticky-header
vector-column-start vector-column-end vector-settings vector-user-links vector-appearance
mw-portlet mw-footer mw-hidden-catlinks mw-normal-catlinks mw-authority-control authority-control
""".split())
_SKIP_IDS = frozenset("""
mw-navigation mw-head mw-panel footer toc sitesub contentsub jump-to-nav catlinks p-lang
cookie-notice cookie-banner coordinates mw-page-base mw-head-base vector-toc
""".split())
_AUTO_CLOSE = {"p": frozenset({"p"}), "li": frozenset({"li"}), "dt": frozenset({"dt", "dd"}),
               "dd": frozenset({"dt", "dd"}), "tr": frozenset({"tr", "td", "th"}),
               "td": frozenset({"td", "th"}), "th": frozenset({"td", "th"}), "option": frozenset({"option"})}

_F_SKIP, _F_MAIN, _F_HEAD, _F_PRE, _F_HEADING, _F_LINK, _F_TITLE = 1, 2, 4, 8, 16, 32, 64
_WS_RE = re.compile(r"\s+")
_INVISIBLE = dict.fromkeys(map(ord, "​﻿­‎‏"), None)


def _collapse(s: str) -> str:
    return _WS_RE.sub(" ", s.translate(_INVISIBLE)).strip()


class _HTMLText(HTMLParser):
    """html.parser tabanlı okunabilir metin çıkarıcı."""

    def __init__(self, base_url: str = "", heuristics: bool = True) -> None:
        super().__init__(convert_charrefs=True)
        self.base = base_url
        self.page = urldefrag(base_url)[0]
        self.heur = heuristics
        self.stack: List[Tuple[str, int]] = []
        self.n_skip = self.n_main = self.n_head = self.n_pre = 0
        self.in_title = False
        self.title_parts: List[str] = []
        self.meta: Dict[str, str] = {}
        self.chunks: List[Tuple[str, bool]] = []
        self.heading: Optional[List[Tuple[str, bool]]] = None
        self.link: Optional[Tuple[str, List[str], bool]] = None
        self.lines_all: List[str] = []
        self.lines_main: List[str] = []
        self.heads_all: List[str] = []
        self.heads_main: List[str] = []
        self.links_all: List[Tuple[str, str]] = []
        self.links_main: List[Tuple[str, str]] = []
        self.seen_links: set = set()
        self.base_set = False

    # -- yardımcılar
    def _skip_attrs(self, a: Dict[str, str]) -> bool:
        if "hidden" in a or a.get("aria-hidden", "").strip().lower() == "true":
            return True
        style = a.get("style", "").replace(" ", "").lower()
        if "display:none" in style or "visibility:hidden" in style:
            return True
        if not self.heur:
            return False
        if a.get("role", "").strip().lower() in _SKIP_ROLES:
            return True
        if a.get("id", "").strip().lower() in _SKIP_IDS:
            return True
        cls = a.get("class", "").lower().split()
        return any(c in _SKIP_CLASSES for c in cls)

    def _apply(self, flags: int, d: int) -> None:
        if flags & _F_SKIP:
            self.n_skip += d
        if flags & _F_MAIN:
            self.n_main += d
        if flags & _F_HEAD:
            self.n_head += d
        if flags & _F_PRE:
            self.n_pre += d
        if flags & _F_TITLE and d < 0:
            self.in_title = False

    def _flush(self) -> None:
        if self.heading is not None or not self.chunks:
            return
        all_txt = _collapse("".join(t for t, _ in self.chunks))
        main_txt = _collapse("".join(t for t, m in self.chunks if m))
        self.chunks = []
        if all_txt:
            self.lines_all.append(all_txt)
        if main_txt:
            self.lines_main.append(main_txt)

    def _finish_heading(self) -> None:
        parts, self.heading = self.heading or [], None
        txt = _collapse("".join(t for t, _ in parts))
        if not txt:
            return
        in_main = any(m for _, m in parts)
        self.lines_all.append("## " + txt)
        self.heads_all.append(txt)
        if in_main:
            self.lines_main.append("## " + txt)
            self.heads_main.append(txt)

    def _finish_link(self) -> None:
        if self.link is None:
            return
        href, parts, in_main = self.link
        self.link = None
        txt = _collapse("".join(parts))
        if not txt or not href.lower().startswith(("http://", "https://")):
            return
        href = urldefrag(href)[0]
        if not href or href == self.page or href in self.seen_links or len(self.seen_links) >= 400:
            return
        self.seen_links.add(href)
        self.links_all.append((txt[:200], href))
        if in_main:
            self.links_main.append((txt[:200], href))

    def _autoclose(self, tag: str) -> None:
        closes = _AUTO_CLOSE.get(tag)
        if tag in _BLOCK and self.stack and self.stack[-1][0] == "p":
            closes = (closes or frozenset()) | {"p"}
        while closes and self.stack and self.stack[-1][0] in closes:
            t, f = self.stack.pop()
            self._close(t, f)

    def _close(self, tag: str, flags: int) -> None:
        skipping = self.n_skip > 0
        self._apply(flags, -1)
        if skipping:
            return
        if flags & _F_HEADING and self.heading is not None:
            self._finish_heading()
        if flags & _F_LINK:
            self._finish_link()
        if tag in _BLOCK:
            self._flush()

    # -- HTMLParser
    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag = tag.lower()
        a = {str(k).lower(): (v or "") for k, v in attrs}
        if tag == "base" and a.get("href") and not self.base_set:
            self.base = urljoin(self.base, a["href"].strip())
            self.base_set = True
        if tag == "meta":
            key = (a.get("property") or a.get("name") or "").strip().lower()
            if key in ("description", "og:description", "og:title") and a.get("content"):
                self.meta.setdefault(key, _collapse(a["content"]))
        if tag in _VOID:
            if self.n_skip == 0 and self.n_head == 0:
                if tag == "br":
                    if self.heading is not None:
                        self.heading.append((" ", self.n_main > 0))
                    else:
                        self._flush()
                elif tag == "hr":
                    self._flush()
            return
        self._autoclose(tag)
        flags = 0
        if tag == "head":
            flags |= _F_HEAD
        if tag == "title" and not self.title_parts and self.n_skip == 0:
            flags |= _F_TITLE
            self.in_title = True
        if self.n_skip == 0:
            if tag in _SKIP_TAGS or self._skip_attrs(a):
                flags |= _F_SKIP
            elif tag == "header" and self.n_main == 0 and self.n_head == 0:
                flags |= _F_SKIP                 # site başlığı (main/article içindeki header kalır)
        if tag in ("main", "article") or a.get("role", "").strip().lower() == "main":
            flags |= _F_MAIN
        if tag == "pre":
            flags |= _F_PRE
        if tag in _HEADING_TAGS:
            flags |= _F_HEADING
        if tag == "a" and a.get("href"):
            flags |= _F_LINK
        if self.n_skip == 0 and not flags & _F_SKIP and self.n_head == 0:
            if tag in _BLOCK and self.heading is None:
                self._flush()
            if tag in ("td", "th") and self.chunks:
                self.chunks.append((" | ", self.n_main > 0 or bool(flags & _F_MAIN)))
            if flags & _F_HEADING and self.heading is None:
                self._flush()
                self.heading = []
            if flags & _F_LINK and self.link is None:
                href = urljoin(self.base, a["href"].strip())
                self.link = (href, [], self.n_main > 0 or bool(flags & _F_MAIN))
        self.stack.append((tag, flags))
        self._apply(flags, +1)

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        tag = tag.lower()
        if tag in _VOID:
            self.handle_starttag(tag, attrs)
        # <div/> gibi kendiliğinden kapanan blok: yalnızca sınır
        elif self.n_skip == 0 and self.n_head == 0 and tag in _BLOCK:
            self._flush()

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in _VOID:
            if tag == "br" and self.n_skip == 0 and self.n_head == 0 and self.heading is None:
                self._flush()
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                break
        else:
            return
        while len(self.stack) > i:
            t, f = self.stack.pop()
            self._close(t, f)

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
            return
        if self.n_skip or self.n_head or not data:
            return
        in_main = self.n_main > 0
        if self.link is not None:
            self.link[1].append(data)
        if self.heading is not None:
            self.heading.append((data, in_main))
            return
        if self.n_pre and "\n" in data:
            pieces = data.split("\n")
            for j, piece in enumerate(pieces):
                if piece:
                    self.chunks.append((piece, in_main))
                if j < len(pieces) - 1:
                    self._flush()
            return
        self.chunks.append((data, in_main))

    def finish(self) -> None:
        try:
            self.close()
        except Exception:
            pass
        while self.stack:
            t, f = self.stack.pop()
            self._close(t, f)
        if self.heading is not None:
            self._finish_heading()
        self._finish_link()
        self._flush()


def _extract(markup: str, base_url: str, heuristics: bool) -> _HTMLText:
    p = _HTMLText(base_url, heuristics)
    try:
        p.feed(markup)
    except Exception:
        pass                                     # bozuk HTML: o ana kadar okunan kalır
    p.finish()
    return p


def _cap_text(text: str, limit: int = MAX_TEXT_CHARS) -> Tuple[str, bool]:
    if len(text) <= limit:
        return text, False
    cut = text[:limit]
    sp = max(cut.rfind("\n"), cut.rfind(" "))
    if sp > limit * 0.8:
        cut = cut[:sp]
    return cut.rstrip(), True


def html_to_text(markup: str, base_url: str = "") -> PageText:
    """HTML'den okunabilir metin, başlıklar ve mutlak bağlantılar çıkarır (en çok 20 000 karakter).

    script/style/nav/footer/aside/form/button… atılır; <main>/<article>/[role=main] varsa o
    tercih edilir; başlıklar `## …` satırı olur. Kurallar metni boşaltırsa (ör. her şey
    'sidebar' sınıfında) sınıf/id sezgileri kapatılarak bir kez daha okunur."""
    p = _extract(markup or "", base_url, True)
    full_all = "\n".join(p.lines_all)
    if len(full_all) < 200:
        p2 = _extract(markup or "", base_url, False)
        if len("\n".join(p2.lines_all)) > len(full_all):
            p2.title_parts = p2.title_parts or p.title_parts
            p = p2
            full_all = "\n".join(p.lines_all)
    full_main = "\n".join(p.lines_main)
    use_main = bool(full_main) and (len(full_main) >= 500 or len(full_main) >= 0.2 * len(full_all))
    lines = p.lines_main if use_main else p.lines_all
    heads = p.heads_main if use_main else p.heads_all
    links = p.links_main if (use_main and p.links_main) else p.links_all
    text = "\n".join(lines)
    desc = p.meta.get("description") or p.meta.get("og:description") or ""
    if len(text) < 200 and desc and fold(desc) not in fold(text):
        text = (desc + "\n" + text).strip()
    title = _collapse("".join(p.title_parts)) or p.meta.get("og:title", "") or (heads[0] if heads else "")
    words = len(text.split())
    text, cut = _cap_text(text)
    return PageText(url=base_url, final_url=base_url, title=title[:300], text=text,
                    headings=[h[:200] for h in heads], links=links, truncated=cut, word_count=words)


def _page_from_response(resp: _Response, original: str) -> PageText:
    mime = resp.content_type
    head = resp.body[:512].lstrip().lower()
    is_html = mime in ("text/html", "application/xhtml+xml") or (
        not mime and (head.startswith(b"<!doctype html") or head.startswith(b"<html") or b"<body" in head))
    if is_html:
        page = html_to_text(_decode(resp.body, resp.charset, True), resp.final_url)
        page.url = original
    elif mime == "application/json" or mime.endswith("+json"):
        raw = _decode(resp.body, resp.charset or "utf-8", False)
        try:
            raw = json.dumps(json.loads(raw), ensure_ascii=False, indent=2)
        except ValueError:
            pass
        text, cut = _cap_text(raw)
        page = PageText(url=original, final_url=resp.final_url, title=_url_label(resp.final_url),
                        text=text, truncated=cut, word_count=len(raw.split()))
    else:
        raw = _decode(resp.body, resp.charset, False).replace("\r\n", "\n").replace("\r", "\n")
        raw = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", raw)
        heads = [ln.lstrip("#").strip() for ln in raw.split("\n") if re.match(r"^#{1,6}\s+\S", ln)]
        text, cut = _cap_text(raw.strip())
        page = PageText(url=original, final_url=resp.final_url, title=_url_label(resp.final_url),
                        text=text, headings=heads[:50], truncated=cut, word_count=len(raw.split()))
    page.final_url = resp.final_url
    page.truncated = page.truncated or resp.truncated
    return page


def _url_label(url: str) -> str:
    parts = urlsplit(url)
    tail = unquote(parts.path.rstrip("/").rsplit("/", 1)[-1]) if parts.path.strip("/") else ""
    return (parts.hostname or url) + ((" · " + tail) if tail else "")


def fetch_text(url: str, max_bytes: int = 2000000, timeout: float = 10.0) -> PageText:
    """Bir adresi güvenli biçimde indirip okunabilir metne çevirir. Hata -> WebError."""
    if not isinstance(url, str) or not url.strip():
        raise WebError("Adres boş.")
    target = _normalize_url(url)
    # SSRF denetimi `_http_get` içinde her adımda yapılır; önbellekte yalnızca denetlenmiş yanıt olur.
    resp = _get(target, timeout=timeout, max_bytes=max(1024, int(max_bytes)), accept="html")
    return _page_from_response(resp, url.strip())


# ---------------------------------------------------------------- özetleme

_STOP_TR = frozenset(fold(w) for w in """
ve veya ile ya da de ki mi mı mu mü ama fakat ancak lakin çok daha en gibi için olan olarak olduğu
oldu olur olup olan olmuş olması olmak ise her hem yani kadar sonra önce göre üzere diğer bazı tüm
bütün şey ne nasıl neden niçin kim hangi var yok değil ben sen o biz siz onlar bu şu bunu bunun buna
bunlar bunların şunu şunun onu onun ona onlar onların kendi kendisi aynı ayrıca sadece yalnızca bile
çünkü eğer iken ilk son yeni arasında tarafından karşı üzerinde içinde içinden yer alan eden etmek
olmak yapılan ettiği edilen edildi edilir edilmiş oldukça birlikte böyle şöyle öyle artık hep hiç
henüz zaten dolayı beri doğru tek bir iki ise idi imiş ise şimdi hâlâ hala gerek ayrıca nedeniyle
yaklaşık genellikle bazen dahil olarak bunlardan biri birçok pek kez defa veya yine ancak sıra
""".split())
_STOP_EN = frozenset("""
the a an and or of to in on for with as by at from is are was were be been being it its this that
these those which who whom what when where why how not no but if then than so such can could will
would should may might has have had do does did also into about over after before more most other
some any all each only there their they them he she his her we you your our i me my one two
""".split())
_ABBREV = frozenset(fold_word(w) for w in """
dr prof doç doc yrd av op uzm vb vs örn orn bkz bknz çev cev sf s no nr yy mö ms st mr mrs jr sr
inc ltd co corp etc vol fig ca approx kr km cm mm kg gr lt sn dk ör ayr şti sti hz
""".split())
_WEAK_START = ("daha sonra ", "bu ", "bunun ", "bunlar", "ancak ", "ayrica ", "fakat ", "ama ", "yine ",
               "boylece ", "bununla ", "sonra ", "onun ", "however ", "this ", "these ", "it ", "also ",
               "but ", "then ", "thus ", "they ")
_LEAD_BONUS = (0.6, 0.4, 0.3, 0.22, 0.16, 0.12, 0.08, 0.05)   # giriş cümleleri genelde en iyi özet
_SENT_END = re.compile(r"([.!?…]+)([\"'”’»)\]]*)(\s+)")
_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


def _split_sentences(text: str) -> List[str]:
    out: List[str] = []
    for line in (text or "").split("\n"):
        line = line.strip()
        if not line or line.startswith("## "):
            continue
        start = 0
        for m in _SENT_END.finditer(line):
            nxt = line[m.end():m.end() + 1]
            if not nxt or not (nxt.isupper() or nxt in "\"'“‘«(["):
                continue
            before = line[start:m.start(1)]
            pw_m = re.search(r"(\S+)$", before)
            pw = fold_word(pw_m.group(1)).strip("(\"'“‘") if pw_m else ""
            if m.group(1) == "." and (pw in _ABBREV or len(pw) == 1 or pw.isdigit()
                                      or re.fullmatch(r"(?:[a-z]\.)+[a-z]?", pw)):
                continue
            seg = line[start:m.end(2)].strip()
            if seg:
                out.append(seg)
            start = m.end()
        tail = line[start:].strip()
        if tail:
            out.append(tail)
    return out


def _content_stems(s: str, stop: frozenset) -> List[str]:
    out = []
    for w in _WORD_RE.findall(tr_lower(s)):
        f = fold_word(w)
        if len(f) < 3 or f in stop:
            continue
        out.append(f[:5])                        # kaba Türkçe kök: ilk 5 harf
    return out


def summarize(text: str, sentences: int = 5, lang: str = "tr") -> str:
    """Çıkarımsal özet: anahtar kelime sıklığı + konum ağırlığı; seçilen cümleler asıl sırasıyla.

    `lang` "en" ise İngilizce, aksi hâlde Türkçe + İngilizce durak kelimeleri kullanılır."""
    n = max(1, int(sentences or 5))
    sents = _split_sentences(text)
    if not sents:
        return ""
    stop = _STOP_EN if (lang or "").lower().startswith("en") else (_STOP_TR | _STOP_EN)

    def good(s: str, strict: bool) -> bool:
        words = s.split()
        if " | " in s or len(words) < (5 if strict else 3) or len(s) > 900:
            return False
        letters = sum(1 for c in s if c.isalpha())
        if letters < 0.55 * len(s.replace(" ", "")):
            return False
        if strict and not re.search(r"[.!?…][\"'”’»)\]]*$", s) and len(words) < 12:
            return False
        return True

    cand = [(i, s) for i, s in enumerate(sents) if good(s, True)]
    if not cand:
        cand = [(i, s) for i, s in enumerate(sents) if good(s, False)]
    if not cand:
        return ""
    stems = {i: _content_stems(s, stop) for i, s in cand}
    freq: Dict[str, int] = {}
    for st in stems.values():
        for w in set(st):
            freq[w] = freq.get(w, 0) + 1
    top = max(freq.values()) if freq else 1
    scored = []
    for rank, (i, s) in enumerate(cand):
        st = stems[i]
        base = sum(freq.get(w, 0) / top for w in set(st)) / max(8.0, float(len(st)))
        bonus = _LEAD_BONUS[rank] if rank < len(_LEAD_BONUS) else 0.0
        if len(s.split()) > 60:
            base *= 0.6
        score = base + bonus
        if fold(s[:24]).startswith(_WEAK_START):
            score *= 0.7                         # önceki cümleye gönderme yapan açılış
        scored.append((score, -rank, i, s, set(st)))
    scored.sort(reverse=True)
    chosen: List[Tuple[int, str]] = []
    chosen_sets: List[set] = []
    for _score, _r, i, s, st in scored:
        if len(chosen) >= n:
            break
        if any(st and (len(st & o) / float(len(st | o) or 1)) >= 0.7 for o in chosen_sets):
            continue
        chosen.append((i, s))
        chosen_sets.append(st)
    chosen.sort()
    return " ".join(s for _, s in chosen)


# ---------------------------------------------------------------- Vikipedi

def _wiki_lang(lang: str) -> str:
    lang = (lang or "tr").strip().lower()
    return lang if _LANG_RE.match(lang) else "tr"


def _wiki_title(title: str, lang: str) -> str:
    """Vikipedi başlığının ilk harfi büyüktür (Türkçe'de i -> İ, ı -> I): 'istanbul' -> 'İstanbul'."""
    t = _collapse(title or "")
    if not t:
        return t
    c = t[0]
    if lang in ("tr", "az"):
        first = {"i": "İ", "ı": "I"}.get(c, c.upper())
    else:
        first = c.upper()
    return (first if len(first) == 1 else c) + t[1:]


def _wiki_page_url(title: str, lang: str) -> str:
    return "https://%s.wikipedia.org/wiki/%s" % (lang, quote(title.strip().replace(" ", "_"), safe="/_,:'!-.~"))


def _json(resp: _Response) -> Any:
    try:
        return json.loads(_decode(resp.body, resp.charset or "utf-8", False))
    except ValueError:
        raise WebError("Sunucunun yanıtı okunamadı (geçersiz JSON).")


_TAG_RE = re.compile(r"<[^>]*>")


def _strip_tags(s: str) -> str:
    return _collapse(_html.unescape(_TAG_RE.sub("", s or "")))


def _wiki_rest_summary(title: str, lang: str, timeout: float) -> Tuple[Optional[SearchResult], str]:
    """REST özet uç noktası: (sonuç, tür) — tür: standard | disambiguation | missing | …"""
    url = "https://%s.wikipedia.org/api/rest_v1/page/summary/%s" % (
        lang, quote(_wiki_title(title, lang).replace(" ", "_"), safe=""))
    try:
        resp = _get(url, timeout=timeout, max_bytes=JSON_MAX_BYTES, accept="json")
    except WebError as e:
        if e.status == 404:
            return None, "missing"
        raise
    data = _json(resp)
    if not isinstance(data, dict):
        return None, "missing"
    kind = str(data.get("type") or "standard")
    extract = _collapse(str(data.get("extract") or ""))
    titles = data.get("titles") if isinstance(data.get("titles"), dict) else {}
    page_title = str(titles.get("normalized") or data.get("title") or title).replace("_", " ").strip()
    page_url = ""
    cu = data.get("content_urls")
    if isinstance(cu, dict) and isinstance(cu.get("desktop"), dict):
        page_url = str(cu["desktop"].get("page") or "")
    if not page_url.startswith("https://"):
        page_url = _wiki_page_url(page_title, lang)
    if not extract:
        return None, kind if kind != "standard" else "no-extract"
    return SearchResult(page_title, page_url, extract, "wikipedia"), kind


def _wiki_search(query: str, lang: str, limit: int, timeout: float) -> List[SearchResult]:
    q = (query or "").strip()
    if not q:
        return []
    lang = _wiki_lang(lang)
    limit = max(1, min(int(limit or 5), 20))
    params = urlencode([("action", "query"), ("list", "search"), ("format", "json"), ("srsearch", q),
                        ("srlimit", str(limit)), ("utf8", "1")], quote_via=quote)
    resp = _get("https://%s.wikipedia.org/w/api.php?%s" % (lang, params), timeout=timeout,
                max_bytes=JSON_MAX_BYTES, accept="json")
    data = _json(resp)
    items = data.get("query", {}).get("search", []) if isinstance(data, dict) else []
    out: List[SearchResult] = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        title = str(it.get("title") or "").strip()
        if not title:
            continue
        snippet = _strip_tags(str(it.get("snippet") or ""))
        if snippet and not snippet.endswith((".", "…")):
            snippet += " …"
        out.append(SearchResult(title, _wiki_page_url(title, lang), snippet, "wikipedia"))
        if len(out) >= limit:
            break
    return out


def wiki_search(query: str, lang: str = "tr", limit: int = 5) -> List[SearchResult]:
    """Vikipedi arama API'si. Ağ hatasında WebError."""
    return _wiki_search(query, lang, limit, DEFAULT_TIMEOUT)


def _same_word(a: str, b: str) -> bool:
    """Katlanmış iki kelime aynı kökten mi? (Türkçe ekler: dolanıklığı ~ dolanıklık)"""
    if a == b:
        return True
    if len(a) < 4 or len(b) < 4:
        return False
    return b.startswith(a[:max(4, len(a) - 3)]) or a.startswith(b[:max(4, len(b) - 3)])


def _content_words(s: str) -> List[str]:
    toks = fold(s).split()
    return [t for t in toks if t not in _STOP_TR and t not in _STOP_EN] or toks


def _split_paren(s: str) -> Tuple[str, str]:
    m = re.search(r"\(([^)]*)\)", s or "")
    return re.sub(r"\([^)]*\)", " ", s or ""), (m.group(1) if m else "")


def _title_matches(topic: str, title: str) -> bool:
    """Konunun ana kelimelerinin hepsi başlıkta (Türkçe ekler tolere edilerek) geçiyor mu?

    Parantezli niteleyici ("Python (programlama dili)") başlıkta parantez yoksa aranmaz;
    ikisinde de varsa o da eşleşmelidir ("Merkür (gezegen)" ≠ "Merkür (mitoloji)")."""
    tmain, tpar = _split_paren(topic)
    _imain, ipar = _split_paren(title)
    tt = _content_words(tmain)
    ti = fold(title).split()
    if not tt or not ti:
        return False
    if not all(any(_same_word(t, x) for x in ti) for t in tt):
        return False
    if tpar.strip() and ipar.strip():
        pi = fold(ipar).split()
        return all(any(_same_word(t, x) for x in pi) for t in _content_words(tpar))
    return True


def _any_match(query: str, title: str) -> bool:
    """Sorgunun en az bir anlamlı kelimesi başlıkta geçiyor mu?"""
    ti = fold(title).split()
    return any(any(_same_word(t, x) for x in ti) for t in _content_words(query))


def _clean_topic(topic: str) -> str:
    t = _collapse(topic or "").strip(" \"'“”‘’«».,;:!?")
    t = re.sub(r"['’][^\W\d_]{1,5}$", "", t)          # son ek: Atatürk'ü -> Atatürk
    return t.strip()


def _wiki_summary(topic: str, lang: str, timeout: float) -> Optional[SearchResult]:
    topic = _clean_topic(topic)
    if not topic:
        return None
    lang = _wiki_lang(lang)
    langs = [lang, "en"] if lang == "tr" else [lang]
    first_err: Optional[WebError] = None
    for lg in langs:
        try:
            res, kind = _wiki_rest_summary(topic, lg, timeout)
            if res is not None and kind == "standard":
                return res
            hits = _wiki_search(topic, lg, 5, timeout)   # 5: `_do_wiki` listesiyle aynı adres -> önbellekten
            for h in hits:
                if res is not None and fold(h.title) == fold(res.title):
                    continue                     # anlam ayrımı sayfasının kendisi
                if _title_matches(topic, h.title):
                    r2, k2 = _wiki_rest_summary(h.title, lg, timeout)
                    if r2 is not None and k2 == "standard":
                        return r2
                    break                        # tek deneme: istek sayısı sınırlı kalsın
        except WebError as e:
            if e.offline:
                raise
            first_err = first_err or e
    if first_err is not None:
        raise first_err
    return None


def wiki_summary(topic: str, lang: str = "tr") -> Optional[SearchResult]:
    """Vikipedi sayfa özeti (REST). Sayfa yoksa en iyi eşleşen arama sonucunun özeti;
    Türkçe'de yoksa İngilizce Vikipedi. Bulunamazsa None, ağ hatasında WebError."""
    return _wiki_summary(topic, lang, DEFAULT_TIMEOUT)


# ---------------------------------------------------------------- DuckDuckGo

def ddg_instant(query: str) -> Optional[SearchResult]:
    """DuckDuckGo Instant Answer API (özet/tanım/cevap varsa)."""
    q = (query or "").strip()
    if not q:
        return None
    params = urlencode([("q", q), ("format", "json"), ("no_html", "1"), ("skip_disambig", "1")],
                       quote_via=quote)
    resp = _get("https://api.duckduckgo.com/?" + params, timeout=DEFAULT_TIMEOUT,
                max_bytes=JSON_MAX_BYTES, accept="json")
    data = _json(resp)
    if not isinstance(data, dict):
        return None
    text = ""
    url = ""
    for tk, uk in (("AbstractText", "AbstractURL"), ("Answer", "AnswerURL"), ("Definition", "DefinitionURL")):
        val = data.get(tk)
        if isinstance(val, str) and val.strip():
            text = _strip_tags(val)
            url = str(data.get(uk) or data.get("AbstractURL") or "")
            break
    if not text:
        return None
    if not url.startswith(("http://", "https://")):
        url = "https://duckduckgo.com/?q=" + quote(q)
    title = _collapse(str(data.get("Heading") or "")) or q
    return SearchResult(title, url, text, "duckduckgo")


def _unwrap_ddg(href: str) -> str:
    """//duckduckgo.com/l/?uddg=<hedef> yönlendirmesini açar."""
    href = _html.unescape((href or "").strip())
    if href.startswith("//"):
        href = "https:" + href
    elif href.startswith("/"):
        href = urljoin("https://html.duckduckgo.com/", href)
    parts = urlsplit(href)
    host = (parts.hostname or "").lower()
    if host.endswith("duckduckgo.com") and parts.path.startswith("/l/"):
        target = parse_qs(parts.query).get("uddg", [""])[0]
        return target.strip()
    return href


class _DDGParser(HTMLParser):
    """html.duckduckgo.com sonuç sayfası: result__a (başlık+bağlantı), result__snippet (özet)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.results: List[Dict[str, Any]] = []
        self.cap: Optional[str] = None
        self.cap_tag = ""
        self.cap_depth = 0
        self.buf: List[str] = []
        self.ad_depth = 0

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        cls = a.get("class", "").split()
        if tag == "div":
            if self.ad_depth:
                self.ad_depth += 1
            elif "result--ad" in cls or "result--ad--small" in cls:
                self.ad_depth = 1
        if self.cap is not None:
            if tag == self.cap_tag:
                self.cap_depth += 1
            return
        if tag == "a" and "result__a" in cls:
            href = _unwrap_ddg(a.get("href", ""))
            is_ad = bool(self.ad_depth) or "y.js" in href or "ad_provider" in href or "ad_domain" in href
            self.results.append({"title": "", "url": href, "snippet": "", "ad": is_ad})
            self._start("title", tag)
        elif "result__snippet" in cls and self.results:
            self._start("snippet", tag)

    def _start(self, what: str, tag: str) -> None:
        self.cap, self.cap_tag, self.cap_depth, self.buf = what, tag, 1, []

    def handle_endtag(self, tag: str) -> None:
        if tag == "div" and self.ad_depth:
            self.ad_depth -= 1
        if self.cap is not None and tag == self.cap_tag:
            self.cap_depth -= 1
            if self.cap_depth <= 0:
                txt = _collapse("".join(self.buf))
                if self.results and not self.results[-1][self.cap]:
                    self.results[-1][self.cap] = txt
                self.cap = None

    def handle_data(self, data: str) -> None:
        if self.cap is not None:
            self.buf.append(data)


def _parse_ddg_html(page: str) -> List[SearchResult]:
    p = _DDGParser()
    try:
        p.feed(page)
        p.close()
    except Exception:
        pass
    out: List[SearchResult] = []
    seen = set()
    for r in p.results:
        url = r["url"]
        if r["ad"] or not url.lower().startswith(("http://", "https://")) or not r["title"]:
            continue
        if (urlsplit(url).hostname or "").lower().endswith("duckduckgo.com"):
            continue
        key = _url_key(url)
        if key in seen:
            continue
        seen.add(key)
        out.append(SearchResult(r["title"], url, r["snippet"], "duckduckgo"))
    return out


def _ddg_blocked(page: str) -> bool:
    low = page.lower()
    return "anomaly-modal" in low or "bots use duckduckgo" in low or "challenge-form" in low


def ddg_search(query: str, limit: int = 8) -> List[SearchResult]:
    """html.duckduckgo.com sonuçları (reklamlar atlanır, yönlendirmeler açılır)."""
    q = (query or "").strip()
    if not q:
        return []
    resp = _get("https://html.duckduckgo.com/html/?" + urlencode([("q", q)], quote_via=quote),
                timeout=DEFAULT_TIMEOUT, max_bytes=1500000, accept="html")
    page = _decode(resp.body, resp.charset, True)
    results = _parse_ddg_html(page)
    if not results and _ddg_blocked(page):
        raise WebError("DuckDuckGo şu an otomatik isteklere doğrulama soruyor; oradan sonuç alınamadı.")
    return results[:max(1, int(limit or 8))]


def _url_key(url: str) -> str:
    """Tekilleştirme anahtarı: şema, www., m., sondaki / ve #parça yok sayılır."""
    parts = urlsplit((url or "").strip())
    host = (parts.hostname or "").lower()
    for pre in ("www.",):
        if host.startswith(pre):
            host = host[len(pre):]
    if host.endswith(".m.wikipedia.org"):
        host = host.replace(".m.wikipedia.org", ".wikipedia.org")
    path = unquote(parts.path).rstrip("/")
    return host + path + ("?" + unquote(parts.query) if parts.query else "")


def search(query: str, limit: int = 6, lang: str = "tr") -> List[SearchResult]:
    """DuckDuckGo + Vikipedi sonuçlarını sırayla harmanlar, aynı adresleri teke indirir."""
    q = (query or "").strip()
    if not q:
        return []
    limit = max(1, min(int(limit or 6), 20))
    lang = _wiki_lang(lang)
    (wiki, werr), (ddg, derr) = _parallel([
        lambda: _wiki_search(q, lang, min(limit, 4), DEFAULT_TIMEOUT),
        lambda: ddg_search(q, limit + 2),
    ])
    if werr is not None and derr is not None:
        errs = [e for e in (werr, derr) if isinstance(e, WebError)]
        offline = [e for e in errs if e.offline]
        if offline:
            raise offline[0]
        raise errs[0] if errs else WebError("Arama yapılamadı.")
    wiki, ddg = list(wiki or []), list(ddg or [])
    # başlığı sorguyla ilgisiz Vikipedi sonuçları (ör. tam metin eşleşmesi) sona kalır
    wiki_rel = [r for r in wiki if _any_match(q, r.title)]
    wiki_rest = [r for r in wiki if not _any_match(q, r.title)]
    merged: List[SearchResult] = []
    seen = set()

    def add(r: SearchResult) -> None:
        k = _url_key(r.url)
        if k not in seen:
            seen.add(k)
            merged.append(r)

    for i in range(max(len(wiki_rel), len(ddg))):
        for lst in (ddg, wiki_rel):
            if i < len(lst):
                add(lst[i])
    for r in wiki_rest:
        add(r)
    return merged[:limit]


# ---------------------------------------------------------------- niyet tespiti

_FK_TABLE = str.maketrans("çğıöşüâîû“”«»", "cgiosuaiu\"\"\"\"")
_APOS = "'’‘`´ʼ"


def _fk(text: str) -> str:
    """Uzunluğu koruyan katlama: küçük harf (Türkçe), ASCII'ye indirgeme, kesme işaretleri -> '."""
    out = []
    for ch in text or "":
        if ch in _APOS:
            out.append("'")
        elif ch in ("I", "İ"):
            out.append("i")
        else:
            lc = ch.lower()
            out.append(lc if len(lc) == 1 else ch)
    return "".join(out).translate(_FK_TABLE)


_LOC = (r"(?:internet'?(?:te|ten|de|den)|net'?(?:te|ten)|web'?(?:de|te|den|ten)|cevrim\s?ici|online"
        r"|google'?(?:da|dan)|duckduckgo'?(?:da|dan)|ddg'?(?:de|den))")
_VERB = r"(?:ara(?:t(?:ir)?)?|arar|arastir(?:ir)?|sorgula(?:r)?|tara(?:r)?)"
_VERB_S = r"(?:ara(?:t(?:ir)?)?|arar|arastir(?:ir)?|sorgula(?:r)?|tara(?:r)?|bul(?:ur)?|getir(?:ir)?)"
_POLITE = r"(?:\s+(?:misin|musun|misiniz|musunuz|lutfen|bakalim|hemen|benim\s+icin|bana))*"
_END = r"[\s.!?]*$"
_LEAD = r"^\s*(?:lutfen\s+|hey\s+|nexus\s*,?\s+)?(?:bana\s+)?"

_SEARCH_ASK = re.compile(_LEAD + _LOC + r"\s+" + _VERB + _POLITE + _END)
_SEARCH_PATTERNS = [
    re.compile(_LEAD + _LOC + r"\s+" + _VERB + _POLITE + r"(?:\s*[:\-]\s*|\s+)(?P<q>.+?)" + _END),
    re.compile(_LEAD + r"(?:web|internet)\s+aramasi(?:\s+yap)?\s*[:\-]\s*(?P<q>.+?)" + _END),
    re.compile(r"^\s*(?P<q>.+?)\s+(?:hakkinda|ile\s+ilgili|konusunda|uzerine)\s+(?:" + _LOC + r"|internet|web)"
               r"\s+(?:(?:bilgi|bilgiler|haber|haberler|kaynak|arama)\s+)?(?:" + _VERB_S + r"|topla|ver|yap)"
               + _POLITE + _END),
    re.compile(_LEAD + _LOC + r"\s+(?P<q>.+?)\s+(?:hakkinda|ile\s+ilgili|konusunda)\s+(?:(?:bilgi|bilgiler"
               r"|haber|haberler)\s+)?(?:" + _VERB_S + r"|topla|ver)" + _POLITE + _END),
    re.compile(_LEAD + _LOC + r"\s+(?P<q>.+?)\s+" + _VERB + _POLITE + _END),
    re.compile(r"^\s*(?P<q>.+?)\s+" + _LOC + r"\s+" + _VERB_S + _POLITE + _END),
    re.compile(r"^\s*googlela(?:r\s+misin)?\s*[:\-]?\s+(?P<q>.+?)" + _END),
    re.compile(r"^\s*(?P<q>.+?)\s+googlela(?:r)?" + _POLITE + _END),
    re.compile(r"^\s*(?:please\s+)?(?:search|look\s+up|lookup)\s+(?:the\s+)?(?:web|internet|online|net)"
               r"\s*(?:for\s+|:\s*)(?P<q>.+?)[\s.!?]*$"),
    re.compile(r"^\s*(?:please\s+)?web\s*search\s*[:\-]?\s*(?P<q>.+?)[\s.!?]*$"),
    re.compile(r"^\s*(?:please\s+)?(?:search|look\s+up)\s+(?:for\s+)?(?P<q>.+?)\s+(?:online|on\s+the\s+"
               r"(?:web|internet))[\s.!?]*$"),
]

_WIKI = r"(?:vikipedi|wikipedia|vikipedia|wiki\s?pedi)"
_WCASE = r"(?:'?(?:de|den|ye|ya|da|dan|nin|in))?"
_WACT = (r"(?:sayfasi|sayfasini|maddesi|maddesini|ozeti|ozetini|ne\s+diyor|neler\s+diyor|ne\s+yaziyor"
         r"|ara|arat|bak|bul|getir|oku|ac|goster|ozetle)")
_WIKI_PATTERNS = [
    re.compile(r"^\s*(?:lutfen\s+)?(?P<lang>(?:ingilizce|english|en|turkce|tr)\s+)?" + _WIKI + _WCASE
               + r"(?:\s+(?:ara|arat|bak|bul|getir))?\s*(?:[:\-]\s*|\s+)(?P<q>.+?)(?:\s+" + _WACT
               + r")?" + _POLITE + _END),
    re.compile(r"^\s*(?P<q>.+?)\s+(?P<lang>(?:ingilizce|english|turkce)\s+)?" + _WIKI + _WCASE
               + r"(?P<act>\s+" + _WACT + r"(?:\s+(?:ara|bak|getir|oku|ac|goster|ozetle))?)?" + _POLITE + _END),
    re.compile(r"^\s*(?P<q>.+?)\s+on\s+wikipedia[\s.!?]*$"),
]
_WIKI_REJECT = frozenset("""
nedir nasil neden niye nicin kim kimdir kimin ne mi mu misin musun guvenilir guvenli kullanilir
kullanilmaz calisir kaynak bagis kurucusu kurdu sahibi ucretsiz yasak yasakli acildi kapandi kapali
acik yap olustur hazirla yaz kodla tasarla gibi site sitesi sayfa sitesini how what why is
""".split())

_TOGGLE_SUBJ = (r"(?:web|internet|ag|cevrim\s?ici\s+erisim)(?:\s+erisim(?:i|ini|in)?|\s+baglanti(?:si|sini|n)?"
                r"|\s+aramasi(?:ni)?|'?(?:i|e|ye|in))?")
_STATUS_PATTERNS = [
    re.compile(r"^\s*(?:/web\s+)?(?:web|internet|ag)(?:\s+erisim(?:i|inin)?)?\s+durum(?:u|unu)?(?:\s+ne)?"
               r"(?:\s+goster)?" + _END),
    re.compile(r"^\s*" + _TOGGLE_SUBJ + r"\s+(?:acik|kapali|aktif|etkin)\s+mi(?:\s?dir)?" + _END),
    re.compile(r"^\s*(?:senin\s+)?(?:web|internet)\s+erisim(?:in|iniz)\s+(?:var|acik)\s+mi" + _END),
    re.compile(r"^\s*internete?\s+(?:bagli|erisimin\s+var|erisebiliyor|baglanabiliyor|cikabiliyor|"
               r"girebiliyor)\s*(?:mi(?:sin)?|mu(?:sun)?)?" + _END),
    re.compile(r"^\s*(?:cevrim\s?ici|online|cevrim\s?disi|offline)\s+mi(?:sin)?" + _END),
    re.compile(r"^\s*web\s+(?:access\s+)?status" + _END),
]
_ON_PATTERNS = [
    re.compile(_LEAD + _TOGGLE_SUBJ + r"\s+(?:ac|acik|acilsin|aktif\s+et|aktiflestir|etkinlestir|"
               r"etkin(?:\s+hale\s+getir)?|serbest\s+birak|izin\s+ver)(?:\s+(?:olsun|lutfen|artik|tekrar|"
               r"yeniden))*" + _END),
    re.compile(_LEAD + r"internete\s+(?:baglan|cik)(?:abilirsin)?" + _END),
    re.compile(_LEAD + r"(?:cevrim\s?ici|online)\s+(?:ol|mod(?:a\s+gec)?|calis)" + _END),
    re.compile(r"^\s*(?:enable|turn\s+on)\s+(?:the\s+)?(?:web|internet)(?:\s+access)?" + _END),
    re.compile(r"^\s*(?:go\s+online|web\s+(?:access\s+)?on)" + _END),
]
_OFF_PATTERNS = [
    re.compile(_LEAD + _TOGGLE_SUBJ + r"\s+(?:kapat|kapali|kapansin|devre\s+disi(?:\s+birak)?|engelle|kes|"
               r"yasakla)(?:\s+(?:olsun|lutfen|artik|tekrar|kalsin))*" + _END),
    re.compile(_LEAD + r"(?:cevrim\s?disi|offline)\s*(?:mod(?:a\s+gec|u\s+ac)?|ol|calis|kal)?" + _END),
    re.compile(_LEAD + r"internet(?:siz)?\s+(?:kapali|calis|kullanma)" + _END),
    re.compile(_LEAD + r"internete\s+(?:baglanma|cikma|girme)" + _END),
    re.compile(r"^\s*(?:disable|turn\s+off)\s+(?:the\s+)?(?:web|internet)(?:\s+access)?" + _END),
    re.compile(r"^\s*(?:go\s+offline|web\s+(?:access\s+)?off)" + _END),
]

_ORDINALS = {"ilk": 1, "birinci": 1, "ikinci": 2, "ucuncu": 3, "dorduncu": 4, "besinci": 5,
             "altinci": 6, "yedinci": 7, "sekizinci": 8, "dokuzuncu": 9, "onuncu": 10, "son": -1}
_RESULT_N = re.compile(r"^\s*(?:(?P<n>\d{1,2})\s*\.?|(?P<w>" + "|".join(_ORDINALS) + r"))\s*"
                       r"(?:sonucu|sonuctaki\s+sayfayi|linki|baglantiyi|siteyi|sayfayi|adresi)\s+"
                       r"(?P<v>oku|ac|ozetle|getir|anlat|incele|goster)" + _POLITE + _END)

_TLDS = ("com|net|org|edu|gov|mil|int|info|biz|io|co|tr|dev|app|ai|me|tv|uk|de|fr|eu|us|ru|nl|it|es|jp|"
         "cn|kr|br|ca|au|ch|se|no|fi|dk|be|at|gr|az|xyz|online|site|blog|news|wiki|tech|store|shop|ly|gl|"
         "gg|fm|cc|ws|la|ac|ar|mx|cz|hu|ro|pt|ie|il|nz|za|sg|hk|tw|vn|ua|kz|bg|hr|si|sk|lt|lv|ee|is|lu|ir|pk|in")
_URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"'`]+")
_BARE_URL_RE = re.compile(r"(?<![\w@/.\-])(?:[a-z0-9](?:[a-z0-9\-]{0,61}[a-z0-9])?\.)+(?:" + _TLDS
                          + r")/[^\s<>\"'`]*")
_READ_PREFIX = ("oku", "ozetle", "ozetler", "ozetin", "ozeti", "getir", "icerig", "anlat", "incele",
                "summar", "read", "tldr", "goster", "acikla", "analiz")
_READ_EXACT = frozenset({"ac", "acar", "acip", "acin", "acsana", "bak", "bakar", "bakip", "bakin",
                         "baksana", "ozet", "icerik", "open"})
_READ_PHRASES = ("ne diyor", "ne yaziyor", "ne anlatiyor", "neler var", "ne var", "goz at", "neler diyor",
                 "neler yaziyor", "tl dr", "tl;dr", "what does it say")
_FILLER = frozenset({"bu", "su", "o", "link", "linki", "linke", "linkteki", "baglanti", "baglantiyi",
                     "baglantidaki", "sayfa", "sayfayi", "sayfadaki", "site", "siteyi", "sitedeki", "adres",
                     "adresi", "adresteki", "url", "lutfen", "bunu", "sunu", "sunun", "bunun", "web",
                     "please", "this", "the", "page", "link", "su", "icin"})
_NO_CONTENT = frozenset({"bunu", "sunu", "onu", "bu", "su", "o", "beni", "seni", "bizi", "sizi", "bir",
                         "sey", "bisey", "birsey", "bunlari", "sunlari", "onlari", "it", "this", "that",
                         "me", "something", "bi", "birseyler", "bir", "seyler"})


def _clean_query(q: str) -> str:
    q = _collapse(q).strip(" \"'“”‘’«»:;,-")
    q = re.sub(r"^(?:bana|benim\s+için|şunu|sunu|şu|su)\s*[:\-]?\s+", "", q, flags=re.I)
    q = re.sub(r"\s+(?:hakkında|hakkinda|ile ilgili|konusunda|üzerine|uzerine)$", "", q, flags=re.I)
    q = re.sub(r"\s+(?:bilgi|bilgiler|bilgileri|haberleri)$", "", q, flags=re.I)
    q = re.sub(r"['’][^\W\d_]{1,5}$", "", q)
    return q.strip(" \"'“”‘’«»:;,-")[:300]


def _has_content(q: str) -> bool:
    toks = fold(q).split()
    return any(t not in _NO_CONTENT for t in toks)


def _strip_url_punct(u: str) -> str:
    while u and u[-1] in ".,;:!?…":
        u = u[:-1]
    for o, c in (("(", ")"), ("[", "]")):
        while u.endswith(c) and u.count(c) > u.count(o):
            u = u[:-1]
    return u


def _find_url(text: str, fk: str) -> Optional[Tuple[str, int, int]]:
    m = _URL_RE.search(fk) or _BARE_URL_RE.search(fk)
    if not m:
        return None
    raw = _strip_url_punct(text[m.start():m.end()])
    if len(raw) < 4:
        return None
    return raw, m.start(), m.start() + len(raw)


def _has_read_verb(rest_fk: str) -> bool:
    toks = re.findall(r"[a-z;]+", rest_fk)
    for t in toks:
        if t in _READ_EXACT:
            return True
        if any(t.startswith(p) for p in _READ_PREFIX) and not t.startswith("okul"):
            return True
    flat = " ".join(toks)
    return any(p in flat for p in _READ_PHRASES)


def _only_filler(rest_fk: str) -> bool:
    toks = re.findall(r"[a-z]+", rest_fk)
    return all(t in _FILLER for t in toks)


def intent(text: str, state: Optional[dict] = None) -> Optional[Tuple[str, Any]]:
    """Mesajın web niyeti (ağa çıkmadan): ("on"|"off"|"status"|"search"|"search_ask"|"wiki"|"url"|
    "result", değer) ya da None."""
    if not isinstance(text, str):
        return None
    raw = text.strip()
    if not raw or len(raw) > 2000:
        return None
    fk = _fk(raw)
    # /web ve /vikipedi komutları (CLI/web arayüzü de buraya yönlendirebilir)
    m = re.match(r"^/(web|vikipedi|wiki|wikipedia)(?:\s+(.*))?$", fk, re.S)
    if m:
        arg = raw[m.start(2):].strip() if m.group(2) else ""
        if m.group(1) != "web":
            q = _clean_query(arg)
            return ("wiki", (q, "tr")) if q else ("status", None)
        return _web_command_intent(arg)
    for p in _STATUS_PATTERNS:
        if p.match(fk):
            return ("status", None)
    for p in _ON_PATTERNS:
        if p.match(fk):
            return ("on", None)
    for p in _OFF_PATTERNS:
        if p.match(fk):
            return ("off", None)
    if isinstance(state, dict) and state.get("web.last_results"):
        m = _RESULT_N.match(fk)
        if m:
            n = int(m.group("n")) if m.group("n") else _ORDINALS.get(m.group("w") or "", 1)
            return ("result", n)
    found = _find_url(raw, fk)
    if found:
        url, s, e = found
        rest = fk[:s] + " " + fk[e:]
        if _has_read_verb(rest) or _only_filler(rest):
            return ("url", url)
        return None
    for i, p in enumerate(_WIKI_PATTERNS):
        m = p.match(fk)
        if not m:
            continue
        q_raw = raw[m.start("q"):m.end("q")]
        q = _clean_query(q_raw)
        qf = fold(q).split()
        if not q or not qf or any(t in _WIKI_REJECT for t in qf) or not _has_content(q):
            return None
        if i == 1 and not m.group("act") and (len(qf) > 4 or qf[0] in _STOP_TR):
            return None                          # "X vikipedi" yalnızca kısa konu adlarında
        lang_word = (m.groupdict().get("lang") or "").strip()
        lang = "en" if lang_word in ("ingilizce", "english", "en") else "tr"
        return ("wiki", (q, lang))
    google = "google" in fk
    if _SEARCH_ASK.match(fk):
        return ("search_ask", google)
    for p in _SEARCH_PATTERNS:
        m = p.match(fk)
        if not m:
            continue
        q = _clean_query(raw[m.start("q"):m.end("q")])
        if not q or not _has_content(q):
            return ("search_ask", google)
        return ("search", (q, google))
    return None


def _web_command_intent(arg: str) -> Tuple[str, Any]:
    a = fold(arg)
    if a in ("", "durum", "durumu", "status"):
        return ("status", None)
    if a in ("ac", "acik", "on", "etkin", "aktif", "enable"):
        return ("on", None)
    if a in ("kapat", "kapali", "off", "devre disi", "disable", "cevrimdisi", "offline"):
        return ("off", None)
    if a in ("ara", "search", "arama"):
        return ("search_ask", False)
    if not arg.lstrip().startswith("/"):
        sub = intent(arg)                        # "/web google'da kedi ara" -> "kedi"
        if sub is not None and sub[0] in ("search", "wiki", "url"):
            return sub
    m = re.match(r"^(?:ara|search)(?:\s*[:\-]\s*|\s+)(.+)$", arg.strip(), re.I | re.S)
    if m:
        arg = m.group(1)
    fk = _fk(arg)
    found = _find_url(arg, fk)
    if found:
        return ("url", found[0])                 # /web <adres>: fiil gerekmez
    q = _clean_query(arg)
    if not q or not _has_content(q):
        return ("search_ask", "google" in fk)
    return ("search", (q, "google" in fk))


# ---------------------------------------------------------------- yanıt biçimleri

def _md(s: str) -> str:
    """Web'den gelen metni Markdown'u bozmayacak hâle getirir."""
    s = _collapse(s or "")
    return s.replace("`", "'").replace("[", "(").replace("]", ")").replace("*", "∗")


def _md_url(u: str) -> str:
    return (u or "").replace(" ", "%20").replace("(", "%28").replace(")", "%29").replace("<", "%3C").replace(">", "%3E")


def _short(s: str, n: int) -> str:
    s = _collapse(s or "")
    if len(s) <= n:
        return s
    cut = s[:n]
    sp = cut.rfind(" ")
    if sp > n * 0.6:
        cut = cut[:sp]
    return cut.rstrip(" ,;:-") + " …"


def _short_sentences(s: str, n: int) -> str:
    """Metni cümle sınırında yaklaşık `n` karaktere kısaltır."""
    s = _collapse(s or "")
    if len(s) <= n:
        return s
    out = ""
    for sent in _split_sentences(s):
        if out and len(out) + len(sent) + 1 > n:
            break
        out = (out + " " + sent).strip()
    return out if out and len(out) <= n * 1.3 else _short(s, n)


def _tr_int(n: int) -> str:
    return "{:,}".format(int(n)).replace(",", ".")


_DISABLED_HOW = "Açmak için `web erişimini aç` yaz (ya da `/web aç`)."


def _disabled_reply() -> Reply:
    if _env_offline():
        txt = ("**Web erişimi kapalı.** `NEXUS_OFFLINE` ortam değişkeni ayarlı olduğu için internete hiç "
               "çıkmıyorum; tamamen yerel çalışıyorum.\n\nWeb erişimi istersen bu değişkeni kaldırıp "
               "nexus'u yeniden başlat.")
    else:
        txt = ("**Web erişimi kapalı.** Bu sohbette internete bakmıyorum; tamamen yerel çalışıyorum.\n\n"
               + _DISABLED_HOW)
    return Reply(txt, source="web")


def _error_reply(e: BaseException, what: str) -> Reply:
    if isinstance(e, WebError) and e.offline:
        txt = ("**İnternete ulaşamadım.** %s\n\nBağlantını kontrol edip tekrar dene. İstersen "
               "`web erişimini kapat` yazarak tamamen çevrimdışı çalışabilirim." % e)
    elif isinstance(e, WebError):
        txt = "**%s yapılamadı.** %s" % (what, e)
    else:
        txt = "**%s yapılamadı.** Beklenmeyen bir hata oldu (%s)." % (what, e.__class__.__name__)
    return Reply(txt, source="web")


def _status_reply(state: Optional[dict]) -> Reply:
    lines = ["**Web erişimi durumu**", "", status(state), "",
             "- Açıkça istediğinde internette ararım: `internette ara: Ankara'nın nüfusu`",
             "- Vikipedi'ye bakarım: `vikipedi Mustafa Kemal Atatürk`",
             "- Bağlantı okur, özetlerim: `https://ornek.com/yazi özetle`",
             "- Yerel motorum bir \"… nedir / kimdir\" sorusunu cevaplayamazsa Vikipedi özetine bakarım.",
             "- İnternete yalnızca aradığın sorgu ya da verdiğin adres gider; çerez, hesap veya kişisel "
             "bilgi gönderilmez. Arama için DuckDuckGo ve Vikipedi kullanılır.",
             "",
             "Kapatmak için: `web erişimini kapat` · Açmak için: `web erişimini aç`"]
    return Reply("\n".join(lines), source="web")


def _toggle_reply(state: Optional[dict], on: bool) -> Reply:
    if isinstance(state, dict):
        set_enabled(state, on)
    if on:
        if _env_offline():
            txt = ("**Web erişimini bu sohbette açtım**, ama `NEXUS_OFFLINE` ortam değişkeni ayarlı olduğu "
                   "için hâlâ çevrimdışıyım. İnternet için bu değişkeni kaldırıp nexus'u yeniden başlat.")
        else:
            with _LOCK:
                _NET["offline_until"] = 0.0
            txt = ("**Web erişimi açık.** Açıkça istediğinde internette ararım (`internette ara: …`), "
                   "Vikipedi'ye bakarım (`vikipedi …`) ve bağlantı okurum (adres + `özetle`). Yerel "
                   "motorum bir \"… nedir / kimdir\" sorusunu cevaplayamazsa Vikipedi özetine bakabilirim.\n\n"
                   "Kapatmak için: `web erişimini kapat`")
    else:
        txt = ("**Web erişimi kapalı.** Artık tamamen çevrimdışı çalışıyorum; internete hiçbir istek "
               "gönderilmez.\n\n" + _DISABLED_HOW)
    return Reply(txt, source="web")


_GENERIC_HEADINGS = frozenset(fold(h) for h in (
    "İçindekiler", "Kaynakça", "Kaynaklar", "Dış bağlantılar", "Ayrıca bakınız", "Notlar", "Dipnotlar",
    "Contents", "References", "External links", "See also", "Notes", "Navigation menu", "Gezinti menüsü",
    "Further reading", "Sources", "Bibliography"))


def _page_reply(page: PageText, state: Optional[dict]) -> Reply:
    title = page.title or _url_label(page.final_url)
    lines = ["**%s**" % _md(title), ""]
    if page.text.lstrip().startswith(("{", "[")) and not page.headings and "\n" in page.text:
        lines += ["Bu adres JSON verisi döndürüyor; ilk kısmı:", "", "```json",
                  page.text[:1200].rstrip(), "```", ""]
    else:
        summ = summarize(page.text, 5)
        if summ:
            lines += [_md(summ), ""]
        else:
            lines += ["Bu sayfadan okunabilir metin çıkaramadım (içerik JavaScript ile yükleniyor olabilir).", ""]
    tf = fold(re.split(r"\s+[-|–—:·]\s+", title, maxsplit=1)[0])   # "Türkiye - Vikipedi" -> "turkiye"
    heads = []
    for h in page.headings:
        fh = fold(h)
        same_as_title = fh == tf or (len(fh) >= 4 and tf.startswith(fh))
        if fh and fh not in _GENERIC_HEADINGS and not same_as_title and h not in heads:
            heads.append(h)
        if len(heads) >= 8:
            break
    if heads:
        lines.append("**Bölümler:** " + " · ".join(_md(h) for h in heads))
    size = "%s kelime" % _tr_int(page.word_count)
    if page.truncated:
        size += " (sayfa uzun; yalnızca ilk kısmı okundu)"
    lines.append("**Uzunluk:** " + size)
    lines.append("Kaynak: " + _md_url(page.final_url))
    if isinstance(state, dict):
        state["web.last_page"] = {"url": page.final_url, "title": title}
    return Reply("\n".join(lines), source="web")


def _summary_block(r: SearchResult, limit: int = 700) -> List[str]:
    label = "Vikipedi" if r.source == "wikipedia" else "DuckDuckGo"
    return ["**%s** (%s): %s [kaynak](%s)" % (_md(r.title), label, _md(_short_sentences(r.snippet, limit)),
                                              _md_url(r.url)), ""]


def _search_reply(q: str, google: bool, summary: Optional[SearchResult], results: List[SearchResult],
                  state: Optional[dict]) -> Reply:
    lines = ["**Web araması:** %s" % _md(q), ""]
    if google:
        lines += ["Not: Google kullanmıyorum; arama gizlilik dostu DuckDuckGo ve Vikipedi üzerinden yapılır.", ""]
    if summary is not None:
        lines += _summary_block(summary)
    for i, r in enumerate(results, 1):
        item = "%d. **[%s](%s)**" % (i, _md(r.title), _md_url(r.url))
        if r.snippet:
            item += " — " + _md(_short(r.snippet, 220))
        lines.append(item)
    if not results and summary is None:
        lines.append("Sonuç bulunamadı. Farklı kelimelerle dene ya da `vikipedi %s` yaz." % _md(q))
    srcs = []
    if any(r.source == "duckduckgo" for r in results) or (summary is not None and summary.source == "duckduckgo"):
        srcs.append("DuckDuckGo")
    if any(r.source == "wikipedia" for r in results) or (summary is not None and summary.source == "wikipedia"):
        srcs.append("Vikipedi")
    lines.append("")
    lines.append("Kaynak: " + (" / ".join(srcs) if srcs else "DuckDuckGo / Vikipedi"))
    if results:
        lines.append("Bir sonucu okumak için: `1. sonucu oku`")
    if isinstance(state, dict):
        state["web.last_query"] = q
        state["web.last_results"] = [(r.title, r.url) for r in results]
    return Reply("\n".join(lines), source="web")


def _search_summary(q: str) -> Optional[SearchResult]:
    """Arama yanıtının üstündeki özet: Vikipedi'de birebir sayfa, yoksa DuckDuckGo anlık cevap."""
    try:
        res, kind = _wiki_rest_summary(_clean_topic(q), "tr", DEFAULT_TIMEOUT)
        if res is not None and kind == "standard" and _title_matches(q, res.title):
            return res
    except WebError as e:
        if e.offline:
            raise
    try:
        return ddg_instant(q)
    except WebError as e:
        if e.offline:
            raise
        return None


def _do_search(q: str, google: bool, state: Optional[dict]) -> Reply:
    (summary, serr), (results, rerr) = _parallel([lambda: _search_summary(q), lambda: search(q, 6, "tr")])
    if rerr is not None and summary is None:
        return _error_reply(rerr, "Arama")
    results = list(results or [])
    if summary is not None:
        key = _url_key(summary.url)
        results = [r for r in results if _url_key(r.url) != key]
    return _search_reply(q, google, summary, results, state)


def _do_wiki(q: str, lang: str, state: Optional[dict]) -> Reply:
    try:
        res = wiki_summary(q, lang)
    except WebError as e:
        return _error_reply(e, "Vikipedi araması")
    if res is not None:
        lines = ["**%s** — Vikipedi" % _md(res.title), "", _md(_short_sentences(res.snippet, 1500)), "",
                 "Kaynak: " + _md_url(res.url)]
        if isinstance(state, dict):
            state["web.last_page"] = {"url": res.url, "title": res.title}
            state["web.last_results"] = [(res.title, res.url)]
        return Reply("\n".join(lines), source="web")
    try:
        hits = wiki_search(q, lang, 5)
    except WebError as e:
        return _error_reply(e, "Vikipedi araması")
    if not hits:
        return Reply("Vikipedi'de **%s** için bir sayfa bulamadım. Daha genel bir ad dene ya da "
                     "`internette ara: %s` yaz." % (_md(q), _md(q)), source="web")
    lines = ["Vikipedi'de **%s** adında bir sayfa yok; en yakın sonuçlar:" % _md(q), ""]
    for i, h in enumerate(hits, 1):
        item = "%d. **[%s](%s)**" % (i, _md(h.title), _md_url(h.url))
        if h.snippet:
            item += " — " + _md(_short(h.snippet, 200))
        lines.append(item)
    lines += ["", "Kaynak: Vikipedi", "Bir sonucu okumak için: `1. sonucu oku`"]
    if isinstance(state, dict):
        state["web.last_query"] = q
        state["web.last_results"] = [(h.title, h.url) for h in hits]
    return Reply("\n".join(lines), source="web")


def _do_url(url: str, state: Optional[dict]) -> Reply:
    try:
        page = fetch_text(url)
    except WebError as e:
        return _error_reply(e, "Sayfa okuma")
    return _page_reply(page, state)


def _do_result(n: int, state: Optional[dict]) -> Reply:
    items = list((state or {}).get("web.last_results") or [])
    if n == -1:
        n = len(items)
    if not 1 <= n <= len(items):
        return Reply("Son aramada %d sonuç vardı; 1 ile %d arasında bir numara söyle." % (len(items), len(items)),
                     source="web")
    try:
        _title, url = items[n - 1]
    except (TypeError, ValueError):
        return Reply("Son arama sonuçlarını bulamadım; aramayı yeniden yapar mısın?", source="web")
    return _do_url(str(url), state)


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Açık web isteklerini karşılar; başka her şeye None döner. Asla hata fırlatmaz."""
    try:
        it = intent(text, state)
    except Exception:
        return None
    if it is None:
        return None
    kind, val = it
    try:
        if kind == "status":
            return _status_reply(state)
        if kind == "on":
            return _toggle_reply(state, True)
        if kind == "off":
            return _toggle_reply(state, False)
        if not enabled(state):
            return _disabled_reply()
        if kind == "search_ask":
            note = " (Google yerine DuckDuckGo ve Vikipedi kullanırım.)" if val else ""
            return Reply("Neyi arayayım? Örnek: `internette ara: Ankara'nın nüfusu`" + note, source="web")
        if kind == "search":
            return _do_search(val[0], bool(val[1]), state)
        if kind == "wiki":
            return _do_wiki(val[0], val[1], state)
        if kind == "url":
            return _do_url(val, state)
        if kind == "result":
            return _do_result(int(val), state)
    except Exception as e:                       # güvenlik ağı: motor asla çökmesin
        return _error_reply(e, "Web isteği")
    return None


def web_command(arg: str, state: Optional[dict] = None) -> Reply:
    """CLI/web arayüzündeki `/web <arg>` komutu: boş/durum, aç, kapat, adres ya da arama sorgusu."""
    r = handle("/web " + (arg or "").strip(), state)
    return r if r is not None else _status_reply(state)


# ---------------------------------------------------------------- son çare (fallback)

_TOPIC_PATTERNS = [
    (re.compile(r"^\s*(?P<t>.+?)\s+(?:nedir|nelerdir|ne\s+demek(?:tir)?|ne\s+anlama\s+gelir|kimdir|kim|kimdi|"
                r"kimlerdir|neresidir|nerededir)(?:\s+acaba)?\s*[?.!]*\s*$"), "tr"),
    (re.compile(r"^\s*(?P<t>.+?)\s+(?:hakkinda|ile\s+ilgili|konusunda)\s+(?:bilgi|bilgiler)(?:\s+(?:ver|verir"
                r"\s+misin|verebilir\s+misin|verir\s+misiniz|almak\s+istiyorum|istiyorum|lutfen|ister\s+misin))*"
                r"\s*[?.!]*\s*$"), "tr"),
    (re.compile(r"^\s*(?P<t>.+?)\s+(?:hakkinda|ile\s+ilgili)\s+(?:ne\s+biliyorsun|neler\s+biliyorsun|bir\s+seyler"
                r"\s+anlat|biraz\s+bilgi\s+ver|bilgin\s+var\s+mi)\s*[?.!]*\s*$"), "tr"),
    (re.compile(r"^\s*(?:who|what)\s+(?:is|was|are|were)\s+(?:an?\s+|the\s+)?(?P<t>.+?)\s*[?.!]*\s*$"), "en"),
    (re.compile(r"^\s*what'?s\s+(?:an?\s+|the\s+)?(?P<t>.+?)\s*[?.!]*\s*$"), "en"),
    (re.compile(r"^\s*tell\s+me\s+about\s+(?:an?\s+|the\s+)?(?P<t>.+?)\s*[?.!]*\s*$"), "en"),
]
_TOPIC_REJECT = frozenset("""
ne nasil neden niye nicin kac hangi mi mu misin musun ben sen biz siz benim senin bizim sizin adin
adim bu su o bunun sunun onun bugun yarin dun simdi saat hava havalar sana bana burasi orasi nerede
your you my me i it this that today time weather
""".split())


def _topic_and_lang(question: str) -> Optional[Tuple[str, str]]:
    if not isinstance(question, str):
        return None
    raw = question.strip()
    if not raw or len(raw) > 200 or "\n" in raw:
        return None
    fk = _fk(raw)
    for pat, lang in _TOPIC_PATTERNS:
        m = pat.match(fk)
        if not m:
            continue
        t = _clean_topic(raw[m.start("t"):m.end("t")])
        toks = fold(t).split()
        if not t or not 1 <= len(toks) <= 6 or len(t) > 80:
            return None
        if any(x in _TOPIC_REJECT for x in toks):
            return None
        if re.search(r"[+*/=^%<>@#$&|\\{}\[\]]", t) or re.fullmatch(r"[\d\s.,]+", t):
            return None
        if re.search(r"https?://|www\.", fk):
            return None
        return t, lang
    return None


def extract_topic(question: str) -> Optional[str]:
    """"X nedir / kimdir / ne demek / hakkında bilgi", "who/what is X" -> "X"; aksi hâlde None."""
    r = _topic_and_lang(question)
    return r[0] if r else None


def fallback(question: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Yerel motor cevap veremediğinde (web açıksa) Vikipedi özeti. Hızlıca None döner:
    web kapalıysa, son 60 sn içinde bağlantı hatası olduysa ya da soru biçimi uymuyorsa."""
    try:
        if not enabled(state) or _offline_active():
            return None
        tl = _topic_and_lang(question)
        if tl is None:
            return None
        topic, lang = tl
        res = _wiki_summary(topic, lang, FALLBACK_TIMEOUT)
        if res is None or not res.snippet:
            return None
        if not _title_matches(topic, res.title) and fold(topic) not in fold(res.snippet)[:300]:
            return None                          # alakasız sayfa göstermektense sus
        text = "\n".join(["**%s**" % _md(res.title), "", _md(_short_sentences(res.snippet, 900)), "",
                          "(Vikipedi'den, internet erişimi açık olduğu için) · Kaynak: " + _md_url(res.url)])
        if isinstance(state, dict):
            state["web.last_page"] = {"url": res.url, "title": res.title}
        return Reply(text, source="web")
    except Exception:
        return None
