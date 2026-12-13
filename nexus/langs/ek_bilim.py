"""Ek diller — bilim, veri ve paralel hesap: MATLAB, Octave, Wolfram, Stata, SAS, J, q/kdb+, Chapel, CUDA, Harbour."""

from __future__ import annotations

from ._ek import ek, table

MATLAB = ek(
    "matlab", "MATLAB", ("matlab", "matlab dili", "mathworks matlab", "simulink betigi"),
    year=1984, creator="Cleve Moler (ilk sürüm 1970'ler), MathWorks (Jack Little, Steve Bangert)",
    paradigm="dizi/matris yönelimli, prosedürel; nesne yönelimli özellikler (classdef)",
    typing="dinamik; varsayılan tip çift duyarlıklı ondalık matris",
    execution="yorumlanır (JIT hızlandırmalı); MATLAB Coder ile C'ye çevrilebilir",
    memory="otomatik (yazınca kopyala)",
    used_for="mühendislik hesapları, sinyal ve görüntü işleme, kontrol sistemleri, Simulink, akademik araştırma",
    tooling="MATLAB IDE, Simulink, araç kutuları (Signal, Image, Control...), Live Editor",
    ext=".m", version="MATLAB R2024",
    card=("MATLAB (MATrix LABoratory), her değerin bir matris olduğu ve matematik gösterimine yakın yazılan ticari "
          "bir sayısal hesap ortamıdır. Vektör işlemleri döngü yazmadan yapılır (`A .* B`), zengin grafik çizimi ve "
          "mühendislik araç kutuları sunar. Mühendislik fakültelerinde ve sanayide çok yaygındır; Simulink ile "
          "blok diyagram tabanlı benzetim yapılır. Ücretsiz ve büyük ölçüde uyumlu alternatifi GNU Octave'dır."),
    pitfalls=("İndisler 1'den başlar ve parantezle yazılır: `a(1)`; `a[1]` geçersizdir.",
              "`*` matris çarpımıdır; eleman eleman çarpma için `.*` kullan.",
              "Betik dosyalarında yerel fonksiyonlar dosyanın sonunda yer almalıdır.",
              "Satır sonuna `;` koymazsan sonuç ekrana yazdırılır."),
    run_cmd="matlab -batch main", toolchain="MATLAB (MathWorks)", comment="%", index_base=1,
    snippets={
        "hello": r'''disp("Merhaba, nexus!")''',
        "fibonacci": r'''f = zeros(1, 10);
f(2) = 1;
for k = 3:10
    f(k) = f(k - 1) + f(k - 2);
end
disp(strjoin(string(f), " "))''',
        "factorial": r'''fprintf("10! = %d\n", factorial(10))''',
        "primes": r'''disp(strjoin(string(primes(30)), " "))''',
        "fizzbuzz": r'''for i = 1:15
    if mod(i, 15) == 0
        disp("FizzBuzz")
    elseif mod(i, 3) == 0
        disp("Fizz")
    elseif mod(i, 5) == 0
        disp("Buzz")
    else
        disp(i)
    end
end''',
        "reverse": r'''disp(fliplr('nexus'))''',
        "sort": r'''disp(strjoin(string(sort([5 3 8 1 9 2])), " "))''',
        "wordcount": r'''words = split("elma armut elma kiraz armut elma");
[keys, ~, idx] = unique(words);
counts = accumarray(idx, 1);
for k = 1:numel(keys)
    fprintf("%s: %d\n", keys(k), counts(k))
end''',
        "class": r'''p = struct("name", "Ada", "score", 36);
fprintf("%s: %d puan\n", p.name, p.score)''',
        "file": r'''fid = fopen("nexus_demo.txt", "w");
fprintf(fid, "nexus\n");
fclose(fid);
disp(strtrim(fileread("nexus_demo.txt")))''',
        "error": r'''try
    n = str2double("abc");
    if isnan(n)
        error("gecersiz sayi")
    end
catch
    disp("Hata bulundu")
end''',
        "gcd": r'''fprintf("gcd(48, 18) = %d\n", gcd(48, 18))''',
        "binsearch": r'''a = [1 3 5 7 9 11];
target = 7;
low = 1;
high = numel(a);
found = -1;
while low <= high
    mid = floor((low + high) / 2);
    if a(mid) == target
        found = mid;
        break
    elseif a(mid) < target
        low = mid + 1;
    else
        high = mid - 1;
    end
end
fprintf("Bulundu: indeks %d\n", found)''',
        "palindrome": r'''word = 'kayak';
if strcmp(word, fliplr(word))
    fprintf("%s bir palindrom\n", word)
else
    fprintf("%s bir palindrom degil\n", word)
end''',
    },
    notes={"class": "Kısa olsun diye struct kullanıldı; gerçek sınıf için ayrı dosyada `classdef Player` yazılır.",
           "error": "str2double hata vermez, NaN döndürür; hata `error()` ile atılıp try/catch ile yakalanır."},
    params=(
        "for i = @A@:@B@\n    disp(i)\nend",
        "disp(sum(@A@:@B@))",
        "for i = @A@:@B@\n    if @COND@\n        disp(i)\n    end\nend",
        "total = 0;\nfor i = @A@:@B@\n    if @COND@\n        total = total + i;\n    end\nend\ndisp(total)",
        "mod(i, @K@) == 0", "mod(i, @K@) ~= 0", "@X@ && @Y@"),
    syntax={
        "yorum": "% satır yorumu\n%{\nblok yorum\n%}",
        "degisken": "count = 0;\nname = \"Ada\";",
        "fonksiyon": "function y = square(x)\n    y = x .^ 2;\nend",
        "kosul": "if x > 0\n    disp(\"pozitif\")\nelse\n    disp(\"pozitif degil\")\nend",
        "dongu_for": "for i = 1:10\n    disp(i)\nend",
        "dongu_while": "while n > 0\n    n = n - 1;\nend",
        "liste": "v = [1 2 3];\nv(end + 1) = 4;",
        "sozluk": "ages = containers.Map();\nages(\"Ada\") = 36;",
        "sinif": "classdef Point\n    properties\n        x\n        y\n    end\nend",
        "hata": "try\n    risky();\ncatch err\n    disp(err.message)\nend",
        "lambda": "square = @(x) x .^ 2;",
    },
    keywords="function end if elseif else for while switch case otherwise try catch break return classdef "
             "properties methods",
    builtins="disp fprintf sprintf zeros ones numel size length sum mod floor sort unique strjoin fliplr "
             "plot struct",
    signatures=("disp(", "fprintf(\"", "end\n", "1:numel(", "elseif ", "zeros(1,"),
)

