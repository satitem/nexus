"""Ek diller — fonksiyonel diller: OCaml, Standard ML, Erlang, Elm, PureScript, ReScript, Gleam, Idris, Lean, Mercury."""

from __future__ import annotations

from ._ek import ek, table

OCAML = ek(
    "ocaml", "OCaml", ("ocaml", "objective caml", "ocaml dili", "reasonml", "reason ml"),
    year=1996, creator="Xavier Leroy, Jérôme Vouillon, Damien Doligez ve Didier Rémy (INRIA)",
    paradigm="fonksiyonel öncelikli, emredici ve nesne yönelimli özelliklerle (ML ailesi)",
    typing="statik, güçlü, Hindley-Milner tür çıkarımı; cebirsel veri tipleri ve örüntü eşleme",
    execution="derlenir (ocamlopt yerel kod, ocamlc bayt kod) ya da yorumlanır (ocaml)",
    memory="çöp toplayıcı (kuşaksal; OCaml 5'te çok çekirdekli)",
    used_for="derleyiciler ve dil araçları, biçimsel doğrulama (Coq), finans (Jane Street), Unix araçları",
    tooling="opam (paket), dune (derleme), utop (etkileşimli kabuk), merlin / ocaml-lsp, ocamlformat",
    ext=".ml", version="OCaml 4.14 / 5.x",
    card=("OCaml, ML ailesinden gelen; güçlü tür çıkarımı, cebirsel veri tipleri ve örüntü eşlemeyi hızlı yerel "
          "kod üretimiyle birleştiren bir dildir. Tipler çoğu zaman yazılmaz ama derleyici her şeyi denetler; "
          "modül sistemi ve funktorlar büyük programları düzenlemeyi kolaylaştırır. Jane Street'in ticaret "
          "sistemleri, Coq kanıt yardımcısı ve birçok derleyici OCaml ile yazılmıştır; OCaml 5 ile çok "
          "çekirdekli paralellik geldi."),
    pitfalls=("Tam sayı ve ondalık işleçleri ayrıdır: `+` int için, `+.` float için.",
              "`;` ifadeleri sıralar, `;;` yalnızca üst düzeyde gerekir; `let () = ...` ile ana kodu yaz.",
              "Eşitlik `=` yapısal, `==` fiziksel (aynı bellek) karşılaştırmadır.",
              "`int_of_string \"abc\"` Failure fırlatır; `int_of_string_opt` seçenek döndürür."),
    run_cmd="ocaml main.ml", toolchain="OCaml (ocaml.org)", comment="(*",
    snippets={
        "hello": r'''let () = print_endline "Merhaba, nexus!"''',
        "fibonacci": r'''let fibonacci n =
  let rec go i a b acc =
    if i = n then List.rev acc else go (i + 1) b (a + b) (a :: acc)
  in
  go 0 0 1 []

let () =
  fibonacci 10 |> List.map string_of_int |> String.concat " " |> print_endline''',
        "factorial": r'''let rec factorial n = if n <= 1 then 1 else n * factorial (n - 1)

let () = Printf.printf "10! = %d\n" (factorial 10)''',
        "primes": r'''let is_prime n =
  let rec check i = i * i > n || (n mod i <> 0 && check (i + 1)) in
  n >= 2 && check 2

let () =
  List.init 29 (fun i -> i + 2)
  |> List.filter is_prime
  |> List.map string_of_int
  |> String.concat " "
  |> print_endline''',
        "fizzbuzz": r'''let () =
  for i = 1 to 15 do
    if i mod 15 = 0 then print_endline "FizzBuzz"
    else if i mod 3 = 0 then print_endline "Fizz"
    else if i mod 5 = 0 then print_endline "Buzz"
    else print_endline (string_of_int i)
  done''',
        "reverse": r'''let reverse s =
  let n = String.length s in
  String.init n (fun i -> s.[n - 1 - i])

let () = print_endline (reverse "nexus")''',
        "sort": r'''let () =
  [5; 3; 8; 1; 9; 2]
  |> List.sort compare
  |> List.map string_of_int
  |> String.concat " "
  |> print_endline''',
        "wordcount": r'''module SMap = Map.Make (String)

let () =
  let words = String.split_on_char ' ' "elma armut elma kiraz armut elma" in
  let counts =
    List.fold_left
      (fun m w -> SMap.update w (function None -> Some 1 | Some c -> Some (c + 1)) m)
      SMap.empty words
  in
  SMap.iter (fun w c -> Printf.printf "%s: %d\n" w c) counts''',
        "class": r'''class player name score =
  object
    method describe = Printf.sprintf "%s: %d puan" name score
  end

let () =
  let p = new player "Ada" 36 in
  print_endline p#describe''',
        "file": r'''let () =
  let oc = open_out "nexus_demo.txt" in
  output_string oc "nexus\n";
  close_out oc;
  let ic = open_in "nexus_demo.txt" in
  let line = input_line ic in
  close_in ic;
  print_endline line''',
        "error": r'''let () =
  try
    let n = int_of_string "abc" in
    print_endline (string_of_int n)
  with Failure _ -> print_endline "Hata bulundu"''',
        "gcd": r'''let rec gcd a b = if b = 0 then a else gcd b (a mod b)

let () = Printf.printf "gcd(48, 18) = %d\n" (gcd 48 18)''',
        "binsearch": r'''let binary_search arr target =
  let rec go low high =
    if low > high then -1
    else
      let mid = (low + high) / 2 in
      if arr.(mid) = target then mid
      else if arr.(mid) < target then go (mid + 1) high
      else go low (mid - 1)
  in
  go 0 (Array.length arr - 1)

let () =
  Printf.printf "Bulundu: indeks %d\n" (binary_search [| 1; 3; 5; 7; 9; 11 |] 7)''',
        "palindrome": r'''let is_palindrome s =
  let n = String.length s in
  let rec check i = i >= n / 2 || (s.[i] = s.[n - 1 - i] && check (i + 1)) in
  check 0

let () =
  let word = "kayak" in
  if is_palindrome word then Printf.printf "%s bir palindrom\n" word
  else Printf.printf "%s bir palindrom degil\n" word''',
    },
    params=(
        "let () =\n  for i = @A@ to @B@ do\n    print_endline (string_of_int i)\n  done",
        "let () =\n  let total = ref 0 in\n  for i = @A@ to @B@ do\n    total := !total + i\n  done;\n"
        "  print_endline (string_of_int !total)",
        "let () =\n  for i = @A@ to @B@ do\n    if @COND@ then print_endline (string_of_int i)\n  done",
        "let () =\n  let total = ref 0 in\n  for i = @A@ to @B@ do\n    if @COND@ then total := !total + i\n  done;\n"
        "  print_endline (string_of_int !total)",
        "i mod @K@ = 0", "i mod @K@ <> 0", "@X@ && @Y@"),
    syntax={
        "yorum": "(* blok yorum; OCaml'da satır yorumu yoktur *)",
        "degisken": "let count = 0\nlet name = \"Ada\"\nlet counter = ref 0  (* değiştirilebilir *)",
        "fonksiyon": "let square x = x * x",
        "kosul": "if x > 0 then print_endline \"pozitif\" else print_endline \"pozitif degil\"",
        "dongu_for": "for i = 1 to 10 do\n  print_endline (string_of_int i)\ndone",
        "dongu_while": "while !n > 0 do\n  decr n\ndone",
        "liste": "let list = [1; 2; 3]\nlet list2 = 0 :: list",
        "sozluk": "module SMap = Map.Make (String)\nlet ages = SMap.(empty |> add \"Ada\" 36)",
        "sinif": "type point = { x : int; y : int }\nlet p = { x = 1; y = 2 }",
        "hata": "try risky () with\n| Not_found -> print_endline \"yok\"\n| Failure msg -> print_endline msg",
        "import": "open Printf",
        "lambda": "let square = fun x -> x * x",
    },
    keywords="let rec in match with fun function type module struct sig open begin end done mutable",
    builtins="print_endline print_string Printf.printf List.map List.filter List.fold_left String.concat "
             "string_of_int int_of_string Array Hashtbl Map.Make ref",
    signatures=("let () =", "let rec ", "|> List.map", "print_endline ", "Printf.printf \""),
)

