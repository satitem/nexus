"""nexus/three_d/parse.py — Türkçe 3B istemini (prompt) sahne planına çevirir.

Kural tabanlı: şekil adları (çekim ekleriyle), sayılar (rakam + Türkçe sayı sözcükleri),
renkler, boyut sözcükleri, ölçüler, yerleşim ve konum ilişkileri ("masanın üstünde").
Anlaşılmayan sözcükler toplanır, hata sayılmaz.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..textutil import fold_word, norm, tr_lower
from .mesh import RGB
from .objects import SHAPES

MAX_COUNT = 50

# ------------------------------------------------------------ sözlükler
COLORS: Dict[str, Tuple[str, RGB]] = {}
for _names, _disp, _rgb in [
    ("kırmızı|red", "kırmızı", (220, 46, 46)),
    ("mavi|blue", "mavi", (34, 112, 230)),
    ("yeşil|green", "yeşil", (52, 168, 72)),
    ("sarı|yellow", "sarı", (250, 208, 40)),
    ("turuncu|portakal rengi|orange", "turuncu", (246, 128, 30)),
    ("mor|purple|violet", "mor", (128, 62, 190)),
    ("pembe|pink", "pembe", (242, 112, 172)),
    ("siyah|kara|black", "siyah", (38, 38, 42)),
    ("beyaz|white", "beyaz", (242, 242, 242)),
    ("gri|grey|gray|kül rengi", "gri", (142, 142, 148)),
    ("kahverengi|kahve rengi|brown", "kahverengi", (128, 84, 50)),
    ("lacivert|navy|koyu lacivert", "lacivert", (28, 42, 112)),
    ("turkuaz|turquoise|teal", "turkuaz", (28, 196, 196)),
    ("bordo|maroon", "bordo", (128, 22, 42)),
    ("altın rengi|altın sarısı|gold|golden", "altın rengi", (232, 182, 44)),
    ("gümüş rengi|silver", "gümüş rengi", (192, 196, 204)),
    ("bej|beige", "bej", (226, 206, 170)),
    ("krem|krem rengi|cream", "krem", (250, 240, 214)),
    ("lila|eflatun|leylak|lilac|lavanta|lavender", "lila", (196, 158, 222)),
    ("fuşya|fuchsia|magenta", "fuşya", (226, 40, 156)),
    ("mercan|coral", "mercan", (255, 120, 90)),
    ("somon|salmon", "somon", (250, 140, 114)),
    ("haki|khaki", "haki", (134, 134, 82)),
    ("zeytin yeşili|olive", "zeytin yeşili", (112, 122, 40)),
    ("nane yeşili|mint", "nane yeşili", (150, 228, 190)),
    ("fıstık yeşili|lime", "fıstık yeşili", (170, 220, 60)),
    ("açık mavi|bebek mavisi|gök mavisi|light blue|sky blue", "açık mavi", (124, 184, 242)),
    ("koyu mavi|dark blue", "koyu mavi", (22, 52, 140)),
    ("açık yeşil|light green", "açık yeşil", (140, 220, 122)),
    ("koyu yeşil|dark green", "koyu yeşil", (22, 100, 44)),
    ("açık gri|light grey|light gray", "açık gri", (200, 200, 206)),
    ("koyu gri|antrasit|dark grey|dark gray", "koyu gri", (70, 72, 78)),
    ("kiremit|kiremit rengi|tuğla rengi", "kiremit", (190, 82, 52)),
    ("hardal|mustard", "hardal", (210, 170, 40)),
    ("camgöbeği|cyan|siyan", "camgöbeği", (0, 190, 222)),
    ("zümrüt|zümrüt yeşili|emerald", "zümrüt yeşili", (20, 160, 100)),
    ("yakut|yakut kırmızısı|ruby", "yakut kırmızısı", (180, 20, 60)),
    ("vişne|vişne çürüğü|şarap rengi", "vişne", (140, 20, 52)),
    ("indigo|çivit", "çivit", (75, 30, 140)),
    ("ten rengi|şeftali|peach", "şeftali", (255, 200, 160)),
]:
    for _n in _names.split("|"):
        COLORS[_n] = (_disp, _rgb)

# Malzeme sözcükleri: (görünen ad, malzeme, varsayılan renk)
MATERIALS: Dict[str, Tuple[str, str, Optional[RGB]]] = {
    "metal": ("metal", "metal", (176, 182, 192)), "metalik": ("metalik", "metal", (176, 182, 192)),
    "çelik": ("çelik", "metal", (170, 176, 186)), "demir": ("demir", "metal", (110, 112, 118)),
    "krom": ("krom", "metal", (214, 218, 226)), "alüminyum": ("alüminyum", "metal", (200, 204, 210)),
    "altın": ("altın", "metal", (232, 182, 44)), "gümüş": ("gümüş", "metal", (196, 200, 208)),
    "bronz": ("bronz", "metal", (205, 127, 50)), "bakır": ("bakır", "metal", (184, 115, 51)),
    "ahşap": ("ahşap", "ahşap", (166, 114, 72)), "tahta": ("ahşap", "ahşap", (166, 114, 72)),
    "taş": ("taş", "taş", (160, 156, 150)), "mermer": ("mermer", "taş", (236, 234, 230)),
    "beton": ("beton", "taş", (168, 168, 164)), "tuğla": ("tuğla", "taş", (178, 84, 60)),
    "kristal": ("kristal", "cam", (190, 226, 246)), "plastik": ("plastik", "parlak", None),
    "parlak": ("parlak", "parlak", None), "mat": ("mat", "mat", None),
    "porselen": ("porselen", "parlak", (246, 244, 238)), "seramik": ("seramik", "parlak", None),
    "neon": ("neon", "ışık", None), "ışıklı": ("ışıklı", "ışık", None), "parlayan": ("parlayan", "ışık", None),
}

# Boyut sözcükleri: (eşit ölçek, x, y, z)
SIZES: Dict[str, Tuple[float, float, float, float]] = {
    "büyük": (1.6, 1, 1, 1), "kocaman": (2.2, 1, 1, 1), "dev": (2.6, 1, 1, 1), "devasa": (3.0, 1, 1, 1),
    "küçük": (0.6, 1, 1, 1), "ufak": (0.6, 1, 1, 1), "minik": (0.4, 1, 1, 1), "minicik": (0.3, 1, 1, 1),
    "ufacık": (0.35, 1, 1, 1), "orta": (1.0, 1, 1, 1), "normal": (1.0, 1, 1, 1),
    "ince": (1.0, 0.6, 1, 0.6), "kalın": (1.0, 1.45, 1, 1.45), "uzun": (1.0, 1, 1.7, 1),
    "kısa": (1.0, 1, 0.6, 1), "yüksek": (1.0, 1, 1.7, 1), "alçak": (1.0, 1, 0.6, 1), "basık": (1.0, 1, 0.55, 1),
    "geniş": (1.0, 1.6, 1, 1.25), "dar": (1.0, 0.65, 1, 0.8), "yassı": (1.0, 1.2, 0.4, 1.2),
    "big": (1.6, 1, 1, 1), "large": (1.6, 1, 1, 1), "huge": (2.6, 1, 1, 1), "small": (0.6, 1, 1, 1),
    "tiny": (0.4, 1, 1, 1), "tall": (1.0, 1, 1.7, 1), "thin": (1.0, 0.6, 1, 0.6), "wide": (1.0, 1.6, 1, 1.25),
}

NUMBER_WORDS: Dict[str, int] = {
    "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
    "on": 10, "yirmi": 20, "otuz": 30, "kırk": 40, "elli": 50, "yüz": 100,
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "twelve": 12, "twenty": 20, "birkaç": 3, "çift": 2,
}
_TENS = {10, 20, 30, 40, 50}

# Sayıdan sonra gelen parametre sözcükleri: kök -> (parametre, örtük şekil)
PARAM_WORDS: Dict[str, Tuple[str, Optional[str]]] = {
    "basamak": ("steps", "stairs"), "diş": ("teeth", "gear"), "kat": ("floors", "building"),
    "kenar": ("sides", "prism"), "köşe": ("sides", "prism"), "uç": ("sides", "star"), "kol": ("sides", "star"),
    "yüz": ("faces", None), "tur": ("turns", "spring"), "sarım": ("turns", "spring"),
    "hücre": ("n", "maze"), "sıra": ("n", None), "satır": ("n", None), "sütun": ("n", None),
    "adım": ("steps", "stairs"), "teeth": ("teeth", "gear"), "floors": ("floors", "building"),
    "steps": ("steps", "stairs"), "sides": ("sides", "prism"), "storey": ("floors", "building"),
}
GON_WORDS: Dict[str, int] = {"üçgen": 3, "dörtgen": 4, "beşgen": 5, "altıgen": 6, "yedigen": 7, "sekizgen": 8,
                             "dokuzgen": 9, "ongen": 10, "onikigen": 12, "hexagon": 6, "pentagon": 5,
                             "octagon": 8, "triangle": 3}

# Ölçü sözcükleri (sözcük + sayı): parametre
MEASURES: Dict[str, str] = {}
for _k, _forms in [
    ("r", "yarıçap|yarıçapı|yarıçaplı|yarıçapında|yarıçapta|radius|yarı çap|yarı çapı"),
    ("dia", "çap|çapı|çaplı|çapında|diameter"),
    ("h", "yükseklik|yüksekliği|yüksekliğinde|yükseklikte|boy|boyu|boyunda|height|tall"),
    ("w", "en|eni|eninde|genişlik|genişliği|genişliğinde|width"),
    ("len", "uzunluk|uzunluğu|uzunluğunda|length"),
    ("d", "derinlik|derinliği|derinliğinde|depth"),
    ("thick", "kalınlık|kalınlığı|kalınlığında|thickness"),
    ("edge", "kenarı|kenarları|kenar uzunluğu|kenar uzunluğunda|edge"),
    ("size", "boyut|boyutu|boyutunda|büyüklük|büyüklüğü|büyüklüğünde|size|ölçü|ölçüsü|ölçüsünde"),
]:
    for _f in _forms.split("|"):
        MEASURES[_f] = _k

UNITS: Dict[str, float] = {"cm": 1.0, "santim": 1.0, "santimetre": 1.0, "mm": 0.1, "milimetre": 0.1,
                           "m": 100.0, "metre": 100.0, "birim": 1.0, "br": 1.0, "unit": 1.0, "units": 1.0}

RELATIONS: Dict[str, str] = {}
for _k, _forms in [
    ("on", "üstünde|üstüne|üzerinde|üzerine|tepesinde|tepesine|üstündeki|üzerindeki|on top of"),
    ("beside", "yanında|yanına|yanındaki|sağında|sağına|solunda|soluna|arasında|next to|beside"),
    ("front", "önünde|önüne|önündeki|karşısında|karşısına|in front of"),
    ("behind", "arkasında|arkasına|arkasındaki|gerisinde|behind"),
    ("around", "etrafında|etrafına|çevresinde|çevresine|etrafındaki|çevresindeki|around"),
    ("under", "altında|altına|altındaki|under|below"),
    ("inside", "içinde|içine|içindeki|inside"),
    ("garden", "bahçesinde|bahçesine|bahçesindeki|avlusunda|önündeki bahçede"),
]:
    for _f in _forms.split("|"):
        RELATIONS[_f] = _k

LAYOUTS: Dict[str, str] = {}
for _k, _forms in [
    ("row", "yan yana|yanyana|sıra halinde|sıralı|art arda|dizi halinde|arka arkaya|sırayla|in a row|side by side"),
    ("stack", "üst üste|üstüste|alt alta|üst üste dizilmiş|stacked|on top of each other"),
    ("ring", "daire şeklinde|daire biçiminde|çember şeklinde|çember biçiminde|halka şeklinde|halka biçiminde|"
             "dairesel|çember|yuvarlak şeklinde|çember halinde|daire halinde|in a circle|circle"),
    ("grid", "ızgara|ızgara şeklinde|ızgara biçiminde|grid|kare şeklinde|matris|satranç düzeninde|in a grid"),
    ("scatter", "dağınık|rastgele|rasgele|karışık|serpiştirilmiş|gelişigüzel|random|scattered"),
]:
    for _f in _forms.split("|"):
        LAYOUTS[_f] = _k

GROUNDS: Dict[str, str] = {
    "zemin": "zemin", "zemini": "zemin", "zeminde": "zemin", "zeminli": "zemin", "zemine": "zemin",
    "zeminin": "zemin", "yerde": "zemin", "yere": "zemin", "ground": "zemin", "floor": "zemin",
    "çimen": "çimen", "çimende": "çimen", "çimenlik": "çimen", "çimenler": "çimen", "çimenlerin": "çimen",
    "çimenin": "çimen", "çim": "çimen", "çimlerin": "çimen", "çimlik": "çimen", "grass": "çimen",
    "bahçe": "çimen", "bahçede": "çimen", "bahçeli": "çimen", "bahçenin": "çimen", "bahçesi": "çimen",
    "kum": "kum", "kumda": "kum", "kumun": "kum", "kumsal": "kum", "kumsalda": "kum", "plaj": "kum", "plajda": "kum",
    "kar": "kar", "karda": "kar", "karın": "kar", "karlı": "kar",
}

MARKERS_STRONG = {"3d", "3b", "3boyutlu", "obj", "stl", "gltf", "glb", "fbx", "blender", "mesh", "nexus3d",
                  "3dmodel", "3dbaski", "3dyazici"}
_MODEL_RE = re.compile(r"^model(i|ini|ler|leri|lerini|le|lesene|leyin|leyebilir|lemek|leme|lemesi|lenmis|lerin|in|de|den)?$")
_MODELLE_RE = re.compile(r"^modelle")

CREATE_STEMS = ("yap", "olustur", "ciz", "modelle", "uret", "tasarla", "hazirla", "istiyor", "iste", "goster",
                "cikar", "ver", "koy", "ekle", "diz", "yerlestir", "insa", "kur", "bas", "make", "create", "build",
                "draw", "generate", "render", "design")
_VERB_SUFFIX = ("", "ar", "er", "ir", "ur", "in", "un", "iniz", "unuz", "sana", "sene", "abilir", "ebilir",
                "abilirmisin", "ebilirmisin", "armisin", "ermisin", "mak", "mek", "acak", "ecek", "alim", "elim",
                "sin", "sun", "ip", "up", "di", "du", "dim", "dum", "ti", "tu", "tim", "tum", "iyorum", "uyorum",
                "iver", "ar mi", "ilir", "ulur", "ilsin", "ulsun", "sene", "san", "sen", "yor", "iyor", "uyor",
                "ecegim", "acagim", "abilirsin", "ebilirsin", "mani", "meni", "an", "en", "ilen", "ulan",
                "ile", "ula", "ilmis", "ulmus", "mis", "mus", "ilmesi", "ulmasi", "esene", "asana", "ing",
                "orum", "oruz", "ecek", "lim", "yorum")
_LONG_VERB = ("olustur", "modelle", "tasarla", "hazirla", "istiyor", "goster", "yerlestir", "generate", "render")

QUESTION_WORDS = {"nedir", "nelerdir", "nasil", "nasildir", "neden", "nicin", "niye", "kimdir", "nerede",
                  "nereye", "hangisi", "hangileri", "anlat", "anlatir", "anlatirmisin", "acikla", "aciklar",
                  "tanimla", "tanimi", "kac", "kactir", "kacinci", "what", "how", "why", "explain"}
MATH_WORDS = {"hacim", "hacmi", "hacmini", "hacminin", "alan", "alani", "alanini", "alaninin", "yuzey", "yuzeyi",
              "cevre", "cevresi", "cevresini", "formul", "formulu", "formulunu", "hesapla", "hesaplar",
              "hesaplama", "hesabi", "volume", "area", "perimeter", "formula", "cozum", "coz", "turev", "integral",
              "kosegen", "kosegeni", "teorem"}
QUESTION_PARTICLES = {"mi", "mu", "midir", "mudur", "misin", "musun", "miyim", "miyiz", "misiniz", "musunuz", "mudir"}
NEG_WORDS = {"oner", "onerir", "onerirmisin", "oneri", "onerisi", "tavsiye", "fiyat", "fiyati", "fiyatlari",
             "satin", "ucuz", "pahali", "marka", "markasi", "karsilastir", "indir", "indirme", "kac", "para"}
CODE_WORDS = {"kod", "kodu", "kodla", "kodunu", "kodlari", "program", "programi", "programla", "fonksiyon",
              "script", "betik", "python", "java", "javascript", "typescript", "c++", "c#", "rust", "kotlin",
              "swift", "lua", "matlab", "golang", "algoritma", "algoritmasi", "sinif", "class", "pythonda",
              "javada", "rustta", "cpp"}
VIDEO_PREFIX = ("video", "animasyon", "gif", "klip", "mp4", "film", "hareketli", "animation", "animate")
WEB_WORDS = {"site", "sitesi", "siteyi", "sitesini", "siteler", "web", "html", "css", "sayfa", "sayfasi",
             "sayfayi", "sayfasini", "sayfada", "tarayici", "tarayicida", "landing", "url", "http", "https", "www",
             "webgl", "website", "webpage", "browser"}
CAPABILITY_WORDS = {"hangi", "neler", "nelerdir", "liste", "listesi", "listele", "yardim", "help", "katalog",
                    "yeteneklerin", "yetenekler", "yapabilirsin", "biliyorsun", "bildigin", "bildiklerin"}

CONJ = {"ve", "ile", "ayrica", "arti", "+", "&", ",", "and", "with", "bir de"}

STOP = set("""
bir ve ile ya da de ki bu su o icin gibi olan olsun olarak tane adet bana benim bize lutfen rica sahne sahnesi
nesne nesnesi nesneler sekil sekli sekilli seyi sey biraz cok daha en tam sadece birlikte beraber hem ayrica
dosya dosyasi dosyalari formatinda formatta format bicim biciminde bicimde tasarim tasarimi hadi simdi bi
bakalim ister misin musun mi mu mu yapar eder et edin yapin yapiniz lazim gerek gerekli var olsa olur
renkli renkte renginde rengi renk rengini tonunda tonu dizilmis dizili siralanmis yerlestirilmis duran duruyor
koyulmus konmus yerlestir koy bunu bunun sunu seklinde biciminde birer ikiser tek kendi
uzerinde ustunde yanina yaninda ayni bir kac adet tanesi tanesini hepsi hepsini tum butun digeri diger
the a an of with and in on to make me please some model modeli modelle modelini 3d 3b nexus boyutlu uc
yazicim yazici yazicida yazicisi baski baskisi baskida baskiya icin olsun
""".split())

_TR_HARMONY_FRONT = set("eiöü")
_TR_HARMONY_BACK = set("aıou")


def _harmony(word: str) -> str:
    for ch in reversed(tr_lower(word)):
        if ch in _TR_HARMONY_FRONT:
            return "front"
        if ch in _TR_HARMONY_BACK:
            return "back"
    return "any"


@lru_cache(maxsize=1)
def _suffixes() -> frozenset:
    plural = ["", "ler", "lar"]
    poss = ["", "i", "u", "si", "su", "in", "un", "im", "um", "imiz", "umuz", "iniz", "unuz", "leri", "lari"]
    case = ["", "i", "u", "yi", "yu", "e", "a", "ye", "ya", "de", "da", "te", "ta", "den", "dan", "ten", "tan",
            "in", "un", "nin", "nun", "le", "la", "yle", "yla", "ne", "na", "nde", "nda", "nden", "ndan",
            "ni", "nu", "dir", "dur", "ki", "daki", "deki", "taki", "teki", "ndaki", "ndeki", "lik", "luk",
            "li", "lu", "s", "es", "nin", "nun", "ce", "ca", "dir", "le"]
    out = set()
    for a in plural:
        for b in poss:
            for c in case:
                out.add(a + b + c)
    return frozenset(out)


def suffix_ok(suffix: str, harmony: str, soft: bool = False) -> bool:
    if suffix not in _suffixes():
        return False
    if soft and (not suffix or suffix[0] not in "aeiu"):
        return False
    if harmony == "front" and "a" in suffix:
        return False
    if harmony == "back" and "e" in suffix:
        return False
    return True


_SOFTEN = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}


@dataclass
class _Entry:
    kind: str           # shape | color | size | material
    value: Any
    words: Tuple[str, ...]
    harmony: str
    soft: bool = False


@lru_cache(maxsize=1)
def _lexicon() -> Tuple[Dict[str, List[_Entry]], List[_Entry]]:
    """(tek sözcük dizini, çok sözcüklü öbekler) — öbekler uzundan kısaya."""
    single: Dict[str, List[_Entry]] = {}
    multi: List[_Entry] = []

    def add(kind: str, value: Any, phrase: str, allow_soft: bool = True) -> None:
        ws = norm(phrase).split()
        if not ws:
            return
        harm = _harmony(ws[-1])
        folded = tuple(fold_word(w) for w in ws)
        if len(folded) > 1:
            multi.append(_Entry(kind, value, folded, harm))
        else:
            single.setdefault(folded[0], []).append(_Entry(kind, value, folded, harm))
        last = ws[-1]
        if allow_soft and len(last) >= 3 and last[-1] in _SOFTEN:
            soft_last = fold_word(last[:-1] + _SOFTEN[last[-1]])
            if len(folded) > 1:
                multi.append(_Entry(kind, value, folded[:-1] + (soft_last,), harm, True))
            else:
                single.setdefault(soft_last, []).append(_Entry(kind, value, (soft_last,), harm, True))

    for key, d in SHAPES.items():
        for w in d.words:
            add("shape", key, w, allow_soft=len(norm(w).split()[-1]) > 3)
    add("shape", "city", "şehr", False)
    add("shape", "city", "kentl", False)
    for w, v in COLORS.items():
        add("color", v, w, False)
    for w, v in MATERIALS.items():
        add("material", v, w, False)
    for w, v in SIZES.items():
        add("size", (w, v), w, False)
    for w, n in GON_WORDS.items():
        add("gon", n, w, False)
    multi.sort(key=lambda e: -len(e.words))
    return single, multi


VARIANTS: Dict[Tuple[str, ...], Tuple[str, str]] = {
    ("h2o",): ("molecule", "water"), ("su", "molekulu"): ("molecule", "water"), ("metan",): ("molecule", "methane"),
    ("ch4",): ("molecule", "methane"), ("methane",): ("molecule", "methane"), ("karbondioksit",): ("molecule", "co2"),
    ("co2",): ("molecule", "co2"), ("amonyak",): ("molecule", "ammonia"), ("nh3",): ("molecule", "ammonia"),
    ("ammonia",): ("molecule", "ammonia"), ("yilbasi", "agaci"): ("pine", "xmas"), ("noel", "agaci"): ("pine", "xmas"),
    ("christmas", "tree"): ("pine", "xmas"),
}

MOLECULE_NAMES = {"water": "su molekülü (H₂O)", "methane": "metan (CH₄)", "co2": "karbondioksit (CO₂)",
                  "ammonia": "amonyak (NH₃)"}


# ------------------------------------------------------------ plan
@dataclass
class Item:
    key: str
    word: str = ""
    count: int = 1
    count_explicit: bool = False
    color: Optional[RGB] = None
    color_name: str = ""
    material: Optional[str] = None
    material_name: str = ""
    size: float = 1.0
    stretch: Tuple[float, float, float] = (1.0, 1.0, 1.0)
    size_words: List[str] = field(default_factory=list)
    params: Dict[str, Any] = field(default_factory=dict)
    relation: Optional[str] = None
    anchor: Optional[int] = None
    pos: int = 0
    clause: int = 0
    implied: bool = False


@dataclass
class Plan:
    items: List[Item] = field(default_factory=list)
    layout: Optional[str] = None
    ground: Optional[str] = None
    understood: List[str] = field(default_factory=list)
    unknown: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    formats: List[str] = field(default_factory=list)
    marker: bool = False          # 3B sözcüğü var
    weak_marker: bool = False     # yalnız "model" sözcüğü
    create: bool = False          # oluşturma fiili var
    question: bool = False
    math: bool = False
    video: bool = False
    web: bool = False
    code: bool = False
    neg: bool = False
    capability: bool = False
    text_value: Optional[str] = None


class _Mods:
    def __init__(self) -> None:
        self.count: Optional[int] = None
        self.count_explicit = False
        self.color: Optional[Tuple[str, RGB]] = None
        self.material: Optional[Tuple[str, str, Optional[RGB]]] = None
        self.size = 1.0
        self.stretch = [1.0, 1.0, 1.0]
        self.size_words: List[str] = []
        self.params: Dict[str, Any] = {}
        self.implied: Optional[str] = None
        self.lighten = 0.0

    def empty(self) -> bool:
        return (self.count is None and self.color is None and self.material is None and self.size == 1.0
                and self.stretch == [1.0, 1.0, 1.0] and not self.params)

    def apply(self, it: Item, only_unset: bool = False) -> None:
        if self.count is not None and (not only_unset or not it.count_explicit):
            it.count = self.count
            it.count_explicit = it.count_explicit or self.count_explicit
        if self.color is not None and (not only_unset or it.color is None):
            it.color_name, it.color = self.color
        if self.material is not None and (not only_unset or it.material is None):
            it.material_name, it.material, mc = self.material
            if mc is not None and it.color is None:
                it.color = mc
        if self.size != 1.0:
            it.size *= self.size
        if self.stretch != [1.0, 1.0, 1.0]:
            it.stretch = (it.stretch[0] * self.stretch[0], it.stretch[1] * self.stretch[1], it.stretch[2] * self.stretch[2])
        it.size_words.extend(self.size_words)
        for k, v in self.params.items():
            if not only_unset or k not in it.params:
                it.params[k] = v


_QUOTE_RE = re.compile(r"[\"“”«»]([^\"“”«»]{1,60})[\"“”«»]|(?:(?<=\s)|^)[‘'’]([^'‘’]{1,60})[’'‘](?=[\s.,!?;:]|$|[a-zçğıöşü]{1,5}\b)")
_DIMS_RE = re.compile(r"^\d+(?:·\d+)?(?:x\d+(?:·\d+)?){1,2}$")
_NUM_RE = re.compile(r"^\d+(?:·\d+)?$")
_NUMUNIT_RE = re.compile(r"^(\d+(?:·\d+)?)(cm|mm|m|metre|birim|br)$")
_HEX_RE = re.compile(r"^#([0-9a-f]{6}|[0-9a-f]{3})$")


def _num(s: str) -> float:
    return float(s.replace("·", "."))


def _tokenize(text: str) -> Tuple[List[str], List[str], List[str]]:
    """(norm sözcükler, katlanmış sözcükler, tırnak içi metinler)."""
    quotes: List[str] = []

    def qrep(m: "re.Match[str]") -> str:
        quotes.append((m.group(1) or m.group(2) or "").strip())
        return " qqq%d " % (len(quotes) - 1)

    t = _QUOTE_RE.sub(qrep, text or "")
    t = tr_lower(t)
    t = re.sub(r"(\d)\s*[x×*]\s*(?=\d)", r"\1x", t)
    t = re.sub(r"(\d)[.,](\d)", r"\1·\2", t)
    t = re.sub(r"\b3\s*-\s*d\b", "3d", t)
    t = re.sub(r"[,;]+", " , ", t)
    toks: List[str] = []
    for chunk in t.split(" , "):
        n = norm(chunk)
        if n:
            if toks:
                toks.append(",")
            toks.extend(n.split())
    folded = [fold_word(w) if w != "," else "," for w in toks]
    return toks, folded, quotes


def _match_entry(tok: str) -> Optional[Tuple[_Entry, str]]:
    single, _ = _lexicon()
    for k in range(len(tok), 0, -1):
        stem = tok[:k]
        ents = single.get(stem)
        if not ents:
            continue
        suf = tok[k:]
        for e in ents:
            if suffix_ok(suf, e.harmony, e.soft):
                return e, suf
    return None


def _match_multi(F: List[str], i: int, kinds: Sequence[str]) -> Optional[Tuple[_Entry, int]]:
    _, multi = _lexicon()
    for e in multi:
        if e.kind not in kinds:
            continue
        n = len(e.words)
        if i + n > len(F):
            continue
        if all(F[i + k] == e.words[k] for k in range(n - 1)):
            last = F[i + n - 1]
            w = e.words[-1]
            if last.startswith(w) and suffix_ok(last[len(w):], e.harmony, e.soft):
                return e, n
    return None


def _phrase_at(F: List[str], i: int, table: Dict[str, Any]) -> Optional[Tuple[Any, int]]:
    """Katlanmış tabloda (anahtarlar Türkçe) en uzun tam öbek eşleşmesi."""
    best = None
    for key, val in _folded_table(id(table), table).items():
        n = len(key)
        if i + n <= len(F) and tuple(F[i:i + n]) == key:
            if best is None or n > best[1]:
                best = (val, n)
    return best


_FT_CACHE: Dict[int, Dict[Tuple[str, ...], Any]] = {}


def _folded_table(tid: int, table: Dict[str, Any]) -> Dict[Tuple[str, ...], Any]:
    ft = _FT_CACHE.get(tid)
    if ft is None:
        ft = {tuple(fold_word(w) for w in norm(k).split()): v for k, v in table.items()}
        if len(_FT_CACHE) < 16:
            _FT_CACHE[tid] = ft
    return ft


def _number_at(F: List[str], N: List[str], i: int) -> Optional[Tuple[float, int, bool]]:
    """(değer, tüketilen sözcük, rakamla mı) — 'on iki' = 12."""
    t = F[i]
    if _NUM_RE.match(t):
        return _num(t), 1, True
    nw = _number_word(N[i], t)
    if nw is None:
        return None
    if nw in _TENS and i + 1 < len(F):
        nx = _number_word(N[i + 1], F[i + 1])
        if nx is not None and 1 <= nx <= 9:
            return float(nw + nx), 2, False
    return float(nw), 1, False


def _number_word(n_tok: str, f_tok: str) -> Optional[int]:
    """Türkçe sayı sözcüğü. 'ön', 'uç' gibi Türkçe harfli başka sözcükler sayı sayılmaz."""
    if n_tok in NUMBER_WORDS:
        return NUMBER_WORDS[n_tok]
    if n_tok != f_tok:
        return None
    return _folded_table(id(NUMBER_WORDS), NUMBER_WORDS).get((f_tok,))


def _param_word(tok: str) -> Optional[Tuple[str, Optional[str]]]:
    ft = _folded_table(id(PARAM_WORDS), PARAM_WORDS)
    for k in range(len(tok), 1, -1):
        stem = (tok[:k],)
        if stem in ft:
            suf = tok[k:]
            if suf in ("", "li", "lu", "lik", "luk", "i", "u", "li", "lu", "ler", "lar", "da", "de", "ta", "te",
                       "ly", "s"):
                return ft[stem]
    return None


def _is_create(tok: str) -> bool:
    for st in CREATE_STEMS:
        if tok.startswith(st):
            rest = tok[len(st):]
            if st in _LONG_VERB or rest in _VERB_SUFFIX:
                return True
    return False


def _shape_display(it: Item) -> str:
    d = SHAPES[it.key]
    name = d.name
    p = it.params
    if it.key == "molecule":
        name = MOLECULE_NAMES.get(str(p.get("variant") or "water"), name)
    if it.key == "pine" and p.get("variant") == "xmas":
        name = "yılbaşı ağacı"
    if it.key == "text":
        return "3B yazı “%s”" % (p.get("text") or "NEXUS")
    pre = []
    if "steps" in p and it.key == "stairs":
        pre.append("%d basamaklı" % int(p["steps"]))
    if "teeth" in p and it.key == "gear":
        pre.append("%d dişli" % int(p["teeth"]))
        if name == "dişli çark":
            name = "çark"
    if "floors" in p and it.key in ("building", "tower", "house"):
        pre.append("%d katlı" % int(p["floors"]))
    if "sides" in p and it.key in ("prism", "pyramid"):
        pre.append("%d kenarlı" % int(p["sides"]))
    if "sides" in p and it.key == "star":
        pre.append("%d köşeli" % int(p["sides"]))
    if "n" in p and it.key in ("maze", "chessboard", "city"):
        pre.append("%d×%d" % (int(p["n"]), int(p["n"])))
    if "turns" in p and it.key in ("spring", "dna"):
        pre.append("%g turlu" % float(p["turns"]))
    return " ".join(pre + [name])


def describe_item(it: Item) -> str:
    base = _shape_display(it)
    extras = []
    if it.size_words:
        base = " ".join(it.size_words) + " " + base
    if it.color_name:
        extras.append(it.color_name)
    elif it.color is not None and not it.material_name:
        extras.append("#%02x%02x%02x" % it.color)
    if it.material_name:
        extras.append(it.material_name)
    p = it.params
    for k, label in (("r", "yarıçap"), ("h", "yükseklik"), ("w", "genişlik"), ("d", "derinlik"), ("edge", "kenar"),
                     ("size", "boyut"), ("thick", "kalınlık")):
        if k in p:
            extras.append("%s %s" % (label, _fmt(p[k])))
    if "dims" in p and it.key not in ("maze", "chessboard", "city"):
        extras.append("×".join(_fmt(v) for v in p["dims"]))
    s = base if not extras else "%s (%s)" % (base, ", ".join(extras))
    if it.count > 1:
        s = "%d × %s" % (it.count, s)
    return s


def _fmt(v: Any) -> str:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    if abs(f - round(f)) < 1e-9:
        return str(int(round(f)))
    return ("%.2f" % f).rstrip("0").rstrip(".").replace(".", ",")


REL_TEXT = {"on": "üstünde", "beside": "yanında", "front": "önünde", "behind": "arkasında", "around": "etrafında",
            "under": "altında", "inside": "içinde", "garden": "bahçesinde"}
LAYOUT_TEXT = {"row": "yan yana", "stack": "üst üste", "ring": "çember şeklinde", "grid": "ızgara düzeninde",
               "scatter": "dağınık"}
GROUND_TEXT = {"zemin": "zemin", "çimen": "çimen zemin", "kum": "kum zemin", "kar": "karlı zemin"}


def _genitive(name: str) -> str:
    """Basit Türkçe tamlayan eki: masa -> masanın, ev -> evin."""
    w = name.split()[-1] if name else name
    vowels = [c for c in tr_lower(w) if c in "aeıioöuü"]
    last = vowels[-1] if vowels else "e"
    hv = {"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}[last]
    if tr_lower(w)[-1:] in "aeıioöuü":
        return name + "n" + hv + "n"
    return name + hv + "n"


# ------------------------------------------------------------ ana çözümleyici
AMBIG_NUM = {"on", "alti", "uc", "bes", "kirk", "dort", "yuz"}


def _flags(plan: Plan, N: List[str], F: List[str]) -> None:
    n = len(F)
    creates = [_is_create(x) for x in F]
    for k, t in enumerate(F):
        if t in MARKERS_STRONG:
            plan.marker = True
        if t in ("3", "uc") and k + 1 < n and F[k + 1].startswith("boyut"):
            plan.marker = True
        if _MODEL_RE.match(t):
            plan.weak_marker = True
        if _MODELLE_RE.match(t):
            plan.marker = True
            plan.create = True
        if creates[k]:
            plan.create = True
        if t in QUESTION_WORDS or (t == "ne" and k + 1 < n and F[k + 1] in ("demek", "ise", "yarar", "is")):
            plan.question = True
        if t in MATH_WORDS:
            plan.math = True
        if t in QUESTION_PARTICLES and not any(creates):
            plan.question = True
        if t in NEG_WORDS:
            plan.neg = True
        if t in CODE_WORDS or N[k] in CODE_WORDS:
            plan.code = True
        if t.startswith(VIDEO_PREFIX):
            plan.video = True
        if t in WEB_WORDS:
            plan.web = True
        if t in CAPABILITY_WORDS:
            plan.capability = True
        if t in ("stl", "obj", "gltf", "glb", "png", "html"):
            fm = "gltf" if t == "glb" else t
            if fm not in plan.formats:
                plan.formats.append(fm)


def parse(text: str) -> Plan:
    """İstemi çözümler; `Plan.items` boşsa tanınan şekil yoktur."""
    plan = Plan()
    N, F, quotes = _tokenize(text)
    n = len(F)
    _flags(plan, N, F)
    used = [False] * n
    items: List[Item] = []
    st = {"mods": _Mods(), "clause": 0, "clause_items": [], "pending_rel": None, "prev_last": None}
    rel_pairs: List[Tuple[str, int, int]] = []               # (ilişki, çapa, bağımlı)
    text_value: Optional[str] = quotes[0] if quotes else None
    last_ground_at = -5

    def mods() -> _Mods:
        return st["mods"]

    def new_item(key: str, word: str, pos: int) -> int:
        it = Item(key=key, word=word, pos=pos, clause=st["clause"])
        mods().apply(it)
        items.append(it)
        idx = len(items) - 1
        st["clause_items"].append(idx)
        st["mods"] = _Mods()
        pr = st["pending_rel"]
        if pr is not None:
            rel_pairs.append((pr[0], pr[1], idx))
            st["pending_rel"] = None
        return idx

    def end_clause() -> None:
        ci = st["clause_items"]
        if ci:
            if not mods().empty():
                mods().apply(items[ci[-1]], only_unset=True)
                st["mods"] = _Mods()
            pr = st["pending_rel"]
            if pr is not None:
                before = [j for j in ci if j < pr[1]]
                if before:
                    rel_pairs.append((pr[0], pr[1], before[-1]))
                elif pr[0] == "around" and plan.layout is None:
                    plan.layout = "ring"
            st["prev_last"] = ci[-1]
        st["pending_rel"] = None
        st["clause_items"] = []
        st["clause"] += 1

    def mark(a: int, b: int) -> None:
        for k in range(a, min(b, n)):
            used[k] = True

    i = 0
    while i < n:
        t = F[i]
        if t == ",":
            end_clause()
            mark(i, i + 1)
            i += 1
            continue
        if t.startswith("qqq") and t[3:].isdigit():
            mark(i, i + 1)
            i += 1
            continue
        # bağlaçlar
        if t == "bir" and i + 1 < n and F[i + 1] == "de":
            end_clause()
            mark(i, i + 2)
            i += 2
            continue
        if t in CONJ:
            mark(i, i + 1)
            if not (t in ("ile", "with") and not st["clause_items"]):
                end_clause()
            i += 1
            continue
        # varyant öbekleri (h2o, yılbaşı ağacı ...)
        hit = None
        for key, (shape, var) in VARIANTS.items():
            L = len(key)
            if i + L <= n and tuple(F[i:i + L - 1]) == key[:-1] and F[i + L - 1].startswith(key[-1]):
                if suffix_ok(F[i + L - 1][len(key[-1]):], "any") and (hit is None or L > hit[2]):
                    hit = (shape, var, L)
        if hit:
            mods().params["variant"] = hit[1]
            new_item(hit[0], " ".join(N[i:i + hit[2]]), i)
            mark(i, i + hit[2])
            i += hit[2]
            if i < n and hit[0] == "molecule" and F[i].startswith("molekul"):
                mark(i, i + 1)
                i += 1
            continue
        # zemin
        g = GROUNDS.get(N[i]) or _folded_table(id(GROUNDS), GROUNDS).get((t,))
        if g:
            anc = st["clause_items"][-1] if st["clause_items"] else st["prev_last"]
            if t in ("bahcede", "bahcesinde") and anc is not None:
                st["pending_rel"] = ("garden", anc, i)
            if g == "zemin" and not items and not _shape_ahead(F, i + 1):
                new_item("plane", N[i], i)
            else:
                plan.ground = plan.ground or g
            mark(i, i + 1)
            last_ground_at = i
            i += 1
            continue
        # ilişki sözcükleri
        rel = _phrase_at(F, i, RELATIONS)
        if rel:
            r, L = rel
            mark(i, i + L)
            if last_ground_at == i - 1:
                i += L
                continue
            anc = st["clause_items"][-1] if st["clause_items"] else st["prev_last"]
            if anc is not None:
                st["pending_rel"] = (r, anc, i)
            elif r == "around":
                plan.layout = plan.layout or "ring"
            i += L
            continue
        # yerleşim
        lay = _phrase_at(F, i, LAYOUTS)
        if lay:
            plan.layout = lay[0]
            mark(i, i + lay[1])
            i += lay[1]
            continue
        # çam / cam
        if t.startswith("cam") and suffix_ok(t[3:], "back") and not (i + 1 < n and F[i + 1].startswith("agac")):
            if N[i].startswith("çam"):
                new_item("pine", N[i], i)
            else:
                mods().material = ("cam", "cam", (186, 222, 240))
            mark(i, i + 1)
            i += 1
            continue
        # sayı
        num = _number_at(F, N, i)
        if num is not None:
            val, L, digit = num
            j = i + L
            nxt = F[j] if j < n else ""
            if nxt.startswith("boyut") and val == 3:          # 3 boyutlu
                mark(i, j + 1)
                plan.marker = True
                i = j + 1
                continue
            dims = [val]
            jj = j
            while jj + 1 < n and F[jj] in ("x", "e", "a", "ye", "ya", "carpi") and _NUM_RE.match(F[jj + 1]):
                dims.append(_num(F[jj + 1]))
                jj += 2
                if len(dims) == 3:
                    break
            if len(dims) >= 2:
                mods().params["dims"] = dims
                mark(i, jj)
                i = jj
                continue
            unit = UNITS.get(nxt)
            if unit is not None:
                val *= unit
                j += 1
                nxt = F[j] if j < n else ""
            meas = _phrase_at(F, j, MEASURES) if j < n else None
            if meas:
                _set_measure(mods(), meas[0], val, plan)
                mark(i, j + meas[1])
                i = j + meas[1]
                continue
            pw = _param_word(nxt) if nxt else None
            if pw:
                pkey, impl = pw
                after = F[j + 1] if j + 1 < n else ""
                ae = _match_entry(after) if after else None
                if pkey == "floors" and nxt in ("kat", "kez") and ae and ae[0].kind == "size":
                    mods().size *= max(0.1, min(5.0, val))           # "iki kat büyük"
                    mark(i, j + 1)
                    i = j + 1
                    continue
                mods().params[pkey] = val
                if pkey == "faces":
                    mods().implied = {4: "tetrahedron", 6: "dice", 8: "octahedron", 12: "dodecahedron",
                                      20: "icosahedron"}.get(int(val), "dice")
                elif impl:
                    mods().implied = mods().implied or impl
                mark(i, j + 1)
                i = j + 1
                continue
            if unit is not None:
                mods().params["size"] = val
                mark(i, j)
                i = j
                continue
            if L == 1 and t in AMBIG_NUM and not _next_is_shapey(F, j):
                i += 1
                continue
            if nxt in ("tane", "adet", "parca", "taneyi", "adedi"):
                j += 1
            if t == "bir" and L == 1:
                if mods().count is None:
                    mods().count = 1
            else:
                mods().count = int(round(val))
                mods().count_explicit = True
            mark(i, j)
            i = j
            continue
        m = _NUMUNIT_RE.match(t)
        if m:
            val = _num(m.group(1)) * UNITS[m.group(2)]
            meas = _phrase_at(F, i + 1, MEASURES) if i + 1 < n else None
            if meas:
                _set_measure(mods(), meas[0], val, plan)
                mark(i, i + 1 + meas[1])
                i += 1 + meas[1]
            else:
                mods().params["size"] = val
                mark(i, i + 1)
                i += 1
            continue
        if _DIMS_RE.match(t):
            mods().params["dims"] = [_num(x) for x in t.split("x")]
            mark(i, i + 1)
            i += 1
            continue
        # ölçü sözcüğü + sayı ("yarıçapı 2", "yüksekliği 5 cm")
        meas = _phrase_at(F, i, MEASURES)
        if meas:
            key, L = meas
            j = i + L
            if j < n and F[j] in ("ise", "olarak"):
                j += 1
            nm = _number_at(F, N, j) if j < n else None
            if nm is not None:
                val = nm[0]
                j2 = j + nm[1]
                if j2 < n and F[j2] in UNITS:
                    val *= UNITS[F[j2]]
                    j2 += 1
                _set_measure(mods(), key, val, plan)
                mark(i, j2)
                i = j2
                continue
            mu = _NUMUNIT_RE.match(F[j]) if j < n else None
            if mu:
                _set_measure(mods(), key, _num(mu.group(1)) * UNITS[mu.group(2)], plan)
                mark(i, j + 1)
                i = j + 1
                continue
        # renk: hex
        hm = _HEX_RE.match(t)
        if hm:
            h = hm.group(1)
            if len(h) == 3:
                h = "".join(c * 2 for c in h)
            mods().color = ("#" + h, (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))
            mark(i, i + 1)
            i += 1
            continue
        # "açık"/"koyu" + renk
        if t in ("acik", "koyu", "soluk") and i + 1 < n and _match_multi(F, i, ("color",)) is None:
            e1 = _match_entry(F[i + 1])
            if e1 and e1[0].kind == "color":
                disp, rgb = e1[0].value
                mods().color = ("%s %s" % (N[i], disp), _tint(rgb, 1.45 if t != "koyu" else 0.6))
                mark(i, i + 2)
                i += 2
                continue
        # şekil / renk / malzeme / boyut (çok sözcüklü önce)
        ent: Optional[_Entry] = None
        L = 1
        suf = ""
        m2 = _match_multi(F, i, ("shape", "color", "material", "size"))
        if m2:
            ent, L = m2
            suf = F[i + L - 1][len(ent.words[-1]):]
        else:
            m1 = _match_entry(t)
            if m1:
                ent, suf = m1
        if ent is not None and ent.kind == "shape" and ent.value == "disk" and i + 1 < n and \
                F[i + 1].startswith(("sekl", "bicim", "halin")):
            ent = None
        if ent is None:
            i += 1
            continue
        mark(i, i + L)
        if ent.kind == "shape":
            key = ent.value
            md = mods()
            if md.implied and key in ("dice", "cube") and md.params.get("faces") not in (None, 6):
                key = md.implied
            if key == "text" and text_value is None:
                text_value = _text_after(N, i + L) or _text_before(N, i)
                if text_value:
                    _consume_text(N, used, text_value)
            if key == "molecule" and items and items[-1].key == "molecule" and items[-1].pos >= i - 3:
                i += L
                continue
            if suf.startswith(("ler", "lar")) and md.count is None:
                md.count = 4 if key == "chair" else 3
            if key == "pine" and "variant" not in md.params and i > 0 and F[i - 1] in ("yilbasi", "noel"):
                md.params["variant"] = "xmas"
                mark(i - 1, i)
            new_item(key, " ".join(N[i:i + L]), i)
        elif ent.kind == "color":
            mods().color = ent.value
        elif ent.kind == "material":
            mods().material = ent.value
        elif ent.kind == "size":
            w, (s, sx, sy, sz) = ent.value
            if i > 0 and F[i - 1] in ("cok", "asiri", "epey", "very"):
                s = s ** 1.4
                sx, sy, sz = sx ** 1.4, sy ** 1.4, sz ** 1.4
                mark(i - 1, i)
            md = mods()
            md.size *= s
            md.stretch = [md.stretch[0] * sx, md.stretch[1] * sy, md.stretch[2] * sz]
            md.size_words.append(SIZE_DISPLAY.get(w, w))
        elif ent.kind == "gon":
            mods().params["sides"] = ent.value
            mods().implied = mods().implied or "prism"
        i += L

    end_clause()
    md = mods()
    if md.implied and not items:
        it = Item(key=md.implied, pos=n, clause=st["clause"], implied=True)
        md.apply(it)
        items.append(it)
    elif not md.empty() and items:
        md.apply(items[-1], only_unset=True)

    for it in items:
        if "dims" in it.params and it.key in ("maze", "chessboard", "city"):
            it.params["n"] = int(round(it.params["dims"][0]))
        if it.key == "text":
            it.params["text"] = (text_value or "NEXUS").strip()[:40] or "NEXUS"
        if "faces" in it.params and it.key in ("dice", "cube"):
            alt = {4: "tetrahedron", 8: "octahedron", 12: "dodecahedron", 20: "icosahedron"}.get(int(it.params["faces"]))
            if alt:
                it.key = alt
        if it.count > MAX_COUNT:
            plan.notes.append("%s sayısı %d ile sınırlandı (istenen: %d)." % (SHAPES[it.key].name, MAX_COUNT, it.count))
            it.count = MAX_COUNT
        it.count = max(1, it.count)

    for (r, anc, dep) in rel_pairs:
        if 0 <= anc < len(items) and 0 <= dep < len(items) and anc != dep and items[dep].relation is None \
                and items[anc].anchor != dep:
            items[dep].relation = r
            items[dep].anchor = anc
    plan.items = items
    plan.text_value = text_value

    for it in items:
        s = describe_item(it)
        if it.relation is not None and it.anchor is not None:
            s += " — %s %s" % (_genitive(SHAPES[items[it.anchor].key].name), REL_TEXT[it.relation])
        plan.understood.append(s)
    if plan.layout:
        plan.understood.append("yerleşim: " + LAYOUT_TEXT[plan.layout])
    if plan.ground:
        plan.understood.append("zemin: " + GROUND_TEXT.get(plan.ground, plan.ground))
    if plan.formats:
        plan.understood.append("biçim: " + ", ".join(f.upper() for f in plan.formats))
    seen = set()
    for k in range(n):
        t = F[k]
        if used[k] or t == "," or t in STOP or t in MARKERS_STRONG or _MODEL_RE.match(t) or _is_create(t):
            continue
        if _NUM_RE.match(t) or t in QUESTION_PARTICLES or t in CAPABILITY_WORDS or len(t) < 2:
            continue
        if t in _suffixes() and k > 0 and used[k - 1]:
            continue
        if N[k] not in seen:
            seen.add(N[k])
            plan.unknown.append(N[k])
    return plan


def _shape_ahead(F: List[str], j: int) -> bool:
    for t in F[j:]:
        e = _match_entry(t)
        if e and e[0].kind == "shape" and e[0].value != "plane":
            return True
        if _match_multi(F, F.index(t), ("shape",)):
            return True
    return False


SIZE_DISPLAY = {"big": "büyük", "large": "büyük", "huge": "dev", "small": "küçük", "tiny": "minik", "tall": "uzun",
                "thin": "ince", "wide": "geniş"}


def _set_measure(mods: _Mods, key: str, val: float, plan: Plan) -> None:
    if val > 50:
        plan.notes.append("Ölçü %s birimden 50 birime indirildi." % _fmt(val))
        val = 50.0
    if val <= 0:
        return
    if key == "dia":
        mods.params["r"] = val / 2.0
    else:
        mods.params[key] = val


def _tint(rgb: RGB, f: float) -> RGB:
    if f >= 1.0:
        k = min(1.0, f - 1.0)
        return (int(rgb[0] + (255 - rgb[0]) * k), int(rgb[1] + (255 - rgb[1]) * k), int(rgb[2] + (255 - rgb[2]) * k))
    return (int(rgb[0] * f), int(rgb[1] * f), int(rgb[2] * f))


def _next_is_shapey(F: List[str], j: int) -> bool:
    """Belirsiz sayı sözcüğünden sonra şekil / renk / boyut ya da 'tane' gelir mi?"""
    for k in range(j, min(len(F), j + 3)):
        t = F[k]
        if t in ("tane", "adet"):
            return True
        e = _match_entry(t)
        if e and e[0].kind in ("shape", "color", "size", "material"):
            return True
        if not (t in STOP):
            return False
    return False


_TEXT_STOP = {"yaz", "yap", "olustur", "uret", "ciz", "modelle", "hazirla", "olsun", "seklinde", "3d", "3b", "ile",
              "ve", "harflerle", "harfleriyle", "stl", "obj", "gltf", "olarak", "icin", "bir", "buyuk", "kucuk"}


def _text_after(N: List[str], j: int) -> Optional[str]:
    """'yazı NEXUS' biçiminde yazıdan sonra gelen 1-4 sözcük."""
    words: List[str] = []
    for k in range(j, min(len(N), j + 4)):
        w = N[k]
        f = fold_word(w)
        if w == "," or f in _TEXT_STOP or _is_create(f) or f.startswith("qqq") or f in CONJ:
            break
        e = _match_entry(f)
        if e and e[0].kind in ("color", "size", "material", "shape"):
            break
        words.append(w)
    return " ".join(words) if words else None


def _text_before(N: List[str], i: int) -> Optional[str]:
    """'nexus yazısı' biçiminde yazıdan önceki sözcük."""
    if i == 0:
        return None
    w = N[i - 1]
    f = fold_word(w)
    if w == "," or f in STOP or f in MARKERS_STRONG or f in _TEXT_STOP or _match_entry(f) or _NUM_RE.match(f):
        return None
    return w


def _consume_text(N: List[str], used: List[bool], text: str) -> None:
    ws = set(text.split())
    for k in range(len(N)):
        if not used[k] and N[k] in ws:
            used[k] = True
