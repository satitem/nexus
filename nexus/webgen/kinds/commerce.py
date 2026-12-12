"""nexus/webgen/kinds/commerce.py — restoran, etkinlik, mağaza ve fiyat tablosu sayfaları."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

from ...textutil import fold
from ..theme import Page, esc, js, tr_upper
from ._util import assemble, head, opt, rng, tl

# ---------------------------------------------------------------- restaurant

_FOOD: Dict[str, Tuple[str, str]] = {   # katlanmış anahtar -> (açıklama, emoji)
    "pizza": ("İnce hamur, mozzarella, domates sosu ve taze fesleğen.", "🍕"),
    "makarna": ("Al dente pişmiş, günlük hazırlanan sosuyla.", "🍝"),
    "salata": ("Mevsim yeşillikleri, nar ekşisi ve zeytinyağı.", "🥗"),
    "burger": ("180 g dana köfte, karamelize soğan, ev yapımı sos.", "🍔"),
    "hamburger": ("180 g dana köfte, karamelize soğan, ev yapımı sos.", "🍔"),
    "kebap": ("Közde pişmiş, lavaş ve közlenmiş biberle.", "🍢"),
    "lahmacun": ("İncecik hamur, bol yeşillik ve limonla.", "🫓"),
    "pide": ("Taş fırında, kaşarlı ya da kıymalı.", "🫓"),
    "corba": ("Günün çorbası, kıtır ekmekle.", "🥣"),
    "mercimek": ("Süzme mercimek çorbası, limon ve pul biberle.", "🥣"),
    "kofte": ("Izgara köfte, piyaz ve közlenmiş domatesle.", "🍖"),
    "manti": ("El açması mantı, sarımsaklı yoğurt ve tereyağlı sos.", "🥟"),
    "durum": ("Lavaşa sarılı, ızgara tavuk ya da et.", "🌯"),
    "tost": ("Köy ekmeğinde kaşarlı ve sucuklu.", "🥪"),
    "sandvic": ("Ekşi mayalı ekmek, taze malzemeler.", "🥪"),
    "omlet": ("Üç yumurtalı, mevsim sebzeli.", "🍳"),
    "menemen": ("Domates, biber ve köy yumurtasıyla.", "🍳"),
    "kahvalti": ("Peynir çeşitleri, zeytin, reçel, bal ve sıcak simit.", "🥐"),
    "simit": ("Susamlı, fırından yeni çıkmış.", "🥯"),
    "pogaca": ("Peynirli ya da zeytinli, yumuşacık.", "🥐"),
    "borek": ("Kat kat yufka, ıspanaklı ya da peynirli.", "🥧"),
    "baklava": ("Antep fıstıklı, ince yufka ve şerbet.", "🍯"),
    "kunefe": ("Sıcak servis, hatay peyniri ve fıstık.", "🍮"),
    "sutlac": ("Fırında, tarçın ile.", "🍮"),
    "tatli": ("Şefin günlük tatlısı.", "🍰"),
    "pasta": ("Günlük taze yaş pasta dilimi.", "🍰"),
    "kek": ("Ev yapımı, günlük taze.", "🍰"),
    "cheesecake": ("Frambuaz soslu, kremamsı doku.", "🍰"),
    "tiramisu": ("Mascarpone ve espresso ile.", "🍰"),
    "waffle": ("Çikolata ve mevsim meyveleriyle.", "🧇"),
    "dondurma": ("Maraş usulü, iki top.", "🍨"),
    "kahve": ("Özenle kavrulmuş çekirdeklerden.", "☕"),
    "turk kahvesi": ("Bakır cezvede, lokum eşliğinde.", "☕"),
    "espresso": ("Yoğun ve kadifemsi tek shot.", "☕"),
    "americano": ("Espresso ve sıcak su.", "☕"),
    "latte": ("Espresso, kremamsı süt köpüğü.", "☕"),
    "cappuccino": ("Espresso, süt ve bol köpük.", "☕"),
    "mocha": ("Espresso, sıcak çikolata ve süt.", "☕"),
    "filtre kahve": ("Günün çekirdeğiyle demlenir.", "☕"),
    "cay": ("İnce belli bardakta, taze demlenmiş.", "🍵"),
    "salep": ("Tarçınlı, sıcacık.", "🥛"),
    "sahlep": ("Tarçınlı, sıcacık.", "🥛"),
    "limonata": ("Ev yapımı, taze nane ile.", "🍋"),
    "ayran": ("Köpüklü, yayık ayranı.", "🥛"),
    "smoothie": ("Mevsim meyveleri ve yoğurt.", "🥤"),
    "meyve suyu": ("Taze sıkılmış portakal.", "🧃"),
    "su": ("Cam şişede.", "💧"),
    "soda": ("Doğal maden suyu.", "🫧"),
    "sushi": ("Somon ve avokado, 8 parça.", "🍣"),
    "balik": ("Günün balığı, roka ve limonla.", "🐟"),
    "tavuk": ("Izgara tavuk göğsü, sebze garnitür.", "🍗"),
    "patates": ("Elma dilim, baharatlı.", "🍟"),
    "ekmek": ("Ekşi mayalı, taş fırından.", "🍞"),
    "kurabiye": ("Çikolata parçacıklı.", "🍪"),
    "kruvasan": ("Tereyağlı, katmer katmer.", "🥐"),
}

_MENUS: Dict[str, List[Tuple[str, List[Tuple[str, str, int, str]]]]] = {
    "cafe": [
        ("Sıcak içecekler", [("Türk kahvesi", "Bakır cezvede, lokum eşliğinde.", 85, ""),
                             ("Latte", "Espresso ve kremamsı süt köpüğü.", 120, "Çok satan"),
                             ("Cappuccino", "Espresso, süt ve bol köpük.", 115, ""),
                             ("Filtre kahve", "Günün çekirdeğiyle demlenir.", 95, ""),
                             ("Çay", "İnce belli bardakta.", 35, "")]),
        ("Soğuk içecekler", [("Buzlu latte", "Soğuk süt ve çift shot espresso.", 130, ""),
                             ("Ev yapımı limonata", "Taze nane ile.", 90, "Vegan"),
                             ("Mevsim smoothie", "Muz, çilek ve yoğurt.", 125, "")]),
        ("Tatlılar", [("San Sebastian cheesecake", "Akışkan iç, karamelize yüzey.", 160, "Şefin önerisi"),
                      ("Tiramisu", "Mascarpone ve espresso.", 145, ""),
                      ("Brownie", "Sıcak servis, dondurmayla.", 135, "")]),
        ("Atıştırmalıklar", [("Kruvasan", "Tereyağlı, katmer katmer.", 85, ""),
                             ("Avokadolu tost", "Ekşi maya ekmek, haşlanmış yumurta.", 165, "Vejetaryen")]),
    ],
    "pizza": [
        ("Pizzalar", [("Margherita", "Domates sosu, mozzarella, fesleğen.", 260, "Vejetaryen"),
                      ("Pepperoni", "Bol pepperoni, mozzarella.", 310, "Çok satan"),
                      ("Dört peynirli", "Mozzarella, gorgonzola, parmesan, keçi peyniri.", 330, ""),
                      ("Sebzeli", "Mantar, biber, zeytin, mısır.", 285, "Vejetaryen")]),
        ("Başlangıçlar", [("Sarımsaklı ekmek", "Tereyağı ve maydanozla.", 110, ""),
                          ("Sezar salata", "Kıtır ekmek, parmesan, ev yapımı sos.", 190, "")]),
        ("Tatlılar", [("Tiramisu", "Mascarpone ve espresso.", 145, "Şefin önerisi"),
                      ("Panna cotta", "Frambuaz soslu.", 130, "")]),
        ("İçecekler", [("Ev yapımı limonata", "Taze nane ile.", 80, ""), ("Ayran", "Köpüklü.", 45, "")]),
    ],
    "bakery": [
        ("Fırından", [("Simit", "Susamlı, yeni çıkmış.", 20, ""), ("Peynirli poğaça", "Yumuşacık.", 30, "Çok satan"),
                      ("Kruvasan", "Tereyağlı.", 65, ""), ("Ekşi maya ekmek", "Taş fırında.", 90, "")]),
        ("Pastalar", [("Çilekli yaş pasta (dilim)", "Günlük taze krema.", 120, "Şefin önerisi"),
                      ("Çikolatalı pasta (dilim)", "Bitter çikolata ganaj.", 125, ""),
                      ("Sütlaç", "Fırında, tarçınlı.", 85, "")]),
        ("Kurabiyeler", [("Un kurabiyesi", "Ağızda dağılan.", 60, ""), ("Çikolatalı kurabiye", "Parça çikolatalı.", 55, "")]),
        ("İçecekler", [("Çay", "Taze demlenmiş.", 25, ""), ("Türk kahvesi", "Lokum eşliğinde.", 75, "")]),
    ],
    "restaurant": [
        ("Başlangıçlar", [("Mercimek çorbası", "Limon ve kıtır ekmekle.", 95, "Vegan"),
                          ("Humus", "Tahinli, sıcak pide ile.", 120, "Vegan"),
                          ("Paçanga böreği", "Pastırmalı, çıtır.", 150, "")]),
        ("Ana yemekler", [("Izgara köfte", "Piyaz ve közlenmiş domatesle.", 320, "Çok satan"),
                          ("Hünkâr beğendi", "Közlenmiş patlıcan beğendi üstünde kuzu.", 420, "Şefin önerisi"),
                          ("Fırın levrek", "Roka, limon ve zeytinyağı.", 390, ""),
                          ("Sebzeli mantı", "Sarımsaklı yoğurt, tereyağlı sos.", 260, "Vejetaryen")]),
        ("Tatlılar", [("Künefe", "Sıcak servis, fıstıklı.", 180, ""), ("Fırın sütlaç", "Tarçınlı.", 110, "")]),
        ("İçecekler", [("Ev yapımı limonata", "Taze nane ile.", 80, ""), ("Ayran", "Yayık ayranı.", 45, ""),
                       ("Türk kahvesi", "Lokum eşliğinde.", 75, "")]),
    ],
}


def _food_info(name: str) -> Tuple[str, str]:
    f = fold(name)
    for key in sorted(_FOOD, key=len, reverse=True):
        if key in f:
            return _FOOD[key]
    return ("Günlük taze malzemelerle, özenle hazırlanır.", "🍽️")


def build_restaurant(spec: Any) -> Page:
    variant = opt(spec, "variant", "restaurant")
    if variant not in _MENUS:
        variant = "restaurant"
    r = rng(spec, "prices")
    if spec.items:
        cats = [("Menü", [(it, _food_info(it)[0], r.randrange(60, 360, 5), "") for it in spec.items[:14]])]
    else:
        cats = _MENUS[variant]
    menu = []
    for ci, (cat, dishes) in enumerate(cats):
        for name, desc, price, tag in dishes:
            menu.append({"c": cat, "n": name, "d": desc, "p": price, "t": tag, "e": _food_info(name)[1]})
    special = max(menu, key=lambda m: (m["t"] == "Şefin önerisi", m["p"]))
    tabs = '<button class="chip" type="button" role="tab" aria-selected="true" data-c="">Tümü</button>' + "".join(
        '<button class="chip" type="button" role="tab" aria-selected="false" data-c="%s">%s</button>'
        % (esc(c), esc(c)) for c, _ in cats)
    hours = [("Pazartesi – Cuma", "08:00 – 23:00"), ("Cumartesi", "09:00 – 00:00"), ("Pazar", "09:00 – 22:00")]
    hours_html = "".join("<tr><th scope=\"row\">%s</th><td>%s</td></tr>" % (esc(a), esc(b)) for a, b in hours)
    kind_word = {"cafe": "kafe", "pizza": "pizzacı", "bakery": "fırın", "restaurant": "restoran"}[variant]
    body = (
        '<section class="r-hero"><div class="wrap r-hero-in reveal"><span class="badge" id="openBadge">● Bugün açık</span>'
        "<h1>%s</h1><p class=\"lead\">%s</p>"
        '<div class="btn-row"><a class="btn" href="#menu">Menüyü incele</a><a class="btn btn-ghost" href="#rezervasyon">Masa ayırt</a></div>'
        '<div class="special card"><span class="sp-emoji" aria-hidden="true">%s</span><div><span class="eyebrow">Günün önerisi</span>'
        "<h2>%s</h2><p class=\"muted\">%s · <b>%s</b></p></div></div></div></section>"
        '<section id="menu" class="section"><div class="wrap">%s'
        '<div class="chips tabs" role="tablist" aria-label="Menü kategorileri">%s</div>'
        '<div class="menu-grid" id="menuList" role="tabpanel" aria-live="polite"></div></div></section>'
        '<section id="hakkimizda" class="section alt"><div class="wrap about2">'
        '<div class="reveal">%s<p>Her sabah yerel üreticilerden gelen taze malzemelerle mutfağımızı kuruyoruz. '
        "Tariflerimiz sade, porsiyonlarımız cömert, misafirperverliğimiz içten.</p>"
        '<ul class="pill-list"><li>🌿 Yerel üretici</li><li>♻️ Sıfır atık hedefi</li><li>🐾 Evcil dostu</li></ul></div>'
        '<div class="card reveal" id="saatler"><h3>Çalışma saatleri</h3><table class="hours"><tbody>%s</tbody></table>'
        '<p class="muted addr">Moda Caddesi No: 12, Kadıköy / İstanbul<br>☎ +90 216 000 00 00</p></div></div></section>'
        '<section id="rezervasyon" class="section"><div class="wrap-sm">%s'
        '<form class="card" id="resForm" novalidate><div class="res-grid">'
        '<div class="field"><label for="rName">Ad soyad</label><input id="rName" autocomplete="name" aria-describedby="rNameE"><p class="err" id="rNameE"></p></div>'
        '<div class="field"><label for="rCount">Kişi sayısı</label><select id="rCount">%s</select></div>'
        '<div class="field"><label for="rDate">Tarih</label><input id="rDate" type="date" aria-describedby="rDateE"><p class="err" id="rDateE"></p></div>'
        '<div class="field"><label for="rTime">Saat</label><select id="rTime">%s</select></div></div>'
        '<div class="field"><label for="rNote">Not (isteğe bağlı)</label><input id="rNote" maxlength="140" placeholder="Doğum günü, cam kenarı…"></div>'
        '<button class="btn" type="submit">Rezervasyon iste</button>'
        '<p class="hint">Örnek form: bilgiler hiçbir yere gönderilmez.</p></form>'
        '<div class="card" id="resOk" hidden role="status" tabindex="-1"><h3>Talebiniz alındı (demo)</h3><p id="resText"></p>'
        '<button class="btn btn-ghost" type="button" id="resAgain">Yeni rezervasyon</button></div></div></section>'
        % (esc(spec.title), esc(spec.subtitle), special["e"], esc(special["n"]), esc(special["d"]), esc(tl(special["p"])),
           head("Menü", "Bugün ne yesek?", "Fiyatlara KDV dahildir."), tabs,
           head("Hakkımızda", "Mahallenin sıcak %s" % kind_word), hours_html,
           head("Rezervasyon", "Masanızı ayırtın", center=True),
           "".join("<option>%d</option>" % i for i in range(1, 11)),
           "".join("<option>%02d:%s</option>" % (h, m) for h in range(9, 23) for m in ("00", "30"))))
    css = r"""
