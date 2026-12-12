"""tests/test_kb_data_systems.py — nexus/kb/data_systems.py bilgi kartlarının testleri.

Çalıştırma: PYTHONUTF8=1 python -B -m unittest tests.test_kb_data_systems -v
Biçim, benzersizlik, anahtar eşleşmesi (kelime sınırlı regex), Türkçe gövde ve sıralama
(answer.py'deki puanlama mantığının kopyası) denetlenir. Ağ, dosya yazma yok.
"""

from __future__ import annotations

import re
import unittest
from typing import List, Sequence, Tuple

from nexus.kb import data_systems as DS
from nexus.kb import validate_card
from nexus.langs import LANG_KEYS
from nexus.textutil import fold, norm, tokens, tr_lower

MODULE = "data_systems"

# answer.py içindeki sabit (eski) KB konuları — çakışmamalı.
LEGACY_TOPICS = {
    "algoritma", "arac", "bash", "beslenme", "borsa", "c", "ceviri", "cmd", "cografya", "cpp",
    "csharp", "deprem", "docker", "duygular", "ekler", "fizik", "git", "go", "guvenlik",
    "hata ayiklama", "hava", "hayvanlar", "hukuk", "java", "javascript", "kelime sayisi",
    "kimlik", "kotlin", "matematik", "matematik islem", "motivasyon", "nesne yonelimli",
    "noktalama", "ogrenme", "para", "performans", "php", "powershell", "python", "ram", "regex",
    "rust", "saglik", "sinir", "spor", "sql", "tamir", "tarih", "test", "typescript",
    "unlu uyumu", "uyku", "yapay zeka", "yazma", "yemek", "yetenek", "zaman",
}

# Spesifikasyonda istenen konular -> kart kimliği.
REQUIRED = {
    "ilişkisel veritabanı": "iliskisel veritabani",
    "normalizasyon": "normalizasyon",
    "transaction/ACID": "transaction acid",
    "NoSQL": "nosql veritabanlari",
    "MongoDB": "mongodb",
    "Redis": "redis",
    "ORM": "orm",
    "migration": "veritabani migration",
    "PostgreSQL vs MySQL vs SQLite": "postgresql mysql sqlite",
    "CAP teoremi": "cap teoremi",
    "sharding/replikasyon": "sharding replikasyon",
    "Linux temelleri": "linux temelleri",
    "dosya izinleri": "dosya izinleri",
    "TCP vs UDP": "tcp udp",
    "IP/alt ağ": "ip alt ag",
    "DNS": "dns",
    "SSH": "ssh",
    "Kubernetes": "kubernetes",
    "Nginx/ters vekil": "nginx ters vekil",
    "bulut (IaaS/PaaS/SaaS)": "bulut bilisim",
    "serverless": "serverless",
    "sanal makine vs konteyner": "sanal makine konteyner",
    "ortam değişkenleri": "ortam degiskenleri",
    "Makefile/CMake": "makefile cmake",
    "paket yöneticileri": "paket yoneticileri",
    "load balancer": "yuk dengeleyici",
    "API rate limiting": "rate limiting",
    "yedekleme stratejisi": "yedekleme stratejisi",
}

# Tek başına anahtar olursa alakasız soruları kaçıracak kadar genel kelimeler.
GENERIC = {
    "liste", "test", "kod", "hata", "veri", "ag", "port", "bulut", "sunucu", "dosya", "ip",
    "cap", "yedek", "izin", "sistem", "servis", "model", "tablo", "anahtar", "islem", "index",
    "veritabani", "container", "konteyner", "shell", "lambda", "replikasyon", "sanal ortam",
    "proxy", "cache", "onbellek", "network", "internet", "guvenlik", "sifre",
}

