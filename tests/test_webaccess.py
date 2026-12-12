"""tests/test_webaccess.py — nexus.webaccess birim testleri.

Tamamen ağsız: `_http_get` (ya da güvenlik/HTTP katmanı testlerinde yalnızca `_open_once`
ve `_resolve`) taklit edilir; gerçek DNS ve soket çağrıları test boyunca yakalanır.
Canlı denemeler yalnızca NEXUS_LIVE_TESTS=1 ile çalışır (varsayılan: atlanır).

Çalıştırma: PYTHONUTF8=1 python -B -m unittest tests.test_webaccess -v
"""

from __future__ import annotations

import gzip
import io
import ipaddress
import json
import os
import random
import socket
import tempfile
import unittest
import zlib
from urllib.parse import quote
from unittest import mock

from nexus import webaccess as w
from nexus.artifacts import Reply

PUBLIC_IP = ipaddress.ip_address("93.184.215.14")

# ---------------------------------------------------------------- fikstürler (gerçek yanıtların kısaltılmışı)

WIKI_FOTOSENTEZ = {
    "type": "standard", "title": "Fotosentez",
    "titles": {"canonical": "Fotosentez", "normalized": "Fotosentez", "display": "Fotosentez"},
    "description": "bitki ve organizmalar tarafından ışık enerjisinin kimyasal enerjiye dönüştürülme işlemi",
    "content_urls": {"desktop": {"page": "https://tr.wikipedia.org/wiki/Fotosentez"},
                     "mobile": {"page": "https://tr.m.wikipedia.org/wiki/Fotosentez"}},
    "extract": ("Fotosentez, bitkiler ve diğer canlılar tarafından, ışık enerjisini kimyasal enerjiye "
                "dönüştürmek için kullanılan bir işlemdir. Bu kimyasal enerji, karbondioksit ve sudan "
                "sentezlenen şekerler gibi karbonhidrat moleküllerinde depolanır."),
}
WIKI_PYTHON = {
    "type": "standard", "title": "Python",
    "titles": {"canonical": "Python", "normalized": "Python", "display": "Python"},
    "content_urls": {"desktop": {"page": "https://tr.wikipedia.org/wiki/Python"}},
    "extract": "Python, nesne yönelimli, yorumlamalı, birimsel ve etkileşimli yüksek seviyeli bir programlama dilidir.",
}
WIKI_DISAMBIG = {
    "type": "disambiguation", "title": "Merkür",
    "titles": {"normalized": "Merkür"},
    "content_urls": {"desktop": {"page": "https://tr.wikipedia.org/wiki/Merk%C3%BCr"}},
    "extract": "Merkür şu anlamlara gelebilir:",
}
WIKI_MERKUR_GEZEGEN = {
    "type": "standard", "title": "Merkür (gezegen)",
    "titles": {"normalized": "Merkür (gezegen)"},
    "content_urls": {"desktop": {"page": "https://tr.wikipedia.org/wiki/Merk%C3%BCr_(gezegen)"}},
    "extract": "Merkür, Güneş Sistemi'nin en küçük ve Güneş'e en yakın gezegenidir.",
}
WIKI_404 = {"status": 404, "type": "Internal error"}


def wiki_search_json(*titles: str) -> dict:
    return {"batchcomplete": "", "query": {"searchinfo": {"totalhits": len(titles)}, "search": [
        {"ns": 0, "title": t, "pageid": 100 + i,
         "snippet": "<span class=\"searchmatch\">%s</span> hakkında &quot;örnek&quot; özet metni" % t}
        for i, t in enumerate(titles)]}}


DDG_EMPTY = {"Abstract": "", "AbstractSource": "", "AbstractText": "", "AbstractURL": "", "Answer": "",
             "AnswerType": "", "Definition": "", "DefinitionURL": "", "Heading": "", "RelatedTopics": [],
             "Results": [], "Type": ""}
DDG_ABSTRACT = dict(DDG_EMPTY, Heading="Python (programming language)", AbstractSource="Wikipedia",
                    AbstractText="Python is a high-level, general-purpose programming language.",
                    AbstractURL="https://en.wikipedia.org/wiki/Python_(programming_language)", Type="A")


def ddg_result(title: str, target: str, snippet: str, wrap: bool = True, ad: bool = False) -> str:
    href = ("//duckduckgo.com/l/?uddg=%s&amp;rut=abc123" % quote(target, safe="")) if wrap else target
    if ad:
        href = "https://duckduckgo.com/y.js?ad_domain=reklam.com&amp;ad_provider=x&amp;u3=1"
    cls = "result results_links results_links_deep result--ad" if ad else "result results_links results_links_deep web-result "
    return ("""<div class="%s"><div class="links_main links_deep result__body">
      <h2 class="result__title"><a rel="nofollow" class="result__a" href="%s">%s</a></h2>
      <div class="result__extras"><div class="result__extras__url"><span class="result__icon">
      <a rel="nofollow" href="%s"><img class="result__icon__img" src="//external-content.duckduckgo.com/ip3/x.ico"/></a>
      </span><a class="result__url" href="%s">%s</a></div></div>
      <a class="result__snippet" href="%s">%s</a>
      <div class="clear"></div></div></div>""" % (cls, href, title, href, href, target, href, snippet))


DDG_HTML = ("<!DOCTYPE html><html><head><meta charset=\"utf-8\"><title>python list comprehension at DuckDuckGo"
            "</title></head><body><div id=\"links\" class=\"results\">"
            + ddg_result("Reklam: En iyi kurs", "https://reklam.com/", "Hemen kaydol", ad=True)
            + ddg_result("Python - List Comprehension - W3Schools",
                         "https://www.w3schools.com/python/python_lists_comprehension.asp",
                         "List comprehension offers a <b>shorter</b> syntax.")
            + ddg_result("List Comprehension in Python - GeeksforGeeks",
                         "https://www.geeksforgeeks.org/python/python-list-comprehension/",
                         "List comprehension is a concise way to create new lists.", wrap=False)
            + ddg_result("W3Schools tekrar", "https://www.w3schools.com/python/python_lists_comprehension.asp/",
                         "Aynı sayfa (sonda / ile).")
            + ddg_result("Python List Comprehension: Tutorial", "https://realpython.com/list-comprehension-python/",
                         "Learn Python list comprehensions &amp; examples.")
            + "</div></body></html>")
DDG_BLOCKED = ("<html><body><div class=\"anomaly-modal__title\">Unfortunately, bots use DuckDuckGo too.</div>"
               "<form id=\"challenge-form\"></form></body></html>")

ARTICLE_HTML = """<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><title>Kara Delikler &amp; Uzay | Bilim Sitesi</title>
<meta name="description" content="Kara delikler hakkında kısa bir yazı.">
<style>body{color:red}</style><script>var gizli = "SCRIPT METNİ";</script></head>
<body>
<header class="site"><a href="/">Ana sayfa</a> SİTE BAŞLIĞI</header>
<nav><ul><li><a href="/haber">Haberler</a></li></ul> MENÜ METNİ</nav>
<div class="cookie-banner">Çerezleri kabul edin</div>
<main>
<article>
<header><h1>Kara delikler</h1><p>Yazar: Ayşe</p></header>
<p>Kara delik, kütleçekiminin o kadar güçlü olduğu bir uzay bölgesidir ki ışık bile kaçamaz. Dr. Ahmet Yılmaz bu konuyu 19. yüzyıl fizikçilerinin fikirleriyle karşılaştırır.</p>
<h2>Oluşum<span class="mw-editsection">[değiştir]</span></h2>
<p>Büyük kütleli yıldızlar ömürlerinin sonunda çöktüğünde kara delik oluşabilir.<br>Bu çöküş çok hızlı gerçekleşir!</p>
<ul><li>Birinci madde: <a href="/wiki/Y%C4%B1ld%C4%B1z#tarih">yıldız</a></li><li>İkinci madde &nbsp;&#351;ekil</li></ul>
<h3>Türler</h3>
<table><tr><th>Tür</th><th>Kütle</th></tr><tr><td>Yıldızsal</td><td>10 Güneş</td></tr></table>
<p hidden>GİZLİ PARAGRAF</p><div style="display: none">GÖRÜNMEZ BLOK</div><span aria-hidden="true">ARIA GİZLİ</span>
<noscript>NOSCRIPT METNİ</noscript><svg><title>SVG BAŞLIK</title><text>SVG METNİ</text></svg>
<iframe src="https://reklam.example/">IFRAME</iframe><template><p>ŞABLON</p></template>
<p><a href="#ust">Başa dön</a> <a href="mailto:a@b.c">E-posta</a> <a href="https://dis.example.org/yazi">Dış kaynak</a></p>
</article>
</main>
<aside>KENAR ÇUBUĞU</aside>
<form><label>Ad <input name="ad"></label><button>GÖNDER</button></form>
<footer>ALT BİLGİ © 2026</footer>
</body></html>"""


def resp(body, ctype="text/html; charset=utf-8", url="https://ornek.com/", status=200, truncated=False):
    if isinstance(body, (dict, list)):
        body = json.dumps(body, ensure_ascii=False)
    if isinstance(body, str):
        body = body.encode("utf-8")
    mime, cs = w._parse_ctype(ctype)
    return w._Response(url=url, final_url=url, status=status, content_type=mime, charset=cs, body=body,
                       truncated=truncated)


