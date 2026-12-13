# nexus 🧠⚡

Terminalde çalışan, tamamen yerel AI asistanı.

**Kendi motoru var. Dış model yok, API anahtarı yok, bulut yok.** Yerel öncelikli çalışır:
yerelde cevap bulamazsa (web katmanı açıkken) Vikipedi / DuckDuckGo'ya bakar; `/web off`,
`--no-web` ya da `--offline` ile tamamen çevrimdışı olur.

```
 ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
 ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
 ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
 ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
 ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
 ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
```

## 1.9.0'da neler yeni?

- **nexus-code 2 — kodu ağ kendisi yazar:** kod isteğinde önce nexus-code'un sinir ağı yazar. Ağ
  4 aday üretir; adaylar bu bilgisayardaki derleyici/ayrıştırıcıdan **çalıştırılmadan** geçirilir
  (`python compile()`, `node --check`, `bash -n`, `javac`, `gcc/clang -fsyntax-only`, MSVC `/Zs` …)
  ve geçen ilk aday gösterilir. Hiçbiri geçmezse ya da başka bir dile kaymışsa paketteki test
  edilmiş örnek gelir. İstekte **hazır** geçerse ("hazır python fibonacci") doğrudan paketin örneği
  gösterilir. Ağın kodu yalnızca "çalıştır" dersen çalıştırılır.
- **Yeni ağ:** 60.049.920 parametreli Transformer (d=640, 10 katman, 10 dikkat başı, 512 parça
  bağlam), 16.384 parçalık bayt düzeyinde BPE kodlayıcı (`nexus/neural/bpe.py`). Sıfırdan eğitildi;
  hazır ağırlık, dış model ya da API yok.
- **Gerçek kod verisi** (`tools/kod_veri.py`): Rosetta Code (125 dil, 98,8 M karakter), CodeSearchNet
  (Python, Java, JavaScript, Go, PHP, Ruby) ve github-code-clean'in yalnızca izin verici lisanslı
  dosyaları + 135 dil paketinin örnekleri — toplam 1,59 GB metin, 437,4 M parça.
- **Eğitim** (Colab TPU v5e-1): 29.500 adım (1,93 saat, sınama kaybı 1,657), ardından Rosetta Code
  ağırlıklı veriyle 3.500 adım ince ayar (`kod_veri.py --ince-ayar`, `sinir_egit.py --baslangic`;
  sınama kaybı 1,642). Ağırlıklar depoda değil: `nexus-code.npz` (~120 MB) `~/.nexus/sinir/`
  klasörüne (ya da `NEXUS_SINIR`) konunca etkinleşir; yoksa nexus eskisi gibi hazır örnekleri gösterir.
- **Ölçüm** (12 görev × 6 dil, yalnızca derleme/ayrıştırma; kod çalıştırılmadı):

  | Dil | Python | JavaScript | C | C++ | Java | Bash | Toplam |
  |---|---|---|---|---|---|---|---|
  | derleyiciden geçen | 11/12 | 12/12 | 9/12 | 3/12 | 9/12 | 9/12 | **53/72** |

  Eğitimde hiç görülmeyen (sınamaya ayrılmış) 8 Rosetta görevinde: Python 7/8, JavaScript 7/8,
  C 4/8, Java 5/8. Bir istek bu bilgisayarda (numpy, işlemci) ~35–50 saniye sürer.
- **Dürüst not:** "derleniyor" "doğru çalışıyor" demek değil. Ağın yazdığı Python kodlarını tek tek
  okuduğumda 12 görevin yalnızca **1'i** doğruydu (asal sayı denetimi); Fibonacci, EBOB, FizzBuzz
  gibi işlerde ağ akıcı görünen ama yanlış mantık yazıyor. Bu, 60 M parametre ve ~1,1 milyar parça
  eğitimle küçük bir ağın sınırı. Bu yüzden ağın kodu her zaman "mantığı doğrulanmadı" uyarısıyla
  gelir; doğru örnek için isteğe **hazır** ekle.
- **Düzeltmeler:** C/C++ sözdizimi denetimi artık bağlama (link) yapmaz (`main`'siz işlev de
  denetlenir); ağın yazdığı tek başına Java metodu `Main` sınıfına sarılır.

## 1.8.1'de neler yeni?

- **Kod ağı eğitildi:** nexus-code'un ağı (10,8 M parametre) 135 dilin örnekleriyle sıfırdan
  700.000 adım eğitildi (Colab TPU v5e-1, 0,63 saat, son kayıp 0,437). Ağırlıklar depoda değil:
  `nexus-code.npz` dosyası `~/.nexus/sinir/` klasörüne (ya da `NEXUS_SINIR`) konunca etkinleşir.
- **Taslak istenen dilde:** hazır örneği olmayan istekte ("odin dilinde satranç motoru yaz") ağ
  taslağı o dilde yazar. Taslak dil tahmininde istenen dil değilse ya da paketteki başka bir örneğin
  ezberiyse 3 denemeye kadar yeniden üretilir, olmazsa hiç gösterilmez.
- **Dürüst not:** ağ 135 dilin hazır örneklerini neredeyse aynen hatırlıyor (denenen 6 dilde 6/6),
  ama yeni bir program icat etmekte zayıf: bilinmeyen işlerde taslaklar çoğunlukla bildiği
  örneklerin parçalarından oluşur ve çalışmaz. Bu yüzden "doğrulanmadı" etiketiyle gelir.

