"""nexus/answer.py — her soruya cevap veren yerel motor.

Dış model kullanmadan, kendi veri katmanlarıyla cevap üretir.
Sıra: niyet tespiti -> bilgi tabanı araması -> morfolojik çözümleme -> yapılı cevap.
`answer()` asla boş dönmez ve asla sadece "bilmiyorum" demez.
"""

from __future__ import annotations

import ast
import datetime as _dt
import math
import operator
import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from . import facts as FA
from . import morphology as MO
from .models import NexusModel, default_model
from . import wordbank as WB

# ---------------------------------------------------------------- yardımcılar

_PUNCT = ".,;:!?()[]{}\"'`“”‘’…—–-"


_GUNLER = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")

_TR_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def norm(s: str) -> str:
    """Türkçe harfleri koruyarak küçültür ve noktalama temizler."""
    s = MO.tr_lower(s or "")
    for ch in _PUNCT:
        s = s.replace(ch, " ")
    return re.sub(r"\s+", " ", s).strip()


def fold(s: str) -> str:
    """Eşleştirme için ASCII'ye indirger: 'teşekkürler' -> 'tesekkurler'."""
    return norm(s).translate(_TR_FOLD)


def tokens(s: str) -> List[str]:
    return [t for t in fold(s).split() if t]


def _stem(t: str) -> str:
    """Sorgu kelimesini kaba köke indirger (ekleri atar)."""
    if t in MO.ROOTS:
        return t
    for cut in range(0, min(5, len(t) - 2)):
        cand = t[: len(t) - cut]
        if cand in MO.ROOTS:
            return cand
    return t


# ---------------------------------------------------------------- bilgi tabanı

@dataclass(frozen=True)
class Entry:
    topic: str
    keys: Tuple[str, ...]
    body: str


