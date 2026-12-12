"""tests/test_kb_web.py — nexus/kb/web.py bilgi kartlarının testleri.

Biçim, kapsam, anahtar benzersizliği, Türkçe gövde ve (answer.py'deki puanlamanın
kopyasıyla) yönlendirme: her anahtar kendi kartına gider, ilgisiz sorular kaçırılmaz.
"""

from __future__ import annotations

import ast
import re
import unittest
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from nexus import kb
from nexus.kb import web
from nexus.textutil import fold, tokens

ROOT = Path(__file__).resolve().parents[1]
MODULE_FILE = ROOT / "nexus" / "kb" / "web.py"
TEST_FILE = Path(__file__).resolve()

# Şartnamede istenen konular (konu kimlikleri).
REQUIRED_TOPICS = (
    "html", "css", "flexbox", "css grid", "responsive tasarim", "dom", "http",
    "http metotlari", "https tls", "cerez oturum", "jwt", "cors", "xss", "csrf",
    "sql injection", "react", "vue", "angular", "svelte", "nodejs express", "nextjs",
    "django", "flask", "fastapi", "spring boot", "laravel", "aspnet core",
    "tailwind bootstrap", "spa ssr", "web erisilebilirligi", "seo", "web storage",
    "fetch ajax",
)

# answer.py'deki özgün 57 kartın konu kimlikleri (çakışma ve yönlendirme testi için).
CLASSIC_TOPICS = frozenset((
    "kimlik", "yetenek", "sinir", "unlu uyumu", "ekler", "noktalama", "python", "c", "cpp",
    "csharp", "java", "kotlin", "javascript", "typescript", "go", "rust", "php", "sql",
    "bash", "powershell", "cmd", "git", "docker", "regex", "algoritma", "nesne yonelimli",
    "hata ayiklama", "test", "yapay zeka", "ram", "matematik", "fizik", "saglik",
    "beslenme", "uyku", "spor", "para", "zaman", "ogrenme", "yazma", "ceviri", "tarih",
    "cografya", "hukuk", "guvenlik", "yemek", "tamir", "arac", "hava", "matematik islem",
    "performans", "motivasyon", "borsa", "hayvanlar", "duygular", "deprem", "kelime sayisi",
))

# Tek kelimelik anahtar olarak fazla genel (ilgisiz soruları kaçırır).
OVERGENERIC = frozenset((
    "liste", "test", "kod", "hata", "site", "web", "sayfa", "oturum", "cerez", "fetch",
    "spa", "next", "express", "grid", "aria", "sunucu", "guvenlik", "internet", "uygulama",
    "program", "veri", "dosya", "api", "framework", "stack", "token", "sertifika",
    "tasarim", "on", "yuz", "arka", "isleme", "render", "storage",
))

# ASCII'ye indirgenmiş Türkçe (düzyazıda yasak; kod blokları hariç).
ASCII_TURKISH = frozenset((
    "icin", "degil", "cok", "ornek", "ornegin", "kullanici", "kullanicinin", "guvenli",
    "guvenlik", "baglanti", "islem", "olustur", "calisir", "calistir", "dogru", "yanlis",
    "gore", "sifre", "istegi", "gonder", "gonderir", "dosyasi", "ozellik", "boyle",
))

TR_CHARS = set("çğıöşüÇĞİÖŞÜ")

Scored = Tuple[float, str, bool]          # (puan, konu, bizim kart mı)
Entry = Tuple[str, Tuple[str, ...], str]  # (konu, anahtarlar, gövde)


def _key_pattern(k: str) -> "re.Pattern[str]":
    return re.compile(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])")


