"""Ek diller — BASIC ailesi ve benzeri kolay diller: VBA, VBScript, QBasic, FreeBASIC, PureBasic, GML, Visual FoxPro,
Ring, Red, REXX."""

from __future__ import annotations

from ._ek import ek, table

VBA = ek(
    "vba", "VBA", ("vba", "visual basic for applications", "excel vba", "excel makro", "vba makro", "office vba",
                   "makro dili"),
    year=1993, creator="Microsoft",
    paradigm="olay güdümlü, prosedürel; Office nesne modeli üzerinde otomasyon",
    typing="statik + Variant ile dinamik (Option Explicit önerilir)",
    execution="Office uygulaması içinde P-kod olarak yorumlanır",
    memory="referans sayımı (COM)",
    used_for="Excel, Word, Access, Outlook otomasyonu; makrolar, raporlar, iş akışları",
    tooling="VBA Düzenleyicisi (Alt+F11), Makro Kaydedici, Rubberduck eklentisi",
    ext=".bas", version="VBA 7.1 (Microsoft 365)",
    card=("VBA (Visual Basic for Applications), Microsoft Office uygulamalarının içine gömülü Visual Basic "
          "sürümüdür; Excel'de hücreleri, Word'de belgeleri, Outlook'ta e-postaları programla yönetmeyi sağlar. "
          "Kod modüllerde `Sub` ve `Function` olarak yazılır, Alt+F11 ile açılan düzenleyicide çalıştırılır. "
          "Ofis çalışanlarının en yaygın otomasyon aracıdır; makro güvenliği nedeniyle dosyalar .xlsm gibi "
          "makro etkin biçimde kaydedilir."),
    pitfalls=("`Debug.Print` çıktısı Hemen (Immediate) penceresine gider (Ctrl+G); sayıları `CStr` ile yaz, yoksa başta boşluk olur.",
              "Sınıf tanımı ayrı bir Sınıf Modülü (Class Module) ister; standart modülde `Type` kullanılabilir.",
              "Modülün başına `Option Explicit` yaz; aksi halde yazım hatası yeni bir değişken oluşturur.",
              "`Array()` 0'dan, `Dim a(1 To 6)` 1'den başlar; `Option Base` varsayılanı değiştirir."),
    run_cmd="Office VBA düzenleyicisinde (Alt+F11) Main makrosunu çalıştır (F5)", toolchain="Microsoft Office (VBA)",
    comment="'",
    snippets={
        "hello": r'''Sub Main()
    Debug.Print "Merhaba, nexus!"
End Sub''',
        "fibonacci": r'''Sub Main()
    Dim a As Long, b As Long, t As Long, i As Integer, result As String
    a = 0: b = 1
    For i = 1 To 10
        If i > 1 Then result = result & " "
        result = result & CStr(a)
        t = a + b: a = b: b = t
    Next i
    Debug.Print result
End Sub''',
        "factorial": r'''Function Factorial(ByVal n As Long) As Long
    If n <= 1 Then Factorial = 1 Else Factorial = n * Factorial(n - 1)
End Function

Sub Main()
    Debug.Print "10! = " & CStr(Factorial(10))
End Sub''',
        "primes": r'''Function IsPrime(ByVal n As Long) As Boolean
    Dim i As Long
    If n < 2 Then Exit Function
    For i = 2 To Int(Sqr(n))
        If n Mod i = 0 Then Exit Function
    Next i
    IsPrime = True
End Function

Sub Main()
    Dim n As Long, result As String
    For n = 2 To 30
        If IsPrime(n) Then result = result & IIf(result = "", "", " ") & CStr(n)
    Next n
    Debug.Print result
End Sub''',
        "fizzbuzz": r'''Sub Main()
    Dim i As Integer
    For i = 1 To 15
        Select Case True
            Case i Mod 15 = 0: Debug.Print "FizzBuzz"
            Case i Mod 3 = 0: Debug.Print "Fizz"
            Case i Mod 5 = 0: Debug.Print "Buzz"
            Case Else: Debug.Print CStr(i)
        End Select
    Next i
End Sub''',
        "reverse": r'''Sub Main()
    Debug.Print StrReverse("nexus")
End Sub''',
        "sort": r'''Sub Main()
    Dim a As Variant, i As Integer, j As Integer, t As Variant
    a = Array(5, 3, 8, 1, 9, 2)
    For i = 0 To UBound(a) - 1
        For j = 0 To UBound(a) - 1 - i
            If a(j) > a(j + 1) Then t = a(j): a(j) = a(j + 1): a(j + 1) = t
        Next j
    Next i
    Debug.Print Join(a, " ")
End Sub''',
        "wordcount": r'''Sub Main()
    Dim counts As Object, w As Variant, keys As Variant, i As Integer, j As Integer, t As Variant
    Set counts = CreateObject("Scripting.Dictionary")
    For Each w In Split("elma armut elma kiraz armut elma", " ")
        counts(w) = counts(w) + 1
    Next w
    keys = counts.keys
    For i = 0 To UBound(keys) - 1
        For j = i + 1 To UBound(keys)
            If keys(i) > keys(j) Then t = keys(i): keys(i) = keys(j): keys(j) = t
        Next j
    Next i
    For Each w In keys
        Debug.Print w & ": " & CStr(counts(w))
    Next w
End Sub''',
        "class": r'''Type Player
    Name As String
    Score As Integer
End Type

Function Describe(p As Player) As String
    Describe = p.Name & ": " & CStr(p.Score) & " puan"
End Function

Sub Main()
    Dim p As Player
    p.Name = "Ada"
    p.Score = 36
    Debug.Print Describe(p)
End Sub''',
        "file": r'''Sub Main()
    Dim f As Integer, s As String
    f = FreeFile
    Open "nexus_demo.txt" For Output As #f
    Print #f, "nexus"
    Close #f
    f = FreeFile
    Open "nexus_demo.txt" For Input As #f
    Line Input #f, s
    Close #f
    Debug.Print s
End Sub''',
        "error": r'''Sub Main()
    Dim n As Integer
    On Error GoTo Handler
    n = CInt("abc")
    Debug.Print CStr(n)
    Exit Sub
Handler:
    Debug.Print "Hata bulundu"
End Sub''',
        "gcd": r'''Function Gcd(ByVal a As Long, ByVal b As Long) As Long
    Dim t As Long
    Do While b <> 0
        t = a Mod b: a = b: b = t
    Loop
    Gcd = a
End Function

Sub Main()
    Debug.Print "gcd(48, 18) = " & CStr(Gcd(48, 18))
End Sub''',
        "binsearch": r'''Function BinarySearch(items As Variant, ByVal target As Long) As Long
    Dim low As Long, high As Long, mid As Long
    low = LBound(items): high = UBound(items)
    BinarySearch = -1
    Do While low <= high
        mid = (low + high) \ 2
        If items(mid) = target Then
            BinarySearch = mid
            Exit Function
        ElseIf items(mid) < target Then
            low = mid + 1
        Else
            high = mid - 1
        End If
    Loop
End Function

Sub Main()
    Debug.Print "Bulundu: indeks " & CStr(BinarySearch(Array(1, 3, 5, 7, 9, 11), 7))
End Sub''',
        "palindrome": r'''Sub Main()
    Dim word As String
    word = "kayak"
    If word = StrReverse(word) Then
        Debug.Print word & " bir palindrom"
    Else
        Debug.Print word & " bir palindrom degil"
    End If
End Sub''',
    },
    notes={"class": "Gerçek sınıf için VBA'da ayrı bir Sınıf Modülü (Insert > Class Module) eklenir.",
           "wordcount": "Scripting.Dictionary Windows'a özgüdür; Mac Office'te Collection kullanılır."},
    params=(
        "Sub Main()\n    Dim i As Long\n    For i = @A@ To @B@\n        Debug.Print CStr(i)\n    Next i\nEnd Sub",
        "Sub Main()\n    Dim i As Long, total As Long\n    For i = @A@ To @B@\n        total = total + i\n    Next i\n"
        "    Debug.Print CStr(total)\nEnd Sub",
        "Sub Main()\n    Dim i As Long\n    For i = @A@ To @B@\n        If @COND@ Then Debug.Print CStr(i)\n    Next i\nEnd Sub",
        "Sub Main()\n    Dim i As Long, total As Long\n    For i = @A@ To @B@\n        If @COND@ Then total = total + i\n"
        "    Next i\n    Debug.Print CStr(total)\nEnd Sub",
        "i Mod @K@ = 0", "i Mod @K@ <> 0", "@X@ And @Y@"),
    syntax={
        "yorum": "' satır yorumu\nRem eski tarz yorum",
        "degisken": "Dim count As Long\ncount = 0",
        "sabit": "Const MAX_SIZE As Long = 100",
        "fonksiyon": "Function Square(ByVal x As Double) As Double\n    Square = x * x\nEnd Function",
        "kosul": "If x > 0 Then\n    MsgBox \"pozitif\"\nElse\n    MsgBox \"pozitif degil\"\nEnd If",
        "dongu_for": "For i = 1 To 10\n    Debug.Print i\nNext i",
        "dongu_while": "Do While n > 0\n    n = n - 1\nLoop",
        "liste": "Dim items(1 To 3) As Long\nitems(1) = 10",
        "sozluk": "Dim ages As Object\nSet ages = CreateObject(\"Scripting.Dictionary\")\nages(\"Ada\") = 36",
        "sinif": "' Sınıf Modülü: Player\nPublic Name As String\nPublic Function Describe() As String\n    Describe = Name\nEnd Function",
        "hata": "On Error GoTo Handler\n    Risky\n    Exit Sub\nHandler:\n    MsgBox Err.Description",
        "giris": "name = InputBox(\"Adin?\")",
    },
    keywords="Sub End Function Dim As If Then ElseIf Else For Next Do Loop While Set With Select Case",
    builtins="Debug.Print MsgBox InputBox CStr CInt Len Mid Split Join StrReverse UBound LBound Range Cells "
             "Worksheets",
    signatures=("Sub Main()", "Debug.Print ", "End Sub", "As Long", "Worksheets(", "Range(\""),
)

