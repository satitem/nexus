"""nexus/webgen/kinds/info.py — SSS, dokümantasyon, iletişim, giriş (demo), 404 ve galeri sayfaları."""

from __future__ import annotations

from typing import Any, List, Tuple

from ..theme import Page, esc, js
from ._util import count, head, opt, seed_of
from .sites import EMAIL

# ---------------------------------------------------------------- faq

_FAQ: List[Tuple[str, str, str]] = [
    ("Hesap", "Nasıl hesap oluştururum?", "Sağ üstteki “Kaydol” düğmesine tıklayın, e-posta adresinizi yazın ve size gelen bağlantıyla hesabınızı doğrulayın."),
    ("Hesap", "Şifremi unuttum, ne yapmalıyım?", "Giriş ekranındaki “Şifremi unuttum” bağlantısını kullanın; sıfırlama bağlantısı e-postanıza gelir."),
    ("Hesap", "Hesabımı nasıl silerim?", "Ayarlar › Hesap › Hesabı sil adımlarını izleyin. Silme işlemi 30 gün içinde geri alınabilir."),
    ("Ödeme", "Hangi ödeme yöntemlerini kabul ediyorsunuz?", "Kredi kartı, banka kartı ve havale/EFT ile ödeme yapabilirsiniz."),
    ("Ödeme", "Faturamı nereden indirebilirim?", "Ayarlar › Faturalar bölümünden tüm faturalarınızı PDF olarak indirebilirsiniz."),
    ("Ödeme", "İade politikanız nedir?", "Satın alımdan sonraki 14 gün içinde koşulsuz iade hakkınız vardır."),
    ("Teslimat", "Siparişim ne zaman ulaşır?", "Siparişler 1–2 iş günü içinde kargoya verilir; teslimat genellikle 2–4 iş günü sürer."),
    ("Teslimat", "Kargomu nasıl takip ederim?", "Kargoya verildiğinde size takip numarası içeren bir e-posta göndeririz."),
    ("Güvenlik", "Verilerim güvende mi?", "Verileriniz aktarım ve depolama sırasında şifrelenir; üçüncü taraflarla paylaşılmaz."),
    ("Güvenlik", "İki adımlı doğrulama var mı?", "Evet. Ayarlar › Güvenlik bölümünden iki adımlı doğrulamayı açabilirsiniz."),
    ("Genel", "Mobil uygulamanız var mı?", "Sitemiz tüm cihazlarda çalışır; mobil uygulamamız da yakında yayında."),
    ("Genel", "Size nasıl ulaşabilirim?", "Hafta içi 09:00–18:00 arasında destek ekibimize yazabilirsiniz; genellikle aynı gün yanıt veririz."),
]


def build_faq(spec: Any) -> Page:
    n = count(spec, len(_FAQ), 4, len(_FAQ))
    rows = _FAQ[:n]
    if spec.items:   # kullanıcının verdiği sorular en üstte (cevabı düzenlenmeye hazır)
        rows = [("Genel", (it if it.rstrip().endswith("?") else it + "?"),
                 "Bu sorunun yanıtını kendi metninizle değiştirin.") for it in spec.items[:8]] + rows
    cats = []
    for c, _q, _a in rows:
        if c not in cats:
            cats.append(c)
    chips = '<button class="chip" type="button" data-c="" aria-pressed="true">Tümü</button>' + "".join(
        '<button class="chip" type="button" data-c="%s" aria-pressed="false">%s</button>' % (esc(c), esc(c)) for c in cats)
    items = "".join('<details class="card qa" data-c="%s"><summary>%s</summary><p>%s</p></details>'
                    % (esc(c), esc(q), esc(a)) for c, q, a in rows)
    body = (
        '<section class="faq-hero"><div class="wrap-sm" style="text-align:center"><span class="badge">Yardım merkezi</span>'
        '<h1>%s</h1><p class="lead">%s</p><div class="fsearch"><label class="sr-only" for="fq">Sorularda ara</label>'
        '<input id="fq" type="search" placeholder="Sorunuzu yazın… (ör. iade, şifre)" autocomplete="off"></div></div></section>'
        '<section id="sorular" class="section" style="padding-top:1.5rem"><div class="wrap-sm">'
        '<div class="faq-bar"><div class="chips" role="group" aria-label="Kategoriler">%s</div>'
        '<div class="btn-row"><button class="btn btn-ghost btn-sm" type="button" id="openAll">Tümünü aç</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="closeAll">Tümünü kapat</button></div></div>'
        '<p class="muted" id="fcount" aria-live="polite"></p><div id="qlist">%s</div>'
        '<div class="card empty" id="empty" hidden><h3>Sonuç bulunamadı</h3><p class="muted">Aradığınızı bulamadınız mı? '
        "Destek ekibimize yazın; en kısa sürede dönelim.</p><p><b>%s</b></p></div></div></section>"
        % (esc(spec.title), esc(spec.subtitle), chips, items, esc(EMAIL)))
    css = r"""
.faq-hero{padding:clamp(3rem,8vw,5rem) 0 1rem}
.faq-hero h1{margin:.7rem 0 .4rem}
.fsearch{margin-top:1.4rem}
.fsearch input{min-height:54px;font-size:1.05rem;border-radius:16px;padding-left:1.1rem}
.faq-bar{display:flex;flex-wrap:wrap;gap:.8rem;justify-content:space-between;align-items:center;margin-bottom:.6rem}
.qa{margin-bottom:.8rem;padding:0}
.qa summary{cursor:pointer;font-weight:700;padding:1.05rem 1.2rem;list-style:none;display:flex;justify-content:space-between;gap:1rem;align-items:center}
.qa summary::-webkit-details-marker{display:none}
.qa summary::after{content:"";flex:none;width:10px;height:10px;border-right:2px solid var(--accent-text);border-bottom:2px solid var(--accent-text);transform:rotate(45deg);transition:transform .2s ease}
.qa[open] summary::after{transform:rotate(-135deg)}
.qa p{margin:0;padding:0 1.2rem 1.1rem;color:var(--muted)}
.qa mark{background:rgba(var(--accent-rgb),.3);color:inherit;border-radius:3px}
.empty{text-align:center}
"""
    js_code = r"""
(function(){
var cat="",q="",all=NX.$$("details.qa");
function apply(){var n=0;all.forEach(function(d){var t=d.textContent.toLocaleLowerCase("tr-TR");var ok=(!cat||d.getAttribute("data-c")===cat)&&(!q||t.indexOf(q)>=0);d.hidden=!ok;if(ok)n++;if(q&&ok)d.open=true});
NX.$("#empty").hidden=n>0;NX.$("#fcount").textContent=n?n+" soru":"";}
NX.$$(".chip[data-c]").forEach(function(c,_,cs){c.addEventListener("click",function(){cat=c.getAttribute("data-c");cs.forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});apply()})});
NX.$("#fq").addEventListener("input",function(e){q=e.target.value.trim().toLocaleLowerCase("tr-TR");apply()});
NX.$("#openAll").addEventListener("click",function(){all.forEach(function(d){if(!d.hidden)d.open=true})});
NX.$("#closeAll").addEventListener("click",function(){all.forEach(function(d){d.open=false})});
apply();
})();
"""
    return Page(body=body, css=css, js=js_code, nav=[("#sorular", "Sorular")])