OCTAVE = ek(
    "octave", "GNU Octave", ("octave", "gnu octave", "octave dili"),
    year=1993, creator="John W. Eaton (James B. Rawlings ve John G. Ekerdt'in ders aracı olarak başladı)",
    paradigm="dizi/matris yönelimli, prosedürel (MATLAB ile büyük ölçüde uyumlu)",
    typing="dinamik; varsayılan tip çift duyarlıklı ondalık matris",
    execution="yorumlanır",
    memory="otomatik (yazınca kopyala)",
    used_for="sayısal hesap, MATLAB kodunu ücretsiz çalıştırma, eğitim, sinyal işleme",
    tooling="octave-cli, Octave GUI, Octave Forge paketleri (pkg install)",
    ext=".m", version="GNU Octave 8/9",
    card=("GNU Octave, MATLAB ile büyük ölçüde uyumlu, özgür ve ücretsiz bir sayısal hesap dilidir. Matris "
          "işlemleri, lineer cebir, grafik çizimi ve Octave Forge paketleri sunar; MATLAB betiklerinin çoğu "
          "değişiklik yapmadan çalışır. Ayrıca MATLAB'da olmayan kolaylıklar içerir: `++`, `+=` işleçleri, "
          "`#` yorumları, `endif`/`endfor` gibi açık blok sonları ve çift tırnaklı kaçış dizgeleri."),
    pitfalls=("İndisler 1'den başlar; `a(1)` ilk elemandır.",
              "Betik dosyası bir fonksiyon tanımıyla başlıyorsa fonksiyon dosyası sayılır; başına `1;` koy.",
              "MATLAB'daki bazı yeni dizge fonksiyonları (`string`, `split`) Octave'da yoktur ya da farklıdır."),
    run_cmd="octave-cli main.m", toolchain="GNU Octave (octave-cli)", comment="%", index_base=1,
    snippets={
        "hello": r'''printf("Merhaba, nexus!\n");''',
        "fibonacci": r'''f = zeros(1, 10);
f(2) = 1;
for k = 3:10
  f(k) = f(k - 1) + f(k - 2);
endfor
printf("%s\n", strjoin(arrayfun(@num2str, f, "UniformOutput", false), " "));''',
        "factorial": r'''printf("10! = %d\n", factorial(10));''',
        "primes": r'''printf("%s\n", num2str(primes(30)));''',
        "fizzbuzz": r'''for i = 1:15
  if mod(i, 15) == 0
    printf("FizzBuzz\n");
  elseif mod(i, 3) == 0
    printf("Fizz\n");
  elseif mod(i, 5) == 0
    printf("Buzz\n");
  else
    printf("%d\n", i);
  endif
endfor''',
        "reverse": r'''printf("%s\n", fliplr("nexus"));''',
        "sort": r'''printf("%s\n", strjoin(arrayfun(@num2str, sort([5 3 8 1 9 2]), "UniformOutput", false), " "));''',
        "wordcount": r'''words = strsplit("elma armut elma kiraz armut elma", " ");
[keys, ~, idx] = unique(words);
counts = accumarray(idx(:), 1);
for k = 1:numel(keys)
  printf("%s: %d\n", keys{k}, counts(k));
endfor''',
        "class": r'''p = struct("name", "Ada", "score", 36);
printf("%s: %d puan\n", p.name, p.score);''',
        "file": r'''fid = fopen("nexus_demo.txt", "w");
fprintf(fid, "nexus\n");
fclose(fid);
printf("%s\n", strtrim(fileread("nexus_demo.txt")));''',
        "error": r'''try
  n = str2double("abc");
  if isnan(n)
    error("gecersiz sayi");
  endif
catch
  printf("Hata bulundu\n");
end_try_catch''',
        "gcd": r'''printf("gcd(48, 18) = %d\n", gcd(48, 18));''',
        "binsearch": r'''a = [1 3 5 7 9 11];
target = 7;
low = 1;
high = numel(a);
found = -1;
while low <= high
  mid = floor((low + high) / 2);
  if a(mid) == target
    found = mid;
    break;
  elseif a(mid) < target
    low = mid + 1;
  else
    high = mid - 1;
  endif
endwhile
printf("Bulundu: indeks %d\n", found);''',
        "palindrome": r'''word = "kayak";
if strcmp(word, fliplr(word))
  printf("%s bir palindrom\n", word);
else
  printf("%s bir palindrom degil\n", word);
endif''',
    },
    notes={"primes": "num2str bir satır vektörü sayıları iki boşlukla ayırabilir; tek boşluk için strjoin kullan.",
           "class": "Kısa olsun diye struct kullanıldı; Octave classdef'i de destekler."},
    params=(
        "for i = @A@:@B@\n  printf(\"%d\\n\", i);\nendfor",
        "printf(\"%d\\n\", sum(@A@:@B@));",
        "for i = @A@:@B@\n  if @COND@\n    printf(\"%d\\n\", i);\n  endif\nendfor",
        "total = 0;\nfor i = @A@:@B@\n  if @COND@\n    total += i;\n  endif\nendfor\nprintf(\"%d\\n\", total);",
        "mod(i, @K@) == 0", "mod(i, @K@) != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "% ya da # satır yorumu\n%{\nblok yorum\n%}",
        "degisken": "count = 0;\ncount += 1;",
        "fonksiyon": "function y = square(x)\n  y = x .^ 2;\nendfunction",
        "kosul": "if x > 0\n  disp(\"pozitif\");\nelse\n  disp(\"pozitif degil\");\nendif",
        "dongu_for": "for i = 1:10\n  disp(i);\nendfor",
        "dongu_while": "while n > 0\n  n--;\nendwhile",
        "liste": "v = [1 2 3];\nv(end + 1) = 4;",
        "sozluk": "ages = struct();\nages.Ada = 36;",
        "hata": "try\n  risky();\ncatch err\n  disp(err.message);\nend_try_catch",
        "import": "pkg load statistics",
        "lambda": "square = @(x) x .^ 2;",
    },
    keywords="function endfunction if elseif else endif for endfor while endwhile try catch end_try_catch "
             "switch break",
    builtins="printf disp fprintf sprintf zeros numel sum mod floor sort unique strsplit strjoin num2str "
             "fliplr arrayfun",
    signatures=("endfor", "endif", "endwhile", "printf(\"", "end_try_catch", "endfunction"),
)

WOLFRAM = ek(
    "wolfram", "Wolfram Language", ("wolfram", "wolfram language", "wolfram dili", "mathematica",
                                    "mathematica dili", "wolframscript"),
    year=1988, creator="Stephen Wolfram (Wolfram Research)",
    paradigm="sembolik, fonksiyonel, kural tabanlı (örüntü eşleme ve yeniden yazma)",
    typing="dinamik; her şey bir sembolik ifadedir",
    execution="yorumlanır (Wolfram Engine / Mathematica çekirdeği)",
    memory="otomatik",
    used_for="sembolik matematik, bilimsel hesap, veri analizi, görselleştirme, Wolfram|Alpha",
    tooling="Mathematica not defterleri, wolframscript, Wolfram Engine, Wolfram Cloud",
    ext=".wl", version="Wolfram Language 14",
    card=("Wolfram dili, Mathematica'nın arkasındaki sembolik programlama dilidir: her şey `f[x, y]` biçiminde bir "
          "ifadedir ve programlar bu ifadeleri kurallarla yeniden yazarak çalışır. Türev, integral, denklem "
          "çözme gibi sembolik matematiğin yanı sıra binlerce yerleşik fonksiyonla veri, görüntü, coğrafya ve "
          "makine öğrenmesi işleri tek satırda yapılır. Wolfram|Alpha bu dil üzerine kuruludur."),
    pitfalls=("Fonksiyon çağrısı köşeli parantezle yapılır: `Sin[x]`; normal parantez yalnızca gruplamadır.",
              "Yerleşik adlar büyük harfle başlar; kendi adlarını küçük harfle başlatırsan çakışma olmaz.",
              "Listeler 1'den başlar: `list[[1]]` ilk elemandır; `;` çıktıyı bastırır."),
    run_cmd="wolframscript -file main.wl", toolchain="Wolfram Engine + wolframscript", comment="(*",
    index_base=1,
    snippets={
        "hello": r'''Print["Merhaba, nexus!"]''',
        "fibonacci": r'''Print[StringRiffle[Fibonacci[Range[0, 9]], " "]]''',
        "factorial": r'''Print["10! = ", 10!]''',
        "primes": r'''Print[StringRiffle[Select[Range[2, 30], PrimeQ], " "]]''',
        "fizzbuzz": r'''Do[
  Print[Which[
    Mod[i, 15] == 0, "FizzBuzz",
    Mod[i, 3] == 0, "Fizz",
    Mod[i, 5] == 0, "Buzz",
    True, i]],
  {i, 1, 15}]''',
        "reverse": r'''Print[StringReverse["nexus"]]''',
        "sort": r'''Print[StringRiffle[Sort[{5, 3, 8, 1, 9, 2}], " "]]''',
        "wordcount": r'''counts = Counts[StringSplit["elma armut elma kiraz armut elma"]];
Scan[Print[#, ": ", counts[#]] &, Sort[Keys[counts]]]''',
        "class": r'''describe[player_Association] := player["name"] <> ": " <> ToString[player["score"]] <> " puan"
Print[describe[<|"name" -> "Ada", "score" -> 36|>]]''',
        "file": r'''Export["nexus_demo.txt", "nexus", "Text"];
Print[StringTrim[Import["nexus_demo.txt", "Text"]]]''',
        "error": r'''n = Quiet[ToExpression["abc"]];
If[NumberQ[n], Print[n], Print["Hata bulundu"]]''',
        "gcd": r'''Print["gcd(48, 18) = ", GCD[48, 18]]''',
        "binsearch": r'''binarySearch[list_, target_] := Module[{low = 1, high = Length[list], mid},
  While[low <= high,
    mid = Floor[(low + high)/2];
    Which[
      list[[mid]] == target, Return[mid, Module],
      list[[mid]] < target, low = mid + 1,
      True, high = mid - 1]];
  -1]
Print["Bulundu: indeks ", binarySearch[{1, 3, 5, 7, 9, 11}, 7]]''',
        "palindrome": r'''word = "kayak";
If[word == StringReverse[word],
  Print[word, " bir palindrom"],
  Print[word, " bir palindrom degil"]]''',
    },
    notes={"class": "Wolfram'da sınıf yoktur; ilişkilendirme (Association) ve örüntülü fonksiyon kullanılır.",
           "error": "Wolfram'da geçersiz sayı istisna değil sembolik ifade üretir; NumberQ ile denetlenir."},
    params=(
        "Do[Print[i], {i, @A@, @B@}]",
        "Print[Total[Range[@A@, @B@]]]",
        "Do[If[@COND@, Print[i]], {i, @A@, @B@}]",
        "Print[Total[Select[Range[@A@, @B@], Function[i, @COND@]]]]",
        "Mod[i, @K@] == 0", "Mod[i, @K@] != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "(* yorum *)",
        "degisken": "count = 0;\ncount++;",
        "fonksiyon": "square[x_] := x^2",
        "kosul": "If[x > 0, Print[\"pozitif\"], Print[\"pozitif degil\"]]",
        "dongu_for": "Do[Print[i], {i, 1, 10}]",
        "dongu_while": "While[n > 0, n--]",
        "liste": "items = {1, 2, 3};\nAppendTo[items, 4];",
        "sozluk": "ages = <|\"Ada\" -> 36|>;\nages[\"Ada\"]",
        "hata": "Check[risky[], Print[\"hata\"]]",
        "import": "Needs[\"ComputationalGeometry`\"]",
        "lambda": "Map[#^2 &, {1, 2, 3}]",
    },
    keywords="Module Block With If Which Do While For Table Function Return Switch Needs",
    builtins="Print Range Select Sort Map Apply Total Length StringRiffle StringReverse StringSplit Counts "
             "Keys PrimeQ Fibonacci Mod GCD",
    signatures=("Print[", "Range[", " &, ", "Module[{", "StringRiffle["),
)

