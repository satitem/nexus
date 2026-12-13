"""Ek diller — donanım, gömülü sistem ve alt düzey: VHDL, Verilog, GLSL, Arduino, Processing, Pawn, MQL5,
MIPS assembly, ARM64 assembly, RISC-V assembly."""

from __future__ import annotations

from ._ek import ek, table


def _ind(s: str, n: int) -> str:
    pad = " " * n
    return "\n".join((pad + ln) if ln else "" for ln in s.split("\n"))


def _vhd(body: str, decls: str = "", arch: str = "") -> str:
    """VHDL benzetim (testbench) şablonu: tek bir process textio ile OUTPUT'a yazar, sonra durur."""
    out = "use std.textio.all;\n\nentity main is\nend entity;\n\narchitecture sim of main is\n"
    if arch:
        out += _ind(arch, 2) + "\n"
    out += "begin\n  process\n    variable l : line;\n"
    if decls:
        out += _ind(decls, 4) + "\n"
    return out + "  begin\n" + _ind(body, 4) + "\n    wait;\n  end process;\nend architecture;"


def _mips(text: str, data: str = "", funcs: str = "") -> str:
    """MARS/SPIM sistem çağrılarıyla çalışan MIPS programı; text satırları zaten girintili gelir."""
    out = ("        .data\n" + data + "\n") if data else ""
    out += "        .text\n        .globl main\nmain:\n" + text + "\n        li   $v0, 10\n        syscall"
    return out + ("\n\n" + funcs if funcs else "")


def _rv(text: str, data: str = "", funcs: str = "") -> str:
    """RARS ortam çağrılarıyla (ecall) çalışan RV32IM programı."""
    out = ("        .data\n" + data + "\n") if data else ""
    out += "        .text\n        .globl main\nmain:\n" + text + "\n        li   a7, 10\n        ecall"
    return out + ("\n\n" + funcs if funcs else "")


def _arm(text: str, data: str = "", funcs: str = "") -> str:
    """Linux AArch64 + libc (printf/puts); x19-x22 korunur, [x29, #48] boş bir yığın yuvasıdır."""
    out = ("        .data\n" + data + "\n") if data else ""
    out += ("        .text\n        .global main\nmain:\n        stp  x29, x30, [sp, #-64]!\n        mov  x29, sp\n"
            "        stp  x19, x20, [sp, #16]\n        stp  x21, x22, [sp, #32]\n" + text +
            "\n        mov  w0, #0\n        ldp  x21, x22, [sp, #32]\n        ldp  x19, x20, [sp, #16]\n"
            "        ldp  x29, x30, [sp], #64\n        ret")
    return out + ("\n\n" + funcs if funcs else "")


VHDL = ek(
    "vhdl", "VHDL", ("vhdl", "vhdl dili", "vhsic hardware description language", "vhdl 2008", "vhdl kodu"),
    year=1987, creator="ABD Savunma Bakanlığı (VHSIC programı), IEEE 1076",
    paradigm="donanım tanımlama dili: eşzamanlı (concurrent) süreçler, güçlü tipli, Ada'dan türetilmiş",
    typing="statik, çok güçlü",
    execution="benzetimde (GHDL, ModelSim) çalışır; sentezle FPGA/ASIC devresine dönüşür",
    memory="donanım: sinyaller yazmaç ve tellere dönüşür; benzetimde değişkenler",
    used_for="FPGA ve ASIC tasarımı, sayısal devreler, havacılık ve savunma elektroniği",
    tooling="GHDL, ModelSim/Questa, Vivado (Xilinx/AMD), Quartus (Intel), NVC",
    ext=".vhd", version="VHDL-2008 / 2019",
    card=("VHDL, sayısal devreleri metinle tanımlamak için kullanılan, Ada'dan türetilmiş, çok güçlü tipli bir "
          "donanım tanımlama dilidir. Bir tasarım `entity` (dış arayüz: portlar) ve `architecture` (iç yapı) "
          "çiftinden oluşur; `process` blokları eşzamanlı çalışır ve sinyallerdeki değişikliklere tepki verir. "
          "Aynı kod hem bilgisayarda benzetimle test edilir hem de sentez araçlarıyla FPGA'ya yüklenecek "
          "gerçek devreye dönüştürülür."),
    pitfalls=("Sinyal (`<=`) ve değişken (`:=`) farklıdır: sinyal ataması process sonunda/delta döngüsünde etkili olur.",
              "Sentezlenebilir kodda `wait for`, dosya işlemleri ve textio kullanılmaz; bunlar yalnızca benzetim içindir.",
              "Tip dönüşümleri açık olmalıdır: `std_logic_vector`, `unsigned` ve `integer` arasında ieee.numeric_std kullan.",
              "Dizge sabitleri belirsiz olabilir; textio'da `string'(\"...\")` ile niteleyerek yaz."),
    run_cmd="ghdl -a main.vhd && ghdl -e main && ghdl -r main", toolchain="GHDL", comment="--",
    snippets={
        "hello": _vhd('write(l, string\'("Merhaba, nexus!"));\nwriteline(output, l);'),
        "fibonacci": _vhd("for i in 1 to 10 loop\n  if i > 1 then\n    write(l, string'(\" \"));\n  end if;\n"
                          "  write(l, a);\n  t := a + b;\n  a := b;\n  b := t;\nend loop;\nwriteline(output, l);",
                          "variable a : integer := 0;\nvariable b : integer := 1;\nvariable t : integer;"),
        "factorial": _vhd("write(l, string'(\"10! = \") & integer'image(factorial(10)));\nwriteline(output, l);",
                          arch="function factorial(n : integer) return integer is\nbegin\n  if n <= 1 then\n"
                               "    return 1;\n  end if;\n  return n * factorial(n - 1);\nend function;"),
        "primes": _vhd("for n in 2 to 30 loop\n  if is_prime(n) then\n    if not first then\n"
                       "      write(l, string'(\" \"));\n    end if;\n    write(l, n);\n    first := false;\n"
                       "  end if;\nend loop;\nwriteline(output, l);",
                       "variable first : boolean := true;",
                       "function is_prime(n : integer) return boolean is\n  variable i : integer := 2;\nbegin\n"
                       "  if n < 2 then\n    return false;\n  end if;\n  while i * i <= n loop\n"
                       "    if n mod i = 0 then\n      return false;\n    end if;\n    i := i + 1;\n  end loop;\n"
                       "  return true;\nend function;"),
        "fizzbuzz": _vhd("for i in 1 to 15 loop\n  if i mod 15 = 0 then\n    write(l, string'(\"FizzBuzz\"));\n"
                         "  elsif i mod 3 = 0 then\n    write(l, string'(\"Fizz\"));\n  elsif i mod 5 = 0 then\n"
                         "    write(l, string'(\"Buzz\"));\n  else\n    write(l, i);\n  end if;\n"
                         "  writeline(output, l);\nend loop;"),
        "reverse": _vhd("for i in s'range loop\n  r(s'length - i + 1) := s(i);\nend loop;\nwrite(l, r);\n"
                        "writeline(output, l);",
                        "constant s : string := \"nexus\";\nvariable r : string(1 to s'length);"),
        "sort": _vhd("for i in 0 to 4 loop\n  for j in 0 to 4 - i loop\n    if a(j) > a(j + 1) then\n"
                     "      t := a(j);\n      a(j) := a(j + 1);\n      a(j + 1) := t;\n    end if;\n  end loop;\n"
                     "end loop;\nfor i in a'range loop\n  if i > 0 then\n    write(l, string'(\" \"));\n  end if;\n"
                     "  write(l, a(i));\nend loop;\nwriteline(output, l);",
                     "variable a : int_array(0 to 5) := (5, 3, 8, 1, 9, 2);\nvariable t : integer;",
                     "type int_array is array (natural range <>) of integer;"),
        "class": _vhd("write(l, describe(p));\nwriteline(output, l);",
                      "variable p : player_t := (name => \"Ada\", score => 36);",
                      "type player_t is record\n  name  : string(1 to 3);\n  score : integer;\nend record;\n\n"
                      "function describe(p : player_t) return string is\nbegin\n"
                      "  return p.name & \": \" & integer'image(p.score) & \" puan\";\nend function;"),
        "file": _vhd("file_open(f, \"nexus_demo.txt\", write_mode);\nwrite(l, string'(\"nexus\"));\n"
                     "writeline(f, l);\nfile_close(f);\nfile_open(f, \"nexus_demo.txt\", read_mode);\nreadline(f, l);\n"
                     "read(l, s);\nfile_close(f);\nwrite(l, s);\nwriteline(output, l);",
                     "file f : text;\nvariable s : string(1 to 5);"),
        "error": _vhd("for i in s'range loop\n  if s(i) < '0' or s(i) > '9' then\n    ok := false;\n  end if;\n"
                      "end loop;\nif not ok then\n  write(l, string'(\"Hata bulundu\"));\n  writeline(output, l);\n"
                      "end if;",
                      "constant s : string := \"abc\";\nvariable ok : boolean := true;"),
        "gcd": _vhd("write(l, string'(\"gcd(48, 18) = \") & integer'image(gcd(48, 18)));\nwriteline(output, l);",
                    arch="function gcd(x, y : integer) return integer is\n  variable a : integer := x;\n"
                         "  variable b : integer := y;\n  variable t : integer;\nbegin\n  while b /= 0 loop\n"
                         "    t := a mod b;\n    a := b;\n    b := t;\n  end loop;\n  return a;\nend function;"),
        "binsearch": _vhd("while low <= high and found = -1 loop\n  mid := (low + high) / 2;\n"
                          "  if items(mid) = 7 then\n    found := mid;\n  elsif items(mid) < 7 then\n"
                          "    low := mid + 1;\n  else\n    high := mid - 1;\n  end if;\nend loop;\n"
                          "write(l, string'(\"Bulundu: indeks \") & integer'image(found));\nwriteline(output, l);",
                          "constant items : int_array(0 to 5) := (1, 3, 5, 7, 9, 11);\nvariable low : integer := 0;\n"
                          "variable high : integer := 5;\nvariable mid : integer;\nvariable found : integer := -1;",
                          "type int_array is array (natural range <>) of integer;"),
        "palindrome": _vhd("for i in w'range loop\n  r(w'length - i + 1) := w(i);\nend loop;\nif w = r then\n"
                           "  write(l, w & \" bir palindrom\");\nelse\n  write(l, w & \" bir palindrom degil\");\n"
                           "end if;\nwriteline(output, l);",
                           "constant w : string := \"kayak\";\nvariable r : string(1 to w'length);"),
    },
    omits={"wordcount": "VHDL'de değişken uzunluklu dizge, bölme ve sözlük yapısı yoktur; metin işleme yalnızca "
                        "benzetimde ve sabit uzunluklu dizilerle çok sınırlı yapılabilir."},
    notes={"hello": "textio çıktısı yalnızca benzetimde vardır; gerçek devrede yazı yazmak için UART gibi bir çevre "
                    "birimi tasarlanır.",
           "error": "VHDL'de istisna yoktur; giriş elle denetlenir ya da `assert ... report ... severity error` kullanılır."},
    params=(
        _vhd("for i in @A@ to @B@ loop\n  write(l, i);\n  writeline(output, l);\nend loop;"),
        _vhd("for i in @A@ to @B@ loop\n  total := total + i;\nend loop;\nwrite(l, total);\nwriteline(output, l);",
             "variable total : integer := 0;"),
        _vhd("for i in @A@ to @B@ loop\n  if @COND@ then\n    write(l, i);\n    writeline(output, l);\n  end if;\n"
             "end loop;"),
        _vhd("for i in @A@ to @B@ loop\n  if @COND@ then\n    total := total + i;\n  end if;\nend loop;\n"
             "write(l, total);\nwriteline(output, l);", "variable total : integer := 0;"),
        "i mod @K@ = 0", "i mod @K@ /= 0", "@X@ and @Y@"),
    syntax={
        "yorum": "-- satır yorumu",
        "degisken": "signal counter : unsigned(7 downto 0) := (others => '0');\nvariable sum : integer := 0;",
        "sabit": "constant CLK_FREQ : integer := 50_000_000;",
        "fonksiyon": "function square(x : integer) return integer is\nbegin\n  return x * x;\nend function;",
        "kosul": "if rst = '1' then\n  q <= '0';\nelsif rising_edge(clk) then\n  q <= d;\nend if;",
        "dongu_for": "for i in 0 to 7 loop\n  y(i) <= x(7 - i);\nend loop;",
        "dongu_while": "while n > 0 loop\n  n := n - 1;\nend loop;",
        "liste": "type mem_t is array (0 to 255) of std_logic_vector(7 downto 0);\nsignal ram : mem_t;",
        "sinif": "entity counter is\n  port (clk : in std_logic; q : out unsigned(3 downto 0));\nend entity;",
        "hata": "assert count < 10 report \"sayac tasti\" severity error;",
        "import": "library ieee;\nuse ieee.std_logic_1164.all;\nuse ieee.numeric_std.all;",
    },
    keywords="entity architecture is begin end process signal variable port in out if then elsif else loop "
             "generic library",
    builtins="std_logic std_logic_vector unsigned signed rising_edge to_unsigned to_integer resize integer "
             "boolean write writeline",
    signatures=("entity ", "architecture ", "end process;", "std_logic", "rising_edge(", "<= "),
)

