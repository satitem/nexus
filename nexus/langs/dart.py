"""Dart dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="dart",
    name="Dart",
    aliases=("dart",),
    weak_aliases=(),
    fence="dart",
    year=2011,
    creator="Lars Bak ve Kasper Lund (Google)",
    paradigm="çok paradigmalı: sınıf tabanlı nesne yönelimli (mixin'ler), fonksiyonel öğeler, prosedürel",
    typing="statik, sağlam (sound) ve güçlü; tip çıkarımı, zorunlu null güvenliği (`String` / `String?`), istenirse `dynamic`",
    execution="geliştirmede Dart VM üzerinde JIT; yayında AOT ile yerel makine koduna, web için JavaScript'e ve WebAssembly'ye derlenir",
    memory="otomatik: nesil tabanlı (generational) çöp toplayıcı; isolate'ler arasında değiştirilebilir nesne paylaşılmaz",
    used_for="Flutter ile mobil, web ve masaüstü uygulamaları, komut satırı araçları, sunucu tarafı (shelf)",
    tooling="dart aracı (run, compile, format, analyze, test), pub + pub.dev (paketler), Flutter SDK, package:test (test), DevTools",
    ext=".dart",
    version="Dart 3.0+ (sağlam null güvenliği, kayıtlar ve desenler)",
    card=(
        "Dart, Google'da Lars Bak ve Kasper Lund'un tasarladığı, 2011'de duyurulan ve 2013'te 1.0 "
        "sürümüne ulaşan, C benzeri sözdizimli, sınıf tabanlı nesne yönelimli bir dildir; bugün en çok "
        "Flutter ile mobil, web ve masaüstü arayüzleri yazmak için kullanılır. Tip sistemi statik ve "
        "sağlamdır (sound): tip çıkarımı yapar, Dart 3'ten beri null güvenliği zorunludur (`String` null "
        "olamaz, `String?` olabilir) ve dile kayıtlar (records), desen eşleme ve `sealed` sınıflar "
        "eklenmiştir. Geliştirmede Dart VM üzerinde JIT ile çalışır (Flutter'ın hot reload özelliği buna "
        "dayanır), yayında AOT ile yerel makine koduna, web için JavaScript'e ve WebAssembly'ye derlenir. "
        "Bellek nesil tabanlı bir çöp toplayıcıyla yönetilir. Eşzamanlılık tek iş parçacıklı olay "
        "döngüsüne dayanır: G/Ç işleri `Future`, `Stream` ve `async`/`await` ile yürür; CPU işini paralel "
        "yürütmek için belleği paylaşmayan, mesajlaşan isolate'ler kullanılır. Paketler pub.dev'den "
        "`dart pub` ile yönetilir; biçimlendirici (`dart format`) ve statik analiz (`dart analyze`) "
        "SDK ile gelir."
    ),
    pitfalls=(
        "`int.parse(\"abc\")` FormatException fırlatır; geçersiz girdi beklenen yerde `int.tryParse(\"abc\") ?? 0` kullan (tryParse null döndürür).",
        "`/` her zaman `double` döndürür: `int half = 7 / 2;` derlenmez; tam sayı bölmesi için `7 ~/ 2` (sonuç `3`) kullan.",
        "Map'in `[]` işleci `V?` döndürür: `final n = ages['Can']!;` anahtar yoksa çalışma anında hata verir; `ages['Can'] ?? 0` yaz.",
        "`forEach` içine verilen `async` geri çağrı beklenmez: `items.forEach((x) async => await save(x));` hemen döner; `for (final x in items) await save(x);` ya da `Future.wait` kullan.",
        "`list.sort()` listeyi yerinde sıralar ve `void` döndürür: `print(numbers.sort())` derlenmez; zincirlemek için kaskad kullan: `print(numbers..sort())`.",
    ),
    filename="main.dart",
    run_cmd="dart run main.dart",
    toolchain="Dart SDK 3+ (dart.dev) ya da Flutter SDK",
    comment="//",
    index_base=0,
    snippets={
        "hello": '''void main() {
  print('Merhaba, nexus!');
}''',
        "fibonacci": '''// sync* üreteci: Fibonacci sayılarını tembel (lazy) olarak üretir.
Iterable<int> fibonacci() sync* {
  var a = 0, b = 1;
  while (true) {
    yield a;
    (a, b) = (b, a + b);
  }
}

void main() {
  print(fibonacci().take(10).join(' '));
}''',
        "factorial": '''int factorial(int n) => n <= 1 ? 1 : n * factorial(n - 1);

void main() {
  print('10! = ${factorial(10)}');
}''',
        "primes": '''bool isPrime(int n) {
  if (n < 2) return false;
  for (var i = 2; i * i <= n; i++) {
    if (n % i == 0) return false;
  }
  return true;
}

void main() {
  final primes = [
    for (var n = 2; n <= 30; n++)
      if (isPrime(n)) n,
  ];
  print(primes.join(' '));
}''',
        "fizzbuzz": '''void main() {
  for (var i = 1; i <= 15; i++) {
    final line = switch ((i % 3, i % 5)) {
      (0, 0) => 'FizzBuzz',
      (0, _) => 'Fizz',
      (_, 0) => 'Buzz',
      _ => '$i',
    };
    print(line);
  }
}''',
        "reverse": '''void main() {
  const text = 'nexus';
  // runes: UTF-16 vekil çiftlerini bölmeden kod noktalarıyla çalışır.
  final reversed = String.fromCharCodes(text.runes.toList().reversed);
  print(reversed);
}''',
        "sort": '''void main() {
  final numbers = [5, 3, 8, 1, 9, 2];
  numbers.sort();
  print(numbers.join(' '));
}''',
        "wordcount": '''void main() {
  const text = 'elma armut elma kiraz armut elma';
  final counts = <String, int>{};
  for (final word in text.split(' ')) {
    counts.update(word, (n) => n + 1, ifAbsent: () => 1);
  }

  // Map ekleme sırasını korur; alfabetik çıktı için anahtarları sırala.
  final words = counts.keys.toList()..sort();
  for (final word in words) {
    print('$word: ${counts[word]}');
  }
}''',
        "class": '''class Player {
  final String name;
  final int score;

  const Player(this.name, this.score);

  String describe() => '$name: $score puan';
}

void main() {
  const player = Player('Ada', 36);
  print(player.describe());
}''',
        "file": '''import 'dart:io';

void main() {
  final file = File('nexus_demo.txt');
  file.writeAsStringSync('nexus\\n');
  print(file.readAsStringSync().trim());
}''',
        "error": '''void main() {
  try {
    final number = int.parse('abc');
    print(number);
  } on FormatException {
    print('Hata bulundu');
  }
}''',
        "gcd": '''int gcd(int a, int b) {
  while (b != 0) {
    (a, b) = (b, a % b);
  }
  return a;
}

void main() {
  print('gcd(48, 18) = ${gcd(48, 18)}');
}''',
        "binsearch": '''int binarySearch(List<int> items, int target) {
  var low = 0, high = items.length - 1;
  while (low <= high) {
    final mid = (low + high) ~/ 2;
    if (items[mid] == target) return mid;
    if (items[mid] < target) {
      low = mid + 1;
    } else {
      high = mid - 1;
    }
  }
  return -1;
}

void main() {
  final index = binarySearch([1, 3, 5, 7, 9, 11], 7);
  if (index >= 0) {
    print('Bulundu: indeks $index');
  } else {
    print('Bulunamadi');
  }
}''',
        "palindrome": '''bool isPalindrome(String text) =>
    text == String.fromCharCodes(text.runes.toList().reversed);

void main() {
  const word = 'kayak';
  if (isPalindrome(word)) {
    print('$word bir palindrom');
  } else {
    print('$word palindrom degil');
  }
}''',
    },
    notes={
        "reverse": "Dart'ta hazır `String.reverse` yoktur; birleşik emojiler (grapheme) için `package:characters` gerekir.",
        "file": "`writeAsStringSync` eşzamanlıdır; eşzamansız sürüm `await file.writeAsString(...)` biçimindedir.",
        "gcd": "Hazır sürüm de vardır: `48.gcd(18)`.",
    },
    range_print='''void main() {
  for (var i = @A@; i <= @B@; i++) {
    print(i);
  }
}''',
    range_sum='''void main() {
  var total = 0;
  for (var i = @A@; i <= @B@; i++) {
    total += i;
  }
  print(total);
}''',
    loop_print='''void main() {
  for (var i = @A@; i <= @B@; i++) {
    if (@COND@) {
      print(i);
    }
  }
}''',
    loop_sum='''void main() {
  var total = 0;
  for (var i = @A@; i <= @B@; i++) {
    if (@COND@) {
      total += i;
    }
  }
  print(total);
}''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''// tek satırlık yorum
/* çok satırlı
   yorum */
/// belge yorumu (dart doc bunu okur)''',
        "degisken": '''var name = 'Ada';      // tip çıkarımı: String
int age = 36;
double ratio = 0.75;
String? nickname;      // null olabilir
late String config;    // ilk kullanımdan önce atanacak''',
        "sabit": '''const maxSize = 100;              // derleme anı sabiti
final startedAt = DateTime.now(); // çalışma anında bir kez atanır''',
        "fonksiyon": '''int add(int a, [int b = 0]) => a + b;

String greet({required String name, String title = ''}) {
  return 'Merhaba, $title$name!';
}''',
        "kosul": '''if (x > 0) {
  print('pozitif');
} else if (x == 0) {
  print('sifir');
} else {
  print('negatif');
}''',
        "dongu_for": '''for (var i = 0; i < 5; i++) {
  print(i);
}

for (final item in items) {
  print(item);
}''',
        "dongu_while": '''while (n > 0) {
  n--;
}

do {
  n++;
} while (n < 3);''',
        "liste": '''final items = [1, 2, 3];
items.add(4);
final first = items[0];
final squares = [for (final x in items) x * x];
final evens = items.where((x) => x.isEven).toList();''',
        "sozluk": '''final ages = {'Ada': 36};          // Map<String, int>
ages['Linus'] = 54;
print(ages['Ada'] ?? 0);           // [] işleci int? döndürür
ages.forEach((name, age) => print('$name $age'));''',
        "metin": '''const name = 'nexus';
print('Merhaba, $name! ${name.length} harf');
print(name.toUpperCase());
print(name.replaceAll('x', 'ks'));
final csv = ['a', 'b'].join(',');''',
        "sinif": '''class Point {
  final double x, y;

  const Point(this.x, this.y);
}''',
        "hata": '''try {
  print(int.parse(text));
} on FormatException catch (e) {
  print('Hata: ${e.message}');
} finally {
  print('bitti');
}''',
        "import": '''import 'dart:io';
import 'dart:math' as math;
import 'package:http/http.dart' as http; // pub.dev paketi''',
        "giris": '''import 'dart:io';

stdout.write('Adin: ');
final name = stdin.readLineSync() ?? '';''',
        "lambda": '''final square = (int x) => x * x;
print(square(4));
final names = ['ada', 'linus'].map((s) => s.toUpperCase()).toList();''',
    },
    extras={
        "http_get": '''import 'dart:convert';
import 'dart:io';

Future<void> main() async {
  final client = HttpClient();
  try {
    final request = await client.getUrl(Uri.parse('https://example.com'));
    final response = await request.close();
    final body = await response.transform(utf8.decoder).join();
    print('${response.statusCode} ${body.length}');
  } finally {
    client.close();
  }
}''',
        "json": '''import 'dart:convert';

void main() {
  final data = {'name': 'nexus', 'langs': 35};
  final text = const JsonEncoder.withIndent('  ').convert(data);
  print(text);

  final parsed = jsonDecode(text) as Map<String, dynamic>;
  print(parsed['langs']);
}''',
        "async": '''Future<String> fetch(String name, Duration delay) async {
  await Future<void>.delayed(delay);
  return '$name bitti';
}

Future<void> main() async {
  final results = await Future.wait([
    fetch('a', const Duration(milliseconds: 200)),
    fetch('b', const Duration(milliseconds: 100)),
  ]);
  print(results);
}''',
        "web_server": '''import 'dart:io';

Future<void> main() async {
  final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 8080);
  print('http://${server.address.host}:${server.port}');
  await for (final request in server) {
    request.response
      ..headers.contentType = ContentType.text
      ..write('Merhaba, nexus!');
    await request.response.close();
  }
}''',
        "db": '''// Standart kütüphanede SQLite yoktur: dart pub add sqlite3 (sqlite3 2.x)
import 'package:sqlite3/sqlite3.dart';

void main() {
  final db = sqlite3.openInMemory();
  db.execute('CREATE TABLE players (name TEXT, score INTEGER)');

  final insert = db.prepare('INSERT INTO players VALUES (?, ?)');
  insert.execute(['Ada', 36]);
  insert.dispose();

  for (final row in db.select('SELECT name, score FROM players')) {
    print('${row['name']} ${row['score']}');
  }
  db.dispose();
}''',
        "cli_args": '''// Karmaşık seçenekler için pub.dev'deki package:args kullanılır.
void main(List<String> args) {
  if (args.isEmpty) {
    print('Kullanim: dart run main.dart <isim> [adet]');
    return;
  }
  final name = args[0];
  final count = args.length > 1 ? int.tryParse(args[1]) ?? 1 : 1;
  for (var i = 0; i < count; i++) {
    print('Merhaba, $name!');
  }
}''',
        "regex": '''void main() {
  const text = 'Ada 36, Linus 54';
  final pattern = RegExp(r'([A-Za-z]+) ([0-9]+)');
  for (final match in pattern.allMatches(text)) {
    print('${match[1]} ${int.parse(match[2]!)}');
  }
}''',
        "datetime": '''String two(int n) => n.toString().padLeft(2, '0');

void main() {
  final now = DateTime.now();
  print(
    '${two(now.day)}.${two(now.month)}.${now.year} '
    '${two(now.hour)}:${two(now.minute)}',
  );

  final nextWeek = now.add(const Duration(days: 7));
  print(nextWeek.toIso8601String().substring(0, 10));
}''',
        "random": '''import 'dart:math';

void main() {
  final random = Random();
  print(random.nextInt(6) + 1);

  const choices = ['tas', 'kagit', 'makas'];
  print(choices[random.nextInt(choices.length)]);
}''',
        "unit_test": '''// dart pub add dev:test  ->  test/add_test.dart  ->  dart test
import 'package:test/test.dart';

int add(int a, int b) => a + b;

void main() {
  test('add iki sayiyi toplar', () {
    expect(add(2, 3), equals(5));
  });
}''',
        "input": '''import 'dart:io';

void main() {
  stdout.write('Adin: ');
  final name = stdin.readLineSync()?.trim() ?? '';
  print('Merhaba, $name!');
}''',
        "thread": '''import 'dart:isolate';

int work(int n) => n * n;

Future<void> main() async {
  // Her Isolate.run çağrısı ayrı bir isolate'te (paralel) çalışır.
  final results = await Future.wait([
    for (var n = 0; n < 5; n++) Isolate.run(() => work(n)),
  ]);
  print(results);
}''',
        "gui": '''// Flutter SDK gerekir: flutter create nexus_app -> lib/main.dart
import 'package:flutter/material.dart';

void main() => runApp(const NexusApp());

class NexusApp extends StatelessWidget {
  const NexusApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'nexus',
      home: Scaffold(
        appBar: AppBar(title: const Text('nexus')),
        body: const Center(child: Text('Merhaba, nexus!')),
      ),
    );
  }
}''',
        "game_loop": '''import 'dart:async';

void main() {
  const speed = 40.0;
  var x = 0.0;
  var frames = 0;
  final clock = Stopwatch()..start();
  var last = clock.elapsedMicroseconds;

  Timer.periodic(const Duration(milliseconds: 16), (timer) {
    final now = clock.elapsedMicroseconds;
    final dt = (now - last) / 1e6;
    last = now;
    x += speed * dt; // güncelle
    print('x = ${x.toStringAsFixed(2)}'); // çiz
    if (++frames == 60) timer.cancel();
  });
}''',
        "3d": '''import 'dart:io';

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
void main() {
  final vertices = [
    for (final x in [0, 1])
      for (final y in [0, 1])
        for (final z in [0, 1]) [x, y, z],
  ];
  const faces = [
    [1, 2, 4, 3],
    [5, 7, 8, 6],
    [1, 5, 6, 2],
    [3, 4, 8, 7],
    [1, 3, 7, 5],
    [2, 6, 8, 4],
  ];

  final out = StringBuffer();
  for (final v in vertices) {
    out.writeln('v ${v.join(' ')}');
  }
  for (final f in faces) {
    out.writeln('f ${f.join(' ')}');
  }
  File('cube.obj').writeAsStringSync(out.toString());
  print('cube.obj kaydedildi');
}''',
    },
    keywords=(
        "abstract", "as", "assert", "async", "await", "base", "break", "case", "catch", "class",
        "const", "continue", "covariant", "default", "deferred", "do", "dynamic", "else", "enum",
        "export", "extends", "extension", "external", "factory", "false", "final", "finally",
        "for", "Function", "get", "hide", "if", "implements", "import", "in", "interface", "is",
        "late", "library", "mixin", "new", "null", "of", "on", "operator", "part", "required",
        "rethrow", "return", "sealed", "set", "show", "static", "super", "switch", "sync", "this",
        "throw", "true", "try", "type", "typedef", "var", "void", "when", "while", "with", "yield",
    ),
    builtins=(
        "print", "main", "int", "double", "num", "bool", "String", "Object", "Null", "Never",
        "List", "Map", "Set", "Iterable", "MapEntry", "Record", "Future", "Stream", "Duration",
        "DateTime", "RegExp", "StringBuffer", "Uri", "Stopwatch", "Exception", "FormatException",
        "StateError", "ArgumentError", "RangeError", "Error", "identical", "parse", "tryParse",
        "toString", "length", "isEmpty", "isNotEmpty", "add", "addAll", "remove", "contains",
        "where", "map", "reduce", "fold", "join", "split", "sort", "toList", "forEach",
        "putIfAbsent", "update", "runes", "substring", "trim", "toUpperCase", "padLeft",
        "Random", "File", "Directory", "Platform", "stdin", "stdout", "HttpClient", "HttpServer",
        "Isolate", "Timer", "Completer", "jsonEncode", "jsonDecode", "utf8", "sleep", "exit",
        "runApp", "Widget", "StatelessWidget", "StatefulWidget", "BuildContext", "setState",
    ),
    signatures=(
        "import 'dart:", "import 'package:", "void main() {", "Future<void> main()",
        "print('", "final ", "@override", "Widget build(", "setState(", "required this.",
        "stdin.readLineSync(", "sync* {",
    ),
)
