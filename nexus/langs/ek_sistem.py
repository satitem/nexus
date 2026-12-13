"""Ek diller — sistem ve uygulama dilleri: Ada, COBOL, D, Objective-C, Odin, V, Delphi, Mojo, Crystal, Vala."""

from __future__ import annotations

from ._ek import ek, table

_ADA_TRIM = "with Ada.Strings.Fixed; use Ada.Strings.Fixed;\nwith Ada.Strings; use Ada.Strings;\n"

ADA = ek(
    "ada", "Ada", ("ada dili", "ada programlama", "ada 2012", "ada 2022", "gnat", "spark ada"), ("ada",),
    year=1983, creator="Jean Ichbiah liderliğinde CII Honeywell Bull ekibi (ABD Savunma Bakanlığı için)",
    paradigm="yapısal, emredici, nesne yönelimli (tagged tipler), eşzamanlı (task), sözleşmeli programlama",
    typing="statik, güçlü ve isimsel; alt tipler ve aralık kısıtları çalışma anında denetlenir",
    execution="derlenir (GNAT, GCC arka ucu) — yerel makine kodu",
    memory="elle (new/Unchecked_Deallocation) + yığın; kapsam ve erişim kuralları sarkan işaretçiyi önler",
    used_for="havacılık, raylı sistemler, savunma, uydu ve güvenlik-kritik gömülü yazılım",
    tooling="GNAT (gnatmake, gprbuild), Alire (paket yöneticisi), GNAT Studio, SPARK (biçimsel doğrulama)",
    ext=".adb", version="Ada 2012 (GNAT)",
    card=("Ada, ABD Savunma Bakanlığı'nın binlerce dili tek dilde toplama ihtiyacıyla 1983'te standartlaşan, "
          "güvenilirliği öne alan bir dildir. Güçlü tip sistemi, aralık kısıtlı alt tipler, paketler ve "
          "yerleşik eşzamanlılık (task, protected nesneler) sunar; hatalar çoğu zaman derlemede yakalanır. "
          "Uçak, tren sinyalizasyonu ve uydu yazılımlarında kullanılır; SPARK alt kümesiyle kodun hatasızlığı "
          "matematiksel olarak kanıtlanabilir."),
    pitfalls=("`Integer'Image (5)` başına boşluk koyar (\" 5\"); `Ada.Strings.Fixed.Trim (..., Left)` ile kırp.",
              "Ada büyük/küçük harf duyarsızdır ama `=` karşılaştırma, `:=` atamadır; `/=` 'eşit değil' demektir.",
              "Dizilerin sınırları tipte belirlenir: `(1, 3, 5)` toplu değeri `Positive` indeksliyse 1'den başlar.",
              "Tam sayı taşması ve aralık dışı değer `Constraint_Error` fırlatır; sessizce sarmaz."),
    run_cmd="gnatmake main.adb && ./main", toolchain="GNAT (GCC Ada derleyicisi)", comment="--", index_base=1,
    snippets={
        "hello": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
begin
   Put_Line ("Merhaba, nexus!");
end Main;''',
        "fibonacci": r'''with Ada.Text_IO; use Ada.Text_IO;
''' + _ADA_TRIM + r'''
procedure Main is
   A : Natural := 0;
   B : Natural := 1;
   T : Natural;
begin
   for I in 1 .. 10 loop
      if I > 1 then
         Put (" ");
      end if;
      Put (Trim (Integer'Image (A), Left));
      T := A + B;
      A := B;
      B := T;
   end loop;
   New_Line;
end Main;''',
        "factorial": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
   function Factorial (N : Natural) return Long_Long_Integer is
   begin
      if N <= 1 then
         return 1;
      end if;
      return Long_Long_Integer (N) * Factorial (N - 1);
   end Factorial;
begin
   Put_Line ("10! =" & Long_Long_Integer'Image (Factorial (10)));
end Main;''',
        "primes": r'''with Ada.Text_IO; use Ada.Text_IO;
''' + _ADA_TRIM + r'''
procedure Main is
   function Is_Prime (N : Positive) return Boolean is
      I : Positive := 2;
   begin
      if N < 2 then
         return False;
      end if;
      while I * I <= N loop
         if N mod I = 0 then
            return False;
         end if;
         I := I + 1;
      end loop;
      return True;
   end Is_Prime;
   First : Boolean := True;
begin
   for N in 2 .. 30 loop
      if Is_Prime (N) then
         if not First then
            Put (" ");
         end if;
         Put (Trim (Integer'Image (N), Left));
         First := False;
      end if;
   end loop;
   New_Line;
end Main;''',
        "fizzbuzz": r'''with Ada.Text_IO; use Ada.Text_IO;
''' + _ADA_TRIM + r'''
procedure Main is
begin
   for I in 1 .. 15 loop
      if I mod 15 = 0 then
         Put_Line ("FizzBuzz");
      elsif I mod 3 = 0 then
         Put_Line ("Fizz");
      elsif I mod 5 = 0 then
         Put_Line ("Buzz");
      else
         Put_Line (Trim (Integer'Image (I), Left));
      end if;
   end loop;
end Main;''',
        "reverse": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
   Text   : constant String := "nexus";
   Result : String (Text'Range);
begin
   for I in Text'Range loop
      Result (Text'Last - I + Text'First) := Text (I);
   end loop;
   Put_Line (Result);
end Main;''',
        "sort": r'''with Ada.Text_IO; use Ada.Text_IO;
with Ada.Containers.Generic_Array_Sort;
''' + _ADA_TRIM + r'''
procedure Main is
   type Int_Array is array (Positive range <>) of Integer;
   procedure Sort is new Ada.Containers.Generic_Array_Sort (Positive, Integer, Int_Array);
   Numbers : Int_Array := (5, 3, 8, 1, 9, 2);
begin
   Sort (Numbers);
   for I in Numbers'Range loop
      Put (Trim (Integer'Image (Numbers (I)), Left));
      if I < Numbers'Last then
         Put (" ");
      end if;
   end loop;
   New_Line;
end Main;''',
        "wordcount": r'''with Ada.Text_IO; use Ada.Text_IO;
with Ada.Containers.Indefinite_Ordered_Maps;

procedure Main is
   package Counts is new Ada.Containers.Indefinite_Ordered_Maps (String, Natural);
   use Counts;
   Text  : constant String := "elma armut elma kiraz armut elma";
   Map   : Counts.Map;
   Start : Positive := Text'First;

   procedure Add (Word : String) is
   begin
      if Map.Contains (Word) then
         Map.Replace (Word, Map.Element (Word) + 1);
      else
         Map.Insert (Word, 1);
      end if;
   end Add;
begin
   for I in Text'Range loop
      if Text (I) = ' ' then
         Add (Text (Start .. I - 1));
         Start := I + 1;
      end if;
   end loop;
   Add (Text (Start .. Text'Last));
   --  Ordered_Maps anahtarları sıralı tutar.
   for C in Map.Iterate loop
      Put_Line (Key (C) & ":" & Natural'Image (Element (C)));
   end loop;
end Main;''',
        "class": r'''with Ada.Text_IO; use Ada.Text_IO;
with Ada.Strings.Unbounded; use Ada.Strings.Unbounded;

procedure Main is
   package Players is
      type Player is tagged record
         Name  : Unbounded_String;
         Score : Natural;
      end record;
      function Describe (P : Player) return String;
   end Players;

   package body Players is
      function Describe (P : Player) return String is
      begin
         return To_String (P.Name) & ":" & Natural'Image (P.Score) & " puan";
      end Describe;
   end Players;

   use Players;
   P : constant Player := (Name => To_Unbounded_String ("Ada"), Score => 36);
begin
   Put_Line (P.Describe);
end Main;''',
        "file": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
   F : File_Type;
begin
   Create (F, Out_File, "nexus_demo.txt");
   Put_Line (F, "nexus");
   Close (F);
   Open (F, In_File, "nexus_demo.txt");
   Put_Line (Get_Line (F));
   Close (F);
end Main;''',
        "error": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
   N : Integer;
begin
   N := Integer'Value ("abc");
   Put_Line (Integer'Image (N));
exception
   when Constraint_Error =>
      Put_Line ("Hata bulundu");
end Main;''',
        "gcd": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
   function Gcd (A, B : Natural) return Natural is
      X : Natural := A;
      Y : Natural := B;
      T : Natural;
   begin
      while Y /= 0 loop
         T := X mod Y;
         X := Y;
         Y := T;
      end loop;
      return X;
   end Gcd;
begin
   Put_Line ("gcd(48, 18) =" & Natural'Image (Gcd (48, 18)));
end Main;''',
        "binsearch": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
   type Int_Array is array (Positive range <>) of Integer;
   Data   : constant Int_Array := (1, 3, 5, 7, 9, 11);
   Target : constant Integer := 7;
   Low    : Integer := Data'First;
   High   : Integer := Data'Last;
   Mid    : Integer;
begin
   while Low <= High loop
      Mid := (Low + High) / 2;
      if Data (Mid) = Target then
         Put_Line ("Bulundu: indeks" & Integer'Image (Mid));
         return;
      elsif Data (Mid) < Target then
         Low := Mid + 1;
      else
         High := Mid - 1;
      end if;
   end loop;
   Put_Line ("Bulunamadi");
end Main;''',
        "palindrome": r'''with Ada.Text_IO; use Ada.Text_IO;

procedure Main is
   Word : constant String := "kayak";
   Ok   : Boolean := True;
begin
   for I in Word'Range loop
      if Word (I) /= Word (Word'Last - I + Word'First) then
         Ok := False;
      end if;
   end loop;
   if Ok then
      Put_Line (Word & " bir palindrom");
   else
      Put_Line (Word & " bir palindrom degil");
   end if;
end Main;''',
    },
    params=(
        "with Ada.Text_IO; use Ada.Text_IO;\n" + _ADA_TRIM + "\nprocedure Main is\nbegin\n"
        "   for I in @A@ .. @B@ loop\n      Put_Line (Trim (Integer'Image (I), Left));\n   end loop;\nend Main;",
        "with Ada.Text_IO; use Ada.Text_IO;\n" + _ADA_TRIM + "\nprocedure Main is\n"
        "   Total : Long_Long_Integer := 0;\nbegin\n   for I in @A@ .. @B@ loop\n"
        "      Total := Total + Long_Long_Integer (I);\n   end loop;\n"
        "   Put_Line (Trim (Long_Long_Integer'Image (Total), Left));\nend Main;",
        "with Ada.Text_IO; use Ada.Text_IO;\n" + _ADA_TRIM + "\nprocedure Main is\nbegin\n"
        "   for I in @A@ .. @B@ loop\n      if @COND@ then\n         Put_Line (Trim (Integer'Image (I), Left));\n"
        "      end if;\n   end loop;\nend Main;",
        "with Ada.Text_IO; use Ada.Text_IO;\n" + _ADA_TRIM + "\nprocedure Main is\n"
        "   Total : Long_Long_Integer := 0;\nbegin\n   for I in @A@ .. @B@ loop\n      if @COND@ then\n"
        "         Total := Total + Long_Long_Integer (I);\n      end if;\n   end loop;\n"
        "   Put_Line (Trim (Long_Long_Integer'Image (Total), Left));\nend Main;",
        "I mod @K@ = 0", "I mod @K@ /= 0", "(@X@) and then (@Y@)"),
    syntax={
        "yorum": "--  Ada'da yalnızca satır yorumu vardır",
        "degisken": "Count : Integer := 0;",
        "sabit": "Max_Size : constant Positive := 100;",
        "fonksiyon": "function Square (X : Integer) return Integer is\nbegin\n   return X * X;\nend Square;",
        "kosul": "if X > 0 then\n   Put_Line (\"pozitif\");\nelsif X = 0 then\n   Put_Line (\"sifir\");\nelse\n   Put_Line (\"negatif\");\nend if;",
        "dongu_for": "for I in 1 .. 10 loop\n   Put_Line (Integer'Image (I));\nend loop;",
        "dongu_while": "while N > 0 loop\n   N := N - 1;\nend loop;",
        "liste": "type Int_Array is array (Positive range <>) of Integer;\nA : Int_Array := (1, 2, 3);",
        "sinif": "type Shape is tagged record\n   X, Y : Float;\nend record;\nfunction Area (S : Shape) return Float;",
        "hata": "begin\n   N := Integer'Value (S);\nexception\n   when Constraint_Error =>\n      Put_Line (\"gecersiz\");\nend;",
        "import": "with Ada.Text_IO; use Ada.Text_IO;",
        "giris": "Line : constant String := Get_Line;",
    },
    keywords="procedure function package body begin end loop then elsif exception when is return tagged "
             "record subtype constant renames generic task protected entry",
    builtins="Put_Line Get_Line New_Line Integer Natural Positive Boolean String Float Character "
             "Constraint_Error Unbounded_String Image Value",
    signatures=("with Ada.Text_IO", "procedure Main is", "end loop;", "Put_Line (", "'Image ("),
)

COBOL = ek(
    "cobol", "COBOL", ("cobol", "gnucobol", "open cobol", "cobol 85", "cobol dili"),
    year=1959, creator="CODASYL komitesi (Grace Hopper'ın FLOW-MATIC çalışmasından esinle)",
    paradigm="emredici, prosedürel; COBOL 2002'den beri nesne yönelimli eklentiler",
    typing="statik; veriler PIC (resim) dizgeleriyle alan alan tanımlanır (ondalık sabit noktalı sayılar)",
    execution="derlenir (GnuCOBOL C'ye çevirip derler; IBM Enterprise COBOL ana bilgisayarda)",
    memory="statik: tüm veri DATA DIVISION'da önceden ayrılır",
    used_for="bankacılık, sigorta, kamu ve ana bilgisayar (mainframe) toplu iş ve hareket sistemleri",
    tooling="GnuCOBOL (cobc), IBM Enterprise COBOL, Micro Focus Visual COBOL, JCL ile toplu iş",
    ext=".cob", version="GnuCOBOL 3 (serbest biçim, -free)",
    card=("COBOL (COmmon Business-Oriented Language), 1959'da iş uygulamaları için İngilizceye benzeyen bir "
          "sözdizimiyle tasarlandı. Program IDENTIFICATION, ENVIRONMENT, DATA ve PROCEDURE bölümlerinden "
          "oluşur; veriler PIC tanımlarıyla alan alan ve ondalık hassasiyetle tutulur. Bugün hâlâ bankaların "
          "ve kamu kurumlarının ana bilgisayarlarında milyarlarca satır COBOL çalışır; GnuCOBOL ile her "
          "platformda derlenebilir."),
    pitfalls=("Sayısal alanlar baştaki sıfırlarla yazılır (PIC 9(3) → \"007\"); `PIC Z(8)9` düzenli alana taşıyıp `FUNCTION TRIM` kullan.",
              "Klasik sabit biçimde 7. sütun gösterge, kod 8-72. sütunlar arasıdır; serbest biçim için `cobc -free` gerekir.",
              "Her cümle nokta ile biter; yanlış yerde unutulan bir nokta IF bloğunu erkenden kapatır — `END-IF` kullan.",
              "PIC alanı taşan değeri sessizce keser; `ON SIZE ERROR` ile yakala."),
    run_cmd="cobc -x -free main.cob && ./main", toolchain="GnuCOBOL (cobc)", comment="*>", index_base=1,
    snippets={
        "hello": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
PROCEDURE DIVISION.
    DISPLAY "Merhaba, nexus!".
    STOP RUN.''',
        "fibonacci": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A       PIC 9(9) VALUE 0.
01 B       PIC 9(9) VALUE 1.
01 T       PIC 9(9).
01 I       PIC 99.
01 OUT-NUM PIC Z(8)9.
PROCEDURE DIVISION.
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 10
        IF I > 1
            DISPLAY " " WITH NO ADVANCING
        END-IF
        MOVE A TO OUT-NUM
        DISPLAY FUNCTION TRIM(OUT-NUM) WITH NO ADVANCING
        COMPUTE T = A + B
        MOVE B TO A
        MOVE T TO B
    END-PERFORM
    DISPLAY SPACE
    STOP RUN.''',
        "factorial": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N       PIC 99 VALUE 10.
01 I       PIC 99.
01 RESULT  PIC 9(18) VALUE 1.
01 OUT-NUM PIC Z(17)9.
PROCEDURE DIVISION.
    PERFORM FACTORIAL
    MOVE RESULT TO OUT-NUM
    DISPLAY "10! = " FUNCTION TRIM(OUT-NUM)
    STOP RUN.
FACTORIAL.
    PERFORM VARYING I FROM 2 BY 1 UNTIL I > N
        MULTIPLY I BY RESULT
    END-PERFORM.''',
        "primes": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N         PIC 99.
01 D         PIC 99.
01 IS-PRIME  PIC 9.
01 FIRST-ONE PIC 9 VALUE 1.
01 OUT-NUM   PIC Z9.
PROCEDURE DIVISION.
    PERFORM VARYING N FROM 2 BY 1 UNTIL N > 30
        MOVE 1 TO IS-PRIME
        PERFORM VARYING D FROM 2 BY 1 UNTIL D * D > N
            IF FUNCTION MOD(N, D) = 0
                MOVE 0 TO IS-PRIME
            END-IF
        END-PERFORM
        IF IS-PRIME = 1
            IF FIRST-ONE = 0
                DISPLAY " " WITH NO ADVANCING
            END-IF
            MOVE N TO OUT-NUM
            DISPLAY FUNCTION TRIM(OUT-NUM) WITH NO ADVANCING
            MOVE 0 TO FIRST-ONE
        END-IF
    END-PERFORM
    DISPLAY SPACE
    STOP RUN.''',
        "fizzbuzz": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 I       PIC 99.
01 OUT-NUM PIC Z9.
PROCEDURE DIVISION.
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 15
        EVALUATE TRUE
            WHEN FUNCTION MOD(I, 15) = 0
                DISPLAY "FizzBuzz"
            WHEN FUNCTION MOD(I, 3) = 0
                DISPLAY "Fizz"
            WHEN FUNCTION MOD(I, 5) = 0
                DISPLAY "Buzz"
            WHEN OTHER
                MOVE I TO OUT-NUM
                DISPLAY FUNCTION TRIM(OUT-NUM)
        END-EVALUATE
    END-PERFORM
    STOP RUN.''',
        "reverse": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 TEXT-IN PIC X(5) VALUE "nexus".
PROCEDURE DIVISION.
    DISPLAY FUNCTION REVERSE(TEXT-IN)
    STOP RUN.''',
        "sort": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 NUMS-INIT PIC X(6) VALUE "538192".
01 NUMS REDEFINES NUMS-INIT.
   05 NUM PIC 9 OCCURS 6 TIMES.
01 I   PIC 9.
01 J   PIC 9.
01 TMP PIC 9.
PROCEDURE DIVISION.
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 5
        PERFORM VARYING J FROM 1 BY 1 UNTIL J > 6 - I
            IF NUM(J) > NUM(J + 1)
                MOVE NUM(J) TO TMP
                MOVE NUM(J + 1) TO NUM(J)
                MOVE TMP TO NUM(J + 1)
            END-IF
        END-PERFORM
    END-PERFORM
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 6
        IF I > 1
            DISPLAY " " WITH NO ADVANCING
        END-IF
        DISPLAY NUM(I) WITH NO ADVANCING
    END-PERFORM
    DISPLAY SPACE
    STOP RUN.''',
        "wordcount": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 TEXT-IN PIC X(60) VALUE "elma armut elma kiraz armut elma".
01 PTR     PIC 99 VALUE 1.
01 WORD    PIC X(20).
01 N       PIC 99 VALUE 0.
01 I       PIC 99.
01 J       PIC 99.
01 FOUND   PIC 9.
01 WORDS.
   05 ENTRY-W OCCURS 10 TIMES.
      10 W-NAME  PIC X(20).
      10 W-COUNT PIC 99.
01 TMP-W.
   05 TMP-NAME  PIC X(20).
   05 TMP-COUNT PIC 99.
01 OUT-NUM PIC Z9.
PROCEDURE DIVISION.
    PERFORM UNTIL PTR > FUNCTION LENGTH(FUNCTION TRIM(TEXT-IN))
        MOVE SPACES TO WORD
        UNSTRING TEXT-IN DELIMITED BY ALL SPACE INTO WORD WITH POINTER PTR
        MOVE 0 TO FOUND
        PERFORM VARYING J FROM 1 BY 1 UNTIL J > N
            IF W-NAME(J) = WORD
                ADD 1 TO W-COUNT(J)
                MOVE 1 TO FOUND
            END-IF
        END-PERFORM
        IF FOUND = 0
            ADD 1 TO N
            MOVE WORD TO W-NAME(N)
            MOVE 1 TO W-COUNT(N)
        END-IF
    END-PERFORM
    PERFORM VARYING I FROM 1 BY 1 UNTIL I >= N
        PERFORM VARYING J FROM 1 BY 1 UNTIL J > N - I
            IF W-NAME(J) > W-NAME(J + 1)
                MOVE ENTRY-W(J) TO TMP-W
                MOVE ENTRY-W(J + 1) TO ENTRY-W(J)
                MOVE TMP-W TO ENTRY-W(J + 1)
            END-IF
        END-PERFORM
    END-PERFORM
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > N
        MOVE W-COUNT(I) TO OUT-NUM
        DISPLAY FUNCTION TRIM(W-NAME(I)) ": " FUNCTION TRIM(OUT-NUM)
    END-PERFORM
    STOP RUN.''',
        "class": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
*> Grup kaydı "tip", paragraf "metot" görevi görür.
01 PLAYER.
   05 PLAYER-NAME  PIC X(10) VALUE "Ada".
   05 PLAYER-SCORE PIC 99    VALUE 36.
PROCEDURE DIVISION.
    PERFORM DESCRIBE
    STOP RUN.
DESCRIBE.
    DISPLAY FUNCTION TRIM(PLAYER-NAME) ": " PLAYER-SCORE " puan".''',
        "file": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT DEMO-FILE ASSIGN TO "nexus_demo.txt"
        ORGANIZATION IS LINE SEQUENTIAL.
DATA DIVISION.
FILE SECTION.
FD DEMO-FILE.
01 DEMO-LINE PIC X(20).
PROCEDURE DIVISION.
    OPEN OUTPUT DEMO-FILE
    MOVE "nexus" TO DEMO-LINE
    WRITE DEMO-LINE
    CLOSE DEMO-FILE
    OPEN INPUT DEMO-FILE
    READ DEMO-FILE
    CLOSE DEMO-FILE
    DISPLAY FUNCTION TRIM(DEMO-LINE)
    STOP RUN.''',
        "error": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
PROCEDURE DIVISION.
*> TEST-NUMVAL geçersiz metinde ilk hatalı karakterin yerini döndürür.
    IF FUNCTION TEST-NUMVAL("abc") NOT = 0
        DISPLAY "Hata bulundu"
    ELSE
        DISPLAY FUNCTION NUMVAL("abc")
    END-IF
    STOP RUN.''',
        "gcd": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A       PIC 999 VALUE 48.
01 B       PIC 999 VALUE 18.
01 T       PIC 999.
01 OUT-NUM PIC ZZ9.
PROCEDURE DIVISION.
    PERFORM UNTIL B = 0
        MOVE FUNCTION MOD(A, B) TO T
        MOVE B TO A
        MOVE T TO B
    END-PERFORM
    MOVE A TO OUT-NUM
    DISPLAY "gcd(48, 18) = " FUNCTION TRIM(OUT-NUM)
    STOP RUN.''',
        "binsearch": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 DATA-INIT PIC X(12) VALUE "010305070911".
01 DATA-TAB REDEFINES DATA-INIT.
   05 ITEM PIC 99 OCCURS 6 TIMES.
01 TARGET  PIC 99 VALUE 7.
01 LOW-I   PIC 9 VALUE 1.
01 HIGH-I  PIC 9 VALUE 6.
01 MID-I   PIC 9.
01 FOUND-I PIC 9 VALUE 0.
PROCEDURE DIVISION.
    PERFORM UNTIL LOW-I > HIGH-I OR FOUND-I > 0
        COMPUTE MID-I = (LOW-I + HIGH-I) / 2
        EVALUATE TRUE
            WHEN ITEM(MID-I) = TARGET
                MOVE MID-I TO FOUND-I
            WHEN ITEM(MID-I) < TARGET
                COMPUTE LOW-I = MID-I + 1
            WHEN OTHER
                COMPUTE HIGH-I = MID-I - 1
        END-EVALUATE
    END-PERFORM
    DISPLAY "Bulundu: indeks " FOUND-I
    STOP RUN.''',
        "palindrome": r'''IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 WORD PIC X(5) VALUE "kayak".
PROCEDURE DIVISION.
    IF WORD = FUNCTION REVERSE(WORD)
        DISPLAY FUNCTION TRIM(WORD) " bir palindrom"
    ELSE
        DISPLAY FUNCTION TRIM(WORD) " bir palindrom degil"
    END-IF
    STOP RUN.''',
    },
    notes={"class": "GnuCOBOL nesne yönelimli COBOL'u (CLASS-ID) desteklemez; grup kaydı + paragraf kullanıldı.",
           "error": "COBOL'da istisna yerine durum denetimi (TEST-NUMVAL, ON SIZE ERROR, FILE STATUS) kullanılır."},
    params=(
        "IDENTIFICATION DIVISION.\nPROGRAM-ID. MAIN.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n"
        "01 I       PIC S9(9).\n01 OUT-NUM PIC -(9)9.\nPROCEDURE DIVISION.\n"
        "    PERFORM VARYING I FROM @A@ BY 1 UNTIL I > @B@\n        MOVE I TO OUT-NUM\n"
        "        DISPLAY FUNCTION TRIM(OUT-NUM)\n    END-PERFORM\n    STOP RUN.",
        "IDENTIFICATION DIVISION.\nPROGRAM-ID. MAIN.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n"
        "01 I       PIC S9(9).\n01 TOTAL   PIC S9(18) VALUE 0.\n01 OUT-NUM PIC -(17)9.\nPROCEDURE DIVISION.\n"
        "    PERFORM VARYING I FROM @A@ BY 1 UNTIL I > @B@\n        ADD I TO TOTAL\n    END-PERFORM\n"
        "    MOVE TOTAL TO OUT-NUM\n    DISPLAY FUNCTION TRIM(OUT-NUM)\n    STOP RUN.",
        "IDENTIFICATION DIVISION.\nPROGRAM-ID. MAIN.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n"
        "01 I       PIC S9(9).\n01 OUT-NUM PIC -(9)9.\nPROCEDURE DIVISION.\n"
        "    PERFORM VARYING I FROM @A@ BY 1 UNTIL I > @B@\n        IF @COND@\n            MOVE I TO OUT-NUM\n"
        "            DISPLAY FUNCTION TRIM(OUT-NUM)\n        END-IF\n    END-PERFORM\n    STOP RUN.",
        "IDENTIFICATION DIVISION.\nPROGRAM-ID. MAIN.\nDATA DIVISION.\nWORKING-STORAGE SECTION.\n"
        "01 I       PIC S9(9).\n01 TOTAL   PIC S9(18) VALUE 0.\n01 OUT-NUM PIC -(17)9.\nPROCEDURE DIVISION.\n"
        "    PERFORM VARYING I FROM @A@ BY 1 UNTIL I > @B@\n        IF @COND@\n            ADD I TO TOTAL\n"
        "        END-IF\n    END-PERFORM\n    MOVE TOTAL TO OUT-NUM\n    DISPLAY FUNCTION TRIM(OUT-NUM)\n    STOP RUN.",
        "FUNCTION MOD(I, @K@) = 0", "FUNCTION MOD(I, @K@) NOT = 0", "@X@ AND @Y@"),
    syntax={
        "yorum": "*> serbest biçimde satır yorumu",
        "degisken": "01 COUNTER PIC 9(4) VALUE 0.",
        "sabit": "78 MAX-SIZE VALUE 100.",
        "fonksiyon": "PERFORM CALC-TOTAL.\n...\nCALC-TOTAL.\n    ADD PRICE TO TOTAL.",
        "kosul": "IF X > 0\n    DISPLAY \"pozitif\"\nELSE\n    DISPLAY \"pozitif degil\"\nEND-IF",
        "dongu_for": "PERFORM VARYING I FROM 1 BY 1 UNTIL I > 10\n    DISPLAY I\nEND-PERFORM",
        "dongu_while": "PERFORM UNTIL N = 0\n    SUBTRACT 1 FROM N\nEND-PERFORM",
        "liste": "01 SCORES.\n   05 SCORE PIC 999 OCCURS 10 TIMES.",
        "metin": "STRING FIRST-NAME DELIMITED BY SPACE \" \" LAST-NAME DELIMITED BY SIZE INTO FULL-NAME",
        "giris": "ACCEPT USER-NAME",
    },
    keywords="IDENTIFICATION DIVISION PROCEDURE DATA WORKING-STORAGE SECTION PERFORM VARYING UNTIL "
             "END-PERFORM DISPLAY MOVE COMPUTE EVALUATE WHEN END-EVALUATE PIC VALUE OCCURS",
    builtins="TRIM REVERSE MOD NUMVAL LENGTH UPPER-CASE LOWER-CASE ACCEPT STRING UNSTRING INSPECT SORT",
    signatures=("IDENTIFICATION DIVISION", "PROCEDURE DIVISION", "WORKING-STORAGE SECTION", "PROGRAM-ID.",
                "STOP RUN."),
)

DLANG = ek(
    "dlang", "D", ("dlang", "d lang", "d dili", "d programlama", "dmd", "ldc2"), ("d",),
    year=2001, creator="Walter Bright (Digital Mars), sonra Andrei Alexandrescu ile",
    paradigm="çok paradigmalı: emredici, nesne yönelimli, fonksiyonel, üst programlama (şablonlar, CTFE)",
    typing="statik, güçlü; `auto` ile tür çıkarımı, şablonlar ve derleme anı fonksiyon yürütme",
    execution="derlenir (DMD, LDC/LLVM, GDC/GCC) — yerel makine kodu",
    memory="çöp toplayıcı (varsayılan) + isteğe bağlı elle yönetim, `@nogc` ve `scope`",
    used_for="sistem araçları, oyun motorları, yüksek başarımlı sunucular, derleyiciler",
    tooling="DMD/LDC/GDC, dub (paket ve derleme), rdmd (betik gibi çalıştırma), dfmt, D-Scanner",
    ext=".d", version="D 2.10x (Phobos)",
    card=("D, C++'ın gücünü daha temiz bir sözdizimi ve daha hızlı derlemeyle birleştirmek için Walter Bright "
          "tarafından 2001'de başlatıldı. Dizi dilimleri, aralıklar (range), güçlü şablonlar ve derleme anında "
          "fonksiyon yürütme (CTFE) sunar; C ile doğrudan, C++ ile kısmen uyumludur. Varsayılan olarak çöp "
          "toplayıcı kullanır ama `@nogc` ve `-betterC` ile GC'siz sistem kodu da yazılabilir; standart "
          "kütüphanesinin adı Phobos'tur."),
    pitfalls=("`writeln` dizileri köşeli parantezle basar (`[1, 2]`); boşlukla ayırmak için `writefln(\"%(%s %)\", dizi)` kullan.",
              "Dizgeler `immutable(char)[]`dır; değiştirmek için `.dup` ile kopya al.",
              "`std.stdio` ve `std.file` ikisi de `write` tanımlar; çakışmayı `static import std.file;` ile önle.",
              "`foreach (i; 0 .. n)` üst sınırı hariç tutar."),
    run_cmd="rdmd main.d", toolchain="DMD/LDC + rdmd (dlang.org)", comment="//",
    snippets={
        "hello": r'''import std.stdio;

void main()
{
    writeln("Merhaba, nexus!");
}''',
        "fibonacci": r'''import std.stdio;

ulong[] fibonacci(int n)
{
    ulong[] seq;
    ulong a = 0, b = 1;
    foreach (_; 0 .. n)
    {
        seq ~= a;
        immutable t = a + b;
        a = b;
        b = t;
    }
    return seq;
}

void main()
{
    writefln("%(%s %)", fibonacci(10));
}''',
        "factorial": r'''import std.stdio;

ulong factorial(ulong n)
{
    return n <= 1 ? 1 : n * factorial(n - 1);
}

void main()
{
    writefln("10! = %d", factorial(10));
}''',
        "primes": r'''import std.stdio;
import std.algorithm : filter;
import std.range : iota;

bool isPrime(int n)
{
    if (n < 2)
        return false;
    for (int i = 2; i * i <= n; i++)
        if (n % i == 0)
            return false;
    return true;
}

void main()
{
    writefln("%(%s %)", iota(2, 31).filter!isPrime);
}''',
        "fizzbuzz": r'''import std.stdio;

void main()
{
    foreach (i; 1 .. 16)
    {
        if (i % 15 == 0)
            writeln("FizzBuzz");
        else if (i % 3 == 0)
            writeln("Fizz");
        else if (i % 5 == 0)
            writeln("Buzz");
        else
            writeln(i);
    }
}''',
        "reverse": r'''import std.stdio;
import std.range : retro;
import std.conv : to;

void main()
{
    string text = "nexus";
    writeln(text.retro.to!string);
}''',
        "sort": r'''import std.stdio;
import std.algorithm : sort;

void main()
{
    int[] numbers = [5, 3, 8, 1, 9, 2];
    numbers.sort();
    writefln("%(%s %)", numbers);
}''',
        "wordcount": r'''import std.stdio;
import std.array : split;
import std.algorithm : sort;

void main()
{
    string text = "elma armut elma kiraz armut elma";
    int[string] counts;
    foreach (word; text.split(" "))
        counts[word]++;
    foreach (word; counts.keys.sort())
        writefln("%s: %d", word, counts[word]);
}''',
        "class": r'''import std.stdio;
import std.format : format;

class Player
{
    string name;
    int score;

    this(string name, int score)
    {
        this.name = name;
        this.score = score;
    }

    string describe() const
    {
        return format("%s: %d puan", name, score);
    }
}

void main()
{
    auto player = new Player("Ada", 36);
    writeln(player.describe());
}''',
        "file": r'''import std.stdio;
import std.string : strip;
static import std.file;

void main()
{
    std.file.write("nexus_demo.txt", "nexus\n");
    writeln(std.file.readText("nexus_demo.txt").strip);
}''',
        "error": r'''import std.stdio;
import std.conv : to, ConvException;

void main()
{
    try
    {
        int n = "abc".to!int;
        writeln(n);
    }
    catch (ConvException e)
    {
        writeln("Hata bulundu");
    }
}''',
        "gcd": r'''import std.stdio;

int gcd(int a, int b)
{
    while (b != 0)
    {
        immutable t = a % b;
        a = b;
        b = t;
    }
    return a;
}

void main()
{
    writefln("gcd(48, 18) = %d", gcd(48, 18));
}''',
        "binsearch": r'''import std.stdio;

int binarySearch(const int[] data, int target)
{
    int low = 0, high = cast(int) data.length - 1;
    while (low <= high)
    {
        immutable mid = (low + high) / 2;
        if (data[mid] == target)
            return mid;
        if (data[mid] < target)
            low = mid + 1;
        else
            high = mid - 1;
    }
    return -1;
}

void main()
{
    writefln("Bulundu: indeks %d", binarySearch([1, 3, 5, 7, 9, 11], 7));
}''',
        "palindrome": r'''import std.stdio;
import std.range : retro;
import std.algorithm : equal;

void main()
{
    string word = "kayak";
    if (word.equal(word.retro))
        writeln(word, " bir palindrom");
    else
        writeln(word, " bir palindrom degil");
}''',
    },
    params=(
        "import std.stdio;\n\nvoid main()\n{\n    foreach (i; @A@ .. @B1@)\n        writeln(i);\n}",
        "import std.stdio;\n\nvoid main()\n{\n    long total = 0;\n    foreach (i; @A@ .. @B1@)\n        total += i;\n"
        "    writeln(total);\n}",
        "import std.stdio;\n\nvoid main()\n{\n    foreach (i; @A@ .. @B1@)\n        if (@COND@)\n            writeln(i);\n}",
        "import std.stdio;\n\nvoid main()\n{\n    long total = 0;\n    foreach (i; @A@ .. @B1@)\n        if (@COND@)\n"
        "            total += i;\n    writeln(total);\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok */\n/+ iç içe yorum +/",
        "degisken": "int count = 0;\nauto name = \"Ada\";",
        "sabit": "enum maxSize = 100;\nimmutable pi = 3.14159;",
        "fonksiyon": "int square(int x)\n{\n    return x * x;\n}",
        "kosul": "if (x > 0)\n    writeln(\"pozitif\");\nelse\n    writeln(\"pozitif degil\");",
        "dongu_for": "foreach (i; 0 .. 10)\n    writeln(i);",
        "dongu_while": "while (n > 0)\n    n--;",
        "liste": "int[] list = [1, 2, 3];\nlist ~= 4;",
        "sozluk": "int[string] ages = [\"Ada\": 36];\nages[\"Can\"] = 20;",
        "sinif": "class Point\n{\n    int x, y;\n    this(int x, int y) { this.x = x; this.y = y; }\n}",
        "hata": "try\n{\n    riskli();\n}\ncatch (Exception e)\n{\n    writeln(e.msg);\n}",
        "import": "import std.stdio;\nimport std.algorithm : map, filter;",
        "lambda": "auto square = (int x) => x * x;",
    },
    keywords="import module void auto immutable enum foreach struct class interface template mixin "
             "static_assert pure nothrow scope",
    builtins="writeln writefln std.stdio std.algorithm std.range std.conv to retro iota filter map sort "
             "readText",
    signatures=("import std.stdio;", "writefln(", "std.algorithm", "void main()\n{", "foreach (i; "),
)

OBJECTIVEC = ek(
    "objectivec", "Objective-C", ("objective c", "objc", "obj c", "objective c dili"),
    fence="objectivec", year=1984, creator="Brad Cox ve Tom Love (Stepstone); NeXT ve Apple ile yaygınlaştı",
    paradigm="nesne yönelimli (Smalltalk tarzı mesajlaşma) + C'nin emredici yapısı",
    typing="statik (C tipleri) + dinamik (nesneler için `id`, çalışma anında mesaj gönderme)",
    execution="derlenir (clang) — yerel makine kodu + Objective-C çalışma zamanı",
    memory="ARC (otomatik referans sayımı); eskiden elle retain/release",
    used_for="eski iOS ve macOS uygulamaları, Apple çerçeveleri (Foundation, AppKit, UIKit)",
    tooling="Xcode + clang, CocoaPods, GNUstep (Linux/Windows), Instruments",
    ext=".m", version="Objective-C 2.0 + ARC (Foundation)",
    card=("Objective-C, C'nin üzerine Smalltalk tarzı mesajlaşmayı ekleyen nesne yönelimli bir dildir; NeXT'in "
          "ve ardından Apple'ın macOS ve iOS geliştirmede uzun yıllar ana dili oldu. Metot çağrıları köşeli "
          "parantezli mesajlardır (`[nesne mesaj:arguman]`), sınıflar @interface ve @implementation ile tanımlanır. "
          "Bugün yeni projelerde yerini Swift'e bıraktı ama Apple çerçevelerinin büyük kısmı ve eski uygulamalar "
          "hâlâ Objective-C ile yazılmıştır."),
    pitfalls=("`NSLog` standart hataya zaman damgasıyla yazar; düz çıktı için `printf(\"%s\\n\", str.UTF8String)` kullan.",
              "`nil`e gönderilen mesaj hata vermez, sessizce 0/nil döner; hata saklanabilir.",
              "NSArray/NSDictionary yalnızca nesne tutar: sayılar `@5` ile NSNumber'a sarılmalı.",
              "Biçim belirteçlerinde NSInteger için `%ld` ve `(long)` dönüşümü kullan."),
    run_cmd="clang -fobjc-arc main.m -framework Foundation -o main && ./main",
    toolchain="clang + Foundation (macOS) ya da GNUstep", comment="//",
    snippets={
        "hello": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        printf("Merhaba, nexus!\n");
    }
    return 0;
}''',
        "fibonacci": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSMutableArray<NSString *> *parts = [NSMutableArray array];
        long a = 0, b = 1;
        for (int i = 0; i < 10; i++) {
            [parts addObject:[NSString stringWithFormat:@"%ld", a]];
            long t = a + b;
            a = b;
            b = t;
        }
        printf("%s\n", [[parts componentsJoinedByString:@" "] UTF8String]);
    }
    return 0;
}''',
        "factorial": r'''#import <Foundation/Foundation.h>

static long factorial(int n) {
    return n <= 1 ? 1 : n * factorial(n - 1);
}

int main(void) {
    @autoreleasepool {
        printf("10! = %ld\n", factorial(10));
    }
    return 0;
}''',
        "primes": r'''#import <Foundation/Foundation.h>

static BOOL isPrime(int n) {
    if (n < 2) return NO;
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) return NO;
    }
    return YES;
}

int main(void) {
    @autoreleasepool {
        NSMutableArray<NSNumber *> *primes = [NSMutableArray array];
        for (int n = 2; n <= 30; n++) {
            if (isPrime(n)) [primes addObject:@(n)];
        }
        printf("%s\n", [[primes componentsJoinedByString:@" "] UTF8String]);
    }
    return 0;
}''',
        "fizzbuzz": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        for (int i = 1; i <= 15; i++) {
            if (i % 15 == 0) printf("FizzBuzz\n");
            else if (i % 3 == 0) printf("Fizz\n");
            else if (i % 5 == 0) printf("Buzz\n");
            else printf("%d\n", i);
        }
    }
    return 0;
}''',
        "reverse": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSString *text = @"nexus";
        NSMutableString *result = [NSMutableString string];
        for (NSInteger i = (NSInteger)text.length - 1; i >= 0; i--) {
            [result appendFormat:@"%C", [text characterAtIndex:(NSUInteger)i]];
        }
        printf("%s\n", result.UTF8String);
    }
    return 0;
}''',
        "sort": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSArray<NSNumber *> *numbers = @[@5, @3, @8, @1, @9, @2];
        NSArray<NSNumber *> *sorted = [numbers sortedArrayUsingSelector:@selector(compare:)];
        printf("%s\n", [[sorted componentsJoinedByString:@" "] UTF8String]);
    }
    return 0;
}''',
        "wordcount": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSString *text = @"elma armut elma kiraz armut elma";
        NSMutableDictionary<NSString *, NSNumber *> *counts = [NSMutableDictionary dictionary];
        for (NSString *word in [text componentsSeparatedByString:@" "]) {
            counts[word] = @([counts[word] integerValue] + 1);
        }
        NSArray<NSString *> *words = [counts.allKeys sortedArrayUsingSelector:@selector(compare:)];
        for (NSString *word in words) {
            printf("%s: %ld\n", word.UTF8String, (long)[counts[word] integerValue]);
        }
    }
    return 0;
}''',
        "class": r'''#import <Foundation/Foundation.h>

@interface Player : NSObject
@property (nonatomic, copy) NSString *name;
@property (nonatomic) NSInteger score;
- (instancetype)initWithName:(NSString *)name score:(NSInteger)score;
- (NSString *)describe;
@end

@implementation Player
- (instancetype)initWithName:(NSString *)name score:(NSInteger)score {
    if ((self = [super init])) {
        _name = [name copy];
        _score = score;
    }
    return self;
}

- (NSString *)describe {
    return [NSString stringWithFormat:@"%@: %ld puan", self.name, (long)self.score];
}
@end

int main(void) {
    @autoreleasepool {
        Player *player = [[Player alloc] initWithName:@"Ada" score:36];
        printf("%s\n", [player describe].UTF8String);
    }
    return 0;
}''',
        "file": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSString *path = @"nexus_demo.txt";
        NSError *error = nil;
        [@"nexus\n" writeToFile:path atomically:YES encoding:NSUTF8StringEncoding error:&error];
        NSString *content = [NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&error];
        NSCharacterSet *ws = [NSCharacterSet whitespaceAndNewlineCharacterSet];
        printf("%s\n", [content stringByTrimmingCharactersInSet:ws].UTF8String);
    }
    return 0;
}''',
        "error": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        @try {
            NSArray *items = @[@1, @2];
            NSLog(@"%@", items[5]);
        } @catch (NSException *e) {
            printf("Hata bulundu\n");
        }
    }
    return 0;
}''',
        "gcd": r'''#import <Foundation/Foundation.h>

static long gcd(long a, long b) {
    while (b != 0) {
        long t = a % b;
        a = b;
        b = t;
    }
    return a;
}

int main(void) {
    @autoreleasepool {
        printf("gcd(48, 18) = %ld\n", gcd(48, 18));
    }
    return 0;
}''',
        "binsearch": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSArray<NSNumber *> *data = @[@1, @3, @5, @7, @9, @11];
        NSInteger low = 0, high = (NSInteger)data.count - 1, target = 7;
        while (low <= high) {
            NSInteger mid = (low + high) / 2;
            NSInteger value = data[(NSUInteger)mid].integerValue;
            if (value == target) {
                printf("Bulundu: indeks %ld\n", (long)mid);
                break;
            } else if (value < target) {
                low = mid + 1;
            } else {
                high = mid - 1;
            }
        }
    }
    return 0;
}''',
        "palindrome": r'''#import <Foundation/Foundation.h>

int main(void) {
    @autoreleasepool {
        NSString *word = @"kayak";
        NSMutableString *reversed = [NSMutableString string];
        for (NSInteger i = (NSInteger)word.length - 1; i >= 0; i--) {
            [reversed appendFormat:@"%C", [word characterAtIndex:(NSUInteger)i]];
        }
        if ([word isEqualToString:reversed]) {
            printf("%s bir palindrom\n", word.UTF8String);
        } else {
            printf("%s bir palindrom degil\n", word.UTF8String);
        }
    }
    return 0;
}''',
    },
    notes={"error": "\"abc\".integerValue hata fırlatmaz (0 döner); örnek dizi sınırı aşımıyla NSRangeException yakalar."},
    params=(
        "#import <Foundation/Foundation.h>\n\nint main(void) {\n    @autoreleasepool {\n"
        "        for (long i = @A@; i <= @B@; i++) {\n            printf(\"%ld\\n\", i);\n        }\n    }\n    return 0;\n}",
        "#import <Foundation/Foundation.h>\n\nint main(void) {\n    @autoreleasepool {\n        long total = 0;\n"
        "        for (long i = @A@; i <= @B@; i++) {\n            total += i;\n        }\n"
        "        printf(\"%ld\\n\", total);\n    }\n    return 0;\n}",
        "#import <Foundation/Foundation.h>\n\nint main(void) {\n    @autoreleasepool {\n"
        "        for (long i = @A@; i <= @B@; i++) {\n            if (@COND@) {\n                printf(\"%ld\\n\", i);\n"
        "            }\n        }\n    }\n    return 0;\n}",
        "#import <Foundation/Foundation.h>\n\nint main(void) {\n    @autoreleasepool {\n        long total = 0;\n"
        "        for (long i = @A@; i <= @B@; i++) {\n            if (@COND@) {\n                total += i;\n            }\n"
        "        }\n        printf(\"%ld\\n\", total);\n    }\n    return 0;\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "NSInteger count = 0;\nNSString *name = @\"Ada\";",
        "sabit": "static NSString * const kAppName = @\"nexus\";",
        "fonksiyon": "- (NSInteger)square:(NSInteger)x {\n    return x * x;\n}",
        "kosul": "if (x > 0) {\n    NSLog(@\"pozitif\");\n} else {\n    NSLog(@\"pozitif degil\");\n}",
        "dongu_for": "for (NSString *item in items) {\n    NSLog(@\"%@\", item);\n}",
        "liste": "NSMutableArray *list = [@[@1, @2] mutableCopy];\n[list addObject:@3];",
        "sozluk": "NSDictionary *ages = @{@\"Ada\": @36};\nNSNumber *age = ages[@\"Ada\"];",
        "sinif": "@interface Point : NSObject\n@property NSInteger x;\n@end\n@implementation Point\n@end",
        "hata": "@try {\n    [obj risky];\n} @catch (NSException *e) {\n    NSLog(@\"%@\", e.reason);\n}",
        "import": "#import <Foundation/Foundation.h>",
        "lambda": "NSInteger (^square)(NSInteger) = ^(NSInteger x) { return x * x; };",
    },
    keywords="@interface @implementation @end @property @autoreleasepool @selector @try @catch @protocol "
             "self super nil YES NO instancetype",
    builtins="NSString NSArray NSMutableArray NSDictionary NSMutableDictionary NSNumber NSLog NSObject "
             "NSInteger NSError alloc init",
    signatures=("#import <Foundation/Foundation.h>", "@autoreleasepool", "@implementation", "[[NSString alloc]",
                "@interface "),
)

ODIN = ek(
    "odin", "Odin", ("odin lang", "odinlang", "odin dili", "odin programlama"), ("odin",),
    year=2016, creator="Ginger Bill (Bill Hall)",
    paradigm="emredici, prosedürel, veri odaklı (sınıfsız)",
    typing="statik, güçlü; dağıtık birlik (union), bit kümeleri, dizi programlama",
    execution="derlenir (LLVM arka ucu) — yerel makine kodu",
    memory="elle; bağlamsal ayırıcılar (`context.allocator`, geçici ayırıcı), `defer` ile temizleme",
    used_for="oyun ve grafik programlama, gerçek zamanlı araçlar (ör. JangaFX EmberGen), sistem kodu",
    tooling="odin derleyicisi (`odin run`, `odin build`), ols (dil sunucusu), vendor: kütüphaneleri (raylib, SDL)",
    ext=".odin", version="Odin dev-2024+",
    card=("Odin, C'ye alternatif olarak tasarlanmış, basitliği ve okunabilirliği öne çıkaran bir sistem dilidir. "
          "Sınıf ve istisna yoktur; yapılar, prosedürler, `defer`, çoklu dönüş değerleri ve bağlamsal bellek "
          "ayırıcılarıyla çalışılır. Standart dağıtımla gelen vendor kütüphaneleri (raylib, SDL, OpenGL, Vulkan) "
          "sayesinde oyun ve grafik geliştirmede popülerdir; JangaFX'in ürünleri Odin ile yazılmıştır."),
    pitfalls=("Hata yönetimi istisnayla değil çoklu dönüşle yapılır: `value, ok := strconv.parse_int(s)`.",
              "`make` ile ayrılan belleği `delete` ile ya da `defer delete(x)` ile sen bırakmalısın.",
              "`for i in 0..<n` üst sınırı hariç, `0..=n` dahil tutar."),
    run_cmd="odin run main.odin -file", toolchain="Odin derleyicisi (odin-lang.org)", comment="//",
    snippets={
        "hello": r'''package main

import "core:fmt"

main :: proc() {
    fmt.println("Merhaba, nexus!")
}''',
        "fibonacci": r'''package main

import "core:fmt"

main :: proc() {
    a, b := 0, 1
    for i in 0..<10 {
        if i > 0 do fmt.print(" ")
        fmt.print(a)
        a, b = b, a + b
    }
    fmt.println()
}''',
        "factorial": r'''package main

import "core:fmt"

factorial :: proc(n: int) -> int {
    if n <= 1 do return 1
    return n * factorial(n - 1)
}

main :: proc() {
    fmt.printf("10! = %d\n", factorial(10))
}''',
        "primes": r'''package main

import "core:fmt"

is_prime :: proc(n: int) -> bool {
    if n < 2 do return false
    for i := 2; i * i <= n; i += 1 {
        if n % i == 0 do return false
    }
    return true
}

main :: proc() {
    first := true
    for n in 2..=30 {
        if is_prime(n) {
            if !first do fmt.print(" ")
            fmt.print(n)
            first = false
        }
    }
    fmt.println()
}''',
        "fizzbuzz": r'''package main

import "core:fmt"

main :: proc() {
    for i in 1..=15 {
        switch {
        case i % 15 == 0: fmt.println("FizzBuzz")
        case i % 3 == 0:  fmt.println("Fizz")
        case i % 5 == 0:  fmt.println("Buzz")
        case:             fmt.println(i)
        }
    }
}''',
        "reverse": r'''package main

import "core:fmt"

main :: proc() {
    text := "nexus"
    buf := make([]u8, len(text))
    defer delete(buf)
    for i in 0..<len(text) {
        buf[len(text) - 1 - i] = text[i]
    }
    fmt.println(string(buf))
}''',
        "sort": r'''package main

import "core:fmt"
import "core:slice"

main :: proc() {
    numbers := []int{5, 3, 8, 1, 9, 2}
    slice.sort(numbers)
    for n, i in numbers {
        if i > 0 do fmt.print(" ")
        fmt.print(n)
    }
    fmt.println()
}''',
        "wordcount": r'''package main

import "core:fmt"
import "core:slice"
import "core:strings"

main :: proc() {
    text := "elma armut elma kiraz armut elma"
    counts := make(map[string]int)
    defer delete(counts)
    words := strings.split(text, " ")
    defer delete(words)
    for w in words do counts[w] += 1
    keys := make([dynamic]string, 0, len(counts))
    defer delete(keys)
    for k in counts do append(&keys, k)
    slice.sort(keys[:])
    for k in keys do fmt.printf("%s: %d\n", k, counts[k])
}''',
        "class": r'''package main

import "core:fmt"

Player :: struct {
    name:  string,
    score: int,
}

describe :: proc(p: Player) -> string {
    return fmt.tprintf("%s: %d puan", p.name, p.score)
}

main :: proc() {
    player := Player{name = "Ada", score = 36}
    fmt.println(describe(player))
}''',
        "file": r'''package main

import "core:fmt"
import "core:os"
import "core:strings"

main :: proc() {
    os.write_entire_file("nexus_demo.txt", transmute([]u8)string("nexus\n"))
    data, ok := os.read_entire_file("nexus_demo.txt")
    if !ok do return
    defer delete(data)
    fmt.println(strings.trim_space(string(data)))
}''',
        "error": r'''package main

import "core:fmt"
import "core:strconv"

main :: proc() {
    value, ok := strconv.parse_int("abc")
    if !ok {
        fmt.println("Hata bulundu")
        return
    }
    fmt.println(value)
}''',
        "gcd": r'''package main

import "core:fmt"

gcd :: proc(a, b: int) -> int {
    a, b := a, b
    for b != 0 {
        a, b = b, a % b
    }
    return a
}

main :: proc() {
    fmt.printf("gcd(48, 18) = %d\n", gcd(48, 18))
}''',
        "binsearch": r'''package main

import "core:fmt"

binary_search :: proc(data: []int, target: int) -> int {
    low, high := 0, len(data) - 1
    for low <= high {
        mid := (low + high) / 2
        if data[mid] == target {
            return mid
        } else if data[mid] < target {
            low = mid + 1
        } else {
            high = mid - 1
        }
    }
    return -1
}

main :: proc() {
    data := []int{1, 3, 5, 7, 9, 11}
    fmt.printf("Bulundu: indeks %d\n", binary_search(data, 7))
}''',
        "palindrome": r'''package main

import "core:fmt"

main :: proc() {
    word := "kayak"
    ok := true
    for i in 0..<len(word) / 2 {
        if word[i] != word[len(word) - 1 - i] do ok = false
    }
    if ok {
        fmt.println(word, "bir palindrom")
    } else {
        fmt.println(word, "bir palindrom degil")
    }
}''',
    },
    notes={"error": "Odin'de istisna yoktur; hata çoklu dönüş (değer, ok) ile bildirilir."},
    params=(
        "package main\n\nimport \"core:fmt\"\n\nmain :: proc() {\n    for i in @A@..=@B@ {\n        fmt.println(i)\n    }\n}",
        "package main\n\nimport \"core:fmt\"\n\nmain :: proc() {\n    total := 0\n    for i in @A@..=@B@ {\n"
        "        total += i\n    }\n    fmt.println(total)\n}",
        "package main\n\nimport \"core:fmt\"\n\nmain :: proc() {\n    for i in @A@..=@B@ {\n        if @COND@ {\n"
        "            fmt.println(i)\n        }\n    }\n}",
        "package main\n\nimport \"core:fmt\"\n\nmain :: proc() {\n    total := 0\n    for i in @A@..=@B@ {\n"
        "        if @COND@ {\n            total += i\n        }\n    }\n    fmt.println(total)\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "count := 0\nname: string = \"Ada\"",
        "sabit": "MAX_SIZE :: 100",
        "fonksiyon": "square :: proc(x: int) -> int {\n    return x * x\n}",
        "kosul": "if x > 0 {\n    fmt.println(\"pozitif\")\n} else {\n    fmt.println(\"pozitif degil\")\n}",
        "dongu_for": "for i in 0..<10 {\n    fmt.println(i)\n}",
        "dongu_while": "for n > 0 {\n    n -= 1\n}",
        "liste": "list := make([dynamic]int)\nappend(&list, 1, 2, 3)",
        "sozluk": "ages := make(map[string]int)\nages[\"Ada\"] = 36",
        "sinif": "Point :: struct {\n    x, y: f32,\n}",
        "import": "import \"core:fmt\"",
    },
    keywords="package import proc struct union enum defer when switch case using distinct context "
             "transmute cast",
    builtins="fmt.println fmt.printf fmt.tprintf make delete append len cap slice strings strconv os",
    signatures=(":: proc(", "import \"core:fmt\"", "fmt.println(", "package main\n\nimport \"core:"),
)

VLANG = ek(
    "vlang", "V", ("vlang", "v lang", "v dili", "v programlama"), ("v",),
    year=2019, creator="Alexander Medvednikov",
    paradigm="emredici, prosedürel, yapılar + metotlar (sınıfsız), eşzamanlılık (spawn, kanallar)",
    typing="statik, güçlü; varsayılan olarak değişmez değişkenler (`mut` ile değiştirilir), Option/Result",
    execution="derlenir (C'ye çevrilip derlenir) — çok hızlı derleme",
    memory="otomatik: autofree + isteğe bağlı GC (Boehm), ya da elle",
    used_for="komut satırı araçları, web arka uçları (vweb), GUI (V UI), sistem araçları",
    tooling="v derleyicisi (`v run`, `v fmt`, `v test`), vpm (paket yöneticisi), V UI",
    ext=".v", version="V 0.4",
    card=("V, Go'dan esinlenen sade bir sözdizimini C'ye derlenerek elde edilen hızla birleştiren genç bir "
          "sistem dilidir. Değişkenler varsayılan olarak değişmezdir, null yoktur; hatalar Option/Result "
          "tipleri ve `or { }` bloklarıyla ele alınır. Saniyeler içinde kendini derleyebilen küçük bir derleyiciyle "
          "gelir; web (vweb), GUI ve oyun kütüphaneleri vardır ama dil hâlâ 1.0 öncesidir."),
    pitfalls=("Değişkenler varsayılan olarak değişmezdir; değiştirmek için `mut x := 0` yaz.",
              "Hata dönebilen çağrılarda `or { ... }` bloğu ya da `!` yayılımı zorunludur.",
              "Dil 1.0 öncesidir; standart kütüphane adları sürümler arasında değişebilir."),
    run_cmd="v run main.v", toolchain="V derleyicisi (vlang.io)", comment="//",
    snippets={
        "hello": r'''fn main() {
    println('Merhaba, nexus!')
}''',
        "fibonacci": r'''fn fibonacci(n int) []u64 {
    mut seq := []u64{}
    mut a, mut b := u64(0), u64(1)
    for _ in 0 .. n {
        seq << a
        a, b = b, a + b
    }
    return seq
}

fn main() {
    println(fibonacci(10).map(it.str()).join(' '))
}''',
        "factorial": r'''fn factorial(n u64) u64 {
    return if n <= 1 { u64(1) } else { n * factorial(n - 1) }
}

fn main() {
    println('10! = ${factorial(10)}')
}''',
        "primes": r'''fn is_prime(n int) bool {
    if n < 2 {
        return false
    }
    for i := 2; i * i <= n; i++ {
        if n % i == 0 {
            return false
        }
    }
    return true
}

fn main() {
    mut primes := []int{}
    for n in 2 .. 31 {
        if is_prime(n) {
            primes << n
        }
    }
    println(primes.map(it.str()).join(' '))
}''',
        "fizzbuzz": r'''fn main() {
    for i in 1 .. 16 {
        if i % 15 == 0 {
            println('FizzBuzz')
        } else if i % 3 == 0 {
            println('Fizz')
        } else if i % 5 == 0 {
            println('Buzz')
        } else {
            println(i)
        }
    }
}''',
        "reverse": r'''fn main() {
    println('nexus'.reverse())
}''',
        "sort": r'''fn main() {
    mut numbers := [5, 3, 8, 1, 9, 2]
    numbers.sort()
    println(numbers.map(it.str()).join(' '))
}''',
        "wordcount": r'''fn main() {
    text := 'elma armut elma kiraz armut elma'
    mut counts := map[string]int{}
    for word in text.split(' ') {
        counts[word]++
    }
    mut words := counts.keys()
    words.sort()
    for word in words {
        println('${word}: ${counts[word]}')
    }
}''',
        "class": r'''struct Player {
    name  string
    score int
}

fn (p Player) describe() string {
    return '${p.name}: ${p.score} puan'
}

fn main() {
    player := Player{
        name: 'Ada'
        score: 36
    }
    println(player.describe())
}''',
        "file": r'''import os

fn main() {
    os.write_file('nexus_demo.txt', 'nexus\n') or { panic(err) }
    content := os.read_file('nexus_demo.txt') or { panic(err) }
    println(content.trim_space())
}''',
        "error": r'''import strconv

fn main() {
    n := strconv.atoi('abc') or {
        println('Hata bulundu')
        return
    }
    println(n)
}''',
        "gcd": r'''fn gcd(a int, b int) int {
    mut x, mut y := a, b
    for y != 0 {
        x, y = y, x % y
    }
    return x
}

fn main() {
    println('gcd(48, 18) = ${gcd(48, 18)}')
}''',
        "binsearch": r'''fn binary_search(data []int, target int) int {
    mut low, mut high := 0, data.len - 1
    for low <= high {
        mid := (low + high) / 2
        if data[mid] == target {
            return mid
        } else if data[mid] < target {
            low = mid + 1
        } else {
            high = mid - 1
        }
    }
    return -1
}

fn main() {
    println('Bulundu: indeks ${binary_search([1, 3, 5, 7, 9, 11], 7)}')
}''',
        "palindrome": r'''fn main() {
    word := 'kayak'
    if word == word.reverse() {
        println('${word} bir palindrom')
    } else {
        println('${word} bir palindrom degil')
    }
}''',
    },
    params=(
        "fn main() {\n    for i in @A@ .. @B1@ {\n        println(i)\n    }\n}",
        "fn main() {\n    mut total := i64(0)\n    for i in @A@ .. @B1@ {\n        total += i\n    }\n    println(total)\n}",
        "fn main() {\n    for i in @A@ .. @B1@ {\n        if @COND@ {\n            println(i)\n        }\n    }\n}",
        "fn main() {\n    mut total := i64(0)\n    for i in @A@ .. @B1@ {\n        if @COND@ {\n            total += i\n"
        "        }\n    }\n    println(total)\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "mut count := 0\nname := 'Ada'",
        "sabit": "const max_size = 100",
        "fonksiyon": "fn square(x int) int {\n    return x * x\n}",
        "kosul": "if x > 0 {\n    println('pozitif')\n} else {\n    println('pozitif degil')\n}",
        "dongu_for": "for i in 0 .. 10 {\n    println(i)\n}",
        "dongu_while": "for n > 0 {\n    n--\n}",
        "liste": "mut list := [1, 2, 3]\nlist << 4",
        "sozluk": "mut ages := map[string]int{}\nages['Ada'] = 36",
        "sinif": "struct Point {\n    x int\n    y int\n}",
        "hata": "value := strconv.atoi(s) or {\n    println(err)\n    return\n}",
        "import": "import os",
        "lambda": "square := fn (x int) int { return x * x }",
    },
    keywords="fn mut struct pub module import match or none spawn chan defer unsafe interface enum",
    builtins="println print os strconv map filter join split reverse sort keys len",
    signatures=("fn main() {", "mut ", " or {", "println('"),
)

DELPHI = ek(
    "delphi", "Delphi", ("delphi", "delphi dili", "embarcadero delphi", "rad studio", "delphi object pascal"),
    fence="delphi", year=1995, creator="Anders Hejlsberg ve Borland ekibi (bugün Embarcadero)",
    paradigm="nesne yönelimli, emredici, olay güdümlü (VCL/FMX), jenerikler",
    typing="statik, güçlü; sınıflar, arayüzler, kayıtlar, jenerik koleksiyonlar",
    execution="derlenir (dcc32/dcc64) — yerel makine kodu (Windows, macOS, iOS, Android, Linux)",
    memory="nesneler elle (Create/Free, try..finally); dizgeler ve dinamik diziler referans sayımlı",
    used_for="Windows masaüstü iş uygulamaları, muhasebe/ERP yazılımları, veritabanı önyüzleri, mobil",
    tooling="RAD Studio / Delphi IDE, VCL ve FireMonkey (FMX), FireDAC, Free Pascal (-Mdelphi) ile uyumlu kip",
    ext=".dpr", version="Delphi 10.4+ (Object Pascal)",
    card=("Delphi, Borland'ın 1995'te Object Pascal üzerine kurduğu hızlı uygulama geliştirme (RAD) ortamı ve "
          "dilidir; Türkiye'de muhasebe, ERP ve kurumsal masaüstü yazılımlarında hâlâ çok yaygındır. Sürükle-bırak "
          "form tasarımı (VCL, FireMonkey), güçlü veritabanı bileşenleri (FireDAC) ve tek dosyalık hızlı yerel "
          "derleme sunar. Modern sürümlerde jenerikler, anonim metotlar ve `TArray`, `TDictionary` gibi "
          "koleksiyonlar vardır."),
    pitfalls=("Nesneleri `Create` ile oluşturup `try..finally` içinde `Free` etmezsen bellek sızar.",
              "Dizgeler 1 tabanlıdır (`S[1]`), dinamik diziler 0 tabanlıdır.",
              "`=` karşılaştırma, `:=` atamadır; `if X = 5 then` doğrudur.",
              "Konsol uygulaması için `{$APPTYPE CONSOLE}` yönergesi gerekir."),
    run_cmd="dcc64 main.dpr && main.exe", toolchain="Delphi derleyicisi (dcc32/dcc64) ya da fpc -Mdelphi",
    comment="//",
    snippets={
        "hello": r'''program Main;

{$APPTYPE CONSOLE}

begin
  WriteLn('Merhaba, nexus!');
end.''',
        "fibonacci": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.SysUtils;

var
  A, B, T: Int64;
  I: Integer;
  Line: string;
begin
  A := 0;
  B := 1;
  Line := '';
  for I := 1 to 10 do
  begin
    if I > 1 then
      Line := Line + ' ';
    Line := Line + IntToStr(A);
    T := A + B;
    A := B;
    B := T;
  end;
  WriteLn(Line);
end.''',
        "factorial": r'''program Main;

{$APPTYPE CONSOLE}

function Factorial(N: Integer): Int64;
begin
  if N <= 1 then
    Result := 1
  else
    Result := N * Factorial(N - 1);
end;

begin
  WriteLn('10! = ', Factorial(10));
end.''',
        "primes": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.SysUtils;

function IsPrime(N: Integer): Boolean;
var
  I: Integer;
begin
  Result := N >= 2;
  I := 2;
  while Result and (I * I <= N) do
  begin
    if N mod I = 0 then
      Result := False;
    Inc(I);
  end;
end;

var
  N: Integer;
  Line: string;
begin
  Line := '';
  for N := 2 to 30 do
    if IsPrime(N) then
    begin
      if Line <> '' then
        Line := Line + ' ';
      Line := Line + IntToStr(N);
    end;
  WriteLn(Line);
end.''',
        "fizzbuzz": r'''program Main;

{$APPTYPE CONSOLE}

var
  I: Integer;
begin
  for I := 1 to 15 do
    if I mod 15 = 0 then
      WriteLn('FizzBuzz')
    else if I mod 3 = 0 then
      WriteLn('Fizz')
    else if I mod 5 = 0 then
      WriteLn('Buzz')
    else
      WriteLn(I);
end.''',
        "reverse": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.StrUtils;

begin
  WriteLn(ReverseString('nexus'));
end.''',
        "sort": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.SysUtils, System.Generics.Collections;

var
  Numbers: TArray<Integer>;
  I: Integer;
  Line: string;
begin
  Numbers := [5, 3, 8, 1, 9, 2];
  TArray.Sort<Integer>(Numbers);
  Line := '';
  for I := 0 to High(Numbers) do
  begin
    if I > 0 then
      Line := Line + ' ';
    Line := Line + IntToStr(Numbers[I]);
  end;
  WriteLn(Line);
end.''',
        "wordcount": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.SysUtils, System.Generics.Collections;

var
  Counts: TDictionary<string, Integer>;
  Words: TArray<string>;
  Word: string;
  Count: Integer;
begin
  Counts := TDictionary<string, Integer>.Create;
  try
    for Word in 'elma armut elma kiraz armut elma'.Split([' ']) do
    begin
      if not Counts.TryGetValue(Word, Count) then
        Count := 0;
      Counts.AddOrSetValue(Word, Count + 1);
    end;
    Words := Counts.Keys.ToArray;
    TArray.Sort<string>(Words);
    for Word in Words do
      WriteLn(Word, ': ', Counts[Word]);
  finally
    Counts.Free;
  end;
end.''',
        "class": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.SysUtils;

type
  TPlayer = class
  private
    FName: string;
    FScore: Integer;
  public
    constructor Create(const AName: string; AScore: Integer);
    function Describe: string;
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
  Player: TPlayer;
begin
  Player := TPlayer.Create('Ada', 36);
  try
    WriteLn(Player.Describe);
  finally
    Player.Free;
  end;
end.''',
        "file": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.SysUtils, System.IOUtils;

begin
  TFile.WriteAllText('nexus_demo.txt', 'nexus' + sLineBreak);
  WriteLn(Trim(TFile.ReadAllText('nexus_demo.txt')));
end.''',
        "error": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.SysUtils;

var
  N: Integer;
begin
  try
    N := StrToInt('abc');
    WriteLn(N);
  except
    on E: EConvertError do
      WriteLn('Hata bulundu');
  end;
end.''',
        "gcd": r'''program Main;

{$APPTYPE CONSOLE}

function Gcd(A, B: Integer): Integer;
var
  T: Integer;
begin
  while B <> 0 do
  begin
    T := A mod B;
    A := B;
    B := T;
  end;
  Result := A;
end;

begin
  WriteLn('gcd(48, 18) = ', Gcd(48, 18));
end.''',
        "binsearch": r'''program Main;

{$APPTYPE CONSOLE}

function BinarySearch(const Data: array of Integer; Target: Integer): Integer;
var
  Low, High, Mid: Integer;
begin
  Result := -1;
  Low := 0;
  High := Length(Data) - 1;
  while Low <= High do
  begin
    Mid := (Low + High) div 2;
    if Data[Mid] = Target then
      Exit(Mid)
    else if Data[Mid] < Target then
      Low := Mid + 1
    else
      High := Mid - 1;
  end;
end;

begin
  WriteLn('Bulundu: indeks ', BinarySearch([1, 3, 5, 7, 9, 11], 7));
end.''',
        "palindrome": r'''program Main;

{$APPTYPE CONSOLE}

uses
  System.StrUtils;

const
  Word = 'kayak';
begin
  if Word = ReverseString(Word) then
    WriteLn(Word, ' bir palindrom')
  else
    WriteLn(Word, ' bir palindrom degil');
end.''',
    },
    params=(
        "program Main;\n\n{$APPTYPE CONSOLE}\n\nvar\n  I: Integer;\nbegin\n  for I := @A@ to @B@ do\n    WriteLn(I);\nend.",
        "program Main;\n\n{$APPTYPE CONSOLE}\n\nvar\n  I: Integer;\n  Total: Int64;\nbegin\n  Total := 0;\n"
        "  for I := @A@ to @B@ do\n    Total := Total + I;\n  WriteLn(Total);\nend.",
        "program Main;\n\n{$APPTYPE CONSOLE}\n\nvar\n  I: Integer;\nbegin\n  for I := @A@ to @B@ do\n"
        "    if @COND@ then\n      WriteLn(I);\nend.",
        "program Main;\n\n{$APPTYPE CONSOLE}\n\nvar\n  I: Integer;\n  Total: Int64;\nbegin\n  Total := 0;\n"
        "  for I := @A@ to @B@ do\n    if @COND@ then\n      Total := Total + I;\n  WriteLn(Total);\nend.",
        "(I mod @K@ = 0)", "(I mod @K@ <> 0)", "@X@ and @Y@"),
    syntax={
        "yorum": "// satır yorumu\n{ blok yorum }\n(* blok yorum *)",
        "degisken": "var\n  Count: Integer;\n  Name: string;",
        "sabit": "const\n  MaxSize = 100;",
        "fonksiyon": "function Square(X: Integer): Integer;\nbegin\n  Result := X * X;\nend;",
        "kosul": "if X > 0 then\n  WriteLn('pozitif')\nelse\n  WriteLn('pozitif degil');",
        "dongu_for": "for I := 1 to 10 do\n  WriteLn(I);",
        "dongu_while": "while N > 0 do\n  Dec(N);",
        "liste": "var List: TList<Integer>;\nList := TList<Integer>.Create;\nList.Add(5);",
        "sozluk": "var Ages: TDictionary<string, Integer>;\nAges := TDictionary<string, Integer>.Create;\nAges.Add('Ada', 36);",
        "sinif": "type\n  TPoint2 = class\n    X, Y: Integer;\n  end;",
        "hata": "try\n  Risky;\nexcept\n  on E: Exception do\n    WriteLn(E.Message);\nend;",
        "import": "uses\n  System.SysUtils, System.Classes;",
        "lambda": "var Square: TFunc<Integer, Integer>;\nSquare := function(X: Integer): Integer begin Result := X * X; end;",
    },
    keywords="program unit uses interface implementation begin end var const type class record procedure "
             "function constructor destructor property try except finally inherited",
    builtins="WriteLn ReadLn IntToStr StrToInt Format TStringList TList TDictionary TArray Exception "
             "FreeAndNil Length SetLength",
    signatures=("{$APPTYPE CONSOLE}", "System.SysUtils", "System.Generics.Collections", "TDictionary<",
                "inherited Create;"),
)

MOJO = ek(
    "mojo", "Mojo", ("mojo", "mojo dili", "mojo lang", "modular mojo"),
    year=2023, creator="Chris Lattner ve Modular ekibi",
    paradigm="çok paradigmalı: Python sözdizimi + sistem programlama (struct, trait, sahiplik)",
    typing="statik (fn, struct) + Python uyumlu dinamik kısım; parametrik üst programlama",
    execution="derlenir (MLIR tabanlı) — CPU ve GPU için yerel kod",
    memory="sahiplik ve ödünç alma (ASAP yok etme), referans sayımı yok",
    used_for="yapay zekâ çekirdekleri, yüksek başarımlı sayısal hesap, Python kodunu hızlandırma",
    tooling="Modular/MAX araç takımı (`mojo run`, `mojo build`), magic/pixi paket yöneticisi, VS Code eklentisi",
    ext=".mojo", version="Mojo 25.x",
    card=("Mojo, Python'un sözdizimini koruyup sistem dillerinin hızını hedefleyen, LLVM ve Swift'in yaratıcısı "
          "Chris Lattner'ın Modular şirketinde geliştirdiği bir dildir. MLIR üzerine kuruludur; `fn`, `struct`, "
          "`trait`, SIMD ve derleme anı parametreleriyle Python'dan katlarca hızlı CPU/GPU kodu yazılabilir. "
          "Python modüllerini içe aktarabilir; dil hızla geliştiği için API'ler sürümler arasında değişebilir."),
    pitfalls=("Dil hızla değişiyor: `let`, `str()` gibi eski yazımlar yeni sürümlerde kaldırıldı; sürüm notlarına bak.",
              "`fn` fonksiyonlarında tipler zorunludur ve hata fırlatabilenler `raises` ile işaretlenir.",
              "Python nesneleriyle (`Python.import_module`) çalışmak hızlı yolun dışına çıkar."),
    run_cmd="mojo run main.mojo", toolchain="Mojo (Modular araç takımı)", comment="#",
    snippets={
        "hello": r'''def main():
    print("Merhaba, nexus!")''',
        "fibonacci": r'''def main():
    var a = 0
    var b = 1
    var line = String("")
    for i in range(10):
        if i > 0:
            line += " "
        line += String(a)
        var t = a + b
        a = b
        b = t
    print(line)''',
        "factorial": r'''fn factorial(n: Int) -> Int:
    if n <= 1:
        return 1
    return n * factorial(n - 1)


def main():
    print("10! =", factorial(10))''',
        "primes": r'''fn is_prime(n: Int) -> Bool:
    if n < 2:
        return False
    var i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def main():
    var line = String("")
    for n in range(2, 31):
        if is_prime(n):
            if len(line) > 0:
                line += " "
            line += String(n)
    print(line)''',
        "fizzbuzz": r'''def main():
    for i in range(1, 16):
        if i % 15 == 0:
            print("FizzBuzz")
        elif i % 3 == 0:
            print("Fizz")
        elif i % 5 == 0:
            print("Buzz")
        else:
            print(i)''',
        "reverse": r'''def main():
    var text = String("nexus")
    var result = String("")
    for i in range(len(text) - 1, -1, -1):
        result += text[i]
    print(result)''',
        "sort": r'''def main():
    var numbers = List[Int](5, 3, 8, 1, 9, 2)
    # Basit eklemeli sıralama
    for i in range(1, len(numbers)):
        var key = numbers[i]
        var j = i - 1
        while j >= 0 and numbers[j] > key:
            numbers[j + 1] = numbers[j]
            j -= 1
        numbers[j + 1] = key
    var line = String("")
    for i in range(len(numbers)):
        if i > 0:
            line += " "
        line += String(numbers[i])
    print(line)''',
        "wordcount": r'''from collections import Dict


def main():
    var text = String("elma armut elma kiraz armut elma")
    var counts = Dict[String, Int]()
    var words = List[String]()
    for part in text.split(" "):
        var word = String(part)
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1
            words.append(word)
    # Anahtarları alfabetik sırala (eklemeli sıralama)
    for i in range(1, len(words)):
        var key = words[i]
        var j = i - 1
        while j >= 0 and words[j] > key:
            words[j + 1] = words[j]
            j -= 1
        words[j + 1] = key
    for i in range(len(words)):
        print(words[i] + ": " + String(counts[words[i]]))''',
        "class": r'''struct Player:
    var name: String
    var score: Int

    fn __init__(out self, name: String, score: Int):
        self.name = name
        self.score = score

    fn describe(self) -> String:
        return self.name + ": " + String(self.score) + " puan"


def main():
    var player = Player("Ada", 36)
    print(player.describe())''',
        "file": r'''def main():
    with open("nexus_demo.txt", "w") as f:
        f.write("nexus\n")
    with open("nexus_demo.txt", "r") as f:
        print(f.read().strip())''',
        "error": r'''def main():
    try:
        var n = atol("abc")
        print(n)
    except:
        print("Hata bulundu")''',
        "gcd": r'''fn gcd(a: Int, b: Int) -> Int:
    var x = a
    var y = b
    while y != 0:
        var t = x % y
        x = y
        y = t
    return x


def main():
    print("gcd(48, 18) =", gcd(48, 18))''',
        "binsearch": r'''def main():
    var data = List[Int](1, 3, 5, 7, 9, 11)
    var target = 7
    var low = 0
    var high = len(data) - 1
    while low <= high:
        var mid = (low + high) // 2
        if data[mid] == target:
            print("Bulundu: indeks", mid)
            return
        elif data[mid] < target:
            low = mid + 1
        else:
            high = mid - 1''',
        "palindrome": r'''def main():
    var word = String("kayak")
    var ok = True
    for i in range(len(word) // 2):
        if word[i] != word[len(word) - 1 - i]:
            ok = False
    if ok:
        print(word + " bir palindrom")
    else:
        print(word + " bir palindrom degil")''',
    },
    params=(
        "def main():\n    for i in range(@A@, @B1@):\n        print(i)",
        "def main():\n    var total = 0\n    for i in range(@A@, @B1@):\n        total += i\n    print(total)",
        "def main():\n    for i in range(@A@, @B1@):\n        if @COND@:\n            print(i)",
        "def main():\n    var total = 0\n    for i in range(@A@, @B1@):\n        if @COND@:\n            total += i\n"
        "    print(total)",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ and @Y@"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "var count = 0\nvar name: String = \"Ada\"",
        "sabit": "alias MAX_SIZE = 100",
        "fonksiyon": "fn square(x: Int) -> Int:\n    return x * x",
        "kosul": "if x > 0:\n    print(\"pozitif\")\nelse:\n    print(\"pozitif degil\")",
        "dongu_for": "for i in range(10):\n    print(i)",
        "dongu_while": "while n > 0:\n    n -= 1",
        "liste": "var items = List[Int](1, 2, 3)\nitems.append(4)",
        "sozluk": "var ages = Dict[String, Int]()\nages[\"Ada\"] = 36",
        "sinif": "struct Point:\n    var x: Int\n    var y: Int",
        "hata": "try:\n    risky()\nexcept e:\n    print(e)",
        "import": "from collections import Dict\nfrom python import Python",
    },
    keywords="fn def struct trait var alias raises inout owned borrowed out self import from",
    builtins="print len range String Int Float64 Bool List Dict SIMD Python atol",
    signatures=("fn main()", "struct ", "alias ", "List[Int](", "(out self"),
)

CRYSTAL = ek(
    "crystal", "Crystal", ("crystal lang", "crystal dili", "crystal programlama"), ("crystal",),
    year=2014, creator="Ary Borenszweig, Juan Wajnerman ve Brian Cardiff (Manas Technology Solutions)",
    paradigm="nesne yönelimli, Ruby'ye benzer sözdizimi; makrolar, eşzamanlılık (fiber, kanal)",
    typing="statik, tür çıkarımlı; birleşim tipleri ve null güvenliği (`Nil` birleşimde açıkça yer alır)",
    execution="derlenir (LLVM) — yerel makine kodu",
    memory="çöp toplayıcı (Boehm GC)",
    used_for="web arka uçları (Kemal, Lucky, Amber), komut satırı araçları, yüksek başarımlı servisler",
    tooling="crystal derleyicisi (`crystal run`, `crystal build`), shards (paket yöneticisi), crystal spec",
    ext=".cr", version="Crystal 1.x",
    card=("Crystal, 'Ruby kadar güzel, C kadar hızlı' sloganıyla ortaya çıkan, statik tipli ama tip yazımı "
          "nadiren gereken bir dildir. Derleyici tipleri kendi çıkarır, `nil` kaynaklı hataları derleme anında "
          "yakalar ve kodu LLVM ile yerel koda çevirir. Go'daki gibi fiber ve kanallarla eşzamanlılık, güçlü "
          "makrolar ve C kütüphanelerine doğrudan bağlama sunar; paketlere shard denir."),
    pitfalls=("Sözdizimi Ruby'ye benzese de metotlar derlemede tip denetiminden geçer: `nil` olabilecek değeri `not_nil!` ya da `if x` ile daralt.",
              "`\"abc\".to_i` ArgumentError fırlatır; hata istemiyorsan `to_i?` nil döndürür.",
              "Tam sayılar varsayılan Int32'dir; büyük değerler için `_i64` son eki kullan."),
    run_cmd="crystal run main.cr", toolchain="Crystal derleyicisi (crystal-lang.org)", comment="#",
    snippets={
        "hello": r'''puts "Merhaba, nexus!"''',
        "fibonacci": r'''def fibonacci(n)
  seq = [] of Int64
  a, b = 0_i64, 1_i64
  n.times do
    seq << a
    a, b = b, a + b
  end
  seq
end

puts fibonacci(10).join(" ")''',
        "factorial": r'''def factorial(n : Int64) : Int64
  n <= 1 ? 1_i64 : n * factorial(n - 1)
end

puts "10! = #{factorial(10_i64)}"''',
        "primes": r'''def prime?(n)
  return false if n < 2
  (2..Math.sqrt(n).to_i).none? { |i| n % i == 0 }
end

puts (2..30).select { |n| prime?(n) }.join(" ")''',
        "fizzbuzz": r'''(1..15).each do |i|
  if i % 15 == 0
    puts "FizzBuzz"
  elsif i % 3 == 0
    puts "Fizz"
  elsif i % 5 == 0
    puts "Buzz"
  else
    puts i
  end
end''',
        "reverse": r'''puts "nexus".reverse''',
        "sort": r'''puts [5, 3, 8, 1, 9, 2].sort.join(" ")''',
        "wordcount": r'''text = "elma armut elma kiraz armut elma"
counts = Hash(String, Int32).new(0)
text.split(" ").each { |word| counts[word] += 1 }
counts.keys.sort.each { |word| puts "#{word}: #{counts[word]}" }''',
        "class": r'''class Player
  getter name : String
  getter score : Int32

  def initialize(@name : String, @score : Int32)
  end

  def describe : String
    "#{@name}: #{@score} puan"
  end
end

puts Player.new("Ada", 36).describe''',
        "file": r'''File.write("nexus_demo.txt", "nexus\n")
puts File.read("nexus_demo.txt").strip''',
        "error": r'''begin
  n = "abc".to_i
  puts n
rescue ArgumentError
  puts "Hata bulundu"
end''',
        "gcd": r'''def gcd(a, b)
  while b != 0
    a, b = b, a % b
  end
  a
end

puts "gcd(48, 18) = #{gcd(48, 18)}"''',
        "binsearch": r'''def binary_search(data, target)
  low, high = 0, data.size - 1
  while low <= high
    mid = (low + high) // 2
    return mid if data[mid] == target
    if data[mid] < target
      low = mid + 1
    else
      high = mid - 1
    end
  end
  -1
end

puts "Bulundu: indeks #{binary_search([1, 3, 5, 7, 9, 11], 7)}"''',
        "palindrome": r'''word = "kayak"
if word == word.reverse
  puts "#{word} bir palindrom"
else
  puts "#{word} bir palindrom degil"
end''',
    },
    params=(
        "(@A@..@B@).each do |i|\n  puts i\nend",
        "total = 0_i64\n(@A@..@B@).each do |i|\n  total += i\nend\nputs total",
        "(@A@..@B@).each do |i|\n  puts i if @COND@\nend",
        "total = 0_i64\n(@A@..@B@).each do |i|\n  total += i if @COND@\nend\nputs total",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "count = 0\nname : String = \"Ada\"",
        "sabit": "MAX_SIZE = 100",
        "fonksiyon": "def square(x : Int32) : Int32\n  x * x\nend",
        "kosul": "if x > 0\n  puts \"pozitif\"\nelse\n  puts \"pozitif degil\"\nend",
        "dongu_for": "(1..10).each do |i|\n  puts i\nend",
        "dongu_while": "while n > 0\n  n -= 1\nend",
        "liste": "list = [1, 2, 3]\nlist << 4",
        "sozluk": "ages = {\"Ada\" => 36}\nages[\"Can\"] = 20",
        "sinif": "class Point\n  def initialize(@x : Int32, @y : Int32)\n  end\nend",
        "hata": "begin\n  risky\nrescue ex\n  puts ex.message\nend",
        "import": "require \"json\"",
        "lambda": "square = ->(x : Int32) { x * x }",
    },
    keywords="def end class struct module require getter setter property macro spawn begin rescue "
             "ensure elsif unless",
    builtins="puts print pp Array Hash String Int32 Int64 Float64 File JSON spawn Channel",
    signatures=("getter ", " : Int32", "_i64", "Hash(String, Int32)", "of Int64"),
)

VALA = ek(
    "vala", "Vala", ("vala", "vala dili", "gnome vala"),
    year=2006, creator="Jürg Billeter ve Raffaele Sandrini (GNOME projesi)",
    paradigm="nesne yönelimli (GObject), C# benzeri sözdizimi; sinyaller, özellikler",
    typing="statik, güçlü; tür çıkarımı (`var`), null olabilir tipler (`string?`)",
    execution="derlenir (valac önce C'ye çevirir, sonra GCC/Clang) — yerel makine kodu",
    memory="otomatik referans sayımı (GObject); sahiplik işaretleri (owned/unowned)",
    used_for="GNOME masaüstü uygulamaları (GTK), elementary OS uygulamaları, Linux araçları",
    tooling="valac, Meson + Ninja, GNOME Builder, vala-language-server",
    ext=".vala", version="Vala 0.56 (GLib 2.x)",
    card=("Vala, C# benzeri modern bir sözdizimiyle GObject tabanlı kod yazmayı sağlayan ve önce C'ye "
          "derlenen bir dildir; çalışma zamanı yükü yoktur. GNOME ekosisteminde GTK arayüzlü uygulamalar, "
          "özellikle elementary OS uygulamaları Vala ile yazılır. Sınıflar, arayüzler, sinyaller, özellikler, "
          "lambdalar ve istisna benzeri GError hata yönetimi sunar; C kütüphanelerine VAPI dosyalarıyla bağlanır."),
    pitfalls=("`int.parse (\"abc\")` hata fırlatmaz, 0 döner; hata için `int64.from_string` kullan.",
              "`print` printf gibidir ama satır sonunu kendin eklemelisin: `print (\"%s\\n\", s)`.",
              "Hata fırlatabilen metotlar `throws` ile işaretlenir; çağıran `try/catch` yazmazsa derleyici uyarır."),
    run_cmd="valac main.vala && ./main", toolchain="valac (Vala derleyicisi) + GLib", comment="//",
    snippets={
        "hello": r'''void main () {
    print ("Merhaba, nexus!\n");
}''',
        "fibonacci": r'''void main () {
    var sb = new StringBuilder ();
    int64 a = 0, b = 1;
    for (int i = 0; i < 10; i++) {
        if (i > 0) {
            sb.append (" ");
        }
        sb.append (a.to_string ());
        int64 t = a + b;
        a = b;
        b = t;
    }
    print ("%s\n", sb.str);
}''',
        "factorial": r'''int64 factorial (int n) {
    return n <= 1 ? 1 : n * factorial (n - 1);
}

void main () {
    print ("10! = %s\n", factorial (10).to_string ());
}''',
        "primes": r'''bool is_prime (int n) {
    if (n < 2) {
        return false;
    }
    for (int i = 2; i * i <= n; i++) {
        if (n % i == 0) {
            return false;
        }
    }
    return true;
}

void main () {
    var sb = new StringBuilder ();
    for (int n = 2; n <= 30; n++) {
        if (is_prime (n)) {
            if (sb.len > 0) {
                sb.append (" ");
            }
            sb.append (n.to_string ());
        }
    }
    print ("%s\n", sb.str);
}''',
        "fizzbuzz": r'''void main () {
    for (int i = 1; i <= 15; i++) {
        if (i % 15 == 0) {
            print ("FizzBuzz\n");
        } else if (i % 3 == 0) {
            print ("Fizz\n");
        } else if (i % 5 == 0) {
            print ("Buzz\n");
        } else {
            print ("%d\n", i);
        }
    }
}''',
        "reverse": r'''void main () {
    print ("%s\n", "nexus".reverse ());
}''',
        "sort": r'''void main () {
    int[] numbers = {5, 3, 8, 1, 9, 2};
    for (int i = 1; i < numbers.length; i++) {
        int key = numbers[i];
        int j = i - 1;
        while (j >= 0 && numbers[j] > key) {
            numbers[j + 1] = numbers[j];
            j--;
        }
        numbers[j + 1] = key;
    }
    var sb = new StringBuilder ();
    foreach (int n in numbers) {
        if (sb.len > 0) {
            sb.append (" ");
        }
        sb.append (n.to_string ());
    }
    print ("%s\n", sb.str);
}''',
        "wordcount": r'''void main () {
    string text = "elma armut elma kiraz armut elma";
    var counts = new HashTable<string, int> (str_hash, str_equal);
    foreach (string word in text.split (" ")) {
        counts[word] = counts[word] + 1;
    }
    var words = counts.get_keys ();
    words.sort (strcmp);
    foreach (string word in words) {
        print ("%s: %d\n", word, counts[word]);
    }
}''',
        "class": r'''class Player : Object {
    public string name { get; construct; }
    public int score { get; construct; }

    public Player (string name, int score) {
        Object (name: name, score: score);
    }

    public string describe () {
        return "%s: %d puan".printf (name, score);
    }
}

void main () {
    var player = new Player ("Ada", 36);
    print ("%s\n", player.describe ());
}''',
        "file": r'''void main () {
    try {
        FileUtils.set_contents ("nexus_demo.txt", "nexus\n");
        string content;
        FileUtils.get_contents ("nexus_demo.txt", out content);
        print ("%s\n", content.strip ());
    } catch (FileError e) {
        stderr.printf ("%s\n", e.message);
    }
}''',
        "error": r'''void main () {
    try {
        int64 n;
        int64.from_string ("abc", out n);
        print ("%s\n", n.to_string ());
    } catch (NumberParserError e) {
        print ("Hata bulundu\n");
    }
}''',
        "gcd": r'''int gcd (int a, int b) {
    while (b != 0) {
        int t = a % b;
        a = b;
        b = t;
    }
    return a;
}

void main () {
    print ("gcd(48, 18) = %d\n", gcd (48, 18));
}''',
        "binsearch": r'''int binary_search (int[] data, int target) {
    int low = 0, high = data.length - 1;
    while (low <= high) {
        int mid = (low + high) / 2;
        if (data[mid] == target) {
            return mid;
        } else if (data[mid] < target) {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return -1;
}

void main () {
    int[] data = {1, 3, 5, 7, 9, 11};
    print ("Bulundu: indeks %d\n", binary_search (data, 7));
}''',
        "palindrome": r'''void main () {
    string word = "kayak";
    if (word == word.reverse ()) {
        print ("%s bir palindrom\n", word);
    } else {
        print ("%s bir palindrom degil\n", word);
    }
}''',
    },
    params=(
        "void main () {\n    for (int i = @A@; i <= @B@; i++) {\n        print (\"%d\\n\", i);\n    }\n}",
        "void main () {\n    int64 total = 0;\n    for (int i = @A@; i <= @B@; i++) {\n        total += i;\n    }\n"
        "    print (\"%s\\n\", total.to_string ());\n}",
        "void main () {\n    for (int i = @A@; i <= @B@; i++) {\n        if (@COND@) {\n            print (\"%d\\n\", i);\n"
        "        }\n    }\n}",
        "void main () {\n    int64 total = 0;\n    for (int i = @A@; i <= @B@; i++) {\n        if (@COND@) {\n"
        "            total += i;\n        }\n    }\n    print (\"%s\\n\", total.to_string ());\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "int count = 0;\nvar name = \"Ada\";",
        "sabit": "const int MAX_SIZE = 100;",
        "fonksiyon": "int square (int x) {\n    return x * x;\n}",
        "kosul": "if (x > 0) {\n    print (\"pozitif\\n\");\n} else {\n    print (\"pozitif degil\\n\");\n}",
        "dongu_for": "for (int i = 0; i < 10; i++) {\n    print (\"%d\\n\", i);\n}",
        "dongu_while": "while (n > 0) {\n    n--;\n}",
        "liste": "var list = new GLib.List<string> ();\nlist.append (\"a\");",
        "sozluk": "var ages = new HashTable<string, int> (str_hash, str_equal);\nages[\"Ada\"] = 36;",
        "sinif": "class Point : Object {\n    public int x { get; set; }\n}",
        "hata": "try {\n    risky ();\n} catch (Error e) {\n    print (\"%s\\n\", e.message);\n}",
        "import": "using Gtk;",
        "lambda": "Func<int, int> square = (x) => x * x;",
    },
    keywords="class namespace using public private construct signal async yield throws owned unowned "
             "foreach var new",
    builtins="print stdout stderr StringBuilder HashTable FileUtils Object GLib Gtk string int64 printf",
    signatures=("void main () {", "print (\"", ".to_string ()", "using GLib;", ": Object {"),
)

PACKS = table(ADA, COBOL, DLANG, OBJECTIVEC, ODIN, VLANG, DELPHI, MOJO, CRYSTAL, VALA)
