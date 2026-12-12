"""tests/test_kb_errors.py — hata sözlüğü kartlarının (nexus/kb/errors.py) testleri.

Çalıştırma: PYTHONUTF8=1 python -B -m unittest tests.test_kb_errors -v
Ağ yok, dosya yazmaz, birkaç saniyede biter.
"""

from __future__ import annotations

import ast
import os
import re
import unittest
from typing import Dict, List, Sequence, Set, Tuple

from nexus import kb
from nexus.kb import errors as E
from nexus.textutil import fold

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "nexus", "kb", "errors.py")

# answer.py'deki özgün 57 konu (v1.4) — konu kimlikleri bunlarla çakışmamalı.
ORIGINAL_TOPICS = frozenset((
    "algoritma", "arac", "bash", "beslenme", "borsa", "c", "ceviri", "cmd", "cografya", "cpp", "csharp",
    "deprem", "docker", "duygular", "ekler", "fizik", "git", "go", "guvenlik", "hata ayiklama", "hava",
    "hayvanlar", "hukuk", "java", "javascript", "kelime sayisi", "kimlik", "kotlin", "matematik",
    "matematik islem", "motivasyon", "nesne yonelimli", "noktalama", "ogrenme", "para", "performans", "php",
    "powershell", "python", "ram", "regex", "rust", "saglik", "sinir", "spor", "sql", "tamir", "tarih",
    "test", "typescript", "unlu uyumu", "uyku", "yapay zeka", "yazma", "yemek", "yetenek", "zaman",
))

# 35 dil anahtarı (nexus/langs/__init__.py LANG_KEYS).
LANG_KEYS = frozenset((
    "python", "javascript", "typescript", "java", "c", "cpp", "csharp", "go", "rust", "kotlin", "swift", "php",
    "ruby", "dart", "lua", "luau", "gdscript", "r", "julia", "perl", "scala", "haskell", "elixir", "clojure",
    "fsharp", "zig", "nim", "vbnet", "fortran", "pascal", "assembly", "sql", "bash", "powershell", "batch",
))

# Tek başına anahtar olmaması gereken, başka soruları kaçıracak genel kelimeler.
GENERIC_SINGLE_WORDS = frozenset((
    "hata", "error", "sorun", "problem", "kod", "test", "liste", "bug", "debug", "timeout", "disk", "dosya",
    "port", "http", "json", "git", "docker", "npm", "pip", "java", "python", "javascript", "node", "react",
    "unity", "godot", "sql", "linux", "windows", "merge", "commit", "branch", "promise", "pointer", "null",
    "undefined", "index", "memory", "bellek", "ram", "stack", "heap", "cors", "deadlock", "ssl", "ssh",
))

_TR_CHARS = re.compile("[çğıöşüÇĞİÖŞÜ]")
_FENCE = re.compile(r"^```(.*)$", re.M)


def _bound(key: str) -> "re.Pattern[str]":
    return re.compile(r"(?<![a-z0-9])" + re.escape(key) + r"(?![a-z0-9])")


def _tokens(text: str) -> List[str]:
    return [t for t in fold(text).split() if t]


class _Scorer:
    """answer._entry_score formülünün kopyası: anahtar = 3 + 1.5×kelime, gövde örtüşmesi = 0.6/kelime."""

    def __init__(self, entries: Sequence[Tuple[str, Sequence[str], str]]) -> None:
        self._pre = []
        for topic, keys, body in entries:
            pats = [(_bound(k), len(k.split())) for k in keys]
            words = set(_tokens(body)) | set(_tokens(topic))
            self._pre.append((topic, pats, words))

    def rank(self, query: str) -> List[Tuple[float, str]]:
        qt = _tokens(query)
        qs = " " + " ".join(qt) + " "
        qset = set(qt)
        out = []
        for topic, pats, words in self._pre:
            s = sum(3.0 + 1.5 * n for p, n in pats if p.search(qs)) + 0.6 * len(words & qset)
            out.append((s, topic))
        out.sort(key=lambda x: (-x[0], x[1]))
        return out