VBSCRIPT = ek(
    "vbscript", "VBScript", ("vbscript", "vbs", "vb script", "visual basic script", "vbscript dili"),
    fence="vbscript", year=1996, creator="Microsoft",
    paradigm="prosedürel betik dili; sınırlı sınıf desteği (Class)",
    typing="dinamik (her şey Variant)",
    execution="Windows Script Host (cscript/wscript) ya da klasik ASP ile yorumlanır",
    memory="referans sayımı (COM)",
    used_for="Windows yönetim betikleri, oturum açma betikleri, klasik ASP sayfaları, eski otomasyonlar",
    tooling="cscript.exe / wscript.exe (Windows Script Host), klasik ASP (IIS)",
    ext=".vbs", version="VBScript 5.8",
    card=("VBScript, Visual Basic'in hafifletilmiş betik sürümüdür; Windows Script Host ile `cscript betik.vbs` "
          "biçiminde çalıştırılır ve COM nesneleri (FileSystemObject, WMI, Dictionary) üzerinden sistemi yönetir. "
          "Bütün değişkenler Variant'tır, bildirim için `Dim` yeterlidir. Uzun yıllar Windows yöneticilerinin ve "
          "klasik ASP'nin dili oldu; Microsoft artık onu kullanımdan kaldırma sürecine almıştır, yeni işler için "
          "PowerShell önerilir."),
    pitfalls=("Konsola yazdırmak için `cscript //nologo betik.vbs` kullan; wscript her `WScript.Echo` için pencere açar.",
              "Parametreler varsayılan olarak ByRef'tir: fonksiyon içinde değiştirilen argüman çağıranı da değiştirir.",
              "Nesne atamalarında `Set` zorunludur: `Set fso = CreateObject(...)`.",
              "Hata yakalama yalnızca `On Error Resume Next` + `Err.Number` denetimiyle yapılır."),
    run_cmd="cscript //nologo main.vbs", toolchain="Windows Script Host (cscript)", comment="'",
    snippets={
        "hello": r'''WScript.Echo "Merhaba, nexus!"''',
        "fibonacci": r'''Dim a, b, t, i, result
a = 0 : b = 1 : result = ""
For i = 1 To 10
    If i > 1 Then result = result & " "
    result = result & a
    t = a + b : a = b : b = t
Next
WScript.Echo result''',
        "factorial": r'''Function Factorial(n)
    If n <= 1 Then
        Factorial = 1
    Else
        Factorial = n * Factorial(n - 1)
    End If
End Function

WScript.Echo "10! = " & Factorial(10)''',
        "primes": r'''Function IsPrime(n)
    Dim i
    IsPrime = (n >= 2)
    i = 2
    Do While i * i <= n
        If n Mod i = 0 Then IsPrime = False : Exit Function
        i = i + 1
    Loop
End Function

Dim n, result
result = ""
For n = 2 To 30
    If IsPrime(n) Then
        If result <> "" Then result = result & " "
        result = result & n
    End If
Next
WScript.Echo result''',
        "fizzbuzz": r'''Dim i
For i = 1 To 15
    If i Mod 15 = 0 Then
        WScript.Echo "FizzBuzz"
    ElseIf i Mod 3 = 0 Then
        WScript.Echo "Fizz"
    ElseIf i Mod 5 = 0 Then
        WScript.Echo "Buzz"
    Else
        WScript.Echo i
    End If
Next''',
        "reverse": r'''WScript.Echo StrReverse("nexus")''',
        "sort": r'''Dim a, i, j, t
a = Array(5, 3, 8, 1, 9, 2)
For i = 0 To UBound(a) - 1
    For j = 0 To UBound(a) - 1 - i
        If a(j) > a(j + 1) Then
            t = a(j) : a(j) = a(j + 1) : a(j + 1) = t
        End If
    Next
Next
WScript.Echo Join(a, " ")''',
        "wordcount": r'''Dim counts, w, keys, i, j, t
Set counts = CreateObject("Scripting.Dictionary")
For Each w In Split("elma armut elma kiraz armut elma", " ")
    counts(w) = counts(w) + 1
Next
keys = counts.Keys
For i = 0 To UBound(keys) - 1
    For j = i + 1 To UBound(keys)
        If keys(i) > keys(j) Then
            t = keys(i) : keys(i) = keys(j) : keys(j) = t
        End If
    Next
Next
For Each w In keys
    WScript.Echo w & ": " & counts(w)
Next''',
        "class": r'''Class Player
    Public Name, Score
    Public Function Describe()
        Describe = Name & ": " & Score & " puan"
    End Function
End Class

Dim p
Set p = New Player
p.Name = "Ada"
p.Score = 36
WScript.Echo p.Describe()''',
        "file": r'''Dim fso, f
Set fso = CreateObject("Scripting.FileSystemObject")
Set f = fso.CreateTextFile("nexus_demo.txt", True)
f.WriteLine "nexus"
f.Close
Set f = fso.OpenTextFile("nexus_demo.txt", 1)
WScript.Echo f.ReadLine
f.Close''',
        "error": r'''Dim n
On Error Resume Next
n = CInt("abc")
If Err.Number <> 0 Then WScript.Echo "Hata bulundu"
On Error GoTo 0''',
        "gcd": r'''Function Gcd(ByVal a, ByVal b)
    Dim t
    Do While b <> 0
        t = a Mod b : a = b : b = t
    Loop
    Gcd = a
End Function

WScript.Echo "gcd(48, 18) = " & Gcd(48, 18)''',
        "binsearch": r'''Function BinarySearch(items, target)
    Dim low, high, mid
    low = 0 : high = UBound(items)
    BinarySearch = -1
    Do While low <= high
        mid = (low + high) \ 2
        If items(mid) = target Then
            BinarySearch = mid
            Exit Function
        ElseIf items(mid) < target Then
            low = mid + 1
        Else
            high = mid - 1
        End If
    Loop
End Function

WScript.Echo "Bulundu: indeks " & BinarySearch(Array(1, 3, 5, 7, 9, 11), 7)''',
        "palindrome": r'''Dim word
word = "kayak"
If word = StrReverse(word) Then
    WScript.Echo word & " bir palindrom"
Else
    WScript.Echo word & " bir palindrom degil"
End If''',
    },
    params=(
        "Dim i\nFor i = @A@ To @B@\n    WScript.Echo i\nNext",
        "Dim i, total\ntotal = 0\nFor i = @A@ To @B@\n    total = total + i\nNext\nWScript.Echo total",
        "Dim i\nFor i = @A@ To @B@\n    If @COND@ Then WScript.Echo i\nNext",
        "Dim i, total\ntotal = 0\nFor i = @A@ To @B@\n    If @COND@ Then total = total + i\nNext\nWScript.Echo total",
        "i Mod @K@ = 0", "i Mod @K@ <> 0", "(@X@) And (@Y@)"),
    syntax={
        "yorum": "' satır yorumu\nRem eski tarz yorum",
        "degisken": "Dim count, name\ncount = 0\nname = \"Ada\"",
        "sabit": "Const MAX_SIZE = 100",
        "fonksiyon": "Function Square(x)\n    Square = x * x\nEnd Function",
        "kosul": "If x > 0 Then\n    WScript.Echo \"pozitif\"\nElse\n    WScript.Echo \"pozitif degil\"\nEnd If",
        "dongu_for": "For i = 1 To 10\n    WScript.Echo i\nNext",
        "dongu_while": "Do While n > 0\n    n = n - 1\nLoop",
        "liste": "Dim items\nitems = Array(1, 2, 3)",
        "sozluk": "Set ages = CreateObject(\"Scripting.Dictionary\")\nages.Add \"Ada\", 36",
        "sinif": "Class Point\n    Public X, Y\nEnd Class",
        "hata": "On Error Resume Next\nRisky\nIf Err.Number <> 0 Then WScript.Echo Err.Description\nOn Error GoTo 0",
        "giris": "name = InputBox(\"Adin?\")",
    },
    keywords="Dim Set If Then ElseIf Else End For Next Each Do Loop While Function Sub Class Public Private",
    builtins="WScript.Echo CreateObject MsgBox InputBox CInt CStr Len Mid Split Join StrReverse UBound "
             "Err.Number",
    signatures=("WScript.Echo", "CreateObject(\"", "End Function", "Set ", "On Error Resume Next"),
)

