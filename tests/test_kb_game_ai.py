"""nexus/kb/game_ai.py testleri: kart biçimi, anahtar eşleşmesi, yönlendirme, Türkçe gövde."""

from __future__ import annotations

import re
import unittest
from typing import Dict, List, Tuple

from nexus import kb
from nexus.kb import game_ai
from nexus.langs import LANG_KEYS
from nexus.textutil import fold, norm, tr_lower

# Spec'in istediği konular (game_ai.py ≥ 30 kart) -> bu modüldeki konu kimliği.
REQUIRED_TOPICS = {
    "android gelistirme", "ios gelistirme", "flutter", "react native", "unity", "unreal engine",
    "godot", "roblox studio", "oyun dongusu", "delta time", "fizik motoru", "sprite tilemap",
    "shader", "mesh vertex poligon", "doku uv", "normal vektoru", "rasterlestirme isin izleme",
    "grafik apileri", "webgl threejs", "blender", "3d dosya bicimleri", "3d yazdirma",
    "sinir agi", "gradyan inisi", "asiri ogrenme", "cnn", "rnn lstm", "tokenizasyon embedding",
    "pekistirmeli ogrenme", "egitim dogrulama test", "hash ve sifreleme",
    "simetrik asimetrik sifreleme", "parola saklama", "oauth2", "iki adimli dogrulama",
    "acik kaynak lisanslari", "unicode utf8", "kayan nokta sayilar", "saat dilimi utc",
}

# answer.py içindeki mevcut 57 kartın konu kimlikleri (çakışma olmamalı).
EXISTING_TOPICS = {
    "kimlik", "yetenek", "sinir", "unlu uyumu", "ekler", "noktalama", "python", "c", "cpp",
    "csharp", "java", "kotlin", "javascript", "typescript", "go", "rust", "php", "sql", "bash",
    "powershell", "cmd", "git", "docker", "regex", "algoritma", "nesne yonelimli",
    "hata ayiklama", "test", "yapay zeka", "ram", "matematik", "fizik", "saglik", "beslenme",
    "uyku", "spor", "para", "zaman", "ogrenme", "yazma", "ceviri", "tarih", "cografya", "hukuk",
    "guvenlik", "yemek", "tamir", "arac", "hava", "matematik islem", "performans", "motivasyon",
    "borsa", "hayvanlar", "duygular", "deprem", "kelime sayisi",
}

TR_CHARS = set("çğıöşüÇĞİÖŞÜ")