def jresp(obj, url="https://api.example/", status=200):
    return resp(obj, "application/json; charset=utf-8", url, status)


class FakeWeb:
    """`_http_get` taklidi: (adreste geçen parça, yanıt | istisna | çağrılabilir) kuralları."""

    def __init__(self, routes=None):
        self.routes = list(routes or [])
        self.calls = []

    def add(self, key, val):
        self.routes.append((key, val))

    def __call__(self, url, *, timeout=8.0, max_bytes=2000000, accept="html"):
        self.calls.append(url)
        for key, val in self.routes:
            if key in url:
                if isinstance(val, BaseException):
                    raise val
                if callable(val):
                    return val(url)
                return w._Response(url=url, final_url=url, status=val.status, content_type=val.content_type,
                                   charset=val.charset, body=val.body, truncated=val.truncated)
        raise w.WebError("Sayfa bulunamadı (HTTP 404).", status=404)


def not404(status=404):
    return w.WebError("Sayfa bulunamadı (HTTP %d)." % status, status=status)


class FakeHTTP:
    """`_open_once` taklidi: adres -> (durum, başlıklar, gövde baytları)."""

    def __init__(self, table):
        self.table = table
        self.calls = []

    def __call__(self, url, headers, timeout):
        self.calls.append((url, dict(headers)))
        if url not in self.table:
            raise AssertionError("beklenmeyen istek: " + url)
        st, hdrs, body = self.table[url]
        return st, {k.lower(): v for k, v in hdrs.items()}, io.BytesIO(body)


# ---------------------------------------------------------------- temel sınıf: ağ bekçisi

class Base(unittest.TestCase):
    def setUp(self):
        w.clear_cache()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = {k: v for k, v in os.environ.items() if k != "NEXUS_OFFLINE"}
        env["NEXUS_OUT"] = self.tmp.name
        p = mock.patch.dict(os.environ, env, clear=True)
        p.start()
        self.addCleanup(p.stop)
        self.net = []

        def guard_dns(*a, **k):
            self.net.append(("getaddrinfo", a))
            raise socket.gaierror("testte DNS yasak")

        def guard_open(url, headers, timeout):
            self.net.append(("open", url))
            raise AssertionError("testte gerçek istek yasak: " + url)

        for target, val in ((socket, ("getaddrinfo", guard_dns)), (w, ("_open_once", guard_open))):
            p = mock.patch.object(target, val[0], val[1])
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(w.clear_cache)

    def tearDown(self):
        self.assertEqual(self.net, [], "test ağa çıkmaya çalıştı")

    def fake(self, routes=None) -> FakeWeb:
        fw = FakeWeb(routes)
        p = mock.patch.object(w, "_http_get", fw)
        p.start()
        self.addCleanup(p.stop)
        return fw

    def fake_http(self, table, resolve=None) -> FakeHTTP:
        fh = FakeHTTP(table)
        p = mock.patch.object(w, "_open_once", fh)
        p.start()
        self.addCleanup(p.stop)
        resolve = resolve or {}

        def fake_resolve(host, port):
            try:
                return [ipaddress.ip_address(host)]
            except ValueError:
                pass
            if host in resolve:
                return [ipaddress.ip_address(a) for a in resolve[host]]
            return [PUBLIC_IP]

        p2 = mock.patch.object(w, "_resolve", fake_resolve)
        p2.start()
        self.addCleanup(p2.stop)
        return fh


# ---------------------------------------------------------------- açık/kapalı, durum

class TestEnabledStatus(Base):
    def test_env_offline_values(self):
        for v in ("1", "true", "TRUE", "evet", "EVET", "yes", "on", " 1 "):
            with mock.patch.dict(os.environ, {"NEXUS_OFFLINE": v}):
                self.assertFalse(w.enabled(), v)
                self.assertFalse(w.enabled({"web.enabled": True}), v)
        for v in ("", "0", "false", "hayır"):
            with mock.patch.dict(os.environ, {"NEXUS_OFFLINE": v}):
                self.assertTrue(w.enabled(), v)

    def test_state_toggle(self):
        st = {}
        self.assertTrue(w.enabled(st))
        w.set_enabled(st, False)
        self.assertIs(st["web.enabled"], False)
        self.assertFalse(w.enabled(st))
        w.set_enabled(st, True)
        self.assertTrue(w.enabled(st))
        self.assertTrue(w.enabled(None))
        w.set_enabled(None, False)          # sözlük değilse sessizce yok sayılır

    def test_status_strings(self):
        self.assertIn("Web erişimi açık", w.status({}))
        self.assertIn("son hata: yok", w.status({}))
        self.assertIn("bu sohbette kapatıldı", w.status({"web.enabled": False}))
        with mock.patch.dict(os.environ, {"NEXUS_OFFLINE": "1"}):
            self.assertIn("NEXUS_OFFLINE", w.status({}))
        self.fake([("ornek", w.WebError("Bağlantı zaman aşımına uğradı.", offline=True))])
        with self.assertRaises(w.WebError):
            w.fetch_text("https://ornek.com/a")
        s = w.status({})
        self.assertIn("bağlantı yok gibi görünüyor", s)
        self.assertIn("son hata: Bağlantı zaman aşımına uğradı.", s)


# ---------------------------------------------------------------- SSRF

class TestSSRF(Base):
    PRIVATE = [
        "http://127.0.0.1/", "http://localhost:8000", "http://localhost:8000/admin", "http://10.0.0.5",
        "http://192.168.1.1", "http://[::1]/", "http://169.254.169.254/latest/meta-data", "http://0.0.0.0/",
        "http://100.64.1.1/", "http://172.16.5.4/", "http://224.0.0.1/", "http://[::ffff:127.0.0.1]/",
        "http://[::ffff:10.0.0.1]/x", "http://[fe80::1]/", "http://[fc00::1]/", "http://[64:ff9b::7f00:1]/",
        "http://[2002:7f00:1::]/", "http://sub.localhost/", "http://yazici.local/", "https://127.0.0.1:443/",
        "http://255.255.255.255/", "http://192.0.2.10/", "127.0.0.1:8080/x", "localhost:3000",
    ]

    def test_private_addresses_refused(self):
        fh = self.fake_http({})
        for url in self.PRIVATE:
            with self.assertRaises(w.WebError, msg=url) as cm:
                w.fetch_text(url)
            self.assertEqual(str(cm.exception), w.PRIVATE_MSG, url)
        self.assertEqual(fh.calls, [])

    def test_hostname_resolving_to_private_refused(self):
        fh = self.fake_http({}, resolve={"evil.example": ["10.0.0.1"], "rebind.example": ["93.184.215.14", "127.0.0.1"],
                                         "2130706433": ["127.0.0.1"], "v6.example": ["::1"]})
        for url in ("http://evil.example/", "https://rebind.example/a", "http://2130706433/", "http://v6.example/"):
            with self.assertRaises(w.WebError, msg=url) as cm:
                w.fetch_text(url)
            self.assertEqual(str(cm.exception), w.PRIVATE_MSG)
        self.assertEqual(fh.calls, [])

    def test_bad_schemes_and_userinfo(self):
        fh = self.fake_http({})
        for url in ("file:///etc/passwd", "file://C:/Windows/win.ini", "ftp://ftp.example.com/x.txt",
                    "data:text/html,<b>x</b>", "javascript:alert(1)", "gopher://example.com/"):
            with self.assertRaises(w.WebError, msg=url) as cm:
                w.fetch_text(url)
            self.assertIn("http", str(cm.exception))
        with self.assertRaises(w.WebError) as cm:
            w.fetch_text("http://kullanici:sifre@example.com/")
        self.assertIn("parola", str(cm.exception))
        with self.assertRaises(w.WebError):
            w.fetch_text("http://example.com@127.0.0.1/")
        self.assertEqual(fh.calls, [])

    def test_public_redirect_to_private_refused(self):
        fh = self.fake_http({
            "https://public.example/a": (302, {"Location": "http://10.0.0.1/admin"}, b""),
            "https://public.example/b": (301, {"Location": "file:///etc/passwd"}, b""),
            "https://public.example/c": (307, {"Location": "//localhost/x"}, b""),
        })
        for url in ("https://public.example/a", "https://public.example/c"):
            with self.assertRaises(w.WebError) as cm:
                w.fetch_text(url)
            self.assertEqual(str(cm.exception), w.PRIVATE_MSG)
        with self.assertRaises(w.WebError) as cm:
            w.fetch_text("https://public.example/b")
        self.assertIn("http", str(cm.exception))
        self.assertEqual([c[0] for c in fh.calls],
                         ["https://public.example/a", "https://public.example/c", "https://public.example/b"])

    def test_redirects_followed_and_limited(self):
        table = {"https://a.example/0": (301, {"Location": "/1"}, b"")}
        for i in range(1, 7):
            table["https://a.example/%d" % i] = (302, {"Location": "https://a.example/%d" % (i + 1)}, b"")
        table["https://ok.example/"] = (303, {"Location": "https://ok.example/son?x=1#frag"}, b"")
        table["https://ok.example/son?x=1"] = (200, {"Content-Type": "text/html; charset=utf-8"},
                                               b"<title>Son</title><p>Merhaba d\xc3\xbcnya.</p>")
        self.fake_http(table)
        page = w.fetch_text("https://ok.example/")
        self.assertEqual(page.final_url, "https://ok.example/son?x=1")
        self.assertEqual(page.title, "Son")
        with self.assertRaises(w.WebError) as cm:
            w.fetch_text("https://a.example/0")
        self.assertIn("yönlendirme", str(cm.exception))

    def test_ip_classification(self):
        bad = ["127.0.0.1", "10.1.2.3", "172.31.255.255", "192.168.0.1", "169.254.1.1", "100.127.255.1",
               "0.0.0.0", "224.0.0.251", "240.0.0.1", "::1", "::", "fe80::1", "fc00::5", "fec0::1",
               "::ffff:192.168.1.1", "64:ff9b::a00:1", "2002:a00:1::1"]
        good = ["93.184.215.14", "8.8.8.8", "1.1.1.1", "2606:4700:4700::1111", "2a00:1450:4001:80b::200e"]
        for a in bad:
            self.assertTrue(w._ip_blocked(ipaddress.ip_address(a)), a)
        for a in good:
            self.assertFalse(w._ip_blocked(ipaddress.ip_address(a)), a)

    def test_handle_private_url_replies_without_raising(self):
        fh = self.fake_http({})
        r = w.handle("http://192.168.1.1/admin oku", {})
        self.assertIsInstance(r, Reply)
        self.assertIn("yerel/özel ağda", r.text)
        self.assertEqual(fh.calls, [])