QBASIC = ek(
    "qbasic", "QBasic / QuickBASIC", ("qbasic", "quickbasic", "quick basic", "qb64", "qbasic dili", "gw basic",
                                      "gwbasic"), ("basic",),
    fence="qbasic", year=1991, creator="Microsoft (QuickBASIC 1985, QBasic 1991); QB64 topluluğu",
    paradigm="prosedürel, yapısal BASIC (SUB/FUNCTION, satır numarasız)",
    typing="statik, son ek ile tip (`$` dizge, `%` tam sayı, `&` uzun, `!` tek, `#` çift duyarlık)",
    execution="yorumlanır (QBasic) ya da derlenir (QuickBASIC, QB64)",
    memory="otomatik",
    used_for="programlama eğitimi, retro oyunlar, DOS dönemi programlar; bugün QB64 ile",
    tooling="QB64 / QB64 Phoenix Edition, DOSBox + QBasic 1.1, FreeBASIC -lang qb",
    ext=".bas", version="QBasic 1.1 / QB64",
    card=("QBasic, MS-DOS ile birlikte gelen ve bir kuşağın programlamayı öğrendiği yapısal BASIC sürümüdür; "
          "satır numarası gerektirmez, SUB ve FUNCTION blokları sunar. Değişken tipleri adın sonundaki işaretle "
          "belirtilir (`ad$` dizge, `n%` tam sayı). Gorillas ve Nibbles gibi örnek oyunlarıyla ünlüdür; bugün QB64 "
          "derleyicisiyle modern sistemlerde çalıştırılabilir."),
    pitfalls=("`PRINT 5` sayının önüne işaret için boşluk koyar; boşluksuz yazmak için `LTRIM$(STR$(x))` kullan.",
              "Son ek tipi belirler: `a` tek duyarlıklı sayı, `a$` dizge, `a%` tam sayı; ikisi ayrı değişkendir.",
              "`NAME`, `LINE`, `TEXT` gibi ayrılmış sözcükleri değişken adı yapma."),
    run_cmd="qb64 -x main.bas", toolchain="QB64 (qb64phoenix.com)", comment="'",
    snippets={
        "hello": r'''PRINT "Merhaba, nexus!"''',
        "fibonacci": r'''a = 0: b = 1: out$ = ""
FOR i = 1 TO 10
    IF i > 1 THEN out$ = out$ + " "
    out$ = out$ + LTRIM$(STR$(a))
    t = a + b: a = b: b = t
NEXT i
PRINT out$''',
        "factorial": r'''PRINT "10! = " + LTRIM$(STR$(Factorial&(10)))

FUNCTION Factorial& (n AS INTEGER)
    IF n <= 1 THEN
        Factorial& = 1
    ELSE
        Factorial& = n * Factorial&(n - 1)
    END IF
END FUNCTION''',
        "primes": r'''out$ = ""
FOR n = 2 TO 30
    prime = -1
    FOR i = 2 TO INT(SQR(n))
        IF n MOD i = 0 THEN prime = 0
    NEXT i
    IF prime THEN
        IF out$ <> "" THEN out$ = out$ + " "
        out$ = out$ + LTRIM$(STR$(n))
    END IF
NEXT n
PRINT out$''',
        "fizzbuzz": r'''FOR i = 1 TO 15
    IF i MOD 15 = 0 THEN
        PRINT "FizzBuzz"
    ELSEIF i MOD 3 = 0 THEN
        PRINT "Fizz"
    ELSEIF i MOD 5 = 0 THEN
        PRINT "Buzz"
    ELSE
        PRINT LTRIM$(STR$(i))
    END IF
NEXT i''',
        "reverse": r'''s$ = "nexus": r$ = ""
FOR i = LEN(s$) TO 1 STEP -1
    r$ = r$ + MID$(s$, i, 1)
NEXT i
PRINT r$''',
        "sort": r'''DIM a(1 TO 6)
FOR i = 1 TO 6: READ a(i): NEXT i
DATA 5, 3, 8, 1, 9, 2
FOR i = 1 TO 5
    FOR j = 1 TO 6 - i
        IF a(j) > a(j + 1) THEN SWAP a(j), a(j + 1)
    NEXT j
NEXT i
out$ = ""
FOR i = 1 TO 6
    IF i > 1 THEN out$ = out$ + " "
    out$ = out$ + LTRIM$(STR$(a(i)))
NEXT i
PRINT out$''',
        "wordcount": r'''src$ = "elma armut elma kiraz armut elma" + " "
DIM words$(1 TO 10), counts(1 TO 10)
n = 0: p = 1
DO WHILE p <= LEN(src$)
    q = INSTR(p, src$, " ")
    w$ = MID$(src$, p, q - p)
    found = 0
    FOR k = 1 TO n
        IF words$(k) = w$ THEN counts(k) = counts(k) + 1: found = 1
    NEXT k
    IF found = 0 THEN n = n + 1: words$(n) = w$: counts(n) = 1
    p = q + 1
LOOP
FOR i = 1 TO n - 1
    FOR j = 1 TO n - i
        IF words$(j) > words$(j + 1) THEN SWAP words$(j), words$(j + 1): SWAP counts(j), counts(j + 1)
    NEXT j
NEXT i
FOR i = 1 TO n
    PRINT words$(i) + ": " + LTRIM$(STR$(counts(i)))
NEXT i''',
        "class": r'''TYPE Player
    pname AS STRING * 10
    score AS INTEGER
END TYPE

DIM p AS Player
p.pname = "Ada"
p.score = 36
PRINT RTRIM$(p.pname) + ": " + LTRIM$(STR$(p.score)) + " puan"''',
        "file": r'''OPEN "nexus_demo.txt" FOR OUTPUT AS #1
PRINT #1, "nexus"
CLOSE #1
OPEN "nexus_demo.txt" FOR INPUT AS #1
LINE INPUT #1, l$
CLOSE #1
PRINT l$''',
        "error": r'''ON ERROR GOTO handler
s$ = "abc"
IF VAL(s$) = 0 AND s$ <> "0" THEN ERROR 13
PRINT VAL(s$)
END

handler:
PRINT "Hata bulundu"
END''',
        "gcd": r'''a = 48: b = 18
DO WHILE b <> 0
    t = a MOD b: a = b: b = t
LOOP
PRINT "gcd(48, 18) = " + LTRIM$(STR$(a))''',
        "binsearch": r'''DIM a(0 TO 5)
FOR i = 0 TO 5: READ a(i): NEXT i
DATA 1, 3, 5, 7, 9, 11
target = 7: low = 0: high = 5: found = -1
DO WHILE low <= high AND found = -1
    mid = (low + high) \ 2
    IF a(mid) = target THEN
        found = mid
    ELSEIF a(mid) < target THEN
        low = mid + 1
    ELSE
        high = mid - 1
    END IF
LOOP
PRINT "Bulundu: indeks " + LTRIM$(STR$(found))''',
        "palindrome": r'''w$ = "kayak": r$ = ""
FOR i = LEN(w$) TO 1 STEP -1
    r$ = r$ + MID$(w$, i, 1)
NEXT i
IF w$ = r$ THEN PRINT w$ + " bir palindrom" ELSE PRINT w$ + " bir palindrom degil"''',
    },
    notes={"error": "VAL(\"abc\") hata vermez, 0 döndürür; bu yüzden tip uyuşmazlığı hatası (13) elle tetiklenir.",
           "class": "QBasic'te sınıf yoktur; TYPE ile kayıt tanımlanır."},
    params=(
        "FOR i = @A@ TO @B@\n    PRINT LTRIM$(STR$(i))\nNEXT i",
        "total& = 0\nFOR i = @A@ TO @B@\n    total& = total& + i\nNEXT i\nPRINT LTRIM$(STR$(total&))",
        "FOR i = @A@ TO @B@\n    IF @COND@ THEN PRINT LTRIM$(STR$(i))\nNEXT i",
        "total& = 0\nFOR i = @A@ TO @B@\n    IF @COND@ THEN total& = total& + i\nNEXT i\nPRINT LTRIM$(STR$(total&))",
        "i MOD @K@ = 0", "i MOD @K@ <> 0", "@X@ AND @Y@"),
    syntax={
        "yorum": "' satır yorumu\nREM eski tarz yorum",
        "degisken": "count% = 0\nname$ = \"Ada\"",
        "sabit": "CONST MAXSIZE = 100",
        "fonksiyon": "FUNCTION Square# (x#)\n    Square# = x# * x#\nEND FUNCTION",
        "kosul": "IF x > 0 THEN\n    PRINT \"pozitif\"\nELSE\n    PRINT \"pozitif degil\"\nEND IF",
        "dongu_for": "FOR i = 1 TO 10\n    PRINT i\nNEXT i",
        "dongu_while": "DO WHILE n > 0\n    n = n - 1\nLOOP",
        "liste": "DIM items(1 TO 3)\nitems(1) = 10",
        "sinif": "TYPE Point\n    x AS SINGLE\n    y AS SINGLE\nEND TYPE",
        "hata": "ON ERROR GOTO hata\n' ...\nhata:\nPRINT \"Hata:\"; ERR\nRESUME NEXT",
        "giris": "INPUT \"Adin? \", name$",
    },
    keywords="PRINT INPUT IF THEN ELSE ELSEIF END FOR NEXT DO LOOP WHILE WEND GOTO GOSUB SUB FUNCTION DIM",
    builtins="LEN MID$ LEFT$ RIGHT$ STR$ VAL LTRIM$ RTRIM$ INSTR CHR$ ASC INT SQR RND",
    signatures=("PRINT ", "LTRIM$(STR$(", "NEXT i", "END IF", "out$"),
)