STATA = ek(
    "stata", "Stata", ("stata", "stata dili", "stata do file", "do file"),
    year=1985, creator="William Gould ve Sean Becketti (StataCorp)",
    paradigm="komut tabanlı istatistik dili + Mata (matris dili)",
    typing="veri değişkenleri sayısal/metin; yerel makrolar metindir",
    execution="yorumlanır (do-dosyaları); Mata derlenir",
    memory="otomatik (bellekte tek bir veri kümesi)",
    used_for="ekonometri, epidemiyoloji, sosyal bilim ve sağlık araştırmaları, anket analizi",
    tooling="Stata IDE ve Do-file Editor, `ssc install` paketleri, Mata",
    ext=".do", version="Stata 18",
    card=("Stata, ekonomi, sağlık ve sosyal bilimlerde çok kullanılan ticari bir istatistik paketidir; işler "
          "`regress y x`, `summarize`, `tabulate` gibi komutlarla yapılır ve do-dosyalarına kaydedilerek "
          "tekrarlanabilir analizler kurulur. Bellekte tek bir veri kümesi tutar; döngüler ve değişkenler "
          "yerel makrolarla (`local`, backtick-apostrof alıntısı) yazılır. Ağır matris işleri için Mata dili vardır."),
    pitfalls=("Yerel makro `local x 5` ile tanımlanır ve backtick + apostrofla (`x' ) okunur.",
              "`display` ifadeyi hesaplar ve yazar; metin + sayı için `display \"a = \" a`.",
              "Uzun komutları bölmek için `///` ya da `#delimit ;` kullanılır."),
    run_cmd="stata -b do main.do", toolchain="Stata (StataCorp)", comment="//", index_base=1,
    snippets={
        "hello": r'''display "Merhaba, nexus!"''',
        "fibonacci": r'''local a = 0
local b = 1
local out "`a'"
forvalues i = 2/10 {
    local t = `a' + `b'
    local a = `b'
    local b = `t'
    local out "`out' `a'"
}
display "`out'"''',
        "factorial": r'''display "10! = " exp(lnfactorial(10))''',
        "primes": r'''local out ""
forvalues n = 2/30 {
    local prime = 1
    forvalues i = 2/`=`n' - 1' {
        if mod(`n', `i') == 0 local prime = 0
    }
    if `prime' local out "`out' `n'"
}
display trim("`out'")''',
        "fizzbuzz": r'''forvalues i = 1/15 {
    if mod(`i', 15) == 0 display "FizzBuzz"
    else if mod(`i', 3) == 0 display "Fizz"
    else if mod(`i', 5) == 0 display "Buzz"
    else display `i'
}''',
        "reverse": r'''display strreverse("nexus")''',
        "sort": r'''clear
input x
5
3
8
1
9
2
end
sort x
local out ""
forvalues i = 1/`=_N' {
    local out "`out' `=x[`i']'"
}
display trim("`out'")''',
        "wordcount": r'''clear
local text "elma armut elma kiraz armut elma"
local n : word count `text'
set obs `n'
generate str10 word = ""
forvalues i = 1/`n' {
    replace word = "`: word `i' of `text''" in `i'
}
contract word
sort word
forvalues i = 1/`=_N' {
    display word[`i'] ": " _freq[`i']
}''',
        "class": r'''// Stata'da sınıf yoktur; program (komut) ve yerel makrolar kullanılır.
program define describe_player
    args name score
    display "`name': `score' puan"
end
describe_player Ada 36''',
        "file": r'''file open fh using "nexus_demo.txt", write replace
file write fh "nexus" _n
file close fh
file open fh using "nexus_demo.txt", read
file read fh line
file close fh
display "`line'"''',
        "error": r'''capture confirm number abc
if _rc display "Hata bulundu"''',
        "gcd": r'''local a = 48
local b = 18
while `b' != 0 {
    local t = `b'
    local b = mod(`a', `b')
    local a = `t'
}
display "gcd(48, 18) = `a'"''',
        "binsearch": r'''matrix A = (1, 3, 5, 7, 9, 11)
local target = 7
local low = 1
local high = colsof(A)
local found = -1
while `low' <= `high' & `found' == -1 {
    local mid = floor((`low' + `high') / 2)
    if A[1, `mid'] == `target' local found = `mid'
    else if A[1, `mid'] < `target' local low = `mid' + 1
    else local high = `mid' - 1
}
display "Bulundu: indeks `found'"''',
        "palindrome": r'''local word "kayak"
if "`word'" == strreverse("`word'") display "`word' bir palindrom"
else display "`word' bir palindrom degil"''',
    },
    notes={"error": "Stata'da istisna yerine dönüş kodu (_rc) vardır; `capture` hatayı yakalar.",
           "factorial": "lnfactorial çok büyük sayılarda da çalışır; exp() ile geri döndürülür."},
    params=(
        "forvalues i = @A@/@B@ {\n    display `i'\n}",
        "local total = 0\nforvalues i = @A@/@B@ {\n    local total = `total' + `i'\n}\ndisplay `total'",
        "forvalues i = @A@/@B@ {\n    if @COND@ display `i'\n}",
        "local total = 0\nforvalues i = @A@/@B@ {\n    if @COND@ local total = `total' + `i'\n}\ndisplay `total'",
        "mod(`i', @K@) == 0", "mod(`i', @K@) != 0", "@X@ & @Y@"),
    syntax={
        "yorum": "// satır yorumu\n* satır başı yorumu\n/* blok yorum */",
        "degisken": "local count = 0\ngenerate double price = 0",
        "fonksiyon": "program define square\n    display `1' * `1'\nend",
        "kosul": "if `x' > 0 display \"pozitif\"\nelse display \"pozitif degil\"",
        "dongu_for": "forvalues i = 1/10 {\n    display `i'\n}",
        "dongu_while": "while `n' > 0 {\n    local n = `n' - 1\n}",
        "liste": "local items 1 2 3\nforeach x of local items {\n    display `x'\n}",
        "hata": "capture risky_command\nif _rc display \"hata: \" _rc",
        "import": "use \"veri.dta\", clear",
    },
    keywords="local global forvalues foreach while if else program define end capture quietly replace "
             "generate display",
    builtins="summarize regress tabulate describe sort contract mod floor strreverse trim word matrix file "
             "clear input",
    signatures=("display \"", "forvalues ", "`i'", "local ", "_rc"),
)

