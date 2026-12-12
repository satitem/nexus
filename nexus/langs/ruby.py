"""Ruby dil paketi — Ruby 2.7+ (CRuby/MRI) üzerinde çalışan örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="ruby",
    name="Ruby",
    aliases=("ruby",),
    weak_aliases=("rb",),
    fence="ruby",
    year=1995,
    creator="Yukihiro \"Matz\" Matsumoto",
    paradigm="çok paradigmalı: saf nesne yönelimli (her değer nesnedir), prosedürel, fonksiyonel öğeler (blok, Proc, lambda); güçlü metaprogramlama",
    typing="dinamik ve güçlü; ördek tiplemesi (duck typing); isteğe bağlı statik denetim için ayrı RBS imza dosyaları (Ruby 3.0+) ve Sorbet/Steep gibi harici araçlar",
    execution="yorumlanır: CRuby (MRI) kaynak kodu YARV bayt koduna derleyip sanal makinede çalıştırır; Ruby 3.1+ isteğe bağlı YJIT anında (JIT) derleyicisi içerir",
    memory="otomatik: kuşaksal (generational) ve artımlı işaretle-ve-süpür çöp toplayıcı; Ruby 2.7'den beri `GC.compact` ile sıkıştırma",
    used_for="web arka ucu (Ruby on Rails, Sinatra), betikleme ve otomasyon, DevOps araçları, DSL'ler, hızlı prototipleme",
    tooling="gem / RubyGems (paket), Bundler + Gemfile (bağımlılık), Rake (görev), irb (REPL), Minitest / RSpec (test), RuboCop (stil ve statik analiz), rbenv / rvm (sürüm yönetimi)",
    ext=".rb",
    version="Ruby 2.7+",
    card=(
        "Ruby, Yukihiro \"Matz\" Matsumoto'nun 1995'te yayımladığı, okunabilirliği ve programcı "
        "mutluluğunu öne alan yorumlanan bir dildir. Saf nesne yönelimlidir: sayılar, `nil` ve "
        "sınıflar dahil her değer bir nesnedir; tek kalıtım vardır, ortak davranış modüllerle "
        "karıştırılır (mixin). Dinamik ve güçlü tiplidir: ördek tiplemesi esastır, yine de `\"1\" + 1` "
        "sessizce dönüşmez, TypeError verir. Bloklar (`do ... end`, `{ }`) ve `each`, `map`, `select` "
        "gibi Enumerable metotları dilin merkezindedir; esnek sözdizimi ve metaprogramlama DSL yazmayı "
        "kolaylaştırır. Bellek, kuşaksal ve artımlı bir çöp toplayıcıyla yönetilir. CRuby'deki GVL "
        "yüzünden Thread'ler CPU işini paralel yürütmez; G/Ç beklemeleri için iş parçacıkları, gerçek "
        "paralellik için süreçler ya da Ruby 3.0'la gelen deneysel Ractor kullanılır. RubyGems ve "
        "Bundler ekosistemi, özellikle Ruby on Rails, en büyük gücüdür."
    ),
    pitfalls=(
        "`puts [1, 2, 3]` diziyi tek satırda yazmaz, her öğeyi ayrı satıra basar; tek satır için `puts [1, 2, 3].join(\" \")`, hata ayıklarken `p dizi` kullan.",
        "Yalnızca `nil` ve `false` yanlıştır: `0`, `\"\"` ve `[]` doğru (truthy) sayılır, yani `if 0` bloğu çalışır.",
        "`\"abc\".to_i` hata vermez, sessizce `0` döndürür; geçersiz girdiyi yakalamak için `ArgumentError` fırlatan `Integer(\"abc\")` kullan.",
        "`Hash.new([])` tüm anahtarlara aynı dizi nesnesini verir: `h[:a] << 1` anahtar eklemez, paylaşılan varsayılanı değiştirir (`h[:b]` de `[1]` olur); `Hash.new { |h, k| h[k] = [] }` kullan.",
        "Tam sayı bölmesi tam sayı döndürür: `7 / 2` sonucu `3`'tür; ondalıklı sonuç için `7 / 2.0` veya `7.fdiv(2)` yaz.",
    ),
    filename="main.rb",
    run_cmd="ruby main.rb",
    toolchain="Ruby (ruby-lang.org)",
    comment="#",
    index_base=0,
    snippets={
        "hello": 'puts "Merhaba, nexus!"',
        "fibonacci": '''def fibonacci(n)
  # İlk n Fibonacci sayısını dizi olarak döndürür.
  seq = []
  a, b = 0, 1
  n.times do
    seq << a
    a, b = b, a + b
  end
  seq
end

puts fibonacci(10).join(" ")''',
        "factorial": '''def factorial(n)
  (1..n).reduce(1, :*)
end

puts "10! = #{factorial(10)}"''',
        "primes": '''def prime?(n)
  return false if n < 2

  i = 2
  while i * i <= n
    return false if (n % i).zero?

    i += 1
  end
  true
end

primes = (2..30).select { |n| prime?(n) }
puts primes.join(" ")''',
        "fizzbuzz": '''(1..15).each do |i|
  if (i % 15).zero?
    puts "FizzBuzz"
  elsif (i % 3).zero?
    puts "Fizz"
  elsif (i % 5).zero?
    puts "Buzz"
  else
    puts i
  end
end''',
        "reverse": '''text = "nexus"
puts text.reverse''',
        "sort": '''numbers = [5, 3, 8, 1, 9, 2]
puts numbers.sort.join(" ")''',
        "wordcount": '''text = "elma armut elma kiraz armut elma"
counts = text.split.tally

counts.sort.each do |word, count|
  puts "#{word}: #{count}"
end''',
        "class": '''class Player
  attr_reader :name, :score

  def initialize(name, score)
    @name = name
    @score = score
  end

  def describe
    "#{name}: #{score} puan"
  end
end

player = Player.new("Ada", 36)
puts player.describe''',
        "file": r'''File.write("nexus_demo.txt", "nexus\n")

content = File.read("nexus_demo.txt")
puts content.strip''',
        "error": '''begin
  number = Integer("abc")
  puts number
rescue ArgumentError
  puts "Hata bulundu"
end''',
        "gcd": '''def gcd(a, b)
  until b.zero?
    a, b = b, a % b
  end
  a
end

puts "gcd(48, 18) = #{gcd(48, 18)}"''',
        "binsearch": '''def binary_search(items, target)
  low = 0
  high = items.length - 1
  while low <= high
    mid = (low + high) / 2
    if items[mid] == target
      return mid
    elsif items[mid] < target
      low = mid + 1
    else
      high = mid - 1
    end
  end
  nil
end

index = binary_search([1, 3, 5, 7, 9, 11], 7)
if index
  puts "Bulundu: indeks #{index}"
else
  puts "Bulunamadi"
end''',
        "palindrome": '''def palindrome?(text)
  text == text.reverse
end

word = "kayak"
if palindrome?(word)
  puts "#{word} bir palindrom"
else
  puts "#{word} palindrom degil"
end''',
    },
    notes={
        "wordcount": "`tally` Ruby 2.7 ile geldi; daha eski sürümlerde `Hash.new(0)` ile `counts[word] += 1` sayılır.",
        "file": "`File.write` ve `File.read` dosyayı kendileri açıp kapatır; satır satır okumak için `File.foreach` kullanılır.",
        "gcd": "Hazır yöntem de vardır: `48.gcd(18)` doğrudan `6` döndürür.",
        "binsearch": "Standart kütüphanede hazır ikili arama da vardır: `[1, 3, 5, 7, 9, 11].bsearch_index { |x| x >= 7 }` sonucu `3`'tür.",
    },
    range_print='''(@A@..@B@).each do |i|
  puts i
end''',
    range_sum='''total = (@A@..@B@).sum
puts total''',
    loop_print='''(@A@..@B@).each do |i|
  puts i if @COND@
end''',
    loop_sum='''total = 0
(@A@..@B@).each do |i|
  total += i if @COND@
end
puts total''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''# tek satırlık yorum
=begin
Çok satırlı yorum (=begin ve =end satır başında olmalı)
=end''',
        "degisken": '''name = "Ada"       # yerel değişken
age = 36
ratio = 0.75
@score = 10        # örnek (instance) değişkeni
$debug_mode = true # global değişken; az kullan''',
        "sabit": '''MAX_SIZE = 100                    # büyük harfle başlayan ad sabittir
COLORS = %w[kirmizi mavi].freeze  # nesneyi de dondur
# MAX_SIZE = 200 hata değil, yalnızca uyarı verir''',
        "fonksiyon": '''def add(a, b = 0)
  a + b  # son ifade otomatik döndürülür
end

def greet(name:, greeting: "Merhaba")  # anahtar kelimeli argümanlar
  "#{greeting}, #{name}!"
end''',
        "kosul": '''if x > 0
  puts "pozitif"
elsif x.zero?
  puts "sifir"
else
  puts "negatif"
end''',
        "dongu_for": '''5.times { |i| puts i }      # 0..4
(1..3).each { |i| puts i }  # 1, 2, 3

items.each_with_index do |item, i|
  puts "#{i}: #{item}"
end''',
        "dongu_while": '''while n > 0
  n -= 1
end

n += 1 until n >= 10  # until = while not''',
        "liste": '''items = [1, 2, 3]
items << 4
first = items[0]
last = items[-1]
squares = items.map { |x| x * x }''',
        "sozluk": '''ages = { "Ada" => 36 }
ages["Linus"] = 54
puts ages.fetch("Ada", 0)
ages.each { |name, age| puts "#{name} #{age}" }
point = { x: 1, y: 2 }  # Symbol anahtarlar: point[:x]''',
        "metin": '''name = "nexus"
puts "Merhaba, #{name}!"       # interpolasyon yalnızca çift tırnakta
puts name.upcase, name.length  # her argüman ayrı satıra
puts name.sub("x", "ks") + "!"''',
        "sinif": '''class Point
  attr_accessor :x, :y

  def initialize(x, y)
    @x, @y = x, y
  end
end''',
        "hata": '''begin
  value = Integer(text)
rescue ArgumentError => e
  puts "Hata: #{e.message}"
ensure
  puts "bitti"
end''',
        "import": '''require "json"             # standart kütüphane ya da gem
require_relative "helper"  # aynı klasördeki helper.rb
include Math               # modülü karıştır: sqrt(2) doğrudan çağrılır''',
        "giris": '''print "Adin: "
name = $stdin.gets.chomp  # yalın gets, ARGV'de dosya varsa onu okur''',
        "lambda": '''square = ->(x) { x * x }
puts square.call(4)  # veya square.(4), square[4]
add = lambda { |a, b| a + b }
doubled = [1, 2, 3].map { |n| n * 2 }  # blok''',
    },
    extras={
        "http_get": '''require "net/http"

uri = URI("https://example.com")
response = Net::HTTP.get_response(uri)  # https için SSL'i kendisi açar

puts response.code
puts response.body.length''',
        "json": '''require "json"

data = { "name" => "nexus", "langs" => 35 }
text = JSON.pretty_generate(data)
puts text

parsed = JSON.parse(text)
puts parsed["langs"]''',
        "async": '''# Ruby'de yerleşik async/await yoktur; G/Ç beklemeleri Thread'lerle örtüştürülür.
# (Fiber tabanlı tam async için "async" gem'i kullanılır.)
def fetch(name, delay)
  sleep delay
  "#{name} bitti"
end

tasks = [["a", 0.2], ["b", 0.1]].map do |name, delay|
  Thread.new { fetch(name, delay) }
end

p tasks.map(&:value)  # value, iş parçacığını bekleyip sonucunu döndürür''',
        "web_server": r'''require "socket"

server = TCPServer.new("127.0.0.1", 8080)
puts "http://127.0.0.1:8080 dinleniyor"

loop do
  client = server.accept
  request_line = client.gets.to_s
  # İstek başlıklarını boş satıra kadar oku
  loop do
    line = client.gets
    break if line.nil? || line == "\r\n"
  end

  body = "Merhaba, nexus!"
  headers = [
    "HTTP/1.1 200 OK",
    "Content-Type: text/plain; charset=utf-8",
    "Content-Length: #{body.bytesize}",
    "Connection: close"
  ]
  client.write(headers.join("\r\n") + "\r\n\r\n" + body)
  client.close
  puts request_line.strip
end''',
        "db": '''# SQLite sürücüsü standart kütüphanede yoktur: gem install sqlite3
require "sqlite3"

db = SQLite3::Database.new(":memory:")
db.execute("CREATE TABLE players (name TEXT, score INTEGER)")
db.execute("INSERT INTO players VALUES (?, ?)", ["Ada", 36])
db.execute("SELECT name, score FROM players") do |name, score|
  puts "#{name} #{score}"
end
db.close''',
        "cli_args": '''require "optparse"

options = { count: 1 }
OptionParser.new do |opts|
  opts.banner = "Kullanim: ruby main.rb [secenekler] ISIM"
  opts.on("-c", "--count N", Integer, "Tekrar sayisi") { |n| options[:count] = n }
end.parse!

name = ARGV.fetch(0, "dunya")
options[:count].times { puts "Merhaba, #{name}!" }''',
        "regex": r'''text = "Ada 36, Linus 54"
text.scan(/([A-Za-z]+) (\d+)/) do |name, age|
  puts "#{name} #{age.to_i}"
end

if (m = text.match(/(?<name>\w+) (?<age>\d+)/))
  puts m[:name], m[:age]
end''',
        "datetime": '''require "date"

now = Time.now
puts now.strftime("%d.%m.%Y %H:%M")
puts Date.today + 7  # bir hafta sonrası

hour_ago = now - 3600  # Time + / - saniye cinsindendir
puts hour_ago.strftime("%H:%M")''',
        "random": '''puts rand(1..6)  # zar
puts %w[tas kagit makas].sample

rng = Random.new(42)  # tohumlu, tekrarlanabilir
puts rng.rand(100)''',
        "unit_test": '''require "minitest/autorun"

def add(a, b)
  a + b
end

class AddTest < Minitest::Test
  def test_add
    assert_equal 5, add(2, 3)
  end
end''',
        "input": '''print "Adin: "
name = $stdin.gets.to_s.chomp
puts "Merhaba, #{name}!"''',
        "thread": '''# CRuby'de GVL vardır: Thread'ler G/Ç'yi örtüştürür, CPU işini paralel yürütmez.
counter = 0
lock = Mutex.new

threads = Array.new(4) do
  Thread.new do
    1000.times { lock.synchronize { counter += 1 } }
  end
end
threads.each(&:join)

puts counter  # 4000''',
        "game_loop": '''x = 0.0
speed = 40.0
last = Process.clock_gettime(Process::CLOCK_MONOTONIC)

60.times do
  now = Process.clock_gettime(Process::CLOCK_MONOTONIC)
  dt = now - last
  last = now
  x += speed * dt             # güncelle
  puts format("x = %.2f", x)  # çiz
  sleep(1.0 / 60)             # kare hızını sabitle
end''',
        "3d": '''# Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
vertices = [0, 1].product([0, 1], [0, 1])
faces = [[1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2], [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4]]

File.open("cube.obj", "w") do |f|
  vertices.each { |x, y, z| f.puts "v #{x} #{y} #{z}" }
  faces.each { |face| f.puts "f #{face.join(" ")}" }
end

puts "cube.obj kaydedildi"''',
    },
    keywords=(
        "BEGIN", "END", "alias", "and", "begin", "break", "case", "class", "def", "defined?",
        "do", "else", "elsif", "end", "ensure", "false", "for", "if", "in", "module", "next",
        "nil", "not", "or", "redo", "rescue", "retry", "return", "self", "super", "then", "true",
        "undef", "unless", "until", "when", "while", "yield", "__FILE__", "__LINE__",
        "__ENCODING__",
    ),
    builtins=(
        "puts", "print", "gets", "require", "require_relative", "attr_reader", "attr_writer",
        "attr_accessor", "include", "extend", "raise", "loop", "lambda", "proc", "rand", "sleep",
        "format", "sprintf", "freeze", "initialize", "Integer", "Float", "String", "Array", "Hash",
        "Symbol", "Range", "Struct", "Proc", "Object", "Kernel", "Comparable", "Enumerable",
        "Math", "File", "Dir", "IO", "Time", "Thread", "Mutex", "Queue", "Fiber", "Random",
        "StandardError", "ArgumentError", "TypeError", "NoMethodError", "NameError",
        "ZeroDivisionError", "RuntimeError", "KeyError", "IndexError", "each", "map", "select",
        "reject", "reduce", "inject", "each_with_index", "times", "upto", "join", "split", "strip",
        "chomp", "reverse", "sort", "sort_by", "tally", "length", "size", "to_s", "to_i", "to_sym",
        "JSON", "Set",
    ),
    signatures=(
        "puts ", "def initialize", "attr_reader", "attr_accessor", ".each do |", " do |",
        ".map { |", "elsif ", "rescue ", "require_relative", ".new(", "#{",
    ),
)