FREEBASIC = ek(
    "freebasic", "FreeBASIC", ("freebasic", "free basic", "fbc", "freebasic dili"),
    year=2004, creator="Andre Victor T. Vicentini ve FreeBASIC topluluğu",
    paradigm="prosedürel + nesne yönelimli (Type metotları); QuickBASIC uyumlu kipleriyle",
    typing="statik, güçlü",
    execution="yerel koda derlenir (fbc; GCC ya da kendi arka ucu)",
    memory="elle (New/Delete, Allocate) + otomatik yerel değişkenler",
    used_for="QuickBASIC kodunu modernleştirme, küçük oyunlar, eğitim, Windows/Linux masaüstü araçları",
    tooling="fbc derleyicisi, FBIde / WinFBE düzenleyicileri, fbfrog (C başlık çevirici)",
    ext=".bas", version="FreeBASIC 1.10",
    card=("FreeBASIC, QuickBASIC sözdizimini temel alan ama işaretçiler, yapılar, metotlu Type'lar ve C "
          "kütüphaneleriyle doğrudan bağlantı gibi modern özellikler ekleyen açık kaynaklı bir BASIC "
          "derleyicisidir. `-lang qb` kipiyle eski QBasic programlarını büyük ölçüde derleyebilir, varsayılan "
          "`fb` kipinde ise tipli ve daha katı bir dildir. Hızlı yerel kod üretir."),
    pitfalls=("Varsayılan `fb` kipinde değişkenler `Dim` ile bildirilmelidir; QBasic tarzı için `-lang qb`.",
              "`Out`, `Name`, `Line` gibi sözcükler ayrılmıştır; değişken adı yapma.",
              "`Str(5)` başta boşluk koymaz (QBasic'teki `STR$`'dan farklı)."),
    run_cmd="fbc main.bas && ./main", toolchain="FreeBASIC (fbc)", comment="'",
    snippets={
        "hello": r'''Print "Merhaba, nexus!"''',
        "fibonacci": r'''Dim As Integer a = 0, b = 1, t
Dim As String result
For i As Integer = 1 To 10
    If i > 1 Then result &= " "
    result &= Str(a)
    t = a + b: a = b: b = t
Next
Print result''',
        "factorial": r'''Function Factorial(n As Integer) As LongInt
    If n <= 1 Then Return 1
    Return n * Factorial(n - 1)
End Function

Print "10! = " & Factorial(10)''',
        "primes": r'''Function IsPrime(n As Integer) As Boolean
    If n < 2 Then Return False
    For i As Integer = 2 To Int(Sqr(n))
        If n Mod i = 0 Then Return False
    Next
    Return True
End Function

Dim As String result
For n As Integer = 2 To 30
    If IsPrime(n) Then result &= IIf(result = "", "", " ") & n
Next
Print result''',
        "fizzbuzz": r'''For i As Integer = 1 To 15
    If i Mod 15 = 0 Then
        Print "FizzBuzz"
    ElseIf i Mod 3 = 0 Then
        Print "Fizz"
    ElseIf i Mod 5 = 0 Then
        Print "Buzz"
    Else
        Print Str(i)
    End If
Next''',
        "reverse": r'''Dim As String s = "nexus", r
For i As Integer = Len(s) To 1 Step -1
    r &= Mid(s, i, 1)
Next
Print r''',
        "sort": r'''Dim As Integer a(0 To 5) = {5, 3, 8, 1, 9, 2}
For i As Integer = 0 To 4
    For j As Integer = 0 To 4 - i
        If a(j) > a(j + 1) Then Swap a(j), a(j + 1)
    Next
Next
Dim As String result
For i As Integer = 0 To 5
    result &= IIf(i > 0, " ", "") & a(i)
Next
Print result''',
        "wordcount": r'''Dim As String src = "elma armut elma kiraz armut elma" & " "
Dim As String words(1 To 10)
Dim As Integer counts(1 To 10), n = 0, p = 1
Do While p <= Len(src)
    Dim As Integer q = InStr(p, src, " ")
    Dim As String w = Mid(src, p, q - p)
    Dim As Integer k = 1
    While k <= n AndAlso words(k) <> w
        k += 1
    Wend
    If k > n Then n += 1: words(n) = w
    counts(k) += 1
    p = q + 1
Loop
For i As Integer = 1 To n - 1
    For j As Integer = 1 To n - i
        If words(j) > words(j + 1) Then Swap words(j), words(j + 1): Swap counts(j), counts(j + 1)
    Next
Next
For i As Integer = 1 To n
    Print words(i) & ": " & counts(i)
Next''',
        "class": r'''Type Player
    As String pname
    As Integer score
    Declare Function describe() As String
End Type

Function Player.describe() As String
    Return pname & ": " & score & " puan"
End Function

Dim p As Player = Type("Ada", 36)
Print p.describe()''',
        "file": r'''Dim As Integer f = FreeFile
Open "nexus_demo.txt" For Output As #f
Print #f, "nexus"
Close #f
Dim As String s
f = FreeFile
Open "nexus_demo.txt" For Input As #f
Line Input #f, s
Close #f
Print s''',
        "error": r'''Dim As String s = "abc"
Dim As Integer n = ValInt(s)
If n = 0 AndAlso s <> "0" Then
    Print "Hata bulundu"
Else
    Print n
End If''',
        "gcd": r'''Function Gcd(ByVal a As Integer, ByVal b As Integer) As Integer
    While b <> 0
        Dim As Integer t = a Mod b
        a = b: b = t
    Wend
    Return a
End Function

Print "gcd(48, 18) = " & Gcd(48, 18)''',
        "binsearch": r'''Function BinarySearch(a() As Integer, target As Integer) As Integer
    Dim As Integer low = LBound(a), high = UBound(a)
    While low <= high
        Dim As Integer mid = (low + high) \ 2
        If a(mid) = target Then Return mid
        If a(mid) < target Then low = mid + 1 Else high = mid - 1
    Wend
    Return -1
End Function

Dim As Integer items(0 To 5) = {1, 3, 5, 7, 9, 11}
Print "Bulundu: indeks " & BinarySearch(items(), 7)''',
        "palindrome": r'''Dim As String w = "kayak", r
For i As Integer = Len(w) To 1 Step -1
    r &= Mid(w, i, 1)
Next
If w = r Then Print w & " bir palindrom" Else Print w & " bir palindrom degil"''',
    },
    notes={"error": "FreeBASIC'te istisna yoktur; ValInt geçersiz girişte 0 döndürür, bu yüzden giriş denetlenir."},
    params=(
        "For i As Integer = @A@ To @B@\n    Print Str(i)\nNext",
        "Dim As Integer total = 0\nFor i As Integer = @A@ To @B@\n    total += i\nNext\nPrint Str(total)",
        "For i As Integer = @A@ To @B@\n    If @COND@ Then Print Str(i)\nNext",
        "Dim As Integer total = 0\nFor i As Integer = @A@ To @B@\n    If @COND@ Then total += i\nNext\nPrint Str(total)",
        "i Mod @K@ = 0", "i Mod @K@ <> 0", "@X@ AndAlso @Y@"),
    syntax={
        "yorum": "' satır yorumu\n/' blok yorum '/",
        "degisken": "Dim As Integer count = 0\nDim As String title = \"Ada\"",
        "sabit": "Const MAX_SIZE = 100",
        "fonksiyon": "Function Square(x As Double) As Double\n    Return x * x\nEnd Function",
        "kosul": "If x > 0 Then\n    Print \"pozitif\"\nElse\n    Print \"pozitif degil\"\nEnd If",
        "dongu_for": "For i As Integer = 1 To 10\n    Print i\nNext",
        "dongu_while": "While n > 0\n    n -= 1\nWend",
        "liste": "Dim As Integer items(0 To 2) = {1, 2, 3}",
        "sinif": "Type Point\n    As Single x, y\n    Declare Function length() As Single\nEnd Type",
        "hata": "If Open(\"yok.txt\" For Input As #1) <> 0 Then Print \"acilamadi\"",
        "import": "#include \"file.bi\"",
        "giris": "Dim As String answer\nInput \"Adin? \", answer",
    },
    keywords="Dim As Integer String Function Sub End If Then ElseIf Else For Next While Wend Do Loop Type "
             "Declare Return",
    builtins="Print Input Str Val ValInt Len Mid Left Right InStr IIf Swap Sqr Int FreeFile",
    signatures=("Dim As ", "As Integer", "End Function", "Print \"", " &= "),
)

PUREBASIC = ek(
    "purebasic", "PureBasic", ("purebasic", "pure basic", "purebasic dili"),
    year=1998, creator="Frédéric Laboureur (Fantaisie Software)",
    paradigm="prosedürel BASIC; yapılar, işaretçiler, kapsamlı yerleşik kütüphane",
    typing="statik (son ek ile tip: `.i`, `.s`, `$`, `.f`)",
    execution="yerel koda derlenir (Windows, Linux, macOS), çalışma zamanı gerektirmez",
    memory="elle (AllocateMemory) + otomatik liste/harita yönetimi",
    used_for="küçük ve hızlı masaüstü uygulamaları, araçlar, 2B oyunlar",
    tooling="PureBasic IDE, pbcompiler, Form Designer",
    ext=".pb", version="PureBasic 6.x",
    card=("PureBasic, çok küçük ve bağımlılıksız yürütülebilir dosyalar üreten ticari bir BASIC derleyicisidir. "
          "Pencere, ağ, veritabanı, 2B/3B grafik ve ses için yüzlerce hazır komut içerir; `NewList`, `NewMap` gibi "
          "yerleşik veri yapıları ve işaretçilerle C'ye yakın bir güç sunar. Konsol programları `OpenConsole()` "
          "ile başlar ve `PrintN` ile yazar."),
    pitfalls=("Konsola yazmadan önce `OpenConsole()` çağırmalısın; aksi halde PrintN hiçbir şey göstermez.",
              "`a + 1` tek başına bir ifade olarak `a = a + 1` anlamına gelir (kısaltma).",
              "`Dim a(5)` 0'dan 5'e kadar 6 eleman oluşturur."),
    run_cmd="pbcompiler main.pb /CONSOLE /EXE main.exe && main.exe", toolchain="PureBasic (pbcompiler)",
    comment=";",
    snippets={
        "hello": r'''OpenConsole()
PrintN("Merhaba, nexus!")''',
        "fibonacci": r'''OpenConsole()
a = 0 : b = 1 : out$ = ""
For i = 1 To 10
  If i > 1 : out$ + " " : EndIf
  out$ + Str(a)
  t = a + b : a = b : b = t
Next
PrintN(out$)''',
        "factorial": r'''Procedure.q Factorial(n)
  If n <= 1
    ProcedureReturn 1
  EndIf
  ProcedureReturn n * Factorial(n - 1)
EndProcedure

OpenConsole()
PrintN("10! = " + Str(Factorial(10)))''',
        "primes": r'''Procedure IsPrime(n)
  If n < 2 : ProcedureReturn #False : EndIf
  i = 2
  While i * i <= n
    If n % i = 0 : ProcedureReturn #False : EndIf
    i + 1
  Wend
  ProcedureReturn #True
EndProcedure

OpenConsole()
out$ = ""
For n = 2 To 30
  If IsPrime(n)
    If out$ <> "" : out$ + " " : EndIf
    out$ + Str(n)
  EndIf
Next
PrintN(out$)''',
        "fizzbuzz": r'''OpenConsole()
For i = 1 To 15
  If i % 15 = 0
    PrintN("FizzBuzz")
  ElseIf i % 3 = 0
    PrintN("Fizz")
  ElseIf i % 5 = 0
    PrintN("Buzz")
  Else
    PrintN(Str(i))
  EndIf
Next''',
        "reverse": r'''OpenConsole()
PrintN(ReverseString("nexus"))''',
        "sort": r'''OpenConsole()
Dim a(5)
a(0) = 5 : a(1) = 3 : a(2) = 8 : a(3) = 1 : a(4) = 9 : a(5) = 2
SortArray(a(), #PB_Sort_Ascending)
out$ = ""
For i = 0 To 5
  If i > 0 : out$ + " " : EndIf
  out$ + Str(a(i))
Next
PrintN(out$)''',
        "wordcount": r'''OpenConsole()
NewMap counts()
NewList keys.s()
text$ = "elma armut elma kiraz armut elma"
For i = 1 To CountString(text$, " ") + 1
  w$ = StringField(text$, i, " ")
  counts(w$) + 1
Next
ForEach counts()
  AddElement(keys())
  keys() = MapKey(counts())
Next
SortList(keys(), #PB_Sort_Ascending)
ForEach keys()
  PrintN(keys() + ": " + Str(counts(keys())))
Next''',
        "class": r'''Structure Player
  name$
  score.i
EndStructure

Procedure.s Describe(*p.Player)
  ProcedureReturn *p\name$ + ": " + Str(*p\score) + " puan"
EndProcedure

OpenConsole()
p.Player\name$ = "Ada"
p\score = 36
PrintN(Describe(@p))''',
        "file": r'''OpenConsole()
If CreateFile(0, "nexus_demo.txt")
  WriteStringN(0, "nexus")
  CloseFile(0)
EndIf
If ReadFile(0, "nexus_demo.txt")
  PrintN(ReadString(0))
  CloseFile(0)
EndIf''',
        "error": r'''OpenConsole()
s$ = "abc"
If Str(Val(s$)) <> s$
  PrintN("Hata bulundu")
Else
  PrintN(Str(Val(s$)))
EndIf''',
        "gcd": r'''Procedure Gcd(a, b)
  While b <> 0
    t = a % b : a = b : b = t
  Wend
  ProcedureReturn a
EndProcedure

OpenConsole()
PrintN("gcd(48, 18) = " + Str(Gcd(48, 18)))''',
        "binsearch": r'''OpenConsole()
Dim a(5)
a(0) = 1 : a(1) = 3 : a(2) = 5 : a(3) = 7 : a(4) = 9 : a(5) = 11
low = 0 : high = 5 : found = -1
While low <= high And found = -1
  mid = (low + high) / 2
  If a(mid) = 7
    found = mid
  ElseIf a(mid) < 7
    low = mid + 1
  Else
    high = mid - 1
  EndIf
Wend
PrintN("Bulundu: indeks " + Str(found))''',
        "palindrome": r'''OpenConsole()
w$ = "kayak"
If w$ = ReverseString(w$)
  PrintN(w$ + " bir palindrom")
Else
  PrintN(w$ + " bir palindrom degil")
EndIf''',
    },
    notes={"error": "PureBasic'te istisna yoktur; Val() geçersiz girişte 0 verir, bu yüzden giriş karşılaştırılarak denetlenir."},
    params=(
        "OpenConsole()\nFor i = @A@ To @B@\n  PrintN(Str(i))\nNext",
        "OpenConsole()\ntotal = 0\nFor i = @A@ To @B@\n  total + i\nNext\nPrintN(Str(total))",
        "OpenConsole()\nFor i = @A@ To @B@\n  If @COND@\n    PrintN(Str(i))\n  EndIf\nNext",
        "OpenConsole()\ntotal = 0\nFor i = @A@ To @B@\n  If @COND@\n    total + i\n  EndIf\nNext\nPrintN(Str(total))",
        "i % @K@ = 0", "i % @K@ <> 0", "@X@ And @Y@"),
    syntax={
        "yorum": "; satır yorumu",
        "degisken": "count.i = 0\nname$ = \"Ada\"",
        "sabit": "#MAX_SIZE = 100",
        "fonksiyon": "Procedure.i Square(x.i)\n  ProcedureReturn x * x\nEndProcedure",
        "kosul": "If x > 0\n  PrintN(\"pozitif\")\nElse\n  PrintN(\"pozitif degil\")\nEndIf",
        "dongu_for": "For i = 1 To 10\n  PrintN(Str(i))\nNext",
        "dongu_while": "While n > 0\n  n - 1\nWend",
        "liste": "NewList items()\nAddElement(items()) : items() = 10",
        "sozluk": "NewMap ages()\nages(\"Ada\") = 36",
        "sinif": "Structure Point\n  x.f\n  y.f\nEndStructure",
        "import": "XIncludeFile \"ortak.pbi\"",
        "giris": "name$ = Input()",
    },
    keywords="Procedure EndProcedure ProcedureReturn If ElseIf Else EndIf For Next While Wend Repeat Until "
             "Structure EndStructure",
    builtins="OpenConsole PrintN Print Str Val Len Mid ReverseString StringField CountString NewList NewMap "
             "SortArray",
    signatures=("OpenConsole()", "PrintN(", "EndProcedure", "ProcedureReturn", "EndIf"),
)