## 1.8.0'da neler yeni?

- **135 programlama dili:** nexus-code 35 dile ek olarak 100 dil daha biliyor — sistem (Ada, D, Odin,
  V, Mojo …), fonksiyonel (OCaml, Elm, Idris, Gleam …), Lisp ailesi, betik (awk, sed, Tcl, Raku …),
  bilim (MATLAB, Octave, CUDA, J …), kabuk (fish, zsh, Nushell …), BASIC ailesi, kurumsal (COBOL, ABAP,
  Apex, PL/SQL, T-SQL …), donanım (VHDL, Verilog, GLSL, Arduino, MIPS, ARM64, RISC-V) ve diğerleri
  (Prolog, Pony, Modula-2, PostScript, Brainfuck …). Her dilde dil kartı, tuzaklar, 14 hazır görev ve
  döngü üretici.
- **Dil tahmini:** yapıştırılan kodun dili 135 dil arasından tahmin edilir (kendi örneklerinde %91,6 isabet).
- **Kod ağı:** nexus-code'un sinir ağı 135 dilin örnekleriyle yeniden eğitilir.

## 1.7.0'da neler yeni?

- **nexus-musix:** Türkçe şarkı modeli — makam ve usule uygun beste, sözler; WAV + MP3 + MIDI (`/muzik`).
- **nexus-foto:** Türkçe istemden fotoğraf üreten kendi sinir ağı (CIFAR-10/100'deki 110 konu, `/foto`).
- **4K çıktı:** fotoğraflar 3840×3840, video MP4'ü ve afişi 3840×2160 olarak yazılır (kurallı
  Lanczos büyütücü + keskinleştirme; `--kucuk` ile eski boyut).
- **Sekiz model**, hepsi `pip install --upgrade git+https://github.com/satitem/nexus.git` ile güncellenir.

## 1.6.0'da neler yeni?

- **Her modelin kendi sinir ağı — sıfırdan:** sekiz modelin her biri için ~10,8 milyon parametreli
  küçük bir Transformer (d=384, 6 katman, 6 dikkat başı). Hazır ağırlık, dış model ya da API yok:
  mimari, veri hazırlama ve eğitim kodu bu depoda; ağlar rastgele başlangıçtan eğitilir.

  | Model | Ağ | Ne zaman devreye girer |
  |---|---|---|
  | nexus-mini / core / deep | karakter dil modeli (Türkçe Vikipedi; deep 512 karakter bağlam) | kayıtlı tanımı olmayan "X nedir" sorusunda işaretli taslak |
  | nexus-code | karakter dil modeli (kaynak kod + 135 dil örneği) | şablonu olmayan kod isteğinde işaretli kod taslağı |
  | nexus-video / nexus-3d | kelime sınıflandırıcı (kendi sözlüklerinden üretilen hatalı/ekli kelimeler) | anlaşılmayan kelimeyi sözlüğe eşler ("kırmzı kübü" → kırmızı küp) |
  | nexus-musix | nota dil modeli (SymbTr makam müziği) | her şarkıda melodiyi besteler |
  | nexus-foto | piksel dil modeli (CIFAR-10/100, 200 renk palet) | her fotoğraf isteminde 32×32 fotoğrafı piksel piksel yazar |

  Eğitim: Kaggle TPU defteri `kaggle/nexus_sinir_egitim.ipynb` (her ağ için 10.000.000 adım hedefi,
  oturum dolunca kaydeder, sonraki sürümde kaldığı yerden devam eder) ya da
  `python tools/sinir_veri.py` + `python tools/sinir_egit.py` (JAX). Çıkarım yalnızca numpy ister
  (`pip install numpy`). Ağırlıklar (`<model>.npz`, her biri ~22 MB) depoda değildir:
  `~/.nexus/sinir/` klasörüne (ya da `NEXUS_SINIR`) konur; yoksa nexus yalnızca kurallarla çalışır.
  Komutlar: `/sinir` (durum), `/sinir yaz <metin>`, `/sinir eşle <kelimeler>`.
  **Dürüst not:** bu boyuttaki karakter düzeyinde ağlar akıcı görünen ama yanlış olabilen metin
  üretir. nexus ağ çıktısını her zaman parametre ve adım sayısıyla işaretler ve yalnızca kurallar
  cevapsız kalınca kullanır; kurallarla verilen cevaplar değişmez.

## 1.5.0'da neler yeni?

- **Sohbet modelleri 0.2:** nexus-mini, nexus-core, nexus-code, nexus-deep artık 0.2 (nexus-video ve
  nexus-3d ayrı modeller).
- **Yazım hatası düzeltme (tüm modeller):** "pyhton'da fibonaci yaz", "kotiln de for dongusu",
  "merhabaaa", "kubernets nedir", "dennizde tekne videosu" gibi yazımlar düzeltilip öyle anlaşılır;
  yanıtın başında "_Yazım düzeltildi_" notu görünür. Tırnak içine, koda, sayılara ve özel adlara
  dokunulmaz.
- **Yerel Türkçe Vikipedi (tüm modeller, internetsiz):** Türkçe Vikipedi dökümü yerel bir bilgi
  bankasına çevrilir; "Atatürk kimdir", "fotosentez nedir", "vikipedi Ankara" gibi sorular
  internetsiz cevaplanır (`/viki <konu>`). Kurulum için bkz. aşağıda "Yerel Vikipedi".
