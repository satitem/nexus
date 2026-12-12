"""Kotlin dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="kotlin",
    name="Kotlin",
    aliases=("kotlin",),
    weak_aliases=("kt",),
    fence="kotlin",
    year=2011,
    creator="JetBrains (baş tasarımcı Andrey Breslav)",
    paradigm="çok paradigmalı: nesne yönelimli, fonksiyonel, prosedürel",
    typing="statik ve güçlü; tip çıkarımı, tipe gömülü null güvenliği (`String` / `String?`)",
    execution="derlenir: JVM bayt koduna; Kotlin/JS, Kotlin/Wasm ve Kotlin/Native ile JavaScript, Wasm ve yerel makine koduna",
    memory="otomatik: JVM'de çöp toplayıcı; Kotlin/Native'de kendi izleyici çöp toplayıcısı",
    used_for="Android uygulamaları, sunucu tarafı (Ktor, Spring), çok platformlu (KMP) uygulamalar, Gradle betikleri",
    tooling="Gradle (Kotlin DSL) / Maven, IntelliJ IDEA ve Android Studio, kotlinc, kotlin.test + JUnit (test), ktlint / detekt (biçim, analiz)",
    ext=".kt",
    version="Kotlin 1.9+ (Kotlin/JVM)",
    card=(
        "Kotlin, JetBrains'in geliştirdiği; 2011'de duyurulan, 2016'da 1.0 sürümüyle kararlı hale gelen "
        "statik tipli, çok paradigmalı bir dildir. Esas olarak JVM bayt koduna derlenir ve Java ile "
        "iki yönlü tam uyumlu çalışır; Kotlin Multiplatform ile JavaScript, Wasm ve yerel (Native) "
        "hedeflere de derlenebilir. Tip sistemi güçlü tip çıkarımı yapar ve null güvenliğini tipe gömer: "
        "`String` null olamaz, `String?` olabilir; `?.`, `?:` ve akıllı dönüşümler (smart cast) "
        "NullPointerException riskini derleme anında azaltır. JVM'de bellek çöp toplayıcıyla yönetilir; "
        "Kotlin/Native'in kendi izleyici çöp toplayıcısı vardır. Eşzamanlılıkta dil `suspend` "
        "fonksiyonlarını sunar, kotlinx.coroutines kütüphanesi bunun üzerine hafif eşyordamlar, Flow ve "
        "yapılandırılmış eşzamanlılık kurar; Java iş parçacıkları da doğrudan kullanılabilir. Google "
        "2019'dan beri Android için Kotlin'i öncelikli dil olarak önerir; sunucu tarafında Ktor ve "
        "Spring yaygındır ve tüm Java / Maven Central ekosistemi kullanılabilir."
    ),
    pitfalls=(
        "`!!` işleci null denetimini susturur: `val n = ages[\"Can\"]!!` anahtar yoksa NullPointerException fırlatır; `ages[\"Can\"] ?: 0` ya da `getOrDefault` kullan.",
        "`\"abc\".toInt()` NumberFormatException fırlatır; geçersiz girdi beklenen yerde `\"abc\".toIntOrNull()` null döndürür, `?:` ile varsayılan ver.",
        "`0..n` aralığı üst sınırı da içerir: `for (i in 0..list.size) println(list[i])` son adımda IndexOutOfBoundsException verir; `0 until list.size` ya da `list.indices` kullan.",
        "`listOf` salt okunur bir `List` döndürür ve `add` metodu yoktur: `listOf(1, 2).add(3)` derlenmez; değiştirilebilir koleksiyon için `mutableListOf` kullan.",
        "`Int` taşması sessizdir: `Int.MAX_VALUE + 1` sonucu `-2147483648` olur; büyük toplamlar için `Long` (`0L`) ya da `Math.addExact` kullan.",
    ),
    filename="main.kt",
    run_cmd="kotlinc main.kt -include-runtime -d main.jar && java -jar main.jar",
    toolchain="Kotlin derleyicisi (kotlinc) + JDK 11+",
    comment="//",
    index_base=0,
    snippets={
        "hello": '''fun main() {
    println("Merhaba, nexus!")
}''',
        "fibonacci": '''// Fibonacci sayılarını tembel (lazy) bir dizi olarak üretir.
fun fibonacci(): Sequence<Long> =
    generateSequence(0L to 1L) { (a, b) -> b to a + b }.map { it.first }

fun main() {
    println(fibonacci().take(10).joinToString(" "))
}''',
        "factorial": '''fun factorial(n: Int): Long = (2..n).fold(1L) { acc, i -> acc * i }

fun main() {
    println("10! = ${factorial(10)}")
}''',
        "primes": '''fun isPrime(n: Int): Boolean {
    if (n < 2) return false
    var i = 2
    while (i * i <= n) {
        if (n % i == 0) return false
        i++
    }
    return true
}

fun main() {
    println((2..30).filter(::isPrime).joinToString(" "))
}''',
        "fizzbuzz": '''fun main() {
    for (i in 1..15) {
        val line = when {
            i % 15 == 0 -> "FizzBuzz"
            i % 3 == 0 -> "Fizz"
            i % 5 == 0 -> "Buzz"
            else -> i.toString()
        }
        println(line)
    }
}''',
        "reverse": '''fun main() {
    val text = "nexus"
    println(text.reversed())
}''',
        "sort": '''fun main() {
    val numbers = mutableListOf(5, 3, 8, 1, 9, 2)
    numbers.sort()
    println(numbers.joinToString(" "))
}''',
        "wordcount": '''fun main() {
    val text = "elma armut elma kiraz armut elma"
    val counts = text.split(" ").groupingBy { it }.eachCount().toSortedMap()
    for ((word, count) in counts) {
        println("$word: $count")
    }
}''',
        "class": '''class Player(val name: String, val score: Int) {
    fun describe(): String = "$name: $score puan"
}

fun main() {
    val player = Player("Ada", 36)
    println(player.describe())
}''',
        "file": '''import java.io.File

fun main() {
    val file = File("nexus_demo.txt")
    file.writeText("nexus\\n")
    println(file.readText().trim())
}''',
        "error": '''fun main() {
    try {
        val number = "abc".toInt()
        println(number)
    } catch (e: NumberFormatException) {
        println("Hata bulundu")
    }
}''',
        "gcd": '''tailrec fun gcd(a: Int, b: Int): Int = if (b == 0) a else gcd(b, a % b)

fun main() {
    println("gcd(48, 18) = ${gcd(48, 18)}")
}''',
        "binsearch": '''fun binarySearch(items: List<Int>, target: Int): Int {
    var low = 0
    var high = items.size - 1
    while (low <= high) {
        val mid = (low + high) / 2
        when {
            items[mid] == target -> return mid
            items[mid] < target -> low = mid + 1
            else -> high = mid - 1
        }
    }
    return -1
}

fun main() {
    val index = binarySearch(listOf(1, 3, 5, 7, 9, 11), 7)
    if (index >= 0) {
        println("Bulundu: indeks $index")
    } else {
        println("Bulunamadi")
    }
}''',
        "palindrome": '''fun isPalindrome(text: String): Boolean = text == text.reversed()

fun main() {
    val word = "kayak"
    if (isPalindrome(word)) {
        println("$word bir palindrom")
    } else {
        println("$word palindrom degil")
    }
}''',
    },
    notes={
        "sort": "`MutableList.sort()` yerinde sıralar; `sorted()` yeni bir liste döndürür.",
        "wordcount": "`groupingBy { it }.eachCount()` sayar, `toSortedMap()` (JVM) anahtarları alfabetik sıraya dizer.",
        "error": "İstisna yerine null almak için `\"abc\".toIntOrNull()` kullanılabilir.",
        "binsearch": "Hazır sürümü de var: `listOf(1, 3, 5, 7, 9, 11).binarySearch(7)` sonucu 3.",
    },
    range_print='''fun main() {
    for (i in @A@..@B@) {
        println(i)
    }
}''',
    range_sum='''fun main() {
    val total = (@A@L..@B@L).sum()
    println(total)
}''',
    loop_print='''fun main() {
    for (i in @A@..@B@) {
        if (@COND@) {
            println(i)
        }
    }
}''',
    loop_sum='''fun main() {
    var total = 0L
    for (i in @A@..@B@) {
        if (@COND@) {
            total += i
        }
    }
    println(total)
}''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''// tek satırlık yorum
/* çok satırlı
   yorum */
/** KDoc belge yorumu */''',
        "degisken": '''var name = "Ada"              // değiştirilebilir
val age = 36                  // salt okunur (yeniden atanamaz)
val ratio: Double = 0.75      // açık tip
var nickname: String? = null  // null olabilen tip''',
        "sabit": '''const val MAX_SIZE = 100            // derleme anı sabiti (üst düzey ya da object içinde)
val names = listOf("Ada", "Linus")  // salt okunur referans''',
        "fonksiyon": '''fun add(a: Int, b: Int = 0): Int {
    return a + b
}

fun square(x: Int) = x * x  // tek ifadeli fonksiyon''',
        "kosul": '''val sign = when {
    x > 0 -> "pozitif"
    x == 0 -> "sifir"
    else -> "negatif"
}
if (x % 2 == 0) println("cift") else println("tek")''',
        "dongu_for": '''for (i in 0 until 5) println(i)
for (i in 10 downTo 0 step 2) println(i)
for (item in items) println(item)
for ((index, item) in items.withIndex()) println("$index: $item")''',
        "dongu_while": '''while (n > 0) {
    n--
}
do {
    n++
} while (n < 3)''',
        "liste": '''val items = mutableListOf(1, 2, 3)
items.add(4)
val first = items[0]
val squares = items.map { it * it }
val fixed = listOf("a", "b")   // salt okunur liste
val numbers = intArrayOf(1, 2, 3)  // ilkel dizi''',
        "sozluk": '''val ages = mutableMapOf("Ada" to 36)
ages["Linus"] = 54
println(ages.getOrDefault("Ada", 0))
for ((name, age) in ages) {
    println("$name $age")
}''',
        "metin": '''val name = "nexus"
println("Merhaba, $name! Uzunluk: ${name.length}")
println(name.uppercase() + " " + name.replace("x", "ks"))
val lines = """
    cok satirli metin
