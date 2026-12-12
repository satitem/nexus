"""nexus/webgen/theme.py — tüm sayfaların ortak kabuğu: renkler, temel CSS/JS, HTML iskeleti.

Her tür modülü bir `Page` (gövde HTML'i + türe özel CSS/JS) döndürür; `render()` bunu
başlık, tema düğmesi, alt bilgi ve ortak betiklerle tek dosyalık bir belgeye çevirir.
"""

from __future__ import annotations

import colorsys
import html
import json
import re
from dataclasses import dataclass, field
from typing import Any, List, Tuple

RGB = Tuple[int, int, int]

WHITE: RGB = (255, 255, 255)
BLACK: RGB = (0, 0, 0)
INK: RGB = (17, 20, 32)
DARK_BG: RGB = (11, 15, 26)
LIGHT_BG: RGB = (244, 246, 251)


# ---------------------------------------------------------------- kaçış yardımcıları

def esc(s: Any) -> str:
    """HTML metni/özniteliği için kaçış."""
    return html.escape("" if s is None else str(s), quote=True)


def js(obj: Any) -> str:
    """Python nesnesini <script> içine güvenle gömülecek JSON'a çevirir."""
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return (s.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def safe_script(code: str) -> str:
    """Satır içi betikte `</script` dizisini zararsızlaştırır."""
    return re.sub(r"</(script)", r"<\\/\1", code, flags=re.I)


def tr_upper(s: str) -> str:
    """Türkçe'ye duyarlı büyütme: i -> İ, ı -> I."""
    return (s or "").replace("i", "İ").replace("ı", "I").upper()


def tr_title(s: str) -> str:
    """Kelime başlarını Türkçe kurallarla büyütür: 'izmir kafe' -> 'İzmir Kafe'."""
    out = []
    for w in (s or "").split():
        out.append(tr_upper(w[:1]) + w[1:] if w else w)
    return " ".join(out)


# ---------------------------------------------------------------- renkler

def hex_to_rgb(h: str) -> RGB:
    h = (h or "").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError("geçersiz renk: %r" % h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(c: RGB) -> str:
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in c)


def _lin(v: float) -> float:
    v = v / 255.0
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def luminance(c: RGB) -> float:
    r, g, b = (_lin(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: RGB, b: RGB) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def mix(a: RGB, b: RGB, t: float) -> RGB:
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))  # type: ignore


def _toward(c: RGB, target: RGB, bg: RGB, ratio: float) -> RGB:
    t, out = 0.0, c
    while contrast(out, bg) < ratio and t < 1.0:
        t += 0.04
        out = mix(c, target, min(t, 1.0))
    return out


def _fill(acc: RGB, bg: RGB) -> Tuple[RGB, RGB]:
    """Düğme dolgusu + üzerindeki metin rengi (WCAG 4.5:1)."""
    dark_bg = luminance(bg) < 0.5
    c = _toward(acc, WHITE if dark_bg else BLACK, bg, 2.0)   # zeminden ayrışsın
    if contrast(WHITE, c) >= 4.5:
        return c, WHITE
    d, t = c, 0.0
    while contrast(WHITE, d) < 4.5 and t < 0.2:              # biraz koyulaştırmak yetiyorsa beyaz yazı
        t += 0.04
        d = mix(c, BLACK, t)
    if contrast(WHITE, d) >= 4.5:
        return d, WHITE
    if contrast(INK, c) >= 4.5:
        return c, INK
    return _toward(c, BLACK, WHITE, 4.5), WHITE


def _shift_hue(c: RGB, deg: float) -> RGB:
    h, l, s = colorsys.rgb_to_hls(*(v / 255.0 for v in c))
    h = (h + deg / 360.0) % 1.0
    if s < 0.08:   # gri tonlar: kaydırma anlamsız, hafif açılım yeter
        l = min(1.0, l + 0.15)
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return int(r * 255), int(g * 255), int(b * 255)


