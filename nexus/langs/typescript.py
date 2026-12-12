"""TypeScript dil paketi — Node.js'in yerleşik tip ayıklamasıyla çalışan örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="typescript",
    name="TypeScript",
    aliases=("typescript", "type script", "tsx"),
    weak_aliases=("ts",),
    fence="typescript",
    year=2012,
    creator="Anders Hejlsberg (Microsoft)",
    paradigm="çok paradigmalı: nesne yönelimli, fonksiyonel, olay güdümlü",
    typing="statik, yapısal (structural) ve kademeli; güçlü tip çıkarımı; tipler derlemede silinir",
    execution="JavaScript'e derlenir (tsc) ya da tipleri silinerek doğrudan çalıştırılır (Node.js 22.18+, Deno, Bun)",
    memory="otomatik: JavaScript motorunun (ör. V8) çöp toplayıcısı",
    used_for="web ön yüzü (React, Angular, Vue), Node.js arka ucu, masaüstü (Electron), CLI araçları, büyük JavaScript projeleri",
    tooling="tsc (tip denetimi/derleme) + tsconfig.json, npm/pnpm (paket), Vite/esbuild (paketleme), Vitest/Jest (test), ESLint + Prettier",
    ext=".ts",
    version="TypeScript 5.x (yalnızca silinebilir sözdizimi), Node.js 22.18+",
    card=(
        "TypeScript, Microsoft'un geliştirdiği ve JavaScript'e statik tip sistemi ekleyen açık "
        "kaynaklı bir dildir; geçerli her JavaScript kodu aynı zamanda geçerli TypeScript'tir. "
        "Tip sistemi yapısaldır: bir nesne gereken alanlara sahipse arayüzü sağlar; union, "
        "generic, literal ve koşullu tiplerle veri çok ayrıntılı modellenebilir. Tipler yalnızca "
        "derleme zamanında vardır: tsc kodu denetleyip JavaScript'e çevirir, Node.js 22.18+ ise "
        "tipleri silerek .ts dosyasını doğrudan çalıştırır (enum, namespace gibi silinemeyen "
        "sözdizimi hariç). Çalışma anındaki davranış tamamen JavaScript'inkidir: bellek çöp "
        "toplayıcıyla yönetilir, eşzamanlılık tek iş parçacıklı olay döngüsü ve Promise / "
        "async-await ile sağlanır. Büyük ön yüz ve Node.js projelerinde otomatik tamamlama ve "
        "güvenli yeniden düzenleme için fiilî standarttır; npm ekosisteminin tamamını kullanır, "
        "tip tanımları paketin kendisinden ya da @types/* paketlerinden gelir."
    ),
    pitfalls=(
        "Tipler çalışma anında yoktur: `JSON.parse(text) as User` hiçbir denetim yapmaz; dış veriyi tip koruyucu (`value is User`) ya da şema doğrulamasıyla denetle.",
        "`any` tip denetimini kapatır ve sessizce yayılır; bilinmeyen veri için `unknown` kullanıp `typeof` / `instanceof` ile daralt.",
        "Node'un tip ayıklaması yalnızca silinebilir sözdizimini çalıştırır: `enum`, `namespace` ve `constructor(private x: number)` gibi parametre özellikleri hata verir; `as const` nesne ve açık alan tanımı kullan.",
        "Karşılaştırıcısız `sort()` sayıları metin gibi sıralar: `[10, 9, 1].sort()` sonucu `[1, 10, 9]` olur; `sort((a, b) => a - b)` yaz.",
        "Non-null assertion `!` yalnızca derleyiciyi susturur: `document.querySelector(\"#app\")!` öğe yoksa çalışma anında yine `null` hatası verir.",
    ),
    filename="main.ts",
    run_cmd="node main.ts",
    toolchain="Node.js 22.18+ (yerleşik tip ayıklama); alternatif: tsc, Deno, Bun",
    comment="//",
    index_base=0,
    snippets={
        "hello": 'console.log("Merhaba, nexus!");',
        "fibonacci": '''function fibonacci(n: number): number[] {
  // İlk n Fibonacci sayısını dizi olarak döndürür.
  const seq: number[] = [];
  let a = 0;
  let b = 1;
  for (let i = 0; i < n; i++) {
    seq.push(a);
    [a, b] = [b, a + b];
  }
  return seq;
}

console.log(fibonacci(10).join(" "));''',
        "factorial": '''function factorial(n: number): number {
  let result = 1;
  for (let i = 2; i <= n; i++) {
    result *= i;
  }
  return result;
}

console.log(`10! = ${factorial(10)}`);''',
        "primes": '''function isPrime(n: number): boolean {
  if (n < 2) {
    return false;
  }
  for (let i = 2; i * i <= n; i++) {
    if (n % i === 0) {
      return false;
    }
  }
  return true;
}

const primes: number[] = [];
for (let n = 2; n <= 30; n++) {
  if (isPrime(n)) {
    primes.push(n);
  }
}
console.log(primes.join(" "));''',
        "fizzbuzz": '''function fizzbuzz(n: number): string {
  if (n % 15 === 0) {
    return "FizzBuzz";
  }
  if (n % 3 === 0) {
    return "Fizz";
  }
  if (n % 5 === 0) {
    return "Buzz";
  }
  return String(n);
}

for (let i = 1; i <= 15; i++) {
  console.log(fizzbuzz(i));
}''',
        "reverse": '''const text: string = "nexus";
// [...text] metni kod noktalarına böler (emoji gibi karakterler bozulmaz).
const reversed: string = [...text].reverse().join("");
console.log(reversed);''',
        "sort": '''const numbers: number[] = [5, 3, 8, 1, 9, 2];
numbers.sort((a, b) => a - b);
console.log(numbers.join(" "));''',
        "wordcount": '''const text = "elma armut elma kiraz armut elma";
const counts = new Map<string, number>();
for (const word of text.split(" ")) {
  counts.set(word, (counts.get(word) ?? 0) + 1);
}

const sorted = [...counts].sort(([a], [b]) => a.localeCompare(b));
for (const [word, count] of sorted) {
  console.log(`${word}: ${count}`);
}''',
        "class": '''interface Describable {
  describe(): string;
}

class Player implements Describable {
  readonly name: string;
  score: number;

  constructor(name: string, score: number) {
    this.name = name;
    this.score = score;
  }

  describe(): string {
    return `${this.name}: ${this.score} puan`;
  }
}

const player = new Player("Ada", 36);
console.log(player.describe());''',
        "file": '''import { readFileSync, writeFileSync } from "node:fs";

const fileName = "nexus_demo.txt";
writeFileSync(fileName, "nexus\\n", "utf8");

const content: string = readFileSync(fileName, "utf8");
console.log(content.trim());''',
        "error": '''function parseInteger(text: string): number {
  if (!/^[+-]?[0-9]+$/.test(text.trim())) {
    throw new RangeError(`Gecersiz tam sayi: "${text}"`);
  }
  return Number.parseInt(text, 10);
}

try {
  const value = parseInteger("abc");
  console.log(value);
} catch (err) {
  // strict modda err'in tipi unknown'dır; kullanmadan önce daraltılır.
  if (err instanceof RangeError) {
    console.log("Hata bulundu");
  } else {
    throw err;
  }
}''',
        "gcd": '''function gcd(a: number, b: number): number {
  while (b !== 0) {
    [a, b] = [b, a % b];
  }
  return a;
}

console.log(`gcd(48, 18) = ${gcd(48, 18)}`);''',
        "binsearch": '''function binarySearch(items: readonly number[], target: number): number {
  let low = 0;
  let high = items.length - 1;
  while (low <= high) {
    const mid = Math.floor((low + high) / 2);
    if (items[mid] === target) {
      return mid;
    }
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
        "palindrome": '''function isPalindrome(text: string): boolean {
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
        "class": "Node'un tip ayıklaması parametre özelliklerini (`constructor(public name: string)`) desteklemez; alanlar açıkça tanımlanır.",
        "file": "Modüller ESM `import` ile yüklenir; Node.js'in yerleşik modülleri `node:` önekiyle (`node:fs`) alınır.",
        "sort": "Karşılaştırıcısız `sort()` sayıları metin gibi sıralar; `(a, b) => a - b` vermek şarttır.",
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
/** TSDoc belge yorumu: editörde ipucu olarak görünür. */''',
        "degisken": '''let count: number = 0;
let title = "nexus";          // tip çıkarımı: string
let id: string | number = 42; // union tipi''',
        "sabit": '''const MAX_SIZE = 100;
const COLORS = ["kirmizi", "yesil"] as const; // salt okunur demet tipi''',
        "fonksiyon": '''function add(a: number, b: number = 0): number {
  return a + b;
}
const greet = (who: string): string => `Merhaba, ${who}!`;''',
        "kosul": '''if (x > 0) {
  console.log("pozitif");
} else if (x === 0) {
  console.log("sifir");
}
const sign = x >= 0 ? "pozitif" : "negatif";''',
        "dongu_for": '''for (let i = 0; i < 5; i++) {
  console.log(i);
}
for (const item of items) {
  console.log(item);
}''',
        "dongu_while": '''let n = 3;
while (n > 0) {
  n--;
}''',
        "liste": '''const items: number[] = [1, 2, 3];
items.push(4);
const first = items[0];
const squares = items.map((x) => x * x);''',
        "sozluk": '''const ages = new Map<string, number>([["Ada", 36]]);
ages.set("Linus", 54);
console.log(ages.get("Ada") ?? 0);
const scores: Record<string, number> = { Ada: 36 }; // düz nesne''',
        "metin": '''const lang = "nexus";
console.log(`Merhaba, ${lang}!`);
console.log(lang.toUpperCase(), lang.length, lang.replace("x", "ks"));''',
        "sinif": '''class Counter {
  private count = 0;
  increment(): number {
    return ++this.count;
  }
}''',
        "hata": '''try {
  JSON.parse(text);
} catch (err) {
  // err: unknown — kullanmadan önce daralt
  console.log("Hata:", err instanceof Error ? err.message : err);
}''',
        "import": '''import { readFileSync } from "node:fs";
import * as path from "node:path";
import type { Player } from "./player.ts"; // Node'da yerel dosyalar uzantıyla''',
        "giris": '''import { createInterface } from "node:readline/promises";

const rl = createInterface({ input: process.stdin, output: process.stdout });
const answer = await rl.question("Adin: ");
rl.close();''',
        "lambda": '''const square = (x: number): number => x * x;
const evens = [1, 2, 3, 4].filter((n) => n % 2 === 0);
console.log(square(4), evens);''',
    },
    extras={
        "http_get": '''async function main(): Promise<void> {
  const response = await fetch("https://example.com", {
    signal: AbortSignal.timeout(10_000),
  });
  if (!response.ok) {
    throw new Error(`HTTP ${response.status}`);
  }
  const body = await response.text();
  console.log(response.status, body.length);
}

main().catch((err: unknown) => {
  console.error(err);
  process.exitCode = 1;
});''',
        "json": '''interface Config {
  name: string;
  langs: number;
  tags: string[];
}

// Tip koruyucu: çalışma anında da denetler.
function isConfig(value: unknown): value is Config {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const v = value as Record<string, unknown>;
  return typeof v.name === "string" && typeof v.langs === "number" && Array.isArray(v.tags);
}

const config: Config = { name: "nexus", langs: 35, tags: ["yerel", "turkce"] };
const json = JSON.stringify(config, null, 2);
console.log(json);

const parsed: unknown = JSON.parse(json);
if (isConfig(parsed)) {
  console.log(parsed.langs);
}''',
        "async": '''import { setTimeout as sleep } from "node:timers/promises";

async function fetchItem(label: string, delay: number): Promise<string> {
  await sleep(delay);
  return `${label} bitti`;
}

const results = await Promise.all([fetchItem("a", 200), fetchItem("b", 100)]);
console.log(results);''',
        "web_server": '''import { createServer, type IncomingMessage, type ServerResponse } from "node:http";

const server = createServer((_req: IncomingMessage, res: ServerResponse) => {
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
        "db": '''// node:sqlite Node.js 22.13+ ile bayraksız kullanılabilir (deneysel uyarı yazabilir).
import { DatabaseSync } from "node:sqlite";

interface PlayerRow {
  name: string;
  score: number;
}

const db = new DatabaseSync(":memory:");
db.exec("CREATE TABLE players (name TEXT, score INTEGER)");
db.prepare("INSERT INTO players VALUES (?, ?)").run("Ada", 36);

const rows = db.prepare("SELECT name, score FROM players").all() as unknown as PlayerRow[];
for (const row of rows) {
  console.log(row.name, row.score);
}
db.close();''',
        "cli_args": '''import { parseArgs } from "node:util";

// Kullanım: node main.ts Ada --count 2
const { values, positionals } = parseArgs({
  options: { count: { type: "string", short: "c", default: "1" } },
  allowPositionals: true,
});

const who: string = positionals[0] ?? "dunya";
for (let i = 0; i < Number(values.count); i++) {
  console.log(`Merhaba, ${who}!`);
}''',
        "regex": '''const text = "Ada 36, Linus 54";
const pattern = /(?<person>[A-Za-z]+) (?<age>[0-9]+)/g;

for (const match of text.matchAll(pattern)) {
  const { person, age } = match.groups ?? {};
  console.log(person, Number(age));
}''',
        "datetime": '''const now = new Date();
console.log(now.toLocaleString("tr-TR", { dateStyle: "short", timeStyle: "short" }));

const nextWeek = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000);
console.log(nextWeek.toISOString().slice(0, 10));''',
        "random": '''function randomInt(min: number, max: number): number {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

const choices = ["tas", "kagit", "makas"] as const;
console.log(randomInt(1, 6));
console.log(choices[randomInt(0, choices.length - 1)]);''',
        "unit_test": '''// Çalıştır: node --test main.ts
import { test } from "node:test";
import assert from "node:assert/strict";

function add(a: number, b: number): number {
  return a + b;
}

test("add iki sayiyi toplar", () => {
  assert.equal(add(2, 3), 5);
});''',
        "input": '''import { createInterface } from "node:readline/promises";
import { stdin as input, stdout as output } from "node:process";

const rl = createInterface({ input, output });
const userName = await rl.question("Adin: ");
console.log(`Merhaba, ${userName}!`);
rl.close();''',
        "thread": '''import { Worker, isMainThread, parentPort, workerData } from "node:worker_threads";

// Aynı dosya hem ana iş parçacığı hem de worker olarak çalışır.
if (isMainThread) {
  const worker = new Worker(new URL(import.meta.url), { workerData: 1_000_000 });
  worker.on("message", (sum: number) => console.log(`Toplam: ${sum}`));
} else {
  const limit = workerData as number;
  let sum = 0;
  for (let i = 1; i <= limit; i++) {
    sum += i;
  }
  parentPort?.postMessage(sum);
}''',
        "gui": '''// Tarayıcıda çalışır (ör. Vite ile derlenip bir HTML sayfasına eklenir).
const button = document.createElement("button");
let clicks = 0;
button.textContent = "Tikla";
button.addEventListener("click", () => {
  clicks++;
  button.textContent = `Tiklandi: ${clicks}`;
});
document.body.append(button);''',
        "game_loop": '''// Tarayıcıda çalışır: sayfada <canvas id="game" width="320" height="120"> olmalı.
const canvas = document.querySelector<HTMLCanvasElement>("#game");
const ctx = canvas?.getContext("2d");
if (!canvas || !ctx) {
  throw new Error("canvas bulunamadi");
}

let x = 0;
const speed = 120; // piksel / saniye
let last = performance.now();

const frame = (now: number): void => {
  const dt = (now - last) / 1000;
  last = now;
  x = (x + speed * dt) % canvas.width;               // güncelle
  ctx.clearRect(0, 0, canvas.width, canvas.height); // çiz
  ctx.fillRect(x, 50, 20, 20);
  requestAnimationFrame(frame);
};
requestAnimationFrame(frame);''',
        "3d": '''import { writeFileSync } from "node:fs";

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
type Vec3 = [number, number, number];

const vertices: Vec3[] = [];
for (const x of [0, 1]) {
  for (const y of [0, 1]) {
    for (const z of [0, 1]) {
      vertices.push([x, y, z]);
    }
  }
}
const faces: number[][] = [
  [1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2], [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4],
];

const lines: string[] = [
  ...vertices.map(([x, y, z]) => `v ${x} ${y} ${z}`),
  ...faces.map((face) => `f ${face.join(" ")}`),
];
writeFileSync("cube.obj", lines.join("\\n") + "\\n", "utf8");
console.log("cube.obj kaydedildi");''',
    },
    keywords=(
        "break", "case", "catch", "class", "const", "continue", "debugger", "default", "delete",
        "do", "else", "enum", "export", "extends", "false", "finally", "for", "function", "if",
        "import", "in", "instanceof", "new", "null", "return", "super", "switch", "this", "throw",
        "true", "try", "typeof", "var", "void", "while", "with", "implements", "interface", "let",
        "package", "private", "protected", "public", "static", "yield", "abstract", "accessor",
        "any", "as", "asserts", "async", "await", "bigint", "boolean", "constructor", "declare",
        "get", "global", "infer", "is", "keyof", "module", "namespace", "never", "number",
        "object", "of", "out", "override", "readonly", "require", "satisfies", "set", "string",
        "symbol", "type", "undefined", "unique", "unknown", "from", "using",
    ),
    builtins=(
        "console", "log", "Math", "JSON", "Object", "Array", "Map", "Set", "WeakMap", "Promise",
        "Date", "RegExp", "Error", "TypeError", "RangeError", "String", "Number", "Boolean",
        "Symbol", "BigInt", "parseInt", "parseFloat", "isNaN", "setTimeout", "setInterval",
        "clearTimeout", "fetch", "process", "Buffer", "structuredClone", "globalThis",
        "Partial", "Required", "Readonly", "Record", "Pick", "Omit", "Exclude", "Extract",
        "NonNullable", "ReturnType", "Parameters", "Awaited", "InstanceType", "ReadonlyArray",
        "Iterable", "PromiseLike", "Uint8Array", "ArrayBuffer", "push", "pop", "map", "filter",
        "reduce", "forEach", "find", "includes", "join", "split", "slice", "splice", "sort",
        "keys", "values", "entries", "toString", "toFixed", "padStart", "trim", "replace",
        "localeCompare", "length", "URL", "AbortController",
    ),
    signatures=(
        ": string", ": number", ": boolean", "): void", ": number[]", ": Promise<", "as const",
        "readonly ", "keyof ", "Record<string, ", "interface ", "console.log(",
    ),
)