SML = ek(
    "sml", "Standard ML", ("standard ml", "sml", "sml nj", "mlton", "poly ml"),
    year=1983, creator="Robin Milner ve Edinburgh Üniversitesi ekibi (tanım: 1990, 1997)",
    paradigm="fonksiyonel, modüler (yapılar, imzalar, funktorlar)",
    typing="statik, güçlü, Hindley-Milner tür çıkarımı; matematiksel olarak tanımlı dil",
    execution="derlenir (MLton, Poly/ML) ya da etkileşimli (SML/NJ)",
    memory="çöp toplayıcı",
    used_for="programlama dilleri eğitimi ve araştırması, teorem kanıtlayıcılar (HOL, Isabelle), derleyiciler",
    tooling="SML/NJ, MLton, Poly/ML, Moscow ML, smlfmt",
    ext=".sml", version="SML '97 (Basis Library)",
    card=("Standard ML, tanımı biçimsel olarak (matematiksel anlambilimle) yapılmış az sayıdaki dilden biridir. "
          "Tür çıkarımı, örüntü eşleme, cebirsel veri tipleri ve güçlü bir modül sistemi sunar; OCaml, F# ve "
          "Haskell'i etkilemiştir. Üniversitelerde programlama dilleri dersinde ve HOL, Isabelle gibi teorem "
          "kanıtlayıcılarında kullanılır; MLton bütün programı optimize eden hızlı bir derleyicidir."),
    pitfalls=("Eksi işareti `~` ile yazılır: `~1`; `Int.toString ~5` sonucu \"~5\" olur.",
              "`Int.fromString \"abc\"` hata fırlatmaz, `NONE` döndürür.",
              "Basis kütüphanesinde liste sıralama yoktur (SML/NJ'de ListMergeSort var); taşınabilir kod için kendin yaz."),
    run_cmd="mlton main.sml && ./main", toolchain="MLton ya da SML/NJ (sml main.sml)", comment="(*",
    snippets={
        "hello": r'''val () = print "Merhaba, nexus!\n"''',
        "fibonacci": r'''fun fibonacci n =
  let
    fun go 0 _ _ acc = List.rev acc
      | go k a b acc = go (k - 1) b (a + b) (a :: acc)
  in
    go n 0 1 []
  end

val () = print (String.concatWith " " (map Int.toString (fibonacci 10)) ^ "\n")''',
        "factorial": r'''fun factorial n = if n <= 1 then 1 else n * factorial (n - 1)

val () = print ("10! = " ^ Int.toString (factorial 10) ^ "\n")''',
        "primes": r'''fun isPrime n =
  let
    fun check i = i * i > n orelse (n mod i <> 0 andalso check (i + 1))
  in
    n >= 2 andalso check 2
  end

val primes = List.filter isPrime (List.tabulate (29, fn i => i + 2))
val () = print (String.concatWith " " (map Int.toString primes) ^ "\n")''',
        "fizzbuzz": r'''fun fizz i =
  if i mod 15 = 0 then "FizzBuzz"
  else if i mod 3 = 0 then "Fizz"
  else if i mod 5 = 0 then "Buzz"
  else Int.toString i

val () = List.app (fn i => print (fizz i ^ "\n")) (List.tabulate (15, fn i => i + 1))''',
        "reverse": r'''val () = print (String.implode (List.rev (String.explode "nexus")) ^ "\n")''',
        "sort": r'''fun insert (x, []) = [x]
  | insert (x, y :: ys) = if x <= y then x :: y :: ys else y :: insert (x, ys)

fun sort xs = List.foldl insert [] xs

val () = print (String.concatWith " " (map Int.toString (sort [5, 3, 8, 1, 9, 2])) ^ "\n")''',
        "wordcount": r'''fun insertStr (x : string, []) = [x]
  | insertStr (x, y :: ys) = if x <= y then x :: y :: ys else y :: insertStr (x, ys)

fun count (w, []) = [(w, 1)]
  | count (w, (k, c) :: rest) =
      if w = k then (k, c + 1) :: rest else (k, c) :: count (w, rest)

val words = String.tokens (fn c => c = #" ") "elma armut elma kiraz armut elma"
val counts = List.foldl count [] words
val keys = List.foldl insertStr [] (map #1 counts)

fun countOf k = #2 (valOf (List.find (fn (w, _) => w = k) counts))

val () = List.app (fn k => print (k ^ ": " ^ Int.toString (countOf k) ^ "\n")) keys''',
        "class": r'''type player = {name : string, score : int}

fun describe ({name, score} : player) = name ^ ": " ^ Int.toString score ^ " puan"

val () = print (describe {name = "Ada", score = 36} ^ "\n")''',
        "file": r'''val () =
  let
    val out = TextIO.openOut "nexus_demo.txt"
    val () = TextIO.output (out, "nexus\n")
    val () = TextIO.closeOut out
    val ins = TextIO.openIn "nexus_demo.txt"
    val line = TextIO.inputLine ins
    val () = TextIO.closeIn ins
  in
    case line of
      SOME l => print l
    | NONE => ()
  end''',
        "error": r'''exception ParseError

fun parse s = case Int.fromString s of SOME n => n | NONE => raise ParseError

val () = print (Int.toString (parse "abc") ^ "\n") handle ParseError => print "Hata bulundu\n"''',
        "gcd": r'''fun gcd (a, 0) = a
  | gcd (a, b) = gcd (b, a mod b)

val () = print ("gcd(48, 18) = " ^ Int.toString (gcd (48, 18)) ^ "\n")''',
        "binsearch": r'''val data = Vector.fromList [1, 3, 5, 7, 9, 11]

fun search (low, high, target) =
  if low > high then ~1
  else
    let
      val mid = (low + high) div 2
      val v = Vector.sub (data, mid)
    in
      if v = target then mid
      else if v < target then search (mid + 1, high, target)
      else search (low, mid - 1, target)
    end

val () = print ("Bulundu: indeks " ^ Int.toString (search (0, Vector.length data - 1, 7)) ^ "\n")''',
        "palindrome": r'''val word = "kayak"
val rev = String.implode (List.rev (String.explode word))

val () =
  if word = rev then print (word ^ " bir palindrom\n")
  else print (word ^ " bir palindrom degil\n")''',
    },
    params=(
        "fun loop i = if i > @B@ then () else (print (Int.toString i ^ \"\\n\"); loop (i + 1))\n\nval () = loop @A@",
        "fun sum (i, acc) = if i > @B@ then acc else sum (i + 1, acc + i)\n\n"
        "val () = print (Int.toString (sum (@A@, 0)) ^ \"\\n\")",
        "fun loop i =\n  if i > @B@ then ()\n  else ((if @COND@ then print (Int.toString i ^ \"\\n\") else ()); loop (i + 1))\n\n"
        "val () = loop @A@",
        "fun sum (i, acc) = if i > @B@ then acc else sum (i + 1, if @COND@ then acc + i else acc)\n\n"
        "val () = print (Int.toString (sum (@A@, 0)) ^ \"\\n\")",
        "i mod @K@ = 0", "i mod @K@ <> 0", "@X@ andalso @Y@"),
    syntax={
        "yorum": "(* blok yorum *)",
        "degisken": "val count = 0\nval counter = ref 0  (* değiştirilebilir *)",
        "fonksiyon": "fun square x = x * x",
        "kosul": "if x > 0 then print \"pozitif\\n\" else print \"pozitif degil\\n\"",
        "dongu_while": "while !n > 0 do n := !n - 1",
        "liste": "val list = [1, 2, 3]\nval list2 = 0 :: list",
        "sinif": "datatype shape = Circle of real | Square of real",
        "hata": "(risky ()) handle Fail msg => print msg",
        "import": "open TextIO",
        "lambda": "val square = fn x => x * x",
    },
    keywords="fun val let in end fn datatype type case of handle raise exception structure signature "
             "functor andalso orelse",
    builtins="print Int.toString Int.fromString List.map List.filter List.foldl String.concatWith "
             "String.explode String.implode TextIO Vector List.app valOf",
    signatures=("val () = print", "fun ", "andalso", "orelse", "Int.toString"),
)

ERLANG = ek(
    "erlang", "Erlang", ("erlang", "erlang otp", "erlang dili", "escript"),
    year=1986, creator="Joe Armstrong, Robert Virding ve Mike Williams (Ericsson)",
    paradigm="fonksiyonel, eşzamanlı (aktör modeli), hata toleranslı",
    typing="dinamik, güçlü; isteğe bağlı tip belirtimleri (-spec) ve Dialyzer ile denetim",
    execution="BEAM sanal makinesinde bayt kod (JIT destekli)",
    memory="süreç başına ayrı yığın ve çöp toplayıcı; süreçler bellek paylaşmaz",
    used_for="telekom anahtarları, mesajlaşma (WhatsApp, RabbitMQ), dağıtık ve yüksek erişilebilir sistemler",
    tooling="erlc / erl, escript, rebar3 (derleme ve paket), OTP kütüphanesi, Observer, Dialyzer",
    ext=".erl", version="Erlang/OTP 26+",
    card=("Erlang, Ericsson'un telefon santralleri için geliştirdiği, milyonlarca hafif süreci aynı anda "
          "çalıştırabilen fonksiyonel ve eşzamanlı bir dildir. Süreçler bellek paylaşmaz, mesajlaşarak haberleşir; "
          "'bırak çöksün' felsefesiyle gözetmen (supervisor) ağaçları hataları otomatik toparlar. WhatsApp, "
          "RabbitMQ ve CouchDB Erlang üzerine kuruludur; Elixir ve Gleam de aynı BEAM sanal makinesinde çalışır."),
    pitfalls=("Değişkenler büyük harfle başlar ve bir kez bağlanır; `X = X + 1` hata verir.",
              "Metinler varsayılan olarak karakter listesidir (\"abc\" = [97,98,99]); binary için `<<\"abc\">>` kullan.",
              "Cümleler `,` ile, fonksiyon dalları `;` ile, fonksiyon `.` ile biter.",
              "Listeler 1 tabanlıdır: `lists:nth(1, L)` ilk elemandır."),
    run_cmd="escript main.erl", toolchain="Erlang/OTP (escript)", comment="%", index_base=1,
    snippets={
        "hello": r'''#!/usr/bin/env escript
main(_) ->
    io:format("Merhaba, nexus!~n").''',
        "fibonacci": r'''#!/usr/bin/env escript
fib(0, _, _, Acc) -> lists:reverse(Acc);
fib(N, A, B, Acc) -> fib(N - 1, B, A + B, [A | Acc]).

main(_) ->
    Seq = fib(10, 0, 1, []),
    io:format("~s~n", [lists:join(" ", [integer_to_list(X) || X <- Seq])]).''',
        "factorial": r'''#!/usr/bin/env escript
factorial(N) when N =< 1 -> 1;
factorial(N) -> N * factorial(N - 1).

main(_) ->
    io:format("10! = ~p~n", [factorial(10)]).''',
        "primes": r'''#!/usr/bin/env escript
is_prime(N) when N < 2 -> false;
is_prime(N) -> lists:all(fun(I) -> N rem I =/= 0 end, lists:seq(2, trunc(math:sqrt(N)))).

main(_) ->
    Primes = [integer_to_list(N) || N <- lists:seq(2, 30), is_prime(N)],
    io:format("~s~n", [lists:join(" ", Primes)]).''',
        "fizzbuzz": r'''#!/usr/bin/env escript
fizz(I) when I rem 15 =:= 0 -> "FizzBuzz";
fizz(I) when I rem 3 =:= 0 -> "Fizz";
fizz(I) when I rem 5 =:= 0 -> "Buzz";
fizz(I) -> integer_to_list(I).

main(_) ->
    lists:foreach(fun(I) -> io:format("~s~n", [fizz(I)]) end, lists:seq(1, 15)).''',
        "reverse": r'''#!/usr/bin/env escript
main(_) ->
    io:format("~s~n", [lists:reverse("nexus")]).''',
        "sort": r'''#!/usr/bin/env escript
main(_) ->
    Sorted = lists:sort([5, 3, 8, 1, 9, 2]),
    io:format("~s~n", [lists:join(" ", [integer_to_list(X) || X <- Sorted])]).''',
        "wordcount": r'''#!/usr/bin/env escript
main(_) ->
    Words = string:split("elma armut elma kiraz armut elma", " ", all),
    Counts = lists:foldl(fun(W, M) -> maps:update_with(W, fun(C) -> C + 1 end, 1, M) end, #{}, Words),
    lists:foreach(fun({W, C}) -> io:format("~s: ~p~n", [W, C]) end, lists:sort(maps:to_list(Counts))).''',
        "class": r'''#!/usr/bin/env escript
-record(player, {name, score}).

describe(#player{name = Name, score = Score}) ->
    io_lib:format("~s: ~p puan", [Name, Score]).

main(_) ->
    io:format("~s~n", [describe(#player{name = "Ada", score = 36})]).''',
        "file": r'''#!/usr/bin/env escript
main(_) ->
    ok = file:write_file("nexus_demo.txt", "nexus\n"),
    {ok, Bin} = file:read_file("nexus_demo.txt"),
    io:format("~s~n", [string:trim(Bin)]).''',
        "error": r'''#!/usr/bin/env escript
main(_) ->
    try list_to_integer("abc") of
        N -> io:format("~p~n", [N])
    catch
        error:badarg -> io:format("Hata bulundu~n")
    end.''',
        "gcd": r'''#!/usr/bin/env escript
gcd(A, 0) -> A;
gcd(A, B) -> gcd(B, A rem B).

main(_) ->
    io:format("gcd(48, 18) = ~p~n", [gcd(48, 18)]).''',
        "binsearch": r'''#!/usr/bin/env escript
search(T, Target, Low, High) when Low =< High ->
    Mid = (Low + High) div 2,
    case element(Mid, T) of
        Target -> Mid;
        V when V < Target -> search(T, Target, Mid + 1, High);
        _ -> search(T, Target, Low, Mid - 1)
    end;
search(_, _, _, _) -> -1.

main(_) ->
    T = {1, 3, 5, 7, 9, 11},
    io:format("Bulundu: indeks ~p~n", [search(T, 7, 1, tuple_size(T))]).''',
        "palindrome": r'''#!/usr/bin/env escript
main(_) ->
    Word = "kayak",
    case Word =:= lists:reverse(Word) of
        true -> io:format("~s bir palindrom~n", [Word]);
        false -> io:format("~s bir palindrom degil~n", [Word])
    end.''',
    },
    params=(
        "#!/usr/bin/env escript\nmain(_) ->\n    lists:foreach(fun(I) -> io:format(\"~p~n\", [I]) end, lists:seq(@A@, @B@)).",
        "#!/usr/bin/env escript\nmain(_) ->\n    io:format(\"~p~n\", [lists:sum(lists:seq(@A@, @B@))]).",
        "#!/usr/bin/env escript\nmain(_) ->\n    _ = [io:format(\"~p~n\", [I]) || I <- lists:seq(@A@, @B@), @COND@],\n    ok.",
        "#!/usr/bin/env escript\nmain(_) ->\n    io:format(\"~p~n\", [lists:sum([I || I <- lists:seq(@A@, @B@), @COND@])]).",
        "I rem @K@ =:= 0", "I rem @K@ =/= 0", "@X@ andalso @Y@"),
    syntax={
        "yorum": "% satır yorumu",
        "degisken": "Count = 0,\nName = \"Ada\",",
        "sabit": "-define(MAX_SIZE, 100).",
        "fonksiyon": "square(X) -> X * X.",
        "kosul": "case X > 0 of\n    true -> io:format(\"pozitif~n\");\n    false -> io:format(\"pozitif degil~n\")\nend",
        "dongu_for": "lists:foreach(fun(I) -> io:format(\"~p~n\", [I]) end, lists:seq(1, 10))",
        "liste": "List = [1, 2, 3],\nList2 = [0 | List],",
        "sozluk": "Ages = #{\"Ada\" => 36},\nAge = maps:get(\"Ada\", Ages),",
        "sinif": "-record(point, {x = 0, y = 0}).",
        "hata": "try risky() of\n    R -> R\ncatch\n    error:Reason -> {error, Reason}\nend",
        "import": "-module(main).\n-export([start/0]).",
        "lambda": "Square = fun(X) -> X * X end,",
    },
    keywords="fun end case of receive after when try catch module export record define spawn",
    builtins="io:format lists:map lists:filter lists:foldl lists:seq lists:sort lists:reverse maps "
             "integer_to_list list_to_integer self spawn",
    signatures=("io:format(", "-module(", "-export([", "lists:seq(", "~n\""),
)

