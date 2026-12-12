"""nexus/webgen/kinds/sites.py — tanıtım, portföy, özgeçmiş ve blog sayfaları."""

from __future__ import annotations

from typing import Any, List, Tuple

from ..theme import Page, esc, js, tr_upper
from ._util import assemble, head, items_or, opt, rng, seed_of

EMAIL = "merhaba@example.com"

# ---------------------------------------------------------------- landing

_FEATURES = [
    ("⚡", "Işık hızında", "Saniyeler içinde açılır; bekleme yok, takılma yok."),
    ("🔒", "Güvenli tasarım", "Verileriniz yalnızca sizde kalır; gereksiz izin istemeyiz."),
    ("📱", "Her ekranda", "Telefonda, tablette ve masaüstünde aynı akıcı deneyim."),
    ("🧩", "Kolay entegrasyon", "Kullandığınız araçlarla birkaç tıkla birlikte çalışır."),
    ("📊", "Anlaşılır raporlar", "Önemli olanı tek bakışta gösteren sade panolar."),
    ("💬", "Gerçek destek", "Sorularınıza insanların yanıt verdiği hızlı destek ekibi."),
]
_ICONS = ["✨", "🚀", "🎯", "🛠️", "🌿", "🔔", "🧠", "🎨", "📦", "🔗", "⭐", "🧭"]


def _landing_hero(spec: Any) -> str:
    sub = spec.subtitle
    return (
        '<section class="hero"><div class="wrap hero-grid">'
        '<div class="hero-copy reveal">'
        '<span class="badge">✦ Yeni sürüm yayında</span>'
        "<h1>%s</h1><p class=\"lead\">%s</p>"
        '<div class="btn-row"><a class="btn" href="#basla">Hemen başla</a>'
        '<a class="btn btn-ghost" href="#ozellikler">Özellikleri gör</a></div>'
        '<ul class="ticks"><li>Kurulum gerektirmez</li><li>14 gün ücretsiz</li><li>İstediğin an iptal</li></ul>'
        "</div>"
        '<div class="hero-art reveal" aria-hidden="true"><div class="window">'
        '<div class="win-bar"><i></i><i></i><i></i></div>'
        '<div class="win-body"><div class="win-side"><b></b><b></b><b></b><b></b></div>'
        '<div class="win-main"><div class="kpis"><span></span><span></span><span></span></div>'
        '<div class="bars"><s style="--h:40%%"></s><s style="--h:62%%"></s><s style="--h:48%%"></s>'
        '<s style="--h:80%%"></s><s style="--h:66%%"></s><s style="--h:92%%"></s><s style="--h:74%%"></s></div>'
        "</div></div></div></div>"
        "</div></section>"
        '<section class="logos" aria-label="Bize güvenenler"><div class="wrap">'
        '<p class="muted">Yüzlerce ekip bize güveniyor</p><ul>'
        "<li>Atlas</li><li>Kuzey Lab</li><li>Defne&amp;Co</li><li>Pusula</li><li>Mavi Ada</li></ul></div></section>"
        % (esc(spec.title), esc(sub)))


def _landing_features(spec: Any) -> str:
    feats: List[Tuple[str, str, str]] = []
    if spec.items:
        for i, it in enumerate(spec.items[:9]):
            feats.append((_ICONS[i % len(_ICONS)], it, "%s ile işinizi kolaylaştıran, sade ve hızlı bir deneyim." % it))
    else:
        feats = list(_FEATURES)
    cards = "".join(
        '<article class="card feature reveal"><span class="f-icon" aria-hidden="true">%s</span>'
        "<h3>%s</h3><p class=\"muted\">%s</p></article>" % (ic, esc(t), esc(d)) for ic, t, d in feats)
    return ('<section id="ozellikler" class="section"><div class="wrap">%s<div class="grid">%s</div>'
            "</div></section>" % (head("Özellikler", "İhtiyacın olan her şey, tek yerde",
                                       "Karmaşayı azaltan, işini hızlandıran araçlar."), cards))


def _landing_stats(spec: Any) -> str:
    stats = [(12000, "+", "mutlu kullanıcı"), (98, "%", "memnuniyet"), (35, "", "ülke"), (24, "/7", "destek")]
    cells = "".join('<div class="stat-cell"><span class="stat" data-count="%d" data-suffix="%s">%d%s</span>'
                    "<p class=\"muted\">%s</p></div>" % (n, esc(s), n, esc(s), esc(t)) for n, s, t in stats)
    return '<section class="section stats-band" aria-label="Rakamlarla"><div class="wrap stats">%s</div></section>' % cells


def _landing_steps(spec: Any) -> str:
    steps = [("Kaydol", "E-posta adresinle bir dakikada hesabını oluştur."),
             ("Kişiselleştir", "Hazır şablonlardan birini seç, rengini ve içeriğini ayarla."),
             ("Yayına al", "Tek tıkla paylaş; gerisini biz hallederiz.")]
    cells = "".join('<li class="card step reveal"><span class="step-n">%d</span><h3>%s</h3><p class="muted">%s</p></li>'
                    % (i + 1, esc(t), esc(d)) for i, (t, d) in enumerate(steps))
    return ('<section id="nasil" class="section"><div class="wrap">%s<ol class="steps">%s</ol></div></section>'
            % (head("Nasıl çalışır", "Üç adımda hazırsın"), cells))


def _landing_quotes(spec: Any) -> str:
    qs = [("Ekibimizin haftada en az beş saatini geri kazandırdı.", "Elif K.", "Ürün Müdürü"),
          ("Kurulumu bu kadar kolay bir araç görmedim. Bir öğle arasında hazırdı.", "Murat A.", "Kurucu"),
          ("Destek ekibi gerçekten dinliyor; önerimiz iki haftada eklendi.", "Zeynep T.", "Tasarımcı")]
    cards = "".join('<figure class="card quote reveal"><blockquote>“%s”</blockquote><figcaption><b>%s</b>'
                    "<span class=\"muted\"> · %s</span></figcaption></figure>" % (esc(q), esc(n), esc(r))
                    for q, n, r in qs)
    return ('<section id="yorumlar" class="section"><div class="wrap">%s<div class="grid">%s</div></div></section>'
            % (head("Yorumlar", "Kullananlar ne diyor?"), cards))


