"""PowerShell dil paketi (Windows PowerShell 5.1 ve PowerShell 7 ile uyumlu)."""

from ._schema import LangPack

PACK = LangPack(
    key="powershell",
    name="PowerShell",
    aliases=("powershell", "power shell", "pwsh"),
    weak_aliases=("ps", "ps1"),
    fence="powershell",
    year=2006,
    creator="Jeffrey Snover (Microsoft)",
    paradigm="nesne tabanlı boru hattı (pipeline) kabuğu ve betik dili; prosedürel, nesne yönelimli öğeler",
    typing="dinamik; isteğe bağlı tip kısıtları (`[int]$x`) ve otomatik tip dönüşümü",
    execution="yorumlanır (.NET üzerinde çalışır; betik bloklarını derleyip önbelleğe alır)",
    memory="otomatik: .NET çöp toplayıcı",
    used_for="Windows/Azure yönetimi, sistem otomasyonu, DevOps betikleri, Active Directory, CI/CD",
    tooling="PSScriptAnalyzer (statik analiz), Pester (test), PowerShell Gallery (Install-Module), VS Code eklentisi",
    ext=".ps1",
    version="Windows PowerShell 5.1 / PowerShell 7+",
    card=(
        "PowerShell, Microsoft'un 2006'da yayımladığı, .NET üzerinde çalışan bir komut kabuğu ve "
        "betik dilidir. Klasik kabuklardan farkı, boru hattında metin değil .NET nesneleri "
        "taşımasıdır: `Get-Process | Sort-Object CPU` sıralamayı nesnenin özelliğine göre yapar. "
        "Komutlar Fiil-İsim düzenindeki cmdlet'lerdir (Get-ChildItem, Set-Content). Tipler "
        "dinamiktir ama `[int]$x` gibi kısıtlarla sabitlenebilir; bellek .NET çöp toplayıcısıyla "
        "yönetilir. Windows PowerShell 5.1 Windows'la birlikte gelir; açık kaynaklı ve çok platformlu "
        "PowerShell 7 (pwsh) Linux ve macOS'ta da çalışır. Eşzamanlılık için iş (Start-Job), "
        "ForEach-Object -Parallel (7+) ve runspace'ler kullanılır."
    ),
    pitfalls=(
        "Çift tırnaklı metinde `\"$ad: $deger\"` yazmak `$ad:` ifadesini kapsamlı değişken sanar; `\"${ad}: $deger\"` yaz.",
        "Karşılaştırma işleçleri harflidir: `-eq`, `-lt`, `-gt`; `>` ise yönlendirmedir ve `if ($a > 5)` 5 adlı dosya oluşturur.",
        "Fonksiyonun içinde yakalanmayan her çıktı dönüş değerine eklenir: `return` öncesi `$list.Add(1)` sonuca fazladan sayı katar; `[void]` ya da `| Out-Null` kullan.",
        "Tek öğeli sonuçlar dizi değil tek nesne olarak döner: `(Get-ChildItem *.txt).Count` eski sürümlerde boş olabilir; `@(...)` ile diziye sar.",
        "Diziyi çıktıya yazmak her öğeyi ayrı satıra basar; tek satır için `$dizi -join \" \"` kullan.",
    ),
    filename="main.ps1",
    run_cmd="powershell -NoProfile -ExecutionPolicy Bypass -File main.ps1",
    toolchain="Windows PowerShell 5.1 (Windows ile gelir) veya PowerShell 7 (pwsh)",
    comment="#",
    index_base=0,
    snippets={
        "hello": 'Write-Output "Merhaba, nexus!"',
        "fibonacci": '''function Get-Fibonacci([int]$Count) {
    # İlk $Count Fibonacci sayısını dizi olarak döndürür.
    $a, $b = 0, 1
    $result = @()
    for ($i = 0; $i -lt $Count; $i++) {
        $result += $a
        $a, $b = $b, ($a + $b)
    }
    return $result
}

Write-Output ((Get-Fibonacci 10) -join " ")''',
        "factorial": '''function Get-Factorial([int]$N) {
    [long]$result = 1
    for ($i = 2; $i -le $N; $i++) {
        $result *= $i
    }
    return $result
}

Write-Output "10! = $(Get-Factorial 10)"''',
        "primes": '''function Test-Prime([int]$N) {
    if ($N -lt 2) { return $false }
    for ($d = 2; $d * $d -le $N; $d++) {
        if ($N % $d -eq 0) { return $false }
    }
    return $true
}

$primes = @()
$n = 2
while ($primes.Count -lt 10) {
    if (Test-Prime $n) { $primes += $n }
    $n++
}
Write-Output ($primes -join " ")''',
        "fizzbuzz": '''foreach ($i in 1..15) {
    if ($i % 15 -eq 0) { Write-Output "FizzBuzz" }
    elseif ($i % 3 -eq 0) { Write-Output "Fizz" }
    elseif ($i % 5 -eq 0) { Write-Output "Buzz" }
    else { Write-Output $i }
}''',
        "reverse": '''$text = "nexus"
$chars = $text.ToCharArray()
[array]::Reverse($chars)
Write-Output (-join $chars)''',
        "sort": '''$numbers = @(5, 3, 8, 1, 9, 2)
$sorted = $numbers | Sort-Object
Write-Output ($sorted -join " ")''',
        "wordcount": '''$text = "elma armut elma kiraz armut elma"
$counts = @{}
foreach ($word in $text -split " ") {
    if ($counts.ContainsKey($word)) { $counts[$word]++ } else { $counts[$word] = 1 }
}
# Hashtable sırasızdır; anahtara göre sıralayarak yaz.
foreach ($entry in ($counts.GetEnumerator() | Sort-Object Name)) {
    Write-Output "$($entry.Name): $($entry.Value)"
}''',
        "class": '''class Player {
    [string]$Name
    [int]$Score

    Player([string]$name, [int]$score) {
        $this.Name = $name
        $this.Score = $score
    }

    [string] Describe() {
        return "$($this.Name): $($this.Score) puan"
    }
}

$player = [Player]::new("Ada", 36)
Write-Output $player.Describe()''',
        "file": '''$path = "nexus_demo.txt"
Set-Content -Path $path -Value "nexus" -Encoding ASCII
$content = Get-Content -Path $path -Raw
Write-Output $content.Trim()''',
        "error": '''try {
    # "abc" sayıya çevrilemez; dönüşüm hatası catch'e düşer.
    $number = [int]"abc"
    Write-Output $number
}
catch {
    Write-Output "Hata bulundu"
}''',
        "gcd": '''function Get-Gcd([int]$A, [int]$B) {
    while ($B -ne 0) {
        $A, $B = $B, ($A % $B)
    }
    return $A
}

Write-Output "gcd(48, 18) = $(Get-Gcd 48 18)"''',
        "binsearch": '''function Find-Binary([int[]]$Items, [int]$Target) {
    $low = 0
    $high = $Items.Length - 1
    while ($low -le $high) {
        $mid = [int][math]::Floor(($low + $high) / 2)
        if ($Items[$mid] -eq $Target) { return $mid }
        if ($Items[$mid] -lt $Target) { $low = $mid + 1 } else { $high = $mid - 1 }
    }
    return -1
}

$index = Find-Binary @(1, 3, 5, 7, 9, 11) 7
Write-Output "Bulundu: indeks $index"''',
        "palindrome": '''$word = "kayak"
$chars = $word.ToCharArray()
[array]::Reverse($chars)
if ($word -eq (-join $chars)) {
    Write-Output "$word bir palindrom"
}
else {
    Write-Output "$word bir palindrom degil"
}''',
    },
    range_print='''for ($i = @A@; $i -le @B@; $i++) {
    Write-Output $i
}''',
    range_sum='''[long]$total = 0
for ($i = @A@; $i -le @B@; $i++) {
    $total += $i
}
Write-Output $total''',
    loop_print='''for ($i = @A@; $i -le @B@; $i++) {
    if (@COND@) {
        Write-Output $i
    }
}''',
    loop_sum='''[long]$total = 0
for ($i = @A@; $i -le @B@; $i++) {
    if (@COND@) {
        $total += $i
    }
}
Write-Output $total''',
    cond_mod="$i % @K@ -eq 0",
    cond_notmod="$i % @K@ -ne 0",
    cond_and="(@X@) -and (@Y@)",
    syntax={
        "yorum": "# tek satır yorum\n<# çok satırlı\n   yorum #>",
        "degisken": "$name = \"Ada\"\n[int]$age = 36      # tip kısıtlı değişken",
        "sabit": "Set-Variable -Name Pi -Value 3.14159 -Option Constant\n$Pi",
        "fonksiyon": "function Add-Numbers([int]$A, [int]$B) {\n    return $A + $B\n}\nAdd-Numbers 2 3       # parantez ve virgül yok",
        "kosul": "if ($x -gt 0) { \"pozitif\" }\nelseif ($x -eq 0) { \"sıfır\" }\nelse { \"negatif\" }",
        "dongu_for": "for ($i = 0; $i -lt 5; $i++) { $i }\nforeach ($item in 1..5) { $item }",
        "dongu_while": "$n = 3\nwhile ($n -gt 0) { $n--; $n }",
        "liste": "$list = @(1, 2, 3)\n$list += 4\n$list.Count      # 4",
        "sozluk": "$ages = @{ Ada = 36; Can = 28 }\n$ages[\"Ada\"]\n$ages.Keys",
        "metin": "$name = \"Ada\"\n\"Merhaba, $name\"            # içine değer yerleştirme\n'tek tırnak: $name olduğu gibi kalır'",
        "sinif": "class Point {\n    [int]$X; [int]$Y\n    Point([int]$x, [int]$y) { $this.X = $x; $this.Y = $y }\n}",
        "hata": "try { Get-Item \"yok.txt\" -ErrorAction Stop }\ncatch { Write-Output $_.Exception.Message }\nfinally { \"bitti\" }",
        "import": "Import-Module Microsoft.PowerShell.Utility\n. .\\yardimci.ps1         # nokta kaynaklama",
        "giris": "$name = Read-Host \"Adın\"\nWrite-Output \"Merhaba, $name\"",
        "lambda": "$square = { param($x) $x * $x }\n& $square 4                # 16\n1..3 | ForEach-Object { $_ * 2 }",
    },
    extras={
        "http_get": '''$response = Invoke-RestMethod -Uri "https://api.github.com/repos/PowerShell/PowerShell"
Write-Output "Yildiz: $($response.stargazers_count)"''',
        "json": '''$data = @{ name = "Ada"; scores = @(90, 85) }
$json = $data | ConvertTo-Json
Write-Output $json
$back = $json | ConvertFrom-Json
Write-Output $back.name''',
        "async": '''$job = Start-Job -ScriptBlock { Start-Sleep -Seconds 1; "is bitti" }
Write-Output "bekleniyor..."
$result = Receive-Job -Job $job -Wait -AutoRemoveJob
Write-Output $result''',
        "web_server": '''$listener = [System.Net.HttpListener]::new()
$listener.Prefixes.Add("http://localhost:8080/")
$listener.Start()
Write-Output "http://localhost:8080 dinleniyor (tek istek)"
$context = $listener.GetContext()
$bytes = [System.Text.Encoding]::UTF8.GetBytes("Merhaba, nexus!")
$context.Response.OutputStream.Write($bytes, 0, $bytes.Length)
$context.Response.Close()
$listener.Stop()''',
        "cli_args": '''param(
    [string]$Name = "nexus",
    [int]$Count = 1
)

for ($i = 0; $i -lt $Count; $i++) {
    Write-Output "Merhaba, $Name"
}
# Kullanım: .\\main.ps1 -Name Ada -Count 3''',
        "regex": '''$text = "Tel: 0532 111 22 33, 0555 444 55 66"
$found = [regex]::Matches($text, "\\d{4} \\d{3} \\d{2} \\d{2}")
foreach ($m in $found) {
    Write-Output $m.Value
}''',
        "datetime": '''$now = Get-Date
Write-Output $now.ToString("yyyy-MM-dd HH:mm")
$later = $now.AddDays(100)
Write-Output "100 gun sonra: $($later.ToString('dd.MM.yyyy'))"''',
        "random": '''$dice = Get-Random -Minimum 1 -Maximum 7
Write-Output "Zar: $dice"
$pick = @("elma", "armut", "kiraz") | Get-Random
Write-Output "Secilen: $pick"''',
        "unit_test": '''# Pester ile test (Install-Module Pester); dosya: Math.Tests.ps1
function Add-Numbers([int]$A, [int]$B) { $A + $B }

Describe "Add-Numbers" {
    It "iki sayiyi toplar" {
        Add-Numbers 2 3 | Should -Be 5
    }
}''',
        "input": '''$name = Read-Host "Adin ne"
Write-Output "Merhaba, $name!"''',
        "thread": '''$jobs = 1..3 | ForEach-Object {
    Start-Job -ScriptBlock { param($n) Start-Sleep -Milliseconds 200; "is $n bitti" } -ArgumentList $_
}
$jobs | Receive-Job -Wait -AutoRemoveJob''',
        "gui": '''Add-Type -AssemblyName System.Windows.Forms
$form = New-Object System.Windows.Forms.Form
$form.Text = "nexus"
$button = New-Object System.Windows.Forms.Button
$button.Text = "Tikla"
$button.Add_Click({ [System.Windows.Forms.MessageBox]::Show("Merhaba, nexus!") })
$form.Controls.Add($button)
[void]$form.ShowDialog()''',
    },
    keywords=(
        "begin", "break", "catch", "class", "clean", "continue", "data", "define", "do",
        "dynamicparam", "else", "elseif", "end", "enum", "exit", "filter", "finally", "for",
        "foreach", "from", "function", "hidden", "if", "in", "param", "process", "return",
        "static", "switch", "throw", "trap", "try", "until", "using", "var", "while", "workflow",
    ),
    builtins=(
        "Write-Output", "Write-Host", "Write-Error", "Write-Warning", "Read-Host", "Get-ChildItem",
        "Get-Content", "Set-Content", "Add-Content", "Out-File", "Out-Null", "Get-Item",
        "Remove-Item", "Copy-Item", "Move-Item", "New-Item", "Test-Path", "Join-Path",
        "Get-Process", "Stop-Process", "Start-Process", "Get-Service", "Get-Date", "Get-Random",
        "Start-Sleep", "Sort-Object", "Where-Object", "ForEach-Object", "Select-Object",
        "Group-Object", "Measure-Object", "Format-Table", "Format-List", "ConvertTo-Json",
        "ConvertFrom-Json", "Invoke-RestMethod", "Invoke-WebRequest", "Import-Module",
        "Get-Command", "Get-Help", "Get-Member", "New-Object", "Add-Type", "Start-Job",
        "Receive-Job", "Select-String", "Set-Location", "Get-Location", "PSCustomObject",
        "Hashtable",
    ),
    signatures=(
        "Write-Output", "Write-Host", "$_", "-eq ", "-join", "ForEach-Object", "param(",
        "[CmdletBinding()]", "Get-ChildItem", "$PSScriptRoot",
    ),
)
