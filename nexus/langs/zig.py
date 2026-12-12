"""Zig dil paketi — Zig 0.13.0, yalnızca standart kütüphane, `zig run main.zig` ile çalışan örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="zig",
    name="Zig",
    aliases=("ziglang", "zig lang", "zig dili"),
    weak_aliases=("zig",),
    fence="zig",
    year=2016,
    creator="Andrew Kelley; bugün Zig Software Foundation destekliyor",
    paradigm="zorunlu (imperative) ve prosedürel sistem programlama; derleme zamanı "
             "metaprogramlama (`comptime`)",
    typing="statik, güçlü ve açık; tip çıkarımı, `comptime` ile jenerikler, hata birleşimi "
           "(`!T`) ve isteğe bağlı (`?T`) tipler",
    execution="yerel makine koduna önceden derlenir (çoğunlukla LLVM arka ucuyla); `zig run` "
              "derleyip hemen çalıştırır",
    memory="elle yönetim, çöp toplayıcı yok: bellek açıkça geçirilen `Allocator` nesneleriyle "
           "ayrılır, `defer`/`errdefer` ile bırakılır; Debug/ReleaseSafe modlarında taşma ve "
           "sınır denetimi yapılır",
    used_for="sistem programlama, gömülü sistemler, oyun motorları, yüksek başarımlı araçlar, "
             "C kod tabanlarıyla birlikte çalışma ve çapraz derleme",
    tooling="zig build (build.zig ile yapı sistemi), zig test (yerleşik testler), zig fmt "
            "(biçimlendirici), zig cc / zig c++ (C/C++ derleyicisi), ZLS (dil sunucusu)",
    ext=".zig",
    version="Zig 0.13.0",
    card=(
        "Zig, Andrew Kelley'nin 2016'da duyurduğu, C'nin yerini almayı hedefleyen genel amaçlı bir "
        "sistem programlama dilidir. Statik ve güçlü tiplidir; gizli denetim akışı, gizli bellek "
        "ayırma ve önişlemci yoktur, jenerikler ve metaprogramlama derleme zamanında çalışan "
        "`comptime` kodla yazılır. Çöp toplayıcı yoktur: bellek açıkça parametre olarak geçirilen "
        "`Allocator` nesneleriyle ayrılır ve `defer`/`errdefer` ile bırakılır. Hatalar istisna "
        "değil `!T` hata birleşimi değerleridir ve `try`/`catch` ile ele alınır; null yerine "
        "`?T` isteğe bağlı tipler kullanılır. Eşzamanlılık için `std.Thread` vardır; eski "
        "async/await desteği 0.11'de yeni (Zig ile yazılmış) derleyiciye geçişte devre dışı kaldı "
        "ve yeniden tasarlanıyor. Derleyici aynı zamanda "
        "çapraz derleme yapabilen bir C/C++ derleyicisidir (`zig cc`) ve yapı betiği `build.zig` "
        "de Zig ile yazılır. Dil henüz 1.0 değildir: örnekler Zig 0.13 içindir, 0.15 ve sonrası "
        "sürümlerde standart kütüphanenin G/Ç API'si köklü biçimde değişti."
    ),
    pitfalls=(
        "`std.debug.print` stdout'a değil stderr'e yazar; program çıktısı için Zig 0.13'te "
        "`std.io.getStdOut().writer()` kullan (0.15+ sürümlerde `std.fs.File.stdout().writer(&buf)` "
        "ve `flush()` gerekir).",
        "İşaretli tam sayılarda `%` işleci derleme hatası verir: `i64` için `@mod(i, 3)` ya da "
        "`@rem(i, 3)` yaz, `i % 3` yalnızca işaretsiz tiplerde çalışır.",
        "Kullanılmayan yerel değişken ve hiç değiştirilmeyen `var` derleme hatasıdır: `var x: u32 = 5;` "
        "değişmiyorsa `const` olmalı, bilerek yok saymak için `_ = x;` yazılır.",
        "`std.fmt.parseInt(i32, \"abc\", 10)` istisna fırlatmaz, `error.InvalidCharacter` döndürür; "
        "sonuç `try` ya da `catch` ile ele alınmadan kullanılamaz.",
        "`std.StringHashMap` sırasızdır ve anahtar dizgilerini kopyalamaz: geçici bir tampondan gelen "
        "anahtarı `allocator.dupe(u8, key)` ile kopyala, sıralı çıktı için anahtarları `std.mem.sort` "
        "ile sırala.",
    ),
    filename="main.zig",
    run_cmd="zig run main.zig",
    toolchain="Zig 0.13 (ziglang.org)",
    comment="//",
    index_base=0,
    snippets={
        "hello": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    try stdout.print("Merhaba, nexus!\n", .{});
}''',
        "fibonacci": r'''const std = @import("std");

// İlk n Fibonacci sayısını dizi olarak döndürür.
fn fibonacci(comptime n: usize) [n]u64 {
    var seq: [n]u64 = undefined;
    var a: u64 = 0;
    var b: u64 = 1;
    for (&seq) |*slot| {
        slot.* = a;
        const next = a + b;
        a = b;
        b = next;
    }
    return seq;
}

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const seq = fibonacci(10);
    for (seq, 0..) |value, i| {
        if (i > 0) try stdout.writeAll(" ");
        try stdout.print("{d}", .{value});
    }
    try stdout.writeAll("\n");
}''',
        "factorial": r'''const std = @import("std");

fn factorial(n: u64) u64 {
    var result: u64 = 1;
    var i: u64 = 2;
    while (i <= n) : (i += 1) {
        result *= i;
    }
    return result;
}

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    try stdout.print("10! = {d}\n", .{factorial(10)});
}''',
        "primes": r'''const std = @import("std");

fn isPrime(n: usize) bool {
    if (n < 2) return false;
    var i: usize = 2;
    while (i * i <= n) : (i += 1) {
        if (n % i == 0) return false;
    }
    return true;
}

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var first = true;
    for (2..31) |n| {
        if (!isPrime(n)) continue;
        if (!first) try stdout.writeAll(" ");
        try stdout.print("{d}", .{n});
        first = false;
    }
    try stdout.writeAll("\n");
}''',
        "fizzbuzz": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    for (1..16) |i| {
        if (i % 15 == 0) {
            try stdout.writeAll("FizzBuzz\n");
        } else if (i % 3 == 0) {
            try stdout.writeAll("Fizz\n");
        } else if (i % 5 == 0) {
            try stdout.writeAll("Buzz\n");
        } else {
            try stdout.print("{d}\n", .{i});
        }
    }
}''',
        "reverse": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var buf = "nexus".*; // değiştirilebilir kopya
    const text: []u8 = &buf;
    std.mem.reverse(u8, text);
    try stdout.print("{s}\n", .{text});
}''',
        "sort": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var numbers = [_]i32{ 5, 3, 8, 1, 9, 2 };
    std.mem.sort(i32, &numbers, {}, std.sort.asc(i32));
    for (numbers, 0..) |n, i| {
        if (i > 0) try stdout.writeAll(" ");
        try stdout.print("{d}", .{n});
    }
    try stdout.writeAll("\n");
}''',
        "wordcount": r'''const std = @import("std");

fn lessThan(_: void, a: []const u8, b: []const u8) bool {
    return std.mem.lessThan(u8, a, b);
}

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();
    const allocator = gpa.allocator();

    var counts = std.StringHashMap(u32).init(allocator);
    defer counts.deinit();

    var it = std.mem.tokenizeScalar(u8, "elma armut elma kiraz armut elma", ' ');
    while (it.next()) |word| {
        const entry = try counts.getOrPut(word);
        if (!entry.found_existing) entry.value_ptr.* = 0;
        entry.value_ptr.* += 1;
    }

    // HashMap sırasızdır: anahtarları toplayıp alfabetik sırala.
    var words = std.ArrayList([]const u8).init(allocator);
    defer words.deinit();
    var keys = counts.keyIterator();
    while (keys.next()) |key| try words.append(key.*);
    std.mem.sort([]const u8, words.items, {}, lessThan);

    for (words.items) |word| {
        try stdout.print("{s}: {d}\n", .{ word, counts.get(word).? });
    }
}''',
        "class": r'''const std = @import("std");

const Player = struct {
    name: []const u8,
    score: u32,

    // Metni çağıranın verdiği tampona yazar.
    pub fn describe(self: Player, buf: []u8) ![]u8 {
        return std.fmt.bufPrint(buf, "{s}: {d} puan", .{ self.name, self.score });
    }
};

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const player = Player{ .name = "Ada", .score = 36 };
    var buf: [64]u8 = undefined;
    const text = try player.describe(&buf);
    try stdout.print("{s}\n", .{text});
}''',
        "file": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const cwd = std.fs.cwd();

    {
        const file = try cwd.createFile("nexus_demo.txt", .{});
        defer file.close();
        try file.writeAll("nexus\n");
    }

    var buf: [64]u8 = undefined;
    const content = try cwd.readFile("nexus_demo.txt", &buf);
    try stdout.print("{s}\n", .{std.mem.trimRight(u8, content, "\r\n")});
}''',
        "error": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const number = std.fmt.parseInt(i32, "abc", 10) catch |err| switch (err) {
        // "abc" için error.InvalidCharacter döner
        error.InvalidCharacter, error.Overflow => {
            try stdout.writeAll("Hata bulundu\n");
            return;
        },
    };
    try stdout.print("Sayi: {d}\n", .{number});
}''',
        "gcd": r'''const std = @import("std");

fn gcd(a: u32, b: u32) u32 {
    var x = a;
    var y = b;
    while (y != 0) {
        const t = x % y;
        x = y;
        y = t;
    }
    return x;
}

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    try stdout.print("gcd(48, 18) = {d}\n", .{gcd(48, 18)});
}''',
        "binsearch": r'''const std = @import("std");

fn binarySearch(items: []const i32, target: i32) ?usize {
    // Yarı açık aralık [low, high): usize alttan taşmaz.
    var low: usize = 0;
    var high: usize = items.len;
    while (low < high) {
        const mid = low + (high - low) / 2;
        if (items[mid] == target) return mid;
        if (items[mid] < target) {
            low = mid + 1;
        } else {
            high = mid;
        }
    }
    return null;
}

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const items = [_]i32{ 1, 3, 5, 7, 9, 11 };
    if (binarySearch(&items, 7)) |index| {
        try stdout.print("Bulundu: indeks {d}\n", .{index});
    } else {
        try stdout.writeAll("Bulunamadi\n");
    }
}''',
        "palindrome": r'''const std = @import("std");

fn isPalindrome(text: []const u8) bool {
    for (0..text.len / 2) |i| {
        if (text[i] != text[text.len - 1 - i]) return false;
    }
    return true;
}

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const word = "kayak";
    if (isPalindrome(word)) {
        try stdout.print("{s} bir palindrom\n", .{word});
    } else {
        try stdout.print("{s} palindrom degil\n", .{word});
    }
}''',
    },
    notes={
        "hello": "Zig 0.13'te stdout `std.io.getStdOut().writer()` ile alınır; 0.15 ve sonrası "
                 "sürümlerde G/Ç API'si değişti (`std.fs.File.stdout().writer(&buf)` + `flush()`), "
                 "`std.debug.print` ise stdout'a değil stderr'e yazar.",
        "sort": "`std.mem.sort` kararlı bir sıralamadır; `std.sort.asc(i32)` küçükten büyüğe "
                "karşılaştırma fonksiyonunu üretir.",
        "wordcount": "`StringHashMap` sırasızdır; alfabetik çıktı için anahtarlar bir `ArrayList`'e "
                     "toplanıp `std.mem.sort` ile sıralandı.",
        "error": "Zig'de istisna yoktur: `std.fmt.parseInt` bir hata birleşimi döndürür "
                 "(`\"abc\"` için `error.InvalidCharacter`) ve `catch` ile ele alınır.",
    },
    range_print=r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var i: i64 = @A@;
    while (i <= @B@) : (i += 1) {
        try stdout.print("{d}\n", .{i});
    }
}''',
    range_sum=r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var total: i64 = 0;
    var i: i64 = @A@;
    while (i <= @B@) : (i += 1) {
        total += i;
    }
    try stdout.print("{d}\n", .{total});
}''',
    loop_print=r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var i: i64 = @A@;
    while (i <= @B@) : (i += 1) {
        if (@COND@) {
            try stdout.print("{d}\n", .{i});
        }
    }
}''',
    loop_sum=r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var total: i64 = 0;
    var i: i64 = @A@;
    while (i <= @B@) : (i += 1) {
        if (@COND@) {
            total += i;
        }
    }
    try stdout.print("{d}\n", .{total});
}''',
    cond_mod="@mod(i, @K@) == 0",
    cond_notmod="@mod(i, @K@) != 0",
    cond_and="@X@ and @Y@",
    syntax={
        "yorum": r'''// tek satırlık yorum (Zig'de çok satırlı yorum yoktur)
/// belge yorumu: hemen ardından gelen bildirimi açıklar
//! dosya (modül) düzeyinde belge yorumu''',
        "degisken": r'''var count: u32 = 0; // değişebilir; tam sayı değişkeninde tip yazılmalı
count += 1;
const name = "Ada"; // değişmeyecekse const (değişmeyen var derleme hatasıdır)
var ratio: f64 = 0.75;''',
        "sabit": r'''const max_size = 100; // derleme zamanında bilinen sabit
const pi: f64 = 3.14159;
const greeting: []const u8 = "Merhaba";''',
        "fonksiyon": r'''fn add(a: i32, b: i32) i32 {
    return a + b;
}

pub fn divide(a: f64, b: f64) !f64 { // pub: dışa açık, !: hata dönebilir
    if (b == 0) return error.DivisionByZero;
    return a / b;
}''',
        "kosul": r'''if (x > 0) {
    try stdout.writeAll("pozitif\n");
} else {
    try stdout.writeAll("pozitif degil\n");
}
const kind = if (x == 0) "sifir" else "sifir degil"; // if bir ifadedir''',
        "dongu_for": r'''for (0..5) |i| { // 0, 1, 2, 3, 4 (i: usize)
    try stdout.print("{d}\n", .{i});
}
for (items, 0..) |item, index| {
    try stdout.print("{d}: {d}\n", .{ index, item });
}''',
        "dongu_while": r'''var i: u32 = 0;
while (i < 10) : (i += 1) { // ':' kısmı her turun sonunda çalışır
    if (i == 5) continue;
    try stdout.print("{d}\n", .{i});
}''',
        "liste": r'''const fixed = [_]i32{ 1, 2, 3 }; // sabit boyutlu dizi, fixed.len == 3
var list = std.ArrayList(i32).init(allocator); // dinamik dizi
defer list.deinit();
try list.append(4);
const first = list.items[0];''',
        "sozluk": r'''var ages = std.StringHashMap(u32).init(allocator);
defer ages.deinit();
try ages.put("Ada", 36);
if (ages.get("Ada")) |age| try stdout.print("{d}\n", .{age});
var it = ages.iterator(); // gezinme sırası garanti değildir
while (it.next()) |e| try stdout.print("{s} {d}\n", .{ e.key_ptr.*, e.value_ptr.* });''',
        "metin": r'''const name = "nexus";
const msg = try std.fmt.allocPrint(allocator, "Merhaba, {s}!", .{name});
defer allocator.free(msg);
const same = std.mem.eql(u8, name, "nexus"); // metinler == ile karşılaştırılmaz
const pos = std.mem.indexOf(u8, msg, "nexus"); // ?usize
try stdout.print("{s} ({d} bayt)\n", .{ msg, msg.len });''',
        "sinif": r'''const Point = struct {
    x: f64,
    y: f64,
    pub fn length(self: Point) f64 {
        return @sqrt(self.x * self.x + self.y * self.y);
    }
};
const p = Point{ .x = 3, .y = 4 }; // p.length() == 5''',
        "hata": r'''fn parse(text: []const u8) !i32 {
    return try std.fmt.parseInt(i32, text, 10); // try: hatayı yukarı iletir
}
const n = parse("abc") catch |err| blk: {
    try stdout.print("Hata: {s}\n", .{@errorName(err)});
    break :blk 0;
};''',
        "import": r'''const std = @import("std");
const mem = std.mem;
const utils = @import("utils.zig"); // aynı klasördeki dosya''',
        "giris": r'''const stdin = std.io.getStdIn().reader();
var buf: [256]u8 = undefined;
const line = (try stdin.readUntilDelimiterOrEof(&buf, '\n')) orelse "";
const name = std.mem.trim(u8, line, " \r"); // Windows satır sonu \r\n''',
        "lambda": r'''// Zig'de lambda/closure yoktur; isimsiz struct içindeki fonksiyon kullanılır
const square = struct {
    fn call(x: i32) i32 {
        return x * x;
    }
}.call;
const result = square(4); // 16''',
    },
    extras={
        "http_get": r'''const std = @import("std");

pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();
    const allocator = gpa.allocator();

    var client = std.http.Client{ .allocator = allocator };
    defer client.deinit();

    var body = std.ArrayList(u8).init(allocator);
    defer body.deinit();

    const result = try client.fetch(.{
        .location = .{ .url = "https://example.com" },
        .response_storage = .{ .dynamic = &body },
    });

    const stdout = std.io.getStdOut().writer();
    try stdout.print("{d} {d}\n", .{ @intFromEnum(result.status), body.items.len });
}''',
        "json": r'''const std = @import("std");

const Config = struct {
    name: []const u8,
    langs: u32,
};

pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();
    const allocator = gpa.allocator();
    const stdout = std.io.getStdOut().writer();

    const data = Config{ .name = "nexus", .langs = 35 };
    try std.json.stringify(data, .{ .whitespace = .indent_2 }, stdout);
    try stdout.writeAll("\n");

    const text = "{\"name\": \"nexus\", \"langs\": 35}";
    const parsed = try std.json.parseFromSlice(Config, allocator, text, .{});
    defer parsed.deinit();
    try stdout.print("{d}\n", .{parsed.value.langs});
}''',
        "web_server": r'''const std = @import("std");

pub fn main() !void {
    const address = try std.net.Address.parseIp("127.0.0.1", 8080);
    var server = try address.listen(.{ .reuse_address = true });
    defer server.deinit();

    var read_buffer: [4096]u8 = undefined;
    while (true) {
        const connection = try server.accept();
        defer connection.stream.close();

        var http_server = std.http.Server.init(connection, &read_buffer);
        var request = try http_server.receiveHead();
        try request.respond("Merhaba, nexus!", .{
            .extra_headers = &.{
                .{ .name = "content-type", .value = "text/plain; charset=utf-8" },
            },
        });
    }
}''',
        "cli_args": r'''const std = @import("std");

pub fn main() !void {
    var gpa = std.heap.GeneralPurposeAllocator(.{}){};
    defer _ = gpa.deinit();
    const allocator = gpa.allocator();

    const args = try std.process.argsAlloc(allocator);
    defer std.process.argsFree(allocator, args);

    const stdout = std.io.getStdOut().writer();
    const name = if (args.len > 1) args[1] else "dunya";
    try stdout.print("Merhaba, {s}!\n", .{name});
}''',
        "datetime": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const now: u64 = @intCast(std.time.timestamp());
    const epoch_seconds = std.time.epoch.EpochSeconds{ .secs = now };
    const year_day = epoch_seconds.getEpochDay().calculateYearDay();
    const month_day = year_day.calculateMonthDay();
    const day_seconds = epoch_seconds.getDaySeconds();
    // std'de saat dilimi yoktur: UTC yazılır.
    try stdout.print("{d:0>2}.{d:0>2}.{d} {d:0>2}:{d:0>2} UTC\n", .{
        month_day.day_index + 1,
        month_day.month.numeric(),
        year_day.year,
        day_seconds.getHoursIntoDay(),
        day_seconds.getMinutesIntoHour(),
    });
}''',
        "random": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var prng = std.Random.DefaultPrng.init(std.crypto.random.int(u64));
    const random = prng.random();

    try stdout.print("{d}\n", .{random.intRangeAtMost(u8, 1, 6)});
    const choices = [_][]const u8{ "tas", "kagit", "makas" };
    try stdout.print("{s}\n", .{choices[random.uintLessThan(usize, choices.len)]});
}''',
        "unit_test": r'''const std = @import("std");

fn add(a: i32, b: i32) i32 {
    return a + b;
}

// Çalıştırma: zig test main.zig
test "add iki sayiyi toplar" {
    try std.testing.expectEqual(@as(i32, 5), add(2, 3));
}''',
        "input": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    const stdin = std.io.getStdIn().reader();

    try stdout.writeAll("Adin: ");
    var buf: [256]u8 = undefined;
    const line = (try stdin.readUntilDelimiterOrEof(&buf, '\n')) orelse return;
    const name = std.mem.trim(u8, line, " \r");
    try stdout.print("Merhaba, {s}!\n", .{name});
}''',
        "thread": r'''const std = @import("std");

fn work(id: usize, results: []u64) void {
    results[id] = id * id; // her iş parçacığı kendi hücresine yazar
}

pub fn main() !void {
    var results = [_]u64{0} ** 4;
    const slots: []u64 = &results;
    var threads: [4]std.Thread = undefined;
    for (&threads, 0..) |*t, id| {
        t.* = try std.Thread.spawn(.{}, work, .{ id, slots });
    }
    for (threads) |t| t.join();

    const stdout = std.io.getStdOut().writer();
    try stdout.print("{any}\n", .{results});
}''',
        "game_loop": r'''const std = @import("std");

pub fn main() !void {
    const stdout = std.io.getStdOut().writer();
    var timer = try std.time.Timer.start();
    var x: f64 = 0;
    const speed: f64 = 40;

    for (0..60) |_| {
        const dt = @as(f64, @floatFromInt(timer.lap())) / std.time.ns_per_s;
        x += speed * dt; // güncelle
        try stdout.print("x = {d:.2}\n", .{x}); // çiz
        std.time.sleep(std.time.ns_per_s / 60); // kare hızını sabitle
    }
}''',
        "3d": r'''const std = @import("std");

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
pub fn main() !void {
    const file = try std.fs.cwd().createFile("cube.obj", .{});
    defer file.close();
    const out = file.writer();

    for (0..2) |x| {
        for (0..2) |y| {
            for (0..2) |z| {
                try out.print("v {d} {d} {d}\n", .{ x, y, z });
            }
        }
    }
    const faces = [_][4]u8{
        .{ 1, 2, 4, 3 }, .{ 5, 7, 8, 6 }, .{ 1, 5, 6, 2 },
        .{ 3, 4, 8, 7 }, .{ 1, 3, 7, 5 }, .{ 2, 6, 8, 4 },
    };
    for (faces) |f| {
        try out.print("f {d} {d} {d} {d}\n", .{ f[0], f[1], f[2], f[3] });
    }
    try std.io.getStdOut().writer().writeAll("cube.obj kaydedildi\n");
}''',
    },
    keywords=(
        "addrspace", "align", "allowzero", "and", "anyframe", "anytype", "asm", "async", "await",
        "break", "callconv", "catch", "comptime", "const", "continue", "defer", "else", "enum",
        "errdefer", "error", "export", "extern", "fn", "for", "if", "inline", "linksection",
        "noalias", "noinline", "nosuspend", "opaque", "or", "orelse", "packed", "pub", "resume",
        "return", "struct", "suspend", "switch", "test", "threadlocal", "try", "union",
        "unreachable", "usingnamespace", "var", "volatile", "while",
    ),
    builtins=(
        "std", "print", "writer", "reader", "getStdOut", "getStdIn", "writeAll", "Allocator",
        "allocator", "ArrayList", "StringHashMap", "AutoHashMap", "ArrayHashMap",
        "GeneralPurposeAllocator", "ArenaAllocator", "page_allocator", "mem", "fmt", "fs", "io",
        "heap", "debug", "testing", "process", "time", "json", "math", "ascii", "Thread",
        "parseInt", "parseFloat", "bufPrint", "allocPrint", "eql", "indexOf", "tokenizeScalar",
        "splitScalar", "trim", "sort", "cwd", "createFile", "openFile", "readFile", "expect",
        "expectEqual", "deinit", "append", "items", "intCast", "floatFromInt", "intFromFloat",
        "TypeOf", "sizeOf", "errorName", "embedFile", "compileError", "panic", "u8", "u16",
        "u32", "u64", "i32", "i64", "usize", "isize", "f32", "f64", "bool", "void", "noreturn",
        "anyerror", "comptime_int", "type", "anyopaque",
    ),
    signatures=(
        "@import(\"std\")", "pub fn main() !void", "[]const u8", " orelse ", "errdefer ",
        "comptime ", "std.debug.print(", "std.heap.", "@intCast(", ", .{", "try stdout.print(",
        "std.mem.",
    ),
)