class _Indexed:
    """Puanlama için önceden derlenmiş kart (desenler + gövde/konu token kümesi)."""

    def __init__(self, entry: Entry, mine: bool) -> None:
        topic, keys, body = entry
        self.topic = topic
        self.mine = mine
        self.keys = [(_key_pattern(k), 3.0 + len(k.split()) * 1.5) for k in keys]
        self.body_tokens = frozenset(tokens(body)) | frozenset(tokens(topic))

    def score(self, q_tokens: Sequence[str]) -> float:
        """answer._entry_score ile aynı formül: anahtar eşleşmesi + gövde örtüşmesi."""
        q = " " + " ".join(q_tokens) + " "
        s = sum(w for pat, w in self.keys if pat.search(q))
        return s + len(self.body_tokens & set(q_tokens)) * 0.6


def _classic_entries() -> List[Entry]:
    """answer.py'deki özgün kartlar; içe aktarılamazsa boş liste."""
    try:
        from nexus import answer
    except Exception:  # entegrasyon sırasında bozuksa yönlendirme yalnız kendi kartlarla
        return []
    out: List[Entry] = []
    for e in getattr(answer, "KB", []):
        topic = getattr(e, "topic", None)
        if topic in CLASSIC_TOPICS:
            out.append((topic, tuple(getattr(e, "keys", ())), str(getattr(e, "body", ""))))
    return out


_CLASSIC = _classic_entries()
_MINE: List[Entry] = [(c[0], c[2], c[3]) for c in web.CARDS]
_MY_TOPICS = frozenset(c[0] for c in web.CARDS)
# Klasik KB önce, kartlarımız sonra (KB.extend sırası).
_POOL = [_Indexed(e, False) for e in _CLASSIC] + [_Indexed(e, True) for e in _MINE]


def _rank(question: str) -> List[Scored]:
    """answer.search gibi: eşik 2.0, puana göre kararlı sıralama."""
    qt = tokens(question)
    scored = [(e.score(qt), e.topic, e.mine) for e in _POOL]
    scored = [s for s in scored if s[0] >= 2.0]
    scored.sort(key=lambda s: -s[0])
    return scored


def _top(question: str) -> Optional[Scored]:
    r = _rank(question)
    return r[0] if r else None


def _strip_code(body: str) -> str:
    body = re.sub(r"```.*?```", " ", body, flags=re.S)
    return re.sub(r"`[^`]*`", " ", body)


