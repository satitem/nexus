"""Ek diller — kabuklar, derleme ve yapılandırma dilleri, otomasyon: fish, Nushell, Makefile, CMake, Nix, jq,
Vim script, AutoHotkey, AutoIt, AppleScript."""

from __future__ import annotations

from ._ek import ek, table


def _mk(s: str) -> str:
    """Makefile örneklerinde 4 boşlukla başlayan tarif satırlarını gerçek sekmeye çevirir."""
    return "\n".join(("\t" + ln[4:]) if ln.startswith("    ") else ln for ln in s.split("\n"))


FISH = ek(
    "fish", "fish", ("fish shell", "fish kabugu", "friendly interactive shell", "fish betigi"), ("fish",),
    year=2005, creator="Axel Liljencrantz (sonra fish-shell topluluğu)",
    paradigm="etkileşimli kabuk ve betik dili; komut tabanlı",
    typing="her değişken bir dizge listesidir",
    execution="yorumlanır",
    memory="otomatik",
    used_for="etkileşimli terminal kullanımı, kabuk betikleri, kişisel otomasyon",
    tooling="fish, fish_config (web ayarları), fisher / Oh My Fish eklentileri",
    ext=".fish", version="fish 3.7 / 4.x",
    card=("fish (friendly interactive shell), kutudan çıktığı gibi renklendirme, otomatik öneri ve sekme "
          "tamamlama sunan kullanıcı dostu bir Unix kabuğudur. Bash ile uyumlu olmayı hedeflemez: değişkenler "
          "`set x 5` ile atanır, bloklar `end` ile kapanır, komut yerine koyma `(komut)` biçimindedir ve her "
          "değişken bir listedir. Aritmetik `math` komutuyla, dizge işleri `string` komutuyla yapılır."),
    pitfalls=("Bash sözdizimi çalışmaz: `x=5` yerine `set x 5`, `$(...)` yerine `(...)`, `fi`/`done` yerine `end` kullan.",
              "Aritmetik için `math` komutu gerekir: `set y (math $x + 1)`; çarpımda `*`'ı tırnakla: `math 3 '*' 4`.",
              "Listeler 1'den başlar: `$items[1]` ilk elemandır; `$items[-1]` sonuncudur."),
    run_cmd="fish main.fish", toolchain="fish shell", comment="#", index_base=1,
    snippets={
        "hello": r'''echo "Merhaba, nexus!"''',
        "fibonacci": r'''set a 0
set b 1
set fib
for i in (seq 10)
    set -a fib $a
    set t (math $a + $b)
    set a $b
    set b $t
end
echo $fib''',
        "factorial": r'''function factorial
    if test $argv[1] -le 1
        echo 1
    else
        math $argv[1] '*' (factorial (math $argv[1] - 1))
    end
end
echo "10! = "(factorial 10)''',
        "primes": r'''function is_prime
    set n $argv[1]
    test $n -lt 2; and return 1
    for i in (seq 2 (math "floor(sqrt($n))"))
        test (math $n % $i) -eq 0; and return 1
    end
    return 0
end
set primes
for n in (seq 2 30)
    is_prime $n; and set -a primes $n
end
echo $primes''',
        "fizzbuzz": r'''for i in (seq 15)
    if test (math $i % 15) -eq 0
        echo FizzBuzz
    else if test (math $i % 3) -eq 0
        echo Fizz
    else if test (math $i % 5) -eq 0
        echo Buzz
    else
        echo $i
    end
end''',
        "reverse": r'''set chars (string split '' "nexus")
string join '' $chars[-1..1]''',
        "sort": r'''string join ' ' (printf '%s\n' 5 3 8 1 9 2 | sort -n)''',
        "wordcount": r'''set words (string split ' ' "elma armut elma kiraz armut elma" | sort)
for w in (printf '%s\n' $words | uniq)
    echo "$w: "(count (string match -- $w $words))
end''',
        "class": r'''# fish'te sınıf yoktur: fonksiyon + argüman adları kullanılır.
function describe --argument-names name score
    echo "$name: $score puan"
end
describe Ada 36''',
        "file": r'''echo nexus > nexus_demo.txt
read -l line < nexus_demo.txt
echo $line''',
        "error": r'''if not math "abc + 1" >/dev/null 2>&1
    echo "Hata bulundu"
end''',
        "gcd": r'''function gcd --argument-names a b
    while test $b -ne 0
        set t $b
        set b (math $a % $b)
        set a $t
    end
    echo $a
end
echo "gcd(48, 18) = "(gcd 48 18)''',
        "binsearch": r'''set items 1 3 5 7 9 11
set target 7
set low 1
set high (count $items)
set found -1
while test $low -le $high
    set mid (math "floor(($low + $high) / 2)")
    if test $items[$mid] -eq $target
        set found $mid
        break
    else if test $items[$mid] -lt $target
        set low (math $mid + 1)
    else
        set high (math $mid - 1)
    end
end
echo "Bulundu: indeks $found"''',
        "palindrome": r'''set word kayak
set chars (string split '' $word)
if test "$word" = (string join '' $chars[-1..1])
    echo "$word bir palindrom"
else
    echo "$word bir palindrom degil"
end''',
    },
    notes={"error": "fish'te istisna yoktur; komutun çıkış durumu (`not`, `and`, `or`) denetlenir."},
    params=(
        "for i in (seq @A@ @B@)\n    echo $i\nend",
        "set total 0\nfor i in (seq @A@ @B@)\n    set total (math $total + $i)\nend\necho $total",
        "for i in (seq @A@ @B@)\n    if @COND@\n        echo $i\n    end\nend",
        "set total 0\nfor i in (seq @A@ @B@)\n    if @COND@\n        set total (math $total + $i)\n    end\nend\necho $total",
        "test (math $i % @K@) -eq 0", "test (math $i % @K@) -ne 0", "@X@; and @Y@"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "set count 0\nset -gx EDITOR vim   # dışa aktarılan global",
        "fonksiyon": "function square\n    math $argv[1] '*' $argv[1]\nend",
        "kosul": "if test $x -gt 0\n    echo pozitif\nelse\n    echo \"pozitif degil\"\nend",
        "dongu_for": "for i in (seq 10)\n    echo $i\nend",
        "dongu_while": "while test $n -gt 0\n    set n (math $n - 1)\nend",
        "liste": "set items 1 2 3\nset -a items 4\necho $items[1]",
        "metin": "string upper \"nexus\"\nstring replace eski yeni $text",
        "hata": "if not komut\n    echo \"komut basarisiz\" >&2\nend",
        "import": "source ~/.config/fish/ortak.fish",
        "giris": "read -P \"Adin? \" name",
    },
    keywords="set function end if else for in while begin switch case and or not return argv",
    builtins="echo math string count test seq read source contains status printf functions",
    signatures=("set -a ", "(math ", "string split", "string join", "--argument-names", "\nend"),
)