def _landing_faq(spec: Any) -> str:
    qa = [("Ücretsiz deneme nasıl işliyor?", "14 gün boyunca tüm özellikleri ücretsiz kullanırsın; kart bilgisi istenmez."),
          ("İstediğim zaman iptal edebilir miyim?", "Evet. Tek tıkla iptal edersin, gizli ücret yoktur."),
          ("Verilerim nerede saklanıyor?", "Verilerin şifrelenmiş olarak saklanır ve yalnızca senin erişimine açıktır."),
          ("Ekibimle birlikte kullanabilir miyim?", "Elbette. Ekip arkadaşlarını davet edip yetkilerini ayarlayabilirsin.")]
    items = "".join("<details class=\"card qa\"><summary>%s</summary><p class=\"muted\">%s</p></details>"
                    % (esc(q), esc(a)) for q, a in qa)
    return ('<section id="sss" class="section"><div class="wrap-sm">%s%s</div></section>'
            % (head("SSS", "Sık sorulan sorular", center=True), items))


def _landing_cta(spec: Any) -> str:
    return (
        '<section id="basla" class="section"><div class="wrap"><div class="card cta reveal">'
        "<h2>Bugün başlamaya hazır mısın?</h2>"
        '<p class="lead">Bültene katıl, yeniliklerden ilk sen haberdar ol.</p>'
        '<form id="nlForm" class="nl-form" novalidate>'
        '<div class="field"><label for="nlMail">E-posta adresin</label>'
        '<input id="nlMail" name="email" type="email" autocomplete="email" placeholder="ornek@eposta.com" '
        'aria-describedby="nlErr"><p class="err" id="nlErr" aria-live="polite"></p></div>'
        '<button class="btn" type="submit">Kaydol</button></form>'
        '<p class="nl-ok" id="nlOk" hidden role="status">Teşekkürler! Bu bir örnek sayfa olduğu için '
        "adresin hiçbir yere gönderilmedi.</p></div></div></section>")


LANDING_CSS = r"""
.hero{padding:clamp(3rem,9vw,6.5rem) 0 2rem}
.hero-grid{display:grid;gap:2.5rem;align-items:center}
@media (min-width:900px){.hero-grid{grid-template-columns:1.1fr 1fr}}
.hero h1{background:linear-gradient(120deg,var(--text) 30%,var(--accent-text));-webkit-background-clip:text;background-clip:text;color:transparent;margin:.8rem 0}
.ticks{display:flex;flex-wrap:wrap;gap:.4rem 1.2rem;list-style:none;padding:0;margin:1.4rem 0 0;color:var(--muted)}
.ticks li::before{content:"✓ ";color:var(--accent-text);font-weight:800}
.window{border-radius:18px;border:1px solid var(--border);background:var(--surface);box-shadow:0 30px 60px rgba(0,0,0,.28);overflow:hidden;transform:perspective(1200px) rotateY(-8deg) rotateX(4deg)}
.win-bar{display:flex;gap:.4rem;padding:.8rem 1rem;border-bottom:1px solid var(--border)}
.win-bar i{width:11px;height:11px;border-radius:50%;background:var(--border)}
.win-bar i:first-child{background:#ff5f57}.win-bar i:nth-child(2){background:#febc2e}.win-bar i:nth-child(3){background:#28c840}
.win-body{display:grid;grid-template-columns:70px 1fr;min-height:260px}
.win-side{border-right:1px solid var(--border);padding:1rem .7rem;display:grid;gap:.7rem;align-content:start}
.win-side b{height:10px;border-radius:6px;background:var(--surface-2)}
.win-side b:first-child{background:rgba(var(--accent-rgb),.5)}
.win-main{padding:1rem;display:grid;gap:1rem}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem}
.kpis span{height:52px;border-radius:12px;background:var(--surface-2);border:1px solid var(--border)}
.bars{display:flex;align-items:flex-end;gap:.5rem;height:150px}
.bars s{flex:1;height:var(--h);border-radius:8px 8px 3px 3px;background:linear-gradient(180deg,var(--accent),var(--accent2));animation:grow 1.2s ease both}
@keyframes grow{from{height:8%}}
.logos{padding:1.5rem 0}
.logos .wrap{text-align:center}
.logos ul{display:flex;flex-wrap:wrap;justify-content:center;gap:1rem 2.5rem;list-style:none;padding:0;margin:.5rem 0 0;font-weight:800;font-size:1.15rem;color:var(--muted);letter-spacing:.02em}
.f-icon{display:inline-grid;place-items:center;width:48px;height:48px;border-radius:14px;background:rgba(var(--accent-rgb),.15);font-size:1.4rem;margin-bottom:.8rem}
.feature:hover{transform:translateY(-3px);transition:transform .2s ease}
.stats-band{background:linear-gradient(135deg,rgba(var(--accent-rgb),.14),rgba(var(--accent2-rgb),.08));border-block:1px solid var(--border)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1.5rem;text-align:center}
.stats p{margin:.2rem 0 0}
.steps{list-style:none;padding:0;margin:0;display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr))}
.step-n{display:inline-grid;place-items:center;width:40px;height:40px;border-radius:50%;background:var(--accent);color:var(--on-accent);font-weight:800;margin-bottom:.8rem}
.quote{margin:0}
.quote blockquote{margin:0 0 1rem;font-size:1.08rem}
.qa{margin-bottom:.8rem;padding:1rem 1.2rem}
.qa summary{cursor:pointer;font-weight:700;list-style:none;display:flex;justify-content:space-between;gap:1rem}
.qa summary::-webkit-details-marker{display:none}
.qa summary::after{content:"+";font-size:1.3rem;line-height:1;color:var(--accent-text)}
.qa[open] summary::after{content:"−"}
.qa p{margin:.8rem 0 0}
.cta{text-align:center;padding:clamp(2rem,6vw,3.5rem);background:linear-gradient(135deg,rgba(var(--accent-rgb),.2),rgba(var(--accent2-rgb),.12)),var(--surface)}
.nl-form{display:flex;flex-wrap:wrap;gap:.8rem;justify-content:center;align-items:flex-start;max-width:520px;margin:1.5rem auto 0;text-align:left}
.nl-form .field{flex:1 1 260px;margin:0}
.nl-form label{position:absolute;left:-9999px}
.nl-ok{margin-top:1rem;font-weight:700;color:var(--success)}
"""