# Doğal sorular -> beklenen kart (anahtar puanlamasında en yüksek puanı tek başına almalı).
ROUTING: List[Tuple[str, str]] = [
    ("Android uygulaması nasıl geliştirilir?", "android gelistirme"),
    ("Android Studio kurulumu", "android gelistirme"),
    ("iOS uygulama geliştirmek için ne gerekir?", "ios gelistirme"),
    ("SwiftUI ile UIKit farkı", "ios gelistirme"),
    ("Flutter nedir, ne işe yarar?", "flutter"),
    ("React Native ile uygulama yapmak", "react native"),
    ("Flutter mı React Native mi?", "react native"),
    ("Mobil uygulama nasıl yapılır?", "mobil uygulama gelistirme"),
    ("Hangi oyun motorunu seçmeliyim?", "oyun motoru secimi"),
    ("Oyun motoru nedir?", "oyun motoru secimi"),
    ("Unity oyun motoru nedir?", "unity"),
    ("Unity'de karakter nasıl hareket ettirilir?", "unity"),
    ("Unreal Engine 5 ile oyun yapmak", "unreal engine"),
    ("Unreal Blueprint mi C++ mı?", "unreal engine"),
    ("Godot öğrenmeye nereden başlamalıyım?", "godot"),
    ("Godot oyun motoru ücretsiz mi?", "godot"),
    ("Roblox Studio'da oyun nasıl yapılır?", "roblox studio"),
    ("Oyun döngüsü nedir?", "oyun dongusu"),
    ("Oyun döngüsünü anlatır mısın", "oyun dongusu"),
    ("Unity'de Time.deltaTime neden kullanılır?", "delta time"),
    ("Delta time nedir?", "delta time"),
    ("Fizik motoru nasıl çalışır?", "fizik motoru"),
    ("Çarpışma algılama nasıl yapılır", "fizik motoru"),
    ("Sprite sheet nasıl hazırlanır?", "sprite tilemap"),
    ("Tilemap ile seviye tasarımı", "sprite tilemap"),
    ("Shader nedir, nasıl yazılır?", "shader"),
    ("Vertex shader ile fragment shader farkı", "shader"),
    ("3D mesh nedir?", "mesh vertex poligon"),
    ("Low poly model nedir", "mesh vertex poligon"),
    ("UV haritalama ne demek?", "doku uv"),
    ("Texture ve mipmap nedir", "doku uv"),
    ("Normal vektörü nasıl hesaplanır?", "normal vektoru"),
    ("Normal map ne işe yarar", "normal vektoru"),
    ("Ray tracing ile rasterization farkı nedir?", "rasterlestirme isin izleme"),
    ("Işın izleme nedir", "rasterlestirme isin izleme"),
    ("OpenGL mi Vulkan mı öğrenmeliyim?", "grafik apileri"),
    ("DirectX 12 nedir", "grafik apileri"),
    ("three.js ile 3B sahne nasıl yapılır?", "webgl threejs"),
    ("WebGL nedir", "webgl threejs"),
    ("Blender kısayolları nelerdir?", "blender"),
    ("Blender nedir?", "blender"),
    ("glTF ile OBJ arasındaki fark ne?", "3d dosya bicimleri"),
    ("STL dosyası nedir", "3d dosya bicimleri"),
    ("3D yazıcı nasıl çalışır?", "3d yazdirma"),
    ("3 boyutlu yazıcı için hangi ayarlar önemli", "3d yazdirma"),
    ("PBR malzeme nasıl yapılır?", "pbr"),
    ("LOD nedir, draw call nasıl azaltılır?", "lod culling"),
    ("Model view projection matrisi nedir?", "donusum matrisleri"),
    ("Gimbal lock nedir?", "kuaterniyon"),
    ("Quaternion neden kullanılır", "kuaterniyon"),
    ("Perlin noise ile harita üretimi", "prosedurel uretim"),
    ("V-Sync açmalı mıyım?", "fps vsync"),
    ("Kare hızı neden düşer", "fps vsync"),
    ("FPS nedir?", "fps vsync"),
    ("Oyunda FPS düşüyor", "fps vsync"),
    ("ECS mimarisi nedir?", "ecs"),
    ("Entity Component System avantajları", "ecs"),
    ("Davranış ağacı nedir?", "oyun yapay zekasi"),
    ("Oyun yapay zekâsı nasıl yazılır", "oyun yapay zekasi"),
    ("Navmesh nasıl çalışır", "navmesh"),
    ("Multiplayer oyun nasıl yapılır?", "netcode"),
    ("Rollback netcode nedir", "netcode"),
    ("Yapay sinir ağı nasıl öğrenir?", "sinir agi"),
    ("Derin öğrenme nedir", "sinir agi"),
    ("ReLU ve sigmoid farkı", "aktivasyon fonksiyonu"),
    ("Aktivasyon fonksiyonu nedir", "aktivasyon fonksiyonu"),
    ("Geri yayılım nasıl çalışır?", "geri yayilim"),
    ("Vanishing gradient problemi", "geri yayilim"),
    ("Gradyan inişi nedir?", "gradyan inisi"),
    ("Learning rate nasıl seçilir", "gradyan inisi"),
    ("Overfitting nasıl önlenir?", "asiri ogrenme"),
    ("Aşırı öğrenme nedir", "asiri ogrenme"),
    ("Evrişimli sinir ağı nasıl çalışır?", "cnn"),
    ("CNN modeli nasıl eğitilir", "cnn"),
    ("LSTM ile GRU farkı nedir?", "rnn lstm"),
    ("Tekrarlayan sinir ağı nedir", "rnn lstm"),
    ("Tokenizasyon ve embedding nedir?", "tokenizasyon embedding"),
    ("Pekiştirmeli öğrenme nedir?", "pekistirmeli ogrenme"),
    ("Q-learning nasıl çalışır", "pekistirmeli ogrenme"),
    ("Doğrulama seti ne işe yarar?", "egitim dogrulama test"),
    ("Eğitim seti ve test seti nasıl ayrılır", "egitim dogrulama test"),
    ("Hash ile şifreleme arasındaki fark nedir?", "hash ve sifreleme"),
    ("Simetrik ve asimetrik şifreleme farkı", "simetrik asimetrik sifreleme"),
    ("Açık anahtar ile özel anahtar ne işe yarar", "simetrik asimetrik sifreleme"),
    ("Şifre saklama için bcrypt mi Argon2 mi?", "parola saklama"),
    ("Şifre hashleme nasıl yapılır", "parola saklama"),
    ("OAuth 2.0 nasıl çalışır?", "oauth2"),
    ("İki adımlı doğrulama nedir?", "iki adimli dogrulama"),
    ("2FA açmalı mıyım", "iki adimli dogrulama"),
    ("MIT lisansı ile GPL farkı", "acik kaynak lisanslari"),
    ("Açık kaynak lisansları nelerdir", "acik kaynak lisanslari"),
    ("UTF-8 nedir?", "unicode utf8"),
    ("Unicode ile ASCII farkı", "unicode utf8"),
    ("0.1+0.2 neden 0.3 değil?", "kayan nokta sayilar"),
    ("Kayan nokta sayılar neden hatalı", "kayan nokta sayilar"),
    ("UTC ile saat dilimi farkı", "saat dilimi utc"),
    ("Türkiye'de yaz saati var mı", "saat dilimi utc"),
]