ELM = ek(
    "elm", "Elm", ("elm", "elm lang", "elm dili", "elm language"),
    year=2012, creator="Evan Czaplicki",
    paradigm="saf fonksiyonel; Elm Mimarisi (Model-View-Update)",
    typing="statik, güçlü, tür çıkarımlı; null ve çalışma anı istisnası yok (Maybe/Result)",
    execution="JavaScript'e derlenir — tarayıcıda çalışır",
    memory="JavaScript çöp toplayıcısı",
    used_for="güvenilir web önyüzleri, tek sayfa uygulamaları",
    tooling="elm (make, reactor, repl, install), elm-format, elm-test, elm-review",
    ext=".elm", version="Elm 0.19.1",
    card=("Elm, web önyüzleri için tasarlanmış saf fonksiyonel bir dildir ve JavaScript'e derlenir. Tip sistemi "
          "sayesinde pratikte çalışma anı hatası üretmez; null yerine Maybe, istisna yerine Result kullanılır. "
          "Uygulamalar Model-View-Update düzeniyle kurulur ve bu 'Elm Mimarisi' Redux gibi kütüphaneleri "
          "etkilemiştir. Derleyicinin dostça hata mesajlarıyla ünlüdür."),
    pitfalls=("Elm tarayıcıda çalışır: konsola yazmak yerine `Html.text` ile sayfaya yazar; dosya sistemine erişemez.",
              "Tam sayı bölme `//`, kalan `modBy bölen sayı` biçimindedir (argüman sırası ters gelir).",
              "Yan etkiler yalnızca Cmd/Sub ile yapılır; doğrudan HTTP ya da rastgele sayı çağrılamaz."),
    run_cmd="elm make src/Main.elm --output=main.html", toolchain="Elm derleyicisi (elm-lang.org)",
    comment="--", filename="Main.elm",
    snippets={
        "hello": r'''module Main exposing (main)

import Html exposing (text)


main =
    text "Merhaba, nexus!"''',
        "fibonacci": r'''module Main exposing (main)

import Html exposing (text)


fibonacci : Int -> List Int
fibonacci n =
    let
        go k a b acc =
            if k == 0 then
                List.reverse acc

            else
                go (k - 1) b (a + b) (a :: acc)
    in
    go n 0 1 []


main =
    text (String.join " " (List.map String.fromInt (fibonacci 10)))''',
        "factorial": r'''module Main exposing (main)

import Html exposing (text)


factorial : Int -> Int
factorial n =
    if n <= 1 then
        1

    else
        n * factorial (n - 1)


main =
    text ("10! = " ++ String.fromInt (factorial 10))''',
        "primes": r'''module Main exposing (main)

import Html exposing (text)


isPrime : Int -> Bool
isPrime n =
    n >= 2 && List.all (\i -> modBy i n /= 0) (List.range 2 (floor (sqrt (toFloat n))))


main =
    List.range 2 30
        |> List.filter isPrime
        |> List.map String.fromInt
        |> String.join " "
        |> text''',
        "fizzbuzz": r'''module Main exposing (main)

import Html exposing (pre, text)


fizz : Int -> String
fizz i =
    if modBy 15 i == 0 then
        "FizzBuzz"

    else if modBy 3 i == 0 then
        "Fizz"

    else if modBy 5 i == 0 then
        "Buzz"

    else
        String.fromInt i


main =
    pre [] [ text (String.join "\n" (List.map fizz (List.range 1 15))) ]''',
        "reverse": r'''module Main exposing (main)

import Html exposing (text)


main =
    text (String.reverse "nexus")''',
        "sort": r'''module Main exposing (main)

import Html exposing (text)


main =
    text (String.join " " (List.map String.fromInt (List.sort [ 5, 3, 8, 1, 9, 2 ])))''',
        "wordcount": r'''module Main exposing (main)

import Dict exposing (Dict)
import Html exposing (pre, text)


counts : Dict String Int
counts =
    String.words "elma armut elma kiraz armut elma"
        |> List.foldl (\w d -> Dict.update w (\c -> Just (Maybe.withDefault 0 c + 1)) d) Dict.empty


main =
    pre []
        [ Dict.toList counts
            |> List.map (\( w, c ) -> w ++ ": " ++ String.fromInt c)
            |> String.join "\n"
            |> text
        ]''',
        "class": r'''module Main exposing (main)

import Html exposing (text)


type alias Player =
    { name : String, score : Int }


describe : Player -> String
describe p =
    p.name ++ ": " ++ String.fromInt p.score ++ " puan"


main =
    text (describe { name = "Ada", score = 36 })''',
        "error": r'''module Main exposing (main)

import Html exposing (text)


main =
    case String.toInt "abc" of
        Just n ->
            text (String.fromInt n)

        Nothing ->
            text "Hata bulundu"''',
        "gcd": r'''module Main exposing (main)

import Html exposing (text)


gcd : Int -> Int -> Int
gcd a b =
    if b == 0 then
        a

    else
        gcd b (modBy b a)


main =
    text ("gcd(48, 18) = " ++ String.fromInt (gcd 48 18))''',
        "binsearch": r'''module Main exposing (main)

import Array exposing (Array)
import Html exposing (text)


search : Array Int -> Int -> Int -> Int -> Int
search arr target low high =
    if low > high then
        -1

    else
        let
            mid =
                (low + high) // 2

            v =
                Array.get mid arr |> Maybe.withDefault 0
        in
        if v == target then
            mid

        else if v < target then
            search arr target (mid + 1) high

        else
            search arr target low (mid - 1)


main =
    let
        arr =
            Array.fromList [ 1, 3, 5, 7, 9, 11 ]
    in
    text ("Bulundu: indeks " ++ String.fromInt (search arr 7 0 (Array.length arr - 1)))''',
        "palindrome": r'''module Main exposing (main)

import Html exposing (text)


main =
    let
        word =
            "kayak"
    in
    if word == String.reverse word then
        text (word ++ " bir palindrom")

    else
        text (word ++ " bir palindrom degil")''',
    },
    omits={"file": "Elm tarayıcıda çalışır ve dosya sistemine erişemez; dosya işleri ports ya da HTTP ile yapılır."},
    notes={"hello": "Elm çıktıyı konsola değil sayfaya yazar (Html.text).",
           "error": "Elm'de istisna yoktur; geçersiz dönüşüm Maybe/Result ile ele alınır."},
    params=(
        "module Main exposing (main)\n\nimport Html exposing (pre, text)\n\n\nmain =\n"
        "    pre [] [ text (String.join \"\\n\" (List.map String.fromInt (List.range @A@ @B@))) ]",
        "module Main exposing (main)\n\nimport Html exposing (text)\n\n\nmain =\n"
        "    text (String.fromInt (List.sum (List.range @A@ @B@)))",
        "module Main exposing (main)\n\nimport Html exposing (pre, text)\n\n\nmain =\n    List.range @A@ @B@\n"
        "        |> List.filter (\\i -> @COND@)\n        |> List.map String.fromInt\n        |> String.join \"\\n\"\n"
        "        |> text\n        |> List.singleton\n        |> pre []",
        "module Main exposing (main)\n\nimport Html exposing (text)\n\n\nmain =\n    List.range @A@ @B@\n"
        "        |> List.filter (\\i -> @COND@)\n        |> List.sum\n        |> String.fromInt\n        |> text",
        "modBy @K@ i == 0", "modBy @K@ i /= 0", "@X@ && @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n{- blok yorum -}",
        "degisken": "count =\n    0",
        "fonksiyon": "square : Int -> Int\nsquare x =\n    x * x",
        "kosul": "if x > 0 then\n    \"pozitif\"\n\nelse\n    \"pozitif degil\"",
        "liste": "numbers =\n    [ 1, 2, 3 ]",
        "sozluk": "ages =\n    Dict.fromList [ ( \"Ada\", 36 ) ]",
        "sinif": "type alias Point =\n    { x : Float, y : Float }",
        "hata": "case String.toInt s of\n    Just n ->\n        n\n\n    Nothing ->\n        0",
        "import": "import Html exposing (div, text)",
        "lambda": "List.map (\\x -> x * 2) numbers",
    },
    keywords="module exposing import type alias case of let in if then else port",
    builtins="Html text div List.map List.filter List.foldl String.fromInt String.toInt Maybe Result Dict "
             "Array Cmd Sub",
    signatures=("module Main exposing (main)", "import Html exposing", "type alias ", "String.fromInt",
                "Maybe.withDefault"),
)

