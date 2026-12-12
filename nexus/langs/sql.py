"""SQL dil paketi — SQLite lehçesi (Python'un yerleşik sqlite3 modülüyle çalışır)."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="sql",
    name="SQL",
    aliases=("sql", "sqlite", "sqlite3", "sql sorgusu"),
    weak_aliases=("mysql", "postgresql", "postgres"),
    fence="sql",
    year=1974,
    creator="Donald D. Chamberlin ve Raymond F. Boyce (IBM); SQLite: D. Richard Hipp (2000)",
    paradigm="bildirimsel (declarative), küme tabanlı sorgu dili",
    typing="standart SQL'de sütunlar statik tiplidir; SQLite'ta tip değerin kendisindedir, "
           "sütunlar yalnızca tip yakınlığı (type affinity) taşır, STRICT tablolar denetimi sıkılaştırır",
    execution="veritabanı motorunda çalışır: sorgu ayrıştırılır, sorgu planlayıcı bir yürütme planı seçer "
              "(SQLite'ta plan bayt koduna derlenip sanal makinede yürütülür)",
    memory="veritabanı motoru yönetir: veri diskte (ya da `:memory:` içinde) sayfalar halinde tutulur, "
           "sık kullanılan sayfalar motorun önbelleğindedir",
    used_for="veri sorgulama ve raporlama, ilişkisel veritabanı tasarımı, analitik, uygulama verisini saklama",
    tooling="sqlite3 komut satırı aracı, DB Browser for SQLite, psql / mysql istemcileri, DBeaver, "
            "sqlfluff (biçim ve lint)",
    ext=".sql",
    version="SQLite 3.8.3+ (WITH RECURSIVE); JSON örnekleri 3.38+",
    card=(
        "SQL (Structured Query Language), ilişkisel veritabanlarında veriyi tanımlamak, sorgulamak ve "
        "değiştirmek için kullanılan bildirimsel bir dildir: ne istendiği yazılır, nasıl bulunacağına "
        "veritabanının sorgu planlayıcısı karar verir. IBM'de 1974'te SEQUEL adıyla tanıtıldı, 1986'da "
        "ANSI, 1987'de ISO standardı oldu; PostgreSQL, MySQL, SQL Server, Oracle ve SQLite bu standardın "
        "kendi lehçelerini konuşur. Buradaki örnekler SQLite lehçesindedir: SQLite sunucusuz, tek dosyalık, "
        "gömülü bir motordur ve tip değerin kendisinde tutulur. Döngü yerine küme işlemleri, özyinelemeli "
        "CTE'ler (`WITH RECURSIVE`) ve pencere fonksiyonları kullanılır. Eşzamanlılık motorun işidir: "
        "işlemler (transaction) ACID garantisi verir, SQLite aynı anda birçok okuyucuya ama tek yazıcıya izin "
        "verir. Raporlama, analitik ve hemen her uygulamanın veri katmanında temel araçtır."
    ),
    pitfalls=(
        "NULL hiçbir şeye eşit değildir: `WHERE email = NULL` hiç satır döndürmez; `WHERE email IS NULL` yaz.",
        "SQLite'ta iki tam sayının bölümü tam sayıdır: `SELECT 5 / 2` sonucu `2`; ondalık için `5 / 2.0` kullan.",
        "`ORDER BY` yazılmazsa satır sırası garanti değildir; `SELECT name FROM players` her seferinde "
        "aynı sırada gelmeyebilir.",
        "Metin birleştirme `||` ile yapılır: SQLite'ta `'a' + 'b'` metinleri sayıya çevirmeye çalışır ve `0` verir.",
        "Kullanıcı girdisini sorguya yapıştırmak SQL enjeksiyonuna yol açar: `\"... WHERE name = '\" + ad + \"'\"` "
        "yerine parametreli `WHERE name = ?` kullan.",
    ),
    filename="main.sql",
    run_cmd='sqlite3 :memory: ".read main.sql"',
    toolchain="SQLite 3 (sqlite.org, sqlite3 komut satırı aracı); nexus örnekleri Python'un yerleşik "
              "sqlite3 modülüyle çalıştırır",
    comment="--",
    index_base=0,
    snippets={
        "hello": "SELECT 'Merhaba, nexus!';",
        "fibonacci": '''-- İlk 10 Fibonacci sayısı: her adım (a, b) çiftini (b, a + b) yapar.
WITH RECURSIVE fib(n, a, b) AS (
    SELECT 1, 0, 1
    UNION ALL
    SELECT n + 1, b, a + b FROM fib WHERE n < 10
)
SELECT group_concat(a, ' ')
FROM (SELECT a FROM fib ORDER BY n);''',
        "factorial": '''WITH RECURSIVE factorial(n, value) AS (
    SELECT 1, 1
    UNION ALL
    SELECT n + 1, value * (n + 1) FROM factorial WHERE n < 10
)
SELECT '10! = ' || value
FROM factorial
WHERE n = 10;''',
        "primes": '''WITH RECURSIVE numbers(n) AS (
    SELECT 2
    UNION ALL
    SELECT n + 1 FROM numbers WHERE n < 30
)
SELECT group_concat(n, ' ')
FROM (
    SELECT candidate.n
    FROM numbers AS candidate
    WHERE NOT EXISTS (
        SELECT 1
        FROM numbers AS divisor
        WHERE divisor.n * divisor.n <= candidate.n
          AND candidate.n % divisor.n = 0
    )
    ORDER BY candidate.n
);''',
        "fizzbuzz": '''WITH RECURSIVE numbers(i) AS (
    SELECT 1
    UNION ALL
    SELECT i + 1 FROM numbers WHERE i < 15
)
SELECT CASE
           WHEN i % 15 = 0 THEN 'FizzBuzz'
           WHEN i % 3 = 0 THEN 'Fizz'
           WHEN i % 5 = 0 THEN 'Buzz'
           ELSE CAST(i AS TEXT)
       END
FROM numbers
ORDER BY i;''',
        "reverse": '''-- Her adımda sıradaki harf biriken metnin başına eklenir.
WITH RECURSIVE input(text) AS (
    SELECT 'nexus'
),
reversed(pos, acc) AS (
    SELECT 1, ''
    UNION ALL
    SELECT pos + 1, substr(input.text, pos, 1) || acc
    FROM reversed, input
    WHERE pos <= length(input.text)
)
SELECT acc
FROM reversed
ORDER BY pos DESC
LIMIT 1;''',
        "sort": '''CREATE TABLE numbers (value INTEGER NOT NULL);
INSERT INTO numbers (value) VALUES (5), (3), (8), (1), (9), (2);

SELECT group_concat(value, ' ')
FROM (SELECT value FROM numbers ORDER BY value);''',
        "wordcount": '''-- Metin boşluklardan bölünür, kelimeler GROUP BY ile sayılır.
WITH RECURSIVE split(word, rest) AS (
    SELECT '', 'elma armut elma kiraz armut elma' || ' '
    UNION ALL
    SELECT substr(rest, 1, instr(rest, ' ') - 1),
           substr(rest, instr(rest, ' ') + 1)
    FROM split
    WHERE rest <> ''
)
SELECT word || ': ' || count(*)
FROM split
WHERE word <> ''
GROUP BY word
ORDER BY word;''',
        "class": '''-- Sınıf yoktur: tablo türü, satır nesneyi, görünüm (VIEW) describe() metodunu karşılar.
CREATE TABLE players (
    name TEXT NOT NULL,
    score INTEGER NOT NULL
);

CREATE VIEW player_descriptions AS
SELECT name || ': ' || score || ' puan' AS description
FROM players;

INSERT INTO players (name, score) VALUES ('Ada', 36);

SELECT description FROM player_descriptions;''',
        "gcd": '''-- Öklid: (a, b) çifti b sıfır olana dek (b, a % b) olur.
WITH RECURSIVE euclid(a, b) AS (
    SELECT 48, 18
    UNION ALL
    SELECT b, a % b FROM euclid WHERE b <> 0
)
SELECT 'gcd(48, 18) = ' || a
FROM euclid
WHERE b = 0;''',
        "binsearch": '''CREATE TABLE items (idx INTEGER PRIMARY KEY, value INTEGER NOT NULL);
INSERT INTO items (idx, value) VALUES (0, 1), (1, 3), (2, 5), (3, 7), (4, 9), (5, 11);

-- Her adım [low, high] aralığını ortadaki elemana göre yarıya indirir.
WITH RECURSIVE params(target) AS (
    SELECT 7
),
search(low, high, found) AS (
    SELECT 0, (SELECT count(*) - 1 FROM items), -1
    UNION ALL
    SELECT CASE WHEN mid.value < params.target THEN mid.idx + 1 ELSE search.low END,
           CASE WHEN mid.value > params.target THEN mid.idx - 1 ELSE search.high END,
           CASE WHEN mid.value = params.target THEN mid.idx ELSE -1 END
    FROM search
    JOIN params
    JOIN items AS mid ON mid.idx = (search.low + search.high) / 2
    WHERE search.found = -1 AND search.low <= search.high
)
SELECT CASE
           WHEN max(found) >= 0 THEN 'Bulundu: indeks ' || max(found)
           ELSE 'Bulunamadi'
       END
FROM search;''',
        "palindrome": '''WITH RECURSIVE input(word) AS (
    SELECT 'kayak'
),
reversed(pos, acc) AS (
    SELECT 1, ''
    UNION ALL
    SELECT pos + 1, substr(input.word, pos, 1) || acc
    FROM reversed, input
    WHERE pos <= length(input.word)
)
SELECT CASE
           WHEN reversed.acc = input.word THEN input.word || ' bir palindrom'
           ELSE input.word || ' palindrom degil'
       END
FROM reversed, input
WHERE reversed.pos = length(input.word) + 1;''',
    },
    omits={
        "file": "Saf SQL'in dosya sistemine erişimi yoktur; dosya okuyup yazmak sorguyu çalıştıran "
                "uygulamanın ya da istemcinin (ör. sqlite3 aracının `.read` ve `.output` komutları) işidir.",
        "error": "SQLite'ta try/catch benzeri bir hata yakalama yapısı yoktur; hata, sorguyu çalıştıran "
                 "uygulamaya iletilir (SQL Server'daki `BEGIN TRY` ya da PostgreSQL'deki `EXCEPTION` bloğu "
                 "lehçeye özgüdür).",
    },
    notes={
        "fibonacci": "`group_concat` tek başına sıra garantisi vermez; bu yüzden sıralı bir alt sorgudan "
                     "beslenir (SQLite 3.44+ `group_concat(a, ' ' ORDER BY n)` yazımını da destekler).",
        "class": "Gerçek bir veritabanında `players` tablosuna `id INTEGER PRIMARY KEY` sütunu da eklenir.",
        "binsearch": "Gerçek veritabanında ikili aramayı indeks (B-ağacı) yapar: `SELECT idx FROM items "
                     "WHERE value = 7` yeterlidir.",
    },
    range_print='''WITH RECURSIVE seq(i) AS (
    SELECT @A@ WHERE @A@ <= @B@
    UNION ALL
    SELECT i + 1 FROM seq WHERE i < @B@
)
SELECT i FROM seq ORDER BY i;''',
    range_sum='''WITH RECURSIVE seq(i) AS (
    SELECT @A@ WHERE @A@ <= @B@
    UNION ALL
    SELECT i + 1 FROM seq WHERE i < @B@
)
SELECT coalesce(sum(i), 0) FROM seq;''',
    loop_print='''WITH RECURSIVE seq(i) AS (
    SELECT @A@ WHERE @A@ <= @B@
    UNION ALL
    SELECT i + 1 FROM seq WHERE i < @B@
)
SELECT i
FROM seq
WHERE @COND@
ORDER BY i;''',
    loop_sum='''WITH RECURSIVE seq(i) AS (
    SELECT @A@ WHERE @A@ <= @B@
    UNION ALL
    SELECT i + 1 FROM seq WHERE i < @B@
)
SELECT coalesce(sum(i), 0)
FROM seq
WHERE @COND@;''',
    cond_mod="i % @K@ = 0",
    cond_notmod="i % @K@ <> 0",
    cond_and="(@X@) AND (@Y@)",
    syntax={
        "yorum": '''-- tek satırlık yorum
/* çok satırlı
   yorum */''',
        "degisken": '''-- SQLite'ta değişken yoktur; değerler CTE ile adlandırılır.
WITH params(name, age) AS (SELECT 'Ada', 36)
SELECT name, age FROM params;
-- PostgreSQL / SQL Server betiklerinde: DECLARE @age INT = 36;''',
        "sabit": '''-- Sabit yerine değişmeyen bir görünüm (VIEW) kullanılabilir.
CREATE VIEW settings AS SELECT 100 AS max_size, 'nexus' AS app_name;
SELECT max_size FROM settings;''',
        "fonksiyon": '''-- SQLite'ta CREATE FUNCTION yoktur (fonksiyonlar uygulamadan eklenir);
-- yeniden kullanılacak sorgu bir görünüm (VIEW) olarak saklanır.
CREATE VIEW adults AS
SELECT name, age FROM people WHERE age >= 18;
SELECT upper(name), length(name) FROM adults;''',
        "kosul": '''SELECT name,
       CASE
           WHEN score >= 50 THEN 'yuksek'
           WHEN score >= 20 THEN 'orta'
           ELSE 'dusuk'
       END AS level,
       iif(score > 0, 'pozitif', 'sifir') AS sign_text   -- iif: SQLite 3.32+
FROM players;''',
        "dongu_for": '''-- Döngü yerine özyinelemeli CTE: 1'den 5'e kadar
WITH RECURSIVE seq(i) AS (
    SELECT 1
    UNION ALL
    SELECT i + 1 FROM seq WHERE i < 5
)
SELECT i FROM seq;''',
        "dongu_while": '''-- "değer 100'ü geçene dek ikiye katla"
WITH RECURSIVE doubling(value) AS (
    SELECT 1
    UNION ALL
    SELECT value * 2 FROM doubling WHERE value * 2 <= 100
)
SELECT value FROM doubling;''',
        "liste": '''-- Satır listesi
SELECT column1 AS item FROM (VALUES (1), (2), (3));
-- JSON dizisini satırlara açma (SQLite 3.38+)
SELECT value FROM json_each('[1, 2, 3]');''',
        "sozluk": '''CREATE TABLE ages (name TEXT PRIMARY KEY, age INTEGER NOT NULL);
INSERT INTO ages VALUES ('Ada', 36);
-- Varsa güncelle, yoksa ekle (UPSERT, SQLite 3.24+)
INSERT INTO ages VALUES ('Linus', 54)
    ON CONFLICT (name) DO UPDATE SET age = excluded.age;
SELECT coalesce((SELECT age FROM ages WHERE name = 'Ada'), 0);''',
        "metin": '''SELECT 'Merhaba, ' || 'nexus' || '!',      -- birleştirme
       upper('nexus'), length('nexus'),
       replace('nexus', 'x', 'ks'),
       substr('nexus', 1, 3),                   -- 'nex' (1 tabanlı)
       printf('%s: %d puan', 'Ada', 36);''',
        "sinif": '''CREATE TABLE players (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    score INTEGER NOT NULL DEFAULT 0 CHECK (score >= 0)
);''',
        "hata": '''-- Kısıt ihlalinde ne olacağını seç: IGNORE, REPLACE, ABORT ...
INSERT OR IGNORE INTO players (name, score) VALUES ('Ada', 36);
BEGIN;
UPDATE players SET score = score - 10 WHERE name = 'Ada';
COMMIT;   -- uygulama hata görürse bunun yerine ROLLBACK;''',
        "import": '''-- Başka bir veritabanı dosyasını bağla
ATTACH DATABASE 'archive.db' AS archive;
SELECT * FROM archive.players;
-- sqlite3 aracında başka bir betiği çalıştır: .read schema.sql''',
        "giris": """-- Girdi uygulamadan parametre olarak bağlanır (asla metne yapıştırılmaz)
