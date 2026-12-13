"""Ek diller — betik dilleri: AWK, sed, Tcl, Raku, Groovy, CoffeeScript, LiveScript, MoonScript, Wren, Pike."""

from __future__ import annotations

from ._ek import ek, table

AWK = ek(
    "awk", "AWK", ("awk", "gawk", "mawk", "nawk", "awk dili", "gnu awk"),
    year=1977, creator="Alfred Aho, Peter Weinberger ve Brian Kernighan (Bell Labs)",
    paradigm="veri güdümlü metin işleme: desen { eylem } kuralları; prosedürel",
    typing="dinamik, zayıf (değerler bağlama göre sayı ya da metin)",
    execution="yorumlanır — girdi satır satır okunur, kurallar her satıra uygulanır",
    memory="otomatik",
    used_for="log ve CSV işleme, sütun ayıklama, raporlar, kabuk boru hatlarında tek satırlıklar",
    tooling="gawk (GNU), mawk, BusyBox awk, onetrue awk; `awk -f betik.awk dosya`",
    ext=".awk", version="POSIX awk / gawk 5",
    card=("AWK, adını yaratıcılarının soyadlarının baş harflerinden (Aho, Weinberger, Kernighan) alan bir metin "
          "işleme dilidir. Program `desen { eylem }` kurallarından oluşur: girdi her satırda alanlara ($1, $2, …) "
          "bölünür ve deseni tutan satırlara eylem uygulanır. Bildirimsiz değişkenler, ilişkisel diziler ve "
          "printf ile log, CSV ve sütunlu veriyi tek satırda süzmek için Unix'in vazgeçilmez aracıdır."),
    pitfalls=("Girdi dosyası yoksa yalnızca `BEGIN { ... }` bloğu çalışır; ana kurallar için girdi gerekir.",
              "Dizgeleri birleştirmek için işleç yoktur: yan yana yazmak yeter (`a \" \" b`).",
              "Fonksiyonlarda yerel değişkenler fazladan parametre olarak, boşlukla ayrılıp yazılır: `function f(x,    i)`.",
              "`split` ile oluşan diziler 1'den başlar."),
    run_cmd="awk -f main.awk", toolchain="awk (gawk / mawk)", comment="#", index_base=1,
    snippets={
        "hello": r'''BEGIN { print "Merhaba, nexus!" }''',
        "fibonacci": r'''BEGIN {
    a = 0; b = 1; out = ""
    for (i = 0; i < 10; i++) {
        out = out (i ? " " : "") a
        t = a + b; a = b; b = t
    }
    print out
}''',
        "factorial": r'''function factorial(n) { return n <= 1 ? 1 : n * factorial(n - 1) }

BEGIN { printf "10! = %d\n", factorial(10) }''',
        "primes": r'''function is_prime(n,    i) {
    if (n < 2) return 0
    for (i = 2; i * i <= n; i++)
        if (n % i == 0) return 0
    return 1
}

BEGIN {
    out = ""
    for (n = 2; n <= 30; n++)
        if (is_prime(n)) out = out (out == "" ? "" : " ") n
    print out
}''',
        "fizzbuzz": r'''BEGIN {
    for (i = 1; i <= 15; i++) {
        if (i % 15 == 0) print "FizzBuzz"
        else if (i % 3 == 0) print "Fizz"
        else if (i % 5 == 0) print "Buzz"
        else print i
    }
}''',
        "reverse": r'''BEGIN {
    s = "nexus"; r = ""
    for (i = length(s); i > 0; i--) r = r substr(s, i, 1)
    print r
}''',
        "sort": r'''BEGIN {
    n = split("5 3 8 1 9 2", a, " ")
    for (i = 2; i <= n; i++) {
        v = a[i]; j = i - 1
        while (j > 0 && a[j] > v) { a[j + 1] = a[j]; j-- }
        a[j + 1] = v
    }
    out = a[1]
    for (i = 2; i <= n; i++) out = out " " a[i]
    print out
}''',
        "wordcount": r'''BEGIN {
    n = split("elma armut elma kiraz armut elma", words, " ")
    for (i = 1; i <= n; i++) count[words[i]]++
    m = 0
    for (w in count) keys[++m] = w
    for (i = 2; i <= m; i++) {
        v = keys[i]; j = i - 1
        while (j > 0 && keys[j] > v) { keys[j + 1] = keys[j]; j-- }
        keys[j + 1] = v
    }
    for (i = 1; i <= m; i++) print keys[i] ": " count[keys[i]]
}''',
        "class": r'''# AWK'ta sınıf yoktur: ilişkisel dizi "nesne", fonksiyon "metot" gibi kullanılır.
function describe(p) { return p["name"] ": " p["score"] " puan" }

BEGIN {
    player["name"] = "Ada"
    player["score"] = 36
    print describe(player)
}''',
        "file": r'''BEGIN {
    print "nexus" > "nexus_demo.txt"
    close("nexus_demo.txt")
    getline line < "nexus_demo.txt"
    close("nexus_demo.txt")
    print line
}''',
        "error": r'''BEGIN {
    s = "abc"
    if (s !~ /^-?[0-9]+$/) print "Hata bulundu"
    else print s + 0
}''',
        "gcd": r'''function gcd(a, b) { return b == 0 ? a : gcd(b, a % b) }

BEGIN { printf "gcd(48, 18) = %d\n", gcd(48, 18) }''',
        "binsearch": r'''BEGIN {
    n = split("1 3 5 7 9 11", a, " ")
    target = 7; low = 1; high = n; found = -1
    while (low <= high) {
        mid = int((low + high) / 2)
        if (a[mid] == target) { found = mid; break }
        else if (a[mid] < target) low = mid + 1
        else high = mid - 1
    }
    print "Bulundu: indeks " found
}''',
        "palindrome": r'''BEGIN {
    word = "kayak"; r = ""
    for (i = length(word); i > 0; i--) r = r substr(word, i, 1)
    if (word == r) print word " bir palindrom"
    else print word " bir palindrom degil"
}''',
    },
    notes={"error": "AWK'ta istisna yoktur; geçersiz sayı biçimi düzenli ifadeyle denetlenir.",
           "class": "AWK'ta sınıf yoktur; ilişkisel dizi + fonksiyon ile benzetilir."},
    params=(
        "BEGIN {\n    for (i = @A@; i <= @B@; i++) print i\n}",
        "BEGIN {\n    total = 0\n    for (i = @A@; i <= @B@; i++) total += i\n    print total\n}",
        "BEGIN {\n    for (i = @A@; i <= @B@; i++)\n        if (@COND@) print i\n}",
        "BEGIN {\n    total = 0\n    for (i = @A@; i <= @B@; i++)\n        if (@COND@) total += i\n    print total\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "count = 0\nname = \"Ada\"",
        "fonksiyon": "function square(x) { return x * x }",
        "kosul": "if (x > 0) print \"pozitif\"\nelse print \"pozitif degil\"",
        "dongu_for": "for (i = 1; i <= 10; i++) print i",
        "dongu_while": "while (n > 0) n--",
        "liste": "n = split(\"1 2 3\", items, \" \")",
        "sozluk": "ages[\"Ada\"] = 36\nfor (k in ages) print k, ages[k]",
        "metin": "upper = toupper(substr(name, 1, 3))",
        "giris": "{ print $1, NF }   # her girdi satırı için",
    },
    keywords="BEGIN END function if else for while do in next exit return getline delete printf print",
    builtins="length substr index split sub gsub match sprintf tolower toupper int sqrt close system NR NF FS",
    signatures=("BEGIN {", "{ print $", "split(\"", "$NF"),
)

