"""GDScript dil paketi — Godot 4.2+ (GDScript 2.0) için örnekler.

Sabit görevler başsız (headless) betiktir: `extends SceneTree`, iş `_init()` içinde
yapılır ve `quit()` ile biter; `godot --headless --script main.gd` ile çalışır.
"""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="gdscript",
    name="GDScript",
    aliases=("gdscript", "gd script", "godot script"),
    weak_aliases=("godot", "gd"),
    fence="gdscript",
    year=2014,
    creator="Juan Linietsky ve Ariel Manzur (Godot Engine); Godot 4'teki GDScript 2.0 yeniden yazımı: George Marques",
    paradigm="nesne yönelimli (her betik bir sınıf, tek kalıtım), prosedürel, olay güdümlü (sinyaller); lambda ve Callable ile birinci sınıf fonksiyonlar",
    typing="dinamik; isteğe bağlı (kademeli) statik tipler: `var x: int`, `:=` ile tip çıkarımı, tipli diziler `Array[int]`",
    execution="yorumlanır: Godot motorunun içindeki GDScript derleyicisi betiği bayt koduna çevirip sanal makinede çalıştırır; statik tipli kodda daha hızlı işlem kodları kullanılır",
    memory="çöp toplayıcı yok: RefCounted türevleri (Resource, iç sınıflar) ile Array/Dictionary referans sayımıyla; düğümler ve düz Object'ler `queue_free()` / `free()` ile elle serbest bırakılır",
    used_for="Godot ile 2B/3B oyunlar, oyun mantığı ve arayüzleri, editör eklentileri (`@tool`), hızlı prototipleme",
    tooling="Godot editörü (yerleşik betik editörü, hata ayıklayıcı, profiler), dil sunucusu (LSP) ile VS Code eklentisi, GUT / gdUnit4 (test), gdtoolkit (gdformat, gdlint), Asset Library",
    ext=".gd",
    version="Godot 4.2+ (GDScript 2.0)",
    card=(
        "GDScript, Godot oyun motoru için geliştirilmiş, Python'a benzeyen girintili sözdizimine sahip "
        "yüksek seviyeli bir betik dilidir. Her `.gd` dosyası bir sınıftır ve `extends` ile Node, Node2D, "
        "Resource gibi bir motor sınıfından türer; sahne ağacındaki bir düğüme bağlanıp `_ready()`, "
        "`_process(delta)` gibi geri çağrılarla çalışır. Tip sistemi dinamiktir, ama isteğe bağlı statik "
        "tipler (`var hiz: float`, `:=` çıkarımı, `Array[int]`) hataları editörde erken yakalar ve daha "
        "hızlı bayt kodu üretir. Çöp toplayıcı yoktur: RefCounted türevleri (Resource, iç sınıflar) ile "
        "Array ve Dictionary referans sayımıyla, düğümler ise `queue_free()` ile elle serbest bırakılır. "
        "Eşzamanlılık ana iş parçacığında sinyaller ve `await` ile kurulur; gerçek paralellik için Thread, "
        "Mutex ve WorkerThreadPool vardır. En büyük gücü motor API'siyle sıkı bütünleşmesi, yerleşik "
        "editör ve hata ayıklayıcıyla hızlı yinelemedir; Godot dışında bağımsız bir dil olarak kullanılmaz."
    ),
    pitfalls=(
        "`print(\"Puan: \", 36, \"!\")` argümanları ayırıcısız birleştirir (`Puan: 36!`); boşlukla ayırmak için `prints()`, sekmeyle ayırmak için `printt()` kullan.",
        "`\"abc\".to_int()` hata vermez, sessizce `0` döndürür; try/catch olmadığından girdiyi önce `\"abc\".is_valid_int()` ile doğrula.",
        "İki tam sayının bölümü tam sayıdır: `7 / 2` sonucu `3`'tür; ondalıklı sonuç için `7 / 2.0` ya da `float(7) / 2` yaz.",
        "`Array` ve `Dictionary` referansla paylaşılır: `var b = a` sonrasında `b.append(1)` `a`'yı da değiştirir; bağımsız kopya için `a.duplicate()` kullan.",
        "Sınıf düzeyindeki `var label = $Label` örnek oluşturulurken çalışır ve çocuk düğümler henüz hazır olmadığından `null` verir; `@onready var label = $Label` yaz ya da değeri `_ready()` içinde ata.",
    ),
    filename="main.gd",
    run_cmd="godot --headless --script main.gd",
    toolchain="Godot Engine 4.x (godotengine.org)",
    comment="#",
    index_base=0,
    snippets={
        "hello": r'''extends SceneTree


func _init() -> void:
	print("Merhaba, nexus!")
	quit()''',
        "fibonacci": r'''extends SceneTree


func fibonacci(n: int) -> Array[int]:
	# İlk n Fibonacci sayısını dizi olarak döndürür.
	var seq: Array[int] = []
	var a := 0
	var b := 1
	for _i in range(n):
		seq.append(a)
		var next_value := a + b
		a = b
		b = next_value
	return seq


func _init() -> void:
	var parts := PackedStringArray()
	for value in fibonacci(10):
		parts.append(str(value))
	print(" ".join(parts))
	quit()''',
        "factorial": r'''extends SceneTree


func factorial(n: int) -> int:
	var result := 1
	for i in range(2, n + 1):
		result *= i
	return result


func _init() -> void:
	print("10! = %d" % factorial(10))
	quit()''',
        "primes": r'''extends SceneTree


func is_prime(n: int) -> bool:
	if n < 2:
		return false
	var i := 2
	while i * i <= n:
		if n % i == 0:
			return false
		i += 1
	return true


func _init() -> void:
	var primes := PackedStringArray()
	for n in range(2, 31):
		if is_prime(n):
			primes.append(str(n))
	print(" ".join(primes))
	quit()''',
        "fizzbuzz": r'''extends SceneTree


func _init() -> void:
	for i in range(1, 16):
		if i % 15 == 0:
			print("FizzBuzz")
		elif i % 3 == 0:
			print("Fizz")
		elif i % 5 == 0:
			print("Buzz")
		else:
			print(i)
	quit()''',
        "reverse": r'''extends SceneTree


func reverse_text(text: String) -> String:
	var result := ""
	for i in range(text.length() - 1, -1, -1):
		result += text[i]
	return result


func _init() -> void:
	print(reverse_text("nexus"))
	quit()''',
        "sort": r'''extends SceneTree


func _init() -> void:
	var numbers: Array[int] = [5, 3, 8, 1, 9, 2]
	numbers.sort()
	var parts := PackedStringArray()
	for n in numbers:
		parts.append(str(n))
	print(" ".join(parts))
	quit()''',
        "wordcount": r'''extends SceneTree


func _init() -> void:
	var text := "elma armut elma kiraz armut elma"
	var counts := {}
	for word in text.split(" "):
		counts[word] = counts.get(word, 0) + 1

	# Dictionary ekleme sırasını korur; alfabetik sıra için anahtarları sırala.
	var words := counts.keys()
	words.sort()
	for word in words:
		print("%s: %d" % [word, counts[word]])
	quit()''',
        "class": r'''extends SceneTree


class Player:
	var name: String
	var score: int

	func _init(player_name: String, player_score: int) -> void:
		name = player_name
		score = player_score

	func describe() -> String:
		return "%s: %d puan" % [name, score]


func _init() -> void:
	var player := Player.new("Ada", 36)
	print(player.describe())
	quit()''',
        "file": r'''extends SceneTree

const PATH := "user://nexus_demo.txt"


func _init() -> void:
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	if file == null:
		printerr("Dosya acilamadi: ", error_string(FileAccess.get_open_error()))
		quit(1)
		return
	file.store_line("nexus")
	file.close()

	file = FileAccess.open(PATH, FileAccess.READ)
	print(file.get_as_text().strip_edges())
	file.close()
	quit()''',
        "error": r'''extends SceneTree


func _init() -> void:
	# GDScript'te try/catch yok: girdi dönüştürülmeden önce doğrulanır.
	var text := "abc"
	if text.is_valid_int():
		print(text.to_int())
	else:
		print("Hata bulundu")
	quit()''',
        "gcd": r'''extends SceneTree


func gcd(a: int, b: int) -> int:
	while b != 0:
		var t := b
		b = a % b
		a = t
	return a


func _init() -> void:
	print("gcd(48, 18) = %d" % gcd(48, 18))
	quit()''',
        "binsearch": r'''extends SceneTree


func binary_search(items: Array[int], target: int) -> int:
	var low := 0
	var high := items.size() - 1
	while low <= high:
		var mid := (low + high) / 2
		if items[mid] == target:
			return mid
		if items[mid] < target:
			low = mid + 1
		else:
			high = mid - 1
	return -1


func _init() -> void:
	var numbers: Array[int] = [1, 3, 5, 7, 9, 11]
	var index := binary_search(numbers, 7)
	if index >= 0:
		print("Bulundu: indeks %d" % index)
	else:
		print("Bulunamadi")
	quit()''',
        "palindrome": r'''extends SceneTree


func is_palindrome(text: String) -> bool:
	var left := 0
	var right := text.length() - 1
	while left < right:
		if text[left] != text[right]:
			return false
		left += 1
		right -= 1
	return true


func _init() -> void:
	var word := "kayak"
	if is_palindrome(word):
		print("%s bir palindrom" % word)
	else:
		print("%s palindrom degil" % word)
	quit()''',
    },
    notes={
        "hello": "Başsız betik `extends SceneTree` ile ana döngünün kendisi olur; `quit()` çağrılmazsa süreç kapanmaz.",
        "fibonacci": "`String.join()` bir `PackedStringArray` bekler; sayıları önce `str()` ile metne çevir.",
        "file": "`user://` projeye ait yazılabilir kullanıcı klasörüdür; `res://` dışa aktarılmış oyunda salt okunurdur.",
        "error": "GDScript'te istisna yoktur; motor API'leri sorunları `Error` dönüş kodlarıyla (`OK`, `ERR_...`) bildirir.",
    },
    range_print=r'''extends SceneTree


func _init() -> void:
	for i in range(@A@, @B1@):
		print(i)
	quit()''',
    range_sum=r'''extends SceneTree


func _init() -> void:
	var total := 0
	for i in range(@A@, @B1@):
		total += i
	print(total)
	quit()''',
    loop_print=r'''extends SceneTree


func _init() -> void:
	for i in range(@A@, @B1@):
		if @COND@:
			print(i)
	quit()''',
    loop_sum=r'''extends SceneTree


func _init() -> void:
	var total := 0
	for i in range(@A@, @B1@):
		if @COND@:
			total += i
	print(total)
	quit()''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ and @Y@",
    syntax={
        "yorum": r'''# tek satırlık yorum