.r-hero{padding:clamp(3rem,9vw,6rem) 0 2rem;background:radial-gradient(40rem 20rem at 20% 0%,rgba(var(--accent-rgb),.22),transparent 70%)}
.r-hero-in{max-width:760px}
.r-hero h1{margin:.8rem 0 .4rem;font-family:Georgia,"Times New Roman",serif;font-size:clamp(2.4rem,7vw,4rem)}
.special{display:flex;gap:1rem;align-items:center;margin-top:2rem;max-width:520px}
.special h2{font-size:1.3rem;margin:.1rem 0}
.special p{margin:0}
.sp-emoji{font-size:2.6rem;flex:none}
.tabs{margin-bottom:1.4rem}
.menu-grid{display:grid;gap:1rem;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr))}
.dish{display:flex;gap:1rem;align-items:flex-start;padding:1.1rem 1.2rem}
.dish .em{font-size:1.9rem;flex:none;width:52px;height:52px;display:grid;place-items:center;border-radius:14px;background:rgba(var(--accent-rgb),.12)}
.dish h3{margin:0;font-size:1.08rem;display:flex;justify-content:space-between;gap:.8rem;align-items:baseline}
.dish h3 .price{color:var(--accent-text);white-space:nowrap}
.dish p{margin:.25rem 0 0;color:var(--muted);font-size:.95rem}
.dish .tag{display:inline-block;margin-top:.45rem;font-size:.78rem;font-weight:700;padding:.12rem .55rem;border-radius:999px;background:rgba(var(--accent-rgb),.15);color:var(--accent-text)}
.alt{background:var(--bg-soft);border-block:1px solid var(--border)}
.about2{display:grid;gap:2rem}
@media (min-width:860px){.about2{grid-template-columns:1.2fr 1fr;align-items:start}}
.pill-list{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0}
.pill-list li{padding:.35rem .8rem;border-radius:999px;border:1px solid var(--border);background:var(--surface)}
.hours{width:100%;border-collapse:collapse}
.hours th,.hours td{padding:.55rem 0;border-bottom:1px solid var(--border);text-align:left}
.hours td{text-align:right;font-weight:650}
.addr{margin-top:1rem}
.res-grid{display:grid;gap:0 1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr))}
"""
    js_code = r"""