NUSHELL = ek(
    "nushell", "Nushell", ("nushell", "nu shell", "nushell dili", "nu kabugu"), ("nu",),
    year=2019, creator="Jonathan Turner, Yehuda Katz ve Andrés Robalino",
    paradigm="yapısal veri kabuğu: boru hatlarında tablolar/kayıtlar akar; fonksiyonel",
    typing="tipli değerler (int, string, list, record, table...), isteğe bağlı tip bildirimleri",
    execution="yorumlanır (Rust ile yazılmış kabuk)",
    memory="otomatik",
    used_for="yapısal veri (JSON, CSV, YAML) işleme, terminal kullanımı, çapraz platform betikler",
    tooling="nu, nupm, eklentiler (plugin), config.nu",
    ext=".nu", version="Nushell 0.9x",
    card=("Nushell, metin akışı yerine tablolar ve kayıtlar gibi yapısal verilerin boru hatlarında aktığı modern "
          "bir kabuktur: `ls | where size > 1mb | sort-by modified` gibi komutlar SQL'e benzer biçimde çalışır. "
          "JSON, CSV, YAML ve TOML dosyalarını `open` ile doğrudan tabloya çevirir. Değerlerin tipleri vardır, "
          "değişkenler varsayılan olarak değişmezdir (`let`), değişebilenler `mut` ile bildirilir."),
    pitfalls=("Değişkenler `$` ile okunur ve varsayılan olarak değişmezdir; güncellenecekse `mut` kullan.",
              "`$\"...\"` dizge yerleştirmesinde parantezler ifade sayılır; düz parantez için `\\(` yaz.",
              "Bash sözdizimi (`&&`, `$(...)`, `export`) çalışmaz; komut yerine koyma `(komut)` biçimindedir."),
    run_cmd="nu main.nu", toolchain="Nushell (nu)", comment="#",
    snippets={
        "hello": r'''print "Merhaba, nexus!"''',
        "fibonacci": r'''mut a = 0
mut b = 1
mut fib = []
for i in 0..9 {
    $fib = ($fib | append $a)
    let t = $a + $b
    $a = $b
    $b = $t
}
print ($fib | into string | str join " ")''',
        "factorial": r'''def factorial [n: int] {
    if $n <= 1 { 1 } else { $n * (factorial ($n - 1)) }
}
print $"10! = (factorial 10)"''',
        "primes": r'''def is-prime [n: int] {
    if $n < 2 { return false }
    mut i = 2
    while $i * $i <= $n {
        if $n mod $i == 0 { return false }
        $i += 1
    }
    true
}
print (2..30 | where {|n| is-prime $n } | into string | str join " ")''',
        "fizzbuzz": r'''for i in 1..15 {
    if $i mod 15 == 0 {
        print "FizzBuzz"
    } else if $i mod 3 == 0 {
        print "Fizz"
    } else if $i mod 5 == 0 {
        print "Buzz"
    } else {
        print $i
    }
}''',
        "reverse": r'''print ("nexus" | str reverse)''',
        "sort": r'''print ([5 3 8 1 9 2] | sort | into string | str join " ")''',
        "wordcount": r'''"elma armut elma kiraz armut elma"
| split row " "
| uniq --count
| sort-by value
| each {|r| print $"($r.value): ($r.count)" }
| ignore''',
        "class": r'''# Nushell'de sınıf yoktur: kayıt (record) + özel komut kullanılır.
def describe [p: record] {
    $"($p.name): ($p.score) puan"
}
print (describe {name: "Ada", score: 36})''',
        "file": r'''"nexus\n" | save --force nexus_demo.txt
print (open nexus_demo.txt | str trim)''',
        "error": r'''try {
    "abc" | into int
} catch {
    print "Hata bulundu"
}''',
        "gcd": r'''def gcd [a: int, b: int] {
    if $b == 0 { $a } else { gcd $b ($a mod $b) }
}
print ("gcd(48, 18) = " + (gcd 48 18 | into string))''',
        "binsearch": r'''def binary-search [items: list<int>, target: int] {
    mut low = 0
    mut high = ($items | length) - 1
    while $low <= $high {
        let mid = ($low + $high) // 2
        let v = ($items | get $mid)
        if $v == $target { return $mid }
        if $v < $target { $low = $mid + 1 } else { $high = $mid - 1 }
    }
    -1
}
print $"Bulundu: indeks (binary-search [1 3 5 7 9 11] 7)"''',
        "palindrome": r'''let word = "kayak"
if $word == ($word | str reverse) {
    print $"($word) bir palindrom"
} else {
    print $"($word) bir palindrom degil"
}''',
    },
    params=(
        "for i in @A@..@B@ {\n    print $i\n}",
        "print (@A@..@B@ | math sum)",
        "for i in @A@..@B@ {\n    if @COND@ {\n        print $i\n    }\n}",
        "print (@A@..@B@ | where {|i| @COND@ } | math sum)",
        "$i mod @K@ == 0", "$i mod @K@ != 0", "@X@ and @Y@"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "let name = \"Ada\"\nmut count = 0\n$count += 1",
        "sabit": "const MAX = 100",
        "fonksiyon": "def square [x: int] {\n    $x * $x\n}",
        "kosul": "if $x > 0 { print \"pozitif\" } else { print \"pozitif degil\" }",
        "dongu_for": "for i in 1..10 {\n    print $i\n}",
        "dongu_while": "while $n > 0 {\n    $n -= 1\n}",
        "liste": "let items = [1 2 3]\nlet more = ($items | append 4)",
        "sozluk": "let ages = {Ada: 36}\n$ages.Ada",
        "hata": "try {\n    risky\n} catch {|e|\n    print $e.msg\n}",
        "import": "use std assert\nsource ortak.nu",
        "lambda": "[1 2 3] | each {|x| $x * 2 }",
        "giris": "let name = (input \"Adin? \")",
    },
    keywords="let mut const def if else for in while loop return try catch use source where each",
    builtins="print open save ls get select sort-by uniq length append split str into math each ignore",
    signatures=("print $\"", "| str join", "| into string", "def ", "{|"),
)

MAKEFILE = ek(
    "makefile", "Makefile (GNU Make)", ("makefile", "gnu make", "make dosyasi", "makefile dili", "gmake"),
    ("make",),
    year=1976, creator="Stuart Feldman (Bell Labs)",
    paradigm="bildirimsel bağımlılık kuralları (hedef: önkoşullar + tarif); makro/fonksiyon dili",
    typing="tipsiz (her şey metin; değişkenler genişletilen dizgeler)",
    execution="make yorumlar; tarifler (recipe) kabukta (sh) çalıştırılır",
    memory="otomatik",
    used_for="C/C++ projelerini derleme, görev çalıştırıcı, yeniden üretilebilir iş akışları",
    tooling="GNU Make, BSD make, `make -j` paralel derleme, CMake/Autotools tarafından üretilen Makefile'lar",
    ext=".mk", version="GNU Make 4.x", filename="Makefile",
    card=("Makefile, `hedef: önkoşullar` kurallarıyla neyin neye bağlı olduğunu bildiren ve yalnızca değişen "
          "dosyaları yeniden derleyen make aracının dilidir. Her kuralın altındaki tarif satırları sekmeyle "
          "başlar ve kabukta çalışır; `$(CC)`, `$@`, `$<` gibi değişkenler ve `$(sort)`, `$(foreach)`, `$(shell)` "
          "gibi fonksiyonlar vardır. 1976'dan beri C dünyasının derleme aracıdır ve bugün görev çalıştırıcı olarak "
          "da kullanılır."),
    pitfalls=("Tarif satırları boşlukla değil SEKME karakteriyle başlamalıdır; aksi halde 'missing separator' hatası alırsın.",
              "Her tarif satırı ayrı bir kabukta çalışır; değişkeni korumak için satırları `; \\` ile birleştir.",
              "Kabuk değişkenleri tarifte `$$x` diye yazılır; tek `$` make değişkenidir.",
              "make'in kendi aritmetiği yoktur; hesaplar kabukta (`$$((a + b))`) yapılır."),
    run_cmd="make -s", toolchain="GNU Make + POSIX sh", comment="#",
    snippets={
        "hello": _mk(r'''all:
    @echo "Merhaba, nexus!"'''),
        "fibonacci": _mk(r'''all:
    @a=0; b=1; out=""; \
    for i in 1 2 3 4 5 6 7 8 9 10; do \
        out="$$out $$a"; t=$$((a + b)); a=$$b; b=$$t; \
    done; \
    echo $${out# }'''),
        "factorial": _mk(r'''all:
    @f=1; for i in $$(seq 1 10); do f=$$((f * i)); done; echo "10! = $$f"'''),
        "primes": _mk(r'''NUMS := $(shell seq 2 30)

all:
    @out=""; for n in $(NUMS); do \
        p=1; i=2; \
        while [ $$((i * i)) -le $$n ]; do \
            [ $$((n % i)) -eq 0 ] && p=0; i=$$((i + 1)); \
        done; \
        [ $$p -eq 1 ] && out="$$out $$n"; \
    done; \
    echo $${out# }'''),
        "fizzbuzz": _mk(r'''all:
    @for i in $$(seq 1 15); do \
        if [ $$((i % 15)) -eq 0 ]; then echo FizzBuzz; \
        elif [ $$((i % 3)) -eq 0 ]; then echo Fizz; \
        elif [ $$((i % 5)) -eq 0 ]; then echo Buzz; \
        else echo $$i; fi; \
    done'''),
        "reverse": _mk(r'''all:
    @echo nexus | rev'''),
        "sort": _mk(r'''NUMBERS := 5 3 8 1 9 2

all:
    @echo $(sort $(NUMBERS))'''),
        "wordcount": _mk(r'''WORDS := elma armut elma kiraz armut elma

all:
    @$(foreach w,$(sort $(WORDS)),echo "$(w): $(words $(filter $(w),$(WORDS)))";)'''),
        "class": _mk(r'''# Make'te sınıf yoktur; $(call) ile parametreli makro kullanılır.
describe = $(1): $(2) puan

all:
    @echo "$(call describe,Ada,36)"'''),
        "file": _mk(r'''$(file >nexus_demo.txt,nexus)

all:
    @echo "$(file <nexus_demo.txt)"'''),
        "error": _mk(r'''all:
    @expr abc + 1 >/dev/null 2>&1 || echo "Hata bulundu"'''),
        "gcd": _mk(r'''all:
    @a=48; b=18; \
    while [ $$b -ne 0 ]; do t=$$((a % b)); a=$$b; b=$$t; done; \
    echo "gcd(48, 18) = $$a"'''),
        "binsearch": _mk(r'''ITEMS := 1 3 5 7 9 11

all:
    @low=0; high=$$(($(words $(ITEMS)) - 1)); found=-1; \
    while [ $$low -le $$high ]; do \
        mid=$$(((low + high) / 2)); \
        v=$$(echo $(ITEMS) | cut -d' ' -f$$((mid + 1))); \
        if [ $$v -eq 7 ]; then found=$$mid; break; \
        elif [ $$v -lt 7 ]; then low=$$((mid + 1)); \
        else high=$$((mid - 1)); fi; \
    done; \
    echo "Bulundu: indeks $$found"'''),
        "palindrome": _mk(r'''WORD := kayak

all:
    @if [ "$(WORD)" = "$$(echo $(WORD) | rev)" ]; then \
        echo "$(WORD) bir palindrom"; \
    else \
        echo "$(WORD) bir palindrom degil"; \
    fi'''),
    },
    notes={"file": "`$(file ...)` fonksiyonu GNU Make 4.2 ve sonrasında vardır.",
           "fibonacci": "Make'in aritmetiği yoktur; sayısal işler tarifteki kabukta (`$$((...))`) yapılır."},
    params=(
        _mk("all:\n    @for i in $$(seq @A@ @B@); do echo $$i; done"),
        _mk("all:\n    @total=0; for i in $$(seq @A@ @B@); do total=$$((total + i)); done; echo $$total"),
        _mk("all:\n    @for i in $$(seq @A@ @B@); do if @COND@; then echo $$i; fi; done"),
        _mk("all:\n    @total=0; for i in $$(seq @A@ @B@); do if @COND@; then total=$$((total + i)); fi; done; "
            "echo $$total"),
        "[ $$((i % @K@)) -eq 0 ]", "[ $$((i % @K@)) -ne 0 ]", "@X@ && @Y@"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "CC := gcc\nCFLAGS ?= -O2 -Wall\nSRCS = $(wildcard src/*.c)",
        "fonksiyon": "square = $(shell echo $$(( $(1) * $(1) )))\n$(info $(call square,4))",
        "kosul": "ifeq ($(OS),Windows_NT)\n  EXE := .exe\nelse\n  EXE :=\nendif",
        "dongu_for": "$(foreach f,$(SRCS),$(info $(f)))",
        "liste": "OBJS := $(SRCS:.c=.o)",
        "metin": "UPPER := $(shell echo $(NAME) | tr a-z A-Z)\nBASE := $(basename $(notdir $(FILE)))",
        "import": "include config.mk",
        "hata": "$(error CC tanimli degil)",
    },
    keywords="all clean install PHONY ifeq ifneq ifdef else endif include define endef export override",
    builtins="shell wildcard foreach sort words filter patsubst subst notdir basename call info error file",
    signatures=(".PHONY:", "all:\n\t", "$(CC)", "$$", "$(foreach ", "$(shell "),
)