SED = ek(
    "sed", "sed", ("gnu sed", "sed betigi", "sed komutu", "stream editor", "akis duzenleyici"), ("sed",),
    year=1974, creator="Lee E. McMahon (Bell Labs)",
    paradigm="akış düzenleyici: satır satır düzenli ifade ile değiştirme komutları",
    typing="tipsiz (yalnızca metin: desen alanı ve tutma alanı)",
    execution="yorumlanır — girdi satır satır okunur, betik her satıra uygulanır",
    memory="otomatik (iki tampon: pattern space ve hold space)",
    used_for="metin içinde bul-değiştir, yapılandırma dosyası düzenleme, kabuk boru hatları",
    tooling="GNU sed, BSD sed, BusyBox sed; `sed -i` ile dosyayı yerinde düzenleme",
    ext=".sed", version="POSIX sed / GNU sed 4.9",
    card=("sed (stream editor), girdiyi satır satır okuyup her satıra düzenleme komutları uygulayan klasik bir Unix "
          "aracıdır; en çok `s/eski/yeni/g` biçimindeki bul-değiştir komutuyla bilinir. Değişkenler yerine iki metin "
          "tamponu (desen alanı ve tutma alanı), döngüler yerine etiketler ve dallanma (`:a`, `ta`, `b`) kullanır. "
          "Turing-tam olsa da aritmetik yoktur; sayısal işler için awk ya da bir genel amaçlı dil seçilir."),
    pitfalls=("sed'de aritmetik yoktur; sayılarla hesap gereken işler için awk kullan.",
              "Betik girdi satırı olmadan çalışmaz: denemek için `echo | sed -f betik.sed` gibi bir satır ver.",
              "GNU ve BSD sed farklıdır: `-i` (yerinde düzenleme) ve `\\n` desteği taşınabilir değildir.",
              "Temel düzenli ifadede gruplar `\\(` `\\)` ile yazılır; `-E` ile genişletilmiş sözdizimine geç."),
    run_cmd="echo | sed -f main.sed", toolchain="GNU sed", comment="#",
    snippets={
        "hello": r'''s/^$/Merhaba, nexus!/''',
        "reverse": r'''# Desen alanı: "kalan\ntersi"; her turda ilk harf sağdaki parçanın başına taşınır.
s/^$/nexus/
s/$/\n/
:a
s/^\([^\n]\)\([^\n]*\)\n/\2\n\1/
ta
s/^\n//''',
        "sort": r'''# Tek basamaklı sayılar: "0123456789" tablosuna bakarak yanlış sıradaki komşular takas edilir.
s/^$/5 3 8 1 9 2/
s/$/\n0123456789/
:a
s/\([0-9]\) \([0-9]\)\(.*\n.*\2.*\1\)/\2 \1\3/
ta
s/\n.*//''',
        "error": r'''s/^$/abc/
/^-\{0,1\}[0-9]\{1,\}$/!{
s/.*/Hata bulundu/
b
}''',
        "palindrome": r'''s/^$/kayak/
h
s/$/\n/
:a
s/^\([^\n]\)\([^\n]*\)\n/\2\n\1/
ta
s/^\n//
x
G
/^\([^\n]*\)\n\1$/{
s/\n.*/ bir palindrom/
b
}
s/\n.*/ bir palindrom degil/''',
    },
    omits={
        "fibonacci": "sed'de aritmetik yoktur; sayı dizisi üretmek için awk ya da bir genel amaçlı dil gerekir.",
        "factorial": "sed'de aritmetik (çarpma) yoktur.",
        "primes": "sed'de aritmetik (bölme/kalan) yoktur.",
        "fizzbuzz": "sed'de sayaç ve kalan işlemi yoktur; FizzBuzz için awk kullan.",
        "wordcount": "sed'de sayaç ve sözlük yoktur; `tr ' ' '\\n' | sort | uniq -c` ya da awk kullanılır.",
        "class": "sed'de sınıf, nesne ya da kayıt kavramı yoktur.",
        "file": "sed aynı çalıştırmada `w` ile yazdığı dosyayı `r` ile güvenilir biçimde geri okuyamaz (yazma tamponludur).",
        "gcd": "sed'de aritmetik (kalan) yoktur.",
        "binsearch": "sed'de dizi ve aritmetik yoktur.",
    },
    notes={"error": "sed'de istisna yoktur; geçersiz sayı biçimi düzenli ifadeyle yakalanır.",
           "hello": "Betik bir girdi satırı ister: `echo | sed -f main.sed`."},
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "h   # desen alanını tutma alanına kopyala\nx   # iki tamponu takas et\nG   # tutma alanını sona ekle",
        "kosul": "/^[0-9]\\+$/{\n  s/^/sayi: /\n}",
        "dongu_for": "1,5{\n  s/^/> /\n}",
        "dongu_while": ":a\ns/  / /\nta",
        "metin": "s/eski/yeni/g",
        "giris": "sed -f betik.sed girdi.txt",
        "hata": "/^[0-9]*$/!{\n  s/.*/gecersiz sayi/\n  q 1\n}",
        "import": "r ek.txt   # dosya içeriğini çıktıya ekle",
    },
    keywords="s y p d D n N g G h H x b t T q a i c r w",
    builtins="sed regexp hold pattern space label branch print delete next append insert change",
    signatures=("s/^$/", ":a\n", "\nta\n", "/!{", "\\(.*\\)", "s/\\n.*//"),
)

