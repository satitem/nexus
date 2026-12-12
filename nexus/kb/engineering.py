"""nexus/kb/engineering.py — yazılım mühendisliği bilgi kartları.

İlkeler (SOLID, DRY/KISS/YAGNI), süreçler (TDD, CI/CD, Scrum, SemVer), tasarım desenleri,
mimari (MVC, DI, mikroservis, REST, GraphQL, WebSocket, gRPC, önbellek, kuyruk),
eşzamanlılık (thread, mutex, deadlock, yarış durumu, async) ve dil kavramları
(GC, stack/heap, işaretçi, JIT, tipleme, FP, closure, generics, değişmezlik).

Saf veri: hiçbir nexus modülünü import etmez. Kart biçimi için bkz. `nexus/kb/__init__.py`.
"""

from __future__ import annotations

from typing import List, Tuple

Card = Tuple[str, str, Tuple[str, ...], str]


def _card(topic: str, title: str, keys: Tuple[str, ...], body: str) -> Card:
    """Gövdedeki baş/son boşlukları temizleyip kart tuple'ı kurar."""
    return (topic, title, keys, body.strip())


CARDS: List[Card] = [
    # ------------------------------------------------------------ ilkeler ve süreç
    _card(
        "solid", "SOLID ilkeleri",
        ("solid", "solid ilkeleri", "solid prensipleri", "solid principles",
         "single responsibility", "tek sorumluluk ilkesi", "liskov", "open closed"),
        """
**SOLID**, Robert C. Martin'in derlediği, kısaltmasını Michael Feathers'ın koyduğu beş nesne yönelimli tasarım ilkesidir:
- **S — Tek sorumluluk (SRP):** bir sınıfın değişmek için tek bir nedeni olmalı.
- **O — Açık/kapalı (OCP):** genişlemeye açık, değişikliğe kapalı; yeni davranış mevcut kodu düzenleyerek değil, ekleyerek gelir.
- **L — Liskov yerine geçme (LSP):** alt sınıf, üst sınıfın beklendiği her yerde sorunsuz kullanılabilmeli.
- **I — Arayüz ayrımı (ISP):** istemciler kullanmadıkları metotlara bağımlı olmamalı; küçük, odaklı arayüzler.
- **D — Bağımlılığın tersine çevrilmesi (DIP):** üst seviye modüller somut sınıflara değil soyutlamalara bağlı olmalı.

**Ne zaman:** büyüyen, uzun ömürlü kod tabanlarında bir değişikliğin etkisini sınırlar.

**Tuzak:** her şeyi baştan arayüzlere bölmek gereksiz karmaşıklık getirir; ilkeler kural değil rehberdir. Klasik LSP ihlali: `Square` sınıfı `Rectangle`'dan türetilir, genişliği değişince yüksekliği de değişir ve dikdörtgen bekleyen kod bozulur.
""",
    ),
    _card(
        "dry kiss yagni", "DRY, KISS ve YAGNI",
        ("yagni", "dry prensibi", "dry ilkesi", "kiss prensibi", "kiss ilkesi",
         "don t repeat yourself", "dont repeat yourself", "keep it simple"),
        """
Üç kısa tasarım ilkesi:
- **DRY (Don't Repeat Yourself):** her bilgi parçasının sistemde tek ve yetkili bir temsili olmalı. Aynı iş kuralı iki yerde yazılırsa biri güncellenir, diğeri unutulur. (Andy Hunt ve Dave Thomas, *The Pragmatic Programmer*, 1999.)
- **KISS (Keep It Simple, Stupid):** işi gören en basit çözümü seç; zekice ama zor okunan kod bakım maliyeti üretir.
- **YAGNI (You Aren't Gonna Need It):** bir özelliği gerçekten gerekene kadar yazma. Extreme Programming'den gelir; “ileride lazım olur” diye yazılan kod çoğu zaman hiç kullanılmaz ama bakımı sürer.

**Denge:** DRY'ı aşırıya kaçırmak, yalnızca tesadüfen benzeyen kodları tek bir soyutlamaya zorlar; sonunda her yeni durum için parametre eklenen karmaşık fonksiyonlar doğar. Yaygın pratik “üç kuralı”dır: aynı şey üçüncü kez tekrarlanınca soyutla. Yanlış soyutlama, biraz tekrardan daha pahalıdır.
""",
    ),
    _card(
        "temiz kod", "Temiz kod (clean code)",
        ("temiz kod", "clean code", "okunabilir kod", "kod kalitesi", "temiz kod yazma",
         "anlamli isimlendirme"),
        """
**Temiz kod**, başka bir geliştiricinin (ve altı ay sonraki senin) kolayca okuyup güvenle değiştirebildiği koddur. Terim Robert C. Martin'in 2008 tarihli *Clean Code* kitabıyla yaygınlaştı.

**Temel alışkanlıklar:**
- Niyeti anlatan isimler: `d` yerine `elapsedDays`.
- Küçük, tek iş yapan fonksiyonlar ve az parametre.
- Kötü kodu yorumla açıklamak yerine kodu açık yaz; yorum *neden*i anlatsın.
- Sihirli sayılar yerine adlandırılmış sabitler: `if (elapsed > 86400)` yerine `if (elapsed > SECONDS_PER_DAY)`.
- Hataları sessizce yutma; erken dön (guard clause) ile iç içe `if` katmanlarını azalt.
- Tutarlı biçim için formatter ve linter kullan (Black, Prettier, gofmt, ESLint).
- Testlerle korunan kodu değiştirmekten korkmazsın.

**Tuzak:** kuralları dogmaya çevirip her şeyi üç satırlık fonksiyonlara bölmek okunabilirliği düşürebilir. Ölçüt her zaman okuyanın kodu ne kadar çabuk anladığıdır.
""",
    ),
    _card(
        "refactoring", "Refactoring (yeniden düzenleme)",
        ("refactoring", "refactor", "refaktor", "refaktoring", "kod kokusu", "code smell",
         "kodu yeniden duzenleme"),
        """
**Refactoring**, kodun dışarıdan görünen davranışını değiştirmeden iç yapısını iyileştirmektir. Amaç okunabilirlik, sadelik ve değişime uygunluktur; yeni özellik eklemek değil. Terimi Martin Fowler'ın *Refactoring* (1999) kitabı yaygınlaştırdı.

**Nasıl:** küçük ve güvenli adımlarla ilerle, her adımdan sonra testleri çalıştır. Sık kullanılan adımlar: fonksiyon çıkarma (extract method), anlamlı yeniden adlandırma, tekrarı birleştirme, uzun koşul zincirini çok biçimlilikle değiştirme, sihirli sayıyı sabite çevirme.

**Ne zaman:** yeni bir özelliği eklemeden önce kodu buna hazırlarken, hata düzeltirken ya da *kod kokusu* görünce: uzun fonksiyon, dev sınıf, kopyala-yapıştır tekrarı, çok fazla parametre, her yerden değiştirilen global durum.

**Tuzak:** test olmadan büyük refactoring yapmak ve davranış değişikliğini aynı commit'e karıştırmak. Önce testleri yaz, refactoring'i ayrı commit'te yap. IDE'nin otomatik araçları (yeniden adlandır, metot çıkar) elle düzenlemekten daha güvenlidir.
""",
    ),
    _card(
        "kod inceleme", "Kod inceleme (code review)",
        ("kod inceleme", "kod incelemesi", "code review", "kod gozden gecirme",
         "pull request inceleme", "pr inceleme"),
        """
**Kod inceleme**, bir değişikliğin ana dala girmeden önce başka geliştiriciler tarafından okunup değerlendirilmesidir; genelde GitHub'da pull request, GitLab'da merge request üzerinden yapılır.

**Neye bakılır:** doğruluk ve kenar durumlar, okunabilirlik ve isimlendirme, testlerin varlığı, güvenlik (girdi doğrulama, gizli anahtar sızıntısı), performans, mevcut mimariye uyum.

**İyi pratikler:**
- Değişiklikleri küçük tut; birkaç yüz satırı aşan PR'lar yüzeysel incelenir.
- Biçim ve stil tartışmalarını linter/formatter'a bırak, insan dikkatini mantığa ayır.
- Kişiyi değil kodu eleştir; soru sor: “Burada `null` gelirse ne olur?”
- Engelleyici sorunları öneri niteliğindeki notlardan ayır (ör. `nit:` öneki).
- İnceleyene bağlam ver: PR açıklaması neyin neden değiştiğini ve nasıl test edildiğini anlatsın.

**Fayda:** hata yakalamanın ötesinde bilgiyi ekipte yayar ve tek kişiye bağımlılığı azaltır.

**Tuzak:** incelemeyi göstermelik onaya çevirmek ya da PR'ları günlerce bekletmek; hızlı geri dönüş akışı korur.
""",
    ),
    _card(
        "tdd", "TDD (test güdümlü geliştirme)",
        ("tdd", "test driven development", "test gudumlu gelistirme", "teste dayali gelistirme",
         "red green refactor", "testle yonlendirilen gelistirme"),
        """
**TDD (Test-Driven Development)**, kodu yazmadan önce onu doğrulayan testi yazdığın geliştirme yöntemidir. Kent Beck'in Extreme Programming çalışmalarıyla yaygınlaştı.

**Döngü (kırmızı → yeşil → refactor):**
1. **Kırmızı:** istenen davranış için küçük bir test yaz, çalıştır ve başarısız olduğunu gör.
2. **Yeşil:** testi geçirecek en basit kodu yaz.
3. **Refactor:** testler yeşilken kodu temizle.

```python
def test_total():
    assert total([1, 2, 3]) == 6   # önce test, sonra total()
```

**Artıları:** tasarımı kullanan tarafın gözünden düşünmeye zorlar, güvenilir bir test ağı bırakır, refactoring'i güvenli kılar.

**Eksileri:** başta yavaş hissettirir; arayüz işleri, keşif amaçlı prototipler ve gereksinimi belirsiz işlerde zorlayıcıdır.

**Tuzak:** uygulama ayrıntılarını test etmek. Davranışı test et; yoksa her refactoring testleri kırar ve ekip testlerden soğur.
""",
    ),
    _card(
        "ci cd", "CI/CD (sürekli entegrasyon ve teslim)",
        ("ci cd", "cicd", "surekli entegrasyon", "continuous integration", "surekli teslim",
         "continuous delivery", "surekli dagitim", "continuous deployment"),
        """
**CI (Continuous Integration — sürekli entegrasyon):** geliştiriciler değişikliklerini sık sık (en az günde bir kez) ana dala birleştirir; her push'ta otomatik derleme ve testler çalışır. Hata küçükken ve kimin değişikliğinden çıktığı belliyken yakalanır.

**CD** iki anlama gelir:
- **Continuous Delivery (sürekli teslim):** her başarılı derleme yayına *hazır* bir pakettir; canlıya alma bir düğmeyle, insan onayıyla yapılır.
- **Continuous Deployment (sürekli dağıtım):** testleri geçen her değişiklik insan müdahalesi olmadan canlıya gider.

**Tipik hat (pipeline):** checkout → bağımlılık kurulumu → lint → test → derleme → paketleme (ör. Docker imajı) → test ortamına dağıtım → canlıya dağıtım. Araçlar: GitHub Actions, GitLab CI, Jenkins, Azure Pipelines.

**Tuzaklar:** yavaş ya da kararsız (flaky) testler hattı tıkar ve ekip kırmızı duruma alışır; hattı hızlı tut, kırık ana dalı hemen düzelt. Gizli anahtarları depoya değil, CI aracının gizli değişken (secret) deposuna koy.
""",
    ),
    _card(
        "cevik scrum", "Çevik (Agile) ve Scrum",
        ("agile", "scrum", "kanban", "cevik yazilim", "cevik yontem", "cevik gelistirme",
         "scrum master", "sprint planlama"),
        """
**Çevik (Agile)**, yazılımı tek bir büyük plan yerine kısa döngülerle, sık geri bildirimle ve çalışan ürün parçalarıyla geliştirme yaklaşımıdır; temeli 2001'de yayımlanan *Agile Manifesto*'dur.

**Scrum**, en yaygın çevik çerçevedir:
- **Roller:** Product Owner (iş listesini önceliklendirir), Scrum Master (süreci kolaylaştırır, engelleri kaldırır), geliştiriciler.
- **Sprint:** en fazla bir ay, genelde 1-4 haftalık sabit süreli döngü; sonunda kullanılabilir bir ürün artışı çıkar.
- **Etkinlikler:** sprint planlama, günlük kısa toplantı (daily scrum, en fazla 15 dakika), sprint gözden geçirme (review) ve retrospektif.
- **Yapıtlar:** product backlog, sprint backlog, artış (increment).

**Kanban** sabit sprint yerine sürekli akış kullanır: panodaki sütunlar ve süren iş (WIP) sınırıyla çalışır; destek ve bakım işlerine daha uygundur.

**Tuzak:** toplantıları ritüel olarak yapıp geri bildirime göre planı hiç değiştirmemek, yani yalnızca kâğıt üstünde çevik olmak.
""",
    ),
    _card(
        "anlamsal surumleme", "Anlamsal sürümleme (SemVer)",
        ("semver", "anlamsal surumleme", "semantic versioning", "surum numaralandirma",
         "versiyon numaralandirma", "major minor patch"),
        """
**Anlamsal sürümleme (Semantic Versioning, SemVer)**, sürüm numarasını `MAJOR.MINOR.PATCH` biçiminde, her parçası anlam taşıyacak şekilde artırma kuralıdır (semver.org).

- **MAJOR:** geriye uyumsuz API değişikliği (2.4.1 → 3.0.0).
- **MINOR:** geriye uyumlu yeni özellik (2.4.1 → 2.5.0); PATCH sıfırlanır.
- **PATCH:** geriye uyumlu hata düzeltmesi (2.4.1 → 2.4.2).

Ön sürüm ve derleme bilgisi eklenebilir: `1.0.0-alpha.1`, `1.0.0+build.5`. Ön sürüm, normal sürümden küçüktür: `1.0.0-rc.1 < 1.0.0`. **0.y.z** ilk geliştirme aşamasıdır; API her an değişebilir.

**npm aralıkları:** `^1.4.2` → `>=1.4.2 <2.0.0`, `~1.4.2` → `>=1.4.2 <1.5.0`.

**Tuzak:** sürümleri metin olarak karşılaştırmak. Metin sıralamasında `"1.10.0" < "1.9.0"` çıkar ama sayısal olarak 1.10.0 daha büyüktür; parçaları sayıya çevirip soldan sağa karşılaştır.
""",
    ),
    # ------------------------------------------------------------ tasarım desenleri
    _card(
        "tasarim desenleri", "Tasarım desenleri (design patterns)",
        ("tasarim desenleri", "tasarim deseni", "design patterns", "design pattern",
         "tasarim kaliplari", "gang of four"),
        """
**Tasarım desenleri**, sık karşılaşılan tasarım problemlerine verilmiş, adlandırılmış ve tekrar kullanılabilir çözüm şablonlarıdır; hazır kod değil, bir yaklaşım tarifidir. 1994'te Gamma, Helm, Johnson ve Vlissides'in (*Gang of Four*, GoF) *Design Patterns* kitabı 23 deseni üç gruba ayırdı:
- **Yaratımsal (creational):** nesne oluşturma — Singleton, Factory Method, Abstract Factory, Builder, Prototype.
- **Yapısal (structural):** nesneleri birleştirme — Adapter, Decorator, Facade, Proxy, Composite, Bridge, Flyweight.
- **Davranışsal (behavioral):** nesneler arası iletişim — Observer, Strategy, Command, Iterator, State, Template Method, Chain of Responsibility, Mediator, Memento, Visitor, Interpreter.

**Faydası:** ortak bir dil sağlar; “burada strategy kullanalım” tek cümlede bir tasarımı anlatır.

**Tuzak:** problemi olmayan yere desen uygulamak. Fonksiyonların birinci sınıf olduğu dillerde (Python, JavaScript) Strategy ya da Command çoğu zaman tek bir fonksiyon parametresine indirgenir.
""",
    ),
    _card(
        "singleton deseni", "Singleton deseni",
        ("singleton", "singleton deseni", "singleton pattern", "tekil nesne deseni",
         "tek ornek deseni"),
        """
**Singleton**, bir sınıftan yalnızca **tek bir örnek** oluşturulmasını garanti eden ve bu örneğe global bir erişim noktası veren yaratımsal desendir. Tipik kullanım: yapılandırma, log yöneticisi, bağlantı havuzu.

**Nasıl:** kurucu (constructor) dışarıya kapatılır, örnek sınıf içinde saklanır ve `getInstance()` gibi bir metotla verilir. Çok iş parçacıklı ortamda iki thread aynı anda ilk örneği oluşturmasın diye kilit, statik başlatma ya da Java'da `enum` kullanılır:

```java
public enum Config {
    INSTANCE;
    public String get(String key) { return System.getenv(key); }
}
```

**Eleştiri:** aslında kılık değiştirmiş global durumdur; gizli bağımlılık yaratır ve birim testte sahte nesneyle değiştirmeyi zorlaştırır. Çoğu durumda tek örneği bağımlılık enjeksiyonu (DI) ile bir kez oluşturup parametre olarak geçirmek daha temizdir.

**Not:** Python'da modülün kendisi zaten tek örnektir; modül düzeyinde bir nesne çoğu zaman yeterlidir.
""",
    ),
    _card(
        "factory deseni", "Factory (fabrika) deseni",
        ("factory deseni", "factory pattern", "factory method", "fabrika deseni",
         "abstract factory", "fabrika metodu"),
        """
**Factory**, nesne oluşturma işini çağıran koddan ayırıp ayrı bir fonksiyona ya da sınıfa veren yaratımsal desen ailesidir. Çağıran, hangi somut sınıfın üretildiğini bilmeden ortak bir arayüzle çalışır.

- **Basit fabrika:** girdiye göre doğru sınıfı döndüren tek bir fonksiyon.
- **Factory Method (GoF):** üst sınıf nesne oluşturmayı, alt sınıfların ezdiği (override) bir metoda bırakır.
- **Abstract Factory (GoF):** birbiriyle uyumlu bir ürün *ailesini* oluşturan arayüz; ör. Windows ve macOS için aynı takım arayüz bileşenleri.

```python
def make_exporter(fmt):
    return {"json": JsonExporter, "csv": CsvExporter}[fmt]()
```

**Ne zaman:** oluşturulacak tür çalışma anında belli oluyorsa, kurulum karmaşıksa ya da yeni türleri çağıran kodu değiştirmeden eklemek istiyorsan (açık/kapalı ilkesi).

**Tuzak:** tek bir somut sınıf için fabrika yazmak gereksiz bir katmandır; ihtiyaç doğunca ekle.
""",
    ),
    _card(
        "builder deseni", "Builder (kurucu) deseni",
        ("builder deseni", "builder pattern", "builder tasarim deseni", "kurucu deseni",
         "fluent interface", "akici arayuz"),
        """
**Builder**, çok sayıda isteğe bağlı parametresi olan karmaşık bir nesneyi **adım adım** kurmayı sağlayan yaratımsal desendir. Kurucuya on parametre vermek (*teleskopik kurucu*) yerine okunabilir bir zincir kurulur; nesne en sonda `build()` ile tek seferde, geçerli ve çoğu zaman değişmez hâlde oluşur.

```java
HttpRequest req = HttpRequest.newBuilder()
    .uri(URI.create("https://example.com"))
    .header("Accept", "application/json")
    .timeout(Duration.ofSeconds(5))
    .GET()
    .build();
```

**Nerede:** Java `HttpRequest.newBuilder()`, Lombok `@Builder`, Rust kütüphanelerindeki builder yapıları, SQL sorgu kurucuları, test verisi üreticileri.

**Alternatif:** adlandırılmış ve varsayılan parametreleri olan dillerde (Python, Kotlin, C#) çoğu zaman builder gerekmez: `Request(url, timeout=5)`.

**Tuzak:** `build()` içinde zorunlu alanları doğrulamamak; yarım kurulmuş nesneler sisteme sızar.
""",
    ),
    _card(
        "observer deseni", "Observer (gözlemci) deseni",
        ("observer", "observer deseni", "observer pattern", "gozlemci deseni",
         "olay dinleyici", "event listener"),
        """
**Observer**, bir nesnenin (konu / *subject*) durumu değiştiğinde ona abone olan tüm nesnelerin (*observer*) otomatik olarak haber almasını sağlayan davranışsal desendir. Konu, abonelerin somut türünü bilmez; yalnızca ortak bir arayüzü çağırır.

**Nasıl:** konu bir abone listesi tutar; `subscribe`, `unsubscribe` ve `notify` metotları vardır. Durum değişince `notify` her aboneyi çağırır.

```python
class Subject:
    def __init__(self): self._subs = []
    def subscribe(self, fn): self._subs.append(fn)
    def notify(self, data):
        for fn in self._subs: fn(data)
```

**Nerede:** arayüz olayları (`addEventListener`), modelden görünüme bildirim, reaktif kütüphaneler (RxJS), oyunlardaki olay sistemleri.

**Tuzaklar:** abonelikten çıkmayı unutmak bellek sızıntısına yol açar (konu, aboneyi canlı tutar); bildirim sırasına güvenmek ve zincirleme bildirimlerin sonsuz döngüye girmesi de sık hatalardır. Desenin bir aracı (broker) üzerinden tamamen ayrıştırılmış hâli, yayınla-abone ol (pub/sub) yapısıdır.
""",
    ),
    _card(
        "strategy deseni", "Strategy (strateji) deseni",
        ("strategy deseni", "strategy pattern", "strateji deseni", "strategy tasarim deseni",
         "strateji tasarim deseni"),
        """
**Strategy**, aynı işi yapan ve birbirinin yerine geçebilen algoritmaları ayrı nesnelere (ya da fonksiyonlara) koyup çalışma anında seçmeyi sağlayan davranışsal desendir. Bağlam (*context*) hangi stratejiyle çalıştığını bilmez, yalnızca ortak arayüzü çağırır.

**Ne zaman:** uzun bir `if/elif` ya da `switch` zinciri aynı işin farklı varyantlarını seçiyorsa: ödeme yöntemleri, sıkıştırma biçimleri, indirim kuralları, oyun yapay zekâsı davranışları.

```python
def shipping_fee(total, strategy):
    return strategy(total)

flat = lambda t: 30
free_over_500 = lambda t: 0 if t >= 500 else 30
print(shipping_fee(650, free_over_500))   # 0
```

**Fayda:** yeni strateji eklemek mevcut kodu değiştirmez (açık/kapalı ilkesi) ve her strateji ayrı test edilir.

**Tuzak:** yalnızca iki basit seçenek için sınıf hiyerarşisi kurmak; fonksiyonların birinci sınıf olduğu dillerde bir fonksiyon parametresi yeterlidir.
""",
    ),
    _card(
        "decorator deseni", "Decorator (dekoratör) deseni",
        ("decorator", "decorator deseni", "decorator pattern", "dekorator deseni",
         "python decorator", "python dekorator", "dekorator fonksiyonu"),
        """
**Decorator**, bir nesneyi aynı arayüzü uygulayan bir sarmalayıcıyla saran ve ona sınıfını değiştirmeden **yeni davranış ekleyen** yapısal desendir. Sarmalayıcılar üst üste dizilebilir; her kombinasyon için alt sınıf yazma patlamasını önler. Klasik örnek: Java'da `new BufferedReader(new FileReader("a.txt"))`.

**Python dekoratörleri** aynı fikrin dil özelliğidir: bir fonksiyonu alıp sarmalanmış yeni bir fonksiyon döndüren fonksiyon; `@` sözdizimiyle uygulanır.

```python
import functools, time
def timed(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        t = time.perf_counter(); result = fn(*args, **kwargs)
        print(fn.__name__, time.perf_counter() - t); return result
    return wrapper
```

**Kullanım:** loglama, süre ölçme, önbellek (`@functools.lru_cache`), yetki kontrolü.

**Tuzak:** `functools.wraps` unutulursa sarılan fonksiyonun adı ve belge metni kaybolur. Çok katmanlı sarmalama hata ayıklamayı zorlaştırır.
""",
    ),
    _card(
        "adapter deseni", "Adapter (adaptör) deseni",
        ("adapter deseni", "adapter pattern", "adaptor deseni", "adaptor pattern",
         "adapter tasarim deseni"),
        """
**Adapter**, birbiriyle uyumsuz arayüzlere sahip iki bileşeni, aralarına bir çevirici sınıf koyarak birlikte çalıştıran yapısal desendir — elektrikteki priz adaptörü gibi. Mevcut kodu (çoğu zaman değiştiremediğin bir kütüphaneyi) senin beklediğin arayüze uyarlar.

**Nasıl:** adaptör hedef arayüzü uygular, içinde uyarlanan nesneyi (*adaptee*) tutar ve çağrıları ona çevirir.

```python
class LegacyPrinter:
    def print_text(self, s): print(s)

class PrinterAdapter:              # hedef arayüz: write(s)
    def __init__(self, old): self.old = old
    def write(self, s): self.old.print_text(s)
```

**Ne zaman:** üçüncü taraf bir API'yi kendi arayüzünün arkasına saklamak (sağlayıcı değişirse yalnızca adaptör değişir) ya da eski sistemleri yenileriyle konuşturmak.

**Farkı:** Decorator arayüzü aynı tutup davranış ekler, Facade karmaşık bir alt sistemi tek basit arayüzle örter, Adapter ise bir arayüzü başka bir arayüze dönüştürür.
""",
    ),
    _card(
        "kompozisyon kalitim", "Kalıtım yerine kompozisyon",
        ("composition over inheritance", "kalitim yerine kompozisyon",
         "kompozisyon ve kalitim", "kompozisyon vs kalitim", "nesne kompozisyonu",
         "object composition"),
        """
**Kalıtım yerine kompozisyon**, davranışı üst sınıftan miras almak (*is-a*, “bir türüdür”) yerine başka nesneleri alan olarak içerip işi onlara devretmeyi (*has-a*, “sahiptir”) tercih etme ilkesidir. GoF kitabının (1994) temel tavsiyelerindendir.

**Neden:**
- Kalıtım sıkı bağ kurar: üst sınıftaki değişiklik tüm alt sınıfları etkiler (*kırılgan taban sınıf* problemi).
- Derin hiyerarşiler kombinasyon patlaması yaratır (`FlyingRobot`, `SwimmingRobot`, `FlyingSwimmingRobot`…); kompozisyonda yetenek nesneleri birleştirilir.
- Parçalar çalışma anında değiştirilebilir ve tek tek test edilir.

```python
class Car:
    def __init__(self, engine, gps):
        self.engine, self.gps = engine, gps   # sahiptir
    def start(self): self.engine.start()      # devreder
```

**Kalıtım ne zaman doğru:** gerçek bir “bir türüdür” ilişkisi varsa ve Liskov ilkesine uyuyorsa ya da çatı (framework) bunu bekliyorsa.

**Ekosistemler:** Go ve Rust'ta sınıf kalıtımı yoktur; davranış arayüz/trait ve gömme ile birleştirilir. Unity'nin bileşen sistemi de kompozisyona dayanır.
""",
    ),
    # ------------------------------------------------------------ mimari
    _card(
        "mvc mvvm", "MVC ve MVVM",
        ("mvc", "mvvm", "model view controller", "model view viewmodel", "mvp deseni",
         "mvc mimarisi"),
        """
Arayüzlü uygulamalarda veriyi, mantığı ve görünümü ayıran mimari desenler:

**MVC (Model-View-Controller):** 1970'lerin sonunda Xerox PARC'ta Smalltalk için ortaya çıktı.
- **Model:** veri ve iş kuralları.
- **View:** kullanıcıya gösterim.
- **Controller:** kullanıcı girdisini alır, modeli günceller, uygun görünümü seçer.

Sunucu tarafı web çatıları (Ruby on Rails, ASP.NET MVC, Spring MVC, Laravel) bu ayrımı kullanır; Django kendi düzenine MTV (Model-Template-View) der.

**MVVM (Model-View-ViewModel):** Microsoft'un WPF için geliştirdiği desendir. **ViewModel** görünümün ihtiyaç duyduğu durumu ve komutları sunar; görünüm ona **veri bağlama (data binding)** ile bağlanır, böylece View neredeyse kodsuz kalır. WPF, .NET MAUI ve Android Jetpack (ViewModel + StateFlow/LiveData) bu fikri kullanır.

**MVP:** Presenter, görünümü bir arayüz üzerinden doğrudan günceller; test etmesi kolaydır.

**Tuzak:** her şeyi controller'a yığmak (“şişman controller”); iş kuralları modelde ya da servis katmanında olmalı.
""",
    ),
    _card(
        "bagimlilik enjeksiyonu", "Bağımlılık enjeksiyonu (DI)",
        ("bagimlilik enjeksiyonu", "dependency injection", "inversion of control",
         "kontrolun tersine cevrilmesi", "di container", "ioc container"),
        """
**Bağımlılık enjeksiyonu (Dependency Injection, DI)**, bir sınıfın ihtiyaç duyduğu nesneleri kendisinin oluşturması yerine onları dışarıdan, genelde kurucu parametresiyle almasıdır. Daha geniş ilke **kontrolün tersine çevrilmesidir (IoC)**: bağımlılıkları kimin oluşturacağına sınıf değil, dışarıdaki kod karar verir.

```python
class OrderService:
    def __init__(self, repo, mailer):          # dışarıdan gelir
        self.repo, self.mailer = repo, mailer

svc = OrderService(SqlRepo(db), SmtpMailer())  # canlı
svc = OrderService(FakeRepo(), FakeMailer())   # test
```

**Faydaları:** sınıflar gevşek bağlı olur, testte sahte (mock/fake) nesneler kolayca verilir, uygulama parçaları değiştirilebilir.

**Türleri:** kurucu enjeksiyonu (önerilen; bağımlılıklar görünür ve zorunlu), setter ve arayüz enjeksiyonu. **DI konteynerleri** nesne grafiğini otomatik kurar: Spring, ASP.NET Core, Angular, Dagger/Hilt.

**Tuzak:** konteyneri her yerden çağırıp nesne istemek (*service locator*) bağımlılıkları yeniden gizler. Kurucuda çok fazla bağımlılık, sınıfın çok iş yaptığının işaretidir.
""",
    ),
    _card(
        "mikroservis monolit", "Mikroservis ve monolit mimari",
        ("mikroservis", "mikroservisler", "mikro servis", "microservice", "microservices",
         "monolit", "monolith", "monolitik mimari"),
        """
**Monolit:** uygulamanın tamamı tek bir kod tabanı ve tek bir dağıtım birimidir. Geliştirmesi, test etmesi, hata ayıklaması ve dağıtması basittir; modüller arası çağrı ucuz bir fonksiyon çağrısıdır. Büyüdükçe derleme ve dağıtım yavaşlar, parçaları bağımsız ölçeklemek zorlaşır.

**Mikroservis:** uygulama, her biri tek bir iş yeteneğine sahip, kendi verisini yöneten ve ağ üzerinden (HTTP/REST, gRPC, mesaj kuyruğu) haberleşen küçük servislere bölünür. Her servis ayrı ekip tarafından ayrı dağıtılır ve ayrı ölçeklenir.

**Bedeli:** dağıtık sistem karmaşıklığı — ağ gecikmesi ve hataları, servisler arası veri tutarlılığı (dağıtık transaction yerine saga ve nihai tutarlılık), merkezi loglama ve izleme ihtiyacı, sürüm uyumu, operasyon yükü (konteyner, Kubernetes).

**Pratik öneri:** çoğu yeni proje için iyi modüllere ayrılmış bir monolitle (*modular monolith*) başla; ekip ve yük gerçekten gerektirdiğinde sınırları net modülleri servise ayır.

**Tuzak:** aynı veritabanını paylaşan ve birlikte dağıtılmak zorunda olan servisler, yani *dağıtık monolit*: iki dünyanın da kötü yanları.
""",
    ),
    _card(
        "katmanli mimari", "Katmanlı ve temiz mimari",
        ("katmanli mimari", "n katmanli mimari", "layered architecture", "temiz mimari",
         "clean architecture", "hexagonal architecture", "altigen mimari",
         "onion architecture"),
        """
**Katmanlı mimari**, uygulamayı sorumluluklara göre üst üste katmanlara ayırır; her katman yalnızca altındakini kullanır. Klasik üçlü:
1. **Sunum:** arayüz, HTTP controller'ları.
2. **İş mantığı (servis/domain):** kurallar ve kullanım senaryoları.
3. **Veri erişimi:** veritabanı ve dış servisler (repository).

**Temiz mimari** (Robert C. Martin), **altıgen mimari** (Ports & Adapters, Alistair Cockburn) ve **soğan mimarisi** aynı fikri güçlendirir: **bağımlılıklar içe doğru** akar. Merkezdeki iş kuralları veritabanını, web çatısını ya da arayüzü bilmez; dış dünyayla soyut arayüzler (port) üzerinden konuşur, somut uygulamalar (adapter) dışarıda takılır.

**Faydaları:** iş kuralları veritabanı ya da arayüz olmadan test edilir; çatı veya veritabanı değiştirmek merkezi etkilemez.

**Bedeli:** küçük projelerde dosya ve arayüz sayısı gereksiz artar; basit bir CRUD uygulaması için üç katman çoğu zaman yeter.

**Tuzak:** iş mantığının controller'lara sızması ya da yalnızca çağrıyı alt katmana ileten, hiçbir iş yapmayan katmanlar yığmak.
""",
    ),
    _card(
        "olay gudumlu mimari", "Olay güdümlü mimari (event-driven)",
        ("olay gudumlu mimari", "olay tabanli mimari", "event driven",
         "event driven architecture", "event sourcing", "cqrs"),
        """
**Olay güdümlü mimari**, bileşenlerin birbirini doğrudan çağırmak yerine **olay** yayınladığı (`OrderCreated`, `PaymentReceived`) ve ilgilenenlerin bu olaylara tepki verdiği tasarımdır. Yayınlayan, kimin dinlediğini bilmez; araya genelde bir mesaj aracısı (Kafka, RabbitMQ) girer.

**Faydaları:** gevşek bağ (yeni bir tüketici eklemek üreticiyi değiştirmez), bağımsız ölçekleme, yük patlamalarını tamponlama, gerçek zamanlı tepki.

**Bedeli:** akışı takip etmek zorlaşır (dağıtık izleme gerekir); **nihai tutarlılık** nedeniyle veriler bir süre tutarsız görünebilir; olay sırası ve tekrar teslim ayrıca ele alınmalıdır.

**İlgili desenler:**
- **Event sourcing:** durumu son hâliyle değil, onu üreten olayların değişmez dizisi olarak saklamak; olaylar yeniden oynatılabilir ve tam bir denetim izi verir.
- **CQRS:** yazma (komut) ve okuma (sorgu) modellerini ayırmak; okuma tarafı sorgulara göre hazırlanmış ayrı görünümler tutar.

**Tuzak:** olayları komut gibi kullanmak. `SendEmail` bir emirdir; olay geçmiş zamanda olmuş bir gerçeği bildirir (`EmailSent`). Olay şemalarının sürümlenmesini de baştan düşün.
""",
    ),
    # ------------------------------------------------------------ API ve iletişim
    _card(
        "rest api tasarimi", "REST API tasarımı",
        ("rest api", "restful", "restful api", "rest api tasarimi", "api tasarimi",
         "rest mimarisi", "idempotent", "idempotency"),
        """
**REST**, Roy Fielding'in 2000'deki doktora tezinde tanımladığı mimari tarzdır: her şey URL ile adreslenen bir **kaynaktır** ve standart HTTP metotlarıyla işlenir; sunucu istekler arasında istemci oturumu tutmaz (*stateless*).

**Kaynak odaklı URL'ler** (fiil değil isim, çoğul):
- `GET /users` listele · `GET /users/42` getir
- `POST /users` oluştur → `201 Created` + `Location` başlığı
- `PUT /users/42` tamamen değiştir · `PATCH /users/42` kısmen güncelle
- `DELETE /users/42` sil → `204 No Content`
- İlişkiler: `GET /users/42/orders`

**Durum kodları:** 200, 201, 204; 400 hatalı istek, 401 kimlik doğrulanmadı, 403 yetki yok, 404 bulunamadı, 409 çakışma, 422 doğrulama hatası, 429 çok fazla istek, 500 sunucu hatası.

**İdempotent:** aynı istek kaç kez gönderilirse gönderilsin sunucudaki sonuç aynıdır. GET, PUT ve DELETE idempotenttir, POST değildir; ödeme gibi işlemlerde tekrarı önlemek için `Idempotency-Key` başlığı kullanılır.

**İyi pratikler:** sayfalama (`?page=2&limit=20`), filtreleme, sürümleme (`/v1/`), tutarlı JSON hata gövdesi.

**Tuzak:** `/getUser` gibi fiilli uçlar ya da her hatada `200` dönmek.
""",
    ),
    _card(
        "graphql", "GraphQL",
        ("graphql", "graph ql", "graphql sorgusu", "graphql semasi", "apollo graphql"),
        """
**GraphQL**, Facebook'un 2012'de iç kullanım için geliştirip 2015'te açık kaynak yaptığı bir API sorgu dili ve çalışma zamanıdır. İstemci **tam olarak hangi alanlara ihtiyacı olduğunu** sorguda belirtir, sunucu yalnızca onları döndürür.

**Nasıl:** sunucu güçlü tipli bir **şema** tanımlar; genelde tek bir uç nokta (`POST /graphql`) vardır. Okuma için *query*, yazma için *mutation*, gerçek zamanlı akış için *subscription* kullanılır. Her alanı bir *resolver* fonksiyonu doldurur.

```graphql
query {
  user(id: 42) { name posts(last: 3) { title } }
}
```

**REST'e göre artıları:** fazla ya da eksik veri çekmeyi (over/under-fetching) önler, ilişkili veriyi tek istekte alır, şema belge ve tip üretimini otomatikleştirir.

**Eksileri:** HTTP önbelleklemesi zorlaşır, sorgu derinliği ve karmaşıklığı sınırlanmazsa sunucu yorulur, dosya yükleme ve alan bazlı yetkilendirme ek iş ister.

**Tuzak:** N+1 sorgu problemi — her kayıt için ayrı veritabanı sorgusu atan resolver'lar. Çözüm toplu yüklemedir (DataLoader).
""",
    ),
    _card(
        "websocket", "WebSocket",
        ("websocket", "websockets", "web socket", "socket io", "ws protokolu",
         "wss baglantisi"),
        """
**WebSocket**, istemci ile sunucu arasında tek bir TCP bağlantısı üzerinden **kalıcı ve çift yönlü (full-duplex)** iletişim sağlayan protokoldür (RFC 6455, 2011). HTTP'de istemci sorar, sunucu cevaplar; WebSocket'te bağlantı açıldıktan sonra iki taraf da istediği an mesaj gönderebilir.

**Nasıl:** bağlantı bir HTTP isteğiyle başlar (`Upgrade: websocket` başlığı, sunucu `101 Switching Protocols` döner), sonra hafif çerçevelerle (metin/ikili) sürer. Adresler `ws://`, şifreli olanlar `wss://` ile başlar.

```javascript
const ws = new WebSocket("wss://example.com/chat");
ws.onopen = () => ws.send("merhaba");
ws.onmessage = (e) => console.log(e.data);
```

**Ne zaman:** sohbet, çok oyunculu oyunlar, canlı skor ve borsa verisi, ortak düzenleme. Yalnızca sunucudan istemciye akış yetiyorsa **SSE (Server-Sent Events)** daha basittir.

**Tuzaklar:** bağlantı kopabilir, bu yüzden yeniden bağlanma ve ping/heartbeat gerekir; kalıcı bağlantılar yük dengeleyicide ek ayar ister. Socket.IO düz WebSocket değil, kendi protokolüdür; düz bir WebSocket istemcisi Socket.IO sunucusuna bağlanamaz.
""",
    ),
    _card(
        "grpc", "gRPC",
        ("grpc", "protocol buffers", "protobuf", "remote procedure call",
         "uzak prosedur cagrisi"),
        """
**gRPC**, Google'ın 2015'te açık kaynak yaptığı yüksek performanslı **uzak prosedür çağrısı (RPC)** çatısıdır. Başka bir makinedeki fonksiyonu, yerel bir fonksiyon çağırır gibi çağırırsın.

**Nasıl:** servis ve mesajlar `.proto` dosyasında **Protocol Buffers** ile tanımlanır; `protoc` derleyicisi birçok dil için istemci ve sunucu kodu üretir. Taşıma katmanı **HTTP/2**'dir ve mesajlar ikili (binary) kodlandığı için JSON'dan küçük ve hızlıdır.

```proto
service Users {
  rpc GetUser (UserRequest) returns (User);
}
message UserRequest { int32 id = 1; }
```

**Çağrı türleri:** tekli (unary), sunucu akışı, istemci akışı ve çift yönlü akış.

**Ne zaman:** mikroservisler arası iç iletişim, düşük gecikme, çok dilli sistemler, güçlü tipli sözleşme gereken yerler.

**Eksileri:** tarayıcıdan doğrudan çağrılamaz (gRPC-Web ve bir vekil sunucu gerekir), mesajlar insan tarafından okunmaz. Herkese açık API'lerde REST/JSON hâlâ daha yaygındır.

**Tuzak:** `.proto` içindeki alan numaralarını değiştirmek ya da yeniden kullanmak geriye uyumluluğu bozar; silinen alanı `reserved` olarak işaretle.
""",
    ),
    _card(
        "onbellek", "Önbellek (cache)",
        ("onbellek", "onbellekleme", "cache", "caching", "cache invalidation", "lru cache",
         "cache stratejileri"),
        """
**Önbellek (cache)**, pahalı bir işlemin (veritabanı sorgusu, ağ isteği, hesaplama) sonucunu daha hızlı erişilen bir yerde geçici olarak saklayıp tekrar istendiğinde oradan vermektir. Katmanlar: CPU önbellekleri, uygulama içi bellek (`functools.lru_cache`), dağıtık önbellek (Redis, Memcached), HTTP/tarayıcı önbelleği ve CDN.

**Stratejiler:**
- **Cache-aside:** uygulama önce önbelleğe bakar; yoksa veritabanından okuyup önbelleğe yazar (en yaygını).
- **Write-through:** her yazma hem önbelleğe hem veritabanına gider.
- **Write-back:** önce önbelleğe yazılır, veritabanına sonra toplu aktarılır; hızlıdır ama çökmede veri kaybı riski taşır.

**Tahliye (eviction):** LRU (en uzun süredir kullanılmayan), LFU (en az kullanılan), TTL ile süre dolumu.

**Zor kısım:** veri değişince önbelleği geçersiz kılmak (*cache invalidation*). Phil Karlton'a atfedilen ünlü söze göre bilgisayar biliminin iki zor işinden biridir; diğeri isimlendirmedir.

**Tuzaklar:** bayat veri göstermek, sınırsız büyüyen önbellek, popüler bir anahtarın süresi dolunca binlerce isteğin aynı anda veritabanına yığılması (*cache stampede*).
""",
    ),
    _card(
        "mesaj kuyrugu", "Mesaj kuyruğu (message queue)",
        ("mesaj kuyrugu", "message queue", "rabbitmq", "apache kafka", "amazon sqs",
         "pub sub", "publish subscribe", "yayinla abone ol"),
        """
**Mesaj kuyruğu**, servislerin birbirini doğrudan çağırmak yerine mesajları bir aracıya (*broker*) bırakıp oradan **eşzamansız** okumasını sağlayan ara katmandır. Üretici (*producer*) mesajı yazar, tüketici (*consumer*) hazır olduğunda işler.

**Faydaları:** servisleri ayrıştırır (tüketici çökerse mesajlar bekler), yük patlamalarını tamponlar, ağır işleri arka plana iter (e-posta gönderme, video işleme), tüketici sayısını artırarak yatay ölçekleme sağlar.

**Modeller:**
- **Noktadan noktaya (kuyruk):** her mesajı tek bir tüketici işler.
- **Yayınla-abone ol (pub/sub):** bir mesaj, konuya (*topic*) abone olan herkese gider.

**Araçlar:** RabbitMQ (AMQP, esnek yönlendirme), Apache Kafka (kalıcı, yüksek hacimli ve yeniden okunabilir olay günlüğü), Amazon SQS, Redis Streams, NATS.

**Teslim garantileri:** *at-most-once* (kaybolabilir), *at-least-once* (tekrar gelebilir; en yaygını), *exactly-once* (zor ve maliyetli).

**Tuzak:** at-least-once teslimde aynı mesaj iki kez gelebilir; tüketicileri idempotent yaz (ör. işlenen mesaj kimliklerini kaydet). İşlenemeyen mesajlar için bir *dead letter queue* kur.
""",
    ),
    _card(
        "loglama izleme", "Loglama ve izleme (observability)",
        ("loglama", "logging", "log tutma", "log seviyeleri", "monitoring", "observability",
         "gozlemlenebilirlik", "uygulama izleme"),
        """
**Loglama**, uygulamanın çalışırken olayları kaydetmesidir; **izleme (monitoring)** ise sistemin sağlığını sürekli ölçüp sorun olunca alarm vermektir. **Gözlemlenebilirliğin (observability)** üç sütunu:
- **Loglar:** zaman damgalı olay kayıtları.
- **Metrikler:** sayısal zaman serileri (istek/sn, hata oranı, gecikme, CPU).
- **İzler (traces):** bir isteğin servisler arasındaki yolculuğu (OpenTelemetry, Jaeger).

**Log seviyeleri:** `DEBUG` < `INFO` < `WARNING` < `ERROR` < `CRITICAL`; canlı ortamda genelde INFO ve üstü tutulur.

```python
import logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)
log.info("sipariş oluşturuldu id=%s", order_id)
```

**İyi pratikler:** yapılandırılmış (JSON) loglar, her isteğe bir *correlation id*, `print` yerine log kütüphanesi, merkezi toplama (ELK, Loki) ve metrik/alarm (Prometheus + Grafana).

**Tuzaklar:** parola, token ve kişisel veriyi loglamak; döngü içinde aşırı log ile diski doldurmak; hatayı loglayıp sessizce yutmak.
""",
    ),
    _card(
        "ozellik bayragi", "Özellik bayrağı (feature flag)",
        ("feature flag", "feature flags", "feature toggle", "ozellik bayragi"),
        """
**Özellik bayrağı (feature flag / toggle)**, bir özelliği kodu yeniden dağıtmadan çalışma anında açıp kapatmayı sağlayan koşuldur: `if flags.enabled("new_checkout"):`.

**Kullanımları:**
- **Dağıtımı yayından ayırmak:** yarım özellik kapalı bayrakla ana dala birleştirilir (trunk-based geliştirme), hazır olunca açılır.
- **Kademeli yayın (canary):** önce kullanıcıların %1'ine, sonra %10'una, sonra herkese.
- **A/B testi:** iki varyantı gerçek kullanıcılarla karşılaştırmak.
- **Acil kapatma (kill switch):** sorun çıkaran özelliği saniyeler içinde kapatmak.
- **Hedefleme:** yalnızca beta kullanıcılarına ya da belirli müşterilere açmak.

**Nasıl:** en basit hâli bir yapılandırma dosyası ya da ortam değişkenidir; büyük ölçekte uzaktan yönetilen servisler (LaunchDarkly, Unleash, Flagsmith) kullanıcı bazlı kurallar sunar.

**Tuzaklar:** işi biten bayrakları silmemek — kod `if` yığınına döner ve test edilmemiş kombinasyonlar oluşur. Her bayrağa bir sahip ve kaldırma tarihi ver; hem açık hem kapalı yolu test et.
""",
    ),
    # ------------------------------------------------------------ eşzamanlılık
    _card(
        "surec is parcacigi", "Süreç (process) ve iş parçacığı (thread)",
        ("thread", "is parcacigi", "coklu is parcacigi", "multithreading", "multiprocessing",
         "process vs thread", "process ve thread", "surec ve is parcacigi"),
        """
**Süreç (process)**, çalışan bir programın işletim sistemindeki örneğidir: kendi sanal adres alanı, açık dosyaları ve kaynakları vardır. **İş parçacığı (thread)** bir sürecin içindeki yürütme akışıdır; aynı süreçteki thread'ler belleği (heap, global değişkenler) **paylaşır**, her birinin kendi yığını (stack) ve yazmaçları vardır.

| | Süreç | Thread |
|---|---|---|
| Bellek | ayrı, izole | ortak |
| Oluşturma maliyeti | yüksek | düşük |
| İletişim | IPC (pipe, soket, paylaşımlı bellek) | ortak değişkenler |
| Çökme etkisi | yalnızca kendisi | bütün süreç |

**Ne zaman:** izolasyon ve dayanıklılık gerekiyorsa süreç; ortak veriyle hızlı iş birliği gerekiyorsa thread. Çok sayıda G/Ç beklemesi için async de bir seçenektir.

**Python notu:** CPython'daki GIL yüzünden saf Python kodu aynı anda tek thread'de çalışır; CPU yoğun iş için `multiprocessing`, G/Ç için `threading` ya da `asyncio` kullanılır (3.13 ile deneysel GIL'siz derleme de geldi).

**Tuzak:** ortak veriye kilitsiz erişmek yarış durumuna yol açar.
""",
    ),
    _card(
        "eszamanlilik paralellik", "Eşzamanlılık (concurrency) ve paralellik",
        ("concurrency", "parallelism", "concurrency vs parallelism", "eszamanlilik ve paralellik",
         "eszamanli programlama", "paralel programlama", "paralel hesaplama"),
        """
**Eşzamanlılık (concurrency)**, birden çok işin aynı zaman diliminde **ilerlemesini** yönetmektir; işler dilimlenerek tek çekirdekte bile sırayla yürüyebilir. **Paralellik (parallelism)** ise işlerin **fiziksel olarak aynı anda**, birden fazla çekirdekte ya da makinede çalışmasıdır. Rob Pike'ın ayrımıyla: eşzamanlılık bir yapı kurma biçimi, paralellik bir yürütme biçimidir.

**Araçlar:**
- Eşzamanlılık: async/await ve olay döngüsü, coroutine'ler, goroutine'ler, thread'ler.
- Paralellik: çoklu süreç, thread havuzu, SIMD, GPU, dağıtık hesaplama (MapReduce, Spark).

**Hangisi ne zaman:** G/Ç beklemesi baskınsa (ağ, disk) eşzamanlılık yeter; CPU yoğun hesapta hız için paralellik gerekir.

**Amdahl yasası:** programın paralelleştirilemeyen kısmı hızlanmayı sınırlar. İşin %10'u seri ise çekirdek sayısı ne olursa olsun en fazla **10 kat** hızlanma elde edilir.

**Tuzak:** paralel kod her zaman daha hızlı değildir; iş parçaları çok küçükse thread/süreç oluşturma ve senkronizasyon maliyeti kazancı yer.
""",
    ),
    _card(
        "mutex semafor", "Mutex ve semafor",
        ("mutex", "mutex kilidi", "semafor", "semaphore", "spinlock", "karsilikli dislama",
         "mutual exclusion", "critical section"),
        """
Eşzamanlı programlamada ortak bir kaynağa erişimi düzenleyen senkronizasyon araçları:

**Mutex (mutual exclusion — karşılıklı dışlama):** aynı anda yalnızca **bir** iş parçacığının kritik bölgeye girmesine izin veren kilit. Kilidi alan thread onu bırakana kadar diğerleri bekler; kilidi yalnızca onu alan thread bırakır (sahiplik).

**Semafor:** bir sayaçtır. `acquire` (P/wait) sayacı azaltır, sıfırsa bekletir; `release` (V/signal) artırır. Sayaç N ise aynı anda en fazla **N** thread kaynağa erişir; ör. veritabanı bağlantılarını 10 ile sınırlamak. İkili semafor (0/1) mutex'e benzer ama sahiplik kavramı yoktur. Kavram 1960'larda Edsger Dijkstra'nın çalışmalarından gelir.

```python
import threading
lock = threading.Lock()
counter = 0
with lock:              # kritik bölge
    counter += 1
pool = threading.Semaphore(10)
```

**Tuzaklar:** kilidi bırakmayı unutmak (her zaman `with` ya da `try/finally`), kilitleri farklı sırada almak (deadlock), kritik bölgeyi gereğinden büyük tutup paralelliği öldürmek. Okuma ağırlıklı işlerde okuyucu-yazıcı kilidi daha verimlidir.
""",
    ),
    _card(
        "olumcul kilitlenme", "Deadlock (ölümcül kilitlenme)",
        ("deadlock", "deadlocks", "dead lock", "olumcul kilitlenme", "karsilikli kilitlenme",
         "coffman kosullari", "livelock"),
        """
**Deadlock (ölümcül kilitlenme)**, iki ya da daha fazla iş parçacığının veya sürecin, her birinin diğerinin tuttuğu kaynağı beklemesi yüzünden **sonsuza kadar** beklemesidir. Örnek: T1 önce A'yı sonra B'yi kilitler, T2 önce B'yi sonra A'yı; ikisi de ilk kilidi alınca birbirini bekler.

**Coffman koşulları** (dördü birlikte gerekir):
1. Karşılıklı dışlama: kaynak paylaşılamaz.
2. Tut ve bekle: kaynak tutarken başka kaynak beklenir.
3. Zorla geri alınamama (no preemption).
4. Döngüsel bekleme.

**Önleme:** koşullardan birini kır. En pratik yol, kilitleri **her yerde aynı sırayla** almaktır (döngüsel bekleme kalkar). Ayrıca zaman aşımlı kilit (`lock.acquire(timeout=1)`), gerekli kilitleri tek seferde almak, kilit sayısını ve süresini azaltmak işe yarar.

**Veritabanında:** iki transaction satırları ters sırayla kilitlerse veritabanı birini kurban seçip geri alır (MySQL: “Deadlock found when trying to get lock”); uygulama o transaction'ı yeniden denemelidir.

**Livelock** benzer bir durumdur: thread'ler beklemez ama birbirine yol verirken hiç ilerleyemez.
""",
    ),
    _card(
        "yaris durumu", "Yarış durumu (race condition)",
        ("race condition", "race conditions", "yaris durumu", "yaris kosulu", "data race",
         "veri yarisi"),
        """
**Yarış durumu (race condition)**, programın sonucunun eşzamanlı çalışan iş parçacıklarının ya da süreçlerin **hangi sırayla** çalıştığına bağlı olması ve bu sıranın kontrol edilmemesidir. Hata rastgele ortaya çıkar; testte görünmeyip canlıda patlayabilir.

**Klasik örnek:** `count += 1` tek adım gibi görünür ama *oku → artır → yaz* adımlarından oluşur. İki thread aynı anda 5'i okur, ikisi de 6 yazar; bir artış kaybolur.

**Data race:** en az biri yazan iki thread'in aynı belleğe senkronizasyonsuz erişmesidir; C ve C++'ta tanımsız davranıştır. Rust güvenli kodda bunu derleme anında engeller.

**Çözümler:**
- Kritik bölgeyi kilitle (mutex, `synchronized`, `lock`).
- Atomik işlemler kullan (`AtomicInteger`, `std::atomic`).
- Paylaşılan değişken durumdan kaçın: değişmez veri, mesajlaşma (kanallar, kuyruklar).
- Veritabanında transaction ya da `UPDATE ... SET n = n + 1` gibi atomik sorgu.

**Kontrol et, sonra yap (TOCTOU):** “dosya yoksa oluştur” iki adımda yapılırsa arada başkası oluşturabilir; atomik API kullan (Python'da `open(path, "x")`).

**Araçlar:** ThreadSanitizer (`-fsanitize=thread`), Go'da `go run -race`.
""",
    ),
    _card(
        "async await", "async/await ve eşzamansız programlama",
        ("async await", "async", "await", "asenkron programlama", "eszamansiz programlama",
         "asynchronous programming", "event loop", "olay dongusu"),
        """
**Eşzamansız (asenkron) programlama**, uzun süren bir G/Ç işlemini (ağ isteği, dosya, veritabanı) beklerken programın başka işler yapabilmesidir. **async/await** bunu yukarıdan aşağı okunan sıradan kod gibi yazmayı sağlar; 2012'de C# 5.0 ile yaygınlaştı, bugün JavaScript, Python, Rust ve Kotlin'de benzeri vardır.

**Nasıl:** `async` fonksiyon bir görev (Promise, Task, coroutine, Future) döndürür. `await`, sonuç hazır olana kadar o fonksiyonu askıya alır ve kontrolü **olay döngüsüne** (event loop) bırakır; döngü bu arada diğer görevleri çalıştırır. Çoğu zaman tek thread yeter.

```python
import asyncio
async def fetch(i):
    await asyncio.sleep(1)          # G/Ç beklemesi
    return i
async def main():
    print(await asyncio.gather(*(fetch(i) for i in range(3))))
asyncio.run(main())                 # toplam ~1 sn, 3 değil
```

**Ne zaman:** çok sayıda eşzamanlı G/Ç (web sunucusu, tarayıcı, sohbet botu). CPU yoğun iş olay döngüsünü kilitler; ona süreç ya da thread gerekir.

**Tuzaklar:** `await` unutmak (Python'da coroutine hiç çalışmaz, JS'te sonuç yerine Promise gelir), async kodda `time.sleep` gibi bloklayan çağrı, JS'te `forEach` içindeki `await`'in beklenmemesi (`for...of` kullan).
""",
    ),
    # ------------------------------------------------------------ bellek ve çalışma zamanı
    _card(
        "cop toplama", "Çöp toplama (garbage collection)",
        ("garbage collection", "garbage collector", "cop toplayici", "cop toplama nedir",
         "cop toplama nasil calisir", "cop toplama mekanizmasi", "referans sayimi", "gc nedir"),
        """
**Çöp toplama (GC)**, programın artık erişemediği nesnelerin belleğini çalışma zamanının otomatik olarak bulup serbest bırakmasıdır; programcı `free`/`delete` çağırmaz. Java, C#, Go, JavaScript ve Python'da vardır; C ve C++'ta yoktur, Rust ise belleği, derleme anında denetlenen sahiplik kurallarıyla yönetir.

**Yöntemler:**
- **Referans sayımı:** her nesnenin kaç referansı olduğu tutulur, sayı sıfıra inince nesne hemen silinir (CPython, Swift ARC). Döngüsel referansları tek başına toplayamaz; CPython bunun için ek bir döngü toplayıcı çalıştırır.
- **İşaretle ve süpür (mark & sweep):** köklerden (stack'teki yerel değişkenler, global değişkenler) ulaşılabilen nesneler işaretlenir, geri kalanı silinir.
- **Kuşaksal (generational) GC:** çoğu nesne genç ölür; genç nesneler sık, yaşlılar seyrek taranır (JVM, .NET).

**Bedeli:** ek bellek ve CPU; bazı toplayıcılarda programın kısa süre durması (*stop-the-world*). Modern toplayıcılar (G1, ZGC, Go'nun eşzamanlı GC'si) bu duraklamaları çok kısaltır.

**Tuzak:** GC bellek sızıntısını tamamen önlemez; hâlâ erişilebilir durumdaki gereksiz nesneler (sınırsız önbellek, kaldırılmamış dinleyici) asla toplanmaz.
""",
    ),
    _card(
        "bellek sizintisi", "Bellek sızıntısı (memory leak)",
        ("bellek sizintisi", "memory leak", "memory leaks", "hafiza sizintisi", "bellek kacagi"),
        """
**Bellek sızıntısı**, programın artık ihtiyaç duymadığı belleği geri vermemesi ve bellek kullanımının zamanla sürekli artmasıdır. Kısa çalışan programlarda fark edilmez; sunucu, oyun ya da uzun süre açık kalan uygulamalarda yavaşlamaya ve sonunda bellek yetersizliğinden çökmeye (OOM) yol açar.

**Nedenleri:**
- **Elle yönetimde (C/C++):** `malloc`/`new` ile alınıp `free`/`delete` edilmeyen bellek; hata yolunda erken `return`.
- **GC'li dillerde:** nesneye hâlâ bir referans kalması — sınırsız büyüyen önbellek ya da global liste, kaldırılmayan olay dinleyicileri ve zamanlayıcılar (`setInterval`), büyük nesneleri tutan closure'lar.
- **Referans sayımında:** döngüsel referanslar (Swift'te `weak` ile kırılır).
- Kapatılmayan dosya, soket ve veritabanı bağlantıları (kaynak sızıntısı).

**Tespit:** bellek grafiğini zaman içinde izle; araçlar: Valgrind, AddressSanitizer/LeakSanitizer, Chrome DevTools heap snapshot, Python `tracemalloc`.

**Önleme:** C++'ta RAII ve akıllı işaretçiler (`std::unique_ptr`), Python'da `with`, C#'ta `using`, Java'da try-with-resources; önbelleklere boyut sınırı (LRU) koy.
""",
    ),
    _card(
        "stack heap bellek", "Stack ve heap bellek",
        ("stack vs heap", "stack ve heap", "stack heap farki", "stack bellek", "heap bellek",
         "dinamik bellek tahsisi", "heap allocation"),
        """
Programın iki temel bellek bölgesi:

**Stack (çağrı yığını):** her fonksiyon çağrısında yerel değişkenler, parametreler ve dönüş adresi için bir çerçeve (*frame*) eklenir; fonksiyon dönünce otomatik silinir (LIFO). Ayırma neredeyse bedavadır, önbellek dostudur. Boyutu sınırlıdır (genelde thread başına 1-8 MB); çok derin özyineleme **stack overflow** verir.

**Heap (öbek):** boyutu çalışma anında belli olan ya da fonksiyondan daha uzun yaşaması gereken veri için kullanılır. `malloc`/`new` ile alınır; serbest bırakma elle (C/C++), GC ile (Java, C#, Go, Python) ya da sahiplikle (Rust) olur. Daha yavaştır ve parçalanabilir, ama büyüktür.

| | Stack | Heap |
|---|---|---|
| Ömür | fonksiyon kapsamı | elle, GC ya da sahiplik |
| Hız | çok hızlı | daha yavaş |
| Boyut | küçük, sınırlı | büyük, esnek |

**Tuzak:** C/C++'ta yerel değişkenin adresini döndürmek; fonksiyon bitince o çerçeve geçersizdir (*dangling pointer*). Not: veri yapısı olan “stack” ve “heap” ile bu bellek bölgeleri aynı şey değildir.
""",
    ),
    _card(
        "isaretci referans", "İşaretçi (pointer) ve referans",
        ("isaretci ve referans", "pointer ve referans", "pointer vs reference",
         "pass by reference", "pass by value", "referans ile gecirme", "deger ile gecirme",
         "referans tipi"),
        """
**İşaretçi (pointer)**, başka bir değişkenin **bellek adresini** tutan değişkendir (C, C++, Go). Başka bir adrese yönlendirilebilir, `NULL`/`nullptr` olabilir, C/C++'ta üzerinde aritmetik yapılabilir ve değere `*p` ile açıkça erişilir.

**Referans (C++)**, var olan bir değişkene verilen **ikinci isimdir**: tanımlanırken bağlanmalıdır, sonradan başka nesneye yönlendirilemez, null olamaz ve otomatik çözülür.

```cpp
int x = 5;
int* p = &x;  *p = 6;   // işaretçi ile değiştir
int& r = x;   r = 7;    // referans: x artık 7
```

**Parametre geçirme:** *değerle* (pass by value) kopya gider, fonksiyon orijinali değiştiremez; *referansla* (pass by reference) orijinal değiştirilebilir.

**Java, Python, JavaScript ve C#'ta** nesne değişkenleri nesneye referans tutar ama bu referansın kendisi **değerle** geçirilir: fonksiyon içinde nesneyi değiştirmek (`items.append(1)`) dışarıda görünür, değişkene yeni nesne atamak (`items = []`) görünmez. C#'ta `ref` ile gerçek referansla geçirme de mümkündür.

**Tuzaklar:** sarkan (dangling) işaretçi, null işaretçiyi çözme, serbest bırakılmış belleği kullanma (use-after-free).
""",
    ),
    # ------------------------------------------------------------ dil kavramları
    _card(
        "derleyici yorumlayici", "Derleyici, yorumlayıcı ve JIT",
        ("derleyici", "compiler", "interpreter", "derleyici ve yorumlayici", "yorumlanan dil",
         "derlenen dil", "jit", "just in time"),
        """
**Derleyici (compiler)**, kaynak kodun tamamını çalıştırmadan önce makine koduna (ya da ara koda) çevirir: C, C++, Rust, Go. Çıktı doğrudan çalışan hızlı bir dosyadır ve birçok hata derleme anında yakalanır; ama her değişiklikte derleme beklenir ve ikili dosya platforma özgüdür.

**Yorumlayıcı (interpreter)**, kodu önceden makine koduna çevirmeden okuyup anında çalıştırır; Bash gibi kabuk betikleri en saf örnektir. Hızlı deneme ve taşınabilirlik sağlar, genelde daha yavaştır.

**Gerçekte çoğu dil karışıktır:**
- **Bayt kod + sanal makine:** Java ve C# önce bayt koda (JVM bytecode, .NET IL) derlenir; CPython da kaynak kodu bayt koda çevirip yorumlar.
- **JIT (Just-In-Time):** sanal makine, sık çalışan (*sıcak*) kodu çalışma sırasında makine koduna derler ve çalışma anı bilgisiyle optimize eder: JVM HotSpot, .NET, JavaScript V8, PyPy, LuaJIT. Isınma süresi ve ek bellek ister.
- **AOT (Ahead-Of-Time):** normalde JIT kullanan dilleri önceden derlemek (GraalVM Native Image, .NET Native AOT); açılış hızlanır.

**Tuzak:** “derlenen dil hızlı, yorumlanan yavaş” genellemesi. Bu, dilin değil uygulamanın (implementation) özelliğidir; Python'un da derleyen uygulamaları (PyPy, Cython) vardır.
""",
    ),
    _card(
        "statik dinamik tipleme", "Statik ve dinamik tipleme",
        ("statik tipleme", "dinamik tipleme", "static typing", "dynamic typing", "tip sistemi",
         "type system", "guclu tipleme", "zayif tipleme"),
        """
**Statik tipleme:** değişkenlerin tipi **derleme anında** bilinir ve denetlenir (Java, C#, C++, Rust, Go, TypeScript). Tip hataları program çalışmadan yakalanır, IDE tamamlama ve refactoring güçlüdür; karşılığında daha fazla tip yazılır (tip çıkarımı — `var`, `let`, `auto` — bunu azaltır).

**Dinamik tipleme:** tip değere aittir ve **çalışma anında** denetlenir (Python, JavaScript, Ruby, PHP, Lua). Hızlı prototipleme ve esneklik sağlar; tip hatası ancak o satır çalışınca ortaya çıkar.

**Güçlü / zayıf tipleme** ayrı bir eksendir: dilin örtük tip dönüşümlerine ne kadar izin verdiği.
- Python güçlü ve dinamik: `"1" + 1` → `TypeError`.
- JavaScript zayıf ve dinamik: `"1" + 1` → `"11"`, `"5" * 2` → `10`.
- C statik ama görece zayıf: örtük sayı dönüşümleri ve işaretçi dönüşümleri serbesttir.

**Ara yol — kademeli tipleme:** Python tip ipuçları (`def f(x: int) -> str`) ile mypy/pyright, JavaScript yerine TypeScript.

**Tuzak:** Python tip ipuçları çalışma anında denetlenmez; onları yalnızca araçlar ve IDE okur.
""",
    ),
    _card(
        "fonksiyonel programlama", "Fonksiyonel programlama",
        ("fonksiyonel programlama", "functional programming", "saf fonksiyon", "pure function",
         "map filter reduce", "higher order function", "yuksek mertebeden fonksiyon"),
        """
**Fonksiyonel programlama (FP)**, programı durumu değiştiren komutlar yerine **fonksiyonların bileşimi** olarak kuran paradigmadır. Kökleri lambda hesabına dayanır; Haskell, Elixir, Clojure, F# ve OCaml tipik FP dilleridir, ama JavaScript, Python, Kotlin, Rust ve C# da FP özelliklerini destekler.

**Temel kavramlar:**
- **Saf fonksiyon:** aynı girdiye hep aynı çıktıyı verir ve yan etkisi yoktur (dosyaya, global değişkene, ekrana dokunmaz).
- **Değişmezlik:** veri yerinde değiştirilmez, yenisi üretilir.
- **Yüksek mertebeden fonksiyonlar:** fonksiyonlar değişkene atanır, parametre olarak geçer, döndürülür (`map`, `filter`, `reduce`).
- **Bileşim:** döngü yerine dönüşüm zincirleri ve özyineleme.

```javascript
const total = orders
  .filter(o => o.paid)
  .map(o => o.price)
  .reduce((a, b) => a + b, 0);
```

**Faydaları:** test etmesi ve üzerinde akıl yürütmesi kolay kod, paralelleştirmeye uygunluk, daha az durum hatası. **Bedeli:** kopyalama maliyeti (kalıcı veri yapıları azaltır) ve öğrenme eğrisi.

**Tuzak:** `map` içinde yan etki (API çağrısı, dışarıdaki değişkeni değiştirme) yapmak FP'nin faydasını yok eder.
""",
    ),
    _card(
        "closure", "Closure (kapanım)",
        ("closure", "closures", "kapanim", "lexical scope", "sozcuksel kapsam", "kapsam zinciri"),
        """
**Closure (kapanım)**, bir fonksiyonun tanımlandığı kapsamdaki değişkenleri, **o kapsam sona erdikten sonra da** hatırlayıp kullanabilmesidir. Fonksiyon, çevresindeki değişkenlere bir bağ taşır (*sözcüksel kapsam — lexical scope*).

```javascript
function makeCounter() {
  let count = 0;
  return () => ++count;   // count'u yakalar
}
const next = makeCounter();
next(); next();            // ikinci çağrı 2 döndürür
```

**Kullanım alanları:** özel (private) durum saklama, fabrika fonksiyonları, geri çağrılar (callback) ve olay işleyicileri, kısmi uygulama, dekoratörler.

**Klasik tuzak, geç bağlama:** döngüde oluşturulan closure'lar değişkenin o anki *değerini* değil, değişkenin kendisini yakalar.
- JavaScript'te `var` ile kurulan `for` döngüsünde tüm fonksiyonlar son değeri görür; çözüm `let`.
- Python'da `[lambda: i for i in range(3)]` listesindeki her fonksiyon 2 döndürür; çözüm `lambda i=i: i`.

**Diğer tuzaklar:** gereksiz büyük nesneleri yakalayıp bellekte tutmak; Python'da iç fonksiyondan dıştaki değişkeni değiştirmek için `nonlocal` gerekir.
""",
    ),
    _card(
        "generics", "Generics (genel tipler)",
        ("generics", "generic tipler", "generic sinif", "jenerik tipler", "jenerik programlama",
         "tip parametresi", "type parameter", "parametrik polimorfizm"),
        """
**Generics**, bir sınıfı, arayüzü ya da fonksiyonu belirli bir tipe bağlamadan **tip parametresiyle** yazmaktır; tip kullanım anında verilir. Böylece tek bir `List<T>` hem `List<String>` hem `List<User>` olur ve tip güvenliği korunur (parametrik çok biçimlilik).

```java
static <T extends Comparable<T>> T max(T a, T b) {
    return a.compareTo(b) >= 0 ? a : b;
}
```

**Faydaları:** kod tekrarı olmadan tip güvenliği; çalışma anındaki tür dönüşümü (cast) hataları yerine derleme hatası.

**Dillerde farklar:**
- **Java:** *tip silme (type erasure)* — tip argümanları derlemeden sonra silinir, çalışma anında bilinmez; `new T()` yazılamaz, `List<int>` yerine `List<Integer>` kullanılır.
- **C#:** tip bilgisi çalışma anında korunur (reified generics).
- **C++ şablonları ve Rust:** her tip için ayrı kod üretilir (monomorfizasyon); hızlıdır ama ikili dosya büyür.
- **Go** 1.18 (2022) ile generics kazandı; TypeScript'te `function first<T>(xs: T[]): T`.

**Kısıtlar:** `T extends Comparable<T>` (Java), `where T : IComparable<T>` (C#), `T: Ord` (Rust).

**Tuzak:** her şeyi generic yapmak okunabilirliği düşürür; en az iki gerçek kullanım olduğunda genelleştir.
""",
    ),
    _card(
        "degismezlik", "Değişmezlik (immutability)",
        ("immutability", "immutable", "degismezlik", "degismez nesne", "degistirilemez nesne",
         "mutable immutable", "mutable ve immutable"),
        """
**Değişmez (immutable) nesne**, oluşturulduktan sonra durumu değiştirilemeyen nesnedir; “değişiklik” yeni bir nesne üretir. Örnekler: Python'da `str`, `tuple`, `frozenset`; Java ve C#'ta `String`; Java `record`; Kotlin'de `val` ve `data class` ile `copy()`.

**Faydaları:**
- Thread'ler arasında kilitsiz ve güvenle paylaşılır; yarış durumu oluşmaz.
- Akıl yürütmesi kolaydır: bir fonksiyona verdiğin nesne arkandan değişmez.
- Hash tablosu ve önbellek anahtarı olarak kullanılabilir.
- Geri alma (undo) ve değişiklik tespiti kolaylaşır; React ve Redux durum güncellemelerinde buna dayanır.

**Bedeli:** her değişiklikte kopya; büyük yapılarda yapısal paylaşım kullanan kalıcı veri yapıları (Clojure, Immutable.js) bunu azaltır.

**Tuzaklar:**
- JavaScript'te `const` değişmezlik değildir: değişken yeniden atanamaz ama `const arr = []; arr.push(1)` çalışır. Sığ dondurma için `Object.freeze`.
- Değişmezlik çoğu dilde sığdır: değişmez bir `tuple` içindeki liste yine değiştirilebilir.
""",
    ),
    # ------------------------------------------------------------ araçlar ve bakım
    _card(
        "linter formatter", "Linter ve formatter",
        ("linter", "formatter", "kod bicimlendirici", "statik analiz", "static analysis",
         "eslint", "prettier"),
        """
**Linter**, kodu çalıştırmadan inceleyip olası hataları, şüpheli yapıları ve stil ihlallerini bulan **statik analiz** aracıdır: kullanılmayan değişken, tanımsız isim, erişilemeyen kod, koşulda `==` yerine `=` gibi. **Formatter** ise yalnızca biçimi (girinti, boşluk, satır uzunluğu, tırnaklar) otomatik ve tutarlı hâle getirir; davranışı değiştirmez.

**Yaygın araçlar:**
- Python: Ruff, Pylint, Flake8 · biçim: Black, Ruff · tip denetimi: mypy, pyright
- JavaScript/TypeScript: ESLint · biçim: Prettier
- Go: `go vet`, staticcheck · biçim: `gofmt`
- Rust: `cargo clippy` · biçim: `rustfmt`
- C/C++: clang-tidy · biçim: clang-format

**Nasıl kullanılır:** editörde kaydederken çalıştır, commit öncesi kancada (pre-commit) ve CI'da zorunlu tut; kurallar depodaki yapılandırma dosyasında (`pyproject.toml`, `eslint.config.js`, `.editorconfig`) dursun.

**Fayda:** kod incelemesindeki boşluk/virgül tartışmalarını bitirir, basit hataları erkenden yakalar.

**Tuzak:** eski bir projede yüzlerce uyarıyı birden açmak; ekip uyarıları görmezden gelmeye alışır. Kuralları kademeli aç ve uyarı sayısını sıfırda tut.
""",
    ),
    _card(
        "teknik borc", "Teknik borç (technical debt)",
        ("teknik borc", "teknik borclanma", "technical debt", "tech debt"),
        """
**Teknik borç**, bugün hızlı ilerlemek için seçilen kestirme çözümlerin ileride ödenecek ek maliyetidir. Benzetmeyi Ward Cunningham 1992'de yaptı: borç gibi **faiz** işler; kötü yapının üzerine eklenen her özellik biraz daha yavaş ve riskli olur.

**Kaynakları:** acele teslim, eksik test, kopyala-yapıştır, eskimiş bağımlılıklar, belgelenmemiş kararlar, artık ihtiyaca uymayan bir mimari, ekipte bilgi kaybı.

**Türleri:** *bilinçli* borç (“önce yayına çıkalım, sonra düzeltiriz” — planlıysa makul bir karardır) ve *bilinçsiz* borç (bilgi ya da özen eksikliğinden doğar).

**Yönetimi:**
- Borcu görünür kıl: iş listesinde kayıt, kod içinde açıklamalı `TODO`.
- Her sprintte zamanın bir kısmını geri ödemeye ayır.
- İzci kuralı: dokunduğun kodu bulduğundan biraz daha temiz bırak.
- Riskli bölgeleri önce testlerle sar, sonra refactoring yap.

**Tuzak:** borcu hiç ödememek (sonunda her değişiklik korkutucu hâle gelir) ya da tersine, iş değeri üretmeden her şeyi sıfırdan yazmaya kalkmak; büyük yeniden yazımlar çoğu zaman planlanandan çok daha uzun sürer.
""",
    ),
]