VERILOG = ek(
    "verilog", "Verilog", ("verilog", "verilog hdl", "verilog dili", "systemverilog", "system verilog",
                           "verilog kodu"),
    year=1984, creator="Phil Moorby ve Prabhu Goel (Gateway Design Automation), IEEE 1364",
    paradigm="donanım tanımlama dili: modüller, eşzamanlı always blokları; C'ye benzer söz dizimi",
    typing="zayıf (bit vektörleri), SystemVerilog'da daha güçlü tipler ve sınıflar",
    execution="benzetimde (Icarus Verilog, Verilator) çalışır; sentezle FPGA/ASIC devresine dönüşür",
    memory="donanım: reg/wire yazmaç ve tellere dönüşür",
    used_for="FPGA ve ASIC tasarımı, işlemci çekirdekleri, doğrulama (SystemVerilog UVM)",
    tooling="Icarus Verilog (iverilog), Verilator, Yosys, Vivado, Quartus, GTKWave",
    ext=".v", version="Verilog-2005 / SystemVerilog 2017",
    card=("Verilog, sayısal devreleri C'ye benzeyen bir söz dizimiyle tanımlayan donanım tanımlama dilidir ve "
          "VHDL'in yanında sektörün iki ana dilinden biridir. Tasarım `module` birimlerinden oluşur; `always "
          "@(posedge clk)` blokları saat kenarında çalışan yazmaçları, `assign` ifadeleri birleşimsel mantığı "
          "tanımlar. `$display` gibi sistem görevleri benzetimde test çıktısı üretir; SystemVerilog uzantısı "
          "sınıflar ve gelişmiş doğrulama özellikleri ekler."),
    pitfalls=("Sıralı mantıkta `<=` (bloklamayan), birleşimsel mantıkta `=` (bloklayan) atama kullan; karıştırmak yarış durumuna yol açar.",
              "`initial` blokları ve `$display` yalnızca benzetim içindir, sentezlenmez.",
              "Özyinelemeli fonksiyonlar `automatic` olarak bildirilmelidir.",
              "Bit genişliklerine dikkat: `reg [7:0]` 8 bittir, taşan bitler sessizce kesilir."),
    run_cmd="iverilog -o main main.v && vvp main", toolchain="Icarus Verilog", comment="//",
    snippets={
        "hello": r"""module main;
  initial begin
    $display("Merhaba, nexus!");
    $finish;
  end
endmodule""",
        "fibonacci": r"""module main;
  integer a, b, t, i;
  initial begin
    a = 0;
    b = 1;
    for (i = 0; i < 10; i = i + 1) begin
      if (i > 0) $write(" ");
      $write("%0d", a);
      t = a + b;
      a = b;
      b = t;
    end
    $display("");
    $finish;
  end
endmodule""",
        "factorial": r"""module main;
  function automatic integer factorial(input integer n);
    if (n <= 1) factorial = 1;
    else factorial = n * factorial(n - 1);
  endfunction

  initial begin
    $display("10! = %0d", factorial(10));
    $finish;
  end
endmodule""",
        "primes": r"""module main;
  integer n, i, count;
  reg prime;
  initial begin
    count = 0;
    for (n = 2; n <= 30; n = n + 1) begin
      prime = 1;
      for (i = 2; i * i <= n; i = i + 1)
        if (n % i == 0) prime = 0;
      if (prime) begin
        if (count > 0) $write(" ");
        $write("%0d", n);
        count = count + 1;
      end
    end
    $display("");
    $finish;
  end
endmodule""",
        "fizzbuzz": r"""module main;
  integer i;
  initial begin
    for (i = 1; i <= 15; i = i + 1) begin
      if (i % 15 == 0) $display("FizzBuzz");
      else if (i % 3 == 0) $display("Fizz");
      else if (i % 5 == 0) $display("Buzz");
      else $display("%0d", i);
    end
    $finish;
  end
endmodule""",
        "reverse": r"""module main;
  reg [8*5-1:0] s;
  integer i;
  initial begin
    s = "nexus";
    for (i = 0; i < 5; i = i + 1)
      $write("%c", s[8*i +: 8]);
    $display("");
    $finish;
  end
endmodule""",
        "sort": r"""module main;
  integer a [0:5];
  integer i, j, t;
  initial begin
    a[0] = 5; a[1] = 3; a[2] = 8; a[3] = 1; a[4] = 9; a[5] = 2;
    for (i = 0; i < 5; i = i + 1)
      for (j = 0; j < 5 - i; j = j + 1)
        if (a[j] > a[j + 1]) begin
          t = a[j];
          a[j] = a[j + 1];
          a[j + 1] = t;
        end
    for (i = 0; i < 6; i = i + 1) begin
      if (i > 0) $write(" ");
      $write("%0d", a[i]);
    end
    $display("");
    $finish;
  end
endmodule""",
        "class": r"""// Verilog'da sınıf yoktur; yapı birimi parametreli modüldür (SystemVerilog class ekler).
module player #(parameter NAME = "Ada", parameter SCORE = 36) ();
  initial $display("%0s: %0d puan", NAME, SCORE);
endmodule

module main;
  player #(.NAME("Ada"), .SCORE(36)) ada ();
endmodule""",
        "file": r"""module main;
  integer f, r;
  reg [8*5-1:0] line;
  initial begin
    f = $fopen("nexus_demo.txt", "w");
    $fdisplay(f, "nexus");
    $fclose(f);
    f = $fopen("nexus_demo.txt", "r");
    r = $fscanf(f, "%s", line);
    $fclose(f);
    $display("%s", line);
    $finish;
  end
endmodule""",
        "error": r"""module main;
  reg [8*3-1:0] s;
  integer i, ok;
  initial begin
    s = "abc";
    ok = 1;
    for (i = 0; i < 3; i = i + 1)
      if (s[8*i +: 8] < "0" || s[8*i +: 8] > "9") ok = 0;
    if (!ok) $display("Hata bulundu");
    $finish;
  end
endmodule""",
        "gcd": r"""module main;
  function automatic integer gcd(input integer a, input integer b);
    if (b == 0) gcd = a;
    else gcd = gcd(b, a % b);
  endfunction

  initial begin
    $display("gcd(48, 18) = %0d", gcd(48, 18));
    $finish;
  end
endmodule""",
        "binsearch": r"""module main;
  integer items [0:5];
  integer low, high, mid, found;
  initial begin
    items[0] = 1; items[1] = 3; items[2] = 5; items[3] = 7; items[4] = 9; items[5] = 11;
    low = 0; high = 5; found = -1;
    while (low <= high && found == -1) begin
      mid = (low + high) / 2;
      if (items[mid] == 7) found = mid;
      else if (items[mid] < 7) low = mid + 1;
      else high = mid - 1;
    end
    $display("Bulundu: indeks %0d", found);
    $finish;
  end
endmodule""",
        "palindrome": r"""module main;
  reg [8*5-1:0] w;
  integer i, ok;
  initial begin
    w = "kayak";
    ok = 1;
    for (i = 0; i < 5; i = i + 1)
      if (w[8*i +: 8] != w[8*(4-i) +: 8]) ok = 0;
    if (ok) $display("%s bir palindrom", w);
    else $display("%s bir palindrom degil", w);
    $finish;
  end
endmodule""",
    },
    omits={"wordcount": "Verilog'da değişken uzunluklu dizge ve sözlük yoktur; SystemVerilog'un string ve "
                        "associative array türleri gerekir."},
    notes={"reverse": "Verilog dizgeyi ilk karakter en anlamlı baytta olacak biçimde saklar; düşük bayttan okumak "
                      "metni ters çevirir.",
           "hello": "$display benzetim çıktısıdır; sentezlenen devrede karşılığı yoktur."},
    params=(
        "module main;\n  integer i;\n  initial begin\n    for (i = @A@; i <= @B@; i = i + 1)\n"
        "      $display(\"%0d\", i);\n    $finish;\n  end\nendmodule",
        "module main;\n  integer i, total;\n  initial begin\n    total = 0;\n    for (i = @A@; i <= @B@; i = i + 1)\n"
        "      total = total + i;\n    $display(\"%0d\", total);\n    $finish;\n  end\nendmodule",
        "module main;\n  integer i;\n  initial begin\n    for (i = @A@; i <= @B@; i = i + 1)\n"
        "      if (@COND@) $display(\"%0d\", i);\n    $finish;\n  end\nendmodule",
        "module main;\n  integer i, total;\n  initial begin\n    total = 0;\n    for (i = @A@; i <= @B@; i = i + 1)\n"
        "      if (@COND@) total = total + i;\n    $display(\"%0d\", total);\n    $finish;\n  end\nendmodule",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "reg [7:0] counter;\nwire carry;",
        "sabit": "localparam WIDTH = 8;\nparameter CLK_HZ = 50_000_000;",
        "fonksiyon": "function [7:0] square(input [3:0] x);\n  square = x * x;\nendfunction",
        "kosul": "always @(posedge clk) begin\n  if (rst) q <= 0;\n  else q <= d;\nend",
        "dongu_for": "for (i = 0; i < 8; i = i + 1)\n  y[i] = x[7 - i];",
        "dongu_while": "while (n > 0) n = n - 1;",
        "liste": "reg [7:0] mem [0:255];",
        "sinif": "module counter(input clk, output reg [3:0] q);\n  always @(posedge clk) q <= q + 1;\nendmodule",
        "import": "`include \"defs.vh\"",
        "hata": "if (count > 10) $error(\"sayac tasti\");",
    },
    keywords="module endmodule input output inout wire reg always initial begin end assign if else for posedge "
             "negedge",
    builtins="$display $write $finish $monitor $time $fopen $fclose $fdisplay $readmemh $random $clog2 $signed",
    signatures=("module ", "endmodule", "$display(", "always @(", "initial begin", "$finish;"),
)

GLSL = ek(
    "glsl", "GLSL", ("glsl", "opengl shading language", "glsl shader", "opengl shader", "fragment shader",
                     "vertex shader", "glsl dili"), ("shader",),
    year=2004, creator="OpenGL ARB / Khronos Group",
    paradigm="GPU gölgelendirici (shader) dili; C benzeri, paralel veri işleme",
    typing="statik, güçlü; vektör/matris tipleri (vec3, mat4)",
    execution="GPU sürücüsü tarafından derlenir, her köşe/piksel için paralel çalışır",
    memory="özyineleme ve dinamik bellek yok; uniform, in/out değişkenleri, dokular",
    used_for="3B grafik, oyun efektleri, görüntü işleme, Shadertoy demoları, WebGL",
    tooling="glslangValidator, Shadertoy, RenderDoc, WebGL, Vulkan (SPIR-V)",
    ext=".frag", version="GLSL 3.30 / 4.60", filename="main.frag",
    card=("GLSL, OpenGL ve WebGL'de ekran kartı üzerinde çalışan gölgelendiricileri (shader) yazmak için kullanılan "
          "C benzeri bir dildir. Köşe gölgelendiricisi (vertex shader) noktaların konumunu, parça gölgelendiricisi "
          "(fragment shader) her pikselin rengini hesaplar; aynı kod binlerce pikselde aynı anda çalışır. "
          "`vec3`, `mat4` gibi vektör ve matris tipleri, `mix`, `dot`, `normalize` gibi yerleşik matematik "
          "fonksiyonları vardır. Ekrana yazı yazamaz: çıktısı renktir."),
    pitfalls=("Özyineleme yasaktır; döngüler ve sabit boyutlu diziler kullan.",
              "Metin, dosya ve konsol yoktur; hata ayıklarken değerleri renk olarak görselleştir.",
              "Tam sayı ve ondalık karıştırılamaz: `1.0` ile `1` farklıdır, `float(i)` ile dönüştür.",
              "Dallanmalar (if) GPU'da yavaş olabilir; `step`, `mix` gibi dalsız fonksiyonları tercih et."),
    run_cmd="glslangValidator main.frag", toolchain="OpenGL 3.3+ / glslangValidator", comment="//",
    snippets={
        "hello": r"""#version 330 core
// GLSL metin yazamaz: "Merhaba" yerine ekranı nexus moruna boyar.
out vec4 fragColor;

void main() {
    fragColor = vec4(0.45, 0.2, 0.85, 1.0);
}""",
        "fibonacci": r"""#version 330 core
out vec4 fragColor;

int fib(int n) {
    int a = 0, b = 1;
    for (int i = 0; i < n; i++) {
        int t = a + b;
        a = b;
        b = t;
    }
    return a;
}

void main() {
    // fib(9) = 34 ise yeşil, değilse kırmızı
    bool ok = fib(9) == 34;
    fragColor = ok ? vec4(0.0, 1.0, 0.0, 1.0) : vec4(1.0, 0.0, 0.0, 1.0);
}""",
        "factorial": r"""#version 330 core
out vec4 fragColor;

int factorial(int n) {
    int r = 1;
    for (int i = 2; i <= n; i++) {
        r *= i;
    }
    return r;
}

void main() {
    // GLSL özyinelemeye izin vermez; 10! = 3628800 döngüyle hesaplanır
    bool ok = factorial(10) == 3628800;
    fragColor = ok ? vec4(0.0, 1.0, 0.0, 1.0) : vec4(1.0, 0.0, 0.0, 1.0);
}""",
        "primes": r"""#version 330 core
out vec4 fragColor;

bool isPrime(int n) {
    if (n < 2) return false;
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) return false;
    }
    return true;
}

void main() {
    // her 20 piksellik sütun bir sayı: asal olanlar beyaz
    int n = int(gl_FragCoord.x / 20.0) + 1;
    fragColor = isPrime(n) ? vec4(1.0) : vec4(0.1, 0.1, 0.1, 1.0);
}""",
        "fizzbuzz": r"""#version 330 core
out vec4 fragColor;

void main() {
    // her 40 piksellik sütun bir sayı: Fizz kırmızı, Buzz mavi, FizzBuzz mor
    int i = int(gl_FragCoord.x / 40.0) + 1;
    vec3 c = vec3(0.2);
    if (i % 15 == 0) c = vec3(1.0, 0.0, 1.0);
    else if (i % 3 == 0) c = vec3(1.0, 0.0, 0.0);
    else if (i % 5 == 0) c = vec3(0.0, 0.0, 1.0);
    fragColor = vec4(c, 1.0);
}""",
        "sort": r"""#version 330 core
out vec4 fragColor;

void main() {
    int a[6] = int[6](5, 3, 8, 1, 9, 2);
    for (int i = 0; i < 5; i++) {
        for (int j = 0; j < 5 - i; j++) {
            if (a[j] > a[j + 1]) {
                int t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
            }
        }
    }
    // sıralı dizi sütun yüksekliği olarak çizilir
    int col = clamp(int(gl_FragCoord.x / 50.0), 0, 5);
    float h = float(a[col]) / 9.0;
    fragColor = gl_FragCoord.y / 400.0 < h ? vec4(0.3, 0.8, 1.0, 1.0) : vec4(0.0, 0.0, 0.0, 1.0);
}""",
        "class": r"""#version 330 core
// GLSL'de sınıf yoktur; struct kullanılır.
out vec4 fragColor;

struct Light {
    vec3 color;
    float intensity;
};

vec3 shade(Light l, float d) {
    return l.color * l.intensity / (1.0 + d * d);
}

void main() {
    Light lamp = Light(vec3(1.0, 0.8, 0.5), 2.0);
    float d = length(gl_FragCoord.xy - vec2(200.0)) / 100.0;
    fragColor = vec4(shade(lamp, d), 1.0);
}""",
        "gcd": r"""#version 330 core
out vec4 fragColor;

int gcd(int a, int b) {
    while (b != 0) {
        int t = a % b;
        a = b;
        b = t;
    }
    return a;
}

void main() {
    // gcd(48, 18) = 6 ise yeşil
    fragColor = gcd(48, 18) == 6 ? vec4(0.0, 1.0, 0.0, 1.0) : vec4(1.0, 0.0, 0.0, 1.0);
}""",
        "binsearch": r"""#version 330 core
out vec4 fragColor;

int binarySearch(int target) {
    int items[6] = int[6](1, 3, 5, 7, 9, 11);
    int low = 0, high = 5;
    while (low <= high) {
        int mid = (low + high) / 2;
        if (items[mid] == target) return mid;
        if (items[mid] < target) low = mid + 1; else high = mid - 1;
    }
    return -1;
}

void main() {
    // 7'nin indeksi 3 ise yeşil
    fragColor = binarySearch(7) == 3 ? vec4(0.0, 1.0, 0.0, 1.0) : vec4(1.0, 0.0, 0.0, 1.0);
}""",
    },
    omits={"reverse": "GLSL'de dizge (string) tipi yoktur.",
           "palindrome": "GLSL'de dizge (string) tipi yoktur.",
           "wordcount": "GLSL'de dizge ve sözlük yoktur.",
           "file": "Gölgelendiriciler dosyaya erişemez; veri dokular (texture) ve tamponlarla (buffer) gelir.",
           "error": "GLSL'de istisna yoktur; geçersiz değerler NaN/sonsuz olarak yayılır."},
    notes={"hello": "Gölgelendirici ekranın her pikseli için çalışır; sonuç fragColor rengidir.",
           "fibonacci": "Sonucu doğrulamanın yolu rengi okumaktır: yeşil ekran = doğru."},
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "vec3 color = vec3(1.0, 0.5, 0.2);\nfloat t = 0.0;",
        "sabit": "const float PI = 3.14159265;",
        "fonksiyon": "float luminance(vec3 c) {\n    return dot(c, vec3(0.299, 0.587, 0.114));\n}",
        "kosul": "if (d < 0.5) {\n    color = vec3(1.0);\n} else {\n    color = vec3(0.0);\n}",
        "dongu_for": "for (int i = 0; i < 8; i++) {\n    sum += texture(tex, uv + offsets[i]).rgb;\n}",
        "dongu_while": "while (n > 0) {\n    n--;\n}",
        "liste": "float weights[3] = float[3](0.25, 0.5, 0.25);",
        "sinif": "struct Material {\n    vec3 albedo;\n    float roughness;\n};",
        "import": "uniform sampler2D tex;\nuniform float time;\nin vec2 uv;",
    },
    keywords="uniform in out vec2 vec3 vec4 mat4 float int bool void return if else for struct const layout",
    builtins="texture mix clamp smoothstep length normalize dot cross sin cos fract step gl_FragCoord gl_Position",
    signatures=("#version ", "gl_FragCoord", "out vec4 fragColor", "vec4(", "uniform ", "vec3("),
)