- **500.000 yeni kelime:** Vosk konuşma tanıma sözlükleri ve Türkçe Vikipedi'de en sık geçen
  gerçek kelimelerden; 60.000 temel sözlük ve 150.000'lik kelime bankasıyla birlikte tüm modellerde
  arama, öneri, tamamlama ve yazım düzeltmede kullanılır.
- **5.000.000 yeni Türkçe kelime biçimi:** Vikipedi'de çoğul ve hâl ekleriyle görülmüş 6.461 gerçek
  isim kökü ve mastarıyla görülmüş 1.597 gerçek fiil kökü, nexus'un kurallı çekim motoruyla
  (`nexus/turkform.py`: ünlü uyumu, ünsüz benzeşmesi, kaynaştırma, yumuşama) çekilir:
  *kitaplarımızdan, geldiğimde, okuyamıyorum, evdeyken, öğretmenlerimizden...* Biçimler dosyaya
  yazılmaz; kelime sorulunca kök + ek olarak anında tanınır (~8 MB bellek, kök tablosu 81 KB).
  Toplam: **5.705.813 farklı kelime**, tüm modellerde. Dürüst not: biçimlerin hepsi dilbilgisel
  olarak doğrudur ama hepsi günlük dilde sık kullanılmaz.

- **135 programlama dili** — her dilde 14 hazır görev (fibonacci, asal sayılar, sıralama, sınıf,
  dosya, hata yakalama, ikili arama...), döngü üretici ("go'da 1'den 100'e kadar çift sayıları
  topla"), sözdizimi örnekleri, dil kartları ve karşılaştırmalar. Üretilen kod `/calistir` ile bu
  bilgisayarda çalıştırılabilir.
- **İki yeni model:** **nexus-video** (metinden GIF/MP4) ve **nexus-3d** (metinden OBJ/STL/glTF +
  3B görüntüleyici). İkisi de prosedüreldir — kurallarla çizer, sinir ağı değildir.
- **60.000 kelimelik sözlük** — 24.000 Türkçe, 26.000 İngilizce, 10.000 programlama terimi;
  yazım önerisi ("pyhton" → "python"), tamamlama, anagram. 1.4.3'teki **150.000 kayıtlı Türkçe
  kelime bankası** (Vikisözlük, 30.573 kök; `.json.gz` parçaları diskte, ihtiyaç oldukça okunur)
  da korunur.
- **Web**: Vikipedi / DuckDuckGo araması ve sayfa özetleme (`/web`, `/oku`), tek dosyalık web
  sayfası üretimi (`/sayfa`: 33 tür — portföy, menü, hesap makinesi, yılan oyunu, XOX...).
- **Geliştirici araçları**: base64, hash, UUID, JSON, regex, birim çevirme, tarih, renk, HTTP
  kodları, portlar, chmod, cron, alt ağ, sayı araçları, karmaşıklık tablosu.
- **402 bilgi kartı** — 57 klasik + 345 yeni (algoritmalar, yazılım mühendisliği, web, veri ve
  sistemler, oyun/3B/yapay zekâ, 60+ yaygın hata mesajının nedeni ve çözümü).

## Modeller

| # | Model | Tür | Ne yapar |
|---|---|---|---|
| 1 | `nexus-mini 0.2` | sohbet | olgu + aritmetik + geliştirici araçları + sözlük + yerel Vikipedi; dosya üretmez, en hızlısı |
| 2 | `nexus-core 0.2` | sohbet | tüm beceriler (varsayılan); web yalnızca açıkça istenince |
| 3 | `nexus-code 0.2` | sohbet | 135 dilde kod; ağırlıklar varsa kodu önce kendi sinir ağı yazar (derleyici denetimli), yoksa hazır örnek; yerelde cevap yoksa (web açıksa) Vikipedi'ye bakar |
| 4 | `nexus-deep 0.2` | sohbet | en geniş kart araması + web yedeği |
| 5 | `nexus-video` | video | her mesaj bir video istemi → MP4 + PNG afiş (istemde "gif" geçerse GIF de) |
| 6 | `nexus-3d` | 3B | her mesaj bir 3B istem → OBJ+MTL, STL, glTF, PNG, HTML görüntüleyici |
| 7 | `nexus-musix` | müzik | her mesaj bir şarkı istemi → makam + usul + güfte; MP3 (ffmpeg varsa) / WAV, MIDI, güfte (.lrc) |
| 8 | `nexus-foto` | fotoğraf | her mesaj bir fotoğraf istemi → kendi sinir ağıyla 110 konuda 32×32 fotoğraf, 4K (3840×3840) PNG (varsayılan 4 aday) |

## Kullanım

```bash
nexus                          # model seçip sohbet
nexus -m 3                     # nexus-code ile başla
nexus --kod "rust'ta asal sayı bulan program yaz"
nexus --video "gün batımında denizde yüzen bir tekne" --saniye 5 --mp4
nexus --3d "bir masa ve dört sandalye"
nexus --muzik "hicaz makamında hüzünlü bir şarkı, ud ile" --saniye 60
nexus --sayfa "Gubi Kafe için menü sayfası"
nexus --diller                 # 135 dil + bu bilgisayarda kurulu derleyiciler
nexus --no-web                 # web katmanı kapalı (tamamen çevrimdışı; --offline ile aynı)
nexus --cikti D:\ciktilar      # üretilen dosyaların klasörü
python -m nexus.video --yetenekler
python -m nexus.three_d "kırmızı simit" --ac
```

USB'den: `terminal.bat` (çıktılar USB'deki `ciktilar` klasörüne yazılır).