PURESCRIPT = ek(
    "purescript", "PureScript", ("purescript", "pure script", "purs"),
    year=2013, creator="Phil Freeman",
    paradigm="saf fonksiyonel (Haskell benzeri), katı (eager) değerlendirme",
    typing="statik, güçlü; tür sınıfları, satır polimorfizmi (row polymorphism), yüksek mertebe tipler",
    execution="JavaScript'e derlenir (Node.js ya da tarayıcı); alternatif arka uçlar da var",
    memory="JavaScript çöp toplayıcısı",
    used_for="tip güvenli web önyüzleri (Halogen), Node.js servisleri",
    tooling="purs derleyicisi, spago (paket ve derleme), Pursuit (belge arama), purs-tidy",
    ext=".purs", version="PureScript 0.15",
    card=("PureScript, Haskell'den esinlenen ama JavaScript'e derlenen saf fonksiyonel bir dildir. Tür sınıfları, "
          "satır polimorfizmiyle esnek kayıt tipleri ve Effect monadıyla yan etki denetimi sunar; değerlendirme "
          "Haskell'den farklı olarak katıdır (lazy değil). Halogen gibi kütüphanelerle web arayüzleri yazılır, "
          "JavaScript koduyla FFI üzerinden kolayca konuşur."),
    pitfalls=("`Data.Array.range 2 1` azalan dizi `[2, 1]` döndürür; boş aralık beklersen ayrıca denetle.",
              "Prelude çok küçüktür: `Data.Array`, `Data.String`, `Data.Map` gibi modülleri ayrıca içe aktar.",
              "Yan etkiler `Effect` içinde yazılır; `log` sonucu `Effect Unit`tir."),
    run_cmd="spago run", toolchain="purs + spago (Node.js)", comment="--", filename="Main.purs",
    snippets={
        "hello": r'''module Main where

import Prelude
import Effect (Effect)
import Effect.Console (log)

main :: Effect Unit
main = log "Merhaba, nexus!"''',
        "fibonacci": r'''module Main where

import Prelude
import Data.Array (reverse, (:))
import Data.String (joinWith)
import Effect (Effect)
import Effect.Console (log)

fibonacci :: Int -> Array Int
fibonacci n = reverse (go n 0 1 [])
  where
  go 0 _ _ acc = acc
  go k a b acc = go (k - 1) b (a + b) (a : acc)

main :: Effect Unit
main = log (joinWith " " (map show (fibonacci 10)))''',
        "factorial": r'''module Main where

import Prelude
import Effect (Effect)
import Effect.Console (log)

factorial :: Int -> Int
factorial n = if n <= 1 then 1 else n * factorial (n - 1)

main :: Effect Unit
main = log ("10! = " <> show (factorial 10))''',
        "primes": r'''module Main where

import Prelude
import Data.Array (all, filter, range)
import Data.String (joinWith)
import Effect (Effect)
import Effect.Console (log)

isPrime :: Int -> Boolean
isPrime n = n >= 2 && all (\i -> n `mod` i /= 0) (filter (\i -> i * i <= n) (range 2 n))

main :: Effect Unit
main = log (joinWith " " (map show (filter isPrime (range 2 30))))''',
        "fizzbuzz": r'''module Main where

import Prelude
import Data.Array (range)
import Data.Foldable (for_)
import Effect (Effect)
import Effect.Console (log)

fizz :: Int -> String
fizz i
  | i `mod` 15 == 0 = "FizzBuzz"
  | i `mod` 3 == 0 = "Fizz"
  | i `mod` 5 == 0 = "Buzz"
  | otherwise = show i

main :: Effect Unit
main = for_ (range 1 15) (log <<< fizz)''',
        "reverse": r'''module Main where

import Prelude
import Data.Array (reverse)
import Data.String.CodeUnits (fromCharArray, toCharArray)
import Effect (Effect)
import Effect.Console (log)

main :: Effect Unit
main = log (fromCharArray (reverse (toCharArray "nexus")))''',
        "sort": r'''module Main where

import Prelude
import Data.Array (sort)
import Data.String (joinWith)
import Effect (Effect)
import Effect.Console (log)

main :: Effect Unit
main = log (joinWith " " (map show (sort [5, 3, 8, 1, 9, 2])))''',
        "wordcount": r'''module Main where

import Prelude
import Data.Foldable (foldl, for_)
import Data.Map as Map
import Data.Maybe (fromMaybe)
import Data.String (Pattern(..), split)
import Data.Tuple (Tuple(..))
import Effect (Effect)
import Effect.Console (log)

main :: Effect Unit
main = do
  let
    words = split (Pattern " ") "elma armut elma kiraz armut elma"
    counts = foldl (\m w -> Map.insert w (fromMaybe 0 (Map.lookup w m) + 1) m) Map.empty words
  for_ (Map.toUnfoldable counts :: Array (Tuple String Int)) \(Tuple w c) ->
    log (w <> ": " <> show c)''',
        "class": r'''module Main where

import Prelude
import Effect (Effect)
import Effect.Console (log)

type Player = { name :: String, score :: Int }

describe :: Player -> String
describe p = p.name <> ": " <> show p.score <> " puan"

main :: Effect Unit
main = log (describe { name: "Ada", score: 36 })''',
        "file": r'''module Main where

import Prelude
import Data.String (trim)
import Effect (Effect)
import Effect.Console (log)
import Node.Encoding (Encoding(..))
import Node.FS.Sync (readTextFile, writeTextFile)

main :: Effect Unit
main = do
  writeTextFile UTF8 "nexus_demo.txt" "nexus\n"
  content <- readTextFile UTF8 "nexus_demo.txt"
  log (trim content)''',
        "error": r'''module Main where

import Prelude
import Data.Int (fromString)
import Data.Maybe (Maybe(..))
import Effect (Effect)
import Effect.Console (log)

main :: Effect Unit
main = case fromString "abc" of
  Just n -> log (show n)
  Nothing -> log "Hata bulundu"''',
        "gcd": r'''module Main where

import Prelude
import Effect (Effect)
import Effect.Console (log)

gcdOf :: Int -> Int -> Int
gcdOf a b = if b == 0 then a else gcdOf b (a `mod` b)

main :: Effect Unit
main = log ("gcd(48, 18) = " <> show (gcdOf 48 18))''',
        "binsearch": r'''module Main where

import Prelude
import Data.Array (index, length)
import Data.Maybe (fromMaybe)
import Effect (Effect)
import Effect.Console (log)

search :: Array Int -> Int -> Int -> Int -> Int
search arr target low high
  | low > high = -1
  | otherwise =
      let
        mid = (low + high) / 2
        v = fromMaybe 0 (index arr mid)
      in
        if v == target then mid
        else if v < target then search arr target (mid + 1) high
        else search arr target low (mid - 1)

main :: Effect Unit
main = do
  let arr = [1, 3, 5, 7, 9, 11]
  log ("Bulundu: indeks " <> show (search arr 7 0 (length arr - 1)))''',
        "palindrome": r'''module Main where

import Prelude
import Data.Array (reverse)
import Data.String.CodeUnits (fromCharArray, toCharArray)
import Effect (Effect)
import Effect.Console (log)

main :: Effect Unit
main = do
  let word = "kayak"
  if word == fromCharArray (reverse (toCharArray word))
    then log (word <> " bir palindrom")
    else log (word <> " bir palindrom degil")''',
    },
    notes={"file": "node-fs paketi gerekir (spago install node-fs).",
           "error": "fromString hata fırlatmaz, Maybe döndürür; istisna için Effect.Exception kullanılır."},
    params=(
        "module Main where\n\nimport Prelude\nimport Data.Array (range)\nimport Data.Foldable (for_)\n"
        "import Effect (Effect)\nimport Effect.Console (log)\n\nmain :: Effect Unit\n"
        "main = for_ (range @A@ @B@) \\i -> log (show i)",
        "module Main where\n\nimport Prelude\nimport Data.Array (range)\nimport Data.Foldable (sum)\n"
        "import Effect (Effect)\nimport Effect.Console (log)\n\nmain :: Effect Unit\n"
        "main = log (show (sum (range @A@ @B@)))",
        "module Main where\n\nimport Prelude\nimport Data.Array (filter, range)\nimport Data.Foldable (for_)\n"
        "import Effect (Effect)\nimport Effect.Console (log)\n\nmain :: Effect Unit\n"
        "main = for_ (filter (\\i -> @COND@) (range @A@ @B@)) \\i -> log (show i)",
        "module Main where\n\nimport Prelude\nimport Data.Array (filter, range)\nimport Data.Foldable (sum)\n"
        "import Effect (Effect)\nimport Effect.Console (log)\n\nmain :: Effect Unit\n"
        "main = log (show (sum (filter (\\i -> @COND@) (range @A@ @B@))))",
        "i `mod` @K@ == 0", "i `mod` @K@ /= 0", "@X@ && @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n{- blok yorum -}",
        "degisken": "let count = 0",
        "fonksiyon": "square :: Int -> Int\nsquare x = x * x",
        "kosul": "if x > 0 then \"pozitif\" else \"pozitif degil\"",
        "liste": "numbers = [1, 2, 3]",
        "sozluk": "ages = Map.fromFoldable [Tuple \"Ada\" 36]",
        "sinif": "type Point = { x :: Number, y :: Number }",
        "hata": "case fromString s of\n  Just n -> n\n  Nothing -> 0",
        "import": "import Data.Array (filter, range)",
        "lambda": "map (\\x -> x * 2) numbers",
    },
    keywords="module where import data type newtype class instance let in case of do forall foreign",
    builtins="log show map filter foldl Effect Unit Array Maybe Just Nothing Tuple joinWith range",
    signatures=("main :: Effect Unit", "import Effect.Console (log)", "import Prelude", "<> show "),
)