# Gerçekçi sorular -> beklenen kart (Türkçe karakterli, ekli, kesme işaretli).
QUESTIONS: Sequence[Tuple[str, str]] = (
    ("İlişkisel veritabanı nedir?", "iliskisel veritabani"),
    ("Primary key ile foreign key arasındaki fark ne?", "birincil yabanci anahtar"),
    ("Yabancı anahtar ne işe yarar?", "birincil yabanci anahtar"),
    ("Normalizasyon nedir, 3NF ne demek?", "normalizasyon"),
    ("ACID nedir?", "transaction acid"),
    ("Transaction'da rollback nasıl çalışır?", "transaction acid"),
    ("NoSQL ne zaman kullanılır?", "nosql veritabanlari"),
    ("MongoDB nedir?", "mongodb"),
    ("Redis'i önbellek olarak nasıl kullanırım?", "redis"),
    ("ORM'deki N+1 sorgu problemi nedir?", "orm"),
    ("Veritabanı migration nasıl yapılır?", "veritabani migration"),
    ("PostgreSQL mi MySQL mi SQLite mı kullanmalıyım?", "postgresql mysql sqlite"),
    ("CAP teoremi ne anlatır?", "cap teoremi"),
    ("Sharding nedir?", "sharding replikasyon"),
    ("Read replica ne işe yarar?", "sharding replikasyon"),
    ("Veritabanı indeksi nasıl çalışır?", "veritabani indeksi"),
    ("Bağlantı havuzu nedir?", "baglanti havuzu"),
    ("ETL süreci ve veri ambarı nedir?", "veri ambari etl"),
    ("Elasticsearch nedir?", "tam metin arama"),
    ("Linux nedir?", "linux temelleri"),
    ("systemctl ile servis nasıl başlatılır?", "systemd servisleri"),
    ("Linux dosya izinleri nasıl çalışır?", "dosya izinleri"),
    ("chmod 755 ne demek?", "dosya izinleri"),
    ("FAT32 ile exFAT farkı ne?", "dosya sistemleri"),
    ("RAID 5 nedir?", "raid"),
    ("TCP ile UDP arasındaki fark nedir?", "tcp udp"),
    ("OSI modeli katmanları nelerdir?", "osi modeli"),
    ("TCP/IP modeli nedir?", "osi modeli"),
    ("Alt ağ maskesi nedir?", "ip alt ag"),
    ("IP adresi nedir?", "ip alt ag"),
    ("localhost ne demek?", "port soket"),
    ("DNS nedir?", "dns"),
    ("DHCP nasıl çalışır?", "dhcp"),
    ("Modemde port yönlendirme nasıl yapılır?", "nat port yonlendirme"),
    ("CGNAT arkasındayım, ne yapmalıyım?", "nat port yonlendirme"),
    ("VPN güvenli mi?", "vpn"),
    ("İnternet bağlantısı sorunu var, ping atıyorum cevap yok", "ag sorun giderme"),
    ("SSH anahtarı nasıl oluşturulur?", "ssh"),
    ("Kubernetes nedir?", "kubernetes"),
    ("Nginx ile reverse proxy nasıl kurulur?", "nginx ters vekil"),
    ("CDN nedir?", "cdn"),
    ("Load balancer ne işe yarar?", "yuk dengeleyici"),
    ("API rate limiting nasıl yapılır?", "rate limiting"),
    ("IaaS, PaaS ve SaaS farkı nedir?", "bulut bilisim"),
    ("Serverless nedir?", "serverless"),
    ("AWS Lambda cold start nedir?", "serverless"),
    ("Sanal makine ile konteyner farkı ne?", "sanal makine konteyner"),
    ("Docker ile sanal makine arasındaki fark", "sanal makine konteyner"),
    ("Terraform nedir?", "kod olarak altyapi"),
    ("Ortam değişkeni nasıl ayarlanır?", "ortam degiskenleri"),
    ("Makefile nasıl yazılır?", "makefile cmake"),
    ("CMake nedir?", "makefile cmake"),
    ("Paket yöneticisi nedir?", "paket yoneticileri"),
    ("Yedekleme stratejisi nasıl olmalı?", "yedekleme stratejisi"),
    ("3-2-1 kuralı nedir?", "yedekleme stratejisi"),
)