CMAKE = ek(
    "cmake", "CMake", ("cmake", "cmake dili", "cmakelists", "cmakelists txt", "cmake betigi"),
    year=2000, creator="Bill Hoffman ve Ken Martin (Kitware)",
    paradigm="komut tabanlı derleme yapılandırma dili; hedef (target) odaklı modern CMake",
    typing="tipsiz (her değer dizge; listeler `;` ile ayrılmış dizgeler)",
    execution="cmake yorumlar; Ninja/Make/Visual Studio derleme dosyaları üretir; `cmake -P` betik kipi",
    memory="otomatik",
    used_for="C/C++ projelerini çapraz platform derleme, bağımlılık bulma, test (CTest) ve paketleme (CPack)",
    tooling="cmake, ctest, cpack, CMake Presets, vcpkg / Conan entegrasyonu",
    ext=".cmake", version="CMake 3.2x / 4.x",
    card=("CMake, C ve C++ projeleri için platformdan bağımsız derleme tanımları yazılan ve bunlardan Make, Ninja ya "
          "da Visual Studio proje dosyaları üreten bir araçtır. `add_executable`, `target_link_libraries` gibi "
          "komutlarla hedefler tanımlanır; her şey dizgedir ve listeler noktalı virgülle ayrılır. Ayrıca "
          "`cmake -P betik.cmake` ile tek başına betik dili olarak da çalışır."),
    pitfalls=("Her değer dizgedir; listeler `a;b;c` biçiminde saklanır, tırnaklar listeyi tek öğe yapar.",
              "Aritmetik yalnızca `math(EXPR sonuc \"ifade\")` ile yapılır.",
              "`message()` çıktısı betik kipinde standart hataya (stderr) gider; `message(STATUS ...)` başına `-- ` ekler.",
              "Fonksiyonlardan değer döndürmek için `set(${out} deger PARENT_SCOPE)` gerekir."),
    run_cmd="cmake -P main.cmake", toolchain="CMake (cmake -P)", comment="#",
    snippets={
        "hello": r'''message("Merhaba, nexus!")''',
        "fibonacci": r'''set(a 0)
set(b 1)
set(seq "")
foreach(i RANGE 1 10)
  list(APPEND seq ${a})
  math(EXPR t "${a} + ${b}")
  set(a ${b})
  set(b ${t})
endforeach()
list(JOIN seq " " out)
message("${out}")''',
        "factorial": r'''set(f 1)
foreach(i RANGE 1 10)
  math(EXPR f "${f} * ${i}")
endforeach()
message("10! = ${f}")''',
        "primes": r'''set(primes "")
foreach(n RANGE 2 30)
  set(prime TRUE)
  set(i 2)
  math(EXPR sq "${i} * ${i}")
  while(sq LESS_EQUAL n)
    math(EXPR r "${n} % ${i}")
    if(r EQUAL 0)
      set(prime FALSE)
      break()
    endif()
    math(EXPR i "${i} + 1")
    math(EXPR sq "${i} * ${i}")
  endwhile()
  if(prime)
    list(APPEND primes ${n})
  endif()
endforeach()
list(JOIN primes " " out)
message("${out}")''',
        "fizzbuzz": r'''foreach(i RANGE 1 15)
  math(EXPR m15 "${i} % 15")
  math(EXPR m3 "${i} % 3")
  math(EXPR m5 "${i} % 5")
  if(m15 EQUAL 0)
    message("FizzBuzz")
  elseif(m3 EQUAL 0)
    message("Fizz")
  elseif(m5 EQUAL 0)
    message("Buzz")
  else()
    message("${i}")
  endif()
endforeach()''',
        "reverse": r'''set(s "nexus")
string(LENGTH "${s}" n)
math(EXPR last "${n} - 1")
set(r "")
foreach(i RANGE ${last})
  string(SUBSTRING "${s}" ${i} 1 c)
  set(r "${c}${r}")
endforeach()
message("${r}")''',
        "sort": r'''set(nums 5 3 8 1 9 2)
list(SORT nums COMPARE NATURAL)
list(JOIN nums " " out)
message("${out}")''',
        "wordcount": r'''set(words elma armut elma kiraz armut elma)
set(keys ${words})
list(REMOVE_DUPLICATES keys)
list(SORT keys)
foreach(w IN LISTS keys)
  set(c 0)
  foreach(x IN LISTS words)
    if(x STREQUAL w)
      math(EXPR c "${c} + 1")
    endif()
  endforeach()
  message("${w}: ${c}")
endforeach()''',
        "class": r'''# CMake'te sınıf yoktur; function() ile kayıt benzeri davranış kurulur.
function(describe name score)
  message("${name}: ${score} puan")
endfunction()
describe(Ada 36)''',
        "file": r'''file(WRITE "nexus_demo.txt" "nexus\n")
file(STRINGS "nexus_demo.txt" lines)
list(GET lines 0 line)
message("${line}")''',
        "error": r'''set(s "abc")
if(NOT s MATCHES "^-?[0-9]+$")
  message("Hata bulundu")
endif()''',
        "gcd": r'''function(gcd a b out)
  while(NOT b EQUAL 0)
    math(EXPR t "${a} % ${b}")
    set(a ${b})
    set(b ${t})
  endwhile()
  set(${out} ${a} PARENT_SCOPE)
endfunction()
gcd(48 18 g)
message("gcd(48, 18) = ${g}")''',
        "binsearch": r'''set(items 1 3 5 7 9 11)
set(target 7)
set(low 0)
list(LENGTH items n)
math(EXPR high "${n} - 1")
set(found -1)
while(low LESS_EQUAL high)
  math(EXPR mid "(${low} + ${high}) / 2")
  list(GET items ${mid} v)
  if(v EQUAL target)
    set(found ${mid})
    break()
  elseif(v LESS target)
    math(EXPR low "${mid} + 1")
  else()
    math(EXPR high "${mid} - 1")
  endif()
endwhile()
message("Bulundu: indeks ${found}")''',
        "palindrome": r'''set(word "kayak")
string(LENGTH "${word}" n)
math(EXPR last "${n} - 1")
set(r "")
foreach(i RANGE ${last})
  string(SUBSTRING "${word}" ${i} 1 c)
  set(r "${c}${r}")
endforeach()
if(word STREQUAL r)
  message("${word} bir palindrom")
else()
  message("${word} bir palindrom degil")
endif()''',
    },
    notes={"hello": "`cmake -P` betik kipinde message() çıktısı stderr'e yazılır.",
           "error": "CMake'te istisna yoktur; geçersiz giriş MATCHES ile denetlenir, ölümcül hata için message(FATAL_ERROR)."},
    params=(
        "foreach(i RANGE @A@ @B@)\n  message(\"${i}\")\nendforeach()",
        "set(total 0)\nforeach(i RANGE @A@ @B@)\n  math(EXPR total \"${total} + ${i}\")\nendforeach()\nmessage(\"${total}\")"),
    syntax={
        "yorum": "# satır yorumu\n#[[ blok yorum ]]",
        "degisken": "set(SOURCES main.cpp util.cpp)\nset(CMAKE_CXX_STANDARD 20)",
        "fonksiyon": "function(add_tool name)\n  add_executable(${name} ${name}.cpp)\nendfunction()",
        "kosul": "if(WIN32)\n  message(\"Windows\")\nelse()\n  message(\"Unix\")\nendif()",
        "dongu_for": "foreach(src IN LISTS SOURCES)\n  message(\"${src}\")\nendforeach()",
        "dongu_while": "while(n GREATER 0)\n  math(EXPR n \"${n} - 1\")\nendwhile()",
        "liste": "list(APPEND SOURCES extra.cpp)\nlist(LENGTH SOURCES n)",
        "metin": "string(TOUPPER \"${name}\" upper)\nstring(REPLACE \"a\" \"b\" out \"${in}\")",
        "import": "include(GNUInstallDirs)\nfind_package(Threads REQUIRED)",
        "hata": "message(FATAL_ERROR \"Gerekli kutuphane bulunamadi\")",
    },
    keywords="cmake_minimum_required project add_executable add_library target_link_libraries "
             "target_include_directories find_package if elseif else endif foreach endforeach function "
             "endfunction while",
    builtins="set message list string math file include option install configure_file add_subdirectory "
             "execute_process",
    signatures=("cmake_minimum_required(", "endforeach()", "endif()", "message(\"", "math(EXPR ", "${"),
)