GML = ek(
    "gml", "GML (GameMaker Language)", ("gml", "gamemaker language", "game maker language", "gamemaker",
                                        "game maker", "gamemaker studio"),
    fence="gml", year=1999, creator="Mark Overmars (Game Maker), sonra YoYo Games / Opera",
    paradigm="olay güdümlü, prosedürel; yapılar (struct) ve kurucu fonksiyonlarla nesne yönelimli",
    typing="dinamik",
    execution="GameMaker çalışma zamanında yorumlanır (VM) ya da YYC ile C++'a derlenir",
    memory="çöp toplayıcı (yapılar ve diziler için); veri yapıları elle silinir",
    used_for="2B oyunlar (Undertale, Hotline Miami, Hyper Light Drifter), hızlı oyun prototipleri",
    tooling="GameMaker IDE, YYC derleyicisi, Feather (dil denetimi)",
    ext=".gml", version="GameMaker 2024 (GML 2.3+)",
    card=("GML, GameMaker oyun motorunun betik dilidir; kod nesnelerin olaylarına (Create, Step, Draw...) yazılır. "
          "C ve JavaScript'e benzeyen sözdizimi vardır; 2.3 sürümüyle fonksiyonlar, yapılar (struct), kurucu "
          "fonksiyonlar ve try/catch eklendi. Undertale, Hotline Miami ve Katana ZERO gibi birçok bağımsız oyun "
          "GML ile yazılmıştır."),
    pitfalls=("`score`, `health`, `lives` gibi adlar eski yerleşik global değişkenlerdir; kendi değişkenlerin için kullanma.",
              "Yerel değişken `var` ile bildirilir; `var`sız atama örnek (instance) değişkeni oluşturur.",
              "Sayılar varsayılan olarak çift duyarlıklı ondalıktır; tam sayı bölme için `div`, kalan için `mod` kullan."),
    run_cmd="GameMaker IDE'de bir nesnenin Create olayına yapıştırıp çalıştır (F5)", toolchain="GameMaker",
    comment="//",
    snippets={
        "hello": r'''show_debug_message("Merhaba, nexus!");''',
        "fibonacci": r'''var a = 0, b = 1, out = "";
for (var i = 0; i < 10; i++) {
    out += (i > 0 ? " " : "") + string(a);
    var t = a + b;
    a = b;
    b = t;
}
show_debug_message(out);''',
        "factorial": r'''function factorial(n) {
    return n <= 1 ? 1 : n * factorial(n - 1);
}
show_debug_message("10! = " + string(factorial(10)));''',
        "primes": r'''function is_prime(n) {
    if (n < 2) return false;
    for (var i = 2; i * i <= n; i++) {
        if (n mod i == 0) return false;
    }
    return true;
}
var out = "";
for (var n = 2; n <= 30; n++) {
    if (is_prime(n)) out += (out == "" ? "" : " ") + string(n);
}
show_debug_message(out);''',
        "fizzbuzz": r'''for (var i = 1; i <= 15; i++) {
    if (i mod 15 == 0) show_debug_message("FizzBuzz");
    else if (i mod 3 == 0) show_debug_message("Fizz");
    else if (i mod 5 == 0) show_debug_message("Buzz");
    else show_debug_message(string(i));
}''',
        "reverse": r'''var s = "nexus", r = "";
for (var i = string_length(s); i >= 1; i--) r += string_char_at(s, i);
show_debug_message(r);''',
        "sort": r'''var a = [5, 3, 8, 1, 9, 2];
array_sort(a, true);
var out = "";
for (var i = 0; i < array_length(a); i++) out += (i > 0 ? " " : "") + string(a[i]);
show_debug_message(out);''',
        "wordcount": r'''var words = string_split("elma armut elma kiraz armut elma", " ");
var counts = {};
for (var i = 0; i < array_length(words); i++) {
    var w = words[i];
    counts[$ w] = (counts[$ w] ?? 0) + 1;
}
var keys = variable_struct_get_names(counts);
array_sort(keys, true);
for (var j = 0; j < array_length(keys); j++) {
    show_debug_message(keys[j] + ": " + string(counts[$ keys[j]]));
}''',
        "class": r'''function Player(_name, _points) constructor {
    name = _name;
    points = _points;
    static describe = function() {
        return name + ": " + string(points) + " puan";
    };
}
var p = new Player("Ada", 36);
show_debug_message(p.describe());''',
        "file": r'''var f = file_text_open_write("nexus_demo.txt");
file_text_write_string(f, "nexus");
file_text_close(f);
f = file_text_open_read("nexus_demo.txt");
show_debug_message(file_text_read_string(f));
file_text_close(f);''',
        "error": r'''try {
    var n = real("abc");
    show_debug_message(n);
} catch (e) {
    show_debug_message("Hata bulundu");
}''',
        "gcd": r'''function gcd(a, b) {
    while (b != 0) {
        var t = a mod b;
        a = b;
        b = t;
    }
    return a;
}
show_debug_message("gcd(48, 18) = " + string(gcd(48, 18)));''',
        "binsearch": r'''function binary_search(arr, target) {
    var low = 0, high = array_length(arr) - 1;
    while (low <= high) {
        var mid = (low + high) div 2;
        if (arr[mid] == target) return mid;
        if (arr[mid] < target) low = mid + 1; else high = mid - 1;
    }
    return -1;
}
show_debug_message("Bulundu: indeks " + string(binary_search([1, 3, 5, 7, 9, 11], 7)));''',
        "palindrome": r'''var w = "kayak", r = "";
for (var i = string_length(w); i >= 1; i--) r += string_char_at(w, i);
if (w == r) show_debug_message(w + " bir palindrom");
else show_debug_message(w + " bir palindrom degil");''',
    },
    notes={"hello": "show_debug_message çıktısı GameMaker'ın Çıktı (Output) penceresine yazılır.",
           "file": "Dosyalar oyunun korumalı (sandbox) kayıt klasörüne yazılır."},
    params=(
        "for (var i = @A@; i <= @B@; i++) {\n    show_debug_message(string(i));\n}",
        "var total = 0;\nfor (var i = @A@; i <= @B@; i++) total += i;\nshow_debug_message(string(total));",
        "for (var i = @A@; i <= @B@; i++) {\n    if (@COND@) show_debug_message(string(i));\n}",
        "var total = 0;\nfor (var i = @A@; i <= @B@; i++) {\n    if (@COND@) total += i;\n}\n"
        "show_debug_message(string(total));",
        "i mod @K@ == 0", "i mod @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "var count = 0;\nglobal.level = 1;",
        "sabit": "#macro MAX_SIZE 100",
        "fonksiyon": "function square(x) {\n    return x * x;\n}",
        "kosul": "if (x > 0) show_debug_message(\"pozitif\");\nelse show_debug_message(\"pozitif degil\");",
        "dongu_for": "for (var i = 0; i < 10; i++) {\n    show_debug_message(i);\n}",
        "dongu_while": "while (n > 0) {\n    n--;\n}",
        "liste": "var items = [1, 2, 3];\narray_push(items, 4);",
        "sozluk": "var ages = { Ada: 36 };\nages.Can = 20;",
        "sinif": "function Point(_x, _y) constructor {\n    x = _x;\n    y = _y;\n}",
        "hata": "try {\n    risky();\n} catch (e) {\n    show_debug_message(e.message);\n}",
        "lambda": "var double = function(v) { return v * 2; };",
    },
    keywords="var function return if else for while repeat with switch case constructor static new try catch "
             "global",
    builtins="show_debug_message string real array_length array_push array_sort string_length string_char_at "
             "string_split instance_create_layer draw_text keyboard_check",
    signatures=("show_debug_message(", "array_length(", " constructor {", "string_char_at(", " mod "),
)

