"""nexus/webgen/kinds/tools.py — Markdown editörü, renk paleti, çizim tahtası, piyano ve gösterge paneli."""

from __future__ import annotations

from typing import Any

from ..theme import Page, esc, js
from ._util import seed_of
from .apps import APP_CSS, _app_head

# ---------------------------------------------------------------- markdown

_MD_SAMPLE = """# Merhaba Markdown 👋

Bu editör yazdıklarını **anında** önizler ve bu cihazda *otomatik* kaydeder.

## Neler destekleniyor?

- **Kalın**, *italik*, ~~üstü çizili~~ ve `satır içi kod`
- [Bağlantılar](https://example.com) (yalnızca http, https ve mailto)
- Numaralı listeler, alıntılar, tablolar ve kod blokları
- [x] Görev listeleri
- [ ] Görseller güvenlik için yer tutucu olarak gösterilir

> Güvenlik notu: yazdığın HTML etiketleri çalıştırılmaz, düz metin olarak görünür.

1. Yaz
2. Önizle
3. İndir

| Kısayol | İşlev |
|---|---|
| Ctrl+B | Kalın |
| Ctrl+I | İtalik |

```python
def selam(ad):
    return f"Merhaba {ad}!"
```
"""


def build_markdown(spec: Any) -> Page:
    tools = [("b", "Kalın (Ctrl+B)", "<b>B</b>"), ("i", "İtalik (Ctrl+I)", "<i>İ</i>"), ("h", "Başlık", "H"),
             ("a", "Bağlantı", "🔗"), ("c", "Kod", "&lt;/&gt;"), ("l", "Liste", "•"), ("q", "Alıntı", "❝")]
    tb = "".join('<button class="tbtn" type="button" data-t="%s" aria-label="%s" title="%s">%s</button>'
                 % (k, esc(lbl), esc(lbl), ico) for k, lbl, ico in tools)
    body = (
        '<div class="app-main"><div class="wrap">%s<div class="md-bar card"><div class="tools" role="toolbar" aria-label="Biçim araçları">%s</div>'
        '<div class="btn-row"><button class="btn btn-ghost btn-sm" type="button" id="copyHtml">HTML kopyala</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="dlMd">.md indir</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="sample">Örnek metin</button></div></div>'
        '<div class="md"><div class="pane card"><label for="src" class="pane-h">Yaz</label><textarea id="src" spellcheck="false"></textarea></div>'
        '<div class="pane card"><div class="pane-h" id="pvh">Önizleme</div><div class="preview" id="pv" aria-labelledby="pvh" aria-live="off"></div></div></div>'
        '<p class="muted" id="mstat"></p></div></div>' % (_app_head(spec), tb))
    css = APP_CSS + r"""
.md-bar{display:flex;flex-wrap:wrap;gap:.6rem;justify-content:space-between;align-items:center;padding:.6rem .8rem;margin-bottom:1rem}
.tools{display:flex;flex-wrap:wrap;gap:.3rem}
.tbtn{min-width:40px;height:40px;border-radius:10px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font:inherit;font-weight:700;cursor:pointer}
.tbtn:hover{border-color:var(--accent-text)}
.md{display:grid;gap:1rem}
@media (min-width:900px){.md{grid-template-columns:1fr 1fr}}
.pane{padding:0;display:flex;flex-direction:column;min-height:60vh;overflow:hidden}
.pane-h{display:block;margin:0;padding:.6rem 1rem;border-bottom:1px solid var(--border);font-size:.8rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
#src{flex:1;border:0;border-radius:0;background:transparent;font:15px/1.65 ui-monospace,SFMono-Regular,Consolas,monospace;padding:1rem;resize:none;min-height:55vh}
#src:focus{box-shadow:inset 0 0 0 2px rgba(var(--accent-rgb),.4)}
.preview{padding:1rem 1.3rem;overflow:auto;flex:1}
.preview h1,.preview h2{border-bottom:1px solid var(--border);padding-bottom:.3rem}
.preview pre{background:var(--bg-soft);border:1px solid var(--border);border-radius:12px;padding:.9rem;overflow:auto}
.preview code{background:var(--surface-2);padding:.1rem .35rem;border-radius:6px;font-size:.92em}
.preview pre code{background:none;padding:0}
.preview blockquote{margin:0 0 1rem;padding:.5rem 1rem;border-left:4px solid var(--accent);background:rgba(var(--accent-rgb),.08);border-radius:0 10px 10px 0}
.preview table{border-collapse:collapse;margin-bottom:1rem}
.preview th,.preview td{border:1px solid var(--border);padding:.4rem .7rem}
.preview li.task{list-style:none;margin-left:-1.2rem}
.img-ph{display:inline-block;padding:.2rem .6rem;border:1px dashed var(--border);border-radius:8px;color:var(--muted);font-size:.9em}
"""
    js_code = r"""
(function(){
var SAMPLE=__SAMPLE__,src=NX.$("#src"),pv=NX.$("#pv"),tmr=0;
function esc(s){return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;")}
function inline(s){return s.split(/(`[^`]+`)/).map(function(p,i){if(i%2===1)return "<code>"+esc(p.slice(1,-1))+"</code>";var t=esc(p);
t=t.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g,function(_,alt){return '<span class="img-ph">🖼 '+(alt||"görsel")+" (görsel gösterilmez)</span>"});
t=t.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g,function(_,txt,url){var u=url.replace(/&amp;/g,"&");return /^(https?:|mailto:|#)/i.test(u)?'<a href="'+url+'" target="_blank" rel="noopener noreferrer">'+txt+"</a>":txt});
t=t.replace(/\*\*([^*]+)\*\*/g,"<strong>$1</strong>").replace(/__([^_]+)__/g,"<strong>$1</strong>");
t=t.replace(/(^|[^*])\*([^*\s][^*]*)\*/g,"$1<em>$2</em>").replace(/(^|[^\w])_([^_\s][^_]*)_(?!\w)/g,"$1<em>$2</em>");
return t.replace(/~~([^~]+)~~/g,"<del>$1</del>")}).join("")}
function cells(row){return row.trim().replace(/^\|/,"").replace(/\|$/,"").split("|").map(function(c){return c.trim()})}
function md(text){var L=text.replace(/\r\n?/g,"\n").split("\n"),out=[],i=0,para=[];function flush(){if(para.length){out.push("<p>"+inline(para.join(" "))+"</p>");para=[]}}
while(i<L.length){var l=L[i],m;
if((m=/^```\s*([\w+#-]*)\s*$/.exec(l))){flush();var b=[];i++;while(i<L.length&&!/^```\s*$/.test(L[i])){b.push(L[i]);i++}i++;out.push("<pre><code>"+esc(b.join("\n"))+"</code></pre>");continue}
if((m=/^(#{1,6})\s+(.*)$/.exec(l))){flush();var n=m[1].length;out.push("<h"+n+">"+inline(m[2].replace(/\s+#+\s*$/,""))+"</h"+n+">");i++;continue}
if(/^\s*([-*_])(\s*\1){2,}\s*$/.test(l)){flush();out.push("<hr>");i++;continue}
if(/^>\s?/.test(l)){flush();var q=[];while(i<L.length&&/^>\s?/.test(L[i])){q.push(L[i].replace(/^>\s?/,""));i++}out.push("<blockquote>"+md(q.join("\n"))+"</blockquote>");continue}
if(/^\s*[-*+]\s+/.test(l)){flush();var u=[];while(i<L.length&&/^\s*[-*+]\s+/.test(L[i])){var it=L[i].replace(/^\s*[-*+]\s+/,""),cb=/^\[( |x|X)\]\s+(.*)$/.exec(it);u.push(cb?'<li class="task"><input type="checkbox" disabled'+(cb[1]===" "?"":" checked")+"> "+inline(cb[2])+"</li>":"<li>"+inline(it)+"</li>");i++}out.push("<ul>"+u.join("")+"</ul>");continue}
if(/^\s*\d+[.)]\s+/.test(l)){flush();var o=[];while(i<L.length&&/^\s*\d+[.)]\s+/.test(L[i])){o.push("<li>"+inline(L[i].replace(/^\s*\d+[.)]\s+/,""))+"</li>");i++}out.push("<ol>"+o.join("")+"</ol>");continue}
if(/^\s*\|.*\|\s*$/.test(l)&&i+1<L.length&&/^\s*\|?\s*:?-{2,}/.test(L[i+1])){flush();var hd=cells(l),rows=[];i+=2;while(i<L.length&&/^\s*\|.*\|\s*$/.test(L[i])){rows.push(cells(L[i]));i++}
out.push("<table><thead><tr>"+hd.map(function(c){return "<th>"+inline(c)+"</th>"}).join("")+"</tr></thead><tbody>"+rows.map(function(r){return "<tr>"+r.map(function(c){return "<td>"+inline(c)+"</td>"}).join("")+"</tr>"}).join("")+"</tbody></table>");continue}
if(!l.trim()){flush();i++;continue}para.push(l.trim());i++}flush();return out.join("\n")}
window.NXmd=md;
function update(){pv.innerHTML=md(src.value);var w=src.value.trim()?src.value.trim().split(/\s+/).length:0;NX.$("#mstat").textContent=w+" kelime · "+src.value.length+" karakter · otomatik kaydediliyor"}
src.value=NX.load("metin",SAMPLE,function(v){return typeof v==="string"&&v.length<500000});update();
src.addEventListener("input",function(){update();clearTimeout(tmr);tmr=setTimeout(function(){if(!NX.save("metin",src.value))NX.toast("Kaydedilemedi")},400)});
function wrap(a,b,ph){var s=src.selectionStart,e=src.selectionEnd,sel=src.value.slice(s,e)||ph;src.setRangeText(a+sel+b,s,e,"end");if(sel===ph){src.selectionStart=s+a.length;src.selectionEnd=s+a.length+sel.length}src.focus();src.dispatchEvent(new Event("input"))}
function line(pre){var s=src.selectionStart,ls=src.value.lastIndexOf("\n",s-1)+1;src.setRangeText(pre,ls,ls,"end");src.focus();src.dispatchEvent(new Event("input"))}
var acts={b:function(){wrap("**","**","kalın metin")},i:function(){wrap("*","*","italik metin")},h:function(){line("## ")},a:function(){wrap("[","](https://example.com)","bağlantı metni")},c:function(){wrap("`","`","kod")},l:function(){line("- ")},q:function(){line("> ")}};
NX.$$(".tbtn").forEach(function(b){b.addEventListener("click",function(){acts[b.getAttribute("data-t")]()})});
src.addEventListener("keydown",function(e){if((e.ctrlKey||e.metaKey)&&!e.shiftKey){var k=e.key.toLowerCase();if(k==="b"||k==="i"){e.preventDefault();acts[k]()}}if(e.key==="Tab"){e.preventDefault();src.setRangeText("  ",src.selectionStart,src.selectionEnd,"end");update()}});
NX.$("#copyHtml").addEventListener("click",function(){NX.copy(md(src.value),"HTML kopyalandı")});
NX.$("#dlMd").addEventListener("click",function(){NX.download("belge.md",src.value,"text/markdown;charset=utf-8")});
NX.$("#sample").addEventListener("click",function(){if(src.value&&src.value!==SAMPLE&&!confirm("Mevcut metin örnekle değiştirilsin mi?"))return;src.value=SAMPLE;src.dispatchEvent(new Event("input"))});
})();
""".replace("__SAMPLE__", js(_MD_SAMPLE))
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- color palette