def _original_entries() -> List[Tuple[str, Sequence[str], str]]:
    """answer.py'deki özgün kartlar (varsa) — rakip olarak; içe aktarılamazsa boş liste."""
    try:
        from nexus import answer
    except Exception:  # entegrasyon sırasında answer.py değişebilir
        return []
    out = []
    for e in getattr(answer, "KB", []):
        topic, keys, body = getattr(e, "topic", None), getattr(e, "keys", None), getattr(e, "body", None)
        if topic in ORIGINAL_TOPICS and isinstance(keys, (tuple, list)) and isinstance(body, str):
            out.append((topic, tuple(keys), body))
    return out


# Yapıştırılan gerçek hata metinleri ve Türkçe sorular → beklenen kart.
ROUTING: List[Tuple[str, str]] = [
    ("NameError: name 'sayi' is not defined", "hata nameerror"),
    ("python name is not defined hatası", "hata nameerror"),
    ("TypeError: can only concatenate str (not \"int\") to str", "hata typeerror"),
    ("TypeError: 'NoneType' object is not subscriptable", "hata typeerror"),
    ("ValueError: invalid literal for int() with base 10: 'abc'", "hata valueerror"),
    ("python keyerror nasıl çözülür", "hata keyerror"),
    ("IndexError: list index out of range", "hata indexerror"),
    ("python index out of range hatası", "hata indexerror"),
    ("AttributeError: 'NoneType' object has no attribute 'group'", "hata attributeerror"),
    ("IndentationError: expected an indented block after 'if' statement on line 3", "hata indentationerror"),
    ("ModuleNotFoundError: No module named 'requests'", "hata modulenotfounderror"),
    ("ZeroDivisionError: division by zero", "hata zerodivisionerror"),
    ("RecursionError: maximum recursion depth exceeded while calling a Python object", "hata recursionerror"),
    ("UnicodeDecodeError: 'utf-8' codec can't decode byte 0xfd in position 12: invalid start byte",
     "hata unicodedecodeerror"),
    ("UnicodeEncodeError: 'charmap' codec can't encode character", "hata unicodedecodeerror"),
    ("FileNotFoundError: [Errno 2] No such file or directory: 'veri.txt'", "hata filenotfounderror"),
    ("SyntaxError: invalid syntax", "hata syntaxerror python"),
    ("ImportError: cannot import name 'app' from partially initialized module 'main'", "hata importerror circular"),
    ("UnboundLocalError: local variable 'x' referenced before assignment", "hata unboundlocalerror"),
    ("RuntimeError: dictionary changed size during iteration", "hata dict changed size"),
    ("json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)", "hata jsondecodeerror"),
    ("TypeError: Cannot read properties of undefined (reading 'map')", "hata js undefined okuma"),
    ("Uncaught TypeError: Cannot read properties of null (reading 'addEventListener')", "hata js null dom"),
    ("TypeError: data.map is not a function", "hata js not a function"),
    ("Uncaught ReferenceError: $ is not defined", "hata js not defined"),
    ("ReferenceError: require is not defined in ES module scope", "hata js not defined"),
    ("SyntaxError: Unexpected token '}'", "hata js unexpected token"),
    ("SyntaxError: Unexpected token < in JSON at position 0", "hata js json html"),
    ("SyntaxError: Unexpected token '<', \"<!DOCTYPE \"... is not valid JSON", "hata js json html"),
    ("SyntaxError: Unexpected end of JSON input", "hata js json html"),
    ("Access to fetch at 'http://localhost:8000/api' from origin 'http://localhost:5173' has been blocked by "
     "CORS policy: No 'Access-Control-Allow-Origin' header is present on the requested resource.", "hata cors"),
    ("cors hatası nasıl çözülür", "hata cors"),
    ("Uncaught (in promise) TypeError: Failed to fetch", "hata promise rejection"),
    ("SyntaxError: Cannot use import statement outside a module", "hata js import module"),
    ("Error: Cannot find module 'express'", "hata node cannot find module"),
    ("Module not found: Error: Can't resolve './App' in '/src'", "hata node cannot find module"),
    ("RangeError: Maximum call stack size exceeded", "hata stack overflow"),
    ("Too many re-renders. React limits the number of renders to prevent an infinite loop.",
     "hata react too many renders"),
    ("error TS2339: Property 'value' does not exist on type 'HTMLElement'.", "hata ts2339"),
    ("error TS2322: Type 'string' is not assignable to type 'number'.", "hata ts2322"),
    ("kotlin.UninitializedPropertyAccessException: lateinit property adapter has not been initialized",
     "hata kotlin lateinit"),
    ("Exception in thread \"main\" java.lang.NullPointerException: Cannot invoke \"String.length()\" because "
     "\"s\" is null", "hata nullpointerexception"),
    ("NullPointerException nedir", "hata nullpointerexception"),
    ("java nullpointerexception hatası", "hata nullpointerexception"),
    ("java.lang.ArrayIndexOutOfBoundsException: Index 5 out of bounds for length 5", "hata array index out of bounds"),
    ("System.IndexOutOfRangeException: Index was outside the bounds of the array.", "hata array index out of bounds"),
    ("java.lang.ClassNotFoundException: com.mysql.cj.jdbc.Driver", "hata classnotfoundexception"),
    ("Error: Could not find or load main class Main", "hata classnotfoundexception"),
    ("Main.java:5: error: cannot find symbol", "hata cannot find symbol"),
    ("java.util.ConcurrentModificationException", "hata concurrentmodification"),
    ("java.lang.OutOfMemoryError: Java heap space", "hata outofmemoryerror"),
    ("Exception in thread \"main\" java.lang.StackOverflowError", "hata stackoverflowerror"),
    ("java.lang.NumberFormatException: For input string: \"abc\"", "hata numberformatexception"),
    ("java.lang.ClassCastException: class java.lang.String cannot be cast to class java.lang.Integer",
     "hata classcastexception"),
    ("java.lang.UnsupportedClassVersionError: Main has been compiled by a more recent version of the Java Runtime "
     "(class file version 61.0)", "hata unsupportedclassversion"),
    ("Segmentation fault (core dumped)", "hata segmentation fault"),
    ("segmentation fault hatası nedir", "hata segmentation fault"),
    ("main.c:(.text+0x1e): undefined reference to `topla' collect2: error: ld returned 1 exit status",
     "hata undefined reference"),
    ("error LNK2019: unresolved external symbol \"int __cdecl topla(int,int)\" referenced in function main",
     "hata lnk2019"),
    ("*** stack smashing detected ***: terminated", "hata buffer overflow"),
    ("buffer overflow nedir", "hata buffer overflow"),
    ("main.cpp:5:5: error: expected ';' before 'return'", "hata expected semicolon"),
    ("free(): double free detected in tcache 2", "hata double free"),
    ("terminate called after throwing an instance of 'std::out_of_range'", "hata cpp uncaught exception"),
    ("The code execution cannot proceed because VCRUNTIME140.dll was not found.", "hata dll not found"),
    ("System.NullReferenceException: Object reference not set to an instance of an object.",
     "hata nullreferenceexception"),
    ("error CS0103: The name 'sayi' does not exist in the current context", "hata cs0103"),
    ("Program.cs(5,20): error CS1002: ; expected", "hata cs1002"),
    ("error CS0246: The type or namespace name 'JsonConvert' could not be found (are you missing a using "
     "directive or an assembly reference?)", "hata cs0246"),
    ("System.InvalidCastException: Unable to cast object of type 'System.String' to type 'System.Int32'.",
     "hata invalidcastexception"),
    ("error[E0382]: borrow of moved value: `s`", "hata rust e0382"),
    ("error[E0499]: cannot borrow `v` as mutable more than once at a time", "hata rust borrow"),
    ("error[E0502]: cannot borrow `w` as mutable because it is also borrowed as immutable", "hata rust borrow"),
    ("error[E0308]: mismatched types", "hata rust e0308"),
    ("error[E0277]: `P` doesn't implement `std::fmt::Display`", "hata rust e0277"),
    ("error[E0106]: missing lifetime specifier", "hata rust e0106"),
    ("thread 'main' panicked at src/main.rs:4:5: called `Option::unwrap()` on a `None` value", "hata rust unwrap none"),
    ("panic: runtime error: invalid memory address or nil pointer dereference [signal SIGSEGV: segmentation "
     "violation code=0x1 addr=0x0 pc=0x4a1b2c]", "hata go nil pointer"),
    ("panic: runtime error: index out of range [5] with length 5", "hata go index out of range"),
    ("./main.go:6:2: declared and not used: x", "hata go declared not used"),
    ("panic: assignment to entry in nil map", "hata go nil map"),
    ("fatal error: all goroutines are asleep - deadlock!", "hata go deadlock"),
    ("Warning: Undefined variable $ad in /var/www/index.php on line 3", "hata php undefined variable"),
    ("Fatal error: Uncaught Error: Call to undefined function mysqli_connect()", "hata php undefined function"),
    ("Warning: Cannot modify header information - headers already sent by (output started at /var/www/a.php:1)",
     "hata php headers sent"),
    ("Fatal error: Unexpectedly found nil while unwrapping an Optional value", "hata swift found nil"),
    ("Workspace.Script:5: attempt to index nil with 'Humanoid'", "hata lua index nil"),
    ("input:3: attempt to call a nil value (global 'selam')", "hata lua call nil"),
    ("MissingReferenceException: The object of type 'GameObject' has been destroyed but you are still trying to "
     "access it.", "hata unity null reference"),
    ("unity nullreferenceexception hatası", "hata unity null reference"),
    ("Invalid get index 'position' (on base: 'Nil').", "hata godot invalid get index"),
    ("Attempt to call function 'queue_free' in base 'null instance' on a null instance.", "hata godot null instance"),
    ("ERROR 1064 (42000): You have an error in your SQL syntax; check the manual that corresponds to your MySQL "
     "server version for the right syntax to use near 'order' at line 1", "hata sql syntax"),
    ("ERROR: syntax error at or near \"FROM\"", "hata sql syntax"),
    ("ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails", "hata sql foreign key"),
    ("ERROR 1213 (40001): Deadlock found when trying to get lock; try restarting transaction", "hata sql deadlock"),
    ("sqlite3.IntegrityError: UNIQUE constraint failed: users.email", "hata sql unique"),
    ("ERROR 1062 (23000): Duplicate entry 'a@b.com' for key 'users.email'", "hata sql unique"),
    ("CONFLICT (content): Merge conflict in app.py Automatic merge failed; fix conflicts and then commit the "
     "result.", "hata git merge conflict"),
    ("git merge conflict nasıl çözülür", "hata git merge conflict"),
    ("git detached head nedir", "hata git detached head"),
    ("fatal: not a git repository (or any of the parent directories): .git", "hata git not a repository"),
    ("! [rejected]        main -> main (non-fast-forward) error: failed to push some refs to 'github.com:a/b.git'",
     "hata git push rejected"),
    ("fatal: refusing to merge unrelated histories", "hata git unrelated histories"),
    ("error: Your local changes to the following files would be overwritten by merge:",
     "hata git local changes overwritten"),
    ("git@github.com: Permission denied (publickey).", "hata git publickey"),
    ("remote: Support for password authentication was removed on August 13, 2021. fatal: Authentication failed "
     "for 'https://github.com/a/b.git/'", "hata git auth failed"),
    ("bash: node: command not found", "hata command not found"),
    ("'python' is not recognized as an internal or external command, operable program or batch file.",
     "hata command not found"),
    ("pip : The term 'pip' is not recognized as the name of a cmdlet, function, script file, or operable program.",
     "hata command not found"),
    ("bash: ./run.sh: Permission denied", "hata permission denied"),
    ("PermissionError: [Errno 13] Permission denied: 'cikti.csv'", "hata permission denied"),
    ("npm ERR! code EACCES", "hata permission denied"),
    ("Error: ENOENT: no such file or directory, open 'data.json'", "hata enoent"),
    ("Error: listen EADDRINUSE: address already in use :::3000", "hata eaddrinuse"),
    ("OSError: [Errno 98] Address already in use", "hata eaddrinuse"),
    ("Error: connect ECONNREFUSED 127.0.0.1:5432", "hata econnrefused"),
    ("ConnectionRefusedError: [WinError 10061] No connection could be made because the target machine actively "
     "refused it", "hata econnrefused"),
    ("OSError: [Errno 28] No space left on device", "hata no space left"),
    ("Error: ENOSPC: System limit for number of file watchers reached", "hata no space left"),
    ("Killed exit code 137", "hata killed 137"),
    ("Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?",
     "hata docker daemon"),
    ("error during connect: Get \"http://%2F%2F.%2Fpipe%2FdockerDesktopLinuxEngine/v1.47/containers/json\": open "
     "//./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.", "hata docker daemon"),
    ("npm ERR! code ERESOLVE npm ERR! ERESOLVE unable to resolve dependency tree", "hata npm eresolve"),
    ("npm error Missing script: \"start\"", "hata npm missing script"),
    ("error: externally-managed-environment", "hata pip externally managed"),
    ("ERROR: Could not find a version that satisfies the requirement cv2 (from versions: none) ERROR: No matching "
     "distribution found for cv2", "hata pip no matching distribution"),
    ("ssl.SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get "
     "local issuer certificate (_ssl.c:1006)", "hata ssl certificate"),
    ("requests.exceptions.ReadTimeout: HTTPSConnectionPool(host='api.x.com', port=443): Read timed out. "
     "(read timeout=10)", "hata timeout"),
    ("Error: connect ETIMEDOUT 10.0.0.5:443", "hata timeout"),
    ("403 forbidden hatası alıyorum", "hata http 401 403"),
    ("api 401 unauthorized dönüyor", "hata http 401 403"),
    ("404 not found hatası", "hata http 404"),
    ("500 internal server error nasıl çözülür", "hata http 500"),
    ("nginx 502 bad gateway", "hata http 502"),
    ("504 gateway timeout nginx", "hata http 502"),
    ("off by one hatası nedir", "hata off by one"),
    ("sonsuz döngü neden olur", "hata sonsuz dongu"),
    ("javascript NaN sonucu çıkıyor", "hata nan"),
    ("float karşılaştırma hatası 0.30000000000000004", "hata float karsilastirma"),
    ("FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory", "hata memory leak"),
    ("race condition hatası nasıl bulunur", "hata race condition"),
    ("türkçe karakterler bozuk çıkıyor Ã¼ Ã§", "hata mojibake"),
]

