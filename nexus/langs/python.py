"""Python dil paketi — diğer paketler için örnek (altın standart)."""

from ._schema import LangPack

PACK = LangPack(
    key="python",
    name="Python",
    aliases=("python", "python3", "piton", "cpython"),
    weak_aliases=("py",),
    fence="python",
    year=1991,
    creator="Guido van Rossum",
    paradigm="çok paradigmalı: nesne yönelimli, prosedürel, fonksiyonel",
    typing="dinamik ve güçlü; isteğe bağlı tip ipuçları (type hints)",
    execution="yorumlanır (CPython kaynak kodu bayt koduna derleyip sanal makinede çalıştırır)",
    memory="otomatik: referans sayımı + döngüsel çöp toplayıcı",
    used_for="veri bilimi, yapay zekâ, web arka ucu, otomasyon, betikleme, eğitim",
    tooling="pip + venv (paket/ortam), pytest (test), ruff/black (biçim), mypy (tip denetimi)",
    ext=".py",
    version="Python 3.8+",
    card=(
        "Python, okunabilirliği öne alan, girintiyle blok kuran yüksek seviyeli bir dildir. "
        "Dinamik ama güçlü tiplidir: değişkenin tipi çalışma anında belirlenir, yine de "
        "uyumsuz tipler sessizce birbirine dönüşmez. Temel yapıları list (dinamik dizi), "
        "tuple (değişmez dizi), dict (ekleme sırasını koruyan hash tablosu) ve set'tir. "
        "Bellek referans sayımı ve döngüsel çöp toplayıcıyla yönetilir. CPython'daki GIL "
        "yüzünden iş parçacıkları CPU işini paralel yürütmez; bunun için multiprocessing, "
        "G/Ç işleri için asyncio veya threading kullanılır. Zengin standart kütüphanesi ve "
        "PyPI ekosistemi (NumPy, pandas, Django, FastAPI, PyTorch) en büyük gücüdür."
    ),
    pitfalls=(
        "Değiştirilebilir varsayılan argüman: `def f(x, acc=[])` listeyi çağrılar arasında paylaşır; `acc=None` kullan.",
        "`is` kimlik, `==` değer karşılaştırır; sayı ve metinleri `is` ile karşılaştırma.",
        "Döngü içinde tanımlanan lambda/closure değişkeni geç bağlar; `lambda i=i: ...` ile sabitle.",
        "Girinti sözdiziminin parçasıdır; sekme ile boşluğu karıştırmak IndentationError verir.",
        "Tam sayı bölmesi `//`, gerçek bölme `/` işlecidir: `7 / 2 == 3.5`, `7 // 2 == 3`.",
    ),
    filename="main.py",
    run_cmd="python main.py",
    toolchain="Python 3 (python.org)",
    comment="#",
    snippets={
        "hello": 'print("Merhaba, nexus!")',
        "fibonacci": '''def fibonacci(n):
    # İlk n Fibonacci sayısını liste olarak döndürür.
    seq = []
    a, b = 0, 1
    for _ in range(n):
        seq.append(a)
        a, b = b, a + b
    return seq


print(" ".join(str(x) for x in fibonacci(10)))''',
        "factorial": '''def factorial(n):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result


print(f"10! = {factorial(10)}")''',
        "primes": '''def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


print(" ".join(str(n) for n in range(2, 31) if is_prime(n)))''',
        "fizzbuzz": '''for i in range(1, 16):
    if i % 15 == 0:
        print("FizzBuzz")
    elif i % 3 == 0:
        print("Fizz")
    elif i % 5 == 0:
        print("Buzz")
    else:
        print(i)''',
        "reverse": '''text = "nexus"
print(text[::-1])''',
        "sort": '''numbers = [5, 3, 8, 1, 9, 2]
numbers.sort()
print(" ".join(str(n) for n in numbers))''',
        "wordcount": '''text = "elma armut elma kiraz armut elma"
counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1

for word in sorted(counts):
    print(f"{word}: {counts[word]}")''',
        "class": '''class Player:
    def __init__(self, name, score):
        self.name = name
        self.score = score

    def describe(self):
        return f"{self.name}: {self.score} puan"


player = Player("Ada", 36)
print(player.describe())''',
        "file": '''with open("nexus_demo.txt", "w", encoding="utf-8") as f:
    f.write("nexus\\n")

with open("nexus_demo.txt", encoding="utf-8") as f:
    print(f.read().strip())''',
        "error": '''try:
    number = int("abc")
    print(number)
except ValueError:
    print("Hata bulundu")''',
        "gcd": '''def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


print(f"gcd(48, 18) = {gcd(48, 18)}")''',
        "binsearch": '''def binary_search(items, target):
    low, high = 0, len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


index = binary_search([1, 3, 5, 7, 9, 11], 7)
if index >= 0:
    print(f"Bulundu: indeks {index}")
else:
    print("Bulunamadi")''',
        "palindrome": '''def is_palindrome(text):
    return text == text[::-1]


word = "kayak"
if is_palindrome(word):
    print(f"{word} bir palindrom")
else:
    print(f"{word} palindrom degil")''',
    },
    notes={
        "sort": "Yerinde sıralama için `list.sort()`, yeni liste için `sorted(liste)` kullanılır.",
        "file": "`with` bloğu dosyayı hata olsa bile kapatır.",
    },
    range_print='''for i in range(@A@, @B1@):
    print(i)''',
    range_sum='''total = sum(range(@A@, @B1@))
print(total)''',
    loop_print='''for i in range(@A@, @B1@):
    if @COND@:
        print(i)''',
    loop_sum='''total = 0
for i in range(@A@, @B1@):
    if @COND@:
        total += i
print(total)''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ and @Y@",
    syntax={
        "yorum": '''# tek satırlık yorum
"""Çok satırlı açıklama (docstring)."""''',
        "degisken": '''name = "Ada"
age = 36
ratio = 0.75''',
        "sabit": "MAX_SIZE = 100  # gelenek: BÜYÜK_HARF; dil değişmezliği zorlamaz",
        "fonksiyon": '''def add(a, b=0):
    return a + b''',
        "kosul": '''if x > 0:
    print("pozitif")
elif x == 0:
    print("sifir")
else:
    print("negatif")''',
        "dongu_for": '''for i in range(5):
    print(i)

for item in items:
    print(item)''',
        "dongu_while": '''while n > 0:
    n -= 1''',
        "liste": '''items = [1, 2, 3]
items.append(4)
first = items[0]
squares = [x * x for x in items]''',
        "sozluk": '''ages = {"Ada": 36}
ages["Linus"] = 54
print(ages.get("Ada", 0))
for name, age in ages.items():
    print(name, age)''',
        "metin": '''name = "nexus"
print(f"Merhaba, {name}!")
print(name.upper(), len(name), name.replace("x", "ks"))''',
        "sinif": '''class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y''',
        "hata": '''try:
    value = int(text)
except ValueError as err:
    print("Hata:", err)
finally:
    print("bitti")''',
        "import": '''import math
from pathlib import Path''',
        "giris": 'name = input("Adin: ")',
        "lambda": '''square = lambda x: x * x
print(square(4))''',
    },
    extras={
        "http_get": '''from urllib.request import urlopen

with urlopen("https://example.com", timeout=10) as response:
    body = response.read().decode("utf-8")

print(response.status, len(body))''',
        "json": '''import json

data = {"name": "nexus", "langs": 35}
text = json.dumps(data, ensure_ascii=False, indent=2)
print(text)

parsed = json.loads(text)
print(parsed["langs"])''',
        "async": '''import asyncio


async def fetch(name, delay):
    await asyncio.sleep(delay)
    return f"{name} bitti"


async def main():
    results = await asyncio.gather(fetch("a", 0.2), fetch("b", 0.1))
    print(results)


asyncio.run(main())''',
        "web_server": '''from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"Merhaba, nexus!"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()''',
        "db": '''import sqlite3

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE players (name TEXT, score INTEGER)")
con.execute("INSERT INTO players VALUES (?, ?)", ("Ada", 36))
for name, score in con.execute("SELECT name, score FROM players"):
    print(name, score)
con.close()''',
        "cli_args": '''import argparse

parser = argparse.ArgumentParser(description="Selamlama araci")
parser.add_argument("name")
parser.add_argument("--count", type=int, default=1)
args = parser.parse_args()

for _ in range(args.count):
    print(f"Merhaba, {args.name}!")''',
        "regex": '''import re

text = "Ada 36, Linus 54"
for name, age in re.findall(r"([A-Za-z]+) ([0-9]+)", text):
    print(name, int(age))''',
        "datetime": '''from datetime import datetime, timedelta

now = datetime.now()
print(now.strftime("%d.%m.%Y %H:%M"))
print((now + timedelta(days=7)).date())''',
        "random": '''import random

print(random.randint(1, 6))
print(random.choice(["tas", "kagit", "makas"]))''',
        "unit_test": '''import unittest


def add(a, b):
    return a + b


class AddTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)


