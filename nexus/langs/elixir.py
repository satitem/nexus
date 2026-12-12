"""Elixir dil paketi — Elixir 1.12+ (Erlang/OTP 22+) betikleri (`elixir main.exs`)."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="elixir",
    name="Elixir",
    aliases=("elixir",),
    weak_aliases=(),
    fence="elixir",
    year=2012,
    creator="José Valim",
    paradigm="fonksiyonel, eşzamanlı (aktör modeli), makrolarla metaprogramlama",
    typing="dinamik ve güçlü; desen eşleme ve guard'larla denetim; isteğe bağlı `@spec` + Dialyzer, Elixir 1.17'den beri derleyicide kademeli (set-teorik) tip denetimi",
    execution="derlenir: BEAM bayt koduna (.beam) çevrilip Erlang sanal makinesinde çalışır; .exs betikleri bellekte derlenip hemen çalıştırılır",
    memory="otomatik: her BEAM sürecinin kendi yığını ve kendi kuşaksal çöp toplayıcısı vardır (küresel duraklama yok); büyük ikili veriler paylaşımlı ve referans sayımlıdır",
    used_for="web arka ucu ve gerçek zamanlı uygulamalar (Phoenix, LiveView), dağıtık ve hata toleranslı servisler, veri işleme hatları, gömülü sistemler (Nerves)",
    tooling="Mix (proje, derleme, görev), Hex (paket deposu), IEx (REPL), ExUnit (test), mix format (biçim), ExDoc (belge), Credo / Dialyzer (statik analiz)",
    ext=".exs",
    version="Elixir 1.12+ (Erlang/OTP 22+)",
    card=(
        "Elixir, José Valim'in ilk sürümünü 2012'de yayımladığı, Erlang sanal makinesi BEAM üzerinde "
        "çalışan fonksiyonel ve eşzamanlı bir dildir; Erlang kütüphanelerini doğrudan çağırabilir. "
        "Dinamik ve güçlü tiplidir: veriler değişmezdir, değişkenler yalnızca yeniden bağlanır; akış "
        "desen eşleme (pattern matching), guard'lar ve `|>` boru işleciyle kurulur, makrolar dili "
        "kendi içinden genişletmeye izin verir. Eşzamanlılık aktör modeline dayanır: çok hafif BEAM "
        "süreçleri bellek paylaşmadan mesajlaşır ve her süreç kendi yığınını kendi çöp toplayıcısıyla "
        "temizler, bu yüzden duraklamalar kısa ve yereldir. OTP'nin supervisor ağaçları \"bırak çöksün\" "
        "(let it crash) yaklaşımıyla hata toleranslı, dağıtık sistemler kurmayı kolaylaştırır. Mix, IEx "
        "ve ExUnit dille birlikte gelir, paketler Hex üzerinden dağıtılır; Phoenix/LiveView (web), "
        "Nerves (gömülü) ve Nx (sayısal hesaplama) ekosistemin öne çıkan projeleridir."
    ),
    pitfalls=(
        "`Integer.parse(\"abc\")` istisna fırlatmaz, `:error` döndürür ve `Integer.parse(\"12abc\")` `{12, \"abc\"}` verir; tam dönüşümü `{n, \"\"}` deseniyle denetle ya da hata fırlatan `String.to_integer/1` kullan.",
        "Veriler değişmezdir: `Map.put(ages, \"Ada\", 37)` `ages`'i değiştirmez, yeni bir map döndürür; sonucu yeniden bağlamazsan (`ages = Map.put(ages, \"Ada\", 37)`) değişiklik kaybolur.",
        "Tek tırnak metin değil karakter listesidir: `'abc' == \"abc\"` yanlıştır ve `IO.inspect([65, 66])` sayılar yerine `~c\"AB\"` (eski sürümlerde `'AB'`) basar.",
        "Map'lerde anahtar sırasına güvenilmez (32'den fazla anahtarda düzen bozulur); sıralı çıktı için `map |> Enum.sort()` kullan.",
        "`5..1` boş değil azalan bir aralıktır (`Enum.to_list(5..1)` sonucu `[5, 4, 3, 2, 1]`); başlangıç bitişten büyük olabiliyorsa adımı açıkça yaz: `a..b//1` (Elixir 1.12+).",
    ),
    filename="main.exs",
    run_cmd="elixir main.exs",
    toolchain="Elixir + Erlang/OTP (elixir-lang.org)",
    comment="#",
    index_base=0,
    snippets={
        "hello": 'IO.puts("Merhaba, nexus!")',
        "fibonacci": '''defmodule Fibonacci do
  # İlk n Fibonacci sayısını liste olarak döndürür.
  def sequence(n) do
    {0, 1}
    |> Stream.unfold(fn {a, b} -> {a, {b, a + b}} end)
    |> Enum.take(n)
  end
end

Fibonacci.sequence(10)
|> Enum.join(" ")
|> IO.puts()''',
        "factorial": '''defmodule Math do
  def factorial(0), do: 1
  def factorial(n) when n > 0, do: n * factorial(n - 1)
end

IO.puts("10! = #{Math.factorial(10)}")''',
        "primes": '''defmodule Primes do
  def prime?(n) when n < 2, do: false
  def prime?(n), do: no_divisor?(n, 2)

  defp no_divisor?(n, d) when d * d > n, do: true
  defp no_divisor?(n, d) when rem(n, d) == 0, do: false
  defp no_divisor?(n, d), do: no_divisor?(n, d + 1)
end

2..30
|> Enum.filter(&Primes.prime?/1)
|> Enum.join(" ")
|> IO.puts()''',
        "fizzbuzz": '''Enum.each(1..15, fn i ->
  case {rem(i, 3), rem(i, 5)} do
    {0, 0} -> IO.puts("FizzBuzz")
    {0, _} -> IO.puts("Fizz")
    {_, 0} -> IO.puts("Buzz")
    _ -> IO.puts(i)
  end
end)''',
        "reverse": '''"nexus"
|> String.reverse()
|> IO.puts()''',
        "sort": '''[5, 3, 8, 1, 9, 2]
|> Enum.sort()
|> Enum.join(" ")
|> IO.puts()''',
        "wordcount": '''"elma armut elma kiraz armut elma"
|> String.split()
|> Enum.frequencies()
|> Enum.sort()
|> Enum.each(fn {word, count} -> IO.puts("#{word}: #{count}") end)''',
        "class": '''defmodule Player do
  defstruct name: "", score: 0

  def new(name, score), do: %Player{name: name, score: score}

  def describe(%Player{name: name, score: score}) do
    "#{name}: #{score} puan"
  end
end

player = Player.new("Ada", 36)
IO.puts(Player.describe(player))''',
        "file": r'''File.write!("nexus_demo.txt", "nexus\n")

"nexus_demo.txt"
|> File.read!()
|> String.trim()
|> IO.puts()''',
        "error": '''try do
  number = String.to_integer("abc")
  IO.puts(number)
rescue
  ArgumentError -> IO.puts("Hata bulundu")
end''',
        "gcd": '''defmodule Euclid do
  def gcd(a, 0), do: a
  def gcd(a, b), do: gcd(b, rem(a, b))
end

IO.puts("gcd(48, 18) = #{Euclid.gcd(48, 18)}")''',
        "binsearch": '''defmodule Search do
  # Demet (tuple) üzerinde arar: elem/2 sabit zamanlıdır.
  def binary_search(items, target) do
    do_search(items, target, 0, tuple_size(items) - 1)
  end

  defp do_search(_items, _target, low, high) when low > high, do: :not_found

  defp do_search(items, target, low, high) do
    mid = div(low + high, 2)

    case elem(items, mid) do
      ^target -> {:ok, mid}
      value when value < target -> do_search(items, target, mid + 1, high)
      _ -> do_search(items, target, low, mid - 1)
    end
  end
end

case Search.binary_search({1, 3, 5, 7, 9, 11}, 7) do
  {:ok, index} -> IO.puts("Bulundu: indeks #{index}")
  :not_found -> IO.puts("Bulunamadi")
end''',
        "palindrome": '''defmodule Text do
  def palindrome?(text), do: text == String.reverse(text)
end

word = "kayak"

if Text.palindrome?(word) do
  IO.puts("#{word} bir palindrom")
else
  IO.puts("#{word} palindrom degil")
end''',
    },
    notes={
        "class": "Elixir'de sınıf yoktur: veri `defstruct`, davranış modül fonksiyonlarıdır; kurucu `Player.new/2` modülün içindedir, çünkü aynı .exs betiğinin üst düzeyinde `%Player{}` yazmak derleme hatası verebilir.",
        "error": "Beklenen hatalar Elixir'de çoğunlukla istisna yerine değerle döner: `Integer.parse(\"abc\")` sonucu `:error`, başarılıysa `{sayı, kalan_metin}` olur.",
        "wordcount": "`Enum.frequencies/1` (Elixir 1.10+) sayımı tek adımda yapar; map sırası garanti olmadığından `Enum.sort/1` şarttır.",
        "binsearch": "Listeler bağlı liste olduğundan `Enum.at/2` O(n)'dir; bu yüzden ikili arama sabit zamanlı `elem/2` sunan demet (tuple) üzerinde yapılır.",
    },
    range_print='''for i <- @A@..@B@ do
  IO.puts(i)
end''',
    range_sum='''total = Enum.sum(@A@..@B@)
IO.puts(total)''',
    loop_print='''for i <- @A@..@B@, @COND@ do
  IO.puts(i)
end''',
    loop_sum='''total =
  @A@..@B@
  |> Enum.filter(fn i -> @COND@ end)
  |> Enum.sum()

IO.puts(total)''',
    cond_mod="rem(i, @K@) == 0",
    cond_notmod="rem(i, @K@) != 0",
    cond_and="@X@ and @Y@",
    syntax={
        "yorum": '''# tek satırlık yorum (çok satırlı yorum sözdizimi yoktur)
defmodule Demo do
  @moduledoc "Modül belgesi (ExDoc bunu okur)"
  @doc "Fonksiyon belgesi"
  def hello, do: :world
end''',
        "degisken": '''name = "Ada"
age = 36
age = age + 1      # yeniden bağlama; verinin kendisi değişmez
{x, y} = {1, 2}    # desen eşlemeyle bağlama''',
        "sabit": '''defmodule Config do
  @max_size 100    # modül özniteliği: derleme anında sabit
  def max_size, do: @max_size
end''',
        "fonksiyon": r'''defmodule Calc do
  def add(a, b \\ 0), do: a + b      # b'nin varsayılanı 0
  def sign(n) when n < 0, do: :negatif
  def sign(_n), do: :pozitif
  defp secret(x), do: x * 2          # defp: modül dışına kapalı
end''',
        "kosul": '''# tek dal: if x > 0, do: "evet", else: "hayir"
cond do
  x > 0 -> IO.puts("pozitif")
  x == 0 -> IO.puts("sifir")
  true -> IO.puts("negatif")
end''',
        "dongu_for": '''for i <- 0..4 do
  IO.puts(i)
end

Enum.each(items, fn item -> IO.puts(item) end)''',
        "dongu_while": '''# while yoktur; döngü kuyruk özyinelemesiyle kurulur (modül içinde)
def countdown(n) when n > 0 do
  IO.puts(n)
  countdown(n - 1)
end
def countdown(_n), do: :ok''',
        "liste": '''items = [1, 2, 3]
items = items ++ [4]          # sona ekleme O(n); başa ekleme [0 | items] O(1)
[first | rest] = items        # baş ve kuyruk
squares = Enum.map(items, fn x -> x * x end)''',
        "sozluk": '''ages = %{"Ada" => 36}
ages = Map.put(ages, "Linus", 54)
IO.puts(Map.get(ages, "Ada", 0))
for {name, age} <- ages, do: IO.puts("#{name} #{age}")''',
        "metin": '''name = "nexus"
IO.puts("Merhaba, #{name}!")
IO.puts(String.upcase(name) <> " " <> Integer.to_string(String.length(name)))
String.replace(name, "x", "ks")''',
        "sinif": '''defmodule Point do
  defstruct x: 0, y: 0
  def norm(%Point{x: x, y: y}), do: :math.sqrt(x * x + y * y)
end
# kullanım: Point.norm(%Point{x: 3, y: 4})''',
        "hata": '''try do
  String.to_integer(text)
rescue
  e in ArgumentError -> IO.puts("Hata: #{Exception.message(e)}")
end
# after bloğu her durumda çalışır; beklenen hatalarda {:ok, v} / {:error, r} tercih edilir''',
        "import": '''alias MyApp.Accounts.User     # kısa ad: User
import Enum, only: [map: 2]    # map/2 öneksiz çağrılır
require Logger                 # makrolarını kullanmak için
use GenServer                  # davranışı modüle ekler''',
        "giris": '''name = IO.gets("Adin: ") |> String.trim()''',
        "lambda": '''square = fn x -> x * x end
IO.puts(square.(4))           # anonim fonksiyon nokta ile çağrılır
double = &(&1 * 2)            # yakalama (capture) kısaltması
Enum.map([1, 2, 3], double)''',
    },
    extras={
        "http_get": '''# Yalnızca standart kütüphane: Erlang'ın :httpc istemcisi (OTP 25+)
:inets.start()
:ssl.start()

ssl_opts = [
  verify: :verify_peer,
  cacerts: :public_key.cacerts_get(),
  customize_hostname_check: [
    match_fun: :public_key.pkix_verify_hostname_match_fun(:https)
  ]
]

request = {~c"https://example.com", []}

case :httpc.request(:get, request, [ssl: ssl_opts, timeout: 10_000], body_format: :binary) do
  {:ok, {{_version, status, _reason}, _headers, body}} ->
    IO.puts("#{status} #{byte_size(body)}")

  {:error, reason} ->
    IO.puts("Hata: #{inspect(reason)}")
end''',
        "json": '''# Elixir 1.18+ yerleşik JSON modülü (eski sürümlerde Jason paketi kullanılır)
data = %{"name" => "nexus", "langs" => 35}
text = JSON.encode!(data)
IO.puts(text)

parsed = JSON.decode!(text)
IO.puts(parsed["langs"])''',
        "async": '''fetch = fn name, delay ->
  Process.sleep(delay)
  "#{name} bitti"
end

tasks = [
  Task.async(fn -> fetch.("a", 200) end),
  Task.async(fn -> fetch.("b", 100) end)
]

IO.inspect(Task.await_many(tasks))''',
        "web_server": r'''# Harici paket olmadan, Erlang'ın :gen_tcp modülüyle en küçük HTTP sunucusu.
# Gerçek projelerde Plug + Bandit/Cowboy ya da Phoenix kullanılır.
defmodule HelloServer do
  def start(port) do
    opts = [:binary, packet: :raw, active: false, reuseaddr: true, ip: {127, 0, 0, 1}]
    {:ok, socket} = :gen_tcp.listen(port, opts)
    IO.puts("http://127.0.0.1:#{port} dinleniyor")
    loop(socket)
  end

  defp loop(socket) do
    {:ok, client} = :gen_tcp.accept(socket)
    {:ok, _request} = :gen_tcp.recv(client, 0)
    body = "Merhaba, nexus!"

    response =
      "HTTP/1.1 200 OK\r\n" <>
        "content-type: text/plain; charset=utf-8\r\n" <>
        "content-length: #{byte_size(body)}\r\n" <>
        "connection: close\r\n\r\n" <> body

    :gen_tcp.send(client, response)
    :gen_tcp.close(client)
    loop(socket)
  end
end

HelloServer.start(8080)''',
        "db": '''# Harici paket olmadan: ETS bellek içi tablo (kalıcı veritabanı için genelde Ecto + PostgreSQL)
table = :ets.new(:players, [:set, :public])
:ets.insert(table, {"Ada", 36})
:ets.insert(table, {"Linus", 54})

for {name, score} <- :ets.tab2list(table) do
  IO.puts("#{name} #{score}")
end

[{"Ada", score}] = :ets.lookup(table, "Ada")
IO.puts(score)''',
        "cli_args": '''# elixir main.exs Ada --count 2
{opts, args, _invalid} = OptionParser.parse(System.argv(), strict: [count: :integer])
name = List.first(args) || "dunya"
count = Keyword.get(opts, :count, 1)

for _ <- 1..count//1 do
  IO.puts("Merhaba, #{name}!")
end''',
        "regex": '''text = "Ada 36, Linus 54"

~r/([A-Za-z]+) ([0-9]+)/
|> Regex.scan(text, capture: :all_but_first)
|> Enum.each(fn [name, age] -> IO.puts("#{name} #{String.to_integer(age)}") end)''',
        "datetime": '''now = NaiveDateTime.local_now()
IO.puts(Calendar.strftime(now, "%d.%m.%Y %H:%M"))

next_week = Date.add(Date.utc_today(), 7)
IO.puts(next_week)
IO.puts(DateTime.to_iso8601(DateTime.utc_now()))''',
        "random": '''IO.puts(Enum.random(1..6))
IO.puts(Enum.random(["tas", "kagit", "makas"]))
IO.puts(:rand.uniform())''',
        "unit_test": '''# elixir calc_test.exs ile çalışır
ExUnit.start()

defmodule Calc do
  def add(a, b), do: a + b
end

defmodule CalcTest do
  use ExUnit.Case

  test "add/2 iki sayiyi toplar" do
    assert Calc.add(2, 3) == 5
  end
end''',
        "input": '''name =
  IO.gets("Adin: ")
  |> String.trim()

IO.puts("Merhaba, #{name}!")''',
        "thread": '''# BEAM süreçleri bellek paylaşmaz, mesajlaşır (aktör modeli)
parent = self()

for n <- 1..4 do
  spawn(fn -> send(parent, {:square, n, n * n}) end)
end

for _ <- 1..4 do
  receive do
    {:square, n, result} -> IO.puts("#{n}^2 = #{result}")
  end
end

# Paralel map: her öğe ayrı süreçte işlenir, sıra korunur
1..5
|> Task.async_stream(fn n -> n * n end, max_concurrency: 4)
|> Enum.map(fn {:ok, square} -> square end)
|> IO.inspect()''',
        "gui": '''# Erlang/OTP'nin wx bağlamaları (OTP wxWidgets desteğiyle kurulmuş olmalı)
wx = :wx.new()
frame = :wxFrame.new(wx, -1, ~c"nexus")
:wxStaticText.new(frame, -1, ~c"Merhaba, nexus!")
:wxFrame.show(frame)
Process.sleep(:infinity)''',
        "game_loop": '''defmodule Game do
  @frame_ms 16

  def loop(x, speed, last, frames_left) when frames_left > 0 do
    now = System.monotonic_time(:millisecond)
    dt = (now - last) / 1000
    x = x + speed * dt                    # güncelle
    IO.puts("x = #{Float.round(x, 2)}")   # çiz
    Process.sleep(@frame_ms)              # kare hızını sabitle
    loop(x, speed, now, frames_left - 1)
  end

  def loop(_x, _speed, _last, _frames_left), do: :ok
end

Game.loop(0.0, 40.0, System.monotonic_time(:millisecond), 60)''',
        "3d": r'''# Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
vertices = for x <- 0..1, y <- 0..1, z <- 0..1, do: "v #{x} #{y} #{z}"
faces = [{1, 2, 4, 3}, {5, 7, 8, 6}, {1, 5, 6, 2}, {3, 4, 8, 7}, {1, 3, 7, 5}, {2, 6, 8, 4}]
face_lines = for {a, b, c, d} <- faces, do: "f #{a} #{b} #{c} #{d}"

File.write!("cube.obj", Enum.join(vertices ++ face_lines, "\n") <> "\n")
IO.puts("cube.obj kaydedildi")''',
    },
    keywords=(
        "true", "false", "nil", "when", "and", "or", "not", "in", "fn", "do", "end", "catch",
        "rescue", "after", "else", "def", "defp", "defmodule", "defmacro", "defmacrop",
        "defstruct", "defprotocol", "defimpl", "defguard", "defguardp", "defdelegate",
        "defexception", "defoverridable", "case", "cond", "if", "unless", "for", "with", "try",
        "receive", "raise", "reraise", "throw", "import", "require", "alias", "use", "quote",
        "unquote", "super",
    ),
    builtins=(
        "IO", "Enum", "Stream", "String", "Integer", "Float", "List", "Map", "MapSet", "Keyword",
        "Tuple", "Range", "Kernel", "Process", "Task", "Agent", "GenServer", "Supervisor",
        "DynamicSupervisor", "Registry", "Application", "File", "Path", "System", "Regex", "Date",
        "DateTime", "NaiveDateTime", "Calendar", "OptionParser", "Logger", "ExUnit", "Mix",
        "Code", "Macro", "Module", "Access", "Exception", "ArgumentError", "RuntimeError",
        "puts", "inspect", "gets", "map", "filter", "reduce", "each", "join", "split", "reverse",
        "sort", "sum", "frequencies", "spawn", "send", "self", "rem", "div", "elem", "length",
        "hd", "tl", "is_integer", "is_binary", "is_list", "is_map", "to_string", "trim", "put",
        "get", "start_link", "handle_call", "handle_cast", "init",
    ),
    signatures=(
        "defmodule ", "IO.puts", "IO.inspect", "|> Enum.", "Enum.", "defp ", ", do: ", "%{",
        "@moduledoc", "{:ok, ", "String.to_integer",
    ),
)
