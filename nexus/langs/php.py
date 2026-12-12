"""PHP dil paketi — PHP 8.0+ komut satırı (CLI) örnekleri."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="php",
    name="PHP",
    aliases=("php",),
    weak_aliases=(),
    fence="php",
    year=1995,
    creator="Rasmus Lerdorf",
    paradigm="çok paradigmalı: prosedürel, nesne yönelimli (sınıf, arayüz, trait), fonksiyonel öğeler (closure, ok fonksiyonu)",
    typing="dinamik ve zayıf (örtük tip dönüşümü, \"type juggling\"); isteğe bağlı tip bildirimleri, `declare(strict_types=1)` ile katı mod",
    execution="yorumlanır: Zend Engine kaynağı opcode'lara derleyip sanal makinede çalıştırır; OPcache opcode'ları önbelleğe alır, PHP 8'den beri JIT de vardır",
    memory="otomatik: referans sayımı + döngü toplayıcı; web'de her isteğin belleği istek bitince serbest bırakılır",
    used_for="sunucu tarafı web geliştirme, içerik yönetim sistemleri (WordPress, Drupal), e-ticaret, REST API'ler, komut satırı betikleri",
    tooling="Composer + Packagist (paket), PHPUnit/Pest (test), PHPStan/Psalm (statik analiz), PHP-CS-Fixer (biçim), Xdebug (hata ayıklama), `php -S` (geliştirme sunucusu)",
    ext=".php",
    version="PHP 8.0+",
    card=(
        "PHP, Rasmus Lerdorf'un 1995'te kişisel web sayfası araçları olarak yayımladığı, bugün en çok "
        "sunucu tarafı web geliştirmede kullanılan genel amaçlı bir betik dilidir. Dinamik ve zayıf "
        "tiplidir: değerler gerektiğinde örtük olarak dönüştürülür; PHP 7'den beri skaler parametre ve "
        "dönüş tipleri, PHP 8'den beri birleşim (union) tipleri vardır ve `declare(strict_types=1)` ile "
        "örtük dönüşümler kısıtlanabilir. Zend Engine kaynağı opcode'lara derler, OPcache bunları "
        "önbelleğe alır, PHP 8 ayrıca JIT derleyici içerir. Bellek referans sayımı ve döngü toplayıcıyla "
        "yönetilir; klasik web modelinde her istek boş bir durumla başlar ve istek bitince belleği "
        "serbest bırakılır. Çekirdekte iş parçacığı yoktur: eşzamanlılık çoklu süreçle (PHP-FPM), "
        "PHP 8.1'deki Fiber'larla ve ReactPHP, Amp, Swoole gibi kütüphanelerle sağlanır. Tek dizi (array) "
        "tipi hem liste hem sıralı sözlük işi görür. Composer/Packagist ekosistemi, Laravel ve Symfony "
        "çatıları ile WordPress gibi içerik yönetim sistemleri en güçlü yanıdır."
    ),
    pitfalls=(
        "`echo` satır sonu eklemez: `echo \"a\"; echo \"b\";` çıktısı `ab` olur; her satırın sonuna `PHP_EOL` ya da `\"\\n\"` ekle.",
        "`==` gevşek karşılaştırır: `\"1e3\" == \"1000\"` doğrudur (iki metin de sayı gibi karşılaştırılır); tip de denetlensin diye `===` kullan.",
        "`intval(\"abc\")` ve `(int) \"abc\"` hata vermez, sessizce `0` döndürür; girdiyi önce `is_numeric()` ya da `filter_var($s, FILTER_VALIDATE_INT)` ile denetle.",
        "`strlen()` ve `substr()` bayt sayar: `strlen(\"çğ\")` 4 döndürür; UTF-8 metinlerde `mb_strlen()` ve `mb_substr()` kullan.",
        "`foreach ($items as &$item)` bittikten sonra `$item` son elemana referans olarak kalır ve sonraki `foreach ($items as $item)` son elemanı ezer; referanslı döngüden sonra `unset($item)` yaz.",
    ),
    filename="main.php",
    run_cmd="php main.php",
    toolchain="PHP 8 CLI (php.net)",
    comment="//",
    index_base=0,
    snippets={
        "hello": r'''<?php

echo "Merhaba, nexus!" . PHP_EOL;''',
        "fibonacci": r'''<?php

declare(strict_types=1);

function fibonacci(int $n): array
{
    // İlk n Fibonacci sayısını dizi olarak döndürür.
    $sequence = [];
    [$a, $b] = [0, 1];
    for ($i = 0; $i < $n; $i++) {
        $sequence[] = $a;
        [$a, $b] = [$b, $a + $b];
    }
    return $sequence;
}

echo implode(" ", fibonacci(10)) . PHP_EOL;''',
        "factorial": r'''<?php

declare(strict_types=1);

function factorial(int $n): int
{
    $result = 1;
    for ($i = 2; $i <= $n; $i++) {
        $result *= $i;
    }
    return $result;
}

echo "10! = " . factorial(10) . PHP_EOL;''',
        "primes": r'''<?php

declare(strict_types=1);

function isPrime(int $n): bool
{
    if ($n < 2) {
        return false;
    }
    for ($i = 2; $i * $i <= $n; $i++) {
        if ($n % $i === 0) {
            return false;
        }
    }
    return true;
}

$primes = array_filter(range(2, 30), 'isPrime');
echo implode(" ", $primes) . PHP_EOL;''',
        "fizzbuzz": r'''<?php

for ($i = 1; $i <= 15; $i++) {
    $line = match (true) {
        $i % 15 === 0 => "FizzBuzz",
        $i % 3 === 0 => "Fizz",
        $i % 5 === 0 => "Buzz",
        default => (string) $i,
    };
    echo $line . PHP_EOL;
}''',
        "reverse": r'''<?php

$text = "nexus";
echo strrev($text) . PHP_EOL;''',
        "sort": r'''<?php

$numbers = [5, 3, 8, 1, 9, 2];
sort($numbers);
echo implode(" ", $numbers) . PHP_EOL;''',
        "wordcount": r'''<?php

$text = "elma armut elma kiraz armut elma";
$counts = array_count_values(explode(" ", $text));
ksort($counts);

foreach ($counts as $word => $count) {
    echo "$word: $count" . PHP_EOL;
}''',
        "class": r'''<?php

declare(strict_types=1);

class Player
{
    public function __construct(
        private string $name,
        private int $score,
    ) {
    }

    public function describe(): string
    {
        return "{$this->name}: {$this->score} puan";
    }
}

$player = new Player("Ada", 36);
echo $player->describe() . PHP_EOL;''',
        "file": r'''<?php

$path = "nexus_demo.txt";
file_put_contents($path, "nexus\n");

$content = file_get_contents($path);
echo trim($content) . PHP_EOL;''',
        "error": r'''<?php

declare(strict_types=1);

function toInt(string $text): int
{
    if (!is_numeric($text)) {
        throw new InvalidArgumentException("Sayi degil: $text");
    }
    return (int) $text;
}

try {
    $number = toInt("abc");
    echo $number . PHP_EOL;
} catch (InvalidArgumentException $e) {
    echo "Hata bulundu" . PHP_EOL;
}''',
        "gcd": r'''<?php

declare(strict_types=1);

function gcd(int $a, int $b): int
{
    while ($b !== 0) {
        [$a, $b] = [$b, $a % $b];
    }
    return $a;
}

echo "gcd(48, 18) = " . gcd(48, 18) . PHP_EOL;''',
        "binsearch": r'''<?php

declare(strict_types=1);

function binarySearch(array $items, int $target): int
{
    $low = 0;
    $high = count($items) - 1;
    while ($low <= $high) {
        $mid = intdiv($low + $high, 2);
        if ($items[$mid] === $target) {
            return $mid;
        }
        if ($items[$mid] < $target) {
            $low = $mid + 1;
        } else {
            $high = $mid - 1;
        }
    }
    return -1;
}

$index = binarySearch([1, 3, 5, 7, 9, 11], 7);
if ($index >= 0) {
    echo "Bulundu: indeks $index" . PHP_EOL;
} else {
    echo "Bulunamadi" . PHP_EOL;
}''',
        "palindrome": r'''<?php

declare(strict_types=1);

function isPalindrome(string $text): bool
{
    return $text === strrev($text);
}

$word = "kayak";
if (isPalindrome($word)) {
    echo "$word bir palindrom" . PHP_EOL;
} else {
    echo "$word palindrom degil" . PHP_EOL;
}''',
    },
    notes={
        "hello": "`echo` satır sonu eklemez; her çıktının sonuna `PHP_EOL` (ya da `\"\\n\"`) eklenir.",
        "wordcount": "`array_count_values()` kelimeleri sayar, `ksort()` sonucu anahtara (kelimeye) göre alfabetik sıralar.",
        "class": "Kurucudaki `private string $name` yazımı (constructor promotion, PHP 8.0) alanı hem tanımlar hem atar.",
        "error": "`intval(\"abc\")` hata vermez, `0` döndürür; bu yüzden girdi `is_numeric()` ile denetlenip istisna elle fırlatılır.",
    },
    range_print=r'''<?php

for ($i = @A@; $i <= @B@; $i++) {
    echo $i . PHP_EOL;
}''',
    range_sum=r'''<?php

$total = 0;
for ($i = @A@; $i <= @B@; $i++) {
    $total += $i;
}
echo $total . PHP_EOL;''',
    loop_print=r'''<?php

for ($i = @A@; $i <= @B@; $i++) {
    if (@COND@) {
        echo $i . PHP_EOL;
    }
}''',
    loop_sum=r'''<?php

$total = 0;
for ($i = @A@; $i <= @B@; $i++) {
    if (@COND@) {
        $total += $i;
    }
}
echo $total . PHP_EOL;''',
    cond_mod="$i % @K@ === 0",
    cond_notmod="$i % @K@ !== 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''// tek satırlık yorum
# bu da tek satırlık yorum
/* çok satırlı
   blok yorum */
/** PHPDoc: @param int $x açıklama */''',
        "degisken": r'''$name = "Ada";   // değişkenler $ ile başlar
$age = 36;
$ratio = 0.75;
$active = true;''',
        "sabit": r'''const MAX_SIZE = 100;          // derleme anında tanımlanır
define("APP_NAME", "nexus");   // çalışma anında tanımlanır
class Config
{
    public const VERSION = "1.5";
}''',
        "fonksiyon": r'''function add(int $a, int $b = 0): int
{
    return $a + $b;
}
echo add(2, b: 3);   // PHP 8: isimli argüman''',
        "kosul": r'''if ($x > 0) {
    echo "pozitif";
} elseif ($x === 0) {
    echo "sifir";
} else {
    echo "negatif";
}''',
        "dongu_for": r'''for ($i = 0; $i < 5; $i++) {
    echo $i . PHP_EOL;
}
foreach ($items as $index => $item) {
    echo "$index: $item" . PHP_EOL;
}''',
        "dongu_while": r'''while ($n > 0) {
    $n--;
}
do {
    $n++;
} while ($n < 3);''',
        "liste": r'''$items = [1, 2, 3];
$items[] = 4;   // sona ekle
$first = $items[0];
$squares = array_map(fn($x) => $x * $x, $items);
echo count($items);''',
        "sozluk": r'''$ages = ["Ada" => 36];
$ages["Linus"] = 54;
echo $ages["Grace"] ?? 0;   // anahtar yoksa varsayılan
foreach ($ages as $name => $age) {
    echo "$name $age" . PHP_EOL;
}''',
        "metin": r'''$name = "nexus";
echo "Merhaba, {$name}!" . PHP_EOL;   // çift tırnak değişkeni açar
echo 'Ham metin: $name' . PHP_EOL;    // tek tırnak açmaz
echo strtoupper($name), " ", strlen($name), " ", str_replace("x", "ks", $name);
echo sprintf("%s: %05.2f", $name, 3.14159);''',
        "sinif": r'''class Point
{
    public function __construct(public int $x = 0, public int $y = 0)
    {
    }
}
$p = new Point(3, 4);''',
        "hata": r'''try {
    $result = intdiv(10, 0);
} catch (DivisionByZeroError $e) {
    echo "Hata: " . $e->getMessage() . PHP_EOL;
} finally {
    echo "bitti" . PHP_EOL;
}''',
        "import": r'''use App\Models\User;                             // ad alanındaki sınıfı içe aktarır
use function App\Support\slugify;                // ad alanındaki fonksiyonu içe aktarır

require_once __DIR__ . "/vendor/autoload.php";   // Composer otomatik yükleyicisi
require_once "helpers.php";                      // dosyayı bir kez dahil eder''',
        "giris": r'''echo "Adin: ";
$name = trim((string) fgets(STDIN));
// readline eklentisi varsa: $name = readline("Adin: ");''',
        "lambda": r'''$square = fn($x) => $x * $x;              // ok fonksiyonu: dış değişkenleri kendiliğinden yakalar
$factor = 3;
$scale = function ($x) use ($factor) {    // klasik closure: use ile yakalar
    return $x * $factor;
};
echo $square(4) . " " . $scale(5);''',
    },
    extras={
        "http_get": r'''<?php

$context = stream_context_create([
    "http" => [
        "method" => "GET",
        "timeout" => 10,
        "header" => "User-Agent: nexus-demo\r\n",
    ],
]);

// https için openssl eklentisi gerekir.
$body = file_get_contents("https://example.com", false, $context);
if ($body === false) {
    fwrite(STDERR, "Istek basarisiz" . PHP_EOL);
    exit(1);
}
echo strlen($body) . " bayt alindi" . PHP_EOL;''',
        "json": r'''<?php

$data = ["name" => "nexus", "langs" => 35, "tags" => ["yerel", "hizli"]];
$text = json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
echo $text . PHP_EOL;

$parsed = json_decode($text, true, 512, JSON_THROW_ON_ERROR);
echo $parsed["langs"] . PHP_EOL;''',
        "async": r'''<?php

// PHP 8.1+: Fiber ile işbirlikçi eşzamanlılık (gerçek G/Ç için ReactPHP veya Amp kullanılır).
$tasks = [];
foreach (["a" => 3, "b" => 2] as $name => $steps) {
    $tasks[$name] = new Fiber(function () use ($name, $steps): string {
        for ($i = 1; $i <= $steps; $i++) {
            echo "$name: adim $i" . PHP_EOL;
            Fiber::suspend();
        }
        return "$name bitti";
    });
}

foreach ($tasks as $fiber) {
    $fiber->start();
}
while ($tasks) {
    foreach ($tasks as $name => $fiber) {
        if ($fiber->isTerminated()) {
            echo $fiber->getReturn() . PHP_EOL;
            unset($tasks[$name]);
        } else {
            $fiber->resume();
        }
    }
}''',
        "web_server": r'''<?php

// Çalıştır: php -S 127.0.0.1:8080 main.php  (yerleşik geliştirme sunucusu)
$path = parse_url($_SERVER["REQUEST_URI"], PHP_URL_PATH);

if ($path === "/") {
    header("Content-Type: text/plain; charset=utf-8");
    echo "Merhaba, nexus!";
} elseif ($path === "/api/time") {
    header("Content-Type: application/json");
    echo json_encode(["time" => date(DATE_ATOM)]);
} else {
    http_response_code(404);
    header("Content-Type: text/plain; charset=utf-8");
    echo "Bulunamadi";
}''',
        "db": r'''<?php

// pdo_sqlite eklentisi gerekir.
$pdo = new PDO("sqlite::memory:");
$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
$pdo->exec("CREATE TABLE players (name TEXT, score INTEGER)");

$insert = $pdo->prepare("INSERT INTO players (name, score) VALUES (?, ?)");
$insert->execute(["Ada", 36]);

foreach ($pdo->query("SELECT name, score FROM players") as $row) {
    echo $row["name"] . " " . $row["score"] . PHP_EOL;
}''',
        "cli_args": r'''<?php

// Kullanım: php main.php --count=2 Ada   (seçenekler adlardan önce gelir)
$options = getopt("", ["count:"], $restIndex);
$args = array_slice($argv, $restIndex);
$name = $args[0] ?? "dunya";
$count = (int) ($options["count"] ?? 1);

for ($i = 0; $i < $count; $i++) {
    echo "Merhaba, $name!" . PHP_EOL;
}''',
        "regex": r'''<?php

$text = "Ada 36, Linus 54";
preg_match_all('/([A-Za-z]+) (\d+)/', $text, $matches, PREG_SET_ORDER);
foreach ($matches as $match) {
    echo $match[1] . " " . (int) $match[2] . PHP_EOL;
}

echo preg_replace('/\d+/', '#', $text) . PHP_EOL;''',
        "datetime": r'''<?php

date_default_timezone_set("Europe/Istanbul");
$now = new DateTimeImmutable();
echo $now->format("d.m.Y H:i") . PHP_EOL;
echo $now->add(new DateInterval("P7D"))->format("Y-m-d") . PHP_EOL;

$age = (new DateTimeImmutable("2000-01-01"))->diff($now);
echo $age->y . " yil" . PHP_EOL;''',
        "random": r'''<?php

echo random_int(1, 6) . PHP_EOL;   // kriptografik olarak güvenli
$choices = ["tas", "kagit", "makas"];
echo $choices[array_rand($choices)] . PHP_EOL;
echo mt_rand(1, 100) . PHP_EOL;''',
        "unit_test": r'''<?php

// composer require --dev phpunit/phpunit
// vendor/bin/phpunit AddTest.php   (dosya adı sınıf adıyla aynı olmalı)
use PHPUnit\Framework\TestCase;

function add(int $a, int $b): int
{
    return $a + $b;
}

final class AddTest extends TestCase
{
    public function testAdd(): void
    {
        $this->assertSame(5, add(2, 3));
    }
}''',
        "input": r'''<?php

echo "Adin: ";
$name = trim((string) fgets(STDIN));
echo "Merhaba, " . ($name !== "" ? $name : "dunya") . "!" . PHP_EOL;''',
        "gui": r'''<?php
// PHP'nin arayüzü HTML'dir: php -S 127.0.0.1:8080 main.php ile çalıştırıp tarayıcıda aç.
$name = trim((string) ($_POST["name"] ?? ""));
?>
<!doctype html>
<html lang="tr">
<body>
  <form method="post">
    <input name="name" placeholder="Adin">
    <button type="submit">Selamla</button>
  </form>
  <?php if ($name !== ""): ?>
    <p>Merhaba, <?= htmlspecialchars($name) ?>!</p>
  <?php endif; ?>
</body>
</html>''',
        "game_loop": r'''<?php

$x = 0.0;
$speed = 40.0;
$last = hrtime(true);
for ($frame = 0; $frame < 60; $frame++) {
    $now = hrtime(true);
    $dt = ($now - $last) / 1e9;   // nanosaniye -> saniye
    $last = $now;
    $x += $speed * $dt;           // güncelle
    printf("x = %.2f\n", $x);     // çiz
    usleep(16667);                // ~60 kare/sn
}''',
        "3d": r'''<?php

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
$lines = [];
foreach ([0, 1] as $x) {
    foreach ([0, 1] as $y) {
        foreach ([0, 1] as $z) {
            $lines[] = "v $x $y $z";
        }
    }
}
$faces = [[1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2], [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4]];
foreach ($faces as $face) {
    $lines[] = "f " . implode(" ", $face);
}

file_put_contents("cube.obj", implode("\n", $lines) . "\n");
echo "cube.obj kaydedildi" . PHP_EOL;''',
    },
    keywords=(
        "abstract", "and", "array", "as", "break", "callable", "case", "catch", "class", "clone",
        "const", "continue", "declare", "default", "die", "do", "echo", "else", "elseif", "empty",
        "enddeclare", "endfor", "endforeach", "endif", "endswitch", "endwhile", "enum", "eval",
        "exit", "extends", "final", "finally", "fn", "for", "foreach", "function", "global", "goto",
        "if", "implements", "include", "include_once", "instanceof", "insteadof", "interface",
        "isset", "list", "match", "namespace", "new", "or", "print", "private", "protected",
        "public", "readonly", "require", "require_once", "return", "static", "switch", "throw",
        "trait", "try", "unset", "use", "var", "while", "xor", "yield", "__halt_compiler",
        "__CLASS__", "__DIR__", "__FILE__", "__FUNCTION__", "__LINE__", "__METHOD__",
        "__NAMESPACE__", "__TRAIT__", "true", "false", "null", "self", "parent",
    ),
    builtins=(
        "strlen", "str_replace", "substr", "strpos", "str_contains", "str_starts_with",
        "str_ends_with", "explode", "implode", "trim", "strtolower", "strtoupper", "ucfirst",
        "sprintf", "printf", "number_format", "str_repeat", "strrev", "mb_strlen", "mb_substr",
        "count", "array_map", "array_filter", "array_reduce", "array_keys", "array_values",
        "array_merge", "array_slice", "array_search", "in_array", "array_key_exists", "array_sum",
        "array_count_values", "array_push", "array_pop", "array_unique", "sort", "rsort", "usort",
        "ksort", "asort", "range", "is_numeric", "is_array", "is_string", "intval", "floatval",
        "intdiv", "round", "max", "min", "abs", "json_encode", "json_decode", "file_get_contents",
        "file_put_contents", "fopen", "fgets", "fwrite", "fclose", "var_dump", "print_r",
        "var_export", "preg_match", "preg_replace", "date", "time", "random_int",
        "htmlspecialchars", "header", "PDO", "Exception", "InvalidArgumentException",
        "RuntimeException", "TypeError", "DateTimeImmutable", "Closure", "PHP_EOL",
    ),
    signatures=(
        "<?php", "<?=", "$this->", "PHP_EOL", "public function ", " as $", "$_GET[", "$_POST[",
        "$_SERVER[", "require_once ", "declare(strict_types", "function __construct(",
    ),
)