# ---------------------------------------------------------------- docs

def build_docs(spec: Any) -> Page:
    prod = spec.title.replace(" Belgeleri", "").replace(" Dokümantasyonu", "").strip() or "Nova"
    pkg = "".join(ch for ch in prod.lower() if ch.isalnum()) or "nova"
    pkg = pkg.encode("ascii", "ignore").decode() or "nova"
    sections = [
        ("giris", "Giriş", "<p>%(p)s, projelerinizi hızlıca kurmanızı ve yönetmenizi sağlayan hafif bir araçtır. "
         "Bu belge kurulumdan ileri yapılandırmaya kadar her adımı anlatır.</p>"
         '<div class="callout note"><b>Not:</b> Örnekler Linux/macOS kabuğu içindir; Windows\'ta PowerShell kullanabilirsiniz.</div>'),
        ("kurulum", "Kurulum", "<p>Paketi kurmak için:</p>%(c1)s<p>Kurulumu doğrulayın:</p>%(c2)s"),
        ("hizli-baslangic", "Hızlı başlangıç", "<p>Yeni bir proje oluşturun ve geliştirme sunucusunu başlatın:</p>%(c3)s"
         "<ol><li>Proje klasörüne girin.</li><li>Yapılandırma dosyasını düzenleyin.</li><li>Değişiklikleri kaydedin; sayfa kendiliğinden yenilenir.</li></ol>"),
        ("yapilandirma", "Yapılandırma", "<p>Ayarlar proje kökündeki yapılandırma dosyasında tutulur:</p>%(c4)s"
         '<div class="tbl"><table><thead><tr><th scope="col">Ayar</th><th scope="col">Tür</th><th scope="col">Varsayılan</th><th scope="col">Açıklama</th></tr></thead><tbody>'
         "<tr><td><code>port</code></td><td>sayı</td><td><code>3000</code></td><td>Sunucunun dinlediği bağlantı noktası</td></tr>"
         "<tr><td><code>tema</code></td><td>metin</td><td><code>\"auto\"</code></td><td>Arayüz teması</td></tr>"
         "<tr><td><code>gunluk</code></td><td>mantıksal</td><td><code>true</code></td><td>Ayrıntılı günlük kaydı</td></tr></tbody></table></div>"),
        ("api", "API başvurusu", "<p>Programatik kullanım için temel işlevler:</p>%(c5)s"
         '<div class="callout warn"><b>Uyarı:</b> <code>temizle()</code> geri alınamaz; önce yedek alın.</div>'),
        ("sss", "Sık sorulanlar", "<p><b>Hangi sürümler destekleniyor?</b> Son iki ana sürüm güvenlik güncellemesi alır.</p>"
         "<p><b>Hata bildirimi nasıl yapılır?</b> Sürüm numarası, adımlar ve beklenen sonucu içeren kısa bir rapor yeterlidir.</p>"),
    ]
    codes = {
        "c1": ("bash", "npm install %s" % pkg),
        "c2": ("bash", "%s --surum" % pkg),
        "c3": ("bash", "%s yeni benim-projem\ncd benim-projem\n%s baslat" % (pkg, pkg)),
        "c4": ("json", '{\n  "port": 3000,\n  "tema": "auto",\n  "gunluk": true\n}'),
        "c5": ("javascript", "import { olustur } from \"%s\";\n\nconst proje = olustur({ ad: \"demo\" });\nproje.baslat();" % pkg),
    }
    fill = {"p": esc(prod)}
    for k, (lang, code) in codes.items():
        fill[k] = ('<div class="code"><div class="code-bar"><span>%s</span><button class="btn btn-ghost btn-sm copy" type="button">Kopyala</button></div>'
                   "<pre><code>%s</code></pre></div>" % (esc(lang), esc(code)))
    content = "".join('<section id="%s" class="doc-sec"><h2>%s</h2>%s</section>' % (sid, esc(t), html_ % fill)
                      for sid, t, html_ in sections)
    side = "".join('<li><a href="#%s">%s</a></li>' % (sid, esc(t)) for sid, t, _ in sections)
    body = (
        '<div class="wrap docs"><button class="btn btn-ghost btn-sm side-toggle" type="button" id="sideBtn" aria-expanded="false" '
        'aria-controls="side">☰ İçindekiler</button>'
        '<aside class="side" id="side"><label class="sr-only" for="ds">Belgelerde ara</label>'
        '<input id="ds" type="search" placeholder="Ara…" autocomplete="off"><nav aria-label="Belge menüsü"><ul id="sideList">%s</ul></nav>'
        '<p class="muted" id="dsNone" hidden>Eşleşen başlık yok.</p></aside>'
        '<article class="doc"><p class="crumbs muted">Belgeler › Kılavuz</p><h1>%s</h1><p class="lead">%s</p>%s'
        '<div class="doc-foot muted">Bu sayfa işinize yaradı mı? <button class="chip" type="button" data-fb="1">👍 Evet</button> '
        '<button class="chip" type="button" data-fb="0">👎 Hayır</button></div></article>'
        '<nav class="toc" aria-label="Bu sayfada"><p class="eyebrow">Bu sayfada</p><ul>%s</ul></nav></div>'
        % (side, esc(spec.title), esc(spec.subtitle), content, side))
    css = r"""
.docs{display:grid;gap:2rem;padding:2rem 0 3rem}
@media (min-width:900px){.docs{grid-template-columns:230px minmax(0,1fr)}}
@media (min-width:1200px){.docs{grid-template-columns:230px minmax(0,1fr) 200px}}
.side-toggle{justify-self:start}
@media (min-width:900px){.side-toggle{display:none}}
.side{position:sticky;top:80px;align-self:start;max-height:calc(100vh - 100px);overflow:auto}
@media (max-width:899px){.side{position:static;display:none}.side.open{display:block}}
.side ul,.toc ul{list-style:none;padding:0;margin:.8rem 0 0;display:grid;gap:.15rem}
.side a,.toc a{display:block;padding:.45rem .7rem;border-radius:10px;color:var(--muted);text-decoration:none}
.side a:hover,.toc a:hover{background:var(--surface);color:var(--text)}
.side a.cur,.toc a.cur{background:rgba(var(--accent-rgb),.14);color:var(--accent-text);font-weight:700}
.toc{display:none;position:sticky;top:80px;align-self:start}
@media (min-width:1200px){.toc{display:block}}
.toc a{font-size:.9rem;padding:.3rem .6rem}
.doc{min-width:0}
.doc h1{margin:.3rem 0 .5rem}
.crumbs{font-size:.9rem;margin:0}
.doc-sec{padding-top:1.5rem;scroll-margin-top:80px}
.doc-sec h2{font-size:1.5rem;padding-bottom:.4rem;border-bottom:1px solid var(--border)}
.code{border:1px solid var(--border);border-radius:14px;overflow:hidden;margin:0 0 1.2rem;background:#0d1220}
.code-bar{display:flex;justify-content:space-between;align-items:center;padding:.35rem .5rem .35rem .9rem;background:#151c30;color:#aab3cc;font-size:.8rem;text-transform:uppercase;letter-spacing:.08em}
.code-bar .btn{color:#e9ecf5;background:transparent;border-color:rgba(255,255,255,.18)}
.code pre{margin:0;padding:1rem 1.1rem;overflow:auto;color:#e6e9f2;font-size:.92rem;line-height:1.55}
p code,td code,.callout code{background:var(--surface-2);border:1px solid var(--border);padding:.05rem .35rem;border-radius:6px;font-size:.9em}
.callout{padding:.9rem 1rem;border-radius:12px;margin:0 0 1.2rem;border-left:4px solid}
.callout.note{background:rgba(var(--accent-rgb),.1);border-color:var(--accent)}
.callout.warn{background:rgba(255,190,11,.12);border-color:#e0a100}
.tbl{overflow-x:auto;margin-bottom:1.2rem}
.tbl table{border-collapse:collapse;width:100%;min-width:480px}
.tbl th,.tbl td{border:1px solid var(--border);padding:.6rem .8rem;text-align:left}
.tbl th{background:var(--surface-2)}
.doc-foot{margin-top:2.5rem;padding-top:1.2rem;border-top:1px solid var(--border);display:flex;align-items:center;gap:.5rem;flex-wrap:wrap}
"""
    js_code = r"""
(function(){
NX.$$(".code").forEach(function(c){var b=c.querySelector(".copy");b.addEventListener("click",function(){NX.copy(c.querySelector("code").textContent,"Kod kopyalandı")})});
var sb=NX.$("#sideBtn"),side=NX.$("#side");sb.addEventListener("click",function(){var o=side.classList.toggle("open");sb.setAttribute("aria-expanded",String(o))});
NX.$("#ds").addEventListener("input",function(e){var q=e.target.value.trim().toLocaleLowerCase("tr-TR"),n=0;NX.$$("#sideList li").forEach(function(li){var ok=!q||li.textContent.toLocaleLowerCase("tr-TR").indexOf(q)>=0;li.hidden=!ok;if(ok)n++});NX.$("#dsNone").hidden=n>0});
var links=NX.$$(".side a,.toc a");
if("IntersectionObserver" in window){var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){var id=en.target.id;links.forEach(function(a){a.classList.toggle("cur",a.getAttribute("href")==="#"+id)})}})},{rootMargin:"-20% 0px -70% 0px"});NX.$$(".doc-sec").forEach(function(s){io.observe(s)})}
NX.$$("[data-fb]").forEach(function(b){b.addEventListener("click",function(){NX.toast(b.getAttribute("data-fb")==="1"?"Teşekkürler! Geri bildiriminiz bu cihazda kaldı.":"Teşekkürler, bu sayfayı geliştireceğiz.")})});
})();
"""
    return Page(body=body, css=css, js=js_code, nav=[("#kurulum", "Kurulum"), ("#api", "API")])


