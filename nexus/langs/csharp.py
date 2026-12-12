"""C# dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="csharp",
    name="C#",
    aliases=("c#", "csharp", "c sharp"),
    weak_aliases=("cs", "dotnet"),
    fence="csharp",
    year=2000,
    creator="Anders Hejlsberg (Microsoft)",
    paradigm="çok paradigmalı: nesne yönelimli, zorunlu, bileşen yönelimli; fonksiyonel öğeler (lambda, LINQ, desen eşleme)",
    typing="statik, güçlü ve nominal; `var` ile yerel tip çıkarımı, çalışma anında korunan generics, isteğe bağlı `dynamic`",
    execution="derlenir: Roslyn kaynak kodu IL ara diline çevirir, CLR çalışma anında JIT ile makine koduna derler (Native AOT da mümkün)",
    memory="otomatik: nesilsel çöp toplayıcı; dosya/bağlantı gibi kaynaklar `using` + `IDisposable` ile belirli anda bırakılır",
    used_for="web arka ucu (ASP.NET Core), masaüstü (WPF, WinForms, MAUI), oyun geliştirme (Unity), bulut servisleri, araçlar",
    tooling=".NET SDK (dotnet CLI), NuGet (paket), MSBuild (derleme), xUnit / NUnit (test), Visual Studio / Rider / VS Code",
    ext=".cs",
    version="C# 10 / .NET 6+",
    card=(
        "C#, Microsoft'ta Anders Hejlsberg liderliğindeki ekibin 2000'de duyurduğu, 2002'de "
        ".NET Framework 1.0 ile yayımlanan ve bugün açık kaynak .NET platformunun ana dili olan "
        "nesne yönelimli, çok paradigmalı bir dildir. Statik, güçlü ve nominal tiplidir; `var` ile "
        "yerel tip çıkarımı, çalışma anında korunan generics, değer tipi (struct) ile referans tipi "
        "(class) ayrımı ve C# 8'den beri null olabilir referans tipi uyarıları sunar. Roslyn "
        "derleyicisi kaynak kodu IL ara diline çevirir; CLR bunu çalışma anında JIT ile makine "
        "koduna derler, Native AOT ile önceden derleme de mümkündür. Bellek nesilsel çöp "
        "toplayıcıyla otomatik yönetilir; dosya ve bağlantı gibi kaynaklar `using` ile belirli anda "
        "bırakılır. Eşzamanlılık `Task` tabanlı `async`/`await`, `Parallel` ve iş parçacıklarıyla "
        "yapılır. Web arka ucu (ASP.NET Core), masaüstü (WPF, WinForms, MAUI) ve Unity ile oyun "
        "geliştirmede yaygındır; paketler NuGet üzerinden dağıtılır."
    ),
    pitfalls=(
        "Örtük `using` kapalı bir projede `using System.Linq;` yazmadan `numbers.Where(...)` çağırmak `CS1061` derleme hatası verir; gereken `using` yönergelerini açıkça yaz.",
        "`Dictionary<string, int>` gezilirken sıra garanti değildir; alfabetik çıktı için `SortedDictionary<string, int>` ya da `OrderBy(p => p.Key)` kullan.",
        "`int.Parse(\"abc\")` `FormatException` fırlatır; kullanıcı girdisini istisnasız denetlemek için `int.TryParse(text, out int n)` kullan.",
        "Diziyi doğrudan yazdırmak içeriği değil tip adını basar: `Console.WriteLine(new[] { 1, 2 })` çıktısı `System.Int32[]` olur; `string.Join(\" \", dizi)` kullan.",
        "Kültüre duyarlı metin işlemleri Türkçe yerel ayarda şaşırtır: `\"TITLE\".ToLower()` sonucu `\"tıtle\"` olur; makine metinlerinde `ToLowerInvariant()` ve `StringComparison.Ordinal` kullan.",
    ),
    filename="main.cs",
    run_cmd="dotnet run main.cs",
    toolchain=".NET SDK 6+ (dotnet.microsoft.com); tek dosyayı `dotnet run main.cs` ile çalıştırmak .NET 10 SDK ister, eski SDK'larda kod `dotnet new console` projesine konup `dotnet run` ile çalıştırılır",
    comment="//",
    index_base=0,
    snippets={
        "hello": '''using System;

Console.WriteLine("Merhaba, nexus!");''',
        "fibonacci": '''using System;
using System.Collections.Generic;

// İlk n Fibonacci sayısını liste olarak döndürür.
static List<long> Fibonacci(int n)
{
    var seq = new List<long>();
    long a = 0, b = 1;
    for (int i = 0; i < n; i++)
    {
        seq.Add(a);
        (a, b) = (b, a + b);
    }
    return seq;
}

Console.WriteLine(string.Join(" ", Fibonacci(10)));''',
        "factorial": '''using System;

static long Factorial(int n)
{
    long result = 1;
    for (int i = 2; i <= n; i++)
    {
        result *= i;
    }
    return result;
}

Console.WriteLine($"10! = {Factorial(10)}");''',
        "primes": '''using System;
using System.Linq;

static bool IsPrime(int n)
{
    if (n < 2)
    {
        return false;
    }
    for (int i = 2; i * i <= n; i++)
    {
        if (n % i == 0)
        {
            return false;
        }
    }
    return true;
}

var primes = Enumerable.Range(2, 29).Where(IsPrime);   // 2..30
Console.WriteLine(string.Join(" ", primes));''',
        "fizzbuzz": '''using System;

for (int i = 1; i <= 15; i++)
{
    string line = (i % 3, i % 5) switch
    {
        (0, 0) => "FizzBuzz",
        (0, _) => "Fizz",
        (_, 0) => "Buzz",
        _ => i.ToString(),
    };
    Console.WriteLine(line);
}''',
        "reverse": '''using System;

string text = "nexus";
char[] chars = text.ToCharArray();
Array.Reverse(chars);
Console.WriteLine(new string(chars));''',
        "sort": '''using System;

int[] numbers = { 5, 3, 8, 1, 9, 2 };
Array.Sort(numbers);
Console.WriteLine(string.Join(" ", numbers));''',
        "wordcount": '''using System;
using System.Collections.Generic;

string text = "elma armut elma kiraz armut elma";
var counts = new SortedDictionary<string, int>(StringComparer.Ordinal);
foreach (string word in text.Split(' ', StringSplitOptions.RemoveEmptyEntries))
{
    counts[word] = counts.GetValueOrDefault(word) + 1;
}

foreach (var (word, count) in counts)
{
    Console.WriteLine($"{word}: {count}");
}''',
        "class": '''using System;

var player = new Player("Ada", 36);
Console.WriteLine(player.Describe());

class Player
{
    public string Name { get; }
    public int Score { get; }

    public Player(string name, int score)
    {
        Name = name;
        Score = score;
    }

    public string Describe() => $"{Name}: {Score} puan";
}''',
        "file": '''using System;
using System.IO;

const string path = "nexus_demo.txt";
File.WriteAllText(path, "nexus\\n");

string content = File.ReadAllText(path);
Console.WriteLine(content.Trim());''',
        "error": '''using System;

try
{
    int number = int.Parse("abc");
    Console.WriteLine(number);
}
catch (FormatException)
{
    Console.WriteLine("Hata bulundu");
}''',
        "gcd": '''using System;

static int Gcd(int a, int b)
{
    while (b != 0)
    {
        (a, b) = (b, a % b);
    }
    return a;
}

Console.WriteLine($"gcd(48, 18) = {Gcd(48, 18)}");''',
        "binsearch": '''using System;

static int BinarySearch(int[] items, int target)
{
    int low = 0, high = items.Length - 1;
    while (low <= high)
    {
        int mid = low + (high - low) / 2;
        if (items[mid] == target)
        {
            return mid;
        }
        if (items[mid] < target)
        {
            low = mid + 1;
        }
        else
        {
            high = mid - 1;
        }
    }
    return -1;
}

int[] numbers = { 1, 3, 5, 7, 9, 11 };
int index = BinarySearch(numbers, 7);
Console.WriteLine(index >= 0 ? $"Bulundu: indeks {index}" : "Bulunamadi");''',
        "palindrome": '''using System;

static bool IsPalindrome(string text)
{
    for (int left = 0, right = text.Length - 1; left < right; left++, right--)
    {
        if (text[left] != text[right])
        {
            return false;
        }
    }
    return true;
}

string word = "kayak";
Console.WriteLine(IsPalindrome(word) ? $"{word} bir palindrom" : $"{word} palindrom degil");''',
    },
    notes={
        "hello": "Örnekler üst düzey deyimlerle (top-level statements, C# 9+) yazıldı; klasik biçimde aynı kod `static void Main()` içine konur.",
        "wordcount": "`SortedDictionary` anahtarları sıralı tutar; `Dictionary` kullanırsan sırayı `OrderBy(p => p.Key, StringComparer.Ordinal)` ile ver.",
        "error": "İstisnasız doğrulama için `int.TryParse(\"abc\", out int n)` false döner ve daha hızlıdır.",
        "binsearch": "Hazır sürüm: `Array.BinarySearch(numbers, 7)` (bulunamazsa negatif bir değer döner).",
    },
    range_print='''using System;

for (int i = @A@; i <= @B@; i++)
{
    Console.WriteLine(i);
}''',
    range_sum='''using System;

long total = 0;
for (int i = @A@; i <= @B@; i++)
{
    total += i;
}
Console.WriteLine(total);''',
    loop_print='''using System;

for (int i = @A@; i <= @B@; i++)
{
    if (@COND@)
    {
        Console.WriteLine(i);
    }
}''',
    loop_sum='''using System;

long total = 0;
for (int i = @A@; i <= @B@; i++)
{
    if (@COND@)
    {
        total += i;
    }
}
Console.WriteLine(total);''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": '''// tek satırlık yorum
/* çok satırlı
   yorum */
/// <summary>XML belge yorumu (IntelliSense'te görünür)</summary>''',
        "degisken": '''var name = "Ada";     // tip çıkarımı: string
int age = 36;
double ratio = 0.75;
decimal price = 9.99m;  // para hesapları için''',
        "sabit": '''const int MaxSize = 100;                          // derleme zamanı sabiti
static readonly DateTime Started = DateTime.Now;  // sınıf alanı: çalışma anında bir kez atanır''',
        "fonksiyon": '''static int Add(int a, int b = 0)
{
    return a + b;
}

static int Square(int x) => x * x;   // ifade gövdeli''',
        "kosul": '''if (x > 0)
    Console.WriteLine("pozitif");
else if (x == 0)
    Console.WriteLine("sifir");
else
    Console.WriteLine("negatif");''',
        "dongu_for": '''for (int i = 0; i < 5; i++)
    Console.WriteLine(i);

foreach (var item in items)
    Console.WriteLine(item);''',
        "dongu_while": '''while (n > 0)
{
    n--;
}''',
        "liste": '''var items = new List<int> { 1, 2, 3 };
items.Add(4);
int first = items[0];
int[] fixedSize = { 5, 3, 8 };                     // sabit boyutlu dizi
var squares = items.Select(x => x * x).ToList();   // using System.Linq;''',
        "sozluk": '''var ages = new Dictionary<string, int> { ["Ada"] = 36 };
ages["Linus"] = 54;
Console.WriteLine(ages.GetValueOrDefault("Ada", 0));
foreach (var (name, age) in ages)
    Console.WriteLine($"{name} {age}");''',
        "metin": '''string name = "nexus";
Console.WriteLine($"Merhaba, {name}!");
Console.WriteLine($"{name.ToUpperInvariant()} {name.Length} {name.Replace("x", "ks")}");
string csv = string.Join(", ", new[] { "elma", "armut" });
var sb = new StringBuilder().Append("a").Append('b');   // döngüde birleştirme için''',
        "sinif": '''public class Point
{
    public int X { get; set; }
    public int Y { get; set; }
}
public record Vector(double X, double Y);   // C# 9+: değer eşitlikli kayıt tipi''',
        "hata": '''try { Console.WriteLine(int.Parse(text)); }
catch (FormatException ex) { Console.WriteLine($"Hata: {ex.Message}"); }
finally { Console.WriteLine("bitti"); }

bool ok = int.TryParse(text, out int n);   // istisnasız alternatif''',
        "import": '''using System;
using System.Collections.Generic;
using System.Linq;
using static System.Math;                       // Sqrt(2) gibi doğrudan çağrı
using Json = System.Text.Json.JsonSerializer;   // takma ad''',
        "giris": '''Console.Write("Adin: ");
string name = Console.ReadLine() ?? "";
int age = int.TryParse(Console.ReadLine(), out int n) ? n : 0;''',
        "lambda": '''Func<int, int> square = x => x * x;
Action<string> greet = name => Console.WriteLine($"Merhaba, {name}!");
Console.WriteLine(square(4));
var evens = numbers.Where(n => n % 2 == 0).ToList();''',
    },
    extras={
        "http_get": '''using System;
using System.Net.Http;

using var client = new HttpClient { Timeout = TimeSpan.FromSeconds(10) };
using HttpResponseMessage response = await client.GetAsync("https://example.com");
string body = await response.Content.ReadAsStringAsync();
Console.WriteLine($"{(int)response.StatusCode} {body.Length}");''',
        "json": '''using System;
using System.Text.Json;

var project = new Project("nexus", 35);
string text = JsonSerializer.Serialize(project, new JsonSerializerOptions { WriteIndented = true });
Console.WriteLine(text);

Project parsed = JsonSerializer.Deserialize<Project>(text);
Console.WriteLine(parsed.Langs);

record Project(string Name, int Langs);''',
        "async": '''using System;
using System.Threading.Tasks;

static async Task<string> FetchAsync(string name, int delayMs)
{
    await Task.Delay(delayMs);
    return $"{name} bitti";
}

string[] results = await Task.WhenAll(FetchAsync("a", 200), FetchAsync("b", 100));
Console.WriteLine(string.Join(", ", results));''',
        "web_server": '''using System;
using System.Net;
using System.Text;

using var listener = new HttpListener();
listener.Prefixes.Add("http://localhost:8080/");
listener.Start();
Console.WriteLine("http://localhost:8080/ dinleniyor (Ctrl+C ile durdur)");

while (true)
{
    HttpListenerContext context = await listener.GetContextAsync();
    byte[] body = Encoding.UTF8.GetBytes("Merhaba, nexus!");
    context.Response.ContentType = "text/plain; charset=utf-8";
    context.Response.ContentLength64 = body.Length;
    await context.Response.OutputStream.WriteAsync(body);
    context.Response.Close();
}''',
        "db": '''// Paket gerekir: dotnet add package Microsoft.Data.Sqlite
using System;
using Microsoft.Data.Sqlite;

using var connection = new SqliteConnection("Data Source=:memory:");
connection.Open();

using (var create = connection.CreateCommand())
{
    create.CommandText = "CREATE TABLE players (name TEXT, score INTEGER)";
    create.ExecuteNonQuery();
}

using (var insert = connection.CreateCommand())
{
    insert.CommandText = "INSERT INTO players VALUES ($name, $score)";
    insert.Parameters.AddWithValue("$name", "Ada");
    insert.Parameters.AddWithValue("$score", 36);
    insert.ExecuteNonQuery();
}

using var query = connection.CreateCommand();
query.CommandText = "SELECT name, score FROM players";
using var reader = query.ExecuteReader();
while (reader.Read())
{
    Console.WriteLine($"{reader.GetString(0)} {reader.GetInt32(1)}");
}''',
        "cli_args": '''using System;

// Kullanım: dotnet run -- Ada 3
if (args.Length == 0)
{
    Console.Error.WriteLine("Kullanim: nexusapp <isim> [adet]");
    return 1;
}

string name = args[0];
int count = args.Length > 1 && int.TryParse(args[1], out int n) ? n : 1;
for (int i = 0; i < count; i++)
{
    Console.WriteLine($"Merhaba, {name}!");
}
return 0;''',
        "regex": '''using System;
using System.Text.RegularExpressions;

string text = "Ada 36, Linus 54";
foreach (Match m in Regex.Matches(text, @"([A-Za-z]+) ([0-9]+)"))
{
    Console.WriteLine($"{m.Groups[1].Value} {int.Parse(m.Groups[2].Value)}");
}''',
        "datetime": '''using System;

DateTime now = DateTime.Now;
Console.WriteLine(now.ToString("dd.MM.yyyy HH:mm"));
Console.WriteLine(now.AddDays(7).ToString("yyyy-MM-dd"));

TimeSpan left = new DateTime(now.Year + 1, 1, 1) - now;
Console.WriteLine($"Yilbasina {left.Days} gun var");''',
        "random": '''using System;

Random random = Random.Shared;            // .NET 6+: paylaşılan örnek
Console.WriteLine(random.Next(1, 7));     // 1..6 arası zar (üst sınır hariç)

string[] choices = { "tas", "kagit", "makas" };
Console.WriteLine(choices[random.Next(choices.Length)]);''',
        "unit_test": '''// Test projesi: dotnet new xunit && dotnet test
using Xunit;

public static class Calculator
{
    public static int Add(int a, int b) => a + b;
}

public class CalculatorTests
{
    [Fact]
    public void Add_ReturnsSum()
    {
        Assert.Equal(5, Calculator.Add(2, 3));
    }

    [Theory]
    [InlineData(1, 1, 2)]
    [InlineData(-2, 2, 0)]
    public void Add_WorksForManyInputs(int a, int b, int expected)
    {
        Assert.Equal(expected, Calculator.Add(a, b));
    }
}''',
        "input": '''using System;

Console.Write("Adin: ");
string name = Console.ReadLine() ?? "";
Console.WriteLine($"Merhaba, {name}!");''',
        "thread": '''using System;
using System.Threading;
using System.Threading.Tasks;

var worker = new Thread(() => Console.WriteLine("Ayri is parcacigi calisti"));
worker.Start();
worker.Join();

long total = 0;
Parallel.For(1, 1001, i => Interlocked.Add(ref total, i));
Console.WriteLine(total);   // 500500

int square = await Task.Run(() => 12 * 12);
Console.WriteLine(square);''',
        "gui": '''// Windows: csproj'da <TargetFramework>net6.0-windows</TargetFramework> ve <UseWindowsForms>true</UseWindowsForms>
using System;
using System.Drawing;
using System.Windows.Forms;

static class Program
{
    [STAThread]
    static void Main()
    {
        Application.EnableVisualStyles();
        var form = new Form { Text = "nexus", ClientSize = new Size(300, 120) };
        var label = new Label { Text = "Merhaba, nexus!", AutoSize = true, Location = new Point(20, 20) };
        var button = new Button { Text = "Kapat", Location = new Point(20, 60) };
        button.Click += (sender, e) => form.Close();
        form.Controls.Add(label);
        form.Controls.Add(button);
        Application.Run(form);
    }
}''',
        "game_loop": '''using System;
using System.Diagnostics;
using System.Threading;

// Unity'de aynı mantık MonoBehaviour.Update() içinde Time.deltaTime ile yazılır.
double x = 0, speed = 40;
var clock = Stopwatch.StartNew();
double last = clock.Elapsed.TotalSeconds;
for (int frame = 0; frame < 60; frame++)
{
    double now = clock.Elapsed.TotalSeconds;
    double dt = now - last;
    last = now;
    x += speed * dt;                    // güncelle
    Console.WriteLine($"x = {x:F2}");   // çiz
    Thread.Sleep(1000 / 60);            // kare hızını sabitle
}''',
        "3d": '''using System;
using System.IO;
using System.Text;

// Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
var obj = new StringBuilder();
foreach (int x in new[] { 0, 1 })
    foreach (int y in new[] { 0, 1 })
        foreach (int z in new[] { 0, 1 })
            obj.Append($"v {x} {y} {z}\\n");

int[][] faces =
{
    new[] { 1, 2, 4, 3 }, new[] { 5, 7, 8, 6 }, new[] { 1, 5, 6, 2 },
    new[] { 3, 4, 8, 7 }, new[] { 1, 3, 7, 5 }, new[] { 2, 6, 8, 4 },
};
foreach (int[] face in faces)
{
    obj.Append("f " + string.Join(" ", face) + "\\n");
}

File.WriteAllText("cube.obj", obj.ToString());
Console.WriteLine("cube.obj kaydedildi");''',
    },
    keywords=(
        "abstract", "as", "base", "bool", "break", "byte", "case", "catch", "char", "checked",
        "class", "const", "continue", "decimal", "default", "delegate", "do", "double", "else",
        "enum", "event", "explicit", "extern", "false", "finally", "fixed", "float", "for",
        "foreach", "goto", "if", "implicit", "in", "int", "interface", "internal", "is", "lock",
        "long", "namespace", "new", "null", "object", "operator", "out", "override", "params",
        "private", "protected", "public", "readonly", "ref", "return", "sbyte", "sealed", "short",
        "sizeof", "stackalloc", "static", "string", "struct", "switch", "this", "throw", "true",
        "try", "typeof", "uint", "ulong", "unchecked", "unsafe", "ushort", "using", "virtual",
        "void", "volatile", "while",
        # bağlamsal anahtar kelimeler
        "var", "async", "await", "yield", "record", "init", "get", "set", "value", "when",
        "where", "nameof", "dynamic", "partial", "global", "with", "and", "or", "not", "from",
        "select", "orderby", "group", "into", "let", "join",
    ),
    builtins=(
        "Console", "WriteLine", "Write", "ReadLine", "String", "Int32", "Int64", "Double",
        "Boolean", "Char", "Object", "List", "Dictionary", "SortedDictionary", "HashSet", "Queue",
        "Stack", "Array", "Span", "Enumerable", "IEnumerable", "IDisposable", "Math", "DateTime",
        "TimeSpan", "Task", "Func", "Action", "Exception", "FormatException", "ArgumentException",
        "InvalidOperationException", "NullReferenceException", "IndexOutOfRangeException",
        "StringBuilder", "File", "Path", "Directory", "Regex", "HttpClient", "JsonSerializer",
        "Random", "Guid", "Convert", "Stopwatch", "Parse", "TryParse", "ToString", "Join", "Split",
        "Select", "Where", "OrderBy", "GroupBy", "ToList", "ToArray", "Count", "Sum", "Any",
        "First", "Add", "Contains", "Length", "Substring", "Replace", "Trim", "Main", "System",
        "Linq", "Collections", "Generic", "Threading", "Tasks", "IO", "Text",
    ),
    signatures=(
        "using System;", "using System.Linq;", "Console.WriteLine(", "Console.WriteLine($\"",
        "static void Main(", "string[] args", "{ get; set; }", "foreach (var ", "new List<",
        "namespace ",
    ),
)