if __name__ == "__main__":
    unittest.main()''',
        "input": '''name = input("Adin: ")
print(f"Merhaba, {name}!")''',
        "thread": '''from concurrent.futures import ThreadPoolExecutor


def work(n):
    return n * n


with ThreadPoolExecutor(max_workers=4) as pool:
    print(list(pool.map(work, range(5))))''',
        "gui": '''import tkinter as tk

root = tk.Tk()
root.title("nexus")
label = tk.Label(root, text="Merhaba, nexus!")
label.pack(padx=20, pady=10)
tk.Button(root, text="Kapat", command=root.destroy).pack(pady=10)
root.mainloop()''',
        "game_loop": '''import time

x, speed = 0.0, 40.0
last = time.perf_counter()
for _ in range(60):
    now = time.perf_counter()
    dt = now - last
    last = now
    x += speed * dt          # güncelle
    print(f"x = {x:.2f}")    # çiz
    time.sleep(1 / 60)       # kare hızını sabitle''',
        "3d": '''# Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
vertices = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
faces = [(1, 2, 4, 3), (5, 7, 8, 6), (1, 5, 6, 2), (3, 4, 8, 7), (1, 3, 7, 5), (2, 6, 8, 4)]

with open("cube.obj", "w", encoding="utf-8") as f:
    for x, y, z in vertices:
        f.write(f"v {x} {y} {z}\\n")
    for face in faces:
        f.write("f " + " ".join(str(i) for i in face) + "\\n")

print("cube.obj kaydedildi")''',
    },
    keywords=(
        "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class",
        "continue", "def", "del", "elif", "else", "except", "finally", "for", "from", "global",
        "if", "import", "in", "is", "lambda", "nonlocal", "not", "or", "pass", "raise", "return",
        "try", "while", "with", "yield", "match", "case",
    ),
    builtins=(
        "print", "len", "range", "int", "float", "str", "bool", "list", "dict", "set", "tuple",
        "input", "open", "sum", "min", "max", "abs", "round", "sorted", "reversed", "enumerate",
        "zip", "map", "filter", "any", "all", "isinstance", "type", "super", "repr", "format",
        "ord", "chr", "hex", "bin", "divmod", "pow", "iter", "next", "getattr", "setattr",
        "hasattr", "bytes", "bytearray", "frozenset", "ValueError", "TypeError", "KeyError",
        "IndexError", "Exception", "self", "__init__", "__name__", "__main__", "math", "os", "sys",
        "json", "re", "random", "datetime", "pathlib", "itertools", "functools", "collections",
        "asyncio", "subprocess", "typing", "dataclass", "append", "extend", "items", "keys",
        "values", "split", "join", "strip", "replace", "startswith", "endswith",
    ),
    signatures=(
        "def ", "import ", "print(", "elif ", "self.", "__init__", "except ", "    return ",
        "None", "lambda ", "f\"", "range(",
    ),
)
