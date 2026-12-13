"""nexus'un kendi modelleri — dış model yok.

nexus hiçbir dış LLM kullanmaz. Buradaki sekiz model, nexus'un kendi yerel motorunun farklı
yapılandırmalarıdır: hangi alt sistemlerin ve becerilerin devreye gireceğini, aramanın kaç
adayı değerlendireceğini ve yanıtın ne kadar ayrıntılı olacağını belirlerler.

Sohbet modelleri (nexus-mini, nexus-core, nexus-code, nexus-deep — hepsi 0.2) aynı çekirdeği paylaşır:
  * olgu tablosu   (facts.py — 660 kayıt)
  * bilgi kartları (answer.py — 57 klasik kart + nexus/kb — 345 kart = 402 kart)
  * morfoloji      (morphology.py — 1540 Türkçe + 521 İngilizce kök)
  * aritmetik      (answer.py — güvenli ifade değerlendirici)
ve sırayla şu becerileri dener (skills.py): video, 3B, web sayfası, kod (135 programlama dili),
geliştirici araçları, yerel Vikipedi, web erişimi (isteğe bağlı), sözlük (60 bin temel + 500 bin ek
kelime). Yazım hataları (spell.py) her modelde yönlendirmeden önce düzeltilir.

Üretim modelleri her mesajı tek bir beceriye yollar:
  * nexus-video — prosedürel metinden videoya (GIF, ffmpeg varsa MP4)
  * nexus-3d    — prosedürel metinden 3B modele (OBJ/MTL, STL, glTF, PNG, WebGL görüntüleyici)
  * nexus-musix — makam/usul kurallarıyla (eğitilmişse kendi sinir ağıyla) Türkçe şarkı
                  (WAV, ffmpeg varsa MP3, MIDI, güfte)
  * nexus-foto  — kendi sinir ağıyla Türkçe istemden 32×32 fotoğraf (110 konu, PNG; ağ yoksa ya da
                  konu bilinmiyorsa nexus-video'nun kurallı sahne motoruyla tek kare)

Bellek (Windows, Python 3.14, çalışma kümesi ölçüldü): Python + motor ~19 MB; beceriler
yalnızca ilk kullanımda yüklenir. `ram_mb`, modelin tüm becerileri bir kez kullanıldıktan
sonraki yaklaşık kalıcı RSS değeridir.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

# Ölçüldü: boş Python ~15 MB + `import nexus.answer` (olgu, kart, morfoloji) ~4 MB.
BASE_RAM_MB = 19

# Beceri adları (skills.SKILL_MODULES anahtarları) ve dağıtım sırası.
CHAT_SKILLS: Tuple[str, ...] = ("video", "three_d", "music", "photo", "webgen", "codegen", "devtools", "wiki", "webaccess", "vocab")

KIND_LABELS: Dict[str, str] = {"chat": "sohbet", "video": "video", "3d": "3B", "music": "müzik",
                               "photo": "fotoğraf"}

SKILL_LABELS: Dict[str, str] = {
    "video": "video",
    "three_d": "3B",
    "music": "müzik",
    "photo": "fotoğraf",
    "webgen": "sayfa",
    "codegen": "kod",
    "devtools": "araçlar",
    "wiki": "vikipedi",
    "webaccess": "web",
    "vocab": "sözlük",
}


@dataclass(frozen=True)
class NexusModel:
    """nexus'un kendi motor yapılandırması."""

    key: str
    name: str
    tagline: str
    ram_mb: int
    speed: str
    depth: str
    use_facts: bool
    use_kb: bool
    use_morph: bool
    use_math: bool
    search_depth: int
    code_bias: bool
    description: str
    # v1.5.0 — varsayılanlı yeni alanlar (eski çağrılar bozulmaz)
    kind: str = "chat"                      # "chat" | "video" | "3d" | "music" | "photo"
    skills: Tuple[str, ...] = ()            # dağıtım sırasıyla açık beceriler
    web_fallback: bool = False              # yerelde cevap yoksa webaccess.fallback denenebilir
    artifacts: bool = True                  # dosya üretebilir (kod dosyası, sayfa, 3B, video)
    examples: Tuple[str, ...] = ()          # arayüzler için örnek istemler
    version: str = ""                       # model sürümü (sohbet modelleri 0.2); ad yanında gösterilir
    spell_depth: int = 1                    # yazım düzeltme derinliği: 1 = tek harf hatası, 2 = iki harfe kadar

    @property
    def display(self) -> str:
        """Görünen ad: 'nexus-code 0.2' (sürümsüz modellerde yalnız anahtar)."""
        return f"{self.key} {self.version}" if self.version else self.key

    @property
    def subsystems(self) -> str:
        parts = []
        if self.use_facts:
            parts.append("olgu")
        if self.use_kb:
            parts.append("kart")
        if self.use_morph:
            parts.append("morfoloji")
        if self.use_math:
            parts.append("aritmetik")
        for s in self.skills:
            label = SKILL_LABELS.get(s, s)
            if label not in parts:
                parts.append(label)
        return " + ".join(parts) or "yok"

    @property
    def kind_label(self) -> str:
        """Türkçe tür adı: sohbet / video / 3B."""
        return KIND_LABELS.get(self.kind, self.kind)

    @property
    def forced_skill(self) -> Optional[str]:
        """Üretim modellerinde her mesajın gittiği beceri; sohbet modellerinde None."""
        if self.kind == "video":
            return "video"
        if self.kind == "3d":
            return "three_d"
        if self.kind == "music":
            return "music"
        if self.kind == "photo":
            return "photo"
        return None