# ---------------------------------------------------------------- HTTP katmanı (gerçek _http_get)

class TestHTTPLayer(Base):
    def test_headers_generic_user_agent(self):
        fh = self.fake_http({"https://x.example/": (200, {"Content-Type": "text/plain"}, b"merhaba")})
        w.fetch_text("https://x.example/")
        url, headers = fh.calls[0]
        ua = headers["User-Agent"]
        self.assertRegex(ua, r"^nexus-ai/[\w.\-]+ \(yerel asistan\)$")
        lower = {k.lower() for k in headers}
        self.assertFalse(lower & {"cookie", "authorization", "referer", "from", "x-forwarded-for"})
        blob = " ".join(headers.values()).lower()
        for secret in {os.environ.get("USERNAME", ""), os.environ.get("USER", ""), socket.gethostname()} - {""}:
            if len(secret) >= 3:
                self.assertNotIn(secret.lower(), blob)

    def test_gzip_and_deflate(self):
        text = "<p>Türkçe karakterler: çğıöşü ÇĞİÖŞÜ.</p>".encode("utf-8")
        raw_deflate = zlib.compressobj(6, zlib.DEFLATED, -zlib.MAX_WBITS)
        rd = raw_deflate.compress(text) + raw_deflate.flush()
        self.fake_http({
            "https://g.example/": (200, {"Content-Type": "text/html; charset=utf-8", "Content-Encoding": "gzip"},
                                   gzip.compress(text)),
            "https://d.example/": (200, {"Content-Type": "text/html; charset=utf-8", "Content-Encoding": "deflate"},
                                   zlib.compress(text)),
            "https://r.example/": (200, {"Content-Type": "text/html; charset=utf-8", "Content-Encoding": "deflate"}, rd),
            "https://b.example/": (200, {"Content-Type": "text/html", "Content-Encoding": "br"}, b"xx"),
            "https://z.example/": (200, {"Content-Type": "text/html", "Content-Encoding": "gzip"}, b"bozuk veri"),
        })
        for u in ("https://g.example/", "https://d.example/", "https://r.example/"):
            self.assertIn("çğıöşü ÇĞİÖŞÜ", w.fetch_text(u).text, u)
        for u in ("https://b.example/", "https://z.example/"):
            with self.assertRaises(w.WebError):
                w.fetch_text(u)

    def test_size_cap_and_gzip_bomb(self):
        big = b"<p>" + b"a" * 300000 + b"</p>"
        bomb = gzip.compress(b"\0" * 20000000)
        self.fake_http({
            "https://big.example/": (200, {"Content-Type": "text/plain"}, big),
            "https://bomb.example/": (200, {"Content-Type": "text/plain", "Content-Encoding": "gzip"}, bomb),
        })
        r = w._http_get("https://big.example/", max_bytes=1000)
        self.assertEqual(len(r.body), 1000)
        self.assertTrue(r.truncated)
        r = w._http_get("https://bomb.example/", max_bytes=50000)
        self.assertEqual(len(r.body), 50000)
        self.assertTrue(r.truncated)
        page = w.fetch_text("https://big.example/", max_bytes=5000)
        self.assertTrue(page.truncated)

    def test_content_type_rules(self):
        self.fake_http({
            "https://img.example/": (200, {"Content-Type": "image/png"}, b"\x89PNG"),
            "https://pdf.example/": (200, {"Content-Type": "application/pdf"}, b"%PDF"),
            "https://js.example/": (200, {"Content-Type": "application/x-javascript"}, b"{\"a\": 1}"),
            "https://json.example/": (200, {"Content-Type": "application/json"}, b"{\"ad\": \"\xc3\xa7ay\"}"),
            "https://none.example/": (200, {}, b"<html><body><p>T\xc3\xbcr olmadan HTML.</p></body></html>"),
            "https://md.example/": (200, {"Content-Type": "text/markdown"}, b"# Ba\xc5\x9fl\xc4\xb1k\nMetin."),
        })
        for u, t in (("https://img.example/", "image/png"), ("https://pdf.example/", "application/pdf")):
            with self.assertRaises(w.WebError) as cm:
                w.fetch_text(u)
            self.assertIn(t, str(cm.exception))
        with self.assertRaises(w.WebError):
            w._http_get("https://js.example/", accept="html")
        self.assertEqual(w._http_get("https://js.example/", accept="json").content_type, "application/x-javascript")
        page = w.fetch_text("https://json.example/")
        self.assertIn("\"ad\": \"çay\"", page.text)
        self.assertIn("Tür olmadan HTML.", w.fetch_text("https://none.example/").text)
        md = w.fetch_text("https://md.example/")
        self.assertEqual(md.headings, ["Başlık"])

    def test_http_errors(self):
        self.fake_http({
            "https://e.example/404": (404, {"Content-Type": "text/html"}, b"yok"),
            "https://e.example/403": (403, {}, b""),
            "https://e.example/500": (503, {}, b""),
            "https://e.example/302": (302, {}, b""),
        })
        with self.assertRaises(w.WebError) as cm:
            w.fetch_text("https://e.example/404")
        self.assertEqual(cm.exception.status, 404)
        self.assertFalse(cm.exception.offline)
        for u, part in (("https://e.example/403", "403"), ("https://e.example/500", "503"),
                        ("https://e.example/302", "yönlendirme")):
            with self.assertRaises(w.WebError) as cm:
                w.fetch_text(u)
            self.assertIn(part, str(cm.exception))

    def test_dns_failure_sets_offline_memo(self):
        # gerçek _resolve, socket.getaddrinfo bekçisine takılır -> çevrimdışı sayılır
        with self.assertRaises(w.WebError) as cm:
            w.fetch_text("https://yok-boyle-bir-alan.example/")
        self.assertTrue(cm.exception.offline)
        self.assertTrue(w._offline_active())
        self.net = []                        # bekçinin yakaladığı DNS denemesi beklenen bir şeydi

    def test_cache_hit_ttl_and_bound(self):
        fw = self.fake([("ornek.com", resp("<title>A</title><p>Bir iki üç dört beş.</p>"))])
        t = [1000.0]
        with mock.patch.object(w, "_now", lambda: t[0]):
            w.fetch_text("https://ornek.com/x")
            w.fetch_text("https://ornek.com/x")
            self.assertEqual(len(fw.calls), 1)
            t[0] += w.CACHE_TTL + 1
            w.fetch_text("https://ornek.com/x")
            self.assertEqual(len(fw.calls), 2)
            for i in range(w.CACHE_MAX_ENTRIES + 10):
                w.fetch_text("https://ornek.com/s%d" % i)
            self.assertLessEqual(len(w._CACHE), w.CACHE_MAX_ENTRIES)
            self.assertLessEqual(w._NET["cache_bytes"], w.CACHE_MAX_BYTES)
            self.assertEqual(w._NET["cache_bytes"], sum(len(v[1].body) for v in w._CACHE.values()))

    def test_unexpected_exception_wrapped(self):
        self.fake([("ornek", RuntimeError("iç hata"))])
        with self.assertRaises(w.WebError) as cm:
            w.fetch_text("https://ornek.com/")
        self.assertIn("Beklenmeyen", str(cm.exception))

    def test_normalize_url(self):
        n = w._normalize_url
        self.assertEqual(n("example.com/a b"), "https://example.com/a%20b")
        self.assertEqual(n("https://tr.wikipedia.org/wiki/Türkiye#Tarih"), "https://tr.wikipedia.org/wiki/T%C3%BCrkiye")
        self.assertEqual(n("http://ÖRNEK.com.tr/"), "http://xn--rnek-4qa.com.tr/")
        self.assertEqual(n("//cdn.example/x"), "https://cdn.example/x")
        self.assertEqual(n("example.com:8080/p?q=ç"), "https://example.com:8080/p?q=%C3%A7")
        self.assertEqual(n("https://a.example/%C3%A7?x=%20"), "https://a.example/%C3%A7?x=%20")
        with self.assertRaises(w.WebError):
            n("   ")