FOXPRO = ek(
    "foxpro", "Visual FoxPro", ("foxpro", "visual foxpro", "vfp", "fox pro", "foxpro dili"),
    year=1995, creator="Fox Software (FoxBASE, 1984), sonra Microsoft",
    paradigm="veri merkezli xBase dili; prosedürel + nesne yönelimli (DEFINE CLASS)",
    typing="dinamik",
    execution="yorumlanır (P-kod), VFP çalışma zamanı ile",
    memory="otomatik",
    used_for="DBF tabanlı masaüstü veritabanı uygulamaları, muhasebe ve stok yazılımları (eski sistemler)",
    tooling="Visual FoxPro 9 IDE, Form/Report tasarımcıları, VFPX topluluk projeleri",
    ext=".prg", version="Visual FoxPro 9.0 SP2",
    card=("Visual FoxPro, dBase ailesinden gelen, veritabanı tablolarıyla (DBF) doğrudan çalışan ve SQL komutlarını "
          "dilin içinde barındıran bir geliştirme ortamıdır. `SELECT ... INTO CURSOR`, `SCAN ... ENDSCAN` gibi veri "
          "komutları, formlar ve raporlarla hızlı iş uygulamaları yazılırdı. Microsoft 2007'de geliştirmeyi "
          "durdurdu ama birçok şirket ve kamu kurumunda VFP uygulamaları hâlâ çalışmaktadır."),
    pitfalls=("`?` komutu yazmadan önce yeni satıra geçer; `??` aynı satıra yazar.",
              "Diziler 1'den başlar ve köşeli ya da normal parantezle yazılabilir: `a[1]` ya da `a(1)`.",
              "Programdaki FUNCTION/PROCEDURE tanımları ana koddan SONRA gelmelidir."),
    run_cmd="Visual FoxPro komut penceresinde: DO main.prg", toolchain="Visual FoxPro 9", comment="*",
    index_base=1, filename="main.prg",
    snippets={
        "hello": r'''? "Merhaba, nexus!"''',
        "fibonacci": r'''LOCAL a, b, t, i, cOut
a = 0
b = 1
cOut = ""
FOR i = 1 TO 10
    cOut = cOut + IIF(i > 1, " ", "") + TRANSFORM(a)
    t = a + b
    a = b
    b = t
ENDFOR
? cOut''',
        "factorial": r'''? "10! = " + TRANSFORM(Factorial(10))

FUNCTION Factorial(n)
    IF n <= 1
        RETURN 1
    ENDIF
    RETURN n * Factorial(n - 1)
ENDFUNC''',
        "primes": r'''LOCAL n, cOut
cOut = ""
FOR n = 2 TO 30
    IF IsPrime(n)
        cOut = cOut + IIF(EMPTY(cOut), "", " ") + TRANSFORM(n)
    ENDIF
ENDFOR
? cOut

FUNCTION IsPrime(n)
    LOCAL i
    IF n < 2
        RETURN .F.
    ENDIF
    FOR i = 2 TO INT(SQRT(n))
        IF MOD(n, i) = 0
            RETURN .F.
        ENDIF
    ENDFOR
    RETURN .T.
ENDFUNC''',
        "fizzbuzz": r'''LOCAL i
FOR i = 1 TO 15
    DO CASE
    CASE MOD(i, 15) = 0
        ? "FizzBuzz"
    CASE MOD(i, 3) = 0
        ? "Fizz"
    CASE MOD(i, 5) = 0
        ? "Buzz"
    OTHERWISE
        ? TRANSFORM(i)
    ENDCASE
ENDFOR''',
        "reverse": r'''LOCAL s, r, i
s = "nexus"
r = ""
FOR i = LEN(s) TO 1 STEP -1
    r = r + SUBSTR(s, i, 1)
ENDFOR
? r''',
        "sort": r'''LOCAL ARRAY a[6]
LOCAL i, cOut
a[1] = 5
a[2] = 3
a[3] = 8
a[4] = 1
a[5] = 9
a[6] = 2
=ASORT(a)
cOut = ""
FOR i = 1 TO 6
    cOut = cOut + IIF(i > 1, " ", "") + TRANSFORM(a[i])
ENDFOR
? cOut''',
        "wordcount": r'''LOCAL cText, i, w
cText = "elma armut elma kiraz armut elma"
CREATE CURSOR words (word C(10))
FOR i = 1 TO GETWORDCOUNT(cText)
    w = GETWORDNUM(cText, i)
    INSERT INTO words VALUES (w)
ENDFOR
SELECT word, COUNT(*) AS cnt FROM words GROUP BY word ORDER BY word INTO CURSOR counts
SCAN
    ? ALLTRIM(counts.word) + ": " + TRANSFORM(counts.cnt)
ENDSCAN''',
        "class": r'''LOCAL p
p = CREATEOBJECT("Player", "Ada", 36)
? p.Describe()

DEFINE CLASS Player AS Custom
    cName = ""
    nScore = 0
    PROCEDURE Init(tcName, tnScore)
        This.cName = tcName
        This.nScore = tnScore
    ENDPROC
    FUNCTION Describe()
        RETURN This.cName + ": " + TRANSFORM(This.nScore) + " puan"
    ENDFUNC
ENDDEFINE''',
        "file": r'''=STRTOFILE("nexus" + CHR(13) + CHR(10), "nexus_demo.txt")
? ALLTRIM(CHRTRAN(FILETOSTR("nexus_demo.txt"), CHR(13) + CHR(10), ""))''',
        "error": r'''LOCAL x
TRY
    x = 1 + "abc"
CATCH
    ? "Hata bulundu"
ENDTRY''',
        "gcd": r'''? "gcd(48, 18) = " + TRANSFORM(Gcd(48, 18))

FUNCTION Gcd(a, b)
    LOCAL t
    DO WHILE b <> 0
        t = MOD(a, b)
        a = b
        b = t
    ENDDO
    RETURN a
ENDFUNC''',
        "binsearch": r'''LOCAL ARRAY a[6]
LOCAL i, nLow, nHigh, nMid, nFound
FOR i = 1 TO 6
    a[i] = i * 2 - 1
ENDFOR
nLow = 1
nHigh = 6
nFound = -1
DO WHILE nLow <= nHigh AND nFound = -1
    nMid = INT((nLow + nHigh) / 2)
    DO CASE
    CASE a[nMid] = 7
        nFound = nMid
    CASE a[nMid] < 7
        nLow = nMid + 1
    OTHERWISE
        nHigh = nMid - 1
    ENDCASE
ENDDO
? "Bulundu: indeks " + TRANSFORM(nFound)''',
        "palindrome": r'''LOCAL w, r, i
w = "kayak"
r = ""
FOR i = LEN(w) TO 1 STEP -1
    r = r + SUBSTR(w, i, 1)
ENDFOR
IF w == r
    ? w + " bir palindrom"
ELSE
    ? w + " bir palindrom degil"
ENDIF''',
    },
    notes={"hello": "`?` çıktısı VFP ana penceresine (ya da etkin çıktı penceresine) yazılır.",
           "binsearch": "Dizi 1, 3, 5, 7, 9, 11 değerleriyle (i * 2 - 1) doldurulur."},
    params=(
        "LOCAL i\nFOR i = @A@ TO @B@\n    ? TRANSFORM(i)\nENDFOR",
        "LOCAL i, nTotal\nnTotal = 0\nFOR i = @A@ TO @B@\n    nTotal = nTotal + i\nENDFOR\n? TRANSFORM(nTotal)",
        "LOCAL i\nFOR i = @A@ TO @B@\n    IF @COND@\n        ? TRANSFORM(i)\n    ENDIF\nENDFOR",
        "LOCAL i, nTotal\nnTotal = 0\nFOR i = @A@ TO @B@\n    IF @COND@\n        nTotal = nTotal + i\n    ENDIF\n"
        "ENDFOR\n? TRANSFORM(nTotal)",
        "MOD(i, @K@) = 0", "MOD(i, @K@) <> 0", "@X@ AND @Y@"),
    syntax={
        "yorum": "* satır başı yorumu\n&& satır sonu yorumu",
        "degisken": "LOCAL nCount, cName\nnCount = 0\ncName = \"Ada\"",
        "sabit": "#DEFINE MAX_SIZE 100",
        "fonksiyon": "FUNCTION Square(x)\n    RETURN x * x\nENDFUNC",
        "kosul": "IF x > 0\n    ? \"pozitif\"\nELSE\n    ? \"pozitif degil\"\nENDIF",
        "dongu_for": "FOR i = 1 TO 10\n    ? i\nENDFOR",
        "dongu_while": "DO WHILE n > 0\n    n = n - 1\nENDDO",
        "liste": "LOCAL ARRAY aItems[3]\naItems[1] = 10",
        "sinif": "DEFINE CLASS Point AS Custom\n    nX = 0\n    nY = 0\nENDDEFINE",
        "hata": "TRY\n    Risky()\nCATCH TO oErr\n    ? oErr.Message\nENDTRY",
        "import": "SET PROCEDURE TO ortak.prg ADDITIVE",
        "giris": "USE musteriler\nSCAN FOR sehir = \"Ankara\"\n    ? ad\nENDSCAN",
    },
    keywords="LOCAL PRIVATE PUBLIC FUNCTION ENDFUNC PROCEDURE ENDPROC IF ELSE ENDIF FOR ENDFOR DO WHILE ENDDO "
             "CASE ENDCASE SCAN ENDSCAN",
    builtins="TRANSFORM ALLTRIM SUBSTR LEN MOD INT IIF EMPTY ASORT STRTOFILE FILETOSTR CREATEOBJECT "
             "GETWORDNUM GETWORDCOUNT",
    signatures=("ENDFOR", "ENDFUNC", "TRANSFORM(", "? \"", "ENDDO", "ENDDEFINE"),
)