LANDING_JS = r"""
(function(){
var cs=NX.$$("[data-count]");
function run(el){var end=+el.getAttribute("data-count"),suf=el.getAttribute("data-suffix")||"";if(NX.reduced){el.textContent=end.toLocaleString("tr-TR")+suf;return}var t0=performance.now();function step(t){var p=Math.min(1,(t-t0)/1400),v=Math.round(end*(1-Math.pow(1-p,3)));el.textContent=v.toLocaleString("tr-TR")+suf;if(p<1)requestAnimationFrame(step)}requestAnimationFrame(step)}
if("IntersectionObserver" in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){run(e.target);io.unobserve(e.target)}})},{threshold:.4});cs.forEach(function(c){io.observe(c)})}else{cs.forEach(run)}
var f=NX.$("#nlForm");if(f){f.addEventListener("submit",function(e){e.preventDefault();var m=NX.$("#nlMail"),er=NX.$("#nlErr"),v=m.value.trim();if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)){m.setAttribute("aria-invalid","true");er.textContent="Lütfen geçerli bir e-posta adresi yazın.";m.focus();return}m.removeAttribute("aria-invalid");er.textContent="";f.hidden=true;NX.$("#nlOk").hidden=false})}
})();
"""


def build_landing(spec: Any) -> Page:
    catalog = {
        "features": (("ozellik", "hizmet", "feature"), "ozellikler", "Özellikler", _landing_features),
        "stats": (("rakam", "istatistik", "sayilar"), "rakamlar", "Rakamlar", _landing_stats),
        "steps": (("nasil", "adim", "surec"), "nasil", "Nasıl çalışır", _landing_steps),
        "quotes": (("yorum", "referans", "musteri"), "yorumlar", "Yorumlar", _landing_quotes),
        "faq": (("sss", "sik", "soru", "faq"), "sss", "SSS", _landing_faq),
        "cta": (("iletisim", "bulten", "kayit", "basla"), "basla", "Başla", _landing_cta),
    }
    body, nav = assemble(spec, catalog, ("features", "stats", "steps", "quotes", "faq", "cta"))
    if "#basla" not in [h for h, _ in nav]:
        body += _landing_cta(spec)
    return Page(body=_landing_hero(spec) + body, css=LANDING_CSS, js=LANDING_JS,
                nav=[n for n in nav if n[0] != "#rakamlar"])


# ---------------------------------------------------------------- portfolio

_PROJECTS = [
    ("Pusula", "Şehir içi rota planlama uygulaması için uçtan uca arayüz tasarımı.", "Mobil", ("Figma", "Kullanıcı araştırması")),
    ("Defne Kitabevi", "Bağımsız kitabevi için hızlı ve erişilebilir e-ticaret sitesi.", "Web", ("HTML", "CSS", "JavaScript")),
    ("Nabız", "Sağlık verilerini sade grafiklerle gösteren pano.", "Web", ("Veri görselleştirme", "Canvas")),
    ("Mavi Ada", "Butik otel için marka kimliği ve rezervasyon akışı.", "Tasarım", ("Marka", "Tipografi")),
    ("Hasat", "Yerel üreticileri tüketiciyle buluşturan mobil pazar yeri.", "Mobil", ("Prototip", "Test")),
    ("Kuzey Işığı", "Etkinlik ajansı için animasyonlu tanıtım sitesi.", "Web", ("Animasyon", "Erişilebilirlik")),
]
_SKILLS = [("Arayüz tasarımı", 92), ("HTML & CSS", 95), ("JavaScript", 85), ("Erişilebilirlik", 88),
           ("Prototipleme", 80), ("Kullanıcı araştırması", 74)]


def _pf_hero(spec: Any) -> str:
    initials = "".join(tr_upper(w[:1]) for w in spec.title.split()[:2]) or "N"
    return (
        '<section class="pf-hero"><div class="wrap pf-grid">'
        '<div class="avatar reveal" aria-hidden="true"><span>%s</span></div>'
        '<div class="reveal"><span class="badge">● Yeni projelere açığım</span><h1>%s</h1>'
        '<p class="lead">%s</p><p class="muted">İnsanların gerçekten kullanmak istediği, sade ve erişilebilir '
        "dijital ürünler tasarlıyor ve geliştiriyorum.</p>"
        '<div class="btn-row"><a class="btn" href="#projeler">Projelerimi gör</a>'
        '<a class="btn btn-ghost" href="#iletisim">Benimle iletişime geç</a></div></div>'
        "</div></section>" % (esc(initials), esc(spec.title), esc(spec.subtitle)))


def _pf_about(spec: Any) -> str:
    facts = [("Konum", "İstanbul, Türkiye"), ("Deneyim", "6+ yıl"), ("Odak", "Ürün tasarımı & ön yüz"),
             ("Diller", "Türkçe, İngilizce")]
    dl = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(a), esc(b)) for a, b in facts)
    return ('<section id="hakkimda" class="section"><div class="wrap about">%s'
            '<div class="about-grid"><div class="reveal"><p>Merhaba! Karmaşık problemleri anlaşılır arayüzlere '
            "dönüştürmeyi seviyorum. Kullanıcıyla konuşarak başlar, küçük prototiplerle dener, ölçerek "
            "iyileştiririm.</p><p class=\"muted\">Boş zamanlarımda fotoğraf çekiyor, açık kaynak projelere katkı "
            "veriyor ve kahve demlemenin yeni yollarını deniyorum.</p></div>"
            '<dl class="card facts reveal">%s</dl></div></div></section>'
            % (head("Hakkımda", "Kısaca ben"), dl))