TCL = ek(
    "tcl", "Tcl", ("tcl", "tcl tk", "tcltk", "tickle", "tcl dili", "tclsh"),
    year=1988, creator="John Ousterhout (UC Berkeley)",
    paradigm="komut tabanlı betik dili: her şey bir komut ve her değer bir dizge; olay güdümlü, TclOO ile nesne",
    typing="dinamik; 'her şey dizgedir' (içte tip önbellekli Tcl_Obj)",
    execution="yorumlanır (bayt kod derleyicili tclsh / wish)",
    memory="referans sayımı",
    used_for="EDA ve çip tasarım araçları (Vivado, Quartus), test otomasyonu (Expect), Tk ile masaüstü arayüzleri",
    tooling="tclsh, wish (Tk), Expect, Tcllib, tkcon",
    ext=".tcl", version="Tcl 8.6 / 9.0",
    card=("Tcl (Tool Command Language), John Ousterhout'un uygulamalara gömülebilen bir komut dili olarak "
          "tasarladığı, 'her şey bir dizgedir' ilkesine dayanan sade bir dildir. Her satır `komut argüman...` "
          "biçimindedir; `[...]` komut yerine koyma, `$x` değişken yerine koyma, `{...}` ise yerine koymasız "
          "gruplama yapar. Tk arayüz kütüphanesi Python'un tkinter'ına temel olmuştur; Expect ve çip tasarım "
          "araçlarında hâlâ yaygındır."),
    pitfalls=("Aritmetik yalnızca `expr` içinde yapılır: `set x [expr {$a + 1}]`; ifadeyi `{}` içine almak hem hızlı hem güvenlidir.",
              "Yorum `#` yalnızca komut başında geçerlidir; satır içinde `;#` yaz.",
              "Süslü parantezler değişken yerine koymayı engeller: `puts {$x}` metni olduğu gibi basar.",
              "`if` ve `while` koşulları bir dizge olarak `expr`'e gider; `if {$x > 0} {` biçiminde boşluklara dikkat et."),
    run_cmd="tclsh main.tcl", toolchain="Tcl (tclsh)", comment="#",
    snippets={
        "hello": r'''puts "Merhaba, nexus!"''',
        "fibonacci": r'''set a 0
set b 1
set seq {}
for {set i 0} {$i < 10} {incr i} {
    lappend seq $a
    set t [expr {$a + $b}]
    set a $b
    set b $t
}
puts [join $seq " "]''',
        "factorial": r'''proc factorial {n} {
    if {$n <= 1} { return 1 }
    return [expr {$n * [factorial [expr {$n - 1}]]}]
}
puts "10! = [factorial 10]"''',
        "primes": r'''proc isPrime {n} {
    if {$n < 2} { return 0 }
    for {set i 2} {$i * $i <= $n} {incr i} {
        if {$n % $i == 0} { return 0 }
    }
    return 1
}
set primes {}
for {set n 2} {$n <= 30} {incr n} {
    if {[isPrime $n]} { lappend primes $n }
}
puts [join $primes " "]''',
        "fizzbuzz": r'''for {set i 1} {$i <= 15} {incr i} {
    if {$i % 15 == 0} {
        puts "FizzBuzz"
    } elseif {$i % 3 == 0} {
        puts "Fizz"
    } elseif {$i % 5 == 0} {
        puts "Buzz"
    } else {
        puts $i
    }
}''',
        "reverse": r'''puts [string reverse "nexus"]''',
        "sort": r'''puts [join [lsort -integer {5 3 8 1 9 2}] " "]''',
        "wordcount": r'''set counts [dict create]
foreach w [split "elma armut elma kiraz armut elma" " "] {
    dict incr counts $w
}
foreach w [lsort [dict keys $counts]] {
    puts "$w: [dict get $counts $w]"
}''',
        "class": r'''oo::class create Player {
    variable name score
    constructor {n s} {
        set name $n
        set score $s
    }
    method describe {} {
        return "$name: $score puan"
    }
}
set p [Player new "Ada" 36]
puts [$p describe]''',
        "file": r'''set f [open "nexus_demo.txt" w]
puts $f "nexus"
close $f
set f [open "nexus_demo.txt" r]
gets $f line
close $f
puts $line''',
        "error": r'''if {[catch {expr {"abc" + 1}} err]} {
    puts "Hata bulundu"
}''',
        "gcd": r'''proc gcd {a b} {
    while {$b != 0} {
        set t $b
        set b [expr {$a % $b}]
        set a $t
    }
    return $a
}
puts "gcd(48, 18) = [gcd 48 18]"''',
        "binsearch": r'''proc binarySearch {items target} {
    set low 0
    set high [expr {[llength $items] - 1}]
    while {$low <= $high} {
        set mid [expr {($low + $high) / 2}]
        set v [lindex $items $mid]
        if {$v == $target} {
            return $mid
        } elseif {$v < $target} {
            set low [expr {$mid + 1}]
        } else {
            set high [expr {$mid - 1}]
        }
    }
    return -1
}
puts "Bulundu: indeks [binarySearch {1 3 5 7 9 11} 7]"''',
        "palindrome": r'''set word "kayak"
if {$word eq [string reverse $word]} {
    puts "$word bir palindrom"
} else {
    puts "$word bir palindrom degil"
}''',
    },
    params=(
        "for {set i @A@} {$i <= @B@} {incr i} {\n    puts $i\n}",
        "set total 0\nfor {set i @A@} {$i <= @B@} {incr i} {\n    incr total $i\n}\nputs $total",
        "for {set i @A@} {$i <= @B@} {incr i} {\n    if {@COND@} {\n        puts $i\n    }\n}",
        "set total 0\nfor {set i @A@} {$i <= @B@} {incr i} {\n    if {@COND@} {\n        incr total $i\n    }\n}\n"
        "puts $total",
        "$i % @K@ == 0", "$i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "# satır yorumu\nset x 1 ;# satır içi yorum",
        "degisken": "set count 0\nincr count",
        "fonksiyon": "proc square {x} {\n    return [expr {$x * $x}]\n}",
        "kosul": "if {$x > 0} {\n    puts \"pozitif\"\n} else {\n    puts \"pozitif degil\"\n}",
        "dongu_for": "for {set i 0} {$i < 10} {incr i} {\n    puts $i\n}",
        "dongu_while": "while {$n > 0} {\n    incr n -1\n}",
        "liste": "set items {1 2 3}\nlappend items 4\nputs [lindex $items 0]",
        "sozluk": "set ages [dict create Ada 36]\nputs [dict get $ages Ada]",
        "sinif": "oo::class create Point {\n    variable x y\n}",
        "hata": "if {[catch {risky} err]} {\n    puts \"hata: $err\"\n}",
        "import": "package require Tk",
        "lambda": "set square {x {expr {$x * $x}}}\nputs [apply $square 4]",
        "giris": "gets stdin line",
    },
    keywords="proc set if elseif else for foreach while return expr incr namespace package catch switch",
    builtins="puts gets lappend lindex llength lsort join split string dict open close format",
    signatures=("proc ", "puts \"", "[expr {", "{incr i}", "lappend "),
)

RAKU = ek(
    "raku", "Raku", ("raku", "perl 6", "perl6", "rakudo", "raku dili"),
    year=2015, creator="Larry Wall ve Raku topluluğu (ilk tasarım 2000'de 'Perl 6' adıyla)",
    paradigm="çok paradigmalı: nesne yönelimli, fonksiyonel, prosedürel; dilbilgileri (grammar) ve eşzamanlılık",
    typing="kademeli (gradual): dinamik, isteğe bağlı statik tip kısıtlamaları",
    execution="Rakudo derleyicisi MoarVM sanal makinesinde çalışır (JIT)",
    memory="çöp toplayıcı",
    used_for="metin işleme ve ayrıştırma (grammar), betikler, dil deneyleri",
    tooling="Rakudo, zef (modül yöneticisi), raku.land, Comma IDE",
    ext=".raku", version="Raku 6.d (Rakudo 2024+)",
    card=("Raku, 'Perl 6' olarak başlayan ama 2019'da ayrı bir adla yoluna devam eden, Perl ailesinden gelen zengin "
          "bir dildir. Yerleşik dilbilgileri (grammar) ile ayrıştırıcı yazmak çok kolaydır; tembel listeler, "
          "rasyonel sayılar, kademeli tipler, çoklu dağıtım ve Promise/Supply ile eşzamanlılık sunar. Unicode "
          "desteği çok güçlüdür ve `0, 1, * + * ... *` gibi ifadeli dizi işleçleri vardır."),
    pitfalls=("Perl 5 ile uyumlu değildir: dizi elemanı `@a[0]` (Perl 5'te `$a[0]`), birleştirme `~` ile yapılır.",
              "`/` bölmesi rasyonel sayı (Rat) üretir; tam sayı bölme için `div` kullan.",
              "`\"abc\".Int` hemen hata vermez, bir Failure döndürür; değer kullanıldığında patlar."),
    run_cmd="raku main.raku", toolchain="Rakudo (raku)", comment="#",
    snippets={
        "hello": r'''say "Merhaba, nexus!";''',
        "fibonacci": r'''say (0, 1, * + * ... *)[^10].join(" ");''',
        "factorial": r'''sub factorial(Int $n) { [*] 1..$n }

say "10! = {factorial(10)}";''',
        "primes": r'''say (2..30).grep(*.is-prime).join(" ");''',
        "fizzbuzz": r'''for 1..15 -> $i {
    if $i %% 15 { say "FizzBuzz" }
    elsif $i %% 3 { say "Fizz" }
    elsif $i %% 5 { say "Buzz" }
    else { say $i }
}''',
        "reverse": r'''say "nexus".flip;''',
        "sort": r'''say (5, 3, 8, 1, 9, 2).sort.join(" ");''',
        "wordcount": r'''my %counts;
%counts{$_}++ for "elma armut elma kiraz armut elma".words;
for %counts.keys.sort -> $w {
    say $w ~ ": " ~ %counts{$w};
}''',
        "class": r'''class Player {
    has $.name;
    has $.score;
    method describe { $!name ~ ": " ~ $!score ~ " puan" }
}

say Player.new(name => "Ada", score => 36).describe;''',
        "file": r'''spurt "nexus_demo.txt", "nexus\n";
say slurp("nexus_demo.txt").trim;''',
        "error": r'''try {
    my $n = "abc".Int;
    say $n + 1;
    CATCH { default { say "Hata bulundu" } }
}''',
        "gcd": r'''sub euclid($a, $b) { $b == 0 ?? $a !! euclid($b, $a % $b) }

say "gcd(48, 18) = {euclid(48, 18)}";''',
        "binsearch": r'''sub binary-search(@items, $target) {
    my ($low, $high) = 0, @items.end;
    while $low <= $high {
        my $mid = ($low + $high) div 2;
        return $mid if @items[$mid] == $target;
        if @items[$mid] < $target { $low = $mid + 1 } else { $high = $mid - 1 }
    }
    -1
}

say "Bulundu: indeks {binary-search([1, 3, 5, 7, 9, 11], 7)}";''',
        "palindrome": r'''my $word = "kayak";
if $word eq $word.flip {
    say "$word bir palindrom";
} else {
    say "$word bir palindrom degil";
}''',
    },
    params=(
        "for @A@..@B@ -> $i {\n    say $i;\n}",
        "say [+] @A@..@B@;",
        "for @A@..@B@ -> $i {\n    say $i if @COND@;\n}",
        "say [+] (@A@..@B@).grep(-> $i { @COND@ });",
        "$i %% @K@", "$i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "# satır yorumu\n#`( blok yorum )",
        "degisken": "my $count = 0;\nmy @items = 1, 2, 3;\nmy %ages = Ada => 36;",
        "sabit": "constant MAX = 100;",
        "fonksiyon": "sub square($x) { $x * $x }",
        "kosul": "if $x > 0 { say \"pozitif\" } else { say \"pozitif degil\" }",
        "dongu_for": "for 1..10 -> $i { say $i }",
        "dongu_while": "while $n > 0 { $n-- }",
        "liste": "my @items = 1, 2, 3;\n@items.push(4);",
        "sozluk": "my %ages = Ada => 36;\nsay %ages<Ada>;",
        "sinif": "class Point {\n    has $.x;\n    has $.y;\n}",
        "hata": "try {\n    risky();\n    CATCH { default { say .message } }\n}",
        "import": "use JSON::Fast;",
        "lambda": "my &square = -> $x { $x * $x };",
        "giris": "my $name = prompt(\"Adin? \");",
    },
    keywords="my our sub method class has say for if elsif else while given when unless try CATCH constant",
    builtins="say put print grep map sort join words flip lines slurp spurt elems keys values",
    signatures=("say \"", " -> $", "%counts{", ".is-prime", "my %", "my @"),
)