# Bu modülün hiçbir anahtarına takılmaması gereken mesajlar (yanlış kaçırma testleri).
NEGATIVES: List[str] = [
    "merhaba", "nasılsın", "bugün hava nasıl", "film öner", "12*(3+4)", "200'ün %15'i",
    "C vitamini nedir", "Java adası nerede", "python yılanı zehirli mi", "go on",
    "mutfak blenderı tavsiyesi", "blenderda çorba", "Bir kutu Sprite içtim",
    "CNN Türk canlı yayın", "mesh wifi modem önerir misin", "salt okunur dosya nasıl açılır",
    "bu normal mi", "deri dokusu nasıl yenilenir", "güneş ışını cilde zararlı mı",
    "ekmek dilimleyici önerir misin", "Android telefonumu nasıl sıfırlarım",
    "iOS 18 ne zaman çıktı", "Fortnite cross platform mu", "Osmanlı hangi zaman diliminde kuruldu",
    "bu zaman dilimi içinde ne oldu", "zincir kuralı nedir", "sigmoid kolon nedir",
    "metro token fiyatı", "RTX 4060 mı almalıyım", "prosedürel programlama nedir",
    "deprem çantası", "kedi maması", "yemek tarifi ver", "Türkiye'nin başkenti neresi",
    "ekran kartı sürücüsü nasıl güncellenir", "çay mı kahve mi", "Netflix şifremi unuttum",
    "araba lastiği ne zaman değişir", "doğum günü mesajı yaz", "kitap öner",
    "gece kaç saat uyumalıyım", "a star is born filmi", "dropbox nasıl kullanılır",
    "web sitesi nasıl yapılır", "react nedir", "NullPointerException nedir", "404 ne demek",
    "kaç kelime biliyorsun", "hesap makinesi sitesi yap", "3d küp yap",
]

# Doğru yazımı Türkçe karakter içeren kelimelerin ASCII'leştirilmiş biçimleri (düzyazıda yasak).
ASCII_TURKISH = {
    "icin", "degil", "cunku", "cok", "ornek", "ornegin", "dogru", "yuzey", "dongu", "dongusu",
    "gore", "sayi", "sayisi", "ogrenme", "kullanici", "guvenli", "sifre", "sifreleme",
    "dosyasi", "calisir", "olcek", "hizli", "yavas", "buyuk", "kucuk", "icinde", "uzerinde",
    "dusuk", "yuksek", "agac", "agaci", "gorunum", "ozellik", "onemli", "gelistirme", "islem",
    "baglanti", "dogrulama", "goruntu", "sinif", "ucgen", "kose", "isik", "sure", "gecis",
}

