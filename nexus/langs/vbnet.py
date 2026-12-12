"""VB.NET (Visual Basic .NET) dil paketi."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="vbnet",
    name="VB.NET",
    aliases=("vb net", "vbnet", "visual basic", "visual basic net"),
    weak_aliases=("vb", "basic"),
    fence="vbnet",
    year=2002,
    creator="Microsoft (klasik Visual Basic'in .NET için yeniden tasarımı)",
    paradigm="çok paradigmalı: nesne yönelimli, zorunlu (imperative), olay güdümlü; fonksiyonel öğeler (lambda, LINQ)",
    typing="statik; `Option Strict On` ile güçlü, `Option Strict Off` ile örtük daraltıcı dönüşüm ve geç bağlamaya izin verir; `Option Infer` ile yerel tip çıkarımı; büyük/küçük harfe duyarsız",
    execution="derlenir: Roslyn'deki VB derleyicisi (vbc) kaynak kodu IL ara diline çevirir, CLR çalışma anında JIT ile makine koduna derler",
    memory="otomatik: .NET nesilsel çöp toplayıcı; dosya/bağlantı gibi kaynaklar `Using` bloğu + `IDisposable` ile belirli anda bırakılır",
    used_for="Windows masaüstü uygulamaları (WinForms, WPF), kurumsal iş yazılımları, Office eklentileri (VSTO), eski VB kod tabanlarının bakımı",
    tooling=".NET SDK (dotnet CLI, `dotnet new console -lang VB`), MSBuild (.vbproj), NuGet (paket), MSTest / xUnit / NUnit (test), Visual Studio",
    ext=".vb",
    version="Visual Basic 16.9 / .NET 6+",
    card=(
        "VB.NET (Visual Basic .NET), Microsoft'un klasik Visual Basic'i .NET platformu için baştan "
        "tasarlayıp 2002'de Visual Studio .NET ve .NET Framework 1.0 ile yayımladığı nesne yönelimli "
        "bir dildir; sözdizimi VB6'ya benzese de onunla geriye dönük uyumlu değildir. Statik tiplidir: "
        "`Option Strict On` ile güçlü tip denetimi yapar, `Option Infer` ile yerel tip çıkarımı sunar, "
        "`Option Strict Off` ise örtük daraltıcı dönüşümlere ve geç bağlamaya izin verir. Bloklar süslü "
        "parantez yerine `End If`, `End Sub` gibi İngilizce anahtar kelimelerle kapanır ve dil büyük/küçük "
        "harfe duyarsızdır. C# ile aynı Roslyn derleyici altyapısını, IL ara dilini, CLR çalışma "
        "zamanını, nesilsel çöp toplayıcıyı ve tüm .NET kütüphanelerini paylaşır; eşzamanlılık "
        "`Async`/`Await`, `Task` ve `Parallel` ile yapılır, LINQ sorgu sözdizimi ve XML değişmezleri "
        "dile özgü güçlü yanlarıdır. Windows masaüstü (WinForms, WPF) ve kurumsal iş uygulamalarında "
        "yaygındır. Microsoft 2020'de VB'yi .NET 5 ve sonrasında desteklemeyi sürdüreceğini, ancak dile "
        "yeni özellik eklemeyi planlamadığını açıkladı."
    ),
    pitfalls=(
        "Dizi bildirimindeki sayı eleman adedi değil son indekstir: `Dim a(5) As Integer` 0..5 arası 6 elemanlı dizi oluşturur.",
        "`/` her zaman ondalıklı böler: `7 / 2` sonucu `3.5` olur; tam sayı bölmesi için `7 \\ 2` (sonuç `3`), kalan için `Mod` kullan.",
        "`And` ve `Or` kısa devre yapmaz: `If obj IsNot Nothing And obj.Value > 0` yine de `obj.Value`'yu değerlendirip `NullReferenceException` fırlatır; `AndAlso` / `OrElse` kullan.",
        "`Option Strict Off` (Visual Studio şablonlarının varsayılanı) `Dim n As Integer = \"12\"` gibi örtük dönüşümleri sessizce derler; dosyanın başına `Option Strict On` yaz.",
        "`CInt` ve `CLng` banker yuvarlaması yapar: `CInt(2.5)` sonucu `2`, `CInt(3.5)` sonucu `4` olur; kesmek için `Math.Truncate` ya da `Fix` kullan.",
    ),
    filename="main.vb",
    run_cmd="dotnet run",
    toolchain=".NET SDK 6+ (dotnet.microsoft.com); kod `dotnet new console -lang VB` ile açılan projede Program.vb yerine konup `dotnet run` ile çalıştırılır",
    comment="'",
    index_base=0,
    snippets={
        "hello": '''Option Strict On

Imports System

Module Program
    Sub Main()
        Console.WriteLine("Merhaba, nexus!")
    End Sub
End Module''',
        "fibonacci": '''Option Strict On

Imports System
Imports System.Collections.Generic

Module Program
    ' İlk n Fibonacci sayısını liste olarak döndürür.
    Function Fibonacci(n As Integer) As List(Of Long)
        Dim seq As New List(Of Long)()
        Dim a As Long = 0
        Dim b As Long = 1
        For i As Integer = 1 To n
            seq.Add(a)
            Dim sum As Long = a + b
            a = b
            b = sum
        Next
        Return seq
    End Function

    Sub Main()
        Console.WriteLine(String.Join(" ", Fibonacci(10)))
    End Sub
End Module''',
        "factorial": '''Option Strict On

Imports System

Module Program
    Function Factorial(n As Integer) As Long
        Dim result As Long = 1
        For i As Integer = 2 To n
            result *= i
        Next
        Return result
    End Function

    Sub Main()
        Console.WriteLine($"10! = {Factorial(10)}")
    End Sub
End Module''',
        "primes": '''Option Strict On

Imports System
Imports System.Collections.Generic

Module Program
    Function IsPrime(n As Integer) As Boolean
        If n < 2 Then Return False
        Dim i As Integer = 2
        While i * i <= n
            If n Mod i = 0 Then Return False
            i += 1
        End While
        Return True
    End Function

    Sub Main()
        Dim primes As New List(Of Integer)()
        For n As Integer = 2 To 30
            If IsPrime(n) Then primes.Add(n)
        Next
        Console.WriteLine(String.Join(" ", primes))
    End Sub
End Module''',
        "fizzbuzz": '''Option Strict On

Imports System

Module Program
    Sub Main()
        For i As Integer = 1 To 15
            If i Mod 15 = 0 Then
                Console.WriteLine("FizzBuzz")
            ElseIf i Mod 3 = 0 Then
                Console.WriteLine("Fizz")
            ElseIf i Mod 5 = 0 Then
                Console.WriteLine("Buzz")
            Else
                Console.WriteLine(i)
            End If
        Next
    End Sub
End Module''',
        "reverse": '''Option Strict On

Imports System
Imports Microsoft.VisualBasic

Module Program
    Sub Main()
        Dim text As String = "nexus"
        Console.WriteLine(StrReverse(text))
    End Sub
End Module''',
        "sort": '''Option Strict On

Imports System

Module Program
    Sub Main()
        Dim numbers As Integer() = {5, 3, 8, 1, 9, 2}
        Array.Sort(numbers)
        Console.WriteLine(String.Join(" ", numbers))
    End Sub
End Module''',
        "wordcount": '''Option Strict On

Imports System
Imports System.Collections.Generic

Module Program
    Sub Main()
        Dim text As String = "elma armut elma kiraz armut elma"
        Dim counts As New SortedDictionary(Of String, Integer)(StringComparer.Ordinal)
        For Each word As String In text.Split(" "c)
            If counts.ContainsKey(word) Then
                counts(word) += 1
            Else
                counts(word) = 1
            End If
        Next

        For Each pair As KeyValuePair(Of String, Integer) In counts
            Console.WriteLine($"{pair.Key}: {pair.Value}")
        Next
    End Sub
End Module''',
        "class": '''Option Strict On

Imports System

Public Class Player
    Public ReadOnly Property Name As String
    Public ReadOnly Property Score As Integer

    Public Sub New(name As String, score As Integer)
        Me.Name = name
        Me.Score = score
    End Sub

    Public Function Describe() As String
        Return $"{Name}: {Score} puan"
    End Function
End Class

Module Program
    Sub Main()
        Dim ada As New Player("Ada", 36)
        Console.WriteLine(ada.Describe())
    End Sub
End Module''',
        "file": '''Option Strict On

Imports System
Imports System.IO

Module Program
    Sub Main()
        Const fileName As String = "nexus_demo.txt"

        Using writer As New StreamWriter(fileName)
            writer.WriteLine("nexus")
        End Using

        Using reader As New StreamReader(fileName)
            Console.WriteLine(reader.ReadToEnd().Trim())
        End Using
    End Sub
End Module''',
        "error": '''Option Strict On

Imports System

Module Program
    Sub Main()
        Try
            Dim number As Integer = Integer.Parse("abc")
            Console.WriteLine(number)
        Catch ex As FormatException
            Console.WriteLine("Hata bulundu")
        End Try
    End Sub
End Module''',
        "gcd": '''Option Strict On

Imports System

Module Program
    Function Gcd(a As Integer, b As Integer) As Integer
        While b <> 0
            Dim remainder As Integer = a Mod b
            a = b
            b = remainder
        End While
        Return a
    End Function

    Sub Main()
        Console.WriteLine($"gcd(48, 18) = {Gcd(48, 18)}")
    End Sub
End Module''',
        "binsearch": '''Option Strict On

Imports System

Module Program
    Function BinarySearch(items As Integer(), target As Integer) As Integer
        Dim low As Integer = 0
        Dim high As Integer = items.Length - 1
        While low <= high
            Dim mid As Integer = (low + high) \\ 2
            If items(mid) = target Then
                Return mid
            ElseIf items(mid) < target Then
                low = mid + 1
            Else
                high = mid - 1
            End If
        End While
        Return -1
    End Function

    Sub Main()
        Dim numbers As Integer() = {1, 3, 5, 7, 9, 11}
        Dim index As Integer = BinarySearch(numbers, 7)
        If index >= 0 Then
            Console.WriteLine($"Bulundu: indeks {index}")
        Else
            Console.WriteLine("Bulunamadi")
        End If
    End Sub
End Module''',
        "palindrome": '''Option Strict On

Imports System
Imports Microsoft.VisualBasic

Module Program
    Function IsPalindrome(text As String) As Boolean
        Return text = StrReverse(text)
    End Function

    Sub Main()
        Dim word As String = "kayak"
        If IsPalindrome(word) Then
            Console.WriteLine($"{word} bir palindrom")
        Else
            Console.WriteLine($"{word} palindrom degil")
        End If
    End Sub
End Module''',
    },
    notes={
        "reverse": "`StrReverse` Microsoft.VisualBasic kütüphanesinin yerleşik fonksiyonudur; saf .NET yolu `ToCharArray` + `Array.Reverse` kullanmaktır.",
        "binsearch": "Hazır sürüm de vardır: `Array.BinarySearch(numbers, 7)` aynı indeksi döndürür.",
        "file": "`Using` bloğu dosyayı hata olsa bile kapatır.",
    },
    range_print='''Option Strict On

Imports System

Module Program
    Sub Main()
        For i As Integer = @A@ To @B@
            Console.WriteLine(i)
        Next
    End Sub
End Module''',
    range_sum='''Option Strict On

Imports System

Module Program
    Sub Main()
        Dim total As Long = 0
        For i As Integer = @A@ To @B@
            total += i
        Next
        Console.WriteLine(total)
    End Sub
End Module''',
    loop_print='''Option Strict On

Imports System

Module Program
    Sub Main()
        For i As Integer = @A@ To @B@
            If @COND@ Then
                Console.WriteLine(i)
            End If
        Next
    End Sub
End Module''',
    loop_sum='''Option Strict On

Imports System

Module Program
    Sub Main()
        Dim total As Long = 0
        For i As Integer = @A@ To @B@
            If @COND@ Then
                total += i
            End If
        Next
        Console.WriteLine(total)
    End Sub
End Module''',
    cond_mod="i Mod @K@ = 0",
    cond_notmod="i Mod @K@ <> 0",
    cond_and="@X@ AndAlso @Y@",
    syntax={
        "yorum": """' tek satırlık yorum (VB'de blok yorum yoktur)