SAS = ek(
    "sas", "SAS", ("sas dili", "sas programlama", "sas base", "sas programming"), ("sas",),
    year=1976, creator="Anthony Barr, James Goodnight, John Sall ve Jane Helwig (SAS Institute)",
    paradigm="veri adımı (DATA step) + yordam (PROC) tabanlı; makro dili",
    typing="iki tip: sayısal ve karakter",
    execution="yorumlanır/derlenir (DATA adımı her gözlem için çalışan bir döngüdür)",
    memory="otomatik (veri kümeleri diskte)",
    used_for="kurumsal istatistik ve raporlama, ilaç ve klinik araştırmalar, bankacılık ve risk analizi",
    tooling="SAS Studio, SAS Enterprise Guide, SAS Viya, SAS OnDemand for Academics",
    ext=".sas", version="SAS 9.4 / Viya",
    card=("SAS, 1970'lerde tarım istatistikleri için başlayan ve bugün ilaç, sağlık ve finans sektöründe standart "
          "olan ticari bir analiz sistemidir. Programlar iki tür adımdan oluşur: veriyi satır satır işleyen DATA "
          "adımları ve analiz yapan PROC (yordam) adımları (`proc means`, `proc freq`, `proc reg`). Makro dili "
          "ile tekrarlayan kod üretilir; klinik deney raporlarında yasal düzenleyicilerin kabul ettiği bir araçtır."),
    pitfalls=("Her ifade `;` ile biter; unutulan noktalı virgül sonraki satırı da bozar.",
              "DATA adımı veri okumazsa bir kez çalışır; `put` çıktısı log'a gider (`file print;` ile çıktıya).",
              "Karakter değişkenlerinin uzunluğu ilk atamada belirlenir; sonra kesilebilir, `length` ile önceden bildir."),
    run_cmd="sas main.sas", toolchain="SAS (SAS Institute)", comment="/*", index_base=1,
    snippets={
        "hello": r'''data _null_;
    put "Merhaba, nexus!";
run;''',
        "fibonacci": r'''data _null_;
    length out $ 60;
    a = 0; b = 1; out = "0";
    do i = 2 to 10;
        t = a + b; a = b; b = t;
        out = catx(" ", out, a);
    end;
    put out;
run;''',
        "factorial": r'''data _null_;
    f = fact(10);
    put "10! = " f;
run;''',
        "primes": r'''data _null_;
    length out $ 80;
    do n = 2 to 30;
        prime = 1;
        do i = 2 to n - 1 while (prime);
            if mod(n, i) = 0 then prime = 0;
        end;
        if prime then out = catx(" ", out, n);
    end;
    put out;
run;''',
        "fizzbuzz": r'''data _null_;
    do i = 1 to 15;
        if mod(i, 15) = 0 then put "FizzBuzz";
        else if mod(i, 3) = 0 then put "Fizz";
        else if mod(i, 5) = 0 then put "Buzz";
        else put i;
    end;
run;''',
        "reverse": r'''data _null_;
    r = reverse("nexus");
    put r;
run;''',
        "sort": r'''data _null_;
    array a{6} (5 3 8 1 9 2);
    length out $ 40;
    call sortn(of a{*});
    do i = 1 to 6;
        out = catx(" ", out, a{i});
    end;
    put out;
run;''',
        "wordcount": r'''data words;
    length word $ 10;
    text = "elma armut elma kiraz armut elma";
    do i = 1 to countw(text);
        word = scan(text, i);
        output;
    end;
    keep word;
run;

proc freq data=words noprint;
    tables word / out=counts;
run;

data _null_;
    set counts;
    put word +(-1) ": " count;
run;''',
        "class": r'''/* SAS'ta sınıf yoktur; kayıt bir DATA adımı gözlemidir. */
data _null_;
    length name $ 10;
    name = "Ada";
    score = 36;
    put name +(-1) ": " score "puan";
run;''',
        "file": r'''data _null_;
    file "nexus_demo.txt";
    put "nexus";
run;

data _null_;
    infile "nexus_demo.txt";
    input line $;
    put line;
run;''',
        "error": r'''data _null_;
    n = input("abc", ?? best12.);
    if missing(n) then put "Hata bulundu";
run;''',
        "gcd": r'''data _null_;
    g = gcd(48, 18);
    put "gcd(48, 18) = " g;
run;''',
        "binsearch": r'''data _null_;
    array a{6} (1 3 5 7 9 11);
    target = 7; low = 1; high = 6; found = -1;
    do while (low <= high and found = -1);
        mid = floor((low + high) / 2);
        if a{mid} = target then found = mid;
        else if a{mid} < target then low = mid + 1;
        else high = mid - 1;
    end;
    put "Bulundu: indeks " found;
run;''',
        "palindrome": r'''data _null_;
    length word $ 10;
    word = "kayak";
    if word = reverse(trim(word)) then put word "bir palindrom";
    else put word "bir palindrom degil";
run;''',
    },
    notes={"hello": "`put` çıktısı SAS log'una yazılır; rapora yazmak için DATA adımına `file print;` ekle.",
           "error": "SAS'ta istisna yoktur; geçersiz dönüşüm eksik değer (.) üretir ve `??` uyarıyı susturur."},
    params=(
        "data _null_;\n    do i = @A@ to @B@;\n        put i;\n    end;\nrun;",
        "data _null_;\n    total = 0;\n    do i = @A@ to @B@;\n        total + i;\n    end;\n    put total;\nrun;",
        "data _null_;\n    do i = @A@ to @B@;\n        if @COND@ then put i;\n    end;\nrun;",
        "data _null_;\n    total = 0;\n    do i = @A@ to @B@;\n        if @COND@ then total + i;\n    end;\n"
        "    put total;\nrun;",
        "mod(i, @K@) = 0", "mod(i, @K@) ne 0", "@X@ and @Y@"),
    syntax={
        "yorum": "/* blok yorum */\n* ifade yorumu;",
        "degisken": "count = 0;\nlength name $ 20;\nname = \"Ada\";",
        "fonksiyon": "%macro square(x);\n    %eval(&x * &x)\n%mend;",
        "kosul": "if x > 0 then put \"pozitif\";\nelse put \"pozitif degil\";",
        "dongu_for": "do i = 1 to 10;\n    put i;\nend;",
        "dongu_while": "do while (n > 0);\n    n = n - 1;\nend;",
        "liste": "array items{3} (1 2 3);",
        "metin": "s = upcase(substr(name, 1, 3));",
        "import": "proc import datafile=\"veri.csv\" out=veri dbms=csv replace;\nrun;",
    },
    keywords="data run proc set if then else do end to while array length input put output keep",
    builtins="mod floor catx scan countw reverse fact gcd sum mean substr upcase missing",
    signatures=("data _null_;", "run;", "proc ", "put \"", "end;"),
)

JLANG = ek(
    "jlang", "J", ("j dili", "j programlama", "j language", "jsoftware"), ("j",),
    fence="j", year=1990, creator="Kenneth E. Iverson ve Roger Hui",
    paradigm="dizi programlama (APL ailesi), örtük (tacit) programlama",
    typing="dinamik; çok boyutlu diziler",
    execution="yorumlanır",
    memory="otomatik (referans sayımı)",
    used_for="finans ve istatistik hesapları, matematiksel deneyler, veri analizi",
    tooling="jconsole, JQt IDE, J addons (pacman)",
    ext=".ijs", version="J9",
    card=("J, APL'nin yaratıcısı Kenneth Iverson'un, APL'nin özel sembollerini ASCII karakterlerle değiştirerek "
          "tasarladığı bir dizi programlama dilidir. İşlemler (fiiller) bütün dizilere döngüsüz uygulanır: `+/` "
          "toplamı, `i.10` 0..9 dizisini verir. Fiiller birleştirilerek değişken adı kullanmadan 'örtük' "
          "programlar yazılır; çok kısa ama yoğun bir yazımı vardır."),
    pitfalls=("İfadeler sağdan sola değerlendirilir; işleç önceliği yoktur: `2*3+4` 14'tür.",
              "Negatif sayılar alt çizgiyle yazılır: `_5`; `-5` ise 5'in eksisi (fiil uygulaması) demektir.",
              "Aynı simge tekli ve ikili kullanımda farklı anlam taşır (`-` tekli: eksi, ikili: çıkarma)."),
    run_cmd="jconsole main.ijs", toolchain="J (jsoftware.com)", comment="NB.",
    snippets={
        "hello": r'''echo 'Merhaba, nexus!'
exit 0''',
        "fibonacci": r'''fib =: 3 : '{."1 (}. , +/)^:(i.y) 0 1'
echo ": fib 10
exit 0''',
        "factorial": r'''echo '10! = ', ": ! 10
exit 0''',
        "primes": r'''echo ": p: i. _1 p: 31
exit 0''',
        "fizzbuzz": r'''fz =: 3 : 0
  if. 0 = 15 | y do. 'FizzBuzz'
  elseif. 0 = 3 | y do. 'Fizz'
  elseif. 0 = 5 | y do. 'Buzz'
  else. ": y
  end.
)
echo@fz"0 >: i. 15
exit 0''',
        "reverse": r'''echo |. 'nexus'
exit 0''',
        "sort": r'''echo ": /:~ 5 3 8 1 9 2
exit 0''',
        "wordcount": r'''words =: ;: 'elma armut elma kiraz armut elma'
keys =: /:~ ~. words
counts =: +/"1 keys =/ words
echo@(3 : '(>{.y), '': '', ": >{:y')"1 keys ,. <"0 counts
exit 0''',
        "class": r"""coclass 'Player'
create =: 3 : 0
  'name score' =: y
)
describe =: 3 : 'name , '': '' , (": score) , '' puan'''
cocurrent 'base'
p =: ('Ada' ; 36) conew 'Player'
echo describe__p ''
exit 0""",
        "file": r'''('nexus', LF) fwrite 'nexus_demo.txt'
echo }: fread 'nexus_demo.txt'
exit 0''',
        "error": r'''r =: 3 : 0
  try. 1 + ". 'abc'
  catch. echo 'Hata bulundu'
  end.
)
r ''
exit 0''',
        "gcd": r'''echo 'gcd(48, 18) = ', ": 48 +. 18
exit 0''',
        "binsearch": r'''a =: 1 3 5 7 9 11
echo 'Bulundu: indeks ', ": a I. 7
exit 0''',
        "palindrome": r'''w =: 'kayak'
echo w , (w -: |. w) {:: ' bir palindrom degil' ; ' bir palindrom'
exit 0''',
    },
    notes={"binsearch": "J'nin `I.` fiili sıralı dizide ikili arama yaparak araya ekleme konumunu verir.",
           "error": "`\". 'abc'` tanımsız bir ad hatası üretir; `try. catch. end.` yalnızca açık tanımlarda kullanılır."},
    params=(
        "echo\"0 (@A@ + i. >: @B@ - @A@)\nexit 0",
        "echo +/ @A@ + i. >: @B@ - @A@\nexit 0",
        "v =: @A@ + i. >: @B@ - @A@\necho\"0 (@COND@) # v\nexit 0",
        "v =: @A@ + i. >: @B@ - @A@\necho +/ (@COND@) # v\nexit 0",
        "0 = @K@ | v", "0 ~: @K@ | v", "(@X@) *. (@Y@)"),
    syntax={
        "yorum": "NB. satır yorumu",
        "degisken": "count =: 0\nname =: 'Ada'",
        "fonksiyon": "square =: *:\ncube =: 3 : 'y ^ 3'",
        "kosul": "sign =: 3 : 0\n  if. y > 0 do. 'pozitif' else. 'pozitif degil' end.\n)",
        "dongu_for": "for_i. i. 10 do. echo i end.",
        "dongu_while": "while. y > 0 do. y =. y - 1 end.",
        "liste": "items =: 1 2 3\nitems =: items , 4",
        "metin": "s =: toupper 'nexus'",
        "lambda": "double =: +:",
    },
    keywords="if. do. else. elseif. end. for_i. while. try. catch. return. NB. =: =.",
    builtins="echo exit fread fwrite conew coclass cocurrent toupper tolower smoutput load require dltb",
    signatures=("echo ", "exit 0", "=: 3 : ", "NB. ", "i. "),
)

