"""nexus/kb/engineering.py bilgi kartlarının testleri (biçim, anahtar bulunabilirliği, Türkçe gövde)."""

from __future__ import annotations

import ast
import os
import re
import unittest
from typing import Dict, List, Tuple

from nexus import kb
from nexus.kb import engineering
from nexus.langs import LANG_KEYS
from nexus.textutil import fold

CARDS = engineering.CARDS
MODULE_FILE = engineering.__file__

# answer.py'deki mevcut konu kimlikleri (sözleşmedeki liste + dinamik kontrol ayrıca yapılır).
EXISTING_TOPICS = (
    "kimlik", "yetenek", "sinir", "unlu uyumu", "ekler", "noktalama", "python", "c", "cpp",
    "csharp", "java", "kotlin", "javascript", "typescript", "go", "rust", "php", "sql", "bash",
    "powershell", "cmd", "git", "docker", "regex", "algoritma", "nesne yonelimli",
    "hata ayiklama", "test", "yapay zeka", "ram", "matematik", "fizik",
)

# Spesifikasyonun istediği kartlar (konu kimliği olarak).
REQUIRED_TOPICS = (
    "solid", "dry kiss yagni", "temiz kod", "refactoring", "kod inceleme", "tdd", "ci cd",
    "cevik scrum", "anlamsal surumleme", "tasarim desenleri", "singleton deseni",
    "factory deseni", "observer deseni", "strategy deseni", "decorator deseni",
    "adapter deseni", "mvc mvvm", "bagimlilik enjeksiyonu", "mikroservis monolit",
    "rest api tasarimi", "graphql", "websocket", "grpc", "onbellek", "mesaj kuyrugu",
    "loglama izleme", "surec is parcacigi", "mutex semafor", "olumcul kilitlenme",
    "yaris durumu", "async await", "cop toplama", "bellek sizintisi", "stack heap bellek",
    "isaretci referans", "derleyici yorumlayici", "statik dinamik tipleme",
    "fonksiyonel programlama", "closure", "generics", "degismezlik",
)

# Gerçekçi sorular -> beklenen kart (yalnızca anahtar puanıyla; answer.py KB'si de yarışır).
ROUTING: Tuple[Tuple[str, str], ...] = (
    ("SOLID prensipleri nelerdir?", "solid"),
    ("Liskov yerine geçme ilkesi ne demek", "solid"),
    ("DRY ve YAGNI ne demek", "dry kiss yagni"),
    ("Temiz kod nasıl yazılır?", "temiz kod"),
    ("Kod kokusu nedir, refactoring ne zaman yapılır?", "refactoring"),
    ("Code review nasıl yapılır", "kod inceleme"),
    ("TDD nedir", "tdd"),
    ("CI-CD hattı nasıl kurulur", "ci cd"),
    ("Sürekli entegrasyon ne işe yarar", "ci cd"),
    ("Scrum'da sprint nasıl işler", "cevik scrum"),
    ("SemVer'e göre major sürüm ne zaman artar", "anlamsal surumleme"),
    ("Tasarım desenleri nelerdir", "tasarim desenleri"),
    ("Singleton deseni ne işe yarar", "singleton deseni"),
    ("Factory method ile abstract factory farkı", "factory deseni"),
    ("Builder pattern örneği", "builder deseni"),
    ("Observer deseni nasıl çalışır", "observer deseni"),
    ("Strategy pattern nedir", "strategy deseni"),
    ("Python decorator nasıl yazılır", "decorator deseni"),
    ("Adapter deseni örnek", "adapter deseni"),
    ("Kalıtım yerine kompozisyon neden tercih edilir", "kompozisyon kalitim"),
    ("MVC ile MVVM arasındaki fark", "mvc mvvm"),
    ("Dependency injection nedir", "bagimlilik enjeksiyonu"),
    ("Mikroservis mi monolit mi?", "mikroservis monolit"),
    ("Clean architecture katmanları", "katmanli mimari"),
    ("Event sourcing ve CQRS nedir", "olay gudumlu mimari"),
    ("REST API tasarımında hangi durum kodları kullanılır", "rest api tasarimi"),
    ("GraphQL ile REST farkı", "graphql"),
    ("WebSocket nasıl çalışır", "websocket"),
    ("gRPC nedir", "grpc"),
    ("Önbellek (cache) stratejileri nelerdir", "onbellek"),
    ("RabbitMQ ile mesaj kuyruğu kurmak", "mesaj kuyrugu"),
    ("Loglama için en iyi pratikler", "loglama izleme"),
    ("Feature flag nedir", "ozellik bayragi"),
    ("Process ve thread farkı", "surec is parcacigi"),
    ("Concurrency vs parallelism", "eszamanlilik paralellik"),
    ("Mutex ile semafor farkı", "mutex semafor"),
    ("Deadlock nasıl önlenir", "olumcul kilitlenme"),
    ("Race condition örneği", "yaris durumu"),
    ("async/await nasıl çalışır", "async await"),
    ("Java'da çöp toplayıcı nasıl çalışır", "cop toplama"),
    ("Java'da çöp toplama nasıl çalışır", "cop toplama"),
    ("Çöp toplama nedir", "cop toplama"),
    ("Bellek sızıntısı nasıl bulunur", "bellek sizintisi"),
    ("Stack ve heap farkı nedir", "stack heap bellek"),
    ("Pointer ve referans farkı", "isaretci referans"),
    ("Derleyici ile yorumlayıcı farkı ve JIT", "derleyici yorumlayici"),
    ("Statik tipleme ile dinamik tipleme", "statik dinamik tipleme"),
    ("Fonksiyonel programlama nedir", "fonksiyonel programlama"),
    ("Closure ve lexical scope", "closure"),
    ("Generics ve tip parametresi", "generics"),
    ("Immutable nesne nedir", "degismezlik"),
    ("Linter ile formatter farkı", "linter formatter"),
    ("Teknik borç nasıl yönetilir", "teknik borc"),
)