# Bu kartların anahtarlarından HİÇBİRİNİ tetiklememesi gereken mesajlar (sohbet, başka modüllerin işi,
# günlük Türkçe kullanımı hata anahtarlarına benzeyen cümleler).
MUST_NOT_MATCH: List[str] = [
    "merhaba", "nasılsın", "bugün hava nasıl", "film öner", "python nedir", "react nedir",
    "web sitesi nasıl yapılır", "go ve rust farkı", "hangi dilleri biliyorsun", "12*(3+4)", "200'ün %15'i",
    "kürenin hacmi", "küp nedir", "base64 kodla: x", "5 km kaç mil", "kaç kelime biliyorsun",
    "merhaba nasıl yazılır", "anagram: kitap", "port 443", "404 ne demek", "http 502", "status 301",
    "python'da fibonacci yaz", "fibonacci 30", "97 asal mı", "3d küp yap", "dönen küp videosu",
    "internette ara: istanbul", "vikipedi atatürk", "html ile hesap makinesi", "c vitamini nedir", "go on",
    "java adası nerede", "ruby taşı", "python yılanı zehirli mi", "swift kodu ile para gönder", "sen kimsin",
    "ne yapabilirsin", "saat kaç", "teşekkürler", "deprem çantası", "kedi maması", "uyku düzeni",
    "hash tablosu nedir", "big o nedir", "rest api nedir", "docker nedir", "git nedir", "tcp ve udp farkı",
    "dns nedir", "sql injection nedir", "xss nedir", "unicode nedir", "utf-8 nedir", "kayan nokta nedir",
    "utc nedir", "oauth nedir", "unity nedir", "godot nedir", "deadlock nedir", "race condition nedir",
    "memory leak nedir", "cors nedir", "jwt nedir", "nginx nedir", "kubernetes nedir",
    "ortam değişkenleri nedir", "stack ve heap farkı", "özyineleme nedir", "bağlı liste",
    "bir şey sorabilir miyim", "bu ne demek", "bana bir hikaye yaz", "dava zaman aşımı kaç yıl",
    "noktalı virgül eksik mi", "instagram invalid username or password diyor", "siteye erişim engellendi",
    "disk dolu ne yapmalıyım", "bilgisayarımda ram sürekli artıyor", "kumanda bazen çalışıyor bazen çalışmıyor",
    "sıfıra bölme neden tanımsız", "basketbolda timeout kaç saniye", "program bitmiyor mu",
    "bir eksik bir fazla ne fark eder", "şifremi unuttum", "telefonum yavaşladı", "araba çalışmıyor",
    "dosya bulunamadı", "json nedir", "promise nedir", "pointer nedir", "borsa yükselir mi",
    "maç kaç kaç bitti", "yemek tarifi ver", "ingilizce çeviri yap", "mutlu değilim", "uyuyamıyorum",
    "hangi telefonu alayım", "liste yap", "test sorusu hazırla", "kod yaz", "hata yaptım özür dilerim",
    "bu bir hata mı", "türev nedir", "linux nedir", "wifi şifresi", "ssh nedir", "npm nedir", "pip nedir",
    "rust nedir", "golang nedir", "php nedir", "lua nedir", "sql nedir",
]