def build_color_palette(spec: Any) -> Page:
    modes = [("analog", "Analog"), ("tamamlayici", "Tamamlayıcı"), ("uclu", "Üçlü"), ("monokrom", "Monokrom"),
             ("rastgele", "Rastgele")]
    chips = "".join('<button class="chip" type="button" data-mode="%s" aria-pressed="%s">%s</button>'
                    % (k, "true" if i == 0 else "false", esc(v)) for i, (k, v) in enumerate(modes))
    body = (
        '<div class="app-main"><div class="wrap">%s<div class="card pal-bar"><div class="chips" role="group" aria-label="Uyum türü">%s</div>'
        '<div class="btn-row"><label class="base"><span>Temel renk</span><input type="color" id="base" value="%s"></label>'
        '<button class="btn" type="button" id="gen">Yeni palet (Boşluk)</button></div></div>'
        '<div class="swatches" id="sw"></div>'
        '<div class="btn-row pal-actions"><button class="btn btn-ghost btn-sm" type="button" id="css">CSS değişkenlerini kopyala</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="save">Paleti kaydet</button></div>'
        '<section class="card saved"><h2>Kayıtlı paletler</h2><ul id="savedList"></ul><p class="muted" id="noSaved">Henüz kayıtlı palet yok.</p></section>'
        "</div></div>" % (_app_head(spec), chips, esc(spec.accent or "#ff6b81")))
    css = APP_CSS + r"""
.pal-bar{display:flex;flex-wrap:wrap;gap:1rem;justify-content:space-between;align-items:center;margin-bottom:1rem;padding:1rem}
.base{display:flex;align-items:center;gap:.6rem;margin:0;font-weight:600}
.swatches{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,160px),1fr));gap:.8rem}
.swatch{border-radius:18px;min-height:clamp(150px,30vh,280px);display:flex;flex-direction:column;justify-content:flex-end;padding:.8rem;border:1px solid var(--border);box-shadow:var(--shadow);transition:background .3s ease}
.swatch .hex{align-self:flex-start;font:800 1.15rem ui-monospace,Consolas,monospace;letter-spacing:.04em;background:none;border:0;color:inherit;cursor:pointer;padding:.2rem 0}
.swatch .meta{font-size:.82rem;opacity:.9}
.swatch .lock{align-self:flex-end;margin-bottom:auto;width:40px;height:40px;border-radius:12px;border:1px solid rgba(127,127,127,.4);background:rgba(255,255,255,.18);color:inherit;cursor:pointer;font-size:1.05rem}
.swatch .lock[aria-pressed="true"]{background:rgba(0,0,0,.35);color:#fff}
.pal-actions{margin:1rem 0}
.saved h2{font-size:1.1rem}
.saved ul{list-style:none;padding:0;margin:0;display:grid;gap:.6rem}
.saved li{display:flex;gap:.6rem;align-items:center}
.saved .strip{flex:1;display:flex;height:40px;border-radius:10px;overflow:hidden;border:1px solid var(--border);cursor:pointer;padding:0;background:none}
.saved .strip span{flex:1}
"""
    js_code = r"""
(function(){
var mode="analog",cols=[],locks=[false,false,false,false,false],base=NX.$("#base");
function hsl2hex(h,s,l){h=((h%360)+360)%360;s/=100;l/=100;var c=(1-Math.abs(2*l-1))*s,x=c*(1-Math.abs((h/60)%2-1)),m=l-c/2,r=0,g=0,b=0;if(h<60){r=c;g=x}else if(h<120){r=x;g=c}else if(h<180){g=c;b=x}else if(h<240){g=x;b=c}else if(h<300){r=x;b=c}else{r=c;b=x}
return "#"+[r,g,b].map(function(v){return ("0"+Math.round((v+m)*255).toString(16)).slice(-2)}).join("")}
function hex2hsl(hex){var r=parseInt(hex.substr(1,2),16)/255,g=parseInt(hex.substr(3,2),16)/255,b=parseInt(hex.substr(5,2),16)/255,mx=Math.max(r,g,b),mn=Math.min(r,g,b),h=0,s=0,l=(mx+mn)/2,d=mx-mn;if(d){s=l>.5?d/(2-mx-mn):d/(mx+mn);h=mx===r?(g-b)/d+(g<b?6:0):mx===g?(b-r)/d+2:(r-g)/d+4;h*=60}return [h,s*100,l*100]}
function lum(hex){return [1,3,5].map(function(i){var v=parseInt(hex.substr(i,2),16)/255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)}).reduce(function(a,v,i){return a+v*[.2126,.7152,.0722][i]},0)}
function ratio(a,b){var x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)}
function gen(){var b=hex2hsl(base.value),h=b[0],s=Math.max(45,b[1]),out=[];
for(var i=0;i<5;i++){var c;if(mode==="analog")c=hsl2hex(h+(i-2)*22,s,Math.min(80,Math.max(30,b[2]+(i-2)*6)));else if(mode==="tamamlayici")c=hsl2hex(i<3?h:h+180,s-(i%3)*10,[35,55,72,45,65][i]);else if(mode==="uclu")c=hsl2hex(h+[0,120,240,0,120][i],s,[50,55,50,30,75][i]);else if(mode==="monokrom")c=hsl2hex(h,s,18+i*15);else c=hsl2hex(Math.random()*360,45+Math.random()*45,30+Math.random()*45);out.push(c)}
cols=out.map(function(c,i){return locks[i]&&cols[i]?cols[i]:c});draw()}
function draw(){var w=NX.$("#sw");w.textContent="";cols.forEach(function(c,i){var fg=ratio(c,"#ffffff")>=ratio(c,"#111111")?"#ffffff":"#111111",r=ratio(c,fg);
var d=NX.el("div",{"class":"swatch"});d.style.background=c;d.style.color=fg;var lk=NX.el("button",{"class":"lock",type:"button","aria-pressed":String(locks[i]),"aria-label":(locks[i]?"Kilidi aç: ":"Kilitle: ")+c},locks[i]?"🔒":"🔓");
lk.addEventListener("click",function(){locks[i]=!locks[i];draw()});var hx=NX.el("button",{"class":"hex",type:"button","aria-label":c+" kopyala"},c.toUpperCase());hx.addEventListener("click",function(){NX.copy(c.toUpperCase(),c.toUpperCase()+" kopyalandı")});
d.appendChild(lk);d.appendChild(hx);d.appendChild(NX.el("span",{"class":"meta"},(fg==="#ffffff"?"Beyaz":"Siyah")+" yazı · "+r.toFixed(1)+":1 "+(r>=7?"AAA":r>=4.5?"AA":"düşük")));w.appendChild(d)})}
NX.$$(".chip[data-mode]").forEach(function(c,_,all){c.addEventListener("click",function(){mode=c.getAttribute("data-mode");all.forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});gen()})});
NX.$("#gen").addEventListener("click",function(){if(mode!=="rastgele"){var b=hex2hsl(base.value);base.value=hsl2hex(b[0]+30+Math.random()*120,b[1],b[2])}gen()});
base.addEventListener("input",gen);
document.addEventListener("keydown",function(e){if(e.key===" "&&(e.target===document.body)){e.preventDefault();NX.$("#gen").click()}});
NX.$("#css").addEventListener("click",function(){NX.copy(":root {\n"+cols.map(function(c,i){return "  --renk-"+(i+1)+": "+c+";"}).join("\n")+"\n}","CSS değişkenleri kopyalandı")});
function valid(v){return Array.isArray(v)&&v.every(function(p){return Array.isArray(p)&&p.length===5&&p.every(function(c){return typeof c==="string"&&/^#[0-9a-f]{6}$/i.test(c)})})}
var saved=NX.load("paletler",[],valid).slice(0,12);
function drawSaved(){var ul=NX.$("#savedList");ul.textContent="";saved.forEach(function(p,i){var li=NX.el("li"),st=NX.el("button",{"class":"strip",type:"button","aria-label":"Paleti yükle: "+p.join(", ")});p.forEach(function(c){var s=NX.el("span");s.style.background=c;st.appendChild(s)});st.addEventListener("click",function(){cols=p.slice();draw()});
var del=NX.el("button",{"class":"btn btn-danger btn-sm",type:"button","aria-label":"Paleti sil"},"Sil");del.addEventListener("click",function(){saved.splice(i,1);NX.save("paletler",saved);drawSaved()});li.appendChild(st);li.appendChild(del);ul.appendChild(li)});NX.$("#noSaved").hidden=saved.length>0}
NX.$("#save").addEventListener("click",function(){saved.unshift(cols.slice());saved=saved.slice(0,12);NX.save("paletler",saved);drawSaved();NX.toast("Palet kaydedildi")});
gen();drawSaved();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- drawing

def build_drawing(spec: Any) -> Page:
    swatches = ["#111111", "#ffffff", "#e63946", "#f77f00", "#ffbe0b", "#2a9d8f", "#3a86ff", "#8338ec", "#ff4d8d", "#8d6e63"]
    sw = "".join('<button class="sw" type="button" data-c="%s" style="background:%s" aria-label="Renk %s"></button>'
                 % (c, c, c) for c in swatches)
    tools = [("brush", "Fırça (B)", "🖌️"), ("eraser", "Silgi (E)", "🧽"), ("line", "Çizgi (L)", "╱"), ("rect", "Dikdörtgen (R)", "▭"),
             ("circle", "Daire (C)", "◯")]
    tb = "".join('<button class="tool" type="button" data-tool="%s" aria-pressed="%s" aria-label="%s" title="%s">%s</button>'
                 % (k, "true" if k == "brush" else "false", esc(lbl), esc(lbl), ico) for k, lbl, ico in tools)
    body = (
        '<div class="app-main draw-main"><div class="wrap">%s<div class="card dbar" role="toolbar" aria-label="Çizim araçları">'
        '<div class="grp">%s</div><div class="grp">%s<label class="sr-only" for="col">Özel renk</label><input type="color" id="col" value="%s"></div>'
        '<div class="grp"><label for="size" class="sz">Kalınlık <output id="szo">6</output></label><input type="range" id="size" min="1" max="60" value="6"></div>'
        '<div class="grp"><button class="btn btn-ghost btn-sm" type="button" id="undo" title="Geri al (Ctrl+Z)">↶ Geri al</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="redo" title="Yinele (Ctrl+Y)">↷ Yinele</button>'
        '<button class="btn btn-danger btn-sm" type="button" id="clear">Temizle</button><button class="btn btn-sm" type="button" id="png">PNG kaydet</button></div></div>'
        '<div class="board card"><canvas id="cv" role="img" aria-label="Çizim alanı"></canvas></div>'
        '<p class="hint">Fare, kalem ve dokunmatikle çizebilirsin. Kısayollar: B fırça · E silgi · L çizgi · R dikdörtgen · C daire · [ ] kalınlık · Ctrl+Z / Ctrl+Y</p>'
        "</div></div>" % (_app_head(spec), tb, sw, esc(spec.accent or "#3a86ff")))
    css = APP_CSS + r"""
