"""Luau (Roblox) dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="luau",
    name="Luau",
    aliases=("luau", "roblox lua", "roblox luau", "roblox script", "roblox studio script"),
    weak_aliases=("roblox",),
    fence="luau",
    year=2019,
    creator="Roblox Corporation (Lua 5.1'den türetildi)",
    paradigm="çok paradigmalı: prosedürel, fonksiyonel; tablolar ve metatablolarla prototip tabanlı nesne yönelimi",
    typing="dinamik; kademeli (gradual) statik tip denetimi: isteğe bağlı tip açıklamaları, tip çıkarımı ve `--!strict` modu",
    execution="yorumlanır: kaynak kod bayt koduna derlenip Luau sanal makinesinde çalışır; Roblox'ta `--!native` ile isteğe bağlı yerel kod üretimi",
    memory="otomatik: artımlı (incremental) çöp toplayıcı",
    used_for="Roblox oyun geliştirme (sunucu ve istemci betikleri, arayüz, oyun mantığı), Studio eklentileri, gömülü betikleme",
    tooling="Roblox Studio, luau CLI (luau / luau-analyze), Rojo (dosya eşitleme), Wally (paketler), StyLua (biçim), selene (lint), luau-lsp, Lune (bağımsız çalışma zamanı)",
    ext=".luau",
    version="Luau 2023+ (luau CLI, Lune ve Roblox)",
    card=(
        "Luau, Roblox'un Lua 5.1'den türettiği, 2019'da Roblox'ta kullanıma giren ve 2021'de MIT "
        "lisansıyla açık kaynak yapılan gömülebilir bir betik dilidir. Dinamik tiplidir ama kademeli "
        "bir tip sistemi sunar: `local n: number` gibi isteğe bağlı açıklamalar, jenerikler ve tip "
        "çıkarımı sayesinde `--!strict` modunda hatalar kod çalışmadan önce yakalanır. Temel veri "
        "yapısı tablodur; diziler 1'den başlar, sınıflar metatablo ve `__index` ile kurulur. Bellek "
        "artımlı bir çöp toplayıcıyla yönetilir. Eşzamanlılık tek iş parçacıklı korutinlere dayanır; "
        "Roblox'ta `task.spawn`, `task.wait` ve olaylar (`:Connect`) bu modelin üzerine kuruludur, "
        "Actor'larla paralel Luau da mümkündür. Lua'ya göre `continue`, bileşik atama (`+=`), metin "
        "enterpolasyonu, `if` ifadesi ve hızlı bir yorumlayıcı ekler; güvenlik için `io` kütüphanesi ve "
        "`os`'un dosya ve süreç işlevleri kaldırılmıştır (sandbox)."
    ),
    pitfalls=(
        "Değişkenler varsayılan olarak globaldir: `count = 0` tüm betikte görünen bir global yaratır; her zaman `local count = 0` yaz.",
        "Diziler 1'den başlar ve `#t` yalnızca deliksiz dizilerde güvenilirdir: `local t = {1, nil, 3}` için `#t` 1 ya da 3 olabilir.",
        "`tonumber(\"abc\")` hata fırlatmaz, `nil` döndürür; denetlemeden `tonumber(s) + 1` yazmak `attempt to perform arithmetic` hatası verir.",
        "Metot çağrısında `:` ile `.` farklıdır: `player:describe()` `self`'i kendisi geçirir, `player.describe()` geçirmez ve `self` nil olur.",
        "Roblox'ta eski `wait()` ve `spawn()` yerine `task.wait()` ve `task.spawn()` kullan; `while true do` döngüsüne hiç bekleme koymamak betiği zaman aşımına uğratır.",
    ),
    filename="main.luau",
    run_cmd="luau main.luau",
    toolchain="luau CLI (Luau GitHub sürümleri) ya da Lune; oyun için Roblox Studio",
    comment="--",
    index_base=1,
    snippets={
        "hello": 'print("Merhaba, nexus!")',
        "fibonacci": '''local function fibonacci(n: number): {number}
	-- İlk n Fibonacci sayısını dizi olarak döndürür.
	local seq: {number} = {}
	local a, b = 0, 1
	for _ = 1, n do
		table.insert(seq, a)
		a, b = b, a + b
	end
	return seq
end

print(table.concat(fibonacci(10), " "))''',
        "factorial": '''local function factorial(n: number): number
	local result = 1
	for i = 2, n do
		result *= i
	end
	return result
end

print(`10! = {factorial(10)}`)''',
        "primes": '''local function isPrime(n: number): boolean
	if n < 2 then
		return false
	end
	local i = 2
	while i * i <= n do
		if n % i == 0 then
			return false
		end
		i += 1
	end
	return true
end

local primes: {number} = {}
for n = 2, 30 do
	if isPrime(n) then
		table.insert(primes, n)
	end
end
print(table.concat(primes, " "))''',
        "fizzbuzz": '''for i = 1, 15 do
	if i % 15 == 0 then
		print("FizzBuzz")
	elseif i % 3 == 0 then
		print("Fizz")
	elseif i % 5 == 0 then
		print("Buzz")
	else
		print(tostring(i))
	end
end''',
        "reverse": '''local text: string = "nexus"
print(text:reverse())''',
        "sort": '''local numbers: {number} = {5, 3, 8, 1, 9, 2}
table.sort(numbers)
print(table.concat(numbers, " "))''',
        "wordcount": '''local text = "elma armut elma kiraz armut elma"
local counts: {[string]: number} = {}
for _, word in ipairs(string.split(text, " ")) do
	counts[word] = (counts[word] or 0) + 1
end

local words: {string} = {}
for word in pairs(counts) do
	table.insert(words, word)
end
table.sort(words)

for _, word in ipairs(words) do
	print(`{word}: {counts[word]}`)
end''',
        "class": '''local Player = {}
Player.__index = Player

function Player.new(name: string, score: number)
	local self = setmetatable({}, Player)
	self.name = name
	self.score = score
	return self
end

function Player:describe(): string
	return `{self.name}: {self.score} puan`
end

local player = Player.new("Ada", 36)
print(player:describe())''',
        "error": '''local function parseInt(text: string): number
	local value = tonumber(text)
	if value == nil then
		error(`gecersiz sayi: {text}`)
	end
	return value
end

local ok, result = pcall(parseInt, "abc")
if ok then
	print(tostring(result))
else
	print("Hata bulundu")
end''',
        "gcd": '''local function gcd(a: number, b: number): number
	while b ~= 0 do
		a, b = b, a % b
	end
	return a
end

print(`gcd(48, 18) = {gcd(48, 18)}`)''',
        "binsearch": '''local function binarySearch(items: {number}, target: number): number?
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

local index = binarySearch({1, 3, 5, 7, 9, 11}, 7)
if index then
	print(`Bulundu: indeks {index}`)
else
	print("Bulunamadi")
end''',
        "palindrome": '''local function isPalindrome(text: string): boolean
	return text == text:reverse()
end

local word = "kayak"
if isPalindrome(word) then
	print(`{word} bir palindrom`)
else
	print(`{word} palindrom degil`)
end''',
    },
    omits={
        "file": "Bağımsız luau CLI'da `io` kütüphanesi yoktur ve Roblox betikleri yerel dosya sistemine erişemez; kalıcı veri için DataStoreService kullanılır.",
    },
    notes={
        "binsearch": "Luau dizileri 1'den başlar; bu yüzden 7'nin indeksi 4'tür.",
        "error": "`tonumber` geçersiz metinde hata fırlatmaz, `nil` döndürür; hatayı `error` ile atıp `pcall` ile yakalarız.",
    },
    range_print='''for i = @A@, @B@ do
	print(tostring(i))
end''',
    range_sum='''local total = 0
for i = @A@, @B@ do
	total += i
end
print(tostring(total))''',
    loop_print='''for i = @A@, @B@ do
	if @COND@ then
		print(tostring(i))
	end
end''',
    loop_sum='''local total = 0
for i = @A@, @B@ do
	if @COND@ then
		total += i
	end
end
print(tostring(total))''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ ~= 0",
    cond_and="@X@ and @Y@",
    syntax={
        "yorum": '''--!strict
-- tek satırlık yorum; ilk satırdaki --!strict katı tip denetimini açar
--[[ çok satırlı
yorum ]]''',
        "degisken": '''local name = "Ada"
local age: number = 36
local ratio = 0.75''',
        "sabit": '''local MAX_SIZE = 100 -- gelenek BÜYÜK_HARF; local yeniden atamayı engellemez
local CONFIG = table.freeze({ speed = 16 }) -- tablo salt okunur olur''',
        "fonksiyon": '''local function add(a: number, b: number?): number
	return a + (b or 0)
end''',
        "kosul": '''if x > 0 then
	print("pozitif")
elseif x == 0 then
	print("sifir")
end
local sign: string = if x >= 0 then "+" else "-" -- if ifadesi''',
        "dongu_for": '''for i = 1, 5 do
	print(i)
end
for index, item in items do -- genel yineleme; ipairs(items) de olur
	print(index, item)
end''',
        "dongu_while": '''while n > 0 do
	n -= 1
end
repeat
	n += 1
until n >= 3''',
        "liste": '''local items: {number} = {1, 2, 3}
table.insert(items, 4)
local first = items[1] -- diziler 1'den başlar
print(#items, table.concat(items, ", "))''',
        "sozluk": '''local ages: {[string]: number} = { Ada = 36 }
ages["Linus"] = 54
print(ages.Ada, ages["Grace"] or 0)
for name, age in pairs(ages) do
	print(name, age)
end''',
        "metin": '''local name: string = "nexus"
print(`Merhaba, {name}!`)
print(name:upper(), #name, name:sub(1, 3))
local parts = string.split("a,b,c", ",") -- {"a", "b", "c"}
print("Ad: " .. name, string.format("%.2f", 3.14159))''',
        "sinif": '''local Point = {}
Point.__index = Point

function Point.new(x: number, y: number)
	return setmetatable({ x = x, y = y }, Point)
end''',
        "hata": '''local ok, err = pcall(function()
	error("bir sorun oldu")
end)
if not ok then
	print("Hata: " .. tostring(err))
end''',
        "import": '''-- Roblox: servisler ve ModuleScript'ler
local Players = game:GetService("Players")
local Utils = require(script.Parent.Utils)
-- luau CLI / Lune: göreli yol
local helpers = require("./helpers")''',
        "giris": '''-- Roblox: metin girdisi bir TextBox'tan gelir
local box = script.Parent:WaitForChild("TextBox")
box.FocusLost:Connect(function(enterPressed: boolean)
	print("Girilen: " .. box.Text, enterPressed)
end)''',
        "lambda": '''local square = function(x: number): number
	return x * x
end
print(square(4))
table.sort(items, function(a, b) return a > b end)''',
    },
    extras={
        "3d": '''-- Script (ServerScriptService): dönen kırmızı bir küp oluşturur.
local RunService = game:GetService("RunService")

local cube = Instance.new("Part")
cube.Name = "NexusCube"
cube.Size = Vector3.new(4, 4, 4)
cube.Position = Vector3.new(0, 10, 0)
cube.Anchored = true
cube.Color = Color3.fromRGB(220, 50, 50)
cube.Material = Enum.Material.SmoothPlastic
cube.Parent = workspace

RunService.Heartbeat:Connect(function(dt: number)
	cube.CFrame *= CFrame.Angles(0, math.rad(90) * dt, 0)
end)''',
        "game_loop": '''-- Script: parçayı her karede ileri geri hareket ettirir (güncelle -> çiz).
local RunService = game:GetService("RunService")

local part = Instance.new("Part")
part.Anchored = true
part.Size = Vector3.new(2, 2, 2)
part.Position = Vector3.new(0, 5, 0)
part.Parent = workspace

local speed = 12 -- saniyede stud
local direction = 1

RunService.Heartbeat:Connect(function(dt: number)
	local x = part.Position.X + speed * direction * dt
	if math.abs(x) > 20 then
		direction = -direction
		x = math.clamp(x, -20, 20)
	end
	part.Position = Vector3.new(x, 5, 0)
end)''',
        "gui": '''-- LocalScript (StarterPlayerScripts): ekrana bir etiket ve buton koyar.
local Players = game:GetService("Players")
local player = Players.LocalPlayer

local gui = Instance.new("ScreenGui")
gui.Name = "NexusGui"
gui.ResetOnSpawn = false

local label = Instance.new("TextLabel")
label.Size = UDim2.fromOffset(240, 50)
label.Position = UDim2.new(0.5, -120, 0.4, 0)
label.Text = "Merhaba, nexus!"
label.Parent = gui

local button = Instance.new("TextButton")
button.Size = UDim2.fromOffset(240, 40)
button.Position = UDim2.new(0.5, -120, 0.4, 60)
button.Text = "Tikla"
button.Parent = gui

local clicks = 0
button.Activated:Connect(function()
	clicks += 1
	label.Text = `Tiklama: {clicks}`
end)

gui.Parent = player:WaitForChild("PlayerGui")''',
        "json": '''local HttpService = game:GetService("HttpService")

local data = { name = "nexus", langs = 35 }
local text = HttpService:JSONEncode(data)
print(text)

local parsed = HttpService:JSONDecode(text)
print(parsed.langs)''',
        "http_get": '''-- Script (sunucu): Game Settings > Security > "Allow HTTP Requests" açık olmalı.
local HttpService = game:GetService("HttpService")

local ok, result = pcall(function()
	return HttpService:GetAsync("https://example.com")
end)

if ok then
	print("Gelen bayt: " .. #result)
else
	warn("HTTP hatasi: " .. tostring(result))
end''',
        "async": '''local function fetch(name: string, delay: number)
	task.wait(delay) -- yalnızca bu görevi (thread) bekletir, diğerleri çalışır
	print(name .. " bitti")
end

task.spawn(fetch, "a", 0.2)
task.spawn(fetch, "b", 0.1)
print("gorevler baslatildi")''',
        "thread": '''-- Bir Actor altındaki Script: paralel Luau.
local RunService = game:GetService("RunService")

RunService.Heartbeat:ConnectParallel(function()
	local sum = 0
	for i = 1, 100000 do
		sum += i
	end
	task.synchronize() -- Instance'ları değiştirmeden önce seri aşamaya dön
	print(sum)
end)''',
        "db": '''-- Script (sunucu): oyuncu skorunu DataStore'da saklar.
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")

local scores = DataStoreService:GetDataStore("PlayerScores")

Players.PlayerAdded:Connect(function(player: Player)
	local ok, score = pcall(function()
		return scores:GetAsync("player_" .. player.UserId)
	end)
	print(player.Name, if ok then score or 0 else "okunamadi")
end)

Players.PlayerRemoving:Connect(function(player: Player)
	pcall(function()
		scores:SetAsync("player_" .. player.UserId, 36)
	end)
end)''',
        "input": '''-- LocalScript: oyuncudan isim alıp selamlar (TextBox + TextLabel).
local Players = game:GetService("Players")
local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")

local gui = Instance.new("ScreenGui")
gui.ResetOnSpawn = false
local box = Instance.new("TextBox")
box.Size = UDim2.fromOffset(240, 40)
box.PlaceholderText = "Adin?"
box.Text = ""
box.Parent = gui

local label = Instance.new("TextLabel")
label.Size = UDim2.fromOffset(240, 40)
label.Position = UDim2.fromOffset(0, 50)
label.Text = ""
label.Parent = gui
gui.Parent = playerGui

box.FocusLost:Connect(function(enterPressed: boolean)
	if enterPressed then
		label.Text = `Merhaba, {box.Text}!`
	end
end)''',
        "random": '''local rng = Random.new() -- Random.new(42) tohumlu, tekrarlanabilir
print(rng:NextInteger(1, 6)) -- zar
print(rng:NextNumber()) -- [0, 1) arası ondalık

local choices: {string} = { "tas", "kagit", "makas" }
print(choices[rng:NextInteger(1, #choices)])
print(math.random(1, 6)) -- klasik Lua yolu da çalışır''',
        "datetime": '''local now = DateTime.now()
print(now:ToIsoDate()) -- UTC, ISO 8601
print(now:FormatLocalTime("DD.MM.YYYY HH:mm", "tr-tr")) -- yerel saat

local nextWeek = DateTime.fromUnixTimestamp(now.UnixTimestamp + 7 * 24 * 3600)
print(`Bir hafta sonra: {nextWeek:FormatLocalTime("DD.MM.YYYY", "tr-tr")}`)
print(os.clock()) -- ölçüm için yüksek çözünürlüklü süre (saniye)''',
        "regex": '''-- Luau'da regex yok; Lua desenleri (pattern) kullanılır.
local text = "Ada 36, Linus 54"
for name, age in string.gmatch(text, "(%a+) (%d+)") do
	print(name, tonumber(age))
end''',
        "unit_test": '''local function add(a: number, b: number): number
	return a + b
end

local function test(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if ok then
		print("GECTI " .. name)
	else
		print("KALDI " .. name .. ": " .. tostring(err))
	end
end

test("add toplar", function()
	assert(add(2, 3) == 5, "2 + 3 = 5 olmali")
end)''',
    },
    keywords=(
        "and", "break", "do", "else", "elseif", "end", "false", "for", "function", "if", "in",
        "local", "nil", "not", "or", "repeat", "return", "then", "true", "until", "while",
        "continue", "type", "export",
    ),
    builtins=(
        "print", "warn", "error", "assert", "pcall", "xpcall", "type", "typeof", "tostring",
        "tonumber", "ipairs", "pairs", "next", "select", "unpack", "require", "setmetatable",
        "getmetatable", "rawget", "rawset", "rawequal", "rawlen", "string", "table", "math",
        "coroutine", "bit32", "utf8", "buffer", "os", "debug", "task", "game", "workspace",
        "script", "Instance", "Vector3", "Vector2", "CFrame", "Color3", "UDim2", "Enum", "Random",
        "DateTime", "TweenInfo", "Players", "RunService", "HttpService", "TweenService",
        "UserInputService", "ReplicatedStorage", "ServerScriptService", "DataStoreService",
        "RemoteEvent", "Part", "ModuleScript", "LocalScript", "GetService", "WaitForChild",
        "FindFirstChild", "Connect", "Destroy", "Clone", "insert", "remove", "concat", "sort",
        "freeze", "clone", "split", "format", "gsub", "floor", "clamp", "spawn", "wait", "delay",
        "defer", "Heartbeat",
    ),
    signatures=(
        "game:GetService(", "Instance.new(", ":Connect(", "task.wait(", "task.spawn(",
        "script.Parent", ":WaitForChild(", "--!strict", ": {number}", "{[string]:", "string.split(",
        "print(`",
    ),
)