MODELS: List[NexusModel] = [
    NexusModel(
        key="nexus-mini",
        name="nexus-mini 0.2",
        tagline="Hızlı olgu motoru",
        ram_mb=41,
        speed="★★★★★",
        depth="★★☆☆☆",
        use_facts=True,
        use_kb=False,
        use_morph=False,
        use_math=True,
        search_depth=0,
        code_bias=False,
        description=("Olgu tablosu + aritmetik + geliştirici araçları + 60.000 kelimelik sözlük. "
                     "Dosya üretmez; en hızlı, en az bellek."),
        kind="chat",
        skills=("devtools", "wiki", "vocab"),
        web_fallback=False,
        artifacts=False,
        examples=("200'ün %15'i", "base64 kodla: merhaba", "5 km kaç mil", "anagram: kitap"),
        version="0.2",
        spell_depth=1,
    ),
    NexusModel(
        key="nexus-core",
        name="nexus-core 0.2",
        tagline="Dengeli tam motor",
        ram_mb=67,
        speed="★★★★☆",
        depth="★★★☆☆",
        use_facts=True,
        use_kb=True,
        use_morph=True,
        use_math=True,
        search_depth=2,
        code_bias=False,
        description=("Tüm alt sistemler ve beceriler açık: kod (135 dil), web sayfası, 3B model, "
                     "video, geliştirici araçları, sözlük; web yalnızca açıkça istenince. "
                     "Varsayılan model."),
        kind="chat",
        skills=CHAT_SKILLS,
        web_fallback=False,
        artifacts=True,
        examples=("python'da fibonacci yaz", "hesap makinesi sitesi yap", "3d kırmızı küp yap",
                  "react nedir"),
        version="0.2",
        spell_depth=2,
    ),
    NexusModel(
        key="nexus-code",
        name="nexus-code 0.2",
        tagline="135 dilde kod ve komut modu",
        ram_mb=67,
        speed="★★★★☆",
        depth="★★★★☆",
        use_facts=True,
        use_kb=True,
        use_morph=True,
        use_math=True,
        search_depth=3,
        code_bias=True,
        description=("135 programlama dilinde çalışan kod, dil karşılaştırma ve sözdizimi; kod "
                     "kartlarını öne alır. Yerelde cevap yoksa (web açıksa) Vikipedi'ye bakar."),
        kind="chat",
        skills=CHAT_SKILLS,
        web_fallback=True,
        artifacts=True,
        examples=("rust'ta for döngüsü", "go ve rust farkı", "java'da asal sayı bulan program yaz",
                  "hangi dilleri biliyorsun"),
        version="0.2",
        spell_depth=2,
    ),
    NexusModel(
        key="nexus-deep",
        name="nexus-deep 0.2",
        tagline="Derin çözümleme",
        ram_mb=67,
        speed="★★★☆☆",
        depth="★★★★★",
        use_facts=True,
        use_kb=True,
        use_morph=True,
        use_math=True,
        search_depth=4,
        code_bias=False,
        description=("En geniş kart araması; ilgili kartları da yanıta ekler. Yerelde cevap "
                     "yoksa (web açıksa) Vikipedi'ye bakar."),
        kind="chat",
        skills=CHAT_SKILLS,
        web_fallback=True,
        artifacts=True,
        examples=("dijkstra algoritması nasıl çalışır", "kubernetes nedir", "CORS hatası",
                  "SOLID prensipleri"),
        version="0.2",
        spell_depth=2,
    ),
    NexusModel(
        key="nexus-video",
        name="nexus-video",
        tagline="Metinden video (prosedürel)",
        ram_mb=40,
        speed="★★☆☆☆",
        depth="★★★☆☆",
        use_facts=False,
        use_kb=False,
        use_morph=False,
        use_math=False,
        search_depth=0,
        code_bias=False,
        description=("Her mesaj bir video istemidir: sahneler, hava olayları, nesneler, yazılar ve "
                     "3B çekimler kurallarla canlandırılır; GIF (ffmpeg varsa MP4) üretir. İsteğe bağlı "
                     "kendi sinir ağı (~10,8 M parametre) anlaşılmayan kelimeleri sözlüğe eşler."),
        kind="video",
        skills=("video",),
        web_fallback=False,
        artifacts=True,
        examples=("gün batımında denizde yüzen bir tekne", "dönen kırmızı küp",
                  "'Merhaba Dünya' yazısı neon", "gece şehirde yağmur, sonra gökkuşağı"),
    ),
    NexusModel(
        key="nexus-3d",
        name="nexus-3d",
        tagline="Metinden 3B model (prosedürel)",
        ram_mb=32,
        speed="★★★★☆",
        depth="★★★☆☆",
        use_facts=False,
        use_kb=False,
        use_morph=False,
        use_math=False,
        search_depth=0,
        code_bias=False,
        description=("Her mesaj bir 3B istemidir: şekiller, nesneler, renkler, ölçüler ve yerleşimler "
                     "kurallarla modellenir; OBJ/MTL, STL, glTF, PNG ve WebGL görüntüleyici üretir. "
                     "İsteğe bağlı kendi sinir ağı (~10,8 M parametre) anlaşılmayan kelimeleri sözlüğe eşler."),
        kind="3d",
        skills=("three_d",),
        web_fallback=False,
        artifacts=True,
        examples=("kırmızı bir küp", "bir masa ve dört sandalye", "stl olarak 20 dişli çark",
                  "ev ve bahçesinde iki ağaç"),
    ),
    NexusModel(
        key="nexus-musix",
        name="nexus-musix",
        tagline="Türkçe şarkı besteler (makam + usul)",
        ram_mb=71,
        speed="★★★☆☆",
        depth="★★★☆☆",
        use_facts=False,
        use_kb=False,
        use_morph=False,
        use_math=False,
        search_depth=0,
        code_bias=False,
        description=("Her mesaj bir şarkı istemidir: makam (hicaz, uşşak, rast ...), usul (aksak, sofyan ...), "
                     "tempo, çalgı ve güfte anlaşılır; zemin-nakarat-meyan yapısında 53 komalı melodi ve "
                     "usul vuruşları üretilir. Ney/ud/kanun sesleri kendi sentezleyicisiyle çalınır: WAV, "
                     "ffmpeg varsa MP3, MIDI ve güfte (.lrc). İsteğe bağlı kendi sinir ağı (~10,8 M parametre, "
                     "SymbTr makam müziği derlemiyle eğitilir) melodiyi besteler; insan sesiyle söyleme yoktur."),
        kind="music",
        skills=("music",),
        web_fallback=False,
        artifacts=True,
        examples=("hicaz makamında hüzünlü bir şarkı", "uşşak aksak şarkı yap, ud ile",
                  "rast sofyan neşeli şarkı, sözleri: \"Sabah oldu uyan gönül\"", "nihavend 60 saniye kanun"),
    ),
    NexusModel(
        key="nexus-foto",
        name="nexus-foto",
        tagline="Türkçe istemden fotoğraf (kendi sinir ağı)",
        ram_mb=85,
        speed="★★★☆☆",
        depth="★★☆☆☆",
        use_facts=False,
        use_kb=False,
        use_morph=False,
        use_math=False,
        search_depth=0,
        code_bias=False,
        description=("Her mesaj bir fotoğraf istemidir. Kendi sinir ağı (~10,8 M parametre, CIFAR-10/100 ile "
                     "sıfırdan eğitilir) 110 konuda (kedi, köpek, at, uçak, gül, deniz, dağ ...) 32×32 piksellik "
                     "fotoğrafı piksel piksel üretir; nexus 4K'ya (3840×3840) büyütüp PNG olarak verir (varsayılan 4 aday). "
                     "Ağ yoksa ya da konu bilinmiyorsa sahne nexus-video'nun kurallı çizim motoruyla çizilir."),
        kind="photo",
        skills=("photo",),
        web_fallback=False,
        artifacts=True,
        examples=("kedi fotoğrafı yap", "bir gül resmi çiz", "9 tane at fotoğrafı", "denizde gemi fotoğrafı"),
    ),
]