# ---------------------------------------------------------------- karakter kümesi

class TestDecode(Base):
    TR = "Iğdır'da ılık şükran günü; ÇÖŞÜĞİ."

    def test_header_meta_and_fallbacks(self):
        cp = self.TR.encode("cp1254")
        self.assertEqual(w._decode(cp, "windows-1254"), self.TR)
        self.assertEqual(w._decode(cp, "iso-8859-9"), self.TR)
        meta = b"<html><head><meta charset=\"windows-1254\"></head><body>" + cp + b"</body></html>"
        self.assertIn(self.TR, w._decode(meta, ""))
        meta2 = (b"<meta http-equiv=\"Content-Type\" content=\"text/html; charset=iso-8859-9\">" + cp)
        self.assertIn(self.TR, w._decode(meta2, ""))
        self.assertEqual(w._decode(self.TR.encode("utf-8"), ""), self.TR)
        self.assertEqual(w._decode(cp, ""), self.TR)                         # UTF-8 değil -> cp1254
        self.assertEqual(w._decode(self.TR.encode("utf-8"), "iso-8859-1"), self.TR)   # yanlış latin-1 başlığı
        self.assertEqual(w._decode(b"\xef\xbb\xbf" + self.TR.encode("utf-8"), "cp1254"), self.TR)
        self.assertEqual(w._decode(self.TR.encode("utf-16"), ""), self.TR)
        self.assertEqual(w._decode(b"abc", "bilinmeyen-kodlama"), "abc")

    def test_mixed_utf8_with_cp1254_bytes_repaired(self):
        # gerçek Vikipedi arama yanıtında görüldü: UTF-8 bildirilmiş gövdede tek tük cp1254 baytı
        body = "zekâ ".encode("utf-8") + "kullanıcı arabirimi, ağ".encode("cp1254")
        self.assertEqual(w._decode(body, "utf-8", False), "zekâ kullanıcı arabirimi, ağ")

    def test_truncated_multibyte_tail(self):
        body = self.TR.encode("utf-8")
        cut = body[:body.index("ş".encode("utf-8")) + 1]          # 'ş' yarıda
        out = w._decode(cut, "")
        self.assertTrue(self.TR.startswith(out))


# ---------------------------------------------------------------- HTML -> metin

class TestHtmlToText(Base):
    def setUp(self):
        super().setUp()
        self.page = w.html_to_text(ARTICLE_HTML, "https://bilim.example/yazi/kara-delik")

    def test_removed_parts(self):
        t = self.page.text
        for junk in ("SCRIPT METNİ", "MENÜ METNİ", "SİTE BAŞLIĞI", "KENAR ÇUBUĞU", "GÖNDER", "ALT BİLGİ",
                     "GİZLİ PARAGRAF", "GÖRÜNMEZ BLOK", "ARIA GİZLİ", "NOSCRIPT", "SVG", "IFRAME", "ŞABLON",
                     "Çerezleri", "[değiştir]", "body{"):
            self.assertNotIn(junk, t, junk)

    def test_content_structure(self):
        t = self.page.text
        lines = t.split("\n")
        self.assertEqual(lines[0], "## Kara delikler")                 # article içindeki header kalır
        self.assertIn("Yazar: Ayşe", lines)
        self.assertIn("## Oluşum", lines)
        self.assertIn("Büyük kütleli yıldızlar ömürlerinin sonunda çöktüğünde kara delik oluşabilir.", lines)
        self.assertIn("Bu çöküş çok hızlı gerçekleşir!", lines)       # <br> -> yeni satır
        self.assertIn("Birinci madde: yıldız", lines)
        self.assertIn("İkinci madde şekil", lines)                      # &nbsp; &#351;
        self.assertIn("Tür | Kütle", lines)
        self.assertIn("Yıldızsal | 10 Güneş", lines)
        self.assertEqual(self.page.headings, ["Kara delikler", "Oluşum", "Türler"])
        self.assertEqual(self.page.title, "Kara Delikler & Uzay | Bilim Sitesi")
        self.assertFalse(self.page.truncated)
        self.assertEqual(self.page.word_count, len(t.split()))

    def test_links_absolute(self):
        links = dict((u, txt) for txt, u in self.page.links)
        self.assertIn("https://bilim.example/wiki/Y%C4%B1ld%C4%B1z", links)          # #parça atılır
        self.assertIn("https://dis.example.org/yazi", links)
        self.assertFalse(any(u.startswith("mailto:") for u in links))
        self.assertFalse(any("#ust" in u for u in links))
        self.assertTrue(all(u.startswith(("http://", "https://")) for u in links))

    def test_main_preferred_over_body(self):
        html = ("<body><div>Üst menü " + "gürültü " * 200 + "</div><main><p>" + "Asıl içerik cümlesi burada. " * 30
                + "</p></main><div>Alt gürültü</div></body>")
        p = w.html_to_text(html)
        self.assertNotIn("gürültü", p.text)
        self.assertIn("Asıl içerik", p.text)
        html2 = ("<body><p>" + "Uzun gövde metni yazıldı. " * 100 + "</p><main><p>kısa</p></main></body>")
        self.assertIn("Uzun gövde", w.html_to_text(html2).text)          # main çok kısaysa tüm gövde

    def test_role_main_and_base_href(self):
        html = ("<html><head><base href=\"https://cdn.example/kok/\"></head><body><div role=\"navigation\">NAV</div>"
                "<div role=\"main\"><h2>Başlık</h2><p>İçerik <a href=\"alt/sayfa\">bağlantı</a> burada.</p></div></body></html>")
        p = w.html_to_text(html, "https://site.example/a/b")
        self.assertNotIn("NAV", p.text)
        self.assertEqual(p.links, [("bağlantı", "https://cdn.example/kok/alt/sayfa")])

    def test_truncation(self):
        html = "<title>Uzun</title>" + "".join("<p>Paragraf %d bir iki üç dört beş altı yedi.</p>" % i for i in range(3000))
        p = w.html_to_text(html)
        self.assertTrue(p.truncated)
        self.assertLessEqual(len(p.text), w.MAX_TEXT_CHARS)
        self.assertGreater(p.word_count, len(p.text.split()))

    def test_heuristic_fallback_and_meta(self):
        html = "<body><div class=\"sidebar\"><p>" + "Her şey kenar çubuğu sınıfında. " * 20 + "</p></div></body>"
        self.assertIn("Her şey kenar", w.html_to_text(html).text)
        spa = ("<html><head><meta property=\"og:title\" content=\"Uygulama\"><meta name=\"description\" "
               "content=\"Bu bir tek sayfa uygulamasıdır.\"></head><body><div id=\"root\"></div>"
               "<script>render()</script></body></html>")
        p = w.html_to_text(spa)
        self.assertEqual(p.title, "Uygulama")
        self.assertIn("Bu bir tek sayfa uygulamasıdır.", p.text)

    def test_malformed_html_does_not_crash(self):
        for html in ("<p>açık kalan <b>kalın <i>eğik", "</div></div><p>tek</p></span>", "<<<>>>&&&;",
                     "<table><tr><td>a<td>b<tr><td>c</table>", "<ul><li>bir<li>iki<li>üç</ul>",
                     "<h2>başlık <div>blok</div> devam</h2><p>son</p>", "<script>if (a < b) {}</script>görünür"):
            p = w.html_to_text(html)
            self.assertIsInstance(p.text, str)
        self.assertEqual(w.html_to_text("<ul><li>bir<li>iki<li>üç</ul>").text, "bir\niki\nüç")
        self.assertEqual(w.html_to_text("<script>if (a < b) {}</script>görünür").text, "görünür")


# ---------------------------------------------------------------- özet

class TestSummarize(Base):
    TEXT = ("## Fotosentez\n"
            "Fotosentez, bitkilerin ışık enerjisini kimyasal enerjiye dönüştürdüğü süreçtir. "
            "Bu süreçte karbondioksit ve su kullanılır, oksijen açığa çıkar. "
            "Dr. Ayşe Kaya, 19. yüzyıl araştırmalarını özetleyen bir kitap yazdı. "
            "Kedi evin önünde uyuyordu. "
            "Klorofil, fotosentezde ışığı soğuran yeşil pigmenttir ve fotosentez için gereklidir. "
            "Fotosentez hızı ışık şiddetine, karbondioksit miktarına ve sıcaklığa bağlıdır.\n"
            "Menü | Ana sayfa | İletişim\n"
            "Hava bugün güneşli ve rüzgarsız görünüyordu.")

    def test_split_sentences_abbrev_and_ordinals(self):
        s = w._split_sentences(self.TEXT)
        self.assertIn("Dr. Ayşe Kaya, 19. yüzyıl araştırmalarını özetleyen bir kitap yazdı.", s)
        self.assertFalse(any(x.startswith("## ") for x in s))
        self.assertEqual(w._split_sentences("M. Kemal Paşa geldi. A.B.D. ile görüştü. Sonra döndü!"),
                         ["M. Kemal Paşa geldi.", "A.B.D. ile görüştü.", "Sonra döndü!"])

    def test_summary_selection_and_order(self):
        out = w.summarize(self.TEXT, 3)
        self.assertTrue(out.startswith("Fotosentez, bitkilerin ışık enerjisini"))
        self.assertIn("Klorofil", out)
        self.assertNotIn("Kedi", out)
        self.assertNotIn("Menü", out)
        self.assertLess(out.index("Fotosentez, bitkilerin"), out.index("Klorofil"))
        self.assertEqual(out, w.summarize(self.TEXT, 3))        # belirlenimci
        self.assertEqual(len(w._split_sentences(w.summarize(self.TEXT, 2))), 2)

    def test_edge_cases(self):
        self.assertEqual(w.summarize(""), "")
        self.assertEqual(w.summarize("## Yalnızca başlık"), "")
        self.assertEqual(w.summarize("kısa"), "")
        one = "Ankara Türkiye'nin başkentidir ve İç Anadolu'da yer alır."
        self.assertEqual(w.summarize(one, 5), one)
        en = ("Python is a programming language. It was created by Guido van Rossum in 1991. "
              "Python emphasizes code readability with significant indentation. Cats sleep a lot.")
        self.assertIn("Python is a programming language.", w.summarize(en, 2, lang="en"))


