"""Pascal (Free Pascal, objfpc kipi) dil paketi."""

from ._schema import LangPack

_HEAD = "program Main;\n\n{$mode objfpc}{$H+}\n"

PACK = LangPack(
    key="pascal",
    name="Pascal (Free Pascal)",
    aliases=("pascal", "free pascal", "freepascal", "object pascal"),
    weak_aliases=("delphi", "fpc"),
    fence="pascal",
    year=1970,
    creator="Niklaus Wirth (Free Pascal derleyicisi: Florian Klämpfl, 1993)",
    paradigm="yapısal, prosedürel; Object Pascal ile nesne yönelimli",
    typing="statik ve güçlü; isim eşdeğerliği, açık tip dönüşümleri",
    execution="yerel makine koduna derlenir (Free Pascal Compiler, fpc)",
    memory="nesneler elle (Create/Free); string ve dinamik diziler referans sayımıyla otomatik",
    used_for="programlama eğitimi, Lazarus ile masaüstü uygulamaları, Delphi kod tabanları, gömülü sistemler",
    tooling="fpc (derleyici), Lazarus (IDE + LCL arayüz kütüphanesi), fpcunit (test), fppkg (paketler)",
    ext=".pas",
    version="Free Pascal 3.2 ({$mode objfpc}{$H+})",
    card=(
        "Pascal, Niklaus Wirth'ün 1970'te iyi programlama alışkanlıklarını öğretmek için tasarladığı "
        "yapısal bir dildir; Turbo Pascal ve Delphi (Object Pascal) ile endüstride de yaygınlaştı. "
        "Tipleme statik ve güçlüdür: değişkenler `var` bölümünde tipleriyle bildirilir, atama `:=` ile "
        "yapılır. Free Pascal (fpc) açık kaynaklı, çok platformlu bir derleyicidir ve doğrudan makine "
        "kodu üretir. Nesneler `Create` ile oluşturulup `Free` ile elle serbest bırakılır; uzun "
        "string'ler (`{$H+}`) ve dinamik diziler ise referans sayımıyla otomatik yönetilir. "
        "Lazarus IDE'si ile Delphi benzeri masaüstü uygulamaları geliştirilebilir."
    ),
    pitfalls=(
        "Atama `:=`, karşılaştırma `=` işlecidir: `if x := 5 then` derlenmez.",
        "`and`/`or`, `=` ve `<`'den daha önceliklidir: `if a = 1 and b = 2` hata verir; `if (a = 1) and (b = 2)` yaz.",
        "Varsayılan FPC kipinde `Integer` 16 bittir; `{$mode objfpc}` veya `{$mode delphi}` ile 32 bit olur.",
        "`Create` ile oluşturulan nesne kendiliğinden silinmez; `try ... finally obj.Free; end;` kalıbını kullan.",
        "Pascal büyük/küçük harf duyarsızdır: `low` adlı değişken `Low()` fonksiyonunu gölgeler.",
    ),
    filename="main.pas",
    run_cmd="fpc main.pas && ./main",
    toolchain="Free Pascal 3.2+ (freepascal.org) veya Lazarus",
    comment="//",
    index_base=0,
    snippets={
        "hello": _HEAD + """
begin
  WriteLn('Merhaba, nexus!');
end.""",
        "fibonacci": _HEAD + """
var
  a, b, next, i: Integer;
begin
  a := 0;
  b := 1;
  for i := 1 to 10 do
  begin
    if i > 1 then
      Write(' ');
    Write(a);
    next := a + b;
    a := b;
    b := next;
  end;
  WriteLn;
end.""",
        "factorial": _HEAD + """
function Factorial(n: Integer): Int64;
var
  i: Integer;
begin
  Result := 1;
  for i := 2 to n do
    Result := Result * i;
end;

begin
  WriteLn('10! = ', Factorial(10));
end.""",
        "primes": _HEAD + """
function IsPrime(n: Integer): Boolean;
var
  d: Integer;
begin
  if n < 2 then
    Exit(False);
  d := 2;
  while d * d <= n do
  begin
    if n mod d = 0 then
      Exit(False);
    Inc(d);
  end;
  Result := True;
end;

var
  count, n: Integer;
begin
  count := 0;
  n := 2;
  while count < 10 do
  begin
    if IsPrime(n) then
    begin
      if count > 0 then
        Write(' ');
      Write(n);
      Inc(count);
    end;
    Inc(n);
  end;
  WriteLn;
end.""",
        "fizzbuzz": _HEAD + """
var
  i: Integer;
begin
  for i := 1 to 15 do
    if i mod 15 = 0 then
      WriteLn('FizzBuzz')
    else if i mod 3 = 0 then
      WriteLn('Fizz')
    else if i mod 5 = 0 then
      WriteLn('Buzz')
    else
      WriteLn(i);
end.""",
        "reverse": _HEAD + """
uses
  StrUtils;

begin
  WriteLn(ReverseString('nexus'));
end.""",
        "sort": _HEAD + """
var
  numbers: array[0..5] of Integer = (5, 3, 8, 1, 9, 2);
  i, j, key: Integer;
begin
  // Eklemeli sıralama
  for i := 1 to High(numbers) do
  begin
    key := numbers[i];
    j := i - 1;
    while (j >= 0) and (numbers[j] > key) do
    begin
      numbers[j + 1] := numbers[j];
      Dec(j);
    end;
    numbers[j + 1] := key;
  end;
  for i := 0 to High(numbers) do
  begin
    if i > 0 then
      Write(' ');
    Write(numbers[i]);
  end;
  WriteLn;
end.""",
        "wordcount": _HEAD + """
uses
  Classes, SysUtils;

var
  words, counts: TStringList;
  i: Integer;
begin
  words := TStringList.Create;
  counts := TStringList.Create;
  try
    words.Delimiter := ' ';
    words.StrictDelimiter := True;
    words.DelimitedText := 'elma armut elma kiraz armut elma';
    // "ad=sayı" satırları; sıralama sayım bittikten sonra yapılır.
    for i := 0 to words.Count - 1 do
      counts.Values[words[i]] := IntToStr(StrToIntDef(counts.Values[words[i]], 0) + 1);
    counts.Sort;
    for i := 0 to counts.Count - 1 do
      WriteLn(counts.Names[i], ': ', counts.ValueFromIndex[i]);
  finally
    words.Free;
    counts.Free;
  end;
end.""",
        "class": _HEAD + """
uses
  SysUtils;

type
  TPlayer = class
  private
    FName: string;
    FScore: Integer;
  public
    constructor Create(const AName: string; AScore: Integer);
    function Describe: string;
    property Name: string read FName;
    property Score: Integer read FScore;
  end;

constructor TPlayer.Create(const AName: string; AScore: Integer);
begin
  inherited Create;
  FName := AName;
  FScore := AScore;
end;

function TPlayer.Describe: string;
begin
  Result := Format('%s: %d puan', [FName, FScore]);
end;

var
  player: TPlayer;
begin
  player := TPlayer.Create('Ada', 36);
  try
    WriteLn(player.Describe);
  finally
    player.Free;
  end;
end.""",
        "file": _HEAD + """
var
  f: TextFile;
  content: string;
begin
  AssignFile(f, 'nexus_demo.txt');
  Rewrite(f);
  WriteLn(f, 'nexus');
  CloseFile(f);

  AssignFile(f, 'nexus_demo.txt');
  Reset(f);
  ReadLn(f, content);
  CloseFile(f);
  WriteLn(content);
end.""",
        "error": _HEAD + """
uses
  SysUtils;

var
  n: Integer;
begin
  try
    n := StrToInt('abc');
    WriteLn(n);
  except
    on E: EConvertError do
      WriteLn('Hata bulundu');
  end;
end.""",
        "gcd": _HEAD + """
function Gcd(a, b: Integer): Integer;
var
  t: Integer;
begin
  while b <> 0 do
  begin
    t := a mod b;
    a := b;
    b := t;
  end;
  Result := a;
end;

begin
  WriteLn('gcd(48, 18) = ', Gcd(48, 18));
end.""",
        "binsearch": _HEAD + """
function BinarySearch(const items: array of Integer; target: Integer): Integer;
var
  lo, hi, mid: Integer;
begin
  lo := 0;
  hi := High(items);
  while lo <= hi do
  begin
    mid := (lo + hi) div 2;
    if items[mid] = target then
      Exit(mid);
    if items[mid] < target then
      lo := mid + 1
    else
      hi := mid - 1;
  end;
  Result := -1;
end;

const
  Numbers: array[0..5] of Integer = (1, 3, 5, 7, 9, 11);

begin
  WriteLn('Bulundu: indeks ', BinarySearch(Numbers, 7));
end.""",
        "palindrome": _HEAD + """
uses
  StrUtils;

var
  candidate: string;
begin
  candidate := 'kayak';
  if candidate = ReverseString(candidate) then
    WriteLn(candidate, ' bir palindrom')
  else
    WriteLn(candidate, ' bir palindrom degil');
end.""",
    },
    range_print=_HEAD + """
var
  i: Integer;
begin
  for i := @A@ to @B@ do
    WriteLn(i);
end.""",
    range_sum=_HEAD + """
var
  i: Integer;
  total: Int64;
begin
  total := 0;
  for i := @A@ to @B@ do
    total := total + i;
  WriteLn(total);
end.""",
    loop_print=_HEAD + """
var
  i: Integer;
begin
  for i := @A@ to @B@ do
    if @COND@ then
      WriteLn(i);
end.""",
    loop_sum=_HEAD + """
var
  i: Integer;
  total: Int64;
begin
  total := 0;
  for i := @A@ to @B@ do
    if @COND@ then
      total := total + i;
  WriteLn(total);
end.""",
    cond_mod="(i mod @K@ = 0)",
    cond_notmod="(i mod @K@ <> 0)",
    cond_and="(@X@ and @Y@)",
    syntax={
        "yorum": "// tek satır\n{ süslü parantezli yorum }\n(* eski usul yorum *)",
        "degisken": "var\n  name: string;\n  age: Integer;\nbegin\n  name := 'Ada';\n  age := 36;",
        "sabit": "const\n  Pi2 = 6.28318;\n  Greeting = 'Merhaba';",
        "fonksiyon": "function Add(a, b: Integer): Integer;\nbegin\n  Result := a + b;\nend;",
        "kosul": "if x > 0 then\n  WriteLn('pozitif')\nelse if x = 0 then\n  WriteLn('sıfır')\nelse\n  WriteLn('negatif');",
        "dongu_for": "for i := 1 to 5 do\n  WriteLn(i);\nfor i := 5 downto 1 do\n  WriteLn(i);",
        "dongu_while": "while n > 0 do\n  Dec(n);\nrepeat\n  Inc(n);\nuntil n >= 3;",
        "liste": "var\n  items: array of Integer;\nbegin\n  SetLength(items, 3);\n  items[0] := 10;",
        "sozluk": "uses Generics.Collections;\nvar ages: specialize TDictionary<string, Integer>;\nbegin\n  ages := specialize TDictionary<string, Integer>.Create;\n  ages.Add('Ada', 36);",
        "metin": "s := 'Merhaba';\nWriteLn(Length(s), ' ', UpperCase(s), ' ', Copy(s, 1, 3));\nWriteLn(Format('%s: %d', [s, 5]));",
        "sinif": "type\n  TPoint = class\n    X, Y: Integer;\n    constructor Create(AX, AY: Integer);\n  end;",
        "hata": "try\n  n := StrToInt(s);\nexcept\n  on E: EConvertError do\n    WriteLn('Hata: ', E.Message);\nend;",
        "import": "uses\n  SysUtils, Classes, StrUtils;",
        "giris": "Write('Adın: ');\nReadLn(name);\nWriteLn('Merhaba, ', name);",
        "lambda": "{$modeswitch nestedprocvars}\n// FPC 3.2'de anonim fonksiyon yok; prosedür tipleri kullanılır:\ntype TIntFunc = function(x: Integer): Integer;",
    },
    extras={
        "cli_args": _HEAD + """
var
  i: Integer;
begin
  WriteLn('Program: ', ParamStr(0));
  for i := 1 to ParamCount do
    WriteLn(i, '. arguman: ', ParamStr(i));
end.""",
        "datetime": _HEAD + """
uses
  SysUtils, DateUtils;

begin
  WriteLn(FormatDateTime('yyyy-mm-dd hh:nn', Now));
  WriteLn('100 gun sonra: ', FormatDateTime('dd.mm.yyyy', IncDay(Now, 100)));
end.""",
        "random": _HEAD + """
begin
  Randomize;
  WriteLn('Zar: ', Random(6) + 1);
end.""",
        "input": _HEAD + """
var
  name: string;
begin
  Write('Adin ne? ');
  ReadLn(name);
  WriteLn('Merhaba, ', name, '!');
end.""",
        "json": _HEAD + """
uses
  fpjson, jsonparser;

var
  data: TJSONData;
begin
  data := GetJSON('{"name": "Ada", "scores": [90, 85]}');
  try
    WriteLn(data.FindPath('name').AsString);
    WriteLn(data.FormatJSON);
  finally
    data.Free;
  end;
end.""",
        "http_get": _HEAD + """
uses
  fphttpclient, opensslsockets;

begin
  // HTTPS için opensslsockets birimi ve sistemde OpenSSL gerekir.
  WriteLn(TFPHTTPClient.SimpleGet('https://example.com'));
end.""",
        "regex": _HEAD + """
uses
  RegExpr;

var
  re: TRegExpr;
begin
  re := TRegExpr.Create('\\d{4} \\d{3} \\d{2} \\d{2}');
  try
    if re.Exec('Tel: 0532 111 22 33') then
      WriteLn('Bulunan: ', re.Match[0]);
  finally
    re.Free;
  end;
end.""",
        "thread": _HEAD + """
uses
  {$ifdef unix}cthreads,{$endif}
  Classes, SysUtils;

type
  TWorker = class(TThread)
  protected
    procedure Execute; override;
  end;

procedure TWorker.Execute;
begin
  Sleep(200);
  WriteLn('is parcacigi bitti');
end;

var
  worker: TWorker;
begin
  worker := TWorker.Create(False);
  worker.WaitFor;
  worker.Free;
  WriteLn('ana program bitti');
end.""",
    },
    keywords=(
        "and", "array", "as", "asm", "begin", "case", "class", "const", "constructor",
        "destructor", "div", "do", "downto", "else", "end", "except", "exports", "file",
        "finalization", "finally", "for", "function", "goto", "if", "implementation", "in",
        "inherited", "initialization", "inline", "interface", "is", "label", "library", "mod",
        "nil", "not", "object", "of", "on", "operator", "or", "out", "packed", "procedure",
        "program", "property", "raise", "record", "repeat", "resourcestring", "set", "shl",
        "shr", "string", "then", "threadvar", "to", "try", "type", "unit", "until", "uses",
        "var", "while", "with", "xor",
    ),
    builtins=(
        "WriteLn", "Write", "ReadLn", "Read", "Length", "SetLength", "Copy", "Pos", "Delete",
        "Insert", "IntToStr", "StrToInt", "StrToIntDef", "FloatToStr", "Format", "UpperCase",
        "LowerCase", "Trim", "Inc", "Dec", "Ord", "Chr", "High", "Low", "Abs", "Sqr", "Sqrt",
        "Round", "Trunc", "Random", "Randomize", "Exit", "Halt", "Assigned", "FreeAndNil",
        "AssignFile", "Reset", "Rewrite", "Append", "CloseFile", "Eof", "Now", "FormatDateTime",
        "ParamStr", "ParamCount", "Sleep", "TStringList", "TList", "TObject", "Exception",
        "EConvertError", "ReverseString", "Integer", "Int64", "Boolean", "Real", "Double",
        "Char", "SysUtils", "Classes", "StrUtils",
    ),
    signatures=(
        "end.", "WriteLn(", ":= ", "{$mode objfpc}", "begin\n", "procedure ", "program ",
        "then\n",
    ),
)