(function(){
var MENU=__MENU__,cur="",list=NX.$("#menuList");
function fmt(p){return "₺"+p.toLocaleString("tr-TR")}
function render(){list.textContent="";MENU.forEach(function(m){if(cur&&m.c!==cur)return;var a=NX.el("article",{"class":"card dish"});a.appendChild(NX.el("span",{"class":"em","aria-hidden":"true"},m.e));
var d=NX.el("div");var h=NX.el("h3");h.appendChild(NX.el("span",null,m.n));h.appendChild(NX.el("span",{"class":"price"},fmt(m.p)));d.appendChild(h);d.appendChild(NX.el("p",null,m.d));if(m.t)d.appendChild(NX.el("span",{"class":"tag"},m.t));a.appendChild(d);list.appendChild(a)})}
var tabs=NX.$$(".tabs [role=tab]");tabs.forEach(function(t,i){t.addEventListener("click",function(){cur=t.getAttribute("data-c");tabs.forEach(function(x){x.setAttribute("aria-selected",String(x===t));x.classList.toggle("active",x===t)});render()});
t.addEventListener("keydown",function(e){var k=e.key==="ArrowRight"?1:e.key==="ArrowLeft"?-1:0;if(k){var n=tabs[(i+k+tabs.length)%tabs.length];n.focus();n.click()}})});
tabs[0].classList.add("active");render();
var hr=new Date().getHours(),open=hr>=9&&hr<23,b=NX.$("#openBadge");b.textContent=open?"● Şu an açık":"● Şu an kapalı · 09:00'da açılıyoruz";
var f=NX.$("#resForm"),dt=NX.$("#rDate"),today=new Date();function iso(d){return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")}
dt.min=iso(today);dt.value=iso(today);
f.addEventListener("submit",function(e){e.preventDefault();var n=NX.$("#rName"),ok=true;if(n.value.trim().length<2){n.setAttribute("aria-invalid","true");NX.$("#rNameE").textContent="Lütfen adınızı yazın.";ok=false}else{n.removeAttribute("aria-invalid");NX.$("#rNameE").textContent=""}
if(!dt.value||dt.value<iso(today)){dt.setAttribute("aria-invalid","true");NX.$("#rDateE").textContent="Bugün ya da ileri bir tarih seçin.";ok=false}else{dt.removeAttribute("aria-invalid");NX.$("#rDateE").textContent=""}
if(!ok){(n.getAttribute("aria-invalid")?n:dt).focus();return}
var p=dt.value.split("-"),d=new Date(+p[0],+p[1]-1,+p[2]);
NX.$("#resText").textContent=n.value.trim()+" adına "+d.toLocaleDateString("tr-TR",{day:"numeric",month:"long",weekday:"long"})+" saat "+NX.$("#rTime").value+" için "+NX.$("#rCount").value+" kişilik masa talebi oluşturuldu. Bu bir örnek sayfadır; talep hiçbir yere gönderilmedi.";
f.hidden=true;var ok2=NX.$("#resOk");ok2.hidden=false;ok2.focus()});
NX.$("#resAgain").addEventListener("click",function(){NX.$("#resOk").hidden=true;f.hidden=false;f.reset();dt.value=iso(today);NX.$("#rName").focus()});
})();
""".replace("__MENU__", js(menu))
    nav = [("#menu", "Menü"), ("#hakkimizda", "Hakkımızda"), ("#saatler", "Saatler"), ("#rezervasyon", "Rezervasyon")]
    return Page(body=body, css=css, js=js_code, nav=nav)


# ---------------------------------------------------------------- event

_EVENT = {
    "birthday": ("🎂", "Doğum günü partisi", [("19:00", "Karşılama ve ikramlar"), ("20:00", "Oyunlar ve müzik"),
                                              ("21:00", "Pasta ve mumlar"), ("21:30", "Dans ve sohbet")]),
    "wedding": ("💍", "Düğün", [("18:00", "Nikâh töreni"), ("19:00", "Kokteyl"), ("20:00", "Akşam yemeği"),
                                ("21:30", "İlk dans ve eğlence")]),
    "concert": ("🎸", "Konser", [("19:00", "Kapılar açılıyor"), ("20:00", "Açılış sahnesi"),
                                 ("21:00", "Ana konser"), ("23:00", "Kapanış")]),
    "conference": ("🎤", "Konferans", [("09:30", "Kayıt ve kahve"), ("10:00", "Açılış konuşması"),
                                       ("11:00", "Paneller"), ("13:00", "Öğle arası"), ("14:00", "Atölyeler"),
                                       ("17:00", "Kapanış ve tanışma")]),
    "graduation": ("🎓", "Mezuniyet töreni", [("14:00", "Karşılama"), ("15:00", "Tören ve konuşmalar"),
                                             ("16:30", "Diploma töreni"), ("17:30", "Kutlama")]),
    "party": ("🎉", "Parti", [("20:00", "Karşılama"), ("21:00", "DJ performansı"), ("23:00", "Sürpriz"),
                              ("00:00", "Kapanış")]),
    "generic": ("📅", "Etkinlik", [("18:30", "Karşılama"), ("19:00", "Açılış"), ("20:00", "Ana program"),
                                  ("21:30", "Kapanış")]),
}


def build_event(spec: Any) -> Page:
    variant = opt(spec, "variant", "generic")
    if variant not in _EVENT:
        variant = "generic"
    emoji, label, program = _EVENT[variant]
    when = opt(spec, "event_date") or {}
    target = when.get("target") if isinstance(when, dict) else None
    if not (isinstance(target, list) and len(target) == 6):
        target = [2027, 6, 12, 19, 0, 0]
    place = opt(spec, "place") or ("Bahçe Salonu, Moda / İstanbul" if variant != "conference"
                                   else "Kongre Merkezi, Salon A / İstanbul")
    prog = "".join('<li><span class="t">%s</span><span>%s</span></li>' % (esc(a), esc(b)) for a, b in program)
    serif = variant == "wedding"
    body = (
        '<section class="ev-hero %s"><div class="wrap-sm ev-card card reveal">'
        '<div class="confetti" aria-hidden="true"></div>'
        '<span class="ev-emoji" aria-hidden="true">%s</span><span class="eyebrow">%s</span><h1>%s</h1>'
        '<p class="lead">%s</p>'
        '<dl class="ev-meta"><div><dt>Tarih</dt><dd id="evDate">—</dd></div><div><dt>Saat</dt><dd id="evTime">—</dd></div>'
        "<div><dt>Yer</dt><dd>%s</dd></div></dl>"
        '<div class="cd" id="cd" aria-live="off"><div><b id="cdD">0</b><span>gün</span></div><div><b id="cdH">0</b><span>saat</span></div>'
        '<div><b id="cdM">0</b><span>dakika</span></div><div><b id="cdS">0</b><span>saniye</span></div></div>'
        '<p class="muted" id="cdDone" hidden>Etkinlik başladı ya da geride kaldı. Katılan herkese teşekkürler!</p>'
        '<div class="btn-row center"><a class="btn" href="#lcv">Katılımını bildir</a>'
        '<button class="btn btn-ghost" type="button" id="ics">Takvime ekle</button></div></div></section>'
        '<section id="program" class="section"><div class="wrap-sm">%s<ol class="prog card">%s</ol></div></section>'
        '<section id="yer" class="section alt"><div class="wrap-sm">%s<div class="card place"><p><b>%s</b></p>'
        '<p class="muted">Toplu taşımayla kolayca ulaşılabilir; yakında otopark vardır.</p>'
        '<button class="btn btn-ghost btn-sm" type="button" id="copyAddr">Adresi kopyala</button></div></div></section>'
        '<section id="lcv" class="section"><div class="wrap-sm">%s'
        '<form class="card" id="rsvp" novalidate>'
        '<div class="field"><label for="gName">Adınız</label><input id="gName" autocomplete="name" aria-describedby="gNameE"><p class="err" id="gNameE"></p></div>'
        '<fieldset class="field fs"><legend>Katılım durumu</legend>'
        '<label class="check"><input type="radio" name="att" value="evet" checked> Katılıyorum</label>'
        '<label class="check"><input type="radio" name="att" value="hayir"> Maalesef katılamıyorum</label></fieldset>'
        '<div class="field"><label for="gCount">Kişi sayısı (siz dahil)</label><input id="gCount" type="number" min="1" max="10" value="1"></div>'
        '<div class="field"><label for="gNote">Notunuz (isteğe bağlı)</label><textarea id="gNote" maxlength="300"></textarea></div>'
        '<button class="btn" type="submit">Yanıtı kaydet</button><p class="hint">Yanıtınız yalnızca bu cihazda saklanır; hiçbir yere gönderilmez.</p></form>'
        '<div class="card" id="rsvpOk" hidden role="status" tabindex="-1"><h3>Teşekkürler!</h3><p id="rsvpText"></p>'
        '<button class="btn btn-ghost" type="button" id="rsvpEdit">Yanıtı değiştir</button></div></div></section>'
        % ("serif" if serif else "", emoji, esc(label), esc(spec.title), esc(spec.subtitle), esc(place),
           head("Program", "Akış", center=True), prog, head("Yer", "Nerede buluşuyoruz?", center=True),
           esc(place), head("LCV", "Gelecek misiniz?", center=True)))
    css = r"""
.ev-hero{padding:clamp(2rem,7vw,5rem) 0}
.ev-card{text-align:center;position:relative;overflow:hidden;padding:clamp(1.6rem,5vw,3rem);background:linear-gradient(160deg,rgba(var(--accent-rgb),.18),rgba(var(--accent2-rgb),.08)),var(--surface)}
.ev-emoji{font-size:3.2rem;display:block}
.ev-card h1{margin:.4rem 0}
.serif h1,.serif .eyebrow{font-family:Georgia,"Times New Roman",serif;letter-spacing:0}
.serif h1{font-style:italic}
.ev-meta{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.8rem;margin:1.6rem 0}
.ev-meta div{background:var(--surface-2);border:1px solid var(--border);border-radius:14px;padding:.7rem}
.ev-meta dt{font-size:.8rem;color:var(--muted);text-transform:uppercase;letter-spacing:.1em}
.ev-meta dd{margin:.2rem 0 0;font-weight:700}
.cd{display:flex;justify-content:center;gap:.6rem;flex-wrap:wrap;margin-bottom:1.6rem}
.cd div{min-width:74px;padding:.7rem .4rem;border-radius:14px;background:var(--bg-soft);border:1px solid var(--border)}
.cd b{display:block;font-size:clamp(1.6rem,6vw,2.3rem);font-variant-numeric:tabular-nums;line-height:1.1}
.cd span{font-size:.8rem;color:var(--muted)}
.center{justify-content:center}
.confetti{position:absolute;inset:0;pointer-events:none;background-image:radial-gradient(circle,rgba(var(--accent-rgb),.5) 2px,transparent 3px),radial-gradient(circle,rgba(var(--accent2-rgb),.45) 2px,transparent 3px);background-size:46px 46px,64px 64px;background-position:0 0,23px 30px;opacity:.35;animation:drift 18s linear infinite}
@keyframes drift{to{background-position:0 460px,23px 670px}}
.prog{list-style:none;margin:0;display:grid;gap:0;padding:.5rem 1.4rem}
.prog li{display:flex;gap:1.2rem;padding:.9rem 0;border-bottom:1px dashed var(--border)}
.prog li:last-child{border:0}
.prog .t{font-weight:800;color:var(--accent-text);min-width:3.2rem;font-variant-numeric:tabular-nums}
.alt{background:var(--bg-soft);border-block:1px solid var(--border)}
.place{text-align:center}
.fs{border:1px solid var(--border);border-radius:12px;padding:.8rem 1rem;display:grid;gap:.5rem}
.fs legend{font-weight:600;padding:0 .3rem}
"""
    js_code = r"""
(function(){
var T=__TARGET__,TITLE=__TITLE__,PLACE=__PLACE__;
var target=new Date(T[0],T[1]-1,T[2],T[3],T[4],T[5]);
NX.$("#evDate").textContent=target.toLocaleDateString("tr-TR",{day:"numeric",month:"long",year:"numeric",weekday:"long"});
NX.$("#evTime").textContent=String(target.getHours()).padStart(2,"0")+":"+String(target.getMinutes()).padStart(2,"0");
function tick(){var ms=target-Date.now();if(ms<=0){NX.$("#cd").hidden=true;NX.$("#cdDone").hidden=false;return}var s=Math.floor(ms/1000);
NX.$("#cdD").textContent=Math.floor(s/86400);NX.$("#cdH").textContent=Math.floor(s%86400/3600);NX.$("#cdM").textContent=Math.floor(s%3600/60);NX.$("#cdS").textContent=s%60;setTimeout(tick,1000-Date.now()%1000+5)}
tick();
function p2(n){return String(n).padStart(2,"0")}
function icsDate(d){return d.getUTCFullYear()+p2(d.getUTCMonth()+1)+p2(d.getUTCDate())+"T"+p2(d.getUTCHours())+p2(d.getUTCMinutes())+"00Z"}
function icsText(s){return String(s).replace(/[\\;,]/g,function(c){return "\\"+c}).replace(/\n/g,"\\n")}
NX.$("#ics").addEventListener("click",function(){var end=new Date(target.getTime()+3*3600000);var lines=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//nexus//webgen//TR","BEGIN:VEVENT","UID:"+target.getTime()+"@nexus.local","DTSTAMP:"+icsDate(new Date()),"DTSTART:"+icsDate(target),"DTEND:"+icsDate(end),"SUMMARY:"+icsText(TITLE),"LOCATION:"+icsText(PLACE),"END:VEVENT","END:VCALENDAR"];NX.download("etkinlik.ics",lines.join("\r\n"),"text/calendar;charset=utf-8");NX.toast("Takvim dosyası indirildi")});
NX.$("#copyAddr").addEventListener("click",function(){NX.copy(PLACE,"Adres kopyalandı")});
var f=NX.$("#rsvp"),okBox=NX.$("#rsvpOk");
function valid(v){return v&&typeof v==="object"&&typeof v.name==="string"&&(v.att==="evet"||v.att==="hayir")&&typeof v.count==="number"}
function show(v){NX.$("#rsvpText").textContent=v.att==="evet"?v.name+", "+v.count+" kişi olarak katılımınızı kaydettik. Görüşmek üzere!":v.name+", yanıtınız için teşekkürler; sizi özleyeceğiz.";f.hidden=true;okBox.hidden=false}
var saved=NX.load("lcv",null,valid);if(saved){show(saved)}
f.addEventListener("submit",function(e){e.preventDefault();var n=NX.$("#gName");if(n.value.trim().length<2){n.setAttribute("aria-invalid","true");NX.$("#gNameE").textContent="Lütfen adınızı yazın.";n.focus();return}n.removeAttribute("aria-invalid");NX.$("#gNameE").textContent="";
var c=Math.max(1,Math.min(10,parseInt(NX.$("#gCount").value,10)||1));var att=(NX.$("input[name=att]:checked")||{}).value==="hayir"?"hayir":"evet";var v={name:n.value.trim().slice(0,60),att:att,count:c};NX.save("lcv",v);show(v);okBox.focus()});
NX.$("#rsvpEdit").addEventListener("click",function(){okBox.hidden=true;f.hidden=false;NX.$("#gName").focus()});
})();
""".replace("__TARGET__", js(target)).replace("__TITLE__", js(spec.title)).replace("__PLACE__", js(place))
    nav = [("#program", "Program"), ("#yer", "Yer"), ("#lcv", "LCV")]
    return Page(body=body, css=css, js=js_code, nav=nav)


# ---------------------------------------------------------------- shop

_PRODUCTS = [
    ("Seramik kupa", "Ev", 240, "☕", "El yapımı, sırlı seramik, 350 ml."),
    ("Keten çanta", "Aksesuar", 320, "👜", "Doğal keten, iç cepli."),
    ("Soya mum", "Ev", 180, "🕯️", "Lavanta kokulu, 40 saat yanma."),
    ("Defter seti", "Kırtasiye", 150, "📒", "Üçlü set, geri dönüştürülmüş kâğıt."),
    ("Örgü bere", "Giyim", 280, "🧢", "Yumuşak merinos yünü."),
    ("Saksı bitkisi", "Ev", 210, "🪴", "Bakımı kolay, seramik saksıda."),
    ("Ahşap kalemlik", "Kırtasiye", 130, "✏️", "Ceviz ağacı, el oyması."),
    ("Pamuk tişört", "Giyim", 350, "👕", "Organik pamuk, unisex kesim."),
]
_PRODUCT_EMOJI = [("tisort", "👕"), ("gomlek", "👔"), ("ayakkabi", "👟"), ("canta", "👜"), ("saat", "⌚"),
                  ("kupa", "☕"), ("bardak", "🥛"), ("kitap", "📚"), ("kulaklik", "🎧"), ("telefon", "📱"),
                  ("bitki", "🪴"), ("cicek", "💐"), ("mum", "🕯️"), ("gozluk", "🕶️"), ("sapka", "🧢"),
                  ("kolye", "📿"), ("yuzuk", "💍"), ("oyuncak", "🧸"), ("kahve", "☕"), ("cay", "🍵"),
                  ("sabun", "🧼"), ("parfum", "🧴"), ("elbise", "👗"), ("pantolon", "👖"), ("corap", "🧦"),
                  ("bilgisayar", "💻"), ("klavye", "⌨️"), ("fare", "🖱️"), ("kamera", "📷"), ("bisiklet", "🚲"),
                  ("top", "⚽"), ("araba", "🚗"), ("bal", "🍯"), ("zeytinyagi", "🫒"), ("peynir", "🧀")]


def build_shop(spec: Any) -> Page:
    r = rng(spec, "shop")
    prods = []
    if spec.items:
        cats = ["Öne çıkan", "Yeni", "Popüler"]
        for i, it in enumerate(spec.items[:16]):
            f = fold(it)
            em = next((e for k, e in _PRODUCT_EMOJI if k in f), "🛍️")
            prods.append({"id": i + 1, "n": it, "c": cats[i % 3], "p": r.randrange(90, 1500, 10), "e": em,
                          "d": "%s — özenle seçilmiş, sınırlı stok." % it, "r": round(3.8 + r.random() * 1.2, 1),
                          "h": r.randint(0, 359)})
    else:
        n = max(4, min(16, int(opt(spec, "count", 8) or 8)))
        for i in range(n):
            nm, c, p, e, d = _PRODUCTS[i % len(_PRODUCTS)]
            if i >= len(_PRODUCTS):
                nm = "%s %d" % (nm, i // len(_PRODUCTS) + 1)
            prods.append({"id": i + 1, "n": nm, "c": c, "p": p, "e": e, "d": d,
                          "r": round(4.0 + r.random(), 1), "h": r.randint(0, 359)})
    cats = []
    for p in prods:
        if p["c"] not in cats:
            cats.append(p["c"])
    chips = '<button class="chip" type="button" data-c="" aria-pressed="true">Tümü</button>' + "".join(
        '<button class="chip" type="button" data-c="%s" aria-pressed="false">%s</button>' % (esc(c), esc(c)) for c in cats)
    body = (
        '<section class="shop-hero"><div class="wrap"><span class="badge">🛍️ Demo mağaza</span><h1>%s</h1>'
        '<p class="lead">%s</p></div></section>'
        '<section id="urunler" class="section" style="padding-top:1rem"><div class="wrap">'
        '<div class="toolbar"><div class="chips" role="group" aria-label="Kategoriler">%s</div>'
        '<div class="tools"><label class="sr-only" for="sq">Ürün ara</label><input id="sq" type="search" placeholder="Ürün ara…">'
        '<label class="sr-only" for="sort">Sırala</label><select id="sort"><option value="">Önerilen</option>'
        '<option value="asc">Fiyat: artan</option><option value="desc">Fiyat: azalan</option><option value="rate">Puan</option></select></div></div>'
        '<p class="muted" id="pcount" aria-live="polite"></p><div class="products" id="plist"></div></div></section>'
        '<button class="cart-fab btn" type="button" id="cartBtn" aria-haspopup="dialog" aria-controls="cart">🛒 Sepet '
        '<span class="cnt" id="cartCount">0</span></button>'
        '<div class="scrim" id="scrim" hidden></div>'
        '<aside class="cart" id="cart" role="dialog" aria-modal="true" aria-labelledby="cartTitle" hidden tabindex="-1">'
        '<div class="cart-head"><h2 id="cartTitle">Sepetim</h2><button class="icon-btn" type="button" id="cartClose" aria-label="Sepeti kapat">✕</button></div>'
        '<ul class="cart-list" id="cartList"></ul><p class="muted" id="cartEmpty">Sepetin boş. Hadi bir şeyler ekle!</p>'
        '<div class="cart-foot"><div class="sum"><span>Toplam</span><b id="cartTotal">₺0</b></div>'
        '<button class="btn" type="button" id="checkout">Ödemeye geç (demo)</button>'
        '<p class="hint">Bu bir demodur: ödeme alınmaz, sipariş oluşturulmaz.</p></div></aside>'
        % (esc(spec.title), esc(spec.subtitle), chips))
    css = r"""
.shop-hero{padding:clamp(2.5rem,7vw,4.5rem) 0 1rem}
.shop-hero h1{margin:.7rem 0 .3rem}
.toolbar{display:flex;flex-wrap:wrap;gap:1rem;justify-content:space-between;align-items:center;margin-bottom:1rem}
.tools{display:flex;gap:.6rem;flex:1 1 320px;max-width:520px}
.tools input{flex:1.4}.tools select{flex:1}
.products{display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr))}
.prod{padding:0;overflow:hidden;display:flex;flex-direction:column}
.prod .art{aspect-ratio:4/3;display:grid;place-items:center;font-size:3.6rem;background:radial-gradient(circle at 30% 25%,hsl(var(--h) 80% 75%),hsl(calc(var(--h) + 40) 60% 45%))}
.prod .pb{padding:1rem 1.1rem 1.2rem;display:flex;flex-direction:column;gap:.35rem;flex:1}
.prod h3{margin:0;font-size:1.05rem}
.prod p{margin:0;color:var(--muted);font-size:.9rem}
.prod .row{display:flex;justify-content:space-between;align-items:center;margin-top:auto;padding-top:.6rem;gap:.5rem}
.price{font-weight:800;font-size:1.15rem}
.rate{font-size:.85rem;color:var(--warn)}
.cart-fab{position:fixed;right:1rem;bottom:1rem;z-index:70;border-radius:999px;box-shadow:0 12px 30px rgba(var(--accent-rgb),.4)}
.cnt{display:inline-grid;place-items:center;min-width:1.5rem;height:1.5rem;padding:0 .35rem;border-radius:999px;background:var(--on-accent);color:var(--accent);font-size:.85rem;font-weight:800}
.scrim{position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:80}
.cart{position:fixed;top:0;right:0;bottom:0;width:min(420px,100%);z-index:90;background:var(--surface);border-left:1px solid var(--border);box-shadow:var(--shadow);display:flex;flex-direction:column;padding:1.2rem;animation:slide .25s ease}
@keyframes slide{from{transform:translateX(100%)}}
.cart-head{display:flex;justify-content:space-between;align-items:center}
.cart-head h2{margin:0;font-size:1.4rem}
.cart-list{list-style:none;padding:0;margin:1rem 0;overflow:auto;flex:1;display:grid;gap:.8rem;align-content:start}
.cart-list li{display:grid;grid-template-columns:auto 1fr auto;gap:.8rem;align-items:center;padding:.7rem;border:1px solid var(--border);border-radius:14px}
.cart-list .em{font-size:1.8rem}
.cart-list .nm{font-weight:650}
.qty{display:flex;align-items:center;gap:.3rem}
.qty button{width:32px;height:32px;border-radius:9px;border:1px solid var(--border);background:var(--surface-2);color:var(--text);font:inherit;cursor:pointer}
.qty output{min-width:1.6rem;text-align:center;font-weight:700}
.rm{background:none;border:0;color:var(--danger);font:inherit;font-size:.85rem;cursor:pointer;padding:0;text-decoration:underline}
.sum{display:flex;justify-content:space-between;font-size:1.2rem;margin-bottom:.8rem}
.cart-foot .btn{width:100%}
"""
    js_code = r"""
(function(){
var P=__PRODUCTS__,byId={};P.forEach(function(p){byId[p.id]=p});
var cat="",q="",sort="";
function fmt(n){return "₺"+n.toLocaleString("tr-TR")}
var cart=NX.load("cart",{},function(v){return v&&typeof v==="object"&&!Array.isArray(v)});
Object.keys(cart).forEach(function(k){var n=parseInt(cart[k],10);if(!byId[k]||!(n>0))delete cart[k];else cart[k]=Math.min(n,99)});
function list(){var a=P.filter(function(p){return (!cat||p.c===cat)&&(!q||p.n.toLocaleLowerCase("tr-TR").indexOf(q)>=0)});
if(sort==="asc")a.sort(function(x,y){return x.p-y.p});else if(sort==="desc")a.sort(function(x,y){return y.p-x.p});else if(sort==="rate")a.sort(function(x,y){return y.r-x.r});
var el=NX.$("#plist");el.textContent="";a.forEach(function(p){var c=NX.el("article",{"class":"card prod"});var art=NX.el("div",{"class":"art","aria-hidden":"true"},p.e);art.style.setProperty("--h",p.h);c.appendChild(art);
var b=NX.el("div",{"class":"pb"});b.appendChild(NX.el("span",{"class":"badge"},p.c));b.appendChild(NX.el("h3",null,p.n));b.appendChild(NX.el("p",null,p.d));b.appendChild(NX.el("span",{"class":"rate","aria-label":"Puan "+p.r+" / 5"},"★ "+p.r.toLocaleString("tr-TR")));
var row=NX.el("div",{"class":"row"});row.appendChild(NX.el("span",{"class":"price"},fmt(p.p)));var add=NX.el("button",{"class":"btn btn-sm",type:"button","aria-label":p.n+" ürününü sepete ekle"},"Sepete ekle");add.addEventListener("click",function(){cart[p.id]=Math.min(99,(cart[p.id]||0)+1);sync();NX.toast(p.n+" sepete eklendi")});row.appendChild(add);b.appendChild(row);c.appendChild(b);el.appendChild(c)});
NX.$("#pcount").textContent=a.length?a.length+" ürün":"Aramana uygun ürün bulunamadı."}
function sync(){NX.save("cart",cart);var n=0,t=0,ul=NX.$("#cartList");ul.textContent="";Object.keys(cart).forEach(function(k){var p=byId[k],c=cart[k];n+=c;t+=c*p.p;var li=NX.el("li");li.appendChild(NX.el("span",{"class":"em","aria-hidden":"true"},p.e));
var mid=NX.el("div");mid.appendChild(NX.el("div",{"class":"nm"},p.n));mid.appendChild(NX.el("div",{"class":"muted"},fmt(p.p)));var rm=NX.el("button",{"class":"rm",type:"button"},"Kaldır");rm.addEventListener("click",function(){delete cart[k];sync()});mid.appendChild(rm);li.appendChild(mid);
var qt=NX.el("div",{"class":"qty"});var minus=NX.el("button",{type:"button","aria-label":p.n+" adedini azalt"},"−");var out=NX.el("output",{"aria-live":"polite"},c);var plus=NX.el("button",{type:"button","aria-label":p.n+" adedini artır"},"+");
minus.addEventListener("click",function(){cart[k]-=1;if(cart[k]<=0)delete cart[k];sync()});plus.addEventListener("click",function(){cart[k]=Math.min(99,cart[k]+1);sync()});qt.appendChild(minus);qt.appendChild(out);qt.appendChild(plus);li.appendChild(qt);ul.appendChild(li)});
NX.$("#cartCount").textContent=n;NX.$("#cartTotal").textContent=fmt(t);NX.$("#cartEmpty").hidden=n>0;NX.$("#checkout").disabled=n===0}
var cartEl=NX.$("#cart"),scrim=NX.$("#scrim"),opener=NX.$("#cartBtn");
function openCart(){cartEl.hidden=false;scrim.hidden=false;cartEl.focus()}
function closeCart(){cartEl.hidden=true;scrim.hidden=true;opener.focus()}
opener.addEventListener("click",openCart);NX.$("#cartClose").addEventListener("click",closeCart);scrim.addEventListener("click",closeCart);
document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!cartEl.hidden)closeCart();if(e.key==="Tab"&&!cartEl.hidden){var f=NX.$$("button,select,input,[tabindex]",cartEl).filter(function(x){return !x.disabled&&x.offsetParent!==null});if(!f.length)return;var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
NX.$("#checkout").addEventListener("click",function(){NX.toast("Demo: ödeme alınmadı, sipariş oluşturulmadı.")});
NX.$$(".chip[data-c]").forEach(function(c,_,all){c.addEventListener("click",function(){cat=c.getAttribute("data-c");all.forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});list()})});
NX.$("#sq").addEventListener("input",function(e){q=e.target.value.trim().toLocaleLowerCase("tr-TR");list()});
NX.$("#sort").addEventListener("change",function(e){sort=e.target.value;list()});
list();sync();
})();
""".replace("__PRODUCTS__", js(prods))
    return Page(body=body, css=css, js=js_code, nav=[("#urunler", "Ürünler")], demo=True)


# ---------------------------------------------------------------- pricing

def build_pricing(spec: Any) -> Page:
    names = [i for i in spec.items[:4]] if spec.items else []
    n = len(names) if names else max(2, min(4, int(opt(spec, "count", 3) or 3)))
    defaults = ["Başlangıç", "Pro", "Ekip", "Kurumsal"]
    if not names:
        names = defaults[:n] if n < 4 else defaults
    base_prices = {2: [0, 249], 3: [0, 249, 699], 4: [0, 149, 399, 999]}[len(names)]
    feats = ["Sınırsız proje", "Ekip üyesi", "Bulut depolama", "Özel alan adı", "Öncelikli destek",
             "Gelişmiş raporlar", "SSO ve denetim kaydı"]
    plans = []
    for i, nm in enumerate(names):
        level = i + 1 if len(names) > 1 else 3
        has = [k < 2 + level * 2 for k in range(len(feats))]
        detail = ["%d proje" % (3 * level) if level < 3 else "Sınırsız", "%d kişi" % (level * 3 if level < 4 else 50),
                  "%d GB" % (5 * 4 ** (level - 1)), "✓" if level > 1 else "—", "✓" if level > 2 else "—",
                  "✓" if level > 1 else "—", "✓" if level > 3 or (len(names) == 2 and level == 2) else "—"]
        plans.append({"n": nm, "m": base_prices[i], "has": has, "detail": detail,
                      "pop": i == (1 if len(names) > 1 else 0)})
    cards = []
    for i, p in enumerate(plans):
        li = "".join('<li class="%s">%s</li>' % ("" if h else "off", esc(f)) for f, h in zip(feats, p["has"]))
        cards.append(
            '<article class="card plan%s reveal">%s<h3>%s</h3><p class="amount"><span class="pv" data-m="%d">%s</span>'
            '<span class="per muted" data-per>/ay</span></p><p class="muted desc">%s</p><ul class="pl">%s</ul>'
            '<button class="btn%s" type="button" data-plan="%s">%s</button></article>'
            % (" pop" if p["pop"] else "", '<span class="pop-badge">En popüler</span>' if p["pop"] else "",
               esc(p["n"]), p["m"], esc(tl(p["m"]) if p["m"] else "Ücretsiz"),
               esc(["Denemek ve küçük işler için.", "Büyüyen projeler için ideal.", "Ekipler için tam güç.",
                    "Büyük kurumlar için özel çözüm."][min(i, 3)]),
               li, "" if p["pop"] else " btn-ghost", esc(p["n"]), "Başla" if p["m"] == 0 else "Planı seç"))
    head_row = "".join('<th scope="col">%s</th>' % esc(p["n"]) for p in plans)
    rows = "".join("<tr><th scope=\"row\">%s</th>%s</tr>" % (esc(f), "".join("<td>%s</td>" % esc(p["detail"][k]) for p in plans))
                   for k, f in enumerate(feats))
    qa = [("Planımı sonra değiştirebilir miyim?", "Evet, dilediğin zaman yükseltip düşürebilirsin; fark gün bazında hesaplanır."),
          ("Yıllık ödemede indirim var mı?", "Yıllık ödemede iki ay bizden: yaklaşık %17 indirim."),
          ("Kart bilgisi olmadan deneyebilir miyim?", "Ücretsiz plan için kart bilgisi gerekmez."),
          ("Faturalar KDV dahil mi?", "Gösterilen fiyatlara KDV dahildir.")]
    faq = "".join('<details class="card qa"><summary>%s</summary><p class="muted">%s</p></details>' % (esc(a), esc(b)) for a, b in qa)
    body = (
        '<section class="pr-hero"><div class="wrap" style="text-align:center"><span class="badge">Şeffaf fiyatlar</span><h1>%s</h1>'
        '<p class="lead">%s</p><div class="switch-row"><span id="lblM">Aylık</span>'
        '<button class="switch" type="button" role="switch" aria-checked="false" id="bill" aria-labelledby="lblY"><i></i></button>'
        '<span id="lblY">Yıllık <span class="save">2 ay hediye</span></span></div></div></section>'
        '<section id="planlar" class="section" style="padding-top:1.5rem"><div class="wrap plans">%s</div></section>'
        '<section id="karsilastirma" class="section"><div class="wrap">%s<div class="tbl-wrap card"><table class="cmp">'
        '<thead><tr><th scope="col">Özellik</th>%s</tr></thead><tbody>%s</tbody></table></div></div></section>'
        '<section id="sss" class="section"><div class="wrap-sm">%s%s</div></section>'
        % (esc(spec.title), esc(spec.subtitle), "".join(cards), head("Karşılaştırma", "Planları yan yana gör"),
           head_row, rows, head("SSS", "Fiyatlandırma soruları", center=True), faq))
    css = r"""