RING = ek(
    "ring", "Ring", ("ring dili", "ring programlama", "ring lang", "ring programming language"), ("ring",),
    year=2016, creator="Mahmoud Fayed",
    paradigm="çok paradigmalı: prosedürel, nesne yönelimli, fonksiyonel, bildirimsel ve doğal dil programlama",
    typing="dinamik, zayıf (otomatik tip dönüşümü)",
    execution="bayt koda derlenip Ring sanal makinesinde çalışır",
    memory="otomatik (referans sayımı + çöp toplayıcı)",
    used_for="masaüstü ve mobil uygulamalar (RingQt), oyunlar (RingAllegro), eğitim, DSL denemeleri",
    tooling="ring, Ring Notepad, RingQt, RingPM paket yöneticisi",
    ext=".ring", version="Ring 1.2x",
    card=("Ring, sade sözdizimi ve esnekliğiyle öne çıkan, bildirimsel ve doğal dile yakın programlamayı da "
          "destekleyen genel amaçlı bir dildir. Satır sonu ayırıcısı gerekmez, bloklar `ok`, `next`, `end` gibi "
          "kısa sözcüklerle kapanır; `see` ekrana yazar, `give` girdi alır. RingQt ile masaüstü ve mobil "
          "arayüzler, birçok oyun kütüphanesi ile oyunlar yazılabilir."),
    pitfalls=("Listeler ve dizgeler 1'den başlar.",
              "Fonksiyonlar ve sınıflar ana koddan SONRA tanımlanır; ilk `func`/`class` ana bölümü bitirir.",
              "`+` işlemi sol işlenenin tipine göre dönüşüm yapar: `\"\" + 5` dizge, `5 + \"x\"` sayı üretir."),
    run_cmd="ring main.ring", toolchain="Ring (ring-lang.net)", comment="#", index_base=1,
    snippets={
        "hello": r'''see "Merhaba, nexus!" + nl''',
        "fibonacci": r'''a = 0
b = 1
out = ""
for i = 1 to 10
    if i > 1 out += " " ok
    out += a
    t = a + b
    a = b
    b = t
next
see out + nl''',
        "factorial": r'''see "10! = " + factorial(10) + nl

func factorial n
    if n <= 1 return 1 ok
    return n * factorial(n - 1)''',
        "primes": r'''out = ""
for n = 2 to 30
    if isPrime(n)
        if out != "" out += " " ok
        out += n
    ok
next
see out + nl

func isPrime n
    if n < 2 return false ok
    for i = 2 to floor(sqrt(n))
        if n % i = 0 return false ok
    next
    return true''',
        "fizzbuzz": r'''for i = 1 to 15
    if i % 15 = 0 see "FizzBuzz" + nl
    but i % 3 = 0 see "Fizz" + nl
    but i % 5 = 0 see "Buzz" + nl
    else see "" + i + nl
    ok
next''',
        "reverse": r'''s = "nexus"
r = ""
for i = len(s) to 1 step -1
    r += s[i]
next
see r + nl''',
        "sort": r'''a = sort([5, 3, 8, 1, 9, 2])
out = ""
for i = 1 to len(a)
    if i > 1 out += " " ok
    out += a[i]
next
see out + nl''',
        "wordcount": r'''words = str2list(substr("elma armut elma kiraz armut elma", " ", nl))
keys = []
cnts = []
for w in words
    pos = find(keys, w)
    if pos = 0
        add(keys, w)
        add(cnts, 1)
    else
        cnts[pos] += 1
    ok
next
for k in sort(keys)
    see k + ": " + cnts[find(keys, k)] + nl
next''',
        "class": r'''p = new Player { name = "Ada" score = 36 }
see p.describe() + nl

class Player
    name score
    func describe
        return name + ": " + score + " puan"''',
        "file": r'''write("nexus_demo.txt", "nexus" + nl)
see trim(read("nexus_demo.txt")) + nl''',
        "error": r'''try
    x = 1 / 0
catch
    see "Hata bulundu" + nl
done''',
        "gcd": r'''see "gcd(48, 18) = " + gcd(48, 18) + nl

func gcd a, b
    while b != 0
        t = a % b
        a = b
        b = t
    end
    return a''',
        "binsearch": r'''see "Bulundu: indeks " + binarySearch([1, 3, 5, 7, 9, 11], 7) + nl

func binarySearch items, target
    low = 1
    high = len(items)
    while low <= high
        mid = floor((low + high) / 2)
        if items[mid] = target return mid ok
        if items[mid] < target
            low = mid + 1
        else
            high = mid - 1
        ok
    end
    return -1''',
        "palindrome": r'''w = "kayak"
r = ""
for i = len(w) to 1 step -1
    r += w[i]
next
if w = r
    see w + " bir palindrom" + nl
else
    see w + " bir palindrom degil" + nl
ok''',
    },
    notes={"error": "Örnek sıfıra bölme hatasını try/catch/done ile yakalar."},
    params=(
        "for i = @A@ to @B@\n    see \"\" + i + nl\nnext",
        "total = 0\nfor i = @A@ to @B@\n    total += i\nnext\nsee \"\" + total + nl",
        "for i = @A@ to @B@\n    if @COND@ see \"\" + i + nl ok\nnext",
        "total = 0\nfor i = @A@ to @B@\n    if @COND@ total += i ok\nnext\nsee \"\" + total + nl",
        "i % @K@ = 0", "i % @K@ != 0", "@X@ and @Y@"),
    syntax={
        "yorum": "# satır yorumu\n// satır yorumu\n/* blok yorum */",
        "degisken": "count = 0\nname = \"Ada\"",
        "fonksiyon": "func square x\n    return x * x",
        "kosul": "if x > 0\n    see \"pozitif\" + nl\nelse\n    see \"pozitif degil\" + nl\nok",
        "dongu_for": "for i = 1 to 10\n    see i + nl\nnext",
        "dongu_while": "while n > 0\n    n--\nend",
        "liste": "items = [1, 2, 3]\nadd(items, 4)",
        "sozluk": "ages = [[\"Ada\", 36], [\"Can\", 20]]\nsee ages[\"Ada\"]",
        "sinif": "class Point\n    x y",
        "hata": "try\n    risky()\ncatch\n    see cCatchError\ndone",
        "import": "load \"stdlib.ring\"",
        "giris": "give name",
    },
    keywords="see give func return if but else ok for to next while end class new try catch done load",
    builtins="len add del find sort reverse substr str2list list2str floor sqrt read write trim",
    signatures=("see \"", " + nl", "\nok", "\nnext", "func "),
)

