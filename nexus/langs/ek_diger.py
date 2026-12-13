"""Ek diller — diğerleri: Prolog, Pony, Modula-2, Io, PostScript, Brainfuck, PL/pgSQL, Simula, ActionScript,
Small Basic."""

from __future__ import annotations

from ._ek import ek, table


def _ind(s: str, n: int) -> str:
    pad = " " * n
    return "\n".join((pad + ln) if ln else "" for ln in s.split("\n"))


def _pl(body: str, defs: str = "") -> str:
    """SWI-Prolog betiği: main/0 çalışır, sonra program biter."""
    out = ":- initialization(main, main).\n\n"
    if defs:
        out += defs + "\n\n"
    return out + "main :-\n" + _ind(body, 4) + "."


def _pony(body: str, members: str = "", uses: str = "") -> str:
    out = (uses + "\n\n") if uses else ""
    out += "actor Main\n"
    if members:
        out += _ind(members, 2) + "\n\n"
    return out + "  new create(env: Env) =>\n" + _ind(body, 4)


def _m2(body: str, decls: str = "", procs: str = "", imports: str = "WriteString, WriteInt, WriteLn",
        extra: str = "") -> str:
    head = "MODULE main;\n\nFROM InOut IMPORT " + imports + ";" + (("\n" + extra) if extra else "")
    parts = [head]
    if procs:
        parts.append(procs)
    main = ("VAR\n" + _ind(decls, 2) + "\n") if decls else ""
    parts.append(main + "BEGIN\n" + _ind(body, 2) + "\nEND main.")
    return "\n\n".join(parts)


def _pg(sig: str, returns: str, body: str, call: str, declare: str = "") -> str:
    out = "CREATE OR REPLACE FUNCTION " + sig + " RETURNS " + returns + " AS $$\n"
    if declare:
        out += "DECLARE\n" + _ind(declare, 4) + "\n"
    return out + "BEGIN\n" + _ind(body, 4) + "\nEND;\n$$ LANGUAGE plpgsql;\n\n" + call


def _as3(body: str, members: str = "", imports: str = "") -> str:
    out = "package {\n    import flash.display.Sprite;\n"
    if imports:
        out += _ind(imports, 4) + "\n"
    out += "\n    public class Main extends Sprite {\n"
    if members:
        out += _ind(members, 8) + "\n\n"
    return out + "        public function Main() {\n" + _ind(body, 12) + "\n        }\n    }\n}"


PROLOG = ek(
    "prolog", "Prolog", ("prolog", "swi prolog", "swipl", "gnu prolog", "prolog dili", "mantik programlama"),
    year=1972, creator="Alain Colmerauer ve Philippe Roussel (Marsilya), Robert Kowalski",
    paradigm="mantık programlama: olgular, kurallar ve sorgular; birleştirme (unification) ve geri izleme",
    typing="dinamik (terimler: atom, sayı, değişken, bileşik terim)",
    execution="yorumlayıcı / WAM sanal makinesi (SWI-Prolog, GNU Prolog, SICStus)",
    memory="otomatik (çöp toplayıcı)",
    used_for="yapay zekâ ve uzman sistemler, doğal dil işleme, kısıt çözme, kural motorları, eğitim",
    tooling="SWI-Prolog (swipl), GNU Prolog, SICStus, Scryer Prolog, SWISH (web)",
    ext=".pl", version="ISO Prolog / SWI-Prolog 9",
    card=("Prolog, 'ne' istendiğini tarif ettiğiniz, 'nasıl' bulunacağına motorun karar verdiği bir mantık "
          "programlama dilidir. Program olgulardan (`baba(ali, ayse).`) ve kurallardan (`dede(X, Z) :- baba(X, Y), "
          "baba(Y, Z).`) oluşur; sorgu sorulduğunda motor birleştirme ve geri izleme (backtracking) ile tüm "
          "çözümleri arar. Büyük harfle başlayan adlar değişkendir, küçük harfle başlayanlar atomdur. Uzman "
          "sistemlerde, dil işlemede ve kısıt çözmede hâlâ kullanılır."),
    pitfalls=("Aritmetik `=` ile değil `is` ile yapılır: `X = 1 + 2` X'i `1+2` terimine bağlar, `X is 1 + 2` ise 3 yapar.",
              "Değişkenler bir kez bağlanır; döngü yerine özyineleme, `between/3`, `forall/2` ve `findall/3` kullanılır.",
              "Kural sırası önemlidir; sol özyineleme sonsuz döngüye girebilir, gereksiz geri izlemeyi `!` (kesme) ile durdur.",
              "SWI-Prolog'da \"...\" bir dizgedir (string), '...' bir atomdur; ikisi birbirine eşit değildir."),
    run_cmd="swipl main.pl", toolchain="SWI-Prolog", comment="%",
    snippets={
        "hello": _pl('format("Merhaba, nexus!~n")'),
        "fibonacci": _pl("fibs(10, 0, 1, L),\natomic_list_concat(L, ' ', S),\nformat(\"~w~n\", [S])",
                         "fibs(0, _, _, []) :- !.\nfibs(N, A, B, [A|T]) :-\n    N1 is N - 1,\n    C is A + B,\n"
                         "    fibs(N1, B, C, T)."),
        "factorial": _pl("factorial(10, F),\nformat(\"10! = ~w~n\", [F])",
                         "factorial(0, 1) :- !.\nfactorial(N, F) :-\n    N1 is N - 1,\n    factorial(N1, F1),\n"
                         "    F is N * F1."),
        "primes": _pl("findall(N, (between(2, 30, N), prime(N)), Ps),\natomic_list_concat(Ps, ' ', S),\n"
                      "format(\"~w~n\", [S])",
                      "prime(N) :-\n    N > 1,\n    \\+ (between(2, N, D), D * D =< N, N mod D =:= 0)."),
        "fizzbuzz": _pl("forall(between(1, 15, N), (fizz(N, S), format(\"~w~n\", [S])))",
                        "fizz(N, 'FizzBuzz') :- N mod 15 =:= 0, !.\nfizz(N, 'Fizz') :- N mod 3 =:= 0, !.\n"
                        "fizz(N, 'Buzz') :- N mod 5 =:= 0, !.\nfizz(N, N)."),
        "reverse": _pl("atom_chars(nexus, Cs),\nreverse(Cs, Rs),\natom_chars(R, Rs),\nformat(\"~w~n\", [R])"),
        "sort": _pl("msort([5, 3, 8, 1, 9, 2], S),\natomic_list_concat(S, ' ', T),\nformat(\"~w~n\", [T])"),
        "wordcount": _pl("split_string(\"elma armut elma kiraz armut elma\", \" \", \"\", Words),\n"
                         "msort(Words, Sorted),\nclumped(Sorted, Counts),\n"
                         "forall(member(W-C, Counts), format(\"~w: ~w~n\", [W, C]))"),
        "class": _pl("describe(ada)",
                     "% Prolog'da sınıf yoktur; nesneler olgularla (facts) temsil edilir.\nplayer(ada, \"Ada\", 36).\n\n"
                     "describe(Id) :-\n    player(Id, Name, Score),\n    format(\"~w: ~w puan~n\", [Name, Score])."),
        "file": _pl("setup_call_cleanup(open('nexus_demo.txt', write, Out),\n"
                    "                   format(Out, \"nexus~n\", []),\n                   close(Out)),\n"
                    "read_file_to_string('nexus_demo.txt', Text, []),\nsplit_string(Text, \"\", \"\\n\", [Line]),\n"
                    "format(\"~w~n\", [Line])"),
        "error": _pl("catch(\n    ( number_codes(N, `abc`), format(\"~w~n\", [N]) ),\n    error(syntax_error(_), _),\n"
                     "    format(\"Hata bulundu~n\")\n)"),
        "gcd": _pl("gcd(48, 18, G),\nformat(\"gcd(48, 18) = ~w~n\", [G])",
                   "gcd(A, 0, A) :- !.\ngcd(A, B, G) :-\n    C is A mod B,\n    gcd(B, C, G)."),
        "binsearch": _pl("Items = [1, 3, 5, 7, 9, 11],\nlength(Items, N),\nHigh is N - 1,\n"
                         "bsearch(Items, 7, 0, High, I),\nformat(\"Bulundu: indeks ~w~n\", [I])",
                         "bsearch(Items, Target, Low, High, Index) :-\n    Low =< High,\n    Mid is (Low + High) // 2,\n"
                         "    nth0(Mid, Items, V),\n    (   V =:= Target -> Index = Mid\n"
                         "    ;   V < Target -> Low1 is Mid + 1, bsearch(Items, Target, Low1, High, Index)\n"
                         "    ;   High1 is Mid - 1, bsearch(Items, Target, Low, High1, Index)\n    )."),
        "palindrome": _pl("W = kayak,\natom_chars(W, Cs),\n(   reverse(Cs, Cs)\n->  format(\"~w bir palindrom~n\", [W])\n"
                          ";   format(\"~w bir palindrom degil~n\", [W])\n)"),
    },
    notes={"hello": "`:- initialization(main, main).` main/0'ı çalıştırıp programı bitirir; etkileşimli kullanımda "
                    "`swipl` içinde `?- [main].` ile yükleyip sorgu sorulur.",
           "wordcount": "clumped/2 sıralı listedeki ardışık eşit öğeleri Öğe-Sayı çiftlerine toplar (SWI-Prolog)."},
    params=(
        _pl("forall(between(@A@, @B@, I), format(\"~w~n\", [I]))"),
        _pl("numlist(@A@, @B@, L),\nsum_list(L, S),\nformat(\"~w~n\", [S])"),
        _pl("forall((between(@A@, @B@, I), @COND@), format(\"~w~n\", [I]))"),
        _pl("findall(I, (between(@A@, @B@, I), @COND@), L),\nsum_list(L, S),\nformat(\"~w~n\", [S])"),
        "I mod @K@ =:= 0", "I mod @K@ =\\= 0", "@X@, @Y@"),
    syntax={
        "yorum": "% satır yorumu\n/* blok yorum */",
        "degisken": "X = 5,\nY is X * 2.",
        "sabit": "max_oyuncu(100).   % olgu, sabit gibi kullanılır",
        "fonksiyon": "kare(X, Y) :- Y is X * X.",
        "kosul": "(   X > 0\n->  writeln(pozitif)\n;   writeln(negatif)\n)",
        "dongu_for": "forall(between(1, 10, I), writeln(I)).",
        "liste": "L = [1, 2, 3],\nlength(L, N),\nnth0(0, L, Ilk).",
        "sozluk": "D = _{ad: \"Ada\", puan: 36},\nget_dict(puan, D, P).",
        "metin": "string_concat(\"Merhaba, \", \"nexus\", S).",
        "hata": "catch(X is 1 / 0, error(E, _), print_message(error, E)).",
        "import": ":- use_module(library(lists)).",
        "giris": "read_term(user_input, T, []).",
    },
    keywords="is mod rem xor div true fail module use_module initialization dynamic discontiguous",
    builtins="format writeln nl findall forall between member append length msort atom_chars sum_list nth0 "
             "assertz atomic_list_concat",
    signatures=(":- initialization(main", ":- use_module(library(", "format(\"~w", "findall(", "=:=",
                "atomic_list_concat("),
)