def palette(accent: str) -> dict:
    """Vurgu renginden iki tema için CSS değişkenleri üretir."""
    try:
        acc = hex_to_rgb(accent)
    except ValueError:
        acc = hex_to_rgb("#6c5ce7")
    acc2 = _shift_hue(acc, 38)
    fd, od = _fill(acc, DARK_BG)
    fl, ol = _fill(acc, LIGHT_BG)
    return {
        "rgb": "%d,%d,%d" % acc,
        "rgb2": "%d,%d,%d" % acc2,
        "accent2": rgb_to_hex(acc2),
        "dark": {"accent": rgb_to_hex(fd), "on": rgb_to_hex(od),
                 "text": rgb_to_hex(_toward(acc, WHITE, (21, 27, 46), 4.6))},
        "light": {"accent": rgb_to_hex(fl), "on": rgb_to_hex(ol),
                  "text": rgb_to_hex(_toward(acc, BLACK, (255, 255, 255), 4.6))},
    }


# ---------------------------------------------------------------- sayfa parçası

@dataclass
class Page:
    """Bir tür modülünün ürettiği içerik."""

    body: str
    css: str = ""
    js: str = ""
    nav: List[Tuple[str, str]] = field(default_factory=list)   # (#çapa, etiket)
    pre_scripts: List[str] = field(default_factory=list)       # ana betikten önce (ör. 3B görüntüleyici)
    demo: bool = False                                         # üstte "DEMO" şeridi
    app: bool = False                                          # uygulama/oyun düzeni (dar, ortalı)


