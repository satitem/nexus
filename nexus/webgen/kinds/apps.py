"""nexus/webgen/kinds/apps.py — tarayıcı uygulamaları: yapılacaklar, notlar, hesap makinesi,
saat, geri sayım, kronometre, pomodoro ve bilgi yarışması."""

from __future__ import annotations

from typing import Any

from ..theme import Page, esc, js
from ._util import count, opt, rng

APP_CSS = r"""
.app-card{width:min(640px,calc(100% - 2rem));margin-inline:auto}
.big-num{font-variant-numeric:tabular-nums;font-weight:800;letter-spacing:-.02em}
"""


def _app_head(spec: Any) -> str:
    return '<div class="app-head"><h1>%s</h1><p class="muted">%s</p></div>' % (esc(spec.title), esc(spec.subtitle))


# ---------------------------------------------------------------- todo

def build_todo(spec: Any) -> Page:
    initial = [{"t": it, "d": False} for it in spec.items[:20]] if spec.items else [
        {"t": "Haftalık planı gözden geçir", "d": True}, {"t": "Alışveriş listesini hazırla", "d": False},
        {"t": "30 dakika yürüyüş", "d": False}]
    body = (
        '<div class="app-main"><div class="app-card">%s<section class="card todo" aria-label="Görev listesi">'
        '<form id="addForm" class="add"><label for="newTask" class="sr-only">Yeni görev</label>'
        '<input id="newTask" maxlength="200" placeholder="Yeni görev yaz ve Enter’a bas…" autocomplete="off">'
        '<button class="btn" type="submit">Ekle</button></form>'
        '<div class="todo-bar"><div class="chips" role="group" aria-label="Süzgeç">'
        '<button class="chip" type="button" data-f="all" aria-pressed="true">Tümü</button>'
        '<button class="chip" type="button" data-f="active" aria-pressed="false">Aktif</button>'
        '<button class="chip" type="button" data-f="done" aria-pressed="false">Tamamlanan</button></div>'
        '<span class="muted" id="left" aria-live="polite"></span></div>'
        '<ul class="tasks" id="tasks"></ul><p class="muted empty" id="empty" hidden>Burada görev yok. Harika — ya da yeni bir tane ekle!</p>'
        '<div class="todo-foot"><button class="btn btn-ghost btn-sm" type="button" id="clearDone">Tamamlananları temizle</button>'
        '<span class="hint">İpucu: Göreve çift tıklayarak düzenleyebilirsin.</span></div></section></div></div>' % _app_head(spec))
    css = APP_CSS + r"""
.add{display:flex;gap:.6rem}
.add input{flex:1}
.todo-bar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.6rem;margin:1.1rem 0 .6rem}
.tasks{list-style:none;padding:0;margin:0;display:grid;gap:.5rem}
.task{display:flex;align-items:center;gap:.7rem;padding:.65rem .8rem;border:1px solid var(--border);border-radius:14px;background:var(--surface-2)}
.task .txt{flex:1;overflow-wrap:anywhere;cursor:text}
.task.done .txt{text-decoration:line-through;color:var(--muted)}
.task input[type=text]{min-height:38px;padding:.35rem .6rem}
.task .acts{display:flex;gap:.3rem}
.ib{width:36px;height:36px;border-radius:10px;border:1px solid var(--border);background:var(--surface);color:var(--text);cursor:pointer;font-size:.95rem}
.ib:hover{border-color:var(--accent-text)}
.ib.del:hover{color:var(--danger);border-color:var(--danger)}
.todo-foot{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.6rem;margin-top:1rem}
.empty{text-align:center;padding:1rem}
"""
    js_code = r"""
(function(){
var INIT=__INIT__,filter="all";
function valid(v){return Array.isArray(v)&&v.every(function(t){return t&&typeof t.t==="string"&&typeof t.d==="boolean"&&typeof t.id==="number"})}
var tasks=NX.load("gorevler",null,valid);
if(!tasks){tasks=INIT.map(function(x,i){return {id:Date.now()+i,t:String(x.t).slice(0,200),d:!!x.d}})}
function save(){NX.save("gorevler",tasks)}
function render(){var ul=NX.$("#tasks");ul.textContent="";var shown=0;tasks.forEach(function(t){if(filter==="active"&&t.d)return;if(filter==="done"&&!t.d)return;shown++;
var li=NX.el("li",{"class":"task"+(t.d?" done":"")});var cb=NX.el("input",{type:"checkbox","aria-label":"Tamamlandı: "+t.t});cb.checked=t.d;cb.addEventListener("change",function(){t.d=cb.checked;save();render()});
var sp=NX.el("span",{"class":"txt"},t.t);sp.addEventListener("dblclick",function(){edit(li,t)});
var acts=NX.el("div",{"class":"acts"});var eb=NX.el("button",{"class":"ib",type:"button","aria-label":"Düzenle: "+t.t,title:"Düzenle"},"✎");eb.addEventListener("click",function(){edit(li,t)});
var db=NX.el("button",{"class":"ib del",type:"button","aria-label":"Sil: "+t.t,title:"Sil"},"✕");db.addEventListener("click",function(){tasks=tasks.filter(function(x){return x!==t});save();render();NX.toast("Görev silindi")});
acts.appendChild(eb);acts.appendChild(db);li.appendChild(cb);li.appendChild(sp);li.appendChild(acts);ul.appendChild(li)});
var left=tasks.filter(function(t){return !t.d}).length;NX.$("#left").textContent=left+" görev kaldı";NX.$("#empty").hidden=shown>0}
function edit(li,t){var inp=NX.el("input",{type:"text","aria-label":"Görevi düzenle",maxlength:"200"});inp.value=t.t;var sp=li.querySelector(".txt");li.replaceChild(inp,sp);inp.focus();inp.select();var done=false;
function commit(ok){if(done)return;done=true;if(ok){var v=inp.value.trim();if(v)t.t=v;else tasks=tasks.filter(function(x){return x!==t})}save();render()}
inp.addEventListener("keydown",function(e){if(e.key==="Enter")commit(true);else if(e.key==="Escape")commit(false)});inp.addEventListener("blur",function(){commit(true)})}
NX.$("#addForm").addEventListener("submit",function(e){e.preventDefault();var i=NX.$("#newTask"),v=i.value.trim();if(!v){i.focus();return}tasks.unshift({id:Date.now(),t:v.slice(0,200),d:false});i.value="";save();render()});
NX.$$(".chip[data-f]").forEach(function(c,_,all){c.addEventListener("click",function(){filter=c.getAttribute("data-f");all.forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});render()})});
NX.$("#clearDone").addEventListener("click",function(){var n=tasks.length;tasks=tasks.filter(function(t){return !t.d});save();render();NX.toast((n-tasks.length)+" tamamlanan görev temizlendi")});
render();
})();
""".replace("__INIT__", js(initial))
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- notes

