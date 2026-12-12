"""C dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="c",
    name="C",
    aliases=("c dili", "ansi c", "c99", "c11", "c17"),
    weak_aliases=("c",),
    fence="c",
    year=1972,
    creator="Dennis Ritchie (Bell Labs)",
    paradigm="zorunlu (imperative), yapısal, prosedürel",
    typing="statik ve zayıf; örtük sayı dönüşümleri yapılır, `void *` ile tip denetimi aşılabilir",
    execution="derlenir: GCC, Clang veya MSVC kaynak kodu doğrudan yerel makine koduna çevirir",
    memory="elle: yerel değişkenler yığında (stack) otomatik, öbek (heap) `malloc`/`free` ile; çöp toplayıcı yok",
    used_for="işletim sistemi çekirdekleri, gömülü sistemler, sürücüler, veritabanları, yorumlayıcılar, yüksek başarımlı kütüphaneler",
    tooling="GCC / Clang / MSVC (derleyici), make / CMake (derleme), gdb / lldb (hata ayıklama), Valgrind ve AddressSanitizer (bellek hataları)",
    ext=".c",
    version="C11 (ISO/IEC 9899:2011)",
    card=(
        "C, Dennis Ritchie'nin 1972'de Bell Labs'te Unix'i yeniden yazmak için geliştirdiği, "
        "donanıma yakın, küçük ve prosedürel bir sistem programlama dilidir. Statik ama zayıf "
        "tiplidir: tipler derleme anında denetlenir, yine de sayılar arasında örtük dönüşümler "
        "yapılır ve `void *` ile tip denetimi aşılabilir. Kaynak kod doğrudan makine koduna "
        "derlenir ve çalışma zamanı neredeyse yoktur; bu yüzden programlar küçük ve hızlıdır. "
        "Bellek elle yönetilir: yerel değişkenler yığında (stack) otomatik yaşar, öbekteki (heap) "
        "bellek `malloc` ile alınıp `free` ile geri verilir; dizi sınırı denetimi ve çöp toplayıcı "
        "olmadığından taşmalar ve sızıntılar programcının sorumluluğundadır. Eşzamanlılık için C11 "
        "isteğe bağlı `<threads.h>` ve `<stdatomic.h>` başlıklarını tanımlar; pratikte çoğunlukla "
        "POSIX pthreads ya da Win32 iş parçacıkları kullanılır. Linux çekirdeği, gömülü yazılımlar, "
        "sürücüler, SQLite ve CPython gibi temel yazılımlar C ile yazılır; ISO standartları "
        "(C89, C99, C11, C17, C23) ve GCC, Clang, MSVC derleyicileri ekosistemin temelidir."
    ),
    pitfalls=(
        "Metin sabitini değiştirmek tanımsız davranıştır: `char *s = \"nexus\"; s[0] = 'N';` çökebilir; değiştirilebilir kopya için `char s[] = \"nexus\";` yaz.",
        "Fonksiyona geçen dizi işaretçiye dönüşür: parametre `int arr[]` iken `sizeof arr / sizeof arr[0]` eleman sayısını değil işaretçi boyutunu verir; uzunluğu ayrı parametreyle geçir.",
        "`strcpy` ve `strcat` hedef boyutunu bilmez: `char buf[4]; strcpy(buf, \"nexus\");` belleği taşırır; `snprintf(buf, sizeof buf, \"%s\", src)` kullan.",
        "`if (x = 5)` atama yapar ve her zaman doğrudur; karşılaştırma `if (x == 5)` ile yazılır (`gcc -Wall` uyarır).",
        "İşaretli tam sayı taşması tanımsız davranıştır: `INT_MAX + 1` sarmayabilir, derleyici taşma olmadığını varsayıp kodu beklenmedik biçimde iyileştirebilir.",
    ),
    filename="main.c",
    run_cmd="gcc -std=c11 -Wall main.c -o main && ./main",
    toolchain="C derleyicisi: GCC, Clang veya MSVC (Visual Studio Build Tools)",
    comment="//",
    index_base=0,
    snippets={
        "hello": r'''#include <stdio.h>

int main(void) {
    printf("Merhaba, nexus!\n");
    return 0;
}''',
        "fibonacci": r'''#include <stdio.h>

#define COUNT 10

// İlk n Fibonacci sayısını out dizisine yazar.
static void fibonacci(long long *out, int n) {
    long long a = 0, b = 1;
    for (int i = 0; i < n; i++) {
        out[i] = a;
        long long next = a + b;
        a = b;
        b = next;
    }
}

int main(void) {
    long long seq[COUNT];
    fibonacci(seq, COUNT);
    for (int i = 0; i < COUNT; i++) {
        printf("%s%lld", i > 0 ? " " : "", seq[i]);
    }
    printf("\n");
    return 0;
}''',
        "factorial": r'''#include <stdio.h>

static unsigned long long factorial(int n) {
    unsigned long long result = 1;
    for (int i = 2; i <= n; i++) {
        result *= i;
    }
    return result;
}

int main(void) {
    printf("10! = %llu\n", factorial(10));
    return 0;
}''',
        "primes": r'''#include <stdbool.h>
#include <stdio.h>

static bool is_prime(int n) {
    if (n < 2) {
        return false;
    }
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) {
            return false;
        }
    }
    return true;
}

int main(void) {
    bool first = true;
    for (int n = 2; n <= 30; n++) {
        if (is_prime(n)) {
            printf("%s%d", first ? "" : " ", n);
            first = false;
        }
    }
    printf("\n");
    return 0;
}''',
        "fizzbuzz": r'''#include <stdio.h>

int main(void) {
    for (int i = 1; i <= 15; i++) {
        if (i % 15 == 0) {
            printf("FizzBuzz\n");
        } else if (i % 3 == 0) {
            printf("Fizz\n");
        } else if (i % 5 == 0) {
            printf("Buzz\n");
        } else {
            printf("%d\n", i);
        }
    }
    return 0;
}''',
        "reverse": r'''#include <stdio.h>
#include <string.h>

// Metni yerinde ters çevirir.
static void reverse(char *text) {
    size_t len = strlen(text);
    for (size_t i = 0; i < len / 2; i++) {
        char tmp = text[i];
        text[i] = text[len - 1 - i];
        text[len - 1 - i] = tmp;
    }
}

int main(void) {
    char text[] = "nexus";   // değiştirilebilir kopya (dizi)
    reverse(text);
    printf("%s\n", text);
    return 0;
}''',
        "sort": r'''#include <stdio.h>
#include <stdlib.h>

// qsort karşılaştırıcısı: negatif, sıfır ya da pozitif döndürür.
static int compare_ints(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (x > y) - (x < y);
}

int main(void) {
    int numbers[] = {5, 3, 8, 1, 9, 2};
    size_t count = sizeof numbers / sizeof numbers[0];

    qsort(numbers, count, sizeof numbers[0], compare_ints);

    for (size_t i = 0; i < count; i++) {
        printf("%s%d", i > 0 ? " " : "", numbers[i]);
    }
    printf("\n");
    return 0;
}''',
        "wordcount": r'''#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_WORDS 32

typedef struct {
    const char *word;
    int count;
} WordCount;

static int compare_words(const void *a, const void *b) {
    const WordCount *x = a;
    const WordCount *y = b;
    return strcmp(x->word, y->word);
}

int main(void) {
    char text[] = "elma armut elma kiraz armut elma";
    WordCount counts[MAX_WORDS];
    size_t used = 0;

    // strtok metni yerinde böler; kelime işaretçileri text içini gösterir.
    for (char *word = strtok(text, " "); word != NULL; word = strtok(NULL, " ")) {
        size_t i = 0;
        while (i < used && strcmp(counts[i].word, word) != 0) {
            i++;
        }
        if (i == used) {
            if (used == MAX_WORDS) {
                continue;
            }
            counts[used].word = word;
            counts[used].count = 0;
            used++;
        }
        counts[i].count++;
    }

    qsort(counts, used, sizeof counts[0], compare_words);
    for (size_t i = 0; i < used; i++) {
        printf("%s: %d\n", counts[i].word, counts[i].count);
    }
    return 0;
}''',
        "class": r'''#include <stdio.h>

typedef struct {
    const char *name;
    int score;
} Player;

// "Ada: 36 puan" metnini buf içine yazar.
static void player_describe(const Player *player, char *buf, size_t size) {
    snprintf(buf, size, "%s: %d puan", player->name, player->score);
}

int main(void) {
    Player player = {.name = "Ada", .score = 36};
    char text[64];
    player_describe(&player, text, sizeof text);
    printf("%s\n", text);
    return 0;
}''',
        "file": r'''#include <stdio.h>
#include <string.h>

int main(void) {
    FILE *out = fopen("nexus_demo.txt", "w");
    if (out == NULL) {
        perror("nexus_demo.txt");
        return 1;
    }
    fputs("nexus\n", out);
    fclose(out);

    FILE *in = fopen("nexus_demo.txt", "r");
    if (in == NULL) {
        perror("nexus_demo.txt");
        return 1;
    }
    char line[64];
    if (fgets(line, sizeof line, in) != NULL) {
        line[strcspn(line, "\r\n")] = '\0';   // satır sonunu sil
        printf("%s\n", line);
    }
    fclose(in);
    return 0;
}''',
        "error": r'''#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

// Metni tam sayıya çevirir; başarılıysa true döndürür.
static bool parse_int(const char *text, long *out) {
    char *end;
    errno = 0;
    long value = strtol(text, &end, 10);
    if (end == text || *end != '\0' || errno == ERANGE) {
        return false;
    }
    *out = value;
    return true;
}

int main(void) {
    long number;
    if (parse_int("abc", &number)) {
        printf("%ld\n", number);
    } else {
        printf("Hata bulundu\n");
    }
    return 0;
}''',
        "gcd": r'''#include <stdio.h>

static int gcd(int a, int b) {
    while (b != 0) {
        int rest = a % b;
        a = b;
        b = rest;
    }
    return a;
}

int main(void) {
    printf("gcd(48, 18) = %d\n", gcd(48, 18));
    return 0;
}''',
        "binsearch": r'''#include <stdio.h>

// Hedefin indeksini, yoksa -1 döndürür.
static int binary_search(const int *items, int count, int target) {
    int low = 0;
    int high = count - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;   // taşmayı önler
        if (items[mid] == target) {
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

int main(void) {
    const int items[] = {1, 3, 5, 7, 9, 11};
    int count = (int)(sizeof items / sizeof items[0]);
    int index = binary_search(items, count, 7);
    if (index >= 0) {
        printf("Bulundu: indeks %d\n", index);
    } else {
        printf("Bulunamadi\n");
    }
    return 0;
}''',
        "palindrome": r'''#include <stdbool.h>
#include <stdio.h>
#include <string.h>

static bool is_palindrome(const char *text) {
    size_t len = strlen(text);
    for (size_t i = 0; i < len / 2; i++) {
        if (text[i] != text[len - 1 - i]) {
            return false;
        }
    }
    return true;
}

int main(void) {
    const char *word = "kayak";
    if (is_palindrome(word)) {
        printf("%s bir palindrom\n", word);
    } else {
        printf("%s palindrom degil\n", word);
    }
    return 0;
}''',
    },
    notes={
        "sort": "`qsort` karşılaştırıcısında `x - y` taşabilir; `(x > y) - (x < y)` güvenlidir.",
        "error": "C'de istisna yoktur; hatalar dönüş değeri, `errno` ve `strtol`'un bitiş işaretçisiyle denetlenir.",
        "wordcount": "C'de hazır sözlük (map) yoktur, küçük veri için yapı dizisi yeterlidir; MSVC standart `strtok` için C4996 uyarısı verir, `/D_CRT_SECURE_NO_WARNINGS` ile susturulur.",
        "binsearch": "Standart kütüphanedeki `bsearch` (stdlib.h) aynı işi bir karşılaştırma fonksiyonuyla yapar.",
    },
    range_print=r'''#include <stdio.h>

int main(void) {
    for (long long i = @A@; i <= @B@; i++) {
        printf("%lld\n", i);
    }
    return 0;
}''',
    range_sum=r'''#include <stdio.h>

int main(void) {
    long long total = 0;
    for (long long i = @A@; i <= @B@; i++) {
        total += i;
    }
    printf("%lld\n", total);
    return 0;
}''',
    loop_print=r'''#include <stdio.h>

int main(void) {
    for (long long i = @A@; i <= @B@; i++) {
        if (@COND@) {
            printf("%lld\n", i);
        }
    }
    return 0;
}''',
    loop_sum=r'''#include <stdio.h>

int main(void) {
    long long total = 0;
    for (long long i = @A@; i <= @B@; i++) {
        if (@COND@) {
            total += i;
        }
    }
    printf("%lld\n", total);
    return 0;
}''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''// tek satırlık yorum (C99+)
/* çok satırlı
   yorum */''',
        "degisken": r'''int age = 36;
double ratio = 0.75;
char name[] = "Ada";
const char *lang = "C";''',
        "sabit": r'''#define MAX_SIZE 100          // önişlemci sabiti
static const int LIMIT = 10;   // tipli sabit
enum { BUFFER_SIZE = 256 };    // dizi boyutunda kullanılabilir''',
        "fonksiyon": r'''int add(int a, int b) {
    return a + b;
}''',
        "kosul": r'''if (x > 0) {
    printf("pozitif\n");
} else if (x == 0) {
    printf("sifir\n");
} else {
    printf("negatif\n");
}''',
        "dongu_for": r'''for (int i = 0; i < 5; i++) {
    printf("%d\n", i);
}''',
        "dongu_while": r'''while (n > 0) {
    n--;
}
do {
    n++;
} while (n < 3);''',
        "liste": r'''int numbers[] = {1, 2, 3};
size_t count = sizeof numbers / sizeof numbers[0];
int *dyn = malloc(count * sizeof *dyn);   // öbekte dizi (stdlib.h)
free(dyn);''',
        "sozluk": r'''// C'de hazır map yoktur: küçük veri için yapı dizisi kullanılır.
typedef struct { const char *key; int value; } Entry;
Entry ages[] = {{"Ada", 36}, {"Linus", 54}};
for (size_t i = 0; i < sizeof ages / sizeof ages[0]; i++)
    printf("%s %d\n", ages[i].key, ages[i].value);''',
        "metin": r'''char buf[64];
snprintf(buf, sizeof buf, "Merhaba, %s!", name);
size_t len = strlen(buf);                  // string.h
if (strcmp(name, "nexus") == 0) { /* eşit */ }''',
        "sinif": r'''typedef struct {
    double x;
    double y;
} Point;

Point p = {.x = 1.0, .y = 2.0};''',
        "hata": r'''FILE *f = fopen("veri.txt", "r");
if (f == NULL) {
    perror("veri.txt");   // errno'ya göre açıklama yazar
    return 1;
}''',
        "import": r'''#include <stdio.h>     // standart başlık
#include "player.h"    // projedeki başlık''',
        "giris": r'''char name[64];
if (fgets(name, sizeof name, stdin) != NULL) {
    name[strcspn(name, "\n")] = '\0';
}''',
        "lambda": r'''// C'de lambda yoktur; fonksiyon işaretçisi kullanılır.
static int square(int x) { return x * x; }
int (*fn)(int) = square;
printf("%d\n", fn(4));''',
    },
    extras={
        "http_get": r'''// Standart C'de ağ yoktur; yaygın çözüm libcurl: gcc main.c -lcurl
#include <stdio.h>
#include <curl/curl.h>

static size_t on_data(char *data, size_t size, size_t nmemb, void *userdata) {
    size_t *total = userdata;
    (void)data;
    *total += size * nmemb;
    return size * nmemb;
}

int main(void) {
    curl_global_init(CURL_GLOBAL_DEFAULT);
    CURL *curl = curl_easy_init();
    if (curl == NULL) {
        return 1;
    }
    size_t total = 0;
    curl_easy_setopt(curl, CURLOPT_URL, "https://example.com");
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, on_data);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &total);
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 10L);

    CURLcode rc = curl_easy_perform(curl);
    if (rc == CURLE_OK) {
        long status = 0;
        curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);
        printf("%ld %zu\n", status, total);
    } else {
        fprintf(stderr, "Hata: %s\n", curl_easy_strerror(rc));
    }
    curl_easy_cleanup(curl);
    curl_global_cleanup();
    return rc == CURLE_OK ? 0 : 1;
}''',
        "json": r'''// Standart C'de JSON yoktur: yazmak için printf yeter, okumak için
// cJSON gibi küçük bir kütüphane kullanılır. (Metinlerdeki " ve \ kaçışlanmalı.)
#include <stdio.h>

typedef struct {
    const char *name;
    int score;
} Player;

int main(void) {
    const Player players[] = {{"Ada", 36}, {"Linus", 54}};
    size_t count = sizeof players / sizeof players[0];

    printf("[\n");
    for (size_t i = 0; i < count; i++) {
        printf("  {\"name\": \"%s\", \"score\": %d}%s\n",
               players[i].name, players[i].score, i + 1 < count ? "," : "");
    }
    printf("]\n");
    return 0;
}''',
        "db": r'''// SQLite'ın C arayüzü: gcc main.c -lsqlite3
#include <stdio.h>
#include <sqlite3.h>

int main(void) {
    sqlite3 *db;
    if (sqlite3_open(":memory:", &db) != SQLITE_OK) {
        fprintf(stderr, "Hata: %s\n", sqlite3_errmsg(db));
        sqlite3_close(db);
        return 1;
    }
    sqlite3_exec(db, "CREATE TABLE players (name TEXT, score INTEGER)", NULL, NULL, NULL);

    sqlite3_stmt *stmt;
    sqlite3_prepare_v2(db, "INSERT INTO players VALUES (?, ?)", -1, &stmt, NULL);
    sqlite3_bind_text(stmt, 1, "Ada", -1, SQLITE_STATIC);
    sqlite3_bind_int(stmt, 2, 36);
    sqlite3_step(stmt);
    sqlite3_finalize(stmt);

    sqlite3_prepare_v2(db, "SELECT name, score FROM players", -1, &stmt, NULL);
    while (sqlite3_step(stmt) == SQLITE_ROW) {
        printf("%s %d\n", (const char *)sqlite3_column_text(stmt, 0),
               sqlite3_column_int(stmt, 1));
    }
    sqlite3_finalize(stmt);
    sqlite3_close(db);
    return 0;
}''',
        "cli_args": r'''#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {
    if (argc < 2) {
        fprintf(stderr, "Kullanim: %s <isim> [adet]\n", argv[0]);
        return 1;
    }
    long count = argc > 2 ? strtol(argv[2], NULL, 10) : 1;
    for (long i = 0; i < count; i++) {
        printf("Merhaba, %s!\n", argv[1]);
    }
    return 0;
}''',
        "datetime": r'''#include <stdio.h>
#include <time.h>

int main(void) {
    time_t now = time(NULL);
    struct tm today = *localtime(&now);
    char text[32];

    strftime(text, sizeof text, "%d.%m.%Y %H:%M", &today);
    printf("%s\n", text);

    struct tm later = today;
    later.tm_mday += 7;
    mktime(&later);   // taşan günü ay ve yıla dağıtır
    strftime(text, sizeof text, "%Y-%m-%d", &later);
    printf("%s\n", text);
    return 0;
}''',
        "random": r'''#include <stdio.h>
#include <stdlib.h>
#include <time.h>

int main(void) {
    srand((unsigned)time(NULL));   // tohumu bir kez ver
    const char *choices[] = {"tas", "kagit", "makas"};

    printf("%d\n", rand() % 6 + 1);
    printf("%s\n", choices[rand() % 3]);
    return 0;
}''',
        "unit_test": r'''#include <assert.h>
#include <stdio.h>

static int add(int a, int b) {
    return a + b;
}

int main(void) {
    // Not: NDEBUG tanımlıysa assert devre dışı kalır.
    assert(add(2, 3) == 5);
    assert(add(-1, 1) == 0);
    printf("Tum testler gecti\n");
    return 0;
}''',
        "input": r'''#include <stdio.h>
#include <string.h>

int main(void) {
    char name[64];
    printf("Adin: ");
    fflush(stdout);
    if (fgets(name, sizeof name, stdin) == NULL) {
        return 1;
    }
    name[strcspn(name, "\r\n")] = '\0';
    printf("Merhaba, %s!\n", name);
    return 0;
}''',
        "thread": r'''// C11 <threads.h>: glibc 2.28+ ve MSVC (VS 2022 17.8+, /std:c11) destekler;
// olmayan platformlarda POSIX pthreads kullanılır.
#include <stdio.h>
#include <threads.h>

static int work(void *arg) {
    int n = *(int *)arg;
    printf("%d * %d = %d\n", n, n, n * n);
    return 0;
}

int main(void) {
    thrd_t threads[4];
    int values[4] = {1, 2, 3, 4};
    for (int i = 0; i < 4; i++) {
        thrd_create(&threads[i], work, &values[i]);
    }
    for (int i = 0; i < 4; i++) {
        thrd_join(threads[i], NULL);
    }
    return 0;
}''',
        "game_loop": r'''// C11: timespec_get (time.h) ve thrd_sleep (threads.h); MSVC'de /std:c11 gerekir.
#include <stdio.h>
#include <threads.h>
#include <time.h>

static double now_seconds(void) {
    struct timespec ts;
    timespec_get(&ts, TIME_UTC);
    return (double)ts.tv_sec + ts.tv_nsec / 1e9;
}

int main(void) {
    double x = 0.0, speed = 40.0;
    double last = now_seconds();
    const struct timespec frame = {.tv_sec = 0, .tv_nsec = 16666667L};

    for (int i = 0; i < 60; i++) {
        double now = now_seconds();
        double dt = now - last;
        last = now;
        x += speed * dt;               // güncelle
        printf("x = %.2f\n", x);       // çiz
        thrd_sleep(&frame, NULL);      // ~60 FPS
    }
    return 0;
}''',
        "3d": r'''// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
#include <stdio.h>

int main(void) {
    static const int faces[6][4] = {
        {1, 2, 4, 3}, {5, 7, 8, 6}, {1, 5, 6, 2},
        {3, 4, 8, 7}, {1, 3, 7, 5}, {2, 6, 8, 4},
    };
    FILE *f = fopen("cube.obj", "w");
    if (f == NULL) {
        perror("cube.obj");
        return 1;
    }
    for (int x = 0; x <= 1; x++) {
        for (int y = 0; y <= 1; y++) {
            for (int z = 0; z <= 1; z++) {
                fprintf(f, "v %d %d %d\n", x, y, z);
            }
        }
    }
    for (int i = 0; i < 6; i++) {
        fprintf(f, "f %d %d %d %d\n", faces[i][0], faces[i][1], faces[i][2], faces[i][3]);
    }
    fclose(f);
    printf("cube.obj kaydedildi\n");
    return 0;
}''',
    },
    keywords=(
        "auto", "break", "case", "char", "const", "continue", "default", "do", "double", "else",
        "enum", "extern", "float", "for", "goto", "if", "inline", "int", "long", "register",
        "restrict", "return", "short", "signed", "sizeof", "static", "struct", "switch", "typedef",
        "union", "unsigned", "void", "volatile", "while", "_Alignas", "_Alignof", "_Atomic",
        "_Bool", "_Complex", "_Generic", "_Imaginary", "_Noreturn", "_Static_assert",
        "_Thread_local",
        # C23 ile gelenler
        "alignas", "alignof", "bool", "constexpr", "false", "nullptr", "static_assert",
        "thread_local", "true", "typeof", "typeof_unqual", "_BitInt",
    ),
    builtins=(
        "printf", "fprintf", "snprintf", "sprintf", "scanf", "sscanf", "puts", "fputs", "fgets",
        "getchar", "putchar", "fopen", "fclose", "fread", "fwrite", "fseek", "ftell", "fflush",
        "perror", "malloc", "calloc", "realloc", "free", "memcpy", "memmove", "memset", "memcmp",
        "strlen", "strcpy", "strncpy", "strcat", "strcmp", "strncmp", "strchr", "strstr",
        "strtok", "strcspn", "strtol", "strtod", "atoi", "qsort", "bsearch", "abs", "exit",
        "rand", "srand", "time", "clock", "strftime", "localtime", "sqrt", "pow", "assert",
        "isdigit", "isalpha", "toupper", "tolower", "size_t", "FILE", "NULL", "EOF", "errno",
        "stdin", "stdout", "stderr", "int32_t", "int64_t", "uint8_t", "main", "argc", "argv",
        "stdio", "stdlib", "string", "math", "stdbool", "stdint",
    ),
    signatures=(
        "#include <stdio.h>", "#include <stdlib.h>", "#include <string.h>", "#include <stdbool.h>",
        "int main(void)", "printf(", "scanf(", "malloc(", "free(", "typedef struct", "char *", "NULL",
    ),
)