ARDUINO = ek(
    "arduino", "Arduino", ("arduino", "arduino c", "arduino c++", "arduino dili", "arduino sketch",
                           "arduino kodu"), ("ino",),
    year=2005, creator="Massimo Banzi, David Cuartielles ve Arduino ekibi (Wiring'den)",
    paradigm="C++ tabanlı gömülü programlama; setup()/loop() yapısı, donanım kütüphaneleri",
    typing="statik (C++)",
    execution="avr-gcc / xtensa-gcc ile mikrodenetleyici için derlenip karta yüklenir",
    memory="elle; çok sınırlı RAM (Uno'da 2 KB), String sınıfı yığını parçalayabilir",
    used_for="elektronik projeler, sensörler, robotlar, IoT (ESP32/ESP8266), eğitim",
    tooling="Arduino IDE 2, arduino-cli, PlatformIO, Seri Monitör",
    ext=".ino", version="Arduino AVR / ESP32 çekirdekleri", filename="main.ino",
    card=("Arduino, mikrodenetleyicileri kolayca programlamak için C++ üzerine kurulmuş bir platform ve "
          "kütüphane setidir. Her taslak (sketch) bir kez çalışan `setup()` ve sürekli tekrarlanan `loop()` "
          "fonksiyonlarından oluşur; `pinMode`, `digitalWrite`, `analogRead` gibi fonksiyonlarla pinler, "
          "`Serial` ile bilgisayara mesaj gönderilir. Uno gibi küçük kartlarda bellek çok sınırlıdır; ESP32 "
          "ise Wi-Fi ve Bluetooth ekler."),
    pitfalls=("Uno'da `int` 16 bittir (en fazla 32767); büyük sayılar için `long` ya da `unsigned long` kullan.",
              "Seri Monitör'ün baud hızı `Serial.begin(...)` ile aynı olmalı; yoksa anlamsız karakterler görürsün.",
              "`delay()` her şeyi durdurur; aynı anda birden çok iş için `millis()` ile zamanlama yap.",
              "AVR kartlarda istisna (try/catch) yoktur; hatalar dönüş değerleriyle denetlenir."),
    run_cmd="arduino-cli compile --fqbn arduino:avr:uno main && arduino-cli upload -p COM3 --fqbn arduino:avr:uno main",
    toolchain="arduino-cli + Arduino kartı", comment="//",
    snippets={
        "hello": r"""void setup() {
  Serial.begin(9600);
  Serial.println("Merhaba, nexus!");
}

void loop() {
}""",
        "fibonacci": r"""void setup() {
  Serial.begin(9600);
  long a = 0, b = 1;
  for (int i = 0; i < 10; i++) {
    if (i > 0) Serial.print(' ');
    Serial.print(a);
    long t = a + b;
    a = b;
    b = t;
  }
  Serial.println();
}

void loop() {
}""",
        "factorial": r"""unsigned long factorial(int n) {
  return n <= 1 ? 1 : n * factorial(n - 1);
}

void setup() {
  Serial.begin(9600);
  Serial.print("10! = ");
  Serial.println(factorial(10));
}

void loop() {
}""",
        "primes": r"""bool isPrime(int n) {
  if (n < 2) return false;
  for (int i = 2; i * i <= n; i++) {
    if (n % i == 0) return false;
  }
  return true;
}

void setup() {
  Serial.begin(9600);
  bool first = true;
  for (int n = 2; n <= 30; n++) {
    if (!isPrime(n)) continue;
    if (!first) Serial.print(' ');
    Serial.print(n);
    first = false;
  }
  Serial.println();
}

void loop() {
}""",
        "fizzbuzz": r"""void setup() {
  Serial.begin(9600);
  for (int i = 1; i <= 15; i++) {
    if (i % 15 == 0) Serial.println("FizzBuzz");
    else if (i % 3 == 0) Serial.println("Fizz");
    else if (i % 5 == 0) Serial.println("Buzz");
    else Serial.println(i);
  }
}

void loop() {
}""",
        "reverse": r"""void setup() {
  Serial.begin(9600);
  String s = "nexus";
  String r = "";
  for (int i = s.length() - 1; i >= 0; i--) {
    r += s[i];
  }
  Serial.println(r);
}

void loop() {
}""",
        "sort": r"""void setup() {
  Serial.begin(9600);
  int a[] = {5, 3, 8, 1, 9, 2};
  const int n = sizeof(a) / sizeof(a[0]);
  for (int i = 0; i < n - 1; i++) {
    for (int j = 0; j < n - 1 - i; j++) {
      if (a[j] > a[j + 1]) {
        int t = a[j];
        a[j] = a[j + 1];
        a[j + 1] = t;
      }
    }
  }
  for (int i = 0; i < n; i++) {
    if (i > 0) Serial.print(' ');
    Serial.print(a[i]);
  }
  Serial.println();
}

void loop() {
}""",
        "wordcount": r"""void setup() {
  Serial.begin(9600);
  const char* words[] = {"elma", "armut", "elma", "kiraz", "armut", "elma"};
  const char* keys[6];
  int counts[6];
  int n = 0;
  for (int i = 0; i < 6; i++) {
    int j = 0;
    while (j < n && strcmp(keys[j], words[i]) != 0) j++;
    if (j == n) {
      keys[n] = words[i];
      counts[n] = 0;
      n++;
    }
    counts[j]++;
  }
  for (int i = 0; i < n; i++) {
    for (int j = i + 1; j < n; j++) {
      if (strcmp(keys[j], keys[i]) < 0) {
        const char* tk = keys[i]; keys[i] = keys[j]; keys[j] = tk;
        int tc = counts[i]; counts[i] = counts[j]; counts[j] = tc;
      }
    }
  }
  for (int i = 0; i < n; i++) {
    Serial.print(keys[i]);
    Serial.print(": ");
    Serial.println(counts[i]);
  }
}

void loop() {
}""",
        "class": r"""class Player {
 public:
  Player(const char* name, int score) : name_(name), score_(score) {}
  void describe() const {
    Serial.print(name_);
    Serial.print(": ");
    Serial.print(score_);
    Serial.println(" puan");
  }

 private:
  const char* name_;
  int score_;
};

void setup() {
  Serial.begin(9600);
  Player p("Ada", 36);
  p.describe();
}

void loop() {
}""",
        "file": r"""#include <SD.h>

void setup() {
  Serial.begin(9600);
  if (!SD.begin(10)) {
    Serial.println("SD kart yok");
    return;
  }
  SD.remove("nexus.txt");
  File f = SD.open("nexus.txt", FILE_WRITE);
  f.println("nexus");
  f.close();
  f = SD.open("nexus.txt");
  Serial.println(f.readStringUntil('\n'));
  f.close();
}

void loop() {
}""",
        "error": r"""void setup() {
  Serial.begin(9600);
  String s = "abc";
  long n = s.toInt();
  if (n == 0 && s != "0") {
    Serial.println("Hata bulundu");
  } else {
    Serial.println(n);
  }
}

void loop() {
}""",
        "gcd": r"""int gcd(int a, int b) {
  while (b != 0) {
    int t = a % b;
    a = b;
    b = t;
  }
  return a;
}

void setup() {
  Serial.begin(9600);
  Serial.print("gcd(48, 18) = ");
  Serial.println(gcd(48, 18));
}

void loop() {
}""",
        "binsearch": r"""int binarySearch(const int* items, int n, int target) {
  int low = 0, high = n - 1;
  while (low <= high) {
    int mid = (low + high) / 2;
    if (items[mid] == target) return mid;
    if (items[mid] < target) low = mid + 1;
    else high = mid - 1;
  }
  return -1;
}

void setup() {
  Serial.begin(9600);
  const int items[] = {1, 3, 5, 7, 9, 11};
  Serial.print("Bulundu: indeks ");
  Serial.println(binarySearch(items, 6, 7));
}

void loop() {
}""",
        "palindrome": r"""void setup() {
  Serial.begin(9600);
  String w = "kayak";
  String r = "";
  for (int i = w.length() - 1; i >= 0; i--) r += w[i];
  Serial.print(w);
  Serial.println(w == r ? " bir palindrom" : " bir palindrom degil");
}

void loop() {
}""",
    },
    notes={"file": "Uno'da dosya sistemi yoktur; örnek 10. pine bağlı bir SD kart modülü ister (ESP32'de LittleFS de "
                   "kullanılabilir). SD kütüphanesi 8.3 dosya adları ister.",
           "hello": "Çıktı Arduino IDE'nin Seri Monitör'ünde (9600 baud) görünür."},
    params=(
        "void setup() {\n  Serial.begin(9600);\n  for (int i = @A@; i <= @B@; i++) {\n    Serial.println(i);\n  }\n}\n\n"
        "void loop() {\n}",
        "void setup() {\n  Serial.begin(9600);\n  long total = 0;\n  for (int i = @A@; i <= @B@; i++) {\n    total += i;\n"
        "  }\n  Serial.println(total);\n}\n\nvoid loop() {\n}",
        "void setup() {\n  Serial.begin(9600);\n  for (int i = @A@; i <= @B@; i++) {\n    if (@COND@) Serial.println(i);\n"
        "  }\n}\n\nvoid loop() {\n}",
        "void setup() {\n  Serial.begin(9600);\n  long total = 0;\n  for (int i = @A@; i <= @B@; i++) {\n"
        "    if (@COND@) total += i;\n  }\n  Serial.println(total);\n}\n\nvoid loop() {\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "int ledPin = 13;\nunsigned long lastTime = 0;",
        "sabit": "const int BUTTON_PIN = 2;\n#define LED_PIN 13",
        "fonksiyon": "int square(int x) {\n  return x * x;\n}",
        "kosul": "if (digitalRead(BUTTON_PIN) == HIGH) {\n  digitalWrite(LED_PIN, HIGH);\n} else {\n  digitalWrite(LED_PIN, LOW);\n}",
        "dongu_for": "for (int i = 0; i < 10; i++) {\n  Serial.println(i);\n}",
        "dongu_while": "while (!Serial) {\n  ;  // seri port bekleniyor\n}",
        "liste": "int readings[10];\nreadings[0] = analogRead(A0);",
        "sinif": "class Led {\n public:\n  explicit Led(int pin) : pin_(pin) { pinMode(pin_, OUTPUT); }\n  void on() { digitalWrite(pin_, HIGH); }\n\n private:\n  int pin_;\n};",
        "import": "#include <Servo.h>\n#include <Wire.h>",
        "giris": "int value = analogRead(A0);\nif (Serial.available()) char c = Serial.read();",
    },
    keywords="void setup loop int long bool const if else for while return class include define HIGH LOW",
    builtins="Serial.begin Serial.print Serial.println pinMode digitalWrite digitalRead analogRead analogWrite "
             "delay millis String tone constrain",
    signatures=("void setup()", "void loop()", "Serial.begin(", "Serial.println(", "pinMode(", "digitalWrite("),
)