NIX = ek(
    "nix", "Nix", ("nix dili", "nix expression language", "nixos", "nix ifadesi", "nixpkgs"), ("nix",),
    year=2003, creator="Eelco Dolstra (doktora tezi; sonra NixOS topluluğu)",
    paradigm="saf, tembel (lazy) fonksiyonel; paket ve sistem yapılandırma dili",
    typing="dinamik, güçlü",
    execution="nix değerlendiricisi yorumlar; sonuç çoğunlukla bir derivation (paket tarifi) olur",
    memory="otomatik (değerlendirme sırasında çöp toplayıcı)",
    used_for="NixOS sistem yapılandırması, tekrar üretilebilir paketler ve geliştirme ortamları, nixpkgs",
    tooling="nix (nix eval, nix build, nix develop), nix-repl, flakes, home-manager",
    ext=".nix", version="Nix 2.x",
    card=("Nix, paketleri ve hatta bütün bir işletim sistemini (NixOS) saf fonksiyonlarla tarif etmek için "
          "tasarlanmış tembel, yan etkisiz bir dildir. Aynı girdiler her zaman aynı çıktıyı verdiği için kurulumlar "
          "tekrar üretilebilir ve geri alınabilir olur. Söz dizimi küçüktür: `let ... in`, `x: x + 1` "
          "biçiminde fonksiyonlar, `{ a = 1; }` öznitelik kümeleri ve `\"${...}\"` dizge yerleştirmesi."),
    pitfalls=("`a/b` boşluksuz yazılırsa yol (path) olur; bölme için `a / b` yaz.",
              "Kalan (mod) işleci yoktur: `a - (a / b) * b` ya da nixpkgs'teki `lib.mod` kullan.",
              "Değerlendirme saftır: dosyaya yazamaz, ağdan rastgele okuyamaz; yan etkiler derivation'larla yapılır."),
    run_cmd="nix eval --raw --file main.nix", toolchain="Nix (nix eval)", comment="#",
    snippets={
        "hello": r'''"Merhaba, nexus!\n"''',
        "fibonacci": r'''let
  fib = n: if n < 2 then n else fib (n - 1) + fib (n - 2);
  nums = builtins.genList fib 10;
in
builtins.concatStringsSep " " (map toString nums) + "\n"''',
        "factorial": r'''let
  factorial = n: if n <= 1 then 1 else n * factorial (n - 1);
in
"10! = ${toString (factorial 10)}\n"''',
        "primes": r'''let
  mod = a: b: a - (a / b) * b;
  isPrime = n: n >= 2 && builtins.all (i: mod n i != 0) (builtins.genList (i: i + 2) (n - 2));
  nums = builtins.filter isPrime (builtins.genList (i: i + 2) 29);
in
builtins.concatStringsSep " " (map toString nums) + "\n"''',
        "fizzbuzz": r'''let
  mod = a: b: a - (a / b) * b;
  fizz = i:
    if mod i 15 == 0 then "FizzBuzz"
    else if mod i 3 == 0 then "Fizz"
    else if mod i 5 == 0 then "Buzz"
    else toString i;
in
builtins.concatStringsSep "\n" (builtins.genList (i: fizz (i + 1)) 15) + "\n"''',
        "reverse": r'''let
  s = "nexus";
  n = builtins.stringLength s;
in
builtins.concatStringsSep "" (builtins.genList (i: builtins.substring (n - 1 - i) 1 s) n) + "\n"''',
        "sort": r'''builtins.concatStringsSep " " (map toString (builtins.sort builtins.lessThan [ 5 3 8 1 9 2 ])) + "\n"''',
        "wordcount": r'''let
  words = builtins.filter builtins.isString (builtins.split " " "elma armut elma kiraz armut elma");
  counts = builtins.foldl' (acc: w: acc // { ${w} = (acc.${w} or 0) + 1; }) { } words;
  lines = map (w: "${w}: ${toString counts.${w}}") (builtins.attrNames counts);
in
builtins.concatStringsSep "\n" lines + "\n"''',
        "class": r'''let
  mkPlayer = name: score: {
    inherit name score;
    describe = "${name}: ${toString score} puan";
  };
in
(mkPlayer "Ada" 36).describe + "\n"''',
        "error": r'''let
  parse = s: if builtins.match "[0-9]+" s != null then builtins.fromJSON s else throw "gecersiz sayi";
  result = builtins.tryEval (parse "abc");
in
if result.success then "${toString result.value}\n" else "Hata bulundu\n"''',
        "gcd": r'''let
  gcd = a: b: if b == 0 then a else gcd b (a - (a / b) * b);
in
"gcd(48, 18) = ${toString (gcd 48 18)}\n"''',
        "binsearch": r'''let
  items = [ 1 3 5 7 9 11 ];
  search = low: high:
    if low > high then -1
    else
      let
        mid = (low + high) / 2;
        v = builtins.elemAt items mid;
      in
      if v == 7 then mid
      else if v < 7 then search (mid + 1) high
      else search low (mid - 1);
in
"Bulundu: indeks ${toString (search 0 (builtins.length items - 1))}\n"''',
        "palindrome": r'''let
  word = "kayak";
  n = builtins.stringLength word;
  rev = builtins.concatStringsSep "" (builtins.genList (i: builtins.substring (n - 1 - i) 1 word) n);
in
if word == rev then "${word} bir palindrom\n" else "${word} bir palindrom degil\n"''',
    },
    omits={"file": "Nix değerlendirmesi saftır: dosyaya yazamaz; dosyalar derivation (ör. builtins.toFile) ile "
                   "Nix deposunda üretilir, okumak için builtins.readFile kullanılır."},
    notes={"hello": "Nix'te program bir ifadedir; `nix eval --raw` sonuç dizgesini yazdırır.",
           "error": "builtins.tryEval yalnızca `throw` ve `assert` hatalarını yakalar."},
    params=(
        "builtins.concatStringsSep \"\\n\" (map toString (builtins.genList (i: i + @A@) (@B@ - @A@ + 1))) + \"\\n\"",
        "toString (builtins.foldl' (a: b: a + b) 0 (builtins.genList (i: i + @A@) (@B@ - @A@ + 1)))",
        "let\n  mod = a: b: a - (a / b) * b;\n  nums = builtins.filter (i: @COND@) (builtins.genList (i: i + @A@) (@B@ - @A@ + 1));\n"
        "in\nbuiltins.concatStringsSep \"\\n\" (map toString nums) + \"\\n\"",
        "let\n  mod = a: b: a - (a / b) * b;\n  nums = builtins.filter (i: @COND@) (builtins.genList (i: i + @A@) (@B@ - @A@ + 1));\n"
        "in\ntoString (builtins.foldl' (a: b: a + b) 0 nums)",
        "mod i @K@ == 0", "mod i @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "# satır yorumu\n/* blok yorum */",
        "degisken": "let\n  name = \"Ada\";\n  count = 0;\nin\nname",
        "fonksiyon": "square = x: x * x;\nadd = a: b: a + b;",
        "kosul": "if x > 0 then \"pozitif\" else \"pozitif degil\"",
        "liste": "items = [ 1 2 3 ];\nmore = items ++ [ 4 ];",
        "sozluk": "ages = { Ada = 36; Can = 20; };\nages.Ada",
        "sinif": "point = { x = 1; y = 2; };\nmoved = point // { x = 5; };",
        "hata": "builtins.tryEval (throw \"hata\")",
        "import": "pkgs = import <nixpkgs> { };",
        "lambda": "map (x: x * 2) [ 1 2 3 ]",
    },
    keywords="let in if then else inherit with rec import assert or throw",
    builtins="builtins.map builtins.filter builtins.foldl' builtins.genList builtins.toString builtins.attrNames "
             "builtins.length builtins.elemAt builtins.readFile mkDerivation fetchurl toString",
    signatures=("let\n", "builtins.", "\nin\n", "${toString ", "inherit ", "pkgs."),
)

