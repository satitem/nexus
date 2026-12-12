"""Rust dil paketi — edition 2021, yalnızca standart kütüphane, düz `rustc` ile derlenen örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="rust",
    name="Rust",
    aliases=("rust", "rustlang", "rust lang"),
    weak_aliases=(),
    fence="rust",
    year=2015,
    creator="Graydon Hoare (Mozilla Research); bugün Rust Project ve Rust Foundation geliştiriyor",
    paradigm="çok paradigmalı: prosedürel, fonksiyonel, eşzamanlı; trait tabanlı genel programlama",
    typing="statik ve güçlü; tip çıkarımı, generic'ler ve trait'ler; null yerine `Option`, "
           "istisna yerine `Result`",
    execution="derlenir: rustc, LLVM üzerinden doğrudan yerel makine koduna çevirir (sanal makine yok)",
    memory="çöp toplayıcı yok: sahiplik (ownership) ve ödünç alma (borrow checker) kuralları derleme "
           "anında denetlenir; değerler kapsam bitince deterministik olarak bırakılır (`Drop`, RAII)",
    used_for="sistem programlama, komut satırı araçları, ağ servisleri ve web arka ucu, WebAssembly, "
             "gömülü sistemler, tarayıcı ve işletim sistemi bileşenleri",
    tooling="rustup (sürüm yönetimi), Cargo (derleme + paket, crates.io), cargo test (test), "
            "rustfmt (biçim), Clippy (lint), rust-analyzer (IDE desteği)",
    ext=".rs",
    version="Rust 1.70+ (edition 2021)",
    card=(
        "Rust, Graydon Hoare'un kişisel projesi olarak başlayıp Mozilla desteğiyle büyüyen, ilk "
        "kararlı sürümü (1.0) 2015'te çıkan, LLVM ile yerel koda derlenen bir sistem programlama "
        "dilidir. Statik ve güçlü tiplidir: tip çıkarımı, generic'ler, trait'ler ve `enum` + "
        "`match` ile cebirsel veri tipleri sunar; null yerine `Option`, istisna yerine `Result` "
        "kullanılır. Çöp toplayıcı yoktur: her değerin tek bir sahibi vardır, ödünç alma ve yaşam "
        "süresi kuralları derleme anında denetlenir ve bellek kapsam bitince deterministik olarak "
        "bırakılır. Aynı kurallar `Send`/`Sync` trait'leriyle veri yarışlarını da derleme anında "
        "engeller; eşzamanlılık için iş parçacıkları, kanallar ve tokio gibi çalışma zamanlarıyla "
        "`async/await` kullanılır. C/C++'a yakın hız ile bellek güvenliğini birleştirdiği için "
        "komut satırı araçları, ağ servisleri, WebAssembly ve gömülü sistemlerde yaygındır; Cargo "
        "ve crates.io ekosistemi en güçlü yanlarındandır."
    ),
    pitfalls=(
        "`HashMap` gezinme sırası belirsizdir ve çalıştırmadan çalıştırmaya değişebilir; sıralı "
        "çıktı için `BTreeMap` kullan ya da anahtarları ayrıca sırala.",
        "`\"abc\".parse::<i32>()` panik atmaz, `Err(ParseIntError)` döndürür; sonuca `.unwrap()` "
        "dersen program paniğe düşer, `match` ya da `?` ile ele al.",
        "Taşıma (move) semantiği: `let b = a;` sonrasında `String` tipindeki `a` artık "
        "kullanılamaz; kopya gerekiyorsa `a.clone()` çağır ya da `&a` ile ödünç ver.",
        "Tam sayı taşması debug derlemede paniğe, release derlemede sessiz sarmaya yol açar "
        "(`let x: u8 = 255; x + 1`); bilinçli davranış için `checked_add`, `wrapping_add` ya da "
        "`saturating_add` kullan.",
        "`s.len()` karakter değil bayt sayısıdır (`\"ş\".len() == 2`) ve `&s[0..1]` gibi dilimleme "
        "çok baytlı bir karakterin ortasına denk gelirse paniğe yol açar; karakterler için "
        "`s.chars()` kullan.",
    ),
    filename="main.rs",
    run_cmd="rustc --edition 2021 main.rs && ./main",
    toolchain="Rust araç zinciri: rustc (rustup ile kurulur; Cargo da gelir)",
    comment="//",
    index_base=0,
    snippets={
        "hello": r'''fn main() {
    println!("Merhaba, nexus!");
}''',
        "fibonacci": r'''// İlk n Fibonacci sayısını döndürür.
fn fibonacci(n: usize) -> Vec<u64> {
    let mut seq = Vec::with_capacity(n);
    let (mut a, mut b) = (0, 1);
    for _ in 0..n {
        seq.push(a);
        (a, b) = (b, a + b);
    }
    seq
}

fn main() {
    let parts: Vec<String> = fibonacci(10).iter().map(|x| x.to_string()).collect();
    println!("{}", parts.join(" "));
}''',
        "factorial": r'''fn factorial(n: u64) -> u64 {
    (1..=n).product()
}

fn main() {
    println!("10! = {}", factorial(10));
}''',
        "primes": r'''fn is_prime(n: u32) -> bool {
    if n < 2 {
        return false;
    }
    let mut i = 2;
    while i * i <= n {
        if n % i == 0 {
            return false;
        }
        i += 1;
    }
    true
}

fn main() {
    let primes: Vec<String> = (2..=30)
        .filter(|&n| is_prime(n))
        .map(|n| n.to_string())
        .collect();
    println!("{}", primes.join(" "));
}''',
        "fizzbuzz": r'''fn main() {
    for i in 1..=15 {
        match (i % 3, i % 5) {
            (0, 0) => println!("FizzBuzz"),
            (0, _) => println!("Fizz"),
            (_, 0) => println!("Buzz"),
            _ => println!("{i}"),
        }
    }
}''',
        "reverse": r'''fn main() {
    let text = "nexus";
    let reversed: String = text.chars().rev().collect();
    println!("{reversed}");
}''',
        "sort": r'''fn main() {
    let mut numbers = [5, 3, 8, 1, 9, 2];
    numbers.sort();
    let parts: Vec<String> = numbers.iter().map(|n| n.to_string()).collect();
    println!("{}", parts.join(" "));
}''',
        "wordcount": r'''use std::collections::BTreeMap;

fn main() {
    let text = "elma armut elma kiraz armut elma";
    // BTreeMap anahtarları sıralı tutar (HashMap sırasızdır).
    let mut counts: BTreeMap<&str, u32> = BTreeMap::new();
    for word in text.split_whitespace() {
        *counts.entry(word).or_insert(0) += 1;
    }

    for (word, count) in &counts {
        println!("{word}: {count}");
    }
}''',
        "class": r'''struct Player {
    name: String,
    score: u32,
}

impl Player {
    fn new(name: &str, score: u32) -> Self {
        Player {
            name: name.to_string(),
            score,
        }
    }

    fn describe(&self) -> String {
        format!("{}: {} puan", self.name, self.score)
    }
}

fn main() {
    let player = Player::new("Ada", 36);
    println!("{}", player.describe());
}''',
        "file": r'''use std::fs;
use std::io;

fn main() -> io::Result<()> {
    fs::write("nexus_demo.txt", "nexus\n")?;
    let content = fs::read_to_string("nexus_demo.txt")?;
    println!("{}", content.trim());
    Ok(())
}''',
        "error": r'''use std::num::ParseIntError;

fn parse_number(text: &str) -> Result<i32, ParseIntError> {
    // `?` hatayı çağırana iletir.
    let number = text.trim().parse::<i32>()?;
    Ok(number)
}

fn main() {
    match parse_number("abc") {
        Ok(number) => println!("{number}"),
        Err(_) => println!("Hata bulundu"),
    }
}''',
        "gcd": r'''fn gcd(mut a: u64, mut b: u64) -> u64 {
    while b != 0 {
        (a, b) = (b, a % b);
    }
    a
}

fn main() {
    println!("gcd(48, 18) = {}", gcd(48, 18));
}''',
        "binsearch": r'''use std::cmp::Ordering;

fn binary_search(items: &[i32], target: i32) -> Option<usize> {
    // Yarı açık aralık [low, high): usize sıfırın altına inmez.
    let mut low = 0;
    let mut high = items.len();
    while low < high {
        let mid = low + (high - low) / 2;
        match items[mid].cmp(&target) {
            Ordering::Equal => return Some(mid),
            Ordering::Less => low = mid + 1,
            Ordering::Greater => high = mid,
        }
    }
    None
}

fn main() {
    let items = [1, 3, 5, 7, 9, 11];
    match binary_search(&items, 7) {
        Some(index) => println!("Bulundu: indeks {index}"),
        None => println!("Bulunamadi"),
    }
}''',
        "palindrome": r'''fn is_palindrome(text: &str) -> bool {
    text.chars().eq(text.chars().rev())
}

fn main() {
    let word = "kayak";
    if is_palindrome(word) {
        println!("{word} bir palindrom");
    } else {
        println!("{word} palindrom degil");
    }
}''',
    },
    notes={
        "sort": "`sort()` kararlı sıralamadır; sayılar gibi basit tiplerde `sort_unstable()` daha hızlıdır.",
        "wordcount": "`HashMap` sırasızdır; alfabetik çıktı için anahtarları sıralı tutan `BTreeMap` kullanıldı.",
        "error": "Rust'ta istisna yoktur: hatalar `Result` olarak döner, `match` ile ele alınır ya da `?` ile yukarı iletilir.",
        "binsearch": "Hazır çözüm: dilimlerin `binary_search` metodu `items.binary_search(&7)` için `Ok(3)` döndürür.",
    },
    range_print=r'''fn main() {
    for i in @A@..=@B@ {
        println!("{i}");
    }
}''',
    range_sum=r'''fn main() {
    let total: i64 = (@A@..=@B@).sum();
    println!("{total}");
}''',
    loop_print=r'''fn main() {
    for i in @A@..=@B@ {
        if @COND@ {
            println!("{i}");
        }
    }
}''',
    loop_sum=r'''fn main() {
    let mut total: i64 = 0;
    for i in @A@..=@B@ {
        if @COND@ {
            total += i;
        }
    }
    println!("{total}");
}''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''// tek satırlık yorum
/* çok satırlı
   yorum */
/// belge yorumu (rustdoc, öğenin üstüne yazılır)''',
        "degisken": r'''let name = "Ada";        // varsayılan olarak değişmez
let mut age: u32 = 36;   // `mut` ile değiştirilebilir
age += 1;
let ratio = 0.75;        // tip çıkarımı: f64''',
        "sabit": r'''const MAX_SIZE: usize = 100;        // derleme anı sabiti, tip zorunlu
static GREETING: &str = "Merhaba";  // sabit adresli küresel değer''',
        "fonksiyon": r'''fn add(a: i32, b: i32) -> i32 {
    a + b // noktalı virgülsüz son ifade dönüş değeridir
}''',
        "kosul": r'''if x > 0 {
    println!("pozitif");
} else if x == 0 {
    println!("sifir");
}
let sign = if x < 0 { -1 } else { 1 }; // if bir ifadedir''',
        "dongu_for": r'''for i in 0..5 {          // 0..5 üst sınırı hariç, 0..=5 dahil
    println!("{i}");
}
for item in &items {
    println!("{item}");
}''',
        "dongu_while": r'''while n > 0 {
    n -= 1;
}
let found = loop { break 42; }; // loop değer döndürebilir''',
        "liste": r'''let mut items = vec![1, 2, 3];
items.push(4);
let first = items[0];
let squares: Vec<i32> = items.iter().map(|x| x * x).collect();''',
        "sozluk": r'''use std::collections::HashMap; // sıralı gezinme için BTreeMap

let mut ages = HashMap::new();
ages.insert("Ada", 36);
println!("{}", ages.get("Ada").unwrap_or(&0));
*ages.entry("Linus").or_insert(0) += 54;''',
        "metin": r'''let name = "nexus";                      // &str: ödünç alınmış metin dilimi
let mut text = String::from("Merhaba, "); // String: sahipli, büyüyebilir
text.push_str(name);
let greeting = format!("{text}!");
println!("{} {} {}", name.to_uppercase(), name.len(), name.replace("x", "ks"));''',
        "sinif": r'''#[derive(Debug, Clone)]
struct Point {
    x: f64,
    y: f64,
}
impl Point {
    fn new(x: f64, y: f64) -> Self { Point { x, y } }
}''',
        "hata": r'''match "42".parse::<i32>() {
    Ok(n) => println!("sayi: {n}"),
    Err(e) => println!("Hata: {e}"),
}
// Result döndüren fonksiyonda: let n: i32 = text.parse()?;''',
        "import": r'''use std::collections::HashMap;
use std::io::{self, Write};
mod utils; // utils.rs dosyasını modül olarak ekler''',
        "giris": r'''let mut line = String::new();
std::io::stdin().read_line(&mut line).expect("girdi okunamadi");
let name = line.trim();''',
        "lambda": r'''let square = |x: i32| x * x;
println!("{}", square(4));
let offset = 10;
let shift = move |x: i32| x + offset; // closure dış değişkeni yakalar''',
    },
    extras={
        "http_get": r'''use std::io::{Read, Write};
use std::net::TcpStream;
use std::time::Duration;

// std'de TLS yoktur: bu örnek düz HTTP kullanır (HTTPS için ureq / reqwest crate'leri).
fn main() -> std::io::Result<()> {
    let mut stream = TcpStream::connect("example.com:80")?;
    stream.set_read_timeout(Some(Duration::from_secs(10)))?;
    stream.write_all(b"GET / HTTP/1.1\r\nHost: example.com\r\nConnection: close\r\n\r\n")?;

    let mut raw = Vec::new();
    stream.read_to_end(&mut raw)?;
    let response = String::from_utf8_lossy(&raw);
    let status = response.lines().next().unwrap_or("");
    println!("{status} ({} bayt)", raw.len());
    Ok(())
}''',
        "json": r'''// std'de JSON yoktur. Cargo.toml:
// serde = { version = "1", features = ["derive"] }
// serde_json = "1"
use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize, Debug)]
struct Info {
    name: String,
    langs: u32,
}

fn main() -> Result<(), serde_json::Error> {
    let info = Info {
        name: "nexus".to_string(),
        langs: 35,
    };
    let text = serde_json::to_string_pretty(&info)?;
    println!("{text}");

    let parsed: Info = serde_json::from_str(&text)?;
    println!("{}", parsed.langs);
    Ok(())
}''',
        "async": r'''// std'de async çalışma zamanı yoktur. Cargo.toml:
// tokio = { version = "1", features = ["full"] }
use std::time::Duration;

async fn fetch(name: &str, delay_ms: u64) -> String {
    tokio::time::sleep(Duration::from_millis(delay_ms)).await;
    format!("{name} bitti")
}

#[tokio::main]
async fn main() {
    // İki iş aynı anda yürür; toplam süre ~200 ms.
    let (a, b) = tokio::join!(fetch("a", 200), fetch("b", 100));
    println!("{a}, {b}");
}''',
        "web_server": r'''use std::io::{BufRead, BufReader, Write};
use std::net::TcpListener;

fn main() -> std::io::Result<()> {
    let listener = TcpListener::bind("127.0.0.1:8080")?;
    println!("http://127.0.0.1:8080 dinleniyor");
    for stream in listener.incoming() {
        let mut stream = stream?;
        // İstek satırı ve başlıkları boş satıra kadar oku.
        let request: Vec<String> = BufReader::new(&stream)
            .lines()
            .map_while(Result::ok)
            .take_while(|line| !line.is_empty())
            .collect();
        println!("{}", request.first().map_or("", String::as_str));

        let body = "Merhaba, nexus!";
        let response = format!(
            "HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\n\
             Content-Length: {}\r\nConnection: close\r\n\r\n{body}",
            body.len()
        );
        stream.write_all(response.as_bytes())?;
    }
    Ok(())
}''',
        "db": r'''// std'de veritabanı sürücüsü yoktur. Cargo.toml:
// rusqlite = { version = "0.31", features = ["bundled"] }
use rusqlite::{Connection, Result};

fn main() -> Result<()> {
    let conn = Connection::open_in_memory()?;
    conn.execute("CREATE TABLE players (name TEXT, score INTEGER)", ())?;
    conn.execute(
        "INSERT INTO players (name, score) VALUES (?1, ?2)",
        ("Ada", 36),
    )?;

    let mut stmt = conn.prepare("SELECT name, score FROM players")?;
    let rows = stmt.query_map([], |row| {
        Ok((row.get::<_, String>(0)?, row.get::<_, i64>(1)?))
    })?;
    for row in rows {
        let (name, score) = row?;
        println!("{name} {score}");
    }
    Ok(())
}''',
        "cli_args": r'''use std::env;
use std::process;

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 {
        eprintln!("Kullanim: {} <isim> [adet]", args[0]);
        process::exit(1);
    }
    let name = &args[1];
    let count: usize = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(1);
    for _ in 0..count {
        println!("Merhaba, {name}!");
    }
}''',
        "regex": r'''// std'de regex yoktur. Cargo.toml: regex = "1"
use regex::Regex;

fn main() {
    let re = Regex::new(r"([A-Za-z]+) ([0-9]+)").expect("gecersiz desen");
    let text = "Ada 36, Linus 54";
    for caps in re.captures_iter(text) {
        let name = &caps[1];
        let age: u32 = caps[2].parse().expect("sayi bekleniyordu");
        println!("{name} {age}");
    }
}''',
        "datetime": r'''use std::thread;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

// std yalnızca ham zaman verir; takvim tarihi biçimlendirmek için chrono ya da time crate'i.
fn main() {
    let since_epoch = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .expect("sistem saati 1970'ten once");
    println!("Unix zamani: {} sn", since_epoch.as_secs());

    let start = Instant::now();
    thread::sleep(Duration::from_millis(50));
    println!("Gecen sure: {:?}", start.elapsed());
}''',
        "random": r'''use std::collections::hash_map::RandomState;
use std::hash::{BuildHasher, Hasher};

// std'de genel amaçlı RNG yoktur: küçük bir xorshift üreteci.
// Gerçek projelerde `rand` crate'i kullanılır.
struct Rng(u64);

impl Rng {
    fn new() -> Self {
        // RandomState her çalıştırmada rastgele anahtarla tohumlanır.
        let seed = RandomState::new().build_hasher().finish();
        Rng(seed | 1)
    }

    fn next_u64(&mut self) -> u64 {
        let mut x = self.0;
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        self.0 = x;
        x
    }

    // low..=high aralığında sayı (küçük aralıklarda modülo sapması ihmal edilebilir).
    fn range(&mut self, low: u64, high: u64) -> u64 {
        low + self.next_u64() % (high - low + 1)
    }
}

fn main() {
    let mut rng = Rng::new();
    println!("{}", rng.range(1, 6));
    let choices = ["tas", "kagit", "makas"];
    println!("{}", choices[rng.range(0, 2) as usize]);
}''',
        "unit_test": r'''fn add(a: i32, b: i32) -> i32 {
    a + b
}

fn main() {
    println!("{}", add(2, 3));
}

// Çalıştır: cargo test  (ya da: rustc --test main.rs && ./main)
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn adds_two_numbers() {
        assert_eq!(add(2, 3), 5);
    }
}''',
        "input": r'''use std::io::{self, Write};

fn main() {
    print!("Adin: ");
    io::stdout().flush().expect("cikti yazilamadi");
    let mut name = String::new();
    io::stdin().read_line(&mut name).expect("girdi okunamadi");
    println!("Merhaba, {}!", name.trim());
}''',
        "thread": r'''use std::sync::mpsc;
use std::thread;

fn main() {
    let (tx, rx) = mpsc::channel();
    for n in 0..5 {
        let tx = tx.clone();
        thread::spawn(move || {
            tx.send((n, n * n)).expect("alici kapandi");
        });
    }
    drop(tx); // tüm göndericiler kapanınca alıcı döngüsü biter

    let mut results: Vec<(i32, i32)> = rx.iter().collect();
    results.sort();
    println!("{results:?}");
}''',
        "game_loop": r'''use std::thread;
use std::time::{Duration, Instant};

fn main() {
    let mut x = 0.0_f64;
    let speed = 40.0;
    let frame = Duration::from_secs_f64(1.0 / 60.0);
    let mut last = Instant::now();
    for _ in 0..60 {
        let now = Instant::now();
        let dt = now.duration_since(last).as_secs_f64();
        last = now;
        // güncelle, çiz, kare hızını sabitle
        x += speed * dt;
        println!("x = {x:.2}");
        thread::sleep(frame);
    }
}''',
        "3d": r'''use std::fs::File;
use std::io::{BufWriter, Write};

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
fn main() -> std::io::Result<()> {
    let mut vertices = Vec::new();
    for x in 0..2 {
        for y in 0..2 {
            for z in 0..2 {
                vertices.push((x, y, z));
            }
        }
    }
    let faces = [
        [1, 2, 4, 3],
        [5, 7, 8, 6],
        [1, 5, 6, 2],
        [3, 4, 8, 7],
        [1, 3, 7, 5],
        [2, 6, 8, 4],
    ];

    let mut out = BufWriter::new(File::create("cube.obj")?);
    for (x, y, z) in &vertices {
        writeln!(out, "v {x} {y} {z}")?;
    }
    for [a, b, c, d] in &faces {
        writeln!(out, "f {a} {b} {c} {d}")?;
    }
    out.flush()?;
    println!("cube.obj kaydedildi");
    Ok(())
}''',
    },
    keywords=(
        "as", "async", "await", "break", "const", "continue", "crate", "dyn", "else", "enum",
        "extern", "false", "fn", "for", "if", "impl", "in", "let", "loop", "match", "mod", "move",
        "mut", "pub", "ref", "return", "self", "Self", "static", "struct", "super", "trait", "true",
        "type", "union", "unsafe", "use", "where", "while",
        "abstract", "become", "box", "do", "final", "macro", "override", "priv", "try", "typeof",
        "unsized", "virtual", "yield",
    ),
    builtins=(
        "println", "print", "eprintln", "format", "vec", "panic", "assert", "assert_eq", "write",
        "writeln", "matches", "String", "Vec", "Option", "Some", "None", "Result", "Ok", "Err",
        "Box", "Rc", "Arc", "RefCell", "Mutex", "HashMap", "HashSet", "BTreeMap", "BTreeSet",
        "VecDeque", "Iterator", "IntoIterator", "Clone", "Copy", "Debug", "Display", "Default",
        "PartialEq", "Eq", "PartialOrd", "Ord", "Hash", "From", "Into", "Drop", "Send", "Sync",
        "std", "collections", "fs", "io", "env", "thread", "sync", "mpsc", "time", "unwrap",
        "expect", "iter", "map", "filter", "collect", "sum", "len", "push", "clone", "to_string",
        "as_str", "parse", "chars", "split_whitespace", "trim", "i32", "i64", "u32", "u64",
        "usize", "f64", "bool", "char", "str",
    ),
    signatures=(
        "fn main()", "let mut ", "println!(", "impl ", "&str", "use std::", "Vec<", "pub fn ",
        "&mut ", ".unwrap()", "#[derive(", "String::from(",
    ),
)