def build_notes(spec: Any) -> Page:
    body = (
        '<div class="app-main"><div class="wrap">%s<div class="notes">'
        '<aside class="card nlist" aria-label="Notlar"><div class="nl-top"><button class="btn btn-sm" type="button" id="newNote">+ Yeni not</button>'
        '<label class="sr-only" for="nsearch">Notlarda ara</label><input id="nsearch" type="search" placeholder="Notlarda ara…"></div>'
        '<ul id="noteList"></ul><p class="muted" id="noMatch" hidden>Eşleşen not yok.</p></aside>'
        '<section class="card editor" aria-label="Not düzenleyici"><label for="ed" class="sr-only">Not metni</label>'
        '<textarea id="ed" placeholder="İlk satır notun başlığı olur…"></textarea>'
        '<div class="ed-bar"><span class="muted" id="stat" aria-live="polite"></span><div class="btn-row">'
        '<button class="btn btn-ghost btn-sm" type="button" id="dl">.txt indir</button>'
        '<button class="btn btn-danger btn-sm" type="button" id="del">Sil</button></div></div></section>'
        "</div></div></div>" % _app_head(spec))
    css = APP_CSS + r"""
.notes{display:grid;gap:1rem}
@media (min-width:800px){.notes{grid-template-columns:280px 1fr;min-height:60vh}}
.nlist{padding:1rem;display:flex;flex-direction:column;gap:.8rem}
.nl-top{display:grid;gap:.6rem}
.nlist ul{list-style:none;padding:0;margin:0;display:grid;gap:.4rem;overflow:auto;max-height:55vh}
.nlist li button{width:100%;text-align:left;padding:.6rem .75rem;border-radius:12px;border:1px solid transparent;background:transparent;color:var(--text);font:inherit;cursor:pointer}
.nlist li button:hover{background:var(--surface-2)}
.nlist li button[aria-current="true"]{background:rgba(var(--accent-rgb),.14);border-color:rgba(var(--accent-rgb),.4)}
.nlist b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.nlist small{color:var(--muted)}
.editor{display:flex;flex-direction:column;gap:.8rem;padding:1rem}
.editor textarea{flex:1;min-height:50vh;font-size:1.05rem;line-height:1.7;border:0;background:transparent;padding:.4rem;resize:none;box-shadow:none}
.editor textarea:focus{box-shadow:none}
.ed-bar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:.6rem;border-top:1px solid var(--border);padding-top:.8rem}
"""
    js_code = r"""
(function(){
function valid(v){return Array.isArray(v)&&v.every(function(n){return n&&typeof n.id==="number"&&typeof n.x==="string"&&typeof n.u==="number"})}
var notes=NX.load("notlar",null,valid)||[{id:1,x:"Hoş geldin!\nBu not defteri yazdıklarını bu cihazda otomatik kaydeder.\n\nİlk satır başlık olur. Sol üstten yeni not ekleyebilir, notlarında arama yapabilirsin.",u:Date.now()}];
var cur=notes[0]?notes[0].id:null,q="",ed=NX.$("#ed"),tmr=0;
function title(n){var t=n.x.split("\n")[0].trim();return t||"Başlıksız not"}
function when(u){var d=new Date(u);return d.toLocaleDateString("tr-TR",{day:"numeric",month:"short"})+" "+d.toLocaleTimeString("tr-TR",{hour:"2-digit",minute:"2-digit"})}
function get(){return notes.filter(function(n){return n.id===cur})[0]}
function list(){var ul=NX.$("#noteList");ul.textContent="";var shown=0;notes.slice().sort(function(a,b){return b.u-a.u}).forEach(function(n){if(q&&n.x.toLocaleLowerCase("tr-TR").indexOf(q)<0)return;shown++;var li=NX.el("li"),b=NX.el("button",{type:"button","aria-current":String(n.id===cur)});b.appendChild(NX.el("b",null,title(n)));b.appendChild(NX.el("small",null,when(n.u)));b.addEventListener("click",function(){cur=n.id;load();list()});li.appendChild(b);ul.appendChild(li)});NX.$("#noMatch").hidden=shown>0||!notes.length}
function stats(n){var w=n.x.trim()?n.x.trim().split(/\s+/).length:0;NX.$("#stat").textContent=w+" kelime · "+n.x.length+" karakter · "+when(n.u)+" kaydedildi"}
function load(){var n=get();if(!n){ed.value="";ed.disabled=true;NX.$("#stat").textContent="Not yok. Yeni bir not ekle.";return}ed.disabled=false;ed.value=n.x;stats(n)}
ed.addEventListener("input",function(){var n=get();if(!n)return;n.x=ed.value;n.u=Date.now();clearTimeout(tmr);tmr=setTimeout(function(){if(!NX.save("notlar",notes))NX.toast("Kaydedilemedi: depolama dolu olabilir");list()},350);stats(n)});
NX.$("#newNote").addEventListener("click",function(){var n={id:Date.now(),x:"",u:Date.now()};notes.unshift(n);cur=n.id;NX.save("notlar",notes);list();load();ed.focus()});
NX.$("#del").addEventListener("click",function(){var n=get();if(!n)return;if(!confirm("“"+title(n)+"” silinsin mi?"))return;notes=notes.filter(function(x){return x!==n});cur=notes[0]?notes[0].id:null;NX.save("notlar",notes);list();load();NX.toast("Not silindi")});
NX.$("#dl").addEventListener("click",function(){var n=get();if(!n)return;NX.download(title(n).replace(/[^\wçğıöşüÇĞİÖŞÜ -]+/g,"").slice(0,40)+".txt",n.x)});
NX.$("#nsearch").addEventListener("input",function(e){q=e.target.value.trim().toLocaleLowerCase("tr-TR");list()});
list();load();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- calculator

def build_calculator(spec: Any) -> Page:
    keys = [("C", "clear", "fn"), ("(", "(", "fn"), (")", ")", "fn"), ("÷", "/", "op"),
            ("7", "7", ""), ("8", "8", ""), ("9", "9", ""), ("×", "*", "op"),
            ("4", "4", ""), ("5", "5", ""), ("6", "6", ""), ("−", "-", "op"),
            ("1", "1", ""), ("2", "2", ""), ("3", "3", ""), ("+", "+", "op"),
            ("±", "neg", "fn"), ("0", "0", ""), (",", ".", ""), ("=", "=", "eq"),
            ("%", "%", "fn"), ("⌫", "back", "fn")]
    labels = {"clear": "Temizle", "neg": "İşaret değiştir", "back": "Sil", "/": "Bölü", "*": "Çarpı",
              "-": "Eksi", "+": "Artı", "=": "Eşittir", ".": "Ondalık virgül", "%": "Yüzde",
              "(": "Parantez aç", ")": "Parantez kapat"}
    btns = "".join('<button type="button" class="k %s" data-k="%s" aria-label="%s">%s</button>'
                   % (cls, esc(k), esc(labels.get(k, k)), esc(lbl)) for lbl, k, cls in keys)
    body = (
        '<div class="app-main"><div class="calc-wrap">%s<div class="calc card">'
        '<div class="screen" aria-live="polite"><div class="expr" id="expr" aria-label="İfade"></div>'
        '<div class="res big-num" id="res" aria-label="Sonuç">0</div></div>'
        '<div class="keys">%s</div></div>'
        '<section class="card hist" aria-label="Geçmiş"><div class="hist-top"><h2>Geçmiş</h2>'
        '<button class="btn btn-ghost btn-sm" type="button" id="hclear">Temizle</button></div>'
        '<ol id="hist"></ol><p class="muted" id="hempty">Henüz hesap yok.</p>'
        '<p class="hint">Klavye: rakamlar, + − * /, %%, ( ), Enter, Backspace, Esc</p></section></div></div>'
        % (_app_head(spec), btns))
    css = APP_CSS + r"""