JQ = ek(
    "jq", "jq", ("jq", "jq dili", "jq filtresi", "jq sorgusu"),
    year=2012, creator="Stephen Dolan",
    paradigm="JSON için fonksiyonel akış/filtre dili; üreteçler (generator) ve boru hatları",
    typing="dinamik (JSON tipleri: null, boolean, sayı, dizge, dizi, nesne)",
    execution="yorumlanır (jq ya da gojq / jaq)",
    memory="otomatik",
    used_for="komut satırında JSON süzme ve dönüştürme, API yanıtlarını işleme, yapılandırma betikleri",
    tooling="jq, gojq (Go), jaq (Rust), jqplay.org",
    ext=".jq", version="jq 1.7",
    card=("jq, JSON verisini komut satırında süzmek, dönüştürmek ve birleştirmek için tasarlanmış küçük bir "
          "fonksiyonel dildir; 'JSON için sed' diye anılır. Her ifade bir filtredir: girdiyi alır, sıfır ya da "
          "daha fazla çıktı üretir ve `|` ile bir sonrakine aktarır (`.items[] | select(.fiyat > 10) | .ad`). "
          "`map`, `select`, `group_by`, `reduce` gibi yerleşiklerle birçok iş tek satırda yapılır."),
    pitfalls=("Girdi yoksa `-n` (null girdi) kullan; dizge çıktısını tırnaksız almak için `-r` ekle.",
              "Bir filtre birden çok değer üretebilir; hepsini diziye toplamak için `[ ... ]` ile sar.",
              "Dizge yerleştirme `\"\\(ifade)\"` biçimindedir."),
    run_cmd="jq -n -r -f main.jq", toolchain="jq", comment="#",
    snippets={
        "hello": r'''"Merhaba, nexus!"''',
        "fibonacci": r'''[limit(10; [0, 1] | recurse([.[1], .[0] + .[1]]) | .[0])] | map(tostring) | join(" ")''',
        "factorial": r'''"10! = \(reduce range(1; 11) as $i (1; . * $i))"''',
        "primes": r'''[range(2; 31) | select(. as $n | all(range(2; $n); $n % . != 0))] | map(tostring) | join(" ")''',
        "fizzbuzz": r'''range(1; 16)
| if . % 15 == 0 then "FizzBuzz"
  elif . % 3 == 0 then "Fizz"
  elif . % 5 == 0 then "Buzz"
  else tostring
  end''',
        "reverse": r'''"nexus" | explode | reverse | implode''',
        "sort": r'''[5, 3, 8, 1, 9, 2] | sort | map(tostring) | join(" ")''',
        "wordcount": r'''"elma armut elma kiraz armut elma"
| split(" ")
| group_by(.)
| .[]
| "\(.[0]): \(length)"''',
        "class": r'''def describe: "\(.name): \(.score) puan";

{name: "Ada", score: 36} | describe''',
        "error": r'''try ("abc" | tonumber) catch "Hata bulundu"''',
        "gcd": r'''def gcd(a; b): if b == 0 then a else gcd(b; a % b) end;

"gcd(48, 18) = \(gcd(48; 18))"''',
        "binsearch": r'''[1, 3, 5, 7, 9, 11] | bsearch(7) | "Bulundu: indeks \(.)"''',
        "palindrome": r'''"kayak"
| if . == (explode | reverse | implode)
  then "\(.) bir palindrom"
  else "\(.) bir palindrom degil"
  end''',
    },
    omits={"file": "jq yalnızca JSON dönüştürür, dosyaya yazamaz; dosya okumak için argüman olarak verilir, "
                   "çıktı kabukta `>` ile yönlendirilir."},
    notes={"class": "jq'da sınıf yoktur; nesne (object) + `def` ile tanımlı filtre kullanılır.",
           "binsearch": "jq'nun yerleşik bsearch filtresi sıralı dizide ikili arama yapar."},
    params=(
        "range(@A@; @B1@)",
        "[range(@A@; @B1@)] | add",
        "range(@A@; @B1@) | select(@COND@)",
        "[range(@A@; @B1@) | select(@COND@)] | add",
        ". % @K@ == 0", ". % @K@ != 0", "(@X@) and (@Y@)"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": ".fiyat as $p | $p * 2",
        "fonksiyon": "def square: . * .;\ndef add(a; b): a + b;",
        "kosul": "if . > 0 then \"pozitif\" else \"pozitif degil\" end",
        "dongu_for": "range(0; 10)",
        "dongu_while": "1 | while(. < 100; . * 2)",
        "liste": "[1, 2, 3] + [4]",
        "sozluk": "{Ada: 36} | .Can = 20",
        "metin": "\"nexus\" | ascii_upcase",
        "hata": "try error(\"hata\") catch .",
        "import": "import \"ortak\" as ortak;",
        "lambda": "map(. * 2)",
    },
    keywords="def if then elif else end as reduce foreach try catch import include and or not",
    builtins="map select length keys values add join split tostring tonumber sort sort_by group_by range "
             "limit recurse explode implode",
    signatures=(" | map(", " | select(", "| join(\"", "\\(", " end"),
)

VIMSCRIPT = ek(
    "vimscript", "Vim script", ("vimscript", "vim script", "viml", "vim dili", "vimrc", "vim betigi"), ("vim",),
    fence="vim", year=1991, creator="Bram Moolenaar",
    paradigm="komut tabanlı betik dili (Ex komutları); Vim9 script ile sınıflar ve derleme",
    typing="dinamik (legacy); Vim9 script'te statik tip bildirimleri",
    execution="Vim içinde yorumlanır; Vim9 script fonksiyonları bayt koda derlenir",
    memory="referans sayımı + çöp toplayıcı",
    used_for="Vim yapılandırması (.vimrc), eklentiler, metin düzenleme otomasyonu",
    tooling="Vim, Neovim (Lua da destekler), vim-plug / packadd, vint (lint)",
    ext=".vim", version="Vim 9 (legacy Vim script)",
    card=("Vim script (VimL), Vim düzenleyicisinin yapılandırma ve eklenti dilidir: her satır bir Ex komutudur "
          "(`let`, `if`, `function`, `echo`) ve düzenleyiciyi programlamak için tampon, pencere ve kayıt "
          "fonksiyonları sunar. Değişkenlerin kapsamı önekle belirtilir (`g:` global, `s:` betik, `a:` argüman, "
          "`l:` yerel). Vim 9 ile daha hızlı, tipli ve sınıflı 'Vim9 script' eklendi; Neovim ise Lua'yı da destekler."),
    pitfalls=("Fonksiyon argümanları `a:` önekiyle okunur: `a:name`; kullanıcı fonksiyonları büyük harfle başlar.",
              "`==` karşılaştırması 'ignorecase' ayarına bağlıdır; her zaman büyük/küçük harf duyarlı için `==#` kullan.",
              "Dizge birleştirme `..` (eski sürümlerde `.`) ile yapılır; `+` sayıya çevirir."),
    run_cmd="vim -Es -u NONE -N -S main.vim", toolchain="Vim (vim -Es)", comment="\"",
    snippets={
        "hello": r'''echo "Merhaba, nexus!"''',
        "fibonacci": r'''let [a, b] = [0, 1]
let fib = []
for i in range(10)
  call add(fib, a)
  let [a, b] = [b, a + b]
endfor
echo join(fib, " ")''',
        "factorial": r'''function! Factorial(n) abort
  return a:n <= 1 ? 1 : a:n * Factorial(a:n - 1)
endfunction
echo "10! = " .. Factorial(10)''',
        "primes": r'''function! IsPrime(n) abort
  if a:n < 2
    return 0
  endif
  let i = 2
  while i * i <= a:n
    if a:n % i == 0
      return 0
    endif
    let i += 1
  endwhile
  return 1
endfunction
echo join(filter(range(2, 30), 'IsPrime(v:val)'), " ")''',
        "fizzbuzz": r'''for i in range(1, 15)
  if i % 15 == 0
    echo "FizzBuzz"
  elseif i % 3 == 0
    echo "Fizz"
  elseif i % 5 == 0
    echo "Buzz"
  else
    echo i
  endif
endfor''',
        "reverse": r'''echo join(reverse(split("nexus", '\zs')), '')''',
        "sort": r'''echo join(sort([5, 3, 8, 1, 9, 2], 'n'), " ")''',
        "wordcount": r'''let counts = {}
for w in split("elma armut elma kiraz armut elma")
  let counts[w] = get(counts, w, 0) + 1
endfor
for w in sort(keys(counts))
  echo w .. ": " .. counts[w]
endfor''',
        "class": r'''" Vim script'te sınıf yerine sözlük + dict fonksiyonu kullanılır (Vim 9'da class da var).
let s:Player = {}
function! s:Player.new(name, score) abort
  let obj = copy(self)
  let obj.name = a:name
  let obj.score = a:score
  return obj
endfunction
function! s:Player.describe() abort
  return self.name .. ": " .. self.score .. " puan"
endfunction
echo s:Player.new("Ada", 36).describe()''',
        "file": r'''call writefile(["nexus"], "nexus_demo.txt")
echo readfile("nexus_demo.txt")[0]''',
        "error": r'''try
  let n = json_decode("abc")
  echo n
catch
  echo "Hata bulundu"
endtry''',
        "gcd": r'''function! Gcd(a, b) abort
  return a:b == 0 ? a:a : Gcd(a:b, a:a % a:b)
endfunction
echo "gcd(48, 18) = " .. Gcd(48, 18)''',
        "binsearch": r'''function! BinarySearch(items, target) abort
  let [low, high] = [0, len(a:items) - 1]
  while low <= high
    let mid = (low + high) / 2
    if a:items[mid] == a:target
      return mid
    elseif a:items[mid] < a:target
      let low = mid + 1
    else
      let high = mid - 1
    endif
  endwhile
  return -1
endfunction
echo "Bulundu: indeks " .. BinarySearch([1, 3, 5, 7, 9, 11], 7)''',
        "palindrome": r'''let word = "kayak"
if word ==# join(reverse(split(word, '\zs')), '')
  echo word .. " bir palindrom"
else
  echo word .. " bir palindrom degil"
endif''',
    },
    notes={"hello": "Toplu kipte (`vim -Es`) echo çıktısı terminale gider; yakalamak için `redir` kullanılır."},
    params=(
        "for i in range(@A@, @B@)\n  echo i\nendfor",
        "let total = 0\nfor i in range(@A@, @B@)\n  let total += i\nendfor\necho total",
        "for i in range(@A@, @B@)\n  if @COND@\n    echo i\n  endif\nendfor",
        "let total = 0\nfor i in range(@A@, @B@)\n  if @COND@\n    let total += i\n  endif\nendfor\necho total",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "\" satır yorumu",
        "degisken": "let g:count = 0\nlet s:name = \"Ada\"",
        "sabit": "const MAX_SIZE = 100",
        "fonksiyon": "function! Square(x) abort\n  return a:x * a:x\nendfunction",
        "kosul": "if x > 0\n  echo \"pozitif\"\nelse\n  echo \"pozitif degil\"\nendif",
        "dongu_for": "for i in range(1, 10)\n  echo i\nendfor",
        "dongu_while": "while n > 0\n  let n -= 1\nendwhile",
        "liste": "let items = [1, 2, 3]\ncall add(items, 4)",
        "sozluk": "let ages = {'Ada': 36}\nlet ages.Can = 20",
        "hata": "try\n  call Risky()\ncatch /E\\d\\+/\n  echo v:exception\nendtry",
        "import": "runtime! plugin/ortak.vim",
        "lambda": "call map(items, {_, v -> v * 2})",
        "giris": "let name = input('Adin? ')",
    },
    keywords="let function endfunction if elseif else endif for endfor while endwhile try catch endtry call "
             "return",
    builtins="echo add len range split join sort reverse filter map keys get readfile writefile exists",
    signatures=("endfunction", "endfor", "endif", "a:", "let ", "echo "),
)