# ---------------------------------------------------------------- Vikipedi

class TestWikipedia(Base):
    def test_wiki_search_parsing(self):
        fw = self.fake([("w/api.php", jresp(wiki_search_json("Yapay zekâ", "Yapay genel zekâ")))])
        r = w.wiki_search("yapay zeka", limit=5)
        self.assertEqual([x.title for x in r], ["Yapay zekâ", "Yapay genel zekâ"])
        self.assertEqual(r[0].url, "https://tr.wikipedia.org/wiki/Yapay_zek%C3%A2")
        self.assertEqual(r[0].source, "wikipedia")
        self.assertTrue(r[0].snippet.startswith("Yapay zekâ hakkında \"örnek\" özet"))
        self.assertNotIn("<span", r[0].snippet)
        u = fw.calls[0]
        self.assertTrue(u.startswith("https://tr.wikipedia.org/w/api.php?action=query&list=search&format=json&srsearch=yapay%20zeka"))
        self.assertIn("srlimit=5", u)
        self.assertEqual(w.wiki_search("   "), [])

    def test_wiki_summary_direct(self):
        fw = self.fake([("page/summary/Fotosentez", jresp(WIKI_FOTOSENTEZ))])
        r = w.wiki_summary("fotosentez")
        self.assertEqual(r.title, "Fotosentez")
        self.assertEqual(r.url, "https://tr.wikipedia.org/wiki/Fotosentez")
        self.assertTrue(r.snippet.startswith("Fotosentez, bitkiler"))
        self.assertEqual(fw.calls, ["https://tr.wikipedia.org/api/rest_v1/page/summary/Fotosentez"])

    def test_title_capitalization(self):
        self.assertEqual(w._wiki_title("istanbul boğazı", "tr"), "İstanbul boğazı")
        self.assertEqual(w._wiki_title("ışık", "tr"), "Işık")
        self.assertEqual(w._wiki_title("istanbul", "en"), "Istanbul")
        self.assertEqual(w._wiki_title("  çay  ", "tr"), "Çay")
        fw = self.fake([("summary/%C4%B0zmir", jresp(dict(WIKI_PYTHON, title="İzmir", titles={"normalized": "İzmir"})))])
        self.assertEqual(w.wiki_summary("izmir").title, "İzmir")
        self.assertEqual(fw.calls, ["https://tr.wikipedia.org/api/rest_v1/page/summary/%C4%B0zmir"])

    def test_parenthetical_topic_falls_back_to_search_hit(self):
        # canlı denemede görülen durum: tr'de "Python (programlama dili)" yok, sayfa "Python"
        self.fake([
            ("summary/Python_%28programlama_dili%29", not404()),
            ("srsearch=Python%20%28programlama%20dili%29", jresp(wiki_search_json("Python", "Python Imaging Library",
                                                                                    "Programlama dili"))),
            ("tr.wikipedia.org/api/rest_v1/page/summary/Python", jresp(WIKI_PYTHON)),
        ])
        r = w.wiki_summary("Python (programlama dili)")
        self.assertEqual(r.title, "Python")

    def test_disambiguation_skipped(self):
        self.fake([
            ("summary/Merk%C3%BCr_%28gezegen%29", jresp(WIKI_MERKUR_GEZEGEN)),
            ("summary/Merk%C3%BCr", jresp(WIKI_DISAMBIG)),
            ("w/api.php", jresp(wiki_search_json("Merkür", "Merkür (gezegen)", "Merkür (mitoloji)"))),
        ])
        r = w.wiki_summary("Merkür")
        self.assertEqual(r.title, "Merkür (gezegen)")

    def test_tr_to_en_fallback(self):
        en = dict(WIKI_PYTHON, title="Quokka", titles={"normalized": "Quokka"}, extract="The quokka is a small macropod.",
                  content_urls={"desktop": {"page": "https://en.wikipedia.org/wiki/Quokka"}})
        fw = self.fake([
            ("tr.wikipedia.org/api/rest_v1", not404()),
            ("tr.wikipedia.org/w/api.php", jresp(wiki_search_json())),
            ("en.wikipedia.org/api/rest_v1/page/summary/Quokka", jresp(en)),
        ])
        r = w.wiki_summary("Quokka")
        self.assertEqual(r.url, "https://en.wikipedia.org/wiki/Quokka")
        self.assertEqual(len(fw.calls), 3)

    def test_not_found_and_mismatch(self):
        fw = self.fake([("api/rest_v1", not404()), ("w/api.php", jresp(wiki_search_json("Alakasız Sayfa")))])
        self.assertIsNone(w.wiki_summary("Zzyzx qwerty"))
        self.assertLessEqual(len(fw.calls), 4)                  # tr + en: özet + arama

    def test_offline_propagates(self):
        self.fake([("wikipedia", w.WebError("Bağlantı zaman aşımına uğradı.", offline=True))])
        with self.assertRaises(w.WebError) as cm:
            w.wiki_summary("Ankara")
        self.assertTrue(cm.exception.offline)

    def test_lang_is_validated(self):
        fw = self.fake([("w/api.php", jresp(wiki_search_json("A")))])
        w.wiki_search("x", lang="evil.com/x?")
        self.assertTrue(fw.calls[0].startswith("https://tr.wikipedia.org/"))
        w.wiki_search("x", lang="en")
        self.assertTrue(fw.calls[1].startswith("https://en.wikipedia.org/"))

    def test_title_matching(self):
        m = w._title_matches
        self.assertTrue(m("kuantum dolanıklığı", "Kuantum dolanıklık"))
        self.assertTrue(m("einstein", "Albert Einstein"))
        self.assertTrue(m("Python (programlama dili)", "Python"))
        self.assertTrue(m("Merkür", "Merkür (gezegen)"))
        self.assertFalse(m("Merkür (gezegen)", "Merkür (mitoloji)"))
        self.assertFalse(m("python list comprehension", "ROT13"))
        self.assertFalse(m("kara delik", "Beyaz cüce"))


# ---------------------------------------------------------------- DuckDuckGo

class TestDuckDuckGo(Base):
    def test_instant(self):
        fw = self.fake([("api.duckduckgo.com", resp(DDG_ABSTRACT, "application/x-javascript"))])
        r = w.ddg_instant("python")
        self.assertEqual(r.title, "Python (programming language)")
        self.assertEqual(r.source, "duckduckgo")
        self.assertTrue(r.url.startswith("https://en.wikipedia.org/"))
        self.assertEqual(fw.calls[0], "https://api.duckduckgo.com/?q=python&format=json&no_html=1&skip_disambig=1")

    def test_instant_empty_is_none(self):
        self.fake([("api.duckduckgo.com", resp(DDG_EMPTY, "application/x-javascript"))])
        self.assertIsNone(w.ddg_instant("python"))
        ans = dict(DDG_EMPTY, Answer={"from": "calculator"})
        self.fake([("api.duckduckgo.com", resp(ans, "application/x-javascript"))])
        self.assertIsNone(w.ddg_instant("2+2"))

    def test_html_results(self):
        fw = self.fake([("html.duckduckgo.com", resp(DDG_HTML))])
        r = w.ddg_search("python list comprehension")
        self.assertEqual(fw.calls[0], "https://html.duckduckgo.com/html/?q=python%20list%20comprehension")
        self.assertEqual([x.url for x in r], [
            "https://www.w3schools.com/python/python_lists_comprehension.asp",
            "https://www.geeksforgeeks.org/python/python-list-comprehension/",
            "https://realpython.com/list-comprehension-python/"])
        self.assertEqual(r[0].title, "Python - List Comprehension - W3Schools")
        self.assertEqual(r[0].snippet, "List comprehension offers a shorter syntax.")
        self.assertEqual(r[2].snippet, "Learn Python list comprehensions & examples.")
        self.assertTrue(all(x.source == "duckduckgo" for x in r))
        self.assertEqual(len(w.ddg_search("python list comprehension", limit=2)), 2)

    def test_blocked_page(self):
        self.fake([("html.duckduckgo.com", resp(DDG_BLOCKED))])
        with self.assertRaises(w.WebError) as cm:
            w.ddg_search("x")
        self.assertIn("doğrulama", str(cm.exception))

    def test_unwrap(self):
        u = w._unwrap_ddg
        self.assertEqual(u("//duckduckgo.com/l/?uddg=https%3A%2F%2Fa.example%2Fb%3Fc%3D1&rut=x"), "https://a.example/b?c=1")
        self.assertEqual(u("https://direct.example/x"), "https://direct.example/x")
        self.assertEqual(u("/l/?uddg=https%3A%2F%2Fz.example%2F"), "https://z.example/")