KB: List[Entry] = [
    # --- kimlik / davranış
    Entry("kimlik", ("sen kimsin", "adin ne", "nexus nedir", "kendini tanit", "who are you"),
          "Ben nexus'um: terminalde çalışan, tamamen yerel bir yapay zekâ asistanıyım. "
          "Bulut yok, API anahtarı yok, internet gerekmez. Türkçe kelimeleri kök ve eklerine "
          "ayırır (evlendirecekler -> ev + len + dir + ecek + ler), gömülü bilgi tabanından "
          "cevap çıkarır ve kod sorularında dil başvuru kartlarını kullanırım."),
    Entry("yetenek", ("ne yapabilirsin", "ozelliklerin", "neler yaparsin", "komutlar"),
          "Yapabildiklerim: morfem analizi (/morph), geniş Türkçe + İngilizce sözlük, "
          "gömülü programlama dili kartları (Python, C, C++, C#, Java, Kotlin, JS, TS, Go, "
          "Rust, PHP, SQL, Bash, PowerShell, cmd), aritmetik hesap, tarih/saat, kelime sayımı "
          "ve bilgi tabanı araması. Model bağlıysa üstüne n-gram üretimi eklenir."),
    Entry("sinir", ("sinirlarin", "ne bilmiyorsun", "limitlerin", "ne kadar zekisin"),
          "Dürüst cevap: ben bir Transformer değilim. Üretim katmanım n-gram + geri getirme "
          "(retrieval) tabanlı, yani cümleleri sıfırdan 'düşünerek' kurmuyorum; bilgi tabanımdan "
          "ve sözlüğümden derliyorum. Uydurmamak için bilmediğim yerde bunu söyleyip en yakın "
          "yöntemi veririm."),
    # --- dilbilgisi
    Entry("unlu uyumu", ("unlu uyumu", "sesli uyumu", "vowel harmony"),
          "Türkçe'de ekler kökün son ünlüsüne uyar. Büyük ünlü uyumu: a, ı -> ı; e, i -> i; "
          "o, u -> u; ö, ü -> ü (kitap-ı, ev-i, okul-u, göl-ü). Küçük ünlü uyumu düzlük/"
          "yuvarlaklığı belirler (-yor, -ken gibi eklerde). Sert ünsüzden sonra c->ç, d->t olur: "
          "kitap+da -> kitapta, gitti."),
    Entry("ekler", ("yapim eki", "cekim eki", "ekler", "morfem", "kok nasil bulunur"),
          "Yapım eki yeni kelime türetir (ev -> ev-li, ev-len-), çekim eki kelimeyi cümleye "
          "bağlar, yeni sözlük kelimesi üretmez (ev-ler, ev-de, ev-den). Sıra: kök -> yapım "
          "ekleri -> çekim ekleri. Örnek: göz-lük-çü-ler-imiz-de-n."),
    Entry("noktalama", ("noktalama", "virgul", "imla", "yazim kurallari"),
          "Kısa kurallar: cümle sonunda nokta, soru işareti soru cümlesinde, virgül eş "
          "görevli ögeleri ve ara sözleri ayırır, noktalı virgül anlamca bağlı ama virgülle "
          "ayrılamayacak cümleleri bağlar, iki nokta açıklama/örnek getirir, kesme işareti "
          "özel ada gelen eki ayırır (Ankara'da)."),
    # --- programlama dilleri
    Entry("python", ("python", "pip", "venv", "django", "flask", "pandas", "numpy"),
          "Python: yorumlanan, dinamik ama güçlü tipli, çok paradigmalı. Yapılar: list (dinamik "
          "dizi), tuple (değişmez), dict (sıralı hash map), set. Bellek: referans sayımı + "
          "döngüsel GC; GIL yüzünden CPU işi için multiprocessing. Tipik tuzaklar: değiştirilebilir "
          "varsayılan argüman, döngüde geç bağlanan closure, `is` ile `==` karıştırmak. "
          "Örnek: `def f(x: int) -> int: return x * 2`."),
    Entry("c", ("c dili", "c programlama", "malloc", "pointer", "isaretci"),
          "C: prosedürel, derlenen, zayıf tipli. Bellek elle yönetilir: stack yereller için, "
          "heap malloc/calloc/realloc/free ile. Sınır denetimi yok; tampon taşması, "
          "use-after-free ve sızıntı klasik hatalardır (valgrind, -fsanitize=address). "
          "Tanımsız davranış: işaretli taşma, ilklenmemiş okuma, dizi dışı erişim."),
    Entry("cpp", ("c++", "cpp", "stl", "unique_ptr", "shared_ptr", "template"),
          "C++: çok paradigmalı, derlenen. STL: vector, map (kırmızı-siyah ağaç), unordered_map "
          "(hash), string_view, optional, variant. Bellek RAII ile: yıkıcılar kaynağı deterministik "
          "bırakır; unique_ptr tek sahip, shared_ptr referans saymalı, weak_ptr döngüyü kırar. "
          "Move semantiği: std::move + T&&. Kural: 0/3/5."),
    Entry("csharp", ("c#", "csharp", "dotnet", ".net", "linq"),
          "C#: .NET CLR üzerinde JIT/AOT, OOP ağırlıklı. List<T>, Dictionary<K,V>, HashSet<T>, "
          "record, struct (değer) vs class (referans). Bellek: nesilsel GC; IDisposable + using "
          "deterministik temizlik. LINQ: `xs.Where(x => x > 0).Select(x => x * 2)`. async/await "
          "Task ile, nullable referans tipleri `string?`."),
    Entry("java", ("java", "jvm", "spring", "gradle", "maven"),
          "Java: JVM bayt kodu, JIT, OOP + fonksiyonel özellikler. ArrayList, HashMap, "
          "TreeMap, ArrayDeque, record, enum. Bellek GC (G1, ZGC). Streams: "
          "`list.stream().filter(x -> x > 0).toList()`. Kontrol edilen istisnalar bildirilmeli. "
          "Derleme: Maven/Gradle."),
    Entry("kotlin", ("kotlin", "coroutine", "android"),
          "Kotlin: JVM/JS/Native, null güvenliği dilde (`String?`, `?.`, `?:`, `!!`). val/var, "
          "data class, sealed class, extension function, coroutine (suspend, launch, Flow), "
          "when ifadesi, string şablonu \"$ad\". Android'in resmî dili."),
    Entry("javascript", ("javascript", "js", "node", "nodejs", "npm", "promise"),
          "JavaScript: olay güdümlü, tek iş parçacıklı olay döngüsü, JIT (V8). Array, Object, "
          "Map, Set, WeakMap. Eşzamanlılık: Promise, async/await, mikro/makro görev kuyruğu, "
          "Web Worker. Tuzaklar: `==` yerine `===`, `this` bağlanması, 0.1+0.2. Modüller: "
          "import/export."),
    Entry("typescript", ("typescript", "ts", "tsconfig", "generic tip"),
          "TypeScript: JS'in tipli üst kümesi; tipler derlemede silinir. interface, type, "
          "union `string | number`, generic, keyof, mapped/conditional types, utility tipler "
          "(Partial, Pick, Record, Omit), `unknown` vs `any`, strict mod. tsconfig.json ile "
          "ayarlanır."),
    Entry("go", ("golang", "go dili", "goroutine", "channel"),
          "Go: derlenen, tek statik binary, kalıtım yok kompozisyon var. slice (ptr+len+cap), "
          "map, struct, channel. goroutine + channel + select, context ile iptal. "
          "`v, err := f()` ve `if err != nil` ile açık hata yönetimi, defer, gofmt."),
    Entry("rust", ("rust", "ownership", "borrow", "lifetime", "cargo"),
          "Rust: GC yok, sahiplik (ownership) ile bellek güvenliği. Kurallar: tek sahip; ya çok "
          "`&T` ya tek `&mut T`; ömürler (lifetime) derlemede denetlenir. Akıllı işaretçiler: "
          "Box, Rc, Arc, RefCell, Mutex. Result/Option ile hata yönetimi, cargo ile paket."),
    Entry("php", ("php", "laravel", "composer"),
          "PHP: sunucu tarafı betik dili, istek başına çalışır. Diziler hem list hem map'tir. "
          "Modern PHP 8: tipli özellikler, enum, match, readonly, union tipler. Composer ile "
          "bağımlılık, PSR-4 otomatik yükleme."),
    Entry("sql", ("sql", "veritabani", "select", "join", "index"),
          "SQL: bildirimsel sorgu dili. SELECT ... FROM ... WHERE ... GROUP BY ... HAVING ... "
          "ORDER BY ... LIMIT. JOIN türleri: INNER, LEFT, RIGHT, FULL, CROSS. İndeks okumayı "
          "hızlandırır, yazmayı yavaşlatır. N+1 sorgu, SELECT * ve indekssiz WHERE yaygın "
          "performans hatalarıdır."),
    Entry("bash", ("bash", "shell", "terminal komut", "linux komut"),
          "Bash: `ls -la`, `cd`, `pwd`, `cp -r`, `mv`, `rm -rf` (dikkat), `grep -rn`, `find . "
          "-name`, `cat`, `less`, `head/tail -n`, `chmod +x`, `ps aux | grep`, `kill -9`, "
          "`df -h`, `du -sh *`, `tar -xzf`, `curl -I`. Betikte `set -euo pipefail` ile erken dur."),
    Entry("powershell", ("powershell", "pwsh", "ps1"),
          "PowerShell: nesne yönelimli kabuk. `Get-ChildItem`, `Set-Location`, `Copy-Item`, "
          "`Remove-Item`, `Select-String`, `Where-Object`, `ForEach-Object`, `Get-Process`, "
          "`Get-Service`, `Invoke-WebRequest`. Boru hattı nesne geçirir, metin değil. Betik "
          "uzantısı .ps1; yürütme ilkesi: `Set-ExecutionPolicy RemoteSigned`."),
    Entry("cmd", ("cmd", "komut istemi", "batch", "bat dosyasi"),
          "cmd.exe: `dir`, `cd /d`, `copy`, `move`, `del`, `mkdir`, `type`, `findstr`, "
          "`tasklist`, `taskkill /PID`, `ipconfig`, `set`, `%VAR%`. Batch dosyası .bat/.cmd; "
          "`@echo off` ile komut yankısını kapat."),
    Entry("git", ("git", "commit", "branch", "merge", "pull request"),
          "Git: `git init`, `git add -A`, `git commit -m`, `git branch`, `git switch -c`, "
          "`git merge`, `git rebase -i`, `git log --oneline --graph`, `git diff`, `git stash`, "
          "`git remote add origin`, `git push -u origin main`. Çakışmada dosyayı düzenle, "
          "`git add` ile işaretle, `git commit` ile bitir."),
    Entry("docker", ("docker", "container", "konteyner", "dockerfile"),
          "Docker: imaj (image) -> konteyner. `docker build -t ad .`, `docker run -p 8080:80`, "
          "`docker ps -a`, `docker logs -f`, `docker exec -it sh`, `docker compose up -d`. "
          "Dockerfile katmanları önbelleklenir: bağımlılık dosyasını kodu kopyalamadan önce kopyala."),
    Entry("regex", ("regex", "duzenli ifade", "regular expression"),
          "Regex: `.` her karakter, `*` sıfır veya çok, `+` bir veya çok, `?` isteğe bağlı, "
          "`[]` karakter kümesi, `()` grup, `|` veya, `^`/`$` baş/son, `\\d` rakam, `\\w` kelime "
          "karakteri, `\\s` boşluk. Örnek e-posta: `^[\\w.+-]+@[\\w-]+\\.[\\w.]+$`."),
    Entry("algoritma", ("algoritma", "big o", "karmasiklik", "siralama", "arama"),
          "Karmaşıklık: O(1) sabit, O(log n) ikili arama, O(n) doğrusal, O(n log n) iyi "
          "sıralamalar (merge, heap), O(n²) kabarcık/ekleme. İkili arama sıralı dizide ortayı "
          "karşılaştırır. Hash tablosu ortalama O(1), en kötü O(n)."),
    Entry("nesne yonelimli", ("oop", "nesne yonelimli", "kalitim", "polimorfizm", "encapsulation"),
          "OOP dört temel: kapsülleme (veriyi davranışla sar), kalıtım (ortak davranışı paylaş), "
          "çok biçimlilik (aynı arayüz, farklı davranış), soyutlama (gereksizi gizle). Modern "
          "yaklaşım: kalıtım yerine kompozisyon; arayüz (interface) ile bağımlılığı tersine çevir."),
    Entry("hata ayiklama", ("debug", "hata ayiklama", "bug", "hata bulma"),
          "Sıra: 1) hatayı yeniden üret, 2) tam hata metnini ve yığın izini oku, 3) ikili arama "
          "ile daralt (yarısını kapat), 4) en küçük tekrarlayan örneği çıkar, 5) varsayımı log/"
          "breakpoint ile doğrula, 6) düzelt, 7) regresyon testi ekle. Tahminle düzeltme yapma."),
    Entry("test", ("test yazma", "unit test", "pytest", "birim testi"),
          "İyi test: tek davranış, deterministik, hızlı, dış bağımlılığı taklit (mock) eder. "
          "Düzen: Arrange-Act-Assert. Python: pytest (`def test_x(): assert f(2) == 4`), "
          "parametrize ile tablo testi, fixture ile hazırlık."),
    Entry("yapay zeka", ("yapay zeka", "machine learning", "makine ogrenmesi", "llm", "transformer"),
          "Makine öğrenmesi: veriden parametre öğrenme. Transformer: dikkat (attention) "
          "mekanizmasıyla dizideki her token diğerlerine ağırlıklı bakar; LLM'ler sonraki "
          "tokenı tahmin edecek şekilde eğitilir. Küçük cihazda sığması için nicemleme "
          "(quantization) ve küçük bağlam penceresi kullanılır. Ben ise n-gram + retrieval "
          "tabanlıyım, eğitilmiş bir sinir ağı değilim."),
    Entry("ram", ("ram", "bellek kullanimi", "bellek tasarrufu", "ram siniri", "bellek yonetimi"),
          "Bellek yönetimi: veriyi tembel (lazy) yükle, büyük listeleri jeneratörle işle, "
          "gerekli olmayan geçmişi temizle ve büyük sözlükleri diskten parçalı oku. "
          "Sabit 512 MB/1 GB/2 GB sınırı yerine kullanım senaryosuna göre dinamik kaynak "
          "kullanımı uygulanır."),
    # --- genel bilgi
    Entry("matematik", ("matematik", "denklem", "turev", "integral", "olasilik"),
          "Temel çerçeve: tanım -> örnek -> kural -> uygulama. Türev değişim hızı, integral "
          "birikim. Olasılıkta bağımsız olaylar çarpılır: P(A ve B) = P(A)·P(B). Yüzde değişim: "
          "(yeni - eski) / eski × 100. Aritmetik bir ifade yazarsan (örn. 12*(3+4)/2) hesaplarım."),
    Entry("fizik", ("fizik", "hiz", "kuvvet", "enerji", "newton"),
          "Newton: F = m·a. Sabit hızda yol: x = v·t. Kinetik enerji: E = ½·m·v². Potansiyel: "
          "E = m·g·h. İş: W = F·x·cosθ. Güç: P = W/t. Birimler SI: metre, kilogram, saniye, "
          "Newton, Joule, Watt."),
    Entry("saglik", ("saglik", "hastalik", "doktor", "agri", "ates"),
          "Genel çerçeve: dinlenme, sıvı, dengeli beslenme, uyku. Ateş 38 °C üstünde ve 3 günden "
          "uzun sürerse, nefes darlığı, göğüs ağrısı, bilinç değişikliği varsa vakit kaybetmeden "
          "doktora git. Ben teşhis koymam; sadece genel bilgi veririm."),
    Entry("beslenme", ("beslenme", "diyet", "kalori", "protein"),
          "Denge: her öğünde protein + sebze + tam tahıl; su; işlenmiş şeker ve tuzu sınırla. "
          "Kilo yönetimi enerji dengesidir: alınan - harcanan. 1 kg yağ ≈ 7.700 kcal. Kişiye "
          "özel hedef için doktor/diyetisyen gerekir."),
    Entry("uyku", ("uyku", "uykusuzluk", "uyku duzeni"),
          "Yetişkin için 7-9 saat. İyi uyku hijyeni: sabit saat, yatmadan 1 saat ekransız, "
          "kafeini öğleden sonra kes, oda serin ve karanlık, yatakta sadece uyku. 20 dakikada "
          "uykuya dalamıyorsan kalk, sıkıcı bir şey oku, yorgunken dön."),
    Entry("spor", ("spor", "egzersiz", "antrenman", "kosu"),
          "Haftada 150 dakika orta yoğunluk + 2 gün kuvvet antrenmanı temel öneri. Yeni "
          "başlayan: haftada 3 gün, 20-30 dakika, konuşabilecek tempoda. Isınma 5-10 dakika, "
          "soğuma ve esneme. Ağrı keskinse dur."),
    Entry("para", ("butce", "para yonetimi", "tasarruf", "birikim", "kredi"),
          "Basit bütçe: gelirin %50'si zorunlu gider, %30'u istekler, %20'si birikim/borç "
          "kapatma. Önce 3-6 aylık gideri karşılayan acil fon. Yüksek faizli borç önce kapanır. "
          "Yatırımda getiri kadar risk ve vade de önemlidir; garanti getiri vaadi varsa dikkat."),
    Entry("zaman", ("zaman yonetimi", "planlama", "erteleme", "verimlilik"),
          "Yöntem: 1) beyni boşalt (liste), 2) en önemli 3 işi seç, 3) 25 dakikalık bloklarla "
          "çalış (Pomodoro), 4) en zor işi günün en dinç saatine koy, 5) günü 5 dakikada gözden "
          "geçir. Erteleme çoğu zaman belirsizlikten gelir: ilk adımı 2 dakikaya indir."),
    Entry("ogrenme", ("ogren", "ogrenme", "calisma teknigi", "ezber", "ders calis", "akilda tut"),
          "Aralıklı tekrar (spaced repetition) + aktif hatırlama (kendini test etme) en etkili "
          "iki yöntemdir. Pasif okuma yerine özet çıkar, soru üret, başkasına anlat (Feynman). "
          "Bir konuyu %80 anlamak için 3 katman: tanım, örnek, sınır durumu."),
    Entry("yazma", ("yazma", "metin yaz", "kompozisyon", "ozet cikar"),
          "İyi metin iskeleti: 1) tek cümlelik ana fikir, 2) onu destekleyen 2-3 kanıt/örnek, "
          "3) karşı görüş ve cevabı, 4) toparlayan son cümle. Kısa cümle, somut fiil, gereksiz "
          "sıfat yok. Özet isterken 'kaç cümle' ve 'kim için' belirt."),
    Entry("ceviri", ("ceviri", "translate", "ingilizceye cevir"),
          "Çeviride önce anlamı çıkar, sonra hedef dilde yeniden kur; kelime kelime çeviri "
          "deyimleri bozar. Teknik terimi ilk geçtiği yerde parantezle ver. Bir metni "
          "yapıştırırsan cümle cümle çevirip terimleri not düşerim."),
    Entry("tarih", ("tarih", "osmanli", "cumhuriyet", "hangi yil"),
          "Tarih sorularında üç şeyi ayır: olay, tarih, sonuç. Türkiye Cumhuriyeti 29 Ekim "
          "1923'te ilan edildi; TBMM 23 Nisan 1920'de açıldı. Belirli bir yıl veya olay "
          "sorarsan bilgi tabanımdaki kaydı veririm, yoksa doğrulanabilir kaynak öneririm."),
    Entry("cografya", ("cografya", "baskent", "nufus", "iklim"),
          "Türkiye 81 il, 7 coğrafi bölge. Başkent Ankara, en kalabalık il İstanbul. İklim "
          "kıyılarda ılıman, iç kesimlerde karasal. Belirli bir ülke/şehir sorarsan kısa künye "
          "çıkarırım."),
    Entry("hukuk", ("hukuk", "sozlesme", "haklarim", "dava"),
          "Genel bilgi: sözleşme tarafların karşılıklı irade beyanıyla kurulur; yazılı olması "
          "ispatı kolaylaştırır. Tüketici uyuşmazlığında önce satıcıya yazılı başvuru, sonra "
          "hakem heyeti yolu izlenir. Bu bir hukuki danışmanlık değildir; somut durumda avukat "
          "gerekir."),
    Entry("guvenlik", ("guvenlik", "sifre", "parola", "gizlilik", "hack"),
          "Temel: her hesap için farklı parola, parola yöneticisi, iki adımlı doğrulama, "
          "güncel yazılım, yedek (3-2-1 kuralı). Şüpheli bağlantıda alan adını son iki etikete "
          "kadar oku. Hiçbir yere şifreni yazma; ben de istemem."),
    Entry("yemek", ("yemek tarifi", "tarif", "nasil pisirilir", "yemek yapma"),
          "Tarif iskeleti: malzeme -> hazırlık -> ısı -> süre -> dinlenme. Örnek mercimek çorbası: "
          "1 su bardağı mercimek, 1 soğan, 1 havuç, 1 patates, 6 bardak su; soğanı kavur, "
          "sebzeleri ekle, 25 dakika kaynat, blenderdan geçir, tuz-karabiber."),
    Entry("tamir", ("tamir", "bozuk", "ariza", "calismiyor"),
          "Arıza sırası: 1) güç var mı, 2) kablo/sigorta, 3) düğme/ayar, 4) yazılım/güncelleme, "
          "5) parça değişimi. Cihazı açmadan önce fişi çek. Elektrikli işlerde emin değilsen "
          "yetkili servise götür; su ve elektrik bir arada tehlikelidir."),
    Entry("arac", ("araba", "motor", "yakit", "lastik", "bakim"),
          "Periyodik bakım: yağ ve filtre, fren balatası, lastik diş derinliği (min 1.6 mm, "
          "kışın 4 mm önerilir) ve basıncı, akü, silecek. Gösterge panelinde kırmızı uyarı "
          "yanıyorsa aracı zorlamadan dur."),
    Entry("hava", ("hava", "yagmur", "sicak", "soguk", "kar yag", "ruzgar", "nem"),
          "Canlı hava verisine erişimim yok (offline çalışıyorum). Yöntem: pencere dışına bak, "
          "barometre veya telefonun hava uygulamasını kullan; bulut alçalıp rüzgâr dönerse "
          "yağış yakındır. Şehir adı verirsen genel iklim bilgisi verebilirim."),
    Entry("matematik islem", ("hesapla", "kac eder", "sonucu ne", "topla", "carp"),
          "Bir aritmetik ifade yaz (örn. `(18*7)+45/3`), güvenli şekilde hesaplayıp sonucu "
          "adım adım gösteririm. Yüzde için: `200'un %15'i` gibi yaz."),
    Entry("performans", ("yavas", "yavasladi", "kasiyor", "donuyor", "takiliyor",
                         "performans", "hizlandir", "gec aciliyor", "isiniyor"),
          "Yavaşlık sırası: 1) Disk dolu mu (sistem diskinde %10 boş alan bırak), 2) Görev "
          "yöneticisinde CPU/RAM/disk tüketen süreç, 3) Başlangıç programları, 4) Güncelleme "
          "ve sürücüler, 5) Isınma/toz (fan sesi yükseliyorsa termal macun), 6) Arkada çalışan "
          "tarayıcı sekmeleri. Windows: `taskmgr`, `msconfig`; Linux: `top`, `htop`, `df -h`."),
    Entry("motivasyon", ("motivasyon", "isteksizlik", "erteleme", "moral", "umutsuzluk"),
          "Motivasyon bekleme, sistem kur. Üç kural: görevi 2 dakikalık ilk adıma böl, "
          "ortamı hazırla (dosyayı açık bırak), ilerlemeyi görünür yaz. Kötü günlerde hedef "
          "'iyi yapmak' değil 'başlamak' olsun. Uyku, hareket ve su; moralin üç altyapısı."),
    Entry("borsa", ("borsa", "hisse", "yatirim", "fon", "temettu", "kripto", "bitcoin"),
          "Borsa, şirket paylarının alınıp satıldığı düzenlenmiş pazardır; fiyatı arz-talep "
          "belirler. Temel araçlar: hisse (ortaklık payı), tahvil/bono (borç), fon (havuz), "
          "endeks (sepet). Risk-getiri-vade üçlüsü birlikte değerlendirilir; geçmiş getiri "
          "gelecek getiriyi garanti etmez. Bu bilgi yatırım tavsiyesi değildir."),
    Entry("hayvanlar", ("kedi", "kopek", "hayvan", "evcil", "mama", "veteriner"),
          "Evcil hayvan bakımı: temiz su her zaman, yaşına uygun mama, yılda bir veteriner "
          "kontrolü, iç-dış parazit takvimi, kısırlaştırma ve aşı düzeni. Kedi su içmeyi "
          "sevmez; suyu mamadan uzağa koy. Köpek günde en az bir uzun yürüyüş ister."),
    Entry("duygular", ("ask", "sevgi", "duygu", "iliskin", "ayrilik", "arkadaslik"),
          "Duygular bilgi taşır: öfke sınır ihlalini, korku riski, üzüntü kaybı gösterir. "
          "Sağlıklı ilişki üç şeye dayanır: açık konuşma, sınırlara saygı, güvenilirlik. "
          "Yoğun bir duyguda önce bedeni sakinleştir (nefes, yürüyüş), sonra konuş; "
          "duygu zirvedeyken verilen karar genelde pişmanlık getirir."),
    Entry("deprem", ("deprem", "afet", "zelzele", "acil durum", "toplanma"),
          "Deprem: yer kabuğundaki fayların kırılmasıyla açığa çıkan enerji, sismik dalgalar. "
          "Büyüklük (magnitüd) açığa çıkan enerjiyi, şiddet (intensite) yerdeki etkiyi anlatır. "
          "Hazırlık: deprem çantası (su, ilaç, düdük, powerbank, nakit, belge kopyası), evde "
          "güvenli nokta, aile buluşma yeri. Sarsıntıda çök-kapan-tutun; asansör ve merdiven "
          "kullanma."),
    Entry("kelime sayisi", ("kac kelime", "sozluk boyutu", "kac kok"),
          "Sözlüğümde binlerce Türkçe kök var (isim, sıfat, fiil) + İngilizce kök listesi. "
          "Bunlara ek olarak yapım/çekim ekleri ve gömülü bilgi tabanı kartları var. "
          "`/morph <kelime>` ile istediğin kelimeyi çözümlerim."),
]

