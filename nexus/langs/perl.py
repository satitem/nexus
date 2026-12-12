"""Perl dil paketi — Perl 5.10+ (strict + warnings) üzerinde çalışan örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="perl",
    name="Perl",
    aliases=("perl",),
    weak_aliases=("pl",),
    fence="perl",
    year=1987,
    creator="Larry Wall",
    paradigm="çok paradigmalı: prosedürel, nesne yönelimli (paket + `bless`), fonksiyonel öğeler (closure, `map`, `grep`)",
    typing="dinamik ve zayıf: skaler değer bağlama göre sayıya ya da metne sessizce dönüşür; kap türü sigil ile belirtilir (`$` skaler, `@` dizi, `%` hash)",
    execution="yorumlanır: perl kaynak kodu önce iç işlem ağacına (op tree) derler, sonra bu ağacı çalıştırır",
    memory="otomatik: referans sayımı; döngüsel referanslar `Scalar::Util::weaken` ile kırılmazsa sızar",
    used_for="metin işleme ve rapor çıkarma, log ayrıştırma, sistem yönetimi ve betikleme, biyoinformatik, ağ araçları, eski CGI/web uygulamaları",
    tooling="CPAN + cpanm (paket), perldoc (belgeler), prove + Test::More (test), Perl::Tidy (biçim), Perl::Critic (statik analiz), perlbrew / plenv (sürüm yönetimi)",
    ext=".pl",
    version="Perl 5.10+",
    card=(
        "Perl, Larry Wall'un 1987'de yayımladığı, metin işleme ve sistem betiklerinde öne çıkan "
        "yorumlanan bir dildir; düzenli ifadeler doğrudan sözdizimine gömülüdür (`=~`, `s///`, `tr///`). "
        "Değişkenler sigil ile ayrılır: `$` skaler, `@` dizi, `%` hash; aynı ifade skaler ya da liste "
        "bağlamında farklı sonuç verebilir. Tip sistemi dinamik ve zayıftır: bir skaler sayı da metin de "
        "tutabilir ve gerektiğinde sessizce dönüşür, bu yüzden her programın başına `use strict;` ve "
        "`use warnings;` yazılır. Bellek referans sayımıyla yönetilir; döngüsel referanslar "
        "`Scalar::Util::weaken` ile kırılmazsa sızar. Nesne yönelimi paketler ve `bless` ile kurulur "
        "(Moo/Moose CPAN'dan gelir, 5.38'den beri deneysel `class` özelliği de vardır); eşzamanlılık için "
        "`fork`, her iş parçacığına verinin kopyasını veren ithreads ya da CPAN'daki olay döngüleri "
        "(AnyEvent, IO::Async, Mojolicious) kullanılır. En büyük gücü 1995'ten beri büyüyen CPAN modül "
        "arşividir; Perl 6 ise 2019'da Raku adını alarak ayrı bir dil olmuştur."
    ),
    pitfalls=(
        "`reverse` liste bağlamında listeyi çevirir: `print reverse 'nexus'` yine `nexus` yazar; metni çevirmek için `scalar reverse $text` kullan.",
        "`sort` varsayılan olarak metin sırası kullanır: `sort 10, 9, 100` sonucu `10 100 9` olur; sayısal sıra için `sort { $a <=> $b } @list` yaz.",
        "Sayılar `==`, `<`, `<=>` ile, metinler `eq`, `lt`, `cmp` ile karşılaştırılır: `'10' == '10.0'` doğru, `'10' eq '10.0'` yanlıştır.",
        "`'abc' + 1` hata vermez, yalnızca uyarı basıp `1` döndürür; girdiyi `/\\A[+-]?\\d+\\z/` gibi bir regex ile doğrula ve gerekirse `die` et.",
        "`my ($x) = @_;` ilk argümanı alır, `my $x = @_;` ise skaler bağlamda argüman sayısını atar; ayrıca `$a` ve `$b` `sort` için ayrılmıştır, `my $a` tanımlama.",
    ),
    filename="main.pl",
    run_cmd="perl main.pl",
    toolchain="Perl 5 (perl.org; Windows'ta Strawberry Perl)",
    comment="#",
    index_base=0,
    snippets={
        "hello": r'''use strict;
use warnings;
use feature 'say';

say 'Merhaba, nexus!';''',
        "fibonacci": r'''use strict;
use warnings;
use feature 'say';

sub fibonacci {
    # İlk n Fibonacci sayısını liste olarak döndürür.
    my ($n) = @_;
    my @seq;
    my ($prev, $curr) = (0, 1);
    for (1 .. $n) {
        push @seq, $prev;
        ($prev, $curr) = ($curr, $prev + $curr);
    }
    return @seq;
}

say join ' ', fibonacci(10);''',
        "factorial": r'''use strict;
use warnings;
use feature 'say';

sub factorial {
    my ($n) = @_;
    my $result = 1;
    $result *= $_ for 2 .. $n;
    return $result;
}

say '10! = ', factorial(10);''',
        "primes": r'''use strict;
use warnings;
use feature 'say';

sub is_prime {
    my ($n) = @_;
    return 0 if $n < 2;
    for my $d (2 .. int sqrt $n) {
        return 0 if $n % $d == 0;
    }
    return 1;
}

say join ' ', grep { is_prime($_) } 2 .. 30;''',
        "fizzbuzz": r'''use strict;
use warnings;
use feature 'say';

for my $i (1 .. 15) {
    if ($i % 15 == 0) {
        say 'FizzBuzz';
    }
    elsif ($i % 3 == 0) {
        say 'Fizz';
    }
    elsif ($i % 5 == 0) {
        say 'Buzz';
    }
    else {
        say $i;
    }
}''',
        "reverse": r'''use strict;
use warnings;
use feature 'say';

my $text = 'nexus';
say scalar reverse $text;''',
        "sort": r'''use strict;
use warnings;
use feature 'say';

my @numbers = (5, 3, 8, 1, 9, 2);
my @sorted  = sort { $a <=> $b } @numbers;
say join ' ', @sorted;''',
        "wordcount": r'''use strict;
use warnings;
use feature 'say';

my $text = 'elma armut elma kiraz armut elma';
my %counts;
$counts{$_}++ for split ' ', $text;

for my $word (sort keys %counts) {
    say "$word: $counts{$word}";
}''',
        "class": r'''use strict;
use warnings;
use feature 'say';

package Player;

sub new {
    my ($class, %args) = @_;
    my $self = {
        name  => $args{name},
        score => $args{score},
    };
    return bless $self, $class;
}

sub describe {
    my ($self) = @_;
    return "$self->{name}: $self->{score} puan";
}

package main;

my $player = Player->new(name => 'Ada', score => 36);
say $player->describe;''',
        "file": r'''use strict;
use warnings;
use feature 'say';

my $path = 'nexus_demo.txt';

open(my $out, '>:encoding(UTF-8)', $path) or die "Cannot write $path: $!";
print {$out} "nexus\n";
close $out;

open(my $in, '<:encoding(UTF-8)', $path) or die "Cannot read $path: $!";
while (my $line = <$in>) {
    chomp $line;
    say $line;
}
close $in;''',
        "error": r'''use strict;
use warnings;
use feature 'say';

sub parse_int {
    my ($text) = @_;
    die "Gecersiz tam sayi: $text\n" unless $text =~ /\A[+-]?\d+\z/;
    return 0 + $text;
}

eval {
    my $number = parse_int('abc');
    say $number;
    1;
} or do {
    say 'Hata bulundu';
};''',
        "gcd": r'''use strict;
use warnings;
use feature 'say';

sub gcd {
    my ($x, $y) = @_;
    ($x, $y) = ($y, $x % $y) while $y;
    return $x;
}

say 'gcd(48, 18) = ', gcd(48, 18);''',
        "binsearch": r'''use strict;
use warnings;
use feature 'say';

sub binary_search {
    my ($items, $target) = @_;
    my ($low, $high) = (0, $#{$items});
    while ($low <= $high) {
        my $mid = int(($low + $high) / 2);
        if ($items->[$mid] == $target) {
            return $mid;
        }
        elsif ($items->[$mid] < $target) {
            $low = $mid + 1;
        }
        else {
            $high = $mid - 1;
        }
    }
    return -1;
}

my $index = binary_search([1, 3, 5, 7, 9, 11], 7);
if ($index >= 0) {
    say "Bulundu: indeks $index";
}
else {
    say 'Bulunamadi';
}''',
        "palindrome": r'''use strict;
use warnings;
use feature 'say';

sub is_palindrome {
    my ($text) = @_;
    return $text eq scalar reverse $text;
}

my $word = 'kayak';
if (is_palindrome($word)) {
    say "$word bir palindrom";
}
else {
    say "$word palindrom degil";
}''',
    },
    notes={
        "reverse": "`reverse` metni yalnızca skaler bağlamda çevirir; `scalar` bu bağlamı zorlar.",
        "sort": "`sort` varsayılan olarak metin sırası kullanır; sayılar için `{ $a <=> $b }` bloğu gerekir.",
        "error": "Perl'de `'abc' + 0` hata fırlatmaz; girdiyi doğrulayıp `die` ile hata üretmek, `eval` ile yakalamak gerekir.",
    },
    range_print=r'''use strict;
use warnings;
use feature 'say';

for my $i (@A@ .. @B@) {
    say $i;
}''',
    range_sum=r'''use strict;
use warnings;
use feature 'say';
use List::Util qw(sum);

my $total = sum(@A@ .. @B@) // 0;
say $total;''',
    loop_print=r'''use strict;
use warnings;
use feature 'say';

for my $i (@A@ .. @B@) {
    say $i if @COND@;
}''',
    loop_sum=r'''use strict;
use warnings;
use feature 'say';

my $total = 0;
for my $i (@A@ .. @B@) {
    $total += $i if @COND@;
}
say $total;''',
    cond_mod="$i % @K@ == 0",
    cond_notmod="$i % @K@ != 0",
    cond_and="@X@ && @Y@",
    syntax={
        "yorum": r'''# tek satırlık yorum
=pod
Çok satırlı açıklama (POD belgesi).
=cut''',
        "degisken": r'''my $name  = 'Ada';          # skaler: tek değer
my @items = (1, 2, 3);      # dizi
my %ages  = (Ada => 36);    # hash (sözlük)''',
        "sabit": r'''use constant MAX_SIZE => 100;
use constant { PI => 3.14159, E => 2.71828 };
print MAX_SIZE * 2, "\n";''',
        "fonksiyon": r'''sub add {
    my ($x, $y) = @_;        # argümanlar @_ dizisinde gelir
    return $x + ($y // 0);
}
print add(2, 3), "\n";''',
        "kosul": r'''if    ($x > 0)  { print "pozitif\n" }
elsif ($x == 0) { print "sifir\n" }
else            { print "negatif\n" }
print "tek\n" unless $x % 2 == 0;   # unless ve sonek koşul''',
        "dongu_for": r'''for my $i (0 .. 4) {
    print "$i\n";
}
for my $item (@items) { print "$item\n" }
for (my $i = 0; $i < 5; $i++) { print "$i\n" }   # C tarzı''',
        "dongu_while": r'''while ($n > 0) {
    $n--;
}
until ($n >= 10) { $n++ }''',
        "liste": r'''my @items = (1, 2, 3);
push @items, 4;
my $first   = $items[0];
my $count   = scalar @items;
my @squares = map { $_ * $_ } @items;''',
        "sozluk": r'''my %ages = (Ada => 36);
$ages{Linus} = 54;
print $ages{Ada} // 0, "\n";
for my $name (sort keys %ages) {
    print "$name $ages{$name}\n";
}''',
        "metin": r'''my $name = 'nexus';
print "Merhaba, $name!\n";               # çift tırnak değişkeni yerleştirir
print uc($name), ' ', length($name), "\n";
(my $copy = $name) =~ s/x/ks/g;
my $line = sprintf '%s: %d', $name, 35;''',
        "sinif": r'''package Point;
sub new {
    my ($class, %args) = @_;
    return bless { x => $args{x}, y => $args{y} }, $class;
}
sub x { my ($self) = @_; return $self->{x} }''',
        "hata": r'''eval {
    die "Gecersiz deger\n" unless $text =~ /\A\d+\z/;
    1;
} or do {
    print "Hata: $@";
};''',
        "import": r'''use List::Util qw(sum max first);
use File::Spec;
use POSIX qw(floor ceil);''',
        "giris": r'''$| = 1;                      # istemi hemen göster
print 'Adin: ';
chomp(my $name = <STDIN>);''',
        "lambda": r'''my $square = sub { my ($x) = @_; return $x * $x };
print $square->(4), "\n";
my @doubled = map { $_ * 2 } (1, 2, 3);''',
    },
    extras={
        "http_get": r'''use strict;
use warnings;
use HTTP::Tiny;

# HTTPS için IO::Socket::SSL ve Net::SSLeay modülleri de kurulu olmalı.
my $response = HTTP::Tiny->new(timeout => 10)->get('https://example.com');
die "Istek basarisiz: $response->{status} $response->{reason}\n"
    unless $response->{success};

print $response->{status}, ' ', length($response->{content}), "\n";''',
        "json": r'''use strict;
use warnings;
use JSON::PP;

my $json = JSON::PP->new->utf8->pretty->canonical;
my $text = $json->encode({ name => 'nexus', langs => 35 });
print $text;

my $parsed = $json->decode($text);
print $parsed->{langs}, "\n";''',
        "web_server": r'''use strict;
use warnings;
use IO::Socket::INET;

my $server = IO::Socket::INET->new(
    LocalAddr => '127.0.0.1',
    LocalPort => 8080,
    Listen    => 5,
    ReuseAddr => 1,
) or die "Sunucu acilamadi: $!\n";

while (my $client = $server->accept) {
    while (my $line = <$client>) {
        last if $line =~ /^\r?\n\z/;     # istek başlıklarının sonu
    }
    my $body = 'Merhaba, nexus!';
    print {$client} "HTTP/1.1 200 OK\r\n",
        "Content-Type: text/plain; charset=utf-8\r\n",
        'Content-Length: ', length($body), "\r\n",
        "Connection: close\r\n\r\n", $body;
    close $client;
}''',
        "db": r'''use strict;
use warnings;
use DBI;

# CPAN modülleri gerekir: cpanm DBI DBD::SQLite
my $dbh = DBI->connect('dbi:SQLite:dbname=:memory:', '', '',
    { RaiseError => 1, AutoCommit => 1 });
$dbh->do('CREATE TABLE players (name TEXT, score INTEGER)');
$dbh->do('INSERT INTO players VALUES (?, ?)', undef, 'Ada', 36);

my $sth = $dbh->prepare('SELECT name, score FROM players');
$sth->execute;
while (my ($name, $score) = $sth->fetchrow_array) {
    print "$name $score\n";
}
$dbh->disconnect;''',
        "cli_args": r'''use strict;
use warnings;
use Getopt::Long;

my $usage = "Kullanim: $0 [--count N] isim\n";
my $count = 1;
GetOptions('count=i' => \$count) or die $usage;
my $name = shift @ARGV;
die $usage unless defined $name;

print "Merhaba, $name!\n" for 1 .. $count;''',
        "regex": r'''use strict;
use warnings;

my $text = 'Ada 36, Linus 54';
while ($text =~ /([A-Za-z]+) ([0-9]+)/g) {
    print "$1 $2\n";
}

(my $masked = $text) =~ s/\d/*/g;
print "$masked\n";''',
        "datetime": r'''use strict;
use warnings;
use Time::Piece;
use Time::Seconds qw(ONE_DAY);

my $now = localtime;                 # Time::Piece nesnesi
print $now->strftime('%d.%m.%Y %H:%M'), "\n";

my $next_week = $now + 7 * ONE_DAY;
print $next_week->ymd, "\n";''',
        "random": r'''use strict;
use warnings;

my $roll    = 1 + int rand 6;
my @choices = qw(tas kagit makas);
my $pick    = $choices[rand @choices];
print "$roll $pick\n";''',
        "unit_test": r'''use strict;
use warnings;
use Test::More;

sub add {
    my ($x, $y) = @_;
    return $x + $y;
}

is(add(2, 3), 5, 'add 2 + 3');
is(add(-1, 1), 0, 'add sifir');
done_testing();''',
        "input": r'''use strict;
use warnings;

$| = 1;                              # istemi hemen göster
print 'Adin: ';
my $name = <STDIN> // '';
chomp $name;
print "Merhaba, $name!\n";''',
        "thread": r'''use strict;
use warnings;
use threads;

# ithreads ile derlenmiş perl gerekir (perl -V çıktısında useithreads=define).
my @workers = map { threads->create(sub { my ($n) = @_; return $n * $n }, $_) } 0 .. 4;
my @results = map { $_->join } @workers;
print "@results\n";''',
        "game_loop": r'''use strict;
use warnings;
use Time::HiRes qw(time sleep);

my ($x, $speed) = (0.0, 40.0);
my $last = time;
for (1 .. 60) {
    my $now = time;
    my $dt  = $now - $last;
    $last = $now;
    $x += $speed * $dt;              # güncelle
    printf "x = %.2f\n", $x;         # çiz
    sleep 1 / 60;                    # kare hızını sabitle
}''',
        "3d": r'''use strict;
use warnings;

# Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
my @vertices;
for my $x (0, 1) {
    for my $y (0, 1) {
        push @vertices, [$x, $y, $_] for 0, 1;
    }
}
my @faces = ([1, 2, 4, 3], [5, 7, 8, 6], [1, 5, 6, 2],
             [3, 4, 8, 7], [1, 3, 7, 5], [2, 6, 8, 4]);

open(my $fh, '>', 'cube.obj') or die "cube.obj yazilamadi: $!";
print {$fh} "v @$_\n" for @vertices;
print {$fh} "f @$_\n" for @faces;
close $fh;

print "cube.obj kaydedildi\n";''',
    },
    keywords=(
        "my", "our", "local", "state", "sub", "package", "use", "no", "require", "return",
        "if", "elsif", "else", "unless", "while", "until", "for", "foreach", "do", "last",
        "next", "redo", "goto", "continue", "and", "or", "not", "xor", "eq", "ne", "lt", "gt",
        "le", "ge", "cmp", "qq", "qw", "qr", "tr", "BEGIN", "END", "INIT", "CHECK", "UNITCHECK",
        "AUTOLOAD", "DESTROY", "__PACKAGE__", "__FILE__", "__LINE__", "__SUB__", "__DATA__",
        "__END__", "try", "catch", "finally", "defer", "class",
    ),
    builtins=(
        "print", "say", "printf", "sprintf", "push", "pop", "shift", "unshift", "splice", "join",
        "split", "map", "grep", "sort", "reverse", "keys", "values", "each", "exists", "delete",
        "defined", "undef", "scalar", "wantarray", "length", "substr", "index", "rindex", "uc",
        "lc", "ucfirst", "lcfirst", "chomp", "chop", "chr", "ord", "abs", "int", "sqrt", "rand",
        "hex", "oct", "open", "close", "binmode", "readline", "eof", "opendir", "readdir",
        "mkdir", "unlink", "rename", "die", "warn", "eval", "bless", "ref", "time", "localtime",
        "gmtime", "sleep", "system", "exec", "exit", "fork", "waitpid", "STDIN", "STDOUT",
        "STDERR", "ARGV", "ENV", "strict", "warnings", "utf8", "constant", "Carp", "croak",
        "Dumper", "POSIX",
    ),
    signatures=(
        "use strict;", "use warnings;", "use feature", "my $", "my @", "my %", "@_", "qw(",
        "->{", "sub {", "foreach my ", "=~ s/",
    ),
)
