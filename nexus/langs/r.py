"""R dil paketi — R 4.x (Rscript) üzerinde çalışan örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="r",
    name="R",
    aliases=("rlang", "r lang", "r dili", "rstats"),
    weak_aliases=("r",),
    fence="r",
    year=1993,
    creator="Ross Ihaka ve Robert Gentleman (Auckland Üniversitesi); bugün R Core Team",
    paradigm="çok paradigmalı: fonksiyonel, vektör odaklı, prosedürel; nesne yönelimli (S3, S4, Reference Class)",
    typing="dinamik; atomik vektörlerde örtük tip dönüşümü (coercion) yapar, eksik değer için yerleşik NA vardır",
    execution="yorumlanır (GNU R yorumlayıcısı); R 3.4'ten beri fonksiyonlar varsayılan olarak bayt koduna JIT ile derlenir",
    memory="otomatik: kuşaksal çöp toplayıcı; değerler değiştirilirken kopyalanır (copy-on-modify)",
    used_for="istatistik, veri analizi ve görselleştirme, biyoinformatik, akademik araştırma, raporlama (R Markdown, Quarto)",
    tooling="Rscript (komut satırı), CRAN + install.packages (paket), RStudio / Positron (IDE), renv (ortam), testthat (test), devtools + roxygen2 (paket geliştirme)",
    ext=".R",
    version="R 4.1+",
    card=(
        "R, istatistiksel hesaplama ve veri görselleştirme için geliştirilmiş, S dilinden türeyen "
        "açık kaynaklı (GPL) bir dildir; Ross Ihaka ve Robert Gentleman'ın Auckland Üniversitesi'nde "
        "başlattığı proje bugün R Core Team tarafından sürdürülür. Temel veri birimi vektördür: tek bir "
        "sayı bile uzunluğu 1 olan bir vektördür, işlemler öğe öğe (vektörel) uygulanır ve indeksler "
        "1'den başlar. Dinamik tiplidir; atomik vektörlerde örtük dönüşüm yapar (`c(1, \"a\")` metin "
        "vektörü olur) ve eksik değer için yerleşik `NA` kavramı vardır. Fonksiyonlar birinci sınıf "
        "değerlerdir, argümanlar tembel (lazy) değerlendirilir, değerler değiştirilirken kopyalanır "
        "(copy-on-modify) ve bellek çöp toplayıcıyla yönetilir. Yorumlayıcı tek iş parçacıklıdır; "
        "paralellik için R ile gelen `parallel` paketi ya da `future` gibi paketler kullanılır. Nesne "
        "yönelimi S3, S4 ve Reference Class sistemleriyle sağlanır. CRAN'daki 20.000'i aşkın paket, "
        "Bioconductor ve tidyverse / ggplot2 ekosistemi en büyük gücüdür."
    ),
    pitfalls=(
        "`print(x)` çıktının başına `[1]` ekler; düz çıktı için `cat(x, \"\\n\", sep = \"\")` ya da `writeLines()` kullan.",
        "`1:0` boş değil `c(1, 0)` üretir; `for (i in 1:length(x))` boş vektörde iki tur döner, bunun yerine `seq_along(x)` veya `seq_len(n)` kullan.",
        "`as.integer(\"abc\")` hata fırlatmaz, uyarıyla birlikte `NA` döndürür; `is.na()` ile denetleyip `stop()` çağır ya da `tryCatch` içinde `warning =` işleyicisi ekle.",
        "Büyük ondalık sayılar bilimsel gösterime geçer: `cat(100000)` çıktısı `1e+05` olur; `format(x, scientific = FALSE)` veya `sprintf(\"%.0f\", x)` kullan.",
        "Üst düzeyde `else` yeni satırda başlarsa sözdizimi hatası olur; `} else {` biçiminde kapanış süslü paranteziyle aynı satıra yaz.",
    ),
    filename="main.R",
    run_cmd="Rscript main.R",
    toolchain="R 4.x (r-project.org; Rscript ile)",
    comment="#",
    index_base=1,
    snippets={
        "hello": r'cat("Merhaba, nexus!\n")',
        "fibonacci": r'''fibonacci <- function(n) {
  # İlk n Fibonacci sayısını vektör olarak döndürür.
  result <- numeric(n)
  a <- 0
  b <- 1
  for (k in seq_len(n)) {
    result[k] <- a
    next_b <- a + b
    a <- b
    b <- next_b
  }
  result
}

cat(paste(fibonacci(10), collapse = " "), "\n", sep = "")''',
        "factorial": r'''fact <- function(n) {
  # R'da hazır factorial() de vardır; burada özyinelemeli yazıldı.
  if (n <= 1) {
    return(1)
  }
  n * fact(n - 1)
}

cat("10! = ", fact(10), "\n", sep = "")''',
        "primes": r'''is_prime <- function(n) {
  if (n < 2) {
    return(FALSE)
  }
  d <- 2
  while (d * d <= n) {
    if (n %% d == 0) {
      return(FALSE)
    }
    d <- d + 1
  }
  TRUE
}

primes <- Filter(is_prime, 2:30)
cat(paste(primes, collapse = " "), "\n", sep = "")''',
        "fizzbuzz": r'''for (i in 1:15) {
  if (i %% 15 == 0) {
    cat("FizzBuzz\n")
  } else if (i %% 3 == 0) {
    cat("Fizz\n")
  } else if (i %% 5 == 0) {
    cat("Buzz\n")
  } else {
    cat(i, "\n", sep = "")
  }
}''',
        "reverse": r'''text <- "nexus"
chars <- strsplit(text, "")[[1]]
reversed <- paste(rev(chars), collapse = "")
cat(reversed, "\n", sep = "")''',
        "sort": r'''numbers <- c(5, 3, 8, 1, 9, 2)
sorted <- sort(numbers)
cat(paste(sorted, collapse = " "), "\n", sep = "")''',
        "wordcount": r'''text <- "elma armut elma kiraz armut elma"
words <- strsplit(text, " ")[[1]]
counts <- table(words)  # adlar alfabetik sıralı gelir

for (word in names(counts)) {
  cat(word, ": ", counts[[word]], "\n", sep = "")
}''',
        "class": r'''# S3: sınıf, class özniteliği taşıyan bir listedir.
new_player <- function(name, score) {
  stopifnot(is.character(name), is.numeric(score))
  structure(list(name = name, score = score), class = "Player")
}

describe <- function(x, ...) UseMethod("describe")

describe.Player <- function(x, ...) {
  paste0(x$name, ": ", x$score, " puan")
}

player <- new_player("Ada", 36)
cat(describe(player), "\n", sep = "")''',
        "file": r'''path <- "nexus_demo.txt"
writeLines("nexus", path)  # dosyayı açar, yazar ve kapatır

content <- readLines(path)
writeLines(content)''',
        "error": r'''parse_int <- function(text) {
  # as.integer() geçersiz metinde hata değil, uyarı + NA verir.
  value <- suppressWarnings(as.integer(text))
  if (is.na(value)) {
    stop("gecersiz tam sayi: ", text)
  }
  value
}

result <- tryCatch(
  {
    number <- parse_int("abc")
    paste("Sayi:", number)
  },
  error = function(e) "Hata bulundu"
)
cat(result, "\n", sep = "")''',
        "gcd": r'''gcd <- function(a, b) {
  while (b != 0) {
    remainder <- a %% b
    a <- b
    b <- remainder
  }
  a
}

cat("gcd(48, 18) = ", gcd(48, 18), "\n", sep = "")''',
        "binsearch": r'''binary_search <- function(items, target) {
  low <- 1
  high <- length(items)
  while (low <= high) {
    mid <- (low + high) %/% 2
    if (items[mid] == target) {
      return(mid)
    }
    if (items[mid] < target) {
      low <- mid + 1
    } else {
      high <- mid - 1
    }
  }
  -1
}

index <- binary_search(c(1, 3, 5, 7, 9, 11), 7)
if (index > 0) {
  cat("Bulundu: indeks ", index, "\n", sep = "")
} else {
  cat("Bulunamadi\n")
}''',
        "palindrome": r'''is_palindrome <- function(text) {
  chars <- strsplit(text, "")[[1]]
  identical(chars, rev(chars))
}

word <- "kayak"
if (is_palindrome(word)) {
  cat(word, " bir palindrom\n", sep = "")
} else {
  cat(word, " palindrom degil\n", sep = "")
}''',
    },
    notes={
        "wordcount": "`table()` sayımları adlara göre alfabetik sıralı döndürür; `sort(table(x), decreasing = TRUE)` sıklığa göre sıralar.",
        "error": "`as.integer(\"abc\")` hata değil uyarı + `NA` ürettiği için değer `is.na()` ile denetlenip `stop()` ile hata fırlatıldı.",
        "binsearch": "R vektörleri 1'den başlar; bu yüzden 7'nin indeksi 4'tür.",
    },
    range_print=r'''for (i in @A@:@B@) {
  cat(i, "\n", sep = "")
}''',
    range_sum=r'''total <- sum(as.numeric(@A@:@B@))
cat(format(total, scientific = FALSE), "\n", sep = "")''',
    loop_print=r'''for (i in @A@:@B@) {
  if (@COND@) {
    cat(i, "\n", sep = "")
  }
}''',
    loop_sum=r'''total <- 0
for (i in @A@:@B@) {
  if (@COND@) {
    total <- total + i
  }
}
cat(format(total, scientific = FALSE), "\n", sep = "")''',
    cond_mod="i %% @K@ == 0",
    cond_notmod="i %% @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''# tek satırlık yorum
# R'da blok yorum yoktur; her satır # ile başlar
#' @param x  roxygen2 belge yorumu (#' ile)''',
        "degisken": r'''name <- "Ada"
age <- 36L       # L soneki: tam sayı (integer)
ratio <- 0.75    # sayılar varsayılan olarak double
age = 37         # = de çalışır, gelenek <- kullanmaktır''',
        "sabit": r'''MAX_SIZE <- 100                       # gelenek: BÜYÜK_HARF
lockBinding("MAX_SIZE", globalenv())  # yeniden atamayı engeller''',
        "fonksiyon": r'''add <- function(a, b = 0) {
  a + b  # son ifade otomatik döndürülür
}
add(2, b = 3)''',
        "kosul": r'''if (x > 0) {
  cat("pozitif\n")
} else {
  cat("pozitif degil\n")
}
signs <- ifelse(v >= 0, "+", "-")  # vektörel koşul''',
        "dongu_for": r'''for (i in 1:5) {
  cat(i, "\n")
}
for (k in seq_along(items)) {  # boş vektörde de güvenli
  cat(k, items[k], "\n")
}''',
        "dongu_while": r'''while (n > 0) {
  n <- n - 1
}
repeat {           # sonsuz döngü; break ile çıkılır
  if (done()) break
}''',
        "liste": r'''items <- c(1, 2, 3)             # atomik vektör (tek tip)
items <- c(items, 4)            # sona ekle
first <- items[1]               # indeksler 1'den başlar
squares <- items^2              # vektörel işlem: 1 4 9 16
mixed <- list("Ada", 36, TRUE)  # farklı tipler için list''',
        "sozluk": r'''ages <- c(Ada = 36, Linus = 54)   # adlandırılmış vektör
ages["Grace"] <- 85               # yeni anahtar ekler
cat(ages[["Ada"]], "\n")
for (name in names(ages)) cat(name, ages[[name]], "\n")
"Ada" %in% names(ages)            # anahtar var mı?''',
        "metin": r'''name <- "nexus"
cat(paste0("Merhaba, ", name, "!"), "\n")
cat(sprintf("%s: %d harf", name, nchar(name)), "\n")
cat(toupper(name), substr(name, 1, 3), gsub("x", "ks", name), "\n")''',
        "sinif": r'''setClass("Point", slots = c(x = "numeric", y = "numeric"))  # S4
p <- new("Point", x = 1, y = 2)
cat(p@x, p@y, "\n")
Counter <- setRefClass("Counter", fields = list(n = "numeric"),
  methods = list(inc = function() n <<- n + 1))  # R5: değiştirilebilir nesne''',
        "hata": r'''result <- tryCatch({
  stop("bir sorun oldu")
}, error = function(e) {
  cat("Hata:", conditionMessage(e), "\n")
  NA
}, finally = cat("bitti\n"))''',
        "import": r'''library(stats)                # paketi yükler ve arama yoluna ekler
x <- utils::head(letters, 3)  # eklemeden tek fonksiyon kullan
source("helpers.R")           # başka bir R dosyasını çalıştırır
install.packages("jsonlite")  # CRAN'dan bir kez kur''',
        "giris": r'''cat("Adin: ")
name <- readLines("stdin", n = 1)  # Rscript ile çalışırken
name <- readline("Adin: ")         # yalnızca etkileşimli oturumda''',
        "lambda": r'''square <- function(x) x * x
square2 <- \(x) x * x          # R 4.1+ kısa yazım
sapply(1:5, function(x) x^2)
Reduce(`+`, 1:5)               # 15''',
    },
    extras={
        "http_get": r'''# Temel R: url() bağlantısı (https için libcurl kullanır)
con <- url("https://example.com")
lines <- readLines(con, warn = FALSE)
close(con)

cat("Satir sayisi:", length(lines), "\n")
writeLines(head(lines, 5))''',
        "json": r'''library(jsonlite)  # CRAN paketi: install.packages("jsonlite")

info <- list(name = "nexus", langs = 35)
text <- toJSON(info, auto_unbox = TRUE, pretty = TRUE)
cat(text, "\n")

parsed <- fromJSON(text)
cat(parsed$langs, "\n")''',
        "async": r'''library(future)  # CRAN paketi: install.packages("future")
plan(multisession)  # işleri arka plandaki ayrı R süreçlerinde yürütür

f <- future({
  Sys.sleep(1)
  "a bitti"
})
cat("bekleniyor...\n")
cat(value(f), "\n")  # sonuç hazır olana kadar bekler''',
        "web_server": r'''library(httpuv)  # CRAN paketi: install.packages("httpuv")

app <- list(
  call = function(req) {
    list(
      status = 200L,
      headers = list("Content-Type" = "text/plain; charset=utf-8"),
      body = "Merhaba, nexus!"
    )
  }
)

runServer("127.0.0.1", 8080, app)  # Ctrl+C ile durdur''',
        "db": r'''library(DBI)  # CRAN paketleri: DBI + RSQLite

con <- dbConnect(RSQLite::SQLite(), ":memory:")
dbWriteTable(con, "players", data.frame(name = "Ada", score = 36L))
rows <- dbGetQuery(con, "SELECT name, score FROM players WHERE score > ?",
                   params = list(30L))
print(rows)
dbDisconnect(con)''',
        "cli_args": r'''args <- commandArgs(trailingOnly = TRUE)
if (length(args) == 0) {
  stop("Kullanim: Rscript main.R <isim> [tekrar]")
}

name <- args[1]
count <- if (length(args) >= 2) as.integer(args[2]) else 1L
for (k in seq_len(count)) {
  cat("Merhaba, ", name, "!\n", sep = "")
}''',
        "regex": r'''text <- "Ada 36, Linus 54"
pairs <- regmatches(text, gregexpr("[A-Za-z]+ [0-9]+", text))[[1]]
for (pair in pairs) {
  parts <- strsplit(pair, " ")[[1]]
  cat(parts[1], as.integer(parts[2]), "\n")
}

print(grepl("^A", c("Ada", "Linus")))  # TRUE FALSE
cat(gsub("[0-9]+", "#", text), "\n")    # Ada #, Linus #''',
        "datetime": r'''now <- Sys.time()
cat(format(now, "%d.%m.%Y %H:%M"), "\n")

today <- Sys.Date()
cat(format(today + 7), "\n")  # 7 gün sonrası (YYYY-AA-GG)
days <- as.numeric(difftime(as.Date("2030-01-01"), today, units = "days"))
cat("Kalan gun:", days, "\n")''',
        "random": r'''set.seed(42)                                # tekrarlanabilir sonuç için
cat(sample(1:6, 1), "\n")                   # zar
cat(sample(c("tas", "kagit", "makas"), 1), "\n")
cat(round(runif(3), 2), "\n")               # 0-1 arası üç sayı
cat(round(rnorm(1, mean = 0, sd = 1), 3), "\n")''',
        "unit_test": r'''library(testthat)  # CRAN paketi: install.packages("testthat")

add <- function(a, b) a + b

test_that("add iki sayiyi toplar", {
  expect_equal(add(2, 3), 5)
  expect_error(add("a", 1))
})''',
        "input": r'''cat("Adin: ")
name <- readLines("stdin", n = 1)  # Rscript altında standart girdi
cat("Merhaba, ", name, "!\n", sep = "")''',
        "thread": r'''library(parallel)  # R ile birlikte gelir

work <- function(n) n * n

cl <- makeCluster(2)  # süreç kümesi; Windows dahil her yerde çalışır
results <- parLapply(cl, 1:5, work)
stopCluster(cl)
cat(unlist(results), "\n")''',
        "gui": r'''library(tcltk)  # R ile birlikte gelir (Tcl/Tk gerekir)

win <- tktoplevel()
tkwm.title(win, "nexus")
label <- tklabel(win, text = "Merhaba, nexus!")
button <- tkbutton(win, text = "Kapat", command = function() tkdestroy(win))
tkpack(label, padx = 20, pady = 10)
tkpack(button, pady = 10)
tkwait.window(win)  # Rscript pencere kapanana kadar bekler''',
        "game_loop": r'''x <- 0
speed <- 40
last <- Sys.time()
for (frame in 1:60) {
  now <- Sys.time()
  dt <- as.numeric(difftime(now, last, units = "secs"))
  last <- now
  x <- x + speed * dt             # güncelle
  cat(sprintf("x = %.2f\n", x))   # çiz
  Sys.sleep(1 / 60)               # kare hızını sabitle
}''',
        "3d": r'''# Temel grafik paketiyle 3B yüzey çizip PNG olarak kaydeder.
x <- seq(-3, 3, length.out = 40)
y <- x
z <- outer(x, y, function(a, b) sin(sqrt(a^2 + b^2)))

png("yuzey.png", width = 800, height = 600)
persp(x, y, z, theta = 30, phi = 25, col = "lightblue", shade = 0.5, border = NA)
invisible(dev.off())
cat("yuzey.png kaydedildi\n")''',
    },
    keywords=(
        "if", "else", "repeat", "while", "function", "for", "in", "next", "break", "TRUE",
        "FALSE", "NULL", "Inf", "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_",
        "NA_complex_",
    ),
    builtins=(
        "cat", "print", "paste", "paste0", "sprintf", "format", "nchar", "substr",
        "strsplit", "gsub", "sub", "grepl", "regmatches", "toupper", "tolower", "rev",
        "sort", "order", "unique", "table", "length", "sum", "mean", "median", "sd", "max", "min",
        "round", "seq", "seq_len", "seq_along", "rep", "list", "vector", "numeric",
        "character", "logical", "integer", "matrix", "factor", "names", "unlist", "sapply",
        "lapply", "vapply", "apply", "Map", "Filter", "Reduce", "ifelse", "switch",
        "which", "identical", "tryCatch", "stop", "warning", "message", "stopifnot", "invisible",
        "library", "source", "readLines", "writeLines", "readline", "nrow", "ncol",
        "head", "tail", "rnorm", "runif", "sample", "summary", "plot", "structure",
        "UseMethod", "setClass", "setRefClass", "ggplot2", "dplyr",
    ),
    signatures=(
        "<- function(", " <- c(", "library(", "paste0(", "%in%", "sapply(", "lapply(",
        "data.frame(", "tryCatch(", "seq_len(", "%>%",
    ),
)