QKDB = ek(
    "qkdb", "q / kdb+", ("q dili", "kdb", "kdb+", "kdb plus", "q kdb", "kx q"), ("q",),
    fence="q", year=2003, creator="Arthur Whitney (Kx Systems)",
    paradigm="dizi programlama (APL/K ailesi), fonksiyonel; sütunlu veritabanı sorguları (q-sql)",
    typing="dinamik, güçlü; atom, liste, sözlük ve tablo tipleri",
    execution="yorumlanır (kdb+ çekirdeği, çok hızlı sütunlu bellek içi veritabanı)",
    memory="referans sayımı",
    used_for="yüksek frekanslı finansal işlem verisi, zaman serisi analizi, gerçek zamanlı tick veritabanları",
    tooling="q yorumlayıcısı, kdb+ veritabanı, KX Developer / KX Dashboards",
    ext=".q", version="kdb+ 4.x",
    card=("q, Arthur Whitney'nin K dili üzerine kurduğu, kdb+ sütunlu zaman serisi veritabanının sorgu ve programlama "
          "dilidir. Dizi tabanlıdır (`til 10`, `sum`, `where`), sağdan sola değerlendirilir ve SQL'e benzeyen "
          "`select ... from ... where ...` sorgularını dilin içinde barındırır. Bankalar ve borsalar milyarlarca "
          "satırlık tick verisini q ile milisaniyeler içinde sorgular."),
    pitfalls=("İfadeler sağdan sola değerlendirilir; işleç önceliği yoktur: `2*3+4` 14'tür.",
              "Bölme `%` ile yapılır (`/` bir zarf/adverbtir); tam sayı bölme `div`'dir.",
              "Dizgeler karakter listesidir; sembol (`` `abc ``) ve dizge (\"abc\") farklı tiplerdir."),
    run_cmd="q main.q", toolchain="kdb+ / q (KX)", comment="/",
    snippets={
        "hello": r'''-1 "Merhaba, nexus!";
exit 0''',
        "fibonacci": r'''fib: 10#{x,sum -2#x}/[8;0 1]
-1 " " sv string fib;
exit 0''',
        "factorial": r'''-1 "10! = ",string prd 1+til 10;
exit 0''',
        "primes": r'''isPrime: {$[x<2;0b;all 0<x mod 2_til 1+floor sqrt x]}
-1 " " sv string n where isPrime each n: 2+til 29;
exit 0''',
        "fizzbuzz": r'''fz: {$[0=x mod 15;"FizzBuzz";0=x mod 3;"Fizz";0=x mod 5;"Buzz";string x]}
-1 fz each 1+til 15;
exit 0''',
        "reverse": r'''-1 reverse "nexus";
exit 0''',
        "sort": r'''-1 " " sv string asc 5 3 8 1 9 2;
exit 0''',
        "wordcount": r'''counts: count each group `$" " vs "elma armut elma kiraz armut elma"
{-1 (string x),": ",string counts x} each asc key counts;
exit 0''',
        "class": r'''/ q'da sınıf yoktur; sözlük (dictionary) kayıt gibi kullanılır.
p: `name`score!(`Ada;36)
-1 (string p`name),": ",(string p`score)," puan";
exit 0''',
        "file": r'''`:nexus_demo.txt 0: enlist "nexus";
-1 first read0 `:nexus_demo.txt;
exit 0''',
        "error": r'''r: @[{n:"J"$x; if[null n; '"gecersiz"]; n};"abc";{-1 "Hata bulundu"}];
exit 0''',
        "gcd": r'''gcd: {$[y=0;x;.z.s[y;x mod y]]}
-1 "gcd(48, 18) = ",string gcd[48;18];
exit 0''',
        "binsearch": r'''a: 1 3 5 7 9 11
-1 "Bulundu: indeks ",string a bin 7;
exit 0''',
        "palindrome": r'''w: "kayak"
-1 w,$[w~reverse w;" bir palindrom";" bir palindrom degil"];
exit 0''',
    },
    notes={"binsearch": "q'nun `bin` işleci sıralı listede ikili arama yapar.",
           "error": "`@[f;arg;hata_fn]` korumalı çağrıdır (try/catch); `'` sinyal (hata) fırlatır."},
    params=(
        "-1 string @A@+til 1+@B@-@A@;\nexit 0",
        "-1 string sum @A@+til 1+@B@-@A@;\nexit 0",
        "i: @A@+til 1+@B@-@A@\n-1 string i where @COND@;\nexit 0",
        "i: @A@+til 1+@B@-@A@\n-1 string sum i where @COND@;\nexit 0",
        "0=i mod @K@", "0<>i mod @K@", "(@X@)&(@Y@)"),
    syntax={
        "yorum": "/ satır yorumu",
        "degisken": "count: 0\nname: \"Ada\"",
        "fonksiyon": "square: {x*x}",
        "kosul": "$[x>0;\"pozitif\";\"pozitif degil\"]",
        "dongu_for": "{-1 string x} each til 10;",
        "dongu_while": "while[n>0; n-:1]",
        "liste": "items: 1 2 3\nitems,: 4",
        "sozluk": "ages: `Ada`Can!36 20\nages`Ada",
        "hata": "@[risky;arg;{-1 \"hata: \",x}]",
        "import": "\\l util.q",
        "lambda": "{x*2} each 1 2 3",
    },
    keywords="select from where by update delete exec if do while each over scan",
    builtins="til sum prd count asc desc reverse string where group key value enlist first last read0",
    signatures=("-1 ", "exit 0", "til ", " each ", "$[", "sv string"),
)