def _pf_projects(spec: Any) -> str:
    r = rng(spec, "projects")
    projects = list(_PROJECTS)
    if spec.items:
        cats = ["Web", "Mobil", "Tasarım"]
        projects = [(it, "%s için tasarlanmış ve geliştirilmiş özenli bir çalışma." % it, cats[i % 3],
                     ("Tasarım", "Geliştirme")) for i, it in enumerate(spec.items[:9])]
    cards = []
    for name, desc, cat, tags in projects:
        h = r.randint(0, 359)
        tag_html = "".join('<li>%s</li>' % esc(t) for t in tags)
        cards.append('<article class="card project reveal" data-cat="%s"><div class="thumb" style="--h:%d" '
                     'aria-hidden="true"><span>%s</span></div><span class="badge">%s</span><h3>%s</h3>'
                     '<p class="muted">%s</p><ul class="tags">%s</ul></article>'
                     % (esc(cat), h, esc(tr_upper(name[:1])), esc(cat), esc(name), esc(desc), tag_html))
    chips = "".join('<button class="chip" type="button" data-f="%s" aria-pressed="%s">%s</button>'
                    % (esc(c), "true" if c == "Tümü" else "false", esc(c))
                    for c in ("Tümü", "Web", "Mobil", "Tasarım"))
    return ('<section id="projeler" class="section"><div class="wrap">%s<div class="chips" role="group" '
            'aria-label="Proje süzgeci">%s</div><div class="grid projects">%s</div></div></section>'
            % (head("Projeler", "Seçili çalışmalar", "Her biri gerçek bir problemi çözmek için yapıldı."),
               chips, "".join(cards)))


def _pf_skills(spec: Any) -> str:
    bars = "".join('<li><div class="sk-top"><span>%s</span><span class="muted">%%%d</span></div>'
                   '<div class="sk-bar" role="progressbar" aria-label="%s" aria-valuenow="%d" aria-valuemin="0" '
                   'aria-valuemax="100"><i style="--w:%d%%"></i></div></li>' % (esc(n), v, esc(n), v, v)
                   for n, v in _SKILLS)
    return ('<section id="yetenekler" class="section"><div class="wrap">%s<ul class="skills card">%s</ul>'
            "</div></section>" % (head("Yetenekler", "Neler yapabilirim?"), bars))


def _pf_experience(spec: Any) -> str:
    rows = [("2023 — bugün", "Kıdemli Ürün Tasarımcısı", "Pusula Teknoloji",
             "Tasarım sistemini kurdum; ekipler arası arayüz tutarlılığını artırdım."),
            ("2020 — 2023", "Ön Yüz Geliştirici", "Defne Dijital",
             "Erişilebilir bileşen kütüphanesi ve performans iyileştirmeleri."),
            ("2018 — 2020", "Arayüz Tasarımcısı", "Serbest",
             "Küçük işletmeler için web siteleri ve marka çalışmaları.")]
    items = "".join('<li class="reveal"><span class="when">%s</span><h3>%s · <span class="muted">%s</span></h3>'
                    "<p>%s</p></li>" % (esc(a), esc(b), esc(c), esc(d)) for a, b, c, d in rows)
    return ('<section id="deneyim" class="section"><div class="wrap">%s<ol class="timeline">%s</ol></div></section>'
            % (head("Deneyim", "Nerelerde çalıştım?"), items))


def _pf_services(spec: Any) -> str:
    sv = [("🎨", "Arayüz tasarımı", "Kullanıcı akışları, prototipler ve tasarım sistemleri."),
          ("💻", "Ön yüz geliştirme", "Hızlı, erişilebilir ve bakımı kolay arayüz kodu."),
          ("🔍", "Kullanılabilirlik testi", "Gerçek kullanıcılarla test, net öneriler.")]
    cards = "".join('<article class="card reveal"><span class="f-icon" aria-hidden="true">%s</span><h3>%s</h3>'
                    '<p class="muted">%s</p></article>' % (a, esc(b), esc(c)) for a, b, c in sv)
    return ('<section id="hizmetler" class="section"><div class="wrap">%s<div class="grid">%s</div></div></section>'
            % (head("Hizmetler", "Size nasıl yardımcı olabilirim?"), cards))


def contact_form_html(prefix: str = "cf", title: str = "Mesaj gönder") -> str:
    p = prefix
    return (
        '<form class="card cform" id="%(p)sForm" novalidate><h3>%(t)s</h3>'
        '<div class="field"><label for="%(p)sName">Adınız</label><input id="%(p)sName" name="name" '
        'autocomplete="name" aria-describedby="%(p)sNameE"><p class="err" id="%(p)sNameE"></p></div>'
        '<div class="field"><label for="%(p)sMail">E-posta</label><input id="%(p)sMail" name="email" type="email" '
        'autocomplete="email" aria-describedby="%(p)sMailE"><p class="err" id="%(p)sMailE"></p></div>'
        '<div class="field"><label for="%(p)sMsg">Mesajınız</label><textarea id="%(p)sMsg" name="message" '
        'maxlength="1000" aria-describedby="%(p)sMsgE"></textarea><p class="err" id="%(p)sMsgE"></p></div>'
        '<button class="btn" type="submit">Gönder</button>'
        '<p class="hint">Bu form örnektir: yazdıklarınız hiçbir yere gönderilmez.</p></form>'
        '<div class="card cform-ok" id="%(p)sOk" hidden role="status" tabindex="-1"><h3>Teşekkürler!</h3>'
        '<p id="%(p)sOkText"></p><button class="btn btn-ghost" type="button" id="%(p)sAgain">Yeni mesaj</button></div>'
        % {"p": p, "t": esc(title)})


CONTACT_FORM_JS = r"""
(function(){
var P=__P__,f=document.getElementById(P+"Form");if(!f)return;
function g(id){return document.getElementById(P+id)}
function set(inp,err,msg){if(msg){inp.setAttribute("aria-invalid","true");err.textContent=msg}else{inp.removeAttribute("aria-invalid");err.textContent=""}return !msg}
f.addEventListener("submit",function(e){e.preventDefault();var n=g("Name"),m=g("Mail"),t=g("Msg");
var ok1=set(n,g("NameE"),n.value.trim().length<2?"Lütfen adınızı yazın (en az 2 harf).":"");
var ok2=set(m,g("MailE"),/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(m.value.trim())?"":"Geçerli bir e-posta adresi yazın.");
var ok3=set(t,g("MsgE"),t.value.trim().length<10?"Mesajınız en az 10 karakter olmalı.":"");
if(!(ok1&&ok2&&ok3)){var first=[n,m,t].filter(function(x){return x.getAttribute("aria-invalid")==="true"})[0];if(first)first.focus();return}
g("OkText").textContent="Sevgili "+n.value.trim()+", mesajınız bu cihazda kaldı; örnek sayfa olduğu için hiçbir yere gönderilmedi.";
f.hidden=true;var ok=g("Ok");ok.hidden=false;ok.focus();f.reset()});
var again=g("Again");if(again)again.addEventListener("click",function(){g("Ok").hidden=true;f.hidden=false;g("Name").focus()});
})();
"""