RED = ek(
    "red", "Red", ("red dili", "red lang", "red programlama", "red programming language", "red rebol"), ("red",),
    year=2011, creator="Nenad Rakočević (Rebol'den esinlenerek)",
    paradigm="Rebol ailesinden homoikonik, fonksiyonel + emredici; lehçeler (dialect) ile DSL",
    typing="dinamik, zengin yerleşik tipler (url!, email!, pair!, date!...)",
    execution="yorumlanır ya da yerel koda derlenir (Red/System)",
    memory="çöp toplayıcı",
    used_for="küçük masaüstü araçları (View/VID arayüz lehçesi), betikler, DSL tasarımı",
    tooling="red çalıştırıcısı (tek dosya, ~1 MB), Red/System, VID arayüz lehçesi",
    ext=".red", version="Red 0.6.5",
    card=("Red, Rebol dilinden esinlenen, hem üst düzey betik dili hem de alt düzey sistem programlama "
          "(Red/System) sunan tam yığın bir dildir. Kod ve veri aynı bloklardır (`[...]`), bu sayede arayüz (VID), "
          "ayrıştırma (`parse`) gibi alanlara özgü lehçeler kolayca yazılır. Tüm araç zinciri yaklaşık 1 MB'lık "
          "tek bir dosyadır; URL, e-posta, tarih gibi değerler dilde yerleşik tiptir."),
    pitfalls=("Her betik `Red []` başlığıyla başlamalıdır.",
              "İşleç önceliği yoktur, soldan sağa değerlendirilir: `2 + 3 * 4` 20 verir.",
              "Seriler (string, block) 1'den başlar; `reverse`, `sort` gibi fonksiyonlar seriyi yerinde değiştirir, gerekirse `copy` kullan."),
    run_cmd="red main.red", toolchain="Red (red-lang.org)", comment=";", index_base=1,
    snippets={
        "hello": r'''Red []
print "Merhaba, nexus!"''',
        "fibonacci": r'''Red []
a: 0
b: 1
fib: copy []
loop 10 [
    append fib a
    t: a + b
    a: b
    b: t
]
print fib''',
        "factorial": r'''Red []
factorial: func [n] [either n <= 1 [1] [n * factorial n - 1]]
print ["10! =" factorial 10]''',
        "primes": r'''Red []
prime?: func [n /local i] [
    if n < 2 [return false]
    i: 2
    while [i * i <= n] [
        if n % i = 0 [return false]
        i: i + 1
    ]
    true
]
primes: copy []
repeat n 30 [if prime? n [append primes n]]
print primes''',
        "fizzbuzz": r'''Red []
repeat i 15 [
    print case [
        i % 15 = 0 ["FizzBuzz"]
        i % 3 = 0 ["Fizz"]
        i % 5 = 0 ["Buzz"]
        true [i]
    ]
]''',
        "reverse": r'''Red []
print reverse copy "nexus"''',
        "sort": r'''Red []
print sort [5 3 8 1 9 2]''',
        "wordcount": r'''Red []
counts: make map! []
foreach w split "elma armut elma kiraz armut elma" " " [
    counts/:w: either counts/:w [counts/:w + 1] [1]
]
foreach k sort keys-of counts [print [rejoin [k ":"] counts/:k]]''',
        "class": r'''Red []
player: object [
    name: "Ada"
    score: 36
    describe: does [rejoin [name ": " score " puan"]]
]
print player/describe''',
        "file": r'''Red []
write %nexus_demo.txt "nexus^/"
print trim read %nexus_demo.txt''',
        "error": r'''Red []
either error? try [to integer! "abc"] [print "Hata bulundu"] [print "sayi"]''',
        "gcd": r'''Red []
gcd: func [a b] [either b = 0 [a] [gcd b a % b]]
print ["gcd(48, 18) =" gcd 48 18]''',
        "binsearch": r'''Red []
binary-search: func [items target /local low high mid] [
    low: 1
    high: length? items
    while [low <= high] [
        mid: to integer! (low + high) / 2
        case [
            items/:mid = target [return mid]
            items/:mid < target [low: mid + 1]
            true [high: mid - 1]
        ]
    ]
    -1
]
print ["Bulundu: indeks" binary-search [1 3 5 7 9 11] 7]''',
        "palindrome": r'''Red []
w: "kayak"
print either w = reverse copy w [rejoin [w " bir palindrom"]] [rejoin [w " bir palindrom degil"]]''',
    },
    params=(
        "Red []\ni: @A@\nwhile [i <= @B@] [\n    print i\n    i: i + 1\n]",
        "Red []\ntotal: 0\ni: @A@\nwhile [i <= @B@] [\n    total: total + i\n    i: i + 1\n]\nprint total",
        "Red []\ni: @A@\nwhile [i <= @B@] [\n    if @COND@ [print i]\n    i: i + 1\n]",
        "Red []\ntotal: 0\ni: @A@\nwhile [i <= @B@] [\n    if @COND@ [total: total + i]\n    i: i + 1\n]\nprint total",
        "i % @K@ = 0", "i % @K@ <> 0", "all [@X@ @Y@]"),
    syntax={
        "yorum": "; satır yorumu\ncomment { blok yorum }",
        "degisken": "count: 0\nname: \"Ada\"",
        "fonksiyon": "square: func [x] [x * x]",
        "kosul": "either x > 0 [print \"pozitif\"] [print \"pozitif degil\"]",
        "dongu_for": "repeat i 10 [print i]",
        "dongu_while": "while [n > 0] [n: n - 1]",
        "liste": "items: [1 2 3]\nappend items 4",
        "sozluk": "ages: #(\"Ada\" 36)\nages/(\"Ada\")",
        "sinif": "point: object [x: 0 y: 0]",
        "hata": "if error? err: try [risky] [print err/id]",
        "import": "#include %ortak.red",
        "lambda": "collect [foreach x [1 2 3] [keep x * 2]]",
        "giris": "name: ask \"Adin? \"",
    },
    keywords="func function does either if unless while loop repeat foreach case switch object return",
    builtins="print append copy reverse sort length? rejoin split trim read write to integer! map! keys-of",
    signatures=("Red []", "print [\"", ": func [", "either ", "rejoin ["),
)

REXX = ek(
    "rexx", "REXX", ("rexx", "rexx dili", "oorexx", "regina rexx", "netrexx"),
    year=1979, creator="Mike Cowlishaw (IBM)",
    paradigm="prosedürel betik dili; ooRexx ile nesne yönelimli",
    typing="tipsiz (her değer bir dizge; aritmetik ondalık dizgelerle yapılır)",
    execution="yorumlanır (IBM z/OS TSO, Regina, ooRexx)",
    memory="otomatik",
    used_for="IBM ana bilgisayar (mainframe) otomasyonu, z/OS ve z/VM betikleri, metin işleme",
    tooling="Regina REXX, ooRexx, IBM TSO/E REXX, THE (metin düzenleyici makroları)",
    ext=".rex", version="REXX (ANSI X3.274) / ooRexx 5",
    card=("REXX (Restructured Extended Executor), IBM'de insanların kolay okuyup yazabileceği bir betik dili olarak "
          "tasarlandı ve ana bilgisayar dünyasının standart otomasyon dili oldu. Her değer bir dizgedir; aritmetik "
          "keyfi duyarlıklı ondalık sayılarla yapılır (`numeric digits`). `parse` komutu metni şablona göre "
          "parçalar, 'stem' değişkenleri (`a.1`, `a.ad`) dizi ve sözlük görevi görür."),
    pitfalls=("Yan yana yazılan değerler boşlukla birleşir (`a b`), boşluksuz birleştirme için `||` kullan.",
              "Kalan `//`, tam sayı bölme `%` ile yazılır; `/` ondalık bölmedir.",
              "Rutinlerden sonra ana kod devam etmesin diye ana bölümü `exit` ile bitir."),
    run_cmd="rexx main.rex", toolchain="Regina REXX ya da ooRexx", comment="/*", index_base=1,
    snippets={
        "hello": r'''say "Merhaba, nexus!"''',
        "fibonacci": r'''a = 0; b = 1; out = ""
do i = 1 to 10
    out = out a
    t = a + b; a = b; b = t
end
say strip(out)''',
        "factorial": r'''say "10! =" factorial(10)
exit

factorial: procedure
    parse arg n
    if n <= 1 then return 1
    return n * factorial(n - 1)''',
        "primes": r'''out = ""
do n = 2 to 30
    if isPrime(n) then out = out n
end
say strip(out)
exit

isPrime: procedure
    parse arg n
    if n < 2 then return 0
    do i = 2 while i * i <= n
        if n // i = 0 then return 0
    end
    return 1''',
        "fizzbuzz": r'''do i = 1 to 15
    select
        when i // 15 = 0 then say "FizzBuzz"
        when i // 3 = 0 then say "Fizz"
        when i // 5 = 0 then say "Buzz"
        otherwise say i
    end
end''',
        "reverse": r'''say reverse("nexus")''',
        "sort": r'''list = "5 3 8 1 9 2"
n = words(list)
do i = 1 to n
    a.i = word(list, i)
end
do i = 1 to n - 1
    do j = 1 to n - i
        k = j + 1
        if a.j > a.k then do
            t = a.j; a.j = a.k; a.k = t
        end
    end
end
out = ""
do i = 1 to n
    out = out a.i
end
say strip(out)''',
        "wordcount": r'''text = "elma armut elma kiraz armut elma"
count. = 0
n = 0
do i = 1 to words(text)
    w = word(text, i)
    if count.w = 0 then do
        n = n + 1
        key.n = w
    end
    count.w = count.w + 1
end
do i = 1 to n - 1
    do j = 1 to n - i
        k = j + 1
        if key.j >> key.k then do
            t = key.j; key.j = key.k; key.k = t
        end
    end
end
do i = 1 to n
    w = key.i
    say w || ":" count.w
end''',
        "class": r'''/* Klasik REXX'te sınıf yoktur (ooRexx'te ::class vardır); prosedür kullanılır. */
say describe("Ada", 36)
exit

describe: procedure
    parse arg name, score
    return name || ":" score "puan"''',
        "file": r'''file = "nexus_demo.txt"
call lineout file, "nexus", 1
call lineout file
say linein(file)''',
        "error": r'''signal on syntax
x = 1 + "abc"
say x
exit

syntax:
    say "Hata bulundu"
    exit''',
        "gcd": r'''say "gcd(48, 18) =" gcd(48, 18)
exit

gcd: procedure
    parse arg a, b
    do while b <> 0
        t = a // b; a = b; b = t
    end
    return a''',
        "binsearch": r'''list = "1 3 5 7 9 11"
n = words(list)
do i = 1 to n
    a.i = word(list, i)
end
low = 1; high = n; found = -1
do while low <= high & found = -1
    mid = (low + high) % 2
    select
        when a.mid = 7 then found = mid
        when a.mid < 7 then low = mid + 1
        otherwise high = mid - 1
    end
end
say "Bulundu: indeks" found''',
        "palindrome": r'''w = "kayak"
if w == reverse(w) then say w "bir palindrom"
else say w "bir palindrom degil"''',
    },
    notes={"error": "REXX'te geçersiz aritmetik SYNTAX koşulunu tetikler; `signal on syntax` ile yakalanır."},
    params=(
        "do i = @A@ to @B@\n    say i\nend",
        "total = 0\ndo i = @A@ to @B@\n    total = total + i\nend\nsay total",
        "do i = @A@ to @B@\n    if @COND@ then say i\nend",
        "total = 0\ndo i = @A@ to @B@\n    if @COND@ then total = total + i\nend\nsay total",
        "i // @K@ = 0", "i // @K@ <> 0", "@X@ & @Y@"),
    syntax={
        "yorum": "/* blok yorum */\n-- satır yorumu (ooRexx / Regina)",
        "degisken": "count = 0\nname = \"Ada\"",
        "fonksiyon": "square: procedure\n    parse arg x\n    return x * x",
        "kosul": "if x > 0 then say \"pozitif\"\nelse say \"pozitif degil\"",
        "dongu_for": "do i = 1 to 10\n    say i\nend",
        "dongu_while": "do while n > 0\n    n = n - 1\nend",
        "liste": "items.0 = 3\nitems.1 = 10; items.2 = 20; items.3 = 30",
        "sozluk": "age. = 0\nage.Ada = 36",
        "hata": "signal on syntax\n/* ... */\nsyntax:\n    say \"hata:\" condition(\"D\")",
        "metin": "parse var line first rest\nsay translate(first)",
        "giris": "pull answer",
    },
    keywords="say do end if then else select when otherwise parse arg procedure return exit call signal "
             "numeric",
    builtins="words word strip reverse length substr pos left right translate linein lineout format",
    signatures=("say \"", "parse arg ", ": procedure", "\nexit\n", " // "),
)

PACKS = table(VBA, VBSCRIPT, QBASIC, FREEBASIC, PUREBASIC, GML, FOXPRO, RING, RED, REXX)
