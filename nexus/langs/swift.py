"""Swift dil paketi — Swift 5.5+, üst düzey kod (main.swift), Linux ve macOS'ta çalışan örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="swift",
    name="Swift",
    aliases=("swift", "swift lang"),
    weak_aliases=(),
    fence="swift",
    year=2014,
    creator="Chris Lattner (Apple); 2015'ten beri açık kaynak, bugün Apple ve swift.org topluluğu geliştiriyor",
    paradigm="çok paradigmalı: protokol yönelimli, nesne yönelimli, fonksiyonel, prosedürel",
    typing="statik ve güçlü; tip çıkarımı, generic'ler ve protokoller; null yerine `Optional` (`T?`)",
    execution="derlenir: swiftc, LLVM üzerinden yerel makine koduna çevirir; `swift main.swift` ile "
              "betik gibi de çalıştırılabilir",
    memory="ARC (otomatik referans sayımı), izleyen çöp toplayıcı yok; `class` örnekleri referans "
           "sayılır, `struct`/`enum` değer tipidir; referans döngüleri `weak`/`unowned` ile kırılır",
    used_for="iOS, iPadOS, macOS, watchOS, tvOS ve visionOS uygulamaları; sunucu tarafı (Vapor), "
             "komut satırı araçları, Linux ve Windows'ta genel amaçlı programlama",
    tooling="Xcode (IDE), Swift Package Manager (`swift build`, `swift test`), XCTest ve Swift Testing "
            "(test), swift-format (biçim), SourceKit-LSP (editör desteği)",
    ext=".swift",
    version="Swift 5.5+",
    card=(
        "Swift, Chris Lattner'ın başlattığı, Apple'ın 2014'te tanıttığı ve 2015'ten beri açık kaynak "
        "olarak geliştirilen, LLVM ile yerel koda derlenen genel amaçlı bir dildir. Statik ve güçlü "
        "tiplidir: tip çıkarımı, generic'ler, protokoller ve ilişkili değer taşıyan `enum`'lar sunar; "
        "null yerine `Optional` (`String?`) vardır ve derleyici değeri açmadan kullanmaya izin vermez. "
        "Bellek ARC (otomatik referans sayımı) ile yönetilir: `class` örnekleri referans sayılır, "
        "`struct` ve `enum` değer tipidir, standart koleksiyonlar copy-on-write ile kopyalanır. "
        "Swift 5.5 ile `async/await`, yapılandırılmış eşzamanlılık (`Task`, `TaskGroup`) ve `actor`'lar "
        "geldi; Swift 6 dil kipi veri yarışlarını derleme anında denetler. Apple platformlarında "
        "SwiftUI ve UIKit ile uygulama geliştirmenin ana dilidir; Linux ve Windows'ta da çalışır, "
        "sunucu tarafında Vapor gibi çatılarla kullanılır ve paketler Swift Package Manager ile yönetilir."
    ),
    pitfalls=(
        "`Dictionary` ve `Set` sırasızdır, gezinme sırası çalıştırmadan çalıştırmaya değişebilir; "
        "sıralı çıktı için `counts.sorted(by: { $0.key < $1.key })` ya da `counts.keys.sorted()` kullan.",
        "`Int(\"abc\")` hata fırlatmaz, `nil` döndürür; `Int(text)!` ile zorla açmak çalışma anında "
        "çökme verir, `if let`, `guard let` ya da `??` kullan.",
        "`String` tam sayıyla indekslenemez: `s[0]` derlenmez; `s.first`, "
        "`s[s.index(s.startIndex, offsetBy: 2)]` ya da `Array(s)` kullan (`s.count` de O(n)'dir).",
        "`struct` değer, `class` referans tipidir: `var b = a; b.score = 0` satırı `a` bir struct ise "
        "`a`'yı değiştirmez, class ise değiştirir.",
        "Closure içinde `self`'i güçlü yakalamak referans döngüsü ve bellek sızıntısı yaratır; "
        "`{ [weak self] in self?.update() }` biçimini kullan.",
    ),
    filename="main.swift",
    run_cmd="swiftc main.swift -o main && ./main",
    toolchain="Swift araç zinciri: swiftc (swift.org; macOS'ta Xcode ile gelir, Linux ve Windows için resmi paketler var)",
    comment="//",
    index_base=0,
    snippets={
        "hello": r'''print("Merhaba, nexus!")''',
        "fibonacci": r'''// İlk n Fibonacci sayısını döndürür.
func fibonacci(_ n: Int) -> [Int] {
    var seq: [Int] = []
    var (a, b) = (0, 1)
    for _ in 0..<n {
        seq.append(a)
        (a, b) = (b, a + b)
    }
    return seq
}

print(fibonacci(10).map { String($0) }.joined(separator: " "))''',
        "factorial": r'''func factorial(_ n: Int) -> Int {
    guard n > 1 else { return 1 }
    return (2...n).reduce(1, *)
}

print("10! = \(factorial(10))")''',
        "primes": r'''func isPrime(_ n: Int) -> Bool {
    if n < 2 {
        return false
    }
    var i = 2
    while i * i <= n {
        if n % i == 0 {
            return false
        }
        i += 1
    }
    return true
}

let primes = (2...30).filter(isPrime)
print(primes.map { String($0) }.joined(separator: " "))''',
        "fizzbuzz": r'''for i in 1...15 {
    switch (i % 3, i % 5) {
    case (0, 0):
        print("FizzBuzz")
    case (0, _):
        print("Fizz")
    case (_, 0):
        print("Buzz")
    default:
        print(i)
    }
}''',
        "reverse": r'''let text = "nexus"
print(String(text.reversed()))''',
        "sort": r'''var numbers = [5, 3, 8, 1, 9, 2]
numbers.sort()
print(numbers.map { String($0) }.joined(separator: " "))''',
        "wordcount": r'''let text = "elma armut elma kiraz armut elma"
var counts: [String: Int] = [:]
for word in text.split(separator: " ") {
    counts[String(word), default: 0] += 1
}

// Dictionary sırasızdır: anahtara göre sıralayıp yaz.
for (word, count) in counts.sorted(by: { $0.key < $1.key }) {
    print("\(word): \(count)")
}''',
        "class": r'''final class Player {
    let name: String
    var score: Int

    init(name: String, score: Int) {
        self.name = name
        self.score = score
    }

    func describe() -> String {
        return "\(name): \(score) puan"
    }
}

let player = Player(name: "Ada", score: 36)
print(player.describe())''',
        "file": r'''import Foundation

let path = "nexus_demo.txt"
do {
    let text = "nexus\n"
    try text.write(toFile: path, atomically: true, encoding: .utf8)
    let content = try String(contentsOfFile: path, encoding: .utf8)
    print(content.trimmingCharacters(in: .whitespacesAndNewlines))
} catch {
    print("Dosya hatasi: \(error)")
}''',
        "error": r'''enum ParseError: Error {
    case notANumber(String)
}

// Int("abc") hata fırlatmaz, nil döndürür; burada nil'i hataya çeviriyoruz.
func parseNumber(_ text: String) throws -> Int {
    guard let value = Int(text) else {
        throw ParseError.notANumber(text)
    }
    return value
}

do {
    let number = try parseNumber("abc")
    print(number)
} catch {
    print("Hata bulundu")
}''',
        "gcd": r'''func gcd(_ a: Int, _ b: Int) -> Int {
    var x = a
    var y = b
    while y != 0 {
        (x, y) = (y, x % y)
    }
    return x
}

print("gcd(48, 18) = \(gcd(48, 18))")''',
        "binsearch": r'''func binarySearch(_ items: [Int], _ target: Int) -> Int? {
    var low = 0
    var high = items.count - 1
    while low <= high {
        let mid = low + (high - low) / 2
        if items[mid] == target {
            return mid
        } else if items[mid] < target {
            low = mid + 1
        } else {
            high = mid - 1
        }
    }
    return nil
}

if let index = binarySearch([1, 3, 5, 7, 9, 11], 7) {
    print("Bulundu: indeks \(index)")
} else {
    print("Bulunamadi")
}''',
        "palindrome": r'''func isPalindrome(_ text: String) -> Bool {
    return text == String(text.reversed())
}

let word = "kayak"
if isPalindrome(word) {
    print("\(word) bir palindrom")
} else {
    print("\(word) palindrom degil")
}''',
    },
    notes={
        "class": "Değer semantiği istenen yerde `struct` tercih edilir; struct'lar üye bazlı (memberwise) "
                 "`init`'i kendiliğinden alır.",
        "wordcount": "`Dictionary` sırasızdır; alfabetik çıktı için girdiler anahtara göre sıralandı.",
        "file": "Dosya işlemleri `Foundation` ister; okuma ve yazma hata fırlatabildiği için `try` ile "
                "`do/catch` içinde yapılır.",
        "error": "Swift'te `try` yalnızca `throws` işaretli çağrılarda kullanılır; `Int(\"abc\")` ise "
                 "hata yerine `nil` döndürür.",
    },
    range_print=r'''for i in stride(from: @A@, through: @B@, by: 1) {
    print(i)
}''',
    range_sum=r'''let total = stride(from: @A@, through: @B@, by: 1).reduce(0, +)
print(total)''',
    loop_print=r'''for i in stride(from: @A@, through: @B@, by: 1) where @COND@ {
    print(i)
}''',
    loop_sum=r'''var total = 0
for i in stride(from: @A@, through: @B@, by: 1) where @COND@ {
    total += i
}
print(total)''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''// tek satırlık yorum
/* çok satırlı
   yorum */
/// Belge yorumu (Xcode Quick Help'te görünür)''',
        "degisken": r'''var name = "Ada"      // var: değiştirilebilir
var age: Int = 36     // tip açıkça yazılabilir
age += 1
let ratio = 0.75      // let: değişmez; tip çıkarımı: Double''',
        "sabit": r'''let maxSize = 100     // let bir kez atanır, sonra değiştirilemez
enum Config {
    static let timeout = 30.0   // tip içinde paylaşılan sabit
}''',
        "fonksiyon": r'''func add(_ a: Int, _ b: Int = 0) -> Int {
    return a + b
}
func greet(name: String) -> String { "Merhaba, \(name)!" }  // tek ifade: return gerekmez
print(add(2, 3), greet(name: "Ada"))''',
        "kosul": r'''if x > 0 {
    print("pozitif")
} else if x == 0 {
    print("sifir")
}
guard let value = Int(text) else { return }  // erken çıkış''',
        "dongu_for": r'''for i in 0..<5 { print(i) }        // 0..<5 üst sınır hariç, 0...5 dahil
for item in items { print(item) }
for (index, item) in items.enumerated() { print(index, item) }
for i in stride(from: 10, to: 0, by: -2) { print(i) }  // 10 8 6 4 2''',
        "dongu_while": r'''while n > 0 {
    n -= 1
}
repeat { n += 1 } while n < 5   // en az bir kez çalışır (do-while)''',
        "liste": r'''var items = [1, 2, 3]
items.append(4)
let first = items[0]               // sınır dışı indeks programı durdurur
let squares = items.map { $0 * $0 }
print(items.count, items.first ?? 0)''',
        "sozluk": r'''var ages = ["Ada": 36]
ages["Linus"] = 54
print(ages["Ada"] ?? 0)               // okuma Optional döner
for (name, age) in ages.sorted(by: { $0.key < $1.key }) {
    print(name, age)                  // Dictionary sırasızdır
}''',
        "metin": r'''import Foundation                     // replacingOccurrences için
let name = "nexus"
print("Merhaba, \(name)!")            // interpolasyon
print(name.uppercased(), name.count, name.hasPrefix("ne"))
print(name.replacingOccurrences(of: "x", with: "ks"))
let parts = "a,b,c".split(separator: ",")''',
        "sinif": r'''struct Point {               // değer tipi: kopyalanarak aktarılır
    var x: Double
    var y: Double
}
let p = Point(x: 1, y: 2)    // memberwise init kendiliğinden gelir
final class Node { var next: Node? }  // referans tipi, ARC ile yönetilir''',
        "hata": r'''enum AppError: Error { case invalid(String) }
do {
    let value = try parse(text)       // throws fonksiyonlar `try` ister
    print(value)
} catch {
    print("Hata: \(error)")
}''',
        "import": r'''import Foundation             // dosya, tarih, JSON, URL
#if canImport(FoundationNetworking)
import FoundationNetworking   // Linux'ta URLSession burada
#endif''',
        "giris": r'''print("Adin: ", terminator: "")
let name = readLine() ?? ""   // girdi biterse (EOF) nil döner''',
        "lambda": r'''let square = { (x: Int) -> Int in x * x }
print(square(4))
let doubled = [1, 2, 3].map { $0 * 2 }      // $0: kısa argüman adı
let names = ["Linus", "Ada"].sorted { $0 < $1 }''',
    },
    extras={
        "http_get": r'''import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking   // Linux'ta URLSession bu modülde
#endif

let url = URL(string: "https://example.com")!
let semaphore = DispatchSemaphore(value: 0)

let task = URLSession.shared.dataTask(with: url) { data, response, error in
    if let error = error {
        print("Hata: \(error)")
    } else if let http = response as? HTTPURLResponse, let data = data {
        print(http.statusCode, data.count)
    }
    semaphore.signal()
}
task.resume()
semaphore.wait()   // betik, yanıt gelene kadar beklesin''',
        "json": r'''import Foundation

struct Config: Codable {
    let name: String
    let langs: Int
}

let encoder = JSONEncoder()
encoder.outputFormatting = [.prettyPrinted, .sortedKeys]

do {
    let data = try encoder.encode(Config(name: "nexus", langs: 35))
    print(String(decoding: data, as: UTF8.self))

    let parsed = try JSONDecoder().decode(Config.self, from: data)
    print(parsed.langs)
} catch {
    print("JSON hatasi: \(error)")
}''',
        "async": r'''// Swift 5.7+: main.swift içinde üst düzey `await` kullanılabilir.
func fetch(_ name: String, delayMs: UInt64) async -> String {
    try? await Task.sleep(nanoseconds: delayMs * 1_000_000)
    return "\(name) bitti"
}

func run() async {
    async let a = fetch("a", delayMs: 200)
    async let b = fetch("b", delayMs: 100)
    let results = await [a, b]   // ikisi aynı anda çalışır
    print(results)
}

await run()''',
        "web_server": r'''// Standart kütüphanede HTTP sunucusu yoktur; yaygın seçim Vapor 4'tür.
// Package.swift: .package(url: "https://github.com/vapor/vapor.git", from: "4.0.0")
import Vapor

let env = try Environment.detect()
let app = Application(env)
defer { app.shutdown() }

app.http.server.configuration.hostname = "127.0.0.1"
app.http.server.configuration.port = 8080

app.get("hello") { req -> String in
    return "Merhaba, nexus!"
}

try app.run()''',
        "db": r'''// Apple platformlarında SQLite3 modülü hazır gelir; Linux'ta libsqlite3-dev ve
// SPM'de bir sistem kütüphanesi hedefi (module map) gerekir.
import SQLite3

var db: OpaquePointer?
guard sqlite3_open(":memory:", &db) == SQLITE_OK else { fatalError("veritabani acilamadi") }
defer { sqlite3_close(db) }

sqlite3_exec(db, "CREATE TABLE players (name TEXT, score INTEGER)", nil, nil, nil)
sqlite3_exec(db, "INSERT INTO players VALUES ('Ada', 36)", nil, nil, nil)

var stmt: OpaquePointer?
sqlite3_prepare_v2(db, "SELECT name, score FROM players", -1, &stmt, nil)
while sqlite3_step(stmt) == SQLITE_ROW {
    let name = sqlite3_column_text(stmt, 0).map { String(cString: $0) } ?? ""
    let score = sqlite3_column_int(stmt, 1)
    print(name, score)
}
sqlite3_finalize(stmt)''',
        "cli_args": r'''import Foundation

let args = Array(CommandLine.arguments.dropFirst())   // ilk eleman program yolu
guard let name = args.first else {
    print("Kullanim: main <isim> [adet]")
    exit(1)
}

let count = args.count > 1 ? Int(args[1]) ?? 1 : 1
for _ in 0..<max(count, 0) {
    print("Merhaba, \(name)!")
}''',
        "regex": r'''import Foundation

// Swift 5.7+ Regex literalleri de var; NSRegularExpression Linux'ta da çalışır.
let text = "Ada 36, Linus 54"
let regex = try! NSRegularExpression(pattern: "([A-Za-z]+) ([0-9]+)")
let range = NSRange(text.startIndex..., in: text)

for match in regex.matches(in: text, options: [], range: range) {
    if let nameRange = Range(match.range(at: 1), in: text),
       let ageRange = Range(match.range(at: 2), in: text) {
        print(text[nameRange], Int(text[ageRange]) ?? 0)
    }
}''',
        "datetime": r'''import Foundation

let now = Date()
let formatter = DateFormatter()
formatter.locale = Locale(identifier: "en_US_POSIX")
formatter.dateFormat = "dd.MM.yyyy HH:mm"
print(formatter.string(from: now))

let nextWeek = Calendar.current.date(byAdding: .day, value: 7, to: now)!
print(formatter.string(from: nextWeek))''',
        "random": r'''print(Int.random(in: 1...6))
print(Double.random(in: 0..<1))
print(["tas", "kagit", "makas"].randomElement()!)

var deck = Array(1...10)
deck.shuffle()
print(deck)''',
        "unit_test": r'''// Swift Package Manager projesi; `swift test` ile çalışır.
// Sources/Nexus/Math.swift:  public func add(_ a: Int, _ b: Int) -> Int { a + b }
// Tests/NexusTests/MathTests.swift:
import XCTest
@testable import Nexus

final class MathTests: XCTestCase {
    func testAdd() {
        XCTAssertEqual(add(2, 3), 5)
    }
}''',
        "input": r'''print("Adin: ", terminator: "")
if let name = readLine(), !name.isEmpty {
    print("Merhaba, \(name)!")
} else {
    print("Isim girilmedi")
}''',
        "thread": r'''import Foundation

var results = [Int](repeating: 0, count: 5)
let lock = NSLock()

// İşleri çekirdeklere dağıtır, hepsi bitince döner.
DispatchQueue.concurrentPerform(iterations: 5) { n in
    let square = n * n
    lock.lock()
    results[n] = square
    lock.unlock()
}
print(results)''',
        "gui": r'''// SwiftUI (macOS/iOS). @main, main.swift dışında bir dosyada olmalı (ör. NexusApp.swift).
import SwiftUI

@main
struct NexusApp: App {
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}

struct ContentView: View {
    @State private var count = 0

    var body: some View {
        VStack(spacing: 12) {
            Text("Merhaba, nexus!")
            Button("Tikla (\(count))") { count += 1 }
        }
        .padding()
    }
}''',
        "game_loop": r'''import Foundation

var x = 0.0
let speed = 40.0
var last = Date()
for _ in 0..<60 {
    let now = Date()
    let dt = now.timeIntervalSince(last)
    last = now
    x += speed * dt                            // güncelle
    print(String(format: "x = %.2f", x))       // çiz
    Thread.sleep(forTimeInterval: 1.0 / 60.0)  // kare hızını sabitle
}''',
        "3d": r'''import Foundation

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
var lines: [String] = []
for x in 0...1 {
    for y in 0...1 {
        for z in 0...1 {
            lines.append("v \(x) \(y) \(z)")
        }
    }
}
let faces = [[1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2], [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4]]
for face in faces {
    lines.append("f " + face.map { String($0) }.joined(separator: " "))
}

do {
    let obj = lines.joined(separator: "\n") + "\n"
    try obj.write(toFile: "cube.obj", atomically: true, encoding: .utf8)
    print("cube.obj kaydedildi")
} catch {
    print("Yazilamadi: \(error)")
}''',
    },
    keywords=(
        "associatedtype", "class", "deinit", "enum", "extension", "fileprivate", "func", "import",
        "init", "inout", "internal", "let", "open", "operator", "private", "precedencegroup",
        "protocol", "public", "rethrows", "static", "struct", "subscript", "typealias", "var",
        "break", "case", "catch", "continue", "default", "defer", "do", "else", "fallthrough",
        "for", "guard", "if", "in", "repeat", "return", "throw", "switch", "where", "while",
        "Any", "as", "await", "false", "is", "nil", "self", "Self", "super", "throws", "true", "try",
        "async", "actor", "some", "any", "mutating", "nonmutating", "override", "final", "lazy",
        "weak", "unowned", "convenience", "required", "optional", "dynamic", "indirect", "didSet",
        "willSet", "get", "set", "prefix", "postfix", "infix", "nonisolated", "isolated",
        "associativity", "borrowing", "consuming", "macro",
    ),
    builtins=(
        "print", "readLine", "String", "Int", "Double", "Float", "Bool", "Character", "Array",
        "Dictionary", "Set", "Optional", "Result", "Range", "ClosedRange", "Substring", "stride",
        "zip", "min", "max", "abs", "map", "filter", "reduce", "compactMap", "flatMap", "forEach",
        "sorted", "sort", "reversed", "joined", "split", "enumerated", "contains", "append",
        "count", "isEmpty", "first", "last", "randomElement", "shuffled", "uppercased",
        "lowercased", "hasPrefix", "hasSuffix", "fatalError", "precondition", "assert", "Error",
        "Codable", "Equatable", "Hashable", "Comparable", "Identifiable", "CustomStringConvertible",
        "Sendable", "Task", "CommandLine", "Foundation", "Date", "Data", "URL", "URLSession",
        "JSONEncoder", "JSONDecoder", "FileManager", "DispatchQueue", "NSRegularExpression",
        "SwiftUI", "UIKit", "XCTest", "Combine",
    ),
    signatures=(
        "func ", "guard let ", "if let ", "import Foundation", "import SwiftUI", "\\(",
        "$0", "let ", "var ", "print(", ".joined(separator: ", "override func ",
    ),
)