BASE_CSS = r"""
*,*::before,*::after{box-sizing:border-box}
[hidden]{display:none!important}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Helvetica Neue",Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.6;min-height:100vh;display:flex;flex-direction:column;-webkit-font-smoothing:antialiased}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:radial-gradient(60rem 40rem at 90% -10%,rgba(var(--accent-rgb),.16),transparent 60%),radial-gradient(48rem 34rem at -10% 15%,rgba(var(--accent2-rgb),.11),transparent 60%)}
:root,[data-theme="dark"]{--bg:#0b0f1a;--bg-rgb:11,15,26;--bg-soft:#10162a;--surface:#151b2e;--surface-2:#1b2239;--text:#e9ecf5;--muted:#a5acc3;--border:rgba(255,255,255,.1);--shadow:0 14px 34px rgba(0,0,0,.35);--danger:#ff8f8f;--success:#5fe3a4;--warn:#ffd36b;color-scheme:dark}
[data-theme="light"]{--bg:#f4f6fb;--bg-rgb:244,246,251;--bg-soft:#eceff7;--surface:#ffffff;--surface-2:#f3f5fa;--text:#141a2b;--muted:#4f586f;--border:rgba(16,24,40,.12);--shadow:0 14px 34px rgba(16,24,40,.09);--danger:#b42318;--success:#16794a;--warn:#8a5a00;color-scheme:light}
main{flex:1;display:block}
img,svg,canvas,video{max-width:100%}
a{color:var(--accent-text);text-underline-offset:3px}
h1,h2,h3,h4{line-height:1.2;letter-spacing:-.015em;margin:0 0 .5em}
h1{font-size:clamp(2rem,6vw,3.5rem)}
h2{font-size:clamp(1.5rem,3.6vw,2.25rem)}
h3{font-size:1.2rem}
p{margin:0 0 1em}
ul,ol{padding-left:1.2rem}
.wrap{width:min(1120px,calc(100% - 2rem));margin-inline:auto}
.wrap-sm{width:min(760px,calc(100% - 2rem));margin-inline:auto}
.skip{position:absolute;left:-9999px;top:.5rem;z-index:200;background:var(--accent);color:var(--on-accent);padding:.6rem 1rem;border-radius:10px;font-weight:700}
.skip:focus{left:.5rem}
:focus-visible{outline:3px solid var(--accent-text);outline-offset:2px}
.sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.topbar{position:sticky;top:0;z-index:60;background:rgba(var(--bg-rgb),.78);-webkit-backdrop-filter:saturate(1.5) blur(14px);backdrop-filter:saturate(1.5) blur(14px);border-bottom:1px solid var(--border)}
.topbar .wrap{display:flex;align-items:center;gap:.75rem;min-height:64px;position:relative}
.brand{display:flex;align-items:center;gap:.6rem;font-weight:800;font-size:1.08rem;color:var(--text);text-decoration:none;min-width:0}
.brand span:last-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.brand-mark{flex:none;width:34px;height:34px;border-radius:11px;display:grid;place-items:center;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;font-weight:900;text-shadow:0 1px 2px rgba(0,0,0,.35)}
.nav{margin-left:auto;display:flex;align-items:center;gap:.35rem}
.nav-links{display:flex;gap:.15rem;list-style:none;margin:0;padding:0}
.nav-links a{display:block;color:var(--muted);text-decoration:none;padding:.5rem .75rem;border-radius:10px;font-weight:550}
.nav-links a:hover{color:var(--text);background:var(--surface)}
.icon-btn{display:inline-grid;place-items:center;width:42px;height:42px;border-radius:12px;border:1px solid var(--border);background:var(--surface);color:var(--text);font:inherit;font-size:1.1rem;cursor:pointer;flex:none}
.icon-btn:hover{border-color:var(--accent-text)}
.menu-btn{display:none}
@media (max-width:760px){.menu-btn{display:inline-grid}.nav-links{display:none;position:absolute;top:64px;left:0;right:0;flex-direction:column;padding:.5rem;background:var(--bg-soft);border:1px solid var(--border);border-radius:14px;box-shadow:var(--shadow)}.nav-links.open{display:flex}}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:.5rem;min-height:44px;padding:.7rem 1.25rem;border-radius:12px;border:1px solid transparent;background:var(--accent);color:var(--on-accent);font:inherit;font-weight:650;text-decoration:none;cursor:pointer;transition:transform .15s ease,box-shadow .15s ease,background .15s ease;-webkit-tap-highlight-color:transparent}
.btn:hover{transform:translateY(-1px);box-shadow:0 10px 24px rgba(var(--accent-rgb),.32)}
.btn:active{transform:translateY(0)}
.btn[disabled]{opacity:.55;cursor:not-allowed;transform:none;box-shadow:none}
.btn-ghost{background:var(--surface);color:var(--text);border-color:var(--border)}
.btn-ghost:hover{box-shadow:none;border-color:var(--accent-text)}
.btn-sm{min-height:36px;padding:.4rem .8rem;font-size:.92rem;border-radius:10px}
.btn-danger{background:transparent;color:var(--danger);border-color:var(--border)}
.btn-row{display:flex;flex-wrap:wrap;gap:.6rem}
.card{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:1.4rem;box-shadow:var(--shadow)}
.grid{display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr))}
.section{padding:clamp(3rem,8vw,5.5rem) 0}
.section-head{max-width:680px;margin-bottom:2rem}
.eyebrow{display:inline-block;font-size:.8rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--accent-text);margin-bottom:.6rem}
.lead{font-size:clamp(1.05rem,2.2vw,1.25rem);color:var(--muted)}
.muted{color:var(--muted)}
.badge{display:inline-flex;align-items:center;gap:.4rem;padding:.3rem .75rem;border-radius:999px;background:rgba(var(--accent-rgb),.15);color:var(--accent-text);font-size:.85rem;font-weight:650}
.chip{display:inline-flex;align-items:center;min-height:36px;padding:.35rem .9rem;border-radius:999px;border:1px solid var(--border);background:var(--surface);color:var(--text);font:inherit;font-size:.92rem;cursor:pointer}
.chip[aria-pressed="true"],.chip.active{background:var(--accent);color:var(--on-accent);border-color:transparent}
.chips{display:flex;flex-wrap:wrap;gap:.5rem}
label{display:block;font-weight:600;font-size:.95rem;margin:0 0 .35rem}
input,select,textarea{width:100%;min-height:44px;padding:.65rem .85rem;border-radius:12px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font:inherit}
textarea{min-height:120px;resize:vertical}
input[type="checkbox"],input[type="radio"]{width:1.15rem;height:1.15rem;min-height:0;accent-color:var(--accent);padding:0}
input[type="color"]{padding:.2rem;width:48px;cursor:pointer}
input[type="range"]{padding:0;min-height:0;accent-color:var(--accent)}
input:focus,select:focus,textarea:focus{outline:none;border-color:var(--accent-text);box-shadow:0 0 0 3px rgba(var(--accent-rgb),.3)}
input[aria-invalid="true"],textarea[aria-invalid="true"],select[aria-invalid="true"]{border-color:var(--danger)}
.field{margin-bottom:1rem}
.check{display:flex;align-items:flex-start;gap:.6rem;font-weight:500}
.check input{margin-top:.2rem;flex:none}
.err{color:var(--danger);font-size:.88rem;min-height:1.2em;margin:.3rem 0 0}
.hint{color:var(--muted);font-size:.88rem;margin:.3rem 0 0}
.demo-note{display:flex;gap:.6rem;align-items:flex-start;padding:.8rem 1rem;border-radius:12px;border:1px dashed rgba(var(--accent-rgb),.6);background:rgba(var(--accent-rgb),.08);font-size:.92rem}
.demo-ribbon{background:repeating-linear-gradient(45deg,rgba(var(--accent-rgb),.22) 0 12px,rgba(var(--accent-rgb),.1) 12px 24px);color:var(--text);text-align:center;font-size:.85rem;font-weight:700;padding:.35rem 1rem}
.app-main{padding:clamp(1.5rem,5vw,3rem) 0}
.app-head{text-align:center;margin-bottom:1.5rem}
.app-head h1{font-size:clamp(1.8rem,5vw,2.8rem);margin-bottom:.3rem}
.kbd,kbd{display:inline-block;min-width:1.6em;padding:.05rem .4rem;border-radius:6px;border:1px solid var(--border);border-bottom-width:2px;background:var(--surface-2);font:600 .82rem ui-monospace,SFMono-Regular,Consolas,monospace;text-align:center}
code,pre{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace}
.foot{border-top:1px solid var(--border);padding:1.6rem 0;color:var(--muted);font-size:.92rem}
.foot .wrap{display:flex;flex-wrap:wrap;gap:.4rem 1.5rem;justify-content:space-between;align-items:center}
.foot p{margin:0}
.toast{position:fixed;left:50%;bottom:1.25rem;z-index:300;transform:translate(-50%,180%);background:var(--text);color:var(--bg);padding:.7rem 1.1rem;border-radius:12px;font-weight:600;box-shadow:var(--shadow);transition:transform .25s ease;max-width:calc(100% - 2rem)}
.toast.show{transform:translate(-50%,0)}
.stat{font-size:clamp(1.6rem,4vw,2.4rem);font-weight:800;letter-spacing:-.02em}
.js .reveal{opacity:0;transform:translateY(16px);transition:opacity .6s ease,transform .6s ease}
.js .reveal.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.001ms!important;animation-iteration-count:1!important;transition-duration:.001ms!important;scroll-behavior:auto!important}.js .reveal{opacity:1;transform:none}}
@media print{.topbar,.foot,.no-print,.toast,.demo-ribbon{display:none!important}body{background:#fff;color:#000}body::before{display:none}}
"""