""".trimIndent()''',
        "sinif": '''data class Point(val x: Int, val y: Int)  // equals/hashCode/toString/copy hazır

open class Animal(val name: String) {
    open fun sound() = "..."
}
class Cat(name: String) : Animal(name) { override fun sound() = "miyav" }''',
        "hata": '''val value = try {
    text.toInt()
} catch (e: NumberFormatException) {
    -1
}
val safe = text.toIntOrNull() ?: 0  // istisnasız yol''',
        "import": '''import java.io.File
import kotlin.math.sqrt
import kotlin.random.Random as Rng  // takma adla''',
        "giris": '''print("Adin: ")
val name = readln()          // Kotlin 1.6+
val line = readlnOrNull()    // girdi bittiyse null''',
        "lambda": '''val square = { x: Int -> x * x }
println(square(4))
val evens = listOf(1, 2, 3, 4).filter { it % 2 == 0 }''',
    },
    extras={
        "http_get": '''import java.net.URI
import java.net.http.HttpClient
import java.net.http.HttpRequest
import java.net.http.HttpResponse
import java.time.Duration

fun main() {
    val client = HttpClient.newHttpClient()
    val request = HttpRequest.newBuilder(URI.create("https://example.com"))
        .timeout(Duration.ofSeconds(10))
        .GET()
        .build()
    val response = client.send(request, HttpResponse.BodyHandlers.ofString())
    println("${response.statusCode()} ${response.body().length}")
}''',
        "json": '''// Gerekli: kotlin("plugin.serialization") + org.jetbrains.kotlinx:kotlinx-serialization-json
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class Info(val name: String, val langs: Int)

fun main() {
    val json = Json { prettyPrint = true }
    val text = json.encodeToString(Info.serializer(), Info("nexus", 35))
    println(text)

    val parsed = json.decodeFromString(Info.serializer(), text)
    println(parsed.langs)
}''',
        "async": '''// Gerekli: org.jetbrains.kotlinx:kotlinx-coroutines-core
import kotlinx.coroutines.async
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking

suspend fun fetch(name: String, delayMs: Long): String {
    delay(delayMs)
    return "$name bitti"
}

fun main() = runBlocking {
    val a = async { fetch("a", 200) }
    val b = async { fetch("b", 100) }
    println(listOf(a.await(), b.await()))
}''',
        "web_server": '''import com.sun.net.httpserver.HttpServer
import java.net.InetSocketAddress

fun main() {
    val server = HttpServer.create(InetSocketAddress("127.0.0.1", 8080), 0)
    server.createContext("/") { exchange ->
        val body = "Merhaba, nexus!".toByteArray()
        exchange.responseHeaders.add("Content-Type", "text/plain; charset=utf-8")
        exchange.sendResponseHeaders(200, body.size.toLong())
        exchange.responseBody.use { it.write(body) }
    }
    server.start()
    println("http://127.0.0.1:8080 dinleniyor")
}''',
        "db": '''// Gerekli: JDBC sürücüsü org.xerial:sqlite-jdbc
import java.sql.DriverManager

fun main() {
    DriverManager.getConnection("jdbc:sqlite::memory:").use { con ->
        con.createStatement().use { it.executeUpdate("CREATE TABLE players (name TEXT, score INTEGER)") }
        con.prepareStatement("INSERT INTO players VALUES (?, ?)").use { st ->
            st.setString(1, "Ada")
            st.setInt(2, 36)
            st.executeUpdate()
        }
        con.createStatement().use { st ->
            val rows = st.executeQuery("SELECT name, score FROM players")
            while (rows.next()) {
                println("${rows.getString("name")} ${rows.getInt("score")}")
            }
        }
    }
}''',
        "cli_args": '''fun main(args: Array<String>) {
    val name = args.firstOrNull() ?: "dunya"
    val count = args.getOrNull(1)?.toIntOrNull() ?: 1
    repeat(count) {
        println("Merhaba, $name!")
    }
}''',
        "regex": '''fun main() {
    val text = "Ada 36, Linus 54"
    val pattern = Regex("([A-Za-z]+) ([0-9]+)")
    for (match in pattern.findAll(text)) {
        val (name, age) = match.destructured
        println("$name ${age.toInt()}")
    }
}''',
        "datetime": '''import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

fun main() {
    val now = LocalDateTime.now()
    println(now.format(DateTimeFormatter.ofPattern("dd.MM.yyyy HH:mm")))
    println(now.plusDays(7).toLocalDate())
}''',
        "random": '''import kotlin.random.Random

fun main() {
    println(Random.nextInt(1, 7))  // 1..6
    println((1..6).random())
    println(listOf("tas", "kagit", "makas").random())
}''',
        "unit_test": '''// Gerekli: kotlin("test") bağımlılığı (JUnit 4 ya da 5 ile çalışır)
import kotlin.test.Test
import kotlin.test.assertEquals

fun add(a: Int, b: Int) = a + b

class AddTest {
    @Test
    fun addsTwoNumbers() {
        assertEquals(5, add(2, 3))
    }
}''',
        "input": '''fun main() {
    print("Adin: ")
    val name = readln()
    println("Merhaba, $name!")
}''',
        "thread": '''import kotlin.concurrent.thread

fun main() {
    val results = IntArray(5)
    val workers = (0 until 5).map { n ->
        thread { results[n] = n * n }
    }
    workers.forEach { it.join() }
    println(results.joinToString(" "))
}''',
        "gui": '''import java.awt.FlowLayout
import javax.swing.JButton
import javax.swing.JFrame
import javax.swing.JLabel
import javax.swing.SwingUtilities

fun main() {
    SwingUtilities.invokeLater {
        val frame = JFrame("nexus")
        frame.layout = FlowLayout()
        frame.add(JLabel("Merhaba, nexus!"))
        val button = JButton("Kapat")
        button.addActionListener { frame.dispose() }
        frame.add(button)
        frame.defaultCloseOperation = JFrame.DISPOSE_ON_CLOSE
        frame.setSize(300, 120)
        frame.isVisible = true
    }
}''',
        "game_loop": '''fun main() {
    var x = 0.0
    val speed = 40.0
    var last = System.nanoTime()
    repeat(60) {
        val now = System.nanoTime()
        val dt = (now - last) / 1_000_000_000.0
        last = now
        x += speed * dt                // güncelle
        println("x = %.2f".format(x))  // çiz
        Thread.sleep(1000L / 60)       // kare hızını sabitle
    }
}''',
        "3d": '''import java.io.File

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
fun main() {
    val vertices = buildList {
        for (x in 0..1) for (y in 0..1) for (z in 0..1) add(Triple(x, y, z))
    }
    val faces = listOf(
        listOf(1, 2, 4, 3), listOf(5, 7, 8, 6), listOf(1, 5, 6, 2),
        listOf(3, 4, 8, 7), listOf(1, 3, 7, 5), listOf(2, 6, 8, 4),
    )
    File("cube.obj").bufferedWriter().use { out ->
        for ((x, y, z) in vertices) out.write("v $x $y $z\\n")
        for (face in faces) out.write("f ${face.joinToString(" ")}\\n")
    }
    println("cube.obj kaydedildi")
}''',
    },
    keywords=(
        "as", "break", "class", "continue", "do", "else", "false", "for", "fun", "if", "in",
        "interface", "is", "null", "object", "package", "return", "super", "this", "throw", "true",
        "try", "typealias", "typeof", "val", "var", "when", "while",
        "by", "catch", "constructor", "delegate", "dynamic", "field", "file", "finally", "get",
        "import", "init", "param", "property", "receiver", "set", "setparam", "value", "where",
        "abstract", "actual", "annotation", "companion", "const", "crossinline", "data", "enum",
        "expect", "external", "final", "infix", "inline", "inner", "internal", "lateinit",
        "noinline", "open", "operator", "out", "override", "private", "protected", "public",
        "reified", "sealed", "suspend", "tailrec", "vararg",
    ),
    builtins=(
        "println", "print", "readln", "readlnOrNull", "listOf", "mutableListOf",
        "arrayOf", "intArrayOf", "mapOf", "mutableMapOf", "setOf", "mutableSetOf", "emptyList",
        "buildList", "buildString", "require", "check", "error", "repeat", "run", "let", "apply",
        "also", "with", "takeIf", "lazy", "to", "it", "Any", "Unit", "Nothing", "String", "Int", "Long",
        "Double", "Float", "Boolean", "Char", "Array", "IntArray", "List", "MutableList", "Map",
        "MutableMap", "Set", "Pair", "Triple", "Sequence", "Regex", "StringBuilder",
        "joinToString", "map", "filter", "forEach", "fold", "reduce", "sum", "sumOf", "sorted",
        "sortedBy", "groupBy", "groupingBy", "eachCount", "toSortedMap", "reversed", "split",
        "trim", "toInt", "toIntOrNull", "toString", "first", "firstOrNull", "withIndex",
        "generateSequence", "kotlinx", "coroutines", "File", "Exception",
        "NumberFormatException",
    ),
    signatures=(
        "fun main(", "fun ", "val ", "var ", "println(", "listOf(", "mutableListOf(",
        "data class ", "when {", "?.let {", "joinToString(", "{ it",
    ),
)