# ---------------------------------------------------------------- arama

def _entry_score(q_tokens: List[str], e: Entry) -> float:
    q = " " + " ".join(q_tokens) + " "
    score = 0.0
    for k in e.keys:
        # kelime sınırı şart: "sinir" kaydı "sınırların" sorusuna eşleşmesin
        if re.search(r"(?<![a-z0-9])" + re.escape(k) + r"(?![a-z0-9])", q):
            score += 3.0 + len(k.split()) * 1.5
    body_tokens = set(tokens(e.body)) | set(tokens(e.topic))
    overlap = len(body_tokens & set(q_tokens))
    score += overlap * 0.6
    return score


def search(query: str, limit: int = 2) -> List[Tuple[float, Entry]]:
    qt = tokens(query)
    if not qt:
        return []
    scored = [(_entry_score(qt, e), e) for e in KB]
    scored = [s for s in scored if s[0] >= 2.0]
    scored.sort(key=lambda x: -x[0])
    return scored[:limit]


def _is_code_entry(e: Entry) -> bool:
    code_topics = {"python", "c", "cpp", "csharp", "java", "kotlin", "javascript", "typescript",
                   "go", "rust", "php", "sql", "bash", "powershell", "cmd", "git", "docker",
                   "regex", "algoritma", "test", "hata ayiklama"}
    if e.topic in code_topics:
        return True
    joined = " ".join(e.keys).lower() + " " + e.body.lower()
    return any(k in joined for k in ("kod", "code", "script", "komut", "terminal"))


