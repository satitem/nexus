"""C++ dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="cpp",
    name="C++",
    aliases=("c++", "cpp", "cplusplus", "c plus plus", "cxx"),
    weak_aliases=(),
    fence="cpp",
    year=1985,
    creator="Bjarne Stroustrup (Bell Labs); bugün ISO C++ komitesi (WG21) geliştiriyor",
    paradigm="çok paradigmalı: prosedürel, nesne yönelimli, genel (şablonlar), fonksiyonel öğeler",
    typing="statik ve güçlü (C'den kalma örtük sayısal dönüşümlerle); `auto` tip çıkarımı, şablonlar",
    execution="derlenir: kaynak kod doğrudan yerel makine koduna çevrilir (sanal makine yok)",
    memory="çöp toplayıcı yok: kapsama bağlı deterministik ömür, RAII ve akıllı işaretçiler "
           "(`std::unique_ptr`, `std::shared_ptr`)",
    used_for="oyun motorları, sistem yazılımı, tarayıcılar, veritabanları, gömülü sistemler, "
             "yüksek başarımlı hesaplama, finans",
    tooling="GCC (g++), Clang, MSVC derleyicileri; CMake (derleme), vcpkg / Conan (paket), "
            "GoogleTest (test), clang-format / clang-tidy",
    ext=".cpp",
    version="C++17 (ISO/IEC 14882:2017)",
    card=(
        "C++, Bjarne Stroustrup'un 1979'da Bell Labs'te \"C with Classes\" adıyla başlattığı ve "
        "1985'te yayımladığı, C ile büyük ölçüde uyumlu, doğrudan makine koduna derlenen çok "
        "paradigmalı bir dildir. Statik ve güçlü tiplidir; ancak C'den kalma örtük sayısal "
        "dönüşümler vardır, şablonlar (templates) derleme anında tip güvenli genel kod üretir. "
        "Çöp toplayıcı yoktur: nesnelerin ömrü kapsama bağlıdır, RAII ilkesiyle yıkıcılar "
        "kaynakları otomatik bırakır, dinamik bellek için `std::unique_ptr` ve `std::shared_ptr` "
        "gibi akıllı işaretçiler kullanılır. C++11'den beri standart bir bellek modeli ile "
        "`std::thread`, `std::mutex` ve `std::async` gibi eşzamanlılık araçları dilin parçasıdır. "
        "Standart kütüphane (STL) kapsayıcılar, algoritmalar ve yineleyiciler sunar; ISO standardı "
        "C++11'den beri üç yılda bir yenilenir (C++14, 17, 20, 23). Hız ve donanım denetimi "
        "gereken oyun motorları (Unreal), tarayıcılar, veritabanları ve gömülü sistemlerde yaygındır."
    ),
    pitfalls=(
        "`std::map` anahtarları sıralı tutan bir ağaçtır (`O(log n)`); sıra gerekmiyorsa hash tabanlı "
        "`std::unordered_map` daha hızlıdır ama onun gezinme sırası belirsizdir.",
        "`std::stoi(\"abc\")` hata kodu döndürmez, `std::invalid_argument` fırlatır (taşmada "
        "`std::out_of_range`); yakalanmazsa program `std::terminate` ile sonlanır.",
        "`counts[key]` okuma gibi görünse de anahtar yoksa varsayılan değerle yeni öğe ekler; "
        "yalnızca bakmak için `counts.find(key)` veya `counts.count(key)` kullan.",
        "Tanımsız davranış: `v[10]` gibi sınır dışı erişim ya da işaretli tamsayı taşması uyarısız "
        "bozuk sonuç verebilir; denetimli erişim için `v.at(10)` istisna fırlatır.",
        "`v.size()` işaretsizdir (`std::size_t`): boş vektörde `v.size() - 1` sıfırın altına inmez, "
        "çok büyük bir sayıya taşar.",
    ),
    filename="main.cpp",
    run_cmd="g++ -std=c++17 main.cpp -o main && ./main",
    toolchain="C++17 derleyicisi: GCC (g++), Clang (clang++) veya MSVC (cl /std:c++17 /EHsc)",
    comment="//",
    index_base=0,
    snippets={
        "hello": r'''#include <iostream>

int main() {
    std::cout << "Merhaba, nexus!\n";
}''',
        "fibonacci": r'''#include <iostream>
#include <utility>
#include <vector>

// İlk n Fibonacci sayısını döndürür.
std::vector<long long> fibonacci(int n) {
    std::vector<long long> seq;
    long long a = 0;
    long long b = 1;
    for (int i = 0; i < n; ++i) {
        seq.push_back(a);
        a = std::exchange(b, a + b);
    }
    return seq;
}

int main() {
    const char* sep = "";
    for (long long value : fibonacci(10)) {
        std::cout << sep << value;
        sep = " ";
    }
    std::cout << '\n';
}''',
        "factorial": r'''#include <iostream>

constexpr unsigned long long factorial(int n) {
    unsigned long long result = 1;
    for (int i = 2; i <= n; ++i) {
        result *= i;
    }
    return result;
}

int main() {
    std::cout << "10! = " << factorial(10) << '\n';
}''',
        "primes": r'''#include <iostream>

bool is_prime(int n) {
    if (n < 2) {
        return false;
    }
    for (int i = 2; i * i <= n; ++i) {
        if (n % i == 0) {
            return false;
        }
    }
    return true;
}

int main() {
    const char* sep = "";
    for (int n = 2; n <= 30; ++n) {
        if (is_prime(n)) {
            std::cout << sep << n;
            sep = " ";
        }
    }
    std::cout << '\n';
}''',
        "fizzbuzz": r'''#include <iostream>

int main() {
    for (int i = 1; i <= 15; ++i) {
        if (i % 15 == 0) {
            std::cout << "FizzBuzz\n";
        } else if (i % 3 == 0) {
            std::cout << "Fizz\n";
        } else if (i % 5 == 0) {
            std::cout << "Buzz\n";
        } else {
            std::cout << i << '\n';
        }
    }
}''',
        "reverse": r'''#include <algorithm>
#include <iostream>
#include <string>

int main() {
    std::string text = "nexus";
    std::reverse(text.begin(), text.end());
    std::cout << text << '\n';
}''',
        "sort": r'''#include <algorithm>
#include <iostream>
#include <vector>

int main() {
    std::vector<int> numbers{5, 3, 8, 1, 9, 2};
    std::sort(numbers.begin(), numbers.end());

    const char* sep = "";
    for (int n : numbers) {
        std::cout << sep << n;
        sep = " ";
    }
    std::cout << '\n';
}''',
        "wordcount": r'''#include <iostream>
#include <map>
#include <sstream>
#include <string>

int main() {
    const std::string text = "elma armut elma kiraz armut elma";
    std::map<std::string, int> counts;  // anahtarlar sıralı tutulur

    std::istringstream words(text);
    std::string word;
    while (words >> word) {
        ++counts[word];
    }

    for (const auto& [name, count] : counts) {
        std::cout << name << ": " << count << '\n';
    }
}''',
        "class": r'''#include <iostream>
#include <string>
#include <utility>

class Player {
public:
    Player(std::string name, int score) : name_(std::move(name)), score_(score) {}

    std::string describe() const {
        return name_ + ": " + std::to_string(score_) + " puan";
    }

private:
    std::string name_;
    int score_;
};

int main() {
    const Player player("Ada", 36);
    std::cout << player.describe() << '\n';
}''',
        "file": r'''#include <fstream>
#include <iostream>
#include <string>

int main() {
    {
        std::ofstream out("nexus_demo.txt");
        if (!out) {
            std::cerr << "Dosya acilamadi\n";
            return 1;
        }
        out << "nexus\n";
    }  // kapsam bitince dosya kapanır (RAII)

    std::ifstream in("nexus_demo.txt");
    std::string line;
    if (std::getline(in, line)) {
        std::cout << line << '\n';
    }
}''',
        "error": r'''#include <iostream>
#include <stdexcept>
#include <string>

int main() {
    try {
        const int number = std::stoi("abc");
        std::cout << number << '\n';
    } catch (const std::invalid_argument&) {
        std::cout << "Hata bulundu\n";
    } catch (const std::out_of_range&) {
        std::cout << "Sayi cok buyuk\n";
    }
}''',
        "gcd": r'''#include <iostream>

int gcd(int a, int b) {
    while (b != 0) {
        const int rest = a % b;
        a = b;
        b = rest;
    }
    return a;
}

int main() {
    std::cout << "gcd(48, 18) = " << gcd(48, 18) << '\n';
}''',
        "binsearch": r'''#include <iostream>
#include <vector>

int binary_search_index(const std::vector<int>& items, int target) {
    int low = 0;
    int high = static_cast<int>(items.size()) - 1;
    while (low <= high) {
        const int mid = low + (high - low) / 2;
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

int main() {
    const std::vector<int> items{1, 3, 5, 7, 9, 11};
    const int index = binary_search_index(items, 7);
    if (index >= 0) {
        std::cout << "Bulundu: indeks " << index << '\n';
    } else {
        std::cout << "Bulunamadi\n";
    }
}''',
        "palindrome": r'''#include <algorithm>
#include <iostream>
#include <string>

bool is_palindrome(const std::string& text) {
    return std::equal(text.begin(), text.end(), text.rbegin());
}

int main() {
    const std::string word = "kayak";
    if (is_palindrome(word)) {
        std::cout << word << " bir palindrom\n";
    } else {
        std::cout << word << " palindrom degil\n";
    }
}''',
    },
    notes={
        "wordcount": "`std::map` anahtarları sıralı tuttuğu için ayrıca sıralama gerekmez.",
        "file": "`std::ofstream` kapsam sonunda yıkıcısıyla dosyayı kendiliğinden kapatır (RAII).",
        "gcd": "C++17'den beri `<numeric>` başlığındaki `std::gcd(48, 18)` aynı işi hazır yapar.",
        "binsearch": "Hazır çözüm: `<algorithm>` içindeki `std::lower_bound` konumu, "
                     "`std::binary_search` var/yok bilgisini verir.",
    },
    range_print=r'''#include <iostream>

int main() {
    for (long long i = @A@; i <= @B@; ++i) {
        std::cout << i << '\n';
    }
}''',
    range_sum=r'''#include <iostream>

int main() {
    long long total = 0;
    for (long long i = @A@; i <= @B@; ++i) {
        total += i;
    }
    std::cout << total << '\n';
}''',
    loop_print=r'''#include <iostream>

int main() {
    for (long long i = @A@; i <= @B@; ++i) {
        if (@COND@) {
            std::cout << i << '\n';
        }
    }
}''',
    loop_sum=r'''#include <iostream>

int main() {
    long long total = 0;
    for (long long i = @A@; i <= @B@; ++i) {
        if (@COND@) {
            total += i;
        }
    }
    std::cout << total << '\n';
}''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''// tek satırlık yorum
/* çok satırlı
   yorum */''',
        "degisken": r'''std::string name = "Ada";  // #include <string>
int age = 36;
double ratio{0.75};        // süslü parantezle başlatma
auto count = 10;           // tip çıkarımı: int''',
        "sabit": r'''const int max_size = 100;
constexpr double pi = 3.14159;  // derleme anında bilinen sabit''',
        "fonksiyon": r'''int add(int a, int b = 0) {
    return a + b;
}

template <typename T>
T max_of(T a, T b) { return a > b ? a : b; }  // şablon (generic) fonksiyon''',
        "kosul": r'''if (x > 0) {
    std::cout << "pozitif\n";
} else if (x == 0) {
    std::cout << "sifir\n";
}
const char* sign = x >= 0 ? "arti" : "eksi";  // üçlü işleç''',
        "dongu_for": r'''for (int i = 0; i < 5; ++i) {
    std::cout << i << '\n';
}
for (const auto& item : items) {  // aralık tabanlı for
    std::cout << item << '\n';
}''',
        "dongu_while": r'''while (n > 0) {
    --n;
}
do {
    ++tries;
} while (tries < 3);''',
        "liste": r'''std::vector<int> items{1, 2, 3};    // #include <vector>
items.push_back(4);
int first = items[0];                // denetimsiz; items.at(0) denetimli
std::array<int, 3> fixed{5, 3, 8};   // sabit boyutlu dizi, #include <array>
std::size_t size = items.size();''',
        "sozluk": r'''std::map<std::string, int> ages{{"Ada", 36}};  // sıralı; hash için std::unordered_map
ages["Linus"] = 54;
if (auto it = ages.find("Ada"); it != ages.end()) std::cout << it->second << '\n';
for (const auto& [name, age] : ages) {
    std::cout << name << ' ' << age << '\n';
}''',
        "metin": r'''std::string name = "nexus";
std::string greeting = "Merhaba, " + name + "!";
std::cout << name.size() << ' ' << name.substr(0, 3) << '\n';
auto pos = name.find('x');           // bulunamazsa std::string::npos
std::string number = std::to_string(42);''',
        "sinif": r'''class Point {
public:
    Point(int x, int y) : x_(x), y_(y) {}
    int x() const { return x_; }
private:
    int x_, y_;
};''',
        "hata": r'''try {
    int value = std::stoi(text);
} catch (const std::invalid_argument& e) {
    std::cout << "Hata: " << e.what() << '\n';
}
throw std::runtime_error("gecersiz deger");  // #include <stdexcept>''',
        "import": r'''#include <iostream>    // standart kütüphane başlığı
#include "player.h"    // projedeki başlık dosyası
using std::cout;       // tek bir adı kapsama al
namespace fs = std::filesystem;  // ad alanı takma adı''',
        "giris": r'''std::string name;
std::getline(std::cin, name);  // bütün satırı okur
int age = 0;
std::cin >> age;               // boşluğa kadar okur''',
        "lambda": r'''auto square = [](int x) { return x * x; };
std::cout << square(4) << '\n';
int factor = 3;
auto scale = [factor](int x) { return x * factor; };  // değerle yakalama
std::sort(v.begin(), v.end(), [](int a, int b) { return a > b; });''',
    },
    extras={
        "http_get": r'''// Standart kütüphanede HTTP yoktur; bağımlılık: libcurl (g++ main.cpp -lcurl)
#include <curl/curl.h>
#include <iostream>
#include <string>

static size_t write_body(char* data, size_t size, size_t count, void* user) {
    static_cast<std::string*>(user)->append(data, size * count);
    return size * count;
}

int main() {
    curl_global_init(CURL_GLOBAL_DEFAULT);
    CURL* curl = curl_easy_init();
    if (!curl) {
        return 1;
    }

    std::string body;
    curl_easy_setopt(curl, CURLOPT_URL, "https://example.com");
    curl_easy_setopt(curl, CURLOPT_TIMEOUT, 10L);
    curl_easy_setopt(curl, CURLOPT_WRITEFUNCTION, write_body);
    curl_easy_setopt(curl, CURLOPT_WRITEDATA, &body);

    const CURLcode rc = curl_easy_perform(curl);
    long status = 0;
    curl_easy_getinfo(curl, CURLINFO_RESPONSE_CODE, &status);
    curl_easy_cleanup(curl);
    curl_global_cleanup();

    if (rc != CURLE_OK) {
        std::cerr << "Hata: " << curl_easy_strerror(rc) << '\n';
        return 1;
    }
    std::cout << status << ' ' << body.size() << '\n';
}''',
        "json": r'''// Standart kütüphanede JSON yoktur; bağımlılık: nlohmann/json (tek başlık dosyası)
#include <iostream>
#include <nlohmann/json.hpp>
#include <string>

using json = nlohmann::json;

int main() {
    const json data = {{"name", "nexus"}, {"langs", 35}};
    const std::string text = data.dump(2);
    std::cout << text << '\n';

    const json parsed = json::parse(text);
    std::cout << parsed["langs"].get<int>() << '\n';
}''',
        "async": r'''#include <chrono>
#include <future>
#include <iostream>
#include <string>
#include <thread>

std::string fetch(const std::string& name, int delay_ms) {
    std::this_thread::sleep_for(std::chrono::milliseconds(delay_ms));
    return name + " bitti";
}

int main() {
    auto a = std::async(std::launch::async, fetch, "a", 200);
    auto b = std::async(std::launch::async, fetch, "b", 100);
    std::cout << a.get() << ", " << b.get() << '\n';  // get() sonucu bekler
}''',
        "web_server": r'''// Standart kütüphanede HTTP sunucusu yoktur; bağımlılık: cpp-httplib (tek başlık: httplib.h)
#include <iostream>
#include "httplib.h"

int main() {
    httplib::Server server;
    server.Get("/", [](const httplib::Request&, httplib::Response& res) {
        res.set_content("Merhaba, nexus!", "text/plain; charset=utf-8");
    });
    std::cout << "http://127.0.0.1:8080 dinleniyor\n";
    server.listen("127.0.0.1", 8080);
}''',
        "db": r'''// Bağımlılık: SQLite C kütüphanesi (g++ main.cpp -lsqlite3)
#include <iostream>
#include <sqlite3.h>

int main() {
    sqlite3* db = nullptr;
    if (sqlite3_open(":memory:", &db) != SQLITE_OK) {
        return 1;
    }
    sqlite3_exec(db, "CREATE TABLE players (name TEXT, score INTEGER)", nullptr, nullptr, nullptr);

    sqlite3_stmt* insert = nullptr;
    sqlite3_prepare_v2(db, "INSERT INTO players VALUES (?, ?)", -1, &insert, nullptr);
    sqlite3_bind_text(insert, 1, "Ada", -1, SQLITE_STATIC);
    sqlite3_bind_int(insert, 2, 36);
    sqlite3_step(insert);
    sqlite3_finalize(insert);

    sqlite3_stmt* query = nullptr;
    sqlite3_prepare_v2(db, "SELECT name, score FROM players", -1, &query, nullptr);
    while (sqlite3_step(query) == SQLITE_ROW) {
        const auto* name = reinterpret_cast<const char*>(sqlite3_column_text(query, 0));
        std::cout << name << ' ' << sqlite3_column_int(query, 1) << '\n';
    }
    sqlite3_finalize(query);
    sqlite3_close(db);
}''',
        "cli_args": r'''#include <iostream>
#include <string>

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "Kullanim: " << argv[0] << " <isim> [adet]\n";
        return 1;
    }
    const std::string name = argv[1];
    const int count = argc > 2 ? std::stoi(argv[2]) : 1;
    for (int i = 0; i < count; ++i) {
        std::cout << "Merhaba, " << name << "!\n";
    }
}''',
        "regex": r'''#include <iostream>
#include <regex>
#include <string>

int main() {
    const std::string text = "Ada 36, Linus 54";
    const std::regex pattern(R"(([A-Za-z]+) ([0-9]+))");
    for (std::sregex_iterator it(text.begin(), text.end(), pattern), end; it != end; ++it) {
        const std::smatch& match = *it;
        std::cout << match[1].str() << ' ' << std::stoi(match[2].str()) << '\n';
    }
}''',
        "datetime": r'''#include <chrono>
#include <ctime>
#include <iomanip>
#include <iostream>

int main() {
    using std::chrono::system_clock;
    const auto now = system_clock::now();
    const std::time_t t = system_clock::to_time_t(now);
    // std::localtime iş parçacığı güvenli değildir; MSVC burada C4996 uyarısı verir.
    std::cout << std::put_time(std::localtime(&t), "%d.%m.%Y %H:%M") << '\n';

    const std::time_t next_week = system_clock::to_time_t(now + std::chrono::hours(24 * 7));
    std::cout << std::put_time(std::localtime(&next_week), "%Y-%m-%d") << '\n';
}''',
        "random": r'''#include <iostream>
#include <random>
#include <string>
#include <vector>

int main() {
    std::random_device seed;
    std::mt19937 gen(seed());
    std::uniform_int_distribution<int> die(1, 6);
    std::cout << die(gen) << '\n';

    const std::vector<std::string> choices{"tas", "kagit", "makas"};
    std::uniform_int_distribution<std::size_t> pick(0, choices.size() - 1);
    std::cout << choices[pick(gen)] << '\n';
}''',
        "unit_test": r'''// Yalnızca standart kütüphane; büyük projelerde GoogleTest veya Catch2 kullanılır.
#include <cassert>
#include <iostream>

int add(int a, int b) {
    return a + b;
}

int main() {
    assert(add(2, 3) == 5);  // NDEBUG tanımlıysa assert devre dışı kalır
    assert(add(-1, 1) == 0);
    std::cout << "Tum testler gecti\n";
}''',
        "input": r'''#include <iostream>
#include <string>

int main() {
    std::cout << "Adin: ";
    std::string name;
    std::getline(std::cin, name);
    std::cout << "Merhaba, " << name << "!\n";
}''',
        "thread": r'''#include <iostream>
#include <mutex>
#include <thread>
#include <vector>

int main() {
    std::mutex mtx;
    long long total = 0;
    std::vector<std::thread> workers;

    for (int id = 0; id < 4; ++id) {
        workers.emplace_back([&mtx, &total, id] {
            long long local = 0;
            for (int i = id * 250; i < (id + 1) * 250; ++i) {
                local += i;
            }
            std::lock_guard<std::mutex> lock(mtx);  // paylaşılan veriye tek iş parçacığı
            total += local;
        });
    }
    for (auto& worker : workers) {
        worker.join();
    }
    std::cout << "toplam = " << total << '\n';
}''',
        "game_loop": r'''#include <chrono>
#include <iostream>
#include <thread>

int main() {
    using Clock = std::chrono::steady_clock;
    double x = 0.0;
    const double speed = 40.0;
    auto last = Clock::now();

    for (int frame = 0; frame < 60; ++frame) {
        const auto now = Clock::now();
        const double dt = std::chrono::duration<double>(now - last).count();
        last = now;
        x += speed * dt;                    // güncelle
        std::cout << "x = " << x << '\n';   // çiz
        std::this_thread::sleep_for(std::chrono::milliseconds(16));  // ~60 FPS
    }
}''',
        "3d": r'''// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
#include <array>
#include <fstream>
#include <iostream>

int main() {
    std::ofstream out("cube.obj");
    for (int x = 0; x <= 1; ++x) {
        for (int y = 0; y <= 1; ++y) {
            for (int z = 0; z <= 1; ++z) {
                out << "v " << x << ' ' << y << ' ' << z << '\n';
            }
        }
    }

    const std::array<std::array<int, 4>, 6> faces{{
        {1, 2, 4, 3}, {5, 7, 8, 6}, {1, 5, 6, 2}, {3, 4, 8, 7}, {1, 3, 7, 5}, {2, 6, 8, 4},
    }};
    for (const auto& face : faces) {
        out << "f " << face[0] << ' ' << face[1] << ' ' << face[2] << ' ' << face[3] << '\n';
    }
    std::cout << "cube.obj kaydedildi\n";
}''',
    },
    keywords=(
        "alignas", "alignof", "and", "and_eq", "asm", "auto", "bitand", "bitor", "bool", "break",
        "case", "catch", "char", "char8_t", "char16_t", "char32_t", "class", "compl", "concept",
        "const", "consteval", "constexpr", "constinit", "const_cast", "continue", "co_await",
        "co_return", "co_yield", "decltype", "default", "delete", "do", "double", "dynamic_cast",
        "else", "enum", "explicit", "export", "extern", "false", "float", "for", "friend", "goto",
        "if", "inline", "int", "long", "mutable", "namespace", "new", "noexcept", "not", "not_eq",
        "nullptr", "operator", "or", "or_eq", "private", "protected", "public", "register",
        "reinterpret_cast", "requires", "return", "short", "signed", "sizeof", "static",
        "static_assert", "static_cast", "struct", "switch", "template", "this", "thread_local",
        "throw", "true", "try", "typedef", "typeid", "typename", "union", "unsigned", "using",
        "virtual", "void", "volatile", "wchar_t", "while", "xor", "xor_eq", "override", "final",
    ),
    builtins=(
        "std", "main", "cout", "cin", "cerr", "endl", "string", "string_view", "vector", "array",
        "map", "unordered_map", "set", "unordered_set", "deque", "list", "queue", "stack",
        "priority_queue", "pair", "tuple", "optional", "variant", "unique_ptr", "shared_ptr",
        "weak_ptr", "make_unique", "make_shared", "move", "forward", "swap", "sort", "find",
        "reverse", "accumulate", "transform", "min", "max", "size_t", "int64_t", "uint8_t",
        "printf", "getline", "to_string", "stoi", "stod", "thread", "mutex", "lock_guard",
        "async", "future", "chrono", "function", "exception", "runtime_error", "invalid_argument",
        "out_of_range", "push_back", "emplace_back", "begin", "end", "size", "iostream",
        "fstream", "ifstream", "ofstream", "sstream", "stringstream", "algorithm", "numeric",
        "filesystem", "regex", "iterator", "memory", "cstdint",
    ),
    signatures=(
        "#include <iostream>", "std::cout", "cout <<", "using namespace std", "std::string",
        "std::vector<", "template <typename", "nullptr", "public:", "#include <string>",
        "std::endl", "->second",
    ),
)
