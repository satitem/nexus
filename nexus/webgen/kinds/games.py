"""nexus/webgen/kinds/games.py — tarayıcı oyunları: yılan, XOX, sayı tahmin, hafıza kartları, tuğla kırma."""

from __future__ import annotations

from typing import Any

from ..theme import Page, esc, js
from ._util import count, opt
from .apps import APP_CSS, _app_head

GAME_CSS = APP_CSS + r"""
.game{width:min(560px,calc(100% - 2rem));margin-inline:auto}
.hud{display:flex;justify-content:space-between;align-items:center;gap:.6rem;margin-bottom:.8rem;flex-wrap:wrap}
.hud .stat-box{display:flex;gap:1rem}
.hud b{font-variant-numeric:tabular-nums}
.stage{position:relative;border-radius:18px;overflow:hidden;border:1px solid var(--border);background:var(--bg-soft);box-shadow:var(--shadow)}
.stage canvas{display:block;width:100%;height:auto;touch-action:none}
.overlay{position:absolute;inset:0;display:grid;place-content:center;text-align:center;gap:.6rem;padding:1rem;background:rgba(var(--bg-rgb),.78);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px)}
.overlay h2{margin:0;font-size:clamp(1.4rem,5vw,2rem)}
.overlay p{margin:0}
.pad{display:grid;grid-template-columns:repeat(3,64px);grid-template-rows:repeat(2,56px);gap:.4rem;justify-content:center;margin:1rem auto 0}
.pad button{border-radius:14px;border:1px solid var(--border);background:var(--surface);color:var(--text);font-size:1.4rem;cursor:pointer;touch-action:manipulation}
.pad button:active{background:var(--accent);color:var(--on-accent)}
.pad .up{grid-column:2}.pad .left{grid-column:1;grid-row:2}.pad .down{grid-column:2;grid-row:2}.pad .right{grid-column:3;grid-row:2}
.keys-hint{text-align:center;margin-top:.8rem}
"""


# ---------------------------------------------------------------- snake