class TestSearchMerge(Base):
    def test_merge_dedupe_and_relevance(self):
        wiki = jresp(wiki_search_json("Python", "ROT13", "Liste"))
        html = resp(DDG_HTML.replace("https://realpython.com/list-comprehension-python/",
                                     "https://tr.wikipedia.org/wiki/Python"))
        self.fake([("w/api.php", wiki), ("html.duckduckgo.com", html)])
        r = w.search("python list comprehension", limit=6)
        urls = [x.url for x in r]
        self.assertEqual(urls[0], "https://www.w3schools.com/python/python_lists_comprehension.asp")
        self.assertEqual(urls.count("https://tr.wikipedia.org/wiki/Python"), 1)
        self.assertEqual(urls[-1], "https://tr.wikipedia.org/wiki/ROT13")          # ilgisiz: sona
        self.assertEqual(len(urls), len(set(urls)))
        self.assertEqual(len(w.search("python list comprehension", limit=2)), 2)

    def test_partial_and_total_failure(self):
        self.fake([("w/api.php", w.WebError("Sunucu şu an hata veriyor (HTTP 503).", status=503)),
                   ("html.duckduckgo.com", resp(DDG_HTML))])
        self.assertEqual(len(w.search("python")), 3)
        w.clear_cache()
        self.fake([("w/api.php", w.WebError("x", status=503)),
                   ("html.duckduckgo.com", w.WebError("Bağlantı zaman aşımına uğradı.", offline=True))])
        with self.assertRaises(w.WebError) as cm:
            w.search("python")
        self.assertTrue(cm.exception.offline)
        self.assertEqual(w.search("  "), [])


# ---------------------------------------------------------------- yönlendirme (routing)

POSITIVE = [
    ("internette ara: Ankara nüfusu", "search", "Ankara nüfusu"),
    ("internette ara Ankara nüfusu", "search", "Ankara nüfusu"),
    ("İnternette ara: İstanbul Boğazı", "search", "İstanbul Boğazı"),
    ("internetten Atatürk'ü ara", "search", "Atatürk"),
    ("Atatürk'ü internetten ara", "search", "Atatürk"),
    ("webde ara rust ownership", "search", "rust ownership"),
    ("web'de python list comprehension ara", "search", "python list comprehension"),
    ("google'da ara kuantum bilgisayar", "search", "kuantum bilgisayar"),
    ("google'da kuantum bilgisayar ara", "search", "kuantum bilgisayar"),
    ("search the web for rust borrow checker", "search", "rust borrow checker"),
    ("web search: ffmpeg crf", "search", "ffmpeg crf"),
    ("kara delik hakkında internetten bilgi bul", "search", "kara delik"),
    ("kara delik hakkında internetten bilgi getir", "search", "kara delik"),
    ("internetten kara delik hakkında bilgi bul", "search", "kara delik"),
    ("yapay zekayı internetten araştır", "search", "yapay zekayı"),
    ("internetten araştır: güneş paneli verimi", "search", "güneş paneli verimi"),
    ("googlela python asyncio", "search", "python asyncio"),
    ("lütfen internette ara: deprem son dakika", "search", "deprem son dakika"),
    ("vikipedi Mustafa Kemal Atatürk", "wiki", "Mustafa Kemal Atatürk"),
    ("wikipedia Python", "wiki", "Python"),
    ("vikipedi: Fotosentez", "wiki", "Fotosentez"),
    ("vikipedide Ankara'yı ara", "wiki", "Ankara"),
    ("Atatürk vikipedide ne diyor", "wiki", "Atatürk"),
    ("Ankara vikipedi", "wiki", "Ankara"),
    ("Kara delik hakkında vikipedi ne diyor", "wiki", "Kara delik"),
    ("Atatürk'ün vikipedi sayfası", "wiki", "Atatürk"),
    ("ingilizce vikipedi Ankara", "wiki", "Ankara"),
    ("https://example.com/haber özetle", "url", "https://example.com/haber"),
    ("https://example.com", "url", "https://example.com"),
    ("https://example.com/a?b=1.", "url", "https://example.com/a?b=1"),
    ("şu linki oku: https://tr.wikipedia.org/wiki/Türkiye", "url", "https://tr.wikipedia.org/wiki/Türkiye"),
    ("www.example.com/a oku", "url", "www.example.com/a"),
    ("example.com/yazi/1 ne diyor", "url", "example.com/yazi/1"),
    ("bu sayfayı özetler misin https://ornek.com.tr/blog/yazi", "url", "https://ornek.com.tr/blog/yazi"),
    ("(https://example.com/x) aç", "url", "https://example.com/x"),
    ("summarize https://example.org/post", "url", "https://example.org/post"),
    ("web erişimini kapat", "off", None),
    ("interneti kapat", "off", None),
    ("çevrimdışı mod", "off", None),
    ("internet kapalı", "off", None),
    ("offline mod", "off", None),
    ("web erişimini aç", "on", None),
    ("web aç", "on", None),
    ("interneti aç", "on", None),
    ("çevrimiçi ol", "on", None),
    ("web durumu", "status", None),
    ("internet durumu", "status", None),
    ("web erişimi açık mı", "status", None),
    ("internete bağlı mısın", "status", None),
    ("internette ara", "search_ask", None),
    ("bunu internette ara", "search_ask", None),
    ("/web", "status", None),
    ("/web aç", "on", None),
    ("/web kapat", "off", None),
    ("/web ara python", "search", "python"),
    ("/web yapay zeka tarihi", "search", "yapay zeka tarihi"),
    ("/web https://example.com", "url", "https://example.com"),
    ("/vikipedi Ankara", "wiki", "Ankara"),
]

NEGATIVE = [
    "merhaba", "nasılsın", "bugün hava nasıl", "film öner", "python nedir", "react nedir",
    "web sitesi nasıl yapılır", "NullPointerException nedir", "html ile hesap makinesi",
    "hesap makinesi sitesi yap", "javascript ile yılan oyunu", "3d web sitesi yap", "python'da fibonacci yaz",
    "asal sayı bulan program yaz", "fibonacci 30", "12*(3+4)", "200'ün %15'i", "404 ne demek", "port 443",
    "base64 kodla: x", "url kodla: a b&c", "url çöz: a%20b", "5 km kaç mil", "kaç kelime biliyorsun",
    "merhaba nasıl yazılır", "3d küp yap", "dönen küp videosu", "gün batımı gif'i yap", "internet nedir",
    "internet hızımı nasıl artırırım", "google nedir", "vikipedi nedir", "wikipedia nasıl kullanılır",
    "vikipedi güvenilir mi", "vikipedi gibi bir site yap", "en sevdiğim site vikipedi", "asp.net nedir",
    "node.js ile sunucu yaz", "main.py dosyasını oku", "https://example.com adresinde hata alıyorum",
    "ara sıra uğrarım", "annemi ara", "araba", "internetten para kazanma yolları",
    "internetten indirdiğim dosyayı bul", "web sitesi aç", "192.168.1.10/24", "web geliştirme nedir",
    "python'da internetten veri çeken kod yaz", "internetten dosya indiren python programı yaz",
    "youtube'da ara müzik", "bilgisayarı kapat", "web tasarımı öğrenmek istiyorum", "sayfa sayısı kaç",
    "web'de çalışan xox oyunu", "veri tabanı nedir", "", "   ", "?",
]


class TestRouting(Base):
    def test_positive_table(self):
        self.assertGreaterEqual(len(POSITIVE), 40)
        for msg, kind, val in POSITIVE:
            got = w.intent(msg, {})
            self.assertIsNotNone(got, msg)
            self.assertEqual(got[0], kind, msg)
            if kind == "search":
                self.assertEqual(got[1][0], val, msg)
            elif kind == "wiki":
                self.assertEqual(got[1][0], val, msg)
            elif kind == "url":
                self.assertEqual(got[1], val, msg)
        self.assertEqual(w.intent("ingilizce vikipedi Ankara")[1][1], "en")
        self.assertTrue(w.intent("google'da ara kuantum")[1][1])

    def test_negative_table_handle_none_and_no_network(self):
        self.assertGreaterEqual(len(NEGATIVE), 40)
        fw = self.fake()
        for msg in NEGATIVE:
            self.assertIsNone(w.intent(msg, {}), msg)
            self.assertIsNone(w.handle(msg, {}), msg)
        self.assertEqual(fw.calls, [])

    def test_result_followup_needs_state(self):
        self.assertIsNone(w.intent("2. sonucu oku", {}))
        st = {"web.last_results": [("A", "https://a.example/"), ("B", "https://b.example/")]}
        self.assertEqual(w.intent("2. sonucu oku", st), ("result", 2))
        self.assertEqual(w.intent("ilk sonucu özetle", st), ("result", 1))
        self.assertEqual(w.intent("ikinci linki aç", st), ("result", 2))
        self.assertEqual(w.intent("son sonucu oku", st), ("result", -1))

    def test_intent_never_raises(self):
        rnd = random.Random(1234)
        alphabet = "abcçdefgğhıijklmnoöprsştuüvyzABCÇİIÖŞÜ0123456789 :/.-?'\"%&#@()[]<>ﬁ\u0307\u200b\n\t"
        words = ["internette", "ara", "vikipedi", "http://", "www.", "oku", "web", "aç", "kapat", "nedir", "google'da",
                 ".com/", "'yı", "hakkında", "bilgi", "bul", "/web", "sonucu"]
        fw = self.fake()
        for _ in range(400):
            if rnd.random() < 0.5:
                s = "".join(rnd.choice(alphabet) for _ in range(rnd.randint(0, 60)))
            else:
                s = " ".join(rnd.choice(words) for _ in range(rnd.randint(1, 6)))
            w.intent(s, {})
            r = w.handle(s, {})
            self.assertTrue(r is None or isinstance(r, Reply))
        for bad in (None, 123, b"bytes", ["liste"]):
            self.assertIsNone(w.handle(bad, {}))        # type: ignore[arg-type]
        self.assertIsNone(w.handle("x" * 5000, {}))
        self.assertTrue(all(isinstance(c, str) for c in fw.calls))


