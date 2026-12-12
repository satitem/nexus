"""Bash dil paketi — Bash 4.3+ (Linux, macOS'ta Homebrew bash, Windows'ta Git Bash) örnekleri."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="bash",
    name="Bash",
    aliases=("bash", "shell script", "kabuk betigi", "bash script"),
    weak_aliases=("sh", "shell", "zsh"),
    fence="bash",
    year=1989,
    creator="Brian Fox (GNU Projesi); 1990'ların başından beri Chet Ramey geliştiriyor",
    paradigm="komut odaklı, prosedürel betik dili (Unix kabuğu)",
    typing="tipsiz: her değer metindir; `$(( ))` içinde tam sayı aritmetiği, indeksli ve ilişkisel diziler",
    execution="yorumlanır (komutlar okunup sırayla çalıştırılır; dış programlar ayrı süreç olarak başlatılır)",
    memory="otomatik: değişkenler kabuk süreciyle yaşar; alt kabuklar (`$(...)`, boru) kopya üzerinde çalışır",
    used_for="sistem yönetimi, otomasyon, kurulum ve dağıtım betikleri, CI/CD adımları, komut satırı araçlarını birleştirme",
    tooling="ShellCheck (statik analiz), shfmt (biçim), bats-core (test), `bash -x` (iz sürme)",
    ext=".sh",
    version="Bash 4.3+",
    card=(
        "Bash (Bourne Again SHell), Brian Fox'un GNU Projesi için yazdığı ve 1989'da yayımlanan, "
        "POSIX sh ile büyük ölçüde uyumlu bir komut yorumlayıcısı ve betik dilidir. "
        "Değişkenler tipsizdir: her değer bir metindir; tam sayı aritmetiği `$(( ))` içinde yapılır, "
        "kayan noktalı sayı desteği yoktur, indeksli dizilerin yanında Bash 4'ten beri ilişkisel "
        "diziler (`declare -A`) de vardır. Fonksiyonlar değer değil çıkış kodu döndürür (0 = başarı); "
        "sonuç genellikle stdout'a yazılıp `$(...)` ile yakalanır. Eşzamanlılık süreç tabanlıdır: "
        "komutlar `&` ile arka plana atılır, `wait` ile beklenir, borular (`|`) süreçleri birbirine bağlar. "
        "Asıl gücü grep, sed, awk, sort, curl gibi araçları birleştirerek otomasyon, kurulum ve CI/CD "
        "işlerini kısa yoldan yapmasıdır. Çoğu Linux dağıtımında varsayılan kabuktur; macOS eski 3.2 "
        "sürümünü taşır (varsayılan kabuk artık zsh), Windows'ta Git Bash ve WSL ile gelir."
    ),
    pitfalls=(
        "Atamada `=` çevresine boşluk konmaz: `x = 5` x adlı komutu çalıştırmaya çalışır, doğrusu `x=5`.",
        "Tırnaksız değişken bölünür ve glob açılır: `rm $file` boşluklu adı iki dosyaya ayırır; "
        "her zaman `\"$file\"` ve `\"${dizi[@]}\"` yaz.",
        "`[[ $a == $b ]]` sağ tarafı desen olarak yorumlar; birebir karşılaştırma için "
        "`[[ $a == \"$b\" ]]`, sayılar için `((a == b))` ya da `-eq` kullan.",
        "Boruya bağlı döngü alt kabukta çalışır: `cmd | while read -r x; do n=$((n + 1)); done` "
        "sonrasında `n` değişmemiş olur; `done < <(cmd)` kullan.",
        "`set -e` altında `((count++))` sayaç 0 iken 1 çıkış kodu verip betiği durdurur; "
        "`count=$((count + 1))` yaz.",
    ),
    filename="main.sh",
    run_cmd="bash main.sh",
    toolchain="Bash 4.3+ (Linux; macOS'ta Homebrew bash; Windows'ta Git Bash veya WSL)",
    comment="#",
    index_base=0,
    snippets={
        "hello": r'''#!/usr/bin/env bash
echo 'Merhaba, nexus!\'''',
        "fibonacci": r'''#!/usr/bin/env bash

# İlk n Fibonacci sayısını tek satırda yazar.
fibonacci() {
    local n=$1 a=0 b=1 next i
    local -a seq=()
    for ((i = 0; i < n; i++)); do
        seq+=("$a")
        next=$((a + b))
        a=$b
        b=$next
    done
    echo "${seq[*]}"
}

fibonacci 10''',
        "factorial": r'''#!/usr/bin/env bash

factorial() {
    local n=$1 result=1 i
    for ((i = 2; i <= n; i++)); do
        result=$((result * i))
    done
    echo "$result"
}

echo "10! = $(factorial 10)"''',
        "primes": r'''#!/usr/bin/env bash

is_prime() {
    local n=$1 i
    ((n < 2)) && return 1
    for ((i = 2; i * i <= n; i++)); do
        ((n % i == 0)) && return 1
    done
    return 0
}

primes=()
for ((n = 2; n <= 30; n++)); do
    if is_prime "$n"; then
        primes+=("$n")
    fi
done
echo "${primes[*]}"''',
        "fizzbuzz": r'''#!/usr/bin/env bash

for ((i = 1; i <= 15; i++)); do
    if ((i % 15 == 0)); then
        echo "FizzBuzz"
    elif ((i % 3 == 0)); then
        echo "Fizz"
    elif ((i % 5 == 0)); then
        echo "Buzz"
    else
        echo "$i"
    fi
done''',
        "reverse": r'''#!/usr/bin/env bash

text="nexus"
reversed=""
for ((i = ${#text} - 1; i >= 0; i--)); do
    reversed+="${text:i:1}"
done
echo "$reversed"''',
        "sort": r'''#!/usr/bin/env bash

numbers=(5 3 8 1 9 2)
mapfile -t sorted < <(printf '%s\n' "${numbers[@]}" | sort -n)
echo "${sorted[*]}"''',
        "wordcount": r'''#!/usr/bin/env bash

text="elma armut elma kiraz armut elma"
read -ra words <<< "$text"

declare -A counts=()
for word in "${words[@]}"; do
    counts[$word]=$((${counts[$word]:-0} + 1))
done

while read -r word; do
    echo "$word: ${counts[$word]}"
done < <(printf '%s\n' "${!counts[@]}" | sort)''',
        "class": r'''#!/usr/bin/env bash
# Sınıf yoktur: nesne bir ilişkisel dizi, metotlar önekli fonksiyonlardır.

player_new() {
    local -n self=$1
    self=([name]="$2" [score]="$3")
}

player_describe() {
    local -n self=$1
    echo "${self[name]}: ${self[score]} puan"
}

declare -A player
player_new player "Ada" 36
player_describe player''',
        "file": r'''#!/usr/bin/env bash

echo "nexus" > nexus_demo.txt

content=$(< nexus_demo.txt)
echo "$content"''',
        "error": r'''#!/usr/bin/env bash
# İstisna yoktur; hata, sıfırdan farklı çıkış koduyla bildirilir.

to_int() {
    [[ $1 =~ ^-?[0-9]+$ ]] || return 1
    echo "$1"
}

if number=$(to_int "abc"); then
    echo "$number"
else
    echo "Hata bulundu"
fi''',
        "gcd": r'''#!/usr/bin/env bash

gcd() {
    local a=$1 b=$2 t
    while ((b != 0)); do
        t=$((a % b))
        a=$b
        b=$t
    done
    echo "$a"
}

echo "gcd(48, 18) = $(gcd 48 18)"''',
        "binsearch": r'''#!/usr/bin/env bash

binary_search() {
    local target=$1
    shift
    local -a items=("$@")
    local low=0 high=$((${#items[@]} - 1)) mid
    while ((low <= high)); do
        mid=$(((low + high) / 2))
        if ((items[mid] == target)); then
            echo "$mid"
            return 0
        elif ((items[mid] < target)); then
            low=$((mid + 1))
        else
            high=$((mid - 1))
        fi
    done
    return 1
}

numbers=(1 3 5 7 9 11)
if index=$(binary_search 7 "${numbers[@]}"); then
    echo "Bulundu: indeks $index"
else
    echo "Bulunamadi"
fi''',
        "palindrome": r'''#!/usr/bin/env bash

is_palindrome() {
    local text=$1 reversed="" i
    for ((i = ${#text} - 1; i >= 0; i--)); do
        reversed+="${text:i:1}"
    done
    [[ $text == "$reversed" ]]
}

word="kayak"
if is_palindrome "$word"; then
    echo "$word bir palindrom"
else
    echo "$word palindrom degil"
fi''',
    },
    notes={
        "reverse": "Dış komutla tek satırda da olur: `rev <<< \"nexus\"`.",
        "sort": "Bash'in yerleşik sıralaması yoktur; `sort -n` sayısal, düz `sort` sözlük sırasına göre dizer.",
        "class": "Nesne benzetimi `local -n` (nameref) ister; bu da Bash 4.3 ve sonrasında vardır.",
        "error": "Komutlar başarıyı çıkış koduyla bildirir (0 = başarı); `if komut; then` bunu doğrudan sınar.",
    },
    range_print=r'''#!/usr/bin/env bash

for ((i = @A@; i <= @B@; i++)); do
    echo "$i"
done''',
    range_sum=r'''#!/usr/bin/env bash

total=0
for ((i = @A@; i <= @B@; i++)); do
    total=$((total + i))
done
echo "$total"''',
    loop_print=r'''#!/usr/bin/env bash

for ((i = @A@; i <= @B@; i++)); do
    if ((@COND@)); then
        echo "$i"
    fi
done''',
    loop_sum=r'''#!/usr/bin/env bash

total=0
for ((i = @A@; i <= @B@; i++)); do
    if ((@COND@)); then
        total=$((total + i))
    fi
done
echo "$total"''',
    cond_mod="i % @K@ == 0",
    cond_notmod="i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''# tek satırlık yorum
: '
Çok satırlı yorum yerine kullanılan hile:
hiçbir şey yapmayan ":" komutuna tek tırnaklı metin verilir.
\'''',
        "degisken": r'''name="Ada"            # = çevresinde boşluk OLMAZ
age=36
echo "$name $age"     # değişkeni hep tırnak içinde kullan
local count=0         # yalnızca fonksiyon içinde
export APP_MODE="dev" # alt süreçlere aktarılır''',
        "sabit": r'''readonly MAX_SIZE=100
declare -r APP_NAME="nexus"   # aynı etki; yeniden atama hata verir''',
        "fonksiyon": r'''add() {
    local a=$1 b=${2:-0}      # parametreler $1, $2 ...; varsayılan değer
    echo $((a + b))           # sonuç stdout ile "döndürülür"
}
sum=$(add 2 3)
echo "$sum"''',
        "kosul": r'''if ((age >= 18)); then
    echo "yetiskin"
elif [[ $name == "Ada" ]]; then
    echo "merhaba Ada"
else
    echo "diger"
fi''',
        "dongu_for": r'''for i in {1..5}; do echo "$i"; done

for ((i = 0; i < 5; i++)); do echo "$i"; done

for item in "${items[@]}"; do
    echo "$item"
done''',
        "dongu_while": r'''n=5
while ((n > 0)); do
    n=$((n - 1))
done

while IFS= read -r line; do echo "$line"; done < notes.txt''',
        "liste": r'''items=(1 2 3)
items+=(4)
echo "${items[0]}"        # ilk eleman
echo "${#items[@]}"       # eleman sayısı
echo "${items[@]:1:2}"    # dilim: 2 3''',
        "sozluk": r'''declare -A ages=([Ada]=36)
ages[Linus]=54
echo "${ages[Ada]:-0}"
for name in "${!ages[@]}"; do
    echo "$name ${ages[$name]}"
done''',
        "metin": r'''name="nexus"
printf 'Merhaba, %s!\n' "$name"
echo "${#name}"           # uzunluk: 5
echo "${name^^}"          # büyük harf: NEXUS
echo "${name/x/ks}"       # değiştir: neksus
echo "${name:0:3}"        # alt dize: nex''',
        "sinif": r'''# Sınıf yoktur; ilişkisel dizi + önekli fonksiyonlar kullanılır.
declare -A point=([x]=3 [y]=4)
point_show() { local -n p=$1; echo "(${p[x]}, ${p[y]})"; }
point_show point''',
        "hata": r'''set -euo pipefail                         # hata olunca betiği durdur
trap 'echo "Hata: satir $LINENO" >&2' ERR
if ! cp kaynak.txt hedef.txt; then
    echo "kopyalanamadi" >&2
    exit 1
fi''',
        "import": r'''source ./lib.sh                       # ya da kısaca: . ./lib.sh
source "$(dirname "$0")/lib.sh"       # betiğin kendi klasöründen''',
        "giris": r'''read -rp "Adin: " name
echo "Merhaba, $name"''',
        "lambda": r'''# Anonim fonksiyon yoktur; fonksiyon adı değişkenle aktarılır.
square() { echo $(($1 * $1)); }
apply() { local fn=$1; shift; "$fn" "$@"; }
apply square 4''',
    },
    extras={
        "http_get": r'''#!/usr/bin/env bash
# curl çoğu sistemde hazır gelir (Windows 10+ dahil).
url="https://example.com"

status=$(curl -sS -o body.html -w '%{http_code}' --max-time 10 "$url") || {
    echo "istek basarisiz" >&2
    exit 1
}
echo "HTTP $status, $(wc -c < body.html) bayt"''',
        "json": r'''#!/usr/bin/env bash
# Bash JSON ayrıştırmaz; yaygın çözüm ayrı bir araç olan jq'dur.
json='{"name": "nexus", "langs": 35}'

echo "$json" | jq -r '.name'
langs=$(jq '.langs' <<< "$json")
echo "dil sayisi: $langs"

jq -n --arg name "Ada" --argjson score 36 '{name: $name, score: $score}' ''',
        "async": r'''#!/usr/bin/env bash

fetch() {
    sleep "$2"
    echo "$1 bitti"
}

fetch a 0.2 &
fetch b 0.1 &
wait          # tüm arka plan işlerini bekle
echo "hepsi tamam"''',
        "cli_args": r'''#!/usr/bin/env bash

count=1
while getopts "c:h" opt; do
    case $opt in
        c) count=$OPTARG ;;
        h) echo "Kullanim: $0 [-c sayi] isim"; exit 0 ;;
        *) exit 1 ;;
    esac
done
shift $((OPTIND - 1))
name=${1:?isim gerekli}

for ((i = 0; i < count; i++)); do
    echo "Merhaba, $name!"
done''',
        "regex": r'''#!/usr/bin/env bash

text="Ada 36, Linus 54"
re='([A-Za-z]+) ([0-9]+)'
while [[ $text =~ $re ]]; do
    echo "${BASH_REMATCH[1]} ${BASH_REMATCH[2]}"
    text=${text#*"${BASH_REMATCH[0]}"}
done''',
        "datetime": r'''#!/usr/bin/env bash

date '+%d.%m.%Y %H:%M'
printf '%(%Y-%m-%d)T\n' -1          # dış komut olmadan (Bash 4.2+)
date -d '+7 days' '+%Y-%m-%d'       # GNU date; macOS'ta: date -v+7d
echo "Unix zamani: $(date +%s)"''',
        "random": r'''#!/usr/bin/env bash

echo $((RANDOM % 6 + 1))            # zar: 1-6 ($RANDOM 0-32767 arası)
choices=(tas kagit makas)
echo "${choices[RANDOM % ${#choices[@]}]}"''',
        "unit_test": r'''#!/usr/bin/env bash
# Büyük projelerde bats-core kullanılır; burada küçük bir assert yeterli.

add() { echo $(($1 + $2)); }

assert_eq() {
    if [[ $1 == "$2" ]]; then
        echo "GECTI: $3"
    else
        echo "KALDI: $3 (beklenen $2, gelen $1)" >&2
        return 1
    fi
}

assert_eq "$(add 2 3)" 5 "add 2 3"
assert_eq "$(add -1 1)" 0 "add -1 1"''',
        "input": r'''#!/usr/bin/env bash

read -rp "Adin: " name
printf 'Merhaba, %s!\n' "$name"''',
        "thread": r'''#!/usr/bin/env bash
# Her sayı ayrı bir süreçte işlenir; aynı anda en fazla 4 süreç çalışır.
printf '%s\n' {1..8} | xargs -P 4 -n 1 bash -c 'echo "$1 -> $(($1 * $1))"' _

# Elle: arka plana at, PID'leri topla, tek tek bekle.
pids=()
for n in 1 2 3; do
    { sleep 0.1; echo "is $n bitti"; } &
    pids+=("$!")
done
for pid in "${pids[@]}"; do
    wait "$pid"
done''',
        "db": r'''#!/usr/bin/env bash
# sqlite3 komut satırı aracını kullanır.
db="nexus.db"

sqlite3 "$db" <<'SQL'
CREATE TABLE IF NOT EXISTS players (name TEXT, score INTEGER);
INSERT INTO players VALUES ('Ada', 36);
SQL

sqlite3 -separator ' ' "$db" "SELECT name, score FROM players;"''',
        "game_loop": r'''#!/usr/bin/env bash

width=30
x=0
for ((frame = 0; frame < 60; frame++)); do
    x=$(((x + 1) % width))                              # güncelle
    printf '\r%*s@%*s' "$x" '' $((width - x)) ''         # çiz
    sleep 0.05                                          # kare hızını sabitle
done
echo''',
        "3d": r'''#!/usr/bin/env bash
# Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
{
    for x in 0 1; do
        for y in 0 1; do
            for z in 0 1; do
                echo "v $x $y $z"
            done
        done
    done
    printf 'f %s\n' "1 2 4 3" "5 7 8 6" "1 5 6 2" "3 4 8 7" "1 3 7 5" "2 6 8 4"
} > cube.obj

echo "cube.obj kaydedildi"''',
    },
    keywords=(
        "if", "then", "else", "elif", "fi", "case", "esac", "for", "select", "while", "until",
        "do", "done", "in", "function", "time", "coproc",
    ),
    builtins=(
        "echo", "printf", "read", "local", "declare", "typeset", "export", "readonly", "source",
        "return", "exit", "shift", "set", "unset", "shopt", "trap", "eval", "exec", "cd", "pwd",
        "test", "let", "mapfile", "readarray", "getopts", "wait", "jobs", "kill", "alias", "type",
        "command", "builtin", "break", "continue", "true", "false", "pushd", "popd", "ulimit",
        "umask", "caller", "disown", "BASH_REMATCH", "BASH_SOURCE", "BASH_VERSION", "FUNCNAME",
        "PIPESTATUS", "LINENO", "RANDOM", "IFS", "OPTARG", "OPTIND", "HOME", "PATH",
        "grep", "sed", "awk", "cut", "sort", "uniq", "tr", "xargs", "find", "cat", "head", "tail",
        "wc", "curl", "date", "sleep", "mkdir", "chmod",
    ),
    signatures=(
        "#!/bin/bash", "#!/usr/bin/env bash", "#!/bin/sh", "; then", "; do", "esac",
        "[[ $", "$((", "\"$@\"", "declare -", "${#",
    ),
)