## Komutlar

| Komut | Açıklama |
|---|---|
| `/calistir` | Son üretilen kodu bu bilgisayarda çalıştırır (onay ister; `-y` onaysız) |
| `/diller` | 135 dili ve kurulu derleyicileri listeler |
| `/video <istek>` | Video üretir (MP4; "gif" yazılırsa GIF de) |
| `/3d <istek>` | 3B model üretir |
| `/muzik <istek>` | Şarkı besteler: makam, usul, tempo, çalgı, güfte (MP3/WAV, MIDI, .lrc) |
| `/foto <istek>` | Fotoğraf üretir: kedi, at, gül, deniz, uçak ... (PNG; `/resim` da olur) |
| `/sayfa <istek>` | Web sayfası üretir |
| `/ac` | Son üretilen dosyayı açar (sayfa, 3B görüntüleyici, video, şarkı, fotoğraf) |
| `/web <sorgu>` | Webde arar |
| `/web on` · `/web off` · `/web test` | Otomatik web katmanını açar / kapatır, bağlantıyı dener |
| `/oku <adres>` | Bir web sayfasını okuyup özetler |
| `/sozluk <kelime>` | Sözlükte arar (60 bin temel + 500 bin ek kelime + 5 milyon çekim biçimi), yazım önerir |
| `/viki <konu>` | Yerel Türkçe Vikipedi'de arar (internetsiz) |
| `/morph <kelime>` | Kelimeyi kök + eklerine ayırır |
| `/sinir` · `/sinir yaz <metin>` · `/sinir eşle <kelimeler>` | Sinir ağlarının durumu · dil modeliyle devam yazdırma · video/3B ağıyla kelime eşleme |
| `/models` | Model değiştirir (8 model) |
| `/clear` · `/help` · `/exit` | Temizle · yardım · çıkış |

Sohbette doğal dille de yazabilirsin: "python'da fibonacci yaz", "bunu rust'a çevir", "go ve
rust farkı", "kotlin'de for döngüsü", "404 ne demek", "5 km kaç mil", "3d kırmızı küp yap",
"dönen küp videosu", "hicaz makamında bir şarkı yap", "kedi fotoğrafı yap", "portföy sitesi yap", "internette ara: yapay zeka".

## 135 dil

Görev programlarının hepsi beklenen çıktıyla karşılaştırılarak test edilir
(`python tools/test_langs.py`). Derleyicisi kurulu olmayan diller elle satır satır
(masa kontrolüyle) doğrulandı; bu dillerde küçük hatalar kalmış olabilir.
1.8.0'da eklenen 100 dilden 6'sı (awk, sed, Tcl, Vim script, VBScript, Brainfuck) bu bilgisayarda
çalıştırılarak paketlerindeki tüm görev ve şablon testlerinden geçti (87/87); diğerlerinin derleyicisi kurulu
değildi, kod yazılırken gözden geçirildi ama hiç çalıştırılmadı.