_FENCE = re.compile(r"```.*?```", re.S)
_INLINE = re.compile(r"`[^`\n]+`")
_WORD = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşüâîû]+")
_NEDIR = re.compile(r"(.+?)\s+(nedir|ne demek|ne anlama gelir|kimdir)\s*\??$")


def _score(q: str, keys: Tuple[str, ...]) -> float:
    """answer.py'deki anahtar puanlamasının aynısı (gövde örtüşmesi hariç)."""
    s = 0.0
    padded = " " + fold(q) + " "
    for k in keys:
        if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", padded):
            s += 3.0 + len(k.split()) * 1.5
    return s


def _konu(q: str) -> str:
    """answer._route'taki "X nedir" dalı gibi: soru ekini atıp yalnız konuyu arar."""
    m = _NEDIR.search(norm(q))
    return m.group(1).strip() if m else q


def _ranking(q: str) -> List[Tuple[float, str]]:
    q = _konu(q)
    scored = [(_score(q, c[2]), c[0]) for c in game_ai.CARDS]
    return sorted([x for x in scored if x[0] > 0], key=lambda x: -x[0])


def _prose(body: str) -> str:
    return _INLINE.sub(" ", _FENCE.sub(" ", body))


class TestFormat(unittest.TestCase):
    def test_count(self) -> None:
        self.assertGreaterEqual(len(game_ai.CARDS), 30)

    def test_validate_card(self) -> None:
        for card in game_ai.CARDS:
            with self.subTest(card=card[0] if isinstance(card, tuple) else card):
                self.assertEqual(kb.validate_card(card, "game_ai"), [])

    def test_key_count_3_to_8(self) -> None:
        for topic, _, keys, _ in game_ai.CARDS:
            with self.subTest(topic=topic):
                self.assertTrue(3 <= len(keys) <= 8, f"{topic}: {len(keys)} anahtar")

    def test_keys_are_folded(self) -> None:
        for topic, _, keys, _ in game_ai.CARDS:
            for k in keys:
                with self.subTest(topic=topic, key=k):
                    self.assertEqual(fold(k), k)

    def test_unique_ids_and_keys(self) -> None:
        ids = [c[0] for c in game_ai.CARDS]
        self.assertEqual(len(ids), len(set(ids)), "yinelenen konu kimliği")
        seen: Dict[str, str] = {}
        for topic, _, keys, _ in game_ai.CARDS:
            self.assertEqual(len(keys), len(set(keys)), f"{topic}: kart içinde yinelenen anahtar")
            for k in keys:
                self.assertNotIn(k, seen, f"'{k}' hem {seen.get(k)} hem {topic} kartında")
                seen[k] = topic

    def test_no_collision_with_existing_topics(self) -> None:
        for topic, _, _, _ in game_ai.CARDS:
            with self.subTest(topic=topic):
                self.assertNotIn(topic, EXISTING_TOPICS)
                self.assertNotIn(topic, LANG_KEYS)

    def test_required_topics_present(self) -> None:
        ids = {c[0] for c in game_ai.CARDS}
        self.assertEqual(REQUIRED_TOPICS - ids, set())

    def test_titles(self) -> None:
        for topic, title, _, _ in game_ai.CARDS:
            with self.subTest(topic=topic):
                self.assertEqual(title, title.strip())
                self.assertLessEqual(len(title), 80)
                self.assertFalse(title.endswith("."))
                self.assertNotIn("*", title)

    def test_loader_accepts_module(self) -> None:
        mine = [p for p in kb.problems() if p.startswith("game_ai")]
        self.assertEqual(mine, [])
        loaded = {c[0] for c in kb.all_cards()}
        for topic, _, _, _ in game_ai.CARDS:
            self.assertIn(topic, loaded)