PROCESSING = ek(
    "processing", "Processing", ("processing dili", "processing java", "processing sketch", "processing kodu",
                                 "processing ide"), ("processing",),
    year=2001, creator="Casey Reas ve Ben Fry (MIT Media Lab)",
    paradigm="Java tabanlı görsel/yaratıcı kodlama; setup()/draw() yapısı",
    typing="statik (Java)",
    execution="Java'ya çevrilip JVM'de çalışır; p5.js JavaScript kardeşidir",
    memory="otomatik (JVM çöp toplayıcısı)",
    used_for="yaratıcı kodlama, veri görselleştirme, üretken sanat, eğitim, etkileşimli enstalasyonlar",
    tooling="Processing IDE, processing-java (komut satırı), kütüphane yöneticisi",
    ext=".pde", version="Processing 4", filename="main.pde",
    card=("Processing, sanatçılar ve tasarımcılar için görsel programlamayı kolaylaştıran, Java tabanlı bir dil ve "
          "ortamdır. Bir taslak bir kez çalışan `setup()` ve saniyede 60 kez çağrılan `draw()` fonksiyonlarından "
          "oluşur; `size`, `background`, `ellipse`, `fill` gibi komutlarla anında çizim yapılır. `IntDict`, "
          "`StringList`, `loadStrings` gibi kolaylık sınıfları ve fonksiyonları vardır. JavaScript sürümü p5.js "
          "web'de çok yaygındır."),
    pitfalls=("Taslak klasörünün adı .pde dosyasının adıyla aynı olmalıdır (main/main.pde).",
              "`draw()` varsa sonsuza kadar döner; tek seferlik iş için `noLoop()` ya da `exit()` çağır.",
              "`int(\"abc\")` hata vermez, 0 döndürür; geçersiz girişi yakalamak için Integer.parseInt kullan."),
    run_cmd="processing-java --sketch=main --run", toolchain="Processing 4 (processing-java)", comment="//",
    snippets={
        "hello": r"""void setup() {
  println("Merhaba, nexus!");
  exit();
}""",
        "fibonacci": r"""void setup() {
  int a = 0, b = 1;
  String out = "";
  for (int i = 0; i < 10; i++) {
    out += (i > 0 ? " " : "") + a;
    int t = a + b;
    a = b;
    b = t;
  }
  println(out);
  exit();
}""",
        "factorial": r"""int factorial(int n) {
  return n <= 1 ? 1 : n * factorial(n - 1);
}

void setup() {
  println("10! = " + factorial(10));
  exit();
}""",
        "primes": r"""boolean isPrime(int n) {
  if (n < 2) return false;
  for (int i = 2; i * i <= n; i++) {
    if (n % i == 0) return false;
  }
  return true;
}

void setup() {
  IntList primes = new IntList();
  for (int n = 2; n <= 30; n++) {
    if (isPrime(n)) primes.append(n);
  }
  println(join(str(primes.array()), " "));
  exit();
}""",
        "fizzbuzz": r"""void setup() {
  for (int i = 1; i <= 15; i++) {
    if (i % 15 == 0) println("FizzBuzz");
    else if (i % 3 == 0) println("Fizz");
    else if (i % 5 == 0) println("Buzz");
    else println(i);
  }
  exit();
}""",
        "reverse": r"""void setup() {
  println(new String(reverse("nexus".toCharArray())));
  exit();
}""",
        "sort": r"""void setup() {
  int[] a = sort(new int[] {5, 3, 8, 1, 9, 2});
  println(join(str(a), " "));
  exit();
}""",
        "wordcount": r"""void setup() {
  IntDict counts = new IntDict();
  for (String w : split("elma armut elma kiraz armut elma", ' ')) {
    counts.increment(w);
  }
  counts.sortKeys();
  for (String k : counts.keyArray()) {
    println(k + ": " + counts.get(k));
  }
  exit();
}""",
        "class": r"""class Player {
  String name;
  int score;

  Player(String name, int score) {
    this.name = name;
    this.score = score;
  }

  String describe() {
    return name + ": " + score + " puan";
  }
}

void setup() {
  println(new Player("Ada", 36).describe());
  exit();
}""",
        "file": r"""void setup() {
  saveStrings(sketchPath("nexus_demo.txt"), new String[] {"nexus"});
  String[] lines = loadStrings(sketchPath("nexus_demo.txt"));
  println(lines[0]);
  exit();
}""",
        "error": r"""void setup() {
  try {
    int n = Integer.parseInt("abc");
    println(n);
  } catch (NumberFormatException e) {
    println("Hata bulundu");
  }
  exit();
}""",
        "gcd": r"""int gcd(int a, int b) {
  return b == 0 ? a : gcd(b, a % b);
}

void setup() {
  println("gcd(48, 18) = " + gcd(48, 18));
  exit();
}""",
        "binsearch": r"""int binarySearch(int[] items, int target) {
  int low = 0, high = items.length - 1;
  while (low <= high) {
    int mid = (low + high) / 2;
    if (items[mid] == target) return mid;
    if (items[mid] < target) low = mid + 1;
    else high = mid - 1;
  }
  return -1;
}

void setup() {
  println("Bulundu: indeks " + binarySearch(new int[] {1, 3, 5, 7, 9, 11}, 7));
  exit();
}""",
        "palindrome": r"""void setup() {
  String w = "kayak";
  String r = new String(reverse(w.toCharArray()));
  println(w + (w.equals(r) ? " bir palindrom" : " bir palindrom degil"));
  exit();
}""",
    },
    notes={"hello": "println çıktısı Processing IDE'nin konsoluna yazılır; exit() pencereyi kapatıp taslağı bitirir."},
    params=(
        "void setup() {\n  for (int i = @A@; i <= @B@; i++) {\n    println(i);\n  }\n  exit();\n}",
        "void setup() {\n  int total = 0;\n  for (int i = @A@; i <= @B@; i++) {\n    total += i;\n  }\n  println(total);\n"
        "  exit();\n}",
        "void setup() {\n  for (int i = @A@; i <= @B@; i++) {\n    if (@COND@) println(i);\n  }\n  exit();\n}",
        "void setup() {\n  int total = 0;\n  for (int i = @A@; i <= @B@; i++) {\n    if (@COND@) total += i;\n  }\n"
        "  println(total);\n  exit();\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "float x = 0;\ncolor c = color(255, 0, 0);",
        "sabit": "final int SIZE = 40;",
        "fonksiyon": "float square(float x) {\n  return x * x;\n}",
        "kosul": "if (mousePressed) {\n  fill(255);\n} else {\n  fill(0);\n}",
        "dongu_for": "for (int i = 0; i < 10; i++) {\n  ellipse(i * 40, height / 2, 30, 30);\n}",
        "dongu_while": "while (n > 0) {\n  n--;\n}",
        "liste": "ArrayList<PVector> points = new ArrayList<PVector>();\npoints.add(new PVector(10, 20));",
        "sozluk": "IntDict ages = new IntDict();\nages.set(\"Ada\", 36);",
        "sinif": "class Ball {\n  PVector pos = new PVector(0, 0);\n  void show() {\n    ellipse(pos.x, pos.y, 20, 20);\n  }\n}",
        "giris": "void keyPressed() {\n  if (key == ' ') saveFrame(\"kare-####.png\");\n}",
    },
    keywords="void setup draw int float boolean String class new if else for while return final color",
    builtins="println size background fill stroke ellipse rect line random map IntDict loadStrings saveStrings "
             "exit",
    signatures=("void setup() {", "void draw()", "  println(", "exit();", "size(", "IntDict"),
)

PAWN = ek(
    "pawn", "Pawn", ("pawn dili", "pawn script", "samp pawn", "sa mp pawn", "pawno", "open mp pawn",
                     "sourcemod pawn"), ("pawn",),
    year=1998, creator="Thiadmer Riemersma (CompuPhase), önceki adı Small",
    paradigm="C benzeri, tipsiz (hücre tabanlı) gömülü betik dili",
    typing="tipsiz: her değer bir hücredir (cell); etiketler (tag) ile hafif tip denetimi",
    execution="P-kod (AMX) olarak derlenir, küçük bir soyut makinede çalışır",
    memory="statik; dinamik bellek yoktur, diziler derleme anında boyutlanır",
    used_for="oyun sunucusu modları (SA-MP, open.mp, SourceMod), gömülü cihaz betikleri",
    tooling="pawncc derleyicisi, Pawno, VS Code Pawn eklentileri, sampctl",
    ext=".pwn", version="Pawn 3.x / 4.x",
    card=("Pawn, gömülü sistemler ve oyunlar için tasarlanmış, C'ye benzeyen küçük ve hızlı bir betik dilidir. "
          "Özellikle GTA San Andreas çok oyunculu modu SA-MP ve open.mp sunucularıyla, ayrıca Source motorlu "
          "oyunlardaki SourceMod eklentileriyle tanınır. Tip yoktur; her şey bir 'hücre'dir, dizgeler hücre "
          "dizileridir ve `Float:` gibi etiketler hafif bir tip denetimi sağlar. Değişkenler `new` ile tanımlanır."),
    pitfalls=("Değişkenler `new` ile tanımlanır; dizge uzunluğu derleme anında sabittir (`new name[24];`).",
              "Ondalık sayılar `Float:` etiketi ister ve tam sayılarla karışınca 'tag mismatch' uyarısı verir.",
              "SA-MP'de `print` satır sonu ekler; standart Pawn'da `printf(\"...\\n\")` kullanılır."),
    run_cmd="pawncc main.pwn && pawnrun main.amx", toolchain="Pawn derleyicisi (pawncc + pawnrun)", comment="//",
    snippets={
        "hello": r"""main()
{
    printf("Merhaba, nexus!\n");
}""",
        "fibonacci": r"""main()
{
    new a = 0, b = 1;
    for (new i = 0; i < 10; i++)
    {
        if (i > 0)
            printf(" ");
        printf("%d", a);
        new t = a + b;
        a = b;
        b = t;
    }
    printf("\n");
}""",
        "factorial": r"""factorial(n)
{
    return n <= 1 ? 1 : n * factorial(n - 1);
}

main()
{
    printf("10! = %d\n", factorial(10));
}""",
        "primes": r"""bool:is_prime(n)
{
    if (n < 2)
        return false;
    for (new i = 2; i * i <= n; i++)
        if (n % i == 0)
            return false;
    return true;
}

main()
{
    new bool:first = true;
    for (new n = 2; n <= 30; n++)
    {
        if (!is_prime(n))
            continue;
        if (!first)
            printf(" ");
        printf("%d", n);
        first = false;
    }
    printf("\n");
}""",
        "fizzbuzz": r"""main()
{
    for (new i = 1; i <= 15; i++)
    {
        if (i % 15 == 0)
            printf("FizzBuzz\n");
        else if (i % 3 == 0)
            printf("Fizz\n");
        else if (i % 5 == 0)
            printf("Buzz\n");
        else
            printf("%d\n", i);
    }
}""",
        "reverse": r"""#include <string>

main()
{
    new s[] = "nexus";
    for (new i = strlen(s) - 1; i >= 0; i--)
        printf("%c", s[i]);
    printf("\n");
}""",
        "sort": r"""main()
{
    new a[] = {5, 3, 8, 1, 9, 2};
    for (new i = 0; i < sizeof a - 1; i++)
        for (new j = 0; j < sizeof a - 1 - i; j++)
            if (a[j] > a[j + 1])
            {
                new t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
            }
    for (new i = 0; i < sizeof a; i++)
    {
        if (i > 0)
            printf(" ");
        printf("%d", a[i]);
    }
    printf("\n");
}""",
        "class": r"""// Pawn'da sınıf yoktur; enum ile yapı (struct) benzeri kayıt kurulur.
enum Player
{
    name[16],
    score
}

main()
{
    new p[Player] = {"Ada", 36};
    printf("%s: %d puan\n", p[name], p[score]);
}""",
        "file": r"""#include <file>

main()
{
    new File:f = fopen("nexus_demo.txt", io_write);
    fwrite(f, "nexus\n");
    fclose(f);
    new line[32];
    f = fopen("nexus_demo.txt", io_read);
    fread(f, line);
    fclose(f);
    printf("%s", line);
}""",
        "error": r"""main()
{
    new s[] = "abc";
    new bool:ok = true;
    for (new i = 0; s[i] != EOS; i++)
        if (s[i] < '0' || s[i] > '9')
            ok = false;
    if (!ok)
        printf("Hata bulundu\n");
}""",
        "gcd": r"""gcd(a, b)
{
    while (b != 0)
    {
        new t = a % b;
        a = b;
        b = t;
    }
    return a;
}

main()
{
    printf("gcd(48, 18) = %d\n", gcd(48, 18));
}""",
        "binsearch": r"""binary_search(const items[], n, target)
{
    new low = 0, high = n - 1;
    while (low <= high)
    {
        new mid = (low + high) / 2;
        if (items[mid] == target)
            return mid;
        if (items[mid] < target)
            low = mid + 1;
        else
            high = mid - 1;
    }
    return -1;
}

main()
{
    new items[] = {1, 3, 5, 7, 9, 11};
    printf("Bulundu: indeks %d\n", binary_search(items, sizeof items, 7));
}""",
        "palindrome": r"""#include <string>

main()
{
    new w[] = "kayak";
    new n = strlen(w);
    new bool:ok = true;
    for (new i = 0; i < n / 2; i++)
        if (w[i] != w[n - 1 - i])
            ok = false;
    if (ok)
        printf("%s bir palindrom\n", w);
    else
        printf("%s bir palindrom degil\n", w);
}""",
    },
    omits={"wordcount": "Pawn'da sözlük ve dinamik dizge yoktur; kelime sayımı sabit boyutlu iki boyutlu diziler ve "
                        "elle karşılaştırmayla çok uzun bir örneğe dönüşür."},
    notes={"error": "Pawn'da istisna yoktur; giriş elle denetlenir. EOS dizge sonu (0) sabitidir."},
    params=(
        "main()\n{\n    for (new i = @A@; i <= @B@; i++)\n        printf(\"%d\\n\", i);\n}",
        "main()\n{\n    new total = 0;\n    for (new i = @A@; i <= @B@; i++)\n        total += i;\n"
        "    printf(\"%d\\n\", total);\n}",
        "main()\n{\n    for (new i = @A@; i <= @B@; i++)\n        if (@COND@)\n            printf(\"%d\\n\", i);\n}",
        "main()\n{\n    new total = 0;\n    for (new i = @A@; i <= @B@; i++)\n        if (@COND@)\n            total += i;\n"
        "    printf(\"%d\\n\", total);\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "new count = 0;\nnew Float:speed = 1.5;\nnew name[24];",
        "sabit": "const MAX_PLAYERS = 100;\n#define COLOR_RED 0xFF0000FF",
        "fonksiyon": "square(x)\n{\n    return x * x;\n}",
        "kosul": "if (score > 10)\n    printf(\"yuksek\\n\");\nelse\n    printf(\"dusuk\\n\");",
        "dongu_for": "for (new i = 0; i < 10; i++)\n    printf(\"%d\\n\", i);",
        "dongu_while": "while (n > 0)\n    n--;",
        "liste": "new scores[5] = {10, 20, 30, 40, 50};",
        "import": "#include <a_samp>",
        "giris": "public OnPlayerConnect(playerid)\n{\n    SendClientMessage(playerid, -1, \"Hos geldin!\");\n    return 1;\n}",
    },
    keywords="new main if else for while return public forward stock static const enum bool Float sizeof",
    builtins="printf print strlen strcmp strval format fopen fclose fread fwrite floatround random",
    signatures=("main()\n{", "new ", "printf(\"", "public On", "#include <a_samp>", "Float:"),
)