# Bu modülün hiçbir anahtarına takılmaması gereken mesajlar.
NEGATIVES: Sequence[str] = (
    "Merhaba, nasılsın?",
    "Bugün hava nasıl?",
    "DNA replikasyonu nedir?",
    "Bulutlar neden yağmur yağdırır?",
    "Dairenin çapı 10 cm ise alanı kaç?",
    "Sanal ortamda zorbalıkla nasıl başa çıkılır?",
    "İp atlamak kaç kalori yakar?",
    "Python'da lambda fonksiyonu nasıl yazılır?",
    "Hash tablosu nedir?",
    "Merge sort nasıl çalışır?",
    "React nedir?",
    "12*(3+4)",
    "Film öner",
    "Ankara'nın nüfusu kaç?",
    "Liman şehirleri hangileri?",
    "Normal bir gün nasıl geçer?",
    "Kalp ritmi normal mi?",
    "Gemide konteyner taşımacılığı nasıl yapılır?",
    "Yük treni kaç vagon çeker?",
    "Yedek parça nereden alınır?",
    "Sunucu nedir?",
    "Dosya nasıl silinir?",
    "Bu kodda hata var mı?",
    "Kedim mamasını yemiyor",
)

# Düzyazıda görülmemesi gereken ASCII'leştirilmiş Türkçe kelimeler.
ASCII_TURKISH = {
    "icin", "degil", "cunku", "kullanici", "baglanti", "ozel", "yazilim", "guvenlik", "islem",
    "ornek", "sifre", "onbellek", "dagitim", "cozum", "veritabani", "degisken", "dosyasi",
    "gorur", "oldugu", "ag", "yonetici", "cok", "gore", "boyle",
}

_FENCE = re.compile(r"```")
_BLOCK_START = re.compile(r"(?:[-*] |\d+\. |\|)")


def _cards() -> List[tuple]:
    return list(DS.CARDS)


