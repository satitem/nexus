"""Scala dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="scala",
    name="Scala",
    aliases=("scala",),
    weak_aliases=(),
    fence="scala",
    year=2004,
    creator="Martin Odersky (EPFL, Lozan)",
    paradigm="çok paradigmalı: nesne yönelimli ve fonksiyonel (ikisini tek tip sisteminde birleştirir)",
    typing="statik ve güçlü; yerel tip çıkarımı, generics, trait'ler, implicit (Scala 2) / given-using (Scala 3) ile tip sınıfları",
    execution="derlenir: scalac JVM bayt koduna çevirir; Scala.js ile JavaScript'e, Scala Native ile yerel makine koduna",
    memory="otomatik: JVM çöp toplayıcısı; Scala Native'de kendi çöp toplayıcısı, Scala.js'te JavaScript motorununki",
    used_for="büyük veri (Apache Spark), dağıtık ve eşzamanlı sunucu sistemleri, fonksiyonel arka uç servisleri, veri hatları",
    tooling="sbt / Mill / scala-cli (derleme, bağımlılık), Metals ve IntelliJ IDEA (IDE), ScalaTest / MUnit (test), scalafmt (biçim)",
    ext=".scala",
    version="Scala 2.13 ve Scala 3 (örnekler ikisinde de derlenir)",
    card=(
        "Scala, Martin Odersky'nin EPFL'de tasarladığı, ilk sürümü 2004'te yayımlanan ve nesne yönelimli "
        "programlamayla fonksiyonel programlamayı tek bir dilde birleştiren statik tipli bir dildir. "
        "Esas olarak JVM bayt koduna derlenir ve Java kütüphaneleriyle doğrudan çalışır; Scala.js ile "
        "JavaScript'e, Scala Native ile yerel koda da derlenebilir. Tip sistemi güçlü tip çıkarımı, "
        "generics, trait'ler, case class'lar ve desen eşleme (pattern matching) sunar; Scala 2'deki "
        "implicit'ler Scala 3'te given/using olarak yeniden tasarlanmıştır. Varsayılan koleksiyonlar "
        "(List, Vector, Map, Set) değişmezdir ve bellek JVM çöp toplayıcısıyla yönetilir. Eşzamanlılık "
        "için standart kütüphanede Future/Promise bulunur; ekosistemde Akka/Pekko aktörleri, Cats Effect "
        "ve ZIO yaygındır. 2021'de çıkan Scala 3 (Dotty derleyicisi) söz dizimini sadeleştirip isteğe "
        "bağlı girintili yazımı getirdi; Apache Spark başta olmak üzere büyük veri ve dağıtık sistem "
        "projelerinde güçlüdür, derleme için sbt, Mill ve scala-cli kullanılır."
    ),
    pitfalls=(
        "`\"abc\".toInt` NumberFormatException fırlatır; istisnasız yol için `\"abc\".toIntOption` (2.13+) `None`, `scala.util.Try(\"abc\".toInt)` ise `Failure` döndürür.",
        "`Map` ve `Set` sırasızdır (4'ten fazla öğede HashMap olur); çıktı sırası önemliyse açıkça sırala: `counts.toList.sortBy(_._1)`.",
        "Diziler Java dizisidir ve `==` referans karşılaştırır: `Array(1, 2) == Array(1, 2)` false döner; `sameElements` kullan ya da `List`/`Vector` tercih et.",
        "`List` bağlı listedir: `list(i)` ve `list :+ x` O(n) sürer; indeksli erişim için `Vector`, yerinde büyütme için `ArrayBuffer` kullan.",
        "Prosedür söz dizimi `def main(args: Array[String]) { ... }` Scala 2.13'te kullanımdan kalkmış, Scala 3'te dilden çıkarılmıştır; `def main(args: Array[String]): Unit = { ... }` yaz.",
    ),
    filename="main.scala",
    run_cmd="scala-cli run main.scala",
    toolchain="Scala 2.13 ya da Scala 3 + JDK (scala-cli ya da scala komutu; scala-lang.org)",
    comment="//",
    index_base=0,
    snippets={
        "hello": '''object Main {
  def main(args: Array[String]): Unit = {
    println("Merhaba, nexus!")
  }
}''',
        "fibonacci": '''object Main {
  // İlk n Fibonacci sayısını döndürür.
  def fibonacci(n: Int): List[Long] =
    Iterator.iterate((0L, 1L)) { case (a, b) => (b, a + b) }.map(_._1).take(n).toList

  def main(args: Array[String]): Unit = {
    println(fibonacci(10).mkString(" "))
  }
}''',
        "factorial": '''object Main {
  def factorial(n: Int): Long = (2 to n).foldLeft(1L)(_ * _)

  def main(args: Array[String]): Unit = {
    println(s"10! = ${factorial(10)}")
  }
}''',
        "primes": '''object Main {
  def isPrime(n: Int): Boolean =
    n >= 2 && Iterator.from(2).takeWhile(d => d * d <= n).forall(n % _ != 0)

  def main(args: Array[String]): Unit = {
    println((2 to 30).filter(isPrime).mkString(" "))
  }
}''',
        "fizzbuzz": '''object Main {
  def main(args: Array[String]): Unit = {
    for (i <- 1 to 15) {
      val line = (i % 3, i % 5) match {
        case (0, 0) => "FizzBuzz"
        case (0, _) => "Fizz"
        case (_, 0) => "Buzz"
        case _      => i.toString
      }
      println(line)
    }
  }
}''',
        "reverse": '''object Main {
  def main(args: Array[String]): Unit = {
    val text = "nexus"
    println(text.reverse)
  }
}''',
        "sort": '''object Main {
  def main(args: Array[String]): Unit = {
    val numbers = List(5, 3, 8, 1, 9, 2)
    println(numbers.sorted.mkString(" "))
  }
}''',
        "wordcount": '''object Main {
  def main(args: Array[String]): Unit = {
    val text = "elma armut elma kiraz armut elma"
    val counts = text.split(" ").toList.groupMapReduce(identity)(_ => 1)(_ + _)
    // Map sırasızdır: anahtara göre açıkça sırala.
    for ((word, count) <- counts.toList.sortBy(_._1)) {
      println(s"$word: $count")
    }
  }
}''',
        "class": '''case class Player(name: String, score: Int) {
  def describe: String = s"$name: $score puan"
}

object Main {
  def main(args: Array[String]): Unit = {
    val player = Player("Ada", 36)
    println(player.describe)
  }
}''',
        "file": '''import java.io.PrintWriter
import scala.io.Source
import scala.util.Using

object Main {
  def main(args: Array[String]): Unit = {
    Using.resource(new PrintWriter("nexus_demo.txt", "UTF-8")) { writer =>
      writer.println("nexus")
    }
    val content = Using.resource(Source.fromFile("nexus_demo.txt", "UTF-8")) { source =>
      source.mkString.trim
    }
    println(content)
  }
}''',
        "error": '''object Main {
  def main(args: Array[String]): Unit = {
    try {
      val number = "abc".toInt
      println(number)
    } catch {
      case _: NumberFormatException => println("Hata bulundu")
    }
  }
}''',
        "gcd": '''import scala.annotation.tailrec

object Main {
  @tailrec
  def gcd(a: Int, b: Int): Int = if (b == 0) a else gcd(b, a % b)

  def main(args: Array[String]): Unit = {
    println(s"gcd(48, 18) = ${gcd(48, 18)}")
  }
}''',
        "binsearch": '''import scala.annotation.tailrec

object Main {
  def binarySearch(items: Vector[Int], target: Int): Int = {
    @tailrec
    def loop(low: Int, high: Int): Int =
      if (low > high) -1
      else {
        val mid = (low + high) / 2
        if (items(mid) == target) mid
        else if (items(mid) < target) loop(mid + 1, high)
        else loop(low, mid - 1)
      }

    loop(0, items.length - 1)
  }

  def main(args: Array[String]): Unit = {
    val index = binarySearch(Vector(1, 3, 5, 7, 9, 11), 7)
    if (index >= 0) println(s"Bulundu: indeks $index")
    else println("Bulunamadi")
  }
}''',
        "palindrome": '''object Main {
  def isPalindrome(text: String): Boolean = text == text.reverse

  def main(args: Array[String]): Unit = {
    val word = "kayak"
    if (isPalindrome(word)) println(s"$word bir palindrom")
    else println(s"$word palindrom degil")
  }
}''',
    },
    notes={
        "hello": "Scala 3'te `@main def hello(): Unit = println(...)` kısa biçimi de var; örnekler Scala 2.13 ile de derlensin diye `object Main` kullanır.",
        "wordcount": "`groupMapReduce` Scala 2.13 ile geldi; `Map` sırasız olduğu için çıktı `toList.sortBy(_._1)` ile açıkça sıralanır.",
        "file": "`scala.util.Using` (2.13+) kaynağı hata olsa bile kapatır.",
        "error": "İstisnasız yol: `\"abc\".toIntOption` `None` döndürür, `scala.util.Try(\"abc\".toInt)` ise `Failure` verir.",
        "binsearch": "Hazır sürümü de var: `Vector(1, 3, 5, 7, 9, 11).search(7)` sonucu `Found(3)`.",
    },
    range_print='''object Main {
  def main(args: Array[String]): Unit = {
    for (i <- @A@ to @B@) {
      println(i)
    }
  }
}''',
    range_sum='''object Main {
  def main(args: Array[String]): Unit = {
    val total = (@A@L to @B@L).sum
    println(total)
  }
}''',
    loop_print='''object Main {
  def main(args: Array[String]): Unit = {
    for (i <- @A@ to @B@ if @COND@) {
      println(i)
    }
  }
}''',
    loop_sum='''object Main {
  def main(args: Array[String]): Unit = {
    val total = (for (i <- @A@ to @B@ if @COND@) yield i.toLong).sum
    println(total)
  }
}''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''// tek satırlık yorum
/* çok satırlı
   yorum */
/** Scaladoc belge yorumu */''',
        "degisken": '''var name = "Ada"          // değiştirilebilir
val age = 36              // yeniden atanamaz (tercih edilen)
val ratio: Double = 0.75  // açık tip
lazy val big = compute()  // ilk kullanımda hesaplanır''',
        "sabit": '''object Config {
  final val MaxSize = 100  // gelenek: sabit adları büyük harfle başlar (UpperCamelCase)
}
val names = List("Ada", "Linus")  // değişmez liste''',
        "fonksiyon": '''def add(a: Int, b: Int = 0): Int = a + b

def greet(name: String): String = {
  s"Merhaba, $name!"
}''',
        "kosul": '''val sign = if (x > 0) "pozitif" else if (x == 0) "sifir" else "negatif"
x match {
  case 0          => println("sifir")
  case n if n > 0 => println("pozitif")
  case _          => println("negatif")
}''',
        "dongu_for": '''for (i <- 0 until 5) println(i)       // 0..4
for (i <- 10 to 0 by -2) println(i)   // 10, 8, ..., 0
for (item <- items) println(item)
for ((item, index) <- items.zipWithIndex) println(s"$index: $item")
val evens = for (i <- 1 to 10 if i % 2 == 0) yield i''',
        "dongu_while": '''var n = 3
while (n > 0) {
  n -= 1
}
// Scala 3'te do-while yoktur; while ile yazılır.''',
        "liste": '''val items = List(1, 2, 3)           // değişmez bağlı liste
val more = items :+ 4               // yeni liste döner
val first = items.head              // ya da items(0)
val squares = items.map(x => x * x)
val buffer = scala.collection.mutable.ArrayBuffer(1, 2)
buffer += 3                         // değiştirilebilir dizi''',
        "sozluk": '''val ages = Map("Ada" -> 36)            // değişmez
val more = ages + ("Linus" -> 54)
println(more.getOrElse("Ada", 0))
for ((name, age) <- more) println(s"$name $age")
val counts = scala.collection.mutable.Map[String, Int]()
counts("elma") = 1''',
        "metin": '''val name = "nexus"
println(s"Merhaba, $name! Uzunluk: ${name.length}")
println(name.toUpperCase + " " + name.replace("x", "ks"))
println(f"pi = ${math.Pi}%.2f")
val lines = """cok satirli
              |metin""".stripMargin''',
        "sinif": '''case class Point(x: Int, y: Int)  // equals/hashCode/toString/copy hazır

trait Animal {
  def sound: String
}
class Cat(val name: String) extends Animal { def sound = "miyav" }''',
        "hata": '''import scala.util.{Failure, Success, Try}
val value = try text.toInt catch { case _: NumberFormatException => -1 }
Try(text.toInt) match {
  case Success(n)   => println(n)
  case Failure(err) => println(s"Hata: ${err.getMessage}")
}''',
        "import": '''import scala.collection.mutable
import scala.util.{Random, Try}         // birden çok üye
import java.time.{LocalDate => Date}    // takma ad (Scala 3: LocalDate as Date)
import scala.math._                     // hepsi (Scala 3: scala.math.*)''',
        "giris": '''import scala.io.StdIn
val name = StdIn.readLine("Adin: ")
val age = StdIn.readInt()  // geçersiz girdide NumberFormatException''',
        "lambda": '''val square = (x: Int) => x * x
println(square(4))
val evens = List(1, 2, 3, 4).filter(_ % 2 == 0)
val add: (Int, Int) => Int = _ + _''',
    },
    extras={
        "http_get": '''import java.net.URI
import java.net.http.{HttpClient, HttpRequest, HttpResponse}
import java.time.Duration

object Main {
  def main(args: Array[String]): Unit = {
    val client = HttpClient.newHttpClient()
    val request = HttpRequest.newBuilder(URI.create("https://example.com"))
      .timeout(Duration.ofSeconds(10))
      .GET()
      .build()
    val response = client.send(request, HttpResponse.BodyHandlers.ofString())
    println(s"${response.statusCode()} ${response.body().length}")
  }
}''',
        "json": '''// Gerekli: com.lihaoyi::upickle (ujson modülünü de getirir)
object Main {
  def main(args: Array[String]): Unit = {
    val data = ujson.Obj("name" -> "nexus", "langs" -> 35)
    val text = ujson.write(data, indent = 2)
    println(text)

    val parsed = ujson.read(text)
    println(parsed("langs").num.toInt)
  }
}''',
        "async": '''import scala.concurrent.{Await, Future}
import scala.concurrent.ExecutionContext.Implicits.global
import scala.concurrent.duration._

object Main {
  def fetch(name: String, delayMs: Long): Future[String] = Future {
    Thread.sleep(delayMs)
    s"$name bitti"
  }

  def main(args: Array[String]): Unit = {
    val all = Future.sequence(List(fetch("a", 200), fetch("b", 100)))
    println(Await.result(all, 5.seconds))
  }
}''',
        "web_server": '''import com.sun.net.httpserver.{HttpExchange, HttpServer}
import java.net.InetSocketAddress
import java.nio.charset.StandardCharsets

object Main {
  def main(args: Array[String]): Unit = {
    val server = HttpServer.create(new InetSocketAddress("127.0.0.1", 8080), 0)
    server.createContext("/", (exchange: HttpExchange) => {
      val body = "Merhaba, nexus!".getBytes(StandardCharsets.UTF_8)
      exchange.getResponseHeaders.add("Content-Type", "text/plain; charset=utf-8")
      exchange.sendResponseHeaders(200, body.length.toLong)
      exchange.getResponseBody.write(body)
      exchange.close()
    })
    server.start()
    println("http://127.0.0.1:8080 dinleniyor")
  }
}''',
        "db": '''// Gerekli: JDBC sürücüsü org.xerial:sqlite-jdbc
import java.sql.DriverManager
import scala.util.Using

object Main {
  def main(args: Array[String]): Unit = {
    Using.resource(DriverManager.getConnection("jdbc:sqlite::memory:")) { con =>
      Using.resource(con.createStatement()) { st =>
        st.executeUpdate("CREATE TABLE players (name TEXT, score INTEGER)")
      }
      Using.resource(con.prepareStatement("INSERT INTO players VALUES (?, ?)")) { st =>
        st.setString(1, "Ada")
        st.setInt(2, 36)
        st.executeUpdate()
      }
      Using.resource(con.createStatement()) { st =>
        val rows = st.executeQuery("SELECT name, score FROM players")
        while (rows.next()) {
          println(s"${rows.getString("name")} ${rows.getInt("score")}")
        }
      }
    }
  }
}''',
        "cli_args": '''object Main {
  def main(args: Array[String]): Unit = {
    val name = args.headOption.getOrElse("dunya")
    val count = args.drop(1).headOption.flatMap(_.toIntOption).getOrElse(1)
    for (_ <- 1 to count) {
      println(s"Merhaba, $name!")
    }
  }
}''',
        "regex": '''object Main {
  def main(args: Array[String]): Unit = {
    val text = "Ada 36, Linus 54"
    val pattern = "([A-Za-z]+) ([0-9]+)".r
    for (m <- pattern.findAllMatchIn(text)) {
      println(s"${m.group(1)} ${m.group(2).toInt}")
    }
  }
}''',
        "datetime": '''import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

object Main {
  def main(args: Array[String]): Unit = {
    val now = LocalDateTime.now()
    println(now.format(DateTimeFormatter.ofPattern("dd.MM.yyyy HH:mm")))
    println(now.plusDays(7).toLocalDate)
  }
}''',
        "random": '''import scala.util.Random

object Main {
  def main(args: Array[String]): Unit = {
    println(Random.nextInt(6) + 1)  // 1..6
    println(Random.between(1, 7))   // 2.13+: 1..6
    val choices = List("tas", "kagit", "makas")
    println(choices(Random.nextInt(choices.length)))
  }
}''',
        "unit_test": '''// Gerekli: org.scalameta::munit (test bağımlılığı)
class AddSuite extends munit.FunSuite {
  def add(a: Int, b: Int): Int = a + b

  test("iki sayiyi toplar") {
    assertEquals(add(2, 3), 5)
  }
}''',
        "input": '''import scala.io.StdIn

object Main {
  def main(args: Array[String]): Unit = {
    val name = StdIn.readLine("Adin: ")
    println(s"Merhaba, $name!")
  }
}''',
        "thread": '''object Main {
  def main(args: Array[String]): Unit = {
    val results = new Array[Int](5)
    val workers = (0 until 5).map { n =>
      val worker = new Thread(() => results(n) = n * n)
      worker.start()
      worker
    }
    workers.foreach(_.join())
    println(results.mkString(" "))
  }
}''',
        "gui": '''import java.awt.FlowLayout
import javax.swing.{JButton, JFrame, JLabel, SwingUtilities, WindowConstants}

object Main {
  def main(args: Array[String]): Unit = {
    SwingUtilities.invokeLater(() => {
      val frame = new JFrame("nexus")
      frame.setLayout(new FlowLayout())
      frame.add(new JLabel("Merhaba, nexus!"))
      val button = new JButton("Kapat")
      button.addActionListener(_ => frame.dispose())
      frame.add(button)
      frame.setSize(300, 120)
      frame.setDefaultCloseOperation(WindowConstants.DISPOSE_ON_CLOSE)
      frame.setVisible(true)
    })
  }
}''',
        "game_loop": '''object Main {
  def main(args: Array[String]): Unit = {
    var x = 0.0
    val speed = 40.0
    var last = System.nanoTime()
    for (_ <- 1 to 60) {
      val now = System.nanoTime()
      val dt = (now - last) / 1e9
      last = now
      x += speed * dt          // güncelle
      println(f"x = $x%.2f")   // çiz
      Thread.sleep(16)         // yaklaşık 60 kare/sn
    }
  }
}''',
        "3d": '''// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
import java.io.PrintWriter
import scala.util.Using

object Main {
  def main(args: Array[String]): Unit = {
    val vertices = for (x <- 0 to 1; y <- 0 to 1; z <- 0 to 1) yield (x, y, z)
    val faces = List(List(1, 2, 4, 3), List(5, 7, 8, 6), List(1, 5, 6, 2),
      List(3, 4, 8, 7), List(1, 3, 7, 5), List(2, 6, 8, 4))

    Using.resource(new PrintWriter("cube.obj", "UTF-8")) { out =>
      for ((x, y, z) <- vertices) out.println(s"v $x $y $z")
      for (face <- faces) out.println("f " + face.mkString(" "))
    }
    println("cube.obj kaydedildi")
  }
}''',
    },
    keywords=(
        "abstract", "case", "catch", "class", "def", "do", "else", "extends", "false", "final",
        "finally", "for", "forSome", "if", "implicit", "import", "lazy", "macro", "match", "new",
        "null", "object", "override", "package", "private", "protected", "return", "sealed",
        "super", "this", "throw", "trait", "try", "true", "type", "val", "var", "while", "with",
        "yield", "enum", "export", "given", "then", "as", "derives", "end", "extension", "infix",
        "inline", "opaque", "open", "transparent", "using",
    ),
    builtins=(
        "println", "print", "printf", "List", "Vector", "Seq", "Map", "Set", "Array", "ArrayBuffer",
        "ListBuffer", "Option", "Some", "None", "Either", "Left", "Right", "Try", "Success",
        "Failure", "Future", "Promise", "Await", "ExecutionContext", "String", "Int", "Long",
        "Double", "Boolean", "Char", "Unit", "Any", "AnyRef", "Nothing", "BigInt", "BigDecimal",
        "Range", "LazyList", "Iterator", "StringBuilder", "Ordering", "Console", "StdIn", "Source",
        "Using", "Random", "Regex", "Predef", "App", "tailrec", "mutable", "immutable", "math",
        "mkString", "map", "flatMap", "filter", "foldLeft", "reduce", "foreach", "groupBy",
        "groupMapReduce", "sortBy", "sorted", "zip", "zipWithIndex", "headOption", "getOrElse",
        "toInt", "toIntOption", "toList", "length", "size", "apply", "unapply", "copy", "require",
        "identity", "implicitly",
    ),
    signatures=(
        "object Main", "def main(args: Array[String])", ": Unit =", "case class ", " match {",
        "case _ =>", "println(s\"", ".mkString(", "import scala.", " <- ", "extends App",
    ),
)
