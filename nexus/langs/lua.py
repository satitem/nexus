"""Lua dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="lua",
    name="Lua",
    aliases=("lua",),
    weak_aliases=(),
    fence="lua",
    year=1993,
    creator="Roberto Ierusalimschy, Luiz Henrique de Figueiredo ve Waldemar Celes (PUC-Rio, Brezilya)",
    paradigm="çok paradigmalı: prosedürel, fonksiyonel, metatablolarla prototip tabanlı nesne yönelimli",
    typing="dinamik; sekiz temel tip (nil, boolean, number, string, table, function, userdata, thread), "
           "aritmetik ve `..` birleştirmedeki sayı-metin dönüşümü dışında örtük dönüşüm yok",
    execution="yorumlanır: kaynak kod bayt koduna derlenir ve kayıt (register) tabanlı sanal makinede "
              "çalışır; LuaJIT ayrıca JIT derleme yapar",
    memory="otomatik: artımlı işaretle-süpür çöp toplayıcı (5.4'te kuşaksal kip de var), `__gc` sonlandırıcıları",
    used_for="uygulama ve oyunlara gömülü betikleme, oyun geliştirme (LÖVE, Defold), Neovim eklentileri, "
             "Redis ve Nginx/OpenResty betikleri, gömülü sistemler",
    tooling="lua yorumlayıcısı + luac (bayt kodu derleyici), LuaRocks (paket), busted (test), "
            "luacheck (statik analiz), StyLua (biçim), lua-language-server (dil sunucusu)",
    ext=".lua",
    version="Lua 5.4 (5.3 uyumlu)",
    card=(
        "Lua, 1993'te Brezilya'daki PUC-Rio'da geliştirilen, küçük, hızlı ve başka programların içine "
        "gömülmek için tasarlanmış bir betik dilidir. Dinamik tiplidir ve tek bileşik veri yapısı "
        "tablodur (table): diziler, sözlükler, modüller ve nesneler tablolarla, sınıf benzeri yapılar "
        "ise metatablolar ve `__index` ile kurulur. Diziler gelenek olarak 1'den başlar, `local` "
        "yazılmayan değişkenler globaldir ve 5.3'ten beri sayıların tam sayı ve ondalık alt tipleri "
        "vardır. Bellek artımlı bir çöp toplayıcıyla yönetilir (5.4'te kuşaksal kip de seçilebilir). "
        "İş parçacıkları yerine iş birlikçi coroutine'ler sunar; gerçek paralellik ancak gömen uygulama "
        "birden çok Lua durumu (state) açarsa mümkündür. ANSI C ile yazılmış küçük yorumlayıcısı "
        "sayesinde oyunlarda (World of Warcraft eklentileri, LÖVE, Defold), Neovim, Redis ve "
        "Nginx/OpenResty gibi yazılımlarda gömülü dil olarak kullanılır. Standart kütüphanesi bilerek "
        "küçük tutulmuştur; paketler LuaRocks ile kurulur, LuaJIT ise Lua 5.1 uyumlu, çok hızlı bir "
        "JIT gerçekleştirimidir."
    ),
    pitfalls=(
        "`print(a, b)` değerlerin arasına boşluk değil sekme (tab) koyar; boşlukla yazmak için `print(a .. \" \" .. b)` ya da `print(table.concat(list, \" \"))` kullan.",
        "`pairs()` ile gezinme sırası tanımsızdır: `for k, v in pairs(counts)` kararlı çıktı vermez; anahtarları bir diziye toplayıp `table.sort(keys)` ile sırala.",
        "`tonumber(\"abc\")` hata fırlatmaz, `nil` döndürür; `local n = tonumber(s)` sonrası denetim yapılmazsa hata çok sonra `attempt to perform arithmetic on a nil value` olarak patlar.",
        "Lua 5.3'ten beri `/` her zaman ondalık sonuç verir: `7 / 2` → `3.5`, `6 / 2` → `3.0`; tam sayı bölmesi için `7 // 2` (→ `3`) kullan.",
        "Diziler 1'den başlar ve `#` yalnızca deliksiz dizilerde güvenilirdir: `local t = {10, 20}` için `t[0]` `nil` döner, `{1, nil, 3}` gibi delikli bir tabloda `#t` 1 de 3 de olabilir.",
    ),
    filename="main.lua",
    run_cmd="lua main.lua",
    toolchain="Lua 5.4 yorumlayıcısı (lua.org)",
    comment="--",
    index_base=1,
    snippets={
        "hello": r'''print("Merhaba, nexus!")''',
        "fibonacci": r'''-- İlk n Fibonacci sayısını dizi olarak döndürür.
local function fibonacci(n)
  local seq = {}
  local a, b = 0, 1
  for _ = 1, n do
    seq[#seq + 1] = a
    a, b = b, a + b
  end
  return seq
end

print(table.concat(fibonacci(10), " "))''',
        "factorial": r'''local function factorial(n)
  local result = 1
  for i = 2, n do
    result = result * i
  end
  return result
end

print("10! = " .. factorial(10))''',
        "primes": r'''local function is_prime(n)
  if n < 2 then
    return false
  end
  local i = 2
  while i * i <= n do
    if n % i == 0 then
      return false
    end
    i = i + 1
  end
  return true
end

local primes = {}
for n = 2, 30 do
  if is_prime(n) then
    primes[#primes + 1] = n
  end
end
print(table.concat(primes, " "))''',
        "fizzbuzz": r'''for i = 1, 15 do
  if i % 15 == 0 then
    print("FizzBuzz")
  elseif i % 3 == 0 then
    print("Fizz")
  elseif i % 5 == 0 then
    print("Buzz")
  else
    print(i)
  end
end''',
        "reverse": r'''local text = "nexus"
print(text:reverse())''',
        "sort": r'''local numbers = {5, 3, 8, 1, 9, 2}
table.sort(numbers)
print(table.concat(numbers, " "))''',
        "wordcount": r'''local text = "elma armut elma kiraz armut elma"
local counts = {}
for word in text:gmatch("%S+") do
  counts[word] = (counts[word] or 0) + 1
end

-- pairs() sırası tanımsızdır: anahtarları toplayıp sırala.
local words = {}
for word in pairs(counts) do
  words[#words + 1] = word
end
table.sort(words)

for _, word in ipairs(words) do
  print(word .. ": " .. counts[word])
end''',
        "class": r'''local Player = {}
Player.__index = Player

function Player.new(name, score)
  return setmetatable({name = name, score = score}, Player)
end

function Player:describe()
  return string.format("%s: %d puan", self.name, self.score)
end

local player = Player.new("Ada", 36)
print(player:describe())''',
        "file": r'''local file = assert(io.open("nexus_demo.txt", "w"))
file:write("nexus\n")
file:close()

for line in io.lines("nexus_demo.txt") do
  print(line)
end''',
        "error": r'''local function parse_int(text)
  -- tonumber hata fırlatmaz, nil döndürür; hatayı error() ile biz atarız.
  local number = tonumber(text)
  if number == nil then
    error("gecersiz sayi: " .. text)
  end
  return number
end

local ok, result = pcall(parse_int, "abc")
if ok then
  print(result)
else
  print("Hata bulundu")
end''',
        "gcd": r'''local function gcd(a, b)
  while b ~= 0 do
    a, b = b, a % b
  end
  return a
end

print(string.format("gcd(48, 18) = %d", gcd(48, 18)))''',
        "binsearch": r'''local function binary_search(items, target)
  local low, high = 1, #items
  while low <= high do
    local mid = math.floor((low + high) / 2)
    if items[mid] == target then
      return mid
    elseif items[mid] < target then
      low = mid + 1
    else
      high = mid - 1
    end
  end
  return nil
end

local index = binary_search({1, 3, 5, 7, 9, 11}, 7)
if index then
  print("Bulundu: indeks " .. index)
else
  print("Bulunamadi")
end''',
        "palindrome": r'''local function is_palindrome(text)
  return text == text:reverse()
end

local word = "kayak"
if is_palindrome(word) then
  print(word .. " bir palindrom")
else
  print(word .. " palindrom degil")
end''',
    },
    notes={
        "wordcount": "`pairs()` sırası tanımsız olduğundan anahtarlar önce bir diziye toplanıp `table.sort` ile sıralanır.",
        "error": "`tonumber` geçersiz metinde hata fırlatmaz, `nil` döndürür; hata `error()` ile atılıp `pcall` ile yakalanır.",
        "binsearch": "Lua dizileri 1'den başladığı için 7 dördüncü elemandır (`indeks 4`); `math.floor` her sürümde (LuaJIT dahil) çalışır, Lua 5.3+'ta `(low + high) // 2` de yazılabilir.",
    },
    range_print=r'''for i = @A@, @B@ do
  print(i)
end''',
    range_sum=r'''local total = 0
for i = @A@, @B@ do
  total = total + i
end
print(total)''',
    loop_print=r'''for i = @A@, @B@ do
  if @COND@ then
    print(i)
  end
end''',
    loop_sum=r'''local total = 0
for i = @A@, @B@ do
  if @COND@ then
    total = total + i
  end
end
print(total)''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ ~= 0",
    cond_and="@X@ and @Y@",
    syntax={
        "yorum": r'''-- tek satırlık yorum
--[[ çok satırlı
     yorum ]]''',
        "degisken": r'''local name = "Ada"   -- local yazılmazsa değişken globaldir
local age = 36
local ratio = 0.75
local a, b = 1, 2    -- çoklu atama''',
        "sabit": r'''local MAX_SIZE <const> = 100  -- Lua 5.4+: yeniden atama derleme hatasıdır
local PI = 3.14159            -- 5.3 ve öncesi: gelenek BÜYÜK_HARF, dil zorlamaz''',
        "fonksiyon": r'''local function add(a, b)
  b = b or 0  -- varsayılan değer deyimi
  return a + b
end

local function divmod(a, b) return a // b, a % b end  -- çoklu dönüş''',
        "kosul": r'''if x > 0 then print("pozitif")
elseif x == 0 then print("sifir")
else print("negatif")
end
-- yalnızca nil ve false yanlıştır; 0 ve "" doğrudur''',
        "dongu_for": r'''for i = 1, 5 do print(i) end       -- 1..5 (dahil)
for i = 10, 1, -2 do print(i) end  -- geriye, adım -2
for index, item in ipairs(items) do
  print(index, item)
end''',
        "dongu_while": r'''while n > 0 do
  n = n - 1
end

repeat n = n + 1 until n >= 10  -- gövde en az bir kez çalışır''',
        "liste": r'''local items = {10, 20, 30}
table.insert(items, 40)
local first = items[1]  -- indeksler 1'den başlar
print(#items)           -- uzunluk: 4
print(table.concat(items, ", "))''',
        "sozluk": r'''local ages = {Ada = 36, ["Linus"] = 54}
ages.Grace = 85
print(ages["Ada"] or 0)
for name, age in pairs(ages) do  -- sıra garanti değildir
  print(name, age)
end''',
        "metin": r'''local name = "nexus"
print("Merhaba, " .. name .. "!")
print(string.format("%s: %d harf", name, #name))
print(name:upper(), name:sub(1, 3), (name:gsub("x", "ks")))''',
        "sinif": r'''local Point = {}
Point.__index = Point

function Point.new(x, y)
  return setmetatable({x = x, y = y}, Point)
end''',
        "hata": r'''local ok, err = pcall(function()
  error("bir sorun oldu")
end)
if not ok then
  print("Hata: " .. err)
end''',
        "import": r'''-- mathx.lua
local M = {}
function M.square(x) return x * x end
return M
-- main.lua: aynı klasördeki mathx.lua yüklenir
local mathx = require("mathx")''',
        "giris": r'''io.write("Adin: ")
local name = io.read()             -- bir satır okur
local age = tonumber(io.read())    -- sayıya çevir (geçersizse nil)''',
        "lambda": r'''local square = function(x) return x * x end
print(square(4))
table.sort(items, function(a, b) return a > b end)''',
    },
    extras={
        "http_get": r'''-- LuaSocket gerekir (luarocks install luasocket); https için LuaSec'in ssl.https modülü kullanılır.
local http = require("socket.http")

local body, code = http.request("http://example.com")
if body then
  print(code, #body)
else
  print("Hata: " .. tostring(code))
end''',
        "json": r'''-- Standart kütüphanede JSON yoktur; yaygın seçenek dkjson (luarocks install dkjson).
local json = require("dkjson")

local data = {name = "nexus", langs = 35, tags = {"lua", "json"}}
local text = json.encode(data, {indent = true})
print(text)

local parsed, _, err = json.decode(text)
if err then
  print("Hata: " .. err)
else
  print(parsed.langs)
end''',
        "async": r'''-- Lua'da eşzamansızlık iş birlikçi coroutine'lerle yapılır.
local function worker(name, steps)
  return coroutine.create(function()
    for step = 1, steps do
      print(name .. " adim " .. step)
      coroutine.yield()
    end
    print(name .. " bitti")
  end)
end

local tasks = {worker("a", 2), worker("b", 3)}
while #tasks > 0 do
  local alive = {}
  for _, task in ipairs(tasks) do
    coroutine.resume(task)
    if coroutine.status(task) ~= "dead" then
      alive[#alive + 1] = task
    end
  end
  tasks = alive
end''',
        "web_server": r'''-- LuaSocket ile tek iş parçacıklı, çok basit bir HTTP sunucusu.
local socket = require("socket")

local server = assert(socket.bind("127.0.0.1", 8080))
print("http://127.0.0.1:8080 dinleniyor")

while true do
  local client = server:accept()
  client:settimeout(5)
  repeat
    local line = client:receive("*l")  -- başlıkları boş satıra kadar oku
  until not line or line == ""
  local body = "Merhaba, nexus!"
  client:send("HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\n"
    .. "Content-Length: " .. #body .. "\r\nConnection: close\r\n\r\n" .. body)
  client:close()
end''',
        "cli_args": r'''-- Kullanım: lua main.lua Ada 3
local name = arg[1] or "dunya"
local count = tonumber(arg[2]) or 1

for _ = 1, count do
  print("Merhaba, " .. name .. "!")
end
print("betik: " .. arg[0] .. ", arguman sayisi: " .. #arg)''',
        "regex": r'''-- Lua kalıpları (pattern) regex'in hafif bir alt kümesidir: %a harf, %d rakam, %s boşluk.
local text = "Ada 36, Linus 54"
for name, age in text:gmatch("(%a+) (%d+)") do
  print(name, tonumber(age))
end
print(text:find("%d+"))         -- 5  6 (başlangıç ve bitiş konumu)
print((text:gsub("%d+", "#")))  -- Ada #, Linus #''',
        "datetime": r'''local now = os.time()
print(os.date("%d.%m.%Y %H:%M", now))

local next_week = now + 7 * 24 * 60 * 60
print(os.date("%Y-%m-%d", next_week))

local t = os.date("*t", now)
print(t.year, t.month, t.day)
print(os.clock())  -- programın kullandığı işlemci süresi (saniye)''',
        "random": r'''math.randomseed(os.time())  -- 5.4 zaten rastgele bir tohumla başlar
print(math.random(1, 6))     -- 1..6 arası tam sayı (zar)
print(math.random())         -- [0, 1) arası ondalık

local choices = {"tas", "kagit", "makas"}
print(choices[math.random(#choices)])''',
        "unit_test": r'''-- Standart test çatısı yoktur; assert yeterli, büyük projelerde busted kullanılır.
local function add(a, b)
  return a + b
end

local function test_add()
  assert(add(2, 3) == 5, "2 + 3 = 5 olmali")
  assert(add(-1, 1) == 0, "-1 + 1 = 0 olmali")
end

local ok, err = pcall(test_add)
if ok then
  print("test_add: GECTI")
else
  print("test_add: KALDI - " .. err)
end''',
        "input": r'''io.write("Adin: ")
io.flush()
local name = io.read("l")
print("Merhaba, " .. (name or "") .. "!")''',
        "game_loop": r'''-- LÖVE 11 (love2d.org): love.update(dt) her karede durumu günceller, love.draw() çizer.
local player = {x = 100, y = 100, speed = 200}

function love.update(dt)
  if love.keyboard.isDown("right") then
    player.x = player.x + player.speed * dt
  elseif love.keyboard.isDown("left") then
    player.x = player.x - player.speed * dt
  end
end

function love.draw()
  love.graphics.rectangle("fill", player.x, player.y, 32, 32)
  love.graphics.print(string.format("x = %.1f", player.x), 10, 10)
end''',
        "gui": r'''-- LÖVE 11 ile pencere ve tıklanabilir düğme; klasörde `love .` ile çalışır.
local button = {x = 120, y = 100, w = 160, h = 40}
local clicks = 0

function love.load()
  love.window.setTitle("nexus")
end

function love.draw()
  love.graphics.rectangle("line", button.x, button.y, button.w, button.h)
  love.graphics.print("Tikla: " .. clicks, button.x + 12, button.y + 12)
end

function love.mousepressed(x, y, mouse_button)
  local inside = x >= button.x and x <= button.x + button.w
    and y >= button.y and y <= button.y + button.h
  if mouse_button == 1 and inside then
    clicks = clicks + 1
  end
end''',
        "3d": r'''-- Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
local vertices = {}
for x = 0, 1 do
  for y = 0, 1 do
    for z = 0, 1 do
      vertices[#vertices + 1] = {x, y, z}
    end
  end
end
local faces = {{1, 2, 4, 3}, {5, 7, 8, 6}, {1, 5, 6, 2}, {3, 4, 8, 7}, {1, 3, 7, 5}, {2, 6, 8, 4}}

local file = assert(io.open("cube.obj", "w"))
for _, v in ipairs(vertices) do
  file:write(string.format("v %d %d %d\n", v[1], v[2], v[3]))
end
for _, face in ipairs(faces) do
  file:write("f " .. table.concat(face, " ") .. "\n")
end
file:close()
print("cube.obj kaydedildi")''',
    },
    keywords=(
        "and", "break", "do", "else", "elseif", "end", "false", "for", "function", "goto", "if",
        "in", "local", "nil", "not", "or", "repeat", "return", "then", "true", "until", "while",
    ),
    builtins=(
        "print", "type", "tostring", "tonumber", "pairs", "ipairs", "next", "select", "error",
        "assert", "pcall", "xpcall", "require", "setmetatable", "getmetatable", "rawget", "rawset",
        "rawlen", "load", "dofile", "collectgarbage", "_G", "_ENV",
        "_VERSION", "string", "table", "math", "io", "os", "coroutine", "utf8", "debug", "package",
        "insert", "remove", "concat", "sort", "unpack", "format", "gsub", "gmatch", "match", "find",
        "sub", "rep", "reverse", "upper", "lower", "byte", "char", "floor", "ceil", "max", "min",
        "abs", "sqrt", "random", "randomseed", "huge", "pi", "tointeger", "open",
        "read", "write", "lines", "close", "time", "date", "clock", "getenv", "create", "resume",
        "yield", "wrap", "status", "__index", "__newindex", "__call", "__tostring", "warn",
    ),
    # Luau da Lua'nın söz dizimini paylaştığından imzalar Lua'ya özgü (Roblox'ta olmayan) parçalara ağırlık verir.
    signatures=(
        "local function ", "--[[", "io.write(", "io.read(", "io.open(", "io.lines(", "<const>",
        "os.exit(", "math.tointeger(", "#!/usr/bin/env lua", "love.graphics", "require(\"socket",
    ),
)