def search_with_profile(query: str, limit: int = 2, code_bias: bool = False) -> List[Tuple[float, Entry]]:
    pool = search(query, limit=max(8, limit * 4))
    if not code_bias:
        return pool[:limit]

    boosted: List[Tuple[float, Entry]] = []
    for score, entry in pool:
        boosted.append((score + (1.1 if _is_code_entry(entry) else 0.0), entry))
    boosted.sort(key=lambda x: -x[0])
    return boosted[:limit]


# ---------------------------------------------------------------- aritmetik

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv, ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval_node(node):
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.left), _eval_node(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval_node(node.operand))
    raise ValueError("desteklenmeyen ifade")


def try_percent(text: str) -> Optional[str]:
    """'200'un %15'i', '200 %15', '%15 of 200' gibi kalıpları çözer."""
    f = fold(text)
    m = re.search(r"(\d+(?:[.,]\d+)?)\D{0,12}%\s*(\d+(?:[.,]\d+)?)", f)
    if m:
        base, pct = float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))
    else:
        m = re.search(r"%\s*(\d+(?:[.,]\d+)?)\D{0,12}(\d+(?:[.,]\d+)?)", f)
        if not m:
            return None
        pct, base = float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))
    val = base * pct / 100
    val = int(val) if float(val).is_integer() else round(val, 6)
    return f"{base:g} sayısının %{pct:g} kadarı = **{val}**"