HEAD_JS = r"""(function(){var d=document.documentElement,t=null;try{t=localStorage.getItem(__THEME_KEY__)}catch(e){}
if(t!=="dark"&&t!=="light"){t=__THEME__;if(t!=="dark"&&t!=="light"){t=(window.matchMedia&&window.matchMedia("(prefers-color-scheme: light)").matches)?"light":"dark"}}
d.setAttribute("data-theme",t);d.classList.add("js")})();"""

BASE_JS = r"""(function(){
"use strict";
var root=document.documentElement;
var NX=window.NX={};
NX.id=__PAGE_ID__;
NX.$=function(s,r){return (r||document).querySelector(s)};
NX.$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
NX.key=function(k){return "nexus:"+NX.id+":"+k};
NX.load=function(k,fb,check){try{var raw=localStorage.getItem(NX.key(k));if(raw===null)return fb;var v=JSON.parse(raw);return (!check||check(v))?v:fb}catch(e){return fb}};
NX.save=function(k,v){try{localStorage.setItem(NX.key(k),JSON.stringify(v));return true}catch(e){return false}};
NX.el=function(tag,attrs,text){var e=document.createElement(tag);if(attrs){Object.keys(attrs).forEach(function(a){if(a==="class")e.className=attrs[a];else e.setAttribute(a,attrs[a])})}if(text!==undefined&&text!==null)e.textContent=String(text);return e};
NX.reduced=!!(window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches);
var toastEl=null,toastT=0;
NX.toast=function(msg){if(!toastEl){toastEl=NX.el("div",{"class":"toast",role:"status","aria-live":"polite"});document.body.appendChild(toastEl)}toastEl.textContent=msg;toastEl.classList.add("show");clearTimeout(toastT);toastT=setTimeout(function(){toastEl.classList.remove("show")},2200)};
NX.copy=function(text,okMsg){function fb(){var ta=NX.el("textarea");ta.value=text;ta.setAttribute("readonly","");ta.style.position="fixed";ta.style.opacity="0";document.body.appendChild(ta);ta.select();var ok=false;try{ok=document.execCommand("copy")}catch(e){}document.body.removeChild(ta);NX.toast(ok?(okMsg||"Kopyalandı"):"Kopyalanamadı; elle seçip kopyalayın")}
if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(function(){NX.toast(okMsg||"Kopyalandı")},fb)}else{fb()}};
NX.download=function(name,data,type){var blob=data instanceof Blob?data:new Blob([data],{type:type||"text/plain;charset=utf-8"});var url=URL.createObjectURL(blob);var a=NX.el("a",{href:url,download:name});document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(url);a.remove()},500)};
NX.css=function(name){return getComputedStyle(root).getPropertyValue(name).trim()};
NX.rng=function(seed){var s=(seed>>>0)||1;return function(){s=(s+0x6D2B79F5)>>>0;var t=s;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return ((t^(t>>>14))>>>0)/4294967296}};
var tb=document.getElementById("nxTheme");
function syncTheme(){if(!tb)return;var dark=root.getAttribute("data-theme")!=="light";tb.textContent=dark?"\u2600":"\u263E";tb.setAttribute("aria-label",dark?"Açık temaya geç":"Koyu temaya geç");tb.setAttribute("title",dark?"Açık tema":"Koyu tema")}
if(tb){tb.addEventListener("click",function(){var t=root.getAttribute("data-theme")==="light"?"dark":"light";root.setAttribute("data-theme",t);try{localStorage.setItem(__THEME_KEY__,t)}catch(e){}syncTheme();document.dispatchEvent(new CustomEvent("nx:theme",{detail:t}))})}
syncTheme();
var mb=document.getElementById("nxMenu"),nl=document.getElementById("nxLinks");
if(mb&&nl){mb.addEventListener("click",function(){var o=nl.classList.toggle("open");mb.setAttribute("aria-expanded",String(o))});nl.addEventListener("click",function(e){if(e.target&&e.target.tagName==="A"){nl.classList.remove("open");mb.setAttribute("aria-expanded","false")}})}
NX.$$("[data-year]").forEach(function(e){e.textContent=String(new Date().getFullYear())});
var rv=NX.$$(".reveal");
if(rv.length){if(NX.reduced||!("IntersectionObserver" in window)){rv.forEach(function(e){e.classList.add("in")})}else{var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){en.target.classList.add("in");io.unobserve(en.target)}})},{threshold:.12});rv.forEach(function(e){io.observe(e)})}}
})();"""


