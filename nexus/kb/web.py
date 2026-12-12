"""nexus/kb/web.py — web geliştirme bilgi kartları.

HTML/CSS, HTTP, web güvenliği, ön yüz ve arka uç çatıları, yayınlama ve performans.
Saf veri: hiçbir nexus modülünü import etmez.
"""

from __future__ import annotations

import textwrap
from typing import List, Sequence, Tuple

Card = Tuple[str, str, Tuple[str, ...], str]


def _card(topic: str, title: str, keys: Sequence[str], body: str) -> Card:
    """Girintiyi temizleyip kart tuple'ı üretir."""
    return (topic, title, tuple(keys), textwrap.dedent(body).strip())


CARDS: List[Card] = [
    # ------------------------------------------------------------ temel: HTML / CSS / DOM
    _card(
        "html", "HTML",
        ("html", "html5", "html etiketleri", "html etiketi", "html sayfasi",
         "html iskeleti", "hypertext markup language"),
        """
        **HTML** (HyperText Markup Language) web sayfasının iskeletini ve anlamını tanımlayan işaretleme dilidir; bir programlama dili değildir. Tim Berners-Lee 1991'de CERN'de tanıttı. HTML5 ile başlayan modern sürüm bugün WHATWG'nin sürekli güncellenen HTML Living Standard belgesiyle yürür.

        **Nasıl çalışır:** Tarayıcı etiketleri okuyup DOM ağacını kurar. Görünüm CSS'e, davranış JavaScript'e bırakılır. Sitenin ana sayfası genelde `index.html` adını taşır.

        - Anlamsal etiket kullan: `header`, `nav`, `main`, `article`, `section`, `footer`.
        - Görsele `alt`, form alanına `label` ver; `<html lang="tr">` ekle.
        - **Tuzak:** `<meta charset="utf-8">` unutulursa Türkçe karakterler bozulabilir.

        ```html
        <!DOCTYPE html>
        <html lang="tr">
        <head><meta charset="utf-8"><title>Merhaba</title></head>
        <body>
          <main><h1>Merhaba dünya</h1><p>İlk sayfam.</p></main>
        </body>
        </html>
        ```
        """,
    ),
    _card(
        "css", "CSS",
        ("css", "css3", "cascading style sheets", "css secici", "css selector",
         "stil dosyasi", "kutu modeli", "box model"),
        """
        **CSS** (Cascading Style Sheets) HTML öğelerinin görünümünü belirler: renk, yazı, boşluk, yerleşim, animasyon. Håkon Wium Lie 1994'te önerdi; CSS1 1996'da W3C önerisi oldu. Bugün tek bir "CSS3" yok, ayrı ayrı gelişen modüller var.

        **Nasıl çalışır:** seçici + bildirimler: `p { color: navy; }`. Çakışan kurallarda cascade karar verir: önce `!important`, sonra özgüllük (inline stil > id > sınıf/öznitelik > etiket), eşitlikte sonra yazılan kazanır. Renk ve yazı tipi gibi özellikler çocuklara kalıtımla geçer.

        - **Kutu modeli:** içerik + padding + border + margin. `box-sizing: border-box` genişliği öngörülebilir yapar.
        - Birimler: `px`, `rem` (kök yazı boyutu), `%`, `vw`/`vh`.
        - Yerleşim için Flexbox (tek eksen) ve Grid (iki eksen) kullan; `float` artık yerleşim aracı değildir.

        **Tuzak:** her sorunu `!important` ile çözmek özgüllük savaşına yol açar; sınıf tabanlı, sade seçiciler yaz.
        """,
    ),
    _card(
        "flexbox", "Flexbox (esnek kutu)",
        ("flexbox", "flex box", "display flex", "esnek kutu", "justify content",
         "align items", "flex yerlesimi"),
        """
        **Flexbox**, öğeleri tek eksende (satır ya da sütun) dizmek ve hizalamak için kullanılan CSS yerleşim modelidir. Kapsayıcıya `display: flex` verilince doğrudan çocukları flex öğesi olur.

        **Nasıl çalışır:**
        - `flex-direction` ana ekseni seçer: `row` (varsayılan) veya `column`.
        - `justify-content` ana eksende, `align-items` çapraz eksende hizalar.
        - `flex-wrap: wrap` sığmayan öğeleri alt satıra indirir; `gap` aralık bırakır.
        - `flex: 1` öğenin kalan boşluğu paylaşmasını sağlar (`flex-grow: 1; flex-shrink: 1; flex-basis: 0%`).

        **Ne zaman:** menü, araç çubuğu, kart içi hizalama, ortalama. İki boyutlu sayfa ızgarası için CSS Grid daha uygundur.

        **Tuzak:** `flex-direction: column` olunca eksenler yer değiştirir, `justify-content` artık dikeyde çalışır. Uzun metin kutudan taşıyorsa öğeye `min-width: 0` ver.

        ```css
        .kutu { display: flex; justify-content: center; align-items: center; gap: 1rem; }
        ```
        """,
    ),
    _card(
        "css grid", "CSS Grid",
        ("css grid", "grid layout", "display grid", "izgara duzeni", "grid template",
         "grid yerlesimi"),
        """
        **CSS Grid**, satırları ve sütunları birlikte yöneten iki boyutlu yerleşim sistemidir. Kapsayıcıya `display: grid` verilir, iz (track) boyutları tanımlanır, öğeler hücrelere yerleşir.

        **Temel parçalar:**
        - `grid-template-columns: 200px 1fr 1fr;` — `fr` kalan boşluktan alınan paydır.
        - `repeat(3, 1fr)`, `minmax(200px, 1fr)` ve `gap` ile düzenli ızgara.
        - `grid-template-areas` ile alanlara ad verilir (`header`, `sidebar`, `main`) ve sayfa iskeleti kurulur.
        - `grid-column: 1 / 3` bir öğeyi iki sütuna yayar.

        **Ne zaman:** sayfa iskeleti, galeri, panolar. Tek sıra hizalamada Flexbox daha basittir; ikisi çoğu zaman birlikte kullanılır.

        **İpucu:** medya sorgusu olmadan duyarlı kart ızgarası:
        ```css
        .galeri { display: grid; gap: 16px;
          grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
        ```
        `auto-fill` boş izleri korur, `auto-fit` onları daraltır; öğe az olduğunda fark görünür.
        """,
    ),
    _card(
        "responsive tasarim", "Duyarlı (responsive) tasarım",
        ("responsive", "responsive tasarim", "duyarli tasarim", "mobil uyumlu",
         "media query", "medya sorgusu", "mobile first", "viewport meta"),
        """
        **Duyarlı tasarım**, aynı sayfanın telefon, tablet ve masaüstünde düzgün görünmesidir. Terimi Ethan Marcotte 2010'da ortaya attı: esnek ızgara + esnek görseller + medya sorguları.

        **Nasıl yapılır:**
        - `<head>` içine `<meta name="viewport" content="width=device-width, initial-scale=1">` koy; yoksa telefon sayfayı küçültülmüş masaüstü gibi gösterir.
        - **Mobile-first:** temel stili dar ekrana yaz, genişledikçe `@media (min-width: 768px) { ... }` ile ekle.
        - Sabit `px` genişlik yerine `%`, `fr`, `rem`, `minmax()`, `clamp()` kullan.
        - Görseller: `img { max-width: 100%; height: auto; }`; farklı çözünürlükler için `srcset` ya da `<picture>`.
        - Bileşen kendi kapsayıcısının genişliğine uyacaksa container query (`@container`) kullan.

        **Tuzak:** dokunmatik hedefleri küçük bırakmak ve yalnız masaüstü tarayıcıyı daraltarak test etmek; gerçek telefonda ya da geliştirici araçlarının cihaz modunda dene.
        """,
    ),
    _card(
        "dom", "DOM (Document Object Model)",
        ("dom", "document object model", "dom agaci", "dom manipulasyonu",
         "queryselector", "getelementbyid", "dom dugumu"),
        """
        **DOM**, tarayıcının HTML'den kurduğu ve JavaScript'in okuyup değiştirebildiği nesne ağacıdır. Her etiket, metin ve yorum bir düğüm (node) olur; ağacın kökü `document` nesnesidir.

        **Temel işlemler:**
        - Bulma: `document.querySelector(".kart")`, `document.getElementById("menu")`.
        - Değiştirme: `el.textContent`, `el.classList.add("aktif")`, `el.setAttribute(...)`.
        - Ekleme/silme: `document.createElement("li")`, `liste.append(li)`, `el.remove()`.
        - Olay: `btn.addEventListener("click", fn)`. Olaylar hedeften yukarı doğru kabarcıklanır (bubbling); bu yüzden her öğeye ayrı dinleyici bağlamak yerine üst öğeye tek dinleyici bağlamak (event delegation) verimlidir.

        **Performans:** döngüde tek tek eklemek yerine `DocumentFragment` ile toplu ekle; bir şey yazdıktan hemen sonra `offsetHeight` gibi ölçüleri okumak zorunlu yeniden yerleşime (reflow) yol açar.

        **Tuzak:** kullanıcı girdisini `innerHTML` ile basmak XSS açığıdır; düz metin için `textContent` kullan.
        """,
    ),
    # ------------------------------------------------------------ HTTP
    _card(
        "http", "HTTP",
        ("http", "http protokolu", "hypertext transfer protocol", "http istegi",
         "istek yanit dongusu", "http2", "http3"),
        """
        **HTTP**, istemci (tarayıcı, uygulama) ile sunucu arasındaki istek–yanıt protokolüdür. Metin tabanlı başlıklarla çalışır ve durumsuzdur (stateless): her istek kendi başına değerlendirilir, oturum bilgisi çerez veya token ile taşınır.

        **Yapı:** istek = metot + yol + başlıklar + (isteğe bağlı) gövde; yanıt = durum kodu + başlıklar + gövde (aşağıda üstte istek, altta yanıt).
        ```http
        GET /index.html HTTP/1.1
        Host: example.com
        Accept: text/html

        HTTP/1.1 200 OK
        Content-Type: text/html; charset=utf-8
        ```
        **Sürümler:** HTTP/1.1 (1997, kalıcı bağlantı), HTTP/2 (2015, ikili çerçeveler, tek bağlantıda çoğullama, başlık sıkıştırma), HTTP/3 (2022, UDP üzerinde çalışan QUIC). Varsayılan portlar: 80 (HTTP) ve 443 (HTTPS).

        **Tuzak:** düz HTTP şifresizdir; parola ve token yalnız HTTPS üzerinden gönderilmeli.
        """,
    ),
    _card(
        "http metotlari", "HTTP metotları (GET, POST, PUT, PATCH, DELETE)",
        ("http metotlari", "http metodlari", "http methods", "get ve post",
         "get vs post", "get post", "post ve get", "put ve patch"),
        """
        HTTP metodu, isteğin ne yapmak istediğini söyler. REST tasarımında kaynak URL'de, eylem metotta durur.

        | Metot | Amaç | Güvenli | İdempotent |
        |---|---|---|---|
        | GET | okuma | evet | evet |
        | POST | oluşturma / işlem | hayır | hayır |
        | PUT | tamamen değiştirme | hayır | evet |
        | PATCH | kısmi güncelleme | hayır | şart değil |
        | DELETE | silme | hayır | evet |

        **Güvenli** = sunucu durumunu değiştirmez; **idempotent** = aynı isteği tekrarlamak sonucu değiştirmez, ağ hatasında güvenle yeniden denenebilir. `HEAD` yalnız başlıkları, `OPTIONS` izinli metotları döndürür (CORS ön kontrolü bunu kullanır).

        **Örnek:** `GET /kullanicilar`, `POST /kullanicilar`, `PATCH /kullanicilar/42`, `DELETE /kullanicilar/42`.

        **Tuzak:** durumu değiştiren işlemi GET ile yapma (tarayıcı ön yüklemesi ve botlar tetikleyebilir); hassas veriyi sorgu dizgesine koyma, sunucu kayıtlarına düşer.
        """,
    ),
    _card(
        "http durum kodu siniflari", "HTTP durum kodları",
        ("http durum kodlari", "http status code", "http status codes", "durum kodlari",
         "status code", "http kodlari", "http yanit kodlari"),
        """
        HTTP yanıtının ilk satırındaki üç haneli sayı isteğin sonucunu söyler; ilk hane sınıfı belirler.

        | Sınıf | Anlam | Sık görülenler |
        |---|---|---|
        | 1xx | bilgi | 101 Switching Protocols (WebSocket) |
        | 2xx | başarı | 200 OK, 201 Created, 204 No Content |
        | 3xx | yönlendirme | 301 kalıcı, 302/307 geçici, 304 Not Modified |
        | 4xx | istemci hatası | 400, 401, 403, 404, 409, 422, 429 |
        | 5xx | sunucu hatası | 500, 502, 503, 504 |

        **Sık karıştırılanlar:** 401 = kimlik doğrulanmamış (giriş yap), 403 = kim olduğun belli ama yetkin yok; 502 = ağ geçidi ya da ters vekil arkadaki sunucudan geçersiz yanıt aldı, 504 = yanıt zamanında gelmedi; 429 = çok fazla istek (hız sınırı).

        **API tasarımında:** hatayı 200 + `{"error": ...}` ile döndürme; doğru kodu açıklayıcı bir JSON gövdesiyle birlikte ver. Tek bir kodun ayrıntısı için "404 ne demek" gibi sorabilirsin.
        """,
    ),
    _card(
        "https tls", "HTTPS ve TLS",
        ("https", "tls", "ssl", "ssl tls", "tls handshake", "ssl sertifikasi",
         "tls sertifikasi", "hsts"),
        """
        **HTTPS**, HTTP'nin TLS ile şifrelenmiş hâlidir (port 443). TLS üç şey sağlar: **gizlilik** (araya giren okuyamaz), **bütünlük** (değiştiremez) ve **kimlik doğrulama** (sunucu sertifikası güvenilir bir sertifika otoritesince imzalanmıştır).

        **El sıkışma, kısaca:** istemci desteklediği şifre takımlarını gönderir → sunucu sertifikasını yollar → iki taraf (EC)DHE ile ortak anahtar türetir → veri AES-GCM veya ChaCha20-Poly1305 gibi simetrik bir şifreyle akar. TLS 1.3 (2018) el sıkışmayı tek gidiş-dönüşe indirdi.

        - **SSL** eski addır; SSL 2/3 ile TLS 1.0/1.1 artık kullanılmamalıdır.
        - Ücretsiz sertifika: Let's Encrypt (ACME ile otomatik yenileme).
        - `Strict-Transport-Security` (HSTS) başlığı tarayıcıyı hep HTTPS kullanmaya zorlar.

        **Tuzaklar:** HTTPS sayfada HTTP kaynak yüklemek (mixed content) engellenir; süresi dolan sertifika siteyi kullanılamaz yapar; kodda sertifika doğrulamasını kapatmak (`verify=False`) ortadaki adam saldırısına kapı açar.
        """,
    ),
    _card(
        "cerez oturum", "Çerez (cookie) ve oturum (session)",
        ("cookie", "cookies", "web cerezi", "tarayici cerezi", "cerez politikasi",
         "session", "oturum yonetimi", "samesite"),
        """
        **Çerez**, sunucunun `Set-Cookie` başlığıyla tarayıcıya bıraktığı küçük ad=değer verisidir; tarayıcı onu aynı siteye giden sonraki isteklerde `Cookie` başlığıyla geri yollar. HTTP durumsuz olduğu için giriş, sepet, dil tercihi gibi bilgiler böyle taşınır.

        **Oturum (session):** kullanıcı verisi sunucu tarafında (bellek, Redis, veritabanı) tutulur; çerezde yalnız rastgele bir oturum kimliği durur.
        ```http
        Set-Cookie: sid=8f3a; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=3600
        ```
        - `HttpOnly`: JavaScript okuyamaz, XSS ile çalınmayı zorlaştırır.
        - `Secure`: yalnız HTTPS'te gönderilir.
        - `SameSite=Lax/Strict`: başka siteden gelen isteklerde gönderimi kısıtlar (CSRF'e karşı); `SameSite=None` için `Secure` şarttır.
        - `Max-Age`/`Expires` yoksa tarayıcı kapanınca silinen oturum çerezi olur.

        **Tuzaklar:** çereze hassas veriyi düz yazma; girişten sonra oturum kimliğini yenile (session fixation); çerez başına yaklaşık 4 KB sınırı var. Zorunlu olmayan çerezler için kullanıcı izni gerekir (KVKK/GDPR).
        """,
    ),
    _card(
        "jwt", "JWT (JSON Web Token)",
        ("jwt", "json web token", "jwt token", "bearer token", "jwt dogrulama",
         "refresh token"),
        """
        **JWT** (RFC 7519, 2015), taraflar arasında imzalı iddialar (claim) taşıyan kompakt bir belirteçtir. Üç parça noktayla ayrılır: `başlık.yük.imza`; her parça Base64URL ile kodlanır.

        - **Başlık:** algoritma, ör. `{"alg": "HS256", "typ": "JWT"}`.
        - **Yük:** `sub` (kullanıcı), `exp` (bitiş), `iat`, `iss`, `aud` ve özel alanlar.
        - **İmza:** HS256'da ortak gizli anahtarla HMAC; RS256/ES256'da özel anahtarla imzalanır, açık anahtarla doğrulanır.

        İstemci token'ı genelde `Authorization: Bearer <token>` başlığıyla gönderir; sunucu oturum tablosu tutmadan imzayı ve `exp` süresini doğrular.

        **Dikkat:** JWT varsayılan olarak şifreli değildir, yükü herkes okuyabilir; parola gibi gizli veri koyma. Verilmiş bir token'ı iptal etmek zordur: kısa ömürlü erişim token'ı + yenileme (refresh) token'ı kullan.

        **Tuzaklar:** `alg: none` kabul etmek; algoritmayı token'ın kendisinden okumak (izinli listeyi sen ver: `jwt.decode(t, key, algorithms=["HS256"])`); token'ı XSS'e açık `localStorage`'da saklamak.
        """,
    ),
    # ------------------------------------------------------------ web güvenliği
    _card(
        "cors", "CORS (kaynaklar arası paylaşım)",
        ("cors", "cross origin", "cross origin resource sharing",
         "kokenler arasi kaynak paylasimi", "preflight", "same origin policy",
         "ayni koken politikasi"),
        """
        **CORS** (Cross-Origin Resource Sharing), tarayıcının aynı köken politikasını (same-origin policy) kontrollü biçimde gevşetme yoludur. Köken = şema + alan adı + port; `https://a.com` ile `https://api.a.com` farklı kökenlerdir.

        **Nasıl çalışır:** sayfadaki JavaScript başka bir kökene istek atınca tarayıcı yanıttaki `Access-Control-Allow-Origin` başlığına bakar; köken izinli değilse yanıtı koda vermez. Özel başlık, JSON gövde ya da PUT/DELETE gibi basit olmayan isteklerden önce `OPTIONS` ile ön kontrol (preflight) gönderilir.
        ```http
        Access-Control-Allow-Origin: https://site.com
        Access-Control-Allow-Methods: GET, POST, PUT
        Access-Control-Allow-Headers: Content-Type, Authorization
        ```
        - CORS'u **sunucu** ayarlar; istemci kodunda kapatılamaz. curl, Postman ve sunucudan sunucuya isteklerde CORS denetimi yoktur.
        - Çerezli isteklerde `Access-Control-Allow-Credentials: true` gerekir ve izinli köken `*` olamaz.
        - CORS sunucuyu korumaz: basit istekler yine sunucuya ulaşır, yalnız yanıtın okunması engellenir.
        """,
    ),
    _card(
        "xss", "XSS (siteler arası betik çalıştırma)",
        ("xss", "cross site scripting", "siteler arasi betik", "xss saldirisi",
         "xss acigi", "script enjeksiyonu"),
        """
        **XSS** (Cross-Site Scripting), saldırganın sayfaya kendi JavaScript kodunu sokup onu başka kullanıcıların tarayıcısında, sitenin yetkileriyle çalıştırmasıdır. Sonuç: oturum çalma, kullanıcı adına işlem, sahte giriş formu.

        **Türleri:**
        - **Kalıcı (stored):** zararlı içerik veritabanına kaydedilir (yorum, profil adı) ve her ziyaretçiye sunulur.
        - **Yansıtılan (reflected):** URL parametresi kaçışlanmadan sayfaya basılır.
        - **DOM tabanlı:** istemci kodu `location.hash` gibi bir veriyi `innerHTML`'e yazar.

        **Korunma:**
        1. Çıktıyı bağlama göre kaçışla (HTML, öznitelik, URL, JS). Django ve Blade şablonları, Flask'taki Jinja2 ve React JSX varsayılan olarak kaçışlar; bunu kapatma.
        2. `innerHTML`, `dangerouslySetInnerHTML`, `v-html` yerine `textContent`; HTML gerçekten gerekiyorsa DOMPurify gibi bir temizleyiciden geçir.
        3. Content-Security-Policy başlığı ve `HttpOnly` çerezlerle etkiyi sınırla.
        ```js
        yorum.textContent = girdi; // güvenli
        yorum.innerHTML = girdi;   // XSS riski
        ```
        """,
    ),
    _card(
        "csrf", "CSRF (siteler arası istek sahteciliği)",
        ("csrf", "xsrf", "cross site request forgery", "csrf token",
         "siteler arasi istek sahteciligi", "csrf saldirisi"),
        """
        **CSRF**, kullanıcı başka bir sitedeyken tarayıcısının, oturum açtığı hedef siteye istemeden kimliği doğrulanmış bir istek göndermesidir. Tarayıcı çerezleri otomatik eklediği için sunucu isteği gerçek kullanıcıdan gelmiş sanar.

        **Örnek:** kötü niyetli sayfadaki gizli bir form kendiliğinden `POST https://banka.com/havale` gönderir; kurbanın banka çerezi isteğe eklenir.

        **Korunma:**
        1. **CSRF token:** her formda sunucunun ürettiği tahmin edilemez bir değer; eşleşmeyen istek reddedilir (Django `{% csrf_token %}`, Laravel `@csrf`; Spring Security'de varsayılan olarak açık).
        2. **SameSite çerez:** `Lax` veya `Strict`, başka siteden gelen POST isteklerinde çerezi göndermez.
        3. `Origin`/`Referer` başlığını denetle; kritik işlemlerde parolayı yeniden sor.
        4. Durum değiştiren işlemi asla GET ile yapma.

        **Not:** token'ı çerez yerine `Authorization` başlığında taşıyan API'ler klasik CSRF'e açık değildir, ama o zaman token'ı XSS'ten korumak gerekir. Sitede XSS varsa CSRF önlemleri de aşılabilir.
        """,
    ),
    _card(
        "sql injection", "SQL enjeksiyonu (SQL injection)",
        ("sql injection", "sql enjeksiyonu", "sql enjeksiyon", "sqli",
         "sql injection saldirisi", "parametreli sorgu", "prepared statement"),
        """
        **SQL enjeksiyonu**, kullanıcı girdisinin SQL metnine doğrudan eklenmesi sonucu saldırganın sorguyu değiştirebilmesidir: veri sızdırma, giriş atlatma, tablo silme.

        **Çözüm: parametreli sorgu (prepared statement).** Veri SQL metninden ayrı gönderilir, asla kod olarak yorumlanmaz.
        ```python
        # YANLIŞ: ad = "' OR '1'='1" girilirse tüm kullanıcılar döner
        cur.execute("SELECT * FROM users WHERE ad = '" + ad + "'")
        # DOĞRU: parametreli sorgu
        cur.execute("SELECT * FROM users WHERE ad = ?", (ad,))
        ```
        - ORM'ler (Django ORM, SQLAlchemy, Eloquent, Entity Framework) varsayılan olarak parametre kullanır; ham SQL yazarken yine parametre ver.
        - Tablo ve sütun adları parametre olamaz: `ORDER BY` alanını izinli bir listeden seç.
        - Veritabanı kullanıcısına en az yetkiyi ver; hata mesajında SQL ayrıntısı gösterme.

        **Tuzak:** tırnakları elle kaçışlamak ya da kara liste filtresi kurmak güvenli değildir.
        """,
    ),
    _card(
        "web guvenligi owasp", "Web güvenliği ve OWASP Top 10",
        ("web guvenligi", "owasp", "owasp top 10", "web guvenlik aciklari",
         "web uygulama guvenligi", "site guvenligi"),
        """
        **OWASP** (Open Worldwide Application Security Project), web uygulama güvenliği için ücretsiz kaynaklar yayımlayan bir vakıftır. **OWASP Top 10** en kritik risk sınıflarını sıralar ve birkaç yılda bir güncellenir; 2021 listesinin ilk üçü erişim denetimi hataları, kriptografik hatalar ve enjeksiyondu (SQL, komut, XSS).

        **Temel önlemler:**
        - Her isteği sunucuda yetkilendir: kullanıcı yalnız kendi kaydına erişebilmeli (`/fatura/42` gerçekten onun mu?).
        - Girdiyi doğrula, çıktıyı kaçışla; SQL'de parametreli sorgu kullan.
        - Parolaları bcrypt veya Argon2 ile sakla; her yerde HTTPS ve güvenli çerez bayrakları.
        - Güvenlik başlıkları: `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`.
        - Bağımlılıkları güncel tut (`npm audit`, `pip-audit`); varsayılan parolaları ve hata ayıklama modunu kapat.
        - Sunucunun, kullanıcının verdiği URL'lere istek atmasını kısıtla (SSRF).
        - Önemli olayları kaydet ve izle.

        **Tuzak:** doğrulamayı yalnız istemci tarafında (JavaScript) yapmak; saldırgan isteği doğrudan sunucuya gönderir.
        """,
    ),
    # ------------------------------------------------------------ ön yüz çatıları
    _card(
        "react", "React",
        ("react", "reactjs", "react js", "react hooks", "usestate", "useeffect", "jsx"),
        """
        **React**, Meta'nın (Facebook) geliştirip 2013'te açık kaynak yaptığı, kullanıcı arayüzü kurmaya yarayan bir JavaScript kütüphanesidir. Arayüz, durumu (state) alıp görünüm döndüren bileşenlerden oluşur.

        **Nasıl çalışır:** bileşenler JSX ile yazılır. Durum değişince React bileşeni yeniden çalıştırır, yeni sanal DOM'u eskisiyle karşılaştırır (reconciliation) ve gerçek DOM'a yalnız farkı uygular. Veri yukarıdan aşağı `props` ile akar.

        - **Hook'lar** (React 16.8, 2019): `useState`, `useEffect`, `useMemo`, `useContext`.
        - Yönlendirme, veri çekme ve SSR çekirdekte yoktur; Next.js gibi çatılar ya da ek kütüphaneler kullanılır. Yeni proje için Vite veya Next.js yaygın başlangıçtır.

        ```jsx
        function Sayac() {
          const [n, setN] = useState(0);
          return <button onClick={() => setN(n + 1)}>{n}</button>;
        }
        ```
        **Tuzaklar:** durumu doğrudan değiştirmek (`dizi.push`) yerine yeni dizi/nesne ver; listelerde benzersiz `key` kullan; `useEffect` bağımlılık dizisini yanlış yazmak sonsuz döngüye veya bayat veriye yol açar.
        """,
    ),
    _card(
        "vue", "Vue.js",
        ("vue", "vuejs", "vue js", "vue 3", "composition api", "pinia", "nuxt"),
        """
        **Vue**, Evan You'nun 2014'te yayımladığı, kademeli benimsenebilen (progressive) bir JavaScript arayüz çatısıdır: tek bir sayfa parçasına da, büyük bir tek sayfa uygulamasına da eklenebilir.

        **Nasıl çalışır:** şablon + reaktif durum. Vue 3 (2020) reaktifliği `Proxy` ile izler; değişen veriye bağlı bölümler kendiliğinden güncellenir. Bileşenler genelde tek dosyadadır: `.vue` içinde `<template>`, `<script>`, `<style>`.

        - Yönergeler: `v-if`, `v-for`, `v-model` (iki yönlü bağlama), `:prop` (`v-bind`), `@click` (`v-on`).
        - **Composition API** (`ref`, `reactive`, `computed`, `<script setup>`) yeni projelerde önerilen yazımdır.
        - Ekosistem: Vue Router, Pinia (durum yönetimi), Nuxt (SSR/SSG), Vite.

        ```vue
        <script setup>
        import { ref } from "vue";
        const n = ref(0);
        </script>
        <template><button @click="n++">{{ n }}</button></template>
        ```
        **Tuzaklar:** script içinde `ref` değerine `.value` ile erişilir (şablonda gerekmez); Vue 2'nin desteği 2023 sonunda bitti, eski örnekleri Vue 3'e uyarlayarak kullan.
        """,
    ),
    _card(
        "angular", "Angular",
        ("angular", "angularjs", "angular js", "angular cli", "rxjs", "ngmodel"),
        """
        **Angular**, Google'ın geliştirdiği, TypeScript tabanlı ve "her şey dahil" bir ön yüz çatısıdır: yönlendirme, formlar, HTTP istemcisi, bağımlılık enjeksiyonu ve test araçları hazır gelir.

        **AngularJS ile aynı şey değildir:** AngularJS (1.x, 2010) JavaScript tabanlıydı ve desteği 2021 sonunda bitti; Angular (2016'dan beri, 2+ sürümleri) sıfırdan yeniden yazıldı.

        **Nasıl çalışır:**
        - Bileşen = TypeScript sınıfı + HTML şablonu + stil; `@Component` dekoratörüyle tanımlanır.
        - Bağlama: `{{ ad }}`, `[ozellik]`, `(olay)`, iki yönlü `[(ngModel)]`.
        - Servisler bağımlılık enjeksiyonuyla verilir; asenkron veri RxJS `Observable` ile akar. Yeni sürümler standalone bileşenler, `@if`/`@for` denetim akışı ve Signals getirdi.
        - CLI: `ng new uygulama`, `ng serve`, `ng generate component kart`.

        **Ne zaman:** büyük kurumsal uygulamalar, ortak yapı isteyen kalabalık ekipler. Öğrenme eğrisi React ve Vue'dan diktir.

        **Tuzak:** bileşen yok edilirken `subscribe` aboneliklerini kapatmamak bellek sızıntısı yapar; şablonda `async` pipe kullan.
        """,
    ),
    _card(
        "svelte", "Svelte ve SvelteKit",
        ("svelte", "sveltekit", "svelte kit", "svelte 5", "svelte runes"),
        """
        **Svelte**, Rich Harris'in 2016'da yayımladığı bir arayüz çatısıdır. Farkı bir derleyici olmasıdır: bileşenler derleme anında DOM'u doğrudan güncelleyen sade JavaScript'e çevrilir; çalışma anında sanal DOM yoktur, paketler küçük ve hızlıdır.

        **Svelte 5 (2024) runes sözdizimi:** `$state` (reaktif durum), `$derived` (türetilmiş değer), `$effect` (yan etki), `$props` (bileşen girdileri).
        ```html
        <script>
          let n = $state(0);
          let cift = $derived(n * 2);
        </script>
        <button onclick={() => n++}>{n} (iki katı: {cift})</button>
        ```
        **SvelteKit:** Svelte'in uygulama çatısıdır; dosya tabanlı yönlendirme, SSR, statik üretim ve sunucu uç noktaları sağlar (Next.js ve Nuxt'ın karşılığı).

        **Ne zaman:** az kodla hızlı arayüz, küçük paket boyutu, gömülü bileşenler. Ekosistemi React'ten küçüktür.

        **Tuzak:** internetteki örneklerin çoğu Svelte 4 sözdizimiyle yazılmıştır (`let n = 0`, `on:click`, `$:`); Svelte 5'te runes ve `onclick` önerilir.
        """,
    ),
    _card(
        "on yuz cerceve secimi", "React mı, Vue mu, Angular mı, Svelte mi?",
        ("react mi vue mu", "vue mu react mi", "react vs vue", "angular mi react mi",
         "react vue angular", "frontend framework", "hangi frontend", "on yuz cercevesi"),
        """
        Dördü de bileşen tabanlı modern arayüz kurar; seçim ekibe, projeye ve ekosisteme bağlıdır.

        | | React | Vue | Angular | Svelte |
        |---|---|---|---|---|
        | Tür | kütüphane | çatı | tam çatı | derleyici |
        | Dil | JS/TS + JSX | JS/TS + şablon | TypeScript | JS/TS + şablon |
        | Öğrenme (genel kanı) | orta | kolay | zor | kolay |
        | Tam yığın çatısı | Next.js | Nuxt | Angular SSR | SvelteKit |

        - **React:** en büyük ekosistem ve en çok iş ilanı; mimari kararları sen verirsin.
        - **Vue:** yumuşak öğrenme eğrisi; resmî yönlendirme ve durum kütüphaneleri.
        - **Angular:** kurallı yapı; büyük kurumsal ekipler için her şey dahil.
        - **Svelte:** en az kod ve küçük paket; ekosistem daha küçük.

        **Öneri:** yeni başlıyorsan önce sade HTML, CSS, JavaScript ve DOM'u öğren, sonra bölgendeki iş ilanlarına göre React veya Vue seç. Küçük bir sayfa için çatı şart değildir.
        """,
    ),
    _card(
        "jquery", "jQuery",
        ("jquery", "jquery kutuphanesi", "jquery ajax", "jquery selector"),
        """
        **jQuery**, John Resig'in 2006'da yayımladığı JavaScript kütüphanesidir. Tarayıcılar arası farkların büyük olduğu dönemde DOM seçme, olay bağlama, animasyon ve AJAX'ı kısa ve tek bir API'de topladı: `$(".kart").addClass("aktif")`.

        **Bugün:** modern tarayıcılar aynı işleri yerleşik API'lerle yapar, bu yüzden yeni projelerde genelde gerekmez:
        - `$(".x")` → `document.querySelectorAll(".x")`
        - `$(el).on("click", f)` → `el.addEventListener("click", f)`
        - `$(el).addClass("a")` → `el.classList.add("a")`
        - `$.ajax(...)` → `fetch(...)`

        Bootstrap 5 de jQuery bağımlılığını kaldırdı. Yine de eski sitelerde, WordPress temalarında ve eklentilerinde çok yaygındır; bakım işi yapıyorsan okuyabilmen gerekir.

        **Tuzak:** React veya Vue gibi bir çatının yönettiği DOM'u jQuery ile değiştirmek çakışmaya yol açar; ikisini aynı öğe üzerinde karıştırma.
        """,
    ),
    # ------------------------------------------------------------ arka uç çatıları
    _card(
        "nodejs express", "Node.js ve Express",
        ("node js", "nodejs", "node", "express js", "expressjs", "node express",
         "express framework"),
        """
        **Node.js**, JavaScript'i tarayıcı dışında (sunucu, komut satırı araçları) çalıştıran ortamdır; Ryan Dahl 2009'da V8 motoru üzerine kurdu. Tek iş parçacıklı olay döngüsü ve engellemeyen G/Ç (libuv) sayesinde çok sayıda eşzamanlı bağlantıyı az kaynakla taşır. Paketler **npm** ile kurulur.

        **Express**, Node için en yaygın ve minimal web çatısıdır: yönlendirme + ara katman (middleware) zinciri.
        ```js
        const express = require("express");
        const app = express();
        app.use(express.json());
        app.get("/api/selam", (req, res) => res.json({ mesaj: "Merhaba" }));
        app.listen(3000, () => console.log("http://localhost:3000"));
        ```
        **Ne zaman:** JSON API'leri, gerçek zamanlı uygulamalar (WebSocket), ön yüzle aynı dili kullanmak. Alternatifler: Fastify, NestJS; Deno ve Bun da birer JavaScript çalışma ortamıdır.

        **Tuzaklar:** CPU'yu uzun süre meşgul eden iş olay döngüsünü kilitler, `worker_threads` kullan. Express 4'te `async` işleyicideki hata `next(err)` ile iletilmezse istek yanıtsız kalır (Express 5 reddedilen promise'leri kendisi yakalar). `require` (CommonJS) ile `import` (ESM, `"type": "module"`) karışıklığına dikkat et.
        """,
    ),
    _card(
        "nextjs", "Next.js",
        ("next js", "nextjs", "next framework", "app router", "pages router",
         "react framework"),
        """
        **Next.js**, Vercel'in (o zamanki adıyla ZEIT) 2016'da çıkardığı, React üzerine kurulu tam yığın (full-stack) çatıdır. React arayüzü verir; Next.js yönlendirme, sunucu tarafı işleme ve derleme düzenini ekler.

        **Özellikler:**
        - Dosya tabanlı yönlendirme: `app/blog/page.tsx` dosyası `/blog` adresi olur.
        - Sayfa başına işleme seçimi: SSR (her istekte), SSG (derlemede), ISR (belirli aralıklarla yeniden üretim) ve istemci tarafı.
        - **App Router** (Next 13 ve sonrası): React Server Components varsayılandır; eski **Pages Router** hâlâ desteklenir.
        - Route Handler'lar (API uçları), görsel optimizasyonu (`next/image`), `next/link`.
        - Komutlar: `npx create-next-app@latest`, `npm run dev`, `next build` ve `next start`.

        **Ne zaman:** SEO'nun önemli olduğu içerik siteleri, e-ticaret, hem ön yüz hem hafif API gereken projeler.

        **Tuzaklar:** `useState`/`useEffect` kullanan bileşenin başına `"use client"` yazılmalı; sunucuda `window` yoktur; tarayıcıya açılacak ortam değişkenleri `NEXT_PUBLIC_` ile başlamalı, diğerleri yalnız sunucuda kalır.
        """,
    ),
    _card(
        "django", "Django",
        ("django", "python django", "django orm", "django rest framework", "drf",
         "django admin"),
        """
        **Django**, Python'un "piller dahil" web çatısıdır; 2005'te açık kaynak oldu. ORM, şablon motoru, yönetim paneli, kimlik doğrulama, formlar, göçler (migration) ve güvenlik önlemleri (CSRF koruması, şablonda otomatik kaçış, parametreli SQL) hazır gelir.

        **Yapı (MTV):** Model veritabanı tablosudur, Template HTML'dir, View isteği işleyen fonksiyon ya da sınıftır; `urls.py` adresleri view'lara bağlar.
        ```bash
        django-admin startproject site
        cd site && python manage.py startapp blog
        python manage.py makemigrations && python manage.py migrate
        python manage.py createsuperuser
        python manage.py runserver
        ```
        API için genelde **Django REST Framework** (DRF) eklenir.

        **Ne zaman:** içerik siteleri, yönetim paneli gereken iş uygulamaları, hızlı ve güvenli MVP. Çok küçük servislerde Flask veya FastAPI daha hafiftir.

        **Tuzaklar:** döngüde ilişkili nesneye erişmek N+1 sorgu üretir, `select_related` / `prefetch_related` kullan; üretimde `DEBUG = True` bırakmak, `SECRET_KEY`'i depoya koymak, `ALLOWED_HOSTS`'u boş geçmek.
        """,
    ),
    _card(
        "flask", "Flask",
        ("flask", "python flask", "flask framework", "django ile flask",
         "flask ile django", "django vs flask", "flask vs django"),
        """
        **Flask**, Armin Ronacher'in 2010'da yayımladığı Python mikro web çatısıdır. Çekirdeği küçüktür: yönlendirme, istek/yanıt (Werkzeug, WSGI) ve Jinja2 şablonları. Veritabanı, form, giriş gibi parçalar eklentiyle gelir (Flask-SQLAlchemy, Flask-Login, Flask-WTF).
        ```python
        from flask import Flask, jsonify
        app = Flask(__name__)

        @app.get("/api/selam")
        def selam():
            return jsonify(mesaj="Merhaba")
        # çalıştır: flask --app app run --debug
        ```
        **Django ile farkı:** Django çoğu şeyi hazır ve kurallı verir (yönetim paneli, ORM, kimlik doğrulama); Flask serbesttir, parçaları sen seçersin. Küçük API'ler, prototipler ve öğrenme için Flask; büyük, veri ağırlıklı sitelerde Django işi hızlandırır. Tip doğrulamalı asenkron API için FastAPI da düşünülebilir.

        **Tuzaklar:** geliştirme sunucusu ve `debug` modu üretim için değildir (hata ayıklayıcı uzaktan kod çalıştırmaya izin verir); üretimde Gunicorn (Linux) ya da Waitress (Windows) kullan. `SECRET_KEY` tanımlanmazsa oturumlar çalışmaz.
        """,
    ),
    _card(
        "fastapi", "FastAPI",
        ("fastapi", "fast api", "python fastapi", "pydantic", "uvicorn",
         "fastapi vs flask"),
        """
        **FastAPI**, Sebastián Ramírez'in 2018'de yayımladığı, Python tip ipuçlarına dayanan modern bir API çatısıdır. Starlette (ASGI) ve Pydantic üzerine kuruludur.

        **Neden popüler:**
        - Parametre ve gövde tiplerinden otomatik doğrulama; hatalı girdide açıklayıcı 422 yanıtı.
        - Kendiliğinden OpenAPI belgesi: `/docs` (Swagger UI) ve `/redoc`.
        - `async def` desteğiyle yüksek eşzamanlılık.
        ```python
        from fastapi import FastAPI
        app = FastAPI()

        @app.get("/kare/{n}")
        def kare(n: int):
            return {"n": n, "kare": n * n}
        # çalıştır: uvicorn main:app --reload
        ```
        `/kare/abc` isteği kendiliğinden 422 hatası döner.

        **Ne zaman:** JSON API'leri, mikroservisler, makine öğrenmesi modeli sunma. Sunucu tarafında HTML üreten içerik siteleri için Django daha uygundur.

        **Tuzak:** `async def` içinde engelleyen çağrı (`requests`, `time.sleep`, senkron veritabanı sürücüsü) tüm olay döngüsünü durdurur; asenkron kütüphane kullan ya da fonksiyonu düz `def` yaz (FastAPI onu iş parçacığı havuzunda çalıştırır).
        """,
    ),
    _card(
        "spring boot", "Spring Boot",
        ("spring boot", "springboot", "spring", "java spring", "spring framework",
         "spring initializr"),
        """
        **Spring Boot**, Java ve Kotlin için Spring çatısını hazır ayarlarla sunan katmandır (1.0 sürümü 2014). Amaç: uzun yapılandırma olmadan, gömülü sunucuyla (varsayılan Tomcat) tek komutla çalışan uygulama.

        **Temel kavramlar:**
        - **Starter**'lar: `spring-boot-starter-web`, `spring-boot-starter-data-jpa`, `spring-boot-starter-security` gibi hazır bağımlılık setleri.
        - **Otomatik yapılandırma:** sınıf yolundaki kütüphanelere bakıp makul varsayılanları kurar; ayarlar `application.properties` veya `application.yml` dosyasındadır.
        - **Bağımlılık enjeksiyonu:** `@Service`, `@Repository` ve kurucu (constructor) enjeksiyonu.
        - Proje iskeleti için start.spring.io (Spring Initializr); izleme için Actuator.
        ```java
        @RestController
        public class SelamController {
            @GetMapping("/api/selam")
            public Map<String, String> selam() { return Map.of("mesaj", "Merhaba"); }
        }
        ```
        **Ne zaman:** kurumsal arka uçlar, mikroservisler, olgun ekosistem gereken projeler.

        **Tuzaklar:** Spring Boot 3 en az Java 17 ister ve `javax.*` paketleri `jakarta.*` oldu, eski örnekleri buna göre düzelt. Alan (field) enjeksiyonu yerine kurucu enjeksiyonu test yazmayı kolaylaştırır.
        """,
    ),
    _card(
        "laravel", "Laravel",
        ("laravel", "php laravel", "laravel framework", "eloquent orm", "php artisan",
         "blade sablonu"),
        """
        **Laravel**, Taylor Otwell'in 2011'de yayımladığı, PHP'nin en yaygın web çatısıdır. MVC yapısında yönlendirme, **Eloquent ORM**, **Blade** şablonları, göçler (migration), kuyruklar, e-posta, kimlik doğrulama ve test araçları hazır gelir; bağımlılıklar Composer ile yönetilir.
        ```bash
        composer create-project laravel/laravel blog
        cd blog
        php artisan make:model Yazi -mc
        php artisan migrate
        php artisan serve
        ```
        Yönlendirme örneği (`routes/web.php`): `Route::get('/', fn () => view('welcome'));`

        **Ne zaman:** PHP barındırmanın yaygın olduğu ortamlar, içerik ve iş uygulamaları, hızlı MVP.

        **Tuzaklar:** `$guarded = []` yapıp `$request->all()` ile toplu atama (mass assignment) yapmak, kullanıcıya `is_admin` gibi alanları değiştirme imkânı verir; izinli alanları `$fillable` ile belirt. Döngüde ilişki okumak N+1 sorgu üretir: `Yazi::with('yorumlar')->get()` kullan. Üretimde `APP_DEBUG=true` ve dışarıdan erişilebilen `.env` dosyası ciddi güvenlik açığıdır.
        """,
    ),
    _card(
        "aspnet core", "ASP.NET Core",
        ("asp net core", "asp net", "aspnet core", "aspnet", "net core web api",
         "blazor", "razor pages", "minimal api"),
        """
        **ASP.NET Core**, Microsoft'un açık kaynak ve çapraz platform (Windows, Linux, macOS) web çatısıdır; 2016'da eski ASP.NET'in yeniden yazımı olarak çıktı ve C# ile .NET üzerinde çalışır. Kestrel sunucusu, yerleşik bağımlılık enjeksiyonu ve ara katman (middleware) hattı vardır.

        **Uygulama modelleri:** Minimal API, controller tabanlı Web API ve MVC, Razor Pages, **Blazor** (C# ile etkileşimli arayüz; sunucuda ya da WebAssembly ile tarayıcıda). Veri erişimi genelde Entity Framework Core ile yapılır.
        ```csharp
        var builder = WebApplication.CreateBuilder(args);
        var app = builder.Build();
        app.MapGet("/api/selam", () => new { mesaj = "Merhaba" });
        app.Run();
        ```
        Komutlar: `dotnet new webapi -o Api`, `dotnet run`, `dotnet watch`.

        **Ne zaman:** yüksek performanslı API'ler, kurumsal .NET ekipleri, Azure entegrasyonu. Uzun destek için çift numaralı LTS sürümlerini tercih et.

        **Tuzaklar:** ara katman sırası önemlidir (`UseAuthentication` önce, `UseAuthorization` sonra); `DbContext` singleton değil scoped olmalı; `async void` yerine `async Task` döndür.
        """,
    ),
    _card(
        "on yuz arka uc", "Frontend, backend ve full stack",
        ("frontend", "backend", "front end", "back end", "full stack", "fullstack",
         "frontend backend farki", "on yuz gelistirici"),
        """
        Bir web uygulaması iki tarafa ayrılır:

        - **Frontend (ön yüz):** kullanıcının tarayıcıda gördüğü ve etkileştiği kısım. HTML, CSS, JavaScript/TypeScript; React, Vue, Angular, Svelte; tasarım, erişilebilirlik, performans.
        - **Backend (arka uç):** sunucuda çalışan kısım. İş kuralları, veritabanı, kimlik doğrulama, API'ler, dosya ve e-posta işleri. Node.js/Express, Django, Flask, FastAPI, Spring Boot, Laravel, ASP.NET Core; SQL veya NoSQL veritabanları.
        - İki taraf genelde bir **HTTP API** (REST/JSON veya GraphQL) üzerinden konuşur: ön yüz `fetch` ile istek atar, arka uç JSON döner.

        **Full stack** geliştirici iki tarafı uçtan uca yapabilen kişidir; Next.js, Nuxt ve SvelteKit gibi çatılar iki tarafı tek projede birleştirir.

        **Kural:** güvenlik ve doğrulama mutlaka arka uçta yapılır; ön yüzdeki kontroller yalnız kullanıcı deneyimi içindir, çünkü tarayıcıdaki her kod değiştirilebilir.

        **Öğrenme sırası önerisi:** HTML/CSS → JavaScript ve DOM → Git → bir ön yüz çatısı → bir arka uç dili + SQL → yayınlama.
        """,
    ),
    # ------------------------------------------------------------ CSS çerçeveleri, işleme modelleri
    _card(
        "tailwind bootstrap", "Tailwind CSS ve Bootstrap",
        ("tailwind", "tailwind css", "tailwindcss", "bootstrap", "bootstrap css",
         "css framework", "css cercevesi", "utility first"),
        """
        İkisi de CSS yazımını hızlandıran çerçevelerdir ama yaklaşımları zıttır.

        **Bootstrap** (Twitter'da Mark Otto ve Jacob Thornton, 2011): hazır bileşenler (buton, menü, modal, kart) ve 12 sütunlu ızgara sunar: `class="btn btn-primary"`, `container > row > col-md-6`. Bootstrap 5 jQuery bağımlılığını bıraktı.

        **Tailwind CSS** (Adam Wathan, 2017): utility-first yaklaşım; her sınıf tek bir özelliği ayarlar, tasarımı HTML içinde birleştirirsin. Derleme adımı proje dosyalarını tarar ve yalnız kullanılan sınıfların CSS'ini üretir.
        ```html
        <button class="px-4 py-2 rounded-lg bg-blue-600 text-white hover:bg-blue-700 md:text-lg">
          Kaydet
        </button>
        ```
        **Seçim:** hızlı ve standart görünümlü panel ya da prototip → Bootstrap; özgün tasarım ve kendi tasarım sistemin → Tailwind.

        **Tuzaklar:** Bootstrap siteleri özelleştirilmezse birbirine benzer. Tailwind'de sınıf adını parça parça üretmek (`"bg-" + renk + "-500"`) çalışmaz, çünkü Tailwind tam sınıf adını kaynakta göremediği için o CSS'i üretmez; tam adı yaz. Uzun sınıf listelerini bileşenlere böl.
        """,
    ),
    _card(
        "spa ssr", "SPA, SSR ve SSG",
        ("ssr", "csr", "ssg", "spa vs ssr", "single page application",
         "tek sayfa uygulamasi", "server side rendering", "sunucu tarafli render"),
        """
        Sayfanın HTML'inin nerede ve ne zaman üretildiğine dair üç temel yaklaşım vardır:

        - **SPA / CSR** (istemci tarafı işleme): sunucu boş bir HTML kabuğu ve JS paketi yollar; arayüzü ve sayfa geçişlerini tarayıcı kurar. Geçişler akıcıdır ama ilk yükleme ağırdır, JavaScript olmadan sayfa boş kalır, SEO zorlaşabilir.
        - **SSR** (sunucu tarafı işleme): her istekte HTML sunucuda üretilir, ardından JS bağlanarak sayfa etkileşimli olur (hydration). İlk görüntü hızlı, SEO iyidir; sunucu maliyeti ve karmaşıklık artar.
        - **SSG** (statik üretim): HTML derleme anında bir kez üretilir ve CDN'den sunulur; blog ve dokümantasyon için en hızlı, en ucuz yoldur. Next.js'teki ISR, statik sayfaları belirli aralıklarla yeniler.

        **Seçim:** giriş arkasındaki yönetim paneli için SPA yeter; arama motorunda bulunması gereken içerik için SSR veya SSG. Next.js, Nuxt, SvelteKit ve Astro bu yöntemleri sayfa başına karıştırmaya izin verir.

        **Tuzak (hydration uyuşmazlığı):** sunucu ve istemci farklı HTML üretirse (`Date.now()`, `Math.random()`, `window` kontrolü) uyarı ve titreme olur; tarayıcıya özgü kodu sayfa yüklendikten sonra çalıştır.
        """,
    ),
    # ------------------------------------------------------------ kalite: erişilebilirlik, SEO, performans
    _card(
        "web erisilebilirligi", "Web erişilebilirliği (a11y)",
        ("erisilebilirlik", "web erisilebilirligi", "a11y", "accessibility", "wcag",
         "ekran okuyucu", "aria label"),
        """
        **Web erişilebilirliği**, sitenin görme, işitme, hareket veya bilişsel engeli olan kişilerce de kullanılabilmesidir: klavyeyle gezinme, ekran okuyucu, büyütme. Ölçüt W3C'nin **WCAG** yönergeleridir (2.1: 2018, 2.2: 2023); seviyeler A, AA ve AAA'dır, çoğu yasal düzenleme AA ister.

        **Dört ilke:** algılanabilir, işletilebilir, anlaşılabilir, sağlam.

        **Kontrol listesi:**
        - Anlamsal HTML: tıklanan şey `<button>`, gezinti `<nav>`, başlıklar sıralı (`h1` → `h2`).
        - Her görsele anlamlı `alt` (süs görseline `alt=""`), her form alanına `<label>`.
        - Tüm işlevler klavyeyle (Tab, Enter, Esc) kullanılabilmeli; odak çerçevesi görünür olmalı.
        - Renk kontrastı normal metinde en az 4.5:1, büyük metinde 3:1; bilgi yalnız renkle verilmemeli.
        - `<html lang="tr">` ekle; ARIA'yı yalnız yerel HTML yetmediğinde kullan.

        **Test:** Lighthouse veya axe denetimi, yalnız klavyeyle gezinme, NVDA ya da VoiceOver ile dinleme.

        **Tuzak:** `<div onclick>` ile buton yapmak: klavyeyle odaklanamaz, ekran okuyucu onu buton olarak tanımaz.
        """,
    ),
    _card(
        "seo", "SEO temelleri",
        ("seo", "arama motoru optimizasyonu", "search engine optimization",
         "google siralamasi", "meta description", "sitemap", "robots txt",
         "core web vitals"),
        """
        **SEO** (arama motoru optimizasyonu), sayfaların arama sonuçlarında bulunması ve üst sıralarda görünmesi için yapılan teknik ve içerik çalışmasıdır. Sıralamanın garantisi yoktur; temel kural, aranan soruyu en iyi cevaplayan, hızlı ve erişilebilir sayfadır.

        **Teknik temel:**
        - Her sayfada benzersiz `<title>` ve `<meta name="description">`; tek `h1` ve mantıklı başlık hiyerarşisi.
        - Taranabilirlik: `robots.txt`, `sitemap.xml`, okunur URL'ler; kopya sayfalarda `<link rel="canonical">`.
        - Hız ve **Core Web Vitals**: LCP ≤ 2,5 sn, INP ≤ 200 ms, CLS ≤ 0,1 iyi sayılır.
        - Mobil uyum (Google mobil sürümü öncelikli dizinler), HTTPS, görsellerde `alt`.
        - Yapılandırılmış veri (schema.org, JSON-LD) zengin sonuçlara yardım eder.

        **İçerik:** arama niyetine uygun, özgün ve güncel metin; anlamlı iç bağlantılar; başka sitelerden doğal bağlantılar.

        **Tuzaklar:** yayında unutulan `noindex`; içeriği yalnız istemci tarafı JavaScript ile üretmek (dizinleme gecikebilir, SSR veya SSG düşün); anahtar kelime doldurmak.
        """,
    ),
    _card(
        "web performansi", "Web performansı (hızlı site)",
        ("web performansi", "site hizi", "sayfa hizi", "sayfa yukleme hizi",
         "site yavas", "web sitesi yavas", "site hizlandirma", "lazy loading"),
        """
        Hızlı site hem kullanıcıyı tutar hem SEO'ya yarar. Ölçmeden iyileştirme yapma: Chrome geliştirici araçlarındaki **Lighthouse** ve **Performance** sekmeleri, gerçek kullanıcı verisi için Core Web Vitals (LCP, INP, CLS).

        **En çok kazandıranlar:**
        - **Görseller:** doğru boyut, WebP/AVIF biçimi, ekran dışındakiler için `loading="lazy"`, `srcset`.
        - **Daha az JavaScript:** kullanılmayan kütüphaneyi çıkar, kodu parçalara böl (code splitting), betiklere `defer` ver.
        - **Sıkıştırma ve küçültme:** gzip veya Brotli, CSS/JS minify.
        - **Önbellek:** adında içerik özeti olan dosyalara (`app.3f9c.js`) uzun `Cache-Control: max-age`, HTML'e kısa süre.
        - **CDN** (içerik dağıtım ağı): statik dosyaları kullanıcıya yakın sunuculardan verir, gecikmeyi düşürür.
        - HTTP/2 veya HTTP/3, yazı tiplerinde `font-display: swap`, kritik kaynaklara `preload`.

        **Tuzak:** yalnız hızlı bağlantılı güçlü bir bilgisayarda test etmek; geliştirici araçlarında ağ ve işlemci kısıtlamasıyla (ör. yavaş 4G) da dene.
        """,
    ),
    _card(
        "tarayici isleme", "Tarayıcı sayfayı nasıl çizer? (kritik işleme yolu)",
        ("tarayici nasil calisir", "browser nasil calisir", "critical rendering path",
         "kritik isleme yolu", "reflow", "repaint", "render tree"),
        """
        Tarayıcı bir sayfayı şu adımlarla ekrana getirir (kritik işleme yolu):

        1. **Ağ:** DNS çözümleme → TCP veya QUIC bağlantısı → TLS → HTML isteği.
        2. **Ayrıştırma:** HTML'den **DOM**, CSS'ten **CSSOM** ağacı kurulur.
        3. **Render ağacı:** görünür öğeler hesaplanmış stilleriyle birleştirilir.
        4. **Layout (reflow):** her kutunun boyutu ve konumu hesaplanır.
        5. **Paint ve composite:** pikseller katmanlara çizilir, katmanlar GPU ile birleştirilir.

        **Engelleyiciler:** `<head>` içindeki CSS ilk çizimi bekletir, sıradan `<script>` ise HTML ayrıştırmasını durdurur. Betiklere `defer` (HTML bitince, sırayla çalışır) ya da `async` (iner inmez çalışır) ver.

        **Performans ipuçları:**
        - Animasyonu `transform` ve `opacity` ile yap; bunlar çoğu zaman yalnız birleştirme aşamasını tetikler. `width` veya `top` değiştirmek her karede reflow yaptırır.
        - Ölçü okumayı (ör. `offsetHeight`) ve yazmayı iç içe yapma (layout thrashing); önce oku, sonra toplu yaz.
        - Görsellere `width` ve `height` ver ki yüklenince sayfa kaymasın (CLS).
        """,
    ),
    # ------------------------------------------------------------ tarayıcı API'leri ve veri
    _card(
        "web storage", "localStorage ve sessionStorage",
        ("localstorage", "local storage", "sessionstorage", "session storage",
         "web storage", "yerel depolama", "tarayici depolama", "indexeddb"),
        """
        **Web Storage**, tarayıcıda köken (origin) başına anahtar–değer saklayan basit bir API'dir. Değerler yalnız metin olabilir ve erişim senkrondur.

        - **localStorage:** kullanıcı veya kod silene kadar kalır; aynı kökenin tüm sekmeleri paylaşır. Başka bir sekmede değişince `storage` olayı tetiklenir.
        - **sessionStorage:** yalnız o sekmeye özeldir; sayfa yenilemede kalır, sekme kapanınca silinir.
        - Kapasite tarayıcıya göre değişir, genelde köken başına 5 MB civarıdır. Büyük veya yapılandırılmış veri için **IndexedDB** kullan.
        ```js
        localStorage.setItem("ayar", JSON.stringify({ tema: "koyu", dil: "tr" }));
        let ayar;
        try { ayar = JSON.parse(localStorage.getItem("ayar")) || {}; } catch (e) { ayar = {}; }
        sessionStorage.setItem("adim", "2");
        localStorage.removeItem("ayar");
        ```
        **Çerezden farkı:** sunucuya kendiliğinden gönderilmez.

        **Tuzaklar:** sayfadaki her betik okuyabildiği için token veya parola saklama (XSS ile çalınır); bozuk JSON'a karşı `try/catch` kullan; kota dolunca ya da depolama engellendiğinde erişim hata fırlatabilir; Web Worker içinde kullanılamaz.
        """,
    ),
    _card(
        "fetch ajax", "fetch API ve AJAX",
        ("fetch api", "javascript fetch", "js fetch", "fetch ile istek", "ajax",
         "ajax istegi", "xmlhttprequest", "axios"),
        """
        **AJAX**, sayfayı yenilemeden arka planda sunucuyla veri alışverişi yapma tekniğidir; adını 2005'te Jesse James Garrett koydu (Asynchronous JavaScript and XML; bugün veri çoğunlukla JSON). Eski API `XMLHttpRequest`, modern yol Promise tabanlı **fetch**'tir. Node.js 18'den beri `fetch` sunucu tarafında da yerleşiktir.
        ```js
        async function kullanicilar() {
          const res = await fetch("/api/kullanicilar");
          if (!res.ok) throw new Error("HTTP " + res.status);
          return res.json();
        }
        await fetch("/api/kullanicilar", { method: "POST",
          headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ad: "Ali" }) });
        ```
        - fetch yalnız **ağ hatasında** reddeder; 404 ve 500 yanıtları da başarılı döner, bu yüzden `res.ok` kontrol edilmeli.
        - Başka kökene çerez göndermek için `credentials: "include"` gerekir ve sunucu CORS ile izin vermelidir.
        - Zaman aşımı ve iptal için `AbortController` (ya da `AbortSignal.timeout(5000)`).

        **axios** gibi kütüphaneler otomatik JSON dönüşümü, araya giriciler (interceptor) ve hata kodlarında reddetme sunar; çoğu iş için yerleşik fetch yeterlidir.
        """,
    ),
    _card(
        "json veri bicimi", "JSON",
        ("json", "json formati", "json format", "json yapisi", "json dosyasi",
         "javascript object notation"),
        """
        **JSON** (JavaScript Object Notation), insanın okuyabildiği, dilden bağımsız, metin tabanlı bir veri biçimidir. Douglas Crockford yaygınlaştırdı; standardı RFC 8259 ve ECMA-404'tür. Web API'lerinin ortak dilidir.

        **Kurallar:** nesne `{}`, dizi `[]`, metin yalnız çift tırnakla, sayı, `true`, `false`, `null`. Yorum satırı ve sondaki virgül yasaktır; tarih için ayrı bir tip yoktur (genelde ISO 8601 metni kullanılır).
        ```json
        {
          "ad": "Ayşe",
          "yas": 28,
          "diller": ["python", "javascript"],
          "aktif": true,
          "adres": null
        }
        ```
        **Dillerde:** JavaScript `JSON.parse` / `JSON.stringify`; Python `json.loads` / `json.dumps(veri, ensure_ascii=False, indent=2)` (Türkçe karakterleri kaçışsız yazar).

        **Tuzaklar:** tek tırnak veya sondaki virgül ayrıştırma hatası verir; 2^53'ü aşan tamsayılar JavaScript'te hassasiyet kaybeder, büyük kimlikleri metin olarak gönder. Biçimlendirmek veya doğrulamak için "json biçimlendir: {...}" yazabilirsin.
        """,
    ),
    _card(
        "pwa", "PWA (aşamalı web uygulaması)",
        ("pwa", "progressive web app", "service worker", "web app manifest",
         "asamali web uygulamasi"),
        """
        **PWA** (Progressive Web App), web sitesinin yüklenebilen, çevrimdışı çalışabilen ve uygulama gibi davranan hâlidir. Ayrı bir teknoloji değil, üç parçanın birleşimidir:

        1. **HTTPS** (geliştirmede `localhost` da kabul edilir).
        2. **Web App Manifest** (`manifest.webmanifest`): ad, simgeler, tema rengi ve `"display": "standalone"`; ana ekrana eklenince adres çubuğu olmadan açılır.
        3. **Service worker:** sayfa ile ağ arasında duran arka plan betiği; istekleri yakalayıp önbellekten (Cache API) yanıtlayarak çevrimdışı çalışmayı ve push bildirimlerini sağlar.
        ```js
        if ("serviceWorker" in navigator) {
          navigator.serviceWorker.register("/sw.js");
        }
        ```
        **Ne zaman:** mağaza yayını gerektirmeyen uygulama benzeri araçlar, zayıf bağlantıda da çalışması gereken içerik.

        **Tuzaklar:** service worker eski dosyaları önbellekten sunmaya devam edebilir; önbelleğe sürüm adı ver ve `activate` aşamasında eskileri sil. iOS'ta bazı PWA özellikleri (bildirim gibi) Android'e göre daha kısıtlıdır ve daha geç geldi.
        """,
    ),
    _card(
        "webassembly", "WebAssembly (Wasm)",
        ("webassembly", "web assembly", "wasm", "emscripten", "wasm pack"),
        """
        **WebAssembly**, tarayıcıda (ve tarayıcı dışında) çalışan taşınabilir bir ikili komut biçimidir. C, C++, Rust, Go, C# ve Zig gibi dillerden derlenir; tarayıcının JavaScript motoru içinde, aynı güvenlik kum havuzunda (sandbox), neredeyse yerel hızda çalışır. 2017'de büyük tarayıcıların hepsine geldi, 2019'da W3C standardı oldu.

        **Nasıl kullanılır:** Wasm modülü JavaScript'ten yüklenir ve dışa aktardığı fonksiyonlar çağrılır; DOM'a doğrudan erişemez, JavaScript köprüsü üzerinden çalışır.
        ```js
        const { instance } = await WebAssembly.instantiateStreaming(fetch("topla.wasm"));
        console.log(instance.exports.topla(2, 3)); // 5
        ```
        Araçlar: Emscripten (C/C++), `wasm-pack` (Rust), Blazor (C#). Tarayıcı dışında WASI ile sunucularda ve eklenti sistemlerinde de kullanılır.

        **Ne zaman:** hesap yoğun işler (görüntü/video işleme, oyun motorları, CAD, şifreleme), mevcut C/C++ kodunu web'e taşımak. Sıradan form ve arayüz işleri için JavaScript yeterli ve daha pratiktir.

        **Tuzak:** `.wasm` dosyası `application/wasm` MIME tipiyle sunulmazsa `instantiateStreaming` başarısız olur.
        """,
    ),
    # ------------------------------------------------------------ geliştirme ve yayın
    _card(
        "js paketleyici", "Vite, webpack ve paketleyiciler",
        ("vite", "webpack", "bundler", "paketleyici", "esbuild", "rollup"),
        """
        **Paketleyici** (bundler), modüllere bölünmüş JavaScript/TypeScript, CSS ve görselleri tarayıcıya uygun, küçültülmüş dosyalara dönüştürür: bağımlılık grafiğini çıkarır, kullanılmayan kodu atar (tree shaking), kodu parçalara böler, dosya adlarına içerik özeti ekler.

        - **webpack** (2012): çok esnek, eklenti ve loader ekosistemi büyük; yapılandırması ağır, eski projelerde yaygın.
        - **Vite** (Evan You, 2020): geliştirmede tarayıcının yerel ES modüllerini kullanır, anında açılır ve değişikliği HMR ile hemen yansıtır; üretim için optimize edilmiş paket çıkarır. React, Vue ve Svelte şablonları vardır.
        - **esbuild** (Go ile yazılmış) ve Rust tabanlı araçlar (SWC, Turbopack, Rspack) hız odaklıdır; Rollup ise kütüphane paketlemede yaygındır.
        ```bash
        npm create vite@latest projem -- --template react
        cd projem && npm install && npm run dev
        npm run build   # üretim çıktısı: dist/
        ```
        **Tuzaklar:** `dist/index.html` dosyasını çift tıklayıp (`file://`) açmak çalışmayabilir, `npm run preview` ile dene. Vite'ta ortam değişkenleri tarayıcıya yalnız `VITE_` önekiyle açılır; gizli anahtarı bu öneke koyma, pakete gömülür.
        """,
    ),
    _card(
        "web yayinlama", "Web sitesini yayınlama (hosting ve alan adı)",
        ("hosting", "web hosting", "site yayinlama", "siteyi yayinlama",
         "siteyi yayina alma", "github pages", "netlify", "vercel"),
        """
        Sitenin internetten erişilebilmesi için dosyaların sürekli açık bir sunucuda durması (**hosting**) ve ona bir **alan adının** (domain) yönlendirilmesi gerekir.

        **Seçenekler:**
        - **Statik barındırma** (yalnız HTML/CSS/JS): GitHub Pages, Netlify, Vercel, Cloudflare Pages; küçük projelerde genelde ücretsiz, Git'e gönderince otomatik yayın.
        - **Paylaşımlı hosting:** PHP/MySQL siteleri (WordPress, Laravel) için ucuz ama kontrolü sınırlı.
        - **PaaS:** Render, Railway, Heroku gibi; kodu verirsin, sunucuyu platform yönetir.
        - **VPS / bulut sunucu:** tam kontrol (Linux, Nginx, veritabanı) ama güncelleme ve güvenlik senin işin.

        **Alan adı:** bir kayıt firmasından (registrar) yıllık kiralanır; DNS kayıtlarıyla (A/AAAA → IP adresi, CNAME → başka bir ad) sunucuya bağlanır. `.tr` uzantılı adlar TRABİS üzerinden alınır.

        **Kontrol listesi:** HTTPS (Let's Encrypt), yedekleme, hata sayfaları, gizli anahtarların ortam değişkenlerinde tutulması.

        **Tuzak:** ön yüz koduna `http://localhost:3000` gibi yerel backend adresini gömmek; yayında bu adres ziyaretçinin kendi bilgisayarını gösterir.
        """,
    ),
    _card(
        "web sitesi yapimi", "Web sitesi nasıl yapılır?",
        ("web sitesi nasil yapilir", "site nasil yapilir", "website nasil yapilir",
         "web sitesi nasil kurulur", "web sitesi yapimi", "web sitesi yapmak",
         "web gelistirme", "web development"),
        """
        Bir web sitesi üç katmandan oluşur: **HTML** (içerik ve iskelet), **CSS** (görünüm), **JavaScript** (etkileşim). Gerekirse arkada veri tutan bir **sunucu** (backend) bulunur.

        **Adım adım:**
        1. **Amacı ve sayfaları belirle:** ana sayfa, hakkında, iletişim… Kâğıda kaba bir taslak çiz.
        2. **Statik başlangıç:** bir klasörde `index.html`, `style.css`, `script.js`; dosyayı tarayıcıda açarak dene. VS Code ve Live Server eklentisi rahat bir ortamdır.
        3. **Duyarlı tasarım:** viewport meta etiketi, Flexbox/Grid, önce mobil.
        4. **Etkileşim:** form doğrulama, menü, `fetch` ile veri çekme.
        5. **Gerekirse backend:** giriş, veritabanı, form kaydı için Node.js/Express, Django, Flask, FastAPI, Laravel veya ASP.NET Core. Büyük arayüzlerde React, Vue ya da Svelte.
        6. **Kontrol:** erişilebilirlik, hız (Lighthouse), farklı tarayıcılar ve telefonlar.
        7. **Yayınla:** statik site için GitHub Pages, Netlify veya Vercel; backend için VPS ya da PaaS. Alan adı al, HTTPS'i aç.

        **İpucu:** nexus sana hazır, tek dosyalık sayfa da üretebilir: "portföy sitesi yap" ya da "kafem için menü sayfası oluştur" yazman yeterli.
        """,
    ),
]