# ---------------------------------------------------------------- contact

def build_contact(spec: Any) -> Page:
    subjects = ["Genel soru", "Teklif / iş birliği", "Teknik destek", "Öneri ve şikâyet"]
    body = (
        '<section class="ct-hero"><div class="wrap"><span class="badge">İletişim</span><h1>%s</h1><p class="lead">%s</p></div></section>'
        '<section id="form" class="section" style="padding-top:1rem"><div class="wrap ct-grid">'
        '<form class="card" id="ctForm" novalidate>'
        '<div class="demo-note" role="note"><span aria-hidden="true">ℹ️</span><span>Bu form örnektir: doğrulama tarayıcıda yapılır, '
        "yazdıklarınız hiçbir sunucuya gönderilmez.</span></div><br>"
        '<div class="two"><div class="field"><label for="cName">Ad soyad <span aria-hidden="true">*</span></label>'
        '<input id="cName" autocomplete="name" required aria-describedby="cNameE"><p class="err" id="cNameE"></p></div>'
        '<div class="field"><label for="cMail">E-posta <span aria-hidden="true">*</span></label>'
        '<input id="cMail" type="email" autocomplete="email" required aria-describedby="cMailE"><p class="err" id="cMailE"></p></div></div>'
        '<div class="two"><div class="field"><label for="cPhone">Telefon (isteğe bağlı)</label>'
        '<input id="cPhone" type="tel" autocomplete="tel" inputmode="tel" aria-describedby="cPhoneE"><p class="err" id="cPhoneE"></p></div>'
        '<div class="field"><label for="cSub">Konu</label><select id="cSub">%s</select></div></div>'
        '<div class="field"><label for="cMsg">Mesajınız <span aria-hidden="true">*</span></label>'
        '<textarea id="cMsg" maxlength="1000" required aria-describedby="cMsgE cMsgC"></textarea>'
        '<p class="hint" id="cMsgC">0 / 1000</p><p class="err" id="cMsgE"></p></div>'
        '<div class="field"><label class="check"><input type="checkbox" id="cOk" aria-describedby="cOkE"> '
        "Kişisel verilerimin yalnızca bu talebe yanıt vermek için kullanılacağını okudum.</label>"
        '<p class="err" id="cOkE"></p></div>'
        '<button class="btn" type="submit">Mesajı gönder</button></form>'
        '<div class="card thanks" id="ctOk" hidden role="status" tabindex="-1"><div class="big" aria-hidden="true">✓</div>'
        "<h2>Teşekkürler!</h2><p id=\"ctText\"></p><dl class=\"sum\" id=\"ctSum\"></dl>"
        '<button class="btn btn-ghost" type="button" id="ctNew">Yeni mesaj yaz</button></div>'
        '<aside class="info"><div class="card"><h3>📍 Adres</h3><p class="muted">Moda Caddesi No: 12<br>Kadıköy / İstanbul</p></div>'
        '<div class="card"><h3>✉️ E-posta</h3><p class="muted">%s</p></div>'
        '<div class="card"><h3>☎️ Telefon</h3><p class="muted">+90 216 000 00 00</p></div>'
        '<div class="card"><h3>🕘 Çalışma saatleri</h3><p class="muted">Hafta içi 09:00 – 18:00</p></div></aside>'
        "</div></section>"
        % (esc(spec.title), esc(spec.subtitle), "".join("<option>%s</option>" % esc(s) for s in subjects), esc(EMAIL)))
    css = r"""
.ct-hero{padding:clamp(2.5rem,7vw,4.5rem) 0 1rem}
.ct-hero h1{margin:.7rem 0 .4rem}
.ct-grid{display:grid;gap:1.5rem;align-items:start}
@media (min-width:900px){.ct-grid{grid-template-columns:1.6fr 1fr}}
.two{display:grid;gap:0 1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr))}
.info{display:grid;gap:1rem}
.info .card{padding:1.1rem 1.2rem}
.info h3{margin:0 0 .3rem;font-size:1.05rem}
.info p{margin:0}
.thanks{text-align:center}
.thanks .big{width:72px;height:72px;margin:0 auto 1rem;border-radius:50%;display:grid;place-items:center;background:var(--success);color:#fff;font-size:2.2rem;font-weight:900}
.sum{display:grid;gap:.4rem;text-align:left;max-width:420px;margin:1rem auto 1.4rem}
.sum div{display:flex;gap:.6rem}.sum dt{color:var(--muted);min-width:6.5rem}.sum dd{margin:0;font-weight:600;overflow-wrap:anywhere}
"""
    js_code = r"""
(function(){
var f=NX.$("#ctForm"),msg=NX.$("#cMsg"),cnt=NX.$("#cMsgC");
msg.addEventListener("input",function(){cnt.textContent=msg.value.length+" / 1000"});
function chk(id,cond,text){var el=NX.$("#"+id),er=NX.$("#"+id+"E");if(cond){el.removeAttribute("aria-invalid");er.textContent="";return true}el.setAttribute("aria-invalid","true");er.textContent=text;return false}
function validate(){var r=[];
r.push(chk("cName",NX.$("#cName").value.trim().length>=2,"Lütfen adınızı ve soyadınızı yazın."));
r.push(chk("cMail",/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(NX.$("#cMail").value.trim()),"Geçerli bir e-posta adresi yazın (ör. ad@alan.com)."));
var ph=NX.$("#cPhone").value.replace(/[\s()-]/g,"");r.push(chk("cPhone",!ph||/^\+?\d{10,13}$/.test(ph),"Telefon numarası 10–13 rakam olmalı."));
r.push(chk("cMsg",msg.value.trim().length>=10,"Mesajınız en az 10 karakter olmalı."));
r.push(chk("cOk",NX.$("#cOk").checked,"Devam etmek için onay kutusunu işaretleyin."));return r}
["cName","cMail","cPhone","cMsg"].forEach(function(id){NX.$("#"+id).addEventListener("blur",function(){if(NX.$("#"+id).getAttribute("aria-invalid"))validate()})});
f.addEventListener("submit",function(e){e.preventDefault();var r=validate(),ids=["cName","cMail","cPhone","cMsg","cOk"];var bad=r.indexOf(false);if(bad>=0){NX.$("#"+ids[bad]).focus();return}
NX.$("#ctText").textContent="Mesajınız bu cihazda kaldı; örnek bir sayfa olduğu için hiçbir yere gönderilmedi.";
var sum=NX.$("#ctSum");sum.textContent="";[["Ad soyad",NX.$("#cName").value.trim()],["E-posta",NX.$("#cMail").value.trim()],["Konu",NX.$("#cSub").value],["Mesaj",msg.value.trim().slice(0,120)+(msg.value.trim().length>120?"…":"")]].forEach(function(p){var d=NX.el("div");d.appendChild(NX.el("dt",null,p[0]));d.appendChild(NX.el("dd",null,p[1]));sum.appendChild(d)});
f.hidden=true;var ok=NX.$("#ctOk");ok.hidden=false;ok.focus()});
NX.$("#ctNew").addEventListener("click",function(){f.reset();cnt.textContent="0 / 1000";NX.$("#ctOk").hidden=true;f.hidden=false;NX.$("#cName").focus()});
})();
"""
    return Page(body=body, css=css, js=js_code, demo=True)