AUTOHOTKEY = ek(
    "autohotkey", "AutoHotkey", ("autohotkey", "ahk", "autohotkey v2", "ahk v2", "autohotkey dili"),
    year=2003, creator="Chris Mallett (sonra Steve Gray / Lexikos)",
    paradigm="Windows otomasyonu: kısayol tuşları ve metin genişletme; prosedürel + nesne yönelimli (v2)",
    typing="dinamik",
    execution="yorumlanır (AutoHotkey.exe); tek dosyalık exe olarak derlenebilir (Ahk2Exe)",
    memory="referans sayımı",
    used_for="klavye/fare kısayolları, metin genişletme, pencere ve uygulama otomasyonu, oyun makroları",
    tooling="AutoHotkey v2, Ahk2Exe, Window Spy, AutoHotkey VS Code eklentisi",
    ext=".ahk", version="AutoHotkey v2",
    card=("AutoHotkey, Windows'ta kısayol tuşları (`^j::`), metin genişletme (`::tr::Türkiye`) ve pencere/uygulama "
          "otomasyonu için yazılmış ücretsiz bir betik dilidir. v2 sürümüyle sözdizimi tutarlı bir ifade diline "
          "dönüştü: fonksiyonlar, sınıflar, Map ve Array nesneleri vardır. Fare ve klavye olaylarını gönderip "
          "dinleyebildiği için ofis otomasyonundan oyun makrolarına kadar geniş bir kullanımı vardır."),
    pitfalls=("v1 ve v2 sözdizimi farklıdır; v2'de komutlar fonksiyondur: `MsgBox \"Merhaba\"`, `x := 5`.",
              "Konsola yazmak için `FileAppend metin, \"*\"` kullanılır; MsgBox pencere açar.",
              "Diziler 1'den başlar; dizge kaçış karakteri ters bölü değil ters tırnaktır (`` `n ``)."),
    run_cmd="AutoHotkey64.exe /ErrorStdOut main.ahk", toolchain="AutoHotkey v2 (Windows)", comment=";",
    index_base=1,
    snippets={
        "hello": r'''FileAppend "Merhaba, nexus!`n", "*"''',
        "fibonacci": r'''a := 0, b := 1, out := ""
Loop 10 {
    out .= (A_Index > 1 ? " " : "") a
    t := a + b, a := b, b := t
}
FileAppend out "`n", "*"''',
        "factorial": r'''Factorial(n) => n <= 1 ? 1 : n * Factorial(n - 1)
FileAppend "10! = " Factorial(10) "`n", "*"''',
        "primes": r'''IsPrime(n) {
    if n < 2
        return false
    i := 2
    while i * i <= n {
        if Mod(n, i) = 0
            return false
        i++
    }
    return true
}
out := ""
Loop 29 {
    n := A_Index + 1
    if IsPrime(n)
        out .= (out = "" ? "" : " ") n
}
FileAppend out "`n", "*"''',
        "fizzbuzz": r'''Loop 15 {
    i := A_Index
    if Mod(i, 15) = 0
        s := "FizzBuzz"
    else if Mod(i, 3) = 0
        s := "Fizz"
    else if Mod(i, 5) = 0
        s := "Buzz"
    else
        s := i
    FileAppend s "`n", "*"
}''',
        "reverse": r'''s := "nexus", r := ""
Loop Parse s
    r := A_LoopField r
FileAppend r "`n", "*"''',
        "sort": r'''FileAppend Sort("5 3 8 1 9 2", "N D ") "`n", "*"''',
        "wordcount": r'''counts := Map()
for w in StrSplit("elma armut elma kiraz armut elma", " ")
    counts[w] := counts.Has(w) ? counts[w] + 1 : 1
for w, c in counts
    FileAppend w ": " c "`n", "*"''',
        "class": r'''class Player {
    __New(name, score) {
        this.name := name
        this.score := score
    }
    Describe() => this.name ": " this.score " puan"
}
FileAppend Player("Ada", 36).Describe() "`n", "*"''',
        "file": r'''if FileExist("nexus_demo.txt")
    FileDelete "nexus_demo.txt"
FileAppend "nexus`n", "nexus_demo.txt"
FileAppend Trim(FileRead("nexus_demo.txt"), "`r`n") "`n", "*"''',
        "error": r'''try {
    n := Integer("abc")
} catch {
    FileAppend "Hata bulundu`n", "*"
}''',
        "gcd": r'''Gcd(a, b) => b = 0 ? a : Gcd(b, Mod(a, b))
FileAppend "gcd(48, 18) = " Gcd(48, 18) "`n", "*"''',
        "binsearch": r'''BinarySearch(items, target) {
    low := 1, high := items.Length
    while low <= high {
        mid := (low + high) // 2
        if items[mid] = target
            return mid
        if items[mid] < target
            low := mid + 1
        else
            high := mid - 1
    }
    return -1
}
FileAppend "Bulundu: indeks " BinarySearch([1, 3, 5, 7, 9, 11], 7) "`n", "*"''',
        "palindrome": r'''word := "kayak", r := ""
Loop Parse word
    r := A_LoopField r
FileAppend word (word == r ? " bir palindrom" : " bir palindrom degil") "`n", "*"''',
    },
    notes={"hello": "`FileAppend ..., \"*\"` standart çıktıya yazar; konsolsuz çalıştırmada çıktıyı görmek için "
                    "/ErrorStdOut ile ya da bir terminalden başlat."},
    params=(
        "Loop @B@ - @A@ + 1 {\n    i := A_Index + @A@ - 1\n    FileAppend i \"`n\", \"*\"\n}",
        "total := 0\nLoop @B@ - @A@ + 1\n    total += A_Index + @A@ - 1\nFileAppend total \"`n\", \"*\"",
        "Loop @B@ - @A@ + 1 {\n    i := A_Index + @A@ - 1\n    if @COND@\n        FileAppend i \"`n\", \"*\"\n}",
        "total := 0\nLoop @B@ - @A@ + 1 {\n    i := A_Index + @A@ - 1\n    if @COND@\n        total += i\n}\n"
        "FileAppend total \"`n\", \"*\"",
        "Mod(i, @K@) = 0", "Mod(i, @K@) != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "; satır yorumu\n/* blok yorum */",
        "degisken": "count := 0\nname := \"Ada\"",
        "fonksiyon": "Square(x) => x * x",
        "kosul": "if x > 0\n    MsgBox \"pozitif\"\nelse\n    MsgBox \"pozitif degil\"",
        "dongu_for": "Loop 10\n    MsgBox A_Index",
        "dongu_while": "while n > 0\n    n--",
        "liste": "items := [1, 2, 3]\nitems.Push(4)",
        "sozluk": "ages := Map(\"Ada\", 36)\nages[\"Can\"] := 20",
        "sinif": "class Point {\n    __New(x, y) {\n        this.x := x, this.y := y\n    }\n}",
        "hata": "try {\n    Risky()\n} catch as e {\n    MsgBox e.Message\n}",
        "import": "#Include ortak.ahk",
        "lambda": "double := (x) => x * 2",
        "giris": "^j::Send \"Merhaba\"   ; Ctrl+J kısayolu",
    },
    keywords="if else while loop for in return class extends try catch global local static throw",
    builtins="MsgBox FileAppend FileRead FileDelete Send Sleep WinActivate Run StrSplit Map Mod Sort Trim",
    signatures=(":= ", "\"`n\", \"*\"", "A_Index", "A_LoopField", "MsgBox ", "#Include"),
)

