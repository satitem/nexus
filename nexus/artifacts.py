"""nexus/artifacts.py — alt sistemlerin ortak yanıt biçimi.

Her beceri modülü (codegen, devtools, three_d, webgen, webaccess, vocab60k ...)
şu imzayla bir giriş noktası sunar:

    handle(text: str, state: Optional[dict] = None) -> Optional[Reply]

İstek o modüle ait değilse None döner. `state`, motorun sohbet boyunca taşıdığı
değiştirilebilir sözlüktür (ör. son üretilen kodun dili ve görevi).
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Artifact:
    """Yanıtla birlikte üretilen somut çıktı (kod, 3B model, web sayfası, video ...)."""

    kind: str                                   # "code" | "3d" | "web" | "video" | "file"
    title: str = ""
    path: Optional[str] = None                  # ana dosyanın yolu (varsa)
    files: Dict[str, str] = field(default_factory=dict)   # biçim -> yol: obj, mtl, stl, html, gif, mp4, png
    lang: Optional[str] = None                  # kind == "code": dil anahtarı ("python")
    code: Optional[str] = None                  # kind == "code": kaynak kod
    data: Optional[Dict[str, Any]] = None       # görüntüleyici verisi (ör. 3B sahne JSON'u)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Reply:
    """Bir alt sistemin ürettiği yanıt."""

    text: str                                   # Markdown metin
    artifacts: List[Artifact] = field(default_factory=list)
    source: str = ""                            # "codegen" | "devtools" | "3d" | "webgen" | "web" | "vocab" | "kb" ...

    def to_dict(self) -> Dict[str, Any]:
        return {"text": self.text, "source": self.source,
                "artifacts": [a.to_dict() for a in self.artifacts]}