class TestFormat(unittest.TestCase):
    def test_card_count(self) -> None:
        self.assertGreaterEqual(len(E.CARDS), 60)

    def test_validate_card(self) -> None:
        problems = [p for c in E.CARDS for p in kb.validate_card(c, "errors")]
        self.assertEqual(problems, [])

    def test_kb_package_loads_module_cleanly(self) -> None:
        self.assertEqual([p for p in kb.problems() if p.startswith("errors")], [])
        loaded = {c[0] for c in kb.all_cards()}
        missing = [c[0] for c in E.CARDS if c[0] not in loaded]
        self.assertEqual(missing, [], "başka modülle çakıştığı için düşen kartlar")

    def test_unique_ids_and_keys(self) -> None:
        ids = [c[0] for c in E.CARDS]
        self.assertEqual(len(ids), len(set(ids)))
        seen: Dict[str, str] = {}
        dups = []
        for topic, _t, keys, _b in E.CARDS:
            for k in keys:
                if k in seen:
                    dups.append((k, seen[k], topic))
                seen[k] = topic
        self.assertEqual(dups, [])

    def test_ids_namespaced_and_not_colliding(self) -> None:
        for topic, *_ in E.CARDS:
            self.assertTrue(topic.startswith("hata "), topic)
            self.assertNotIn(topic, ORIGINAL_TOPICS)
            self.assertNotIn(topic, LANG_KEYS)
            self.assertNotEqual(topic, "hata ayiklama")

    def test_key_count_and_shape(self) -> None:
        for topic, _t, keys, _b in E.CARDS:
            self.assertTrue(3 <= len(keys) <= 8, f"{topic}: {len(keys)} anahtar")
            for k in keys:
                self.assertEqual(fold(k), k, f"{topic}: '{k}' fold() biçiminde değil")

    def test_no_generic_single_word_keys(self) -> None:
        bad = [(c[0], k) for c in E.CARDS for k in c[2] if k in GENERIC_SINGLE_WORDS or k in LANG_KEYS]
        self.assertEqual(bad, [])

    def test_titles(self) -> None:
        for topic, title, _k, _b in E.CARDS:
            self.assertTrue(title.strip(), topic)
            self.assertEqual(title, title.strip())
            self.assertNotIn("\n", title)