AUTOIT = ek(
    "autoit", "AutoIt", ("autoit", "autoit3", "autoit v3", "au3", "autoit dili"),
    year=1999, creator="Jonathan Bennett ve AutoIt ekibi",
    paradigm="Windows otomasyonu için BASIC benzeri prosedürel betik dili",
    typing="dinamik (Variant)",
    execution="yorumlanır (AutoIt3.exe); Aut2Exe ile tek dosya exe yapılabilir",
    memory="otomatik",
    used_for="Windows arayüz otomasyonu, kurulum betikleri, sistem yöneticisi araçları, basit GUI'ler",
    tooling="AutoIt3, SciTE4AutoIt3 düzenleyicisi, Au3Info (pencere bilgisi), Aut2Exe",
    ext=".au3", version="AutoIt 3.3.16",
    card=("AutoIt, Windows'ta pencerelere tıklama, tuş gönderme ve kurulumları otomatikleştirme amacıyla doğan, "
          "BASIC'e benzeyen ücretsiz bir betik dilidir. Değişkenler `$` ile başlar, bloklar `EndIf`, `Next`, "
          "`WEnd`, `EndFunc` ile kapanır; `@CRLF`, `@error` gibi makrolar vardır. Kendi GUI kütüphanesi ve geniş "
          "UDF (kullanıcı tanımlı fonksiyon) koleksiyonuyla sistem yöneticilerinin sevdiği bir araçtır."),
    pitfalls=("Diziler sabit boyutludur; büyütmek için `ReDim` gerekir. `StringSplit` varsayılan olarak 0. elemana sayıyı koyar (bayrak 2 bunu kapatır).",
              "İstisna yoktur; hatalar `@error` makrosuyla denetlenir.",
              "`=` dizge karşılaştırmasında büyük/küçük harf duyarsızdır; duyarlı karşılaştırma için `==` kullan."),
    run_cmd="AutoIt3.exe main.au3", toolchain="AutoIt v3 (Windows)", comment=";",
    snippets={
        "hello": r'''ConsoleWrite("Merhaba, nexus!" & @LF)''',
        "fibonacci": r'''Local $a = 0, $b = 1, $t, $out = ""
For $i = 1 To 10
    $out &= ($i > 1 ? " " : "") & $a
    $t = $a + $b
    $a = $b
    $b = $t
Next
ConsoleWrite($out & @LF)''',
        "factorial": r'''Func Factorial($n)
    If $n <= 1 Then Return 1
    Return $n * Factorial($n - 1)
EndFunc

ConsoleWrite("10! = " & Factorial(10) & @LF)''',
        "primes": r'''Func IsPrime($n)
    If $n < 2 Then Return False
    For $i = 2 To Int(Sqrt($n))
        If Mod($n, $i) = 0 Then Return False
    Next
    Return True
EndFunc

Local $out = ""
For $n = 2 To 30
    If IsPrime($n) Then $out &= ($out = "" ? "" : " ") & $n
Next
ConsoleWrite($out & @LF)''',
        "fizzbuzz": r'''For $i = 1 To 15
    If Mod($i, 15) = 0 Then
        ConsoleWrite("FizzBuzz" & @LF)
    ElseIf Mod($i, 3) = 0 Then
        ConsoleWrite("Fizz" & @LF)
    ElseIf Mod($i, 5) = 0 Then
        ConsoleWrite("Buzz" & @LF)
    Else
        ConsoleWrite($i & @LF)
    EndIf
Next''',
        "reverse": r'''ConsoleWrite(StringReverse("nexus") & @LF)''',
        "sort": r'''#include <Array.au3>

Local $a[6] = [5, 3, 8, 1, 9, 2]
_ArraySort($a)
ConsoleWrite(_ArrayToString($a, " ") & @LF)''',
        "wordcount": r'''#include <Array.au3>

Local $words = StringSplit("elma armut elma kiraz armut elma", " ", 2)
Local $counts = ObjCreate("Scripting.Dictionary")
For $w In $words
    $counts.Item($w) = $counts.Item($w) + 1
Next
Local $keys = $counts.Keys()
_ArraySort($keys)
For $k In $keys
    ConsoleWrite($k & ": " & $counts.Item($k) & @LF)
Next''',
        "class": r'''; AutoIt'te sınıf yoktur; Map (3.3.16+) kayıt gibi kullanılır.
Func Describe($p)
    Return $p["name"] & ": " & $p["score"] & " puan"
EndFunc

Local $player[]
$player["name"] = "Ada"
$player["score"] = 36
ConsoleWrite(Describe($player) & @LF)''',
        "file": r'''FileDelete("nexus_demo.txt")
FileWrite("nexus_demo.txt", "nexus" & @LF)
ConsoleWrite(StringStripWS(FileRead("nexus_demo.txt"), 3) & @LF)''',
        "error": r'''Local $s = "abc"
If Not StringIsInt($s) Then
    ConsoleWrite("Hata bulundu" & @LF)
Else
    ConsoleWrite(Number($s) & @LF)
EndIf''',
        "gcd": r'''Func Gcd($a, $b)
    Local $t
    While $b <> 0
        $t = Mod($a, $b)
        $a = $b
        $b = $t
    WEnd
    Return $a
EndFunc

ConsoleWrite("gcd(48, 18) = " & Gcd(48, 18) & @LF)''',
        "binsearch": r'''Func BinarySearch(ByRef $a, $target)
    Local $low = 0, $high = UBound($a) - 1, $mid
    While $low <= $high
        $mid = Int(($low + $high) / 2)
        If $a[$mid] = $target Then Return $mid
        If $a[$mid] < $target Then
            $low = $mid + 1
        Else
            $high = $mid - 1
        EndIf
    WEnd
    Return -1
EndFunc

Local $items[6] = [1, 3, 5, 7, 9, 11]
ConsoleWrite("Bulundu: indeks " & BinarySearch($items, 7) & @LF)''',
        "palindrome": r'''Local $word = "kayak"
If $word == StringReverse($word) Then
    ConsoleWrite($word & " bir palindrom" & @LF)
Else
    ConsoleWrite($word & " bir palindrom degil" & @LF)
EndIf''',
    },
    notes={"error": "AutoIt'te istisna yoktur; giriş StringIsInt ile, fonksiyon hataları @error ile denetlenir.",
           "wordcount": "Scripting.Dictionary bir Windows COM nesnesidir."},
    params=(
        "For $i = @A@ To @B@\n    ConsoleWrite($i & @LF)\nNext",
        "Local $total = 0\nFor $i = @A@ To @B@\n    $total += $i\nNext\nConsoleWrite($total & @LF)",
        "For $i = @A@ To @B@\n    If @COND@ Then ConsoleWrite($i & @LF)\nNext",
        "Local $total = 0\nFor $i = @A@ To @B@\n    If @COND@ Then $total += $i\nNext\nConsoleWrite($total & @LF)",
        "Mod($i, @K@) = 0", "Mod($i, @K@) <> 0", "@X@ And @Y@"),
    syntax={
        "yorum": "; satır yorumu\n#cs\nblok yorum\n#ce",
        "degisken": "Local $count = 0\nGlobal $name = \"Ada\"",
        "sabit": "Const $MAX_SIZE = 100",
        "fonksiyon": "Func Square($x)\n    Return $x * $x\nEndFunc",
        "kosul": "If $x > 0 Then\n    MsgBox(0, \"\", \"pozitif\")\nElse\n    MsgBox(0, \"\", \"pozitif degil\")\nEndIf",
        "dongu_for": "For $i = 1 To 10\n    ConsoleWrite($i & @LF)\nNext",
        "dongu_while": "While $n > 0\n    $n -= 1\nWEnd",
        "liste": "Local $items[3] = [1, 2, 3]\nReDim $items[4]",
        "sozluk": "Local $ages[]\n$ages[\"Ada\"] = 36",
        "hata": "Local $r = FileRead(\"yok.txt\")\nIf @error Then ConsoleWrite(\"okunamadi\" & @LF)",
        "import": "#include <Array.au3>",
        "giris": "Local $name = InputBox(\"Soru\", \"Adin?\")",
    },
    keywords="Func EndFunc Local Global Const If Then ElseIf Else EndIf For To Next While WEnd Return",
    builtins="ConsoleWrite MsgBox StringSplit StringReverse StringLen FileRead FileWrite Mod Int UBound "
             "_ArraySort Send WinActivate",
    signatures=("ConsoleWrite(", "EndFunc", "& @LF", "EndIf", "WEnd", "#include <"),
)

