"""JavaScript dil paketi — Node.js 18+ üzerinde çalışan ECMAScript 2020+ örnekleri."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="javascript",
    name="JavaScript",
    aliases=("javascript", "java script", "js", "ecmascript", "nodejs", "node js"),
    weak_aliases=("node", "es6"),
    fence="javascript",
    year=1995,
    creator="Brendan Eich (Netscape)",
    paradigm="çok paradigmalı: prototip tabanlı nesne yönelimli, fonksiyonel, olay güdümlü",
    typing="dinamik ve zayıf (örtük tip dönüşümü); statik tip için TypeScript ya da JSDoc",
    execution="JIT derlemeli motorlarda çalışır (V8, SpiderMonkey, JavaScriptCore): tarayıcıda ya da Node.js, Deno, Bun ile",
    memory="otomatik: nesil tabanlı, işaretle-süpür çöp toplayıcı",
    used_for="web ön yüzü, sunucu (Node.js), masaüstü (Electron), mobil (React Native), betikleme",
    tooling="npm/pnpm (paket), Vite/esbuild (paketleme), ESLint + Prettier (biçim), node:test/Vitest/Jest (test)",
    ext=".js",
    version="ECMAScript 2020+ (Node.js 18+)",
    card=(
        "JavaScript, web tarayıcılarının yerleşik dilidir; standardı ECMAScript adıyla yayımlanır ve "
        "Node.js, Deno, Bun gibi çalışma ortamlarıyla sunucuda ve komut satırında da kullanılır. "
        "Dinamik ve zayıf tiplidir: tipler çalışma anında belirlenir, `==` ve `+` gibi işleçler örtük "
        "dönüşüm yapar; statik tip denetimi isteyenler TypeScript kullanır. Nesneler prototip zinciriyle "
        "kalıtım yapar, `class` sözdizimi bu modelin üzerine kurulmuş bir kolaylıktır. Bellek çöp "
        "toplayıcıyla otomatik yönetilir. Eşzamanlılık tek iş parçacıklı olay döngüsüne dayanır: G/Ç "
        "işleri Promise ve async/await ile engellemeden yürür, CPU yoğun işler için Web Worker ya da "
        "worker_threads gerekir. npm dünyanın en büyük paket deposudur; React, Vue, Express ve Electron "
        "bu ekosistemin parçasıdır."
    ),
    pitfalls=(
        "`==` örtük tip dönüşümü yapar: `0 == \"\"` ve `null == undefined` doğrudur; karşılaştırmada `===` kullan.",
        "Karşılaştırıcısız `sort()` öğeleri metin olarak sıralar: `[10, 9, 1].sort()` sonucu `[1, 10, 9]` olur; sayılar için `sort((a, b) => a - b)` yaz.",
        "Geçersiz sayı dönüşümü hata fırlatmaz: `Number(\"abc\")` ve `parseInt(\"abc\")` sessizce `NaN` döndürür; sonucu `Number.isNaN()` ile denetle.",
        "`this` fonksiyonun nasıl çağrıldığına bağlıdır: `setTimeout(obj.method, 0)` içinde `this` kaybolur; ok fonksiyonu ya da `obj.method.bind(obj)` kullan.",
        "`await` unutulursa değer yerine Promise gelir: `const res = fetch(url)` bir `Promise` döndürür, doğrusu `const res = await fetch(url)`.",
    ),
    filename="main.js",
    run_cmd="node main.js",
    toolchain="Node.js 18+ (nodejs.org)",
    comment="//",
    index_base=0,
    snippets={
        "hello": 'console.log("Merhaba, nexus!");',
        "fibonacci": '''function fibonacci(n) {
  // İlk n Fibonacci sayısını dizi olarak döndürür.
  const seq = [];
  let [a, b] = [0, 1];
  for (let i = 0; i < n; i++) {
    seq.push(a);
    [a, b] = [b, a + b];
  }
  return seq;
}

console.log(fibonacci(10).join(" "));''',
        "factorial": '''function factorial(n) {
  let result = 1;
  for (let i = 2; i <= n; i++) {
    result *= i;
  }
  return result;
}

console.log(`10! = ${factorial(10)}`);''',
        "primes": '''function isPrime(n) {
  if (n < 2) return false;
  for (let i = 2; i * i <= n; i++) {
    if (n % i === 0) return false;
  }
  return true;
}

const primes = [];
for (let n = 2; n <= 30; n++) {
  if (isPrime(n)) primes.push(n);
}
console.log(primes.join(" "));''',
        "fizzbuzz": '''for (let i = 1; i <= 15; i++) {
  if (i % 15 === 0) {
    console.log("FizzBuzz");
  } else if (i % 3 === 0) {
    console.log("Fizz");
  } else if (i % 5 === 0) {
    console.log("Buzz");
  } else {
    console.log(i);
  }
}''',
        "reverse": '''const text = "nexus";
// Yayma (...) metni karakterlere (kod noktalarına) böler.
console.log([...text].reverse().join(""));''',
        "sort": '''const numbers = [5, 3, 8, 1, 9, 2];
numbers.sort((a, b) => a - b);
console.log(numbers.join(" "));''',
        "wordcount": '''const text = "elma armut elma kiraz armut elma";
const counts = new Map();
for (const word of text.split(" ")) {
  counts.set(word, (counts.get(word) ?? 0) + 1);
}

for (const word of [...counts.keys()].sort()) {
  console.log(`${word}: ${counts.get(word)}`);
}''',
        "class": '''class Player {
  constructor(name, score) {
    this.name = name;
    this.score = score;
  }

  describe() {
    return `${this.name}: ${this.score} puan`;
  }
}

const player = new Player("Ada", 36);
console.log(player.describe());''',
        "file": '''const fs = require("node:fs");

fs.writeFileSync("nexus_demo.txt", "nexus\\n", "utf8");
const content = fs.readFileSync("nexus_demo.txt", "utf8");
console.log(content.trim());''',
        "error": '''// Number("abc") hata fırlatmaz, NaN döndürür; bu yüzden denetleyip kendimiz fırlatırız.
function parseInteger(text) {
  const value = Number(text);
  if (!Number.isInteger(value)) {
    throw new TypeError(`"${text}" bir tam sayi degil`);
  }
  return value;
}

try {
  console.log(parseInteger("abc"));
} catch (err) {
  if (!(err instanceof TypeError)) throw err;
  console.log("Hata bulundu");
}''',
        "gcd": '''function gcd(a, b) {
  while (b !== 0) {
    [a, b] = [b, a % b];
  }
  return a;
}

console.log(`gcd(48, 18) = ${gcd(48, 18)}`);''',
        "binsearch": '''function binarySearch(items, target) {
  let low = 0;
  let high = items.length - 1;
  while (low <= high) {
    const mid = Math.floor((low + high) / 2);
    if (items[mid] === target) return mid;
    if (items[mid] < target) {
      low = mid + 1;
    } else {
      high = mid - 1;
    }
  }
  return -1;
}

const index = binarySearch([1, 3, 5, 7, 9, 11], 7);
if (index >= 0) {
  console.log(`Bulundu: indeks ${index}`);
} else {
  console.log("Bulunamadi");
}''',
        "palindrome": '''function isPalindrome(text) {
  return text === [...text].reverse().join("");
}

const word = "kayak";
if (isPalindrome(word)) {
  console.log(`${word} bir palindrom`);
} else {
  console.log(`${word} palindrom degil`);
}''',
    },
    notes={
        "sort": "Karşılaştırıcısız `sort()` sayıları metin gibi sıralar; sayılarda her zaman `(a, b) => a - b` ver.",
        "wordcount": "Düz nesnede tam sayıya benzeyen anahtarlar öne geçer; `Map` ekleme sırasını korur, alfabetik sıra için anahtarları açıkça sırala.",
        "file": "Örnek CommonJS (`require`) kullanır; ES modüllerinde `import fs from \"node:fs\";` yazılır.",
        "error": "`Number(\"abc\")` hata fırlatmaz, `NaN` döndürür; geçersiz girdiyi denetleyip kendin `throw` etmelisin.",
    },
    range_print='''for (let i = @A@; i <= @B@; i++) {
  console.log(i);
}''',
    range_sum='''let total = 0;
for (let i = @A@; i <= @B@; i++) {
  total += i;
}
console.log(total);''',
    loop_print='''for (let i = @A@; i <= @B@; i++) {
  if (@COND@) {
    console.log(i);
  }
}''',
    loop_sum='''let total = 0;
for (let i = @A@; i <= @B@; i++) {
  if (@COND@) {
    total += i;
  }
}
console.log(total);''',
    cond_mod="i % @K@ === 0",
    cond_notmod="i % @K@ !== 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''// tek satırlık yorum
/* çok satırlı
   yorum */
/** JSDoc: @param {number} x - açıklama */''',
        "degisken": '''let name = "Ada";   // değiştirilebilir, blok kapsamlı
let age = 36;
var legacy = true; // eski stil, fonksiyon kapsamlı; kaçın''',
        "sabit": '''const MAX_SIZE = 100;
const config = Object.freeze({ debug: false }); // içerik de değişmez''',
        "fonksiyon": '''function add(a, b = 0) {
  return a + b;
}
const mul = (a, b) => a * b;''',
        "kosul": '''if (x > 0) {
  console.log("pozitif");
} else if (x === 0) {
  console.log("sifir");
}
const label = x % 2 === 0 ? "cift" : "tek"; // üçlü işleç''',
        "dongu_for": '''for (let i = 0; i < 5; i++) {
  console.log(i);
}
for (const item of items) console.log(item);      // değerler
for (const key in obj) console.log(key, obj[key]); // anahtarlar''',
        "dongu_while": '''while (n > 0) {
  n--;
}
do {
  n++;
} while (n < 3);''',
        "liste": '''const items = [1, 2, 3];
items.push(4);
const first = items[0];
const squares = items.map((x) => x * x);
const evens = items.filter((x) => x % 2 === 0);''',
        "sozluk": '''const ages = new Map([["Ada", 36]]);
ages.set("Linus", 54);
console.log(ages.get("Ada") ?? 0);
for (const [name, age] of ages) console.log(name, age);
const obj = { Ada: 36 }; // düz nesne de sözlük gibi kullanılır''',
        "metin": '''const name = "nexus";
console.log(`Merhaba, ${name}!`);
console.log(name.toUpperCase(), name.length, name.replace("x", "ks"));
console.log(name.includes("ex"), name.split("").join("-"));''',
        "sinif": '''class Point {
  constructor(x, y) {
    this.x = x;
    this.y = y;
  }
}''',
        "hata": '''try {
  JSON.parse(text);
} catch (err) {
  console.error("Hata:", err.message);
}
throw new Error("gecersiz deger"); // hata fırlatma''',
        "import": '''// CommonJS (Node'da .js dosyalarının varsayılanı)
const fs = require("node:fs");
module.exports = { helper };
// ES modülleri (.mjs ya da package.json içinde "type": "module")
import { readFile } from "node:fs/promises";
export function helper() {}''',
        "giris": '''const readline = require("node:readline/promises");
const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
const name = await rl.question("Adin: "); // async fonksiyon içinde
rl.close();
const answer = prompt("Adin:"); // tarayıcıda''',
        "lambda": '''const square = (x) => x * x;
console.log(square(4));
const add = function (a, b) { return a + b; };
[3, 1, 2].sort((a, b) => a - b);''',
    },
    extras={
        "http_get": '''// Node.js 18+ yerleşik fetch kullanır.
async function main() {
  const response = await fetch("https://example.com");
  const body = await response.text();
  console.log(response.status, body.length);
}

main().catch((err) => {
  console.error("Istek basarisiz:", err.message);
  process.exitCode = 1;
});''',
        "json": '''const data = { name: "nexus", langs: 35 };
const text = JSON.stringify(data, null, 2);
console.log(text);

const parsed = JSON.parse(text);
console.log(parsed.langs);''',
        "async": '''const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function work(name, delay) {
  await sleep(delay);
  return `${name} bitti`;
}

async function main() {
  const results = await Promise.all([work("a", 200), work("b", 100)]);
  console.log(results.join(", "));
}

main();''',
        "web_server": '''const http = require("node:http");

const server = http.createServer((req, res) => {
  const body = "Merhaba, nexus!";
  res.writeHead(200, {
    "Content-Type": "text/plain; charset=utf-8",
    "Content-Length": Buffer.byteLength(body),
  });
  res.end(body);
});

server.listen(8080, "127.0.0.1", () => {
  console.log("http://127.0.0.1:8080 dinleniyor");
});''',
        "db": '''// Node.js 22.5+ yerleşik node:sqlite modülü (bazı sürümlerde deneysel uyarısı verir).
const { DatabaseSync } = require("node:sqlite");

const db = new DatabaseSync(":memory:");
db.exec("CREATE TABLE players (name TEXT, score INTEGER)");
db.prepare("INSERT INTO players VALUES (?, ?)").run("Ada", 36);
for (const row of db.prepare("SELECT name, score FROM players").all()) {
  console.log(row.name, row.score);
}
db.close();''',
        "cli_args": '''// Kullanım: node main.js Ada --count 3
const { parseArgs } = require("node:util");

const { values, positionals } = parseArgs({
  options: { count: { type: "string", short: "c", default: "1" } },
  allowPositionals: true,
});

const name = positionals[0] ?? "dunya";
for (let i = 0; i < Number(values.count); i++) {
  console.log(`Merhaba, ${name}!`);
}''',
        "regex": '''const text = "Ada 36, Linus 54";
for (const [, name, age] of text.matchAll(/([A-Za-z]+) ([0-9]+)/g)) {
  console.log(name, Number(age));
}
console.log(/^[a-z]+$/.test("nexus")); // true''',
        "datetime": '''const now = new Date();
console.log(now.toISOString());
console.log(now.toLocaleString("tr-TR"));

const nextWeek = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000);
console.log(nextWeek.toLocaleDateString("tr-TR"));''',
        "random": '''const dice = Math.floor(Math.random() * 6) + 1;
console.log(dice);

const choices = ["tas", "kagit", "makas"];
console.log(choices[Math.floor(Math.random() * choices.length)]);

// Şifreleme açısından güvenli: 1..6 arası
const { randomInt } = require("node:crypto");
console.log(randomInt(1, 7));''',
        "unit_test": '''// Çalıştır: node --test main.js (ya da doğrudan node main.js)
const test = require("node:test");
const assert = require("node:assert/strict");

function add(a, b) {
  return a + b;
}

test("add iki sayiyi toplar", () => {
  assert.equal(add(2, 3), 5);
});''',
        "input": '''const readline = require("node:readline/promises");

async function main() {
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  const name = await rl.question("Adin: ");
  rl.close();
  console.log(`Merhaba, ${name}!`);
}

main();''',
        "thread": '''const { Worker, isMainThread, parentPort, workerData } = require("node:worker_threads");

function runWorker(n) {
  return new Promise((resolve, reject) => {
    const worker = new Worker(__filename, { workerData: n });
    worker.once("message", resolve);
    worker.once("error", reject);
  });
}

if (isMainThread) {
  // Her sayının karesi ayrı bir iş parçacığında hesaplanır.
  Promise.all([0, 1, 2, 3, 4].map(runWorker)).then((results) => {
    console.log(results.join(" "));
  });
} else {
  parentPort.postMessage(workerData * workerData);
}''',
        "gui": '''// Tarayıcıda çalışır: HTML sayfasına <script src="main.js" defer></script> ile ekle.
const label = document.createElement("p");
label.textContent = "Merhaba, nexus!";

const button = document.createElement("button");
button.textContent = "Tikla";
let clicks = 0;
button.addEventListener("click", () => {
  clicks += 1;
  label.textContent = `${clicks} kez tiklandi`;
});

document.body.append(label, button);''',
        "game_loop": '''// Tarayıcıda: sayfada <canvas id="game" width="320" height="180"></canvas> olmalı.
const canvas = document.getElementById("game");
const ctx = canvas.getContext("2d");
const speed = 120; // piksel/saniye
let x = 0;
let last = performance.now();

function frame(now) {
  const dt = (now - last) / 1000;
  last = now;
  x = (x + speed * dt) % canvas.width; // güncelle

  ctx.clearRect(0, 0, canvas.width, canvas.height); // çiz
  ctx.fillStyle = "#4af";
  ctx.fillRect(x, 80, 20, 20);
  requestAnimationFrame(frame);
}

requestAnimationFrame(frame);''',
        "3d": '''// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
const fs = require("node:fs");

const vertices = [];
for (const x of [0, 1]) {
  for (const y of [0, 1]) {
    for (const z of [0, 1]) vertices.push([x, y, z]);
  }
}
const faces = [[1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2], [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4]];

const lines = [
  ...vertices.map(([x, y, z]) => `v ${x} ${y} ${z}`),
  ...faces.map((face) => `f ${face.join(" ")}`),
];
fs.writeFileSync("cube.obj", lines.join("\\n") + "\\n", "utf8");
console.log("cube.obj kaydedildi");''',
    },
    keywords=(
        "break", "case", "catch", "class", "const", "continue", "debugger", "default", "delete",
        "do", "else", "export", "extends", "false", "finally", "for", "function", "if", "import",
        "in", "instanceof", "new", "null", "return", "super", "switch", "this", "throw", "true",
        "try", "typeof", "var", "void", "while", "with", "yield", "let", "static", "async",
        "await", "of", "get", "set", "enum", "implements", "interface", "package", "private",
        "protected", "public",
    ),
    builtins=(
        "console", "log", "Math", "JSON", "Object", "Array", "String", "Number", "Boolean",
        "Symbol", "BigInt", "Map", "Set", "WeakMap", "WeakSet", "Promise", "Date", "RegExp",
        "Error", "TypeError", "RangeError", "SyntaxError", "parseInt", "parseFloat", "isNaN",
        "isFinite", "NaN", "Infinity", "undefined", "globalThis", "setTimeout", "setInterval",
        "clearTimeout", "clearInterval", "fetch", "require", "module", "exports", "process",
        "Buffer", "document", "window", "structuredClone", "queueMicrotask", "Reflect", "Proxy",
        "Intl", "encodeURIComponent", "decodeURIComponent", "push", "pop", "map", "filter",
        "reduce", "forEach", "find", "includes", "join", "split", "slice", "splice", "sort",
        "keys", "values", "entries", "length", "then", "fs", "path", "http", "addEventListener",
    ),
    signatures=(
        "console.log(", "function ", "const ", "let ", "=> ", "===", "require(", "module.exports",
        "document.", "addEventListener(", "async function ", "undefined",
    ),
)
