"""nexus'un kendi modelleri — dış model yok.

nexus hiçbir dış LLM kullanmaz. Buradaki
dört model, nexus'un kendi yerel motorunun farklı yapılandırmalarıdır: hangi
alt sistemin devreye gireceğini, aramanın kaç adayı değerlendireceğini ve
yanıtın ne kadar ayrıntılı olacağını belirlerler.

Hepsi aynı çekirdeği paylaşır:
  * olgu tablosu   (facts.py — 660 kayıt)
  * bilgi kartları (knowledge.py — 105 kart)
  * morfoloji      (morphology.py — 1540 kök)
  * aritmetik      (answer.py — ifade değerlendirici)

Bellek: veri yapılarının tamamı 1 MB'ın altında (ölçüldü: ~0.3 MB). Baskın
maliyet Python yorumlayıcısının kendisidir (~25 MB).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

BASE_RAM_MB = 25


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
        return " + ".join(parts) or "yok"


MODELS: List[NexusModel] = [
    NexusModel(
        key="nexus-mini",
        name="nexus-mini",
        tagline="Hızlı olgu motoru",
        ram_mb=BASE_RAM_MB + 1,
        speed="★★★★★",
        depth="★★☆☆☆",
        use_facts=True,
        use_kb=False,
        use_morph=False,
        use_math=True,
        search_depth=0,
        code_bias=False,
        description="Sadece olgu tablosu + aritmetik. En hızlı, en az bellek.",
    ),
    NexusModel(
        key="nexus-core",
        name="nexus-core",
        tagline="Dengeli tam motor",
        ram_mb=BASE_RAM_MB + 2,
        speed="★★★★☆",
        depth="★★★☆☆",
        use_facts=True,
        use_kb=True,
        use_morph=True,
        use_math=True,
        search_depth=2,
        code_bias=False,
        description="Tüm alt sistemler açık. Varsayılan model.",
    ),
    NexusModel(
        key="nexus-code",
        name="nexus-code",
        tagline="Kod ve komut modu",
        ram_mb=BASE_RAM_MB + 3,
        speed="★★★★☆",
        depth="★★★★☆",
        use_facts=True,
        use_kb=True,
        use_morph=True,
        use_math=True,
        search_depth=3,
        code_bias=True,
        description="Kod/komut kartlarını öne alır; dil ve kısıt sorularında ayrıntılı.",
    ),
    NexusModel(
        key="nexus-deep",
        name="nexus-deep",
        tagline="Derin çözümleme",
        ram_mb=BASE_RAM_MB + 4,
        speed="★★★☆☆",
        depth="★★★★★",
        use_facts=True,
        use_kb=True,
        use_morph=True,
        use_math=True,
        search_depth=4,
        code_bias=False,
        description="En geniş arama; ilgili kartları da yanıta ekler.",
    ),
]

DEFAULT_MODEL = "nexus-core"


def get_model(key_or_index: str) -> Optional[NexusModel]:
    """'2', 'nexus-core' veya 'core' gibi girdilerden modeli bulur."""
    s = str(key_or_index).strip().lower()
    if s.isdigit():
        i = int(s) - 1
        return MODELS[i] if 0 <= i < len(MODELS) else None
    for m in MODELS:
        if s in (m.key, m.key.replace("nexus-", ""), m.name.lower()):
            return m
    return None


def default_model() -> NexusModel:
    return get_model(DEFAULT_MODEL) or MODELS[0]


def ram_note(model: NexusModel) -> str:
    return (f"{model.name}: ~{model.ram_mb} MB RAM "
            f"(Python tabanı {BASE_RAM_MB} MB + veri <1 MB)")


def all_keys() -> List[str]:
    return [m.key for m in MODELS]