RESCRIPT = ek(
    "rescript", "ReScript", ("rescript", "re script", "bucklescript"),
    year=2020, creator="Hongbo Zhang ve ReScript ekibi (BuckleScript ve Reason'dan evrildi)",
    paradigm="fonksiyonel öncelikli, emredici özelliklerle; JavaScript ekosistemine odaklı",
    typing="statik, güçlü, tür çıkarımlı (OCaml tip sistemi); varyantlar ve örüntü eşleme",
    execution="okunabilir JavaScript'e derlenir — Node.js ya da tarayıcı",
    memory="JavaScript çöp toplayıcısı",
    used_for="React arayüzleri (@rescript/react), tip güvenli JavaScript kodu",
    tooling="rescript derleyicisi (npm), rescript-vscode, @rescript/core, @rescript/react",
    ext=".res", version="ReScript 11",
    card=("ReScript, OCaml'ın tip sistemini JavaScript'e benzeyen bir sözdizimiyle sunan ve çok hızlı derleyip "
          "okunabilir JavaScript üreten bir dildir. Varyant tipleri, örüntü eşleme ve null'suz option tipiyle "
          "çalışma anı hatalarını azaltır; npm paketlerini FFI bildirimleriyle doğrudan kullanır. Özellikle "
          "React arayüzlerinde tercih edilir; BuckleScript ve ReasonML'in devamıdır."),
    pitfalls=("Tam sayı ve ondalık işleçleri ayrıdır: `+` int, `+.` float; birleştirme `++` ile yapılır.",
              "Değiştirilebilir değişken için `ref` kullanılır: `let x = ref(0)`, `x := x.contents + 1`.",
              "Sürüm ve @rescript/core kullanımına göre `arr[i]` option ya da doğrudan değer döndürebilir; emin olmak için `Belt.Array.getUnsafe` kullan."),
    run_cmd="npx rescript && node src/Main.res.js", toolchain="rescript (npm) + Node.js", comment="//",
    filename="Main.res",
    snippets={
        "hello": r'''Js.log("Merhaba, nexus!")''',
        "fibonacci": r'''let fibonacci = n => {
  let seq = []
  let a = ref(0)
  let b = ref(1)
  for _i in 1 to n {
    Js.Array2.push(seq, a.contents)->ignore
    let t = a.contents + b.contents
    a := b.contents
    b := t
  }
  seq
}

Js.log(fibonacci(10)->Js.Array2.map(Belt.Int.toString)->Js.Array2.joinWith(" "))''',
        "factorial": r'''let rec factorial = n => n <= 1 ? 1 : n * factorial(n - 1)

Js.log("10! = " ++ Belt.Int.toString(factorial(10)))''',
        "primes": r'''let isPrime = n => {
  if n < 2 {
    false
  } else {
    let result = ref(true)
    let i = ref(2)
    while result.contents && i.contents * i.contents <= n {
      if mod(n, i.contents) == 0 {
        result := false
      }
      i := i.contents + 1
    }
    result.contents
  }
}

let primes = Belt.Array.range(2, 30)->Js.Array2.filter(isPrime)
Js.log(primes->Js.Array2.map(Belt.Int.toString)->Js.Array2.joinWith(" "))''',
        "fizzbuzz": r'''for i in 1 to 15 {
  if mod(i, 15) == 0 {
    Js.log("FizzBuzz")
  } else if mod(i, 3) == 0 {
    Js.log("Fizz")
  } else if mod(i, 5) == 0 {
    Js.log("Buzz")
  } else {
    Js.log(i)
  }
}''',
        "reverse": r'''Js.log("nexus"->Js.String2.split("")->Belt.Array.reverse->Js.Array2.joinWith(""))''',
        "sort": r'''let sorted = [5, 3, 8, 1, 9, 2]->Belt.SortArray.stableSortBy((a, b) => a - b)
Js.log(sorted->Js.Array2.map(Belt.Int.toString)->Js.Array2.joinWith(" "))''',
        "wordcount": r'''let counts = Js.Dict.empty()
"elma armut elma kiraz armut elma"
->Js.String2.split(" ")
->Js.Array2.forEach(w => {
  let c = counts->Js.Dict.get(w)->Belt.Option.getWithDefault(0)
  counts->Js.Dict.set(w, c + 1)
})

counts
->Js.Dict.keys
->Belt.SortArray.stableSortBy(compare)
->Js.Array2.forEach(w => {
  let c = counts->Js.Dict.get(w)->Belt.Option.getWithDefault(0)
  Js.log(w ++ ": " ++ Belt.Int.toString(c))
})''',
        "class": r'''type player = {name: string, score: int}

let describe = p => p.name ++ ": " ++ Belt.Int.toString(p.score) ++ " puan"

Js.log(describe({name: "Ada", score: 36}))''',
        "file": r'''@module("fs") external writeFileSync: (string, string) => unit = "writeFileSync"
@module("fs") external readFileSync: (string, string) => string = "readFileSync"

writeFileSync("nexus_demo.txt", "nexus\n")
Js.log(readFileSync("nexus_demo.txt", "utf8")->Js.String2.trim)''',
        "error": r'''switch Belt.Int.fromString("abc") {
| Some(n) => Js.log(n)
| None => Js.log("Hata bulundu")
}''',
        "gcd": r'''let rec gcd = (a, b) => b == 0 ? a : gcd(b, mod(a, b))

Js.log("gcd(48, 18) = " ++ Belt.Int.toString(gcd(48, 18)))''',
        "binsearch": r'''let binarySearch = (data, target) => {
  let low = ref(0)
  let high = ref(Belt.Array.length(data) - 1)
  let found = ref(-1)
  while found.contents == -1 && low.contents <= high.contents {
    let mid = (low.contents + high.contents) / 2
    let v = Belt.Array.getUnsafe(data, mid)
    if v == target {
      found := mid
    } else if v < target {
      low := mid + 1
    } else {
      high := mid - 1
    }
  }
  found.contents
}

Js.log("Bulundu: indeks " ++ Belt.Int.toString(binarySearch([1, 3, 5, 7, 9, 11], 7)))''',
        "palindrome": r'''let word = "kayak"
let reversed = word->Js.String2.split("")->Belt.Array.reverse->Js.Array2.joinWith("")
if word == reversed {
  Js.log(word ++ " bir palindrom")
} else {
  Js.log(word ++ " bir palindrom degil")
}''',
    },
    notes={"error": "Belt.Int.fromString hata fırlatmaz, option döndürür; JS istisnaları `try ... catch` ile yakalanır."},
    params=(
        "for i in @A@ to @B@ {\n  Js.log(i)\n}",
        "let total = ref(0)\nfor i in @A@ to @B@ {\n  total := total.contents + i\n}\nJs.log(total.contents)",
        "for i in @A@ to @B@ {\n  if @COND@ {\n    Js.log(i)\n  }\n}",
        "let total = ref(0)\nfor i in @A@ to @B@ {\n  if @COND@ {\n    total := total.contents + i\n  }\n}\n"
        "Js.log(total.contents)",
        "mod(i, @K@) == 0", "mod(i, @K@) != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "let count = 0\nlet counter = ref(0)",
        "fonksiyon": "let square = x => x * x",
        "kosul": "if x > 0 {\n  Js.log(\"pozitif\")\n} else {\n  Js.log(\"pozitif degil\")\n}",
        "dongu_for": "for i in 1 to 10 {\n  Js.log(i)\n}",
        "dongu_while": "while counter.contents > 0 {\n  counter := counter.contents - 1\n}",
        "liste": "let numbers = [1, 2, 3]",
        "sozluk": "let ages = Js.Dict.fromArray([(\"Ada\", 36)])",
        "sinif": "type point = {x: float, y: float}",
        "hata": "try {\n  risky()\n} catch {\n| Not_found => Js.log(\"yok\")\n}",
        "import": "open Belt",
        "lambda": "let double = x => x * 2",
    },
    keywords="let rec type switch module open external mutable ref if else for while to try catch",
    builtins="Js.log Belt.Array Belt.Int Belt.Option Js.Array2 Js.String2 Js.Dict Js.Promise Console ref mod ignore",
    signatures=("Js.log(", "->Js.Array2.", "Belt.Int.toString", "@module(", "external "),
)