# ---------------------------------------------------------------- handle yanıtları

class TestHandleReplies(Base):
    def test_search_reply(self):
        self.fake([
            ("api/rest_v1", not404()),
            ("api.duckduckgo.com", resp(DDG_EMPTY, "application/x-javascript")),
            ("w/api.php", jresp(wiki_search_json("Python (programlama dili)"))),
            ("html.duckduckgo.com", resp(DDG_HTML)),
        ])
        st = {}
        r = w.handle("internette ara: python list comprehension", st)
        self.assertEqual(r.source, "web")
        t = r.text
        self.assertTrue(t.startswith("**Web araması:** python list comprehension"))
        self.assertIn("1. **[Python - List Comprehension - W3Schools](https://www.w3schools.com/python/"
                      "python_lists_comprehension.asp)** — List comprehension offers", t)
        self.assertIn("https://tr.wikipedia.org/wiki/Python_%28programlama_dili%29", t)   # Markdown güvenli
        self.assertIn("Kaynak: DuckDuckGo / Vikipedi", t)
        self.assertIn("`1. sonucu oku`", t)
        self.assertNotIn("Google", t)
        self.assertEqual(st["web.last_query"], "python list comprehension")
        self.assertEqual(len(st["web.last_results"]), 4)

    def test_search_reply_with_summary_and_google_note(self):
        self.fake([
            ("page/summary/Fotosentez", jresp(WIKI_FOTOSENTEZ)),
            ("w/api.php", jresp(wiki_search_json("Fotosentez", "Klorofil"))),
            ("html.duckduckgo.com", resp(DDG_HTML.replace("https://realpython.com/list-comprehension-python/",
                                                          "https://tr.wikipedia.org/wiki/Fotosentez"))),
        ])
        r = w.handle("google'da ara Fotosentez", {})
        t = r.text
        self.assertIn("Google kullanmıyorum", t)
        self.assertIn("**Fotosentez** (Vikipedi): Fotosentez, bitkiler", t)
        self.assertEqual(t.count("https://tr.wikipedia.org/wiki/Fotosentez"), 1)   # özet bağlantısı listede tekrar etmez

    def test_search_no_results_and_errors(self):
        self.fake([("api/rest_v1", not404()), ("api.duckduckgo.com", resp(DDG_EMPTY, "application/x-javascript")),
                   ("w/api.php", jresp(wiki_search_json())), ("html.duckduckgo.com", resp("<html><body></body></html>"))])
        self.assertIn("Sonuç bulunamadı", w.handle("internette ara: qqqzzz", {}).text)
        w.clear_cache()
        self.fake([("", w.WebError("Bağlantı zaman aşımına uğradı.", offline=True))])
        r = w.handle("internette ara: deprem", {})
        self.assertIn("İnternete ulaşamadım", r.text)
        self.assertIn("web erişimini kapat", r.text)

    def test_ask_for_query(self):
        fw = self.fake()
        self.assertIn("Neyi arayayım?", w.handle("internette ara", {}).text)
        self.assertIn("DuckDuckGo", w.handle("google'da ara", {}).text)
        self.assertEqual(fw.calls, [])

    def test_wiki_reply_and_not_found(self):
        self.fake([("page/summary/Fotosentez", jresp(WIKI_FOTOSENTEZ))])
        st = {}
        r = w.handle("vikipedi Fotosentez", st)
        self.assertTrue(r.text.startswith("**Fotosentez** — Vikipedi"))
        self.assertIn("Kaynak: https://tr.wikipedia.org/wiki/Fotosentez", r.text)
        self.assertEqual(st["web.last_page"]["title"], "Fotosentez")
        w.clear_cache()
        fw = self.fake([("api/rest_v1", not404()), ("w/api.php", jresp(wiki_search_json("Zeytin ağacı", "Zeytinyağı")))])
        r = w.handle("vikipedi Zeytinlik bahçesi kooperatifi", {})
        self.assertEqual(len(fw.calls), 4)          # tr+en özet ve arama; liste aramayı önbellekten alır
        self.assertIn("en yakın sonuçlar", r.text)
        self.assertIn("1. **[Zeytin ağacı](https://tr.wikipedia.org/wiki/Zeytin_a%C4%9Fac%C4%B1)**", r.text)
        w.clear_cache()
        self.fake([("api/rest_v1", not404()), ("w/api.php", jresp(wiki_search_json()))])
        self.assertIn("bulamadım", w.handle("vikipedi Qqzzyx", {}).text)

    def test_url_reply_and_followup(self):
        self.fake([("bilim.example", resp(ARTICLE_HTML, url="https://bilim.example/yazi"))])
        st = {}
        r = w.handle("https://bilim.example/yazi özetle", st)
        t = r.text
        self.assertTrue(t.startswith("**Kara Delikler & Uzay | Bilim Sitesi**"))
        self.assertIn("Kara delik, kütleçekiminin", t)
        self.assertIn("**Bölümler:** Oluşum · Türler", t)        # sayfa başlığıyla aynı olan atlanır
        self.assertRegex(t, r"\*\*Uzunluk:\*\* \d+ kelime")
        self.assertIn("Kaynak: https://bilim.example/yazi", t)
        self.assertNotIn("SCRIPT", t)
        self.assertEqual(st["web.last_page"]["url"], "https://bilim.example/yazi")
        st["web.last_results"] = [("Bilim", "https://bilim.example/yazi")]
        r2 = w.handle("1. sonucu oku", st)
        self.assertIn("Kara delik", r2.text)
        self.assertIn("1 ile 1 arasında", w.handle("5. sonucu oku", st).text)

    def test_url_reply_big_number_and_json(self):
        body = "<title>Büyük</title>" + "<p>Bir iki üç dört beş altı yedi sekiz dokuz on.</p>" * 200
        self.fake([("buyuk.example", resp(body, url="https://buyuk.example/")),
                   ("veri.example", jresp({"ad": "nexus", "liste": [1, 2, 3]}, url="https://veri.example/a.json"))])
        self.assertIn("2.000 kelime", w.handle("https://buyuk.example/ oku", {}).text)
        r = w.handle("https://veri.example/a.json oku", {})
        self.assertIn("```json", r.text)
        self.assertIn("\"ad\": \"nexus\"", r.text)

    def test_disabled_and_env_offline(self):
        fw = self.fake()
        st = {"web.enabled": False}
        for msg in ("internette ara: x", "vikipedi Ankara", "https://example.com oku", "internette ara"):
            r = w.handle(msg, st)
            self.assertIn("Web erişimi kapalı", r.text)
            self.assertIn("web erişimini aç", r.text)
        with mock.patch.dict(os.environ, {"NEXUS_OFFLINE": "evet"}):
            r = w.handle("internette ara: x", {})
            self.assertIn("NEXUS_OFFLINE", r.text)
            r = w.handle("web erişimini aç", {})
            self.assertIn("NEXUS_OFFLINE", r.text)
        self.assertEqual(fw.calls, [])

    def test_toggles_and_status(self):
        fw = self.fake()
        st = {}
        r = w.handle("web erişimini kapat", st)
        self.assertIs(st["web.enabled"], False)
        self.assertIn("**Web erişimi kapalı.**", r.text)
        self.assertIn("kapalı", w.handle("web durumu", st).text)
        r = w.handle("web erişimini aç", st)
        self.assertIs(st["web.enabled"], True)
        self.assertIn("**Web erişimi açık.**", r.text)
        s = w.handle("web durumu", st).text
        self.assertIn("**Web erişimi durumu**", s)
        self.assertIn("Web erişimi açık", s)
        self.assertIn("DuckDuckGo ve Vikipedi", s)
        self.assertEqual(w.web_command("", st).text, s)
        self.assertIn("kapalı", w.web_command("kapat", st).text)
        self.assertEqual(fw.calls, [])

    def test_handle_never_raises_on_backend_errors(self):
        for exc in (RuntimeError("x"), ValueError("y"), KeyError("z"), MemoryError(), w.WebError("Bozuk.")):
            w.clear_cache()
            self.fake([("", exc)])
            for msg in ("internette ara: test", "vikipedi Test", "https://example.com/a oku"):
                r = w.handle(msg, {})
                self.assertIsInstance(r, Reply, (exc, msg))
                self.assertEqual(r.source, "web")

    def test_markdown_sanitizing(self):
        evil = ddg_result("Kötü [başlık](javascript:x) **kalın** `kod`", "https://evil.example/a (b)", "özet *yıldız*")
        self.fake([("api/rest_v1", not404()), ("api.duckduckgo.com", resp(DDG_EMPTY, "application/x-javascript")),
                   ("w/api.php", jresp(wiki_search_json())),
                   ("html.duckduckgo.com", resp("<html><body>" + evil + "</body></html>"))])
        t = w.handle("internette ara: kötü", {}).text
        line = [ln for ln in t.split("\n") if ln.startswith("1. ")][0]
        self.assertNotIn("](javascript", line)
        self.assertNotIn("`", line)
        self.assertIn("https://evil.example/a%20%28b%29", line)
        self.assertEqual(line.count("**"), 2)