def contact_form_js(prefix: str = "cf") -> str:
    return CONTACT_FORM_JS.replace("__P__", js(prefix))


def _pf_contact(spec: Any) -> str:
    return ('<section id="iletisim" class="section"><div class="wrap">%s<div class="contact-grid">'
            '<div class="reveal"><p class="lead">Yeni bir proje, iş birliği ya da sadece merhaba demek için yazın.</p>'
            '<ul class="clist"><li><b>E-posta:</b> %s</li><li><b>Konum:</b> İstanbul</li>'
            "<li><b>Yanıt süresi:</b> genellikle 1 iş günü</li></ul></div>%s</div></div></section>"
            % (head("İletişim", "Birlikte çalışalım"), esc(EMAIL), contact_form_html("cf")))


PORTFOLIO_CSS = r"""
.pf-hero{padding:clamp(3rem,9vw,6rem) 0 1rem}
.pf-grid{display:grid;gap:2rem;align-items:center}
@media (min-width:820px){.pf-grid{grid-template-columns:auto 1fr}}
.avatar{width:clamp(140px,22vw,200px);aspect-ratio:1;border-radius:50%;display:grid;place-items:center;background:conic-gradient(from 200deg,var(--accent),var(--accent2),var(--accent));padding:6px;box-shadow:0 20px 50px rgba(var(--accent-rgb),.35)}
.avatar span{width:100%;height:100%;border-radius:50%;display:grid;place-items:center;background:var(--surface);font-size:clamp(2.6rem,6vw,3.6rem);font-weight:900;color:var(--accent-text)}
.about-grid,.contact-grid{display:grid;gap:1.5rem}
@media (min-width:820px){.about-grid,.contact-grid{grid-template-columns:1.3fr 1fr}}
.facts{display:grid;gap:.9rem;margin:0}
.facts div{display:flex;justify-content:space-between;gap:1rem;border-bottom:1px dashed var(--border);padding-bottom:.6rem}
.facts div:last-child{border:0;padding:0}
.facts dt{color:var(--muted)}.facts dd{margin:0;font-weight:650;text-align:right}
.projects{margin-top:1.4rem}
.project[hidden]{display:none}
.thumb{height:150px;border-radius:14px;margin:-.4rem -.4rem 1rem;display:grid;place-items:center;background:linear-gradient(135deg,hsl(var(--h) 75% 55%),hsl(calc(var(--h) + 50) 80% 45%));position:relative;overflow:hidden}
.thumb::after{content:"";position:absolute;width:160px;height:160px;border-radius:50%;background:rgba(255,255,255,.18);right:-40px;bottom:-60px}
.thumb span{font-size:3rem;font-weight:900;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.3)}
.tags{display:flex;flex-wrap:wrap;gap:.4rem;list-style:none;padding:0;margin:0}
.tags li{font-size:.8rem;padding:.2rem .6rem;border-radius:999px;border:1px solid var(--border);color:var(--muted)}
.skills{list-style:none;margin:0;display:grid;gap:1.1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.sk-top{display:flex;justify-content:space-between;font-weight:600;margin-bottom:.4rem}
.sk-bar{height:10px;border-radius:999px;background:var(--surface-2);overflow:hidden}
.sk-bar i{display:block;height:100%;width:var(--w);border-radius:inherit;background:linear-gradient(90deg,var(--accent),var(--accent2));transition:width 1s ease}
.js .sk-bar i{width:0}.js .in .sk-bar i,.js .skills.in i{width:var(--w)}
.timeline{list-style:none;padding:0;margin:0;border-left:2px solid var(--border);display:grid;gap:1.6rem}
.timeline li{position:relative;padding-left:1.5rem}
.timeline li::before{content:"";position:absolute;left:-8px;top:.35rem;width:14px;height:14px;border-radius:50%;background:var(--accent);box-shadow:0 0 0 4px rgba(var(--accent-rgb),.2)}
.when{font-size:.85rem;font-weight:700;color:var(--accent-text)}
.timeline h3{margin:.2rem 0 .3rem}
.clist{list-style:none;padding:0;display:grid;gap:.5rem}
.f-icon{display:inline-grid;place-items:center;width:48px;height:48px;border-radius:14px;background:rgba(var(--accent-rgb),.15);font-size:1.4rem;margin-bottom:.8rem}
.cform h3{margin-bottom:1rem}
"""

PORTFOLIO_JS = r"""
(function(){
var chips=NX.$$(".chip[data-f]"),cards=NX.$$(".project");
chips.forEach(function(c){c.addEventListener("click",function(){var f=c.getAttribute("data-f");chips.forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});cards.forEach(function(p){p.hidden=!(f==="Tümü"||p.getAttribute("data-cat")===f)})})});
var sk=NX.$(".skills");if(sk){sk.classList.add("reveal");if(NX.reduced||!("IntersectionObserver" in window)){sk.classList.add("in")}else{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){sk.classList.add("in");io.disconnect()}})},{threshold:.3});io.observe(sk)}}
})();
"""


def build_portfolio(spec: Any) -> Page:
    catalog = {
        "about": (("hakkimda", "hakkinda", "biyografi", "ben kimim", "about"), "hakkimda", "Hakkımda", _pf_about),
        "projects": (("proje", "calisma", "isler", "portfoy", "work"), "projeler", "Projeler", _pf_projects),
        "skills": (("yetenek", "beceri", "skill", "uzmanlik"), "yetenekler", "Yetenekler", _pf_skills),
        "exp": (("deneyim", "tecrube", "kariyer", "egitim", "experience"), "deneyim", "Deneyim", _pf_experience),
        "services": (("hizmet", "servis", "service"), "hizmetler", "Hizmetler", _pf_services),
        "contact": (("iletisim", "ulas", "contact"), "iletisim", "İletişim", _pf_contact),
    }
    body, nav = assemble(spec, catalog, ("about", "projects", "skills", "exp", "contact"))
    js_code = PORTFOLIO_JS + (contact_form_js("cf") if "cfForm" in body else "")
    return Page(body=_pf_hero(spec) + body, css=PORTFOLIO_CSS, js=js_code, nav=nav)