GLEAM = ek(
    "gleam", "Gleam", ("gleam lang", "gleam dili", "gleam programlama"), ("gleam",),
    year=2019, creator="Louis Pilfold",
    paradigm="fonksiyonel; değişmez veri, örüntü eşleme, aktör tabanlı eşzamanlılık (OTP)",
    typing="statik, güçlü, tür çıkarımlı; null ve istisna yok (Result tipi)",
    execution="Erlang'a (BEAM) ya da JavaScript'e derlenir",
    memory="BEAM ya da JavaScript çöp toplayıcısı",
    used_for="dayanıklı arka uç servisleri, BEAM üzerinde tip güvenli sistemler, web (Lustre, Wisp)",
    tooling="gleam araç takımı (`gleam run`, `gleam test`, `gleam add`, `gleam format`), Hex paketleri",
    ext=".gleam", version="Gleam 1.x (gleam_stdlib)",
    card=("Gleam, Erlang sanal makinesi BEAM üzerinde çalışan, statik tipli ve dostça sözdizimli fonksiyonel "
          "bir dildir; JavaScript'e de derlenebilir. Tipler çıkarılır, null ve istisna yoktur; hatalar Result "
          "ile döner ve her durum örüntü eşlemeyle ele alınır. Erlang/Elixir kütüphanelerini doğrudan kullanır, "
          "derleyicisi Rust ile yazılmıştır ve tek bir araçla derleme, test, biçimlendirme sunar."),
    pitfalls=("Değişkenler yeniden atanamaz; döngü yoktur, özyineleme ve `list.map/fold` kullanılır.",
              "Dosya işlemleri standart kütüphanede değildir; `simplifile` paketi gerekir.",
              "İfadeler parantez yerine süslü parantezle gruplanır: `{ a + b } * 2`."),
    run_cmd="gleam run", toolchain="Gleam (gleam.run) + Erlang/OTP", comment="//",
    snippets={
        "hello": r'''import gleam/io

pub fn main() {
  io.println("Merhaba, nexus!")
}''',
        "fibonacci": r'''import gleam/int
import gleam/io
import gleam/list
import gleam/string

fn fibonacci(n: Int, a: Int, b: Int, acc: List(Int)) -> List(Int) {
  case n {
    0 -> list.reverse(acc)
    _ -> fibonacci(n - 1, b, a + b, [a, ..acc])
  }
}

pub fn main() {
  fibonacci(10, 0, 1, [])
  |> list.map(int.to_string)
  |> string.join(" ")
  |> io.println
}''',
        "factorial": r'''import gleam/int
import gleam/io

fn factorial(n: Int) -> Int {
  case n <= 1 {
    True -> 1
    False -> n * factorial(n - 1)
  }
}

pub fn main() {
  io.println("10! = " <> int.to_string(factorial(10)))
}''',
        "primes": r'''import gleam/int
import gleam/io
import gleam/list
import gleam/string

fn check(n: Int, i: Int) -> Bool {
  case i * i > n {
    True -> True
    False -> n % i != 0 && check(n, i + 1)
  }
}

fn is_prime(n: Int) -> Bool {
  n >= 2 && check(n, 2)
}

pub fn main() {
  list.range(2, 30)
  |> list.filter(is_prime)
  |> list.map(int.to_string)
  |> string.join(" ")
  |> io.println
}''',
        "fizzbuzz": r'''import gleam/int
import gleam/io
import gleam/list

pub fn main() {
  list.range(1, 15)
  |> list.each(fn(i) {
    case i % 3, i % 5 {
      0, 0 -> io.println("FizzBuzz")
      0, _ -> io.println("Fizz")
      _, 0 -> io.println("Buzz")
      _, _ -> io.println(int.to_string(i))
    }
  })
}''',
        "reverse": r'''import gleam/io
import gleam/string

pub fn main() {
  io.println(string.reverse("nexus"))
}''',
        "sort": r'''import gleam/int
import gleam/io
import gleam/list
import gleam/string

pub fn main() {
  [5, 3, 8, 1, 9, 2]
  |> list.sort(by: int.compare)
  |> list.map(int.to_string)
  |> string.join(" ")
  |> io.println
}''',
        "wordcount": r'''import gleam/dict
import gleam/int
import gleam/io
import gleam/list
import gleam/option.{None, Some}
import gleam/string

pub fn main() {
  let counts =
    "elma armut elma kiraz armut elma"
    |> string.split(" ")
    |> list.fold(dict.new(), fn(acc, word) {
      dict.upsert(acc, word, fn(existing) {
        case existing {
          Some(c) -> c + 1
          None -> 1
        }
      })
    })
  counts
  |> dict.to_list
  |> list.sort(fn(a, b) { string.compare(a.0, b.0) })
  |> list.each(fn(pair) { io.println(pair.0 <> ": " <> int.to_string(pair.1)) })
}''',
        "class": r'''import gleam/int
import gleam/io

pub type Player {
  Player(name: String, score: Int)
}

fn describe(p: Player) -> String {
  p.name <> ": " <> int.to_string(p.score) <> " puan"
}

pub fn main() {
  io.println(describe(Player(name: "Ada", score: 36)))
}''',
        "file": r'''import gleam/io
import gleam/string
import simplifile

pub fn main() {
  let assert Ok(_) = simplifile.write("nexus_demo.txt", "nexus\n")
  let assert Ok(content) = simplifile.read("nexus_demo.txt")
  io.println(string.trim(content))
}''',
        "error": r'''import gleam/int
import gleam/io

pub fn main() {
  case int.parse("abc") {
    Ok(n) -> io.println(int.to_string(n))
    Error(_) -> io.println("Hata bulundu")
  }
}''',
        "gcd": r'''import gleam/int
import gleam/io

fn gcd(a: Int, b: Int) -> Int {
  case b {
    0 -> a
    _ -> gcd(b, a % b)
  }
}

pub fn main() {
  io.println("gcd(48, 18) = " <> int.to_string(gcd(48, 18)))
}''',
        "binsearch": r'''import gleam/int
import gleam/io
import gleam/list

fn at(items: List(Int), i: Int) -> Int {
  case list.drop(items, i) {
    [x, ..] -> x
    [] -> 0
  }
}

fn search(items: List(Int), target: Int, low: Int, high: Int) -> Int {
  case low > high {
    True -> -1
    False -> {
      let mid = { low + high } / 2
      let v = at(items, mid)
      case v == target, v < target {
        True, _ -> mid
        False, True -> search(items, target, mid + 1, high)
        False, False -> search(items, target, low, mid - 1)
      }
    }
  }
}

pub fn main() {
  let items = [1, 3, 5, 7, 9, 11]
  let index = search(items, 7, 0, list.length(items) - 1)
  io.println("Bulundu: indeks " <> int.to_string(index))
}''',
        "palindrome": r'''import gleam/io
import gleam/string

pub fn main() {
  let word = "kayak"
  case word == string.reverse(word) {
    True -> io.println(word <> " bir palindrom")
    False -> io.println(word <> " bir palindrom degil")
  }
}''',
    },
    notes={"file": "simplifile paketi gerekir: gleam add simplifile",
           "error": "Gleam'de istisna yoktur; int.parse Result döndürür."},
    params=(
        "import gleam/int\nimport gleam/io\nimport gleam/list\n\npub fn main() {\n  list.range(@A@, @B@)\n"
        "  |> list.each(fn(i) { io.println(int.to_string(i)) })\n}",
        "import gleam/int\nimport gleam/io\nimport gleam/list\n\npub fn main() {\n  list.range(@A@, @B@)\n"
        "  |> int.sum\n  |> int.to_string\n  |> io.println\n}",
        "import gleam/int\nimport gleam/io\nimport gleam/list\n\npub fn main() {\n  list.range(@A@, @B@)\n"
        "  |> list.filter(fn(i) { @COND@ })\n  |> list.each(fn(i) { io.println(int.to_string(i)) })\n}",
        "import gleam/int\nimport gleam/io\nimport gleam/list\n\npub fn main() {\n  list.range(@A@, @B@)\n"
        "  |> list.filter(fn(i) { @COND@ })\n  |> int.sum\n  |> int.to_string\n  |> io.println\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu",
        "degisken": "let count = 0",
        "sabit": "const max_size = 100",
        "fonksiyon": "fn square(x: Int) -> Int {\n  x * x\n}",
        "kosul": "case x > 0 {\n  True -> \"pozitif\"\n  False -> \"pozitif degil\"\n}",
        "liste": "let numbers = [1, 2, 3]\nlet more = [0, ..numbers]",
        "sozluk": "let ages = dict.from_list([#(\"Ada\", 36)])",
        "sinif": "pub type Point {\n  Point(x: Float, y: Float)\n}",
        "hata": "case int.parse(s) {\n  Ok(n) -> n\n  Error(_) -> 0\n}",
        "import": "import gleam/io",
        "lambda": "list.map(numbers, fn(x) { x * 2 })",
    },
    keywords="pub fn let case type import const use assert opaque todo panic as",
    builtins="io.println int.to_string int.parse list.map list.filter list.fold list.range string.join "
             "dict Ok Error Some None",
    signatures=("import gleam/io", "pub fn main() {", "|> io.println", "int.to_string("),
)