CHAPEL = ek(
    "chapel", "Chapel", ("chapel lang", "chapel dili", "cray chapel"), ("chapel",),
    year=2009, creator="Cray Inc. (HPE) ekibi — Brad Chamberlain ve arkadaşları",
    paradigm="paralel programlama; prosedürel + nesne yönelimli; görev ve veri paralelliği",
    typing="statik, güçlü, tür çıkarımlı",
    execution="derlenir (C ya da LLVM üzerinden yerel kod), kümelerde çok düğümlü çalışır",
    memory="çoğunlukla otomatik (kapsam tabanlı); sınıflar için sahiplik yönetimi",
    used_for="süper bilgisayarlar, HPC, büyük ölçekli bilimsel benzetimler, paralel veri işleme",
    tooling="chpl derleyicisi, Mason (paket yöneticisi), chplcheck",
    ext=".chpl", version="Chapel 2.x",
    card=("Chapel, Cray'in DARPA desteğiyle geliştirdiği ve süper bilgisayarlarda paralel programlamayı "
          "kolaylaştırmayı amaçlayan bir dildir. `forall` ile veri paralelliği, `begin`/`cobegin` ile görev "
          "paralelliği ve `on` ile verinin hangi düğümde olacağı yazılır; tek kod dizüstünden binlerce düğümlü "
          "kümeye kadar ölçeklenir. Sözdizimi Python ve C'den tanıdık gelecek kadar sadedir."),
    pitfalls=("Aralıklar iki ucu da içerir: `1..10`; `0..<n` yarı açık aralıktır.",
              "Diziler tanım kümesine (domain) bağlıdır; boyutunu değiştirmek için domain'i değiştir.",
              "`forall` döngüsünün yineleme sırası garanti değildir; sıralı çıktı için `for` kullan."),
    run_cmd="chpl main.chpl -o main && ./main", toolchain="Chapel derleyicisi (chpl)", comment="//",
    snippets={
        "hello": r'''writeln("Merhaba, nexus!");''',
        "fibonacci": r'''var a = 0, b = 1;
var parts: [0..<10] string;
for i in 0..<10 {
  parts[i] = a: string;
  (a, b) = (b, a + b);
}
writeln(" ".join(parts));''',
        "factorial": r'''proc factorial(n: int): int {
  return if n <= 1 then 1 else n * factorial(n - 1);
}
writeln("10! = ", factorial(10));''',
        "primes": r'''proc isPrime(n: int): bool {
  if n < 2 then return false;
  var i = 2;
  while i * i <= n {
    if n % i == 0 then return false;
    i += 1;
  }
  return true;
}
var first = true;
for n in 2..30 {
  if isPrime(n) {
    if !first then write(" ");
    write(n);
    first = false;
  }
}
writeln();''',
        "fizzbuzz": r'''for i in 1..15 {
  if i % 15 == 0 then writeln("FizzBuzz");
  else if i % 3 == 0 then writeln("Fizz");
  else if i % 5 == 0 then writeln("Buzz");
  else writeln(i);
}''',
        "reverse": r'''var s = "nexus", r = "";
for c in s do r = c + r;
writeln(r);''',
        "sort": r'''use Sort;
var a = [5, 3, 8, 1, 9, 2];
sort(a);
for i in a.domain {
  if i > 0 then write(" ");
  write(a[i]);
}
writeln();''',
        "wordcount": r'''use Map, Sort;
var counts = new map(string, int);
for w in "elma armut elma kiraz armut elma".split(" ") do
  counts[w] += 1;
var keys = counts.keysToArray();
sort(keys);
for k in keys do writeln(k, ": ", counts[k]);''',
        "class": r'''record Player {
  var name: string;
  var score: int;
  proc describe(): string {
    return name + ": " + score: string + " puan";
  }
}
writeln(new Player("Ada", 36).describe());''',
        "file": r'''use IO;
var w = openWriter("nexus_demo.txt");
w.writeln("nexus");
w.close();
var r = openReader("nexus_demo.txt");
writeln(r.readLine(stripNewline=true));
r.close();''',
        "error": r'''try {
  var n = "abc": int;
  writeln(n);
} catch {
  writeln("Hata bulundu");
}''',
        "gcd": r'''proc gcd(a: int, b: int): int {
  return if b == 0 then a else gcd(b, a % b);
}
writeln("gcd(48, 18) = ", gcd(48, 18));''',
        "binsearch": r'''proc binarySearch(a: [] int, target: int): int {
  var low = a.domain.low, high = a.domain.high;
  while low <= high {
    const mid = (low + high) / 2;
    if a[mid] == target then return mid;
    else if a[mid] < target then low = mid + 1;
    else high = mid - 1;
  }
  return -1;
}
writeln("Bulundu: indeks ", binarySearch([1, 3, 5, 7, 9, 11], 7));''',
        "palindrome": r'''var word = "kayak", r = "";
for c in word do r = c + r;
if word == r then writeln(word, " bir palindrom");
else writeln(word, " bir palindrom degil");''',
    },
    params=(
        "for i in @A@..@B@ do writeln(i);",
        "writeln(+ reduce (@A@..@B@));",
        "for i in @A@..@B@ {\n  if @COND@ then writeln(i);\n}",
        "var total = 0;\nfor i in @A@..@B@ {\n  if @COND@ then total += i;\n}\nwriteln(total);",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "var count = 0;\nvar name: string = \"Ada\";",
        "sabit": "const MaxSize = 100;\nconfig const n = 10;",
        "fonksiyon": "proc square(x: int): int {\n  return x * x;\n}",
        "kosul": "if x > 0 then writeln(\"pozitif\");\nelse writeln(\"pozitif degil\");",
        "dongu_for": "for i in 1..10 do writeln(i);\nforall i in 1..10 do work(i);   // paralel",
        "dongu_while": "while n > 0 do n -= 1;",
        "liste": "var items = [1, 2, 3];",
        "sozluk": "use Map;\nvar ages = new map(string, int);\nages[\"Ada\"] = 36;",
        "sinif": "class Point {\n  var x, y: real;\n}",
        "hata": "try {\n  risky();\n} catch e {\n  writeln(e.message());\n}",
        "import": "use IO, Time;",
    },
    keywords="var const config proc record class forall coforall begin cobegin sync on use if then else",
    builtins="writeln write reduce domain sort map openReader openWriter here Locales numLocales zip list",
    signatures=("writeln(", "proc ", "forall ", " then ", "..<", ": string"),
)