# ---------------------------------------------------------------- login (demo)

def build_login(spec: Any) -> Page:
    body = (
        '<section class="auth"><div class="auth-card card">'
        '<div class="auth-head"><span class="brand-mark big" aria-hidden="true">🔐</span><h1>%s</h1><p class="muted">%s</p></div>'
        '<div class="demo-note" role="note"><b>DEMO</b><span>Bu bir arayüz örneğidir. Girilen bilgiler hiçbir yere gönderilmez, '
        "kaydedilmez; şifre saklanmaz.</span></div>"
        '<div class="tabs" role="tablist" aria-label="Giriş veya kayıt"><button class="tab" type="button" role="tab" id="tLogin" '
        'aria-selected="true" aria-controls="pLogin">Giriş yap</button><button class="tab" type="button" role="tab" id="tReg" '
        'aria-selected="false" aria-controls="pReg" tabindex="-1">Kayıt ol</button></div>'
        '<form id="pLogin" role="tabpanel" aria-labelledby="tLogin" novalidate autocomplete="off">'
        '<div class="field"><label for="lMail">E-posta</label><input id="lMail" type="email" autocomplete="off" aria-describedby="lMailE"><p class="err" id="lMailE"></p></div>'
        '<div class="field"><label for="lPass">Şifre</label><div class="pw"><input id="lPass" type="password" autocomplete="off" aria-describedby="lPassE">'
        '<button class="pw-btn" type="button" aria-controls="lPass" aria-pressed="false">Göster</button></div><p class="err" id="lPassE"></p></div>'
        '<div class="row"><span></span><button class="link" type="button" id="forgot">Şifremi unuttum</button></div>'
        '<button class="btn wide" type="submit">Giriş yap</button></form>'
        '<form id="pReg" role="tabpanel" aria-labelledby="tReg" hidden novalidate autocomplete="off">'
        '<div class="field"><label for="rName">Ad soyad</label><input id="rName" autocomplete="off" aria-describedby="rNameE"><p class="err" id="rNameE"></p></div>'
        '<div class="field"><label for="rMail">E-posta</label><input id="rMail" type="email" autocomplete="off" aria-describedby="rMailE"><p class="err" id="rMailE"></p></div>'
        '<div class="field"><label for="rPass">Şifre</label><div class="pw"><input id="rPass" type="password" autocomplete="new-password" aria-describedby="rPassE strength">'
        '<button class="pw-btn" type="button" aria-controls="rPass" aria-pressed="false">Göster</button></div>'
        '<div class="meter" aria-hidden="true"><i id="meterBar"></i></div><p class="hint" id="strength" aria-live="polite">En az 8 karakter; harf, rakam ve sembol karıştırın.</p>'
        '<p class="err" id="rPassE"></p></div>'
        '<div class="field"><label for="rPass2">Şifre (tekrar)</label><input id="rPass2" type="password" autocomplete="new-password" aria-describedby="rPass2E"><p class="err" id="rPass2E"></p></div>'
        '<div class="field"><label class="check"><input type="checkbox" id="rTerms" aria-describedby="rTermsE"> Kullanım koşullarını okudum ve kabul ediyorum.</label><p class="err" id="rTermsE"></p></div>'
        '<button class="btn wide" type="submit">Hesap oluştur</button></form>'
        '<div class="result" id="authOk" hidden role="status" tabindex="-1"></div>'
        "</div></section>" % (esc(spec.title), esc(spec.subtitle)))
    css = r"""
.auth{min-height:calc(100vh - 160px);display:grid;place-items:center;padding:2rem 1rem}
.auth-card{width:min(440px,100%);padding:clamp(1.4rem,5vw,2.2rem)}
.auth-head{text-align:center;margin-bottom:1rem}
.auth-head h1{font-size:clamp(1.5rem,5vw,1.9rem);margin:.7rem 0 .2rem}
.brand-mark.big{width:56px;height:56px;margin:0 auto;font-size:1.6rem;border-radius:16px;display:grid;place-items:center;background:linear-gradient(135deg,var(--accent),var(--accent2))}
.demo-note b{color:var(--accent-text)}
.tabs{display:grid;grid-template-columns:1fr 1fr;background:var(--surface-2);border:1px solid var(--border);border-radius:14px;padding:4px;margin:1.2rem 0}
.tab{min-height:42px;border:0;border-radius:10px;background:transparent;color:var(--muted);font:inherit;font-weight:700;cursor:pointer}
.tab[aria-selected="true"]{background:var(--surface);color:var(--text);box-shadow:0 2px 8px rgba(0,0,0,.15)}
.pw{position:relative}
.pw input{padding-right:5.2rem}
.pw-btn{position:absolute;right:6px;top:50%;transform:translateY(-50%);min-height:34px;padding:0 .7rem;border-radius:9px;border:1px solid var(--border);background:var(--surface);color:var(--text);font:inherit;font-size:.85rem;cursor:pointer}
.row{display:flex;justify-content:space-between;align-items:center;margin:-.3rem 0 1rem}
.link{background:none;border:0;color:var(--accent-text);font:inherit;cursor:pointer;text-decoration:underline;padding:.3rem 0}
.wide{width:100%}
.meter{height:6px;border-radius:999px;background:var(--surface-2);overflow:hidden;margin-top:.5rem}
.meter i{display:block;height:100%;width:0;border-radius:inherit;transition:width .25s ease,background .25s}
.result{margin-top:1rem;padding:1rem;border-radius:12px;background:rgba(var(--accent-rgb),.12);border:1px solid rgba(var(--accent-rgb),.4);font-weight:600}
"""
    js_code = r"""
(function(){
var tL=NX.$("#tLogin"),tR=NX.$("#tReg"),pL=NX.$("#pLogin"),pR=NX.$("#pReg"),ok=NX.$("#authOk");
function sel(reg){tL.setAttribute("aria-selected",String(!reg));tR.setAttribute("aria-selected",String(reg));tL.tabIndex=reg?-1:0;tR.tabIndex=reg?0:-1;pL.hidden=reg;pR.hidden=!reg;ok.hidden=true}
tL.addEventListener("click",function(){sel(false)});tR.addEventListener("click",function(){sel(true)});
[tL,tR].forEach(function(t){t.addEventListener("keydown",function(e){if(e.key==="ArrowRight"||e.key==="ArrowLeft"){var n=t===tL?tR:tL;n.focus();n.click()}})});
NX.$$(".pw-btn").forEach(function(b){b.addEventListener("click",function(){var i=document.getElementById(b.getAttribute("aria-controls"));var show=i.type==="password";i.type=show?"text":"password";b.textContent=show?"Gizle":"Göster";b.setAttribute("aria-pressed",String(show))})});
function chk(id,cond,msg){var el=NX.$("#"+id),er=NX.$("#"+id+"E");if(cond){el.removeAttribute("aria-invalid");er.textContent="";return true}el.setAttribute("aria-invalid","true");er.textContent=msg;return false}
var mail=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
function score(p){var s=0;if(p.length>=8)s++;if(p.length>=12)s++;if(/[a-zçğıöşü]/.test(p)&&/[A-ZÇĞİÖŞÜ]/.test(p))s++;if(/\d/.test(p))s++;if(/[^A-Za-z0-9çğıöşüÇĞİÖŞÜ]/.test(p))s++;return Math.min(4,s)}
var labels=["Çok zayıf","Zayıf","Orta","İyi","Güçlü"],colors=["#e5484d","#f76b15","#f5a524","#46a758","#12a594"];
NX.$("#rPass").addEventListener("input",function(e){var p=e.target.value,s=score(p),bar=NX.$("#meterBar");bar.style.width=p?((s+1)*20)+"%":"0";bar.style.background=colors[s];NX.$("#strength").textContent=p?"Şifre gücü: "+labels[s]:"En az 8 karakter; harf, rakam ve sembol karıştırın."});
function done(form,text){form.reset();NX.$$("input",form).forEach(function(i){if(i.type==="text"&&i.id.indexOf("Pass")>=0)i.type="password"});NX.$$(".pw-btn",form).forEach(function(b){b.textContent="Göster";b.setAttribute("aria-pressed","false")});var bar=NX.$("#meterBar");if(bar)bar.style.width="0";ok.textContent=text;ok.hidden=false;ok.focus()}
pL.addEventListener("submit",function(e){e.preventDefault();var a=chk("lMail",mail.test(NX.$("#lMail").value.trim()),"Geçerli bir e-posta adresi yazın.");var b=chk("lPass",NX.$("#lPass").value.length>=6,"Şifre en az 6 karakter olmalı.");if(!a){NX.$("#lMail").focus();return}if(!b){NX.$("#lPass").focus();return}done(pL,"Demo: giriş başarılı görünümü. Hiçbir bilgi gönderilmedi ya da kaydedilmedi.")});
pR.addEventListener("submit",function(e){e.preventDefault();var p=NX.$("#rPass").value;var r=[chk("rName",NX.$("#rName").value.trim().length>=2,"Lütfen adınızı yazın."),chk("rMail",mail.test(NX.$("#rMail").value.trim()),"Geçerli bir e-posta adresi yazın."),chk("rPass",p.length>=8&&score(p)>=2,"Şifre en az 8 karakter olmalı ve harf ile rakam içermeli."),chk("rPass2",p&&NX.$("#rPass2").value===p,"Şifreler eşleşmiyor."),chk("rTerms",NX.$("#rTerms").checked,"Devam etmek için koşulları kabul edin.")];var ids=["rName","rMail","rPass","rPass2","rTerms"],i=r.indexOf(false);if(i>=0){NX.$("#"+ids[i]).focus();return}done(pR,"Demo: hesap oluşturuldu görünümü. Bilgiler hiçbir yere gönderilmedi, şifre saklanmadı.")});
NX.$("#forgot").addEventListener("click",function(){NX.toast("Demo: şifre sıfırlama e-postası gönderilmez.")});
})();
"""
    return Page(body=body, css=css, js=js_code, demo=True)