| Dil | Anahtar | Yıl | Geliştirme bilgisayarında |
|---|---|---|---|
| Python | `python` | 1991 | ✅ çalıştırıldı |
| JavaScript | `javascript` | 1995 | ✅ node |
| TypeScript | `typescript` | 2012 | ✅ node |
| Java | `java` | 1995 | ✅ javac |
| C | `c` | 1972 | ✅ MSVC |
| C++ | `cpp` | 1985 | ✅ MSVC |
| C# | `csharp` | 2000 | ✅ dotnet |
| Go | `go` | 2009 | masa kontrolü |
| Rust | `rust` | 2015 | ✅ rustc |
| Kotlin | `kotlin` | 2011 | ✅ kotlinc |
| Swift | `swift` | 2014 | masa kontrolü |
| PHP | `php` | 1995 | masa kontrolü |
| Ruby | `ruby` | 1995 | masa kontrolü |
| Dart | `dart` | 2011 | ✅ dart |
| Lua | `lua` | 1993 | masa kontrolü |
| Luau (Roblox) | `luau` | 2019 | masa kontrolü |
| GDScript (Godot) | `gdscript` | 2014 | masa kontrolü |
| R | `r` | 1993 | masa kontrolü |
| Julia | `julia` | 2012 | masa kontrolü |
| Perl | `perl` | 1987 | ✅ perl |
| Scala | `scala` | 2004 | masa kontrolü |
| Haskell | `haskell` | 1990 | masa kontrolü |
| Elixir | `elixir` | 2012 | masa kontrolü |
| Clojure | `clojure` | 2007 | masa kontrolü |
| F# | `fsharp` | 2005 | ✅ dotnet fsi |
| Zig | `zig` | 2016 | masa kontrolü |
| Nim | `nim` | 2008 | masa kontrolü |
| VB.NET | `vbnet` | 2002 | ✅ dotnet |
| Fortran | `fortran` | 1957 | masa kontrolü |
| Pascal (Free Pascal) | `pascal` | 1970 | masa kontrolü |
| Assembly (x86-64 NASM, Linux) | `assembly` | 1949 | masa kontrolü |
| SQL (SQLite) | `sql` | 1974 | ✅ sqlite3 |
| Bash | `bash` | 1989 | ✅ Git Bash |
| PowerShell | `powershell` | 2006 | ✅ Windows PowerShell 5.1 |
| Batch (cmd.exe) | `batch` | 1981 | ✅ cmd |
| Ada | `ada` | 1983 | masa kontrolü (çalıştırılmadı) |
| COBOL | `cobol` | 1959 | masa kontrolü (çalıştırılmadı) |
| D | `dlang` | 2001 | masa kontrolü (çalıştırılmadı) |
| Objective-C | `objectivec` | 1984 | masa kontrolü (çalıştırılmadı) |
| Odin | `odin` | 2016 | masa kontrolü (çalıştırılmadı) |
| V | `vlang` | 2019 | masa kontrolü (çalıştırılmadı) |
| Delphi | `delphi` | 1995 | masa kontrolü (çalıştırılmadı) |
| Mojo | `mojo` | 2023 | masa kontrolü (çalıştırılmadı) |
| Crystal | `crystal` | 2014 | masa kontrolü (çalıştırılmadı) |
| Vala | `vala` | 2006 | masa kontrolü (çalıştırılmadı) |
| OCaml | `ocaml` | 1996 | masa kontrolü (çalıştırılmadı) |
| Standard ML | `sml` | 1983 | masa kontrolü (çalıştırılmadı) |
| Erlang | `erlang` | 1986 | masa kontrolü (çalıştırılmadı) |
| Elm | `elm` | 2012 | IDE/sunucu gerekir |
| PureScript | `purescript` | 2013 | IDE/sunucu gerekir |
| ReScript | `rescript` | 2020 | IDE/sunucu gerekir |
| Gleam | `gleam` | 2019 | IDE/sunucu gerekir |
| Idris | `idris` | 2007 | masa kontrolü (çalıştırılmadı) |
| Lean | `lean` | 2013 | masa kontrolü (çalıştırılmadı) |
| Mercury | `mercury` | 1995 | masa kontrolü (çalıştırılmadı) |
| Common Lisp | `commonlisp` | 1984 | masa kontrolü (çalıştırılmadı) |
| Scheme | `scheme` | 1975 | masa kontrolü (çalıştırılmadı) |
| Racket | `racket` | 1995 | masa kontrolü (çalıştırılmadı) |
| Emacs Lisp | `emacslisp` | 1985 | masa kontrolü (çalıştırılmadı) |
| Fennel | `fennel` | 2016 | masa kontrolü (çalıştırılmadı) |
| Janet | `janet` | 2017 | masa kontrolü (çalıştırılmadı) |
| Hy | `hy` | 2013 | masa kontrolü (çalıştırılmadı) |
| Logo | `logo` | 1967 | masa kontrolü (çalıştırılmadı) |
| Factor | `factor` | 2003 | masa kontrolü (çalıştırılmadı) |
| Forth | `forth` | 1970 | masa kontrolü (çalıştırılmadı) |
| AWK | `awk` | 1977 | ✅ gawk |
| sed | `sed` | 1974 | ✅ sed |
| Tcl | `tcl` | 1988 | ✅ tclsh |
| Raku | `raku` | 2015 | masa kontrolü (çalıştırılmadı) |
| Groovy | `groovy` | 2003 | masa kontrolü (çalıştırılmadı) |
| CoffeeScript | `coffeescript` | 2009 | masa kontrolü (çalıştırılmadı) |
| LiveScript | `livescript` | 2011 | masa kontrolü (çalıştırılmadı) |
| MoonScript | `moonscript` | 2011 | masa kontrolü (çalıştırılmadı) |
| Wren | `wren` | 2013 | masa kontrolü (çalıştırılmadı) |
| Pike | `pike` | 1994 | masa kontrolü (çalıştırılmadı) |
| MATLAB | `matlab` | 1984 | masa kontrolü (çalıştırılmadı) |
| GNU Octave | `octave` | 1993 | masa kontrolü (çalıştırılmadı) |
| Wolfram Language | `wolfram` | 1988 | masa kontrolü (çalıştırılmadı) |
| Stata | `stata` | 1985 | IDE/sunucu gerekir |
| SAS | `sas` | 1976 | IDE/sunucu gerekir |
| J | `jlang` | 1990 | masa kontrolü (çalıştırılmadı) |
| q / kdb+ | `qkdb` | 2003 | masa kontrolü (çalıştırılmadı) |
| Chapel | `chapel` | 2009 | masa kontrolü (çalıştırılmadı) |
| CUDA C++ | `cuda` | 2007 | masa kontrolü (çalıştırılmadı) |
| Harbour | `harbour` | 1999 | masa kontrolü (çalıştırılmadı) |
| fish | `fish` | 2005 | masa kontrolü (çalıştırılmadı) |
| Nushell | `nushell` | 2019 | masa kontrolü (çalıştırılmadı) |
| Makefile (GNU Make) | `makefile` | 1976 | masa kontrolü (çalıştırılmadı) |
| CMake | `cmake` | 2000 | masa kontrolü (çalıştırılmadı) |
| Nix | `nix` | 2003 | masa kontrolü (çalıştırılmadı) |
| jq | `jq` | 2012 | masa kontrolü (çalıştırılmadı) |
| Vim script | `vimscript` | 1991 | ✅ vim |
| AutoHotkey | `autohotkey` | 2003 | masa kontrolü (çalıştırılmadı) |
| AutoIt | `autoit` | 1999 | masa kontrolü (çalıştırılmadı) |
| AppleScript | `applescript` | 1993 | masa kontrolü (çalıştırılmadı) |
| VBA | `vba` | 1993 | IDE/sunucu gerekir |
| VBScript | `vbscript` | 1996 | ✅ cscript |
| QBasic / QuickBASIC | `qbasic` | 1991 | masa kontrolü (çalıştırılmadı) |
| FreeBASIC | `freebasic` | 2004 | masa kontrolü (çalıştırılmadı) |
| PureBasic | `purebasic` | 1998 | masa kontrolü (çalıştırılmadı) |
| GML (GameMaker Language) | `gml` | 1999 | IDE/sunucu gerekir |
| Visual FoxPro | `foxpro` | 1995 | IDE/sunucu gerekir |
| Ring | `ring` | 2016 | masa kontrolü (çalıştırılmadı) |
| Red | `red` | 2011 | masa kontrolü (çalıştırılmadı) |
| REXX | `rexx` | 1979 | masa kontrolü (çalıştırılmadı) |
| ABAP | `abap` | 1983 | IDE/sunucu gerekir |
| Apex (Salesforce) | `apex` | 2006 | IDE/sunucu gerekir |
| PL/SQL | `plsql` | 1991 | IDE/sunucu gerekir |
| T-SQL (Transact-SQL) | `tsql` | 1987 | IDE/sunucu gerekir |
| Solidity | `solidity` | 2014 | IDE/sunucu gerekir |
| Ballerina | `ballerina` | 2017 | masa kontrolü (çalıştırılmadı) |
| Haxe | `haxe` | 2005 | masa kontrolü (çalıştırılmadı) |
| Hack | `hack` | 2014 | masa kontrolü (çalıştırılmadı) |
| Smalltalk | `smalltalk` | 1972 | masa kontrolü (çalıştırılmadı) |
| Eiffel | `eiffel` | 1986 | IDE/sunucu gerekir |
| VHDL | `vhdl` | 1987 | masa kontrolü (çalıştırılmadı) |
| Verilog | `verilog` | 1984 | masa kontrolü (çalıştırılmadı) |
| GLSL | `glsl` | 2004 | IDE/sunucu gerekir |
| Arduino | `arduino` | 2005 | IDE/sunucu gerekir |
| Processing | `processing` | 2001 | masa kontrolü (çalıştırılmadı) |
| Pawn | `pawn` | 1998 | masa kontrolü (çalıştırılmadı) |
| MQL5 | `mql5` | 2009 | IDE/sunucu gerekir |
| MIPS Assembly | `mips` | 1985 | masa kontrolü (çalıştırılmadı) |
| ARM64 Assembly | `armasm` | 2011 | masa kontrolü (çalıştırılmadı) |
| RISC-V Assembly | `riscv` | 2010 | masa kontrolü (çalıştırılmadı) |
| Prolog | `prolog` | 1972 | masa kontrolü (çalıştırılmadı) |
| Pony | `pony` | 2015 | masa kontrolü (çalıştırılmadı) |
| Modula-2 | `modula2` | 1978 | masa kontrolü (çalıştırılmadı) |
| Io | `iolang` | 2002 | masa kontrolü (çalıştırılmadı) |
| PostScript | `postscript` | 1982 | masa kontrolü (çalıştırılmadı) |
| Brainfuck | `brainfuck` | 1993 | ✅ yerleşik yorumlayıcı |
| PL/pgSQL | `plpgsql` | 1998 | masa kontrolü (çalıştırılmadı) |
| Simula | `simula` | 1967 | masa kontrolü (çalıştırılmadı) |
| ActionScript 3 | `actionscript` | 2006 | IDE/sunucu gerekir |
| Small Basic | `smallbasic` | 2008 | masa kontrolü (çalıştırılmadı) |

