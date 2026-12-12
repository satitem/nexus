"""Nim dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="nim",
    name="Nim",
    aliases=("nimlang", "nim lang", "nim dili"),
    weak_aliases=("nim",),
    fence="nim",
    year=2008,
    creator="Andreas Rumpf",
    paradigm="çok paradigmalı: prosedürel, fonksiyonel, nesne yönelimli; template ve macro ile güçlü metaprogramlama",
    typing="statik ve güçlü; tip çıkarımı, jenerikler, distinct tipler",
    execution="derlenir: kaynak kod önce C'ye (ya da C++, Objective-C, JavaScript'e) çevrilir, sonra bir C derleyicisiyle yerel makine koduna derlenir",
    memory="otomatik: Nim 2.0'da varsayılan ORC (referans sayımı + döngü toplayıcı), 1.6'da refc çöp toplayıcı; `ptr` ve `alloc` ile elle yönetim de mümkün",
    used_for="sistem programlama, komut satırı araçları, oyunlar, web arka ucu, gömülü sistemler, betikleme",
    tooling="nim derleyicisi (`nim c`, `nim r`), nimble (paket yöneticisi), std/unittest (test), nimpretty (biçim), nimsuggest / nimlangserver (dil sunucusu)",
    ext=".nim",
    version="Nim 2.0 (1.6 uyumlu)",
    card=(
        "Nim, Andreas Rumpf'un geliştirdiği, ilk sürümü 2008'de yayımlanan, Python'a benzeyen "
        "girintili sözdizimine sahip, statik tipli ve derlenen bir sistem programlama dilidir. "
        "Derleyici kodu önce C'ye (ya da C++, Objective-C veya JavaScript'e) çevirir, ardından bir "
        "C derleyicisiyle yerel makine koduna derler; bu sayede C'ye yakın hız ve küçük, bağımsız "
        "çalıştırılabilir dosyalar elde edilir. Tip sistemi statik ve güçlüdür: tip çıkarımı, "
        "jenerikler, distinct tipler, ayrıca derleme zamanında kod üreten template ve macro "
        "sistemi vardır. Bellek Nim 2.0'da varsayılan olarak ORC ile (referans sayımı ve döngü "
        "toplayıcı) yönetilir; 1.6'da varsayılan refc çöp toplayıcısıydı. Eşzamanlılık için iş "
        "parçacıkları ve asyncdispatch ile async/await sunulur. Standart kütüphane strutils, "
        "sequtils, tables, json, httpclient gibi modüller içerir; paketler nimble ile yönetilir."
    ),
    pitfalls=(
        "`echo` argümanlarını aradaki boşluk olmadan birleştirir: `echo \"x\", 1` çıktısı `x1` olur; boşluk için `echo a, \" \", b` ya da `seq.join(\" \")` kullan.",
        "`/` tam sayılarda bile `float` döndürür: `7 / 2` sonucu `3.5`'tir; tam sayı bölmesi `7 div 2`, kalan `7 mod 2` ile alınır (`%` kalan işleci değildir).",
        "Tanımlayıcılar stil duyarsızdır: ilk harf dışında büyük/küçük harf ve alt çizgi yok sayılır, yani `myValue`, `my_value` ve `myvalue` aynı addır.",
        "`..` aralığı üst sınırı da kapsar: `for i in 0 .. s.len` taşma hatası verir; dizileri `0 ..< s.len` ya da `0 .. s.high` ile gez.",
        "`seq` ve `string` değer semantiğine sahiptir: `var b = a` kopya oluşturur ve `b.add 1` `a`'yı değiştirmez; paylaşılan nesne için `ref object` kullan.",
    ),
    filename="main.nim",
    run_cmd="nim r main.nim",
    toolchain="Nim derleyicisi (nim-lang.org) + bir C derleyicisi (gcc, clang ya da MSVC)",
    comment="#",
    index_base=0,
    snippets={
        "hello": 'echo "Merhaba, nexus!"',
        "fibonacci": '''import std/strutils

proc fibonacci(n: int): seq[int] =
  ## İlk n Fibonacci sayısını döndürür.
  var a = 0
  var b = 1
  for _ in 1 .. n:
    result.add a
    let next = a + b
    a = b
    b = next

echo fibonacci(10).join(" ")''',
        "factorial": '''proc factorial(n: int): int =
  result = 1
  for i in 2 .. n:
    result *= i

echo "10! = ", factorial(10)''',
        "primes": '''import std/strutils

proc isPrime(n: int): bool =
  if n < 2:
    return false
  var d = 2
  while d * d <= n:
    if n mod d == 0:
      return false
    inc d
  return true

var primes: seq[int]
for n in 2 .. 30:
  if isPrime(n):
    primes.add n

echo primes.join(" ")''',
        "fizzbuzz": '''for i in 1 .. 15:
  if i mod 15 == 0:
    echo "FizzBuzz"
  elif i mod 3 == 0:
    echo "Fizz"
  elif i mod 5 == 0:
    echo "Buzz"
  else:
    echo i''',
        "reverse": '''import std/unicode

let text = "nexus"
echo text.reversed()''',
        "sort": '''import std/[algorithm, strutils]

var numbers = @[5, 3, 8, 1, 9, 2]
numbers.sort()
echo numbers.join(" ")''',
        "wordcount": '''import std/[algorithm, sequtils, strutils, tables]

let text = "elma armut elma kiraz armut elma"
var counts = initTable[string, int]()
for word in text.splitWhitespace():
  counts[word] = counts.getOrDefault(word) + 1

for word in sorted(toSeq(counts.keys)):
  echo word, ": ", counts[word]''',
        "class": '''import std/strformat

type
  Player = object
    name: string
    score: int

proc describe(p: Player): string =
  fmt"{p.name}: {p.score} puan"

let player = Player(name: "Ada", score: 36)
echo player.describe()''',
        "file": '''import std/strutils

const path = "nexus_demo.txt"

writeFile(path, "nexus\\n")
let content = readFile(path)
echo content.strip()''',
        "error": '''import std/strutils

try:
  let number = parseInt("abc")
  echo number
except ValueError:
  echo "Hata bulundu"''',
        "gcd": '''proc gcd(a, b: int): int =
  var x = a
  var y = b
  while y != 0:
    let r = x mod y
    x = y
    y = r
  result = x

echo "gcd(48, 18) = ", gcd(48, 18)''',
        "binsearch": '''proc binarySearch(values: openArray[int], target: int): int =
  var lo = 0
  var hi = values.high
  while lo <= hi:
    let mid = (lo + hi) div 2
    if values[mid] == target:
      return mid
    elif values[mid] < target:
      lo = mid + 1
    else:
      hi = mid - 1
  return -1

let index = binarySearch([1, 3, 5, 7, 9, 11], 7)
if index >= 0:
  echo "Bulundu: indeks ", index
else:
  echo "Bulunamadi"''',
        "palindrome": '''import std/unicode

proc isPalindrome(text: string): bool =
  text == text.reversed()

let word = "kayak"
if isPalindrome(word):
  echo word, " bir palindrom"
else:
  echo word, " palindrom degil"''',
    },
    notes={
        "reverse": "`std/unicode` içindeki `reversed` metni UTF-8 karakterleri (rune) bazında çevirir; `std/algorithm.reversed` ise `seq[char]` döndürür.",
        "wordcount": "Kısa yol: `toCountTable(text.splitWhitespace())`; `Table` gezinme sırası garanti olmadığından anahtarlar sıralanır.",
        "file": "`readFile` ve `writeFile` her zaman erişilebilir; satır satır okumak için `for line in lines(path)` kullanılır.",
    },
    range_print='''for i in @A@ .. @B@:
  echo i''',
    range_sum='''var total = 0
for i in @A@ .. @B@:
  total += i
echo total''',
    loop_print='''for i in @A@ .. @B@:
  if @COND@:
    echo i''',
    loop_sum='''var total = 0
for i in @A@ .. @B@:
  if @COND@:
    total += i
echo total''',
    cond_mod="i mod @K@ == 0",
    cond_notmod="i mod @K@ != 0",
    cond_and="@X@ and @Y@",
    syntax={
        "yorum": '''# tek satırlık yorum
## belgelendirme yorumu (nim doc kullanır)
#[ çok satırlı
   yorum ]#''',
        "degisken": '''var count = 0             # değiştirilebilir
let name = "Ada"          # bir kez atanır
var ratio: float = 0.75   # tip açıkça yazılabilir''',
        "sabit": '''const MaxSize = 100       # derleme zamanında bilinmeli
const Greeting = "Merhaba"''',
        "fonksiyon": '''proc add(a: int, b = 0): int =
  a + b

func square(x: int): int = x * x   # yan etkisiz''',
        "kosul": '''if x > 0:
  echo "pozitif"
elif x == 0:
  echo "sifir"
else:
  echo "negatif"''',
        "dongu_for": '''for i in 0 ..< 5:          # 0, 1, 2, 3, 4
  echo i
for i, fruit in fruits:    # indeks ve değer
  echo i, ": ", fruit''',
        "dongu_while": '''var n = 3
while n > 0:
  echo n
  dec n''',
        "liste": '''var nums = @[1, 2, 3]     # seq: dinamik dizi
nums.add 4
let first = nums[0]
let last = nums[^1]        # son eleman
let fixed = [1, 2, 3]      # array: sabit boyutlu''',
        "sozluk": '''import std/tables
var ages = {"Ada": 36}.toTable
ages["Linus"] = 54
echo ages.getOrDefault("Grace", 0)
for name, age in ages:
  echo name, " ", age''',
        "metin": '''import std/[strutils, strformat]
let name = "nexus"
echo fmt"Merhaba, {name}!"
echo name.toUpperAscii, " ", name.len, " ", name.replace("x", "ks")
echo "a" & "b"             # birleştirme: &''',
        "sinif": '''type
  Point = object
    x, y: float

proc `$`(p: Point): string = "(" & $p.x & ", " & $p.y & ")"
echo Point(x: 1, y: 2)''',
        "hata": '''try:
  let value = parseInt(text)
except ValueError as err:
  echo "Hata: ", err.msg
finally:
  echo "bitti"''',
        "import": '''import std/strutils              # tüm modül
import std/[tables, sequtils]    # birden çok modül
from std/math import sqrt, PI    # yalnızca seçilenler
import mymodule                  # aynı klasördeki mymodule.nim''',
        "giris": '''stdout.write "Adin: "
let name = stdin.readLine()''',
        "lambda": '''import std/[sequtils, sugar]
let square = proc (x: int): int = x * x
echo square(4)
echo @[1, 2, 3].map(x => x * 10)   # sugar: =>
echo @[1, 2, 3].mapIt(it * 10)     # şablon: it''',
    },
    extras={
        "http_get": '''import std/httpclient

# HTTPS için SSL ile derle: nim r -d:ssl main.nim
let client = newHttpClient(timeout = 10_000)
try:
  let response = client.get("https://example.com")
  echo response.status, " ", response.body.len
finally:
  client.close()''',
        "json": '''import std/json

let data = %*{"name": "nexus", "langs": 35}
echo data.pretty()

let parsed = parseJson($data)
echo parsed["langs"].getInt()''',
        "async": '''import std/asyncdispatch

proc fetch(name: string, delayMs: int): Future[string] {.async.} =
  await sleepAsync(delayMs)
  return name & " bitti"

proc main() {.async.} =
  let results = await all(fetch("a", 200), fetch("b", 100))
  echo results

waitFor main()''',
        "web_server": '''import std/[asyncdispatch, asynchttpserver]

proc handler(req: Request) {.async.} =
  let headers = newHttpHeaders({"Content-Type": "text/plain; charset=utf-8"})
  await req.respond(Http200, "Merhaba, nexus!", headers)

let server = newAsyncHttpServer()
echo "http://127.0.0.1:8080 dinleniyor"
waitFor server.serve(Port(8080), handler, address = "127.0.0.1")''',
        "cli_args": '''import std/[os, strutils]

let args = commandLineParams()
if args.len == 0:
  quit("Kullanim: main <isim> [adet]", 1)

let count = if args.len > 1: parseInt(args[1]) else: 1
for _ in 1 .. count:
  echo "Merhaba, ", args[0], "!"''',
        "regex": '''import std/re  # çalışma anında PCRE kütüphanesi gerekir

let text = "Ada 36, Linus 54"
for item in text.findAll(re"[A-Za-z]+ [0-9]+"):
  echo item

if text =~ re"([A-Za-z]+) ([0-9]+)":
  echo matches[0], " / ", matches[1]''',
        "datetime": '''import std/times

let current = now()
echo current.format("yyyy-MM-dd HH:mm:ss")

let nextWeek = current + 7.days
echo nextWeek.format("yyyy-MM-dd")''',
        "random": '''import std/random

randomize()
echo rand(1 .. 6)
echo sample(["tas", "kagit", "makas"])''',
        "unit_test": '''import std/unittest

proc add(a, b: int): int = a + b

suite "add":
  test "iki sayiyi toplar":
    check add(2, 3) == 5
    check add(-1, 1) == 0''',
        "input": '''stdout.write "Adin: "
let name = stdin.readLine()
echo "Merhaba, ", name, "!"''',
        "thread": '''# Nim 2.0'da iş parçacıkları varsayılan olarak açık; 1.6'da --threads:on ile derle.
proc work(n: int) {.thread.} =
  echo n, " * ", n, " = ", n * n

var threads: array[4, Thread[int]]
for i in 0 ..< threads.len:
  createThread(threads[i], work, i)
joinThreads(threads)''',
        "game_loop": '''import std/[monotimes, os, strformat, times]

var x = 0.0
let speed = 40.0
var last = getMonoTime()
for _ in 1 .. 60:
  let current = getMonoTime()
  let dt = (current - last).inNanoseconds.float / 1e9
  last = current
  x += speed * dt           # güncelle
  echo fmt"x = {x:.2f}"     # çiz
  sleep(16)                 # yaklaşık 60 kare/sn''',
        "3d": '''# Bir küpün OBJ dosyasını yazar (Blender gibi araçlarla açılır).
import std/strutils

let faces = [[1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2], [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4]]
var obj = ""
for x in 0 .. 1:
  for y in 0 .. 1:
    for z in 0 .. 1:
      obj.add "v " & $x & " " & $y & " " & $z & "\\n"
for face in faces:
  obj.add "f " & face.join(" ") & "\\n"

writeFile("cube.obj", obj)
echo "cube.obj kaydedildi"''',
    },
    keywords=(
        "addr", "and", "as", "asm", "bind", "block", "break", "case", "cast", "concept", "const",
        "continue", "converter", "defer", "discard", "distinct", "div", "do", "elif", "else", "end",
        "enum", "except", "export", "finally", "for", "from", "func", "if", "import", "in",
        "include", "interface", "is", "isnot", "iterator", "let", "macro", "method", "mixin", "mod",
        "nil", "not", "notin", "object", "of", "or", "out", "proc", "ptr", "raise", "ref", "return",
        "shl", "shr", "static", "template", "try", "tuple", "type", "using", "var", "when", "while",
        "xor", "yield",
    ),
    builtins=(
        "echo", "len", "high", "low", "add", "del", "insert", "inc", "dec", "ord", "chr", "int",
        "float", "string", "bool", "char", "seq", "array", "openArray", "set", "Table",
        "CountTable", "HashSet", "newSeq", "newString", "readFile", "writeFile", "readLine",
        "lines", "stdin", "stdout", "quit", "assert", "doAssert", "result", "toSeq", "mapIt",
        "filterIt", "sort", "sorted", "reversed", "join", "split", "splitWhitespace", "strip",
        "parseInt", "parseFloat", "toUpperAscii", "toLowerAscii", "contains", "startsWith",
        "endsWith", "replace", "initTable", "toTable", "getOrDefault", "hasKey", "pairs", "items",
        "countup", "countdown", "sum", "sqrt", "rand", "randomize", "sleep", "fmt", "strutils",
        "sequtils", "tables", "algorithm", "strformat", "math", "os", "json", "times", "ValueError",
        "IOError", "KeyError", "RootObj",
    ),
    signatures=(
        "proc ", "echo ", "import std/", "@[", "{.", "..<", " mod ", "seq[", "func ", "discard ",
        ": int =", "): string =",
    ),
)