def try_math(text: str) -> Optional[str]:
    raw = text.replace("x", "*").replace("X", "*").replace("×", "*").replace("÷", "/")
    raw = raw.replace("^", "**").replace(",", ".")
    m = re.search(r"(?:hesapla|kac eder|sonucu ne|topla|carp|bol|cikar)?\s*"
                  r"([-+*/%().\d\s]{3,})", raw)
    if not m:
        return None
    expr = m.group(1).strip()
    if not re.search(r"\d\s*[-+*/%]\s*\d", expr):
        return None
    try:
        val = _eval_node(ast.parse(expr, mode="eval"))
    except Exception:
        return None
    if isinstance(val, float) and val.is_integer():
        val = int(val)
    elif isinstance(val, float):
        val = round(val, 10)
    return f"`{expr}` = **{val}**"


# ---------------------------------------------------------------- yapılı cevap

_STOP = {"bana", "beni", "benim", "bir", "bu", "su", "o", "ve", "ile", "icin", "mi", "mu",
         "nasil", "neden", "nedir", "ne", "kim", "hangi", "cok", "daha", "az", "ama", "ki",
         "de", "da", "ya", "ise", "olarak", "gibi", "kadar", "sonra", "once", "lutfen",
         "yaz", "yapar", "misin", "musun", "eder", "olur", "var", "yok"}