CUDA = ek(
    "cuda", "CUDA C++", ("cuda", "cuda c", "cuda c++", "nvidia cuda", "cuda dili", "nvcc"),
    fence="cuda", year=2007, creator="NVIDIA (Ian Buck ve ekibi)",
    paradigm="GPU üzerinde veri paralel programlama; C++ uzantısı (çekirdekler, iş parçacığı blokları)",
    typing="statik (C++)",
    execution="nvcc ile derlenir: ana bilgisayar kodu CPU'da, çekirdekler (kernel) NVIDIA GPU'da",
    memory="elle (cudaMalloc/cudaFree) ya da birleşik bellek (cudaMallocManaged)",
    used_for="derin öğrenme (PyTorch/TensorFlow arka uçları), bilimsel hesap, görüntü işleme, kripto",
    tooling="CUDA Toolkit (nvcc), Nsight, cuBLAS, cuDNN, Thrust",
    ext=".cu", version="CUDA 12",
    card=("CUDA, NVIDIA ekran kartlarında genel amaçlı hesap yapmak için C++'a eklenen bir programlama modelidir. "
          "`__global__` ile işaretlenen çekirdek fonksiyonları binlerce iş parçacığında aynı anda çalışır ve "
          "`kernel<<<bloklar, iş_parçacıkları>>>(...)` ile başlatılır. Derin öğrenme devriminin donanım tarafı "
          "CUDA üzerine kuruludur; cuBLAS ve cuDNN gibi kütüphaneler bunun üstündedir."),
    pitfalls=("Çekirdek çağrısı eşzamansızdır; sonucu okumadan önce `cudaDeviceSynchronize()` çağır.",
              "GPU belleği ile CPU belleği ayrıdır: `cudaMemcpy` ile kopyala ya da `cudaMallocManaged` kullan.",
              "Her iş parçacığı kendi indeksini `blockIdx.x * blockDim.x + threadIdx.x` ile hesaplar; dizinin dışına taşmamayı denetle.",
              "Çekirdek içinden `printf` çalışır ama çıktı sırası garanti değildir."),
    run_cmd="nvcc main.cu -o main && ./main", toolchain="CUDA Toolkit (nvcc) + NVIDIA GPU", comment="//",
    snippets={
        "hello": r'''#include <cstdio>

__global__ void hello() {
    printf("Merhaba, nexus!\n");
}

int main() {
    hello<<<1, 1>>>();
    cudaDeviceSynchronize();
    return 0;
}''',
        "fibonacci": r'''#include <cstdio>

int main() {
    long long a = 0, b = 1;
    for (int i = 0; i < 10; i++) {
        printf(i ? " %lld" : "%lld", a);
        long long t = a + b;
        a = b;
        b = t;
    }
    printf("\n");
    return 0;
}''',
        "factorial": r'''#include <cstdio>

__host__ __device__ long long factorial(int n) {
    long long r = 1;
    for (int i = 2; i <= n; i++) r *= i;
    return r;
}

int main() {
    printf("10! = %lld\n", factorial(10));
    return 0;
}''',
        "primes": r'''#include <cstdio>

__global__ void sieve(int *isPrime, int n) {
    int x = blockIdx.x * blockDim.x + threadIdx.x;
    if (x > n) return;
    int p = x >= 2;
    for (int i = 2; i * i <= x; i++)
        if (x % i == 0) { p = 0; break; }
    isPrime[x] = p;
}

int main() {
    const int n = 30;
    int *flags;
    cudaMallocManaged(&flags, (n + 1) * sizeof(int));
    sieve<<<1, 32>>>(flags, n);
    cudaDeviceSynchronize();
    bool first = true;
    for (int i = 2; i <= n; i++)
        if (flags[i]) { printf(first ? "%d" : " %d", i); first = false; }
    printf("\n");
    cudaFree(flags);
    return 0;
}''',
        "fizzbuzz": r'''#include <cstdio>

int main() {
    for (int i = 1; i <= 15; i++) {
        if (i % 15 == 0) printf("FizzBuzz\n");
        else if (i % 3 == 0) printf("Fizz\n");
        else if (i % 5 == 0) printf("Buzz\n");
        else printf("%d\n", i);
    }
    return 0;
}''',
        "reverse": r'''#include <cstdio>
#include <cstring>

__global__ void reverseKernel(const char *in, char *out, int n) {
    int i = threadIdx.x;
    if (i < n) out[n - 1 - i] = in[i];
}

int main() {
    const char *text = "nexus";
    int n = strlen(text);
    char *in, *out;
    cudaMallocManaged(&in, n + 1);
    cudaMallocManaged(&out, n + 1);
    strcpy(in, text);
    reverseKernel<<<1, n>>>(in, out, n);
    cudaDeviceSynchronize();
    out[n] = '\0';
    printf("%s\n", out);
    cudaFree(in);
    cudaFree(out);
    return 0;
}''',
        "sort": r'''#include <cstdio>
#include <thrust/device_vector.h>
#include <thrust/sort.h>

int main() {
    int h[] = {5, 3, 8, 1, 9, 2};
    thrust::device_vector<int> d(h, h + 6);
    thrust::sort(d.begin(), d.end());
    for (int i = 0; i < 6; i++) printf(i ? " %d" : "%d", (int)d[i]);
    printf("\n");
    return 0;
}''',
        "wordcount": r'''#include <iostream>
#include <map>
#include <sstream>
#include <string>

int main() {
    std::istringstream in("elma armut elma kiraz armut elma");
    std::map<std::string, int> counts;
    std::string w;
    while (in >> w) counts[w]++;
    for (const auto &kv : counts) std::cout << kv.first << ": " << kv.second << "\n";
    return 0;
}''',
        "class": r'''#include <cstdio>

struct Player {
    const char *name;
    int score;
    __host__ __device__ void describe() const { printf("%s: %d puan\n", name, score); }
};

int main() {
    Player p{"Ada", 36};
    p.describe();
    return 0;
}''',
        "file": r'''#include <fstream>
#include <iostream>
#include <string>

int main() {
    std::ofstream("nexus_demo.txt") << "nexus\n";
    std::ifstream in("nexus_demo.txt");
    std::string line;
    std::getline(in, line);
    std::cout << line << "\n";
    return 0;
}''',
        "error": r'''#include <cstdio>

int main() {
    int *p;
    cudaError_t err = cudaMalloc(&p, (size_t)1 << 62);
    if (err != cudaSuccess) {
        printf("Hata bulundu\n");
        return 0;
    }
    cudaFree(p);
    return 0;
}''',
        "gcd": r'''#include <cstdio>

__host__ __device__ int gcd(int a, int b) {
    while (b != 0) {
        int t = a % b;
        a = b;
        b = t;
    }
    return a;
}

int main() {
    printf("gcd(48, 18) = %d\n", gcd(48, 18));
    return 0;
}''',
        "binsearch": r'''#include <cstdio>

int binarySearch(const int *a, int n, int target) {
    int low = 0, high = n - 1;
    while (low <= high) {
        int mid = (low + high) / 2;
        if (a[mid] == target) return mid;
        if (a[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return -1;
}

int main() {
    int a[] = {1, 3, 5, 7, 9, 11};
    printf("Bulundu: indeks %d\n", binarySearch(a, 6, 7));
    return 0;
}''',
        "palindrome": r'''#include <cstdio>
#include <cstring>

int main() {
    const char *w = "kayak";
    int n = strlen(w);
    bool ok = true;
    for (int i = 0; i < n / 2; i++)
        if (w[i] != w[n - 1 - i]) ok = false;
    printf(ok ? "%s bir palindrom\n" : "%s bir palindrom degil\n", w);
    return 0;
}''',
    },
    notes={"error": "CUDA API çağrıları istisna atmaz; dönen cudaError_t denetlenir (burada aşırı büyük bellek isteği).",
           "fizzbuzz": "Küçük sıralı işler GPU'ya gönderilmez; ana bilgisayar (CPU) kodu da CUDA programının parçasıdır."},
    params=(
        "#include <cstdio>\n\nint main() {\n    for (int i = @A@; i <= @B@; i++) printf(\"%d\\n\", i);\n    return 0;\n}",
        "#include <cstdio>\n\nint main() {\n    long long total = 0;\n    for (int i = @A@; i <= @B@; i++) total += i;\n"
        "    printf(\"%lld\\n\", total);\n    return 0;\n}",
        "#include <cstdio>\n\nint main() {\n    for (int i = @A@; i <= @B@; i++)\n        if (@COND@) printf(\"%d\\n\", i);\n"
        "    return 0;\n}",
        "#include <cstdio>\n\nint main() {\n    long long total = 0;\n    for (int i = @A@; i <= @B@; i++)\n"
        "        if (@COND@) total += i;\n    printf(\"%lld\\n\", total);\n    return 0;\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "int count = 0;\nfloat *d_data;",
        "sabit": "__constant__ float coeffs[16];",
        "fonksiyon": "__global__ void add(const float *a, const float *b, float *c, int n) {\n"
                     "    int i = blockIdx.x * blockDim.x + threadIdx.x;\n    if (i < n) c[i] = a[i] + b[i];\n}",
        "kosul": "if (i < n) {\n    c[i] = a[i] + b[i];\n}",
        "dongu_for": "for (int i = 0; i < n; i++) sum += a[i];",
        "liste": "float *d;\ncudaMallocManaged(&d, n * sizeof(float));",
        "hata": "cudaError_t err = cudaGetLastError();\nif (err != cudaSuccess) printf(\"%s\\n\", cudaGetErrorString(err));",
        "import": "#include <cuda_runtime.h>",
        "lambda": "auto square = [] __device__ (float x) { return x * x; };",
    },
    keywords="__global__ __device__ __host__ __shared__ __constant__ __syncthreads int float void struct "
             "return if for",
    builtins="cudaMalloc cudaMallocManaged cudaMemcpy cudaFree cudaDeviceSynchronize cudaGetLastError "
             "threadIdx blockIdx blockDim gridDim printf atomicAdd",
    signatures=("__global__ ", "<<<", ">>>(", "cudaDeviceSynchronize", "threadIdx.x", "cudaMalloc"),
)