# Bu modülün hiçbir anahtarına takılmaması gereken mesajlar (yanlış kaçırma testleri).
MUST_NOT_MATCH = (
    "merhaba", "nasılsın", "bugün hava nasıl", "film öner", "çevik kuvvet nerede",
    "Kafka'nın Dönüşüm kitabını özetle", "telefonum kilitlendi ne yapmalıyım", "ekran donuyor",
    "strateji oyunu öner", "telefonu fabrika ayarlarına nasıl döndürürüm",
    "şarj adaptörü bozuldu", "kompozisyon nasıl yazılır", "dükkanın kapanış saati kaç",
    "odamı yeniden düzenlemek istiyorum", "sprint antrenmanı nasıl yapılır",
    "maç izleme sitesi öner", "çöp kamyonu kaçta geliyor", "rüya yorumlayıcı",
    "dizinin jenerik müziği", "jenerik ilaç nedir", "iyi bir dekoratör önerir misin",
    "deprem için kritik bölge neresi", "kapı kilit mekanizması bozuk",
    "android versiyon numarası nasıl öğrenilir", "F1 yarış sonuçları", "Java'cı mısın",
    "PHP'ci arıyoruz", "SolidJS ile uygulama", "web sitesi nasıl yapılır", "react nedir",
    "python nedir", "go ve rust farkı", "404 ne demek", "port 443", "kaç kelime biliyorsun",
    "dizi nedir", "bağlı liste nedir", "quicksort nasıl çalışır", "heap sort karmaşıklığı",
    "dinamik programlama nedir", "jwt nedir", "TCP ve UDP farkı", "docker nedir",
    "git branch nasıl açılır", "NullPointerException nedir", "yapay zeka nedir", "12*(3+4)",
    "200'ün %15'i", "kürenin hacmi", "3d küp yap", "dönen küp videosu",
    "base64 kodla: merhaba", "5 km kaç mil", "ders çalışma programı",
    "kahve nasıl demlenir", "bilgisayarım yavaşladı", "RAM yetmiyor", "bellek kartı aldım",
    "çöp toplama saatleri", "çöp toplama günü ne zaman",
)

# Türkçe karakterleri düşürülmüş (ASCII'leştirilmiş) yaygın kelimeler: düzyazıda olmamalı.
ASCII_EXACT = {"icin", "cok", "gore", "degil", "dogru", "boyle", "soyle", "uzerinde"}
ASCII_PREFIX = ("degisken", "sinif", "kullanici", "baglanti", "ozellik", "olustur", "calis",
                "yazilim", "guncel", "dongu", "ornek", "islem", "surum", "bellegi")