# Doğal sorular (Türkçe karakter, ek, noktalama) → beklenen kart.
ROUTING = [
    ("HTML nedir?", "html"),
    ("index.html dosyası ne işe yarar?", "html"),
    ("CSS nedir, nasıl çalışır?", "css"),
    ("Box model nedir?", "css"),
    ("Flexbox ile ortalama nasıl yapılır?", "flexbox"),
    ("display: flex ne işe yarar", "flexbox"),
    ("CSS Grid nedir?", "css grid"),
    ("Responsive tasarım nasıl yapılır?", "responsive tasarim"),
    ("media query örneği verir misin", "responsive tasarim"),
    ("DOM nedir?", "dom"),
    ("querySelector ile getElementById farkı", "dom"),
    ("HTTP nedir?", "http"),
    ("HTTP/2 ile HTTP/1.1 farkı ne?", "http"),
    ("GET ve POST farkı nedir?", "http metotlari"),
    ("HTTP metotları nelerdir", "http metotlari"),
    ("HTTP durum kodları nelerdir?", "http durum kodu siniflari"),
    ("HTTPS nasıl çalışır?", "https tls"),
    ("SSL sertifikası nedir", "https tls"),
    ("Cookie nedir?", "cerez oturum"),
    ("Çerez politikası ne demek?", "cerez oturum"),
    ("Session yönetimi nasıl yapılır", "cerez oturum"),
    ("JWT nedir?", "jwt"),
    ("JSON Web Token nasıl doğrulanır?", "jwt"),
    ("CORS nedir?", "cors"),
    ("Same-origin policy nedir, preflight isteği neden gider?", "cors"),
    ("XSS saldırısı nedir?", "xss"),
    ("CSRF nedir?", "csrf"),
    ("CSRF token nasıl çalışır", "csrf"),
    ("SQL injection nedir?", "sql injection"),
    ("SQL enjeksiyonu nasıl önlenir?", "sql injection"),
    ("OWASP Top 10 nedir?", "web guvenligi owasp"),
    ("Web güvenliği için neler yapmalıyım", "web guvenligi owasp"),
    ("React nedir?", "react"),
    ("React'te useState ne işe yarar?", "react"),
    ("Vue.js nedir?", "vue"),
    ("Angular nedir?", "angular"),
    ("AngularJS ile Angular farkı", "angular"),
    ("Svelte nedir?", "svelte"),
    ("React mı Vue mu öğrenmeliyim?", "on yuz cerceve secimi"),
    ("Hangi frontend framework daha iyi?", "on yuz cerceve secimi"),
    ("jQuery nedir?", "jquery"),
    ("Node.js nedir?", "nodejs express"),
    ("Express.js ile API nasıl yazılır?", "nodejs express"),
    ("Next.js nedir?", "nextjs"),
    ("Django nedir?", "django"),
    ("Python Django ile site yapımı", "django"),
    ("Flask nedir?", "flask"),
    ("Django ile Flask farkı nedir?", "flask"),
    ("FastAPI nedir?", "fastapi"),
    ("Python FastAPI örneği", "fastapi"),
    ("Spring Boot nedir?", "spring boot"),
    ("Java Spring nedir", "spring boot"),
    ("Laravel nedir?", "laravel"),
    ("PHP Laravel öğrenmek istiyorum", "laravel"),
    ("ASP.NET Core nedir?", "aspnet core"),
    ("Blazor nedir", "aspnet core"),
    ("Frontend ve backend farkı nedir?", "on yuz arka uc"),
    ("Full stack geliştirici ne yapar?", "on yuz arka uc"),
    ("Tailwind CSS mi Bootstrap mı?", "tailwind bootstrap"),
    ("Bootstrap nedir", "tailwind bootstrap"),
    ("SPA vs SSR farkı nedir?", "spa ssr"),
    ("Server side rendering nedir", "spa ssr"),
    ("Web erişilebilirliği nedir?", "web erisilebilirligi"),
    ("WCAG kontrast oranı kaç olmalı", "web erisilebilirligi"),
    ("SEO nasıl yapılır?", "seo"),
    ("Core Web Vitals nedir?", "seo"),
    ("Site hızı nasıl artırılır?", "web performansi"),
    ("Web sitesi yavaş açılıyor ne yapmalıyım", "web performansi"),
    ("Tarayıcı nasıl çalışır?", "tarayici isleme"),
    ("Reflow nedir", "tarayici isleme"),
    ("localStorage ile sessionStorage farkı", "web storage"),
    ("fetch API nasıl kullanılır?", "fetch ajax"),
    ("AJAX nedir?", "fetch ajax"),
    ("JSON nedir?", "json veri bicimi"),
    ("PWA nedir?", "pwa"),
    ("Service worker ne işe yarar", "pwa"),
    ("WebAssembly nedir?", "webassembly"),
    ("Vite nedir?", "js paketleyici"),
    ("Webpack ile Vite farkı", "js paketleyici"),
    ("Hosting nedir?", "web yayinlama"),
    ("GitHub Pages ile site yayınlama", "web yayinlama"),
    ("Web sitesi nasıl yapılır?", "web sitesi yapimi"),
    ("Web geliştirme öğrenmek istiyorum", "web sitesi yapimi"),
]

# Bu kartlardan hiçbiri ilk sırada olmamalı (ilgisiz ya da başka kartın konusu).
NOT_MINE = [
    "merhaba", "nasılsın", "bugün hava nasıl", "film öner", "çerez tabağı nasıl hazırlanır",
    "otelde spa var mı", "c vitamini nedir", "next week ne demek", "DHL Express kargo takibi",
    "on yüz lira kaç eder", "kartın arka yüzü", "grid search nedir", "oturum açamıyorum",
    "liste nasıl sıralanır", "kurabiye tarifi", "ekran kartı sürücüsü güncelleme",
    "storage dolu ne yapmalıyım", "render alma süresi", "uygulama açılmıyor", "12*(3+4)",
]