DEFAULT_MODEL = "nexus-core"

_ALIASES: Dict[str, str] = {
    "musix": "nexus-musix",
    "muzik": "nexus-musix",
    "müzik": "nexus-musix",
    "music": "nexus-musix",
    "foto": "nexus-foto",
    "fotograf": "nexus-foto",
    "fotoğraf": "nexus-foto",
    "photo": "nexus-foto",
    "resim": "nexus-foto",
    "3b": "nexus-3d",
    "nexus-3b": "nexus-3d",
    "kod": "nexus-code",
    "derin": "nexus-deep",
}


def get_model(key_or_index: str) -> Optional[NexusModel]:
    """'2', 'nexus-core', 'core', 'video', '3d' gibi girdilerden modeli bulur."""
    s = str(key_or_index).strip().lower()
    if not s:
        return None
    if s.isdigit():
        i = int(s) - 1
        return MODELS[i] if 0 <= i < len(MODELS) else None
    s = re.sub(r"[\s-]*v?0\.2$", "", s)          # "nexus-code 0.2", "deep-0.2" -> sürümsüz anahtar
    s = _ALIASES.get(s, s)
    for m in MODELS:
        if s in (m.key, m.key.replace("nexus-", ""), m.name.lower()):
            return m
    return None


def default_model() -> NexusModel:
    return get_model(DEFAULT_MODEL) or MODELS[0]


def chat_models() -> List[NexusModel]:
    """Yalnızca sohbet türündeki modeller (web arayüzündeki 'hepsine sor' için)."""
    return [m for m in MODELS if m.kind == "chat"]


def ram_note(model: NexusModel) -> str:
    return (f"{model.name}: ~{model.ram_mb} MB RAM (ölçüldü; Python + motor ~{BASE_RAM_MB} MB, "
            f"beceriler ilk kullanımda yüklenir)")


def all_keys() -> List[str]:
    return [m.key for m in MODELS]