MQL5 = ek(
    "mql5", "MQL5", ("mql5", "mql4", "mql", "metaquotes language", "metatrader", "metatrader 5", "mt5",
                     "expert advisor", "mql5 dili"),
    year=2009, creator="MetaQuotes Software",
    paradigm="C++ benzeri nesne yönelimli; olay güdümlü (OnTick, OnStart, OnInit)",
    typing="statik, güçlü",
    execution="MetaEditor ile derlenip (.ex5) MetaTrader 5 terminalinde çalışır",
    memory="otomatik + elle (new/delete nesneleri)",
    used_for="algoritmik işlem robotları (Expert Advisor), göstergeler, betikler, strateji testleri",
    tooling="MetaEditor, MetaTrader 5 Strateji Test Aracı, MQL5 Cloud Network",
    ext=".mq5", version="MQL5 (MetaTrader 5)",
    card=("MQL5, MetaTrader 5 işlem platformunda otomatik işlem robotları (Expert Advisor), teknik göstergeler ve "
          "betikler yazmak için kullanılan C++ benzeri bir dildir. Program türüne göre `OnStart` (betik), "
          "`OnTick` (her fiyat değişiminde) ya da `OnCalculate` (gösterge) olay fonksiyonları çağrılır. Fiyat "
          "verisi, emir gönderme ve geçmiş testi için zengin bir standart kütüphanesi vardır."),
    pitfalls=("try/catch yoktur; hatalar `GetLastError()` ve dönüş değerleriyle denetlenir.",
              "`Print` çıktısı terminalin 'Uzmanlar' (Experts) günlüğüne gider; `Comment` grafiğe yazar.",
              "Dosya işlemleri güvenlik için terminalin MQL5/Files klasörüyle sınırlıdır.",
              "Strateji test aracında iyi sonuç veren robot gerçek piyasada zarar edebilir; aşırı uydurma (overfitting) riski vardır."),
    run_cmd="MetaEditor'da derle (F7), MetaTrader 5'te Betikler'den çalıştır", toolchain="MetaTrader 5 + MetaEditor",
    comment="//",
    snippets={
        "hello": r"""void OnStart()
{
   Print("Merhaba, nexus!");
}""",
        "fibonacci": r"""void OnStart()
{
   int a = 0, b = 1;
   string text = "";
   for(int i = 0; i < 10; i++)
   {
      if(i > 0)
         text += " ";
      text += IntegerToString(a);
      int t = a + b;
      a = b;
      b = t;
   }
   Print(text);
}""",
        "factorial": r"""long Factorial(int n)
{
   return n <= 1 ? 1 : n * Factorial(n - 1);
}

void OnStart()
{
   Print("10! = ", Factorial(10));
}""",
        "primes": r"""bool IsPrime(int n)
{
   if(n < 2)
      return false;
   for(int i = 2; i * i <= n; i++)
      if(n % i == 0)
         return false;
   return true;
}

void OnStart()
{
   string text = "";
   for(int n = 2; n <= 30; n++)
   {
      if(!IsPrime(n))
         continue;
      if(text != "")
         text += " ";
      text += IntegerToString(n);
   }
   Print(text);
}""",
        "fizzbuzz": r"""void OnStart()
{
   for(int i = 1; i <= 15; i++)
   {
      if(i % 15 == 0)
         Print("FizzBuzz");
      else if(i % 3 == 0)
         Print("Fizz");
      else if(i % 5 == 0)
         Print("Buzz");
      else
         Print(i);
   }
}""",
        "reverse": r"""void OnStart()
{
   string s = "nexus";
   string r = "";
   for(int i = StringLen(s) - 1; i >= 0; i--)
      r += ShortToString(StringGetCharacter(s, i));
   Print(r);
}""",
        "sort": r"""void OnStart()
{
   int a[] = {5, 3, 8, 1, 9, 2};
   ArraySort(a);
   string text = "";
   for(int i = 0; i < ArraySize(a); i++)
      text += (i > 0 ? " " : "") + IntegerToString(a[i]);
   Print(text);
}""",
        "wordcount": r"""void OnStart()
{
   string words[];
   StringSplit("elma armut elma kiraz armut elma", ' ', words);
   string keys[];
   int counts[];
   for(int i = 0; i < ArraySize(words); i++)
   {
      int j = 0;
      while(j < ArraySize(keys) && keys[j] != words[i])
         j++;
      if(j == ArraySize(keys))
      {
         ArrayResize(keys, j + 1);
         ArrayResize(counts, j + 1);
         keys[j] = words[i];
         counts[j] = 0;
      }
      counts[j]++;
   }
   int n = ArraySize(keys);
   for(int i = 0; i < n; i++)
      for(int j = i + 1; j < n; j++)
         if(StringCompare(keys[j], keys[i]) < 0)
         {
            string tk = keys[i]; keys[i] = keys[j]; keys[j] = tk;
            int tc = counts[i]; counts[i] = counts[j]; counts[j] = tc;
         }
   for(int i = 0; i < n; i++)
      Print(keys[i], ": ", counts[i]);
}""",
        "class": r"""class CPlayer
{
private:
   string m_name;
   int    m_score;
public:
   CPlayer(string name, int score) : m_name(name), m_score(score) {}
   string Describe() { return m_name + ": " + IntegerToString(m_score) + " puan"; }
};

void OnStart()
{
   CPlayer p("Ada", 36);
   Print(p.Describe());
}""",
        "file": r"""void OnStart()
{
   int h = FileOpen("nexus_demo.txt", FILE_WRITE | FILE_TXT | FILE_ANSI);
   FileWriteString(h, "nexus\n");
   FileClose(h);
   h = FileOpen("nexus_demo.txt", FILE_READ | FILE_TXT | FILE_ANSI);
   Print(FileReadString(h));
   FileClose(h);
}""",
        "error": r"""void OnStart()
{
   string s = "abc";
   bool ok = StringLen(s) > 0;
   for(int i = 0; i < StringLen(s); i++)
   {
      ushort c = StringGetCharacter(s, i);
      if(c < '0' || c > '9')
         ok = false;
   }
   if(!ok)
      Print("Hata bulundu");
   else
      Print(StringToInteger(s));
}""",
        "gcd": r"""int Gcd(int a, int b)
{
   while(b != 0)
   {
      int t = a % b;
      a = b;
      b = t;
   }
   return a;
}

void OnStart()
{
   Print("gcd(48, 18) = ", Gcd(48, 18));
}""",
        "binsearch": r"""void OnStart()
{
   int items[] = {1, 3, 5, 7, 9, 11};
   Print("Bulundu: indeks ", ArrayBsearch(items, 7));
}""",
        "palindrome": r"""void OnStart()
{
   string w = "kayak";
   string r = "";
   for(int i = StringLen(w) - 1; i >= 0; i--)
      r += ShortToString(StringGetCharacter(w, i));
   Print(w, w == r ? " bir palindrom" : " bir palindrom degil");
}""",
    },
    notes={"hello": "Betikler OnStart ile bir kez çalışır; Print çıktısı 'Uzmanlar' sekmesinde görünür.",
           "binsearch": "ArrayBsearch sıralı sayısal dizide ikili arama yapar; değer yoksa en yakın elemanın "
                        "indeksini döndürür, bu yüzden sonucu ayrıca karşılaştır."},
    params=(
        "void OnStart()\n{\n   for(int i = @A@; i <= @B@; i++)\n      Print(i);\n}",
        "void OnStart()\n{\n   long total = 0;\n   for(int i = @A@; i <= @B@; i++)\n      total += i;\n   Print(total);\n}",
        "void OnStart()\n{\n   for(int i = @A@; i <= @B@; i++)\n      if(@COND@)\n         Print(i);\n}",
        "void OnStart()\n{\n   long total = 0;\n   for(int i = @A@; i <= @B@; i++)\n      if(@COND@)\n         total += i;\n"
        "   Print(total);\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "double lot = 0.1;\nint magic = 12345;",
        "sabit": "input double InpLot = 0.1;   // kullanıcı ayarı\n#define MAX_ORDERS 5",
        "fonksiyon": "double Square(double x)\n{\n   return x * x;\n}",
        "kosul": "if(Bid > ma)\n   Print(\"yukari\");\nelse\n   Print(\"asagi\");",
        "dongu_for": "for(int i = PositionsTotal() - 1; i >= 0; i--)\n   Print(PositionGetSymbol(i));",
        "dongu_while": "while(n > 0)\n   n--;",
        "liste": "double prices[];\nArrayResize(prices, 10);\nCopyClose(_Symbol, PERIOD_H1, 0, 10, prices);",
        "sinif": "class CRobot\n{\npublic:\n   void Run() {}\n};",
        "hata": "if(!trade.Buy(0.1))\n   Print(\"hata: \", GetLastError());",
        "import": "#include <Trade\\Trade.mqh>\nCTrade trade;",
        "giris": "void OnTick()\n{\n   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);\n}",
    },
    keywords="void int double string bool class input if else for while return OnStart OnTick OnInit include",
    builtins="Print Comment IntegerToString StringLen ArraySort ArrayBsearch ArrayResize SymbolInfoDouble "
             "iMA CopyClose GetLastError OrderSend",
    signatures=("void OnStart()", "void OnTick()", "Print(", "IntegerToString(", "_Symbol", "#property "),
)