def build_game_snake(spec: Any) -> Page:
    speed = opt(spec, "speed", "normal")
    start_ms = {"fast": 95, "slow": 180}.get(speed, 135)
    body = (
        '<div class="app-main"><div class="game">%s<div class="hud"><div class="stat-box"><span>Skor: <b id="score">0</b></span>'
        '<span>En iyi: <b id="best">0</b></span></div><button class="btn btn-ghost btn-sm" type="button" id="pause">Duraklat</button></div>'
        '<div class="stage"><canvas id="cv" width="400" height="400" role="img" aria-label="Yılan oyun alanı"></canvas>'
        '<div class="overlay" id="ov"><h2 id="ovT">Yılan</h2><p class="muted" id="ovP">Yemleri topla, duvara ve kendine çarpma.</p>'
        '<button class="btn" type="button" id="play">Oyna</button></div></div>'
        '<div class="pad" aria-label="Yön düğmeleri"><button class="up" type="button" data-d="up" aria-label="Yukarı">▲</button>'
        '<button class="left" type="button" data-d="left" aria-label="Sola">◀</button><button class="down" type="button" data-d="down" aria-label="Aşağı">▼</button>'
        '<button class="right" type="button" data-d="right" aria-label="Sağa">▶</button></div>'
        '<p class="hint keys-hint">Ok tuşları / WASD · kaydırarak oynayabilirsin · Boşluk ya da P: duraklat</p></div></div>'
        % _app_head(spec))
    js_code = r"""
(function(){
var N=20,CELL=20,START=__START__,cv=NX.$("#cv"),c=cv.getContext("2d"),snake,dir,queue,food,score,best=NX.load("rekor",0,function(v){return typeof v==="number"&&v>=0&&v<1e6}),state="ready",step=START,acc=0,last=0;
NX.$("#best").textContent=best;
var D={up:[0,-1],down:[0,1],left:[-1,0],right:[1,0]};
function reset(){snake=[[9,10],[8,10],[7,10]];dir="right";queue=[];score=0;step=START;NX.$("#score").textContent=0;place()}
function place(){var free=[];for(var x=0;x<N;x++)for(var y=0;y<N;y++){if(!snake.some(function(s){return s[0]===x&&s[1]===y}))free.push([x,y])}food=free.length?free[Math.floor(Math.random()*free.length)]:null}
function turn(d){var lastDir=queue.length?queue[queue.length-1]:dir;if(D[d][0]===-D[lastDir][0]&&D[d][1]===-D[lastDir][1])return;if(d===lastDir)return;if(queue.length<3)queue.push(d);if(state==="ready")start()}
function tick(){if(queue.length)dir=queue.shift();var h=snake[0],n=[h[0]+D[dir][0],h[1]+D[dir][1]];
if(n[0]<0||n[1]<0||n[0]>=N||n[1]>=N||snake.some(function(s,i){return i<snake.length-1&&s[0]===n[0]&&s[1]===n[1]})){over();return}
snake.unshift(n);if(food&&n[0]===food[0]&&n[1]===food[1]){score++;NX.$("#score").textContent=score;step=Math.max(60,START-score*3);place();if(!food){win();return}}else snake.pop()}
function css(n,f){return NX.css(n)||f}
function draw(){var bg=css("--surface-2","#1b2239"),acc=css("--accent","#2ecc71"),acc2=css("--accent2","#22a6b3");c.fillStyle=bg;c.fillRect(0,0,400,400);
c.fillStyle="rgba(127,127,127,.08)";for(var x=0;x<N;x++)for(var y=0;y<N;y++)if((x+y)%2===0)c.fillRect(x*CELL,y*CELL,CELL,CELL);
if(food){c.fillStyle="#ff4d6d";c.beginPath();c.arc(food[0]*CELL+10,food[1]*CELL+10,7,0,Math.PI*2);c.fill();c.fillStyle="#3ddc84";c.fillRect(food[0]*CELL+9,food[1]*CELL+1,3,5)}
snake.forEach(function(s,i){c.fillStyle=i===0?acc:acc2;var p=i===0?1:2;c.beginPath();if(c.roundRect)c.roundRect(s[0]*CELL+p,s[1]*CELL+p,CELL-2*p,CELL-2*p,6);else c.rect(s[0]*CELL+p,s[1]*CELL+p,CELL-2*p,CELL-2*p);c.fill()});
var h=snake[0],dx=D[dir][0],dy=D[dir][1];c.fillStyle="#fff";[[-1,1],[1,1]].forEach(function(o){var ex=h[0]*CELL+10+dx*4+(dy?o[0]*4:0),ey=h[1]*CELL+10+dy*4+(dx?o[0]*4:0);c.beginPath();c.arc(ex,ey,2.6,0,Math.PI*2);c.fill()})}
function loop(t){if(state!=="run")return;var dt=Math.min(250,t-(last||t));last=t;acc+=dt;while(acc>=step&&state==="run"){acc-=step;tick()}draw();requestAnimationFrame(loop)}
function show(t,p,b){NX.$("#ovT").textContent=t;NX.$("#ovP").textContent=p;NX.$("#play").textContent=b;NX.$("#ov").hidden=false}
function start(){if(state==="over"||state==="ready"&&!snake)reset();state="run";NX.$("#ov").hidden=true;last=0;acc=0;NX.$("#pause").textContent="Duraklat";requestAnimationFrame(loop);cv.focus()}
function over(){state="over";if(score>best){best=score;NX.save("rekor",best);NX.$("#best").textContent=best}draw();show("Oyun bitti","Skorun: "+score+(score>=best&&score>0?" · yeni rekor! 🎉":""),"Tekrar oyna")}
function win(){state="over";if(score>best){best=score;NX.save("rekor",best)}show("Kazandın! 🏆","Tüm alanı doldurdun.","Tekrar oyna")}
function pause(){if(state==="run"){state="pause";show("Duraklatıldı","Devam etmek için düğmeye bas ya da Boşluk.","Devam et");NX.$("#pause").textContent="Devam et"}else if(state==="pause"){start()}}
NX.$("#play").addEventListener("click",function(){if(state==="over")reset();start()});NX.$("#pause").addEventListener("click",pause);
var KM={ArrowUp:"up",ArrowDown:"down",ArrowLeft:"left",ArrowRight:"right",w:"up",s:"down",a:"left",d:"right",W:"up",S:"down",A:"left",D:"right"};
document.addEventListener("keydown",function(e){if(KM[e.key]){e.preventDefault();if(state==="run"||state==="ready")turn(KM[e.key])}else if(e.key===" "||e.key==="p"||e.key==="P"){e.preventDefault();if(state==="ready"||state==="over"){if(state==="over")reset();start()}else pause()}});
NX.$$(".pad button").forEach(function(b){b.addEventListener("pointerdown",function(e){e.preventDefault();if(state==="over"){reset();start()}turn(b.getAttribute("data-d"))})});
var sx=0,sy=0,sw=false;cv.addEventListener("pointerdown",function(e){sx=e.clientX;sy=e.clientY;sw=true});cv.addEventListener("pointerup",function(e){if(!sw)return;sw=false;var dx=e.clientX-sx,dy=e.clientY-sy;if(Math.max(Math.abs(dx),Math.abs(dy))<24)return;turn(Math.abs(dx)>Math.abs(dy)?(dx>0?"right":"left"):(dy>0?"down":"up"))});
document.addEventListener("visibilitychange",function(){if(document.hidden&&state==="run")pause()});
reset();draw();
})();
""".replace("__START__", js(start_ms))
    return Page(body=body, css=GAME_CSS, js=js_code, app=True)