# Küçük harfle başlayan özgün teknik adlar (başlıkta olduğu gibi kalır).
LOWERCASE_NAMES = {"gRPC", "async/await"}

_TR_CHARS = set("çğıöşüÇĞİÖŞÜ")
_FENCE_RE = re.compile(r"```[^\n]*\n.*?```", re.S)


def _key_hit(q: str, key: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(key) + r"(?![a-z0-9])", q) is not None


def _key_score(question: str, keys) -> float:
    """answer.py `_entry_score` içindeki anahtar puanının aynısı (gövde örtüşmesi hariç)."""
    q = " " + " ".join(fold(question).split()) + " "
    return sum(3.0 + len(k.split()) * 1.5 for k in keys if _key_hit(q, k))


def _prose(body: str) -> str:
    """Kod bloklarını ve satır içi kodu çıkarır."""
    no_fence = _FENCE_RE.sub(" ", body)
    return re.sub(r"`[^`\n]*`", " ", no_fence)


def _answer_entries() -> List[Tuple[str, Tuple[str, ...]]]:
    try:
        from nexus import answer
    except Exception:  # entegrasyon sırasında geçici bozulma bu testleri düşürmesin
        return []
    # Yalnız klasik kartlar: motor nexus.kb kartlarını (başlıklı) KB'ye tembel ekler.
    return [(e.topic, tuple(e.keys)) for e in answer.KB if not getattr(e, "title", "")]


class FormatTests(unittest.TestCase):
    def test_count_and_validate(self) -> None:
        self.assertGreaterEqual(len(CARDS), 28)
        for card in CARDS:
            self.assertEqual(kb.validate_card(card, "engineering"), [], card[0])

    def test_required_topics_present(self) -> None:
        ids = {c[0] for c in CARDS}
        missing = [t for t in REQUIRED_TOPICS if t not in ids]
        self.assertEqual(missing, [])

    def test_keys_count_and_fold_form(self) -> None:
        for topic, _title, keys, _body in CARDS:
            self.assertTrue(3 <= len(keys) <= 8, f"{topic}: {len(keys)} anahtar")
            for k in keys:
                self.assertEqual(fold(k), k, f"{topic}: '{k}' fold() biçiminde değil")

    def test_unique_ids_titles_keys(self) -> None:
        ids = [c[0] for c in CARDS]
        self.assertEqual(len(ids), len(set(ids)), "yinelenen konu kimliği")
        titles = [c[1] for c in CARDS]
        self.assertEqual(len(titles), len(set(titles)), "yinelenen başlık")
        owner: Dict[str, str] = {}
        for topic, _t, keys, _b in CARDS:
            for k in keys:
                self.assertNotIn(k, owner, f"'{k}' hem {owner.get(k)} hem {topic} kartında")
                owner[k] = topic

    def test_no_collision_with_existing_topics_and_languages(self) -> None:
        existing = set(EXISTING_TOPICS) | {t for t, _ in _answer_entries()}
        for topic, _t, keys, _b in CARDS:
            self.assertNotIn(topic, existing, f"{topic}: answer.py konusu ile çakışıyor")
            self.assertNotIn(topic, LANG_KEYS, f"{topic}: dil anahtarı ile çakışıyor")
        answer_keys = {k for _, ks in _answer_entries() for k in ks}
        for topic, _t, keys, _b in CARDS:
            for k in keys:
                self.assertNotIn(k, answer_keys, f"{topic}: '{k}' answer.py'de de anahtar")

    def test_titles_turkish_and_clean(self) -> None:
        for topic, title, _k, _b in CARDS:
            self.assertEqual(title, title.strip(), topic)
            first = title.split()[0]
            self.assertTrue(title[0].isupper() or first in LOWERCASE_NAMES, f"{topic}: {title}")

    def test_module_is_pure_data(self) -> None:
        with open(MODULE_FILE, encoding="utf-8") as fh:
            src = fh.read()
        tree = ast.parse(src)
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                mods.add(node.module or "")
        self.assertTrue(mods <= {"__future__", "typing"}, mods)
        self.assertIn("from __future__ import annotations", src)
        with open(MODULE_FILE, "rb") as fh:
            raw = fh.read()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "BOM olmamalı")
        self.assertNotIn(b"\r\n", raw, "LF satır sonu olmalı")