# ---------------------------------------------------------------- cv

def build_cv(spec: Any) -> Page:
    name = spec.title
    exp = [("2023 — bugün", "Kıdemli Ön Yüz Geliştirici", "Pusula Teknoloji, İstanbul",
            ["Tasarım sistemi ve bileşen kütüphanesini kurup 4 ürün ekibine yaydım.",
             "Sayfa yüklenme süresini %38 kısalttım; erişilebilirlik puanını 98'e çıkardım."]),
           ("2020 — 2023", "Ön Yüz Geliştirici", "Defne Dijital, Ankara",
            ["E-ticaret sitesinin ödeme akışını yeniden yazdım; dönüşüm %12 arttı.",
             "Stajyerlere haftalık kod incelemesi ve mentorluk yaptım."]),
           ("2018 — 2020", "Web Geliştirici", "Serbest",
            ["20'den fazla küçük işletmeye hızlı ve erişilebilir web siteleri hazırladım."])]
    edu = [("2014 — 2018", "Bilgisayar Mühendisliği (Lisans)", "Ege Üniversitesi"),
           ("2010 — 2014", "Fen Lisesi", "İzmir")]
    skills = [("HTML & CSS", 5), ("JavaScript / TypeScript", 5), ("Erişilebilirlik (WCAG)", 4),
              ("Arayüz tasarımı", 4), ("Test & CI", 3), ("Takım liderliği", 4)]
    langs = [("Türkçe", "Ana dil"), ("İngilizce", "İleri (C1)"), ("Almanca", "Başlangıç (A2)")]
    exp_html = "".join(
        '<li><div class="cv-when">%s</div><h3>%s</h3><p class="cv-org">%s</p><ul>%s</ul></li>'
        % (esc(a), esc(b), esc(c), "".join("<li>%s</li>" % esc(x) for x in d)) for a, b, c, d in exp)
    edu_html = "".join('<li><div class="cv-when">%s</div><h3>%s</h3><p class="cv-org">%s</p></li>'
                       % (esc(a), esc(b), esc(c)) for a, b, c in edu)
    sk_html = "".join('<li><span>%s</span><span class="dots" role="img" aria-label="5 üzerinden %d">%s</span></li>'
                      % (esc(n), v, "".join('<i class="%s"></i>' % ("on" if k < v else "") for k in range(5)))
                      for n, v in skills)
    lg_html = "".join("<li><span>%s</span><span class=\"muted\">%s</span></li>" % (esc(a), esc(b)) for a, b in langs)
    projects = items_or(spec, ["Açık kaynak erişilebilirlik denetleyicisi", "Belediye ulaşım haritası",
                               "Yerel üretici pazar yeri"], 6)
    pr_html = "".join("<li>%s</li>" % esc(p) for p in projects)
    body = (
        '<div class="wrap cv-wrap"><div class="cv-actions no-print"><button class="btn" type="button" id="cvPrint">'
        "Yazdır / PDF kaydet</button></div>"
        '<article class="cv card">'
        '<header class="cv-head"><div><h1>%s</h1><p class="cv-role">%s</p></div>'
        '<ul class="cv-contact"><li>✉ %s</li><li>☎ +90 555 000 00 00</li><li>⌂ İstanbul</li>'
        "<li>◎ example.com</li></ul></header>"
        '<div class="cv-grid"><aside>'
        '<section><h2>Yetenekler</h2><ul class="cv-skills">%s</ul></section>'
        '<section><h2>Diller</h2><ul class="cv-langs">%s</ul></section>'
        '<section><h2>Sertifikalar</h2><ul class="plain"><li>Web Erişilebilirliği Uzmanlığı</li>'
        "<li>Scrum Product Owner</li></ul></section>"
        '<section><h2>İlgi alanları</h2><p class="muted">Fotoğrafçılık, dağ yürüyüşü, açık kaynak, kahve.</p></section>'
        "</aside><div>"
        '<section><h2>Profil</h2><p>Altı yılı aşkın deneyime sahip, kullanıcı odaklı bir ön yüz geliştiriciyim. '
        "Hızlı, erişilebilir ve bakımı kolay arayüzler kurar; tasarım ile mühendislik arasında köprü olurum.</p></section>"
        '<section><h2>Deneyim</h2><ol class="cv-tl">%s</ol></section>'
        '<section><h2>Eğitim</h2><ol class="cv-tl">%s</ol></section>'
        '<section><h2>Projeler</h2><ul class="plain cv-proj">%s</ul></section>'
        "</div></div></article></div>"
        % (esc(name), esc(spec.subtitle), esc(EMAIL), sk_html, lg_html, exp_html, edu_html, pr_html))
    css = r"""
.cv-wrap{padding:clamp(1.5rem,5vw,3rem) 0}
.cv-actions{display:flex;justify-content:flex-end;margin-bottom:1rem}
.cv{padding:clamp(1.4rem,4vw,2.8rem)}
.cv-head{display:flex;flex-wrap:wrap;justify-content:space-between;gap:1rem 2rem;border-bottom:3px solid var(--accent);padding-bottom:1.2rem;margin-bottom:1.6rem}
.cv-head h1{font-size:clamp(1.9rem,5vw,2.8rem);margin:0}
.cv-role{color:var(--accent-text);font-weight:700;font-size:1.15rem;margin:.3rem 0 0}
.cv-contact{list-style:none;padding:0;margin:0;display:grid;gap:.25rem;color:var(--muted);font-size:.95rem}
.cv-grid{display:grid;gap:2rem}
@media (min-width:820px){.cv-grid{grid-template-columns:260px 1fr}}
.cv h2{font-size:.95rem;text-transform:uppercase;letter-spacing:.12em;color:var(--accent-text);margin:0 0 .8rem}
.cv section{margin-bottom:1.8rem}
.cv-skills,.cv-langs,.plain{list-style:none;padding:0;margin:0;display:grid;gap:.55rem}
.cv-skills li,.cv-langs li{display:flex;justify-content:space-between;gap:.8rem;align-items:center}
.dots{display:inline-flex;gap:4px;flex:none}
.dots i{width:10px;height:10px;border-radius:50%;background:var(--surface-2);border:1px solid var(--border)}
.dots i.on{background:var(--accent);border-color:transparent}
.cv-tl{list-style:none;padding:0;margin:0;display:grid;gap:1.2rem}
.cv-tl>li{border-left:2px solid var(--border);padding-left:1rem}
.cv-tl h3{margin:.1rem 0}
.cv-when{font-size:.85rem;font-weight:700;color:var(--muted)}
.cv-org{color:var(--muted);margin:0 0 .4rem}
.cv-tl ul{margin:.3rem 0 0;padding-left:1.1rem}
.cv-proj li::before{content:"▸ ";color:var(--accent-text)}
@media print{.cv{box-shadow:none;border:0;padding:0}.cv-wrap{padding:0;width:100%}.cv-head{border-color:#333}.cv h2,.cv-role{color:#000}}
"""
    js_code = r"""(function(){var b=NX.$("#cvPrint");if(b)b.addEventListener("click",function(){window.print()})})();"""
    return Page(body=body, css=css, js=js_code)