.calc-wrap{display:grid;gap:1.2rem;width:min(820px,calc(100% - 2rem));margin-inline:auto;grid-template-columns:1fr}
@media (min-width:760px){.calc-wrap{grid-template-columns:minmax(0,1.3fr) 1fr}.calc-wrap .app-head{grid-column:1/-1}}
.calc{padding:1.1rem}
.screen{background:var(--bg-soft);border:1px solid var(--border);border-radius:16px;padding:1rem 1.1rem;text-align:right;margin-bottom:1rem;min-height:110px;display:flex;flex-direction:column;justify-content:flex-end;overflow:hidden}
.expr{color:var(--muted);min-height:1.5em;overflow-wrap:anywhere;font-size:1.05rem}
.res{font-size:clamp(2rem,9vw,3rem);overflow-wrap:anywhere;line-height:1.15}
.res.err{color:var(--danger);font-size:1.6rem}
.keys{display:grid;grid-template-columns:repeat(4,1fr);gap:.6rem}
.k{min-height:62px;border-radius:16px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font:inherit;font-size:1.35rem;font-weight:650;cursor:pointer;transition:transform .08s,background .15s}
.k:hover{border-color:var(--accent-text)}
.k:active,.k.hit{transform:scale(.95)}
.k.op{background:rgba(var(--accent-rgb),.16);color:var(--accent-text)}
.k.fn{color:var(--muted)}
.k.eq{background:var(--accent);color:var(--on-accent);border-color:transparent}
.hist{padding:1.1rem}
.hist-top{display:flex;justify-content:space-between;align-items:center}
.hist h2{font-size:1.15rem;margin:0}
.hist ol{list-style:none;padding:0;margin:.8rem 0 0;display:grid;gap:.4rem;max-height:340px;overflow:auto}
.hist li button{width:100%;text-align:right;padding:.55rem .7rem;border-radius:10px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font:inherit;cursor:pointer}
.hist li small{display:block;color:var(--muted)}
"""
    js_code = r"""
