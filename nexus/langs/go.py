"""Go dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="go",
    name="Go",
    aliases=("golang", "go lang", "go dili"),
    weak_aliases=("go",),
    fence="go",
    year=2009,
    creator="Robert Griesemer, Rob Pike ve Ken Thompson (Google)",
    paradigm="zorunlu (imperative), yapısal, eşzamanlı; sınıf ve kalıtım yerine struct, metot ve arayüzlerle bileşim",
    typing="statik ve güçlü; `:=` ile tip çıkarımı, örtük (yapısal) arayüz uyumu, Go 1.18'den beri jenerikler",
    execution="derlenir: gc derleyicisi kaynak kodu yerel makine koduna çevirir; çıktı, çalışma zamanını da içeren tek bir çalıştırılabilir dosyadır",
    memory="otomatik: eşzamanlı, düşük duraklamalı işaretle-ve-süpür (mark-and-sweep) çöp toplayıcı; kaçış analizi (escape analysis) değişkenin yığında (stack) mı öbekte (heap) mi yaşayacağını derleme anında seçer",
    used_for="bulut altyapısı, mikroservisler, ağ ve web sunucuları, komut satırı araçları, DevOps araçları",
    tooling="go komutu (build / run / test / mod), Go modülleri (go.mod), gofmt (biçim), go vet ve staticcheck (statik analiz), gopls (dil sunucusu), Delve (hata ayıklama)",
    ext=".go",
    version="Go 1.18+",
    card=(
        "Go, Google'da Robert Griesemer, Rob Pike ve Ken Thompson'ın tasarladığı, 2009'da duyurulan "
        "sade sözdizimli ve derlenen bir dildir. Statik ve güçlü tiplidir: `:=` ile tip çıkarımı "
        "yapılır, bir tip bir arayüzün metotlarını taşıyorsa onu örtük olarak sağlar ve Go 1.18'den "
        "beri jenerikler vardır; sınıf ve kalıtım yoktur, yerine struct, metot ve gömme (embedding) "
        "ile bileşim kullanılır. Bellek, eşzamanlı çalışan düşük duraklamalı bir çöp toplayıcıyla "
        "yönetilir; işaretçiler vardır ama işaretçi aritmetiği yoktur. Eşzamanlılık dilin "
        "merkezindedir: `go` ile başlatılan hafif goroutine'ler kanallar (channel) ve `select` ile "
        "haberleşir. İstisna yerine hatalar `error` değeri olarak döndürülür ve `if err != nil` ile "
        "denetlenir. Hızlı derleme, kolay dağıtılan tek dosyalık çıktı ve net/http, encoding/json, testing "
        "gibi paketleri içeren zengin standart kütüphane sayesinde Docker, Kubernetes ve Terraform "
        "gibi bulut altyapısı araçlarının dili olmuştur."
    ),
    pitfalls=(
        "Kullanılmayan import ve yerel değişkenler derleme hatasıdır: `x := 5` yazıp `x`'i hiç kullanmazsan `declared and not used` türünden bir hata alırsın; geçici olarak `_ = x` yazılabilir.",
        "Map gezinme sırası her çalıştırmada rastgeledir: `for k, v := range counts` kararlı çıktı vermez; anahtarları bir dilime toplayıp `sort.Strings(keys)` ile sırala.",
        "`strconv.Atoi(\"abc\")` istisna fırlatmaz, `0` ve bir `error` döndürür; `n, _ := strconv.Atoi(s)` diye hatayı yok saymak sessizce `0` ile devam etmek demektir.",
        "`fmt.Println(a, b)` işlenenlerin arasına her zaman boşluk koyar ve dilimi `[1 2 3]` biçiminde yazar; `fmt.Print(\"x\", 1)` ise `x1` yazar, tam biçim için `fmt.Printf` kullan.",
        "Nil işaretçi taşıyan arayüz nil değildir: `var p *MyErr; var err error = p` sonrasında `err != nil` doğru (true) çıkar; hata yoksa doğrudan `return nil` döndür.",
    ),
    filename="main.go",
    run_cmd="go run main.go",
    toolchain="Go (go.dev)",
    comment="//",
    index_base=0,
    snippets={
        "hello": r'''package main

import "fmt"

func main() {
	fmt.Println("Merhaba, nexus!")
}''',
        "fibonacci": r'''package main

import (
	"fmt"
	"strconv"
	"strings"
)

// fibonacci, ilk n Fibonacci sayısını dilim olarak döndürür.
func fibonacci(n int) []int {
	seq := make([]int, 0, n)
	a, b := 0, 1
	for i := 0; i < n; i++ {
		seq = append(seq, a)
		a, b = b, a+b
	}
	return seq
}

func main() {
	var parts []string
	for _, x := range fibonacci(10) {
		parts = append(parts, strconv.Itoa(x))
	}
	fmt.Println(strings.Join(parts, " "))
}''',
        "factorial": r'''package main

import "fmt"

func factorial(n int) int {
	result := 1
	for i := 2; i <= n; i++ {
		result *= i
	}
	return result
}

func main() {
	fmt.Printf("10! = %d\n", factorial(10))
}''',
        "primes": r'''package main

import (
	"fmt"
	"strconv"
	"strings"
)

func isPrime(n int) bool {
	if n < 2 {
		return false
	}
	for i := 2; i*i <= n; i++ {
		if n%i == 0 {
			return false
		}
	}
	return true
}

func main() {
	var primes []string
	for n := 2; n <= 30; n++ {
		if isPrime(n) {
			primes = append(primes, strconv.Itoa(n))
		}
	}
	fmt.Println(strings.Join(primes, " "))
}''',
        "fizzbuzz": r'''package main

import "fmt"

func main() {
	for i := 1; i <= 15; i++ {
		switch {
		case i%15 == 0:
			fmt.Println("FizzBuzz")
		case i%3 == 0:
			fmt.Println("Fizz")
		case i%5 == 0:
			fmt.Println("Buzz")
		default:
			fmt.Println(i)
		}
	}
}''',
        "reverse": r'''package main

import "fmt"

// reverse, metni bayt değil rune (Unicode karakteri) düzeyinde ters çevirir.
func reverse(s string) string {
	runes := []rune(s)
	for i, j := 0, len(runes)-1; i < j; i, j = i+1, j-1 {
		runes[i], runes[j] = runes[j], runes[i]
	}
	return string(runes)
}

func main() {
	fmt.Println(reverse("nexus"))
}''',
        "sort": r'''package main

import (
	"fmt"
	"sort"
)

func main() {
	numbers := []int{5, 3, 8, 1, 9, 2}
	sort.Ints(numbers)
	for i, n := range numbers {
		if i > 0 {
			fmt.Print(" ")
		}
		fmt.Print(n)
	}
	fmt.Println()
}''',
        "wordcount": r'''package main

import (
	"fmt"
	"sort"
	"strings"
)

func main() {
	text := "elma armut elma kiraz armut elma"
	counts := make(map[string]int)
	for _, word := range strings.Fields(text) {
		counts[word]++
	}

	words := make([]string, 0, len(counts))
	for word := range counts {
		words = append(words, word)
	}
	sort.Strings(words)
	for _, word := range words {
		fmt.Printf("%s: %d\n", word, counts[word])
	}
}''',
        "class": r'''package main

import "fmt"

type Player struct {
	Name  string
	Score int
}

func (p Player) Describe() string {
	return fmt.Sprintf("%s: %d puan", p.Name, p.Score)
}

func main() {
	player := Player{Name: "Ada", Score: 36}
	fmt.Println(player.Describe())
}''',
        "file": r'''package main

import (
	"fmt"
	"log"
	"os"
)

func main() {
	const path = "nexus_demo.txt"
	if err := os.WriteFile(path, []byte("nexus\n"), 0o644); err != nil {
		log.Fatal(err)
	}

	data, err := os.ReadFile(path)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Print(string(data))
}''',
        "error": r'''package main

import (
	"fmt"
	"strconv"
)

func main() {
	number, err := strconv.Atoi("abc")
	if err != nil {
		fmt.Println("Hata bulundu")
		return
	}
	fmt.Println(number)
}''',
        "gcd": r'''package main

import "fmt"

func gcd(a, b int) int {
	for b != 0 {
		a, b = b, a%b
	}
	return a
}

func main() {
	fmt.Printf("gcd(48, 18) = %d\n", gcd(48, 18))
}''',
        "binsearch": r'''package main

import "fmt"

// binarySearch, sıralı dilimde hedefin indeksini, yoksa -1 döndürür.
func binarySearch(items []int, target int) int {
	low, high := 0, len(items)-1
	for low <= high {
		mid := (low + high) / 2
		switch {
		case items[mid] == target:
			return mid
		case items[mid] < target:
			low = mid + 1
		default:
			high = mid - 1
		}
	}
	return -1
}

func main() {
	index := binarySearch([]int{1, 3, 5, 7, 9, 11}, 7)
	if index >= 0 {
		fmt.Printf("Bulundu: indeks %d\n", index)
	} else {
		fmt.Println("Bulunamadi")
	}
}''',
        "palindrome": r'''package main

import "fmt"

func isPalindrome(s string) bool {
	runes := []rune(s)
	for i, j := 0, len(runes)-1; i < j; i, j = i+1, j-1 {
		if runes[i] != runes[j] {
			return false
		}
	}
	return true
}

func main() {
	word := "kayak"
	if isPalindrome(word) {
		fmt.Printf("%s bir palindrom\n", word)
	} else {
		fmt.Printf("%s palindrom degil\n", word)
	}
}''',
    },
    notes={
        "fibonacci": "`fmt.Println` bir dilimi `[0 1 1 2]` biçiminde köşeli parantezle yazar; bu yüzden sayılar `strings.Join` ile birleştirildi.",
        "wordcount": "Map gezinme sırası rastgeledir; alfabetik çıktı için anahtarlar `sort.Strings` ile sıralandı.",
        "class": "Go'da sınıf yoktur: struct + metot kullanılır; büyük harfle başlayan adlar (`Name`, `Describe`) paket dışına açıktır.",
        "error": "Go'da istisna yoktur: hatalar `error` değeri olarak döner; `panic`/`recover` yalnızca gerçekten beklenmedik durumlar içindir.",
        "binsearch": "Standart kütüphanede hazır ikili arama da vardır: `sort.SearchInts` (Go 1.21+ `slices.BinarySearch`).",
    },
    range_print=r'''package main

import "fmt"

func main() {
	for i := @A@; i <= @B@; i++ {
		fmt.Println(i)
	}
}''',
    range_sum=r'''package main

import "fmt"

func main() {
	total := 0
	for i := @A@; i <= @B@; i++ {
		total += i
	}
	fmt.Println(total)
}''',
    loop_print=r'''package main

import "fmt"

func main() {
	for i := @A@; i <= @B@; i++ {
		if @COND@ {
			fmt.Println(i)
		}
	}
}''',
    loop_sum=r'''package main

import "fmt"

func main() {
	total := 0
	for i := @A@; i <= @B@; i++ {
		if @COND@ {
			total += i
		}
	}
	fmt.Println(total)
}''',
    cond_mod="i%@K@ == 0",
    cond_notmod="i%@K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''// tek satırlık yorum
/* çok satırlı
   blok yorum */''',
        "degisken": r'''var name string = "Ada"
var count int // sıfır değeri: 0
age := 36     // kısa bildirim, yalnızca fonksiyon içinde
x, ok := 1.5, true''',
        "sabit": r'''const MaxSize = 100

const (
	Red = iota // iota: 0, 1, 2 ...
	Green
	Blue
)''',
        "fonksiyon": r'''func add(a, b int) int {
	return a + b
}

func divmod(a, b int) (q, r int) {
	return a / b, a % b
}''',
        "kosul": r'''if x > 0 {
	fmt.Println("pozitif")
} else if x == 0 {
	fmt.Println("sifir")
} else {
	fmt.Println("negatif")
}''',
        "dongu_for": r'''for i := 0; i < 5; i++ {
	fmt.Println(i)
}
for index, item := range items {
	fmt.Println(index, item)
}''',
        "dongu_while": r'''// Go'da while yoktur; koşullu for kullanılır.
for n > 0 {
	n--
}''',
        "liste": r'''items := []int{1, 2, 3}
items = append(items, 4)
first, part := items[0], items[1:3]
var fixed [3]int // sabit boyutlu dizi
fmt.Println(len(items), first, part, fixed)''',
        "sozluk": r'''ages := map[string]int{"Ada": 36}
ages["Linus"] = 54
if age, ok := ages["Ada"]; ok {
	fmt.Println(age)
}
delete(ages, "Linus")''',
        "metin": r'''name := "nexus"
msg := fmt.Sprintf("Merhaba, %s!", name)
fmt.Println(msg, len(name), strings.ToUpper(name))
fmt.Println(strings.Contains(name, "ex"), strings.Split("a,b,c", ","))''',
        "sinif": r'''type Point struct {
	X, Y int
}

func (p *Point) Move(dx, dy int) {
	p.X += dx
	p.Y += dy
}''',
        "hata": r'''n, err := strconv.Atoi(text)
if err != nil {
	return fmt.Errorf("sayi okunamadi: %w", err)
}
fmt.Println(n)''',
        "import": r'''import (
	"fmt"
	"strings"

	"example.com/proje/util" // go.mod'daki modül yolundan
)''',
        "giris": r'''reader := bufio.NewReader(os.Stdin)
fmt.Print("Adin: ")
name, _ := reader.ReadString('\n')
name = strings.TrimSpace(name)''',
        "lambda": r'''square := func(x int) int { return x * x }
fmt.Println(square(4))

sort.Slice(people, func(i, j int) bool { return people[i].Age < people[j].Age })''',
    },
    extras={
        "http_get": r'''package main

import (
	"fmt"
	"io"
	"log"
	"net/http"
	"time"
)

func main() {
	client := &http.Client{Timeout: 10 * time.Second}
	resp, err := client.Get("https://example.com")
	if err != nil {
		log.Fatal(err)
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(resp.StatusCode, len(body))
}''',
        "json": r'''package main

import (
	"encoding/json"
	"fmt"
	"log"
)

type Config struct {
	Name  string   `json:"name"`
	Langs int      `json:"langs"`
	Tags  []string `json:"tags,omitempty"`
}

func main() {
	data, err := json.MarshalIndent(Config{Name: "nexus", Langs: 35}, "", "  ")
	if err != nil {
		log.Fatal(err)
	}
	fmt.Println(string(data))

	var parsed Config
	if err := json.Unmarshal(data, &parsed); err != nil {
		log.Fatal(err)
	}
	fmt.Println(parsed.Langs)
}''',
        "async": r'''package main

import (
	"fmt"
	"time"
)

func fetch(name string, delay time.Duration, out chan<- string) {
	time.Sleep(delay)
	out <- name + " bitti"
}

func main() {
	results := make(chan string)
	go fetch("a", 200*time.Millisecond, results)
	go fetch("b", 100*time.Millisecond, results)
	for i := 0; i < 2; i++ {
		fmt.Println(<-results) // önce "b bitti", sonra "a bitti"
	}
}''',
        "web_server": r'''package main

import (
	"fmt"
	"log"
	"net/http"
)

func hello(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "text/plain; charset=utf-8")
	fmt.Fprintln(w, "Merhaba, nexus!")
}

func main() {
	http.HandleFunc("/", hello)
	log.Println("http://127.0.0.1:8080 dinleniyor")
	log.Fatal(http.ListenAndServe("127.0.0.1:8080", nil))
}''',
        "db": r'''package main

// database/sql standart arayüzdür; sürücü ayrıca eklenir:
// go get modernc.org/sqlite (cgo gerektirmeyen saf Go SQLite sürücüsü)

import (
	"database/sql"
	"fmt"
	"log"

	_ "modernc.org/sqlite"
)

func main() {
	db, err := sql.Open("sqlite", ":memory:")
	if err != nil {
		log.Fatal(err)
	}
	defer db.Close()
	// :memory: her bağlantıda ayrı veritabanıdır; tek bağlantıyla çalış.
	db.SetMaxOpenConns(1)

	if _, err := db.Exec("CREATE TABLE players (name TEXT, score INTEGER)"); err != nil {
		log.Fatal(err)
	}
	if _, err := db.Exec("INSERT INTO players VALUES (?, ?)", "Ada", 36); err != nil {
		log.Fatal(err)
	}

	rows, err := db.Query("SELECT name, score FROM players")
	if err != nil {
		log.Fatal(err)
	}
	defer rows.Close()
	for rows.Next() {
		var name string
		var score int
		if err := rows.Scan(&name, &score); err != nil {
			log.Fatal(err)
		}
		fmt.Println(name, score)
	}
	if err := rows.Err(); err != nil {
		log.Fatal(err)
	}
}''',
        "cli_args": r'''package main

import (
	"flag"
	"fmt"
	"os"
)

// Kullanım: go run main.go -count 2 Ada
func main() {
	count := flag.Int("count", 1, "selamlama sayisi")
	flag.Parse()
	if flag.NArg() < 1 {
		fmt.Fprintln(os.Stderr, "kullanim: main [-count N] isim")
		os.Exit(2)
	}
	for i := 0; i < *count; i++ {
		fmt.Printf("Merhaba, %s!\n", flag.Arg(0))
	}
}''',
        "regex": r'''package main

import (
	"fmt"
	"regexp"
	"strconv"
)

func main() {
	re := regexp.MustCompile(`([A-Za-z]+) ([0-9]+)`)
	for _, m := range re.FindAllStringSubmatch("Ada 36, Linus 54", -1) {
		age, _ := strconv.Atoi(m[2])
		fmt.Println(m[1], age)
	}
}''',
        "datetime": r'''package main

import (
	"fmt"
	"time"
)

func main() {
	now := time.Now()
	// Biçim şablonu sabit bir referans tarihtir: 2 Ocak 2006 15:04:05
	fmt.Println(now.Format("02.01.2006 15:04"))
	fmt.Println(now.AddDate(0, 0, 7).Format("2006-01-02"))
	fmt.Println(time.Since(now))
}''',
        "random": r'''package main

import (
	"fmt"
	"math/rand"
	"time"
)

func main() {
	rng := rand.New(rand.NewSource(time.Now().UnixNano()))
	fmt.Println(rng.Intn(6) + 1)

	choices := []string{"tas", "kagit", "makas"}
	fmt.Println(choices[rng.Intn(len(choices))])
}''',
        "unit_test": r'''// add_test.go — "go test" ile çalışır (önce: go mod init ornek).
package main

import "testing"

func add(a, b int) int {
	return a + b
}

func TestAdd(t *testing.T) {
	tests := []struct {
		a, b, want int
	}{
		{2, 3, 5},
		{-1, 1, 0},
	}
	for _, tc := range tests {
		if got := add(tc.a, tc.b); got != tc.want {
			t.Errorf("add(%d, %d) = %d; beklenen %d", tc.a, tc.b, got, tc.want)
		}
	}
}''',
        "input": r'''package main

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

func main() {
	reader := bufio.NewReader(os.Stdin)
	fmt.Print("Adin: ")
	name, _ := reader.ReadString('\n')
	fmt.Printf("Merhaba, %s!\n", strings.TrimSpace(name))
}''',
        "thread": r'''package main

import (
	"fmt"
	"sync"
)

func main() {
	results := make([]int, 5)
	var wg sync.WaitGroup
	for i := 0; i < 5; i++ {
		wg.Add(1)
		go func(n int) {
			defer wg.Done()
			results[n] = n * n // her goroutine yalnızca kendi hücresine yazar
		}(i)
	}
	wg.Wait()
	fmt.Println(results)
}''',
        "game_loop": r'''package main

import (
	"fmt"
	"time"
)

func main() {
	const fps = 60
	ticker := time.NewTicker(time.Second / fps)
	defer ticker.Stop()

	x, speed := 0.0, 40.0
	last := time.Now()
	for frame := 0; frame < 60; frame++ {
		now := <-ticker.C
		dt := now.Sub(last).Seconds()
		last = now
		// güncelle, sonra çiz
		x += speed * dt
		fmt.Printf("kare %d: x = %.2f\n", frame, x)
	}
}''',
        "3d": r'''package main

import (
	"fmt"
	"log"
	"os"
)

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
func main() {
	f, err := os.Create("cube.obj")
	if err != nil {
		log.Fatal(err)
	}
	defer f.Close()

	for _, x := range []int{0, 1} {
		for _, y := range []int{0, 1} {
			for _, z := range []int{0, 1} {
				fmt.Fprintf(f, "v %d %d %d\n", x, y, z)
			}
		}
	}
	faces := [][4]int{{1, 2, 4, 3}, {5, 7, 8, 6}, {1, 5, 6, 2}, {3, 4, 8, 7}, {1, 3, 7, 5}, {2, 6, 8, 4}}
	for _, face := range faces {
		fmt.Fprintf(f, "f %d %d %d %d\n", face[0], face[1], face[2], face[3])
	}
	fmt.Println("cube.obj kaydedildi")
}''',
    },
    keywords=(
        "break", "case", "chan", "const", "continue", "default", "defer", "else", "fallthrough",
        "for", "func", "go", "goto", "if", "import", "interface", "map", "package", "range",
        "return", "select", "struct", "switch", "type", "var",
    ),
    builtins=(
        "append", "cap", "clear", "close", "complex", "copy", "delete", "imag", "len", "make",
        "max", "min", "new", "panic", "print", "println", "real", "recover",
        "bool", "byte", "rune", "int", "int32", "int64", "uint", "uint8", "uintptr", "float32",
        "float64", "string", "error", "any", "comparable", "nil", "true", "false", "iota",
        "fmt", "os", "io", "bufio", "strings", "strconv", "sort", "errors", "time", "sync",
        "context", "http", "json", "math", "rand", "regexp", "testing", "log", "flag", "bytes",
        "filepath", "Println", "Printf", "Sprintf", "Errorf", "Atoi", "Itoa", "ReadFile",
        "WriteFile", "Join", "Split", "Fields", "TrimSpace", "WaitGroup", "Mutex",
    ),
    signatures=(
        "package main", "func main()", "fmt.Println(", "fmt.Printf(", "err != nil", "if err := ",
        "func (", "go func(", "make(chan ", ":= range ", "map[string]", "[]string{",
    ),
)