.dbar{display:flex;flex-wrap:wrap;gap:.8rem 1.2rem;align-items:center;padding:.7rem .9rem;margin-bottom:1rem;position:sticky;top:70px;z-index:5}
.grp{display:flex;flex-wrap:wrap;gap:.35rem;align-items:center}
.tool{width:42px;height:42px;border-radius:12px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font-size:1.1rem;cursor:pointer}
.tool[aria-pressed="true"]{background:var(--accent);color:var(--on-accent);border-color:transparent}
.sw{width:28px;height:28px;border-radius:50%;border:2px solid var(--border);cursor:pointer;padding:0}
.sw.on{outline:3px solid var(--accent-text);outline-offset:2px}
.sz{margin:0;font-weight:600;white-space:nowrap}
#size{width:130px}
.board{padding:0;overflow:hidden;height:min(68vh,720px);min-height:320px}
#cv{display:block;width:100%;height:100%;touch-action:none;cursor:crosshair;background:#fff}
"""
    js_code = r"""
(function(){
var cv=NX.$("#cv"),ctx=cv.getContext("2d"),tool="brush",color=NX.$("#col").value,size=6,strokes=[],redo=[],cur=null,dpr=1,W=0,H=0;
function fit(){var r=cv.getBoundingClientRect();dpr=Math.min(window.devicePixelRatio||1,2);W=r.width;H=r.height;cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);redraw()}
function paint(s){ctx.save();ctx.lineCap="round";ctx.lineJoin="round";ctx.lineWidth=s.w;ctx.strokeStyle=s.t==="eraser"?"#ffffff":s.c;var p=s.p;
if(s.t==="brush"||s.t==="eraser"){ctx.beginPath();ctx.moveTo(p[0][0],p[0][1]);if(p.length===1){ctx.lineTo(p[0][0]+.01,p[0][1])}for(var i=1;i<p.length-1;i++){var mx=(p[i][0]+p[i+1][0])/2,my=(p[i][1]+p[i+1][1])/2;ctx.quadraticCurveTo(p[i][0],p[i][1],mx,my)}if(p.length>1)ctx.lineTo(p[p.length-1][0],p[p.length-1][1]);ctx.stroke()}
else{var a=p[0],b=p[p.length-1];ctx.beginPath();if(s.t==="line"){ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1])}else if(s.t==="rect"){ctx.rect(a[0],a[1],b[0]-a[0],b[1]-a[1])}else{ctx.ellipse((a[0]+b[0])/2,(a[1]+b[1])/2,Math.abs(b[0]-a[0])/2,Math.abs(b[1]-a[1])/2,0,0,Math.PI*2)}ctx.stroke()}ctx.restore()}
function redraw(){ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle="#ffffff";ctx.fillRect(0,0,cv.width,cv.height);ctx.restore();strokes.forEach(paint);if(cur)paint(cur);sync()}
function sync(){NX.$("#undo").disabled=!strokes.length;NX.$("#redo").disabled=!redo.length}
function pos(e){var r=cv.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
cv.addEventListener("pointerdown",function(e){if(e.button!==undefined&&e.button>0)return;cv.setPointerCapture(e.pointerId);var p=pos(e);cur={t:tool,c:color,w:tool==="eraser"?size*2:size*(e.pressure&&e.pointerType==="pen"?.5+e.pressure:1),p:[p]};redraw()});
cv.addEventListener("pointermove",function(e){if(!cur)return;var p=pos(e);if(cur.t==="brush"||cur.t==="eraser"){var l=cur.p[cur.p.length-1];if(Math.abs(l[0]-p[0])+Math.abs(l[1]-p[1])<1.5)return;cur.p.push(p);paint({t:cur.t,c:cur.c,w:cur.w,p:cur.p.slice(-3)})}else{cur.p=[cur.p[0],p];redraw()}});
function end(){if(!cur)return;strokes.push(cur);if(strokes.length>2000)strokes.shift();cur=null;redo=[];redraw()}
cv.addEventListener("pointerup",end);cv.addEventListener("pointercancel",end);
function setTool(t){tool=t;NX.$$(".tool").forEach(function(b){b.setAttribute("aria-pressed",String(b.getAttribute("data-tool")===t))})}
NX.$$(".tool").forEach(function(b){b.addEventListener("click",function(){setTool(b.getAttribute("data-tool"))})});
function setColor(c){color=c;NX.$("#col").value=c;NX.$$(".sw").forEach(function(s){s.classList.toggle("on",s.getAttribute("data-c")===c)});if(tool==="eraser")setTool("brush")}
NX.$$(".sw").forEach(function(s){s.addEventListener("click",function(){setColor(s.getAttribute("data-c"))})});
NX.$("#col").addEventListener("input",function(e){setColor(e.target.value)});
function setSize(v){size=Math.max(1,Math.min(60,v));NX.$("#size").value=size;NX.$("#szo").textContent=size}
NX.$("#size").addEventListener("input",function(e){setSize(+e.target.value)});
function undo(){if(strokes.length){redo.push(strokes.pop());redraw()}}function again(){if(redo.length){strokes.push(redo.pop());redraw()}}
NX.$("#undo").addEventListener("click",undo);NX.$("#redo").addEventListener("click",again);
NX.$("#clear").addEventListener("click",function(){if(strokes.length&&!confirm("Tüm çizim silinsin mi?"))return;strokes=[];redo=[];redraw()});
NX.$("#png").addEventListener("click",function(){if(cv.toBlob){cv.toBlob(function(b){if(b)NX.download("cizim.png",b)},"image/png")}else{var a=NX.el("a",{href:cv.toDataURL("image/png"),download:"cizim.png"});document.body.appendChild(a);a.click();a.remove()}});
document.addEventListener("keydown",function(e){if(/INPUT|TEXTAREA/.test((e.target&&e.target.tagName)||"")&&e.target.type!=="range"&&e.target.type!=="color")return;var k=e.key.toLowerCase();
if((e.ctrlKey||e.metaKey)&&k==="z"){e.preventDefault();e.shiftKey?again():undo();return}if((e.ctrlKey||e.metaKey)&&k==="y"){e.preventDefault();again();return}if(e.ctrlKey||e.metaKey||e.altKey)return;
var m={b:"brush",e:"eraser",l:"line",r:"rect",c:"circle"};if(m[k])setTool(m[k]);else if(k==="[")setSize(size-2);else if(k==="]")setSize(size+2)});
var rt=0;window.addEventListener("resize",function(){clearTimeout(rt);rt=setTimeout(fit,120)});
setColor(color);fit();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- piano

def build_piano(spec: Any) -> Page:
    body = (
        '<div class="app-main"><div class="wrap">%s<div class="card pctl">'
        '<div class="grp"><label for="wave">Ses tipi</label><select id="wave"><option value="triangle">Yumuşak (üçgen)</option>'
        '<option value="sine">Saf (sinüs)</option><option value="square">Retro (kare)</option><option value="sawtooth">Parlak (testere)</option></select></div>'
        '<div class="grp"><label for="vol">Ses düzeyi</label><input type="range" id="vol" min="0" max="100" value="70"></div>'
        '<div class="grp oct"><span>Oktav</span><button class="btn btn-ghost btn-sm" type="button" id="octDown" aria-label="Oktavı düşür">−</button>'
        '<output id="octOut" aria-live="polite">4</output><button class="btn btn-ghost btn-sm" type="button" id="octUp" aria-label="Oktavı yükselt">+</button></div>'
        '<div class="grp"><button class="btn btn-sm" type="button" id="demo">▶ Melodi çal</button>'
        '<label class="check"><input type="checkbox" id="labels" checked> Tuş harfleri</label></div></div>'
        '<div class="piano-wrap card"><div class="piano" id="piano" role="group" aria-label="Piyano tuşları"></div></div>'
        '<p class="muted now" id="now" aria-live="polite">Bir tuşa bas ya da klavyeni kullan.</p>'
        '<p class="hint">Alt oktav: Z X C V B N M (siyahlar S D G H J) · Üst oktav: Q W E R T Y U (siyahlar 2 3 5 6 7) · '
        "Oktav: ← → · Ses ilk dokunuşta açılır.</p></div></div>" % _app_head(spec))
    css = APP_CSS + r"""
.pctl{display:flex;flex-wrap:wrap;gap:1rem 1.6rem;align-items:flex-end;padding:1rem;margin-bottom:1rem}
.grp{display:flex;flex-direction:column;gap:.3rem}
.grp label{margin:0}
.grp select{min-width:180px}
.oct{flex-direction:row;align-items:center;gap:.5rem}
.oct output{min-width:1.5rem;text-align:center;font-weight:800;font-size:1.2rem}
.piano-wrap{padding:1rem;overflow-x:auto}
.piano{position:relative;display:flex;height:clamp(180px,34vw,260px);min-width:640px;user-select:none;-webkit-user-select:none;touch-action:none}
.wk{flex:1;position:relative;border:1px solid #b9bfcc;border-top:0;border-radius:0 0 10px 10px;background:linear-gradient(#fff,#f1f3f7);color:#4a5163;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;padding-bottom:.6rem;font:600 .8rem system-ui,sans-serif;cursor:pointer;box-shadow:inset 0 -6px 0 rgba(0,0,0,.06)}
.bk{position:absolute;top:0;width:calc(100%/14*.62);height:62%;z-index:2;border-radius:0 0 8px 8px;background:linear-gradient(#2b2f3a,#11131a);color:#cfd5e4;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;padding-bottom:.5rem;font:600 .7rem system-ui,sans-serif;cursor:pointer;border:1px solid #000;box-shadow:inset 0 -4px 0 rgba(255,255,255,.08)}
.wk.on{background:linear-gradient(rgba(var(--accent-rgb),.35),rgba(var(--accent-rgb),.6));box-shadow:none}
.bk.on{background:linear-gradient(var(--accent),#111)}
.wk .kl,.bk .kl{opacity:.7;font-size:.72rem}
.nolabels .kl{display:none}
.wk:focus-visible,.bk:focus-visible{outline:3px solid var(--accent-text);outline-offset:-3px}
.now{min-height:1.5em;margin-top:.8rem;font-weight:600}
"""
    js_code = r"""
(function(){
var SOL=["Do","Do♯","Re","Re♯","Mi","Fa","Fa♯","Sol","Sol♯","La","La♯","Si"],WHITE=[0,2,4,5,7,9,11];
var LOW={KeyZ:0,KeyS:1,KeyX:2,KeyD:3,KeyC:4,KeyV:5,KeyG:6,KeyB:7,KeyH:8,KeyN:9,KeyJ:10,KeyM:11},HIGH={KeyQ:12,Digit2:13,KeyW:14,Digit3:15,KeyE:16,KeyR:17,Digit5:18,KeyT:19,Digit6:20,KeyY:21,Digit7:22,KeyU:23};
var KEYLBL={};Object.keys(LOW).forEach(function(k){KEYLBL[LOW[k]]=k.slice(-1)});Object.keys(HIGH).forEach(function(k){KEYLBL[HIGH[k]]=k.slice(-1)});
var oct=4,ac=null,master=null,voices={},els={};
function audio(){if(!ac){var A=window.AudioContext||window.webkitAudioContext;if(!A){NX.$("#now").textContent="Bu tarayıcı Web Audio desteklemiyor.";return null}ac=new A();master=ac.createGain();master.gain.value=NX.$("#vol").value/100*.5;var comp=ac.createDynamicsCompressor();master.connect(comp);comp.connect(ac.destination)}if(ac.state==="suspended")ac.resume();return ac}
function freq(i){var midi=12*(oct+1)+i;return 440*Math.pow(2,(midi-69)/12)}
function name(i){return SOL[i%12]+(oct+Math.floor(i/12))}
function on(i,id){if(voices[id])return;var a=audio();if(!a)return;var t=a.currentTime,o=a.createOscillator(),g=a.createGain(),f=a.createBiquadFilter();o.type=NX.$("#wave").value;o.frequency.value=freq(i);f.type="lowpass";f.frequency.value=Math.min(12000,freq(i)*8);
g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(0.6,t+0.012);g.gain.exponentialRampToValueAtTime(0.35,t+0.3);o.connect(f);f.connect(g);g.connect(master);o.start(t);voices[id]={o:o,g:g,i:i};if(els[i])els[i].classList.add("on");NX.$("#now").textContent="♪ "+name(i)}
function off(id){var v=voices[id];if(!v)return;delete voices[id];var t=ac.currentTime;v.g.gain.cancelScheduledValues(t);v.g.gain.setValueAtTime(Math.max(v.g.gain.value,0.0001),t);v.g.gain.exponentialRampToValueAtTime(0.0001,t+0.35);v.o.stop(t+0.4);
var still=Object.keys(voices).some(function(k){return voices[k].i===v.i});if(!still&&els[v.i])els[v.i].classList.remove("on")}
function build(){var p=NX.$("#piano");p.textContent="";els={};var wi=0;for(var i=0;i<24;i++){var n=i%12,white=WHITE.indexOf(n)>=0,k=NX.el("div",{"class":white?"wk":"bk",role:"button",tabindex:"0","aria-label":name(i)});
k.appendChild(NX.el("span",null,SOL[n].replace("♯","")+(white?"":"♯")));if(KEYLBL[i])k.appendChild(NX.el("span",{"class":"kl"},KEYLBL[i]));
if(white){wi++}else{k.style.left="calc("+(wi*100/14)+"% - "+(100/14*.31)+"%)"}(function(idx,el){el.addEventListener("pointerdown",function(e){e.preventDefault();el.setPointerCapture&&el.setPointerCapture(e.pointerId);on(idx,"p"+e.pointerId)});
["pointerup","pointercancel","lostpointercapture"].forEach(function(ev){el.addEventListener(ev,function(e){off("p"+e.pointerId)})});
el.addEventListener("keydown",function(e){if((e.key===" "||e.key==="Enter")&&!e.repeat){e.preventDefault();on(idx,"f"+idx)}});el.addEventListener("keyup",function(e){if(e.key===" "||e.key==="Enter")off("f"+idx)});el.addEventListener("blur",function(){off("f"+idx)})})(i,k);
p.appendChild(k);els[i]=k}}
document.addEventListener("keydown",function(e){if(e.repeat||e.ctrlKey||e.metaKey||e.altKey)return;if(/INPUT|SELECT|TEXTAREA/.test((e.target&&e.target.tagName)||""))return;var i=LOW[e.code];if(i===undefined)i=HIGH[e.code];if(i!==undefined){e.preventDefault();on(i,"k"+e.code);return}
if(e.key==="ArrowLeft"){shift(-1)}else if(e.key==="ArrowRight"){shift(1)}});
document.addEventListener("keyup",function(e){off("k"+e.code)});
window.addEventListener("blur",function(){Object.keys(voices).forEach(off)});
function shift(d){Object.keys(voices).forEach(off);oct=Math.max(2,Math.min(6,oct+d));NX.$("#octOut").textContent=oct;build()}
NX.$("#octDown").addEventListener("click",function(){shift(-1)});NX.$("#octUp").addEventListener("click",function(){shift(1)});
NX.$("#vol").addEventListener("input",function(e){if(master)master.gain.value=e.target.value/100*.5});
NX.$("#labels").addEventListener("change",function(e){NX.$("#piano").classList.toggle("nolabels",!e.target.checked)});
var SONG=[[0,1],[0,1],[7,1],[7,1],[9,1],[9,1],[7,2],[5,1],[5,1],[4,1],[4,1],[2,1],[2,1],[0,2]],playing=false;
NX.$("#demo").addEventListener("click",function(){if(playing||!audio())return;playing=true;var t=0;SONG.forEach(function(n,j){setTimeout(function(){on(n[0],"d"+j)},t);setTimeout(function(){off("d"+j)},t+n[1]*380);t+=n[1]*420});setTimeout(function(){playing=false},t+100)});
build();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- dashboard

def build_dashboard(spec: Any) -> Page:
    body = (
        '<div class="app-main"><div class="wrap"><div class="db-head"><div><h1>%s</h1><p class="muted">%s · örnek veriler</p></div>'
        '<div class="chips" role="group" aria-label="Zaman aralığı"><button class="chip" type="button" data-r="7" aria-pressed="false">7 gün</button>'
        '<button class="chip" type="button" data-r="30" aria-pressed="true">30 gün</button><button class="chip" type="button" data-r="90" aria-pressed="false">90 gün</button></div></div>'
        '<div class="kpis" id="kpis"></div>'
        '<div class="charts"><section class="card ch wide"><h2>Gelir</h2><div class="cwrap"><canvas id="line" role="img"></canvas>'
        '<div class="tip" id="tip" hidden></div></div></section>'
        '<section class="card ch"><h2>Kanallara göre satış</h2><div class="cwrap"><canvas id="bar" role="img"></canvas></div></section>'
        '<section class="card ch"><h2>Cihaz dağılımı</h2><div class="cwrap donut"><canvas id="pie" role="img"></canvas></div><ul class="legend" id="legend"></ul></section></div>'
        '<section class="card orders"><h2>Son siparişler</h2><div class="tw"><table><thead><tr><th scope="col">Sipariş</th>'
        '<th scope="col">Müşteri</th><th scope="col">Tarih</th><th scope="col">Tutar</th><th scope="col">Durum</th></tr></thead>'
        '<tbody id="orders"></tbody></table></div></section></div></div>' % (esc(spec.title), esc(spec.subtitle)))
    css = APP_CSS + r"""
.db-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:1rem;margin-bottom:1.2rem}
.db-head h1{font-size:clamp(1.7rem,4vw,2.4rem);margin:0}
.db-head p{margin:.2rem 0 0}
.kpis{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));margin-bottom:1rem}
.kpi{padding:1.1rem 1.2rem}
.kpi span{color:var(--muted);font-size:.9rem}
.kpi b{display:block;font-size:1.8rem;letter-spacing:-.02em;margin:.2rem 0}
.up{color:var(--success);font-weight:700;font-size:.88rem}.down{color:var(--danger);font-weight:700;font-size:.88rem}
.charts{display:grid;gap:1rem;grid-template-columns:1fr}
@media (min-width:900px){.charts{grid-template-columns:1fr 1fr}.ch.wide{grid-column:1/-1}}
.ch h2,.orders h2{font-size:1.05rem;margin:0 0 .8rem}
.cwrap{position:relative;height:260px}
.cwrap.donut{height:220px}
.cwrap canvas{display:block;width:100%;height:100%}
.tip{position:absolute;pointer-events:none;background:var(--text);color:var(--bg);padding:.35rem .6rem;border-radius:8px;font-size:.85rem;font-weight:600;white-space:nowrap;transform:translate(-50%,-120%)}
.legend{list-style:none;padding:0;margin:.8rem 0 0;display:flex;flex-wrap:wrap;gap:.4rem 1rem;justify-content:center}
.legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:.35rem}
.orders{margin-top:1rem}
.tw{overflow-x:auto}
.orders table{width:100%;border-collapse:collapse;min-width:560px}
.orders th,.orders td{text-align:left;padding:.7rem .6rem;border-bottom:1px solid var(--border)}
.orders th{color:var(--muted);font-weight:600;font-size:.88rem}
.st{display:inline-block;padding:.15rem .6rem;border-radius:999px;font-size:.8rem;font-weight:700}
.st.ok{background:rgba(46,204,113,.16);color:var(--success)}.st.wait{background:rgba(255,190,11,.18);color:var(--warn)}.st.no{background:rgba(231,76,60,.15);color:var(--danger)}
"""
    js_code = r"""