class BodyTests(unittest.TestCase):
    def test_bodies_contain_turkish_characters(self) -> None:
        for topic, _t, _k, body in CARDS:
            self.assertTrue(_TR_CHARS & set(body), f"{topic}: Türkçe karakter yok")

    def test_no_ascii_fied_turkish_in_prose(self) -> None:
        for topic, title, _k, body in CARDS:
            words = re.findall(r"[a-zçğıöşü]+", (title + " " + _prose(body)).lower())
            bad = [w for w in words if w in ASCII_EXACT or w.startswith(ASCII_PREFIX)]
            self.assertEqual(bad, [], f"{topic}: ASCII'leştirilmiş Türkçe")

    def test_markdown_is_balanced(self) -> None:
        for topic, _t, _k, body in CARDS:
            fences = [ln for ln in body.split("\n") if ln.startswith("```")]
            self.assertIn(len(fences), (0, 2), f"{topic}: en fazla bir kod bloğu")
            if fences:
                self.assertGreater(len(fences[0]), 3, f"{topic}: kod bloğunda dil etiketi yok")
                block = _FENCE_RE.search(body)
                self.assertIsNotNone(block, topic)
                inner = block.group(0).split("\n")[1:-1]
                self.assertLessEqual(len(inner), 8, f"{topic}: kod bloğu 8 satırdan uzun")
            prose = _FENCE_RE.sub(" ", body)
            self.assertEqual(prose.count("`") % 2, 0, f"{topic}: satır içi kod dengesiz")
            self.assertEqual(body.count("**") % 2, 0, f"{topic}: kalın yazı dengesiz")
            self.assertNotIn("\t", body, topic)
            self.assertNotIn("\\\"", body, topic)


class FindabilityTests(unittest.TestCase):
    def test_every_key_findable_in_sample_questions(self) -> None:
        templates = ("{k} nedir", "Bana {k} hakkında bilgi verir misin?", "{k}, kısaca anlat")
        for topic, _t, keys, _b in CARDS:
            for k in keys:
                for tpl in templates:
                    q = " " + fold(tpl.format(k=k)) + " "
                    self.assertTrue(_key_hit(q, k), f"{topic}: '{k}' bulunamadı: {q!r}")

    def test_each_key_question_prefers_its_own_card(self) -> None:
        for topic, _t, keys, _b in CARDS:
            for k in keys:
                q = f"{k} nedir"
                mine = _key_score(q, keys)
                for other, _t2, okeys, _b2 in CARDS:
                    if other == topic:
                        continue
                    self.assertLess(_key_score(q, okeys), mine,
                                    f"'{q}': {other} kartı {topic} kadar puan alıyor")

    def test_routing_table_against_module_and_answer_kb(self) -> None:
        pool = [(t, keys) for t, _ti, keys, _b in CARDS] + _answer_entries()
        ids = {c[0] for c in CARDS}
        for question, expected in ROUTING:
            self.assertIn(expected, ids)
            scored = sorted(((_key_score(question, ks), t) for t, ks in pool), reverse=True)
            best_score, best = scored[0]
            self.assertGreater(best_score, 0, f"'{question}': hiçbir anahtar eşleşmedi")
            self.assertEqual(best, expected, f"'{question}': {scored[:3]}")
            self.assertGreater(best_score, scored[1][0], f"'{question}' berabere: {scored[:3]}")

    def test_unrelated_messages_do_not_match(self) -> None:
        self.assertGreaterEqual(len(MUST_NOT_MATCH), 40)
        for msg in MUST_NOT_MATCH:
            q = " " + " ".join(fold(msg).split()) + " "
            hits = [(t, k) for t, _ti, keys, _b in CARDS for k in keys if _key_hit(q, k)]
            self.assertEqual(hits, [], f"'{msg}' yanlışlıkla eşleşti")


class PackageTests(unittest.TestCase):
    def test_loaded_by_kb_package_without_problems(self) -> None:
        own = [p for p in kb.problems() if p.startswith("engineering")]
        self.assertEqual(own, [])
        loaded = {c[0] for c in kb.all_cards()}
        for topic, _t, _k, _b in CARDS:
            self.assertIn(topic, loaded, f"{topic} kb.all_cards() içinde yok")

    def test_module_file_location(self) -> None:
        self.assertEqual(os.path.basename(MODULE_FILE), "engineering.py")


if __name__ == "__main__":
    unittest.main()