MIPS = ek(
    "mips", "MIPS Assembly", ("mips", "mips assembly", "mips asm", "mips dili", "mars mips", "spim",
                              "mips32 assembly"),
    year=1985, creator="MIPS Computer Systems (John Hennessy, Stanford)",
    paradigm="RISC assembly; yükle/sakla (load/store) mimarisi, 32 genel amaçlı yazmaç",
    typing="tipsiz (yazmaçlar ve bellek kelimeleri)",
    execution="MIPS işlemcide ya da MARS/SPIM benzetiminde çalışır",
    memory="elle: .data bölümü, yığın ($sp), yazmaçlar",
    used_for="bilgisayar mimarisi eğitimi, gömülü sistemler ve yönlendiriciler, eski oyun konsolları (PS1, N64)",
    tooling="MARS, SPIM/QtSpim, GNU binutils (mips-linux-gnu-as), QEMU",
    ext=".asm", version="MIPS32",
    card=("MIPS, 1980'lerde Stanford'da doğan ve bilgisayar mimarisi derslerinin klasik örneği olan bir RISC "
          "komut kümesidir. 32 yazmaç ($t0-$t9 geçici, $s0-$s7 korunan, $a0-$a3 argüman, $v0-$v1 dönüş) "
          "vardır; bellek yalnızca `lw`/`sw` ile erişilir. MARS ve SPIM benzeticilerinde `syscall` ile ekrana "
          "sayı ($v0=1), dizge ($v0=4) ve karakter ($v0=11) yazılır, $v0=10 programı bitirir. PlayStation 1 ve "
          "Nintendo 64 de MIPS işlemci kullanır."),
    pitfalls=("Sistem çağrıları benzeticiye özeldir: MARS/SPIM'de $v0'a çağrı numarası yazılıp `syscall` çalıştırılır.",
              "`jal` dönüş adresini $ra'ya yazar; iç içe çağrılarda $ra'yı yığına kaydetmezsen dönüş bozulur.",
              "`li`, `la`, `blt`, `rem` gibi komutlar gerçek değil sözde (pseudo) komutlardır; assembler bunları açar.",
              "Kelime erişimi 4 baytla hizalı olmalıdır; dizi indeksini 4 ile çarp (sll 2)."),
    run_cmd="java -jar Mars.jar nc main.asm", toolchain="MARS (MIPS benzeticisi) ya da SPIM", comment="#",
    snippets={
        "hello": _mips(r"""        li   $v0, 4
        la   $a0, msg
        syscall""", r"""msg:    .asciiz "Merhaba, nexus!\n""" '"'),
        "fibonacci": _mips(r"""        li   $t0, 0
        li   $t1, 1
        li   $t2, 0
loop:
        beq  $t2, 10, done
        beqz $t2, nosp
        li   $v0, 11
        li   $a0, 32
        syscall
nosp:
        li   $v0, 1
        move $a0, $t0
        syscall
        addu $t3, $t0, $t1
        move $t0, $t1
        move $t1, $t3
        addiu $t2, $t2, 1
        j    loop
done:
        li   $v0, 11
        li   $a0, 10
        syscall"""),
        "factorial": _mips(r"""        li   $a0, 10
        jal  fact
        move $t0, $v0
        li   $v0, 4
        la   $a0, msg
        syscall
        li   $v0, 1
        move $a0, $t0
        syscall
        li   $v0, 11
        li   $a0, 10
        syscall""", r"""msg:    .asciiz "10! = """ '"', r"""fact:                           # fact(n) -> $v0
        addiu $sp, $sp, -8
        sw   $ra, 4($sp)
        sw   $a0, 0($sp)
        li   $v0, 1
        ble  $a0, 1, fact_end
        addiu $a0, $a0, -1
        jal  fact
        lw   $a0, 0($sp)
        mul  $v0, $v0, $a0
fact_end:
        lw   $ra, 4($sp)
        addiu $sp, $sp, 8
        jr   $ra"""),
        "primes": _mips(r"""        li   $s0, 2                 # n
        li   $s2, 0                 # printed
outer:
        bgt  $s0, 30, done
        li   $s1, 2                 # i
inner:
        mul  $t0, $s1, $s1
        bgt  $t0, $s0, prime
        rem  $t1, $s0, $s1
        beqz $t1, next
        addiu $s1, $s1, 1
        j    inner
prime:
        beqz $s2, nosp
        li   $v0, 11
        li   $a0, 32
        syscall
nosp:
        li   $v0, 1
        move $a0, $s0
        syscall
        addiu $s2, $s2, 1
next:
        addiu $s0, $s0, 1
        j    outer
done:
        li   $v0, 11
        li   $a0, 10
        syscall"""),
        "fizzbuzz": _mips(r"""        li   $s0, 1
loop:
        bgt  $s0, 15, done
        rem  $t0, $s0, 3
        rem  $t1, $s0, 5
        bnez $t0, chk5
        li   $v0, 4
        la   $a0, fizz
        syscall
chk5:
        bnez $t1, chknum
        li   $v0, 4
        la   $a0, buzz
        syscall
chknum:
        beqz $t0, endl
        beqz $t1, endl
        li   $v0, 1
        move $a0, $s0
        syscall
endl:
        li   $v0, 11
        li   $a0, 10
        syscall
        addiu $s0, $s0, 1
        j    loop
done:""", r"""fizz:   .asciiz "Fizz"
buzz:   .asciiz "Buzz""" '"'),
        "reverse": _mips(r"""        la   $t0, str
        move $t1, $t0
find:
        lb   $t2, 0($t1)
        beqz $t2, back
        addiu $t1, $t1, 1
        j    find
back:
        addiu $t1, $t1, -1
        blt  $t1, $t0, done
        lb   $a0, 0($t1)
        li   $v0, 11
        syscall
        j    back
done:
        li   $a0, 10
        li   $v0, 11
        syscall""", r"""str:    .asciiz "nexus""" '"'),
        "sort": _mips(r"""        li   $s0, 6                 # n
        li   $t0, 0                 # i
outer:
        addiu $t9, $s0, -1
        bge  $t0, $t9, print
        li   $t1, 0                 # j
inner:
        sub  $t9, $s0, $t0
        addiu $t9, $t9, -1
        bge  $t1, $t9, next_i
        la   $t2, arr
        sll  $t3, $t1, 2
        addu $t2, $t2, $t3
        lw   $t4, 0($t2)
        lw   $t5, 4($t2)
        ble  $t4, $t5, no_swap
        sw   $t5, 0($t2)
        sw   $t4, 4($t2)
no_swap:
        addiu $t1, $t1, 1
        j    inner
next_i:
        addiu $t0, $t0, 1
        j    outer
print:
        li   $t0, 0
        la   $t2, arr
ploop:
        beq  $t0, $s0, done
        beqz $t0, nosp
        li   $v0, 11
        li   $a0, 32
        syscall
nosp:
        lw   $a0, 0($t2)
        li   $v0, 1
        syscall
        addiu $t2, $t2, 4
        addiu $t0, $t0, 1
        j    ploop
done:
        li   $v0, 11
        li   $a0, 10
        syscall""", r"""arr:    .word 5, 3, 8, 1, 9, 2"""),
        "class": _mips(r"""        li   $v0, 4
        la   $a0, name
        syscall
        li   $v0, 4
        la   $a0, sep
        syscall
        li   $v0, 1
        lw   $a0, score
        syscall
        li   $v0, 4
        la   $a0, tail
        syscall""", r"""score:  .word 36
name:   .asciiz "Ada"
sep:    .asciiz ": "
tail:   .asciiz " puan\n""" '"'),
        "file": _mips(r"""        li   $v0, 13                # open
        la   $a0, fname
        li   $a1, 1                 # write
        li   $a2, 0
        syscall
        move $s0, $v0
        li   $v0, 15                # write
        move $a0, $s0
        la   $a1, text
        li   $a2, 6
        syscall
        li   $v0, 16                # close
        move $a0, $s0
        syscall
        li   $v0, 13
        la   $a0, fname
        li   $a1, 0                 # read
        li   $a2, 0
        syscall
        move $s0, $v0
        li   $v0, 14                # read
        move $a0, $s0
        la   $a1, buf
        li   $a2, 31
        syscall
        li   $v0, 16
        move $a0, $s0
        syscall
        li   $v0, 4
        la   $a0, buf
        syscall""", r"""fname:  .asciiz "nexus_demo.txt"
text:   .asciiz "nexus\n"
buf:    .space 32"""),
        "error": _mips(r"""        la   $t0, input
check:
        lb   $t1, 0($t0)
        beqz $t1, valid
        blt  $t1, 48, invalid
        bgt  $t1, 57, invalid
        addiu $t0, $t0, 1
        j    check
invalid:
        li   $v0, 4
        la   $a0, msg
        syscall
valid:""", r"""input:  .asciiz "abc"
msg:    .asciiz "Hata bulundu\n""" '"'),
        "gcd": _mips(r"""        li   $t0, 48
        li   $t1, 18
loop:
        beqz $t1, done
        rem  $t2, $t0, $t1
        move $t0, $t1
        move $t1, $t2
        j    loop
done:
        li   $v0, 4
        la   $a0, msg
        syscall
        li   $v0, 1
        move $a0, $t0
        syscall
        li   $v0, 11
        li   $a0, 10
        syscall""", r"""msg:    .asciiz "gcd(48, 18) = """ '"'),
        "binsearch": _mips(r"""        li   $t0, 0                 # low
        li   $t1, 5                 # high
        li   $t5, -1                # found
loop:
        bgt  $t0, $t1, done
        addu $t2, $t0, $t1
        sra  $t2, $t2, 1            # mid
        la   $t3, arr
        sll  $t4, $t2, 2
        addu $t3, $t3, $t4
        lw   $t4, 0($t3)
        beq  $t4, 7, found
        blt  $t4, 7, right
        addiu $t1, $t2, -1
        j    loop
right:
        addiu $t0, $t2, 1
        j    loop
found:
        move $t5, $t2
done:
        li   $v0, 4
        la   $a0, msg
        syscall
        li   $v0, 1
        move $a0, $t5
        syscall
        li   $v0, 11
        li   $a0, 10
        syscall""", r"""arr:    .word 1, 3, 5, 7, 9, 11
msg:    .asciiz "Bulundu: indeks """ '"'),
        "palindrome": _mips(r"""        la   $t0, word
        move $t1, $t0
find_end:
        lb   $t2, 1($t1)
        beqz $t2, compare
        addiu $t1, $t1, 1
        j    find_end
compare:
        bge  $t0, $t1, is_pal
        lb   $t2, 0($t0)
        lb   $t3, 0($t1)
        bne  $t2, $t3, not_pal
        addiu $t0, $t0, 1
        addiu $t1, $t1, -1
        j    compare
is_pal:
        la   $t4, yes_s
        j    print
not_pal:
        la   $t4, no_s
print:
        li   $v0, 4
        la   $a0, word
        syscall
        li   $v0, 4
        move $a0, $t4
        syscall""", r"""word:   .asciiz "kayak"
yes_s:  .asciiz " bir palindrom\n"
no_s:   .asciiz " bir palindrom degil\n""" '"'),
    },
    omits={"wordcount": "Kelime sayımı için dizge bölme, karşılaştırma ve sıralama gerekir; kütüphanesiz MIPS'te bu "
                        "örnek yüzlerce satıra çıkar."},
    notes={"file": "Dosya çağrıları (13 aç, 14 oku, 15 yaz, 16 kapat) MARS ve SPIM'e özeldir.",
           "class": "Assembly'de sınıf yoktur; kayıt, bellekte yan yana duran alanlardır."},
    params=(
        _mips("        li   $s0, @A@\nloop:\n        bgt  $s0, @B@, done\n        li   $v0, 1\n        move $a0, $s0\n"
              "        syscall\n        li   $v0, 11\n        li   $a0, 10\n        syscall\n        addiu $s0, $s0, 1\n"
              "        j    loop\ndone:"),
        _mips("        li   $s0, @A@\n        li   $s1, 0\nloop:\n        bgt  $s0, @B@, done\n        addu $s1, $s1, $s0\n"
              "        addiu $s0, $s0, 1\n        j    loop\ndone:\n        li   $v0, 1\n        move $a0, $s1\n"
              "        syscall\n        li   $v0, 11\n        li   $a0, 10\n        syscall"),
        _mips("        li   $s0, @A@\nloop:\n        bgt  $s0, @B@, done\n        @COND@\n        li   $v0, 1\n"
              "        move $a0, $s0\n        syscall\n        li   $v0, 11\n        li   $a0, 10\n        syscall\n"
              "skip:\n        addiu $s0, $s0, 1\n        j    loop\ndone:"),
        _mips("        li   $s0, @A@\n        li   $s1, 0\nloop:\n        bgt  $s0, @B@, done\n        @COND@\n"
              "        addu $s1, $s1, $s0\nskip:\n        addiu $s0, $s0, 1\n        j    loop\ndone:\n        li   $v0, 1\n"
              "        move $a0, $s1\n        syscall\n        li   $v0, 11\n        li   $a0, 10\n        syscall"),
        "rem  $t9, $s0, @K@          # i % @K@ != 0 ise atla\n        bnez $t9, skip",
        "rem  $t9, $s0, @K@          # i % @K@ == 0 ise atla\n        beqz $t9, skip",
        "@X@\n        @Y@"),
    syntax={
        "yorum": "# satır yorumu\nli $t0, 5     # satır sonu yorumu",
        "degisken": "        .data\ncount:  .word 0\nbuffer: .space 64",
        "sabit": "        .eqv MAX, 100",
        "fonksiyon": "square:\n        mul  $v0, $a0, $a0\n        jr   $ra",
        "kosul": "        blt  $t0, $zero, negative\n        # pozitif dal\nnegative:",
        "dongu_for": "        li   $t0, 0\nloop:\n        bge  $t0, 10, done\n        addiu $t0, $t0, 1\n        j    loop\ndone:",
        "liste": "arr:    .word 1, 2, 3, 4\n        la   $t0, arr\n        lw   $t1, 8($t0)    # arr[2]",
        "metin": "msg:    .asciiz \"merhaba\\n\"\n        li   $v0, 4\n        la   $a0, msg\n        syscall",
        "giris": "        li   $v0, 5          # read_int\n        syscall\n        move $t0, $v0",
    },
    keywords="li la lw sw move add addu addiu sub mul beq bne bgt blt j jal jr syscall",
    builtins="$v0 $a0 $t0 $s0 $sp $ra $zero .data .text .globl .asciiz .word .space",
    signatures=("syscall", "li   $v0, ", "$a0", ".asciiz", "        .text", "jr   $ra"),
)