GROOVY = ek(
    "groovy", "Groovy", ("apache groovy", "groovy dili", "groovy lang", "gradle groovy"), ("groovy",),
    year=2003, creator="James Strachan (sonra Apache Software Foundation)",
    paradigm="nesne yönelimli + fonksiyonel (closure'lar), betik dili; JVM üzerinde",
    typing="dinamik (isteğe bağlı statik: @CompileStatic / @TypeChecked)",
    execution="JVM bayt koduna derlenir; betik olarak doğrudan çalıştırılabilir",
    memory="JVM çöp toplayıcısı",
    used_for="Gradle derleme betikleri, Jenkins pipeline'ları, Spock testleri, JVM betikleri",
    tooling="groovy / groovyc, Gradle, Grails, Spock, SDKMAN ile kurulum",
    ext=".groovy", version="Groovy 4.x",
    card=("Groovy, Java ile neredeyse tam uyumlu ama çok daha kısa yazılan dinamik bir JVM dilidir: noktalı virgül, "
          "parantez ve tip bildirimleri çoğu yerde isteğe bağlıdır; liste ve sözlük değişmezleri, closure'lar ve "
          "`\"${...}\"` dizge şablonları vardır. Gradle'ın klasik derleme dili, Jenkins pipeline'larının ve Spock "
          "test çatısının temelidir; Java kütüphanelerini doğrudan kullanır."),
    pitfalls=("`/` bölmesi tam sayılarda BigDecimal üretir: `7 / 2 == 3.5`; tam sayı bölme için `intdiv` kullan.",
              "`==` Groovy'de `equals` çağırır; kimlik karşılaştırması için `is()` kullan.",
              "Tek tırnaklı dizgeler şablon değildir: `'$x'` olduğu gibi kalır, `\"$x\"` değer yerleştirir."),
    run_cmd="groovy main.groovy", toolchain="Apache Groovy (JDK gerekir)", comment="//",
    snippets={
        "hello": r'''println "Merhaba, nexus!"''',
        "fibonacci": r'''def fib = []
def (a, b) = [0, 1]
10.times {
    fib << a
    (a, b) = [b, a + b]
}
println fib.join(" ")''',
        "factorial": r'''def factorial(n) { n <= 1 ? 1 : n * factorial(n - 1) }

println "10! = ${factorial(10)}"''',
        "primes": r'''def isPrime(n) { n >= 2 && (2..<n).every { n % it != 0 } }

println((2..30).findAll { isPrime(it) }.join(" "))''',
        "fizzbuzz": r'''(1..15).each { i ->
    if (i % 15 == 0) println "FizzBuzz"
    else if (i % 3 == 0) println "Fizz"
    else if (i % 5 == 0) println "Buzz"
    else println i
}''',
        "reverse": r'''println "nexus".reverse()''',
        "sort": r'''println([5, 3, 8, 1, 9, 2].sort().join(" "))''',
        "wordcount": r'''def counts = "elma armut elma kiraz armut elma".split(" ").toList().countBy { it }
counts.sort().each { w, c -> println "$w: $c" }''',
        "class": r'''class Player {
    String name
    int score
    String describe() { "$name: $score puan" }
}

println new Player(name: "Ada", score: 36).describe()''',
        "file": r'''def f = new File("nexus_demo.txt")
f.text = "nexus\n"
println f.text.trim()''',
        "error": r'''try {
    Integer.parseInt("abc")
} catch (NumberFormatException e) {
    println "Hata bulundu"
}''',
        "gcd": r'''def gcd(a, b) { b == 0 ? a : gcd(b, a % b) }

println "gcd(48, 18) = ${gcd(48, 18)}"''',
        "binsearch": r'''def binarySearch(List items, int target) {
    int low = 0, high = items.size() - 1
    while (low <= high) {
        int mid = (low + high).intdiv(2)
        if (items[mid] == target) return mid
        if (items[mid] < target) low = mid + 1
        else high = mid - 1
    }
    -1
}

println "Bulundu: indeks ${binarySearch([1, 3, 5, 7, 9, 11], 7)}"''',
        "palindrome": r'''def word = "kayak"
println(word == word.reverse() ? "$word bir palindrom" : "$word bir palindrom degil")''',
    },
    params=(
        "(@A@..@B@).each { i ->\n    println i\n}",
        "println((@A@..@B@).sum())",
        "(@A@..@B@).each { i ->\n    if (@COND@) println i\n}",
        "println((@A@..@B@).findAll { i -> @COND@ }.sum())",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "def count = 0\nString name = \"Ada\"",
        "sabit": "static final int MAX_SIZE = 100",
        "fonksiyon": "def square(x) { x * x }",
        "kosul": "if (x > 0) {\n    println \"pozitif\"\n} else {\n    println \"pozitif degil\"\n}",
        "dongu_for": "for (i in 1..10) {\n    println i\n}",
        "dongu_while": "while (n > 0) {\n    n--\n}",
        "liste": "def items = [1, 2, 3]\nitems << 4",
        "sozluk": "def ages = [Ada: 36]\nages.Can = 20",
        "sinif": "class Point {\n    int x, y\n}",
        "hata": "try {\n    risky()\n} catch (Exception e) {\n    println e.message\n}",
        "import": "import groovy.json.JsonSlurper",
        "lambda": "def square = { x -> x * x }",
    },
    keywords="def class if else for in while return try catch import static new println each closure",
    builtins="println each collect findAll find every any sum join sort reverse times countBy File",
    signatures=("println \"", "def ", ".each { ", "${", " -> println"),
)