# ---------------------------------------------------------------- 404

def build_page404(spec: Any) -> Page:
    body = (
        '<section class="nf"><div class="nf-in">'
        '<div class="space" aria-hidden="true"><svg viewBox="0 0 220 160" width="220" height="160">'
        '<circle cx="150" cy="70" r="42" style="fill:var(--accent)" opacity=".9"/>'
        '<ellipse cx="150" cy="72" rx="70" ry="12" fill="none" style="stroke:var(--accent2)" stroke-width="5" opacity=".8"/>'
        '<circle cx="138" cy="58" r="7" fill="rgba(255,255,255,.35)"/><circle cx="165" cy="84" r="5" fill="rgba(0,0,0,.18)"/>'
        '<g class="astro"><circle cx="58" cy="92" r="20" fill="#f1f3f8"/><rect x="47" y="84" width="22" height="12" rx="6" fill="#283149"/>'
        '<rect x="42" y="108" width="32" height="30" rx="10" fill="#f1f3f8"/><rect x="34" y="112" width="10" height="18" rx="5" fill="#d9dde8"/></g>'
        "</svg></div>"
        '<p class="code404" aria-hidden="true">404</p><h1>%s</h1><p class="lead">%s</p>'
        '<div class="btn-row center"><button class="btn" type="button" id="back">← Geri dön</button>'
        '<a class="btn btn-ghost" href="#icerik">Sayfanın başına git</a></div>'
        '<div class="sugg card"><h2>Belki bunlardan birini arıyordunuz</h2><ul><li>Ana sayfa</li><li>Ürünler ve hizmetler</li>'
        "<li>Yardım merkezi</li><li>İletişim</li></ul></div>"
        '<div class="stars-game"><p class="muted">Beklerken yıldız topla: <b id="score" aria-live="polite">0</b></p>'
        '<div class="field-stars" id="stars"></div></div></div></section>' % (esc(spec.title), esc(spec.subtitle)))
    css = r"""
.nf{min-height:calc(100vh - 140px);display:grid;place-items:center;padding:2rem 1rem;text-align:center}
.nf-in{max-width:640px}
.space svg{max-width:100%;height:auto;animation:float 6s ease-in-out infinite}
@keyframes float{50%{transform:translateY(-10px) rotate(-2deg)}}
.code404{font-size:clamp(5rem,22vw,9rem);font-weight:900;line-height:1;margin:0;letter-spacing:-.05em;background:linear-gradient(135deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
.nf h1{margin:.5rem 0}
.center{justify-content:center}
.sugg{margin-top:2rem;text-align:left}
.sugg h2{font-size:1.1rem}
.sugg ul{margin:0;columns:2;gap:2rem}
.stars-game{margin-top:1.5rem}
.field-stars{position:relative;height:90px;border:1px dashed var(--border);border-radius:14px;overflow:hidden}
.star{position:absolute;width:40px;height:40px;border:0;border-radius:50%;background:transparent;font-size:1.5rem;cursor:pointer;color:var(--warn);transition:transform .15s}
.star:hover,.star:focus-visible{transform:scale(1.25)}
"""
    js_code = r"""
(function(){
var b=NX.$("#back");if(history.length<2){b.disabled=true;b.title="Geri gidilecek sayfa yok"}b.addEventListener("click",function(){history.back()});
var f=NX.$("#stars"),sc=0;function spawn(){var s=NX.el("button",{"class":"star",type:"button","aria-label":"Yıldızı topla"},"★");s.style.left=Math.round(Math.random()*85)+"%";s.style.top=Math.round(Math.random()*50)+"px";s.addEventListener("click",function(){sc++;NX.$("#score").textContent=sc;s.remove();spawn()});f.appendChild(s)}
spawn();spawn();
})();
"""
    return Page(body=body, css=css, js=js_code)