ARMASM = ek(
    "armasm", "ARM64 Assembly", ("arm assembly", "arm asm", "aarch64 assembly", "arm64 assembly", "aarch64",
                                 "arm64 asm", "armasm", "armv8 assembly"), ("arm",),
    fence="armasm", year=2011, creator="Arm Holdings (ARMv8-A, AArch64)",
    paradigm="RISC assembly; yükle/sakla mimarisi, 31 adet 64 bit genel amaçlı yazmaç",
    typing="tipsiz (64 bit x, 32 bit w yazmaçları)",
    execution="ARM64 işlemcilerde (telefonlar, Apple Silicon, Raspberry Pi 4/5, sunucular) çalışır",
    memory="elle: .data/.bss bölümleri, 16 bayt hizalı yığın (sp)",
    used_for="mobil ve gömülü sistemler, işletim sistemi çekirdekleri, performans kritik kod, tersine mühendislik",
    tooling="GNU as + gcc, LLVM (clang), gdb, QEMU (qemu-aarch64)",
    ext=".s", version="ARMv8-A / ARMv9-A",
    card=("ARM64 (AArch64), akıllı telefonların, Apple Silicon Mac'lerin, Raspberry Pi'ın ve birçok sunucunun "
          "işlemci mimarisidir. x0-x30 adlı 31 tane 64 bit yazmaç vardır (w0-w30 alt 32 bitleridir); x0-x7 "
          "argüman ve dönüş için, x19-x28 çağrılar boyunca korunmak için, x29 çerçeve, x30 dönüş adresi için "
          "kullanılır. Bellek yalnızca `ldr`/`str` ile erişilir; `bl` fonksiyon çağırır, `ret` döner. Örnekler "
          "Linux'ta libc'nin printf'ini çağırır."),
    pitfalls=("Yığın işaretçisi (sp) her zaman 16 bayta hizalı olmalıdır; `stp x29, x30, [sp, #-16]!` bu yüzden yaygındır.",
              "x0-x18 çağrılan fonksiyon tarafından bozulabilir; çağrıdan sonra lazım olan değeri x19-x28'de tut ve kaydet.",
              "`ldr x0, =etiket` mutlak adres kullanır; PIE varsayılanlı sistemlerde `gcc -no-pie` ile bağla ya da adrp/add kullan.",
              "macOS'ta semboller alt çizgiyle başlar (_main, _printf) ve değişken argümanlar yığından geçer; örnekler Linux içindir."),
    run_cmd="gcc -no-pie main.s -o main && ./main", toolchain="GNU as + gcc (Linux AArch64)", comment="//",
    snippets={
        "hello": _arm("        ldr  x0, =msg\n        bl   printf", 'msg:    .asciz "Merhaba, nexus!\\n"'),
        "fibonacci": _arm("""        mov  x19, #0                // a
        mov  x20, #1                // b
        mov  x21, #0                // i
loop:
        cmp  x21, #10
        b.ge done
        ldr  x0, =rest
        ldr  x1, =first
        cmp  x21, #0
        csel x0, x1, x0, eq
        mov  x1, x19
        bl   printf
        add  x22, x19, x20
        mov  x19, x20
        mov  x20, x22
        add  x21, x21, #1
        b    loop
done:
        mov  w0, #10
        bl   putchar""", 'first:  .asciz "%ld"\nrest:   .asciz " %ld"'),
        "factorial": _arm("""        mov  x0, #10
        bl   fact
        mov  x1, x0
        ldr  x0, =fmt
        bl   printf""", 'fmt:    .asciz "10! = %ld\\n"', """fact:                               // fact(x0) -> x0
        stp  x29, x30, [sp, #-32]!
        str  x19, [sp, #16]
        mov  x19, x0
        mov  x0, #1
        cmp  x19, #1
        b.le 1f
        sub  x0, x19, #1
        bl   fact
        mul  x0, x0, x19
1:
        ldr  x19, [sp, #16]
        ldp  x29, x30, [sp], #32
        ret"""),
        "primes": _arm("""        mov  x19, #2                // n
        mov  x21, #0                // printed
outer:
        cmp  x19, #30
        b.gt done
        mov  x20, #2                // i
inner:
        mul  x9, x20, x20
        cmp  x9, x19
        b.gt prime
        udiv x9, x19, x20
        msub x9, x9, x20, x19       // n % i
        cbz  x9, next
        add  x20, x20, #1
        b    inner
prime:
        ldr  x0, =rest
        ldr  x1, =first
        cmp  x21, #0
        csel x0, x1, x0, eq
        mov  x1, x19
        bl   printf
        add  x21, x21, #1
next:
        add  x19, x19, #1
        b    outer
done:
        mov  w0, #10
        bl   putchar""", 'first:  .asciz "%ld"\nrest:   .asciz " %ld"'),
        "fizzbuzz": _arm("""        mov  x19, #1
loop:
        cmp  x19, #15
        b.gt done
        mov  x9, #15
        udiv x10, x19, x9
        msub x10, x10, x9, x19
        cbz  x10, p_fb
        mov  x9, #3
        udiv x10, x19, x9
        msub x10, x10, x9, x19
        cbz  x10, p_f
        mov  x9, #5
        udiv x10, x19, x9
        msub x10, x10, x9, x19
        cbz  x10, p_b
        ldr  x0, =numf
        mov  x1, x19
        bl   printf
        b    next
p_fb:
        ldr  x0, =fbuzz
        bl   puts
        b    next
p_f:
        ldr  x0, =fizz
        bl   puts
        b    next
p_b:
        ldr  x0, =buzz
        bl   puts
next:
        add  x19, x19, #1
        b    loop
done:""", 'fizz:   .asciz "Fizz"\nbuzz:   .asciz "Buzz"\nfbuzz:  .asciz "FizzBuzz"\nnumf:   .asciz "%ld\\n"'),
        "reverse": _arm("""        ldr  x0, =word
        bl   strlen
        mov  x19, x0                // i = len
loop:
        cbz  x19, done
        sub  x19, x19, #1
        ldr  x9, =word
        ldrb w0, [x9, x19]
        bl   putchar
        b    loop
done:
        mov  w0, #10
        bl   putchar""", 'word:   .asciz "nexus"'),
        "sort": _arm("""        mov  x19, #0                // i
outer:
        cmp  x19, #5
        b.ge print
        mov  x20, #0                // j
        mov  x9, #5
        sub  x21, x9, x19           // 5 - i
inner:
        cmp  x20, x21
        b.ge next_i
        ldr  x9, =arr
        add  x9, x9, x20, lsl #3
        ldp  x10, x11, [x9]
        cmp  x10, x11
        b.le no_swap
        stp  x11, x10, [x9]
no_swap:
        add  x20, x20, #1
        b    inner
next_i:
        add  x19, x19, #1
        b    outer
print:
        mov  x19, #0
ploop:
        cmp  x19, #6
        b.ge done
        ldr  x0, =rest
        ldr  x1, =first
        cmp  x19, #0
        csel x0, x1, x0, eq
        ldr  x9, =arr
        ldr  x1, [x9, x19, lsl #3]
        bl   printf
        add  x19, x19, #1
        b    ploop
done:
        mov  w0, #10
        bl   putchar""", '        .balign 8\narr:    .quad 5, 3, 8, 1, 9, 2\nfirst:  .asciz "%ld"\nrest:   .asciz " %ld"'),
        "class": _arm("""        ldr  x9, =player
        ldr  x1, [x9]               // name
        ldr  x2, [x9, #8]           // score
        ldr  x0, =fmt
        bl   printf""", '        .balign 8\nplayer: .quad name_s\n        .quad 36\nname_s: .asciz "Ada"\n'
                       'fmt:    .asciz "%s: %ld puan\\n"'),
        "file": _arm("""        ldr  x0, =fname
        ldr  x1, =wmode
        bl   fopen
        mov  x19, x0
        ldr  x0, =text
        mov  x1, x19
        bl   fputs
        mov  x0, x19
        bl   fclose
        ldr  x0, =fname
        ldr  x1, =rmode
        bl   fopen
        mov  x19, x0
        ldr  x0, =buf
        mov  x1, #64
        mov  x2, x19
        bl   fgets
        mov  x0, x19
        bl   fclose
        ldr  x0, =fmt
        ldr  x1, =buf
        bl   printf""", 'fname:  .asciz "nexus_demo.txt"\nwmode:  .asciz "w"\nrmode:  .asciz "r"\n'
                       'text:   .asciz "nexus\\n"\nfmt:    .asciz "%s"\nbuf:    .space 64'),
        "error": _arm("""        ldr  x0, =input
        add  x1, x29, #48           // endptr
        mov  x2, #10
        bl   strtol
        ldr  x9, [x29, #48]
        ldr  x10, =input
        cmp  x9, x10
        b.ne done                   // en az bir rakam okundu
        ldr  x0, =msg
        bl   puts
done:""", 'input:  .asciz "abc"\nmsg:    .asciz "Hata bulundu"'),
        "gcd": _arm("""        mov  x19, #48
        mov  x20, #18
loop:
        cbz  x20, done
        udiv x9, x19, x20
        msub x9, x9, x20, x19       // a % b
        mov  x19, x20
        mov  x20, x9
        b    loop
done:
        ldr  x0, =fmt
        mov  x1, x19
        bl   printf""", 'fmt:    .asciz "gcd(48, 18) = %ld\\n"'),
        "binsearch": _arm("""        mov  x19, #0                // low
        mov  x20, #5                // high
        mov  x21, #-1               // found
loop:
        cmp  x19, x20
        b.gt done
        add  x9, x19, x20
        asr  x9, x9, #1             // mid
        ldr  x10, =arr
        ldr  x11, [x10, x9, lsl #3]
        cmp  x11, #7
        b.eq found
        b.lt right
        sub  x20, x9, #1
        b    loop
right:
        add  x19, x9, #1
        b    loop
found:
        mov  x21, x9
done:
        ldr  x0, =fmt
        mov  x1, x21
        bl   printf""", '        .balign 8\narr:    .quad 1, 3, 5, 7, 9, 11\nfmt:    .asciz "Bulundu: indeks %ld\\n"'),
        "palindrome": _arm("""        ldr  x0, =word
        bl   strlen
        ldr  x19, =word             // left
        add  x20, x19, x0
        sub  x20, x20, #1           // right
        ldr  x21, =yes_f
loop:
        cmp  x19, x20
        b.ge print
        ldrb w9, [x19], #1
        ldrb w10, [x20], #-1
        cmp  w9, w10
        b.eq loop
        ldr  x21, =no_f
print:
        mov  x0, x21
        ldr  x1, =word
        bl   printf""", 'word:   .asciz "kayak"\nyes_f:  .asciz "%s bir palindrom\\n"\n'
                       'no_f:   .asciz "%s bir palindrom degil\\n"'),
    },
    omits={"wordcount": "Kelime sayımı için dizge bölme, karşılaştırma ve sıralama gerekir; assembly'de bu örnek "
                        "çok uzar (libc'nin strtok/strcmp/qsort'u ile ayrıca yazılmalıdır)."},
    notes={"hello": "Örnekler Linux AArch64 içindir ve libc'ye bağlanır (printf, puts, putchar).",
           "class": "Assembly'de sınıf yoktur; kayıt, bellekte yan yana duran alanlardır (işaretçi + sayı)."},
    params=(
        _arm("        mov  x19, #@A@\nloop:\n        cmp  x19, #@B@\n        b.gt done\n        ldr  x0, =fmt\n"
             "        mov  x1, x19\n        bl   printf\n        add  x19, x19, #1\n        b    loop\ndone:",
             'fmt:    .asciz "%ld\\n"'),
        _arm("        mov  x19, #@A@\n        mov  x20, #0\nloop:\n        cmp  x19, #@B@\n        b.gt done\n"
             "        add  x20, x20, x19\n        add  x19, x19, #1\n        b    loop\ndone:\n        ldr  x0, =fmt\n"
             "        mov  x1, x20\n        bl   printf", 'fmt:    .asciz "%ld\\n"'),
        _arm("        mov  x19, #@A@\nloop:\n        cmp  x19, #@B@\n        b.gt done\n        @COND@\n"
             "        ldr  x0, =fmt\n        mov  x1, x19\n        bl   printf\nskip:\n        add  x19, x19, #1\n"
             "        b    loop\ndone:", 'fmt:    .asciz "%ld\\n"'),
        _arm("        mov  x19, #@A@\n        mov  x20, #0\nloop:\n        cmp  x19, #@B@\n        b.gt done\n"
             "        @COND@\n        add  x20, x20, x19\nskip:\n        add  x19, x19, #1\n        b    loop\ndone:\n"
             "        ldr  x0, =fmt\n        mov  x1, x20\n        bl   printf", 'fmt:    .asciz "%ld\\n"'),
        "mov  x9, #@K@                // i % @K@ != 0 ise atla\n        udiv x10, x19, x9\n"
        "        msub x10, x10, x9, x19\n        cbnz x10, skip",
        "mov  x9, #@K@                // i % @K@ == 0 ise atla\n        udiv x10, x19, x9\n"
        "        msub x10, x10, x9, x19\n        cbz  x10, skip",
        "@X@\n        @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "        .data\ncount:  .quad 0\n        .bss\nbuffer: .skip 64",
        "sabit": "        .equ MAX, 100",
        "fonksiyon": "square:\n        mul  x0, x0, x0\n        ret",
        "kosul": "        cmp  x0, #0\n        b.lt negative\n        // pozitif dal\nnegative:",
        "dongu_for": "        mov  x19, #0\nloop:\n        cmp  x19, #10\n        b.ge done\n        add  x19, x19, #1\n        b    loop\ndone:",
        "liste": "arr:    .quad 1, 2, 3, 4\n        ldr  x9, =arr\n        ldr  x0, [x9, #16]   // arr[2]",
        "metin": "msg:    .asciz \"merhaba\\n\"\n        ldr  x0, =msg\n        bl   printf",
        "import": "        .global main\n        .extern printf",
    },
    keywords="mov ldr str ldp stp add sub mul udiv msub cmp b bl ret cbz cbnz csel",
    builtins="x0 x1 x19 x29 x30 sp w0 .data .text .global .asciz .quad printf",
    signatures=("stp  x29, x30", "bl   printf", "ldr  x0, =", "b.gt ", "ldp  x29, x30", "        ret"),
)