COFFEESCRIPT = ek(
    "coffeescript", "CoffeeScript", ("coffeescript", "coffee script", "coffee dili", "cs2"), ("coffee",),
    fence="coffeescript", year=2009, creator="Jeremy Ashkenas",
    paradigm="çok paradigmalı (JavaScript gibi), girinti tabanlı kısa sözdizimi",
    typing="dinamik (JavaScript'in tipleri)",
    execution="JavaScript'e derlenir — Node.js ya da tarayıcı",
    memory="JavaScript çöp toplayıcısı",
    used_for="eski Rails/Atom/Node projeleri, kısa ve okunaklı JavaScript",
    tooling="coffee derleyicisi (npm i -g coffeescript), CoffeeLint",
    ext=".coffee", version="CoffeeScript 2.x",
    card=("CoffeeScript, JavaScript'i Ruby ve Python'dan esinlenen girinti tabanlı, kısa bir sözdizimiyle yazmayı "
          "sağlayan ve doğrudan okunabilir JavaScript'e derlenen bir dildir. Ok fonksiyonları (`->`), sınıf "
          "sözdizimi, yok-sayıcı işleç (`?`) ve dizi kavrayışları gibi birçok özelliği daha sonra ES2015 ile "
          "JavaScript'e girmiştir. Bugün yeni projelerde daha az kullanılsa da Rails ve Atom gibi projelerde yer aldı."),
    pitfalls=("`==` her zaman katı `===`'e derlenir; `is` / `isnt` da aynı anlama gelir.",
              "Aralık `[a..b]` b'yi içerir, `[a...b]` içermez; a > b ise sayım geriye doğru yapılır.",
              "Girinti anlamlıdır: blokları boşlukla, tutarlı biçimde hizala."),
    run_cmd="coffee main.coffee", toolchain="CoffeeScript (npm) + Node.js", comment="#",
    snippets={
        "hello": r'''console.log "Merhaba, nexus!"''',
        "fibonacci": r'''fibonacci = (n) ->
  [a, b] = [0, 1]
  seq = []
  for i in [0...n]
    seq.push a
    [a, b] = [b, a + b]
  seq

console.log fibonacci(10).join " "''',
        "factorial": r'''factorial = (n) -> if n <= 1 then 1 else n * factorial(n - 1)

console.log "10! = #{factorial 10}"''',
        "primes": r'''isPrime = (n) ->
  return false if n < 2
  i = 2
  while i * i <= n
    return false if n % i is 0
    i++
  true

console.log (n for n in [2..30] when isPrime n).join " "''',
        "fizzbuzz": r'''for i in [1..15]
  if i % 15 is 0 then console.log "FizzBuzz"
  else if i % 3 is 0 then console.log "Fizz"
  else if i % 5 is 0 then console.log "Buzz"
  else console.log i''',
        "reverse": r'''console.log "nexus".split("").reverse().join("")''',
        "sort": r'''console.log [5, 3, 8, 1, 9, 2].sort((a, b) -> a - b).join " "''',
        "wordcount": r'''counts = {}
for w in "elma armut elma kiraz armut elma".split " "
  counts[w] = (counts[w] ? 0) + 1
for w in Object.keys(counts).sort()
  console.log "#{w}: #{counts[w]}"''',
        "class": r'''class Player
  constructor: (@name, @score) ->
  describe: -> "#{@name}: #{@score} puan"

console.log new Player("Ada", 36).describe()''',
        "file": r'''fs = require "fs"
fs.writeFileSync "nexus_demo.txt", "nexus\n"
console.log fs.readFileSync("nexus_demo.txt", "utf8").trim()''',
        "error": r'''try
  JSON.parse "abc"
catch err
  console.log "Hata bulundu"''',
        "gcd": r'''gcd = (a, b) -> if b is 0 then a else gcd b, a % b

console.log "gcd(48, 18) = #{gcd 48, 18}"''',
        "binsearch": r'''binarySearch = (items, target) ->
  [low, high] = [0, items.length - 1]
  while low <= high
    mid = (low + high) >> 1
    return mid if items[mid] is target
    if items[mid] < target then low = mid + 1 else high = mid - 1
  -1

console.log "Bulundu: indeks #{binarySearch [1, 3, 5, 7, 9, 11], 7}"''',
        "palindrome": r'''word = "kayak"
if word is word.split("").reverse().join("")
  console.log "#{word} bir palindrom"
else
  console.log "#{word} bir palindrom degil"''',
    },
    params=(
        "for i in [@A@..@B@]\n  console.log i",
        "total = 0\ntotal += i for i in [@A@..@B@]\nconsole.log total",
        "for i in [@A@..@B@] when @COND@\n  console.log i",
        "total = 0\ntotal += i for i in [@A@..@B@] when @COND@\nconsole.log total",
        "i % @K@ is 0", "i % @K@ isnt 0", "@X@ and @Y@"),
    syntax={
        "yorum": "# satır yorumu\n###\nblok yorum\n###",
        "degisken": "count = 0\nname = \"Ada\"",
        "fonksiyon": "square = (x) -> x * x",
        "kosul": "if x > 0 then console.log \"pozitif\" else console.log \"pozitif degil\"",
        "dongu_for": "for i in [1..10]\n  console.log i",
        "dongu_while": "while n > 0\n  n--",
        "liste": "items = [1, 2, 3]\nitems.push 4",
        "sozluk": "ages = {Ada: 36}\nages.Can = 20",
        "sinif": "class Point\n  constructor: (@x, @y) ->",
        "hata": "try\n  risky()\ncatch err\n  console.log err.message",
        "import": "fs = require \"fs\"",
        "lambda": "double = (x) -> x * 2",
    },
    keywords="class constructor extends if then else unless for in of when while until try catch is isnt "
             "and or not",
    builtins="console.log require JSON Object Math Array String push join split reverse sort",
    signatures=("console.log \"", " = (", ") ->", "#{", " isnt ", " is 0"),
)

