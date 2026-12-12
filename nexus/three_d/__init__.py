"""nexus/three_d — nexus-3d: kural tabanlı (prosedürel) metinden 3B model motoru.

Sinir ağı yoktur: kapalı ama geniş bir şekil/nesne sözlüğünü, sayıları, renkleri, boyutları
ve yerleşimleri anlayıp gerçek dosyalar üretir: OBJ + MTL, STL (ikili), glTF 2.0, PNG önizleme
ve kendi başına çalışan WebGL görüntüleyici (HTML).

Genel API:
    build_scene(text, seed=None) -> Optional[Scene]
    shapes() -> List[(anahtar, Türkçe açıklama)]
    export(scene, out_stem=None, formats=(...)) -> Dict[biçim, Path]
    render_rgb(scene, width, height, yaw_deg=35, pitch_deg=25, distance=None, background=None) -> bytes
    render_png(scene, path, width=480, height=360, **kw) -> Path
    scene_json(scene) -> dict
    viewer_js() -> str           # window.NexusViewer.mount(canvas, sceneJson, options)
    viewer_html(scene) -> str
    handle(text, state=None) -> Optional[Reply]   # source="3d"
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .mesh import Mesh, Part, Scene, Vec

__all__ = ["Mesh", "Part", "Scene", "Vec", "build_scene", "shapes", "export", "render_rgb", "render_png",
           "scene_json", "viewer_js", "viewer_html", "handle", "capabilities", "DEFAULT_FORMATS"]

DEFAULT_FORMATS = ("obj", "stl", "gltf", "html", "png")


def build_scene(text: str, seed: Optional[int] = None) -> Optional[Scene]:
    """Türkçe istemden sahne kurar; tanınan şekil yoksa None."""
    from .build import build_scene as _b
    return _b(text, seed)


def shapes() -> List[Tuple[str, str]]:
    """(anahtar, Türkçe açıklama) listesi."""
    from .objects import shape_list
    return shape_list()


def export(scene: Scene, out_stem: Optional[Path] = None,
           formats: Sequence[str] = DEFAULT_FORMATS) -> Dict[str, Path]:
    """Sahneyi istenen biçimlerde yazar; {biçim: yol} döndürür ("obj" varsa "mtl" de eklenir)."""
    from .exporters import export as _e
    return _e(scene, out_stem, formats)


def render_rgb(scene: Scene, width: int, height: int, yaw_deg: float = 35.0, pitch_deg: float = 25.0,
               distance: Optional[float] = None, background: Optional[Tuple[int, int, int]] = None) -> bytes:
    """Yazılım rasterleştirici: width*height*3 baytlık RGB (yukarıdan aşağı satırlar)."""
    from .render import render_rgb as _r
    return _r(scene, width, height, yaw_deg, pitch_deg, distance, background)


def render_png(scene: Scene, path: Any, width: int = 480, height: int = 360, **kw: Any) -> Path:
    from .render import render_png as _r
    return _r(scene, path, width, height, **kw)


def scene_json(scene: Scene) -> dict:
    from .exporters import scene_json as _s
    return _s(scene)


def viewer_js() -> str:
    from .viewer import viewer_js as _v
    return _v()


def viewer_html(scene: Scene) -> str:
    from .viewer import viewer_html as _v
    return _v(scene)


def capabilities() -> str:
    from .skill import capabilities as _c
    return _c()


def handle(text: str, state: Optional[dict] = None) -> Any:
    """Beceri giriş noktası: 3B oluşturma isteği değilse None, öyleyse Reply (source="3d")."""
    from .skill import handle as _h
    return _h(text, state)