`/calistir` kodu senin derleyicilerinle çalıştırır. **Bu bir güvenlik kum havuzu değildir**:
kod senin kullanıcı yetkilerinle çalışır, güvenmediğin kodu çalıştırma.

## nexus-video ve nexus-3d

İkisi de saf Python'dur, ek kütüphane gerekmez, sinir ağı kullanmaz.

- **nexus-video**: istemi bir sözlükle çözer (gün doğumu/batımı, gece, uzay, sualtı, deniz,
  şehir, orman, çöl; yağmur, kar, fırtına, gökkuşağı, havai fişek, kuzey ışıkları; tekne, araba,
  roket, kuş, balık, çöp adam...; tırnak içindeki yazılar; kamera hareketleri; piksel, neon, eski
  film, sinematik stiller; "önce..., sonra..." ile çoklu çekim; nexus-3d ile 3B çekimler) ve
  sahneyi kare kare çizer. Varsayılan 4 sn · 12 fps · 320×180; en çok 12 sn, 24 fps, 640×360.
  MP4 ve PNG afiş varsayılan olarak **4K**'ya (3840×2160) büyütülür (ffmpeg Lanczos + keskinleştirme; `--kucuk` ile
  çizim boyutunda kalır). GIF ve kareler çizim boyutundadır.
  Çıktı MP4'tür (H.264, `ffmpeg` gerekir); istemde "gif" geçerse ya da `--gif` verilirse GIF de
  üretilir. ffmpeg bulunamazsa video GIF olarak verilir.
- **nexus-3d**: 65 şekil/nesne (küp, küre, simit, dişli çark, merdiven, vazo, ev, ağaç, masa,
  sandalye, roket, robot, kale, satürn, labirent, şehir, arazi, molekül, DNA, 3B yazı...),
  sayılar, renkler, boyutlar ve yerleşimler. STL'de 1 birim = 1 cm.