# Mevcut motorun cevaplaması gerekenler: ilk sıra bu konu olmalı.
CLASSIC_OWNED = [
    ("python nedir", "python"),
    ("git fetch nedir", "git"),
    ("sql nedir", "sql"),
    ("javascript nedir", "javascript"),
    ("php nedir", "php"),
    ("java nedir", "java"),
    ("docker nedir", "docker"),
]


class FormatTests(unittest.TestCase):
    def test_count_and_required_coverage(self) -> None:
        self.assertGreaterEqual(len(web.CARDS), 25)
        missing = [t for t in REQUIRED_TOPICS if t not in _MY_TOPICS]
        self.assertEqual(missing, [], "eksik zorunlu kartlar")

    def test_validate_card(self) -> None:
        for card in web.CARDS:
            self.assertEqual(kb.validate_card(card, "web"), [], card[0])

    def test_kb_package_reports_no_problem_for_web(self) -> None:
        mine = [p for p in kb.problems() if p.split(":", 1)[0] == "web"]
        self.assertEqual(mine, [])
        loaded = {c[0] for c in kb.all_cards()}
        self.assertTrue(_MY_TOPICS <= loaded, sorted(_MY_TOPICS - loaded))

    def test_unique_topics_and_no_collision(self) -> None:
        topics = [c[0] for c in web.CARDS]
        self.assertEqual(len(topics), len(set(topics)), "yinelenen konu kimliği")
        from nexus.langs import LANG_KEYS
        clash = sorted(_MY_TOPICS & (set(CLASSIC_TOPICS) | set(LANG_KEYS)))
        self.assertEqual(clash, [], "answer.py konusu ya da dil anahtarıyla çakışma")

    def test_classic_topic_list_matches_answer(self) -> None:
        if not _CLASSIC:
            self.skipTest("nexus.answer içe aktarılamadı")
        self.assertEqual(len({e[0] for e in _CLASSIC}), len(CLASSIC_TOPICS))

    def test_keys_unique_and_fold_form(self) -> None:
        seen = {}
        for topic, _title, keys, _body in web.CARDS:
            self.assertTrue(3 <= len(keys) <= 8, f"{topic}: 3-8 anahtar olmalı")
            for k in keys:
                self.assertEqual(fold(k), k, f"{topic}: '{k}' fold() biçiminde değil")
                self.assertNotIn(k, seen, f"'{k}' hem {seen.get(k)} hem {topic} kartında")
                seen[k] = topic
                if " " not in k:
                    self.assertNotIn(k, OVERGENERIC, f"{topic}: '{k}' fazla genel")

    def test_titles(self) -> None:
        for topic, title, _keys, _body in web.CARDS:
            self.assertEqual(title, title.strip())
            self.assertNotEqual(title, topic, "başlık görünen Türkçe biçim olmalı")
            # marka yazımı küçük harfle başlayabilir (jQuery, fetch, localStorage)
            self.assertTrue(title[0].isupper() or title[0].isdigit()
                            or title.split()[0] in ("jQuery", "fetch", "localStorage"), title)


