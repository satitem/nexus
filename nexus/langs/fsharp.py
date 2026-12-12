"""F# dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="fsharp",
    name="F#",
    aliases=("f#", "fsharp", "f sharp"),
    weak_aliases=("fs",),
    fence="fsharp",
    year=2005,
    creator="Don Syme (Microsoft Research)",
    paradigm="fonksiyonel öncelikli, çok paradigmalı: fonksiyonel, zorunlu (imperative), nesne yönelimli",
    typing="statik ve güçlü; Hindley-Milner tabanlı tip çıkarımı, otomatik genelleştirme, ölçü birimleri",
    execution="derlenir: kaynak kod IL ara diline çevrilir, CLR çalışma anında JIT ile makine koduna derler; `.fsx` betiklerini `dotnet fsi` bellekte derleyip hemen çalıştırır",
    memory="otomatik: .NET'in nesilsel çöp toplayıcısı; dosya/bağlantı gibi kaynaklar `use` ile belirli anda bırakılır",
    used_for="finans ve nicel analiz, veri işleme, alan modelleme, derleyici/DSL yazımı, web (Giraffe, Saturn; Fable ile JavaScript), betikleme",
    tooling=".NET SDK (dotnet CLI, dotnet fsi), NuGet / Paket (paket), Fantomas (biçim), Expecto / xUnit (test), Ionide (VS Code), Visual Studio / Rider",
    ext=".fsx",
    version="F# 6+ (.NET 6+ SDK)",
    card=(
        "F#, Don Syme liderliğinde Microsoft Research'te geliştirilen, 2005'te 1.0 sürümüyle "
        "yayımlanan, ML ailesinden (OCaml) gelen ve .NET üzerinde çalışan fonksiyonel öncelikli, "
        "çok paradigmalı bir dildir. Statik ve güçlü tiplidir; Hindley-Milner tabanlı tip çıkarımı "
        "sayesinde tipleri çoğu zaman yazmak gerekmez, kayıtlar (record), ayrık birleşimler "
        "(discriminated union), desen eşleme ve ölçü birimleri alan modellemesini kolaylaştırır. "
        "Bağlamalar varsayılan olarak değişmezdir (`let mutable` ile açıkça değiştirilebilir olur) "
        "ve null yerine `Option` tipi teşvik edilir. Kod IL ara diline derlenip CLR'de JIT ile "
        "çalışır; bellek .NET çöp toplayıcısıyla otomatik yönetilir. Eşzamanlılık `async { }` ve "
        "`task { }` hesaplama ifadeleri, `MailboxProcessor` ajanları ve .NET iş parçacıklarıyla "
        "yapılır. Tüm .NET ve NuGet kütüphanelerini doğrudan kullanır; projelerde `.fs`, "
        "betiklerde `.fsx` dosyaları kullanılır ve betikler `dotnet fsi` ile çalıştırılır."
    ),
    pitfalls=(
        "Girinti söz diziminin parçasıdır (offside kuralı) ve sekme karakteri kabul edilmez: sekmeyle girintilenmiş kod `FS1161: TABs are not allowed` hatası verir; boşluk kullan.",
        "`=` atama değil karşılaştırmadır: `let mutable x = 0` sonrasında `x = 5` yalnızca `bool` üretir (uyarı FS0020); atama `x <- 5` ile yapılır.",
        "Liste öğeleri `;` ile ayrılır: `[1, 2, 3]` üç öğeli liste değil, tek bir demet (`int * int * int`) içeren listedir; `[1; 2; 3]` yaz.",
        "Sayısal tipler arasında örtük dönüşüm yoktur: `1 + 2.5` derleme hatası verir; `float 1 + 2.5` gibi açıkça dönüştür.",
        "Tanımlar kullanılmadan önce gelmelidir: dosyanın aşağısında tanımlanan `helper` yukarıdan çağrılamaz; karşılıklı özyineleme için `let rec isEven n = ... and isOdd n = ...` yazılır, projelerde `.fs` dosyalarının `.fsproj` içindeki sırası da önemlidir.",
    ),
    filename="main.fsx",
    run_cmd="dotnet fsi main.fsx",
    toolchain=".NET SDK 6+ (dotnet.microsoft.com); F# derleyicisi ve `dotnet fsi` SDK ile birlikte gelir",
    comment="//",
    index_base=0,
    snippets={
        "hello": 'printfn "Merhaba, nexus!"',
        "fibonacci": '''// İlk n Fibonacci sayısını liste olarak üretir.
let fibonacci n =
    Seq.unfold (fun (a, b) -> Some(a, (b, a + b))) (0, 1)
    |> Seq.take n
    |> List.ofSeq

fibonacci 10
|> List.map string
|> String.concat " "
|> printfn "%s"''',
        "factorial": '''let rec factorial n =
    if n <= 1 then 1L else int64 n * factorial (n - 1)

printfn "10! = %d" (factorial 10)''',
        "primes": '''let isPrime n =
    let rec check d =
        d * d > n || (n % d <> 0 && check (d + 1))
    n >= 2 && check 2

[ 2 .. 30 ]
|> List.filter isPrime
|> List.map string
|> String.concat " "
|> printfn "%s"''',
        "fizzbuzz": '''for i in 1 .. 15 do
    match i % 3, i % 5 with
    | 0, 0 -> printfn "FizzBuzz"
    | 0, _ -> printfn "Fizz"
    | _, 0 -> printfn "Buzz"
    | _ -> printfn "%d" i''',
        "reverse": '''open System

let reverse (text: string) =
    text.ToCharArray() |> Array.rev |> String

printfn "%s" (reverse "nexus")''',
        "sort": '''let numbers = [ 5; 3; 8; 1; 9; 2 ]

numbers
|> List.sort
|> List.map string
|> String.concat " "
|> printfn "%s"''',
        "wordcount": '''let text = "elma armut elma kiraz armut elma"

text.Split(' ')
|> Array.countBy id
|> Array.sortBy fst
|> Array.iter (fun (word, count) -> printfn "%s: %d" word count)''',
        "class": '''type Player =
    { Name: string
      Score: int }

    member this.Describe() = $"{this.Name}: {this.Score} puan"

let player = { Name = "Ada"; Score = 36 }
printfn "%s" (player.Describe())''',
        "file": '''open System.IO

File.WriteAllText("nexus_demo.txt", "nexus\\n")
let content = File.ReadAllText("nexus_demo.txt")
printfn "%s" (content.Trim())''',
        "error": '''open System

try
    let number = int "abc"
    printfn "%d" number
with
| :? FormatException -> printfn "Hata bulundu"''',
        "gcd": '''let rec gcd a b =
    if b = 0 then a else gcd b (a % b)

printfn "gcd(48, 18) = %d" (gcd 48 18)''',
        "binsearch": '''let binarySearch (items: int[]) target =
    let rec search low high =
        if low > high then
            None
        else
            let mid = (low + high) / 2
            if items[mid] = target then Some mid
            elif items[mid] < target then search (mid + 1) high
            else search low (mid - 1)
    search 0 (items.Length - 1)

match binarySearch [| 1; 3; 5; 7; 9; 11 |] 7 with
| Some index -> printfn "Bulundu: indeks %d" index
| None -> printfn "Bulunamadi"''',
        "palindrome": '''open System

let isPalindrome (text: string) =
    text = String(Array.rev (text.ToCharArray()))

let word = "kayak"
if isPalindrome word then
    printfn "%s bir palindrom" word
else
    printfn "%s palindrom degil" word''',
    },
    notes={
        "binsearch": "`items[mid]` indeksleme F# 6 ile geldi; daha eski sürümlerde `items.[mid]` yazılır.",
        "error": "İstisna fırlatmadan denetlemek için `System.Int32.TryParse` ya da `Option` döndüren bir fonksiyon tercih edilir.",
    },
    range_print='''for i in @A@ .. @B@ do
    printfn "%d" i''',
    range_sum='''let total = seq { @A@L .. @B@L } |> Seq.sum
printfn "%d" total''',
    loop_print='''for i in @A@ .. @B@ do
    if @COND@ then
        printfn "%d" i''',
    loop_sum='''let total =
    seq { @A@ .. @B@ }
    |> Seq.filter (fun i -> @COND@)
    |> Seq.sumBy int64
printfn "%d" total''',
    cond_mod="i % @K@ = 0",
    cond_notmod="i % @K@ <> 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''// tek satırlık yorum
(* çok satırlı
   yorum *)
/// XML belge yorumu (fonksiyonun üstüne)''',
        "degisken": '''let name = "Ada"          // değişmez bağlama
let mutable count = 0     // değiştirilebilir
count <- count + 1''',
        "sabit": '''[<Literal>]
let MaxSize = 100   // derleme zamanı sabiti; düz `let` de değişmezdir''',
        "fonksiyon": '''let add a b = a + b
let greet (name: string) : string = $"Merhaba, {name}!"
let rec factorial n = if n <= 1 then 1 else n * factorial (n - 1)''',
        "kosul": '''if x > 0 then printfn "pozitif"
elif x = 0 then printfn "sifir"
else printfn "negatif"

match x with
| 0 -> printfn "sifir"
| n when n > 0 -> printfn "pozitif"
| _ -> printfn "negatif"''',
        "dongu_for": '''for i in 0 .. 4 do
    printfn "%d" i

for item in items do
    printfn "%A" item''',
        "dongu_while": '''let mutable n = 5
while n > 0 do
    n <- n - 1''',
        "liste": '''let items = [ 1; 2; 3 ]                    // değişmez liste
let more = 0 :: items                      // başa ekleme
let squares = items |> List.map (fun x -> x * x)
let arr = [| 1; 2; 3 |]                    // dizi (değiştirilebilir)
arr[0] <- 10''',
        "sozluk": '''let ages = Map [ "Ada", 36; "Linus", 54 ]   // değişmez, anahtara göre sıralı
let updated = ages |> Map.add "Grace" 85
match Map.tryFind "Ada" ages with
| Some age -> printfn "%d" age
| None -> printfn "yok"''',
        "metin": '''let name = "nexus"
printfn "Merhaba, %s!" name
let info = $"{name.ToUpper()} {name.Length}"
let parts = "a,b,c".Split(',') |> String.concat "-"''',
        "sinif": '''type Point = { X: float; Y: float }        // kayıt (record)

type Counter(start: int) =                  // sınıf
    let mutable value = start
    member _.Value = value
    member _.Increment() = value <- value + 1''',
        "hata": '''try
    let value = int text
    printfn "%d" value
with
| :? System.FormatException as ex -> printfn "Hata: %s" ex.Message
| ex -> printfn "Beklenmeyen: %s" ex.Message''',
        "import": '''open System
open System.IO
#load "helpers.fsx"          // .fsx betiğinde başka betiği yükler''',
        "giris": '''printf "Adin: "
let name = System.Console.ReadLine()''',
        "lambda": '''let square = fun x -> x * x
let doubled = [ 1; 2; 3 ] |> List.map (fun x -> x * 2)''',
    },
    extras={
        "http_get": '''open System
open System.Net.Http

let fetch (url: string) =
    task {
        use client = new HttpClient(Timeout = TimeSpan.FromSeconds 10.0)
        let! response = client.GetAsync(url)
        let! body = response.Content.ReadAsStringAsync()
        return int response.StatusCode, body.Length
    }

let status, length = (fetch "https://example.com").Result
printfn "%d %d" status length''',
        "json": '''open System.Text.Json

type Info = { Name: string; Langs: int }

let data = { Name = "nexus"; Langs = 35 }
let text = JsonSerializer.Serialize(data, JsonSerializerOptions(WriteIndented = true))
printfn "%s" text

let parsed = JsonSerializer.Deserialize<Info>(text)
printfn "%d" parsed.Langs''',
        "async": '''let fetch name (delay: int) =
    async {
        do! Async.Sleep delay
        return $"{name} bitti"
    }

[ fetch "a" 200; fetch "b" 100 ]
|> Async.Parallel
|> Async.RunSynchronously
|> printfn "%A"''',
        "web_server": '''open System.Net
open System.Text

let listener = new HttpListener()
listener.Prefixes.Add("http://localhost:8080/")
listener.Start()
printfn "http://localhost:8080/ dinleniyor"

while true do
    let context = listener.GetContext()
    let body = Encoding.UTF8.GetBytes("Merhaba, nexus!")
    context.Response.ContentType <- "text/plain; charset=utf-8"
    context.Response.ContentLength64 <- int64 body.Length
    context.Response.OutputStream.Write(body, 0, body.Length)
    context.Response.Close()''',
        "cli_args": '''// Kullanım: dotnet fsi main.fsx Ada 3
match fsi.CommandLineArgs |> Array.skip 1 with
| [| name |] -> printfn "Merhaba, %s!" name
| [| name; count |] ->
    for _ in 1 .. int count do
        printfn "Merhaba, %s!" name
| _ -> eprintfn "Kullanim: dotnet fsi main.fsx <ad> [adet]"''',
        "regex": '''open System.Text.RegularExpressions

let text = "Ada 36, Linus 54"
for m in Regex.Matches(text, @"([A-Za-z]+) ([0-9]+)") do
    let name = m.Groups[1].Value
    let age = int m.Groups[2].Value
    printfn "%s %d" name age''',
        "datetime": '''open System

let now = DateTime.Now
printfn "%s" (now.ToString("dd.MM.yyyy HH:mm"))
printfn "%s" (now.AddDays(7.0).ToString("yyyy-MM-dd"))
let elapsed = DateTime.Now - now   // TimeSpan''',
        "random": '''open System

printfn "%d" (Random.Shared.Next(1, 7))   // 1..6
let choices = [| "tas"; "kagit"; "makas" |]
printfn "%s" (choices[Random.Shared.Next(choices.Length)])''',
        "unit_test": '''// `dotnet new xunit -lang "F#"` projesindeki Tests.fs
module Tests

open Xunit

let add a b = a + b

[<Fact>]
let ``iki sayiyi toplar`` () =
    Assert.Equal(5, add 2 3)''',
        "input": '''printf "Adin: "
let name = System.Console.ReadLine()
printfn "Merhaba, %s!" name''',
        "thread": '''open System.Threading.Tasks

let work n = n * n

let results = Array.Parallel.map work [| 0 .. 4 |]
printfn "%A" results

let background = Task.Run(fun () -> work 10)
printfn "%d" background.Result''',
        "game_loop": '''open System.Diagnostics
open System.Threading

let speed = 40.0
let mutable x = 0.0
let clock = Stopwatch.StartNew()
let mutable last = clock.Elapsed.TotalSeconds

for _ in 1 .. 60 do
    let now = clock.Elapsed.TotalSeconds
    let dt = now - last
    last <- now
    x <- x + speed * dt         // güncelle
    printfn "x = %.2f" x        // çiz
    Thread.Sleep(1000 / 60)     // kare hızını sabitle''',
        "3d": '''// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
open System.IO

let vertices =
    [ for x in 0 .. 1 do
        for y in 0 .. 1 do
            for z in 0 .. 1 do
                yield (x, y, z) ]

let faces = [ [ 1; 2; 4; 3 ]; [ 5; 7; 8; 6 ]; [ 1; 5; 6; 2 ]; [ 3; 4; 8; 7 ]; [ 1; 3; 7; 5 ]; [ 2; 6; 8; 4 ] ]

let lines =
    [ for (x, y, z) in vertices -> $"v {x} {y} {z}"
      for face in faces -> "f " + (face |> List.map string |> String.concat " ") ]

File.WriteAllLines("cube.obj", lines)
printfn "cube.obj kaydedildi"''',
    },
    keywords=(
        "abstract", "and", "as", "assert", "base", "begin", "class", "const", "default",
        "delegate", "do", "done", "downcast", "downto", "elif", "else", "end", "exception",
        "extern", "false", "finally", "fixed", "for", "fun", "function", "global", "if", "in",
        "inherit", "inline", "interface", "internal", "lazy", "let", "match", "member", "module",
        "mutable", "namespace", "new", "null", "of", "open", "or", "override", "private",
        "public", "rec", "return", "sig", "static", "struct", "then", "to", "true", "try",
        "type", "upcast", "use", "val", "void", "when", "while", "with", "yield",
    ),
    builtins=(
        "printfn", "printf", "sprintf", "eprintfn", "failwith", "failwithf", "raise", "ignore",
        "id", "fst", "snd", "string", "int", "int64", "float", "decimal", "char", "bool", "unit",
        "option", "Some", "None", "Result", "Ok", "Error", "List", "Array", "Seq", "Map", "Set",
        "String", "Option", "Async", "async", "task", "seq", "ResizeArray", "Dictionary",
        "HashSet", "Console", "File", "Math", "Regex", "DateTime", "TimeSpan", "Random",
        "Exception", "FormatException", "MailboxProcessor", "max", "min", "abs", "sqrt", "pown",
        "compare", "hash", "box", "unbox", "typeof", "nameof", "defaultArg", "isNull", "map",
        "filter", "fold", "iter", "reduce", "sum", "sumBy", "sortBy", "groupBy", "countBy",
        "choose", "collect", "tryFind", "length", "rev",
    ),
    signatures=(
        "printfn ", "let mutable ", "open System", "|> Seq.", "|> Array.", "|> List.",
        "member this.", "member _.", "[<EntryPoint>]", "let rec ", "| :? ", "[| ",
    ),
)
