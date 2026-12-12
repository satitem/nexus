"""nexus/webgen/kinds/scene.py — 3B sahneli sayfa: nexus-3d görüntüleyicisini gömer, yoksa CSS 3B küp."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional, Tuple

from ...textutil import fold
from ..theme import Page, esc, js
from ._util import opt

# Sayfa 80 KB'ı aşmasın: görüntüleyici JS + sahne JSON'u için bütçe.
_BUDGET = 60000
_DEFAULT_PROMPTS = ("simit", "küp", "küre")
_WEB_WORDS = re.compile(
    r"\b(3d|3 ?b|3 boyutlu|uc boyutlu|web|site\w*|sayfa\w*|html\w*|websitesi|internet|tarayici\w*|"
    r"yap\w*|olustur\w*|hazirla\w*|tasarla\w*|uret\w*|kodla\w*|yaz|istiyorum|bir|olan|iceren|bulunan|"
    r"ile|icin|bana|lutfen|sahne\w*|model\w*|goruntuleyici\w*|webgl|three ?js|tema\w*|koyu|acik|karanlik|"
    r"aydinlik|dark|light|landing|page)\b")


def _round(v: Any) -> Any:
    if isinstance(v, float):
        r = round(v, 3)
        return int(r) if r == int(r) else r
    if isinstance(v, list):
        return [_round(x) for x in v]
    if isinstance(v, tuple):
        return [_round(x) for x in v]
    if isinstance(v, dict):
        return {k: _round(x) for k, x in v.items()}
    return v


def scene_prompt(text: str) -> str:
    """İstemden web kelimelerini atıp 3B motoruna gidecek nesne tarifini çıkarır."""
    f = fold(text or "")
    rest = re.sub(r"\s+", " ", _WEB_WORDS.sub(" ", f)).strip()
    return rest


def load_scene(prompt: str) -> Tuple[Optional[Dict[str, Any]], Optional[str], Optional[str], List[str]]:
    """(sahne JSON'u, görüntüleyici JS'i, srcdoc HTML'i, notlar). nexus-3d yoksa hepsi None."""
    notes: List[str] = []
    try:
        from ... import three_d  # type: ignore  # tembel: yalnızca bu tür için
    except Exception:
        return None, None, None, ["nexus-3d modülü bulunamadı; CSS ile çizilmiş 3B küp kullanıldı."]
    viewer = None
    try:
        if hasattr(three_d, "viewer_js"):
            viewer = three_d.viewer_js()
    except Exception:
        viewer = None
    cands: List[str] = []
    if prompt:
        cands.append(prompt)
    cands.extend(p for p in _DEFAULT_PROMPTS if p not in cands)
    for i, cand in enumerate(cands):
        try:
            scene = three_d.build_scene(cand)
        except Exception:
            scene = None
        if scene is None:
            continue
        if viewer:
            try:
                data = _round(three_d.scene_json(scene))
            except Exception:
                data = None
            if data is not None:
                size = len(json.dumps(data, separators=(",", ":"))) + len(viewer)
                if size <= _BUDGET:
                    if i > 0 and prompt:
                        notes.append("İstediğin sahne sayfaya sığmayacak kadar büyük ya da tanınmadı; "
                                     "örnek bir model gömdüm (tam model için nexus-3d'yi kullan).")
                    return data, viewer, None, notes
                continue
        try:
            doc = three_d.viewer_html(scene)
        except Exception:
            doc = None
        if doc and len(doc) * 1.25 <= _BUDGET:
            return None, None, doc, notes
    notes.append("nexus-3d sahnesi sayfaya gömülemedi; CSS ile çizilmiş 3B küp kullanıldı.")
    return None, None, None, notes


SCENE_CSS = r"""
.s3-hero{padding:clamp(2rem,6vw,4rem) 0}
.s3-grid{display:grid;gap:2rem;align-items:center}
@media (min-width:900px){.s3-grid{grid-template-columns:1fr 1.25fr}}
.s3-hero h1{margin:.8rem 0 .5rem}
.viewer{position:relative;aspect-ratio:4/3;border-radius:22px;overflow:hidden;border:1px solid var(--border);background:radial-gradient(circle at 50% 35%,rgba(var(--accent-rgb),.25),transparent 65%),var(--bg-soft);box-shadow:0 30px 70px rgba(0,0,0,.35)}
.viewer canvas,.viewer iframe{display:block;width:100%;height:100%;border:0;touch-action:none}
.v-hint{position:absolute;left:.8rem;bottom:.7rem;font-size:.8rem;color:var(--muted);background:rgba(var(--bg-rgb),.7);padding:.25rem .6rem;border-radius:999px;pointer-events:none}
.parts{list-style:none;padding:0;margin:1rem 0 0;display:flex;flex-wrap:wrap;gap:.4rem}
.parts li{display:flex;align-items:center;gap:.4rem;padding:.25rem .65rem;border-radius:999px;border:1px solid var(--border);background:var(--surface);font-size:.9rem}
.parts i{width:12px;height:12px;border-radius:4px;display:inline-block}
.meta3{display:flex;gap:1.5rem;flex-wrap:wrap;margin-top:1rem;color:var(--muted)}
.meta3 b{color:var(--text)}
.cube-stage{position:absolute;inset:0;display:grid;place-items:center;perspective:900px;cursor:grab;touch-action:none}
.cube{position:relative;width:150px;height:150px;transform-style:preserve-3d;transform:rotateX(-22deg) rotateY(35deg)}
.cube.spin{animation:spin 14s linear infinite}
.cube div{position:absolute;inset:0;border-radius:18px;border:2px solid rgba(255,255,255,.35);background:linear-gradient(135deg,rgba(var(--accent-rgb),.9),rgba(var(--accent2-rgb),.75));box-shadow:inset 0 0 40px rgba(0,0,0,.25);display:grid;place-items:center;color:#fff;font-weight:900;font-size:1.6rem;text-shadow:0 2px 8px rgba(0,0,0,.4)}
.cube .f1{transform:translateZ(75px)}.cube .f2{transform:rotateY(180deg) translateZ(75px)}.cube .f3{transform:rotateY(90deg) translateZ(75px)}
.cube .f4{transform:rotateY(-90deg) translateZ(75px)}.cube .f5{transform:rotateX(90deg) translateZ(75px)}.cube .f6{transform:rotateX(-90deg) translateZ(75px)}
@keyframes spin{from{transform:rotateX(-22deg) rotateY(0)}to{transform:rotateX(-22deg) rotateY(360deg)}}
.feat3 .card h3{margin-top:.2rem}
"""

CUBE_HTML = ('<div class="cube-stage" id="cubeStage" aria-label="Sürükleyerek döndürülebilen 3B küp" role="img">'
             '<div class="cube spin" id="cube"><div class="f1">3B</div><div class="f2">nexus</div><div class="f3">✦</div>'
             '<div class="f4">✦</div><div class="f5"></div><div class="f6"></div></div></div>')

CUBE_JS = r"""
function nxCube(){var st=NX.$("#cubeStage"),cu=NX.$("#cube");if(!st||!cu)return;if(NX.reduced)cu.classList.remove("spin");var rx=-22,ry=35,drag=false,px=0,py=0;
st.addEventListener("pointerdown",function(e){drag=true;px=e.clientX;py=e.clientY;cu.classList.remove("spin");st.setPointerCapture(e.pointerId)});
st.addEventListener("pointermove",function(e){if(!drag)return;ry+=(e.clientX-px)*.5;rx-=(e.clientY-py)*.5;rx=Math.max(-80,Math.min(80,rx));px=e.clientX;py=e.clientY;cu.style.transform="rotateX("+rx+"deg) rotateY("+ry+"deg)"});
["pointerup","pointercancel"].forEach(function(ev){st.addEventListener(ev,function(){drag=false})})}
"""


def build_scene3d(spec: Any) -> Page:
    prompt = opt(spec, "scene_prompt")
    if prompt is None:
        prompt = scene_prompt(opt(spec, "prompt", "") or "")
    data, viewer, doc, notes = load_scene(prompt)
    if isinstance(spec.extra, dict):
        spec.extra["notes"] = list(spec.extra.get("notes") or []) + notes
        spec.extra["engine"] = "nexus-3d" if (data or doc) else "css"
    tris = parts_html = ""
    if data:
        stage = ('<canvas id="view" aria-label="3B model görüntüleyici: sürükleyerek döndür, tekerlekle yakınlaştır"></canvas>'
                 '<span class="v-hint">Sürükle: döndür · Tekerlek: yakınlaştır</span>' + CUBE_HTML.replace('class="cube-stage"', 'class="cube-stage" hidden'))
        parts = data.get("parts") or []
        items = []
        for p in parts[:12]:
            col = p.get("color") or [128, 128, 128]
            try:
                rgb = "rgb(%d,%d,%d)" % tuple(int(c) for c in col[:3])
            except (TypeError, ValueError):
                rgb = "rgb(128,128,128)"
            items.append('<li><i style="background:%s"></i>%s</li>' % (rgb, esc(p.get("name", "parça"))))
        parts_html = '<ul class="parts" aria-label="Parçalar">%s</ul>' % "".join(items)
        tris = '<span>Üçgen: <b>%s</b></span><span>Parça: <b>%d</b></span>' % (
            esc("{:,}".format(int(data.get("triangles") or 0)).replace(",", ".")), len(parts))
    elif doc:
        stage = '<iframe title="3B model görüntüleyici" srcdoc="%s" sandbox="allow-scripts"></iframe>' % esc(doc)
    else:
        stage = CUBE_HTML
    body = (
        '<section class="s3-hero"><div class="wrap s3-grid"><div class="reveal"><span class="badge">◆ 3 boyutlu</span>'
        "<h1>%s</h1><p class=\"lead\">%s</p>%s<div class=\"meta3\">%s<span>Motor: <b>%s</b></span></div>"
        '<div class="btn-row" style="margin-top:1.4rem"><a class="btn" href="#ozellikler">Nasıl çalışır?</a></div></div>'
        '<div class="viewer reveal" id="viewer">%s</div></div></section>'
        '<section id="ozellikler" class="section feat3"><div class="wrap"><div class="grid">'
        '<article class="card"><h3>🖱️ Etkileşimli</h3><p class="muted">Modeli sürükleyerek çevir, tekerlek ya da iki parmakla yakınlaştır.</p></article>'
        '<article class="card"><h3>⚡ Kütüphanesiz</h3><p class="muted">WebGL ile çizilir; dış kütüphane, CDN ya da yazı tipi indirilmez.</p></article>'
        '<article class="card"><h3>🧊 Yerel üretim</h3><p class="muted">Model nexus-3d ile bu bilgisayarda, kurallara dayalı olarak üretildi.</p></article>'
        "</div></div></section>"
        % (esc(spec.title), esc(spec.subtitle), parts_html, tris,
           "nexus-3d (WebGL)" if data else ("nexus-3d" if doc else "CSS 3B (yedek)"), stage))
    pre: List[str] = []
    if data and viewer:
        pre.append(viewer)
        main_js = CUBE_JS + r"""
(function(){
var S=__SCENE__,cv=NX.$("#view"),h=null;
function fallback(){if(cv)cv.hidden=true;var st=NX.$("#cubeStage");if(st){st.hidden=false;nxCube()}}
try{if(!window.NexusViewer||typeof window.NexusViewer.mount!=="function")throw new Error("yok");h=window.NexusViewer.mount(cv,S,{autoRotate:!NX.reduced})}catch(e){fallback()}
window.addEventListener("pagehide",function(){try{if(h&&h.dispose)h.dispose()}catch(e){}});
})();
""".replace("__SCENE__", js(data))
    else:
        main_js = CUBE_JS + "\nnxCube();\n"
    return Page(body=body, css=SCENE_CSS, js=main_js, pre_scripts=pre, nav=[("#ozellikler", "Özellikler")])