.pr-hero{padding:clamp(3rem,8vw,5rem) 0 0}
.pr-hero h1{margin:.7rem 0 .4rem}
.switch-row{display:inline-flex;align-items:center;gap:.8rem;margin-top:1.4rem;font-weight:650}
.switch{width:58px;height:32px;border-radius:999px;border:1px solid var(--border);background:var(--surface-2);position:relative;cursor:pointer;padding:0}
.switch i{position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:var(--muted);transition:transform .2s ease,background .2s}
.switch[aria-checked="true"]{background:var(--accent)}
.switch[aria-checked="true"] i{transform:translateX(26px);background:var(--on-accent)}
.save{font-size:.78rem;padding:.15rem .5rem;border-radius:999px;background:rgba(var(--accent-rgb),.18);color:var(--accent-text)}
.plans{display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));align-items:stretch}
.plan{display:flex;flex-direction:column;position:relative}
.plan.pop{border:2px solid var(--accent);box-shadow:0 20px 50px rgba(var(--accent-rgb),.25)}
.pop-badge{position:absolute;top:-12px;left:50%;transform:translateX(-50%);background:var(--accent);color:var(--on-accent);font-size:.78rem;font-weight:800;padding:.2rem .8rem;border-radius:999px;white-space:nowrap}
.amount{margin:.4rem 0}
.pv{font-size:2.4rem;font-weight:900;letter-spacing:-.03em}
.desc{min-height:3em}
.pl{list-style:none;padding:0;margin:0 0 1.4rem;display:grid;gap:.5rem;flex:1}
.pl li::before{content:"✓";color:var(--success);font-weight:900;margin-right:.5rem}
.pl li.off{color:var(--muted);text-decoration:line-through;opacity:.7}
.pl li.off::before{content:"—";color:var(--muted)}
.tbl-wrap{overflow-x:auto;padding:0}
.cmp{width:100%;border-collapse:collapse;min-width:560px}
.cmp th,.cmp td{padding:.85rem 1rem;border-bottom:1px solid var(--border);text-align:center}
.cmp th[scope=row],.cmp thead th:first-child{text-align:left}
.cmp thead th{background:var(--surface-2)}
.qa{margin-bottom:.8rem;padding:1rem 1.2rem}
.qa summary{cursor:pointer;font-weight:700}
.qa p{margin:.7rem 0 0}
"""
    js_code = r"""
(function(){
var sw=NX.$("#bill");function fmt(n){return n?"₺"+n.toLocaleString("tr-TR"):"Ücretsiz"}
function apply(y){sw.setAttribute("aria-checked",String(y));NX.$$(".pv").forEach(function(e){var m=+e.getAttribute("data-m");e.textContent=fmt(y?Math.round(m*10/12):m)});NX.$$("[data-per]").forEach(function(e){e.textContent=y?"/ay · yıllık faturalanır":"/ay"})}
sw.addEventListener("click",function(){apply(sw.getAttribute("aria-checked")!=="true")});
NX.$$("[data-plan]").forEach(function(b){b.addEventListener("click",function(){NX.toast(b.getAttribute("data-plan")+" planı seçildi (demo)")})});
apply(false);
})();
"""
    nav = [("#planlar", "Planlar"), ("#karsilastirma", "Karşılaştırma"), ("#sss", "SSS")]
    return Page(body=body, css=css, js=js_code, nav=nav)
