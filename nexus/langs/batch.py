"""Batch (cmd.exe toplu iş dosyası) dil paketi."""

from ._schema import LangPack

PACK = LangPack(
    key="batch",
    name="Batch (cmd.exe)",
    aliases=("batch script", "batch dosyasi", "bat dosyasi", "toplu is dosyasi", "windows batch",
             "cmd betigi"),
    weak_aliases=("batch", "bat", "cmd"),
    fence="batch",
    year=1981,
    creator="Microsoft (MS-DOS COMMAND.COM; Windows NT'den beri cmd.exe)",
    paradigm="komut odaklı, prosedürel betik dili (etiket + goto tabanlı akış)",
    typing="tipsiz: her değer metindir; `set /a` ile 32 bit işaretli tam sayı aritmetiği",
    execution="yorumlanır (cmd.exe satırları okurken genişletir ve sırayla çalıştırır)",
    memory="otomatik: ortam değişkenleri; `setlocal`/`endlocal` ile kapsam",
    used_for="Windows otomasyonu, kurulum ve başlatma betikleri, derleme adımları, basit yönetim işleri",
    tooling="cmd.exe (Windows ile gelir), `cmd /?` ve `komut /?` yardımı, ShellCheck benzeri araç yok",
    ext=".bat",
    version="Windows 10/11 cmd.exe (komut uzantıları açık)",
    card=(
        "Batch, Windows'un komut yorumlayıcısı cmd.exe'nin (eskiden MS-DOS COMMAND.COM) "
        "çalıştırdığı .bat/.cmd betik dilidir. Değişkenler tipsizdir ve ortam değişkeni olarak "
        "tutulur; aritmetik yalnızca `set /a` ile ve 32 bit işaretli tam sayılarla yapılır. "
        "Fonksiyon yerine etiketler (`:etiket`), `call` ve `goto` kullanılır; dizi ve sözlük "
        "yoktur, `arr[0]` gibi adlandırılmış değişkenlerle taklit edilir. En büyük tuzağı "
        "genişletme zamanlamasıdır: `%x%` satır okunurken, `!x!` ise gecikmeli genişletme "
        "açıksa çalışma anında açılır. Her Windows'ta hazır bulunduğu için kurulum ve başlatma "
        "betiklerinde hâlâ yaygındır; karmaşık işler için PowerShell önerilir."
    ),
    pitfalls=(
        "Gecikmeli genişletme açıkken `!` karakteri yutulur: `echo 10! = 1` ekrana `10 = 1` basar; ünlemli metni genişletme kapalıyken yaz.",
        "Parantezli bloklarda `%x%` blok okunurken bir kez açılır; döngüde güncel değer için `setlocal enabledelayedexpansion` ve `!x!` kullan.",
        "`set /a` 32 bit işaretli tam sayıdır ve ondalık yoktur: `set /a x=7/2` sonucu 3'tür, 2147483647'yi aşan sonuç taşar.",
        "Blok içindeki `echo Sonuc (tamam)` satırındaki `)` bloğu erken kapatır; `^(` ve `^)` ile kaçır.",
        "`set x = 5` boşlukları adın ve değerin parçası yapar (`%x %`); `set \"x=5\"` yaz.",
    ),
    filename="main.bat",
    run_cmd="main.bat",
    toolchain="cmd.exe (Windows ile gelir)",
    comment="rem",
    index_base=0,
    snippets={
        "hello": '''@echo off
echo Merhaba, nexus!''',
        "fibonacci": '''@echo off
setlocal enabledelayedexpansion
set a=0
set b=1
set "line="
for /l %%i in (1,1,10) do (
    set "line=!line! !a!"
    set /a next=a+b
    set /a a=b
    set /a b=next
)
echo !line:~1!''',
        "factorial": '''@echo off
setlocal disabledelayedexpansion
rem Ünlem işareti yazılacağı için gecikmeli genişletme kapalı.
set /a result=1
for /l %%i in (2,1,10) do set /a result*=%%i
echo 10! = %result%''',
        "primes": '''@echo off
setlocal enabledelayedexpansion
set count=0
set "line="
set n=2
:next
if !count! geq 10 goto done
set isprime=1
set /a limit=n/2
for /l %%d in (2,1,!limit!) do (
    set /a r=n %% %%d
    if !r! equ 0 set isprime=0
)
if !isprime! equ 1 (
    set "line=!line! !n!"
    set /a count+=1
)
set /a n+=1
goto next
:done
echo !line:~1!''',
        "fizzbuzz": '''@echo off
setlocal enabledelayedexpansion
for /l %%i in (1,1,15) do (
    set /a m15=%%i %% 15, m3=%%i %% 3, m5=%%i %% 5
    if !m15! equ 0 (
        echo FizzBuzz
    ) else if !m3! equ 0 (
        echo Fizz
    ) else if !m5! equ 0 (
        echo Buzz
    ) else (
        echo %%i
    )
)''',
        "reverse": '''@echo off
setlocal enabledelayedexpansion
set "text=nexus"
set "result="
:loop
if defined text (
    set "result=!text:~0,1!!result!"
    set "text=!text:~1!"
    goto loop
)
echo !result!''',
        "sort": '''@echo off
setlocal enabledelayedexpansion
set n=0
for %%x in (5 3 8 1 9 2) do (
    set "arr[!n!]=%%x"
    set /a n+=1
)
set /a last=n-1
rem Kabarcık sıralama: komşu elemanlar yer değiştirir.
for /l %%i in (1,1,%last%) do (
    for /l %%j in (1,1,%last%) do (
        set /a prev=%%j-1
        for %%p in (!prev!) do (
            if !arr[%%p]! gtr !arr[%%j]! (
                set "tmp=!arr[%%p]!"
                set "arr[%%p]=!arr[%%j]!"
                set "arr[%%j]=!tmp!"
            )
        )
    )
)
set "line="
for /l %%i in (0,1,%last%) do set "line=!line! !arr[%%i]!"
echo !line:~1!''',
        "wordcount": '''@echo off
setlocal enabledelayedexpansion
set "text=elma armut elma kiraz armut elma"
for %%w in (%text%) do set /a "count_%%w+=1"
rem "set count_" değişkenleri ada göre sıralı listeler.
for /f "tokens=1,2 delims==" %%a in ('set count_') do (
    set "word=%%a"
    echo !word:count_=!: %%b
)''',
        "file": '''@echo off
> nexus_demo.txt echo nexus
set /p content=<nexus_demo.txt
echo %content%''',
        "error": '''@echo off
setlocal
set "value=abc"
rem Batch'te istisna yoktur; metnin rakamlardan oluşup oluşmadığını denetleriz.
set "rest="
for /f "delims=0123456789" %%a in ("%value%") do set "rest=%%a"
if defined rest (
    echo Hata bulundu
) else (
    echo Sayi: %value%
)''',
        "gcd": '''@echo off
setlocal
set a=48
set b=18
:loop
if %b% equ 0 goto done
set /a r=a %% b
set a=%b%
set b=%r%
goto loop
:done
echo gcd(48, 18) = %a%''',
        "binsearch": '''@echo off
setlocal enabledelayedexpansion
set n=0
for %%x in (1 3 5 7 9 11) do (
    set "arr[!n!]=%%x"
    set /a n+=1
)
set target=7
set low=0
set /a high=n-1
set found=-1
:search
if !low! gtr !high! goto done
set /a mid=(low+high)/2
for %%m in (!mid!) do set "value=!arr[%%m]!"
if !value! equ %target% (
    set found=!mid!
    goto done
)
if !value! lss %target% (set /a low=mid+1) else (set /a high=mid-1)
goto search
:done
echo Bulundu: indeks %found%''',
        "palindrome": '''@echo off
setlocal enabledelayedexpansion
set "word=kayak"
set "text=!word!"
set "rev="
:loop
if defined text (
    set "rev=!text:~0,1!!rev!"
    set "text=!text:~1!"
    goto loop
)
if "!word!"=="!rev!" (
    echo !word! bir palindrom
) else (
    echo !word! bir palindrom degil
)''',
    },
    omits={
        "class": "Batch'te sınıf, nesne ya da kayıt yapısı yoktur; en yakın karşılığı adlandırılmış değişkenlerdir.",
    },
    notes={
        "file": "`> dosya echo metin` biçimi, `echo metin > dosya` yazımının satır sonuna eklediği fazladan boşluğu önler.",
    },
    range_print='''@echo off
for /l %%i in (@A@,1,@B@) do echo %%i''',
    range_sum='''@echo off
setlocal
set /a total=0
for /l %%i in (@A@,1,@B@) do set /a total+=%%i
echo %total%''',
    loop_print='''@echo off
setlocal disabledelayedexpansion
for /l %%i in (@A@,1,@B@) do call :check %%i
goto :eof

:check
set i=%1
set /a "ok=@COND@"
if %ok% neq 0 echo %i%
goto :eof''',
    loop_sum='''@echo off
setlocal disabledelayedexpansion
set /a total=0
for /l %%i in (@A@,1,@B@) do call :check %%i
echo %total%
goto :eof

:check
set i=%1
set /a "ok=@COND@"
if %ok% neq 0 set /a total+=i
goto :eof''',
    cond_mod="!(i %% @K@)",
    cond_notmod="!(!(i %% @K@))",
    cond_and="(@X@) & (@Y@)",
    syntax={
        "yorum": "rem tek satır yorum\n:: bu da yorum (blok içinde rem kullan)",
        "degisken": "set \"name=Ada\"\necho %name%\nset /a age=36",
        "sabit": "rem Sabit yoktur; adlandırma geleneğiyle belirtilir:\nset \"PI_X1000=3142\"",
        "fonksiyon": "call :greet Ada\ngoto :eof\n\n:greet\necho Merhaba, %~1\ngoto :eof",
        "kosul": "if %x% gtr 0 (\n    echo pozitif\n) else if %x% equ 0 (\n    echo sifir\n) else (\n    echo negatif\n)",
        "dongu_for": "for /l %%i in (1,1,5) do echo %%i\nfor %%f in (*.txt) do echo %%f",
        "dongu_while": "set n=3\n:loop\nif %n% leq 0 goto end\nset /a n-=1\ngoto loop\n:end",
        "liste": "for %%x in (elma armut kiraz) do echo %%x\nset \"arr[0]=elma\"",
        "sozluk": "set \"age[Ada]=36\"\nset \"age[Can]=28\"\necho %age[Ada]%",
        "metin": "set \"s=merhaba\"\nrem ilk 3 karakter:\necho %s:~0,3%\nrem a harflerini e yap:\necho %s:a=e%",
        "hata": "copy yok.txt hedef.txt >nul 2>&1 || echo kopyalanamadi\nif errorlevel 1 echo hata kodu: %errorlevel%",
        "import": "call ayarlar.bat\ncall \"%~dp0yardimci.bat\" arg1",
        "giris": "set /p \"name=Adin: \"\necho Merhaba, %name%",
    },
    extras={
        "cli_args": '''@echo off
rem %1, %2 ... konumsal argümanlar; %* hepsi; %~dp0 betiğin klasörü.
if "%~1"=="" (
    echo Kullanim: %~nx0 ad
    exit /b 1
)
echo Merhaba, %~1
echo Tum argumanlar: %*''',
        "datetime": '''@echo off
echo Tarih: %date%
echo Saat: %time%
rem Biçim bölgesel ayarlara bağlıdır; ISO tarih için PowerShell kullan:
for /f %%d in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd"') do echo ISO: %%d''',
        "random": '''@echo off
setlocal
rem %random% 0..32767 arası bir sayı verir.
set /a dice=%random% %% 6 + 1
echo Zar: %dice%''',
        "input": '''@echo off
setlocal
set /p "name=Adin ne? "
echo Merhaba, %name%!''',
        "http_get": '''@echo off
rem Windows 10+ curl.exe ile gelir.
curl -s https://api.github.com/zen
echo.''',
        "regex": '''@echo off
rem findstr /r sınırlı düzenli ifade destekler.
echo 0532 111 22 33| findstr /r "^0[0-9][0-9][0-9] " >nul && echo Telefon numarasi
echo merhaba| findstr /r /i "^m.*a$" >nul && echo m ile baslayip a ile bitiyor''',
        "thread": '''@echo off
rem "start /b" komutu ayrı süreçte arka planda çalıştırır.
start "" /b cmd /c "timeout /t 1 >nul & echo arka plan isi bitti"
echo ana betik devam ediyor
timeout /t 2 >nul''',
    },
    keywords=(
        "if", "else", "for", "do", "in", "goto", "call", "exit", "set", "setlocal", "endlocal",
        "echo", "rem", "pause", "shift", "not", "exist", "defined", "errorlevel", "equ", "neq",
        "lss", "leq", "gtr", "geq", "cmdextversion", "enabledelayedexpansion",
        "disabledelayedexpansion",
    ),
    builtins=(
        "echo", "set", "cd", "dir", "copy", "xcopy", "robocopy", "del", "mkdir", "rmdir", "move",
        "ren", "type", "find", "findstr", "sort", "more", "start", "timeout", "choice", "where",
        "tasklist", "taskkill", "ping", "ipconfig", "curl", "title", "color", "cls", "pushd",
        "popd", "attrib", "assoc", "ftype", "path", "prompt", "ver", "vol", "date", "time",
    ),
    signatures=(
        "@echo off", "setlocal", "%%i", "goto :eof", "errorlevel", "enabledelayedexpansion",
        "%~dp0", "set /a", "set /p",
    ),
)