def _morph_block(text: str) -> str:
    """Sorgudaki anlamlı kelimeleri kök+ek olarak çözer."""
    lines = []
    for w in norm(text).split():
        if len(w) < 3 or fold(w) in _STOP or fold(w) in ("nedir", "misin", "musun"):
            continue
        try:
            r = MO.analyze(w)
        except Exception:
            continue
        if r and getattr(r, "morphemes", None) and len(r.morphemes) > 1:
            parts = " + ".join(m.surface for m in r.morphemes)
            lines.append(f"  • {w} → {parts}")
        if len(lines) >= 3:
            break
    if not lines:
        return ""
    return "\n**Kelime çözümlemesi**\n" + "\n".join(lines) + "\n"


def _fallback(text: str, use_kb: bool = True, use_morph: bool = True,
              search_limit: int = 2, code_bias: bool = False) -> str:
    """Hiçbir kayıt yoksa bile cevap üretir: çözümleme + çerçeve + öneri."""
    qt = tokens(text)
    cand = [w for w in qt if w not in _STOP and len(w) > 2]
    main = max(cand, key=len) if cand else (max(qt, key=len) if qt else "sorun")
    related = search_with_profile(text, limit=search_limit, code_bias=code_bias) if use_kb else []
    out = [f"**{main}** hakkında hazır bir kaydım yok; ama boş bırakmam. "
           f"Şu çerçeveyle cevaplıyorum:\n"]
    out.append("**1. Tanım** — Sorduğun şeyin ne olduğunu tek cümlede kur: neye benziyor, "
               "neye benzemiyor, hangi kategoriye giriyor.")
    out.append("**2. Nasıl çalışır / nasıl yapılır** — Girdi → süreç → çıktı olarak üç adımda "
               "yaz. Adımlardan biri belirsizse asıl bilinmeyen odur.")
    out.append("**3. Örnek** — Tek somut örnek, kuralın kendisinden daha çok şey öğretir.")
    out.append("**4. Sınır durumu** — Nerede çalışmaz, hangi durumda yanlış olur.")
    mb = _morph_block(text) if use_morph else ""
    if mb:
        out.append(mb)
    if related:
        out.append("**Elimdeki en yakın kayıtlar**")
        for _, e in related:
            first = e.body.split(". ")[0].strip()
            out.append(f"  • *{e.topic}*: {first}.")
    out.append(f"\nDaha net cevap için şunu belirt: **{main}** ile ne yapmak istiyorsun "
               f"(tanım mı, örnek mi, kod mu, karşılaştırma mı)?")
    return "\n".join(out)