HARBOUR = ek(
    "harbour", "Harbour", ("harbour", "harbour dili", "clipper", "ca clipper", "xbase", "xharbour"),
    year=1999, creator="Antonio Linares ve Harbour topluluğu (Clipper uyumlu açık kaynak derleyici)",
    paradigm="prosedürel + nesne yönelimli; xBase ailesi (dBase/Clipper), veritabanı odaklı",
    typing="dinamik",
    execution="C'ye çevrilip yerel koda derlenir (hbmk2) ya da .hrb olarak yorumlanır",
    memory="çöp toplayıcı",
    used_for="eski Clipper/dBase iş uygulamalarının taşınması, DBF tabanlı muhasebe ve stok yazılımları",
    tooling="hbmk2 (derleme), hbrun (betik çalıştırma), HMG / FiveWin arayüz kütüphaneleri",
    ext=".prg", version="Harbour 3.x",
    card=("Harbour, 1980-90'ların popüler iş uygulaması dili CA-Clipper'ın açık kaynaklı ve çok platformlu "
          "devamıdır. xBase ailesindendir: DBF veritabanı dosyalarıyla doğrudan çalışan komutlar (`USE`, `SKIP`, "
          "`REPLACE`), `?` ile ekrana yazma ve kod blokları (`{|x| x * 2}`) sunar. Türkiye'de de eski muhasebe ve "
          "stok programlarının birçoğu Clipper ile yazılmıştı; Harbour bu kodu günümüze taşır."),
    pitfalls=("Diziler 1'den başlar: `a[1]` ilk elemandır.",
              "Atama `:=` ile yapılır; `=` hem atama hem karşılaştırma olabilir, karışıklığı önlemek için `==` ve `:=` kullan.",
              "`?` yeni satıra geçip yazar, `??` satır sonu eklemeden yazar."),
    run_cmd="hbmk2 main.prg && ./main", toolchain="Harbour (hbmk2)", comment="//", index_base=1,
    filename="main.prg",
    snippets={
        "hello": r'''PROCEDURE Main()
   OutStd("Merhaba, nexus!" + hb_eol())
RETURN''',
        "fibonacci": r'''PROCEDURE Main()
   LOCAL a := 0, b := 1, t, i, cOut := ""
   FOR i := 1 TO 10
      cOut += iif(i > 1, " ", "") + hb_ntos(a)
      t := a + b
      a := b
      b := t
   NEXT
   OutStd(cOut + hb_eol())
RETURN''',
        "factorial": r'''FUNCTION Factorial(n)
RETURN iif(n <= 1, 1, n * Factorial(n - 1))

PROCEDURE Main()
   OutStd("10! = " + hb_ntos(Factorial(10)) + hb_eol())
RETURN''',
        "primes": r'''FUNCTION IsPrime(n)
   LOCAL i
   IF n < 2
      RETURN .F.
   ENDIF
   FOR i := 2 TO Int(Sqrt(n))
      IF n % i == 0
         RETURN .F.
      ENDIF
   NEXT
RETURN .T.

PROCEDURE Main()
   LOCAL n, cOut := ""
   FOR n := 2 TO 30
      IF IsPrime(n)
         cOut += iif(Empty(cOut), "", " ") + hb_ntos(n)
      ENDIF
   NEXT
   OutStd(cOut + hb_eol())
RETURN''',
        "fizzbuzz": r'''PROCEDURE Main()
   LOCAL i
   FOR i := 1 TO 15
      DO CASE
      CASE i % 15 == 0
         OutStd("FizzBuzz" + hb_eol())
      CASE i % 3 == 0
         OutStd("Fizz" + hb_eol())
      CASE i % 5 == 0
         OutStd("Buzz" + hb_eol())
      OTHERWISE
         OutStd(hb_ntos(i) + hb_eol())
      ENDCASE
   NEXT
RETURN''',
        "reverse": r'''PROCEDURE Main()
   LOCAL s := "nexus", r := "", i
   FOR i := Len(s) TO 1 STEP -1
      r += SubStr(s, i, 1)
   NEXT
   OutStd(r + hb_eol())
RETURN''',
        "sort": r'''PROCEDURE Main()
   LOCAL a := {5, 3, 8, 1, 9, 2}, cOut := "", x
   ASort(a)
   FOR EACH x IN a
      cOut += iif(Empty(cOut), "", " ") + hb_ntos(x)
   NEXT
   OutStd(cOut + hb_eol())
RETURN''',
        "wordcount": r'''PROCEDURE Main()
   LOCAL hCounts := { => }, cWord, aKeys
   FOR EACH cWord IN hb_ATokens("elma armut elma kiraz armut elma", " ")
      IF cWord $ hCounts
         hCounts[cWord]++
      ELSE
         hCounts[cWord] := 1
      ENDIF
   NEXT
   aKeys := ASort(hb_HKeys(hCounts))
   FOR EACH cWord IN aKeys
      OutStd(cWord + ": " + hb_ntos(hCounts[cWord]) + hb_eol())
   NEXT
RETURN''',
        "class": r'''#include "hbclass.ch"

CREATE CLASS Player
   VAR cName
   VAR nScore
   METHOD New(cName, nScore)
   METHOD Describe()
ENDCLASS

METHOD New(cName, nScore) CLASS Player
   ::cName := cName
   ::nScore := nScore
RETURN Self

METHOD Describe() CLASS Player
RETURN ::cName + ": " + hb_ntos(::nScore) + " puan"

PROCEDURE Main()
   OutStd(Player():New("Ada", 36):Describe() + hb_eol())
RETURN''',
        "file": r'''PROCEDURE Main()
   hb_MemoWrit("nexus_demo.txt", "nexus" + hb_eol())
   OutStd(AllTrim(StrTran(hb_MemoRead("nexus_demo.txt"), hb_eol(), "")) + hb_eol())
RETURN''',
        "error": r'''PROCEDURE Main()
   LOCAL oErr
   BEGIN SEQUENCE WITH {|e| Break(e) }
      OutStd(1 + "abc" + hb_eol())
   RECOVER USING oErr
      OutStd("Hata bulundu" + hb_eol())
   END SEQUENCE
RETURN''',
        "gcd": r'''FUNCTION Gcd(a, b)
   LOCAL t
   DO WHILE b != 0
      t := b
      b := a % b
      a := t
   ENDDO
RETURN a

PROCEDURE Main()
   OutStd("gcd(48, 18) = " + hb_ntos(Gcd(48, 18)) + hb_eol())
RETURN''',
        "binsearch": r'''FUNCTION BinarySearch(a, nTarget)
   LOCAL nLow := 1, nHigh := Len(a), nMid
   DO WHILE nLow <= nHigh
      nMid := Int((nLow + nHigh) / 2)
      IF a[nMid] == nTarget
         RETURN nMid
      ELSEIF a[nMid] < nTarget
         nLow := nMid + 1
      ELSE
         nHigh := nMid - 1
      ENDIF
   ENDDO
RETURN -1

PROCEDURE Main()
   OutStd("Bulundu: indeks " + hb_ntos(BinarySearch({1, 3, 5, 7, 9, 11}, 7)) + hb_eol())
RETURN''',
        "palindrome": r'''PROCEDURE Main()
   LOCAL w := "kayak", r := "", i
   FOR i := Len(w) TO 1 STEP -1
      r += SubStr(w, i, 1)
   NEXT
   IF w == r
      OutStd(w + " bir palindrom" + hb_eol())
   ELSE
      OutStd(w + " bir palindrom degil" + hb_eol())
   ENDIF
RETURN''',
    },
    notes={"hello": "`? \"metin\"` de yazar ama önce yeni satıra geçer; temiz çıktı için OutStd + hb_eol() kullanıldı."},
    params=(
        "PROCEDURE Main()\n   LOCAL i\n   FOR i := @A@ TO @B@\n      OutStd(hb_ntos(i) + hb_eol())\n   NEXT\nRETURN",
        "PROCEDURE Main()\n   LOCAL i, nTotal := 0\n   FOR i := @A@ TO @B@\n      nTotal += i\n   NEXT\n"
        "   OutStd(hb_ntos(nTotal) + hb_eol())\nRETURN",
        "PROCEDURE Main()\n   LOCAL i\n   FOR i := @A@ TO @B@\n      IF @COND@\n         OutStd(hb_ntos(i) + hb_eol())\n      ENDIF\n"
        "   NEXT\nRETURN",
        "PROCEDURE Main()\n   LOCAL i, nTotal := 0\n   FOR i := @A@ TO @B@\n      IF @COND@\n         nTotal += i\n"
        "      ENDIF\n   NEXT\n   OutStd(hb_ntos(nTotal) + hb_eol())\nRETURN",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ .AND. @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */\n* satır başı yorumu",
        "degisken": "LOCAL nCount := 0\nLOCAL cName := \"Ada\"",
        "sabit": "#define MAX_SIZE 100",
        "fonksiyon": "FUNCTION Square(x)\nRETURN x * x",
        "kosul": "IF x > 0\n   ? \"pozitif\"\nELSE\n   ? \"pozitif degil\"\nENDIF",
        "dongu_for": "FOR i := 1 TO 10\n   ? i\nNEXT",
        "dongu_while": "DO WHILE n > 0\n   n--\nENDDO",
        "liste": "LOCAL aItems := {1, 2, 3}\nAAdd(aItems, 4)",
        "sozluk": "LOCAL hAges := { \"Ada\" => 36 }",
        "sinif": "CREATE CLASS Point\n   VAR nX\n   VAR nY\nENDCLASS",
        "hata": "BEGIN SEQUENCE WITH {|e| Break(e) }\n   Risky()\nRECOVER USING oErr\n   ? oErr:Description\nEND SEQUENCE",
        "import": "#include \"hbclass.ch\"",
        "lambda": "bSquare := {|x| x * x }\n? Eval(bSquare, 4)",
    },
    keywords="PROCEDURE FUNCTION LOCAL STATIC RETURN IF ELSEIF ELSE ENDIF FOR NEXT DO WHILE ENDDO CASE "
             "ENDCASE CLASS METHOD",
    builtins="hb_ntos Len SubStr AllTrim ASort AAdd Int Sqrt Empty Eval hb_ATokens hb_HKeys hb_MemoRead "
             "hb_MemoWrit",
    signatures=("PROCEDURE Main()", "LOCAL ", "hb_ntos(", "ENDIF", "\nRETURN"),
)

PACKS = table(MATLAB, OCTAVE, WOLFRAM, STATA, SAS, JLANG, QKDB, CHAPEL, CUDA, HARBOUR)