REM eski usul yorum
''' <summary>XML belge yorumu (IntelliSense'te görünür)</summary>""",
        "degisken": '''Dim name As String = "Ada"
Dim age As Integer = 36
Dim ratio = 0.75            ' Option Infer On: tip Double çıkarılır
Dim price As Decimal = 9.99D ' para hesapları için''',
        "sabit": '''Const MaxSize As Integer = 100                         ' derleme zamanı sabiti
Private ReadOnly StartedAt As DateTime = DateTime.Now  ' alan: çalışma anında bir kez atanır''',
        "fonksiyon": '''Function Add(a As Integer, Optional b As Integer = 0) As Integer
    Return a + b
End Function
Sub Greet(name As String) ' değer döndürmeyen yordam
    Console.WriteLine("Merhaba, " & name)
End Sub''',
        "kosul": '''If x > 0 Then
    Console.WriteLine("pozitif")
ElseIf x = 0 Then
    Console.WriteLine("sifir")
End If
Dim sign As String = If(x < 0, "negatif", "pozitif veya sifir") ' üçlü If''',
        "dongu_for": '''For i As Integer = 0 To 4   ' 4 dahil; Step 2 ile adım verilir
    Console.WriteLine(i)
Next
For Each item As String In items
    Console.WriteLine(item)
Next''',
        "dongu_while": '''While n > 0
    n -= 1
End While
Do
    n += 1
Loop Until n >= 10''',
        "liste": '''Dim fixedSize As Integer() = {5, 3, 8}           ' sabit boyutlu dizi
Dim items As New List(Of Integer) From {1, 2, 3}
items.Add(4)
Dim first As Integer = items(0)                   ' indeks için ( ) kullanılır
Dim squares = items.Select(Function(x) x * x).ToList() ' Imports System.Linq''',
        "sozluk": '''Dim ages As New Dictionary(Of String, Integer) From {{"Ada", 36}}
ages("Linus") = 54
Console.WriteLine(ages.ContainsKey("Ada"))
For Each pair In ages
    Console.WriteLine($"{pair.Key} {pair.Value}")
Next''',
        "metin": '''Dim name As String = "nexus"
Console.WriteLine($"Merhaba, {name}!")
Console.WriteLine("Merhaba, " & name & "!")   ' & birleştirme işleci
Console.WriteLine($"{name.ToUpper()} {name.Length} {name.Replace("x", "ks")}")
Dim csv As String = String.Join(", ", {"elma", "armut"})''',
        "sinif": '''Public Class Point
    Public Property X As Integer
    Public Property Y As Integer
End Class

Dim p As New Point With {.X = 3, .Y = 4} ' nesne başlatıcı''',
        "hata": '''Try
    Dim value As Integer = Integer.Parse(text)
Catch ex As FormatException
    Console.WriteLine("Hata: " & ex.Message)
Finally
    Console.WriteLine("bitti")
End Try''',
        "import": '''Imports System.IO
Imports System.Collections.Generic
Imports Con = System.Console ' takma ad: Con.WriteLine("x")''',
        "giris": '''Console.Write("Adin: ")
Dim name As String = Console.ReadLine()
Dim age As Integer = Integer.Parse(Console.ReadLine())''',
        "lambda": '''Dim square As Func(Of Integer, Integer) = Function(x) x * x
Console.WriteLine(square(4))
Dim log As Action(Of String) = Sub(msg) Console.WriteLine(msg)''',
    },
    extras={
        "http_get": '''Option Strict On

Imports System
Imports System.Net.Http
Imports System.Threading.Tasks

Module Program
    Private ReadOnly Client As New HttpClient()

    Async Function FetchAsync(url As String) As Task
        Using response As HttpResponseMessage = Await Client.GetAsync(url)
            Dim body As String = Await response.Content.ReadAsStringAsync()
            Console.WriteLine($"{CInt(response.StatusCode)} {body.Length}")
        End Using
    End Function

    Sub Main()
        ' VB'de Sub Main Async olamaz; görevin bitmesi beklenir.
        FetchAsync("https://example.com").GetAwaiter().GetResult()
    End Sub
End Module''',
        "json": '''Option Strict On

Imports System
Imports System.Text.Json

Public Class Info
    Public Property Name As String
    Public Property Langs As Integer
End Class

Module Program
    Sub Main()
        Dim data As New Info With {.Name = "nexus", .Langs = 35}
        Dim options As New JsonSerializerOptions With {.WriteIndented = True}
        Dim text As String = JsonSerializer.Serialize(data, options)
        Console.WriteLine(text)

        Dim parsed As Info = JsonSerializer.Deserialize(Of Info)(text)
        Console.WriteLine(parsed.Langs)
    End Sub
End Module''',
        "async": '''Option Strict On

Imports System
Imports System.Threading.Tasks

Module Program
    Async Function FetchAsync(name As String, delayMs As Integer) As Task(Of String)
        Await Task.Delay(delayMs)
        Return $"{name} bitti"
    End Function

    Async Function MainAsync() As Task
        Dim results As String() = Await Task.WhenAll(FetchAsync("a", 200), FetchAsync("b", 100))
        Console.WriteLine(String.Join(", ", results))
    End Function

    Sub Main()
        MainAsync().GetAwaiter().GetResult()
    End Sub
End Module''',
        "web_server": '''Option Strict On

Imports System
Imports System.Net
Imports System.Text

Module Program
    Sub Main()
        Using listener As New HttpListener()
            listener.Prefixes.Add("http://127.0.0.1:8080/")
            listener.Start()
            Console.WriteLine("http://127.0.0.1:8080/ dinleniyor")
            While True
                Dim context As HttpListenerContext = listener.GetContext()
                Dim body As Byte() = Encoding.UTF8.GetBytes("Merhaba, nexus!")
                context.Response.ContentType = "text/plain; charset=utf-8"
                context.Response.ContentLength64 = body.Length
                context.Response.OutputStream.Write(body, 0, body.Length)
                context.Response.Close()
            End While
        End Using
    End Sub
End Module''',
        "db": '''' Paket gerekir: dotnet add package Microsoft.Data.Sqlite
Option Strict On

Imports System
Imports Microsoft.Data.Sqlite

Module Program
    Sub Main()
        Using connection As New SqliteConnection("Data Source=:memory:")
            connection.Open()
            Using command As SqliteCommand = connection.CreateCommand()
                command.CommandText = "CREATE TABLE players (name TEXT, score INTEGER)"
                command.ExecuteNonQuery()

                command.CommandText = "INSERT INTO players VALUES ($name, $score)"
                command.Parameters.AddWithValue("$name", "Ada")
                command.Parameters.AddWithValue("$score", 36)
                command.ExecuteNonQuery()

                command.Parameters.Clear()
                command.CommandText = "SELECT name, score FROM players"
                Using reader As SqliteDataReader = command.ExecuteReader()
                    While reader.Read()
                        Console.WriteLine($"{reader.GetString(0)} {reader.GetInt32(1)}")
                    End While
                End Using
            End Using
        End Using
    End Sub
End Module''',
        "cli_args": '''Option Strict On

Imports System

Module Program
    Function Main(args As String()) As Integer
        If args.Length = 0 Then
            Console.Error.WriteLine("Kullanim: nexusapp <isim> [adet]")
            Return 1
        End If

        Dim count As Integer
        If args.Length < 2 OrElse Not Integer.TryParse(args(1), count) Then count = 1
        For i As Integer = 1 To count
            Console.WriteLine($"Merhaba, {args(0)}!")
        Next
        Return 0
    End Function
End Module''',
        "regex": '''Option Strict On

Imports System
Imports System.Text.RegularExpressions

Module Program
    Sub Main()
        Dim text As String = "Ada 36, Linus 54"
        For Each m As Match In Regex.Matches(text, "([A-Za-z]+) ([0-9]+)")
            Dim age As Integer = Integer.Parse(m.Groups(2).Value)
            Console.WriteLine($"{m.Groups(1).Value} {age}")
        Next
    End Sub
End Module''',
        "datetime": '''Option Strict On

Imports System

Module Program
    Sub Main()
        Dim current As DateTime = DateTime.Now
        Console.WriteLine(current.ToString("dd.MM.yyyy HH:mm"))
        Console.WriteLine(current.AddDays(7).ToString("yyyy-MM-dd"))
        Dim untilNewYear As TimeSpan = New DateTime(current.Year + 1, 1, 1) - current
        Console.WriteLine($"Yilbasina {untilNewYear.Days} gun var")
    End Sub
End Module''',
        "random": '''Option Strict On

Imports System

Module Program
    Sub Main()
        Dim rng As Random = Random.Shared        ' .NET 6+
        Console.WriteLine(rng.Next(1, 7))        ' 1-6 arası zar (üst sınır hariç)
        Dim choices As String() = {"tas", "kagit", "makas"}
        Console.WriteLine(choices(rng.Next(choices.Length)))
    End Sub
End Module''',
        "unit_test": '''' Proje: dotnet new xunit -lang VB  (çalıştırma: dotnet test)
Option Strict On

Imports Xunit

Public Module Calculator
    Public Function Add(a As Integer, b As Integer) As Integer
        Return a + b
    End Function
End Module

Public Class CalculatorTests
    <Fact>
    Public Sub Add_ReturnsSum()
        Assert.Equal(5, Calculator.Add(2, 3))
    End Sub

    <Theory>
    <InlineData(0, 0, 0)>
    <InlineData(-1, 1, 0)>
    Public Sub Add_HandlesEdgeCases(a As Integer, b As Integer, expected As Integer)
        Assert.Equal(expected, Calculator.Add(a, b))
    End Sub
End Class''',
        "input": '''Option Strict On

Imports System

Module Program
    Sub Main()
        Console.Write("Adin: ")
        Dim name As String = Console.ReadLine()
        Console.WriteLine($"Merhaba, {name}!")
    End Sub
End Module''',
        "thread": '''Option Strict On

Imports System
Imports System.Threading.Tasks

Module Program
    Function Work(n As Integer) As Integer
        Return n * n
    End Function

    Sub Main()
        Dim results(4) As Integer               ' 0..4: 5 eleman
        Parallel.For(0, 5, Sub(i) results(i) = Work(i))
        Console.WriteLine(String.Join(" ", results))
    End Sub
End Module''',
        "gui": '''' Proje: dotnet new winforms -lang VB (yalnızca Windows)
Option Strict On

Imports System
Imports System.Drawing
Imports System.Windows.Forms

Module Program
    <STAThread>
    Sub Main()
        Application.EnableVisualStyles()
        Dim window As New Form With {.Text = "nexus", .Width = 320, .Height = 160}
        Dim greeting As New Label With {.Text = "Merhaba, nexus!", .AutoSize = True, .Location = New Point(20, 20)}
        Dim closeButton As New Button With {.Text = "Kapat", .Location = New Point(20, 60)}
        AddHandler closeButton.Click, Sub(sender, e) window.Close()
        window.Controls.Add(greeting)
        window.Controls.Add(closeButton)
        Application.Run(window)
    End Sub
End Module''',
        "game_loop": '''Option Strict On

Imports System
Imports System.Diagnostics
Imports System.Threading

Module Program
    Sub Main()
        Dim x As Double = 0.0
        Dim speed As Double = 40.0
        Dim clock As Stopwatch = Stopwatch.StartNew()
        Dim last As Double = clock.Elapsed.TotalSeconds
        For frame As Integer = 1 To 60
            Dim current As Double = clock.Elapsed.TotalSeconds
            Dim dt As Double = current - last
            last = current
            x += speed * dt                   ' güncelle
            Console.WriteLine($"x = {x:F2}")  ' çiz
            Thread.Sleep(16)                  ' ~60 kare/sn
        Next
    End Sub
End Module''',
        "3d": '''Option Strict On

Imports System
Imports System.IO

' Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
Module Program
    Sub Main()
        Dim faces As Integer()() = {
            New Integer() {1, 2, 4, 3}, New Integer() {5, 7, 8, 6}, New Integer() {1, 5, 6, 2},
            New Integer() {3, 4, 8, 7}, New Integer() {1, 3, 7, 5}, New Integer() {2, 6, 8, 4}}

        Using writer As New StreamWriter("cube.obj")
            For Each x As Integer In {0, 1}
                For Each y As Integer In {0, 1}
                    For Each z As Integer In {0, 1}
                        writer.WriteLine($"v {x} {y} {z}")
                    Next
                Next
            Next
            For Each face As Integer() In faces
                writer.WriteLine("f " & String.Join(" ", face))
            Next
        End Using
        Console.WriteLine("cube.obj kaydedildi")
    End Sub
End Module''',
    },
    keywords=(
        "AddHandler", "AddressOf", "Alias", "And", "AndAlso", "As", "Boolean", "ByRef", "Byte",
        "ByVal", "Call", "Case", "Catch", "CBool", "CByte", "CChar", "CDate", "CDbl", "CDec",
        "Char", "CInt", "Class", "CLng", "CObj", "Const", "Continue", "CSByte", "CShort", "CSng",
        "CStr", "CType", "CUInt", "CULng", "CUShort", "Date", "Decimal", "Declare", "Default",
        "Delegate", "Dim", "DirectCast", "Do", "Double", "Each", "Else", "ElseIf", "End", "EndIf",
        "Enum", "Erase", "Error", "Event", "Exit", "False", "Finally", "For", "Friend", "Function",
        "Get", "GetType", "GetXMLNamespace", "Global", "GoSub", "GoTo", "Handles", "If",
        "Implements", "Imports", "In", "Inherits", "Integer", "Interface", "Is", "IsNot", "Let",
        "Lib", "Like", "Long", "Loop", "Me", "Mod", "Module", "MustInherit", "MustOverride",
        "MyBase", "MyClass", "NameOf", "Namespace", "Narrowing", "New", "Next", "Not", "Nothing",
        "NotInheritable", "NotOverridable", "Object", "Of", "On", "Operator", "Option", "Optional",
        "Or", "OrElse", "Out", "Overloads", "Overridable", "Overrides", "ParamArray", "Partial",
        "Private", "Property", "Protected", "Public", "RaiseEvent", "ReadOnly", "ReDim", "REM",
        "RemoveHandler", "Resume", "Return", "SByte", "Select", "Set", "Shadows", "Shared", "Short",
        "Single", "Static", "Step", "Stop", "String", "Structure", "Sub", "SyncLock", "Then",
        "Throw", "To", "True", "Try", "TryCast", "TypeOf", "UInteger", "ULong", "UShort", "Using",
        "Variant", "Wend", "When", "While", "Widening", "With", "WithEvents", "WriteOnly", "Xor",
        "Async", "Await", "Iterator", "Yield",
    ),
    builtins=(
        "Console", "WriteLine", "ReadLine", "Write", "Math", "Convert", "Array", "List",
        "Dictionary", "SortedDictionary", "HashSet", "Queue", "Stack", "KeyValuePair", "Tuple",
        "Func", "Action", "Task", "Parallel", "Enumerable", "StringBuilder", "StringComparer",
        "Regex", "DateTime", "TimeSpan", "Random", "Stopwatch", "Environment", "File", "Path",
        "Directory", "StreamReader", "StreamWriter", "HttpClient", "JsonSerializer", "Exception",
        "FormatException", "ArgumentException", "InvalidCastException", "NullReferenceException",
        "Len", "Mid", "Left", "Right", "UCase", "LCase", "Trim", "InStr", "StrReverse", "Split",
        "Join", "Format", "MsgBox", "InputBox", "IsNumeric", "Val", "Chr", "Asc", "Fix",
        "Microsoft", "VisualBasic", "System", "Collections", "Generic", "Linq",
        "Parse", "TryParse", "ToString", "Length", "Count", "Add", "Contains", "ContainsKey",
        "Sort", "Reverse", "Substring", "Replace", "ToUpper", "ToLower",
    ),
    signatures=(
        "Imports System", "Module Program", "Sub Main(", "End Sub", "End Function", "End Module",
        "End If", "Dim ", "As New ", "(Of ", "AndAlso ", "Console.WriteLine(",
    ),
)