PONY = ek(
    "pony", "Pony", ("pony lang", "ponylang", "pony dili", "pony programlama dili"), ("pony",),
    year=2015, creator="Sylvan Clebsch ve Pony ekibi",
    paradigm="aktör modeli, nesne yönelimli; yetenek (capability) güvenli tipler",
    typing="statik, güçlü; referans yetenekleri (iso, val, ref, box, trn, tag)",
    execution="ponyc ile LLVM üzerinden yerel koda derlenir",
    memory="aktör başına çöp toplayıcı (ORCA), duraklatmasız",
    used_for="yüksek eşzamanlılıklı sunucular, finansal sistemler, veri akışı işleme",
    tooling="ponyc derleyicisi, corral paket yöneticisi, ponyup",
    ext=".pony", version="Pony 0.58", filename="main.pony",
    card=("Pony, veri yarışı (data race) ve kilitlenme olmadan eşzamanlı program yazmayı derleme anında garanti eden, "
          "aktör modeline dayalı bir dildir. Her değişkenin bir referans yeteneği vardır: `iso` (tek sahip), `val` "
          "(değişmez, paylaşılabilir), `ref` (değişebilir, yerel) gibi; derleyici paylaşılan değişebilir durumu "
          "engeller. Aktörler (`actor`) birbirine asenkron mesaj (`be` davranışları) gönderir. İstisna yoktur; "
          "başarısız olabilen işlemler `?` ile işaretlenir ve `try` içinde çağrılır."),
    pitfalls=("Pony'de operatör önceliği yoktur: `a * b + c` hatadır, `(a * b) + c` yazmalısın.",
              "Başarısız olabilen (partial) fonksiyonlar `?` ile çağrılır ve `try ... end` içinde olmalıdır.",
              "Referans yetenekleri (iso, val, ref) karışınca tip hataları çıkar; `consume` ile sahipliği devret.",
              "Program bir `Main` aktörüyle başlar; `env.out.print` asenkron çalışır."),
    run_cmd="ponyc . -b main && ./main", toolchain="ponyc", comment="//",
    snippets={
        "hello": _pony('env.out.print("Merhaba, nexus!")'),
        "fibonacci": _pony("var a: U64 = 0\nvar b: U64 = 1\nlet parts = Array[U64]\nfor i in Range(0, 10) do\n"
                           "  parts.push(a)\n  (a, b) = (b, a + b)\nend\nenv.out.print(\" \".join(parts.values()))",
                           uses='use "collections"'),
        "factorial": _pony('env.out.print("10! = " + factorial(10).string())',
                           "fun factorial(n: U64): U64 =>\n  if n <= 1 then 1 else n * factorial(n - 1) end"),
        "primes": _pony("let primes = Array[U64]\nfor n in Range[U64](2, 31) do\n  if is_prime(n) then primes.push(n) end\n"
                        "end\nenv.out.print(\" \".join(primes.values()))",
                        "fun is_prime(n: U64): Bool =>\n  if n < 2 then return false end\n  var i: U64 = 2\n"
                        "  while (i * i) <= n do\n    if (n % i) == 0 then return false end\n    i = i + 1\n  end\n  true",
                        'use "collections"'),
        "fizzbuzz": _pony("for i in Range(1, 16) do\n  let s: String =\n    if (i % 15) == 0 then \"FizzBuzz\"\n"
                          "    elseif (i % 3) == 0 then \"Fizz\"\n    elseif (i % 5) == 0 then \"Buzz\"\n"
                          "    else i.string()\n    end\n  env.out.print(s)\nend", uses='use "collections"'),
        "reverse": _pony('env.out.print("nexus".reverse())'),
        "sort": _pony("let a = [as I64: 5; 3; 8; 1; 9; 2]\nlet sorted = Sort[Array[I64], I64](a)\n"
                      "env.out.print(\" \".join(sorted.values()))", uses='use "collections"'),
        "wordcount": _pony("let counts = Map[String, USize]\n"
                           "let words: Array[String] = \"elma armut elma kiraz armut elma\".split(\" \")\n"
                           "for w in words.values() do\n  counts(w) = counts.get_or_else(w, 0) + 1\nend\n"
                           "let keys = Array[String]\nfor k in counts.keys() do keys.push(k) end\n"
                           "for k in Sort[Array[String], String](keys).values() do\n"
                           "  try env.out.print(k + \": \" + counts(k)?.string()) end\nend", uses='use "collections"'),
        "class": r"""class Player
  let name: String
  let score: U32

  new create(name': String, score': U32) =>
    name = name'
    score = score'

  fun describe(): String =>
    name + ": " + score.string() + " puan"

actor Main
  new create(env: Env) =>
    env.out.print(Player("Ada", 36).describe())""",
        "file": _pony("let path = FilePath(FileAuth(env.root), \"nexus_demo.txt\")\nwith file = File(path) do\n"
                      "  file.set_length(0)\n  file.print(\"nexus\")\nend\nwith file = File.open(path) do\n"
                      "  for line in FileLines(file) do\n    env.out.print(consume line)\n  end\nend",
                      uses='use "files"'),
        "error": _pony("try\n  let n = \"abc\".i64()?\n  env.out.print(n.string())\nelse\n"
                       "  env.out.print(\"Hata bulundu\")\nend"),
        "gcd": _pony('env.out.print("gcd(48, 18) = " + gcd(48, 18).string())',
                     "fun gcd(a: U64, b: U64): U64 =>\n  if b == 0 then a else gcd(b, a % b) end"),
        "binsearch": _pony("let items = [as I64: 1; 3; 5; 7; 9; 11]\n"
                           "env.out.print(\"Bulundu: indeks \" + binary_search(items, 7).string())",
                           "fun binary_search(items: Array[I64] box, target: I64): ISize =>\n  var low: ISize = 0\n"
                           "  var high: ISize = items.size().isize() - 1\n  while low <= high do\n"
                           "    let mid = (low + high) / 2\n    let v = try items(mid.usize())? else return -1 end\n"
                           "    if v == target then return mid end\n"
                           "    if v < target then low = mid + 1 else high = mid - 1 end\n  end\n  -1"),
        "palindrome": _pony("let w = \"kayak\"\nlet r: String = w.reverse()\n"
                            "let suffix = if w == r then \" bir palindrom\" else \" bir palindrom degil\" end\n"
                            "env.out.print(w + suffix)"),
    },
    notes={"file": "Dosya erişimi bir yetki nesnesi ister: FileAuth(env.root). Pony'de yan etkili her yetki açıkça "
                   "verilir.",
           "fibonacci": "`(a, b) = (b, a + b)` demet atamasıyla iki değişken aynı anda güncellenir."},
    params=(
        _pony("for i in Range[I64](@A@, @B1@) do\n  env.out.print(i.string())\nend", uses='use "collections"'),
        _pony("var total: I64 = 0\nfor i in Range[I64](@A@, @B1@) do\n  total = total + i\nend\n"
              "env.out.print(total.string())", uses='use "collections"'),
        _pony("for i in Range[I64](@A@, @B1@) do\n  if @COND@ then env.out.print(i.string()) end\nend",
              uses='use "collections"'),
        _pony("var total: I64 = 0\nfor i in Range[I64](@A@, @B1@) do\n  if @COND@ then total = total + i end\nend\n"
              "env.out.print(total.string())", uses='use "collections"'),
        "(i % @K@) == 0", "(i % @K@) != 0", "(@X@) and (@Y@)"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "var count: U32 = 0\nlet name: String = \"Ada\"",
        "sabit": "let max_players: U32 = 100",
        "fonksiyon": "fun square(x: I64): I64 =>\n  x * x",
        "kosul": "if x > 0 then\n  env.out.print(\"pozitif\")\nelse\n  env.out.print(\"negatif\")\nend",
        "dongu_for": "for i in Range(0, 10) do\n  env.out.print(i.string())\nend",
        "dongu_while": "while n > 0 do\n  n = n - 1\nend",
        "liste": "let items = Array[I64]\nitems.push(1)",
        "sozluk": "let ages = Map[String, U32]\nages(\"Ada\") = 36",
        "sinif": "class Point\n  var x: I64 = 0\n  var y: I64 = 0",
        "hata": "try\n  let n = s.i64()?\nelse\n  env.out.print(\"gecersiz\")\nend",
        "import": "use \"collections\"",
        "lambda": "let add = {(a: I64, b: I64): I64 => a + b}",
    },
    keywords="actor class primitive trait interface new fun be let var if then elseif end for while do match try "
             "recover consume iso val ref box",
    builtins="String Array Map Range Sort U32 U64 I64 USize Bool Env FilePath",
    signatures=("actor Main", "new create(env: Env)", "env.out.print(", "use \"collections\"", ".string()",
                "consume "),
)