## belge yorumu (Godot 4): editörün yardım panelinde görünür
# Blok yorum yoktur; her satır # ile başlar.''',
        "degisken": r'''var player_name = "Ada"       # dinamik tip
var age: int = 36             # açık statik tip
var ratio := 0.75             # tip çıkarımı (float)
@export var speed := 200.0    # editörde düzenlenebilir alan''',
        "sabit": r'''const MAX_SPEED := 300.0
const GREETING := "Merhaba"
enum State { IDLE, RUN, JUMP }  # State.RUN == 1''',
        "fonksiyon": r'''func add(a: int, b: int = 0) -> int:
	return a + b


static func clamp_score(value: int) -> int:
	return clampi(value, 0, 100)''',
        "kosul": r'''if x > 0:
	print("pozitif")
elif x == 0:
	print("sifir")
else:
	print("negatif")''',
        "dongu_for": r'''for i in range(5):  # 0..4
	print(i)
for item in items:
	print(item)
for i in 3:  # 0, 1, 2
	print(i)''',
        "dongu_while": r'''var n := 5
while n > 0:
	n -= 1''',
        "liste": r'''var items: Array[int] = [1, 2, 3]
items.append(4)
var first: int = items[0]
var squares := items.map(func(x): return x * x)
print(items.size(), " ", items.has(2))''',
        "sozluk": r'''var ages := {"Ada": 36}
ages["Linus"] = 54
print(ages.get("Ada", 0))
for key in ages:
	print(key, ": ", ages[key])''',
        "metin": r'''var lang := "nexus"
print("Merhaba, %s!" % lang)
print("{0} {1}".format([lang, 35]))
print(lang.to_upper(), " ", lang.length(), " ", lang.replace("x", "ks"))
var parts := "a,b,c".split(",")  # PackedStringArray''',
        "sinif": r'''class Point:  # iç sınıf; dosyanın kendisi için: class_name Point
	var x: float
	var y: float
	func _init(px: float, py: float) -> void:
		x = px
		y = py''',
        "hata": r'''# try/catch yok: hata kodunu denetle, girdiyi önceden doğrula
var err := ResourceSaver.save(resource, "user://save.tres")
if err != OK:
	push_error("Kaydedilemedi: " + error_string(err))
assert(health >= 0, "health negatif olamaz")  # yalnızca hata ayıklama derlemesinde''',
        "import": r'''const Enemy = preload("res://enemy.gd")            # derleme anında yüklenir
var level: PackedScene = load("res://level.tscn")  # çalışma anında yüklenir
var enemy = Enemy.new()
# class_name ile adlandırılan sınıflar içe aktarmadan kullanılır''',
        "giris": r'''# Oyunda girdi Input ve _unhandled_input(event) ile alınır.
func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_accept"):
		print("Enter / Space basildi")
# Metin için LineEdit: $LineEdit.text_submitted.connect(_on_text_submitted)''',
        "lambda": r'''var square := func(x: int) -> int: return x * x
print(square.call(4))  # 16
var evens := [1, 2, 3, 4].filter(func(n): return n % 2 == 0)
button.pressed.connect(func(): print("tiklandi"))''',
    },
    extras={
        "http_get": r'''extends Node
# HTTPRequest düğümü isteği arka planda yapar, sonucu sinyalle bildirir.


func _ready() -> void:
	var http := HTTPRequest.new()
	add_child(http)
	http.request_completed.connect(_on_request_completed)
	var err := http.request("https://example.com")
	if err != OK:
		push_error("Istek baslatilamadi: " + error_string(err))


func _on_request_completed(result: int, response_code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS:
		print("Baglanti hatasi: ", result)
		return
	var text := body.get_string_from_utf8()
	print(response_code, " ", text.length())''',
        "json": r'''extends SceneTree


func _init() -> void:
	var data := {"name": "nexus", "langs": 35}
	var text := JSON.stringify(data, "\t")
	print(text)

	var parsed = JSON.parse_string(text)  # geçersiz JSON'da null döner
	if parsed is Dictionary:
		print(parsed["name"], " ", int(parsed["langs"]))  # JSON sayıları float gelir
	else:
		print("Gecersiz JSON")
	quit()''',
        "async": r'''extends Node
# GDScript'te eşzamansızlık await + sinyallerle kurulur.


func _ready() -> void:
	print("basladi")
	await get_tree().create_timer(1.0).timeout
	print("1 saniye gecti")
	var message: String = await load_level("orman")
	print(message)


func load_level(level_name: String) -> String:
	await get_tree().process_frame  # bir kare bekle
	return "%s yuklendi" % level_name''',
        "cli_args": r'''extends SceneTree
# Çalıştır: godot --headless --script main.gd -- Ada 3


func _init() -> void:
	var args := OS.get_cmdline_user_args()  # "--" sonrasındaki argümanlar
	var who: String = args[0] if args.size() > 0 else "dunya"
	var count: int = args[1].to_int() if args.size() > 1 else 1
	for _i in range(count):
		print("Merhaba, %s!" % who)
	quit()''',
        "regex": r'''extends SceneTree


func _init() -> void:
	var regex := RegEx.new()
	regex.compile("([A-Za-z]+) ([0-9]+)")
	for m in regex.search_all("Ada 36, Linus 54"):
		print(m.get_string(1), " ", m.get_string(2).to_int())
	quit()''',
        "datetime": r'''extends SceneTree


func _init() -> void:
	var now := Time.get_datetime_dict_from_system()
	print("%02d.%02d.%d %02d:%02d" % [now["day"], now["month"], now["year"], now["hour"], now["minute"]])
	print(Time.get_datetime_string_from_system())  # 2026-01-31T14:05:09 biçimi
	var start := Time.get_ticks_msec()
	print("Gecen sure: %d ms" % (Time.get_ticks_msec() - start))
	quit()''',
        "random": r'''extends SceneTree


func _init() -> void:
	# Godot 4'te genel üreteç açılışta kendiliğinden rastgele tohumlanır.
	print(randi_range(1, 6))
	print(["tas", "kagit", "makas"].pick_random())

	var rng := RandomNumberGenerator.new()
	rng.seed = 42  # aynı tohum, aynı dizi
	print(rng.randi_range(1, 100), " ", rng.randf())
	quit()''',
        "unit_test": r'''extends SceneTree
# Hazır test çerçevesi için GUT ya da gdUnit4 eklentisi kullanılır; burada yalnızca assert.
# assert yalnızca hata ayıklama derlemelerinde (editör, debug) çalışır.


func add(a: int, b: int) -> int:
	return a + b


func _init() -> void:
	assert(add(2, 3) == 5, "add(2, 3) 5 olmali")
	assert(add(-1, 1) == 0, "add(-1, 1) 0 olmali")
	print("Tum testler gecti")
	quit()''',
        "input": r'''extends Control
# Bir Control sahnesine ekle: ad yazılıp Enter'a basılınca selamlar.

var _label := Label.new()


func _ready() -> void:
	var line_edit := LineEdit.new()
	line_edit.placeholder_text = "Adin?"
	line_edit.custom_minimum_size = Vector2(240, 0)
	line_edit.position = Vector2(20, 20)
	line_edit.text_submitted.connect(_on_text_submitted)
	add_child(line_edit)
	_label.position = Vector2(20, 64)
	add_child(_label)


func _on_text_submitted(text: String) -> void:
	_label.text = "Merhaba, %s!" % text''',
        "thread": r'''extends Node

var _thread := Thread.new()


func _ready() -> void:
	_thread.start(_sum_of_squares.bind(1000))


func _sum_of_squares(n: int) -> int:
	var total := 0
	for i in range(n):
		total += i * i
	return total


func _exit_tree() -> void:
	# Her Thread sonunda wait_to_finish() ile toplanmalıdır.
	print("Sonuc: ", _thread.wait_to_finish())''',
        "gui": r'''extends Control
# Bir Control sahnesine ekle: etiket ve kapatma düğmesi.


func _ready() -> void:
	var box := VBoxContainer.new()
	box.position = Vector2(20, 20)
	add_child(box)

	var label := Label.new()
	label.text = "Merhaba, nexus!"
	box.add_child(label)

	var button := Button.new()
	button.text = "Kapat"
	button.pressed.connect(get_tree().quit)
	box.add_child(button)''',
        "game_loop": r'''extends Node2D
# _process her karede, delta = önceki kareden beri geçen saniye.

const SPEED := 200.0


func _process(delta: float) -> void:
	var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	position += direction * SPEED * delta
	position = position.clamp(Vector2.ZERO, get_viewport_rect().size)


func _draw() -> void:
	draw_circle(Vector2.ZERO, 16.0, Color.ORANGE)''',
        "3d": r'''extends Node3D
# Boş bir Node3D sahnesine ekle: dönen kırmızı küp, kamera ve ışık.

var cube := MeshInstance3D.new()


func _ready() -> void:
	cube.mesh = BoxMesh.new()
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.9, 0.2, 0.2)
	cube.material_override = material
	add_child(cube)

	var camera := Camera3D.new()
	camera.position = Vector3(2, 2, 3)
	add_child(camera)
	camera.look_at(Vector3.ZERO)

	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-45, 30, 0)
	add_child(light)


func _process(delta: float) -> void:
	cube.rotate_y(delta)''',
    },
    keywords=(
        "if", "elif", "else", "for", "while", "match", "when", "break", "continue", "pass",
        "return", "class", "class_name", "extends", "is", "in", "as", "self", "super", "signal",
        "func", "static", "const", "enum", "var", "breakpoint", "preload", "await", "yield",
        "assert", "void", "PI", "TAU", "INF", "NAN", "true", "false", "null", "and", "or", "not",
    ),
    builtins=(
        "print", "prints", "printt", "printerr", "print_debug", "push_error", "push_warning",
        "str", "int", "float", "bool", "len", "range", "typeof", "load", "is_instance_valid",
        "randi", "randf", "randi_range", "randf_range", "clamp", "lerp", "abs", "min", "max",
        "sqrt", "error_string", "String", "StringName", "NodePath", "Array", "Dictionary",
        "PackedStringArray", "PackedByteArray", "Callable", "Signal", "Vector2", "Vector3",
        "Color", "Transform3D", "Rect2", "Object", "RefCounted", "Resource", "Node", "Node2D",
        "Node3D", "Control", "SceneTree", "PackedScene", "CharacterBody2D", "Sprite2D", "Area2D",
        "Camera3D", "MeshInstance3D", "Timer", "Tween", "Input", "InputEvent", "FileAccess",
        "DirAccess", "JSON", "OS", "Time", "RegEx", "HTTPRequest", "Engine", "get_node",
        "get_tree", "add_child", "queue_free", "instantiate", "connect", "emit", "_ready",
        "_process", "_physics_process", "_init",
    ),
    signatures=(
        "extends ", "func _ready()", "func _process(", "func _init()", "@export", "@onready",
        "get_tree()", "queue_free()", "-> void:", "elif ", "Vector2(", "signal ",
    ),
)
