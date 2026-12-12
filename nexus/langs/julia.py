"""Julia dil paketi — Julia 1.6+ üzerinde çalışan örnekler (diziler 1'den başlar)."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="julia",
    name="Julia",
    aliases=("julialang", "julia lang", "julia dili"),
    weak_aliases=("julia",),
    fence="julia",
    year=2012,
    creator="Jeff Bezanson, Stefan Karpinski, Viral B. Shah, Alan Edelman",
    paradigm="çok paradigmalı: çoklu gönderim (multiple dispatch) merkezli, prosedürel, fonksiyonel; makrolarla metaprogramlama",
    typing="dinamik ve güçlü; isteğe bağlı tip bildirimleri, parametrik tipler ve soyut tip hiyerarşisi",
    execution="JIT ile derlenir: LLVM tabanlı derleyici her fonksiyonu ilk çağrıda argüman tiplerine özel makine koduna çevirir",
    memory="otomatik: kuşaksal, işaretle-ve-süpür çöp toplayıcı (nesneleri taşımaz)",
    used_for="bilimsel ve sayısal hesaplama, veri bilimi, makine öğrenmesi, simülasyon, optimizasyon, diferansiyel denklemler",
    tooling="Pkg (yerleşik paket yöneticisi, Project.toml), REPL, Test (birim test), Revise.jl, juliaup (sürüm yönetimi), VS Code Julia eklentisi, Pluto / Jupyter",
    ext=".jl",
    version="Julia 1.6+",
    card=(
        "Julia, Jeff Bezanson, Stefan Karpinski, Viral B. Shah ve Alan Edelman'ın 2012'de duyurduğu, "
        "bilimsel ve sayısal hesaplama için tasarlanmış yüksek seviyeli bir dildir; kararlı 1.0 sürümü "
        "2018'de çıktı. Dinamik ve güçlü tiplidir; parametrik tipler, soyut tip hiyerarşisi ve isteğe "
        "bağlı tip bildirimleri vardır. Dilin merkezinde, çalışacak yöntemi tüm argümanların tiplerine "
        "göre seçen çoklu gönderim (multiple dispatch) bulunur. Kod, LLVM tabanlı bir JIT derleyiciyle "
        "ilk çağrıda argüman tiplerine özel makine koduna çevrilir: ilk çalıştırma yavaştır, sonraki "
        "çağrılar C'ye yakın hızdadır. Diziler 1'den başlar ve sütun öncelikli saklanır; bellek, "
        "kuşaksal bir çöp toplayıcıyla yönetilir. Eşzamanlılık için hafif görevler (`@async`, Channel), "
        "çok iş parçacığı için `Threads.@spawn`, dağıtık hesaplama için Distributed kütüphanesi vardır; "
        "yerleşik Pkg yöneticisi ve DataFrames.jl, Flux.jl, JuMP, Makie, DifferentialEquations.jl gibi "
        "paketler ekosistemin gücüdür."
    ),
    pitfalls=(
        "Diziler 1'den başlar: `v = [10, 20, 30]` için ilk öğe `v[1]`, son öğe `v[end]`'dir; `v[0]` BoundsError verir.",
        "Betik dosyasında üst düzey döngü global değişkeni değiştiremez: `total = 0; for i in 1:3; total += i; end` uyarı verip UndefVarError fırlatır; kodu bir fonksiyona taşı ya da `global total += i` yaz.",
        "`/` her zaman kayan noktalı sonuç verir: `7 / 2 == 3.5`; tam sayı bölmesi için `div(7, 2)` (ya da `7 ÷ 2`) kullan.",
        "`Int` sessizce taşar: `typemax(Int) + 1` negatif olur, `2^64 == 0`'dır; büyük sayılar için `big(2)^64` gibi `BigInt` kullan.",
        "Metin indeksleri karakter değil bayt konumudur: `s = \"çay\"; s[2]` StringIndexError verir; karakterlerde `for c in s` ya da `collect(s)` ile gezin.",
    ),
    filename="main.jl",
    run_cmd="julia main.jl",
    toolchain="Julia (julialang.org)",
    comment="#",
    index_base=1,
    snippets={
        "hello": 'println("Merhaba, nexus!")',
        "fibonacci": '''function fibonacci(n)
    # İlk n Fibonacci sayısını vektör olarak döndürür.
    seq = Int[]
    a, b = 0, 1
    for _ in 1:n
        push!(seq, a)
        a, b = b, a + b
    end
    return seq
end

println(join(fibonacci(10), " "))''',
        "factorial": '''# Base'deki hazır factorial ile çakışmasın diye adı fact.
function fact(n)
    result = 1
    for i in 2:n
        result *= i
    end
    return result
end

println("10! = $(fact(10))")''',
        "primes": '''function is_prime(n)
    n < 2 && return false
    i = 2
    while i * i <= n
        n % i == 0 && return false
        i += 1
    end
    return true
end

println(join(filter(is_prime, 2:30), " "))''',
        "fizzbuzz": '''for i in 1:15
    if i % 15 == 0
        println("FizzBuzz")
    elseif i % 3 == 0
        println("Fizz")
    elseif i % 5 == 0
        println("Buzz")
    else
        println(i)
    end
end''',
        "reverse": '''text = "nexus"
println(reverse(text))''',
        "sort": '''numbers = [5, 3, 8, 1, 9, 2]
sort!(numbers)
println(join(numbers, " "))''',
        "wordcount": '''text = "elma armut elma kiraz armut elma"
counts = Dict{String,Int}()
for word in split(text)
    counts[word] = get(counts, word, 0) + 1
end

# Dict sırasızdır: anahtarları alfabetik sırala.
for word in sort(collect(keys(counts)))
    println("$word: $(counts[word])")
end''',
        "class": '''struct Player
    name::String
    score::Int
end

describe(p::Player) = "$(p.name): $(p.score) puan"

player = Player("Ada", 36)
println(describe(player))''',
        "file": '''open("nexus_demo.txt", "w") do io
    println(io, "nexus")
end

content = read("nexus_demo.txt", String)
println(strip(content))''',
        "error": '''try
    number = parse(Int, "abc")
    println(number)
catch err
    err isa ArgumentError || rethrow()
    println("Hata bulundu")
end''',
        "gcd": '''# Base'deki hazır gcd ile çakışmasın diye adı euclid.
function euclid(a, b)
    while b != 0
        a, b = b, a % b
    end
    return a
end

println("gcd(48, 18) = $(euclid(48, 18))")''',
        "binsearch": '''function binary_search(items, target)
    low, high = 1, length(items)
    while low <= high
        mid = div(low + high, 2)
        if items[mid] == target
            return mid
        elseif items[mid] < target
            low = mid + 1
        else
            high = mid - 1
        end
    end
    return nothing
end

index = binary_search([1, 3, 5, 7, 9, 11], 7)
if index === nothing
    println("Bulunamadi")
else
    println("Bulundu: indeks $index")
end''',
        "palindrome": '''is_palindrome(text) = text == reverse(text)

word = "kayak"
if is_palindrome(word)
    println("$word bir palindrom")
else
    println("$word palindrom degil")
end''',
    },
    notes={
        "factorial": "Hazır `factorial(10)` de vardır; 20'den büyük sayılar `Int`'e sığmaz, `factorial(big(25))` gibi `BigInt` kullan.",
        "wordcount": "`Dict` ekleme sırasını korumaz; sıralı çıktı için `sort(collect(keys(counts)))` gerekir.",
        "error": "Hata fırlatmadan denemek için `tryparse(Int, \"abc\")` kullanılır; geçersiz girdide `nothing` döner.",
        "gcd": "Base'de hazır `gcd(48, 18)` de vardır ve doğrudan `6` döndürür.",
        "binsearch": "Julia dizileri 1'den başladığı için 7'nin indeksi 4'tür; hazır karşılığı `searchsortedfirst(v, 7)`.",
    },
    range_print='''for i in @A@:@B@
    println(i)
end''',
    range_sum='''total = sum(@A@:@B@)
println(total)''',
    loop_print='''for i in @A@:@B@
    if @COND@
        println(i)
    end
end''',
    loop_sum='''# Betik üst düzeyinde döngü globali değiştiremez; kod fonksiyon içinde.
function sum_matching()
    total = 0
    for i in @A@:@B@
        if @COND@
            total += i
        end
    end
    println(total)
end

sum_matching()''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''# tek satırlık yorum
#= çok satırlı
   yorum =#
"""Fonksiyonun hemen üstündeki metin belgelendirme (docstring) olur."""''',
        "degisken": '''name = "Ada"
age = 36
ratio = 0.75
score::Int = 0   # tip bildirimli global (Julia 1.8+)''',
        "sabit": "const MAX_SIZE = 100   # global sabit; tipi değiştirilemez",
        "fonksiyon": '''function add(a, b=0)
    return a + b
end

square(x) = x * x                      # tek satırlık biçim
greet(; name="nexus") = "Merhaba, $name"  # anahtar sözcüklü argüman''',
        "kosul": '''if x > 0
    println("pozitif")
elseif x == 0
    println("sifir")
else
    println("negatif")
end''',
        "dongu_for": '''for i in 1:5
    println(i)
end

for (i, item) in enumerate(items)
    println(i, ": ", item)
end''',
        "dongu_while": '''while n > 0
    n -= 1   # betiğin üst düzeyinde: global n -= 1
end''',
        "liste": '''items = [1, 2, 3]
push!(items, 4)
head = items[1]                # indeksler 1'den başlar; son öğe: items[end]
squares = [x^2 for x in items]''',
        "sozluk": '''ages = Dict("Ada" => 36)
ages["Linus"] = 54
println(get(ages, "Ada", 0))
for (name, age) in ages        # sıra garanti değildir
    println(name, " ", age)
end''',
        "metin": '''name = "nexus"
println("Merhaba, $(name)!")
println(uppercase(name), " ", length(name), " ", replace(name, "x" => "ks"))
println("ab" * "cd", " ", "ab"^3)   # birleştirme *, tekrar ^''',
        "sinif": '''struct Point                   # değişmez; değişebilir için: mutable struct
    x::Float64
    y::Float64
end

dist(p::Point) = sqrt(p.x^2 + p.y^2)   # metotlar tipin dışında tanımlanır''',
        "hata": '''try
    value = parse(Int, text)
catch err
    println("Hata: ", err)
finally
    println("bitti")
end''',
        "import": '''using Printf                   # dışa aktarılan adlar doğrudan: @printf
import Dates                   # nitelikli kullanım: Dates.now()
using LinearAlgebra: dot, norm
include("helpers.jl")          # başka bir dosyayı yükler''',
        "giris": '''print("Adin: ")
name = readline()
age = parse(Int, readline())''',
        "lambda": '''square = x -> x * x
println(square(4))
println(map(x -> x + 1, [1, 2, 3]))''',
    },
    extras={
        "http_get": '''using Downloads   # Julia 1.6+ ile gelen standart kütüphane

io = IOBuffer()
response = Downloads.request("https://example.com"; output = io)
body = String(take!(io))

println(response.status, " ", length(body))''',
        "json": '''# Standart kütüphanede JSON yok; paket gerekir: julia> ] add JSON
using JSON

data = Dict("name" => "nexus", "langs" => 35)
text = JSON.json(data)
println(text)

parsed = JSON.parse(text)
println(parsed["langs"])''',
        "async": '''function work(name, delay)
    sleep(delay)
    return "$name bitti"
end

t1 = @async work("a", 0.2)
t2 = @async work("b", 0.1)
println(fetch(t1), ", ", fetch(t2))

# Channel ile üretici / tüketici
ch = Channel{Int}(3) do c
    for i in 1:3
        put!(c, i * 10)
    end
end
for value in ch
    println(value)
end''',
        "web_server": r'''using Sockets   # yalın TCP; gerçek projelerde HTTP.jl paketi kullanılır

server = listen(ip"127.0.0.1", 8080)
println("http://127.0.0.1:8080 dinleniyor")
while true
    sock = accept(server)
    @async try
        while !isempty(readline(sock))   # istek satırını ve başlıkları atla
        end
        body = "Merhaba, nexus!"
        write(sock, "HTTP/1.1 200 OK\r\n" *
                    "Content-Type: text/plain; charset=utf-8\r\n" *
                    "Content-Length: $(sizeof(body))\r\n" *
                    "Connection: close\r\n\r\n" * body)
    finally
        close(sock)
    end
end''',
        "cli_args": '''# Çalıştırma: julia main.jl Ada 3
name = isempty(ARGS) ? "nexus" : ARGS[1]
n = length(ARGS) >= 2 ? parse(Int, ARGS[2]) : 1

for _ in 1:n
    println("Merhaba, $(name)!")
end''',
        "regex": '''text = "Ada 36, Linus 54"
for m in eachmatch(r"([A-Za-z]+) ([0-9]+)", text)
    name, age = m.captures
    println(name, " ", parse(Int, age))
end

println(occursin(r"^[A-Z]", text))''',
        "datetime": '''using Dates

now_dt = now()
println(Dates.format(now_dt, "dd.mm.yyyy HH:MM"))
println(Date(now_dt) + Day(7))''',
        "random": '''using Random

Random.seed!(42)                        # tekrarlanabilir sonuçlar için
println(rand(1:6))                      # zar
println(rand(["tas", "kagit", "makas"]))
println(randn())                        # standart normal dağılım''',
        "unit_test": '''using Test

add(a, b) = a + b

@testset "add" begin
    @test add(2, 3) == 5
    @test add(-1, 1) == 0
    @test_throws MethodError add("a", 1)
end''',
        "input": '''print("Adin: ")
name = readline()
println("Merhaba, $(name)!")''',
        "thread": '''# Çalıştırma: julia --threads=4 main.jl
using Base.Threads

squares = zeros(Int, 8)
@threads for i in 1:8
    squares[i] = i * i
end
println(squares)

tasks = [Threads.@spawn(sum(1:k)) for k in (10, 100, 1000)]
println(fetch.(tasks))
println("is parcacigi sayisi: ", nthreads())''',
        "game_loop": r'''using Printf

function game_loop()
    x, speed = 0.0, 40.0
    prev = time()
    for _ in 1:60
        t = time()
        dt = t - prev
        prev = t
        x += speed * dt              # güncelle
        @printf("x = %.2f\n", x)     # çiz
        sleep(1 / 60)                # kare hızını sabitle
    end
end

game_loop()''',
        "3d": '''# Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
vertices = [(x, y, z) for x in 0:1 for y in 0:1 for z in 0:1]
faces = [(1, 2, 4, 3), (5, 7, 8, 6), (1, 5, 6, 2), (3, 4, 8, 7), (1, 3, 7, 5), (2, 6, 8, 4)]

open("cube.obj", "w") do io
    for (x, y, z) in vertices
        println(io, "v $x $y $z")
    end
    for face in faces
        println(io, "f ", join(face, " "))
    end
end

println("cube.obj kaydedildi")''',
    },
    keywords=(
        "baremodule", "begin", "break", "catch", "const", "continue", "do", "else", "elseif",
        "end", "export", "false", "finally", "for", "function", "global", "if", "import", "let",
        "local", "macro", "module", "quote", "return", "struct", "true", "try", "using", "while",
        "abstract", "mutable", "primitive", "type", "where", "in", "isa", "outer", "public",
    ),
    builtins=(
        "println", "print", "string", "show", "length", "size", "typeof", "convert", "parse",
        "tryparse", "collect", "map", "filter", "reduce", "sum", "prod", "maximum", "minimum",
        "sort", "reverse", "join", "split", "strip", "replace", "occursin", "startswith",
        "endswith", "uppercase", "lowercase", "keys", "values", "haskey", "get", "enumerate",
        "zip", "zeros", "ones", "fill", "rand", "round", "div", "mod", "sqrt", "isempty",
        "first", "last", "findfirst", "eachindex", "open", "read", "readline", "write", "close",
        "error", "throw", "rethrow", "sleep", "fetch", "nothing", "missing", "Int", "Int64",
        "Float64", "String", "Bool", "Vector", "Array", "Dict", "Set", "Tuple", "Symbol",
        "ArgumentError", "Base", "Dates", "Random", "Printf", "LinearAlgebra", "Test", "Threads",
    ),
    signatures=(
        "push!(", "println(", "elseif ", "::Int", "::String", "Vector{", "Dict(",
        "mutable struct ", "for i in 1:", "@show ", " isa ", "using Printf",
    ),
)