# ---------------------------------------------------------------- fallback

class TestFallback(Base):
    def test_extract_topic(self):
        cases = {
            "Fotosentez nedir": "Fotosentez", "fotosentez nedir?": "fotosentez", "Atatürk kimdir": "Atatürk",
            "Nikola Tesla kim": "Nikola Tesla", "entropi ne demek": "entropi", "serendipite ne demektir": "serendipite",
            "kara delik hakkında bilgi": "kara delik", "Kuantum dolanıklık hakkında bilgi verir misin": "Kuantum dolanıklık",
            "who is Ada Lovelace": "Ada Lovelace", "what is a quasar?": "quasar", "tell me about the Hittites": "Hittites",
            "Kapadokya neresidir": "Kapadokya", "hayatın anlamı nedir": "hayatın anlamı",
        }
        for q, t in cases.items():
            self.assertEqual(w.extract_topic(q), t, q)
        for q in ("merhaba", "bu nedir", "senin adın nedir", "saat kaç", "2+2 nedir", "1234 nedir",
                  "bugün hava nasıl", "o kimdir", "python'da liste nasıl sıralanır", "ne nedir",
                  "çok uzun bir soru cümlesi ki yedi kelimeden fazla nedir", "https://x.com nedir", "", None):
            self.assertIsNone(w.extract_topic(q), q)

    def test_fallback_reply(self):
        fw = self.fake([("page/summary/Fotosentez", jresp(WIKI_FOTOSENTEZ))])
        st = {}
        r = w.fallback("Fotosentez nedir", st)
        self.assertEqual(r.source, "web")
        self.assertTrue(r.text.startswith("**Fotosentez**"))
        self.assertIn("(Vikipedi'den, internet erişimi açık olduğu için)", r.text)
        self.assertIn("Kaynak: https://tr.wikipedia.org/wiki/Fotosentez", r.text)
        self.assertEqual(len(fw.calls), 1)
        self.assertEqual(st["web.last_page"]["title"], "Fotosentez")

    def test_fallback_none_cases_without_network(self):
        fw = self.fake([("page/summary/Fotosentez", jresp(WIKI_FOTOSENTEZ))])
        self.assertIsNone(w.fallback("Fotosentez nedir", {"web.enabled": False}))
        with mock.patch.dict(os.environ, {"NEXUS_OFFLINE": "1"}):
            self.assertIsNone(w.fallback("Fotosentez nedir", {}))
        self.assertIsNone(w.fallback("merhaba nasılsın", {}))
        self.assertIsNone(w.fallback("bugün ne yapsam", {}))
        self.assertEqual(fw.calls, [])

    def test_offline_memo_skips_network(self):
        fw = self.fake([("", w.WebError("Bağlantı zaman aşımına uğradı.", offline=True))])
        t = [500.0]
        with mock.patch.object(w, "_now", lambda: t[0]):
            self.assertIsNone(w.fallback("Fotosentez nedir", {}))
            n = len(fw.calls)
            self.assertGreaterEqual(n, 1)
            t[0] += 30
            self.assertIsNone(w.fallback("Kara delik nedir", {}))
            self.assertEqual(len(fw.calls), n)                   # 60 sn içinde ağa çıkmaz
            self.assertIn("bağlantı yok gibi", w.status({}))
            t[0] += 31
            w.fallback("Kara delik nedir", {})
            self.assertGreater(len(fw.calls), n)                 # süre dolunca yeniden dener

    def test_fallback_mismatch_and_not_found(self):
        self.fake([("api/rest_v1", not404()), ("w/api.php", jresp(wiki_search_json("Tamamen Başka Konu")))])
        self.assertIsNone(w.fallback("Zzyzx qwerty nedir", {}))
        w.clear_cache()
        self.fake([("api/rest_v1", w.WebError("Sunucu şu an hata veriyor (HTTP 500).", status=500))])
        self.assertIsNone(w.fallback("Ankara nedir", {}))

    def test_fallback_english(self):
        en = dict(WIKI_PYTHON, title="Ada Lovelace", titles={"normalized": "Ada Lovelace"},
                  extract="Augusta Ada King, Countess of Lovelace, was an English mathematician.",
                  content_urls={"desktop": {"page": "https://en.wikipedia.org/wiki/Ada_Lovelace"}})
        fw = self.fake([("en.wikipedia.org/api/rest_v1/page/summary/Ada_Lovelace", jresp(en))])
        r = w.fallback("who is Ada Lovelace?", {})
        self.assertIn("English mathematician", r.text)
        self.assertTrue(fw.calls[0].startswith("https://en.wikipedia.org/"))


# ---------------------------------------------------------------- gerçek urllib, yalnızca 127.0.0.1 (ağsız)

class TestRealUrllibLocal(unittest.TestCase):
    """Gerçek `_open_once`/urllib yolu: 3xx izlenmez, gzip çözülür, başlıklar genel. Yerel, kısa ömürlü sunucu."""

    def setUp(self):
        import http.server
        import threading
        import urllib.request

        seen = self.seen = []
        body = "<title>Son</title><p>Yerel sunucudan Türkçe metin geldi.</p>".encode("utf-8")

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                seen.append((self.path, dict(self.headers)))
                if self.path == "/r":
                    self.send_response(302)
                    self.send_header("Location", "/son")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                elif self.path == "/son":
                    data = gzip.compress(body)
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Encoding", "gzip")
                    self.send_header("Set-Cookie", "izleme=1")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                else:
                    self.send_response(404)
                    self.send_header("Content-Length", "0")
                    self.end_headers()

        self.srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        self.base = "http://127.0.0.1:%d" % self.srv.server_address[1]
        th = threading.Thread(target=self.srv.serve_forever, daemon=True)
        th.start()
        self.addCleanup(th.join, 5)
        self.addCleanup(self.srv.server_close)
        self.addCleanup(self.srv.shutdown)
        saved = list(w._OPENER)
        w._OPENER[:] = []
        with mock.patch.object(urllib.request, "getproxies", lambda: {}):
            w._get_opener()                                   # vekil sunucusuz açıcı
        self.addCleanup(lambda: w._OPENER.__setitem__(slice(None), saved))
        w.clear_cache()
        self.addCleanup(w.clear_cache)

    def test_open_once_does_not_follow_redirects(self):
        code, hdrs, fp = w._open_once(self.base + "/r", w._headers(), 5)
        fp.close()
        self.assertEqual(code, 302)
        self.assertEqual(hdrs.get("location"), "/son")
        self.assertEqual([p for p, _ in self.seen], ["/r"])
        code, _h, fp = w._open_once(self.base + "/yok", w._headers(), 5)
        fp.close()
        self.assertEqual(code, 404)
        ua = self.seen[0][1].get("User-Agent")
        self.assertRegex(ua, r"^nexus-ai/[\w.\-]+ \(yerel asistan\)$")
        self.assertNotIn("Cookie", self.seen[0][1])

    def test_http_get_follows_checked_redirect_and_decodes(self):
        checked = []
        with mock.patch.object(w, "_check_url", lambda u: checked.append(u)):   # 127.0.0.1 normalde yasak
            page = w.fetch_text(self.base + "/r")
            page2 = w.fetch_text(self.base + "/son")                         # çerez geri gönderilmez
        self.assertEqual(checked, [self.base + "/r", self.base + "/son", self.base + "/son"])
        self.assertEqual(page.final_url, self.base + "/son")
        self.assertEqual(page.title, "Son")
        self.assertIn("Yerel sunucudan Türkçe metin geldi.", page.text)
        self.assertEqual(page2.text, page.text)
        self.assertFalse(any("Cookie" in h for _p, h in self.seen))

    def test_loopback_refused_without_bypass(self):
        with self.assertRaises(w.WebError) as cm:
            w.fetch_text(self.base + "/son")
        self.assertEqual(str(cm.exception), w.PRIVATE_MSG)
        self.assertEqual(self.seen, [])


# ---------------------------------------------------------------- canlı (isteğe bağlı)

@unittest.skipUnless(os.environ.get("NEXUS_LIVE_TESTS") == "1", "canlı ağ testleri için NEXUS_LIVE_TESTS=1")
class TestLive(unittest.TestCase):
    def test_live_wikipedia(self):
        w.clear_cache()
        r = w.wiki_summary("Fotosentez")
        self.assertIsNotNone(r)
        self.assertIn("Fotosentez", r.title)
        self.assertTrue(w.wiki_search("yapay zeka"))


if __name__ == "__main__":
    unittest.main()