APPLESCRIPT = ek(
    "applescript", "AppleScript", ("applescript", "apple script", "osascript", "applescript dili"),
    year=1993, creator="Apple (William Cook, Warren Harris ve Kurt Piersol)",
    paradigm="İngilizceye benzeyen betik dili; olay tabanlı uygulama otomasyonu (Apple Events)",
    typing="dinamik, zayıf",
    execution="yorumlanır (osascript, Script Editor); derlenmiş .scpt olarak saklanabilir",
    memory="otomatik",
    used_for="macOS uygulama otomasyonu (Finder, Mail, Music...), iş akışları, Kısayollar ile entegrasyon",
    tooling="Script Editor, osascript, Automator, Kısayollar (Shortcuts)",
    ext=".applescript", version="AppleScript 2.x (macOS)",
    card=("AppleScript, macOS uygulamalarını İngilizceye benzeyen cümlelerle (`tell application \"Finder\" to ...`) "
          "yönetmek için tasarlanmış bir betik dilidir. Uygulamalar Apple Events ile komut alır; böylece e-posta "
          "gönderme, dosya düzenleme ya da müzik çalma gibi işler otomatikleştirilir. `osascript` ile terminalden "
          "de çalışır; betiğin son ifadesinin değeri çıktı olarak yazdırılır."),
    pitfalls=("Yalnızca macOS'ta çalışır.",
              "Listeler 1'den başlar: `item 1 of myList`; `word`, `name` gibi sözcükler ayrılmıştır, değişken adı yapma.",
              "Listeyi metne çevirirken `AppleScript's text item delimiters` ayarı ayırıcıyı belirler."),
    run_cmd="osascript main.applescript", toolchain="osascript (macOS)", comment="--", index_base=1,
    snippets={
        "hello": r'''return "Merhaba, nexus!"''',
        "fibonacci": r'''set {a, b} to {0, 1}
set fib to {}
repeat 10 times
    set end of fib to a
    set {a, b} to {b, a + b}
end repeat
set AppleScript's text item delimiters to " "
return fib as text''',
        "factorial": r'''on factorial(n)
    if n <= 1 then return 1
    return n * (factorial(n - 1))
end factorial

return "10! = " & factorial(10)''',
        "primes": r'''on isPrime(n)
    if n < 2 then return false
    set i to 2
    repeat while i * i <= n
        if n mod i = 0 then return false
        set i to i + 1
    end repeat
    return true
end isPrime

set primes to {}
repeat with n from 2 to 30
    if isPrime(n) then set end of primes to n
end repeat
set AppleScript's text item delimiters to " "
return primes as text''',
        "fizzbuzz": r'''set out to {}
repeat with i from 1 to 15
    if i mod 15 = 0 then
        set end of out to "FizzBuzz"
    else if i mod 3 = 0 then
        set end of out to "Fizz"
    else if i mod 5 = 0 then
        set end of out to "Buzz"
    else
        set end of out to i as text
    end if
end repeat
set AppleScript's text item delimiters to linefeed
return out as text''',
        "reverse": r'''set AppleScript's text item delimiters to ""
return (reverse of characters of "nexus") as text''',
        "sort": r'''set nums to {5, 3, 8, 1, 9, 2}
repeat with i from 1 to (count nums) - 1
    repeat with j from 1 to (count nums) - i
        if item j of nums > item (j + 1) of nums then
            set tmp to item j of nums
            set item j of nums to item (j + 1) of nums
            set item (j + 1) of nums to tmp
        end if
    end repeat
end repeat
set AppleScript's text item delimiters to " "
return nums as text''',
        "wordcount": r'''set AppleScript's text item delimiters to " "
set ws to text items of "elma armut elma kiraz armut elma"
set keyList to {}
set countList to {}
repeat with w in ws
    set w to contents of w
    if keyList contains w then
        repeat with k from 1 to count keyList
            if item k of keyList = w then set item k of countList to (item k of countList) + 1
        end repeat
    else
        set end of keyList to w
        set end of countList to 1
    end if
end repeat
repeat with i from 1 to (count keyList) - 1
    repeat with j from 1 to (count keyList) - i
        if item j of keyList > item (j + 1) of keyList then
            set {item j of keyList, item (j + 1) of keyList} to {item (j + 1) of keyList, item j of keyList}
            set {item j of countList, item (j + 1) of countList} to {item (j + 1) of countList, item j of countList}
        end if
    end repeat
end repeat
set out to {}
repeat with k from 1 to count keyList
    set end of out to (item k of keyList) & ": " & (item k of countList)
end repeat
set AppleScript's text item delimiters to linefeed
return out as text''',
        "class": r'''on makePlayer(n, s)
    script Player
        property pName : n
        property pScore : s
        on describe()
            return pName & ": " & pScore & " puan"
        end describe
    end script
    return Player
end makePlayer

set p to makePlayer("Ada", 36)
return p's describe()''',
        "file": r'''set p to "/tmp/nexus_demo.txt"
set fh to open for access POSIX file p with write permission
set eof of fh to 0
write "nexus" & linefeed to fh
close access fh
return paragraph 1 of (read POSIX file p)''',
        "error": r'''try
    set n to "abc" as integer
    return n
on error
    return "Hata bulundu"
end try''',
        "gcd": r'''on gcd(a, b)
    repeat while b is not 0
        set {a, b} to {b, a mod b}
    end repeat
    return a
end gcd

return "gcd(48, 18) = " & gcd(48, 18)''',
        "binsearch": r'''on binarySearch(items, target)
    set low to 1
    set high to count items
    repeat while low <= high
        set mid to (low + high) div 2
        if item mid of items = target then return mid
        if item mid of items < target then
            set low to mid + 1
        else
            set high to mid - 1
        end if
    end repeat
    return -1
end binarySearch

return "Bulundu: indeks " & binarySearch({1, 3, 5, 7, 9, 11}, 7)''',
        "palindrome": r'''set theWord to "kayak"
set AppleScript's text item delimiters to ""
set rev to (reverse of characters of theWord) as text
if theWord = rev then
    return theWord & " bir palindrom"
else
    return theWord & " bir palindrom degil"
end if''',
    },
    notes={"hello": "osascript betiğin son değerini (return) yazdırır; `log` çıktısı stderr'e gider.",
           "file": "AppleScript'te çalışma klasörü kavramı zayıftır; örnek /tmp altına yazar."},
    params=(
        "set out to {}\nrepeat with i from @A@ to @B@\n    set end of out to i as text\nend repeat\n"
        "set AppleScript's text item delimiters to linefeed\nreturn out as text",
        "set total to 0\nrepeat with i from @A@ to @B@\n    set total to total + i\nend repeat\nreturn total",
        "set out to {}\nrepeat with i from @A@ to @B@\n    if @COND@ then set end of out to i as text\nend repeat\n"
        "set AppleScript's text item delimiters to linefeed\nreturn out as text",
        "set total to 0\nrepeat with i from @A@ to @B@\n    if @COND@ then set total to total + i\nend repeat\n"
        "return total",
        "i mod @K@ = 0", "i mod @K@ is not 0", "@X@ and @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n(* blok yorum *)",
        "degisken": "set theCount to 0\nset theName to \"Ada\"",
        "fonksiyon": "on square(x)\n    return x * x\nend square",
        "kosul": "if x > 0 then\n    display dialog \"pozitif\"\nelse\n    display dialog \"pozitif degil\"\nend if",
        "dongu_for": "repeat with i from 1 to 10\n    log i\nend repeat",
        "dongu_while": "repeat while n > 0\n    set n to n - 1\nend repeat",
        "liste": "set items to {1, 2, 3}\nset end of items to 4",
        "sozluk": "set ages to {Ada:36, Can:20}\nAda of ages",
        "sinif": "script Point\n    property x : 0\n    property y : 0\nend script",
        "hata": "try\n    risky()\non error errMsg\n    display dialog errMsg\nend try",
        "import": "use framework \"Foundation\"\nuse scripting additions",
        "giris": "set answer to text returned of (display dialog \"Adin?\" default answer \"\")",
    },
    keywords="set to tell end on return if then else repeat with from while try error property script",
    builtins="display dialog log count item text items delimiters linefeed reverse characters contents "
             "paragraph",
    signatures=("set ", " to {", "end repeat", "end if", "tell application \"", "text item delimiters"),
)

PACKS = table(FISH, NUSHELL, MAKEFILE, CMAKE, NIX, JQ, VIMSCRIPT, AUTOHOTKEY, AUTOIT, APPLESCRIPT)
