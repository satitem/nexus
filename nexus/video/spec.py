"""nexus/video/spec.py — istemden çıkarılan video tanımı (veri sınıfları)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

Color = Tuple[int, int, int]


@dataclass
class ActorSpec:
    """Sahnedeki bir aktör (top, araba, kuş ...)."""

    kind: str
    label: str
    count: int = 1
    color: Optional[Color] = None
    color_name: str = ""
    size: float = 1.0
    motions: List[str] = field(default_factory=list)
    direction: int = 1           # +1 soldan sağa, -1 sağdan sola
    variant: str = ""            # ör. "pine", "ship", "flock"


@dataclass
class GraphicSpec:
    """Yazı ve hareketli grafik (başlık, geri sayım, yükleniyor çubuğu ...)."""

    kind: str                    # title | countdown | loading | bars | logo
    text: str = ""
    mode: str = ""               # fade | typewriter | neon | marquee | credits | wave | bounce | blink | grow
    number: int = 0
    color: Optional[Color] = None


@dataclass
class ShotSpec:
    """Tek çekim: ortam + efektler + aktörler + grafikler + kamera."""

    text: str = ""
    sky: Optional[str] = None
    terrain: Optional[str] = None
    effects: List[str] = field(default_factory=list)
    actors: List[ActorSpec] = field(default_factory=list)
    graphics: List[GraphicSpec] = field(default_factory=list)
    model3d: Optional[str] = None       # nexus-3d'ye verilecek alt istem
    model3d_label: str = ""
    model3d_color: Optional[Color] = None
    explicit3d: bool = False            # istemde '3d / 3 boyutlu' geçti
    camera: List[str] = field(default_factory=list)
    motions: List[str] = field(default_factory=list)
    seconds: float = 0.0
    understood: List[str] = field(default_factory=list)

    def has_content(self) -> bool:
        return bool(self.sky or self.terrain or self.effects or self.actors or self.graphics
                    or self.model3d)


@dataclass
class VideoSpec:
    shots: List[ShotSpec]
    width: int = 320
    height: int = 180
    fps: int = 12
    seconds: float = 4.0
    style: str = ""
    seed: int = 0
    title: str = ""
    understood: List[str] = field(default_factory=list)
    unknown: List[str] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    speed: float = 1.0
    want_mp4: bool = False
    want_gif: bool = False
    prompt: str = ""

    @property
    def frames(self) -> int:
        return max(1, int(round(self.seconds * self.fps)))


@dataclass
class VideoResult:
    files: Dict[str, Path]
    width: int
    height: int
    fps: int
    frames: int
    seconds: float
    spec: VideoSpec
    elapsed: float
    notes: List[str] = field(default_factory=list)
    out_width: int = 0          # MP4/afiş boyutu (4K büyütüldüyse 3840...); 0 = width
    out_height: int = 0

    @property
    def size_text(self) -> str:
        ow, oh = self.out_width or self.width, self.out_height or self.height
        if (ow, oh) == (self.width, self.height):
            return "%d×%d" % (ow, oh)
        return "%d×%d (4K; %d×%d çizildi)" % (ow, oh, self.width, self.height)
