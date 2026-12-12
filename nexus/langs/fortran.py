"""Fortran dil paketi — Fortran 2008 serbest biçim (gfortran) örnekleri; diziler 1'den başlar."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="fortran",
    name="Fortran",
    aliases=("fortran", "gfortran"),
    weak_aliases=(),
    fence="fortran",
    year=1957,
    creator="John Backus ve IBM ekibi",
    paradigm="prosedürel, dizi odaklı (array programming); Fortran 2003'ten beri nesne yönelimli, 2008'den beri coarray ile paralel",
    typing="statik ve güçlü; `implicit none` ile her değişken açıkça bildirilir, `kind` parametreleri duyarlılığı belirler",
    execution="makine koduna derlenir (gfortran, Intel ifx, LLVM Flang)",
    memory="çöp toplayıcı yok: `allocatable` nesneler kapsamdan çıkınca otomatik serbest bırakılır, `pointer` ile ayrılan bellek elle `deallocate` edilir",
    used_for="bilimsel ve mühendislik hesaplama, sayısal simülasyon, hava ve iklim modelleri, akışkanlar dinamiği, yüksek başarımlı hesaplama (HPC)",
    tooling="gfortran (GCC), Intel ifx, LLVM Flang; fpm (Fortran Package Manager), CMake, OpenMP / MPI, test-drive / pFUnit (test), fortls (dil sunucusu)",
    ext=".f90",
    version="Fortran 2008 (serbest biçim, gfortran)",
    card=(
        "Fortran (FORmula TRANslation), John Backus liderliğindeki IBM ekibinin 1957'de yayımladığı, "
        "bugün hâlâ kullanılan en eski yüksek seviyeli dillerden biridir; modern standartları Fortran 90/95, "
        "2003, 2008, 2018 ve 2023'tür. Statik ve güçlü tiplidir: `implicit none` ile her değişkenin "
        "bildirilmesi zorunlu kılınır, `int64` ve `real64` gibi `kind` parametreleri sayı duyarlılığını "
        "belirler. Diziler dilin merkezindedir: varsayılan olarak 1'den başlar, sütun öncelikli saklanır; "
        "dilimler, `a = b + 2*c` gibi tüm dizi ifadeleri ve `matmul`, `sum` gibi yerleşik fonksiyonlar "
        "doğrudan dilin parçasıdır. Çöp toplayıcı yoktur; `allocatable` nesneler kapsamdan çıkınca "
        "otomatik serbest bırakılır. Paralellik için dilin kendi coarray'leri ve `do concurrent` yapısının "
        "yanında OpenMP ve MPI yaygındır. Hava ve iklim modelleri, akışkanlar dinamiği ve kuantum kimyası "
        "gibi yüksek başarımlı hesaplamalarda hâlâ standarttır; BLAS/LAPACK, gfortran ve fpm ekosistemin "
        "temelidir."
    ),
    pitfalls=(
        "`implicit none` yazılmazsa örtük tipleme devrededir: `i`-`n` ile başlayan adlar `integer`, diğerleri `real` olur ve `totl = 0` gibi bir yazım hatası sessizce yeni değişken yaratır.",
        "Liste yönlendirmeli çıktının biçimi derleyiciye kalmıştır: `print *, 42` başa boşluk ekleyip sayıyı genişlikle doldurur; kesin çıktı için `write(*, \"(I0)\") 42` gibi açık biçim kullan.",
        "Bildirimde ilk değer vermek örtük `save` demektir: prosedür içindeki `integer :: count = 0` yalnızca ilk çağrıda sıfırdır, sonraki çağrılarda eski değerini korur; atamayı ayrı satırda yap.",
        "`.and.` ve `.or.` kısa devre garantisi vermez: `if (i > 0 .and. a(i) > 0)` ifadesinde `i = 0` iken `a(0)` yine okunabilir; koşulu iç içe `if` ya da `exit` ile böl.",
        "Ondalıklı sabitler varsayılan olarak tek duyarlıklıdır: `real(real64) :: x = 0.1` değişkene 0.1'in 32 bitlik yaklaşığını atar; `0.1_real64` yaz.",
    ),
    filename="main.f90",
    run_cmd="gfortran main.f90 -o main && ./main",
    toolchain="gfortran (GCC) ya da Intel ifx / LLVM Flang",
    comment="!",
    index_base=1,
    snippets={
        "hello": '''program hello
    implicit none

    write(*, "(A)") "Merhaba, nexus!"
end program hello''',
        "fibonacci": '''program fibonacci_demo
    implicit none
    integer :: numbers(10)

    call fibonacci(numbers)
    write(*, "(*(I0, :, 1X))") numbers

contains

    ! Diziyi baştan sona Fibonacci sayılarıyla doldurur.
    subroutine fibonacci(seq)
        integer, intent(out) :: seq(:)
        integer :: i, a, b, tmp

        a = 0
        b = 1
        do i = 1, size(seq)
            seq(i) = a
            tmp = a + b
            a = b
            b = tmp
        end do
    end subroutine fibonacci

end program fibonacci_demo''',
        "factorial": '''program factorial_demo
    use, intrinsic :: iso_fortran_env, only: int64
    implicit none

    write(*, "(A, I0)") "10! = ", factorial(10)

contains

    pure function factorial(n) result(res)
        integer, intent(in) :: n
        integer(int64) :: res
        integer :: i

        res = 1
        do i = 2, n
            res = res * i
        end do
    end function factorial

end program factorial_demo''',
        "primes": '''program primes
    implicit none
    integer, allocatable :: found(:)
    integer :: k

    found = [integer ::]
    do k = 2, 30
        if (is_prime(k)) found = [found, k]
    end do
    write(*, "(*(I0, :, 1X))") found

contains

    pure logical function is_prime(n)
        integer, intent(in) :: n
        integer :: d

        is_prime = .false.
        if (n < 2) return
        d = 2
        do while (d * d <= n)
            if (mod(n, d) == 0) return
            d = d + 1
        end do
        is_prime = .true.
    end function is_prime

end program primes''',
        "fizzbuzz": '''program fizzbuzz
    implicit none
    integer :: i

    do i = 1, 15
        if (mod(i, 15) == 0) then
            write(*, "(A)") "FizzBuzz"
        else if (mod(i, 3) == 0) then
            write(*, "(A)") "Fizz"
        else if (mod(i, 5) == 0) then
            write(*, "(A)") "Buzz"
        else
            write(*, "(I0)") i
        end if
    end do
end program fizzbuzz''',
        "reverse": '''program reverse_demo
    implicit none
    character(len=*), parameter :: text = "nexus"

    write(*, "(A)") reverse(text)

contains

    pure function reverse(s) result(r)
        character(len=*), intent(in) :: s
        character(len=len(s)) :: r
        integer :: i, n

        n = len(s)
        do i = 1, n
            r(i:i) = s(n - i + 1:n - i + 1)
        end do
    end function reverse

end program reverse_demo''',
        "sort": '''program sort_demo
    implicit none
    integer :: numbers(6) = [5, 3, 8, 1, 9, 2]

    call insertion_sort(numbers)
    write(*, "(*(I0, :, 1X))") numbers

contains

    subroutine insertion_sort(a)
        integer, intent(inout) :: a(:)
        integer :: i, j, key

        do i = 2, size(a)
            key = a(i)
            j = i - 1
            do while (j >= 1)
                if (a(j) <= key) exit
                a(j + 1) = a(j)
                j = j - 1
            end do
            a(j + 1) = key
        end do
    end subroutine insertion_sort

end program sort_demo''',
        "wordcount": '''program wordcount
    implicit none
    integer, parameter :: max_words = 16, max_len = 16
    character(len=*), parameter :: text = "elma armut elma kiraz armut elma"
    character(len=max_len) :: words(max_words)
    integer :: counts(max_words)
    integer :: n, first, gap, i

    n = 0
    first = 1
    do while (first <= len(text))
        gap = index(text(first:), " ")
        if (gap == 0) then
            call add_word(text(first:))
            exit
        end if
        if (gap > 1) call add_word(text(first:first + gap - 2))
        first = first + gap
    end do

    call sort_words()
    do i = 1, n
        write(*, "(A, A, I0)") trim(words(i)), ": ", counts(i)
    end do

contains

    subroutine add_word(word)
        character(len=*), intent(in) :: word
        integer :: k

        do k = 1, n
            if (words(k) == word) then
                counts(k) = counts(k) + 1
                return
            end if
        end do
        n = n + 1
        words(n) = word
        counts(n) = 1
    end subroutine add_word

    ! Ekleme sıralaması: kelimeler alfabetik sıraya girer, sayılar onlarla taşınır.
    subroutine sort_words()
        character(len=max_len) :: key_word
        integer :: k, m, key_count

        do k = 2, n
            key_word = words(k)
            key_count = counts(k)
            m = k - 1
            do while (m >= 1)
                if (words(m) <= key_word) exit
                words(m + 1) = words(m)
                counts(m + 1) = counts(m)
                m = m - 1
            end do
            words(m + 1) = key_word
            counts(m + 1) = key_count
        end do
    end subroutine sort_words

end program wordcount''',
        "class": '''module players
    implicit none

    type :: player
        character(len=20) :: name
        integer :: score
    contains
        procedure :: describe
    end type player

contains

    function describe(self) result(text)
        class(player), intent(in) :: self
        character(len=:), allocatable :: text
        character(len=12) :: digits

        write(digits, "(I0)") self%score
        text = trim(self%name) // ": " // trim(digits) // " puan"
    end function describe

end module players

program class_demo
    use players, only: player
    implicit none
    type(player) :: ada

    ada = player("Ada", 36)
    write(*, "(A)") ada%describe()
end program class_demo''',
        "file": '''program file_demo
    implicit none
    integer :: io
    character(len=100) :: line

    open(newunit=io, file="nexus_demo.txt", status="replace", action="write")
    write(io, "(A)") "nexus"
    close(io)

    open(newunit=io, file="nexus_demo.txt", status="old", action="read")
    read(io, "(A)") line
    close(io)

    write(*, "(A)") trim(line)
end program file_demo''',
        "error": '''program error_demo
    implicit none
    character(len=10) :: text
    integer :: number, ios

    text = "abc"
    ! İstisna yok: dönüşüm hatası iostat ile yakalanır.
    read(text, *, iostat=ios) number
    if (ios /= 0) then
        write(*, "(A)") "Hata bulundu"
    else
        write(*, "(I0)") number
    end if
end program error_demo''',
        "gcd": '''program gcd_demo
    implicit none

    write(*, "(A, I0)") "gcd(48, 18) = ", gcd(48, 18)

contains

    pure integer function gcd(a, b)
        integer, intent(in) :: a, b
        integer :: x, y, r

        x = a
        y = b
        do while (y /= 0)
            r = mod(x, y)
            x = y
            y = r
        end do
        gcd = x
    end function gcd

end program gcd_demo''',
        "binsearch": '''program binsearch_demo
    implicit none
    integer, parameter :: items(6) = [1, 3, 5, 7, 9, 11]
    integer :: pos

    pos = binary_search(items, 7)
    if (pos > 0) then
        write(*, "(A, I0)") "Bulundu: indeks ", pos
    else
        write(*, "(A)") "Bulunamadi"
    end if

contains

    ! Bulursa 1 tabanlı indeksi, bulamazsa 0 döndürür.
    pure integer function binary_search(a, wanted)
        integer, intent(in) :: a(:), wanted
        integer :: low, high, mid

        binary_search = 0
        low = 1
        high = size(a)
        do while (low <= high)
            mid = (low + high) / 2
            if (a(mid) == wanted) then
                binary_search = mid
                return
            else if (a(mid) < wanted) then
                low = mid + 1
            else
                high = mid - 1
            end if
        end do
    end function binary_search

end program binsearch_demo''',
        "palindrome": '''program palindrome_demo
    implicit none
    character(len=*), parameter :: word = "kayak"

    if (is_palindrome(word)) then
        write(*, "(A)") word // " bir palindrom"
    else
        write(*, "(A)") word // " palindrom degil"
    end if

contains

    pure logical function is_palindrome(s)
        character(len=*), intent(in) :: s
        integer :: i, n

        n = len(s)
        is_palindrome = .true.
        do i = 1, n / 2
            if (s(i:i) /= s(n - i + 1:n - i + 1)) then
                is_palindrome = .false.
                return
            end if
        end do
    end function is_palindrome

end program palindrome_demo''',
    },
    notes={
        "sort": "Standart kütüphanede sıralama yoktur; `.and.` kısa devre yapmadığı için iç döngüde `a(0)` okunmasın diye sınır denetimi `exit` ile ayrıldı.",
        "wordcount": "Yerleşik sözlük (map) yoktur; küçük veri için paralel diziler (`words`, `counts`) yeterlidir.",
        "class": "Tür bağlı prosedürler (type-bound procedures) modülde tanımlanır; modül aynı dosyada programdan önce gelmelidir.",
        "error": "Fortran'da istisna yoktur; dönüşüm ve G/Ç hataları `iostat=` (mesaj için `iomsg=`) ile yakalanır.",
        "binsearch": "Fortran dizileri 1'den başladığı için 7'nin indeksi 4'tür; bulunamazsa 0 döner.",
    },
    range_print='''program range_print
    implicit none
    integer :: i

    do i = @A@, @B@
        write(*, "(I0)") i
    end do
end program range_print''',
    range_sum='''program range_sum
    use, intrinsic :: iso_fortran_env, only: int64
    implicit none
    integer :: i
    integer(int64) :: total

    total = 0
    do i = @A@, @B@
        total = total + i
    end do
    write(*, "(I0)") total
end program range_sum''',
    loop_print='''program loop_print
    implicit none
    integer :: i

    do i = @A@, @B@
        if (@COND@) write(*, "(I0)") i
    end do
end program loop_print''',
    loop_sum='''program loop_sum
    use, intrinsic :: iso_fortran_env, only: int64
    implicit none
    integer :: i
    integer(int64) :: total

    total = 0
    do i = @A@, @B@
        if (@COND@) total = total + i
    end do
    write(*, "(I0)") total
end program loop_sum''',
    cond_mod="mod(i, @K@) == 0",
    cond_notmod="mod(i, @K@) /= 0",
    cond_and="@X@ .and. @Y@",
    syntax={
        "yorum": '''! tek satırlık yorum; Fortran'da blok yorum yoktur
x = 1  ! satır sonu yorumu''',
        "degisken": '''integer :: age
real(real64) :: ratio            ! use iso_fortran_env gerekir
character(len=20) :: name
logical :: ready
age = 36                         ! bildirimler her zaman önce gelir''',
        "sabit": '''integer, parameter :: max_size = 100
real(real64), parameter :: pi = 3.141592653589793_real64
character(len=*), parameter :: app = "nexus"''',
        "fonksiyon": '''pure function add(a, b) result(total)
    integer, intent(in) :: a, b
    integer :: total
    total = a + b
end function add
! çağrı: x = add(2, 3); değer döndürmeyen yordam: call greet("Ada")''',
        "kosul": '''if (x > 0) then
    write(*, "(A)") "pozitif"
else if (x < 0) then
    write(*, "(A)") "negatif"
end if
if (x == 0) write(*, "(A)") "sifir"   ! tek satırlık if''',
        "dongu_for": '''do i = 1, 5
    write(*, "(I0)") i
end do
do i = 10, 1, -2                  ! geriye doğru, ikişer adım
    write(*, "(I0)") i
end do''',
        "dongu_while": '''do while (n > 0)
    n = n - 1
end do
do                                ! sonsuz döngü; exit ile çık, cycle ile atla
    if (done) exit
end do''',
        "liste": '''integer :: fixed(5) = [1, 2, 3, 4, 5]
integer, allocatable :: items(:)
items = [10, 20, 30]              ! otomatik ayrılır
items = [items, 40]               ! sona ekleme
write(*, "(I0)") items(1)         ! ilk öğe: indeks 1
write(*, "(I0)") sum(items(2:3))  ! dilim: 20 + 30''',
        "sozluk": '''! Yerleşik sözlük yok: paralel diziler + findloc (F2008)
character(len=8) :: names(2) = [character(len=8) :: "Ada", "Linus"]
integer :: ages(2) = [36, 54]
integer :: k
k = findloc(names, "Linus", dim=1)          ! bulunamazsa 0
if (k > 0) write(*, "(I0)") ages(k)''',
        "metin": '''character(len=:), allocatable :: s
character(len=12) :: buf
s = "Merhaba, " // "nexus"                  ! birleştirme: //
write(buf, "(I0)") len(s)                    ! sayı -> metin (iç dosya)
write(*, "(A)") s(1:7) // " " // trim(buf)   ! alt dizgi + trim
write(*, "(I0)") index(s, "nexus")           ! konum (1 tabanlı), yoksa 0''',
        "sinif": '''type :: point
    real :: x = 0.0, y = 0.0
contains
    procedure :: norm                 ! norm(self) bir modül prosedürü olmalı
end type point
type(point) :: p = point(3.0, 4.0)    ! erişim: p%x, çağrı: p%norm()''',
        "hata": '''read(text, *, iostat=ios, iomsg=msg) number   ! istisna yok: durum kodu
if (ios /= 0) then
    write(*, "(A)") "Hata: " // trim(msg)
end if
allocate(big(n), stat=ios)                    ! bellek hatası da stat ile
if (ios /= 0) error stop "bellek yetmedi"''',
        "import": '''use, intrinsic :: iso_fortran_env, only: int64, real64
use, intrinsic :: iso_c_binding               ! C ile birlikte çalışma
use my_utils                                  ! aynı projedeki bir modül
use geometry, only: area, sq => square        ! seçerek / yeniden adlandırarak''',
        "giris": '''character(len=100) :: name
integer :: age
write(*, "(A)", advance="no") "Adin: "
read(*, "(A)") name
read(*, *) age                    ! liste yönlendirmeli okuma''',
        "lambda": '''write(*, "(F0.1)") apply(square, 4.0)   ! lambda yok: iç fonksiyon geçirilir
contains
    real function square(x)
        real, intent(in) :: x
        square = x * x
    end function square''',
    },
    extras={
        "cli_args": '''program cli_args
    implicit none
    integer :: i, n, length
    character(len=:), allocatable :: arg

    n = command_argument_count()
    if (n == 0) then
        write(*, "(A)") "Kullanim: ./main AD [AD ...]"
        stop
    end if
    do i = 1, n
        call get_command_argument(i, length=length)
        allocate(character(len=length) :: arg)
        call get_command_argument(i, arg)
        write(*, "(A)") "Merhaba, " // arg // "!"
        deallocate(arg)
    end do
end program cli_args''',
        "datetime": '''program datetime_demo
    use, intrinsic :: iso_fortran_env, only: int64
    implicit none
    integer :: v(8)
    integer(int64) :: t0, t1, rate

    call system_clock(t0, rate)
    ! v: yıl, ay, gün, UTC farkı (dk), saat, dakika, saniye, milisaniye
    call date_and_time(values=v)
    write(*, "(I2.2, '.', I2.2, '.', I0, 1X, I2.2, ':', I2.2)") v(3), v(2), v(1), v(5), v(6)
    call system_clock(t1)
    write(*, "(A, F0.6, A)") "Gecen sure: ", real(t1 - t0) / real(rate), " sn"
end program datetime_demo''',
        "random": '''program random_demo
    implicit none
    real :: r
    integer :: roll

    call random_seed()            ! tohumu işletim sisteminden al (gfortran 7+)
    call random_number(r)         ! 0 <= r < 1
    roll = 1 + int(6.0 * r)       ! 1..6 arası zar
    write(*, "(A, I0)") "Zar: ", roll
end program random_demo''',
        "input": '''program input_demo
    implicit none
    character(len=100) :: name

    write(*, "(A)", advance="no") "Adin: "
    read(*, "(A)") name
    write(*, "(A)") "Merhaba, " // trim(name) // "!"
end program input_demo''',
        "unit_test": '''! Standart test çatısı yok; büyük projelerde fpm + test-drive ya da pFUnit kullanılır.
module math_utils
    implicit none
contains
    pure integer function add(a, b)
        integer, intent(in) :: a, b
        add = a + b
    end function add
end module math_utils

program test_math
    use math_utils, only: add
    implicit none
    integer :: failures

    failures = 0
    call check(add(2, 3) == 5, "add(2, 3) == 5")
    call check(add(-1, 1) == 0, "add(-1, 1) == 0")
    if (failures > 0) error stop "Testler basarisiz"
    write(*, "(A)") "Tum testler gecti"

contains

    subroutine check(condition, label)
        logical, intent(in) :: condition
        character(len=*), intent(in) :: label

        if (.not. condition) then
            failures = failures + 1
            write(*, "(A)") "BASARISIZ: " // label
        end if
    end subroutine check

end program test_math''',
        "thread": '''! OpenMP ile paralel döngü. Derleme: gfortran -fopenmp main.f90 -o main
program parallel_sum
    !$ use omp_lib
    use, intrinsic :: iso_fortran_env, only: int64
    implicit none
    integer :: i
    integer(int64) :: total

    total = 0
    !$omp parallel do reduction(+:total)
    do i = 1, 1000000
        total = total + i
    end do
    !$omp end parallel do

    write(*, "(A, I0)") "Toplam: ", total
    !$ write(*, "(A, I0)") "Is parcacigi: ", omp_get_max_threads()
end program parallel_sum''',
        "async": '''! Fortran 2003 eşzamansız G/Ç: yazma sürerken program başka işe devam edebilir.
program async_io
    implicit none
    real, asynchronous :: values(100000)
    integer :: io, id

    call random_number(values)
    open(newunit=io, file="values.bin", access="stream", form="unformatted", &
         action="write", status="replace", asynchronous="yes")
    write(io, asynchronous="yes", id=id) values
    ! ... burada values'a dokunmadan başka hesaplar yapılabilir ...
    wait(io, id=id)
    close(io)
    write(*, "(A)") "values.bin yazildi"
end program async_io''',
        "json": '''! Standart kütüphanede JSON yok: yazmak için açık biçimli çıktı yeter,
! okumak için json-fortran gibi bir paket (fpm ile) kullanılır.
program json_demo
    implicit none
    character(len=*), parameter :: name = "nexus"
    integer, parameter :: langs = 35

    write(*, "(A)") "{"
    write(*, "(3A)") '  "name": "', name, '",'
    write(*, "(A, I0)") '  "langs": ', langs
    write(*, "(A)") "}"
end program json_demo''',
        "game_loop": '''! Sabit zaman adımlı (fixed timestep) döngü; gerçek zamanlı bekleme standartta yoktur.
program game_loop
    use, intrinsic :: iso_fortran_env, only: real64
    implicit none
    real(real64), parameter :: dt = 1.0_real64 / 60.0_real64
    real(real64) :: x, speed
    integer :: frame

    x = 0.0_real64
    speed = 40.0_real64
    do frame = 1, 60
        x = x + speed * dt                    ! güncelle
        write(*, "(A, F0.2)") "x = ", x       ! çiz
    end do
end program game_loop''',
        "3d": '''! Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
program cube_obj
    implicit none
    integer :: io, x, y, z, k
    integer, parameter :: faces(4, 6) = reshape([ &
        1, 2, 4, 3,  5, 7, 8, 6,  1, 5, 6, 2, &
        3, 4, 8, 7,  1, 3, 7, 5,  2, 6, 8, 4], [4, 6])

    open(newunit=io, file="cube.obj", status="replace", action="write")
    do x = 0, 1
        do y = 0, 1
            do z = 0, 1
                write(io, "(A, 3(1X, I0))") "v", x, y, z
            end do
        end do
    end do
    do k = 1, 6
        write(io, "(A, 4(1X, I0))") "f", faces(:, k)
    end do
    close(io)
    write(*, "(A)") "cube.obj kaydedildi"
end program cube_obj''',
    },
    keywords=(
        "program", "module", "submodule", "use", "only", "implicit", "none", "integer", "real",
        "complex", "character", "logical", "double", "precision", "kind", "len", "type", "class",
        "extends", "abstract", "contains", "function", "subroutine", "procedure", "interface",
        "generic", "operator", "assignment", "result", "recursive", "pure", "elemental", "impure",
        "intent", "in", "out", "inout", "parameter", "allocatable", "pointer", "target",
        "dimension", "save", "external", "intrinsic", "optional", "value", "volatile",
        "asynchronous", "protected", "public", "private", "deferred", "nopass", "pass", "final",
        "non_overridable", "contiguous", "codimension", "bind", "import", "enum", "enumerator",
        "if", "then", "else", "elseif", "end", "endif", "enddo", "do", "while", "concurrent",
        "select", "case", "default", "where", "elsewhere", "forall", "associate", "block",
        "critical", "sync", "all", "images", "exit", "cycle", "stop", "error", "return", "call",
        "allocate", "deallocate", "nullify", "open", "close", "read", "write", "print",
        "inquire", "rewind", "backspace", "flush", "wait", "format", "goto", "continue",
        "common", "equivalence", "data", "include", "entry",
    ),
    builtins=(
        "abs", "mod", "modulo", "sqrt", "exp", "log", "log10", "sin", "cos", "tan", "atan2",
        "min", "max", "sum", "product", "size", "shape", "lbound", "ubound", "reshape",
        "matmul", "dot_product", "transpose", "maxval", "minval", "maxloc", "minloc", "findloc",
        "count", "any", "pack", "merge", "allocated", "associated", "present", "len_trim",
        "trim", "adjustl", "adjustr", "index", "scan", "verify", "repeat", "achar", "iachar",
        "int", "nint", "dble", "cmplx", "floor", "ceiling", "huge", "tiny", "epsilon",
        "selected_int_kind", "selected_real_kind", "random_number", "random_seed",
        "date_and_time", "system_clock", "cpu_time", "get_command_argument",
        "command_argument_count", "get_environment_variable", "execute_command_line",
        "move_alloc", "iso_fortran_env", "iso_c_binding", "int32", "int64", "real32", "real64",
        "output_unit", "error_unit", "omp_lib",
    ),
    signatures=(
        "implicit none", "end program", "end subroutine", "end function", "end do", "end module",
        "intent(in)", "write(*,", "print *,", "integer ::", ".and.", "allocatable ::",
    ),
)