LIVESCRIPT = ek(
    "livescript", "LiveScript", ("livescript", "live script", "livescript dili"),
    fence="livescript", year=2011, creator="Satoshi Murakami ve George Zahariev (Coco'dan çatallandı)",
    paradigm="fonksiyonel ağırlıklı, JavaScript'e derlenen; boru hatları ve kısmi uygulama",
    typing="dinamik (JavaScript'in tipleri)",
    execution="JavaScript'e derlenir — Node.js ya da tarayıcı",
    memory="JavaScript çöp toplayıcısı",
    used_for="fonksiyonel tarzda JavaScript, prelude.ls ile veri dönüştürme",
    tooling="lsc derleyicisi (npm i -g livescript), prelude.ls kütüphanesi",
    ext=".ls", version="LiveScript 1.6",
    card=("LiveScript, CoffeeScript'in dolaylı torunu olan ve JavaScript'e derlenen fonksiyonel ağırlıklı bir dildir. "
          "Boru hattı (`|>`), fonksiyon bileşimi (`>>`), kısmi uygulama, `[1 to 10]` aralıkları ve tireli "
          "tanımlayıcılar (`is-prime` → `isPrime`) gibi Haskell ve F#'tan esinlenen kısa yazımlar sunar. "
          "prelude.ls kütüphanesiyle liste işlemleri tek satırda yazılır."),
    pitfalls=("Tireli adlar camelCase'e çevrilir: `write-file-sync` aslında `writeFileSync`tir; çıkarma için boşluk bırak (`a - b`).",
              "`==` katı eşitliğe (`===`) derlenir; gevşek eşitlik `~=` ile yazılır.",
              "Argümansız çağrı `!` ile yapılır: `list.reverse!`."),
    run_cmd="lsc main.ls", toolchain="LiveScript (npm) + Node.js", comment="#",
    snippets={
        "hello": r"""console.log 'Merhaba, nexus!'""",
        "fibonacci": r"""fibonacci = (n) ->
  [a, b] = [0, 1]
  seq = []
  for i from 0 til n
    seq.push a
    [a, b] = [b, a + b]
  seq

console.log fibonacci(10).join ' '""",
        "factorial": r'''factorial = (n) -> if n <= 1 then 1 else n * factorial(n - 1)

console.log "10! = #{factorial 10}"''',
        "primes": r"""is-prime = (n) ->
  return false if n < 2
  i = 2
  while i * i <= n
    return false if n % i == 0
    i++
  true

console.log [2 to 30].filter(is-prime).join ' '""",
        "fizzbuzz": r'''for i from 1 to 15
  if i % 15 == 0 then console.log 'FizzBuzz'
  else if i % 3 == 0 then console.log 'Fizz'
  else if i % 5 == 0 then console.log 'Buzz'
  else console.log i''',
        "reverse": r'''console.log 'nexus'.split('').reverse!.join('')''',
        "sort": r"""console.log [5 3 8 1 9 2].sort((a, b) -> a - b).join ' '""",
        "wordcount": r'''counts = {}
for w in 'elma armut elma kiraz armut elma'.split ' '
  counts[w] = (counts[w] ? 0) + 1
for w in Object.keys(counts).sort!
  console.log "#{w}: #{counts[w]}"''',
        "class": r'''class Player
  (@name, @score) ->
  describe: -> "#{@name}: #{@score} puan"

console.log new Player('Ada', 36).describe!''',
        "file": r'''require! fs
fs.write-file-sync 'nexus_demo.txt', 'nexus\n'
console.log fs.read-file-sync('nexus_demo.txt', 'utf8').trim!''',
        "error": r"""try
  JSON.parse 'abc'
catch
  console.log 'Hata bulundu'""",
        "gcd": r'''gcd = (a, b) -> if b == 0 then a else gcd b, a % b

console.log "gcd(48, 18) = #{gcd 48, 18}"''',
        "binsearch": r'''binary-search = (items, target) ->
  low = 0
  high = items.length - 1
  while low <= high
    mid = Math.floor((low + high) / 2)
    return mid if items[mid] == target
    if items[mid] < target then low = mid + 1 else high = mid - 1
  -1

console.log "Bulundu: indeks #{binary-search [1 3 5 7 9 11], 7}"''',
        "palindrome": r'''word = 'kayak'
if word == word.split('').reverse!.join('')
  console.log "#{word} bir palindrom"
else
  console.log "#{word} bir palindrom degil"''',
    },
    params=(
        "for i from @A@ to @B@\n  console.log i",
        "total = 0\nfor i from @A@ to @B@\n  total += i\nconsole.log total",
        "for i from @A@ to @B@ when @COND@\n  console.log i",
        "total = 0\nfor i from @A@ to @B@ when @COND@\n  total += i\nconsole.log total",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ and @Y@"),
    syntax={
        "yorum": "# satır yorumu\n/* blok yorum */",
        "degisken": "count = 0\nname = 'Ada'",
        "sabit": "const MAX = 100",
        "fonksiyon": "square = (x) -> x * x",
        "kosul": "if x > 0 then console.log 'pozitif' else console.log 'pozitif degil'",
        "dongu_for": "for i from 1 to 10\n  console.log i",
        "dongu_while": "while n > 0\n  n--",
        "liste": "items = [1 2 3]\nitems.push 4",
        "sozluk": "ages = {Ada: 36}\nages.Can = 20",
        "sinif": "class Point\n  (@x, @y) ->",
        "hata": "try\n  risky!\ncatch e\n  console.log e.message",
        "import": "require! fs\nrequire! { 'prelude-ls': { map, filter } }",
        "lambda": "double = (* 2)",
    },
    keywords="class if then else unless for from to til when while try catch require const let and or not",
    builtins="console.log JSON Object Math map filter fold sort join split reverse Array",
    signatures=("require! ", " from 1 to ", " til ", ".reverse!", ".sort!", "console.log '"),
)

MOONSCRIPT = ek(
    "moonscript", "MoonScript", ("moonscript", "moon script", "moonscript dili"),
    fence="moonscript", year=2011, creator="Leaf Corcoran",
    paradigm="girinti tabanlı, Lua'ya derlenen dil; sınıflar ve kavrayışlar (comprehension)",
    typing="dinamik (Lua'nın tipleri)",
    execution="Lua'ya derlenir; Lua ya da LuaJIT ile çalışır",
    memory="Lua çöp toplayıcısı",
    used_for="LÖVE oyunları, Lapis web çatısı, itch.io altyapısı, Lua betikleri",
    tooling="moonc derleyicisi, moon çalıştırıcısı (luarocks install moonscript), Lapis",
    ext=".moon", version="MoonScript 0.5",
    card=("MoonScript, Lua'nın hızını ve yalınlığını CoffeeScript'e benzeyen girinti tabanlı bir sözdizimiyle "
          "birleştiren ve doğrudan Lua'ya derlenen bir dildir. Sınıflar, liste ve tablo kavrayışları, `@` ile "
          "örnek alanı erişimi, `\\` ile metot çağrısı ve `!` ile argümansız çağrı sunar. itch.io sitesini "
          "çalıştıran Lapis web çatısı MoonScript ile yazılmıştır."),
    pitfalls=("Lua gibi tablolar 1'den başlar; `#items` uzunluğu verir.",
              "Metot çağrısı `nesne\\metot!` biçimindedir; `.` ile çağırırsan `self` geçmez.",
              "Değişkenler varsayılan olarak yereldir; dış kapsamdaki değişkeni değiştirmek için önceden tanımla."),
    run_cmd="moon main.moon", toolchain="MoonScript (luarocks) + Lua", comment="--", index_base=1,
    snippets={
        "hello": r'''print "Merhaba, nexus!"''',
        "fibonacci": r'''fibonacci = (n) ->
  a, b = 0, 1
  seq = {}
  for i = 1, n
    table.insert seq, a
    a, b = b, a + b
  seq

print table.concat fibonacci(10), " "''',
        "factorial": r'''factorial = (n) -> if n <= 1 then 1 else n * factorial(n - 1)

print "10! = #{factorial 10}"''',
        "primes": r'''is_prime = (n) ->
  if n < 2
    return false
  i = 2
  while i * i <= n
    if n % i == 0
      return false
    i += 1
  true

primes = [n for n = 2, 30 when is_prime n]
print table.concat primes, " "''',
        "fizzbuzz": r'''for i = 1, 15
  if i % 15 == 0
    print "FizzBuzz"
  elseif i % 3 == 0
    print "Fizz"
  elseif i % 5 == 0
    print "Buzz"
  else
    print i''',
        "reverse": r'''print string.reverse "nexus"''',
        "sort": r'''numbers = {5, 3, 8, 1, 9, 2}
table.sort numbers
print table.concat numbers, " "''',
        "wordcount": r'''counts = {}
for w in string.gmatch "elma armut elma kiraz armut elma", "%S+"
  counts[w] = (counts[w] or 0) + 1
words = [w for w in pairs counts]
table.sort words
for w in *words
  print "#{w}: #{counts[w]}"''',
        "class": r'''class Player
  new: (@name, @score) =>
  describe: => "#{@name}: #{@score} puan"

print Player("Ada", 36)\describe!''',
        "file": r'''f = io.open "nexus_demo.txt", "w"
f\write "nexus\n"
f\close!
f = io.open "nexus_demo.txt", "r"
print f\read "*l"
f\close!''',
        "error": r'''ok = pcall ->
  n = tonumber "abc"
  if n == nil
    error "gecersiz sayi"
  n
if not ok
  print "Hata bulundu"''',
        "gcd": r'''gcd = (a, b) -> if b == 0 then a else gcd b, a % b

print "gcd(48, 18) = #{gcd 48, 18}"''',
        "binsearch": r'''binary_search = (items, target) ->
  low, high = 1, #items
  while low <= high
    mid = math.floor((low + high) / 2)
    if items[mid] == target
      return mid
    elseif items[mid] < target
      low = mid + 1
    else
      high = mid - 1
  -1

print "Bulundu: indeks #{binary_search {1, 3, 5, 7, 9, 11}, 7}"''',
        "palindrome": r'''word = "kayak"
if word == string.reverse word
  print "#{word} bir palindrom"
else
  print "#{word} bir palindrom degil"''',
    },
    params=(
        "for i = @A@, @B@\n  print i",
        "total = 0\nfor i = @A@, @B@\n  total += i\nprint total",
        "for i = @A@, @B@\n  if @COND@\n    print i",
        "total = 0\nfor i = @A@, @B@\n  if @COND@\n    total += i\nprint total",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ and @Y@"),
    syntax={
        "yorum": "-- satır yorumu",
        "degisken": "count = 0\nname = \"Ada\"",
        "fonksiyon": "square = (x) -> x * x",
        "kosul": "if x > 0\n  print \"pozitif\"\nelse\n  print \"pozitif degil\"",
        "dongu_for": "for i = 1, 10\n  print i",
        "dongu_while": "while n > 0\n  n -= 1",
        "liste": "items = {1, 2, 3}\ntable.insert items, 4",
        "sozluk": "ages = Ada: 36\nages.Can = 20",
        "sinif": "class Point\n  new: (@x, @y) =>",
        "hata": "ok, err = pcall risky\nprint err unless ok",
        "import": "json = require \"cjson\"",
        "lambda": "doubled = [x * 2 for x in *items]",
    },
    keywords="class extends new if elseif else unless for while with switch when import export local return",
    builtins="print table.insert table.concat table.sort string.reverse string.gmatch pairs ipairs tonumber "
             "pcall io.open math.floor",
    signatures=("print \"", " = (", ") ->", "=>", "\\describe!", "for w in *"),
)

WREN = ek(
    "wren", "Wren", ("wren lang", "wren dili", "wren programlama"), ("wren",),
    year=2013, creator="Bob Nystrom ('Crafting Interpreters' kitabının yazarı)",
    paradigm="sınıf tabanlı nesne yönelimli betik dili; fiberlerle eşzamanlılık",
    typing="dinamik, güçlü",
    execution="bayt koda derlenip küçük, hızlı bir sanal makinede çalışır; C programlarına gömülür",
    memory="çöp toplayıcı",
    used_for="oyunlara ve uygulamalara gömülü betik dili, hafif betikler",
    tooling="wren_cli (komut satırı, io/os modülleri), gömme için tek C kütüphanesi",
    ext=".wren", version="Wren 0.4",
    card=("Wren, 'Crafting Interpreters' kitabının yazarı Bob Nystrom'un tasarladığı, Smalltalk ruhlu ama tanıdık "
          "C benzeri sözdizimli, küçük ve hızlı bir betik dilidir. Her şey nesnedir ve sınıflar dilin merkezindedir; "
          "fiberler hafif eşyordamlar sağlar. Lua gibi başka programlara gömülmek için tasarlanmıştır ve tüm "
          "sanal makinesi birkaç bin satır C'dir."),
    pitfalls=("Dizge birleştirme `+` ile yapılır ama sayı otomatik dizgeye çevrilmez; `\"%(x)\"` yerleştirmesini kullan.",
              "Özyinelemeli Fn için önce `var f` bildir, sonra ata; aksi halde gövde kendini göremez.",
              "Dizgelerde `<` karşılaştırması yoktur; sıralamak için baytları karşılaştıran bir karşılaştırıcı yaz."),
    run_cmd="wren_cli main.wren", toolchain="wren_cli", comment="//",
    snippets={
        "hello": r'''System.print("Merhaba, nexus!")''',
        "fibonacci": r'''var a = 0
var b = 1
var seq = []
for (i in 0...10) {
  seq.add(a)
  var t = a + b
  a = b
  b = t
}
System.print(seq.join(" "))''',
        "factorial": r'''var factorial
factorial = Fn.new { |n| n <= 1 ? 1 : n * factorial.call(n - 1) }
System.print("10! = %(factorial.call(10))")''',
        "primes": r'''var isPrime = Fn.new { |n|
  if (n < 2) return false
  var i = 2
  while (i * i <= n) {
    if (n % i == 0) return false
    i = i + 1
  }
  return true
}
System.print((2..30).where { |n| isPrime.call(n) }.join(" "))''',
        "fizzbuzz": r'''for (i in 1..15) {
  if (i % 15 == 0) {
    System.print("FizzBuzz")
  } else if (i % 3 == 0) {
    System.print("Fizz")
  } else if (i % 5 == 0) {
    System.print("Buzz")
  } else {
    System.print(i)
  }
}''',
        "reverse": r'''var s = "nexus"
var r = ""
for (i in (s.count - 1)..0) r = r + s[i]
System.print(r)''',
        "sort": r'''var numbers = [5, 3, 8, 1, 9, 2]
numbers.sort()
System.print(numbers.join(" "))''',
        "wordcount": r'''var less = Fn.new { |a, b|
  var n = a.count < b.count ? a.count : b.count
  for (i in 0...n) {
    if (a.bytes[i] != b.bytes[i]) return a.bytes[i] < b.bytes[i]
  }
  return a.count < b.count
}
var counts = {}
for (w in "elma armut elma kiraz armut elma".split(" ")) {
  counts[w] = (counts[w] == null ? 0 : counts[w]) + 1
}
var keys = counts.keys.toList
keys.sort { |a, b| less.call(a, b) }
for (k in keys) System.print("%(k): %(counts[k])")''',
        "class": r'''class Player {
  construct new(name, score) {
    _name = name
    _score = score
  }
  describe { "%(_name): %(_score) puan" }
}
System.print(Player.new("Ada", 36).describe)''',
        "file": r'''import "io" for File

File.create("nexus_demo.txt") { |file| file.writeBytes("nexus\n") }
System.print(File.read("nexus_demo.txt").trim())''',
        "error": r'''var fiber = Fiber.new {
  var n = Num.fromString("abc")
  if (n == null) Fiber.abort("gecersiz sayi")
  System.print(n)
}
fiber.try()
if (fiber.error != null) System.print("Hata bulundu")''',
        "gcd": r'''var gcd
gcd = Fn.new { |a, b| b == 0 ? a : gcd.call(b, a % b) }
System.print("gcd(48, 18) = %(gcd.call(48, 18))")''',
        "binsearch": r'''var binarySearch = Fn.new { |items, target|
  var low = 0
  var high = items.count - 1
  while (low <= high) {
    var mid = ((low + high) / 2).floor
    if (items[mid] == target) return mid
    if (items[mid] < target) {
      low = mid + 1
    } else {
      high = mid - 1
    }
  }
  return -1
}
System.print("Bulundu: indeks %(binarySearch.call([1, 3, 5, 7, 9, 11], 7))")''',
        "palindrome": r'''var word = "kayak"
var r = ""
for (i in (word.count - 1)..0) r = r + word[i]
if (word == r) {
  System.print("%(word) bir palindrom")
} else {
  System.print("%(word) bir palindrom degil")
}''',
    },
    notes={"file": "Dosya işlemleri wren_cli'nin io modülüyle yapılır; gömülü Wren'de bulunmayabilir."},
    params=(
        "for (i in @A@..@B@) {\n  System.print(i)\n}",
        "var total = 0\nfor (i in @A@..@B@) total = total + i\nSystem.print(total)",
        "for (i in @A@..@B@) {\n  if (@COND@) System.print(i)\n}",
        "var total = 0\nfor (i in @A@..@B@) {\n  if (@COND@) total = total + i\n}\nSystem.print(total)",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "var count = 0\nvar name = \"Ada\"",
        "fonksiyon": "var square = Fn.new { |x| x * x }",
        "kosul": "if (x > 0) {\n  System.print(\"pozitif\")\n} else {\n  System.print(\"pozitif degil\")\n}",
        "dongu_for": "for (i in 1..10) System.print(i)",
        "dongu_while": "while (n > 0) n = n - 1",
        "liste": "var items = [1, 2, 3]\nitems.add(4)",
        "sozluk": "var ages = {\"Ada\": 36}\nages[\"Can\"] = 20",
        "sinif": "class Point {\n  construct new(x, y) {\n    _x = x\n    _y = y\n  }\n}",
        "hata": "var f = Fiber.new { risky() }\nf.try()\nif (f.error != null) System.print(f.error)",
        "import": "import \"io\" for File",
        "lambda": "var double = Fn.new { |x| x * 2 }",
    },
    keywords="var class construct static if else for in while return import is null true false",
    builtins="System.print Fn.new Fiber Num String List Map Range join split count add sort",
    signatures=("System.print(", "Fn.new { |", "construct new(", "%(", ".call("),
)

PIKE = ek(
    "pike", "Pike", ("pike lang", "pike dili", "pike programlama", "pike programming language"), ("pike",),
    year=1994, creator="Fredrik Hübinette (µLPC'den; sonra Roxen ve Linköping Üniversitesi)",
    paradigm="nesne yönelimli + prosedürel, C benzeri sözdizimli dinamik dil",
    typing="statik + dinamik karışık (mixed tipi), güçlü",
    execution="bayt koda derlenip Pike sanal makinesinde çalışır",
    memory="referans sayımı + çöp toplayıcı",
    used_for="Roxen web sunucusu, ağ sunucuları, metin işleme, Opera Mini altyapısı",
    tooling="pike yorumlayıcısı, Pike modülleri (Stdio, Protocols, Parser), Hilfe (REPL)",
    ext=".pike", version="Pike 8.0",
    card=("Pike, C benzeri bir sözdizimi ile dinamik bir dilin esnekliğini birleştiren, MUD oyunlarının LPC dilinden "
          "türemiş genel amaçlı bir dildir. Diziler `({ })`, eşlemeler `([ ])`, çoklu kümeler `(< >)` biçiminde "
          "yazılır; `array * string` birleştirir, `string / string` böler. Roxen web sunucusu ve Opera Mini "
          "altyapısında kullanılmıştır; zengin ağ ve metin kütüphanesiyle gelir."),
    pitfalls=("Dizi değişmezi `({ 1, 2, 3 })`, eşleme `([ \"a\": 1 ])` biçimindedir; C'deki `{}` değildir.",
              "`(int)\"abc\"` hata vermez, 0 döndürür; geçersiz girişi kendin denetle.",
              "`write` printf benzeridir: `write(\"%d\\n\", x)`; satır sonunu kendin ekle."),
    run_cmd="pike main.pike", toolchain="Pike (pike.lysator.liu.se)", comment="//",
    snippets={
        "hello": r'''int main() {
    write("Merhaba, nexus!\n");
    return 0;
}''',
        "fibonacci": r'''int main() {
    array(int) seq = ({});
    int a = 0, b = 1;
    for (int i = 0; i < 10; i++) {
        seq += ({ a });
        [a, b] = ({ b, a + b });
    }
    write((array(string)) seq * " " + "\n");
    return 0;
}''',
        "factorial": r'''int factorial(int n) {
    return n <= 1 ? 1 : n * factorial(n - 1);
}

int main() {
    write("10! = %d\n", factorial(10));
    return 0;
}''',
        "primes": r'''int is_prime(int n) {
    if (n < 2) return 0;
    for (int i = 2; i * i <= n; i++)
        if (n % i == 0) return 0;
    return 1;
}

int main() {
    array(string) out = ({});
    for (int n = 2; n <= 30; n++)
        if (is_prime(n)) out += ({ (string) n });
    write(out * " " + "\n");
    return 0;
}''',
        "fizzbuzz": r'''int main() {
    for (int i = 1; i <= 15; i++) {
        if (i % 15 == 0) write("FizzBuzz\n");
        else if (i % 3 == 0) write("Fizz\n");
        else if (i % 5 == 0) write("Buzz\n");
        else write("%d\n", i);
    }
    return 0;
}''',
        "reverse": r'''int main() {
    write(reverse("nexus") + "\n");
    return 0;
}''',
        "sort": r'''int main() {
    array(int) numbers = sort(({ 5, 3, 8, 1, 9, 2 }));
    write((array(string)) numbers * " " + "\n");
    return 0;
}''',
        "wordcount": r'''int main() {
    mapping(string:int) counts = ([]);
    foreach ("elma armut elma kiraz armut elma" / " ", string w)
        counts[w]++;
    foreach (sort(indices(counts)), string w)
        write("%s: %d\n", w, counts[w]);
    return 0;
}''',
        "class": r'''class Player {
    string name;
    int score;
    void create(string n, int s) { name = n; score = s; }
    string describe() { return sprintf("%s: %d puan", name, score); }
}

int main() {
    write(Player("Ada", 36)->describe() + "\n");
    return 0;
}''',
        "file": r'''int main() {
    Stdio.write_file("nexus_demo.txt", "nexus\n");
    write(String.trim_all_whites(Stdio.read_file("nexus_demo.txt")) + "\n");
    return 0;
}''',
        "error": r'''int main() {
    mixed err = catch {
        int n = (int) "abc";
        if (n == 0) error("gecersiz sayi\n");
    };
    if (err) write("Hata bulundu\n");
    return 0;
}''',
        "gcd": r'''int gcd(int a, int b) { return b == 0 ? a : gcd(b, a % b); }

int main() {
    write("gcd(48, 18) = %d\n", gcd(48, 18));
    return 0;
}''',
        "binsearch": r'''int binary_search(array(int) items, int target) {
    int low = 0, high = sizeof(items) - 1;
    while (low <= high) {
        int mid = (low + high) / 2;
        if (items[mid] == target) return mid;
        if (items[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return -1;
}

int main() {
    write("Bulundu: indeks %d\n", binary_search(({ 1, 3, 5, 7, 9, 11 }), 7));
    return 0;
}''',
        "palindrome": r'''int main() {
    string word = "kayak";
    if (word == reverse(word)) write("%s bir palindrom\n", word);
    else write("%s bir palindrom degil\n", word);
    return 0;
}''',
    },
    notes={"error": "(int)\"abc\" istisna fırlatmaz, 0 verir; bu yüzden hata elle `error()` ile atılır."},
    params=(
        "int main() {\n    for (int i = @A@; i <= @B@; i++) write(\"%d\\n\", i);\n    return 0;\n}",
        "int main() {\n    int total = 0;\n    for (int i = @A@; i <= @B@; i++) total += i;\n"
        "    write(\"%d\\n\", total);\n    return 0;\n}",
        "int main() {\n    for (int i = @A@; i <= @B@; i++)\n        if (@COND@) write(\"%d\\n\", i);\n    return 0;\n}",
        "int main() {\n    int total = 0;\n    for (int i = @A@; i <= @B@; i++)\n        if (@COND@) total += i;\n"
        "    write(\"%d\\n\", total);\n    return 0;\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "int count = 0;\nstring name = \"Ada\";\nmixed anything = 3.5;",
        "sabit": "constant MAX_SIZE = 100;",
        "fonksiyon": "int square(int x) { return x * x; }",
        "kosul": "if (x > 0) write(\"pozitif\\n\");\nelse write(\"pozitif degil\\n\");",
        "dongu_for": "for (int i = 0; i < 10; i++) write(\"%d\\n\", i);",
        "dongu_while": "while (n > 0) n--;",
        "liste": "array(int) items = ({ 1, 2, 3 });\nitems += ({ 4 });",
        "sozluk": "mapping(string:int) ages = ([ \"Ada\": 36 ]);",
        "sinif": "class Point {\n    int x, y;\n}",
        "hata": "mixed err = catch { risky(); };\nif (err) write(describe_error(err));",
        "import": "import Stdio;",
        "lambda": "function square = lambda(int x) { return x * x; };",
    },
    keywords="int string float array mapping multiset mixed class constant foreach catch lambda inherit import "
             "return",
    builtins="write sprintf sizeof indices values sort reverse search Stdio.read_file Stdio.write_file "
             "describe_error error",
    signatures=("int main() {", "write(\"", "({ ", "([ ", "array(int)", "mapping(string:int)"),
)

PACKS = table(AWK, SED, TCL, RAKU, GROOVY, COFFEESCRIPT, LIVESCRIPT, MOONSCRIPT, WREN, PIKE)