IDRIS = ek(
    "idris", "Idris", ("idris2", "idris 2", "idris dili", "idris lang"), ("idris",),
    year=2007, creator="Edwin Brady (St Andrews Üniversitesi)",
    paradigm="saf fonksiyonel, bağımlı tipli (dependent types), tip güdümlü geliştirme",
    typing="statik; bağımlı tipler, nicel tip teorisi (QTT), toplamlık (totality) denetimi",
    execution="derlenir (Chez Scheme, Racket, JavaScript, C arka uçları)",
    memory="arka ucun çöp toplayıcısı (ör. Chez Scheme)",
    used_for="tip teorisi araştırması, doğruluğu kanıtlanmış programlar, eğitim",
    tooling="idris2 derleyicisi ve REPL, pack (paket yöneticisi), idris2-lsp",
    ext=".idr", version="Idris 2",
    card=("Idris, Haskell'e benzeyen ama bağımlı tiplere sahip bir dildir: tipler değerlere bağlı olabilir; "
          "örneğin uzunluğu tipinde yazılı vektörler sayesinde boş listenin başını almak derleme hatası olur. "
          "'Tip güdümlü geliştirme' ile önce tip yazılır, derleyici boşlukları doldurmaya yardım eder. Idris 2 "
          "nicel tip teorisi kullanır ve Chez Scheme'e derlenerek hızlı çalışır."),
    pitfalls=("Değerlendirme katıdır (eager); sonsuz yapılar için `Lazy`/`Stream` gerekir.",
              "`String -> Integer` dönüşümü `parseInteger` ile Maybe döndürür; istisna yoktur.",
              "Varsayılan olarak toplamlık (`%default total`) zorunlu değildir; kanıt için açıkça iste."),
    run_cmd="idris2 main.idr -x main", toolchain="Idris 2 derleyicisi (idris-lang.org)", comment="--",
    snippets={
        "hello": r'''main : IO ()
main = putStrLn "Merhaba, nexus!"''',
        "fibonacci": r'''import Data.String

fibonacci : Nat -> List Integer
fibonacci n = go n 0 1
  where
    go : Nat -> Integer -> Integer -> List Integer
    go Z _ _ = []
    go (S k) a b = a :: go k b (a + b)

main : IO ()
main = putStrLn (unwords (map show (fibonacci 10)))''',
        "factorial": r'''factorial : Integer -> Integer
factorial n = if n <= 1 then 1 else n * factorial (n - 1)

main : IO ()
main = putStrLn ("10! = " ++ show (factorial 10))''',
        "primes": r'''import Data.String

isPrime : Integer -> Bool
isPrime n = n >= 2 && all (\i => mod n i /= 0) (takeWhile (\i => i * i <= n) [2 .. n])

main : IO ()
main = putStrLn (unwords (map show (filter isPrime [2 .. 30])))''',
        "fizzbuzz": r'''fizz : Integer -> String
fizz i = if mod i 15 == 0 then "FizzBuzz"
         else if mod i 3 == 0 then "Fizz"
         else if mod i 5 == 0 then "Buzz"
         else show i

main : IO ()
main = traverse_ (putStrLn . fizz) [1 .. 15]''',
        "reverse": r'''main : IO ()
main = putStrLn (reverse "nexus")''',
        "sort": r'''import Data.List
import Data.String

main : IO ()
main = putStrLn (unwords (map show (sort [the Integer 5, 3, 8, 1, 9, 2])))''',
        "wordcount": r'''import Data.List
import Data.List1
import Data.String

main : IO ()
main = do
  let ws = sort (words "elma armut elma kiraz armut elma")
  traverse_ (\g => putStrLn (head g ++ ": " ++ show (length g))) (group ws)''',
        "class": r'''record Player where
  constructor MkPlayer
  name : String
  score : Integer

describe : Player -> String
describe p = p.name ++ ": " ++ show p.score ++ " puan"

main : IO ()
main = putStrLn (describe (MkPlayer "Ada" 36))''',
        "file": r'''import System.File

main : IO ()
main = do
  Right () <- writeFile "nexus_demo.txt" "nexus\n"
    | Left err => printLn err
  Right content <- readFile "nexus_demo.txt"
    | Left err => printLn err
  putStr content''',
        "error": r'''import Data.String

main : IO ()
main = case the (Maybe Integer) (parseInteger "abc") of
  Just n => printLn n
  Nothing => putStrLn "Hata bulundu"''',
        "gcd": r'''euclid : Integer -> Integer -> Integer
euclid a 0 = a
euclid a b = euclid b (mod a b)

main : IO ()
main = putStrLn ("gcd(48, 18) = " ++ show (euclid 48 18))''',
        "binsearch": r'''at : List Integer -> Integer -> Integer
at xs i = case drop (cast i) xs of
  (x :: _) => x
  [] => 0

search : List Integer -> Integer -> Integer -> Integer -> Integer
search xs target low high =
  if low > high then -1
  else let mid = (low + high) `div` 2
           v = at xs mid in
       if v == target then mid
       else if v < target then search xs target (mid + 1) high
       else search xs target low (mid - 1)

main : IO ()
main = putStrLn ("Bulundu: indeks " ++ show (search [1, 3, 5, 7, 9, 11] 7 0 5))''',
        "palindrome": r'''main : IO ()
main = do
  let word = "kayak"
  if word == reverse word
     then putStrLn (word ++ " bir palindrom")
     else putStrLn (word ++ " bir palindrom degil")''',
    },
    notes={"error": "Idris'te dönüşüm hatası Maybe ile döner; IO istisnaları `Either` ile ele alınır."},
    params=(
        "main : IO ()\nmain = traverse_ printLn [the Integer @A@ .. @B@]",
        "main : IO ()\nmain = printLn (sum [the Integer @A@ .. @B@])",
        "main : IO ()\nmain = traverse_ printLn (filter (\\i => @COND@) [the Integer @A@ .. @B@])",
        "main : IO ()\nmain = printLn (sum (filter (\\i => @COND@) [the Integer @A@ .. @B@]))",
        "mod i @K@ == 0", "mod i @K@ /= 0", "@X@ && @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n{- blok yorum -}",
        "degisken": "let count = 0",
        "fonksiyon": "square : Integer -> Integer\nsquare x = x * x",
        "kosul": "if x > 0 then \"pozitif\" else \"pozitif degil\"",
        "liste": "numbers : List Integer\nnumbers = [1, 2, 3]",
        "sinif": "record Point where\n  constructor MkPoint\n  x : Double\n  y : Double",
        "hata": "case parseInteger s of\n  Just n => n\n  Nothing => 0",
        "import": "import Data.List",
        "lambda": "map (\\x => x * 2) numbers",
    },
    keywords="module import data record constructor where case of let in do interface implementation "
             "total partial",
    builtins="putStrLn printLn show map filter foldl IO Nat Integer String List Maybe Vect",
    signatures=("main : IO ()", "putStrLn (", "constructor Mk", " => "),
)

LEAN = ek(
    "lean", "Lean", ("lean4", "lean 4", "lean prover", "lean dili", "lean theorem prover"), ("lean",),
    year=2013, creator="Leonardo de Moura (Microsoft Research, sonra Lean FRO)",
    paradigm="saf fonksiyonel + teorem kanıtlayıcı; bağımlı tipler, taktikler, makrolar",
    typing="statik; bağımlı tip teorisi (Calculus of Inductive Constructions)",
    execution="derlenir (C'ye çevrilip yerel kod) ya da yorumlanır (`lean --run`)",
    memory="referans sayımı (yerinde güncelleme optimizasyonuyla)",
    used_for="matematik kanıtlarının biçimselleştirilmesi (Mathlib), doğrulanmış yazılım, genel programlama",
    tooling="lake (derleme ve paket), elan (sürüm yöneticisi), VS Code Lean eklentisi, Mathlib",
    ext=".lean", version="Lean 4",
    card=("Lean, hem bir programlama dili hem de etkileşimli bir teorem kanıtlayıcıdır; Lean 4'ün derleyicisi "
          "de Lean ile yazılmıştır. Bağımlı tiplerle matematiksel önermeler tip, kanıtlar ise program olarak "
          "yazılır; Mathlib kütüphanesi binlerce teoremi biçimselleştirmiştir. Aynı zamanda `do` gösterimi, "
          "IO ve hızlı derlenen yerel koduyla gündelik programlama için de kullanılabilir."),
    pitfalls=("Özyinelemeli fonksiyonların sonlandığı kanıtlanmalıdır; kanıtlanamazsa `partial def` kullan.",
              "Unicode oklar (→, ←) yerine ASCII `->` ve `<-` da yazılabilir.",
              "`Nat` çıkarması sıfırın altına inmez: `3 - 5 = 0`."),
    run_cmd="lean --run main.lean", toolchain="Lean 4 (elan + lake)", comment="--",
    snippets={
        "hello": r'''def main : IO Unit :=
  IO.println "Merhaba, nexus!"''',
        "fibonacci": r'''def fibonacci (n : Nat) : List Nat :=
  let rec go : Nat -> Nat -> Nat -> List Nat
    | 0, _, _ => []
    | k + 1, a, b => a :: go k b (a + b)
  go n 0 1

def main : IO Unit :=
  IO.println (" ".intercalate ((fibonacci 10).map toString))''',
        "factorial": r'''def factorial : Nat -> Nat
  | 0 => 1
  | n + 1 => (n + 1) * factorial n

def main : IO Unit :=
  IO.println s!"10! = {factorial 10}"''',
        "primes": r'''def isPrime (n : Nat) : Bool :=
  n >= 2 && (List.range (n - 2)).all (fun i => n % (i + 2) != 0)

def main : IO Unit :=
  IO.println (" ".intercalate (((List.range 31).filter isPrime).map toString))''',
        "fizzbuzz": r'''def fizz (i : Nat) : String :=
  if i % 15 == 0 then "FizzBuzz"
  else if i % 3 == 0 then "Fizz"
  else if i % 5 == 0 then "Buzz"
  else toString i

def main : IO Unit := do
  for i in [1:16] do
    IO.println (fizz i)''',
        "reverse": r'''def main : IO Unit :=
  IO.println (String.mk "nexus".toList.reverse)''',
        "sort": r'''def main : IO Unit :=
  let sorted := #[5, 3, 8, 1, 9, 2].qsort (fun a b => a < b)
  IO.println (" ".intercalate (sorted.toList.map toString))''',
        "wordcount": r'''def bump : List (Prod String Nat) -> String -> List (Prod String Nat)
  | [], w => [(w, 1)]
  | (k, c) :: rest, w => if k == w then (k, c + 1) :: rest else (k, c) :: bump rest w

def main : IO Unit := do
  let words := "elma armut elma kiraz armut elma".splitOn " "
  let counts := words.foldl bump []
  let sorted := counts.toArray.qsort (fun a b => a.1 < b.1)
  for (w, c) in sorted do
    IO.println s!"{w}: {c}"''',
        "class": r'''structure Player where
  name : String
  score : Nat

def Player.describe (p : Player) : String :=
  s!"{p.name}: {p.score} puan"

def main : IO Unit :=
  IO.println ({ name := "Ada", score := 36 : Player }).describe''',
        "file": r'''def main : IO Unit := do
  IO.FS.writeFile "nexus_demo.txt" "nexus\n"
  let content <- IO.FS.readFile "nexus_demo.txt"
  IO.println content.trim''',
        "error": r'''def main : IO Unit := do
  try
    match "abc".toNat? with
    | some n => IO.println n
    | none => throw (IO.userError "gecersiz sayi")
  catch _ =>
    IO.println "Hata bulundu"''',
        "gcd": r'''partial def euclid (a b : Nat) : Nat :=
  if b == 0 then a else euclid b (a % b)

def main : IO Unit :=
  IO.println s!"gcd(48, 18) = {euclid 48 18}"''',
        "binsearch": r'''partial def search (arr : Array Int) (target low high : Int) : Int :=
  if low > high then -1
  else
    let mid := (low + high) / 2
    let v := arr[mid.toNat]!
    if v == target then mid
    else if v < target then search arr target (mid + 1) high
    else search arr target low (mid - 1)

def main : IO Unit :=
  IO.println s!"Bulundu: indeks {search #[1, 3, 5, 7, 9, 11] 7 0 5}"''',
        "palindrome": r'''def main : IO Unit := do
  let word := "kayak"
  if word == String.mk word.toList.reverse then
    IO.println s!"{word} bir palindrom"
  else
    IO.println s!"{word} bir palindrom degil"''',
    },
    params=(
        "def main : IO Unit := do\n  for i in [@A@:@B1@] do\n    IO.println i",
        "def main : IO Unit := do\n  let mut total := 0\n  for i in [@A@:@B1@] do\n    total := total + i\n"
        "  IO.println total",
        "def main : IO Unit := do\n  for i in [@A@:@B1@] do\n    if @COND@ then\n      IO.println i",
        "def main : IO Unit := do\n  let mut total := 0\n  for i in [@A@:@B1@] do\n    if @COND@ then\n"
        "      total := total + i\n  IO.println total",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n/- blok yorum -/",
        "degisken": "let count := 0\nlet mut total := 0  -- do bloğunda",
        "fonksiyon": "def square (x : Nat) : Nat := x * x",
        "kosul": "if x > 0 then \"pozitif\" else \"pozitif degil\"",
        "dongu_for": "for i in [0:10] do\n  IO.println i",
        "liste": "let numbers := [1, 2, 3]\nlet arr := #[1, 2, 3]",
        "sinif": "structure Point where\n  x : Float\n  y : Float",
        "hata": "try\n  risky\ncatch e =>\n  IO.println s!\"hata: {e}\"",
        "import": "import Std",
        "lambda": "numbers.map (fun x => x * 2)",
    },
    keywords="def theorem structure inductive where match with fun let do for in if then else partial "
             "namespace open import",
    builtins="IO.println IO.FS toString List Array Nat Int String Option some none s!",
    signatures=("def main : IO Unit", "IO.println", ":= do", "s!\"", "theorem "),
)