# ---------------------------------------------------------------- blog

_POSTS = [
    ("Temiz kodun yedi küçük alışkanlığı", "Yazılım", "Okunabilir kod büyük kararlarla değil, her gün tekrarlanan küçük alışkanlıklarla yazılır.",
     ["İsimlendirme, kodun en çok okunan belgesidir. Değişkene verdiğin ad, yorumdan daha uzun yaşar.",
      "Fonksiyonlarını tek bir işe odakla. Bir fonksiyonu anlatırken 've' bağlacını kullanıyorsan, muhtemelen iki fonksiyon yazman gerekiyor.",
      "Testleri sonradan değil, kodla birlikte yaz. Testler, gelecekteki sana bırakılmış nazik notlardır."]),
    ("Erişilebilirlik bir özellik değil, temeldir", "Tasarım", "Ekran okuyucudan klavye kullanıcısına kadar herkes için tasarlamanın pratik yolları.",
     ["Her etkileşimli öğe klavyeyle erişilebilir olmalı. Fareni bir günlüğüne çekmeceye koy ve siteni öyle dene.",
      "Renk kontrastı yalnızca görme engelliler için değil; güneş altında telefona bakan herkes için önemlidir.",
      "Form alanlarının etiketleri, yer tutucu metinlerden daha değerlidir."]),
    ("Pomodoro ile derin çalışma", "Üretkenlik", "Yirmi beş dakikalık bloklarla dikkat dağınıklığını nasıl yendim?",
     ["Bildirimleri kapatmak ilk ve en etkili adımdı.",
      "Her bloktan önce tek cümlelik bir hedef yazmak, odaklanmayı kolaylaştırdı.",
      "Molalarda ekrandan uzaklaşmak, ikinci yarıyı çok daha verimli kıldı."]),
    ("CSS Grid ile duyarlı düzenler", "Yazılım", "Medya sorgusu yazmadan kendini ekran boyuna uyduran ızgaralar.",
     ["auto-fit ve minmax ikilisi, çoğu kart düzeninde medya sorgularını gereksiz kılar.",
      "clamp() ile yazı boyutlarını akışkan yapabilir, küçük ekranlarda taşmayı önleyebilirsin.",
      "Düzeni önce mobil için kur, sonra genişlet."]),
    ("Kahve demlemenin bilimi", "Yaşam", "Su sıcaklığı, öğütme boyutu ve sabır: mükemmel fincanın formülü.",
     ["Su 92–96 °C arasında olmalı; kaynar su kahveyi yakar.",
      "Öğütme boyutu demleme süresine göre seçilir: uzun demleme için iri, espresso için ince.",
      "Taze kavrulmuş çekirdek, en pahalı makineden daha büyük fark yaratır."]),
]