class BodyTests(unittest.TestCase):
    def test_body_length_and_turkish(self) -> None:
        for topic, _t, _k, body in web.CARDS:
            self.assertTrue(200 <= len(body) <= 1400, f"{topic}: {len(body)}")
            self.assertTrue(TR_CHARS & set(body), f"{topic}: Türkçe karakter yok")
            self.assertNotIn("\t", body)
            self.assertNotIn("\r", body)
            self.assertEqual(body, body.strip())

    def test_markdown_balanced_and_one_small_code_block(self) -> None:
        for topic, _t, _k, body in web.CARDS:
            fences = re.findall(r"^```(\w*)$", body, flags=re.M)
            self.assertEqual(len(fences) % 2, 0, f"{topic}: kapanmamış kod bloğu")
            blocks = re.findall(r"^```(\w+)\n(.*?)\n```$", body, flags=re.M | re.S)
            self.assertEqual(len(blocks) * 2, len(fences), f"{topic}: dil etiketsiz blok")
            self.assertLessEqual(len(blocks), 1, f"{topic}: en fazla bir kod bloğu")
            for _lang, code in blocks:
                self.assertLessEqual(len(code.splitlines()), 8, f"{topic}: blok > 8 satır")
            prose = re.sub(r"```.*?```", " ", body, flags=re.S)
            self.assertEqual(prose.count("`") % 2, 0, f"{topic}: tek kalmış ` işareti")
            self.assertEqual(prose.count("**") % 2, 0, f"{topic}: tek kalmış ** işareti")

    def test_no_ascii_folded_turkish_in_prose(self) -> None:
        for topic, title, _k, body in web.CARDS:
            words = set(re.findall(r"[a-zçğıöşü]+", _strip_code(body + " " + title).lower()))
            bad = sorted(words & ASCII_TURKISH)
            self.assertEqual(bad, [], f"{topic}: ASCII'leştirilmiş Türkçe")


class RoutingTests(unittest.TestCase):
    def test_every_key_found_in_constructed_questions(self) -> None:
        templates = ("{k} nedir?", "Bana {K} hakkında bilgi verir misin?",
                     "{K}'ı nasıl kullanırım?", "{k}, kısaca anlatır mısın")
        for topic, _t, keys, _b in web.CARDS:
            pat_keys = [(k, re.compile(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])"))
                        for k in keys]
            for k, pat in pat_keys:
                for tpl in templates:
                    q = tpl.format(k=k, K=k.upper())
                    self.assertRegex(fold(q), pat, f"{topic}: '{k}' bulunamadı: {q!r}")

    def test_every_key_routes_to_its_own_card(self) -> None:
        for topic, _t, keys, _b in web.CARDS:
            for k in keys:
                top = _top(f"{k} nedir?")
                self.assertIsNotNone(top, k)
                assert top is not None
                self.assertEqual(top[1], topic, f"'{k} nedir?' → {top[1]} ({top[0]:.1f})")

    def test_natural_questions(self) -> None:
        for question, expected in ROUTING:
            top = _top(question)
            got = top[1] if top else None
            self.assertEqual(got, expected, question)

    def test_every_card_has_a_natural_question(self) -> None:
        covered = {exp for _q, exp in ROUTING}
        self.assertEqual(sorted(_MY_TOPICS - covered), [])

    def test_unrelated_questions_not_hijacked(self) -> None:
        for question in NOT_MINE:
            top = _top(question)
            self.assertFalse(top is not None and top[2], f"{question!r} → {top}")

    def test_existing_engine_topics_keep_their_questions(self) -> None:
        if not _CLASSIC:
            self.skipTest("nexus.answer içe aktarılamadı")
        for question, expected in CLASSIC_OWNED:
            top = _top(question)
            self.assertIsNotNone(top, question)
            assert top is not None
            self.assertEqual(top[1], expected, question)


class SourceTests(unittest.TestCase):
    def test_python38_syntax(self) -> None:
        for path in (MODULE_FILE, TEST_FILE):
            src = path.read_text(encoding="utf-8")
            ast.parse(src, str(path), feature_version=(3, 8))
            self.assertNotIn("\r\n", src)
            self.assertFalse(src.startswith("﻿"), "BOM olmamalı")

    def test_pure_data_module(self) -> None:
        tree = ast.parse(MODULE_FILE.read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.add("." * node.level + (node.module or ""))
        self.assertEqual(names - {"__future__", "textwrap", "typing"}, set())


if __name__ == "__main__":
    unittest.main()