SELECT * FROM players WHERE name = ?;
SELECT * FROM players WHERE name = :name;
-- sqlite3 aracında: .parameter set :name 'Ada'""",
    },
    extras={
        "db": '''CREATE TABLE players (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    score INTEGER NOT NULL
);

INSERT INTO players (name, score) VALUES ('Ada', 36), ('Linus', 54), ('Grace', 47);

UPDATE players SET score = score + 4 WHERE name = 'Ada';
DELETE FROM players WHERE score < 10;

SELECT name || ' ' || score
FROM players
ORDER BY score DESC;''',
        "json": '''-- JSON fonksiyonları SQLite 3.38+ sürümünde yerleşiktir.
SELECT json_object('name', 'nexus', 'langs', 35);

SELECT json_extract('{"name": "nexus", "langs": 35}', '$.langs');

CREATE TABLE players (name TEXT, score INTEGER);
INSERT INTO players VALUES ('Ada', 36), ('Linus', 54);
SELECT json_group_array(json_object('name', name, 'score', score)) FROM players;''',
        "datetime": '''SELECT datetime('now');                        -- UTC: 2026-01-31 12:00:00
SELECT datetime('now', 'localtime');
SELECT date('now', '+7 days');
SELECT strftime('%d.%m.%Y %H:%M', 'now', 'localtime');
SELECT julianday('2026-12-31') - julianday('now') AS days_left;''',
        "random": '''-- random() 64 bit işaretli rastgele tam sayı üretir.
SELECT abs(random()) % 6 + 1 AS dice;
SELECT name FROM players ORDER BY random() LIMIT 1;''',
        "regex": '''-- SQLite'ta REGEXP işleci yerleşik değildir (uygulamanın tanımlaması gerekir);
-- yerleşik desenler LIKE (büyük/küçük harfe duyarsız) ve GLOB'dur (duyarlı).
SELECT name FROM players WHERE name LIKE 'a%';          -- a ile başlayan
SELECT name FROM players WHERE name GLOB '[A-Z]*[0-9]'; -- büyük harfle başlayıp rakamla biten
SELECT name FROM players WHERE name REGEXP '^[A-Z][a-z]+$';  -- yalnızca REGEXP tanımlıysa''',
    },
    keywords=(
        "ABORT", "ACTION", "ADD", "AFTER", "ALL", "ALTER", "ALWAYS", "ANALYZE", "AND", "AS", "ASC",
        "ATTACH", "AUTOINCREMENT", "BEFORE", "BEGIN", "BETWEEN", "BY", "CASCADE", "CASE", "CAST",
        "CHECK", "COLLATE", "COLUMN", "COMMIT", "CONFLICT", "CONSTRAINT", "CREATE", "CROSS",
        "CURRENT", "CURRENT_DATE", "CURRENT_TIME", "CURRENT_TIMESTAMP", "DATABASE", "DEFAULT",
        "DEFERRABLE", "DEFERRED", "DELETE", "DESC", "DETACH", "DISTINCT", "DO", "DROP", "EACH",
        "ELSE", "END", "ESCAPE", "EXCEPT", "EXCLUDE", "EXCLUSIVE", "EXISTS", "EXPLAIN", "FAIL",
        "FILTER", "FIRST", "FOLLOWING", "FOR", "FOREIGN", "FROM", "FULL", "GENERATED", "GLOB",
        "GROUP", "GROUPS", "HAVING", "IF", "IGNORE", "IMMEDIATE", "IN", "INDEX", "INDEXED",
        "INITIALLY", "INNER", "INSERT", "INSTEAD", "INTERSECT", "INTO", "IS", "ISNULL", "JOIN",
        "KEY", "LAST", "LEFT", "LIKE", "LIMIT", "MATCH", "MATERIALIZED", "NATURAL", "NO", "NOT",
        "NOTHING", "NOTNULL", "NULL", "NULLS", "OF", "OFFSET", "ON", "OR", "ORDER", "OTHERS",
        "OUTER", "OVER", "PARTITION", "PLAN", "PRAGMA", "PRECEDING", "PRIMARY", "QUERY", "RAISE",
        "RANGE", "RECURSIVE", "REFERENCES", "REGEXP", "REINDEX", "RELEASE", "RENAME", "REPLACE",
        "RESTRICT", "RETURNING", "RIGHT", "ROLLBACK", "ROW", "ROWS", "SAVEPOINT", "SELECT", "SET",
        "TABLE", "TEMP", "TEMPORARY", "THEN", "TIES", "TO", "TRANSACTION", "TRIGGER", "UNBOUNDED",
        "UNION", "UNIQUE", "UPDATE", "USING", "VACUUM", "VALUES", "VIEW", "VIRTUAL", "WHEN",
        "WHERE", "WINDOW", "WITH", "WITHOUT",
    ),
    builtins=(
        "INTEGER", "TEXT", "REAL", "BLOB", "NUMERIC", "abs", "char", "coalesce", "format", "hex",
        "ifnull", "iif", "instr", "length", "lower", "upper", "ltrim", "rtrim", "trim", "max",
        "min", "nullif", "printf", "quote", "random", "randomblob", "replace", "round", "sign",
        "substr", "substring", "typeof", "unicode", "zeroblob", "changes", "last_insert_rowid",
        "sqlite_version", "avg", "count", "group_concat", "string_agg", "sum", "total", "date",
        "time", "datetime", "julianday", "unixepoch", "strftime", "row_number", "rank",
        "dense_rank", "ntile", "lag", "lead", "first_value", "last_value", "nth_value", "json",
        "json_array", "json_object", "json_extract", "json_each", "json_tree", "json_group_array",
        "json_group_object", "json_set", "json_insert", "json_remove", "json_valid", "json_type",
        "sqlite_master", "sqlite_schema",
    ),
    signatures=(
        "SELECT ", "FROM ", "WHERE ", "CREATE TABLE", "INSERT INTO", "GROUP BY", "ORDER BY",
        "WITH RECURSIVE", "PRIMARY KEY", "UNION ALL", "JOIN ", "VALUES (",
    ),
)
