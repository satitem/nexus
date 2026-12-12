"""Java dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="java",
    name="Java",
    aliases=("java", "openjdk", "jdk"),
    weak_aliases=(),
    fence="java",
    year=1995,
    creator="James Gosling (Sun Microsystems; bugün Oracle ve OpenJDK topluluğu)",
    paradigm="nesne yönelimli (sınıf tabanlı), zorunlu; Java 8'den beri fonksiyonel öğeler (lambda, stream)",
    typing="statik, güçlü ve nominal; generics (tip silme ile), Java 10+ yerel `var` çıkarımı",
    execution="derlenir: javac bayt koduna çevirir, JVM yorumlar ve sık çalışan kodu JIT ile makine koduna derler",
    memory="otomatik: çöp toplayıcı (varsayılan G1; ZGC ve Shenandoah seçenekleri)",
    used_for="kurumsal arka uç (Spring), Android uygulamaları, büyük veri (Hadoop, Kafka), masaüstü, oyunlar (Minecraft)",
    tooling="JDK (javac, java, jshell), Maven / Gradle (derleme ve bağımlılık), JUnit (test), IntelliJ IDEA / Eclipse",
    ext=".java",
    version="Java 11+ (LTS)",
    card=(
        "Java, 1995'te Sun Microsystems'te James Gosling'in ekibinin yayımladığı, bugün Oracle ve "
        "OpenJDK topluluğunun geliştirdiği sınıf tabanlı, nesne yönelimli bir dildir. Kaynak kod "
        "javac ile platformdan bağımsız bayt koduna derlenir; JVM bu kodu yorumlar ve sık çalışan "
        "kısımları JIT ile makine koduna çevirir. Statik, güçlü ve nominal tiplidir; generics derleme "
        "anında denetlenir ama çalışma anında silinir (type erasure), Java 10'dan beri yerel "
        "değişkenlerde `var` ile tip çıkarımı vardır. Bellek çöp toplayıcıyla otomatik yönetilir "
        "(varsayılan G1; ZGC ve Shenandoah düşük gecikmeli seçeneklerdir). Eşzamanlılık için iş "
        "parçacıkları, java.util.concurrent (ExecutorService, CompletableFuture) ve Java 21'den beri "
        "hafif sanal iş parçacıkları (virtual threads) kullanılır. Kurumsal arka uç (Spring), Android, "
        "büyük veri (Hadoop, Kafka) gibi alanlarda yaygındır; Maven Central ekosistemi ve "
        "Maven/Gradle araçları en büyük gücüdür."
    ),
    pitfalls=(
        "Metinleri `==` ile karşılaştırmak referansı karşılaştırır: `new String(\"a\") == \"a\"` false döner; `equals` kullan.",
        "`HashMap` sırasızdır, `for` ile gezince sıra garanti değildir; ekleme sırası için `LinkedHashMap`, alfabetik sıra için `TreeMap` kullan.",
        "`int` taşması sessizdir: `Integer.MAX_VALUE + 1` sonucu `-2147483648` olur; `long` ya da `Math.addExact` kullan.",
        "Türkçe yerel ayarda `\"TITLE\".toLowerCase()` sonucu `\"tıtle\"` olur; makine için üretilen metinde `toLowerCase(Locale.ROOT)` kullan.",
        "`public class Main` mutlaka `Main.java` adlı dosyada olmalıdır; aksi halde javac `class Main is public, should be declared in a file named Main.java` hatası verir.",
    ),
    filename="Main.java",
    run_cmd="javac Main.java && java Main",
    toolchain="JDK 11+ (OpenJDK / Oracle JDK)",
    comment="//",
    index_base=0,
    snippets={
        "hello": '''public class Main {
    public static void main(String[] args) {
        System.out.println("Merhaba, nexus!");
    }
}''',
        "fibonacci": '''import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

public class Main {
    // İlk n Fibonacci sayısını liste olarak döndürür.
    static List<Long> fibonacci(int n) {
        List<Long> seq = new ArrayList<>();
        long a = 0;
        long b = 1;
        for (int i = 0; i < n; i++) {
            seq.add(a);
            long next = a + b;
            a = b;
            b = next;
        }
        return seq;
    }

    public static void main(String[] args) {
        String line = fibonacci(10).stream()
                .map(String::valueOf)
                .collect(Collectors.joining(" "));
        System.out.println(line);
    }
}''',
        "factorial": '''public class Main {
    static long factorial(int n) {
        long result = 1;
        for (int i = 2; i <= n; i++) {
            result *= i;
        }
        return result;
    }

    public static void main(String[] args) {
        System.out.println("10! = " + factorial(10));
    }
}''',
        "primes": '''import java.util.stream.Collectors;
import java.util.stream.IntStream;

public class Main {
    static boolean isPrime(int n) {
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

    public static void main(String[] args) {
        String line = IntStream.rangeClosed(2, 30)
                .filter(Main::isPrime)
                .mapToObj(String::valueOf)
                .collect(Collectors.joining(" "));
        System.out.println(line);
    }
}''',
        "fizzbuzz": '''public class Main {
    public static void main(String[] args) {
        for (int i = 1; i <= 15; i++) {
            if (i % 15 == 0) {
                System.out.println("FizzBuzz");
            } else if (i % 3 == 0) {
                System.out.println("Fizz");
            } else if (i % 5 == 0) {
                System.out.println("Buzz");
            } else {
                System.out.println(i);
            }
        }
    }
}''',
        "reverse": '''public class Main {
    public static void main(String[] args) {
        String text = "nexus";
        String reversed = new StringBuilder(text).reverse().toString();
        System.out.println(reversed);
    }
}''',
        "sort": '''import java.util.Arrays;
import java.util.stream.Collectors;

public class Main {
    public static void main(String[] args) {
        int[] numbers = {5, 3, 8, 1, 9, 2};
        Arrays.sort(numbers);
        String line = Arrays.stream(numbers)
                .mapToObj(String::valueOf)
                .collect(Collectors.joining(" "));
        System.out.println(line);
    }
}''',
        "wordcount": '''import java.util.Map;
import java.util.TreeMap;

public class Main {
    public static void main(String[] args) {
        String text = "elma armut elma kiraz armut elma";
        // TreeMap anahtarları alfabetik sırada tutar.
        Map<String, Integer> counts = new TreeMap<>();
        for (String word : text.split(" ")) {
            counts.merge(word, 1, Integer::sum);
        }
        for (Map.Entry<String, Integer> entry : counts.entrySet()) {
            System.out.println(entry.getKey() + ": " + entry.getValue());
        }
    }
}''',
        "class": '''public class Main {
    static class Player {
        private final String name;
        private final int score;

        Player(String name, int score) {
            this.name = name;
            this.score = score;
        }

        String describe() {
            return name + ": " + score + " puan";
        }
    }

    public static void main(String[] args) {
        Player player = new Player("Ada", 36);
        System.out.println(player.describe());
    }
}''',
        "file": '''import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class Main {
    public static void main(String[] args) throws IOException {
        Path path = Path.of("nexus_demo.txt");
        Files.writeString(path, "nexus\\n", StandardCharsets.UTF_8);

        String content = Files.readString(path, StandardCharsets.UTF_8);
        System.out.println(content.strip());
    }
}''',
        "error": '''public class Main {
    public static void main(String[] args) {
        try {
            int number = Integer.parseInt("abc");
            System.out.println(number);
        } catch (NumberFormatException e) {
            System.out.println("Hata bulundu");
        }
    }
}''',
        "gcd": '''public class Main {
    static int gcd(int a, int b) {
        while (b != 0) {
            int remainder = a % b;
            a = b;
            b = remainder;
        }
        return a;
    }

    public static void main(String[] args) {
        System.out.println("gcd(48, 18) = " + gcd(48, 18));
    }
}''',
        "binsearch": '''public class Main {
    static int binarySearch(int[] items, int target) {
        int low = 0;
        int high = items.length - 1;
        while (low <= high) {
            int mid = low + (high - low) / 2;   // taşmaya karşı güvenli orta nokta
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

    public static void main(String[] args) {
        int[] items = {1, 3, 5, 7, 9, 11};
        int index = binarySearch(items, 7);
        if (index >= 0) {
            System.out.println("Bulundu: indeks " + index);
        } else {
            System.out.println("Bulunamadi");
        }
    }
}''',
        "palindrome": '''public class Main {
    static boolean isPalindrome(String text) {
        return text.equals(new StringBuilder(text).reverse().toString());
    }

    public static void main(String[] args) {
        String word = "kayak";
        if (isPalindrome(word)) {
            System.out.println(word + " bir palindrom");
        } else {
            System.out.println(word + " palindrom degil");
        }
    }
}''',
    },
    notes={
        "wordcount": "`HashMap` sırasızdır; alfabetik çıktı için `TreeMap`, ekleme sırası için `LinkedHashMap` kullanılır.",
        "binsearch": "Hazır çözüm olarak `Arrays.binarySearch(dizi, 7)` de kullanılabilir (dizi sıralı olmalı).",
        "error": "`Integer.parseInt` geçersiz metinde denetlenmeyen (unchecked) `NumberFormatException` fırlatır.",
    },
    range_print='''public class Main {
    public static void main(String[] args) {
        for (int i = @A@; i <= @B@; i++) {
            System.out.println(i);
        }
    }
}''',
    range_sum='''import java.util.stream.LongStream;

public class Main {
    public static void main(String[] args) {
        long total = LongStream.rangeClosed(@A@, @B@).sum();
        System.out.println(total);
    }
}''',
    loop_print='''public class Main {
    public static void main(String[] args) {
        for (int i = @A@; i <= @B@; i++) {
            if (@COND@) {
                System.out.println(i);
            }
        }
    }
}''',
    loop_sum='''public class Main {
    public static void main(String[] args) {
        long total = 0;
        for (int i = @A@; i <= @B@; i++) {
            if (@COND@) {
                total += i;
            }
        }
        System.out.println(total);
    }
}''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''// tek satırlık yorum
/* çok satırlı
   yorum */
/** Javadoc: sınıf ve metot belgelendirmesi. */''',
        "degisken": '''String name = "Ada";
int age = 36;
double ratio = 0.75;
var items = new ArrayList<String>();  // Java 10+: yerel tip çıkarımı''',
        "sabit": '''static final int MAX_SIZE = 100;     // sınıf sabiti (gelenek: BÜYÜK_HARF)
final String greeting = "Merhaba";   // yeniden atanamayan yerel değişken''',
        "fonksiyon": '''static int add(int a, int b) {
    return a + b;
}''',
        "kosul": '''if (x > 0) {
    System.out.println("pozitif");
} else if (x == 0) {
    System.out.println("sifir");
}
String sign = x >= 0 ? "arti" : "eksi";  // üçlü işleç''',
        "dongu_for": '''for (int i = 0; i < 5; i++) {
    System.out.println(i);
}
for (String item : items) {
    System.out.println(item);
}''',
        "dongu_while": '''while (n > 0) {
    n--;
}''',
        "liste": '''List<Integer> items = new ArrayList<>(List.of(1, 2, 3));
items.add(4);
int first = items.get(0);
int[] numbers = {5, 3, 8};   // sabit boyutlu dizi
int size = numbers.length;''',
        "sozluk": '''Map<String, Integer> ages = new HashMap<>();
ages.put("Ada", 36);
System.out.println(ages.getOrDefault("Linus", 0));
for (Map.Entry<String, Integer> e : ages.entrySet()) {
    System.out.println(e.getKey() + " " + e.getValue());
}''',
        "metin": '''String name = "nexus";
System.out.println("Merhaba, " + name + "!");
System.out.println(String.format("%s: %d harf", name, name.length()));
System.out.println(name.toUpperCase(Locale.ROOT) + " " + name.replace("x", "ks"));
System.out.println(String.join(", ", List.of("a", "b", "c")));''',
        "sinif": '''public class Point {
    private final int x;
    private final int y;

    public Point(int x, int y) { this.x = x; this.y = y; }
}''',
        "hata": '''try {
    int value = Integer.parseInt(text);
} catch (NumberFormatException e) {
    System.out.println("Hata: " + e.getMessage());
}
throw new IllegalArgumentException("gecersiz deger");  // hata fırlatma''',
        "import": '''import java.util.List;
import java.util.*;                // paketteki tüm türler
import static java.lang.Math.max;  // statik içe aktarma''',
        "giris": '''Scanner scanner = new Scanner(System.in);  // import java.util.Scanner;
String name = scanner.nextLine();
int age = scanner.nextInt();''',
        "lambda": '''Function<Integer, Integer> square = x -> x * x;
System.out.println(square.apply(4));
names.forEach(name -> System.out.println(name));
Comparator<String> byLength = Comparator.comparing(String::length);''',
    },
    extras={
        "http_get": '''import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public class Main {
    public static void main(String[] args) throws Exception {
        HttpClient client = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(10))
                .build();
        HttpRequest request = HttpRequest.newBuilder(URI.create("https://example.com"))
                .GET()
                .build();
        HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
        System.out.println(response.statusCode() + " " + response.body().length());
    }
}''',
        "json": '''// JDK'da JSON kütüphanesi yoktur; bağımlılık: com.fasterxml.jackson.core:jackson-databind
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.LinkedHashMap;
import java.util.Map;

public class Main {
    public static void main(String[] args) throws Exception {
        ObjectMapper mapper = new ObjectMapper();
        Map<String, Object> data = new LinkedHashMap<>();
        data.put("name", "nexus");
        data.put("langs", 35);

        String text = mapper.writerWithDefaultPrettyPrinter().writeValueAsString(data);
        System.out.println(text);

        JsonNode parsed = mapper.readTree(text);
        System.out.println(parsed.get("langs").asInt());
    }
}''',
        "async": '''import java.util.concurrent.CompletableFuture;

public class Main {
    static CompletableFuture<String> fetch(String name, long delayMs) {
        return CompletableFuture.supplyAsync(() -> {
            try {
                Thread.sleep(delayMs);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
            return name + " bitti";
        });
    }

    public static void main(String[] args) {
        CompletableFuture<String> a = fetch("a", 200);
        CompletableFuture<String> b = fetch("b", 100);
        String result = a.thenCombine(b, (x, y) -> x + ", " + y).join();
        System.out.println(result);
    }
}''',
        "web_server": '''import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;

public class Main {
    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", 8080), 0);
        server.createContext("/", exchange -> {
            byte[] body = "Merhaba, nexus!".getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", "text/plain; charset=utf-8");
            exchange.sendResponseHeaders(200, body.length);
            try (OutputStream out = exchange.getResponseBody()) {
                out.write(body);
            }
        });
        server.start();
        System.out.println("http://127.0.0.1:8080 dinleniyor");
    }
}''',
        "db": '''// java.sql arayüzü JDK'dadır; SQLite sürücüsü gerekir: org.xerial:sqlite-jdbc
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class Main {
    public static void main(String[] args) throws SQLException {
        try (Connection con = DriverManager.getConnection("jdbc:sqlite::memory:")) {
            try (Statement st = con.createStatement()) {
                st.execute("CREATE TABLE players (name TEXT, score INTEGER)");
            }
            try (PreparedStatement ps = con.prepareStatement("INSERT INTO players VALUES (?, ?)")) {
                ps.setString(1, "Ada");
                ps.setInt(2, 36);
                ps.executeUpdate();
            }
            try (Statement st = con.createStatement();
                 ResultSet rs = st.executeQuery("SELECT name, score FROM players")) {
                while (rs.next()) {
                    System.out.println(rs.getString("name") + " " + rs.getInt("score"));
                }
            }
        }
    }
}''',
        "cli_args": '''public class Main {
    public static void main(String[] args) {
        if (args.length == 0) {
            System.err.println("Kullanim: java Main <isim> [adet]");
            System.exit(1);
        }
        String name = args[0];
        int count = args.length > 1 ? Integer.parseInt(args[1]) : 1;
        for (int i = 0; i < count; i++) {
            System.out.println("Merhaba, " + name + "!");
        }
    }
}''',
        "regex": '''import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class Main {
    public static void main(String[] args) {
        String text = "Ada 36, Linus 54";
        Pattern pattern = Pattern.compile("([A-Za-z]+) ([0-9]+)");
        Matcher matcher = pattern.matcher(text);
        while (matcher.find()) {
            String name = matcher.group(1);
            int age = Integer.parseInt(matcher.group(2));
            System.out.println(name + " " + age);
        }
    }
}''',
        "datetime": '''import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

public class Main {
    public static void main(String[] args) {
        LocalDateTime now = LocalDateTime.now();
        DateTimeFormatter format = DateTimeFormatter.ofPattern("dd.MM.yyyy HH:mm");
        System.out.println(now.format(format));
        System.out.println(now.plusDays(7).toLocalDate());
    }
}''',
        "random": '''import java.util.List;
import java.util.Random;

public class Main {
    public static void main(String[] args) {
        Random random = new Random();
        System.out.println(random.nextInt(6) + 1);   // 1..6 arası zar
        List<String> choices = List.of("tas", "kagit", "makas");
        System.out.println(choices.get(random.nextInt(choices.size())));
    }
}''',
        "unit_test": '''// Bağımlılık: org.junit.jupiter:junit-jupiter (Maven/Gradle ile çalıştırılır)
import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class CalculatorTest {
    static int add(int a, int b) {
        return a + b;
    }

    @Test
    void addsTwoNumbers() {
        assertEquals(5, add(2, 3));
    }
}''',
        "input": '''import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        System.out.print("Adin: ");
        String name = scanner.nextLine();
        System.out.println("Merhaba, " + name + "!");
    }
}''',
        "thread": '''import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

public class Main {
    public static void main(String[] args) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(4);
        try {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int n = 0; n < 5; n++) {
                final int value = n;
                futures.add(pool.submit(() -> value * value));
            }
            for (Future<Integer> future : futures) {
                System.out.println(future.get());
            }
        } finally {
            pool.shutdown();
        }
    }
}''',
        "gui": '''import java.awt.FlowLayout;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.SwingUtilities;

public class Main {
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            JFrame frame = new JFrame("nexus");
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.setLayout(new FlowLayout());
            frame.add(new JLabel("Merhaba, nexus!"));
            JButton close = new JButton("Kapat");
            close.addActionListener(e -> frame.dispose());
            frame.add(close);
            frame.pack();
            frame.setLocationRelativeTo(null);
            frame.setVisible(true);
        });
    }
}''',
        "game_loop": '''import java.util.Locale;

public class Main {
    public static void main(String[] args) throws InterruptedException {
        double x = 0.0;
        double speed = 40.0;
        long last = System.nanoTime();
        for (int frame = 0; frame < 60; frame++) {
            long now = System.nanoTime();
            double dt = (now - last) / 1_000_000_000.0;
            last = now;
            x += speed * dt;                                  // güncelle
            System.out.printf(Locale.ROOT, "x = %.2f%n", x);  // çiz
            Thread.sleep(16);                                 // ~60 kare/sn
        }
    }
}''',
        "3d": '''import java.io.IOException;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class Main {
    // Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
    public static void main(String[] args) throws IOException {
        int[][] faces = {{1, 2, 4, 3}, {5, 7, 8, 6}, {1, 5, 6, 2}, {3, 4, 8, 7}, {1, 3, 7, 5}, {2, 6, 8, 4}};
        Path path = Path.of("cube.obj");
        try (PrintWriter out = new PrintWriter(Files.newBufferedWriter(path, StandardCharsets.UTF_8))) {
            for (int x = 0; x <= 1; x++) {
                for (int y = 0; y <= 1; y++) {
                    for (int z = 0; z <= 1; z++) {
                        out.printf("v %d %d %d%n", x, y, z);
                    }
                }
            }
            for (int[] face : faces) {
                out.printf("f %d %d %d %d%n", face[0], face[1], face[2], face[3]);
            }
        }
        System.out.println("cube.obj kaydedildi");
    }
}''',
    },
    keywords=(
        "abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class", "const",
        "continue", "default", "do", "double", "else", "enum", "extends", "final", "finally",
        "float", "for", "goto", "if", "implements", "import", "instanceof", "int", "interface",
        "long", "native", "new", "package", "private", "protected", "public", "return", "short",
        "static", "strictfp", "super", "switch", "synchronized", "this", "throw", "throws",
        "transient", "try", "void", "volatile", "while", "true", "false", "null",
        "var", "record", "yield", "sealed", "permits",
    ),
    builtins=(
        "String", "System", "Object", "Integer", "Long", "Double", "Boolean", "Character", "Math",
        "StringBuilder", "List", "ArrayList", "LinkedList", "Map", "HashMap", "TreeMap",
        "LinkedHashMap", "Set", "HashSet", "TreeSet", "ArrayDeque", "Arrays", "Collections",
        "Optional", "Stream", "IntStream", "Collectors", "Iterator", "Comparable", "Comparator",
        "Function", "Supplier", "Consumer", "Predicate", "Runnable", "Thread", "ExecutorService",
        "Executors", "CompletableFuture", "Scanner", "Files", "Path", "Paths", "LocalDate",
        "LocalDateTime", "Duration", "Random", "Pattern", "HttpClient", "Exception",
        "RuntimeException", "IOException", "NumberFormatException", "NullPointerException",
        "IllegalArgumentException", "IndexOutOfBoundsException", "Override", "main", "println",
        "printf", "equals", "hashCode", "toString", "valueOf", "parseInt", "length", "size",
        "charAt", "substring", "format", "join", "stream", "collect",
    ),
    signatures=(
        "public class ", "public static void main(String[] args)", "System.out.println(",
        "System.out.printf(", "import java.", "String[] args", "@Override", "private final ",
        "new ArrayList<>()", "new HashMap<>()", "Integer.parseInt(", "throws IOException",
    ),
)