class TestBodies(unittest.TestCase):
    def test_structure(self) -> None:
        for topic, _t, _k, body in E.CARDS:
            self.assertTrue(body.startswith("**Neden:**"), topic)
            self.assertIn("**Çözüm:**", body, topic)
            self.assertLess(body.index("**Neden:**"), body.index("**Çözüm:**"), topic)
            self.assertRegex(body, r"(?m)^1\. ", topic)
            self.assertRegex(body, r"(?m)^2\. ", topic)

    def test_turkish_text(self) -> None:
        for topic, _t, _k, body in E.CARDS:
            prose = re.sub(r"```.*?```", " ", body, flags=re.S)
            prose = re.sub(r"`[^`]*`", " ", prose)
            self.assertRegex(prose, _TR_CHARS, f"{topic}: gövde Türkçe karakter içermiyor")

    def test_no_ascii_fied_turkish(self) -> None:
        # Sık kullanılan kelimelerin Türkçe karaktersiz yazımı düzyazıda geçmemeli.
        banned = re.compile(r"(?<![\w`])(icin|degil|degisken|cozum|cozulur|calisir|calistir|olustur|goster|"
                            r"dogru|yanlis|boyle|dosyasi|kullanici|sayisi|ornek|ogren)(?![\w`])")
        for topic, _t, _k, body in E.CARDS:
            prose = re.sub(r"```.*?```", " ", body, flags=re.S)
            prose = re.sub(r"`[^`]*`", " ", prose)
            self.assertIsNone(banned.search(prose.lower()), topic)

    def test_code_fences(self) -> None:
        for topic, _t, _k, body in E.CARDS:
            fences = _FENCE.findall(body)
            self.assertEqual(len(fences) % 2, 0, f"{topic}: kapanmamış kod bloğu")
            self.assertLessEqual(len(fences), 2, f"{topic}: en fazla bir kod bloğu")
            for opening in fences[0::2]:
                self.assertTrue(opening.strip(), f"{topic}: kod bloğunda dil etiketi yok")
            for block in re.findall(r"```[a-z]+\n(.*?)\n```", body, flags=re.S):
                self.assertLessEqual(len(block.splitlines()), 8, f"{topic}: kod bloğu 8 satırdan uzun")

    def test_no_tabs_or_trailing_space(self) -> None:
        for topic, _t, _k, body in E.CARDS:
            self.assertNotIn("\t", body, topic)
            self.assertFalse(re.search(r"[ ]+$", body, flags=re.M), topic)