# ---------------------------------------------------------------- tic-tac-toe

def build_game_tictactoe(spec: Any) -> Page:
    cells = "".join('<button class="cell" type="button" data-i="%d" aria-label="Satır %d, sütun %d: boş"></button>'
                    % (i, i // 3 + 1, i % 3 + 1) for i in range(9))
    body = (
        '<div class="app-main"><div class="game">%s<div class="card ttt-ctl">'
        '<div class="field"><label for="mode">Mod</label><select id="mode"><option value="ai">Bilgisayara karşı</option><option value="pvp">İki kişilik</option></select></div>'
        '<div class="field"><label for="lvl">Zorluk</label><select id="lvl"><option value="easy">Kolay</option><option value="mid">Orta</option>'
        '<option value="hard" selected>Zor (yenilmez)</option></select></div>'
        '<div class="field"><label for="first">İlk hamle</label><select id="first"><option value="me">Ben (X)</option><option value="cpu">Bilgisayar</option></select></div></div>'
        '<p class="status" id="status" aria-live="polite"></p><div class="board" id="board" role="grid" aria-label="XOX tahtası">%s</div>'
        '<div class="score"><div><span>Sen (X)</span><b id="sx">0</b></div><div><span>Berabere</span><b id="sd">0</b></div>'
        '<div><span id="oName">Bilgisayar (O)</span><b id="so">0</b></div></div>'
        '<div class="btn-row center"><button class="btn" type="button" id="again">Yeni oyun</button>'
        '<button class="btn btn-ghost" type="button" id="zero">Skoru sıfırla</button></div></div></div>' % (_app_head(spec), cells))
    css = GAME_CSS + r"""
.ttt-ctl{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:0 1rem;padding:1rem 1rem .2rem;margin-bottom:1rem}
.status{text-align:center;font-weight:700;font-size:1.15rem;min-height:1.6em}
.board{display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;width:min(380px,100%);margin:0 auto;aspect-ratio:1}
.cell{border-radius:18px;border:1px solid var(--border);background:var(--surface);font:900 clamp(2.4rem,12vw,4rem)/1 system-ui,sans-serif;cursor:pointer;color:var(--text);box-shadow:var(--shadow);transition:transform .1s}
.cell:hover:not([aria-disabled="true"]){border-color:var(--accent-text)}
.cell.x{color:var(--accent-text)}.cell.o{color:#ff7675}
.cell.win{background:rgba(var(--accent-rgb),.22);transform:scale(1.04)}
.cell[aria-disabled="true"]{cursor:default}
.score{display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;margin:1.2rem 0;text-align:center}
.score div{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:.6rem}
.score span{display:block;font-size:.82rem;color:var(--muted)}
.score b{font-size:1.5rem}
.center{justify-content:center}
"""
    js_code = r"""
(function(){
var L=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]],b,turn,over,busy=false;
var sc=NX.load("skor",{x:0,o:0,d:0},function(v){return v&&["x","o","d"].every(function(k){return typeof v[k]==="number"&&v[k]>=0})});
var cells=NX.$$(".cell"),mode=NX.$("#mode"),lvl=NX.$("#lvl"),first=NX.$("#first");
function winner(s){for(var i=0;i<L.length;i++){var l=L[i];if(s[l[0]]&&s[l[0]]===s[l[1]]&&s[l[0]]===s[l[2]])return {p:s[l[0]],l:l}}return s.every(Boolean)?{p:"d"}:null}
function minimax(s,p,depth){var w=winner(s);if(w)return w.p==="O"?10-depth:w.p==="X"?depth-10:0;var best=p==="O"?-99:99;for(var i=0;i<9;i++)if(!s[i]){s[i]=p;var v=minimax(s,p==="O"?"X":"O",depth+1);s[i]=null;best=p==="O"?Math.max(best,v):Math.min(best,v)}return best}
function bestMove(){var free=[],i;for(i=0;i<9;i++)if(!b[i])free.push(i);var r=Math.random(),lv=lvl.value;if(lv==="easy"||(lv==="mid"&&r<.45))return free[Math.floor(Math.random()*free.length)];
var bv=-99,bm=[];free.forEach(function(k){b[k]="O";var v=minimax(b,"X",1);b[k]=null;if(v>bv){bv=v;bm=[k]}else if(v===bv)bm.push(k)});return bm[Math.floor(Math.random()*bm.length)]}
function label(i){var r=Math.floor(i/3)+1,c=i%3+1;return "Satır "+r+", sütun "+c+": "+(b[i]?b[i]:"boş")}
function render(){cells.forEach(function(el,i){el.textContent=b[i]||"";el.className="cell"+(b[i]?" "+b[i].toLowerCase():"");el.setAttribute("aria-disabled",String(!!b[i]||over||busy));el.setAttribute("aria-label",label(i))});NX.$("#sx").textContent=sc.x;NX.$("#so").textContent=sc.o;NX.$("#sd").textContent=sc.d}
function status(t){NX.$("#status").textContent=t}
function end(w){over=true;if(w.l)w.l.forEach(function(i){cells[i].classList.add("win")});if(w.p==="d"){sc.d++;status("Berabere! 🤝")}else if(w.p==="X"){sc.x++;status(mode.value==="ai"?"Kazandın! 🎉":"X kazandı! 🎉")}else{sc.o++;status(mode.value==="ai"?"Bilgisayar kazandı.":"O kazandı! 🎉")}NX.save("skor",sc);render();if(w.l)w.l.forEach(function(i){cells[i].classList.add("win")})}
function play(i){if(over||b[i])return;b[i]=turn;var w=winner(b);if(w){end(w);return}turn=turn==="X"?"O":"X";render();if(mode.value==="ai"&&turn==="O")cpu();else status("Sıra: "+turn)}
function cpu(){busy=true;render();status("Bilgisayar düşünüyor…");setTimeout(function(){busy=false;play(bestMove())},NX.reduced?50:380)}
function reset(){b=Array(9).fill(null);over=false;turn="X";NX.$("#oName").textContent=mode.value==="ai"?"Bilgisayar (O)":"Oyuncu 2 (O)";render();if(mode.value==="ai"&&first.value==="cpu"){turn="O";cpu()}else status(mode.value==="ai"?"Sıra sende (X)":"Sıra: X")}
cells.forEach(function(el,i){el.addEventListener("click",function(){if(busy||over||b[i])return;if(mode.value==="ai"&&turn!=="X")return;play(i)});
el.addEventListener("keydown",function(e){var m={ArrowUp:-3,ArrowDown:3,ArrowLeft:-1,ArrowRight:1}[e.key];if(m===undefined)return;e.preventDefault();cells[(i+m+9)%9].focus()})});
NX.$("#again").addEventListener("click",reset);NX.$("#zero").addEventListener("click",function(){sc={x:0,o:0,d:0};NX.save("skor",sc);render()});
[mode,lvl,first].forEach(function(s){s.addEventListener("change",function(){lvl.disabled=first.disabled=mode.value!=="ai";reset()})});
reset();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- guess

def build_game_guess(spec: Any) -> Page:
    rg = opt(spec, "range") or [1, 100]
    try:
        lo, hi = int(rg[0]), int(rg[1])
    except (TypeError, ValueError, IndexError):
        lo, hi = 1, 100
    lo, hi = max(-1000000, min(lo, hi)), min(1000000, max(lo, hi))
    if hi - lo < 9:
        hi = lo + 9
    body = (
        '<div class="app-main"><div class="game">%s<div class="card gs">'
        '<p class="lead center-t" id="range"></p><form id="gf" class="gform" novalidate><label for="g" class="sr-only">Tahminin</label>'
        '<input id="g" type="number" inputmode="numeric" autocomplete="off" aria-describedby="hint">'
        '<button class="btn" type="submit">Tahmin et</button></form>'
        '<p class="hint-big" id="hint" aria-live="polite">İlk tahminini yap!</p>'
        '<div class="thermo" aria-hidden="true"><i id="heat"></i></div>'
        '<div class="gstats"><span>Deneme: <b id="tries">0</b></span><span>En iyi: <b id="best">—</b></span></div>'
        '<ul class="hist" id="hist" aria-label="Önceki tahminler"></ul>'
        '<div class="btn-row center"><button class="btn btn-ghost" type="button" id="new">Yeni oyun</button></div></div></div></div>'
        % _app_head(spec))
    css = GAME_CSS + r"""
.gs{text-align:center;padding:clamp(1.4rem,5vw,2.4rem)}
.center-t{text-align:center}.center{justify-content:center}
.gform{display:flex;gap:.6rem;max-width:360px;margin:1rem auto}
.gform input{font-size:1.4rem;text-align:center;font-weight:700}
.hint-big{font-size:1.3rem;font-weight:800;min-height:1.6em;margin:1rem 0 .6rem}
.thermo{height:12px;border-radius:999px;background:linear-gradient(90deg,#4dabf7,#ffd43b,#ff6b6b);opacity:.35;position:relative;margin:0 auto 1rem;max-width:420px}
.thermo i{position:absolute;top:-5px;width:22px;height:22px;border-radius:50%;background:var(--text);border:3px solid var(--surface);left:0;transform:translateX(-50%);transition:left .3s ease;opacity:0}
.gstats{display:flex;justify-content:center;gap:1.5rem;color:var(--muted)}
.hist{list-style:none;padding:0;margin:1rem 0;display:flex;flex-wrap:wrap;gap:.4rem;justify-content:center}
.hist li{padding:.25rem .7rem;border-radius:999px;border:1px solid var(--border);background:var(--surface-2);font-weight:700;font-variant-numeric:tabular-nums}
.hist li.hi{color:#ff6b6b}.hist li.lo{color:#4dabf7}.hist li.ok{background:var(--success);color:#fff;border-color:transparent}
.gs.won .hint-big{color:var(--success)}
"""
    js_code = r"""
(function(){
var LO=__LO__,HI=__HI__,secret,tries,done,hist,inp=NX.$("#g"),bestKey="rekor_"+LO+"_"+HI;
NX.$("#range").textContent=LO.toLocaleString("tr-TR")+" ile "+HI.toLocaleString("tr-TR")+" arasında bir sayı tuttum.";inp.min=LO;inp.max=HI;
function best(){return NX.load(bestKey,null,function(v){return typeof v==="number"&&v>0})}
function showBest(){var b=best();NX.$("#best").textContent=b?b+" deneme":"—"}
function reset(){secret=LO+Math.floor(Math.random()*(HI-LO+1));tries=0;done=false;hist=[];NX.$("#tries").textContent=0;NX.$("#hint").textContent="İlk tahminini yap! (İdeal: ~"+Math.ceil(Math.log2(HI-LO+1))+" denemede bulunur)";NX.$("#hist").textContent="";NX.$(".gs").classList.remove("won");NX.$("#heat").style.opacity=0;inp.value="";inp.disabled=false;inp.focus();showBest()}
NX.$("#gf").addEventListener("submit",function(e){e.preventDefault();if(done){reset();return}var v=Number(inp.value);if(inp.value.trim()===""||!Number.isInteger(v)||v<LO||v>HI){NX.$("#hint").textContent=LO+" ile "+HI+" arasında bir tam sayı yaz.";inp.setAttribute("aria-invalid","true");inp.focus();return}inp.removeAttribute("aria-invalid");
if(hist.indexOf(v)>=0){NX.$("#hint").textContent=v+" sayısını zaten denedin.";inp.select();return}tries++;hist.push(v);NX.$("#tries").textContent=tries;var li=NX.el("li",{"class":v===secret?"ok":v>secret?"hi":"lo"},v+(v===secret?" ✓":v>secret?" ↓":" ↑"));NX.$("#hist").appendChild(li);
var dist=Math.abs(v-secret)/(HI-LO),heat=NX.$("#heat");heat.style.opacity=1;heat.style.left=(100-Math.min(100,dist*200))+"%";
if(v===secret){done=true;NX.$(".gs").classList.add("won");var b=best(),rec=!b||tries<b;if(rec)NX.save(bestKey,tries);NX.$("#hint").textContent="🎉 Bildin! Sayı "+secret+" · "+tries+" deneme"+(rec?" · yeni rekor!":"");showBest();inp.disabled=true;NX.$("#new").focus();return}
var hot=dist<.02?"🔥 Çok sıcak!":dist<.08?"Sıcak":dist<.2?"Ilık":"❄️ Soğuk";NX.$("#hint").textContent=(v<secret?"Daha büyük ↑":"Daha küçük ↓")+" · "+hot;inp.select()});
NX.$("#new").addEventListener("click",reset);
reset();
})();
""".replace("__LO__", js(lo)).replace("__HI__", js(hi))
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- memory

def build_game_memory(spec: Any) -> Page:
    pairs = count(spec, 8, 4, 12) if opt(spec, "count") else 8
    level = "easy" if pairs <= 6 else ("hard" if pairs >= 10 else "mid")
    body = (
        '<div class="app-main"><div class="game mem">%s<div class="hud"><div class="chips" role="group" aria-label="Zorluk">'
        '<button class="chip" type="button" data-l="easy" aria-pressed="false">Kolay</button>'
        '<button class="chip" type="button" data-l="mid" aria-pressed="false">Orta</button>'
        '<button class="chip" type="button" data-l="hard" aria-pressed="false">Zor</button></div>'
        '<div class="stat-box"><span>Hamle: <b id="moves">0</b></span><span>Süre: <b id="time">0:00</b></span><span>En iyi: <b id="best">—</b></span></div></div>'
        '<div class="grid-m" id="grid" aria-label="Kartlar"></div><p class="status" id="st" aria-live="polite"></p>'
        '<div class="btn-row center"><button class="btn" type="button" id="restart">Yeniden başla</button></div></div></div>'
        % _app_head(spec))
    css = GAME_CSS + r"""
.mem{width:min(640px,calc(100% - 2rem))}
.grid-m{display:grid;gap:.6rem;grid-template-columns:repeat(var(--cols,4),1fr)}
.mcard{aspect-ratio:3/4;border:0;padding:0;background:none;cursor:pointer;perspective:800px;border-radius:14px}
.mcard .in{position:relative;display:block;width:100%;height:100%;transition:transform .45s ease;transform-style:preserve-3d}
.mcard.up .in,.mcard.got .in{transform:rotateY(180deg)}
.mcard .f,.mcard .b{position:absolute;inset:0;border-radius:14px;display:grid;place-items:center;-webkit-backface-visibility:hidden;backface-visibility:hidden;border:1px solid var(--border)}
.mcard .b{background:linear-gradient(135deg,var(--accent),var(--accent2));color:rgba(255,255,255,.85);font-size:1.6rem;font-weight:900}
.mcard .f{transform:rotateY(180deg);background:var(--surface);font-size:clamp(1.8rem,8vw,2.8rem)}
.mcard.got .f{background:rgba(var(--accent-rgb),.18)}
.status{text-align:center;font-weight:700;min-height:1.5em;margin-top:1rem}
.center{justify-content:center}
@media (prefers-reduced-motion:reduce){.mcard .in{transition:none}}
"""
    js_code = r"""
(function(){
var E=["🍎","🍋","🍇","🍓","🍒","🥝","🍑","🍍","🥥","🍉","🌽","🥕"],LV={easy:[6,4],mid:[8,4],hard:[12,6]},NAMES={"🍎":"elma","🍋":"limon","🍇":"üzüm","🍓":"çilek","🍒":"kiraz","🥝":"kivi","🍑":"şeftali","🍍":"ananas","🥥":"hindistan cevizi","🍉":"karpuz","🌽":"mısır","🥕":"havuç"};
var level=__LEVEL__,deck,open,moves,got,t0,timer,lock;
function shuffle(a){for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}return a}
function bestOf(){return NX.load("rekor_"+level,null,function(v){return typeof v==="number"&&v>0})}
function fmt(s){return Math.floor(s/60)+":"+String(s%60).padStart(2,"0")}
function start(){var n=LV[level][0];deck=shuffle(E.slice(0,n).concat(E.slice(0,n)));open=[];moves=0;got=0;t0=0;lock=false;clearInterval(timer);NX.$("#moves").textContent=0;NX.$("#time").textContent="0:00";var b=bestOf();NX.$("#best").textContent=b?b+" hamle":"—";NX.$("#st").textContent="";
NX.$$(".chip[data-l]").forEach(function(c){c.setAttribute("aria-pressed",String(c.getAttribute("data-l")===level))});var g=NX.$("#grid");g.style.setProperty("--cols",LV[level][1]);g.textContent="";
deck.forEach(function(e,i){var b=NX.el("button",{"class":"mcard",type:"button","aria-label":"Kart "+(i+1)+", kapalı"});var inn=NX.el("span",{"class":"in"});inn.appendChild(NX.el("span",{"class":"b","aria-hidden":"true"},"?"));inn.appendChild(NX.el("span",{"class":"f","aria-hidden":"true"},e));b.appendChild(inn);b.addEventListener("click",function(){flip(i,b)});g.appendChild(b)})}
function flip(i,b){if(lock||b.classList.contains("up")||b.classList.contains("got"))return;if(!t0){t0=Date.now();timer=setInterval(function(){NX.$("#time").textContent=fmt(Math.floor((Date.now()-t0)/1000))},500)}
b.classList.add("up");b.setAttribute("aria-label","Kart "+(i+1)+": "+NAMES[deck[i]]);open.push([i,b]);if(open.length<2)return;moves++;NX.$("#moves").textContent=moves;var a=open[0],c=open[1];open=[];
if(deck[a[0]]===deck[c[0]]){[a,c].forEach(function(x){x[1].classList.add("got");x[1].classList.remove("up");x[1].setAttribute("aria-label","Kart "+(x[0]+1)+": "+NAMES[deck[x[0]]]+", eşleşti");x[1].disabled=true});got++;NX.$("#st").textContent="Eşleşme! "+got+" / "+deck.length/2;if(got===deck.length/2)win()}
else{lock=true;NX.$("#st").textContent="Eşleşmedi.";setTimeout(function(){[a,c].forEach(function(x){x[1].classList.remove("up");x[1].setAttribute("aria-label","Kart "+(x[0]+1)+", kapalı")});lock=false},NX.reduced?500:850)}}
function win(){clearInterval(timer);var s=Math.floor((Date.now()-t0)/1000),b=bestOf(),rec=!b||moves<b;if(rec)NX.save("rekor_"+level,moves);NX.$("#best").textContent=(rec?moves:b)+" hamle";NX.$("#st").textContent="🎉 Tebrikler! "+moves+" hamle, "+fmt(s)+(rec?" · yeni rekor!":"")}
NX.$$(".chip[data-l]").forEach(function(c){c.addEventListener("click",function(){level=c.getAttribute("data-l");start()})});
NX.$("#restart").addEventListener("click",start);
start();
})();
""".replace("__LEVEL__", js(level))
    return Page(body=body, css=css, js=js_code, app=True)


# ---------------------------------------------------------------- breakout

def build_game_breakout(spec: Any) -> Page:
    body = (
        '<div class="app-main"><div class="game bo">%s<div class="hud"><div class="stat-box"><span>Skor: <b id="score">0</b></span>'
        '<span>Can: <b id="lives">3</b></span><span>Seviye: <b id="lvl">1</b></span><span>En iyi: <b id="best">0</b></span></div>'
        '<button class="btn btn-ghost btn-sm" type="button" id="pause">Duraklat</button></div>'
        '<div class="stage"><canvas id="cv" width="480" height="360" role="img" aria-label="Tuğla kırma oyun alanı"></canvas>'
        '<div class="overlay" id="ov"><h2 id="ovT">Tuğla Kırma</h2><p class="muted" id="ovP">Raketi hareket ettir, topu düşürme, tüm tuğlaları kır.</p>'
        '<button class="btn" type="button" id="play">Başla</button></div></div>'
        '<div class="pad2"><button type="button" id="bl" aria-label="Raketi sola götür">◀</button><button type="button" id="bf" aria-label="Topu fırlat">⤒</button>'
        '<button type="button" id="br" aria-label="Raketi sağa götür">▶</button></div>'
        '<p class="hint keys-hint">Fare / dokunmatik ile sürükle · ← → ya da A D · Boşluk: fırlat / duraklat</p></div></div>'
        % _app_head(spec))
    css = GAME_CSS + r"""
.bo{width:min(640px,calc(100% - 2rem))}
.pad2{display:grid;grid-template-columns:1fr 1fr 1fr;gap:.5rem;margin-top:.8rem}
.pad2 button{min-height:56px;border-radius:14px;border:1px solid var(--border);background:var(--surface);color:var(--text);font-size:1.4rem;cursor:pointer;touch-action:manipulation;-webkit-user-select:none;user-select:none}
.pad2 button:active{background:var(--accent);color:var(--on-accent)}
"""
    js_code = r"""
(function(){
var W=480,H=360,cv=NX.$("#cv"),c=cv.getContext("2d"),ROWS=5,COLS=8,BW=52,BH=16,GAP=6,TOP=48,LEFT=(W-(COLS*BW+(COLS-1)*GAP))/2;
var paddle,ball,bricks,score,lives,level,state="ready",held=false,keys={},last=0,best=NX.load("rekor",0,function(v){return typeof v==="number"&&v>=0});
NX.$("#best").textContent=best;
var COL=["#ff6b6b","#ffa94d","#ffd43b","#69db7c","#4dabf7","#b197fc"];
function build(){bricks=[];for(var r=0;r<ROWS;r++)for(var k=0;k<COLS;k++)bricks.push({x:LEFT+k*(BW+GAP),y:TOP+r*(BH+GAP),hp:r<level-1?2:1,c:COL[r%COL.length]})}
function newBall(){held=true;ball={x:paddle.x,y:H-40,r:7,vx:0,vy:0}}
function reset(){score=0;lives=3;level=1;paddle={x:W/2,w:84,h:12};build();newBall();hud()}
function hud(){NX.$("#score").textContent=score;NX.$("#lives").textContent=lives;NX.$("#lvl").textContent=level}
function launch(){if(!held)return;held=false;var sp=250+level*30,a=(-60+Math.random()*30)*Math.PI/180;ball.vx=Math.cos(a)*sp*(Math.random()<.5?-1:1)*.6;ball.vy=-Math.abs(Math.sin(a)*sp)-120}
function step(dt){var sp=420;if(keys.left)paddle.x-=sp*dt;if(keys.right)paddle.x+=sp*dt;paddle.x=Math.max(paddle.w/2,Math.min(W-paddle.w/2,paddle.x));
if(held){ball.x=paddle.x;ball.y=H-40;return}ball.x+=ball.vx*dt;ball.y+=ball.vy*dt;
if(ball.x<ball.r){ball.x=ball.r;ball.vx=Math.abs(ball.vx)}if(ball.x>W-ball.r){ball.x=W-ball.r;ball.vx=-Math.abs(ball.vx)}if(ball.y<ball.r){ball.y=ball.r;ball.vy=Math.abs(ball.vy)}
var py=H-28;if(ball.vy>0&&ball.y+ball.r>=py&&ball.y+ball.r<=py+paddle.h+8&&Math.abs(ball.x-paddle.x)<=paddle.w/2+ball.r){var rel=(ball.x-paddle.x)/(paddle.w/2),spd=Math.min(620,Math.hypot(ball.vx,ball.vy)*1.02),ang=rel*60*Math.PI/180;ball.vx=Math.sin(ang)*spd;ball.vy=-Math.cos(ang)*spd;ball.y=py-ball.r}
if(ball.y>H+20){lives--;hud();if(lives<=0){over();return}newBall()}
for(var i=0;i<bricks.length;i++){var b=bricks[i];if(ball.x+ball.r<b.x||ball.x-ball.r>b.x+BW||ball.y+ball.r<b.y||ball.y-ball.r>b.y+BH)continue;
var ox=Math.min(ball.x+ball.r-b.x,b.x+BW-(ball.x-ball.r)),oy=Math.min(ball.y+ball.r-b.y,b.y+BH-(ball.y-ball.r));if(ox<oy)ball.vx=-ball.vx;else ball.vy=-ball.vy;b.hp--;if(b.hp<=0){bricks.splice(i,1);score+=10*level}else score+=5;hud();break}
if(!bricks.length){level++;hud();build();newBall();state="pause";show("Seviye "+level+"!","Tuğlalar sağlamlaştı. Hazır mısın?","Devam")}}
function rr(x,y,w,h,r){c.beginPath();if(c.roundRect)c.roundRect(x,y,w,h,r);else c.rect(x,y,w,h)}
function draw(){c.fillStyle=NX.css("--surface-2")||"#1b2239";c.fillRect(0,0,W,H);bricks.forEach(function(b){c.fillStyle=b.c;c.globalAlpha=b.hp>1?1:.88;rr(b.x,b.y,BW,BH,4);c.fill();if(b.hp>1){c.strokeStyle="#fff";c.lineWidth=2;c.stroke()}});c.globalAlpha=1;
c.fillStyle=NX.css("--accent")||"#fd9644";rr(paddle.x-paddle.w/2,H-28,paddle.w,paddle.h,6);c.fill();c.fillStyle=NX.css("--text")||"#fff";c.beginPath();c.arc(ball.x,ball.y,ball.r,0,Math.PI*2);c.fill();
if(held&&state==="run"){c.fillStyle=NX.css("--muted")||"#999";c.font="14px system-ui,sans-serif";c.textAlign="center";c.fillText("Fırlatmak için Boşluk / dokun",W/2,H/2+40)}}
function loop(t){if(state!=="run")return;var dt=Math.min(.033,(t-(last||t))/1000);last=t;var n=2;for(var i=0;i<n;i++)step(dt/n);if(state==="run"){draw();requestAnimationFrame(loop)}}
function show(t,p,b){NX.$("#ovT").textContent=t;NX.$("#ovP").textContent=p;NX.$("#play").textContent=b;NX.$("#ov").hidden=false}
function run(){state="run";NX.$("#ov").hidden=true;NX.$("#pause").textContent="Duraklat";last=0;requestAnimationFrame(loop)}
function over(){state="over";if(score>best){best=score;NX.save("rekor",best);NX.$("#best").textContent=best}draw();show("Oyun bitti","Skorun: "+score,"Tekrar oyna")}
function pause(){if(state==="run"){state="pause";show("Duraklatıldı","Devam etmek için düğmeye bas.","Devam et");NX.$("#pause").textContent="Devam et"}else if(state==="pause")run()}
NX.$("#play").addEventListener("click",function(){if(state==="over"||state==="ready"){reset()}run()});NX.$("#pause").addEventListener("click",pause);
function toX(e){var r=cv.getBoundingClientRect();return (e.clientX-r.left)/r.width*W}
cv.addEventListener("pointermove",function(e){if(state==="run")paddle.x=toX(e)});cv.addEventListener("pointerdown",function(e){if(state==="run"){paddle.x=toX(e);launch()}});
document.addEventListener("keydown",function(e){if(e.key==="ArrowLeft"||e.key==="a"||e.key==="A"){keys.left=true;e.preventDefault()}else if(e.key==="ArrowRight"||e.key==="d"||e.key==="D"){keys.right=true;e.preventDefault()}else if(e.key===" "){e.preventDefault();if(state==="run"&&held)launch();else if(state==="ready"||state==="over"){reset();run()}else pause()}else if(e.key==="p"||e.key==="P")pause()});
document.addEventListener("keyup",function(e){if(e.key==="ArrowLeft"||e.key==="a"||e.key==="A")keys.left=false;if(e.key==="ArrowRight"||e.key==="d"||e.key==="D")keys.right=false});
function hold(id,k){var b=NX.$(id);b.addEventListener("pointerdown",function(e){e.preventDefault();keys[k]=true});["pointerup","pointerleave","pointercancel"].forEach(function(ev){b.addEventListener(ev,function(){keys[k]=false})})}
hold("#bl","left");hold("#br","right");NX.$("#bf").addEventListener("click",function(){if(state==="run")launch();else if(state!=="pause"){reset();run()}else run()});
document.addEventListener("visibilitychange",function(){if(document.hidden&&state==="run")pause()});
reset();draw();
})();
"""
    return Page(body=body, css=css, js=js_code, app=True)