(function(){
var SEED=__SEED__,range=30,data=null;
var NAMES=["Ayşe Y.","Mehmet K.","Zeynep A.","Can D.","Elif Ş.","Burak T.","Deniz Ö.","Selin Ç.","Emre G.","İpek B."];
function make(r){var g=NX.rng(SEED+r*7919),rev=[],base=42000;for(var i=0;i<r;i++){base*=1+(g()-.46)*.08;var wk=new Date(Date.now()-(r-1-i)*864e5).getDay();rev.push(Math.round(base*(wk===0||wk===6?1.18:1)))}
var prev=rev.reduce(function(a,b){return a+b},0)*(.85+g()*.25);var orders=[];for(var j=0;j<8;j++){var d=new Date(Date.now()-Math.floor(g()*Math.min(r,10))*864e5);orders.push({id:"#"+(10480+Math.floor(g()*900)),n:NAMES[Math.floor(g()*NAMES.length)],d:d,t:Math.round(250+g()*4800),s:g()<.7?"ok":g()<.6?"wait":"no"})}
orders.sort(function(a,b){return b.d-a.d});return {rev:rev,prev:prev,users:Math.round(r*(380+g()*120)),conv:2.1+g()*1.6,ord:Math.round(r*(48+g()*20)),ch:[["Web",.38+g()*.1],["Mobil",.3+g()*.1],["Mağaza",.14+g()*.06],["Pazar yeri",.1+g()*.05]],dev:[["Mobil",52+g()*10],["Masaüstü",30+g()*8],["Tablet",8+g()*5]],orders:orders}}
function tl(n){return "₺"+Math.round(n).toLocaleString("tr-TR")}
function short(n){return n>=1e6?"₺"+(n/1e6).toLocaleString("tr-TR",{maximumFractionDigits:1})+" mn":n>=1e3?"₺"+(n/1e3).toLocaleString("tr-TR",{maximumFractionDigits:0})+" bin":tl(n)}
function col(){var acc=NX.css("--accent")||"#4834d4",acc2=NX.css("--accent2")||"#22a6b3";return {acc:acc,acc2:acc2,text:NX.css("--text")||"#222",muted:NX.css("--muted")||"#777",grid:NX.css("--border")||"rgba(127,127,127,.2)",pal:[acc,acc2,"#f0932b","#6ab04c","#eb4d4b"]}}
function setup(cv){var r=cv.getBoundingClientRect(),d=Math.min(window.devicePixelRatio||1,2);cv.width=Math.max(1,Math.round(r.width*d));cv.height=Math.max(1,Math.round(r.height*d));var c=cv.getContext("2d");c.setTransform(d,0,0,d,0,0);c.clearRect(0,0,r.width,r.height);c.font="12px system-ui,sans-serif";return {c:c,w:r.width,h:r.height}}
var pts=[];
function line(){var s=setup(NX.$("#line")),c=s.c,C=col(),v=data.rev,mx=Math.max.apply(null,v)*1.1,mn=Math.min.apply(null,v)*.85,L=58,R=12,T=12,B=26,w=s.w-L-R,h=s.h-T-B;pts=[];
c.strokeStyle=C.grid;c.fillStyle=C.muted;c.lineWidth=1;c.textAlign="right";c.textBaseline="middle";for(var k=0;k<=4;k++){var y=T+h*k/4,val=mx-(mx-mn)*k/4;c.beginPath();c.moveTo(L,y);c.lineTo(s.w-R,y);c.stroke();c.fillText(short(val),L-8,y)}
c.textAlign="center";c.textBaseline="top";var step=Math.ceil(v.length/6);v.forEach(function(val,i){var x=L+(v.length===1?w/2:w*i/(v.length-1)),y=T+h*(1-(val-mn)/(mx-mn));pts.push([x,y,val,i]);if(i%step===0){var d=new Date(Date.now()-(v.length-1-i)*864e5);c.fillText(d.toLocaleDateString("tr-TR",{day:"numeric",month:"short"}),x,T+h+8)}});
var gr=c.createLinearGradient(0,T,0,T+h);gr.addColorStop(0,C.acc+"55");gr.addColorStop(1,C.acc+"00");c.beginPath();pts.forEach(function(p,i){i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1])});c.lineTo(pts[pts.length-1][0],T+h);c.lineTo(pts[0][0],T+h);c.closePath();c.fillStyle=gr;c.fill();
c.beginPath();pts.forEach(function(p,i){i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1])});c.strokeStyle=C.acc;c.lineWidth=2.5;c.lineJoin="round";c.stroke();
NX.$("#line").setAttribute("aria-label","Son "+range+" günün gelir grafiği. Toplam "+tl(v.reduce(function(a,b){return a+b},0))+".")}
function bar(){var s=setup(NX.$("#bar")),c=s.c,C=col(),d=data.ch,tot=d.reduce(function(a,b){return a+b[1]},0),L=12,B=28,T=18,w=s.w-L*2,h=s.h-T-B,bw=w/d.length*.56;
c.textAlign="center";d.forEach(function(x,i){var val=x[1]/tot,bh=h*val/.6,cx=L+w*(i+.5)/d.length,y=T+h-Math.min(h,bh);c.fillStyle=C.pal[i%C.pal.length];var r=6,x0=cx-bw/2;c.beginPath();c.moveTo(x0,T+h);c.lineTo(x0,y+r);c.quadraticCurveTo(x0,y,x0+r,y);c.lineTo(x0+bw-r,y);c.quadraticCurveTo(x0+bw,y,x0+bw,y+r);c.lineTo(x0+bw,T+h);c.closePath();c.fill();
c.fillStyle=C.text;c.textBaseline="bottom";c.fillText("%"+Math.round(val*100),cx,y-4);c.fillStyle=C.muted;c.textBaseline="top";c.fillText(x[0],cx,T+h+8)});
NX.$("#bar").setAttribute("aria-label","Kanallara göre satış: "+d.map(function(x){return x[0]+" %"+Math.round(x[1]/tot*100)}).join(", "))}
function pie(){var s=setup(NX.$("#pie")),c=s.c,C=col(),d=data.dev,tot=d.reduce(function(a,b){return a+b[1]},0),R=Math.min(s.w,s.h)/2-6,cx=s.w/2,cy=s.h/2,a=-Math.PI/2;
d.forEach(function(x,i){var sw=x[1]/tot*Math.PI*2;c.beginPath();c.moveTo(cx,cy);c.arc(cx,cy,R,a,a+sw);c.closePath();c.fillStyle=C.pal[i%C.pal.length];c.fill();a+=sw});
c.beginPath();c.arc(cx,cy,R*.6,0,Math.PI*2);c.fillStyle=NX.css("--surface")||"#fff";c.fill();c.fillStyle=C.text;c.textAlign="center";c.textBaseline="middle";c.font="700 20px system-ui,sans-serif";c.fillText("%"+Math.round(d[0][1]/tot*100),cx,cy-8);c.font="12px system-ui,sans-serif";c.fillStyle=C.muted;c.fillText(d[0][0],cx,cy+12);
var lg=NX.$("#legend");lg.textContent="";d.forEach(function(x,i){var li=NX.el("li"),sw=NX.el("i");sw.style.background=C.pal[i%C.pal.length];li.appendChild(sw);li.appendChild(document.createTextNode(x[0]+" %"+Math.round(x[1]/tot*100)));lg.appendChild(li)});
NX.$("#pie").setAttribute("aria-label","Cihaz dağılımı: "+d.map(function(x){return x[0]+" %"+Math.round(x[1]/tot*100)}).join(", "))}
function kpis(){var tot=data.rev.reduce(function(a,b){return a+b},0),ch=(tot/data.prev-1)*100,k=[["Toplam gelir",tl(tot),ch],["Kullanıcı",data.users.toLocaleString("tr-TR"),ch*.6+3],["Dönüşüm oranı","%"+data.conv.toLocaleString("tr-TR",{maximumFractionDigits:1}),ch*.3-1],["Sipariş",data.ord.toLocaleString("tr-TR"),ch*.8]];
var box=NX.$("#kpis");box.textContent="";k.forEach(function(x){var d=NX.el("div",{"class":"card kpi"});d.appendChild(NX.el("span",null,x[0]));d.appendChild(NX.el("b",null,x[1]));d.appendChild(NX.el("span",{"class":x[2]>=0?"up":"down"},(x[2]>=0?"▲ %":"▼ %")+Math.abs(x[2]).toLocaleString("tr-TR",{maximumFractionDigits:1})+" önceki döneme göre"));box.appendChild(d)})}
function orders(){var tb=NX.$("#orders");tb.textContent="";var lbl={ok:"Teslim edildi",wait:"Hazırlanıyor",no:"İptal"};data.orders.forEach(function(o){var tr=NX.el("tr");tr.appendChild(NX.el("td",null,o.id));tr.appendChild(NX.el("td",null,o.n));tr.appendChild(NX.el("td",null,o.d.toLocaleDateString("tr-TR")));tr.appendChild(NX.el("td",null,tl(o.t)));var td=NX.el("td");td.appendChild(NX.el("span",{"class":"st "+o.s},lbl[o.s]));tr.appendChild(td);tb.appendChild(tr)})}
function all(){line();bar();pie()}
function load(r){range=r;data=make(r);kpis();orders();all()}
var cw=NX.$("#line"),tip=NX.$("#tip");cw.addEventListener("pointermove",function(e){if(!pts.length)return;var r=cw.getBoundingClientRect(),x=e.clientX-r.left,b=pts[0];pts.forEach(function(p){if(Math.abs(p[0]-x)<Math.abs(b[0]-x))b=p});var d=new Date(Date.now()-(pts.length-1-b[3])*864e5);tip.textContent=d.toLocaleDateString("tr-TR",{day:"numeric",month:"long"})+": "+tl(b[2]);tip.style.left=b[0]+"px";tip.style.top=b[1]+"px";tip.hidden=false});
cw.addEventListener("pointerleave",function(){tip.hidden=true});
NX.$$(".chip[data-r]").forEach(function(c,_,cs){c.addEventListener("click",function(){cs.forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});load(+c.getAttribute("data-r"))})});
document.addEventListener("nx:theme",function(){setTimeout(all,30)});
var rt=0;window.addEventListener("resize",function(){clearTimeout(rt);rt=setTimeout(all,120)});
load(30);
})();
""".replace("__SEED__", js(seed_of(spec) % 100000))
    return Page(body=body, css=css, js=js_code, app=True)