MODULA2 = ek(
    "modula2", "Modula-2", ("modula 2", "modula2", "modula ii", "gnu modula 2", "modula dili", "gm2"),
    year=1978, creator="Niklaus Wirth (ETH Zürich)",
    paradigm="yapısal, modüler, buyurgan; Pascal'ın ardılı",
    typing="statik, güçlü",
    execution="yerel koda derlenir (GNU Modula-2 / gm2, ADW, XDS)",
    memory="elle (NEW / DISPOSE) ve yığın",
    used_for="sistem programlama, gömülü yazılım, eğitim; Lilith iş istasyonunun işletim sistemi",
    tooling="GNU Modula-2 (gm2, GCC'nin parçası), ADW Modula-2, XDS, Mocka",
    ext=".mod", version="PIM4 / ISO Modula-2 (1996)",
    card=("Modula-2, Pascal'ın yaratıcısı Niklaus Wirth'ün tasarladığı, büyük programları ayrı derlenen modüllere "
          "bölmeyi öne çıkaran bir sistem programlama dilidir. Her modül bir tanım (DEFINITION MODULE) ve bir "
          "gerçekleme (IMPLEMENTATION MODULE) dosyasından oluşur; `FROM InOut IMPORT WriteString;` ile başka "
          "modüllerden ad alınır. Anahtar kelimeler büyük harflidir, her `IF`, `WHILE` ve `FOR` bloğu `END` ile "
          "kapanır. Bugün GCC içindeki GNU Modula-2 (gm2) ile derlenebilir."),
    pitfalls=("Anahtar kelimeler ve tanımlayıcılar büyük/küçük harfe duyarlıdır: `begin` değil `BEGIN` yazılır.",
              "INTEGER ile CARDINAL (işaretsiz) doğrudan karıştırılamaz; VAL(INTEGER, c) ile dönüştür.",
              "`AND` ilişki işleçlerinden önce bağlanır; `(a = 0) AND (b = 0)` gibi koşulları parantezle.",
              "Satır yorumu yoktur; yorumlar `(* ... *)` arasına yazılır ve iç içe olabilir."),
    run_cmd="gm2 main.mod -o main && ./main", toolchain="GNU Modula-2 (gm2)", comment="(*",
    snippets={
        "hello": _m2('WriteString("Merhaba, nexus!");\nWriteLn', imports="WriteString, WriteLn"),
        "fibonacci": _m2("a := 0;\nb := 1;\nFOR i := 0 TO 9 DO\n  IF i > 0 THEN WriteString(\" \") END;\n"
                         "  WriteInt(a, 1);\n  t := a + b;\n  a := b;\n  b := t\nEND;\nWriteLn",
                         "a, b, t, i: INTEGER;"),
        "factorial": _m2("WriteString(\"10! = \");\nWriteInt(Factorial(10), 1);\nWriteLn",
                         procs="PROCEDURE Factorial(n: INTEGER): INTEGER;\nBEGIN\n  IF n <= 1 THEN\n    RETURN 1\n"
                               "  END;\n  RETURN n * Factorial(n - 1)\nEND Factorial;"),
        "primes": _m2("first := TRUE;\nFOR n := 2 TO 30 DO\n  IF IsPrime(n) THEN\n"
                      "    IF NOT first THEN WriteString(\" \") END;\n    WriteInt(n, 1);\n    first := FALSE\n  END\n"
                      "END;\nWriteLn", "n: INTEGER;\nfirst: BOOLEAN;",
                      "PROCEDURE IsPrime(n: INTEGER): BOOLEAN;\nVAR\n  i: INTEGER;\nBEGIN\n  IF n < 2 THEN\n"
                      "    RETURN FALSE\n  END;\n  i := 2;\n  WHILE i * i <= n DO\n    IF n MOD i = 0 THEN\n"
                      "      RETURN FALSE\n    END;\n    INC(i)\n  END;\n  RETURN TRUE\nEND IsPrime;"),
        "fizzbuzz": _m2("FOR i := 1 TO 15 DO\n  IF i MOD 15 = 0 THEN\n    WriteString(\"FizzBuzz\")\n"
                        "  ELSIF i MOD 3 = 0 THEN\n    WriteString(\"Fizz\")\n  ELSIF i MOD 5 = 0 THEN\n"
                        "    WriteString(\"Buzz\")\n  ELSE\n    WriteInt(i, 1)\n  END;\n  WriteLn\nEND",
                        "i: INTEGER;"),
        "reverse": _m2("s := \"nexus\";\nn := 0;\nWHILE (n <= HIGH(s)) AND (s[n] # 0C) DO INC(n) END;\n"
                       "WHILE n > 0 DO\n  DEC(n);\n  Write(s[n])\nEND;\nWriteLn",
                       "s: ARRAY [0..15] OF CHAR;\nn: CARDINAL;", imports="Write, WriteLn"),
        "sort": _m2("a[0] := 5; a[1] := 3; a[2] := 8; a[3] := 1; a[4] := 9; a[5] := 2;\nFOR i := 0 TO 4 DO\n"
                    "  FOR j := 0 TO 4 - i DO\n    IF a[j] > a[j + 1] THEN\n      t := a[j];\n      a[j] := a[j + 1];\n"
                    "      a[j + 1] := t\n    END\n  END\nEND;\nFOR i := 0 TO 5 DO\n"
                    "  IF i > 0 THEN WriteString(\" \") END;\n  WriteInt(a[i], 1)\nEND;\nWriteLn",
                    "a: ARRAY [0..5] OF INTEGER;\ni, j, t: INTEGER;"),
        "class": _m2("p.name := \"Ada\";\np.score := 36;\nDescribe(p)", "p: Player;",
                     "(* Modula-2'de sınıf yoktur; RECORD ve onu alan bir yordam kullanılır. *)\nTYPE\n"
                     "  Player = RECORD\n    name: ARRAY [0..15] OF CHAR;\n    score: INTEGER\n  END;\n\n"
                     "PROCEDURE Describe(p: Player);\nBEGIN\n  WriteString(p.name);\n  WriteString(\": \");\n"
                     "  WriteInt(p.score, 1);\n  WriteString(\" puan\");\n  WriteLn\nEND Describe;"),
        "file": _m2("f := FIO.OpenToWrite(\"nexus_demo.txt\");\nFIO.WriteString(f, \"nexus\");\nFIO.WriteLine(f);\n"
                    "FIO.Close(f);\nf := FIO.OpenToRead(\"nexus_demo.txt\");\nFIO.ReadString(f, line);\nFIO.Close(f);\n"
                    "WriteString(line);\nWriteLn", "f: FIO.File;\nline: ARRAY [0..63] OF CHAR;",
                    imports="WriteString, WriteLn", extra="IMPORT FIO;"),
        "error": _m2("s := \"abc\";\nok := TRUE;\ni := 0;\nWHILE (i <= HIGH(s)) AND (s[i] # 0C) DO\n"
                     "  IF (s[i] < \"0\") OR (s[i] > \"9\") THEN ok := FALSE END;\n  INC(i)\nEND;\nIF NOT ok THEN\n"
                     "  WriteString(\"Hata bulundu\");\n  WriteLn\nEND",
                     "s: ARRAY [0..15] OF CHAR;\ni: CARDINAL;\nok: BOOLEAN;", imports="WriteString, WriteLn"),
        "gcd": _m2("WriteString(\"gcd(48, 18) = \");\nWriteInt(Gcd(48, 18), 1);\nWriteLn",
                   procs="PROCEDURE Gcd(a, b: INTEGER): INTEGER;\nVAR\n  t: INTEGER;\nBEGIN\n  WHILE b # 0 DO\n"
                         "    t := a MOD b;\n    a := b;\n    b := t\n  END;\n  RETURN a\nEND Gcd;"),
        "binsearch": _m2("items[0] := 1; items[1] := 3; items[2] := 5; items[3] := 7; items[4] := 9; items[5] := 11;\n"
                         "low := 0;\nhigh := 5;\nfound := -1;\nWHILE (low <= high) AND (found = -1) DO\n"
                         "  mid := (low + high) DIV 2;\n  IF items[mid] = 7 THEN\n    found := mid\n"
                         "  ELSIF items[mid] < 7 THEN\n    low := mid + 1\n  ELSE\n    high := mid - 1\n  END\nEND;\n"
                         "WriteString(\"Bulundu: indeks \");\nWriteInt(found, 1);\nWriteLn",
                         "items: ARRAY [0..5] OF INTEGER;\nlow, high, mid, found: INTEGER;"),
        "palindrome": _m2("w := \"kayak\";\nn := 0;\nWHILE (n <= HIGH(w)) AND (w[n] # 0C) DO INC(n) END;\nok := TRUE;\n"
                          "FOR i := 0 TO n DIV 2 - 1 DO\n  IF w[i] # w[n - 1 - i] THEN ok := FALSE END\nEND;\n"
                          "WriteString(w);\nIF ok THEN\n  WriteString(\" bir palindrom\")\nELSE\n"
                          "  WriteString(\" bir palindrom degil\")\nEND;\nWriteLn",
                          "w: ARRAY [0..15] OF CHAR;\nn, i: CARDINAL;\nok: BOOLEAN;", imports="WriteString, WriteLn"),
    },
    omits={"wordcount": "Modula-2'de değişken uzunluklu dizge, dizge bölme ve sözlük yoktur; sabit boyutlu dizilerle "
                        "yazılan kelime sayımı çok uzun olur."},
    notes={"file": "FIO, GNU Modula-2'nin dosya modülüdür; ISO Modula-2'de aynı iş SeqFile/TextIO ile yapılır.",
           "error": "PIM Modula-2'de istisna yoktur (ISO sürümü EXCEPT ekler); giriş elle denetlenir."},
    params=(
        _m2("FOR i := @A@ TO @B@ DO\n  WriteInt(i, 1);\n  WriteLn\nEND", "i: INTEGER;", imports="WriteInt, WriteLn"),
        _m2("total := 0;\nFOR i := @A@ TO @B@ DO\n  total := total + i\nEND;\nWriteInt(total, 1);\nWriteLn",
            "i, total: INTEGER;", imports="WriteInt, WriteLn"),
        _m2("FOR i := @A@ TO @B@ DO\n  IF @COND@ THEN\n    WriteInt(i, 1);\n    WriteLn\n  END\nEND", "i: INTEGER;",
            imports="WriteInt, WriteLn"),
        _m2("total := 0;\nFOR i := @A@ TO @B@ DO\n  IF @COND@ THEN\n    total := total + i\n  END\nEND;\n"
            "WriteInt(total, 1);\nWriteLn", "i, total: INTEGER;", imports="WriteInt, WriteLn"),
        "i MOD @K@ = 0", "i MOD @K@ # 0", "(@X@) AND (@Y@)"),
    syntax={
        "yorum": "(* blok yorum; Modula-2'de satır yorumu yoktur *)",
        "degisken": "VAR\n  count: INTEGER;\n  name: ARRAY [0..31] OF CHAR;",
        "sabit": "CONST\n  Max = 100;",
        "fonksiyon": "PROCEDURE Square(x: INTEGER): INTEGER;\nBEGIN\n  RETURN x * x\nEND Square;",
        "kosul": "IF x > 0 THEN\n  WriteString(\"pozitif\")\nELSIF x < 0 THEN\n  WriteString(\"negatif\")\nELSE\n"
                 "  WriteString(\"sifir\")\nEND;",
        "dongu_for": "FOR i := 1 TO 10 DO\n  WriteInt(i, 1)\nEND;",
        "dongu_while": "WHILE n > 0 DO\n  DEC(n)\nEND;",
        "liste": "VAR\n  a: ARRAY [0..9] OF INTEGER;",
        "sinif": "TYPE\n  Point = RECORD\n    x, y: INTEGER\n  END;",
        "import": "FROM InOut IMPORT WriteString, WriteLn;\nIMPORT FIO;",
        "giris": "FROM InOut IMPORT ReadInt;\nReadInt(n);",
    },
    keywords="MODULE BEGIN END PROCEDURE VAR CONST TYPE IF THEN ELSIF ELSE WHILE DO FOR TO BY REPEAT UNTIL RETURN "
             "FROM IMPORT RECORD ARRAY OF DIV MOD",
    builtins="WriteString WriteInt WriteLn WriteCard Write ReadInt INC DEC HIGH ORD CHR ABS CARDINAL INTEGER BOOLEAN",
    signatures=("MODULE main;", "FROM InOut IMPORT", "WriteInt(", "END main.", "ELSIF ", "WriteLn"),
)