def _key_hits(q_folded: str, keys: Sequence[str]) -> List[str]:
    """answer._entry_score ile aynı kelime sınırı kuralı."""
    q = " " + q_folded + " "
    return [k for k in keys
            if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", q)]


def _score(question: str, topic: str, keys: Sequence[str], body: str) -> float:
    """answer._entry_score kopyası: anahtar eşleşmesi + gövde kelime örtüşmesi."""
    qt = tokens(question)
    s = sum(3.0 + len(k.split()) * 1.5 for k in _key_hits(" ".join(qt), keys))
    body_tokens = set(tokens(body)) | set(tokens(topic))
    return s + len(body_tokens & set(qt)) * 0.6


def _konu(question: str) -> str:
    """answer._route'taki "X nedir" kalıbının konu kısmı (yoksa boş)."""
    m = re.search(r"(.+?)\s+(nedir|ne demek|ne anlama gelir|kimdir)\s*\??$", norm(question))
    return m.group(1).strip() if m else ""


def _ranking(question: str, pool: Sequence[tuple]) -> List[Tuple[float, str]]:
    scored = [(_score(question, c[0], c[2], c[3]), c[0]) for c in pool]
    scored.sort(key=lambda x: -x[0])
    return scored


def _strip_code(body: str) -> str:
    body = re.sub(r"```.*?```", " ", body, flags=re.S)
    return re.sub(r"`[^`]*`", " ", body)


class FormatTests(unittest.TestCase):

    def test_count_and_validate(self):
        cards = _cards()
        self.assertGreaterEqual(len(cards), 26)
        for card in cards:
            self.assertEqual(validate_card(card, MODULE), [], card[0] if card else card)

    def test_keys_count_and_fold_form(self):
        for topic, _title, keys, _body in _cards():
            self.assertTrue(3 <= len(keys) <= 8, f"{topic}: {len(keys)} anahtar")
            for k in keys:
                self.assertEqual(fold(k), k, f"{topic}: '{k}' fold() biçiminde değil")

    def test_unique_ids_and_keys(self):
        ids = [c[0] for c in _cards()]
        self.assertEqual(len(ids), len(set(ids)), "tekrarlanan konu kimliği")
        seen = {}
        for topic, _t, keys, _b in _cards():
            for k in keys:
                self.assertNotIn(k, seen, f"'{k}' hem {seen.get(k)} hem {topic} kartında")
                seen[k] = topic

    def test_ids_do_not_collide_with_legacy_or_languages(self):
        for topic, *_ in _cards():
            self.assertNotIn(topic, LEGACY_TOPICS)
            self.assertNotIn(topic, LANG_KEYS)

    def test_required_coverage(self):
        ids = {c[0] for c in _cards()}
        missing = [name for name, tid in REQUIRED.items() if tid not in ids]
        self.assertEqual(missing, [])

    def test_no_generic_single_keys(self):
        for topic, _t, keys, _b in _cards():
            for k in keys:
                self.assertNotIn(k, GENERIC, f"{topic}: '{k}' fazla genel")
                self.assertGreaterEqual(len(k), 3, f"{topic}: '{k}' çok kısa")

    def test_titles(self):
        for topic, title, _k, _b in _cards():
            self.assertEqual(title, title.strip())
            self.assertLessEqual(len(title), 80, topic)
            self.assertNotEqual(title, topic, f"{topic}: başlık kimlikle aynı olmamalı")


class BodyTests(unittest.TestCase):

    def test_bodies_are_turkish(self):
        tr = set("çğıöşüÇĞİÖŞÜ")
        for topic, _t, _k, body in _cards():
            n = sum(1 for ch in body if ch in tr)
            self.assertGreaterEqual(n, 10, f"{topic}: Türkçe karakter az ({n})")

    def test_no_ascii_folded_turkish_in_prose(self):
        for topic, title, _k, body in _cards():
            words = re.findall(r"\w+", tr_lower(_strip_code(body) + " " + title))
            bad = sorted(set(words) & ASCII_TURKISH)
            self.assertEqual(bad, [], f"{topic}: ASCII'leştirilmiş Türkçe: {bad}")

    def test_fenced_blocks(self):
        for topic, _t, _k, body in _cards():
            lines = body.split("\n")
            fences = [i for i, ln in enumerate(lines) if ln.startswith("```")]
            self.assertEqual(len(fences) % 2, 0, f"{topic}: kapanmamış kod bloğu")
            self.assertLessEqual(len(fences), 2, f"{topic}: en fazla bir kod bloğu")
            if fences:
                start, end = fences
                self.assertRegex(lines[start], r"^```[a-z]+$", f"{topic}: dil etiketi yok")
                self.assertEqual(lines[end], "```")
                self.assertLessEqual(end - start - 1, 8, f"{topic}: kod bloğu 8 satırı aşıyor")
                self.assertGreater(end - start - 1, 0)

    def test_starts_with_prose(self):
        for topic, _t, _k, body in _cards():
            first = body.split("\n", 1)[0]
            self.assertFalse(_BLOCK_START.match(first) or first.startswith(("```", "#")),
                             f"{topic}: gövde düz cümleyle başlamalı")
            self.assertGreater(len(first), 40, topic)

    def test_paragraphs_are_single_lines(self):
        """Web arayüzü her satır sonunu <br> yapar; paragraf içinde satır kırılmamalı."""
        for topic, _t, _k, body in _cards():
            in_code = False
            prev = ""
            for ln in body.split("\n"):
                if ln.startswith("```"):
                    in_code = not in_code
                    prev = ""
                    continue
                if in_code:
                    continue
                if ln and prev and not prev.startswith("|") and not _BLOCK_START.match(ln):
                    self.fail(f"{topic}: bölünmüş paragraf satırı: {ln[:50]!r}")
                prev = ln

    def test_tables_are_separated(self):
        for topic, _t, _k, body in _cards():
            lines = body.split("\n")
            for i, ln in enumerate(lines):
                if not ln.startswith("|"):
                    continue
                if i > 0 and not lines[i - 1].startswith("|"):
                    self.assertEqual(lines[i - 1], "", f"{topic}: tablodan önce boş satır")
                if i + 1 < len(lines) and not lines[i + 1].startswith("|"):
                    self.assertEqual(lines[i + 1], "", f"{topic}: tablodan sonra boş satır")

    def test_whitespace(self):
        for topic, _t, _k, body in _cards():
            in_code = False
            for ln in body.split("\n"):
                if ln.startswith("```"):
                    in_code = not in_code
                self.assertEqual(ln, ln.rstrip(), f"{topic}: satır sonunda boşluk")
                if not in_code:
                    self.assertNotIn("\t", ln, f"{topic}: kod dışında TAB")

    def test_makefile_example_keeps_tabs(self):
        body = next(c[3] for c in _cards() if c[0] == "makefile cmake")
        self.assertIn("\n\t$(CC) -o app main.o util.o\n", body)


class HelperTests(unittest.TestCase):

    def test_reflow_helper(self):
        text = """
            Birinci paragraf
            devam ediyor.

            - madde bir
              devamı
            - madde iki

            ```make
            hedef: a
            \techo a
            ```
            **Son** satır
            da birleşir.

            | a | b |
            |---|---|
            """
        expected = ("Birinci paragraf devam ediyor.\n\n- madde bir devamı\n- madde iki\n\n"
                    "```make\nhedef: a\n\techo a\n```\n**Son** satır da birleşir.\n\n"
                    "| a | b |\n|---|---|")
        self.assertEqual(DS._b(text), expected)


class MatchingTests(unittest.TestCase):

    def test_every_key_found_in_constructed_question(self):
        cards = _cards()
        for topic, _t, keys, _b in cards:
            for k in keys:
                q = f"Bana {k} hakkında kısa bilgi verir misin?"
                self.assertIn(k, _key_hits(" ".join(tokens(q)), keys), f"{topic}: '{k}'")
                ranking = _ranking(q, cards)
                self.assertEqual(ranking[0][1], topic, f"'{k}' sorusu {ranking[:2]}")
                self.assertGreater(ranking[0][0], ranking[1][0], f"'{k}' sorusunda beraberlik")

    def test_realistic_questions(self):
        cards = _cards()
        by_id = {c[0]: c for c in cards}
        for q, want in QUESTIONS:
            self.assertIn(want, by_id, want)
            self.assertTrue(_key_hits(fold(q), by_id[want][2]), f"{q!r}: anahtar eşleşmedi")
            for query in (q, _konu(q)):
                if not query:
                    continue
                ranking = _ranking(query, cards)
                self.assertEqual(ranking[0][1], want, f"{query!r} -> {ranking[:2]}")
                self.assertGreater(ranking[0][0], ranking[1][0], f"{query!r}: beraberlik")

    def test_realistic_questions_beat_legacy_kb(self):
        try:
            from nexus import answer
            from nexus import kb
            kb_ids = {c[0] for c in kb.all_cards()} | {c[0] for c in _cards()}
            kb_bodies = {c[3] for c in kb.all_cards()} | {c[3] for c in _cards()}
            legacy = [(e.topic, None, tuple(e.keys), e.body) for e in answer.KB
                      if e.topic not in kb_ids and e.body not in kb_bodies]
        except Exception as exc:  # entegrasyon sırasında answer.py değişebilir
            self.skipTest(f"answer.KB okunamadı: {exc}")
        self.assertTrue(legacy)
        by_id = {c[0]: c for c in _cards()}
        for q, want in QUESTIONS:
            c = by_id[want]
            for query in (q, _konu(q)):
                if not query:
                    continue
                mine = _score(query, c[0], c[2], c[3])
                best = max(legacy, key=lambda e: _score(query, e[0], e[2], e[3]))
                other = _score(query, best[0], best[2], best[3])
                self.assertGreater(mine, other, f"{query!r}: eski '{best[0]}' kartı kazanıyor")

    def test_no_key_overlap_with_legacy_kb(self):
        try:
            from nexus import answer
            legacy_keys = {k for e in answer.KB if e.topic in LEGACY_TOPICS for k in e.keys}
        except Exception as exc:
            self.skipTest(f"answer.KB okunamadı: {exc}")
        for topic, _t, keys, _b in _cards():
            self.assertEqual(sorted(set(keys) & legacy_keys), [], topic)

    def test_negative_messages_do_not_match(self):
        for msg in NEGATIVES:
            q = " ".join(tokens(msg))
            for topic, _t, keys, _b in _cards():
                self.assertEqual(_key_hits(q, keys), [], f"{msg!r} -> {topic}")


class LoaderTests(unittest.TestCase):

    def test_kb_loader_accepts_module(self):
        from nexus import kb
        mine = [p for p in kb.problems() if p.startswith(MODULE)]
        self.assertEqual(mine, [])
        loaded = {c[0] for c in kb.all_cards()}
        for topic, *_ in _cards():
            self.assertIn(topic, loaded)

    def test_module_is_pure_data(self):
        src_imports = [n for n in vars(DS) if n in ("answer", "codegen", "devtools")]
        self.assertEqual(src_imports, [])
        self.assertIsInstance(DS.CARDS, list)


if __name__ == "__main__":
    unittest.main()