class TestMatching(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        mine = [(c[0], c[2], c[3]) for c in E.CARDS]
        cls.own = _Scorer(mine)
        cls.with_original = _Scorer(mine + _original_entries())

    def test_every_key_found_in_sample_question(self) -> None:
        for topic, _t, keys, _b in E.CARDS:
            for k in keys:
                for q in (f"{k} hatası nasıl çözülür", f"Bu {k} ne demek?", k.upper()):
                    self.assertRegex(" " + fold(q) + " ", _bound(k), f"{topic}: '{k}' / {q!r}")

    def test_title_matches_own_key(self) -> None:
        for topic, title, keys, _b in E.CARDS:
            ft = " " + fold(title) + " "
            self.assertTrue(any(_bound(k).search(ft) for k in keys), f"{topic}: başlık kendi anahtarına uymuyor")

    def test_title_ranks_own_card_first(self) -> None:
        for topic, title, _k, _b in E.CARDS:
            ranked = self.with_original.rank(title)
            self.assertEqual(ranked[0][1], topic, f"{title!r} → {ranked[:3]}")
            self.assertGreater(ranked[0][0], ranked[1][0], f"{title!r} berabere: {ranked[:3]}")

    def test_routing_table(self) -> None:
        topics = {c[0] for c in E.CARDS}
        self.assertGreaterEqual(len(ROUTING), 120)
        failures = []
        for query, expected in ROUTING:
            self.assertIn(expected, topics)
            ranked = self.with_original.rank(query)
            if ranked[0][1] != expected or ranked[1][0] >= ranked[0][0]:
                failures.append((query[:60], expected, ranked[:3]))
        self.assertEqual(failures, [])

    def test_routing_covers_every_card(self) -> None:
        covered = {exp for _q, exp in ROUTING}
        self.assertEqual(sorted({c[0] for c in E.CARDS} - covered), [])

    def test_must_not_match(self) -> None:
        pats = [(k, _bound(k)) for c in E.CARDS for k in c[2]]
        hits = []
        for msg in MUST_NOT_MATCH:
            f = " " + fold(msg) + " "
            hits.extend((msg, k) for k, p in pats if p.search(f))
        self.assertEqual(hits, [])


# Spec'in istediği kapsam: her başlık için en az bir örnek metin bu modülde bir karta düşmeli.
REQUIRED_COVERAGE: Tuple[str, ...] = (
    "NameError", "TypeError", "ValueError", "KeyError", "IndexError", "AttributeError", "IndentationError",
    "ModuleNotFoundError", "ZeroDivisionError", "RecursionError", "UnicodeDecodeError", "FileNotFoundError",
    "Cannot read properties of undefined", "x is not a function", "x is not defined", "Unexpected token",
    "Unexpected token < in JSON", "CORS error", "unhandled promise rejection", "NullPointerException",
    "ArrayIndexOutOfBoundsException", "ClassNotFoundException", "cannot find symbol",
    "ConcurrentModificationException", "OutOfMemoryError", "StackOverflowError", "segmentation fault",
    "undefined reference", "LNK2019", "buffer overflow", "error: expected ';' before '}' token",
    "double free", "use-after-free",
    "NullReferenceException", "CS0103", "CS1002", "InvalidCastException", "E0382", "E0499", "E0502", "E0308",
    "nil pointer dereference", "index out of range", "declared and not used", "Undefined variable",
    "Call to undefined function", "headers already sent", "unexpectedly found nil",
    "attempt to index a nil value", "attempt to call a nil value", "MissingReferenceException",
    "Invalid get index", "Attempt to call function on a null instance", "syntax error at or near",
    "foreign key constraint fails", "deadlock found", "unique constraint", "merge conflict", "detached HEAD",
    "not a git repository", "non-fast-forward", "refusing to merge unrelated histories", "command not found",
    "is not recognized as an internal or external command", "permission denied", "ENOENT", "EADDRINUSE",
    "ECONNREFUSED", "No space left on device", "npm ERESOLVE", "peer dependency", "externally-managed-environment",
    "No matching distribution found", "SSL certificate error", "timed out", "401 unauthorized", "403 forbidden",
    "404 not found", "500 internal server error", "502 bad gateway", "off-by-one", "sonsuz döngü", "NaN",
    "floating point comparison", "Maximum call stack size exceeded", "memory leak hatası", "race condition hatası",
    "mojibake",
)


class TestCoverage(unittest.TestCase):
    def test_required_topics_have_a_card(self) -> None:
        pats = [(c[0], _bound(k)) for c in E.CARDS for k in c[2]]
        missing = [item for item in REQUIRED_COVERAGE
                   if not any(p.search(" " + fold(item) + " ") for _t, p in pats)]
        self.assertEqual(missing, [])


class TestSource(unittest.TestCase):
    def test_python38_syntax_and_encoding(self) -> None:
        with open(SRC, "rb") as fh:
            raw = fh.read()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "BOM olmamalı")
        self.assertNotIn(b"\r\n", raw, "satır sonları LF olmalı")
        text = raw.decode("utf-8")
        ast.parse(text, SRC, feature_version=(3, 8))
        self.assertIn("from __future__ import annotations", text)

    def test_pure_data_module(self) -> None:
        with open(SRC, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        imported: Set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0, "göreli import olmamalı")
                imported.add((node.module or "").split(".")[0])
        self.assertTrue(imported <= {"__future__", "textwrap", "typing"}, imported)


if __name__ == "__main__":
    unittest.main()