RISCV = ek(
    "riscv", "RISC-V Assembly", ("risc v", "riscv", "risc v assembly", "riscv assembly", "rv32", "rv64", "rars",
                                 "risc v asm", "riscv asm"),
    fence="riscv", year=2010, creator="UC Berkeley (Krste Asanović, Andrew Waterman, David Patterson)",
    paradigm="açık ve modüler RISC komut kümesi; temel tam sayı kümesi (I) + uzantılar (M, A, F, D, C, V)",
    typing="tipsiz (32 adet x yazmacı)",
    execution="RISC-V işlemcilerde ya da RARS/Spike/QEMU benzetiminde çalışır",
    memory="elle: .data bölümü, yığın (sp), yazmaçlar",
    used_for="açık donanım, gömülü denetleyiciler (ESP32-C3, GD32V), bilgisayar mimarisi eğitimi, araştırma",
    tooling="RARS, Spike, QEMU, GNU riscv64-linux-gnu-as, Venus",
    ext=".s", version="RV32IM / RV64GC",
    card=("RISC-V, Berkeley'de geliştirilen ve herkesin lisans ücreti ödemeden kullanabildiği açık bir işlemci "
          "komut kümesidir. Küçük bir temel tam sayı kümesine (RV32I/RV64I) çarpma (M), kayan nokta (F/D), "
          "sıkıştırılmış komut (C) ve vektör (V) gibi uzantılar eklenir. Yazmaçların ABI adları vardır: t0-t6 "
          "geçici, s0-s11 korunan, a0-a7 argüman, ra dönüş adresi, sp yığın. RARS benzeticisinde `ecall` ile a7'deki "
          "numaraya göre ekrana yazılır (1 sayı, 4 dizge, 11 karakter, 10 çıkış)."),
    pitfalls=("Dallanma komutları anlık sayı almaz: `beq t0, 10, x` yazılamaz, önce `li t6, 10` ile yazmaca yükle.",
              "`mul`, `rem`, `div` M uzantısı ister; RV32I tek başına çarpma yapamaz.",
              "Sistem çağrıları ortama özeldir: RARS'ta a7'ye çağrı numarası yazılıp `ecall` çalıştırılır, Linux numaraları farklıdır.",
              "`call`/`ret` sözde komutlardır; iç içe çağrılarda ra'yı yığına kaydet."),
    run_cmd="java -jar rars.jar nc main.s", toolchain="RARS (RISC-V benzeticisi)", comment="#",
    snippets={
        "hello": _rv("        li   a7, 4\n        la   a0, msg\n        ecall", r'msg:    .asciz "Merhaba, nexus!\n"'),
        "fibonacci": _rv("""        li   t0, 0
        li   t1, 1
        li   t2, 0
        li   t6, 10
loop:
        beq  t2, t6, done
        beqz t2, nosp
        li   a7, 11
        li   a0, 32
        ecall
nosp:
        li   a7, 1
        mv   a0, t0
        ecall
        add  t3, t0, t1
        mv   t0, t1
        mv   t1, t3
        addi t2, t2, 1
        j    loop
done:
        li   a7, 11
        li   a0, 10
        ecall"""),
        "factorial": _rv("""        li   a0, 10
        jal  fact
        mv   s0, a0
        li   a7, 4
        la   a0, msg
        ecall
        li   a7, 1
        mv   a0, s0
        ecall
        li   a7, 11
        li   a0, 10
        ecall""", 'msg:    .asciz "10! = "', """fact:                           # fact(a0) -> a0
        addi sp, sp, -8
        sw   ra, 4(sp)
        sw   a0, 0(sp)
        li   t0, 1
        bgt  a0, t0, recurse
        li   a0, 1
        j    fact_end
recurse:
        addi a0, a0, -1
        jal  fact
        lw   t1, 0(sp)
        mul  a0, a0, t1
fact_end:
        lw   ra, 4(sp)
        addi sp, sp, 8
        ret"""),
        "primes": _rv("""        li   s0, 2                  # n
        li   s2, 0                  # printed
        li   s3, 30
outer:
        bgt  s0, s3, done
        li   s1, 2                  # i
inner:
        mul  t0, s1, s1
        bgt  t0, s0, prime
        rem  t1, s0, s1
        beqz t1, next
        addi s1, s1, 1
        j    inner
prime:
        beqz s2, nosp
        li   a7, 11
        li   a0, 32
        ecall
nosp:
        li   a7, 1
        mv   a0, s0
        ecall
        addi s2, s2, 1
next:
        addi s0, s0, 1
        j    outer
done:
        li   a7, 11
        li   a0, 10
        ecall"""),
        "fizzbuzz": _rv("""        li   s0, 1
        li   s1, 15
        li   s2, 3
        li   s3, 5
loop:
        bgt  s0, s1, done
        rem  t0, s0, s2
        rem  t1, s0, s3
        bnez t0, chk5
        li   a7, 4
        la   a0, fizz
        ecall
chk5:
        bnez t1, chknum
        li   a7, 4
        la   a0, buzz
        ecall
chknum:
        beqz t0, endl
        beqz t1, endl
        li   a7, 1
        mv   a0, s0
        ecall
endl:
        li   a7, 11
        li   a0, 10
        ecall
        addi s0, s0, 1
        j    loop
done:""", 'fizz:   .asciz "Fizz"\nbuzz:   .asciz "Buzz"'),
        "reverse": _rv("""        la   t0, str
        mv   t1, t0
find:
        lb   t2, 0(t1)
        beqz t2, back
        addi t1, t1, 1
        j    find
back:
        addi t1, t1, -1
        blt  t1, t0, done
        lb   a0, 0(t1)
        li   a7, 11
        ecall
        j    back
done:
        li   a0, 10
        li   a7, 11
        ecall""", 'str:    .asciz "nexus"'),
        "sort": _rv("""        li   s0, 6                  # n
        li   t0, 0                  # i
outer:
        addi t6, s0, -1
        bge  t0, t6, print
        li   t1, 0                  # j
inner:
        sub  t6, s0, t0
        addi t6, t6, -1
        bge  t1, t6, next_i
        la   t2, arr
        slli t3, t1, 2
        add  t2, t2, t3
        lw   t4, 0(t2)
        lw   t5, 4(t2)
        ble  t4, t5, no_swap
        sw   t5, 0(t2)
        sw   t4, 4(t2)
no_swap:
        addi t1, t1, 1
        j    inner
next_i:
        addi t0, t0, 1
        j    outer
print:
        li   t0, 0
        la   t2, arr
ploop:
        beq  t0, s0, done
        beqz t0, nosp
        li   a7, 11
        li   a0, 32
        ecall
nosp:
        lw   a0, 0(t2)
        li   a7, 1
        ecall
        addi t2, t2, 4
        addi t0, t0, 1
        j    ploop
done:
        li   a7, 11
        li   a0, 10
        ecall""", 'arr:    .word 5, 3, 8, 1, 9, 2'),
        "class": _rv("""        li   a7, 4
        la   a0, name
        ecall
        li   a7, 4
        la   a0, sep
        ecall
        li   a7, 1
        lw   a0, score
        ecall
        li   a7, 4
        la   a0, tail
        ecall""", r"""score:  .word 36
name:   .asciz "Ada"
sep:    .asciz ": "
tail:   .asciz " puan\n""" '"'),
        "file": _rv("""        li   a7, 1024               # open
        la   a0, fname
        li   a1, 1                  # write
        ecall
        mv   s0, a0
        li   a7, 64                 # write
        mv   a0, s0
        la   a1, text
        li   a2, 6
        ecall
        li   a7, 57                 # close
        mv   a0, s0
        ecall
        li   a7, 1024
        la   a0, fname
        li   a1, 0                  # read
        ecall
        mv   s0, a0
        li   a7, 63                 # read
        mv   a0, s0
        la   a1, buf
        li   a2, 31
        ecall
        li   a7, 57
        mv   a0, s0
        ecall
        li   a7, 4
        la   a0, buf
        ecall""", r"""fname:  .asciz "nexus_demo.txt"
text:   .asciz "nexus\n"
buf:    .space 32"""),
        "error": _rv("""        la   t0, input
        li   t3, 48
        li   t4, 57
check:
        lb   t1, 0(t0)
        beqz t1, valid
        blt  t1, t3, invalid
        bgt  t1, t4, invalid
        addi t0, t0, 1
        j    check
invalid:
        li   a7, 4
        la   a0, msg
        ecall
valid:""", r"""input:  .asciz "abc"
msg:    .asciz "Hata bulundu\n""" '"'),
        "gcd": _rv("""        li   t0, 48
        li   t1, 18
loop:
        beqz t1, done
        rem  t2, t0, t1
        mv   t0, t1
        mv   t1, t2
        j    loop
done:
        li   a7, 4
        la   a0, msg
        ecall
        li   a7, 1
        mv   a0, t0
        ecall
        li   a7, 11
        li   a0, 10
        ecall""", 'msg:    .asciz "gcd(48, 18) = "'),
        "binsearch": _rv("""        li   t0, 0                  # low
        li   t1, 5                  # high
        li   t5, -1                 # found
        li   t6, 7                  # target
loop:
        bgt  t0, t1, done
        add  t2, t0, t1
        srai t2, t2, 1              # mid
        la   t3, arr
        slli t4, t2, 2
        add  t3, t3, t4
        lw   t4, 0(t3)
        beq  t4, t6, found
        blt  t4, t6, right
        addi t1, t2, -1
        j    loop
right:
        addi t0, t2, 1
        j    loop
found:
        mv   t5, t2
done:
        li   a7, 4
        la   a0, msg
        ecall
        li   a7, 1
        mv   a0, t5
        ecall
        li   a7, 11
        li   a0, 10
        ecall""", 'arr:    .word 1, 3, 5, 7, 9, 11\nmsg:    .asciz "Bulundu: indeks "'),
        "palindrome": _rv("""        la   t0, word
        mv   t1, t0
find_end:
        lb   t2, 1(t1)
        beqz t2, compare
        addi t1, t1, 1
        j    find_end
compare:
        bge  t0, t1, is_pal
        lb   t2, 0(t0)
        lb   t3, 0(t1)
        bne  t2, t3, not_pal
        addi t0, t0, 1
        addi t1, t1, -1
        j    compare
is_pal:
        la   t4, yes_s
        j    print
not_pal:
        la   t4, no_s
print:
        li   a7, 4
        la   a0, word
        ecall
        li   a7, 4
        mv   a0, t4
        ecall""", r"""word:   .asciz "kayak"
yes_s:  .asciz " bir palindrom\n"
no_s:   .asciz " bir palindrom degil\n""" '"'),
    },
    omits={"wordcount": "Kelime sayımı için dizge bölme, karşılaştırma ve sıralama gerekir; kütüphanesiz RISC-V'de "
                        "bu örnek yüzlerce satıra çıkar."},
    notes={"file": "Dosya çağrıları (1024 aç, 63 oku, 64 yaz, 57 kapat) RARS'a özeldir.",
           "class": "Assembly'de sınıf yoktur; kayıt, bellekte yan yana duran alanlardır."},
    params=(
        _rv("        li   s0, @A@\n        li   s1, @B@\nloop:\n        bgt  s0, s1, done\n        li   a7, 1\n"
            "        mv   a0, s0\n        ecall\n        li   a7, 11\n        li   a0, 10\n        ecall\n"
            "        addi s0, s0, 1\n        j    loop\ndone:"),
        _rv("        li   s0, @A@\n        li   s1, @B@\n        li   s2, 0\nloop:\n        bgt  s0, s1, done\n"
            "        add  s2, s2, s0\n        addi s0, s0, 1\n        j    loop\ndone:\n        li   a7, 1\n"
            "        mv   a0, s2\n        ecall\n        li   a7, 11\n        li   a0, 10\n        ecall"),
        _rv("        li   s0, @A@\n        li   s1, @B@\nloop:\n        bgt  s0, s1, done\n        @COND@\n"
            "        li   a7, 1\n        mv   a0, s0\n        ecall\n        li   a7, 11\n        li   a0, 10\n"
            "        ecall\nskip:\n        addi s0, s0, 1\n        j    loop\ndone:"),
        _rv("        li   s0, @A@\n        li   s1, @B@\n        li   s2, 0\nloop:\n        bgt  s0, s1, done\n"
            "        @COND@\n        add  s2, s2, s0\nskip:\n        addi s0, s0, 1\n        j    loop\ndone:\n"
            "        li   a7, 1\n        mv   a0, s2\n        ecall\n        li   a7, 11\n        li   a0, 10\n        ecall"),
        "li   t6, @K@                # i % @K@ != 0 ise atla\n        rem  t5, s0, t6\n        bnez t5, skip",
        "li   t6, @K@                # i % @K@ == 0 ise atla\n        rem  t5, s0, t6\n        beqz t5, skip",
        "@X@\n        @Y@"),
    syntax={
        "yorum": "# satır yorumu\nli t0, 5     # satır sonu yorumu",
        "degisken": "        .data\ncount:  .word 0\nbuffer: .space 64",
        "sabit": "        .eqv MAX, 100",
        "fonksiyon": "square:\n        mul  a0, a0, a0\n        ret",
        "kosul": "        bltz a0, negative\n        # pozitif dal\nnegative:",
        "dongu_for": "        li   t0, 0\n        li   t1, 10\nloop:\n        bge  t0, t1, done\n        addi t0, t0, 1\n        j    loop\ndone:",
        "liste": "arr:    .word 1, 2, 3, 4\n        la   t0, arr\n        lw   t1, 8(t0)      # arr[2]",
        "metin": "msg:    .asciz \"merhaba\\n\"\n        li   a7, 4\n        la   a0, msg\n        ecall",
        "giris": "        li   a7, 5           # ReadInt\n        ecall\n        mv   t0, a0",
    },
    keywords="li la lw sw lb mv add addi sub mul rem beq bne bgt blt j jal ret ecall",
    builtins="a0 a7 t0 s0 sp ra zero .data .text .globl .asciz .word .space",
    signatures=("ecall", "li   a7, ", "la   a0, ", ".asciz", "addi ", "mv   a0, "),
)

PACKS = table(VHDL, VERILOG, GLSL, ARDUINO, PROCESSING, PAWN, MQL5, MIPS, ARMASM, RISCV)