def build_blog(spec: Any) -> Page:
    posts = []
    days = ["3 Aralık", "21 Kasım", "8 Kasım", "27 Ekim", "12 Ekim", "29 Eylül", "15 Eylül", "2 Eylül"]
    source = list(_POSTS)
    if spec.items:
        cats = ["Yazılım", "Tasarım", "Yaşam"]
        source = [(it, cats[i % 3], "%s üzerine düşüncelerim, deneyimlerim ve öğrendiklerim." % it,
                   ["Bu yazının içeriğini kendi metninle değiştir. Başlık, etiket ve okuma süresi hazır.",
                    "Kısa paragraflar ve somut örnekler okuru yazının sonuna kadar taşır.",
                    "Son paragrafta okura bir soru bırakmak, yorumları artırır."]) for i, it in enumerate(spec.items[:8])]
    for i, (t, cat, ex, paras) in enumerate(source):
        posts.append({"t": t, "c": cat, "e": ex, "p": paras, "d": days[i % len(days)], "h": (seed_of(spec) + i * 67) % 360})
    tags = sorted({p["c"] for p in posts})
    chips = '<button class="chip" type="button" data-tag="" aria-pressed="true">Tümü</button>' + "".join(
        '<button class="chip" type="button" data-tag="%s" aria-pressed="false">%s</button>' % (esc(t), esc(t)) for t in tags)
    body = (
        '<section class="blog-hero"><div class="wrap"><span class="badge">✎ Blog</span><h1>%s</h1>'
        '<p class="lead">%s</p><div class="search"><label for="q" class="sr-only">Yazılarda ara</label>'
        '<input id="q" type="search" placeholder="Yazılarda ara…" autocomplete="off"></div></div></section>'
        '<div class="wrap blog-layout"><div id="yazilar">'
        '<div class="chips" role="group" aria-label="Etiketler">%s</div>'
        '<p class="muted" id="count" aria-live="polite"></p><div class="posts" id="posts"></div>'
        '<article class="card reader" id="reader" hidden tabindex="-1" aria-live="polite"></article></div>'
        '<aside class="side"><div class="card"><div class="author"><span class="av" aria-hidden="true">%s</span>'
        "<div><b>Yazar hakkında</b><p class=\"muted\">Yazılım, tasarım ve iyi kahve üzerine yazıyorum.</p></div></div></div>"
        '<div class="card" id="bulten"><h3>Bülten</h3><p class="muted">Yeni yazılar e-postana gelsin.</p>'
        '<form id="nl" novalidate><label for="nlm">E-posta</label><input id="nlm" type="email" autocomplete="email">'
        '<p class="err" id="nle" aria-live="polite"></p><button class="btn btn-sm" type="submit">Abone ol</button></form>'
        '<p id="nlok" hidden role="status" class="ok-text">Teşekkürler! (Örnek sayfa: adres gönderilmedi.)</p></div>'
        "</aside></div>"
        % (esc(spec.title), esc(spec.subtitle), chips, esc(tr_upper(spec.title[:1] or "B"))))
    css = r"""
.blog-hero{padding:clamp(2.5rem,7vw,4.5rem) 0 1.5rem}
.blog-hero h1{margin:.7rem 0 .4rem}
.search{max-width:520px;margin-top:1.2rem}
.blog-layout{display:grid;gap:2rem;padding-bottom:3rem}
@media (min-width:960px){.blog-layout{grid-template-columns:1fr 300px}}
.posts{display:grid;gap:1.2rem;grid-template-columns:repeat(auto-fill,minmax(min(100%,280px),1fr));margin-top:.6rem}
.post{display:flex;flex-direction:column;padding:0;overflow:hidden}
.post .cover{height:130px;background:linear-gradient(135deg,hsl(var(--h) 70% 55%),hsl(calc(var(--h) + 60) 75% 45%));display:flex;align-items:flex-end;padding:.8rem}
.post .cover span{background:rgba(0,0,0,.35);color:#fff;font-size:.8rem;font-weight:700;padding:.15rem .6rem;border-radius:999px}
.post .pb{padding:1.1rem 1.2rem 1.3rem;display:flex;flex-direction:column;gap:.4rem;flex:1}
.post h2{font-size:1.2rem;margin:0}
.post .meta{font-size:.85rem;color:var(--muted)}
.post p{margin:0;color:var(--muted)}
.post .btn{margin-top:auto;align-self:flex-start}
.reader h1{font-size:clamp(1.6rem,4vw,2.4rem)}
.reader p{font-size:1.08rem;max-width:68ch}
.side{display:grid;gap:1.2rem;align-content:start}
.author{display:flex;gap:.9rem;align-items:center}
.author p{margin:.2rem 0 0}
.av{flex:none;width:52px;height:52px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;font-weight:900;font-size:1.3rem}
.ok-text{color:var(--success);font-weight:700}
"""
    js_code = r"""
(function(){
var POSTS=__POSTS__,tag="",q="";
var list=NX.$("#posts"),reader=NX.$("#reader"),count=NX.$("#count");
function mins(p){var w=(p.e+" "+p.p.join(" ")).split(/\s+/).length;return Math.max(1,Math.round(w/180))}
function render(){list.textContent="";var n=0;POSTS.forEach(function(p,i){var hay=(p.t+" "+p.e+" "+p.c).toLocaleLowerCase("tr-TR");if(tag&&p.c!==tag)return;if(q&&hay.indexOf(q)<0)return;n++;
var a=NX.el("article",{"class":"card post"});var cv=NX.el("div",{"class":"cover","aria-hidden":"true"});cv.style.setProperty("--h",p.h);cv.appendChild(NX.el("span",null,p.c));a.appendChild(cv);
var b=NX.el("div",{"class":"pb"});b.appendChild(NX.el("p",{"class":"meta"},p.d+" · "+mins(p)+" dk okuma"));b.appendChild(NX.el("h2",null,p.t));b.appendChild(NX.el("p",null,p.e));
var btn=NX.el("button",{"class":"btn btn-sm btn-ghost",type:"button"},"Devamını oku");btn.addEventListener("click",function(){open(i)});b.appendChild(btn);a.appendChild(b);list.appendChild(a)});
count.textContent=n?n+" yazı":"Aramanla eşleşen yazı yok. Başka bir kelime dene."}
function open(i){var p=POSTS[i];reader.textContent="";var back=NX.el("button",{"class":"btn btn-sm btn-ghost",type:"button"},"← Tüm yazılar");back.addEventListener("click",close);reader.appendChild(back);
reader.appendChild(NX.el("p",{"class":"meta muted"},p.d+" · "+p.c+" · "+mins(p)+" dk okuma"));reader.appendChild(NX.el("h1",null,p.t));reader.appendChild(NX.el("p",{"class":"lead"},p.e));p.p.forEach(function(x){reader.appendChild(NX.el("p",null,x))});
list.hidden=true;count.hidden=true;reader.hidden=false;reader.focus();window.scrollTo({top:reader.getBoundingClientRect().top+window.scrollY-90,behavior:NX.reduced?"auto":"smooth"})}
function close(){reader.hidden=true;list.hidden=false;count.hidden=false;var f=list.querySelector("button");if(f)f.focus()}
NX.$$(".chip[data-tag]").forEach(function(c,_,all){c.addEventListener("click",function(){tag=c.getAttribute("data-tag");all.forEach(function(x){x.setAttribute("aria-pressed",String(x===c))});close();render()})});
NX.$("#q").addEventListener("input",function(e){q=e.target.value.trim().toLocaleLowerCase("tr-TR");close();render()});
document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!reader.hidden)close()});
var nl=NX.$("#nl");nl.addEventListener("submit",function(e){e.preventDefault();var m=NX.$("#nlm");if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(m.value.trim())){m.setAttribute("aria-invalid","true");NX.$("#nle").textContent="Geçerli bir e-posta yazın.";m.focus();return}nl.hidden=true;NX.$("#nlok").hidden=false});
render();
})();
""".replace("__POSTS__", js(posts))
    return Page(body=body, css=css, js=js_code, nav=[("#yazilar", "Yazılar"), ("#bulten", "Bülten")])