# ---------------------------------------------------------------- gallery

def build_gallery(spec: Any) -> Page:
    n = count(spec, 12, 4, 24)
    body = (
        '<section class="g-hero"><div class="wrap"><span class="badge">🎨 Üretken sanat</span><h1>%s</h1>'
        '<p class="lead">%s</p><p class="muted">Her eser bu sayfadaki kodla, tohum sayısından üretilir — dış görsel yoktur.</p>'
        '<div class="g-bar"><div class="chips" role="group" aria-label="Stil" id="styles"></div>'
        '<button class="btn btn-ghost btn-sm" type="button" id="regen">↻ Yeniden üret</button></div></div></section>'
        '<section id="eserler" class="section" style="padding-top:1rem"><div class="wrap"><ul class="gal" id="gal"></ul></div></section>'
        '<div class="lb" id="lb" role="dialog" aria-modal="true" aria-labelledby="lbTitle" hidden>'
        '<div class="lb-in"><div class="lb-art" id="lbArt"></div><div class="lb-side"><h2 id="lbTitle"></h2><p class="muted" id="lbMeta"></p>'
        '<div class="btn-row"><button class="btn btn-sm" type="button" id="lbDl">SVG indir</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="lbPrev" aria-label="Önceki eser">←</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="lbNext" aria-label="Sonraki eser">→</button>'
        '<button class="btn btn-ghost btn-sm" type="button" id="lbClose">Kapat (Esc)</button></div></div></div></div>'
        % (esc(spec.title), esc(spec.subtitle)))
    css = r"""
.g-hero{padding:clamp(2.5rem,7vw,4.5rem) 0 1rem}
.g-hero h1{margin:.7rem 0 .4rem}
.g-bar{display:flex;flex-wrap:wrap;gap:.8rem;justify-content:space-between;align-items:center;margin-top:1.2rem}
.gal{list-style:none;padding:0;margin:0;display:grid;gap:1.1rem;grid-template-columns:repeat(auto-fill,minmax(min(100%,230px),1fr))}
.gal button{display:block;width:100%;padding:0;border:1px solid var(--border);border-radius:16px;overflow:hidden;background:var(--surface);color:var(--text);font:inherit;text-align:left;cursor:zoom-in;box-shadow:var(--shadow);transition:transform .2s ease}
.gal button:hover{transform:translateY(-3px)}
.gal svg{display:block;width:100%;height:auto;aspect-ratio:1}
.gal .cap{padding:.7rem .9rem}
.gal .cap b{display:block}
.gal .cap span{font-size:.85rem;color:var(--muted)}
.lb{position:fixed;inset:0;z-index:100;background:rgba(5,7,14,.86);display:grid;place-items:center;padding:1rem}
.lb-in{display:grid;gap:1.2rem;width:min(980px,100%);max-height:100%;overflow:auto;background:var(--surface);border-radius:18px;padding:1rem}
@media (min-width:820px){.lb-in{grid-template-columns:minmax(0,1.4fr) 1fr;align-items:center;padding:1.4rem}}
.lb-art svg{display:block;width:100%;height:auto;border-radius:12px}
"""
    js_code = r"""
(function(){
var N=__N__,BASE=__SEED__,STY=["Bauhaus","Dalgalar","Mozaik","Gezegenler","Çizgiler"],cur="",items=[],idx=0;
var W1=["Sessiz","Kızıl","Derin","Uzak","Yumuşak","Keskin","Altın","Gece","Sabah","Kayıp","Parlak","Dingin"],W2=["Dalga","Ufuk","Rüya","Ritim","Yankı","Işık","Gölge","Akış","Düğüm","Bahçe","Yörünge","Kıyı"];
var ARTISTS=["A. Yıldız","D. Kaya","E. Demir","M. Arslan","S. Aydın","Z. Çelik"];
var NS=["http:","","www.w3.org","2000","svg"].join("/");
function S(tag,a,p){var e=document.createElementNS(NS,tag);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e}
function hsl(h,s,l){return "hsl("+Math.round(h)%360+","+s+"%,"+l+"%)"}
function art(style,seed){var r=NX.rng(seed),svg=S("svg",{viewBox:"0 0 200 200",role:"img"}),h=r()*360;S("rect",{width:200,height:200,fill:hsl(h,35,r()<.5?12:92)},svg);
if(style==="Bauhaus"){for(var i=0;i<9;i++){var x=Math.floor(r()*4)*50,y=Math.floor(r()*4)*50,c=hsl(h+[0,40,180,220][Math.floor(r()*4)],70,55),t=r();if(t<.33)S("circle",{cx:x+25,cy:y+25,r:25,fill:c},svg);else if(t<.66)S("rect",{x:x,y:y,width:50,height:50,fill:c},svg);else S("path",{d:"M"+x+" "+(y+50)+" A50 50 0 0 1 "+(x+50)+" "+y+" L"+(x+50)+" "+(y+50)+"Z",fill:c},svg)}}
else if(style==="Dalgalar"){for(var j=0;j<9;j++){var y0=30+j*20,d="M0 "+y0,a=6+r()*12,f=1+r()*3,ph=r()*6;for(var x2=0;x2<=200;x2+=10)d+=" L"+x2+" "+(y0+Math.sin(x2/200*Math.PI*2*f+ph)*a).toFixed(1);S("path",{d:d+" L200 200 L0 200Z",fill:hsl(h+j*12,65,30+j*6),opacity:.85},svg)}}
else if(style==="Mozaik"){var n=8,s=200/n;for(var a1=0;a1<n;a1++)for(var b1=0;b1<n;b1++){var g=S("rect",{x:a1*s,y:b1*s,width:s,height:s,fill:hsl(h+r()*90,60,35+r()*40)},svg);if(r()<.35)S("circle",{cx:a1*s+s/2,cy:b1*s+s/2,r:s*.32,fill:hsl(h+180,70,70),opacity:.9},svg)}}
else if(style==="Gezegenler"){for(var k=0;k<70;k++)S("circle",{cx:r()*200,cy:r()*200,r:r()*1.2+.2,fill:"#fff",opacity:r()},svg);for(var p=0;p<3;p++){var R=14+r()*40,cx=30+r()*140,cy=30+r()*140,hc=h+p*70;S("circle",{cx:cx,cy:cy,r:R,fill:hsl(hc,65,55)},svg);S("circle",{cx:cx-R*.3,cy:cy-R*.3,r:R*.45,fill:"rgba(255,255,255,.18)"},svg);if(r()<.6)S("ellipse",{cx:cx,cy:cy,rx:R*1.6,ry:R*.35,fill:"none",stroke:hsl(hc+30,70,75),"stroke-width":2.5,opacity:.8},svg)}}
else{for(var m=0;m<36;m++){var ang=r()*Math.PI,L=60+r()*160,mx=r()*200,my=r()*200;S("line",{x1:(mx-Math.cos(ang)*L/2).toFixed(1),y1:(my-Math.sin(ang)*L/2).toFixed(1),x2:(mx+Math.cos(ang)*L/2).toFixed(1),y2:(my+Math.sin(ang)*L/2).toFixed(1),stroke:hsl(h+r()*60,70,45+r()*35),"stroke-width":(r()*4+.6).toFixed(1),"stroke-linecap":"round",opacity:.85},svg)}}
return svg}
function make(base){items=[];var r=NX.rng(base);for(var i=0;i<N;i++){var st=STY[i%STY.length],sd=Math.floor(r()*1e9);items.push({st:st,sd:sd,t:W1[Math.floor(r()*W1.length)]+" "+W2[Math.floor(r()*W2.length)]+" No. "+(i+1),a:ARTISTS[Math.floor(r()*ARTISTS.length)],y:2020+Math.floor(r()*7)})}}
function render(){var ul=NX.$("#gal");ul.textContent="";items.forEach(function(it,i){if(cur&&it.st!==cur)return;var li=NX.el("li"),b=NX.el("button",{type:"button","aria-label":it.t+", "+it.st+" — büyük görünümde aç"});b.appendChild(art(it.st,it.sd));var cap=NX.el("div",{"class":"cap"});cap.appendChild(NX.el("b",null,it.t));cap.appendChild(NX.el("span",null,it.st+" · "+it.a));b.appendChild(cap);b.addEventListener("click",function(){open(i,b)});li.appendChild(b);ul.appendChild(li)})}
var st=NX.$("#styles");["Tümü"].concat(STY).forEach(function(s,i){var c=NX.el("button",{"class":"chip",type:"button","aria-pressed":String(i===0)},s);c.addEventListener("click",function(){cur=i?s:"";NX.$$(".chip",st).forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});render()});st.appendChild(c)});
var lb=NX.$("#lb"),opener=null;
function visible(){return items.map(function(_,i){return i}).filter(function(i){return !cur||items[i].st===cur})}
function show(i){idx=i;var it=items[i],box=NX.$("#lbArt");box.textContent="";box.appendChild(art(it.st,it.sd));NX.$("#lbTitle").textContent=it.t;NX.$("#lbMeta").textContent=it.st+" · "+it.a+" · "+it.y+" · tohum "+it.sd}
function open(i,b){opener=b;show(i);lb.hidden=false;NX.$("#lbClose").focus()}
function close(){lb.hidden=true;if(opener)opener.focus()}
function step(d){var v=visible(),p=v.indexOf(idx);show(v[(p+d+v.length)%v.length])}
NX.$("#lbClose").addEventListener("click",close);NX.$("#lbPrev").addEventListener("click",function(){step(-1)});NX.$("#lbNext").addEventListener("click",function(){step(1)});
lb.addEventListener("click",function(e){if(e.target===lb)close()});
document.addEventListener("keydown",function(e){if(lb.hidden)return;if(e.key==="Escape")close();else if(e.key==="ArrowRight")step(1);else if(e.key==="ArrowLeft")step(-1);else if(e.key==="Tab"){var f=NX.$$("button",lb);var a=f[0],z=f[f.length-1];if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
NX.$("#lbDl").addEventListener("click",function(){var it=items[idx],svg=art(it.st,it.sd);svg.setAttribute("xmlns",NS);svg.setAttribute("width","1000");svg.setAttribute("height","1000");NX.download(it.t.replace(/[^\wçğıöşüÇĞİÖŞÜ]+/g,"-")+".svg",new XMLSerializer().serializeToString(svg),"image/svg+xml")});
NX.$("#regen").addEventListener("click",function(){make(Math.floor(Math.random()*1e9));render();NX.toast("Yeni eserler üretildi")});
make(BASE);render();
})();
""".replace("__N__", js(n)).replace("__SEED__", js(seed_of(spec) % 1000000000))
    return Page(body=body, css=css, js=js_code, nav=[("#eserler", "Eserler")])