def theme_vars(accent: str) -> str:
    p = palette(accent)
    d, l = p["dark"], p["light"]
    return (
        ":root{--accent-rgb:%s;--accent2-rgb:%s;--accent2:%s}\n"
        ':root,[data-theme="dark"]{--accent:%s;--on-accent:%s;--accent-text:%s}\n'
        '[data-theme="light"]{--accent:%s;--on-accent:%s;--accent-text:%s}\n'
        % (p["rgb"], p["rgb2"], p["accent2"], d["accent"], d["on"], d["text"],
           l["accent"], l["on"], l["text"]))


def _squeeze_css(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    lines = [ln.strip() for ln in css.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def render(spec: Any, desc: str, page: Page, page_id: str) -> str:
    """Tam HTML belgesi."""
    title = spec.title or "nexus sayfası"
    theme = spec.theme if spec.theme in ("dark", "light", "auto") else "auto"
    theme_key = "nexus-tema:" + page_id
    head_js = HEAD_JS.replace("__THEME_KEY__", js(theme_key)).replace("__THEME__", js(theme))
    base_js = BASE_JS.replace("__THEME_KEY__", js(theme_key)).replace("__PAGE_ID__", js(page_id))
    mark = tr_upper((title.strip() or "N")[:1])
    nav_html = ""
    if page.nav:
        links = "".join('<li><a href="%s">%s</a></li>' % (esc(h), esc(t)) for h, t in page.nav)
        nav_html = ('<button class="icon-btn menu-btn" id="nxMenu" type="button" aria-expanded="false" '
                    'aria-controls="nxLinks" aria-label="Menüyü aç">&#9776;</button>'
                    '<ul class="nav-links" id="nxLinks">%s</ul>' % links)
    desc_meta = spec.subtitle or desc
    css = _squeeze_css(BASE_CSS + "\n" + theme_vars(spec.accent) + "\n" + (page.css or ""))
    ribbon = ('<div class="demo-ribbon" role="note">DEMO · Bu sayfa hiçbir yere veri göndermez</div>'
              if page.demo else "")
    pre = "".join("<script>\n%s\n</script>\n" % safe_script(s) for s in page.pre_scripts)
    main_js = safe_script(base_js + "\n" + (page.js or ""))
    parts = [
        "<!DOCTYPE html>\n",
        '<html lang="tr" data-theme="%s">\n' % ("light" if theme == "light" else "dark"),
        "<head>\n",
        '<meta charset="utf-8">\n',
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n',
        "<title>%s</title>\n" % esc(title),
        '<meta name="description" content="%s">\n' % esc(desc_meta),
        '<meta name="generator" content="nexus webgen">\n',
        '<meta name="color-scheme" content="dark light">\n',
        "<script>%s</script>\n" % safe_script(head_js),
        "<style>\n%s\n</style>\n" % css,
        "</head>\n",
        "<body>\n",
        '<a class="skip" href="#icerik">İçeriğe geç</a>\n',
        ribbon,
        '<header class="topbar"><div class="wrap">'
        '<a class="brand" href="#icerik"><span class="brand-mark" aria-hidden="true">%s</span><span>%s</span></a>'
        '<nav class="nav" aria-label="Ana menü">%s'
        '<button class="icon-btn" id="nxTheme" type="button" aria-label="Temayı değiştir">&#9680;</button>'
        "</nav></div></header>\n" % (esc(mark), esc(title), nav_html),
        '<main id="icerik" tabindex="-1">\n%s\n</main>\n' % page.body.strip(),
        '<footer class="foot"><div class="wrap"><p>© <span data-year></span> %s</p>'
        "<p>nexus ile oluşturuldu · tek dosya, internet gerektirmez</p></div></footer>\n" % esc(title),
        pre,
        "<script>\n%s\n</script>\n" % main_js,
        "</body>\n</html>\n",
    ]
    return "".join(parts)