Dosyalar varsayılan olarak `~/nexus-ciktilar/` altına (ya da `NEXUS_OUT` / `--cikti`) yazılır.

## nexus-musix

Metinden Türkçe şarkı: `/muzik hicaz aksak hüzünlü`, `nexus --muzik "..."` ya da
`python -m nexus.music "uşşak şarkı, sözleri: Gönlüm sana / düştü yine"`.

- **Makam ve usul:** 13 makam (rast, uşşak, hüseyni, hicaz, nihavend, kürdilihicazkâr, saba, hüzzam,
  segâh, hicazkâr, mahur, bûselik, karcığar; Arel-Ezgi-Uzdilek 53 koma) ve 12 usul (sofyan, aksak,
  ağır aksak, düyek, curcuna, semâi, yürük semâi, devr-i hindî, Türk aksağı ...). Belirtilmezse
  ruh hâlinden ("hüzünlü", "neşeli", "hasret") seçilir.
- **Form:** SAZ · ZEMİN · NAKARAT · MEYAN · NAKARAT · SAZ. Dizeler güçlüde ve kararda biter.
- **Ses:** kendi sentezleyicisi — ney, keman (dalga tablosu), ud, kanun (Karplus-Strong), def
  vuruşları; ud bir oktav pestten eşlik eder. Perdeler 53 komaya 3 cent içinde uyar.
- **Dosyalar:** MP3 (ffmpeg varsa) ve WAV, MIDI (komalar perde bükmeyle), güfte `.lrc` ve
  nota metni `.txt`. En çok 180 sn.
- **Sinir ağı:** `nexus-musix` (~10,8 M parametre) SymbTr makam müziği derlemiyle
  (2200 eser, CC BY-NC-SA 4.0) eğitilir: `python tools/musix_veri.py --kaynak SymbTr/txt --cikti veri`
  + `python tools/sinir_egit.py --modeller nexus-musix`. Eserlerin ~%3'ü eğitimde hiç görülmez;
  ağ ezberlemeye başlayınca sınama kaybı yükselir ve yalnızca en iyi ağırlık saklanır. Ağ yoksa
  kural tabanlı besteci çalışır.
- **Dürüst not:** insan sesiyle şarkı söyleme yoktur; melodiyi çalgı çalar, güfte zamanlı
  metin olarak verilir. Güfte verilmezse nexus kendi kısa dizelerini kullanır.

## nexus-foto

Türkçe istemden fotoğraf: `/foto kedi`, `nexus --foto "denizde gemi fotoğrafı"` ya da
`python -m nexus.foto "9 tane at fotoğrafı" --tohum 7`.

- **Kendi sinir ağı:** `nexus-foto` (~10,8 M parametre) fotoğrafı soldan sağa, yukarıdan aşağı
  piksel piksel yazan bir dil modelidir. Her eğitim örneği tam bir fotoğraftır: 24 karakterlik
  Türkçe konu adı + 32×32 = 1024 piksel; her piksel k-ortalamalarla bulunmuş 200 renklik paletten
  bir "harf"tir. Ağ yalnızca palet renklerinden seçer; nexus sonucu 4K'ya (3840×3840) büyütür: Lanczos-3 ile adım adım ×2 ve ara adımlarda hafif keskinleştirme (`nexus/foto/buyut.py`, sinir ağı değil; yeni ayrıntı eklemez). `--kucuk` eski 256 boyutunu verir.
- **Konular:** CIFAR-10 ve CIFAR-100'deki 110 sınıf, Türkçe adlarıyla: kedi, köpek, at, geyik,
  kurbağa, kuş, uçak, araba, gemi, kamyon, elma, gül, ayçiçeği, deniz, dağ, orman, bulut, köprü,
  kale, tren, tilki, aslan, kaplan ... Türkçe ekler anlaşılır ("köpeğin resmi", "atlar").
- **Adet:** varsayılan 4 aday (ızgara PNG + her biri ayrı PNG); "9 tane", "iki", "bir tane" anlaşılır.
- **Veri ve eğitim:** `python tools/foto_veri.py --kaynak cifar-10-binary.tar.gz cifar-100-binary.tar.gz
  --cikti veri` (ikili sürümler; pickle açılmaz) + `python tools/sinir_egit.py --modeller nexus-foto`.
  Eğitim pencereleri her zaman bir fotoğrafın başından başlar; CIFAR sınama fotoğraflarının beşte
  biri eğitimde hiç görülmez ve yalnızca en iyi sınama kaybındaki ağırlık saklanır.
- **Yedek:** ağ yoksa ya da konu ağın bilmediği bir şeyse sahne, nexus-video'nun kurallı çizim
  motoruyla tek kare olarak çizilir (yanıtta açıkça yazar).
- **Dürüst not:** 32×32 piksellik fotoğraflar küçüktür; büyütülünce bulanık görünür. Ağ konuyu
  ve renk dağılımını öğrenir, ince ayrıntıyı değil. İstemdeki konu dışındaki ayrıntılar
  ("gün batımında", "kırmızı") ağa iletilmez.

## Yerel Vikipedi

Türkçe Vikipedi dökümünü (~1 GB, dumps.wikimedia.org) bir kez indirip yerel bilgi bankasına çevir:

```bash
python tools/build_wiki.py trwiki-latest-pages-articles.xml.bz2   # yerel_veri/vikipedi.db kurar
python tools/build_lexicon.py                                     # ek sözlüğü Vikipedi kelimeleriyle yeniler
python tools/build_forms.py                                       # 5.000.000 çekim biçiminin kök tablosu
```

Kurulum ~600 bin maddeyi okur, metinleri sıkıştırıp tam metin dizini kurar ve veritabanının yerini
`~/.nexus/config.json` içine yazar; böylece hangi klasörden çalıştırılırsa çalıştırılsın tüm modeller
onu bulur (`NEXUS_WIKI_DB` ile de verilebilir). Vikipedi içeriği CC BY-SA 4.0 olduğu ve büyük olduğu
için veritabanı repoya konmaz. Cevaplar madde girişinden kısa bir özet verir ve kaynağı belirtir.

## Web erişimi ve gizlilik

nexus yerel önceliklidir. Web katmanı açıkken (varsayılan) yerel motor bir soruya "kaydım yok"
derse soru Vikipedi / DuckDuckGo'ya sorulur; nexus-code ve nexus-deep "X nedir" sorularında
yerel kart yoksa Vikipedi özetine bakar. Ayrıca `/web <sorgu>`, `/oku <adres>` ya da "internette
ara: ..." ile açıkça arama yapılabilir. Gönderilen tek şey sorgu ya da adrestir. Yerel ağ
adresleri (127.0.0.1, 192.168.x.x ...) `/oku` ile açılmaz. `/web off`, `--no-web` veya
`--offline` ile web tamamen kapanır.

## Testler

```bash
python -B -m unittest discover -s tests -t .     # 439 birim testi
python -B tools/test_langs.py                     # 135 dilin programlarını kurulu derleyicilerle çalıştırır
python -B tools/build_vocab.py --report          # 60.000 kelimelik sözlüğü yerel kaynaklardan yeniden üretir
python -B tools/build_lexicon.py                  # 500.000 kelimelik ek sözlüğü (Vosk + Vikipedi) yeniden üretir
python -B tools/build_forms.py                    # 5.000.000 çekim biçimini tam sayar, yazar ve yeniden sayarak doğrular
python -B tools/sinir_veri.py --cikti sv --db yerel_veri/vikipedi.db   # sinir ağı eğitim verisi
python -B tools/sinir_egit.py --veri sv --cikti so --kucuk --adim 300  # küçük yerel eğitim denemesi (JAX)
```

Windows'ta Türkçe konsol için `PYTHONUTF8=1` önerilir (`terminal.bat` bunu ayarlar).

## Kurulum

### Linux / macOS
```bash
curl -sSL https://raw.githubusercontent.com/satitem/nexus/main/install.sh | bash
```

### Windows (PowerShell)
```powershell
irm https://raw.githubusercontent.com/satitem/nexus/main/install.ps1 | iex
```

### Elle kurulum
```bash
pip install --user --upgrade nexus-ai
# olmazsa:
pip install --user --upgrade "git+https://github.com/satitem/nexus.git"
```

Gereksinim: Python 3.8+. Terminal arayüzü için `rich`, `prompt_toolkit`, `pygments` (kurulumla gelir).

## Kaggle'da çalıştır

[![Kaggle'da aç](https://kaggle.com/static/images/open-in-kaggle.svg)](https://kaggle.com/kernels/welcome?src=https://github.com/satitem/nexus/blob/main/kaggle/nexus_kaggle.ipynb)

`kaggle/nexus_kaggle.ipynb` defteri nexus'u GitHub'dan indirir, testleri çalıştırır, isteğe bağlı yerel
Vikipedi'yi kurar ve `sor("...")` + etkileşimli sohbet verir. Kaggle'da *Settings → Internet: On* gerekir.
Defter `python tools/make_kaggle_notebook.py` ile yeniden üretilir.

**TPU/GPU notu:** sohbet defteri işlemcide çalışır (*Accelerator: None* yeterli). TPU, sinir ağlarını
**eğitmek** içindir:

[![Kaggle'da aç](https://kaggle.com/static/images/open-in-kaggle.svg)](https://kaggle.com/kernels/welcome?src=https://github.com/satitem/nexus/blob/main/kaggle/nexus_sinir_egitim.ipynb)

`kaggle/nexus_sinir_egitim.ipynb`: *Accelerator: TPU v5e-8*, *Internet: On*, sonra *Save Version →
Save & Run All*. Türkçe Vikipedi dökümünü indirip veriyi hazırlar, altı ağı TPU'nun ayrı
çekirdeklerinde aynı anda eğitir, süre dolmadan `nexus-sinir/*.npz` + `nexus-sinir.zip` olarak
kaydeder. 10.000.000 adıma bir oturumda ulaşılmazsa önceki sürümün çıktısını *Add Input* ile ekleyip
yeniden çalıştır; kaldığı yerden devam eder.

## Lisans
**CC0 1.0 Universal — "No Rights Reserved"** (kamu malı): nexus'un kodunu istediğin gibi
kullanabilir, değiştirebilir, dağıtabilirsin; izin ya da atıf gerekmez — bkz. [LICENSE](LICENSE).
Başka kaynaklardan türetilmiş veri dosyaları (Vikisözlük, Vikipedi, Vosk) kendi lisanslarıyla gelir:
[DATA_LICENSES.md](DATA_LICENSES.md).