# ---------------------------------------------------------------- motor

class AnswerEngine:
    """Dış modele bağlı olmayan, her girdiye cevap veren motor."""

    def __init__(self, profile: Optional[NexusModel] = None) -> None:
        self.profile: NexusModel = profile or default_model()
        self.history: List[Tuple[str, str]] = []

    def _search_kb(self, query: str, limit: int) -> List[Tuple[float, Entry]]:
        if not self.profile.use_kb or limit <= 0:
            return []
        return search_with_profile(query, limit=limit, code_bias=self.profile.code_bias)

    def answer(self, text: str) -> str:
        t = (text or "").strip()
        if not t:
            return "Boş mesaj geldi. Bir soru, bir kelime ya da bir aritmetik ifade yaz; cevaplarım."
        reply = self._route(t)
        self.history.append((t, reply))
        return reply

    def _route(self, t: str) -> str:
        n = fold(t)

        if self.profile.use_math:
            m = try_percent(t) or try_math(t)
            if m:
                return f"**Sonuç**\n{m}"

        if self.profile.use_facts:
            f = FA.lookup(t)
            if f:
                return f

        if re.fullmatch(r"(merhaba|selam|selamlar|hey|hi|hello|gunaydin|iyi aksamlar|iyi geceler)[\s!.]*", n):
            return ("Merhaba! Ben nexus, tamamen yerel çalışıyorum. Bir kelimeyi köklerine "
                    "ayırabilirim (`/morph evlendirecekler`), kod sorabilirsin ya da bir "
                    "aritmetik ifade yazabilirsin. Ne yapalım?")
        if n in ("tesekkurler", "tesekkur ederim", "sagol", "eyvallah", "thanks", "thank you"):
            return "Rica ederim. Başka bir kelime, kod ya da soru varsa buradayım."
        if n in ("gorusuruz", "hosca kal", "bye", "exit", "cikis"):
            return "Görüşürüz! `/exit` ile kapanabilirsin, geçmişi `/clear` temizler."
        if n in ("evet", "tamam", "olur", "peki", "ok", "okay"):
            return "Anlaştık. Devam edelim: hangi konu üzerinde çalışıyoruz?"
        if n in ("hayir", "yok", "olmaz", "no"):
            return "Peki, başka bir yoldan gidelim. Neyi değiştirmek istiyorsun?"

        if any(k in n for k in ("nasilsin", "naber", "ne haber", "iyi misin")):
            return ("İyiyim, çalışıyorum — yerel motorum açık, sözlüğüm yüklü. "
                    "Sen nasılsın? İstersen bir kelime çözümleyelim ya da bir soru sor.")
        if any(k in n for k in ("moralim bozuk", "uzgunum", "kotuyum", "mutsuzum",
                                "stresliyim", "yorgunum", "biktim", "yoruldum",
                                "hicbir sey yapamadim", "basarisizim")):
            return ("Bunu duyduğuma üzüldüm. Kötü bir gün geçirmek bir şeyi beceremediğin "
                    "anlamına gelmez; yorgunluk çoğu zaman çözümün değil, dinlenmenin "
                    "işaretidir.\n\nKüçük bir öneri: şu an tek bir 5 dakikalık iş seç "
                    "(bir bardak su, bir pencere açmak, tek satır kod). Onu bitirince "
                    "devamı kendiliğinden gelir. İstersen birlikte en küçük adımı bulalım: "
                    "bugün seni en çok ne zorluyor?")

        for key, topic in (("kimsin", "kimlik"), ("adin ne", "kimlik"), ("sen nesin", "kimlik"),
                           ("nexus nedir", "kimlik"), ("kendini tanit", "kimlik"),
                           ("ne yapabilirsin", "yetenek"), ("ozelliklerin", "yetenek"),
                           ("kac kelime", "kelime sayisi"), ("sozluk", "kelime sayisi")):
            if key in n:
                e = next(x for x in KB if x.topic == topic)
                extra = ""
                if topic == "kelime sayisi":
                    wb = WB.stats()
                    extra = (f"\n\nŞu an yüklü kök sayısı: **{len(MO.ROOTS)}**.\n"
                             f"Gömülü olgu tablosu: **{FA.size()}** kayıt.\n"
                             f"Sıkıştırılmış kelime bankası: **{wb.get('kelime', 0):,}** kelime · "
                             f"**{wb.get('kök', 0):,}** kök · **{wb.get('parça', 0)}** parça.")
                return e.body + extra

        if any(k in n for k in ("sinirlarin", "sinirin ne", "ne yapamazsin",
                                "zayif yonlerin", "eksiklerin", "ne bilmiyorsun")):
            return ("Sınırlarımı açıkça söyleyeyim: dış model kullanmam, yalnızca kendi "
                    "motorum çalışır; o da **bilgi tabanı kartları + morfoloji + aritmetik** "
                    "kadar bilir. Kartta olmayan bir konuda uydurmam, çerçeve verip senden "
                    "netleştirme isterim. İnternete çıkmam, dosya okuyup yazmam, görüntü/ses "
                    "işlemem. Buna karşılık: her metne cevap veririm, Türkçe kelimeyi kök+ek "
                    "ayırırım, aritmetik ve yüzde hesaplarım, tarih/saat söylerim.\n\n"
                    f"Şu an yüklü kök sayısı: **{len(MO.ROOTS)}** "
                    f"(+{len(MO.EN_ROOTS)} İngilizce kök).")

        if self.profile.use_morph and (n.startswith("morph ") or n.startswith("/morph ") or "koklerine ayir" in n
                or "morfem" in n or "eklerine ayir" in n or "kelimesini coz" in n
                or "kelimesini analiz" in n or "kelimesini ayir" in n
                or "kokunu bul" in n or "eklerini goster" in n or "eklerini ayir" in n):
            stop = {"morph", "/morph", "koklerine", "ayir", "morfem", "eklerine", "kelimesini",
                    "coz", "analiz", "kokunu", "bul", "goster", "et", "bu", "bir", "kelime",
                    "lutfen", "bana", "su"}
            words = [w for w in norm(t).split() if fold(w) not in stop]
            if words:
                return self.morph(words[-1])

        if self.profile.use_morph:
            _ws = norm(t).split()
            if len(_ws) == 1 and len(_ws[0]) > 4:
                try:
                    _r = MO.analyze(_ws[0])
                except Exception:
                    _r = None
                if getattr(_r, "morphemes", None) and len(_r.morphemes) > 1:
                    return self.morph(_ws[0])

        if "saat kac" in n or "bugun gunlerden" in n:
            now = _dt.datetime.now()
            return f"Şu an **{now:%d.%m.%Y %H:%M}** ({_GUNLER[now.weekday()]})."
        if "bugunun tarihi" in n or n in ("tarih ne", "hangi gun"):
            now = _dt.datetime.now()
            return f"Bugün **{now:%d.%m.%Y}**, {_GUNLER[now.weekday()]}."

        md = re.search(r"(.+?)\s+(nedir|ne demek|ne anlama gelir|kimdir)\s*\??$", norm(t))
        if md:
            konu = md.group(1).strip()
            hits = self._search_kb(konu, limit=max(1, self.profile.search_depth))
            if hits:
                return f"**{konu.capitalize()}**\n{hits[0][1].body}"
            mb = _morph_block(konu) if self.profile.use_morph else ""
            return (f"**{konu.capitalize()}** için hazır tanım kaydım yok.\n"
                    + (mb + "\n" if mb else "")
                    + "Ama şöyle tanımlarım: bir şeyi tanımlamak için cinsi + ayırt edici "
                      "özelliği gerekir (\"X, Y türünden bir Z'dir; onu diğerlerinden ayıran "
                      "şey ...\"). Bu kalıbı doldurursan tanım çıkar; istersen birlikte "
                      "dolduralım.")

        hits = self._search_kb(t, limit=max(1, self.profile.search_depth))
        if hits:
            best_score, best = hits[0]
            body = f"**{best.topic.capitalize()}**\n{best.body}"
            if len(hits) > 1 and hits[1][0] >= best_score * 0.7:
                body += f"\n\n**İlgili** — *{hits[1][1].topic}*: {hits[1][1].body}"
            return body

        if any(k in n for k in ("kod", "fonksiyon", "sinif", "class", "script", "betik")):
            intro = ("Kod isteğini aldım. En iyi sonuç için üç şeyi yaz: **dil** (python, c, "
                     "powershell...), **girdi/çıktı** (ne alıyor, ne döndürüyor) ve **kısıt** "
                     "(hız, bellek, sürüm). Şu an kendi motorumdayım; bu yüzden dil kartından "
                     "başlıyorum:\n\n")
            seed = self._search_kb("python", 1)
            return intro + (seed[0][1].body if seed else "")

        if any(k in n for k in ("siir yaz", "hikaye yaz", "masal yaz", "sarki yaz", "deneme yaz")):
            konu = next((w for w in norm(t).split() if fold(w) not in _STOP), "gün")
            return (f"**{konu}** üzerine kısa bir şablon:\n\n"
                    f"> {konu} diye başlar her şey,\n"
                    f"> bir sessizlik, bir bekleyiş.\n"
                    f"> {konu} kalır geriye,\n"
                    f"> gerisi bize kalmış.\n\n"
                    "Bu bir kalıp; asıl metin için bana **ölçü** (hece/uyak), **ton** (hüzünlü, "
                    "umutlu, alaycı) ve **uzunluk** ver, ona göre kurarım.")

        return _fallback(
            t,
            use_kb=self.profile.use_kb,
            use_morph=self.profile.use_morph,
            search_limit=max(1, self.profile.search_depth),
            code_bias=self.profile.code_bias,
        )

    def morph(self, word: str) -> str:
        try:
            r = MO.analyze(word)
        except Exception as exc:
            return f"`{word}` çözümlenemedi ({exc}). Kök sözlükte yoksa `/morph` yine dener."
        if not getattr(r, "morphemes", None):
            return (f"`{word}` için kök bulamadım. Sözlükte {len(MO.ROOTS)} kök var; "
                    f"kelime yabancı kökenli ya da çok nadir olabilir.")
        parts = " + ".join(m.surface for m in r.morphemes)
        lines = [f"**{word} → {parts}**", ""]
        for m in r.morphemes:
            lines.append(f"  • `{m.surface}` — {m.label}: {m.description}")
        return "\n".join(lines)

    def stream(self, text: str):
        """ui.stream_reply ile uyumlu arayüz."""
        yield self.answer(text)