(function(){
var expr="",justEval=false,exprEl=NX.$("#expr"),resEl=NX.$("#res");
function tokenize(s){var t=[],i=0;while(i<s.length){var c=s.charAt(i);if(/[0-9.]/.test(c)){var j=i;while(j<s.length&&/[0-9.]/.test(s.charAt(j)))j++;var n=s.slice(i,j);if(n==="."||(n.match(/\./g)||[]).length>1)throw new Error("Geçersiz sayı");t.push({k:"n",v:parseFloat(n)});i=j;continue}if("+-*/%()".indexOf(c)>=0){t.push({k:c});i++;continue}throw new Error("Geçersiz karakter")}return t}
function evaluate(s){var tk=tokenize(s),p=0;function eat(k){if(tk[p]&&tk[p].k===k){p++;return true}return false}
function expr0(){var v=term();for(;;){if(eat("+"))v+=term();else if(eat("-"))v-=term();else return v}}
function term(){var v=fac();for(;;){if(eat("*"))v*=fac();else if(eat("/")){var d=fac();if(d===0)throw new Error("Sıfıra bölünemez");v/=d}else return v}}
function fac(){if(eat("-"))return -fac();if(eat("+"))return fac();var v=prim();while(eat("%"))v/=100;return v}
function prim(){var t=tk[p];if(!t)throw new Error("Eksik ifade");if(t.k==="n"){p++;return t.v}if(eat("(")){var v=expr0();if(!eat(")"))throw new Error("Parantez kapanmadı");return v}throw new Error("Beklenmeyen işaret")}
if(!tk.length)return 0;var v=expr0();if(p!==tk.length)throw new Error("Fazladan işaret");if(!isFinite(v))throw new Error("Tanımsız");return v}
function clean(v){return parseFloat(v.toPrecision(12))}
function show(v){return v.toLocaleString("tr-TR",{maximumFractionDigits:10})}
function pretty(s){return s.replace(/\*/g,"×").replace(/\//g,"÷").replace(/-/g,"−").replace(/\./g,",")}
function render(){exprEl.textContent=pretty(expr);resEl.classList.remove("err");if(!expr){resEl.textContent="0";return}try{resEl.textContent=show(clean(evaluate(expr)))}catch(e){resEl.textContent=resEl.textContent||"0"}}
var hist=NX.load("gecmis",[],function(v){return Array.isArray(v)&&v.every(function(h){return Array.isArray(h)&&h.length===2&&typeof h[0]==="string"&&typeof h[1]==="string"})}).slice(0,12);
function drawHist(){var ol=NX.$("#hist");ol.textContent="";hist.forEach(function(h){var li=NX.el("li"),b=NX.el("button",{type:"button","aria-label":"Sonucu kullan: "+h[1]});b.appendChild(NX.el("small",null,pretty(h[0])+" ="));b.appendChild(document.createTextNode(show(parseFloat(h[1]))));b.addEventListener("click",function(){expr=h[1];justEval=true;render()});li.appendChild(b);ol.appendChild(li)});NX.$("#hempty").hidden=hist.length>0}
function equals(){if(!expr)return;try{var v=clean(evaluate(expr));var s=String(v);hist.unshift([expr,s]);hist=hist.slice(0,12);NX.save("gecmis",hist);drawHist();exprEl.textContent=pretty(expr)+" =";resEl.textContent=show(v);expr=/e/i.test(s)?"":s;justEval=true}catch(e){resEl.textContent=e.message;resEl.classList.add("err")}}
function press(k){if(k==="clear"){expr="";justEval=false;render();return}if(k==="back"){expr=justEval?"":expr.slice(0,-1);justEval=false;render();return}if(k==="="){equals();return}
if(k==="neg"){var m=expr.match(/(^|[+\-*\/(])(-?)(\d*\.?\d*)$/);if(m&&m[3]){var pre=expr.slice(0,expr.length-m[0].length)+m[1];expr=pre+(m[2]?"":"-")+m[3]}else if(!expr){expr="-"}justEval=false;render();return}
if(justEval&&/[0-9.(]/.test(k))expr="";justEval=false;
if(/[+*\/%]/.test(k)&&/[+\-*\/]$/.test(expr))expr=expr.slice(0,-1);
if(k==="."){var last=expr.match(/[0-9.]*$/)[0];if(last.indexOf(".")>=0)return;if(!last)k="0."}
if(expr.length>=64)return;expr+=k;render()}
NX.$$(".k").forEach(function(b){b.addEventListener("click",function(){press(b.getAttribute("data-k"))})});
var map={"Enter":"=","=":"=","Backspace":"back","Escape":"clear","Delete":"clear",",":".",".":".","x":"*","X":"*"};
document.addEventListener("keydown",function(e){if(e.ctrlKey||e.metaKey||e.altKey)return;var k=map[e.key]||(/^[0-9+\-*\/%()]$/.test(e.key)?e.key:null);if(!k)return;e.preventDefault();press(k);var b=NX.$('.k[data-k="'+(k==="="?"=":k)+'"]');if(b){b.classList.add("hit");setTimeout(function(){b.classList.remove("hit")},120)}});
NX.$("#hclear").addEventListener("click",function(){hist=[];NX.save("gecmis",hist);drawHist()});
drawHist();render();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- clock

def build_clock(spec: Any) -> Page:
    body = (
        '<div class="app-main"><div class="wrap clock-wrap">%s<div class="clock-grid">'
        '<div class="card face-card"><svg class="face" viewBox="0 0 200 200" role="img" aria-label="Analog saat" id="face">'
        '<circle cx="100" cy="100" r="96" class="rim"/><g id="ticks"></g>'
        '<line id="hH" x1="100" y1="100" x2="100" y2="52" class="hand h"/><line id="hM" x1="100" y1="100" x2="100" y2="30" class="hand m"/>'
        '<line id="hS" x1="100" y1="114" x2="100" y2="22" class="hand s"/><circle cx="100" cy="100" r="5" class="pin"/></svg></div>'
        '<div class="card digital"><div class="time big-num" id="dTime" aria-live="off">--:--:--</div>'
        '<div class="date" id="dDate"></div><div class="btn-row center"><button class="chip" type="button" id="fmt" aria-pressed="true">24 saat</button>'
        '<button class="chip" type="button" id="smooth" aria-pressed="false">Akıcı saniye</button></div>'
        '<h2 class="wtitle">Dünya saatleri</h2><ul class="world" id="world"></ul></div></div></div></div>' % _app_head(spec))
    css = APP_CSS + r"""
.clock-wrap{max-width:980px}
.clock-grid{display:grid;gap:1.2rem;align-items:center}
@media (min-width:820px){.clock-grid{grid-template-columns:1fr 1fr}}
.face-card{display:grid;place-items:center;padding:1.5rem}
.face{width:min(360px,100%);height:auto}
.rim{fill:var(--surface-2);stroke:var(--accent);stroke-width:4}
.tick{stroke:var(--muted);stroke-width:1.2}
.tick.big{stroke:var(--text);stroke-width:3}
.hand{stroke-linecap:round}
.hand.h{stroke:var(--text);stroke-width:6}
.hand.m{stroke:var(--text);stroke-width:4}
.hand.s{stroke:var(--accent);stroke-width:2}
.pin{fill:var(--accent)}
.num{fill:var(--muted);font-size:13px;font-weight:700;text-anchor:middle;dominant-baseline:central;font-family:system-ui,sans-serif}
.digital{text-align:center;padding:1.8rem 1.2rem}
.time{font-size:clamp(2.6rem,10vw,4.6rem);line-height:1}
.date{color:var(--muted);font-size:1.1rem;margin:.6rem 0 1.2rem}
.center{justify-content:center}
.wtitle{font-size:1rem;margin:1.6rem 0 .6rem;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}
.world{list-style:none;padding:0;margin:0;display:grid;gap:.5rem;text-align:left}
.world li{display:flex;justify-content:space-between;padding:.6rem .9rem;border-radius:12px;background:var(--surface-2);border:1px solid var(--border)}
.world b{font-variant-numeric:tabular-nums}
"""
    js_code = r"""
(function(){
var NS=["http:","","www.w3.org","2000","svg"].join("/"),g=NX.$("#ticks");
for(var i=0;i<60;i++){var a=i*6*Math.PI/180,big=i%5===0,r1=big?80:85,l=document.createElementNS(NS,"line");l.setAttribute("x1",100+Math.sin(a)*r1);l.setAttribute("y1",100-Math.cos(a)*r1);l.setAttribute("x2",100+Math.sin(a)*90);l.setAttribute("y2",100-Math.cos(a)*90);l.setAttribute("class","tick"+(big?" big":""));g.appendChild(l);
if(big){var t=document.createElementNS(NS,"text"),n=i/5||12;t.setAttribute("x",100+Math.sin(a)*68);t.setAttribute("y",100-Math.cos(a)*68);t.setAttribute("class","num");t.textContent=n;g.appendChild(t)}}
var h24=NX.load("h24",true,function(v){return typeof v==="boolean"}),smooth=NX.load("akici",false,function(v){return typeof v==="boolean"});
var fb=NX.$("#fmt"),sb=NX.$("#smooth");
function sync(){fb.setAttribute("aria-pressed",String(h24));fb.textContent=h24?"24 saat":"12 saat";sb.setAttribute("aria-pressed",String(smooth))}
fb.addEventListener("click",function(){h24=!h24;NX.save("h24",h24);sync();draw()});sb.addEventListener("click",function(){smooth=!smooth;NX.save("akici",smooth);sync()});
var zones=[["İstanbul","Europe/Istanbul"],["Londra","Europe/London"],["New York","America/New_York"],["Tokyo","Asia/Tokyo"]],w=NX.$("#world"),cells=[];
zones.forEach(function(z){try{var f=new Intl.DateTimeFormat("tr-TR",{timeZone:z[1],hour:"2-digit",minute:"2-digit",hour12:false});var li=NX.el("li");li.appendChild(NX.el("span",null,z[0]));var b=NX.el("b");li.appendChild(b);w.appendChild(li);cells.push([f,b])}catch(e){}});
function rot(id,deg){NX.$(id).setAttribute("transform","rotate("+deg.toFixed(2)+" 100 100)")}
function p2(n){return String(n).padStart(2,"0")}
function draw(){var d=new Date(),ms=d.getMilliseconds(),s=d.getSeconds()+(smooth?ms/1000:0),m=d.getMinutes()+s/60,h=d.getHours()%12+m/60;
rot("#hS",s*6);rot("#hM",m*6);rot("#hH",h*30);
var hh=d.getHours(),suf="";if(!h24){suf=hh<12?" ÖÖ":" ÖS";hh=hh%12||12}NX.$("#dTime").textContent=p2(hh)+":"+p2(d.getMinutes())+":"+p2(d.getSeconds())+suf;
NX.$("#dDate").textContent=d.toLocaleDateString("tr-TR",{weekday:"long",day:"numeric",month:"long",year:"numeric"});
cells.forEach(function(c){c[1].textContent=c[0].format(d)});NX.$("#face").setAttribute("aria-label","Analog saat: "+p2(d.getHours())+":"+p2(d.getMinutes()))}
function loop(){draw();if(smooth&&!NX.reduced)requestAnimationFrame(loop);else setTimeout(loop,1000-new Date().getMilliseconds()+5)}
sync();loop();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- countdown

def build_countdown(spec: Any) -> Page:
    cd = opt(spec, "countdown") or {}
    if not isinstance(cd, dict) or cd.get("mode") not in ("date", "duration"):
        cd = {"mode": "date", "target": None, "label": "Yılbaşı"}
    mode = cd["mode"]
    data = {"mode": mode, "target": cd.get("target"), "seconds": int(cd.get("seconds") or 600),
            "label": str(cd.get("label") or "")}
    controls = ('<div class="btn-row center" id="durCtl"><button class="btn" type="button" id="start">Başlat</button>'
                '<button class="btn btn-ghost" type="button" id="reset">Sıfırla</button></div>' if mode == "duration" else "")
    settings = (
        '<details class="card settings"><summary>Hedefi değiştir</summary>'
        '<form id="setForm" class="set-grid" novalidate>%s'
        '<div class="field"><label for="lbl">Etiket</label><input id="lbl" maxlength="60" placeholder="ör. Tatil"></div>'
        '<div class="btn-row"><button class="btn btn-sm" type="submit">Kaydet</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="restore">Varsayılana dön</button></div>'
        '<p class="err" id="setErr" aria-live="polite"></p></form></details>'
        % ('<div class="field"><label for="when">Tarih ve saat</label><input id="when" type="datetime-local"></div>'
           if mode == "date" else
           '<div class="field"><label for="mins">Süre (dakika)</label><input id="mins" type="number" min="1" max="1440" step="1"></div>'))
    body = (
        '<div class="app-main"><div class="wrap-sm cd-wrap"><div class="card cd-card" id="cdCard">'
        '<div class="burst" aria-hidden="true"></div><span class="eyebrow" id="lblOut"></span><h1>%s</h1>'
        '<p class="muted" id="tgtOut"></p>'
        '<div class="units" id="units" role="timer" aria-live="off">'
        '<div><b id="uD">0</b><span>gün</span></div><div><b id="uH">00</b><span>saat</span></div>'
        '<div><b id="uM">00</b><span>dakika</span></div><div><b id="uS">00</b><span>saniye</span></div></div>'
        '<div class="bar" aria-hidden="true"><i id="prog"></i></div>'
        '<p class="done-msg" id="doneMsg" hidden role="status">🎉 Süre doldu!</p>%s</div>%s</div></div>'
        % (esc(spec.title), controls, settings))
    css = APP_CSS + r"""
.cd-wrap{display:grid;gap:1.2rem}
.cd-card{text-align:center;padding:clamp(1.6rem,6vw,3rem);position:relative;overflow:hidden}
.cd-card h1{font-size:clamp(1.7rem,5vw,2.6rem);margin:.3rem 0}
.units{display:grid;grid-template-columns:repeat(4,1fr);gap:.6rem;margin:1.6rem 0 1rem}
.units div{background:var(--bg-soft);border:1px solid var(--border);border-radius:16px;padding:.9rem .3rem}
.units b{display:block;font-size:clamp(2rem,9vw,3.6rem);font-variant-numeric:tabular-nums;line-height:1.05;font-weight:850}
.units span{font-size:.85rem;color:var(--muted)}
.bar{height:8px;border-radius:999px;background:var(--surface-2);overflow:hidden;margin-bottom:1.2rem}
.bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--accent),var(--accent2));transition:width .3s linear}
.center{justify-content:center}
.done-msg{font-size:1.4rem;font-weight:800;color:var(--accent-text)}
.burst{position:absolute;inset:0;pointer-events:none;opacity:0;background-image:radial-gradient(circle,var(--accent) 3px,transparent 4px),radial-gradient(circle,var(--accent2) 3px,transparent 4px),radial-gradient(circle,#ffd166 3px,transparent 4px);background-size:40px 40px,56px 56px,72px 72px;background-position:0 0,20px 10px,35px 25px}
.cd-card.done .burst{opacity:.6;animation:fall 3s linear infinite}
@keyframes fall{to{background-position:0 400px,20px 570px,35px 745px}}
.settings summary{cursor:pointer;font-weight:700}
.set-grid{display:grid;gap:.3rem;margin-top:1rem}
"""
    js_code = r"""
(function(){
var C=__CD__,card=NX.$("#cdCard"),beeped=false;
function p2(n){return String(n).padStart(2,"0")}
function nextNewYear(){var n=new Date();return [n.getFullYear()+1,1,1,0,0,0]}
function validT(t){return Array.isArray(t)&&t.length===6&&t.every(function(x){return typeof x==="number"&&isFinite(x)})}
var saved=NX.load("hedef",null,function(v){return v&&typeof v==="object"&&(C.mode==="date"?validT(v.t):typeof v.s==="number"&&v.s>0&&v.s<=86400)&&typeof v.l==="string"});
var label=(saved&&saved.l)||C.label||"",targetArr=C.mode==="date"?((saved&&saved.t)||(validT(C.target)?C.target:nextNewYear())):null;
var total=C.mode==="duration"?((saved&&saved.s)||C.seconds)*1000:0,remain=total,running=false,endAt=0;
function dateOf(t){return new Date(t[0],t[1]-1,t[2],t[3],t[4],t[5])}
function beep(){try{var A=window.AudioContext||window.webkitAudioContext;if(!A)return;var ac=new A(),t=ac.currentTime;[0,.25,.5].forEach(function(o){var os=ac.createOscillator(),g=ac.createGain();os.frequency.value=880;g.gain.setValueAtTime(0.0001,t+o);g.gain.exponentialRampToValueAtTime(0.25,t+o+.02);g.gain.exponentialRampToValueAtTime(0.0001,t+o+.2);os.connect(g);g.connect(ac.destination);os.start(t+o);os.stop(t+o+.22)});setTimeout(function(){ac.close()},1200)}catch(e){}}
function paint(ms){var s=Math.max(0,Math.ceil(ms/1000));NX.$("#uD").textContent=Math.floor(s/86400);NX.$("#uH").textContent=p2(Math.floor(s%86400/3600));NX.$("#uM").textContent=p2(Math.floor(s%3600/60));NX.$("#uS").textContent=p2(s%60);
document.title=(s>0?(s>=86400?Math.floor(s/86400)+"g ":"")+p2(Math.floor(s%86400/3600))+":"+p2(Math.floor(s%3600/60))+":"+p2(s%60)+" · ":"✓ ")+(label||__TITLE__);
var done=ms<=0;card.classList.toggle("done",done);NX.$("#doneMsg").hidden=!done;if(done&&!beeped){beeped=true;beep()}if(!done)beeped=false}
function head(){NX.$("#lblOut").textContent=label;if(C.mode==="date"){var d=dateOf(targetArr);NX.$("#tgtOut").textContent="Hedef: "+d.toLocaleString("tr-TR",{weekday:"long",day:"numeric",month:"long",year:"numeric",hour:"2-digit",minute:"2-digit"})}else{NX.$("#tgtOut").textContent="Süre: "+Math.round(total/60000)+" dakika"}}
if(C.mode==="date")NX.$(".bar").hidden=true;
function tick(){if(C.mode==="date"){paint(dateOf(targetArr)-Date.now())}else{if(running){remain=endAt-Date.now();if(remain<=0){remain=0;running=false;btn()}}paint(remain);NX.$("#prog").style.width=(100-remain/total*100)+"%"}}
function loop(){tick();setTimeout(loop,C.mode==="duration"&&running?200:1000-Date.now()%1000+5)}
var sb=NX.$("#start");function btn(){if(sb)sb.textContent=running?"Duraklat":(remain<total&&remain>0?"Devam et":"Başlat")}
if(sb){sb.addEventListener("click",function(){if(running){remain=endAt-Date.now();running=false}else{if(remain<=0)remain=total;endAt=Date.now()+remain;running=true}btn();tick()});
NX.$("#reset").addEventListener("click",function(){running=false;remain=total;btn();tick()});
document.addEventListener("keydown",function(e){if(e.key===" "&&e.target===document.body){e.preventDefault();sb.click()}})}
var form=NX.$("#setForm"),err=NX.$("#setErr");NX.$("#lbl").value=label;
if(C.mode==="date"){var d0=dateOf(targetArr);NX.$("#when").value=d0.getFullYear()+"-"+p2(d0.getMonth()+1)+"-"+p2(d0.getDate())+"T"+p2(d0.getHours())+":"+p2(d0.getMinutes())}else{NX.$("#mins").value=Math.round(total/60000)}
form.addEventListener("submit",function(e){e.preventDefault();label=NX.$("#lbl").value.trim().slice(0,60);if(C.mode==="date"){var v=NX.$("#when").value,m=/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(v);if(!m){err.textContent="Lütfen geçerli bir tarih ve saat seçin.";return}targetArr=[+m[1],+m[2],+m[3],+m[4],+m[5],0];NX.save("hedef",{t:targetArr,l:label})}
else{var mn=parseInt(NX.$("#mins").value,10);if(!(mn>=1&&mn<=1440)){err.textContent="Süre 1 ile 1440 dakika arasında olmalı.";return}total=mn*60000;remain=total;running=false;btn();NX.save("hedef",{s:mn*60,l:label})}err.textContent="";head();tick();NX.toast("Hedef kaydedildi")});
NX.$("#restore").addEventListener("click",function(){try{localStorage.removeItem(NX.key("hedef"))}catch(e){}location.reload()});
head();btn();loop();
})();
""".replace("__CD__", js(data)).replace("__TITLE__", js(spec.title))
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- stopwatch

def build_stopwatch(spec: Any) -> Page:
    body = (
        '<div class="app-main"><div class="wrap-sm">%s<div class="card sw">'
        '<div class="sw-time big-num" id="t" role="timer" aria-live="off">00:00,00</div>'
        '<div class="btn-row center"><button class="btn sw-main" type="button" id="go">Başlat</button>'
        '<button class="btn btn-ghost" type="button" id="lap" disabled>Tur</button>'
        '<button class="btn btn-ghost" type="button" id="rs" disabled>Sıfırla</button></div>'
        '<p class="hint center-t">Kısayollar: <kbd>Boşluk</kbd> başlat/durdur · <kbd>L</kbd> tur · <kbd>R</kbd> sıfırla</p>'
        '<table class="laps" id="laps" hidden><caption class="sr-only">Turlar</caption><thead><tr><th scope="col">Tur</th>'
        '<th scope="col">Tur süresi</th><th scope="col">Toplam</th></tr></thead><tbody id="lapBody"></tbody></table>'
        "</div></div></div>" % _app_head(spec))
    css = APP_CSS + r"""
.sw{text-align:center;padding:clamp(1.4rem,5vw,2.4rem)}
.sw-time{font-size:clamp(3rem,15vw,5.6rem);line-height:1;margin:.5rem 0 1.6rem}
.center{justify-content:center}
.center-t{text-align:center}
.sw-main{min-width:8rem}
.laps{width:100%;border-collapse:collapse;margin-top:1.4rem;font-variant-numeric:tabular-nums}
.laps th,.laps td{padding:.55rem;border-bottom:1px solid var(--border)}
.laps th{color:var(--muted);font-weight:600;font-size:.9rem}
.laps tr.best td{color:var(--success);font-weight:700}
.laps tr.worst td{color:var(--danger);font-weight:700}
"""
    js_code = r"""
(function(){
var run=false,acc=0,t0=0,laps=[],raf=0,el=NX.$("#t"),go=NX.$("#go"),lb=NX.$("#lap"),rs=NX.$("#rs");
function now(){return (window.performance&&performance.now)?performance.now():Date.now()}
function elapsed(){return acc+(run?now()-t0:0)}
function fmt(ms){var cs=Math.floor(ms/10),h=Math.floor(cs/360000),m=Math.floor(cs%360000/6000),s=Math.floor(cs%6000/100),c=cs%100;function p(n){return String(n).padStart(2,"0")}return (h?h+":":"")+p(m)+":"+p(s)+","+p(c)}
function frame(){el.textContent=fmt(elapsed());if(run)raf=requestAnimationFrame(frame)}
function toggle(){if(run){acc+=now()-t0;run=false;cancelAnimationFrame(raf)}else{t0=now();run=true;raf=requestAnimationFrame(frame)}go.textContent=run?"Durdur":"Devam et";lb.disabled=!run;rs.disabled=run||elapsed()===0;el.setAttribute("aria-label","Geçen süre "+fmt(elapsed()));frame()}
function lap(){if(!run)return;var tot=elapsed(),prev=laps.length?laps[laps.length-1].tot:0;laps.push({tot:tot,d:tot-prev});draw()}
function reset(){if(run)return;acc=0;laps=[];el.textContent=fmt(0);go.textContent="Başlat";rs.disabled=true;draw()}
function draw(){var tb=NX.$("#lapBody");tb.textContent="";NX.$("#laps").hidden=!laps.length;if(!laps.length)return;var ds=laps.map(function(l){return l.d}),mn=Math.min.apply(null,ds),mx=Math.max.apply(null,ds);
for(var i=laps.length-1;i>=0;i--){var l=laps[i],tr=NX.el("tr",{"class":laps.length>1?(l.d===mn?"best":l.d===mx?"worst":""):""});tr.appendChild(NX.el("td",null,(i+1)+(laps.length>1&&l.d===mn?" · en iyi":laps.length>1&&l.d===mx?" · en yavaş":"")));tr.appendChild(NX.el("td",null,fmt(l.d)));tr.appendChild(NX.el("td",null,fmt(l.tot)));tb.appendChild(tr)}}
go.addEventListener("click",toggle);lb.addEventListener("click",lap);rs.addEventListener("click",reset);
document.addEventListener("keydown",function(e){var tag=(e.target&&e.target.tagName)||"";if(/INPUT|TEXTAREA|SELECT/.test(tag)||e.ctrlKey||e.metaKey||e.altKey)return;if(e.key===" "){e.preventDefault();toggle()}else if(e.key==="l"||e.key==="L"){lap()}else if(e.key==="r"||e.key==="R"){reset()}});
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- pomodoro

def build_pomodoro(spec: Any) -> Page:
    work = int(opt(spec, "work_minutes", 25) or 25)
    body = (
        '<div class="app-main"><div class="wrap-sm">%s<div class="card pomo" id="pomo">'
        '<div class="modes" role="tablist" aria-label="Mod"><button class="chip" type="button" role="tab" data-m="work" aria-selected="true">Odaklan</button>'
        '<button class="chip" type="button" role="tab" data-m="short" aria-selected="false">Kısa mola</button>'
        '<button class="chip" type="button" role="tab" data-m="long" aria-selected="false">Uzun mola</button></div>'
        '<div class="ring"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" class="trk"/>'
        '<circle cx="60" cy="60" r="52" class="prg" id="prg"/></svg><div class="ring-in"><div class="pt big-num" id="pt" role="timer">25:00</div>'
        '<div class="muted" id="pm">Odaklanma zamanı</div></div></div>'
        '<div class="btn-row center"><button class="btn" type="button" id="ps">Başlat</button>'
        '<button class="btn btn-ghost" type="button" id="pr">Sıfırla</button><button class="btn btn-ghost" type="button" id="pk">Atla ⏭</button></div>'
        '<p class="dots" id="dots" aria-live="polite"></p></div>'
        '<details class="card psettings"><summary>Ayarlar</summary><form id="pform" class="pgrid">'
        '<div class="field"><label for="sw">Odak (dk)</label><input id="sw" type="number" min="1" max="120"></div>'
        '<div class="field"><label for="ss">Kısa mola (dk)</label><input id="ss" type="number" min="1" max="60"></div>'
        '<div class="field"><label for="sl">Uzun mola (dk)</label><input id="sl" type="number" min="1" max="90"></div>'
        '<div class="field"><label for="se">Uzun mola her … turda</label><input id="se" type="number" min="2" max="10"></div>'
        '<label class="check"><input type="checkbox" id="sa"> Sonraki turu otomatik başlat</label>'
        '<button class="btn btn-sm" type="submit">Kaydet</button></form></details></div></div>' % _app_head(spec))
    css = APP_CSS + r"""
.pomo{text-align:center;padding:clamp(1.4rem,5vw,2.4rem)}
.modes{display:flex;justify-content:center;flex-wrap:wrap;gap:.5rem}
.modes [aria-selected="true"]{background:var(--accent);color:var(--on-accent);border-color:transparent}
.ring{position:relative;width:min(300px,80vw);margin:1.6rem auto}
.ring svg{width:100%;height:auto;transform:rotate(-90deg)}
.trk{fill:none;stroke:var(--surface-2);stroke-width:8}
.prg{fill:none;stroke:var(--accent);stroke-width:8;stroke-linecap:round;stroke-dasharray:326.73;stroke-dashoffset:0;transition:stroke-dashoffset .4s linear}
.ring-in{position:absolute;inset:0;display:grid;place-content:center}
.pt{font-size:clamp(2.8rem,13vw,4.4rem);line-height:1}
.center{justify-content:center}
.dots{font-size:1.4rem;letter-spacing:.3rem;margin:1.2rem 0 0;min-height:1.5em}
.psettings{margin-top:1.2rem}
.psettings summary{cursor:pointer;font-weight:700}
.pgrid{display:grid;gap:.2rem 1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,160px),1fr));margin-top:1rem;align-items:end}
"""
    js_code = r"""
(function(){
var DEF={work:__WORK__,short:5,long:15,every:4,auto:false};
function valid(v){return v&&typeof v==="object"&&["work","short","long","every"].every(function(k){return typeof v[k]==="number"&&v[k]>=1&&v[k]<=120})&&typeof v.auto==="boolean"}
var S=NX.load("ayar",DEF,valid),mode="work",done=0,running=false,endAt=0,remain=S.work*60000,C=2*Math.PI*52;
var names={work:"Odaklanma zamanı",short:"Kısa mola",long:"Uzun mola"};
function total(){return S[mode]*60000}
function p2(n){return String(n).padStart(2,"0")}
function beep(){try{var A=window.AudioContext||window.webkitAudioContext;if(!A)return;var ac=new A(),t=ac.currentTime;[0,.3].forEach(function(o,i){var os=ac.createOscillator(),g=ac.createGain();os.frequency.value=i?660:880;g.gain.setValueAtTime(.0001,t+o);g.gain.exponentialRampToValueAtTime(.3,t+o+.02);g.gain.exponentialRampToValueAtTime(.0001,t+o+.25);os.connect(g);g.connect(ac.destination);os.start(t+o);os.stop(t+o+.27)});setTimeout(function(){ac.close()},1000)}catch(e){}}
function paint(){var s=Math.max(0,Math.ceil(remain/1000)),txt=p2(Math.floor(s/60))+":"+p2(s%60);NX.$("#pt").textContent=txt;NX.$("#pm").textContent=names[mode];document.title=txt+" · "+names[mode];
NX.$("#prg").style.strokeDashoffset=(C*(1-remain/total())).toFixed(2);NX.$("#ps").textContent=running?"Duraklat":(remain<total()?"Devam et":"Başlat");
var d="";for(var i=0;i<S.every;i++)d+=i<done%S.every?"●":"○";NX.$("#dots").textContent=d+"  ·  "+done+" tur tamamlandı";
NX.$$(".modes [data-m]").forEach(function(b){b.setAttribute("aria-selected",String(b.getAttribute("data-m")===mode))})}
function setMode(m,auto){mode=m;remain=total();running=false;if(auto&&S.auto){running=true;endAt=Date.now()+remain}paint()}
function finish(){beep();if(mode==="work"){done++;NX.toast("Harika! Mola zamanı.");setMode(done%S.every===0?"long":"short",true)}else{NX.toast("Mola bitti, odaklanalım.");setMode("work",true)}}
function tick(){if(running){remain=endAt-Date.now();if(remain<=0){remain=0;running=false;paint();finish()}}paint()}
setInterval(tick,250);
NX.$("#ps").addEventListener("click",function(){if(running){remain=endAt-Date.now();running=false}else{endAt=Date.now()+remain;running=true}paint()});
NX.$("#pr").addEventListener("click",function(){running=false;remain=total();paint()});
NX.$("#pk").addEventListener("click",function(){running=false;remain=0;finish()});
NX.$$(".modes [data-m]").forEach(function(b){b.addEventListener("click",function(){setMode(b.getAttribute("data-m"),false)})});
document.addEventListener("keydown",function(e){if(e.key===" "&&e.target===document.body){e.preventDefault();NX.$("#ps").click()}});
var f=NX.$("#pform");NX.$("#sw").value=S.work;NX.$("#ss").value=S.short;NX.$("#sl").value=S.long;NX.$("#se").value=S.every;NX.$("#sa").checked=S.auto;
f.addEventListener("submit",function(e){e.preventDefault();function v(id,lo,hi,d){var n=parseInt(NX.$(id).value,10);return n>=lo&&n<=hi?n:d}S={work:v("#sw",1,120,25),short:v("#ss",1,60,5),long:v("#sl",1,90,15),every:v("#se",2,10,4),auto:NX.$("#sa").checked};NX.save("ayar",S);running=false;remain=total();paint();NX.toast("Ayarlar kaydedildi")});
paint();
})();
""".replace("__WORK__", js(max(1, min(120, work))))
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- quiz

QUESTIONS = [
    ("Türkiye'nin başkenti neresidir?", ["Ankara", "İstanbul", "İzmir", "Bursa"], "Ankara, 13 Ekim 1923'ten beri başkenttir."),
    ("Dünyanın en büyük okyanusu hangisidir?", ["Büyük Okyanus (Pasifik)", "Atlas Okyanusu", "Hint Okyanusu", "Arktik Okyanusu"], "Büyük Okyanus, Dünya yüzeyinin yaklaşık üçte birini kaplar."),
    ("Su, deniz seviyesinde kaç °C'de kaynar?", ["100", "90", "110", "120"], "Deniz seviyesindeki basınçta saf su 100 °C'de kaynar."),
    ("İstiklal Marşı'nın şairi kimdir?", ["Mehmet Akif Ersoy", "Namık Kemal", "Yahya Kemal Beyatlı", "Nazım Hikmet"], "İstiklal Marşı 12 Mart 1921'de kabul edildi."),
    ("Güneş Sistemi'nin en büyük gezegeni hangisidir?", ["Jüpiter", "Satürn", "Neptün", "Dünya"], "Jüpiter, diğer tüm gezegenlerin toplamından daha büyük kütleye sahiptir."),
    ("Artık yıl olmayan bir yılda kaç gün vardır?", ["365", "360", "364", "366"], "Artık yıllarda şubat 29 gün çeker ve yıl 366 gün olur."),
    ("İnsan vücudunun en büyük organı hangisidir?", ["Deri", "Karaciğer", "Akciğer", "Beyin"], "Deri, vücudu dış etkenlere karşı koruyan en büyük organdır."),
    ("Mona Lisa tablosunu kim yapmıştır?", ["Leonardo da Vinci", "Michelangelo", "Rafael", "Vincent van Gogh"], "Tablo bugün Paris'teki Louvre Müzesi'nde sergilenir."),
    ("Türkiye Cumhuriyeti hangi yıl ilan edilmiştir?", ["1923", "1919", "1920", "1938"], "Cumhuriyet 29 Ekim 1923'te ilan edildi."),
    ("Işığın boşluktaki hızı saniyede yaklaşık kaç kilometredir?", ["300.000", "30.000", "3.000.000", "150.000"], "Işık boşlukta saniyede yaklaşık 299.792 km yol alır."),
    ("Periyodik tabloda “O” simgesi hangi elementi gösterir?", ["Oksijen", "Osmiyum", "Altın", "Gümüş"], "Altının simgesi Au, gümüşünki Ag, osmiyumunki Os'tur."),
    ("Türkiye'nin en yüksek dağı hangisidir?", ["Ağrı Dağı", "Erciyes Dağı", "Uludağ", "Kaçkar Dağı"], "Ağrı Dağı'nın yüksekliği yaklaşık 5.137 metredir."),
    ("Bir üçgenin iç açılarının toplamı kaç derecedir?", ["180", "90", "270", "360"], "Düzlemdeki her üçgenin iç açıları toplamı 180 derecedir."),
    ("Dünya'nın doğal uydusunun adı nedir?", ["Ay", "Titan", "Phobos", "Europa"], "Titan Satürn'ün, Phobos Mars'ın, Europa Jüpiter'in uydusudur."),
    ("“Nutuk” kimin eseridir?", ["Mustafa Kemal Atatürk", "İsmet İnönü", "Ziya Gökalp", "Halide Edib Adıvar"], "Nutuk, 1927'de altı gün süren bir konuşma olarak okundu."),
    ("Tamamı Türkiye sınırları içinde akan en uzun nehir hangisidir?", ["Kızılırmak", "Fırat", "Sakarya", "Dicle"], "Kızılırmak yaklaşık 1.355 km uzunluğundadır."),
    ("Satrançta hangi taş yalnızca çapraz hareket eder?", ["Fil", "Kale", "At", "Vezir"], "Fil yalnızca çapraz, kale yalnızca düz gider; vezir ikisini birden yapar."),
    ("Fotosentez sırasında bitkiler havaya hangi gazı verir?", ["Oksijen", "Karbondioksit", "Azot", "Hidrojen"], "Bitkiler karbondioksit alıp oksijen verir."),
    ("Bir futbol takımı sahaya kaç oyuncuyla çıkar?", ["11", "9", "10", "12"], "Kaleci dahil 11 oyuncu sahada yer alır."),
    ("Ses aşağıdaki ortamlardan hangisinde yayılamaz?", ["Boşluk (vakum)", "Su", "Hava", "Demir"], "Sesin yayılması için madde gerekir; boşlukta ses yayılmaz."),
    ("“Kuyucaklı Yusuf” romanının yazarı kimdir?", ["Sabahattin Ali", "Orhan Pamuk", "Yaşar Kemal", "Reşat Nuri Güntekin"], "Roman 1937'de yayımlandı."),
    ("Hangi gezegen “Kızıl Gezegen” olarak bilinir?", ["Mars", "Venüs", "Merkür", "Jüpiter"], "Mars'ın yüzeyindeki demir oksit ona kızıl rengini verir."),
    ("Bilgisayarda bir bayt kaç bitten oluşur?", ["8", "4", "10", "16"], "Bir bayt 8 bittir."),
    ("Van Gölü hangi coğrafi bölgededir?", ["Doğu Anadolu", "İç Anadolu", "Güneydoğu Anadolu", "Karadeniz"], "Van Gölü Türkiye'nin en büyük gölüdür."),
    ("Olimpiyat bayrağında kaç halka vardır?", ["5", "4", "6", "7"], "Beş halka, beş kıtanın birliğini simgeler."),
]


def build_quiz(spec: Any) -> Page:
    n = count(spec, 10, 3, len(QUESTIONS))
    r = rng(spec, "quiz")
    order = list(range(len(QUESTIONS)))
    r.shuffle(order)
    data = [{"q": QUESTIONS[i][0], "a": QUESTIONS[i][1], "x": QUESTIONS[i][2]} for i in order]
    body = (
        '<div class="app-main"><div class="wrap-sm">'
        '<section class="card qz" id="start"><span class="qz-emoji" aria-hidden="true">🧠</span><h1>%s</h1>'
        '<p class="lead">%s</p><p class="muted" id="qinfo"></p><button class="btn" type="button" id="go">Başla</button>'
        '<p class="hint">Klavye: seçenekler için <kbd>1</kbd>–<kbd>4</kbd>, devam için <kbd>Enter</kbd></p></section>'
        '<section class="card qz" id="play" hidden><div class="qz-top"><span id="qn" class="muted"></span><span id="qs" class="badge"></span></div>'
        '<div class="qbar" aria-hidden="true"><i id="qprog"></i></div><h2 id="qq" tabindex="-1"></h2>'
        '<div class="opts" id="opts" role="group" aria-labelledby="qq"></div><p class="fb" id="fb" aria-live="polite"></p>'
        '<button class="btn" type="button" id="next" hidden>Sonraki soru</button></section>'
        '<section class="card qz" id="end" hidden tabindex="-1"><span class="qz-emoji" aria-hidden="true" id="medal">🏆</span>'
        '<h2 id="score"></h2><p class="lead" id="msg"></p><ol class="review" id="review"></ol>'
        '<button class="btn" type="button" id="again">Tekrar oyna</button></section></div></div>'
        % (esc(spec.title), esc(spec.subtitle)))
    css = APP_CSS + r"""
.qz{padding:clamp(1.4rem,5vw,2.4rem)}
#start,#end{text-align:center}
.qz-emoji{font-size:3.4rem;display:block}
.qz-top{display:flex;justify-content:space-between;align-items:center}
.qbar{height:8px;border-radius:999px;background:var(--surface-2);overflow:hidden;margin:.8rem 0 1.4rem}
.qbar i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--accent),var(--accent2));transition:width .3s ease}
#qq{font-size:clamp(1.25rem,4vw,1.6rem);outline:none}
.opts{display:grid;gap:.6rem;margin:1.2rem 0}
.opt{display:flex;gap:.8rem;align-items:center;text-align:left;min-height:54px;padding:.7rem 1rem;border-radius:14px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font:inherit;font-size:1.02rem;cursor:pointer}
.opt:hover:not([disabled]){border-color:var(--accent-text)}
.opt .n{flex:none;display:inline-grid;place-items:center;width:28px;height:28px;border-radius:8px;background:var(--surface);border:1px solid var(--border);font-weight:800;font-size:.9rem}
.opt.ok{border-color:var(--success);background:rgba(46,204,113,.14)}
.opt.bad{border-color:var(--danger);background:rgba(231,76,60,.14)}
.opt[disabled]{cursor:default}
.fb{min-height:1.5em;font-weight:600}
.review{text-align:left;display:grid;gap:.6rem;margin:1.4rem 0}
.review li{padding:.6rem .8rem;border-radius:12px;background:var(--surface-2);border:1px solid var(--border)}
.review .y{color:var(--success)}.review .n{color:var(--danger)}
"""
    js_code = r"""
(function(){
var ALL=__Q__,N=__N__,qs=[],i=0,score=0,answers=[],locked=false;
function shuffle(a){for(var k=a.length-1;k>0;k--){var j=Math.floor(Math.random()*(k+1)),t=a[k];a[k]=a[j];a[j]=t}return a}
NX.$("#qinfo").textContent=N+" soru · her doğru cevap 1 puan";
function show(id){["start","play","end"].forEach(function(s){NX.$("#"+s).hidden=s!==id})}
function begin(first){qs=(first?ALL.slice(0,N):shuffle(ALL.slice()).slice(0,N)).map(function(q){var opts=q.a.map(function(t,k){return {t:t,c:k===0}});return {q:q.q,o:shuffle(opts),x:q.x}});i=0;score=0;answers=[];show("play");ask()}
function ask(){locked=false;var q=qs[i];NX.$("#qn").textContent="Soru "+(i+1)+" / "+qs.length;NX.$("#qs").textContent="Puan: "+score;NX.$("#qprog").style.width=(i/qs.length*100)+"%";var h=NX.$("#qq");h.textContent=q.q;
var box=NX.$("#opts");box.textContent="";q.o.forEach(function(o,k){var b=NX.el("button",{"class":"opt",type:"button"});b.appendChild(NX.el("span",{"class":"n","aria-hidden":"true"},k+1));b.appendChild(NX.el("span",null,o.t));b.addEventListener("click",function(){pick(k)});box.appendChild(b)});
NX.$("#fb").textContent="";NX.$("#next").hidden=true;h.focus()}
function pick(k){if(locked)return;locked=true;var q=qs[i],bs=NX.$$(".opt"),ok=q.o[k].c;bs.forEach(function(b,j){b.disabled=true;if(q.o[j].c)b.classList.add("ok");else if(j===k)b.classList.add("bad")});if(ok)score++;
answers.push({q:q.q,ok:ok,right:q.o.filter(function(o){return o.c})[0].t});NX.$("#qs").textContent="Puan: "+score;
NX.$("#fb").textContent=(ok?"✓ Doğru! ":"✗ Yanlış. ")+q.x;var nx=NX.$("#next");nx.textContent=i+1<qs.length?"Sonraki soru":"Sonucu gör";nx.hidden=false;nx.focus()}
function next(){i++;if(i<qs.length)ask();else end()}
function end(){NX.$("#qprog").style.width="100%";show("end");var pct=Math.round(score/qs.length*100);NX.$("#score").textContent=score+" / "+qs.length+" doğru (%"+pct+")";NX.$("#medal").textContent=pct>=80?"🏆":pct>=50?"👏":"📚";
NX.$("#msg").textContent=pct>=80?"Muhteşem! Genel kültürün çok güçlü.":pct>=50?"Güzel sonuç! Biraz daha pratikle zirvedesin.":"Fena değil — tekrar dene, her seferinde öğreniyorsun.";
var ol=NX.$("#review");ol.textContent="";answers.forEach(function(a){var li=NX.el("li");li.appendChild(NX.el("b",{"class":a.ok?"y":"n"},a.ok?"✓ ":"✗ "));li.appendChild(document.createTextNode(a.q+" — "+a.right));ol.appendChild(li)});NX.$("#end").focus()}
NX.$("#go").addEventListener("click",function(){begin(true)});NX.$("#next").addEventListener("click",next);NX.$("#again").addEventListener("click",function(){begin(false)});
document.addEventListener("keydown",function(e){if(NX.$("#play").hidden)return;if(/^[1-4]$/.test(e.key)&&!locked){var k=+e.key-1;if(k<qs[i].o.length)pick(k)}else if(e.key==="Enter"&&locked&&document.activeElement!==NX.$("#next")){e.preventDefault();next()}});
})();
""".replace("__Q__", js(data)).replace("__N__", js(n))
    return Page(body=body, css=css, js=js_code, app=True)