IOLANG = ek(
    "iolang", "Io", ("io language", "iolang", "io dili", "io programlama dili"), ("io",),
    year=2002, creator="Steve Dekorte",
    paradigm="saf nesne yönelimli, prototip tabanlı; her şey mesaj gönderimidir",
    typing="dinamik, güçlü",
    execution="küçük, gömülebilir yorumlayıcı (io)",
    memory="otomatik (artımlı çöp toplayıcı)",
    used_for="dil tasarımı öğrenimi, gömülü betik, eşzamanlılık denemeleri (aktörler, korutinler)",
    tooling="io yorumlayıcısı, Eerie paket yöneticisi",
    ext=".io", version="Io 2017",
    card=("Io, Smalltalk, Self, Lisp ve Lua'dan esinlenen, son derece küçük ve tutarlı bir prototip tabanlı dildir. "
          "Sınıf yoktur: yeni nesne var olanı klonlayarak (`Object clone`) oluşturulur ve davranış yuvalara (slot) "
          "eklenir. Sözdiziminde anahtar kelime de neredeyse yoktur; `if`, `for`, `while` bile birer mesajdır ve "
          "`alıcı mesaj(argümanlar)` biçiminde yazılır. Aktörler ve korutinlerle eşzamanlılık dilin içindedir."),
    pitfalls=("`:=` yeni yuva (slot) oluşturur, `=` var olanı günceller; yanlış olanı kullanmak hata verir.",
              "Mesajlar soldan sağa zincirlenir: `list size - 1` önce size mesajını gönderir.",
              "Sayılar ondalıklıdır (double); tam sayı bölmesi için `floor` kullan.",
              "`if` bir mesajdır: `if(koşul, doğruysa, yanlışsa)` biçiminde yazılır."),
    run_cmd="io main.io", toolchain="Io yorumlayıcısı", comment="//",
    snippets={
        "hello": '"Merhaba, nexus!" println',
        "fibonacci": r"""a := 0
b := 1
parts := list()
10 repeat(
    parts append(a asString)
    t := a + b
    a = b
    b = t
)
parts join(" ") println""",
        "factorial": r"""factorial := method(n, if(n <= 1, 1, n * factorial(n - 1)))
("10! = " .. factorial(10) asString) println""",
        "primes": r"""isPrime := method(n,
    if(n < 2, return false)
    i := 2
    while(i * i <= n,
        if(n % i == 0, return false)
        i = i + 1
    )
    true
)

primes := list()
for(n, 2, 30, if(isPrime(n), primes append(n asString)))
primes join(" ") println""",
        "fizzbuzz": r"""for(i, 1, 15,
    if(i % 15 == 0, "FizzBuzz" println,
        if(i % 3 == 0, "Fizz" println,
            if(i % 5 == 0, "Buzz" println, i println))))""",
        "reverse": '"nexus" asMutable reverseInPlace println',
        "sort": 'list(5, 3, 8, 1, 9, 2) sort map(v, v asString) join(" ") println',
        "wordcount": r"""counts := Map clone
"elma armut elma kiraz armut elma" split(" ") foreach(w,
    counts atPut(w, if(counts hasKey(w), counts at(w) + 1, 1))
)
counts keys sort foreach(k,
    (k .. ": " .. counts at(k) asString) println
)""",
        "class": r"""Player := Object clone do(
    newSlot("name")
    newSlot("score", 0)
    describe := method(name .. ": " .. score asString .. " puan")
)

Player clone setName("Ada") setScore(36) describe println""",
        "file": r"""File with("nexus_demo.txt") setContents("nexus")
File with("nexus_demo.txt") contents println""",
        "error": r"""e := try(
    n := "abc" asNumber
    if(n isNan, Exception raise("abc bir sayi degil"))
    n println
)
e catch(Exception,
    "Hata bulundu" println
)""",
        "gcd": r"""gcd := method(a, b, if(b == 0, a, gcd(b, a % b)))
("gcd(48, 18) = " .. gcd(48, 18) asString) println""",
        "binsearch": r"""binarySearch := method(items, target,
    low := 0
    high := items size - 1
    while(low <= high,
        mid := ((low + high) / 2) floor
        v := items at(mid)
        if(v == target, return mid)
        if(v < target, low = mid + 1, high = mid - 1)
    )
    -1
)

("Bulundu: indeks " .. binarySearch(list(1, 3, 5, 7, 9, 11), 7) asString) println""",
        "palindrome": r"""w := "kayak"
r := w asMutable reverseInPlace asSymbol
if(w == r,
    (w .. " bir palindrom") println,
    (w .. " bir palindrom degil") println
)""",
    },
    notes={"class": "Io'da sınıf yoktur: Player bir prototiptir, `clone` ile yeni nesneler türetilir. newSlot hem "
                    "yuvayı hem de setName gibi zincirlenebilir bir ayarlayıcı oluşturur.",
           "error": "`\"abc\" asNumber` hata fırlatmaz, nan döndürür; örnek bunu denetleyip kendi istisnasını fırlatır."},
    params=(
        "for(i, @A@, @B@, i println)",
        "total := 0\nfor(i, @A@, @B@, total = total + i)\ntotal println",
        "for(i, @A@, @B@, if(@COND@, i println))",
        "total := 0\nfor(i, @A@, @B@, if(@COND@, total = total + i))\ntotal println",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ and @Y@"),
    syntax={
        "yorum": "// satır yorumu\n# bu da yorum\n/* blok yorum */",
        "degisken": "count := 0        // yeni yuva\ncount = count + 1  // var olanı güncelle",
        "fonksiyon": "square := method(x, x * x)\nsquare(4) println",
        "kosul": "if(x > 0, \"pozitif\" println, \"negatif\" println)",
        "dongu_for": "for(i, 1, 10, i println)",
        "dongu_while": "while(n > 0, n = n - 1)",
        "liste": "items := list(1, 2, 3)\nitems append(4)",
        "sozluk": "ages := Map clone\nages atPut(\"Ada\", 36)",
        "sinif": "Animal := Object clone do(\n    speak := method(\"...\" println)\n)\nDog := Animal clone",
        "hata": "e := try(Exception raise(\"hata\"))\ne catch(Exception, e error println)",
        "import": "doFile(\"util.io\")",
        "lambda": "add := block(a, b, a + b)\nadd call(2, 3) println",
    },
    keywords="method block if for while loop repeat return break continue clone do",
    builtins="println print list Map Object Lobby asString asNumber foreach append size at atPut newSlot",
    signatures=('" println', ":= method(", "Object clone", " clone do(", "foreach(", " asString"),
)

POSTSCRIPT = ek(
    "postscript", "PostScript", ("postscript", "post script", "adobe postscript", "postscript dili", "ps dili"),
    year=1982, creator="John Warnock ve Charles Geschke (Adobe)",
    paradigm="yığın tabanlı (stack), birleşik (concatenative) sayfa tanımlama dili",
    typing="dinamik",
    execution="yorumlayıcı: yazıcılar ve Ghostscript gibi RIP yazılımları",
    memory="otomatik (VM, save/restore)",
    used_for="yazıcılar ve masaüstü yayıncılık, vektör grafik, PDF'nin atası, EPS çizimleri",
    tooling="Ghostscript (gs), ps2pdf, GSview, PostScript yazıcılar",
    ext=".ps", version="PostScript Level 3",
    card=("PostScript, Adobe'nin 1982'de geliştirdiği ve masaüstü yayıncılık devrimini başlatan bir sayfa tanımlama "
          "dilidir; aynı zamanda tam bir programlama dilidir. Forth gibi yığın tabanlıdır: `3 4 add` önce 3 ve 4'ü "
          "yığına koyar, `add` onları toplar. Değişkenler `/ad değer def` ile tanımlanır, kod blokları `{ }` "
          "içindedir. `moveto`, `lineto`, `show` gibi komutlarla vektör çizim yapılır; PDF biçimi PostScript'ten "
          "türemiştir. Ghostscript ile bilgisayarda çalıştırılabilir."),
    pitfalls=("Her şey ters Lehçe gösterimidir (postfix): `2 3 add`; işlenenlerin sırası yığında tersine düşünülmelidir.",
              "Dizgeler `( )` içinde yazılır; içteki dengesiz parantezler `\\(` ile kaçırılmalıdır.",
              "Ghostscript 9.50+ varsayılan güvenli kipte (SAFER) dosya yazmayı kısıtlar.",
              "Yığında beklenmeyen artık değer kalırsa sonraki komutlar yanlış işlenen alır; `pstack` ile yığını incele."),
    run_cmd="gs -q -dNODISPLAY -dBATCH -dNOPAUSE main.ps", toolchain="Ghostscript (gs)", comment="%",
    snippets={
        "hello": "(Merhaba, nexus!) =",
        "fibonacci": r"""/a 0 def
/b 1 def
0 1 9 {
    0 gt { ( ) print } if
    a 20 string cvs print
    /t a b add def
    /a b def
    /b t def
} for
() =""",
        "factorial": r"""/factorial {
    dup 1 le { pop 1 } { dup 1 sub factorial mul } ifelse
} def

(10! = ) print
10 factorial =""",
        "primes": r"""/isprime {
    /n exch def
    n 2 lt { false } {
        true
        2 1 n 1 sub {
            /i exch def
            i i mul n le { n i mod 0 eq { pop false exit } if } { exit } ifelse
        } for
    } ifelse
} def

/first true def
2 1 30 {
    dup isprime {
        first not { ( ) print } if
        20 string cvs print
        /first false def
    } { pop } ifelse
} for
() =""",
        "fizzbuzz": r"""1 1 15 {
    /i exch def
    i 15 mod 0 eq { (FizzBuzz) = } {
        i 3 mod 0 eq { (Fizz) = } {
            i 5 mod 0 eq { (Buzz) = } { i = } ifelse
        } ifelse
    } ifelse
} for""",
        "reverse": r"""/s (nexus) def
/n s length def
/r n string def
0 1 n 1 sub {
    /i exch def
    r i s n 1 sub i sub get put
} for
r =""",
        "sort": r"""/a [5 3 8 1 9 2] def
/n a length def
0 1 n 2 sub {
    /i exch def
    0 1 n 2 sub i sub {
        /j exch def
        a j get a j 1 add get gt {
            /t a j get def
            a j a j 1 add get put
            a j 1 add t put
        } if
    } for
} for
0 1 n 1 sub {
    /i exch def
    i 0 gt { ( ) print } if
    a i get 20 string cvs print
} for
() =""",
        "wordcount": r"""/counts 10 dict def
[(elma) (armut) (elma) (kiraz) (armut) (elma)] {
    /w exch def
    counts w counts w known { counts w get } { 0 } ifelse 1 add put
} forall
% anahtarları diziye al ve kabarcık sıralamasıyla sırala
/keys [ counts { pop 20 string cvs } forall ] def
/n keys length def
0 1 n 2 sub {
    /i exch def
    0 1 n 2 sub i sub {
        /j exch def
        keys j get keys j 1 add get gt {
            /t keys j get def
            keys j keys j 1 add get put
            keys j 1 add t put
        } if
    } for
} for
keys {
    /k exch def
    k print (: ) print
    counts k get 20 string cvs =
} forall""",
        "class": r"""% PostScript'te sınıf yoktur; sözlük (dict) nesne gibi kullanılır.
/Player {
    2 dict begin
        /score exch def
        /name exch def
        currentdict
    end
} def

/describe {
    begin
        name print (: ) print score 20 string cvs print ( puan) =
    end
} def

(Ada) 36 Player describe""",
        "file": r"""/f (nexus_demo.txt) (w) file def
f (nexus\n) writestring
f closefile
/f (nexus_demo.txt) (r) file def
f 64 string readline pop =
f closefile""",
        "error": r"""{ (abc) cvi } stopped {
    (Hata bulundu) =
} {
    =
} ifelse""",
        "gcd": r"""/gcd {
    { dup 0 eq { pop exit } if exch 1 index mod } loop
} def

(gcd(48, 18) = ) print
48 18 gcd =""",
        "binsearch": r"""/items [1 3 5 7 9 11] def
/low 0 def
/high items length 1 sub def
/found -1 def
{
    low high gt { exit } if
    /mid low high add 2 idiv def
    items mid get 7 eq { /found mid def exit } if
    items mid get 7 lt { /low mid 1 add def } { /high mid 1 sub def } ifelse
} loop
(Bulundu: indeks ) print
found =""",
        "palindrome": r"""/w (kayak) def
/n w length def
/ok true def
0 1 n 2 idiv 1 sub {
    /i exch def
    w i get w n 1 sub i sub get ne { /ok false def } if
} for
w print
ok { ( bir palindrom) = } { ( bir palindrom degil) = } ifelse""",
    },
    notes={"hello": "`=` yığının tepesindeki değeri satır sonuyla yazar; sayfaya çizmek için `moveto` ve `show` "
                    "ardından `showpage` kullanılır.",
           "file": "Ghostscript 9.50 ve sonrası güvenli kipte dosya yazmayı engeller; bu örneği -dNOSAFER ile çalıştır."},
    params=(
        "@A@ 1 @B@ { = } for",
        "0 @A@ 1 @B@ { add } for =",
        "@A@ 1 @B@ {\n    /i exch def\n    @COND@ { i = } if\n} for",
        "/total 0 def\n@A@ 1 @B@ {\n    /i exch def\n    @COND@ { /total total i add def } if\n} for\ntotal =",
        "i @K@ mod 0 eq", "i @K@ mod 0 ne", "@X@ @Y@ and"),
    syntax={
        "yorum": "% satır yorumu",
        "degisken": "/x 10 def\n/x x 1 add def",
        "sabit": "/PI 3.14159 def",
        "fonksiyon": "/square { dup mul } def\n5 square =",
        "kosul": "x 0 gt { (pozitif) = } { (negatif) = } ifelse",
        "dongu_for": "1 1 10 { = } for",
        "dongu_while": "{ n 0 le { exit } if /n n 1 sub def } loop",
        "liste": "/a [1 2 3] def\na 0 get =",
        "sozluk": "/d << /ad (Ada) /puan 36 >> def\nd /puan get =",
        "metin": "/Helvetica findfont 24 scalefont setfont\n72 720 moveto (Merhaba) show\nshowpage",
        "hata": "{ 1 0 div } stopped { (sifira bolme) = } if",
    },
    keywords="def if ifelse for loop repeat forall exit begin end dict bind stopped",
    builtins="moveto lineto stroke fill show showpage setrgbcolor findfont scalefont setfont newpath print cvs "
             "dup exch",
    signatures=("} def", "} ifelse", " exch def", "showpage", "findfont", "} for"),
)

BRAINFUCK = ek(
    "brainfuck", "Brainfuck", ("brainfuck", "brain fuck", "brainfck", "bf dili", "brainf"), ("bf",),
    year=1993, creator="Urban Müller",
    paradigm="ezoterik, en küçük Turing-tam dillerden biri; yalnızca 8 komut",
    typing="yok (bayt hücreleri)",
    execution="yorumlayıcı ya da derleyici; genelde 30.000 hücrelik bir bant",
    memory="tek bir bayt bandı ve bir veri işaretçisi",
    used_for="ezoterik programlama, yorumlayıcı/derleyici yazma alıştırması, zihin jimnastiği",
    tooling="bf, beef, bfc derleyicisi, çevrimiçi yorumlayıcılar",
    ext=".bf", version="Urban Müller'in özgün tanımı (1993)",
    card=("Brainfuck, yalnızca sekiz komuttan oluşan, son derece küçük ama Turing-tam bir ezoterik dildir: `>` ve `<` "
          "veri işaretçisini kaydırır, `+` ve `-` o hücreyi bir artırır/azaltır, `.` hücreyi karakter olarak yazar, "
          "`,` bir karakter okur, `[` ve `]` hücre sıfır olmadığı sürece döngü kurar. Bu sekiz karakter dışındaki her "
          "şey yok sayılır, yani yorumdur. Pratik bir dil değildir; derleyici ve yorumlayıcı yazmayı öğrenmek ve "
          "programlamanın temel yapı taşlarını görmek için kullanılır."),
    pitfalls=("Sayıyı ekrana yazmak için onu ASCII rakamlarına (48 + basamak) çevirmek gerekir; `.` ham bayt yazar.",
              "Hücre taşması yorumlayıcıya göre değişir (çoğunda 255 + 1 = 0 olur).",
              "Yorum içinde nokta, virgül, artı, eksi veya köşeli parantez kullanma; bunlar komut olarak çalışır.",
              "Dengesiz `[` ve `]` programı çalıştırılamaz hale getirir."),
    run_cmd="bf main.bf", toolchain="herhangi bir Brainfuck yorumlayıcısı (bf, beef)", comment="",
    snippets={
        "hello": """>+++++++[<+++++++++++>-]<.>++++[<++++++>-]<.+++++++++++++.------
----.-------.+.-.>++++[<------------->-]<-.------------.>++++++[
<+++++++++++++>-]<.---------.>+++[<++++++>-]<+.---.--.>+++++++++
[<--------->-]<-.>+++[<------->-]<--.""",
        "reverse": """>>++++++++++[<+++++++++++>-]<>>++++++++++[<++++++++++>-]<+>>++++
++++++[<++++++++++++>-]<>>+++++++++[<+++++++++++++>-]<>>++++++++
[<++++++++++++++>-]<+++[.<]++++++++++.""",
    },
    omits={"fibonacci": "Çok basamaklı sayıları yazmak için bölme ve onluk dönüşüm döngüleri gerekir; örnek yüzlerce "
                        "komuta çıkar.",
           "factorial": "Brainfuck hücreleri tek bayttır; 3628800 gibi büyük sayılar için çok hücreli aritmetik gerekir.",
           "primes": "Bölünebilme denetimi ve sayı yazdırma, okunamayacak kadar uzun bir program gerektirir.",
           "fizzbuzz": "Mod alma ve sayı yazdırma döngüleri örneği okunamayacak kadar uzatır.",
           "sort": "Sıralama yapılabilir ama sayıları yazdırma kısmıyla birlikte örnek çok uzar.",
           "wordcount": "Brainfuck'ta dizge karşılaştırma ve sözlük yoktur.",
           "class": "Brainfuck'ta sınıf, kayıt ya da fonksiyon yoktur.",
           "file": "Brainfuck yalnızca standart giriş/çıkışla (`,` ve `.`) çalışır; dosya erişimi yoktur.",
           "error": "Brainfuck'ta hata yakalama mekanizması yoktur.",
           "gcd": "Bölme ve kalan işlemleri elle döngülerle kurulmalıdır; sayı yazdırmayla birlikte çok uzar.",
           "binsearch": "Dizi indeksleme ve karşılaştırma çok uzun komut dizileri gerektirir.",
           "palindrome": "Karakter karşılaştırma ve dallanma için uzun yardımcı döngüler gerekir."},
    notes={"hello": "Her karakter bir önceki karakterden fark kadar artırılıp azaltılarak üretilir; büyük farklar "
                    "`>++++[<++++++>-]<` gibi çarpma döngüleriyle kısaltılır.",
           "reverse": "Harfler bantta yan yana dizilir, sonra `[.<]` sondan başa doğru yazdırır. Girişten okuyan genel "
                      "sürüm: `>,[>,]<[.<]`"},
    syntax={
        "yorum": "Komut olmayan her karakter yok sayilir yani yorumdur",
        "degisken": "+++++",
        "dongu_while": "[-]",
        "kosul": "[ >+< [-] ]",
        "dongu_for": "++++++++++[>+++++++<-]>",
        "liste": ">+>++>+++",
        "metin": "++++++++[>++++++++<-]>+.",
        "giris": ",[.,]",
    },
    keywords=("+", "-", ">", "<", "[", "]", ".", ","),
    builtins=("[-]", "[->+<]", "[->>+<<]", "[<]", "[>]", "[.>]", "[.<]", ",[.,]", "[-<+>]", "++++++++[",
              ">-]<", "<<"),
    signatures=(">-]<", "++++++++", "[<+", "[.<]", "+.", "<."),
)

PLPGSQL = ek(
    "plpgsql", "PL/pgSQL", ("plpgsql", "pl pgsql", "postgresql plpgsql", "postgres fonksiyonu",
                            "postgresql procedural language", "postgresql fonksiyon"),
    fence="plpgsql", year=1998, creator="Jan Wieck ve PostgreSQL Global Development Group",
    paradigm="SQL'e gömülü yordamsal dil (Ada/PL/SQL benzeri bloklar)",
    typing="statik (PostgreSQL veri tipleri)",
    execution="PostgreSQL sunucusunun içinde yorumlanır (fonksiyon, yordam, tetikleyici)",
    memory="sunucu yönetir",
    used_for="veritabanı fonksiyonları, tetikleyiciler (trigger), veri doğrulama, iş kuralları",
    tooling="psql, pgAdmin, DBeaver, plpgsql_check",
    ext=".sql", version="PostgreSQL 16 / 17",
    card=("PL/pgSQL, PostgreSQL veritabanının içinde çalışan yordamsal programlama dilidir. SQL sorgularına "
          "değişkenler, `IF`, `LOOP`, `FOR`, `WHILE` ve hata yakalama (`EXCEPTION`) ekler; kod `CREATE FUNCTION ... "
          "AS $$ ... $$ LANGUAGE plpgsql;` biçiminde sunucuya yüklenir ve `SELECT` ile çağrılır. Tetikleyiciler, "
          "veri doğrulama ve sunucu tarafında çalışması gereken iş kuralları için kullanılır. Oracle'ın PL/SQL "
          "diline çok benzer."),
    pitfalls=("PostgreSQL dizileri 1'den başlar: ilk eleman `items[1]`dir.",
              "Fonksiyon gövdesi `$$ ... $$` arasındadır; içinde tek tırnaklı dizgeleri kaçırman gerekmez.",
              "gcd, reverse, factorial gibi yerleşik fonksiyonlarla aynı adı verirsen pg_catalog'daki sürüm çağrılır.",
              "`SELECT ... INTO` tek satır bekler; birden çok satır için `FOR rec IN SELECT ... LOOP` kullan."),
    run_cmd="psql -qAt -f main.sql", toolchain="PostgreSQL + psql", comment="--", index_base=1,
    snippets={
        "hello": _pg("hello()", "text", "RETURN 'Merhaba, nexus!';", "SELECT hello();"),
        "fibonacci": _pg("fibonacci(n integer)", "text",
                         "FOR i IN 1..n LOOP\n    parts := array_append(parts, a::text);\n    t := a + b;\n    a := b;\n"
                         "    b := t;\nEND LOOP;\nRETURN array_to_string(parts, ' ');", "SELECT fibonacci(10);",
                         "a bigint := 0;\nb bigint := 1;\nt bigint;\nparts text[] := '{}';"),
        "factorial": _pg("fact(n integer)", "bigint", "IF n <= 1 THEN\n    RETURN 1;\nEND IF;\nRETURN n * fact(n - 1);",
                         "SELECT '10! = ' || fact(10);"),
        "primes": _pg("is_prime(n integer)", "boolean",
                      "IF n < 2 THEN\n    RETURN false;\nEND IF;\nFOR i IN 2..floor(sqrt(n))::integer LOOP\n"
                      "    IF n % i = 0 THEN\n        RETURN false;\n    END IF;\nEND LOOP;\nRETURN true;",
                      "SELECT string_agg(n::text, ' ' ORDER BY n)\nFROM generate_series(2, 30) AS n\nWHERE is_prime(n);"),
        "fizzbuzz": _pg("fizzbuzz(n integer)", "SETOF text",
                        "FOR i IN 1..n LOOP\n    IF i % 15 = 0 THEN\n        RETURN NEXT 'FizzBuzz';\n"
                        "    ELSIF i % 3 = 0 THEN\n        RETURN NEXT 'Fizz';\n    ELSIF i % 5 = 0 THEN\n"
                        "        RETURN NEXT 'Buzz';\n    ELSE\n        RETURN NEXT i::text;\n    END IF;\nEND LOOP;",
                        "SELECT * FROM fizzbuzz(15);"),
        "reverse": _pg("reverse_text(s text)", "text",
                       "FOR i IN REVERSE length(s)..1 LOOP\n    r := r || substr(s, i, 1);\nEND LOOP;\nRETURN r;",
                       "SELECT reverse_text('nexus');", "r text := '';"),
        "sort": _pg("sort_numbers(a integer[])", "text",
                    "SELECT string_agg(x::text, ' ' ORDER BY x) INTO result FROM unnest(a) AS x;\nRETURN result;",
                    "SELECT sort_numbers(ARRAY[5, 3, 8, 1, 9, 2]);", "result text;"),
        "wordcount": _pg("word_count(s text)", "SETOF text",
                         "FOR rec IN\n    SELECT w, count(*) AS c\n    FROM unnest(string_to_array(s, ' ')) AS w\n"
                         "    GROUP BY w\n    ORDER BY w\nLOOP\n    RETURN NEXT rec.w || ': ' || rec.c;\nEND LOOP;",
                         "SELECT * FROM word_count('elma armut elma kiraz armut elma');", "rec record;"),
        "class": "-- PL/pgSQL'de sınıf yoktur; bileşik tip (composite type) ve onu alan fonksiyon kullanılır.\n"
                 "DROP TYPE IF EXISTS player CASCADE;\nCREATE TYPE player AS (name text, score integer);\n\n" +
                 _pg("describe(p player)", "text", "RETURN p.name || ': ' || p.score || ' puan';",
                     "SELECT describe(ROW('Ada', 36)::player);"),
        "error": "CREATE OR REPLACE FUNCTION parse_number(s text) RETURNS text AS $$\nBEGIN\n"
                 "    RETURN s::integer::text;\nEXCEPTION\n    WHEN invalid_text_representation THEN\n"
                 "        RETURN 'Hata bulundu';\nEND;\n$$ LANGUAGE plpgsql;\n\nSELECT parse_number('abc');",
        "gcd": _pg("euclid(a integer, b integer)", "integer",
                   "WHILE b <> 0 LOOP\n    t := a % b;\n    a := b;\n    b := t;\nEND LOOP;\nRETURN a;",
                   "SELECT 'gcd(48, 18) = ' || euclid(48, 18);", "t integer;"),
        "binsearch": _pg("binary_search(items integer[], target integer)", "integer",
                         "WHILE low <= high LOOP\n    mid := (low + high) / 2;\n    IF items[mid] = target THEN\n"
                         "        RETURN mid;\n    ELSIF items[mid] < target THEN\n        low := mid + 1;\n    ELSE\n"
                         "        high := mid - 1;\n    END IF;\nEND LOOP;\nRETURN -1;",
                         "SELECT 'Bulundu: indeks ' || binary_search(ARRAY[1, 3, 5, 7, 9, 11], 7);",
                         "low integer := 1;\nhigh integer := array_length(items, 1);\nmid integer;"),
        "palindrome": _pg("is_palindrome(w text)", "boolean", "RETURN w = reverse(w);",
                          "SELECT 'kayak' || CASE WHEN is_palindrome('kayak')\n"
                          "    THEN ' bir palindrom' ELSE ' bir palindrom degil' END;"),
    },
    omits={"file": "Sunucu tarafında dosya yazmak (COPY ... TO dosya, pg_read_file) süper kullanıcı ya da "
                   "pg_write_server_files yetkisi ister; istemcide psql'in \\copy komutu kullanılır."},
    notes={"hello": "`psql -qAt` sorgu sonucunu başlık ve çerçeve olmadan yazar; çıktı yalnızca değerdir.",
           "gcd": "PostgreSQL 13+ yerleşik gcd() fonksiyonuna sahiptir; aynı adı kullanmamak için euclid adı seçildi.",
           "binsearch": "PostgreSQL dizileri 1'den başladığı için 7'nin indeksi 4'tür."},
    params=(
        _pg("numbers()", "SETOF integer", "FOR i IN @A@..@B@ LOOP\n    RETURN NEXT i;\nEND LOOP;",
            "SELECT * FROM numbers();"),
        _pg("total()", "bigint", "FOR i IN @A@..@B@ LOOP\n    s := s + i;\nEND LOOP;\nRETURN s;", "SELECT total();",
            "s bigint := 0;"),
        _pg("numbers()", "SETOF integer",
            "FOR i IN @A@..@B@ LOOP\n    IF @COND@ THEN\n        RETURN NEXT i;\n    END IF;\nEND LOOP;",
            "SELECT * FROM numbers();"),
        _pg("total()", "bigint",
            "FOR i IN @A@..@B@ LOOP\n    IF @COND@ THEN\n        s := s + i;\n    END IF;\nEND LOOP;\nRETURN s;",
            "SELECT total();", "s bigint := 0;"),
        "i % @K@ = 0", "i % @K@ <> 0", "@X@ AND @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n/* blok yorum */",
        "degisken": "DECLARE\n    total integer := 0;\n    name text;",
        "sabit": "DECLARE\n    max_rows CONSTANT integer := 100;",
        "fonksiyon": "CREATE OR REPLACE FUNCTION square(x integer) RETURNS integer AS $$\nBEGIN\n    RETURN x * x;\n"
                     "END;\n$$ LANGUAGE plpgsql;",
        "kosul": "IF score > 10 THEN\n    RAISE NOTICE 'yuksek';\nELSIF score > 5 THEN\n    RAISE NOTICE 'orta';\n"
                 "ELSE\n    RAISE NOTICE 'dusuk';\nEND IF;",
        "dongu_for": "FOR i IN 1..10 LOOP\n    RAISE NOTICE '%', i;\nEND LOOP;",
        "dongu_while": "WHILE n > 0 LOOP\n    n := n - 1;\nEND LOOP;",
        "liste": "DECLARE\n    items integer[] := ARRAY[1, 2, 3];\nBEGIN\n    RAISE NOTICE '%', items[1];",
        "sozluk": "DECLARE\n    d jsonb := '{\"ad\": \"Ada\", \"puan\": 36}';\nBEGIN\n    RAISE NOTICE '%', d->>'ad';",
        "hata": "BEGIN\n    PERFORM 1 / 0;\nEXCEPTION\n    WHEN division_by_zero THEN\n        RAISE NOTICE 'sifira bolme';\n"
                "END;",
        "sinif": "CREATE TYPE player AS (name text, score integer);",
    },
    keywords="DECLARE BEGIN END LOOP RETURN RETURNS IF THEN ELSIF ELSE FOREACH EXCEPTION PERFORM RAISE NOTICE",
    builtins="array_append array_to_string string_agg generate_series unnest string_to_array array_length length "
             "substr format coalesce jsonb",
    signatures=("LANGUAGE plpgsql", "AS $$", "RETURN NEXT", "RETURNS SETOF", "RAISE NOTICE", "END LOOP;"),
)

SIMULA = ek(
    "simula", "Simula", ("simula", "simula 67", "simula67", "simula dili"),
    year=1967, creator="Ole-Johan Dahl ve Kristen Nygaard (Norveç Bilgisayar Merkezi)",
    paradigm="nesne yönelimli (ilk OO dil), yordamsal, benzetim odaklı; ALGOL 60'ın üst kümesi",
    typing="statik, güçlü",
    execution="derlenir (GNU Cim: Simula -> C -> yerel kod)",
    memory="otomatik (çöp toplayıcı)",
    used_for="ayrık olay benzetimi, nesne yönelimli programlamanın tarihsel temeli, eğitim",
    tooling="GNU Cim, Portable Simula Revisited, jSimula",
    ext=".sim", version="Simula 67 (1986 standardı)", index_base=1,
    card=("Simula, nesne yönelimli programlamayı icat eden dildir: sınıf, nesne, kalıtım, sanal metot ve "
          "korutin kavramları ilk kez 1967'de Simula 67'de ortaya çıktı ve C++, Java, Smalltalk gibi dilleri "
          "doğrudan etkiledi. ALGOL 60'ın üst kümesidir; programlar `begin ... end;` bloklarıyla yazılır, nesneler "
          "`ref(Sinif) x; x :- new Sinif(...)` ile oluşturulur. Adından da anlaşılacağı gibi ayrık olay "
          "benzetimleri (SIMULATION sınıfı) için tasarlanmıştır."),
    pitfalls=("Referans ataması `:-`, değer ataması `:=` ile yapılır; nesneler için `:-` kullanılır.",
              "Bildirimler bloğun başında, deyimlerden önce gelmelidir.",
              "`else` öncesinde noktalı virgül yazılmaz: `if a then x := 1 else x := 2;`",
              "Çıktı tampona yazılır; satırı göstermek için `OutImage` çağrılmalıdır."),
    run_cmd="cim main.sim && ./main", toolchain="GNU Cim", comment="!",
    snippets={
        "hello": r"""begin
    OutText("Merhaba, nexus!");
    OutImage;
end;""",
        "fibonacci": r"""begin
    integer a, b, t, i;
    a := 0;
    b := 1;
    for i := 1 step 1 until 10 do
    begin
        if i > 1 then OutText(" ");
        OutInt(a, 0);
        t := a + b;
        a := b;
        b := t;
    end;
    OutImage;
end;""",
        "factorial": r"""begin
    integer procedure Factorial(n); integer n;
    begin
        if n <= 1 then Factorial := 1
        else Factorial := n * Factorial(n - 1);
    end;

    OutText("10! = ");
    OutInt(Factorial(10), 0);
    OutImage;
end;""",
        "primes": r"""begin
    boolean procedure IsPrime(n); integer n;
    begin
        integer i;
        IsPrime := n >= 2;
        i := 2;
        while i * i <= n do
        begin
            if Mod(n, i) = 0 then IsPrime := false;
            i := i + 1;
        end;
    end;

    integer n;
    boolean first;
    first := true;
    for n := 2 step 1 until 30 do
        if IsPrime(n) then
        begin
            if not first then OutText(" ");
            OutInt(n, 0);
            first := false;
        end;
    OutImage;
end;""",
        "fizzbuzz": r"""begin
    integer i;
    for i := 1 step 1 until 15 do
    begin
        if Mod(i, 15) = 0 then OutText("FizzBuzz")
        else if Mod(i, 3) = 0 then OutText("Fizz")
        else if Mod(i, 5) = 0 then OutText("Buzz")
        else OutInt(i, 0);
        OutImage;
    end;
end;""",
        "reverse": r"""begin
    text s;
    integer i;
    s :- "nexus";
    for i := s.Length step -1 until 1 do
        OutText(s.Sub(i, 1));
    OutImage;
end;""",
        "sort": r"""begin
    integer array a(1:6);
    integer i, j, t;
    a(1) := 5; a(2) := 3; a(3) := 8; a(4) := 1; a(5) := 9; a(6) := 2;
    for i := 1 step 1 until 5 do
        for j := 1 step 1 until 6 - i do
            if a(j) > a(j + 1) then
            begin
                t := a(j);
                a(j) := a(j + 1);
                a(j + 1) := t;
            end;
    for i := 1 step 1 until 6 do
    begin
        if i > 1 then OutText(" ");
        OutInt(a(i), 0);
    end;
    OutImage;
end;""",
        "class": r"""begin
    ! Simula sınıf kavramını icat eden dildir;
    class Player(name, score); text name; integer score;
    begin
        procedure Describe;
        begin
            OutText(name);
            OutText(": ");
            OutInt(score, 0);
            OutText(" puan");
            OutImage;
        end;
    end;

    ref(Player) p;
    p :- new Player("Ada", 36);
    p.Describe;
end;""",
        "file": r"""begin
    ref(OutFile) out;
    ref(InFile) inp;
    out :- new OutFile("nexus_demo.txt");
    out.Open(Blanks(80));
    out.OutText("nexus");
    out.OutImage;
    out.Close;
    inp :- new InFile("nexus_demo.txt");
    inp.Open(Blanks(80));
    inp.InImage;
    OutText(inp.Image.Strip);
    OutImage;
    inp.Close;
end;""",
        "error": r"""begin
    text s;
    boolean ok;
    character c;
    s :- "abc";
    ok := true;
    while s.More do
    begin
        c := s.GetChar;
        if not Digit(c) then ok := false;
    end;
    if not ok then
    begin
        OutText("Hata bulundu");
        OutImage;
    end;
end;""",
        "gcd": r"""begin
    integer procedure Gcd(a, b); integer a, b;
    begin
        integer t;
        while b <> 0 do
        begin
            t := Mod(a, b);
            a := b;
            b := t;
        end;
        Gcd := a;
    end;

    OutText("gcd(48, 18) = ");
    OutInt(Gcd(48, 18), 0);
    OutImage;
end;""",
        "binsearch": r"""begin
    integer array items(1:6);
    integer low, high, mid, found;
    items(1) := 1; items(2) := 3; items(3) := 5;
    items(4) := 7; items(5) := 9; items(6) := 11;
    low := 1;
    high := 6;
    found := 0;
    while low <= high and found = 0 do
    begin
        mid := (low + high) // 2;
        if items(mid) = 7 then found := mid
        else if items(mid) < 7 then low := mid + 1
        else high := mid - 1;
    end;
    OutText("Bulundu: indeks ");
    OutInt(found, 0);
    OutImage;
end;""",
        "palindrome": r"""begin
    text w;
    integer i, n;
    boolean ok;
    w :- "kayak";
    n := w.Length;
    ok := true;
    for i := 1 step 1 until n // 2 do
        if w.Sub(i, 1) <> w.Sub(n - i + 1, 1) then ok := false;
    OutText(w);
    if ok then OutText(" bir palindrom")
    else OutText(" bir palindrom degil");
    OutImage;
end;""",
    },
    omits={"wordcount": "Simula'da sözlük yoktur; SIMSET listeleriyle ya da metin dizileriyle yazılan kelime sayımı "
                        "çok uzun olur."},
    notes={"class": "Simula 67, sınıf ve nesne kavramlarını ortaya koyan ilk dildir; `ref(Player)` bir nesne "
                    "referansıdır, `:-` referans atar.",
           "error": "Simula'da istisna yoktur; giriş elle denetlenir."},
    params=(
        "begin\n    integer i;\n    for i := @A@ step 1 until @B@ do\n    begin\n        OutInt(i, 0);\n"
        "        OutImage;\n    end;\nend;",
        "begin\n    integer i, total;\n    total := 0;\n    for i := @A@ step 1 until @B@ do\n"
        "        total := total + i;\n    OutInt(total, 0);\n    OutImage;\nend;",
        "begin\n    integer i;\n    for i := @A@ step 1 until @B@ do\n        if @COND@ then\n        begin\n"
        "            OutInt(i, 0);\n            OutImage;\n        end;\nend;",
        "begin\n    integer i, total;\n    total := 0;\n    for i := @A@ step 1 until @B@ do\n"
        "        if @COND@ then total := total + i;\n    OutInt(total, 0);\n    OutImage;\nend;",
        "Mod(i, @K@) = 0", "Mod(i, @K@) <> 0", "@X@ and @Y@"),
    syntax={
        "yorum": "! satır yorumu noktalı virgüle kadar sürer;\ncomment bu da bir yorumdur;",
        "degisken": "integer count;\ntext name;\ncount := 0;\nname :- \"Ada\";",
        "fonksiyon": "integer procedure Square(x); integer x;\n    Square := x * x;",
        "kosul": "if x > 0 then OutText(\"pozitif\")\nelse OutText(\"negatif\");",
        "dongu_for": "for i := 1 step 1 until 10 do\n    OutInt(i, 0);",
        "dongu_while": "while n > 0 do\n    n := n - 1;",
        "liste": "integer array a(1:10);\na(1) := 5;",
        "sinif": "class Shape;\nbegin\n    virtual: procedure Draw;\nend;\n\nShape class Circle;\nbegin\n"
                 "    procedure Draw; OutText(\"daire\");\nend;",
        "metin": "text t;\nt :- Copy(\"merhaba\");\nOutText(t);",
        "giris": "integer n;\nn := InInt;",
    },
    keywords="begin end class ref new procedure integer real boolean text if then else while do for step until "
             "inspect virtual",
    builtins="OutText OutInt OutImage OutFix InInt InImage Mod Sqrt Blanks Copy Sysout Sysin",
    signatures=("OutText(", "OutImage;", "OutInt(", " step 1 until ", "ref(", ":- new "),
)

ACTIONSCRIPT = ek(
    "actionscript", "ActionScript 3", ("actionscript", "action script", "actionscript 3", "as3", "flash actionscript",
                                       "actionscript dili"),
    fence="actionscript", year=2006, creator="Macromedia / Adobe (Gary Grossman ilk sürüm)",
    paradigm="nesne yönelimli, olay güdümlü; ECMAScript (ES4 taslağı) tabanlı",
    typing="statik + dinamik (isteğe bağlı tip açıklamaları)",
    execution="AVM2 sanal makinesinde (Flash Player, Adobe AIR) çalışır; SWF'ye derlenir",
    memory="otomatik (çöp toplayıcı)",
    used_for="Flash oyunları ve animasyonlar, Adobe AIR masaüstü/mobil uygulamaları, eski web uygulamaları",
    tooling="Apache Flex SDK (mxmlc), Harman AIR SDK, FlashDevelop, Animate, Ruffle (oynatıcı)",
    ext=".as", version="ActionScript 3.0", filename="Main.as",
    card=("ActionScript 3, Flash Player ve Adobe AIR için kullanılan, ECMAScript tabanlı nesne yönelimli bir dildir. "
          "JavaScript'e benzer ama `var skor:int = 0;` gibi isteğe bağlı tip açıklamaları, paketler (`package`), "
          "sınıflar ve arayüzler içerir. 2000'lerin tarayıcı oyunları ve etkileşimli siteleri büyük ölçüde onunla "
          "yazıldı. Flash Player 2020'de emekli oldu; bugün Adobe AIR uygulamalarında ve Ruffle gibi "
          "emülatörlerle eski içeriği oynatmakta yaşıyor."),
    pitfalls=("Flash Player tarayıcılardan 2020'de kaldırıldı; yeni projeler AIR SDK ya da Ruffle ile çalıştırılır.",
              "Ana sınıf dosya adıyla aynı olmalı (Main.as -> class Main) ve genelde Sprite'tan türemelidir.",
              "`trace` çıktısı yalnızca hata ayıklayıcı (debug) oynatıcıda ya da flashlog.txt'de görünür.",
              "`int` ve `Number` farklıdır; bölme sonucu Number'dır, tam sayı için int(x) ya da Math.floor kullan."),
    run_cmd="mxmlc Main.as && ruffle Main.swf", toolchain="Apache Flex / AIR SDK (mxmlc) + Ruffle ya da Flash debug",
    comment="//",
    snippets={
        "hello": _as3('trace("Merhaba, nexus!");'),
        "fibonacci": _as3("var a:int = 0;\nvar b:int = 1;\nvar parts:Array = [];\nfor (var i:int = 0; i < 10; i++) {\n"
                          "    parts.push(a);\n    var t:int = a + b;\n    a = b;\n    b = t;\n}\n"
                          "trace(parts.join(\" \"));"),
        "factorial": _as3('trace("10! = " + factorial(10));',
                          "private function factorial(n:int):Number {\n    return n <= 1 ? 1 : n * factorial(n - 1);\n}"),
        "primes": _as3("var primes:Array = [];\nfor (var n:int = 2; n <= 30; n++) {\n    if (isPrime(n)) primes.push(n);\n"
                       "}\ntrace(primes.join(\" \"));",
                       "private function isPrime(n:int):Boolean {\n    if (n < 2) return false;\n"
                       "    for (var i:int = 2; i * i <= n; i++) {\n        if (n % i == 0) return false;\n    }\n"
                       "    return true;\n}"),
        "fizzbuzz": _as3("for (var i:int = 1; i <= 15; i++) {\n    if (i % 15 == 0) trace(\"FizzBuzz\");\n"
                         "    else if (i % 3 == 0) trace(\"Fizz\");\n    else if (i % 5 == 0) trace(\"Buzz\");\n"
                         "    else trace(i);\n}"),
        "reverse": _as3('trace("nexus".split("").reverse().join(""));'),
        "sort": _as3("var a:Array = [5, 3, 8, 1, 9, 2];\na.sort(Array.NUMERIC);\ntrace(a.join(\" \"));"),
        "wordcount": _as3("var counts:Object = {};\n"
                          "for each (var w:String in \"elma armut elma kiraz armut elma\".split(\" \")) {\n"
                          "    counts[w] = (counts[w] || 0) + 1;\n}\nvar keys:Array = [];\n"
                          "for (var k:String in counts) keys.push(k);\nkeys.sort();\n"
                          "for each (var key:String in keys) trace(key + \": \" + counts[key]);"),
        "class": r"""package {
    import flash.display.Sprite;

    public class Main extends Sprite {
        public function Main() {
            trace(new Player("Ada", 36).describe());
        }
    }
}

class Player {
    private var name:String;
    private var score:int;

    public function Player(name:String, score:int) {
        this.name = name;
        this.score = score;
    }

    public function describe():String {
        return name + ": " + score + " puan";
    }
}""",
        "file": _as3("var file:File = File.applicationStorageDirectory.resolvePath(\"nexus_demo.txt\");\n"
                     "var stream:FileStream = new FileStream();\nstream.open(file, FileMode.WRITE);\n"
                     "stream.writeUTFBytes(\"nexus\");\nstream.close();\nstream.open(file, FileMode.READ);\n"
                     "trace(stream.readUTFBytes(stream.bytesAvailable));\nstream.close();",
                     imports="import flash.filesystem.File;\nimport flash.filesystem.FileMode;\n"
                             "import flash.filesystem.FileStream;"),
        "error": _as3("try {\n    var n:Number = parseInt(\"abc\");\n    if (isNaN(n)) {\n"
                      "        throw new ArgumentError(\"abc bir sayi degil\");\n    }\n    trace(n);\n"
                      "} catch (e:ArgumentError) {\n    trace(\"Hata bulundu\");\n}"),
        "gcd": _as3('trace("gcd(48, 18) = " + gcd(48, 18));',
                    "private function gcd(a:int, b:int):int {\n    return b == 0 ? a : gcd(b, a % b);\n}"),
        "binsearch": _as3('trace("Bulundu: indeks " + binarySearch([1, 3, 5, 7, 9, 11], 7));',
                          "private function binarySearch(items:Array, target:int):int {\n    var low:int = 0;\n"
                          "    var high:int = items.length - 1;\n    while (low <= high) {\n"
                          "        var mid:int = (low + high) >> 1;\n        if (items[mid] == target) return mid;\n"
                          "        if (items[mid] < target) low = mid + 1;\n        else high = mid - 1;\n    }\n"
                          "    return -1;\n}"),
        "palindrome": _as3("var w:String = \"kayak\";\nvar r:String = w.split(\"\").reverse().join(\"\");\n"
                           "trace(w + (w == r ? \" bir palindrom\" : \" bir palindrom degil\"));"),
    },
    notes={"file": "flash.filesystem yalnızca Adobe AIR'de vardır; tarayıcıdaki Flash Player yerel dosyaya ancak "
                   "kullanıcı onayıyla (FileReference) erişebilir.",
           "class": "Dosyada paketin dışında tanımlanan Player sınıfı yalnızca bu dosyadan görülebilir."},
    params=(
        _as3("for (var i:int = @A@; i <= @B@; i++) {\n    trace(i);\n}"),
        _as3("var total:int = 0;\nfor (var i:int = @A@; i <= @B@; i++) {\n    total += i;\n}\ntrace(total);"),
        _as3("for (var i:int = @A@; i <= @B@; i++) {\n    if (@COND@) trace(i);\n}"),
        _as3("var total:int = 0;\nfor (var i:int = @A@; i <= @B@; i++) {\n    if (@COND@) total += i;\n}\n"
             "trace(total);"),
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "var score:int = 0;\nvar name:String = \"Ada\";",
        "sabit": "const MAX:int = 100;",
        "fonksiyon": "function square(x:Number):Number {\n    return x * x;\n}",
        "kosul": "if (score > 10) {\n    trace(\"yuksek\");\n} else {\n    trace(\"dusuk\");\n}",
        "dongu_for": "for (var i:int = 0; i < 10; i++) {\n    trace(i);\n}",
        "dongu_while": "while (n > 0) {\n    n--;\n}",
        "liste": "var items:Array = [1, 2, 3];\nvar v:Vector.<int> = new <int>[1, 2, 3];",
        "sozluk": "var ages:Object = {Ada: 36};\nvar d:Dictionary = new Dictionary();",
        "sinif": "public class Ball extends Sprite {\n    public var speed:Number = 5;\n}",
        "hata": "try {\n    riskyCall();\n} catch (e:Error) {\n    trace(e.message);\n}",
        "import": "import flash.display.Sprite;\nimport flash.events.MouseEvent;",
        "lambda": "var add:Function = function(a:int, b:int):int { return a + b; };",
        "giris": "stage.addEventListener(KeyboardEvent.KEY_DOWN, onKey);",
    },
    keywords="package import class public private function var const extends new return if else for each while "
             "try catch",
    builtins="trace Array Object String Number int uint Sprite Math parseInt isNaN addEventListener",
    signatures=("package {", "extends Sprite", "import flash.", ":int = ", "public function ", "trace("),
)

SMALLBASIC = ek(
    "smallbasic", "Small Basic", ("small basic", "smallbasic", "microsoft small basic", "small basic dili"),
    year=2008, creator="Vijaye Raji (Microsoft)",
    paradigm="yordamsal, yeni başlayanlar için sadeleştirilmiş BASIC",
    typing="dinamik (tipsiz; sayılar ve metin)",
    execution=".NET ara diline derlenip çalışır",
    memory="otomatik (.NET)",
    used_for="çocuklara ve yeni başlayanlara programlama öğretimi, kaplumbağa grafikleri, basit oyunlar",
    tooling="Small Basic IDE (masaüstü), Small Basic Online, SmallBasicCompiler",
    ext=".sb", version="Small Basic 1.2", index_base=1,
    card=("Microsoft Small Basic, programlamaya yeni başlayanlar ve çocuklar için tasarlanmış, yalnızca 14 anahtar "
          "kelimesi olan sade bir BASIC sürümüdür. `TextWindow.WriteLine`, `GraphicsWindow`, `Turtle` gibi hazır "
          "nesnelerle metin, grafik ve kaplumbağa çizimleri kolayca yapılır; IDE'si yazarken otomatik tamamlama ve "
          "açıklama gösterir. Değişkenlerin tipi yoktur, alt programlar (`Sub`) parametre almaz ve değer "
          "döndürmez; öğrenciler daha sonra Visual Basic ya da C#'a geçer."),
    pitfalls=("Alt programlar (Sub) parametre almaz ve değer döndürmez; veriyi genel değişkenlerle taşı.",
              "`+` iki taraf da sayıysa toplar, değilse birleştirir; \"5\" + 1 sonucu 6 olur.",
              "Mantıksal değerler \"True\" ve \"False\" metinleridir.",
              "Diziler indeksle (`a[1]`) kullanılır ve ilişkiseldir; uzunluk için Array.GetItemCount kullan."),
    run_cmd="SmallBasicCompiler main.sb && main.exe", toolchain="Microsoft Small Basic", comment="'",
    snippets={
        "hello": 'TextWindow.WriteLine("Merhaba, nexus!")',
        "fibonacci": r"""a = 0
b = 1
For i = 1 To 10
  If i > 1 Then
    TextWindow.Write(" ")
  EndIf
  TextWindow.Write(a)
  t = a + b
  a = b
  b = t
EndFor
TextWindow.WriteLine("")""",
        "factorial": r"""' Small Basic'te alt programlar değer döndürmez; döngüyle hesaplanır.
result = 1
For i = 2 To 10
  result = result * i
EndFor
TextWindow.WriteLine("10! = " + result)""",
        "primes": r"""first = "True"
For n = 2 To 30
  isPrime = "True"
  For d = 2 To Math.SquareRoot(n)
    If Math.Remainder(n, d) = 0 Then
      isPrime = "False"
    EndIf
  EndFor
  If isPrime = "True" Then
    If first = "False" Then
      TextWindow.Write(" ")
    EndIf
    TextWindow.Write(n)
    first = "False"
  EndIf
EndFor
TextWindow.WriteLine("")""",
        "fizzbuzz": r"""For i = 1 To 15
  If Math.Remainder(i, 15) = 0 Then
    TextWindow.WriteLine("FizzBuzz")
  ElseIf Math.Remainder(i, 3) = 0 Then
    TextWindow.WriteLine("Fizz")
  ElseIf Math.Remainder(i, 5) = 0 Then
    TextWindow.WriteLine("Buzz")
  Else
    TextWindow.WriteLine(i)
  EndIf
EndFor""",
        "reverse": r"""s = "nexus"
r = ""
For i = Text.GetLength(s) To 1 Step -1
  r = Text.Append(r, Text.GetSubText(s, i, 1))
EndFor
TextWindow.WriteLine(r)""",
        "sort": r"""a[1] = 5
a[2] = 3
a[3] = 8
a[4] = 1
a[5] = 9
a[6] = 2
n = Array.GetItemCount(a)
For i = 1 To n - 1
  For j = 1 To n - i
    If a[j] > a[j + 1] Then
      t = a[j]
      a[j] = a[j + 1]
      a[j + 1] = t
    EndIf
  EndFor
EndFor
line = ""
For i = 1 To n
  If i > 1 Then
    line = Text.Append(line, " ")
  EndIf
  line = Text.Append(line, a[i])
EndFor
TextWindow.WriteLine(line)""",
        "class": r"""' Small Basic'te sınıf yoktur; metin anahtarlı dizi kayıt gibi kullanılır.
player["name"] = "Ada"
player["score"] = 36
Describe()

Sub Describe
  TextWindow.WriteLine(player["name"] + ": " + player["score"] + " puan")
EndSub""",
        "file": r"""path = Program.Directory + "\nexus_demo.txt"
File.WriteContents(path, "nexus")
TextWindow.WriteLine(File.ReadContents(path))""",
        "error": r"""s = "abc"
ok = "True"
For i = 1 To Text.GetLength(s)
  code = Text.GetCharacterCode(Text.GetSubText(s, i, 1))
  If code < 48 Or code > 57 Then
    ok = "False"
  EndIf
EndFor
If ok = "False" Then
  TextWindow.WriteLine("Hata bulundu")
EndIf""",
        "gcd": r"""a = 48
b = 18
While b <> 0
  t = Math.Remainder(a, b)
  a = b
  b = t
EndWhile
TextWindow.WriteLine("gcd(48, 18) = " + a)""",
        "binsearch": r"""items[1] = 1
items[2] = 3
items[3] = 5
items[4] = 7
items[5] = 9
items[6] = 11
low = 1
high = 6
found = 0
While low <= high And found = 0
  mid = Math.Floor((low + high) / 2)
  If items[mid] = 7 Then
    found = mid
  ElseIf items[mid] < 7 Then
    low = mid + 1
  Else
    high = mid - 1
  EndIf
EndWhile
TextWindow.WriteLine("Bulundu: indeks " + found)""",
        "palindrome": r"""w = "kayak"
n = Text.GetLength(w)
ok = "True"
For i = 1 To Math.Floor(n / 2)
  If Text.GetSubText(w, i, 1) <> Text.GetSubText(w, n - i + 1, 1) Then
    ok = "False"
  EndIf
EndFor
If ok = "True" Then
  TextWindow.WriteLine(w + " bir palindrom")
Else
  TextWindow.WriteLine(w + " bir palindrom degil")
EndIf""",
    },
    omits={"wordcount": "Small Basic'te metni kelimelere bölen bir fonksiyon yoktur ve dizi anahtarları sıralı "
                        "döndürülmez; kelime sayımı uzun bir el yapımı ayrıştırıcı gerektirir."},
    notes={"error": "Small Basic'te istisna yakalama yoktur; giriş elle denetlenir.",
           "file": "Program.Directory, derlenmiş programın bulunduğu klasördür."},
    params=(
        "For i = @A@ To @B@\n  TextWindow.WriteLine(i)\nEndFor",
        "total = 0\nFor i = @A@ To @B@\n  total = total + i\nEndFor\nTextWindow.WriteLine(total)",
        "For i = @A@ To @B@\n  If @COND@ Then\n    TextWindow.WriteLine(i)\n  EndIf\nEndFor",
        "total = 0\nFor i = @A@ To @B@\n  If @COND@ Then\n    total = total + i\n  EndIf\nEndFor\n"
        "TextWindow.WriteLine(total)",
        "Math.Remainder(i, @K@) = 0", "Math.Remainder(i, @K@) <> 0", "@X@ And @Y@"),
    syntax={
        "yorum": "' satır yorumu",
        "degisken": "name = \"Ada\"\nscore = 36",
        "fonksiyon": "Sub SayHello\n  TextWindow.WriteLine(\"Merhaba\")\nEndSub\n\nSayHello()",
        "kosul": "If score > 10 Then\n  TextWindow.WriteLine(\"yuksek\")\nElse\n  TextWindow.WriteLine(\"dusuk\")\nEndIf",
        "dongu_for": "For i = 1 To 10\n  TextWindow.WriteLine(i)\nEndFor",
        "dongu_while": "While n > 0\n  n = n - 1\nEndWhile",
        "liste": "items[1] = \"elma\"\nitems[2] = \"armut\"",
        "sozluk": "ages[\"Ada\"] = 36\nTextWindow.WriteLine(ages[\"Ada\"])",
        "metin": "s = Text.Append(\"Mer\", \"haba\")\nTextWindow.WriteLine(Text.GetLength(s))",
        "giris": "name = TextWindow.Read()\nn = TextWindow.ReadNumber()",
    },
    keywords="If Then Else ElseIf EndIf For To Step EndFor While EndWhile Sub EndSub Goto And Or",
    builtins="TextWindow GraphicsWindow Math Text Array File Program Clock Turtle Shapes Timer Sound Mouse",
    signatures=("TextWindow.WriteLine(", "TextWindow.Write(", "EndFor", "EndIf", "EndWhile", "Math.Remainder("),
)

PACKS = table(PROLOG, PONY, MODULA2, IOLANG, POSTSCRIPT, BRAINFUCK, PLPGSQL, SIMULA, ACTIONSCRIPT, SMALLBASIC)