class TestBodies(unittest.TestCase):
    def test_turkish_characters(self) -> None:
        for topic, title, _, body in game_ai.CARDS:
            with self.subTest(topic=topic):
                self.assertGreaterEqual(sum(ch in TR_CHARS for ch in body), 10)

    def test_no_ascii_fied_turkish_in_prose(self) -> None:
        for topic, title, _, body in game_ai.CARDS:
            words = {tr_lower(w) for w in _WORD.findall(_prose(body) + " " + title)}
            with self.subTest(topic=topic):
                self.assertEqual(words & ASCII_TURKISH, set())

    def test_whitespace_and_encoding(self) -> None:
        for topic, _, _, body in game_ai.CARDS:
            with self.subTest(topic=topic):
                self.assertEqual(body, body.strip())
                self.assertNotIn("\r", body)
                self.assertNotIn("\t", body)
                self.assertNotIn("\n\n\n", body)
                for line in body.split("\n"):
                    self.assertEqual(line, line.rstrip())

    def test_code_blocks(self) -> None:
        """En fazla bir kod bloğu: dil etiketli, en çok 8 satır."""
        for topic, _, _, body in game_ai.CARDS:
            with self.subTest(topic=topic):
                self.assertEqual(body.count("```") % 2, 0)
                blocks = re.findall(r"```([^\n]*)\n(.*?)\n```", body, re.S)
                self.assertLessEqual(len(blocks), 1)
                for lang, code in blocks:
                    self.assertRegex(lang, r"^[a-z#+]+$")
                    self.assertLessEqual(len(code.split("\n")), 8)
                    # web arayüzünün basit kalın yazı kuralı kodu bozmasın
                    self.assertNotIn("**", code)

    def test_prose_is_not_hard_wrapped(self) -> None:
        """Paragraflar tek satırdır (web arayüzü her satır sonunu <br> yapar)."""
        for topic, _, _, body in game_ai.CARDS:
            in_code = False
            prev = ""
            for line in body.split("\n"):
                if line.startswith("```"):
                    in_code = not in_code
                    prev = line
                    continue
                if in_code:
                    continue
                with self.subTest(topic=topic, line=line[:40]):
                    if line and prev:
                        self.assertRegex(line, r"^(?:[-*] |\d+\. )",
                                         "paragraf içinde satır sonu ya da bloktan sonra boş satır yok")
                prev = line

    def test_inline_code_balanced(self) -> None:
        for topic, _, _, body in game_ai.CARDS:
            with self.subTest(topic=topic):
                self.assertEqual(_FENCE.sub("", body).count("`") % 2, 0)
                self.assertEqual(_prose(body).count("**") % 2, 0)

    def test_md_helper(self) -> None:
        src = """
            Birinci satır
            devamı.

            - madde bir
              devam
            - madde iki

            ```python
            x = 1
                y = 2
            ```
            """
        self.assertEqual(
            game_ai._md(src),
            "Birinci satır devamı.\n\n- madde bir devam\n- madde iki\n\n"
            "```python\nx = 1\n    y = 2\n```")


class TestMatching(unittest.TestCase):
    def test_every_key_found_and_wins(self) -> None:
        """Her anahtar, onu içeren örnek soruda bulunur ve kendi kartını birinci yapar."""
        for topic, _, keys, _ in game_ai.CARDS:
            for k in keys:
                q = f"Bana {k} konusunu anlatır mısın?"
                with self.subTest(key=k):
                    self.assertRegex(" " + fold(q) + " ",
                                     r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])")
                    ranking = _ranking(q)
                    self.assertTrue(ranking, "eşleşme yok")
                    self.assertEqual(ranking[0][1], topic)
                    if len(ranking) > 1:
                        self.assertGreater(ranking[0][0], ranking[1][0], ranking[:2])

    def test_routing_table(self) -> None:
        for q, expected in ROUTING:
            with self.subTest(q=q):
                ranking = _ranking(q)
                self.assertTrue(ranking, "hiçbir anahtar eşleşmedi")
                self.assertEqual(ranking[0][1], expected, ranking[:3])
                if len(ranking) > 1:
                    self.assertGreater(ranking[0][0], ranking[1][0], ranking[:2])

    def test_routing_covers_every_card(self) -> None:
        covered = {t for _, t in ROUTING}
        self.assertEqual({c[0] for c in game_ai.CARDS} - covered, set())

    def test_negatives(self) -> None:
        self.assertGreaterEqual(len(NEGATIVES), 40)
        for q in NEGATIVES:
            with self.subTest(q=q):
                self.assertEqual(_ranking(q), [])


if __name__ == "__main__":
    unittest.main()