MERCURY = ek(
    "mercury", "Mercury", ("mercury lang", "mercury dili", "mercury programlama"), ("mercury",),
    year=1995, creator="Zoltan Somogyi, Fergus Henderson ve Thomas Conway (Melbourne Üniversitesi)",
    paradigm="mantıksal + fonksiyonel; saf, belirlenimlilik (determinism) bildirimli",
    typing="statik, güçlü; kip (mode) ve belirlenimlilik denetimi, tür sınıfları",
    execution="derlenir (C, Java ya da C# üzerinden) — yerel kod",
    memory="çöp toplayıcı (Boehm GC)",
    used_for="büyük ölçekli mantıksal programlama, derleyiciler, kural motorları",
    tooling="mmc derleyicisi (`mmc --make`), Mercury standart kütüphanesi, mdb hata ayıklayıcı",
    ext=".m", version="Mercury 22.01",
    card=("Mercury, Prolog'un mantıksal programlama gücünü statik tipler, kip (mode) ve belirlenimlilik "
          "bildirimleriyle birleştiren saf bir dildir. Her yüklemin kaç çözüm üretebileceği (det, semidet, "
          "multi, nondet) bildirilir ve derleyici bunu denetler; bu sayede Prolog'dan çok daha hızlı ve "
          "güvenli kod üretir. Giriş/çıkış `!IO` durum değişkenleriyle saf biçimde yapılır."),
    pitfalls=("Her yüklem ve fonksiyon için tip ve kip bildirimi (`:- pred`, `:- func`) gerekir.",
              "G/Ç işlemleri `!IO` durum çiftini sırayla geçirmelidir; unutulursa belirlenimlilik hatası çıkar.",
              "Eşit değil `\\=` ile yazılır; tam sayı bölme `//`, kalan `mod`dur."),
    run_cmd="mmc --make main && ./main", toolchain="Melbourne Mercury Compiler (mmc)", comment="%",
    snippets={
        "hello": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.

main(!IO) :-
    io.write_string("Merhaba, nexus!\n", !IO).''',
        "fibonacci": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, string.

:- func fib(int, int, int) = list(int).
fib(N, A, B) = (if N = 0 then [] else [A | fib(N - 1, B, A + B)]).

main(!IO) :-
    io.write_string(string.join_list(" ", list.map(string.int_to_string, fib(10, 0, 1))), !IO),
    io.nl(!IO).''',
        "factorial": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, string.

:- func factorial(int) = int.
factorial(N) = (if N =< 1 then 1 else N * factorial(N - 1)).

main(!IO) :-
    io.format("10! = %d\n", [i(factorial(10))], !IO).''',
        "primes": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, string.

:- pred is_prime(int::in) is semidet.
is_prime(N) :-
    N >= 2,
    not (some [D] (list.member(D, 2 .. N - 1), N mod D = 0)).

main(!IO) :-
    Primes = list.filter(is_prime, 2 .. 30),
    io.write_string(string.join_list(" ", list.map(string.int_to_string, Primes)), !IO),
    io.nl(!IO).''',
        "fizzbuzz": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, string.

:- func fizz(int) = string.
fizz(I) =
    ( if I mod 15 = 0 then "FizzBuzz"
    else if I mod 3 = 0 then "Fizz"
    else if I mod 5 = 0 then "Buzz"
    else string.int_to_string(I)
    ).

:- pred print_line(string::in, io::di, io::uo) is det.
print_line(S, !IO) :-
    io.write_string(S, !IO),
    io.nl(!IO).

main(!IO) :-
    list.foldl(print_line, list.map(fizz, 1 .. 15), !IO).''',
        "reverse": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module list, string.

main(!IO) :-
    io.write_string(string.from_char_list(list.reverse(string.to_char_list("nexus"))), !IO),
    io.nl(!IO).''',
        "sort": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, string.

main(!IO) :-
    Sorted = list.sort([5, 3, 8, 1, 9, 2]),
    io.write_string(string.join_list(" ", list.map(string.int_to_string, Sorted)), !IO),
    io.nl(!IO).''',
        "wordcount": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, map, string.

:- pred add_word(string::in, map(string, int)::in, map(string, int)::out) is det.
add_word(W, !Map) :-
    ( if map.search(!.Map, W, C) then
        map.det_update(W, C + 1, !Map)
    else
        map.det_insert(W, 1, !Map)
    ).

:- pred print_count(string::in, int::in, io::di, io::uo) is det.
print_count(W, C, !IO) :-
    io.format("%s: %d\n", [s(W), i(C)], !IO).

main(!IO) :-
    Words = string.words("elma armut elma kiraz armut elma"),
    list.foldl(add_word, Words, map.init, Counts),
    map.foldl(print_count, Counts, !IO).''',
        "class": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module list, string.

:- type player ---> player(name :: string, score :: int).

:- func describe(player) = string.
describe(P) = string.format("%s: %d puan", [s(P ^ name), i(P ^ score)]).

main(!IO) :-
    io.write_string(describe(player("Ada", 36)), !IO),
    io.nl(!IO).''',
        "file": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.

main(!IO) :-
    io.open_output("nexus_demo.txt", OutRes, !IO),
    ( if OutRes = ok(Out) then
        io.write_string(Out, "nexus\n", !IO),
        io.close_output(Out, !IO)
    else
        true
    ),
    io.open_input("nexus_demo.txt", InRes, !IO),
    ( if InRes = ok(In) then
        io.read_line_as_string(In, LineRes, !IO),
        ( if LineRes = ok(Line) then
            io.write_string(Line, !IO)
        else
            true
        ),
        io.close_input(In, !IO)
    else
        true
    ).''',
        "error": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module list, string.

main(!IO) :-
    ( if string.to_int("abc", N) then
        io.format("%d\n", [i(N)], !IO)
    else
        io.write_string("Hata bulundu\n", !IO)
    ).''',
        "gcd": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, string.

:- func euclid(int, int) = int.
euclid(A, B) = (if B = 0 then A else euclid(B, A mod B)).

main(!IO) :-
    io.format("gcd(48, 18) = %d\n", [i(euclid(48, 18))], !IO).''',
        "binsearch": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module int, list, string.

:- func search(list(int), int, int, int) = int.
search(L, T, Low, High) = R :-
    ( if Low > High then
        R = -1
    else
        Mid = (Low + High) // 2,
        V = list.det_index0(L, Mid),
        ( if V = T then
            R = Mid
        else if V < T then
            R = search(L, T, Mid + 1, High)
        else
            R = search(L, T, Low, Mid - 1)
        )
    ).

main(!IO) :-
    io.format("Bulundu: indeks %d\n", [i(search([1, 3, 5, 7, 9, 11], 7, 0, 5))], !IO).''',
        "palindrome": r''':- module main.
:- interface.
:- import_module io.
:- pred main(io::di, io::uo) is det.
:- implementation.
:- import_module list, string.

main(!IO) :-
    Word = "kayak",
    Rev = string.from_char_list(list.reverse(string.to_char_list(Word))),
    ( if Word = Rev then
        io.write_string(Word ++ " bir palindrom\n", !IO)
    else
        io.write_string(Word ++ " bir palindrom degil\n", !IO)
    ).''',
    },
    notes={"error": "Mercury'de dönüşüm başarısızlığı semidet yüklemle (if-then-else) ele alınır."},
    params=(
        ":- module main.\n:- interface.\n:- import_module io.\n:- pred main(io::di, io::uo) is det.\n"
        ":- implementation.\n:- import_module int, list, string.\n\n:- pred print_int(int::in, io::di, io::uo) is det.\n"
        "print_int(I, !IO) :-\n    io.format(\"%d\\n\", [i(I)], !IO).\n\nmain(!IO) :-\n"
        "    list.foldl(print_int, @A@ .. @B@, !IO).",
        ":- module main.\n:- interface.\n:- import_module io.\n:- pred main(io::di, io::uo) is det.\n"
        ":- implementation.\n:- import_module int, list, string.\n\nmain(!IO) :-\n"
        "    io.format(\"%d\\n\", [i(list.foldl(plus, @A@ .. @B@, 0))], !IO).",
        ":- module main.\n:- interface.\n:- import_module io.\n:- pred main(io::di, io::uo) is det.\n"
        ":- implementation.\n:- import_module int, list, string.\n\n:- pred print_int(int::in, io::di, io::uo) is det.\n"
        "print_int(I, !IO) :-\n    io.format(\"%d\\n\", [i(I)], !IO).\n\nmain(!IO) :-\n"
        "    Items = list.filter((pred(I::in) is semidet :- @COND@), @A@ .. @B@),\n"
        "    list.foldl(print_int, Items, !IO).",
        ":- module main.\n:- interface.\n:- import_module io.\n:- pred main(io::di, io::uo) is det.\n"
        ":- implementation.\n:- import_module int, list, string.\n\nmain(!IO) :-\n"
        "    Items = list.filter((pred(I::in) is semidet :- @COND@), @A@ .. @B@),\n"
        "    io.format(\"%d\\n\", [i(list.foldl(plus, Items, 0))], !IO).",
        "I mod @K@ = 0", "I mod @K@ \\= 0", "(@X@, @Y@)"),
    syntax={
        "yorum": "% satır yorumu",
        "degisken": "Count = 0,\nName = \"Ada\",",
        "fonksiyon": ":- func square(int) = int.\nsquare(X) = X * X.",
        "kosul": "( if X > 0 then\n    io.write_string(\"pozitif\\n\", !IO)\nelse\n    io.write_string(\"pozitif degil\\n\", !IO)\n)",
        "liste": "List = [1, 2, 3],\nList2 = [0 | List],",
        "sozluk": "Ages = map.det_insert(map.init, \"Ada\", 36),",
        "sinif": ":- type point ---> point(x :: float, y :: float).",
        "import": ":- import_module list, string.",
        "lambda": "Square = (func(X) = X * X),",
    },
    keywords="module interface implementation import_module pred func mode is det semidet multi nondet "
             "type typeclass instance",
    builtins="io.write_string io.format io.nl list.map list.filter list.foldl string.int_to_string map "
             "string.join_list list.sort string.to_int string.words",
    signatures=(":- module main.", ":- pred main(io::di, io::uo) is det.", ":- implementation.", "!IO"),
)

PACKS = table(OCAML, SML, ERLANG, ELM, PURESCRIPT, RESCRIPT, GLEAM, IDRIS, LEAN, MERCURY)
