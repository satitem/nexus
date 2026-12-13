"""Ek diller — kurumsal ve platform dilleri: ABAP, Apex, PL/SQL, T-SQL, Solidity, Ballerina, Haxe, Hack, Smalltalk,
Eiffel."""

from __future__ import annotations

from ._ek import ek, table


def _ind(s: str, n: int) -> str:
    pad = " " * n
    return "\n".join((pad + ln) if ln else "" for ln in s.split("\n"))


_SOL_HEAD = ('// SPDX-License-Identifier: MIT\npragma solidity ^0.8.24;\n\n'
             'import {Script, console} from "forge-std/Script.sol";\n\ncontract Main is Script {\n')


def _sol(run: str, helpers: str = "", mut: str = "pure") -> str:
    """Foundry betiği: `forge script main.sol` run() fonksiyonunu çağırır."""
    out = _SOL_HEAD
    if helpers:
        out += _ind(helpers, 4) + "\n\n"
    return out + f"    function run() public {mut} {{\n" + _ind(run, 8) + "\n    }\n}"


def _eif(body: str, local: str = "", features: str = "", rescue: str = "") -> str:
    """Eiffel kök sınıfı APPLICATION; `make` oluşturma yordamı programın girişidir."""
    out = "class\n    APPLICATION\n\ncreate\n    make\n\nfeature\n\n    make\n"
    if local:
        out += "        local\n" + _ind(local, 12) + "\n"
    out += "        do\n" + _ind(body, 12) + "\n"
    if rescue:
        out += "        rescue\n" + _ind(rescue, 12) + "\n"
    out += "        end\n"
    if features:
        out += "\n" + _ind(features, 4) + "\n"
    return out + "\nend"


ABAP = ek(
    "abap", "ABAP", ("abap", "sap abap", "abap dili", "abap objects", "abap cloud", "sap programlama"),
    year=1983, creator="SAP",
    paradigm="kurumsal iş uygulaması dili; prosedürel + nesne yönelimli (ABAP Objects), gömülü SQL",
    typing="statik, güçlü",
    execution="SAP uygulama sunucusunda ABAP çalışma zamanında yorumlanır (bayt kod)",
    memory="otomatik (çöp toplayıcı)",
    used_for="SAP ERP / S/4HANA özelleştirmeleri, raporlar, iş akışları, arayüzler (BAPI, RFC, OData)",
    tooling="ABAP Development Tools (Eclipse), SE38/SE80 (SAP GUI), abapGit, ABAP Unit",
    ext=".abap", version="ABAP 7.5x / ABAP Cloud",
    card=("ABAP (Advanced Business Application Programming), SAP sistemlerinin dilidir; dünyanın büyük "
          "şirketlerinin muhasebe, satın alma, üretim ve insan kaynakları süreçleri bu dille özelleştirilir. "
          "İfadeler nokta ile biter, veritabanı tablolarına doğrudan `SELECT` yazılabilir ve iç tablolar (internal "
          "table) temel veri yapısıdır. 7.40 sonrasında satır içi bildirimler (`DATA(x)`), dizge şablonları "
          "(`|...|`) ve `VALUE`, `COND`, `REDUCE` gibi ifadelerle modernleşmiştir."),
    pitfalls=("Her ifade nokta ile biter; `IF`, `LOOP` gibi bloklar da `ENDIF.`, `ENDLOOP.` ile kapanır.",
              "İç tablolar 1'den başlar; `sy-tabix`, `sy-index`, `sy-subrc` sistem alanları her işlemden sonra değişir.",
              "Dizge sabitlerinde 'tek tırnak' sabit uzunluklu karakter, `ters tırnak` ise string tipidir.",
              "Fonksiyon/metot çağrısında parantez içinde boşluk zorunludur: `lo_obj->run( )`."),
    run_cmd="SAP GUI (SE38) ya da ADT'de programı etkinleştirip çalıştır (F8)", toolchain="SAP NetWeaver ABAP",
    comment='"', index_base=1,
    snippets={
        "hello": r"""REPORT z_nexus.
WRITE / 'Merhaba, nexus!'.""",
        "fibonacci": r"""REPORT z_nexus.
DATA: a   TYPE i VALUE 0,
      b   TYPE i VALUE 1,
      t   TYPE i,
      out TYPE string.
DO 10 TIMES.
  IF sy-index > 1.
    out = out && ` `.
  ENDIF.
  out = out && |{ a }|.
  t = a + b.
  a = b.
  b = t.
ENDDO.
WRITE / out.""",
        "factorial": r"""REPORT z_nexus.
CLASS lcl_math DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS factorial IMPORTING n TYPE i RETURNING VALUE(r) TYPE i.
ENDCLASS.

CLASS lcl_math IMPLEMENTATION.
  METHOD factorial.
    r = COND #( WHEN n <= 1 THEN 1 ELSE n * factorial( n - 1 ) ).
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / |10! = { lcl_math=>factorial( 10 ) }|.""",
        "primes": r"""REPORT z_nexus.
DATA: out   TYPE string,
      n     TYPE i,
      i     TYPE i,
      prime TYPE abap_bool.
DO 29 TIMES.
  n = sy-index + 1.
  prime = abap_true.
  i = 2.
  WHILE i * i <= n.
    IF n MOD i = 0.
      prime = abap_false.
      EXIT.
    ENDIF.
    i = i + 1.
  ENDWHILE.
  IF prime = abap_true.
    out = |{ out } { n }|.
  ENDIF.
ENDDO.
WRITE / condense( out ).""",
        "fizzbuzz": r"""REPORT z_nexus.
DATA i TYPE i.
DO 15 TIMES.
  i = sy-index.
  IF i MOD 15 = 0.
    WRITE / 'FizzBuzz'.
  ELSEIF i MOD 3 = 0.
    WRITE / 'Fizz'.
  ELSEIF i MOD 5 = 0.
    WRITE / 'Buzz'.
  ELSE.
    WRITE / |{ i }|.
  ENDIF.
ENDDO.""",
        "reverse": r"""REPORT z_nexus.
WRITE / reverse( `nexus` ).""",
        "sort": r"""REPORT z_nexus.
DATA(nums) = VALUE int4_table( ( 5 ) ( 3 ) ( 8 ) ( 1 ) ( 9 ) ( 2 ) ).
SORT nums BY table_line.
DATA(out) = REDUCE string( INIT s = `` FOR n IN nums NEXT s = |{ s } { n }| ).
WRITE / condense( out ).""",
        "wordcount": r"""REPORT z_nexus.
TYPES: BEGIN OF ty_count,
         word  TYPE string,
         count TYPE i,
       END OF ty_count.
DATA counts TYPE SORTED TABLE OF ty_count WITH UNIQUE KEY word.
DATA line TYPE ty_count.
SPLIT `elma armut elma kiraz armut elma` AT ` ` INTO TABLE DATA(words).
LOOP AT words INTO DATA(w).
  line-word = w.
  line-count = 1.
  COLLECT line INTO counts.
ENDLOOP.
LOOP AT counts INTO DATA(c).
  WRITE / |{ c-word }: { c-count }|.
ENDLOOP.""",
        "class": r"""REPORT z_nexus.
CLASS lcl_player DEFINITION.
  PUBLIC SECTION.
    METHODS constructor IMPORTING iv_name TYPE string iv_score TYPE i.
    METHODS describe RETURNING VALUE(rv) TYPE string.
  PRIVATE SECTION.
    DATA mv_name TYPE string.
    DATA mv_score TYPE i.
ENDCLASS.

CLASS lcl_player IMPLEMENTATION.
  METHOD constructor.
    mv_name = iv_name.
    mv_score = iv_score.
  ENDMETHOD.
  METHOD describe.
    rv = |{ mv_name }: { mv_score } puan|.
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  DATA(p) = NEW lcl_player( iv_name = `Ada` iv_score = 36 ).
  WRITE / p->describe( ).""",
        "file": r"""REPORT z_nexus.
DATA(file) = `nexus_demo.txt`.
DATA line TYPE string.
OPEN DATASET file FOR OUTPUT IN TEXT MODE ENCODING DEFAULT.
TRANSFER `nexus` TO file.
CLOSE DATASET file.
OPEN DATASET file FOR INPUT IN TEXT MODE ENCODING DEFAULT.
READ DATASET file INTO line.
CLOSE DATASET file.
WRITE / line.""",
        "error": r"""REPORT z_nexus.
TRY.
    DATA(n) = CONV i( `abc` ).
    WRITE / n.
  CATCH cx_sy_conversion_no_number.
    WRITE / 'Hata bulundu'.
ENDTRY.""",
        "gcd": r"""REPORT z_nexus.
CLASS lcl_math DEFINITION.
  PUBLIC SECTION.
    CLASS-METHODS gcd IMPORTING a TYPE i b TYPE i RETURNING VALUE(r) TYPE i.
ENDCLASS.

CLASS lcl_math IMPLEMENTATION.
  METHOD gcd.
    r = COND #( WHEN b = 0 THEN a ELSE gcd( a = b b = a MOD b ) ).
  ENDMETHOD.
ENDCLASS.

START-OF-SELECTION.
  WRITE / |gcd(48, 18) = { lcl_math=>gcd( a = 48 b = 18 ) }|.""",
        "binsearch": r"""REPORT z_nexus.
DATA(items) = VALUE int4_table( ( 1 ) ( 3 ) ( 5 ) ( 7 ) ( 9 ) ( 11 ) ).
READ TABLE items WITH KEY table_line = 7 BINARY SEARCH TRANSPORTING NO FIELDS.
IF sy-subrc = 0.
  WRITE / |Bulundu: indeks { sy-tabix }|.
ENDIF.""",
        "palindrome": r"""REPORT z_nexus.
DATA(word) = `kayak`.
IF word = reverse( word ).
  WRITE / |{ word } bir palindrom|.
ELSE.
  WRITE / |{ word } bir palindrom degil|.
ENDIF.""",
    },
    notes={"file": "OPEN DATASET dosyayı kullanıcının bilgisayarına değil SAP uygulama sunucusuna yazar.",
           "binsearch": "READ TABLE ... BINARY SEARCH tablo sıralıyken çalışır; bulunan satır sy-tabix'tedir."},
    params=(
        "REPORT z_nexus.\nDATA i TYPE i VALUE @A@.\nWHILE i <= @B@.\n  WRITE / |{ i }|.\n  i = i + 1.\nENDWHILE.",
        "REPORT z_nexus.\nDATA: i     TYPE i VALUE @A@,\n      total TYPE i.\nWHILE i <= @B@.\n  total = total + i.\n"
        "  i = i + 1.\nENDWHILE.\nWRITE / |{ total }|.",
        "REPORT z_nexus.\nDATA i TYPE i VALUE @A@.\nWHILE i <= @B@.\n  IF @COND@.\n    WRITE / |{ i }|.\n  ENDIF.\n"
        "  i = i + 1.\nENDWHILE.",
        "REPORT z_nexus.\nDATA: i     TYPE i VALUE @A@,\n      total TYPE i.\nWHILE i <= @B@.\n  IF @COND@.\n"
        "    total = total + i.\n  ENDIF.\n  i = i + 1.\nENDWHILE.\nWRITE / |{ total }|.",
        "i MOD @K@ = 0", "i MOD @K@ <> 0", "@X@ AND @Y@"),
    syntax={
        "yorum": "\" satır sonu yorumu\n* satır başı yorumu",
        "degisken": "DATA lv_count TYPE i.\nDATA(lv_name) = `Ada`.",
        "sabit": "CONSTANTS lc_max TYPE i VALUE 100.",
        "fonksiyon": "METHOD square.\n  rv = iv_x * iv_x.\nENDMETHOD.",
        "kosul": "IF lv_x > 0.\n  WRITE / 'pozitif'.\nELSE.\n  WRITE / 'pozitif degil'.\nENDIF.",
        "dongu_for": "DO 10 TIMES.\n  WRITE / sy-index.\nENDDO.",
        "dongu_while": "WHILE lv_n > 0.\n  lv_n = lv_n - 1.\nENDWHILE.",
        "liste": "DATA(lt_items) = VALUE int4_table( ( 1 ) ( 2 ) ( 3 ) ).\nAPPEND 4 TO lt_items.",
        "sinif": "CLASS lcl_point DEFINITION.\n  PUBLIC SECTION.\n    DATA x TYPE i.\nENDCLASS.",
        "hata": "TRY.\n    lo_obj->risky( ).\n  CATCH cx_root INTO DATA(lx).\n    WRITE / lx->get_text( ).\nENDTRY.",
        "metin": "DATA(lv_upper) = to_upper( lv_name ).\nDATA(lv_msg) = |Merhaba { lv_name }|.",
        "giris": "SELECT * FROM sflight INTO TABLE @DATA(lt_flights) UP TO 10 ROWS.",
    },
    keywords="REPORT DATA TYPE VALUE IF ELSEIF ELSE ENDIF DO ENDDO WHILE ENDWHILE LOOP ENDLOOP CLASS METHOD "
             "ENDMETHOD TRY CATCH ENDTRY",
    builtins="WRITE SPLIT CONCATENATE SORT READ APPEND COLLECT condense reverse strlen lines NEW CONV COND "
             "REDUCE",
    signatures=("REPORT ", "WRITE / ", "ENDMETHOD.", "START-OF-SELECTION.", "ENDLOOP.", "sy-index"),
)

APEX = ek(
    "apex", "Apex (Salesforce)", ("salesforce apex", "apex dili", "apex kodu", "force com apex", "sfdc apex",
                                  "apex trigger"), ("apex",),
    year=2006, creator="Salesforce",
    paradigm="nesne yönelimli, Java benzeri; veritabanı (SOQL/DML) dilin içinde",
    typing="statik, güçlü; büyük/küçük harf duyarsız",
    execution="Salesforce bulut platformunda çok kiracılı (multitenant) olarak çalışır; yönetici sınırlar (governor limits)",
    memory="otomatik (çöp toplayıcı)",
    used_for="Salesforce özelleştirmeleri: tetikleyiciler (trigger), iş kuralları, entegrasyonlar, Lightning arka ucu",
    tooling="Salesforce CLI (sf), VS Code Salesforce eklentileri, Developer Console, Apex test çerçevesi",
    ext=".cls", version="Apex API 6x",
    card=("Apex, Salesforce platformunda çalışan, Java'ya çok benzeyen ama veritabanıyla iç içe tasarlanmış bir "
          "dildir: `[SELECT Id, Name FROM Account]` gibi SOQL sorguları ve `insert`, `update` gibi DML komutları "
          "doğrudan koda yazılır. Kod Salesforce'un bulutunda çalıştığı için sorgu, CPU ve bellek kullanımına "
          "'governor limit' denen katı sınırlar uygulanır; üretime almak için kodun en az %75'i testlerle "
          "kapsanmalıdır."),
    pitfalls=("`%` işleci yoktur; kalan için `Math.mod(a, b)` kullan.",
              "Dizgeler tek tırnakla yazılır ve `==` dizgeleri büyük/küçük harf duyarsız karşılaştırır; duyarlı için `.equals()`.",
              "Döngü içinde SOQL sorgusu ya da DML yapma; governor limit aşılır, toplu (bulk) işle.",
              "System.debug çıktısı konsola değil hata ayıklama günlüğüne (debug log) gider."),
    run_cmd="sf apex run --file main.apex", toolchain="Salesforce CLI + Salesforce org", comment="//",
    snippets={
        "hello": r"""System.debug('Merhaba, nexus!');""",
        "fibonacci": r"""Integer a = 0, b = 1;
List<String> fib = new List<String>();
for (Integer i = 0; i < 10; i++) {
    fib.add(String.valueOf(a));
    Integer t = a + b;
    a = b;
    b = t;
}
System.debug(String.join(fib, ' '));""",
        "factorial": r"""Long factorial(Integer n) {
    return n <= 1 ? 1 : n * factorial(n - 1);
}
System.debug('10! = ' + factorial(10));""",
        "primes": r"""Boolean isPrime(Integer n) {
    if (n < 2) return false;
    for (Integer i = 2; i * i <= n; i++) {
        if (Math.mod(n, i) == 0) return false;
    }
    return true;
}
List<Integer> primes = new List<Integer>();
for (Integer n = 2; n <= 30; n++) {
    if (isPrime(n)) primes.add(n);
}
System.debug(String.join(primes, ' '));""",
        "fizzbuzz": r"""for (Integer i = 1; i <= 15; i++) {
    if (Math.mod(i, 15) == 0) {
        System.debug('FizzBuzz');
    } else if (Math.mod(i, 3) == 0) {
        System.debug('Fizz');
    } else if (Math.mod(i, 5) == 0) {
        System.debug('Buzz');
    } else {
        System.debug(i);
    }
}""",
        "reverse": r"""System.debug('nexus'.reverse());""",
        "sort": r"""List<Integer> nums = new List<Integer>{5, 3, 8, 1, 9, 2};
nums.sort();
System.debug(String.join(nums, ' '));""",
        "wordcount": r"""Map<String, Integer> counts = new Map<String, Integer>();
for (String w : 'elma armut elma kiraz armut elma'.split(' ')) {
    Integer c = counts.containsKey(w) ? counts.get(w) : 0;
    counts.put(w, c + 1);
}
List<String> keys = new List<String>(counts.keySet());
keys.sort();
for (String k : keys) {
    System.debug(k + ': ' + counts.get(k));
}""",
        "class": r"""public class Player {
    public String name;
    public Integer score;

    public Player(String name, Integer score) {
        this.name = name;
        this.score = score;
    }

    public String describe() {
        return name + ': ' + score + ' puan';
    }
}

System.debug(new Player('Ada', 36).describe());""",
        "error": r"""try {
    Integer n = Integer.valueOf('abc');
    System.debug(n);
} catch (TypeException e) {
    System.debug('Hata bulundu');
}""",
        "gcd": r"""Integer gcd(Integer a, Integer b) {
    while (b != 0) {
        Integer t = Math.mod(a, b);
        a = b;
        b = t;
    }
    return a;
}
System.debug('gcd(48, 18) = ' + gcd(48, 18));""",
        "binsearch": r"""Integer binarySearch(List<Integer> items, Integer target) {
    Integer low = 0, high = items.size() - 1;
    while (low <= high) {
        Integer mid = (low + high) / 2;
        if (items[mid] == target) return mid;
        if (items[mid] < target) low = mid + 1; else high = mid - 1;
    }
    return -1;
}
System.debug('Bulundu: indeks ' + binarySearch(new List<Integer>{1, 3, 5, 7, 9, 11}, 7));""",
        "palindrome": r"""String word = 'kayak';
if (word.equals(word.reverse())) {
    System.debug(word + ' bir palindrom');
} else {
    System.debug(word + ' bir palindrom degil');
}""",
    },
    omits={"file": "Salesforce kodunun dosya sistemi yoktur; dosyalar ContentVersion gibi kayıtlar olarak "
                   "veritabanında saklanır."},
    notes={"hello": "Örnekler anonim Apex'tir (Developer Console > Execute Anonymous ya da `sf apex run`); "
                    "çıktı debug log'da USER_DEBUG satırı olarak görünür."},
    params=(
        "for (Integer i = @A@; i <= @B@; i++) {\n    System.debug(i);\n}",
        "Integer total = 0;\nfor (Integer i = @A@; i <= @B@; i++) {\n    total += i;\n}\nSystem.debug(total);",
        "for (Integer i = @A@; i <= @B@; i++) {\n    if (@COND@) System.debug(i);\n}",
        "Integer total = 0;\nfor (Integer i = @A@; i <= @B@; i++) {\n    if (@COND@) total += i;\n}\nSystem.debug(total);",
        "Math.mod(i, @K@) == 0", "Math.mod(i, @K@) != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "Integer count = 0;\nString name = 'Ada';",
        "sabit": "public static final Integer MAX_SIZE = 100;",
        "fonksiyon": "public static Integer square(Integer x) {\n    return x * x;\n}",
        "kosul": "if (x > 0) {\n    System.debug('pozitif');\n} else {\n    System.debug('pozitif degil');\n}",
        "dongu_for": "for (Account acc : [SELECT Id, Name FROM Account LIMIT 10]) {\n    System.debug(acc.Name);\n}",
        "dongu_while": "while (n > 0) {\n    n--;\n}",
        "liste": "List<Integer> items = new List<Integer>{1, 2, 3};\nitems.add(4);",
        "sozluk": "Map<String, Integer> ages = new Map<String, Integer>{'Ada' => 36};",
        "sinif": "public with sharing class AccountService {\n    public static void run() {}\n}",
        "hata": "try {\n    insert acc;\n} catch (DmlException e) {\n    System.debug(e.getMessage());\n}",
        "giris": "trigger AccountTrigger on Account (before insert) {\n    for (Account a : Trigger.new) {}\n}",
    },
    keywords="public private class static void if else for while return new try catch trigger with sharing "
             "insert update",
    builtins="System.debug String.valueOf String.join Math.mod Integer.valueOf List Map Set Database.insert "
             "Trigger.new SOQL Limits",
    signatures=("System.debug(", "Math.mod(", "new List<Integer>{", "with sharing", "[SELECT ", "Trigger.new"),
)

PLSQL = ek(
    "plsql", "PL/SQL", ("plsql", "pl sql", "oracle plsql", "oracle pl sql", "plsql dili", "pl sql dili"),
    fence="plsql", year=1991, creator="Oracle Corporation",
    paradigm="SQL'in prosedürel uzantısı; Ada'dan esinlenen blok yapılı dil, paketler ve nesne tipleri",
    typing="statik, güçlü",
    execution="Oracle veritabanı sunucusunda derlenip çalışır (ayrıca native derleme)",
    memory="otomatik (oturum belleği)",
    used_for="Oracle veritabanında saklı yordamlar, tetikleyiciler, paketler, toplu veri işleme",
    tooling="SQL*Plus, SQLcl, SQL Developer, utPLSQL (birim test)",
    ext=".sql", version="Oracle Database 19c / 23ai",
    card=("PL/SQL, Oracle veritabanının içinde çalışan prosedürel programlama dilidir: SQL sorgularını değişkenler, "
          "döngüler, koşullar ve istisnalarla birleştirir. Kod `DECLARE ... BEGIN ... EXCEPTION ... END;` "
          "bloklarından oluşur; saklı yordamlar, fonksiyonlar, paketler ve tetikleyiciler veritabanına derlenerek "
          "kaydedilir. Çıktı için `DBMS_OUTPUT.PUT_LINE`, toplu işlem için `BULK COLLECT` ve `FORALL` kullanılır."),
    pitfalls=("SQL*Plus'ta çıktıyı görmek için önce `SET SERVEROUTPUT ON` yazmalısın; bloklar `/` ile çalıştırılır.",
              "Atama `:=`, karşılaştırma `=` ile yapılır; boş dizge ('') NULL sayılır.",
              "`OUT`, `LOOP`, `LEVEL` gibi ayrılmış sözcükleri değişken adı yapma; `l_` / `v_` öneki yaygındır.",
              "Koleksiyonlar (nested table, varray) 1'den başlar."),
    run_cmd="sqlplus -s kullanici@veritabani @main.sql", toolchain="Oracle Database + SQL*Plus", comment="--",
    index_base=1,
    snippets={
        "hello": r"""SET SERVEROUTPUT ON
BEGIN
  DBMS_OUTPUT.PUT_LINE('Merhaba, nexus!');
END;
/""",
        "fibonacci": r"""SET SERVEROUTPUT ON
DECLARE
  a     NUMBER := 0;
  b     NUMBER := 1;
  t     NUMBER;
  l_out VARCHAR2(200);
BEGIN
  FOR i IN 1 .. 10 LOOP
    IF i > 1 THEN
      l_out := l_out || ' ';
    END IF;
    l_out := l_out || a;
    t := a + b;
    a := b;
    b := t;
  END LOOP;
  DBMS_OUTPUT.PUT_LINE(l_out);
END;
/""",
        "factorial": r"""SET SERVEROUTPUT ON
DECLARE
  FUNCTION factorial(n NUMBER) RETURN NUMBER IS
  BEGIN
    IF n <= 1 THEN
      RETURN 1;
    END IF;
    RETURN n * factorial(n - 1);
  END;
BEGIN
  DBMS_OUTPUT.PUT_LINE('10! = ' || factorial(10));
END;
/""",
        "primes": r"""SET SERVEROUTPUT ON
DECLARE
  l_out VARCHAR2(200);
  FUNCTION is_prime(n NUMBER) RETURN BOOLEAN IS
  BEGIN
    IF n < 2 THEN
      RETURN FALSE;
    END IF;
    FOR i IN 2 .. TRUNC(SQRT(n)) LOOP
      IF MOD(n, i) = 0 THEN
        RETURN FALSE;
      END IF;
    END LOOP;
    RETURN TRUE;
  END;
BEGIN
  FOR n IN 2 .. 30 LOOP
    IF is_prime(n) THEN
      l_out := l_out || CASE WHEN l_out IS NOT NULL THEN ' ' END || n;
    END IF;
  END LOOP;
  DBMS_OUTPUT.PUT_LINE(l_out);
END;
/""",
        "fizzbuzz": r"""SET SERVEROUTPUT ON
BEGIN
  FOR i IN 1 .. 15 LOOP
    IF MOD(i, 15) = 0 THEN
      DBMS_OUTPUT.PUT_LINE('FizzBuzz');
    ELSIF MOD(i, 3) = 0 THEN
      DBMS_OUTPUT.PUT_LINE('Fizz');
    ELSIF MOD(i, 5) = 0 THEN
      DBMS_OUTPUT.PUT_LINE('Buzz');
    ELSE
      DBMS_OUTPUT.PUT_LINE(i);
    END IF;
  END LOOP;
END;
/""",
        "reverse": r"""SET SERVEROUTPUT ON
DECLARE
  s VARCHAR2(20) := 'nexus';
  r VARCHAR2(20);
BEGIN
  FOR i IN REVERSE 1 .. LENGTH(s) LOOP
    r := r || SUBSTR(s, i, 1);
  END LOOP;
  DBMS_OUTPUT.PUT_LINE(r);
END;
/""",
        "sort": r"""SET SERVEROUTPUT ON
DECLARE
  l_out VARCHAR2(100);
BEGIN
  SELECT LISTAGG(COLUMN_VALUE, ' ') WITHIN GROUP (ORDER BY COLUMN_VALUE)
    INTO l_out
    FROM TABLE(sys.odcinumberlist(5, 3, 8, 1, 9, 2));
  DBMS_OUTPUT.PUT_LINE(l_out);
END;
/""",
        "wordcount": r"""SET SERVEROUTPUT ON
DECLARE
  c_text CONSTANT VARCHAR2(100) := 'elma armut elma kiraz armut elma';
BEGIN
  FOR r IN (
    SELECT word, COUNT(*) AS cnt
      FROM (SELECT REGEXP_SUBSTR(c_text, '[^ ]+', 1, LEVEL) AS word
              FROM dual
           CONNECT BY REGEXP_SUBSTR(c_text, '[^ ]+', 1, LEVEL) IS NOT NULL)
     GROUP BY word
     ORDER BY word
  ) LOOP
    DBMS_OUTPUT.PUT_LINE(r.word || ': ' || r.cnt);
  END LOOP;
END;
/""",
        "class": r"""SET SERVEROUTPUT ON
CREATE OR REPLACE TYPE player_t AS OBJECT (
  name  VARCHAR2(50),
  score NUMBER,
  MEMBER FUNCTION describe RETURN VARCHAR2
);
/
CREATE OR REPLACE TYPE BODY player_t AS
  MEMBER FUNCTION describe RETURN VARCHAR2 IS
  BEGIN
    RETURN name || ': ' || score || ' puan';
  END;
END;
/
DECLARE
  p player_t := player_t('Ada', 36);
BEGIN
  DBMS_OUTPUT.PUT_LINE(p.describe());
END;
/""",
        "file": r"""SET SERVEROUTPUT ON
DECLARE
  f      UTL_FILE.FILE_TYPE;
  l_line VARCHAR2(100);
BEGIN
  f := UTL_FILE.FOPEN('NEXUS_DIR', 'nexus_demo.txt', 'w');
  UTL_FILE.PUT_LINE(f, 'nexus');
  UTL_FILE.FCLOSE(f);
  f := UTL_FILE.FOPEN('NEXUS_DIR', 'nexus_demo.txt', 'r');
  UTL_FILE.GET_LINE(f, l_line);
  UTL_FILE.FCLOSE(f);
  DBMS_OUTPUT.PUT_LINE(l_line);
END;
/""",
        "error": r"""SET SERVEROUTPUT ON
DECLARE
  n NUMBER;
BEGIN
  n := TO_NUMBER('abc');
  DBMS_OUTPUT.PUT_LINE(n);
EXCEPTION
  WHEN VALUE_ERROR OR INVALID_NUMBER THEN
    DBMS_OUTPUT.PUT_LINE('Hata bulundu');
END;
/""",
        "gcd": r"""SET SERVEROUTPUT ON
DECLARE
  FUNCTION gcd(p_a NUMBER, p_b NUMBER) RETURN NUMBER IS
    a NUMBER := p_a;
    b NUMBER := p_b;
    t NUMBER;
  BEGIN
    WHILE b <> 0 LOOP
      t := MOD(a, b);
      a := b;
      b := t;
    END LOOP;
    RETURN a;
  END;
BEGIN
  DBMS_OUTPUT.PUT_LINE('gcd(48, 18) = ' || gcd(48, 18));
END;
/""",
        "binsearch": r"""SET SERVEROUTPUT ON
DECLARE
  TYPE num_tab IS TABLE OF NUMBER;
  items   num_tab := num_tab(1, 3, 5, 7, 9, 11);
  l_low   PLS_INTEGER := 1;
  l_high  PLS_INTEGER := items.COUNT;
  l_mid   PLS_INTEGER;
  l_found PLS_INTEGER := -1;
BEGIN
  WHILE l_low <= l_high AND l_found = -1 LOOP
    l_mid := TRUNC((l_low + l_high) / 2);
    IF items(l_mid) = 7 THEN
      l_found := l_mid;
    ELSIF items(l_mid) < 7 THEN
      l_low := l_mid + 1;
    ELSE
      l_high := l_mid - 1;
    END IF;
  END LOOP;
  DBMS_OUTPUT.PUT_LINE('Bulundu: indeks ' || l_found);
END;
/""",
        "palindrome": r"""SET SERVEROUTPUT ON
DECLARE
  w VARCHAR2(20) := 'kayak';
  r VARCHAR2(20);
BEGIN
  FOR i IN REVERSE 1 .. LENGTH(w) LOOP
    r := r || SUBSTR(w, i, 1);
  END LOOP;
  IF w = r THEN
    DBMS_OUTPUT.PUT_LINE(w || ' bir palindrom');
  ELSE
    DBMS_OUTPUT.PUT_LINE(w || ' bir palindrom degil');
  END IF;
END;
/""",
    },
    notes={"file": "UTL_FILE yalnızca veritabanı sunucusundaki dizin nesnelerine yazar; NEXUS_DIR'i bir DBA "
                   "`CREATE DIRECTORY` ile tanımlamalıdır.",
           "class": "Nesne tipleri şemaya kaydedilir (CREATE TYPE); oluşturmak için yetki gerekir."},
    params=(
        "SET SERVEROUTPUT ON\nBEGIN\n  FOR i IN @A@ .. @B@ LOOP\n    DBMS_OUTPUT.PUT_LINE(i);\n  END LOOP;\nEND;\n/",
        "SET SERVEROUTPUT ON\nDECLARE\n  total NUMBER := 0;\nBEGIN\n  FOR i IN @A@ .. @B@ LOOP\n    total := total + i;\n"
        "  END LOOP;\n  DBMS_OUTPUT.PUT_LINE(total);\nEND;\n/",
        "SET SERVEROUTPUT ON\nBEGIN\n  FOR i IN @A@ .. @B@ LOOP\n    IF @COND@ THEN\n      DBMS_OUTPUT.PUT_LINE(i);\n"
        "    END IF;\n  END LOOP;\nEND;\n/",
        "SET SERVEROUTPUT ON\nDECLARE\n  total NUMBER := 0;\nBEGIN\n  FOR i IN @A@ .. @B@ LOOP\n    IF @COND@ THEN\n"
        "      total := total + i;\n    END IF;\n  END LOOP;\n  DBMS_OUTPUT.PUT_LINE(total);\nEND;\n/",
        "MOD(i, @K@) = 0", "MOD(i, @K@) <> 0", "@X@ AND @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n/* blok yorum */",
        "degisken": "DECLARE\n  l_count NUMBER := 0;\n  l_name  employees.last_name%TYPE;",
        "sabit": "c_max CONSTANT NUMBER := 100;",
        "fonksiyon": "CREATE OR REPLACE FUNCTION square(x NUMBER) RETURN NUMBER IS\nBEGIN\n  RETURN x * x;\nEND;\n/",
        "kosul": "IF x > 0 THEN\n  DBMS_OUTPUT.PUT_LINE('pozitif');\nELSE\n  DBMS_OUTPUT.PUT_LINE('pozitif degil');\nEND IF;",
        "dongu_for": "FOR r IN (SELECT last_name FROM employees) LOOP\n  DBMS_OUTPUT.PUT_LINE(r.last_name);\nEND LOOP;",
        "dongu_while": "WHILE n > 0 LOOP\n  n := n - 1;\nEND LOOP;",
        "liste": "TYPE num_tab IS TABLE OF NUMBER;\nitems num_tab := num_tab(1, 2, 3);",
        "sozluk": "TYPE age_map IS TABLE OF NUMBER INDEX BY VARCHAR2(50);\nages age_map;\nages('Ada') := 36;",
        "hata": "EXCEPTION\n  WHEN NO_DATA_FOUND THEN\n    DBMS_OUTPUT.PUT_LINE('kayit yok');",
        "import": "CREATE OR REPLACE PACKAGE ortak AS\n  PROCEDURE log_msg(p_msg VARCHAR2);\nEND ortak;\n/",
    },
    keywords="DECLARE BEGIN END IF THEN ELSIF ELSE LOOP FOR WHILE EXCEPTION WHEN FUNCTION PROCEDURE RETURN "
             "CURSOR PACKAGE",
    builtins="DBMS_OUTPUT.PUT_LINE TO_NUMBER TO_CHAR SUBSTR LENGTH MOD TRUNC NVL LISTAGG UTL_FILE BULK COLLECT "
             "SQLERRM",
    signatures=("DBMS_OUTPUT.PUT_LINE(", "SET SERVEROUTPUT ON", "END LOOP;", ":= ", "\n/"),
)

TSQL = ek(
    "tsql", "T-SQL (Transact-SQL)", ("tsql", "t sql", "transact sql", "transact sql dili", "sql server", "mssql",
                                     "microsoft sql server", "ms sql"),
    fence="tsql", year=1987, creator="Sybase ve Microsoft",
    paradigm="SQL'in prosedürel uzantısı; toplu iş (batch) betikleri, saklı yordamlar",
    typing="statik, güçlü (SQL veri tipleri)",
    execution="SQL Server / Azure SQL veritabanı motorunda çalışır",
    memory="otomatik",
    used_for="SQL Server saklı yordamları, tetikleyiciler, raporlama sorguları, ETL betikleri",
    tooling="SQL Server Management Studio (SSMS), Azure Data Studio, sqlcmd, SSDT",
    ext=".sql", version="SQL Server 2022",
    card=("T-SQL, Microsoft SQL Server ve Azure SQL'in sorgu dilidir; standart SQL'e değişkenler (`DECLARE @x INT`), "
          "akış denetimi (`IF`, `WHILE`), `TRY...CATCH` hata yönetimi ve saklı yordamlar ekler. Betikler `GO` ile "
          "ayrılan toplu işlerden (batch) oluşur; `PRINT` mesaj yazar, `SELECT` sonuç kümesi döndürür. "
          "`STRING_SPLIT`, `STRING_AGG` ve pencere fonksiyonları gibi yerleşiklerle güçlü veri işleme sunar."),
    pitfalls=("Değişkenler `@` ile başlar ve önce `DECLARE` edilmelidir; bir değişken yalnızca kendi toplu işinde (GO'ya kadar) yaşar.",
              "Sayıyı metinle birleştirirken `CAST`/`CONCAT` kullan; `'a' + 1` dönüştürme hatası verir.",
              "Varsayılan harmanlama (collation) çoğunlukla büyük/küçük harf duyarsızdır: 'A' = 'a' doğru çıkar.",
              "`CREATE FUNCTION/PROCEDURE` kendi toplu işinde ilk ifade olmalıdır; öncesine `GO` koy."),
    run_cmd="sqlcmd -S sunucu -d veritabani -i main.sql", toolchain="SQL Server + sqlcmd", comment="--",
    snippets={
        "hello": r"""PRINT 'Merhaba, nexus!';""",
        "fibonacci": r"""DECLARE @a INT = 0, @b INT = 1, @t INT, @i INT = 1, @out VARCHAR(200) = '';
WHILE @i <= 10
BEGIN
    SET @out = @out + CASE WHEN @i > 1 THEN ' ' ELSE '' END + CAST(@a AS VARCHAR(10));
    SET @t = @a + @b;
    SET @a = @b;
    SET @b = @t;
    SET @i += 1;
END;
PRINT @out;""",
        "factorial": r"""CREATE OR ALTER FUNCTION dbo.Factorial (@n INT)
RETURNS BIGINT
AS
BEGIN
    IF @n <= 1 RETURN 1;
    RETURN @n * dbo.Factorial(@n - 1);
END;
GO
PRINT '10! = ' + CAST(dbo.Factorial(10) AS VARCHAR(20));""",
        "primes": r"""DECLARE @n INT = 2, @i INT, @prime BIT, @out VARCHAR(200) = '';
WHILE @n <= 30
BEGIN
    SET @prime = 1;
    SET @i = 2;
    WHILE @i * @i <= @n
    BEGIN
        IF @n % @i = 0 SET @prime = 0;
        SET @i += 1;
    END;
    IF @prime = 1 SET @out = @out + CASE WHEN @out = '' THEN '' ELSE ' ' END + CAST(@n AS VARCHAR(10));
    SET @n += 1;
END;
PRINT @out;""",
        "fizzbuzz": r"""DECLARE @i INT = 1;
WHILE @i <= 15
BEGIN
    IF @i % 15 = 0 PRINT 'FizzBuzz'
    ELSE IF @i % 3 = 0 PRINT 'Fizz'
    ELSE IF @i % 5 = 0 PRINT 'Buzz'
    ELSE PRINT @i;
    SET @i += 1;
END;""",
        "reverse": r"""PRINT REVERSE('nexus');""",
        "sort": r"""DECLARE @out VARCHAR(100);
SELECT @out = STRING_AGG(value, ' ') WITHIN GROUP (ORDER BY CAST(value AS INT))
FROM STRING_SPLIT('5 3 8 1 9 2', ' ');
PRINT @out;""",
        "wordcount": r"""DECLARE @out NVARCHAR(MAX);
SELECT @out = STRING_AGG(CONCAT(word, ': ', cnt), CHAR(10)) WITHIN GROUP (ORDER BY word)
FROM (
    SELECT value AS word, COUNT(*) AS cnt
    FROM STRING_SPLIT('elma armut elma kiraz armut elma', ' ')
    GROUP BY value
) AS t;
PRINT @out;""",
        "class": r"""-- T-SQL'de sınıf yoktur; tablo (kayıt) + sorgu kullanılır.
DECLARE @players TABLE (name VARCHAR(50), score INT);
INSERT INTO @players VALUES ('Ada', 36);
DECLARE @out VARCHAR(100);
SELECT @out = name + ': ' + CAST(score AS VARCHAR(10)) + ' puan' FROM @players;
PRINT @out;""",
        "error": r"""BEGIN TRY
    DECLARE @n INT = CAST('abc' AS INT);
    PRINT @n;
END TRY
BEGIN CATCH
    PRINT 'Hata bulundu';
END CATCH;""",
        "gcd": r"""DECLARE @a INT = 48, @b INT = 18, @t INT;
WHILE @b <> 0
BEGIN
    SET @t = @a % @b;
    SET @a = @b;
    SET @b = @t;
END;
PRINT 'gcd(48, 18) = ' + CAST(@a AS VARCHAR(10));""",
        "binsearch": r"""DECLARE @items TABLE (idx INT PRIMARY KEY, val INT);
INSERT INTO @items VALUES (0, 1), (1, 3), (2, 5), (3, 7), (4, 9), (5, 11);
DECLARE @low INT = 0, @high INT = 5, @mid INT, @v INT, @found INT = -1;
WHILE @low <= @high AND @found = -1
BEGIN
    SET @mid = (@low + @high) / 2;
    SELECT @v = val FROM @items WHERE idx = @mid;
    IF @v = 7 SET @found = @mid
    ELSE IF @v < 7 SET @low = @mid + 1
    ELSE SET @high = @mid - 1;
END;
PRINT 'Bulundu: indeks ' + CAST(@found AS VARCHAR(10));""",
        "palindrome": r"""DECLARE @w VARCHAR(20) = 'kayak';
IF @w = REVERSE(@w)
    PRINT @w + ' bir palindrom'
ELSE
    PRINT @w + ' bir palindrom degil';""",
    },
    omits={"file": "T-SQL'den dosya yazmak xp_cmdshell ya da bcp gibi güvenlik nedeniyle kapalı tutulan araçlar "
                   "ister; dosyalar istemci tarafında (sqlcmd -o, bcp) üretilir."},
    notes={"sort": "STRING_AGG ... WITHIN GROUP SQL Server 2017 ve sonrasında vardır."},
    params=(
        "DECLARE @i INT = @A@;\nWHILE @i <= @B@\nBEGIN\n    PRINT @i;\n    SET @i += 1;\nEND;",
        "DECLARE @i INT = @A@, @total INT = 0;\nWHILE @i <= @B@\nBEGIN\n    SET @total += @i;\n    SET @i += 1;\nEND;\n"
        "PRINT @total;",
        "DECLARE @i INT = @A@;\nWHILE @i <= @B@\nBEGIN\n    IF @COND@ PRINT @i;\n    SET @i += 1;\nEND;",
        "DECLARE @i INT = @A@, @total INT = 0;\nWHILE @i <= @B@\nBEGIN\n    IF @COND@ SET @total += @i;\n"
        "    SET @i += 1;\nEND;\nPRINT @total;",
        "@i % @K@ = 0", "@i % @K@ <> 0", "@X@ AND @Y@"),
    syntax={
        "yorum": "-- satır yorumu\n/* blok yorum */",
        "degisken": "DECLARE @count INT = 0;\nDECLARE @name NVARCHAR(50) = N'Ada';",
        "fonksiyon": "CREATE OR ALTER FUNCTION dbo.Square (@x INT)\nRETURNS INT\nAS\nBEGIN\n    RETURN @x * @x;\nEND;",
        "kosul": "IF @x > 0\n    PRINT 'pozitif'\nELSE\n    PRINT 'pozitif degil';",
        "dongu_while": "WHILE @n > 0\nBEGIN\n    SET @n -= 1;\nEND;",
        "liste": "DECLARE @items TABLE (val INT);\nINSERT INTO @items VALUES (1), (2), (3);",
        "metin": "SELECT UPPER(@name), LEN(@name), CONCAT(@name, N' Bey');",
        "hata": "BEGIN TRY\n    EXEC dbo.Risky;\nEND TRY\nBEGIN CATCH\n    PRINT ERROR_MESSAGE();\nEND CATCH;",
        "sinif": "CREATE TABLE dbo.Players (Id INT IDENTITY PRIMARY KEY, Name NVARCHAR(50), Score INT);",
        "import": "EXEC dbo.LoadCustomers @City = N'Ankara';",
    },
    keywords="DECLARE SET SELECT FROM WHERE IF ELSE WHILE BEGIN END TRY CATCH PRINT EXEC PROCEDURE FUNCTION "
             "RETURN GO",
    builtins="CAST CONVERT CONCAT LEN SUBSTRING REVERSE STRING_SPLIT STRING_AGG ISNULL COALESCE GETDATE "
             "ERROR_MESSAGE",
    signatures=("DECLARE @", "PRINT ", "SET @", "BEGIN TRY", "END CATCH", "\nGO\n"),
)

SOLIDITY = ek(
    "solidity", "Solidity", ("solidity", "solidity dili", "akilli sozlesme dili", "ethereum solidity", "sol dili"),
    year=2014, creator="Gavin Wood, Christian Reitwiessner ve Ethereum ekibi",
    paradigm="sözleşme (contract) odaklı, nesne yönelimli; kalıtım, kütüphaneler, olaylar",
    typing="statik, güçlü",
    execution="EVM bayt koduna derlenir; Ethereum ve EVM uyumlu zincirlerde çalışır",
    memory="storage (kalıcı, pahalı), memory (geçici), calldata; her işlem gas ile ödenir",
    used_for="akıllı sözleşmeler: tokenlar (ERC-20, ERC-721), merkeziyetsiz finans (DeFi), DAO'lar",
    tooling="solc, Foundry (forge), Hardhat, Remix IDE, OpenZeppelin kütüphaneleri, Slither",
    ext=".sol", version="Solidity 0.8.x",
    card=("Solidity, Ethereum sanal makinesinde (EVM) çalışan akıllı sözleşmeleri yazmak için tasarlanmış, "
          "JavaScript ve C++'tan esinlenen bir dildir. Her sözleşme kalıcı durum değişkenleri, fonksiyonlar ve "
          "olaylar içerir; yazılan her işlem gas ücretiyle ödendiği için verimlilik çok önemlidir. Dağıtılan kod "
          "değiştirilemediği için güvenlik açıkları (yeniden giriş, taşma, yetki hataları) ciddi kayıplara yol "
          "açabilir; 0.8 sürümünden beri aritmetik taşmalar otomatik olarak geri alınır."),
    pitfalls=("Kayan noktalı sayı yoktur; para hesapları en küçük birim (wei) cinsinden tam sayıyla yapılır.",
              "Dizgeler sınırlıdır: karşılaştırma için `keccak256(bytes(a)) == keccak256(bytes(b))` gerekir.",
              "Dış çağrıdan önce durumu güncelle (checks-effects-interactions); yoksa yeniden giriş (reentrancy) açığı doğar.",
              "try/catch yalnızca dış çağrılarda (`this.f()`, başka sözleşme) çalışır."),
    run_cmd="forge script main.sol", toolchain="Foundry (forge) + forge-std", comment="//",
    snippets={
        "hello": _sol('console.log("Merhaba, nexus!");'),
        "fibonacci": _sol('uint256 a = 0;\nuint256 b = 1;\nstring memory out = vm.toString(a);\n'
                          'for (uint256 i = 1; i < 10; i++) {\n    (a, b) = (b, a + b);\n'
                          '    out = string.concat(out, " ", vm.toString(a));\n}\nconsole.log(out);'),
        "factorial": _sol('console.log(string.concat("10! = ", vm.toString(factorial(10))));',
                          "function factorial(uint256 n) internal pure returns (uint256) {\n"
                          "    return n <= 1 ? 1 : n * factorial(n - 1);\n}"),
        "primes": _sol('string memory out;\nfor (uint256 n = 2; n <= 30; n++) {\n    if (!isPrime(n)) continue;\n'
                       '    if (bytes(out).length > 0) out = string.concat(out, " ");\n'
                       '    out = string.concat(out, vm.toString(n));\n}\nconsole.log(out);',
                       "function isPrime(uint256 n) internal pure returns (bool) {\n    if (n < 2) return false;\n"
                       "    for (uint256 i = 2; i * i <= n; i++) {\n        if (n % i == 0) return false;\n    }\n"
                       "    return true;\n}"),
        "fizzbuzz": _sol('for (uint256 i = 1; i <= 15; i++) {\n    if (i % 15 == 0) console.log("FizzBuzz");\n'
                         '    else if (i % 3 == 0) console.log("Fizz");\n    else if (i % 5 == 0) console.log("Buzz");\n'
                         '    else console.log(i);\n}'),
        "reverse": _sol('bytes memory s = bytes("nexus");\nbytes memory r = new bytes(s.length);\n'
                        'for (uint256 i = 0; i < s.length; i++) {\n    r[i] = s[s.length - 1 - i];\n}\n'
                        'console.log(string(r));'),
        "sort": _sol('uint256[6] memory a = [uint256(5), 3, 8, 1, 9, 2];\nfor (uint256 i = 0; i < a.length; i++) {\n'
                     '    for (uint256 j = i + 1; j < a.length; j++) {\n'
                     '        if (a[j] < a[i]) (a[i], a[j]) = (a[j], a[i]);\n    }\n}\n'
                     'string memory out = vm.toString(a[0]);\nfor (uint256 i = 1; i < a.length; i++) {\n'
                     '    out = string.concat(out, " ", vm.toString(a[i]));\n}\nconsole.log(out);'),
        "wordcount": _sol(
            'string[6] memory words = [string("elma"), "armut", "elma", "kiraz", "armut", "elma"];\n'
            'string[6] memory keys;\nuint256[6] memory counts;\nuint256 n = 0;\n'
            'for (uint256 i = 0; i < words.length; i++) {\n    uint256 j = 0;\n'
            '    while (j < n && keccak256(bytes(keys[j])) != keccak256(bytes(words[i]))) j++;\n'
            '    if (j == n) {\n        keys[n] = words[i];\n        n++;\n    }\n    counts[j]++;\n}\n'
            'for (uint256 i = 0; i < n; i++) {\n    for (uint256 j = i + 1; j < n; j++) {\n'
            '        if (less(keys[j], keys[i])) {\n            (keys[i], keys[j]) = (keys[j], keys[i]);\n'
            '            (counts[i], counts[j]) = (counts[j], counts[i]);\n        }\n    }\n}\n'
            'for (uint256 i = 0; i < n; i++) {\n'
            '    console.log(string.concat(keys[i], ": ", vm.toString(counts[i])));\n}',
            "function less(string memory x, string memory y) internal pure returns (bool) {\n"
            "    bytes memory a = bytes(x);\n    bytes memory b = bytes(y);\n"
            "    uint256 n = a.length < b.length ? a.length : b.length;\n    for (uint256 i = 0; i < n; i++) {\n"
            "        if (a[i] != b[i]) return a[i] < b[i];\n    }\n    return a.length < b.length;\n}"),
        "class": _sol('console.log(describe(Player("Ada", 36)));',
                      "struct Player {\n    string name;\n    uint256 score;\n}\n\n"
                      "function describe(Player memory p) internal pure returns (string memory) {\n"
                      '    return string.concat(p.name, ": ", vm.toString(p.score), " puan");\n}'),
        "error": _sol('try this.parse("abc") returns (uint256 n) {\n    console.log(n);\n} catch {\n'
                      '    console.log("Hata bulundu");\n}',
                      "function parse(string memory s) external pure returns (uint256 n) {\n"
                      "    bytes memory b = bytes(s);\n    for (uint256 i = 0; i < b.length; i++) {\n"
                      '        require(b[i] >= "0" && b[i] <= "9", "gecersiz sayi");\n'
                      "        n = n * 10 + (uint8(b[i]) - 48);\n    }\n}", mut="view"),
        "gcd": _sol('console.log(string.concat("gcd(48, 18) = ", vm.toString(gcd(48, 18))));',
                    "function gcd(uint256 a, uint256 b) internal pure returns (uint256) {\n"
                    "    return b == 0 ? a : gcd(b, a % b);\n}"),
        "binsearch": _sol('uint256[6] memory items = [uint256(1), 3, 5, 7, 9, 11];\n'
                          'console.log(string.concat("Bulundu: indeks ", vm.toString(binarySearch(items, 7))));',
                          "function binarySearch(uint256[6] memory a, uint256 target) internal pure returns (int256) {\n"
                          "    int256 low = 0;\n    int256 high = int256(a.length) - 1;\n    while (low <= high) {\n"
                          "        int256 mid = (low + high) / 2;\n        uint256 v = a[uint256(mid)];\n"
                          "        if (v == target) return mid;\n        if (v < target) low = mid + 1;\n"
                          "        else high = mid - 1;\n    }\n    return -1;\n}"),
        "palindrome": _sol('string memory word = "kayak";\nbytes memory s = bytes(word);\n'
                           'bytes memory r = new bytes(s.length);\nfor (uint256 i = 0; i < s.length; i++) {\n'
                           '    r[i] = s[s.length - 1 - i];\n}\nif (keccak256(s) == keccak256(r)) {\n'
                           '    console.log(string.concat(word, " bir palindrom"));\n} else {\n'
                           '    console.log(string.concat(word, " bir palindrom degil"));\n}'),
    },
    omits={"file": "Akıllı sözleşmeler dosya sistemine erişemez; veri zincirde (storage) ya da IPFS gibi dış "
                   "depolarda tutulur."},
    notes={"hello": "Örnekler Foundry betiğidir: `forge script main.sol` run() fonksiyonunu yerel bir EVM'de çalıştırır; "
                    "console.log ve vm.toString forge-std'den gelir.",
           "class": "Solidity'de sınıfın karşılığı sözleşmedir (contract); kayıt için struct kullanılır."},
    params=(
        _sol("for (uint256 i = @A@; i <= @B@; i++) {\n    console.log(i);\n}"),
        _sol("uint256 total = 0;\nfor (uint256 i = @A@; i <= @B@; i++) {\n    total += i;\n}\nconsole.log(total);"),
        _sol("for (uint256 i = @A@; i <= @B@; i++) {\n    if (@COND@) console.log(i);\n}"),
        _sol("uint256 total = 0;\nfor (uint256 i = @A@; i <= @B@; i++) {\n    if (@COND@) total += i;\n}\n"
             "console.log(total);"),
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/// NatSpec belge yorumu",
        "degisken": "uint256 public count;\naddress public owner = msg.sender;",
        "sabit": "uint256 public constant MAX_SUPPLY = 10_000;",
        "fonksiyon": "function square(uint256 x) public pure returns (uint256) {\n    return x * x;\n}",
        "kosul": "if (msg.value > 0) {\n    emit Paid(msg.sender, msg.value);\n} else {\n    revert(\"odeme yok\");\n}",
        "dongu_for": "for (uint256 i = 0; i < items.length; i++) {\n    total += items[i];\n}",
        "dongu_while": "while (n > 0) {\n    n--;\n}",
        "liste": "uint256[] public items;\nitems.push(4);",
        "sozluk": "mapping(address => uint256) public balances;\nbalances[msg.sender] += msg.value;",
        "sinif": "contract Token is ERC20 {\n    constructor() ERC20(\"Nexus\", \"NXS\") {}\n}",
        "hata": "require(balances[msg.sender] >= amount, \"yetersiz bakiye\");\nerror Unauthorized(address caller);",
        "import": "import {ERC20} from \"@openzeppelin/contracts/token/ERC20/ERC20.sol\";",
    },
    keywords="contract function returns public private internal external view pure payable memory storage "
             "mapping require emit event modifier",
    builtins="msg.sender msg.value block.timestamp keccak256 abi.encodePacked require revert assert "
             "string.concat address uint256 bytes",
    signatures=("pragma solidity", "contract ", "uint256 ", " memory ", "msg.sender", "SPDX-License-Identifier"),
)

BALLERINA = ek(
    "ballerina", "Ballerina", ("ballerina dili", "ballerina lang", "ballerina programlama", "bal dili"),
    ("ballerina",),
    year=2017, creator="WSO2 (Sanjiva Weerawarana ve ekibi)",
    paradigm="ağ odaklı (network-first) genel amaçlı dil; yapısal tipler, eşzamanlılık (worker)",
    typing="statik, yapısal (structural) tip sistemi; birleşim tipleri (int|error)",
    execution="JVM bayt koduna derlenir (jBallerina)",
    memory="otomatik (JVM çöp toplayıcısı)",
    used_for="mikroservisler, API entegrasyonları, bulut-yerel uygulamalar, veri dönüşümü",
    tooling="bal (derleme, test, paket), Ballerina Central, VS Code Ballerina eklentisi (sıra diyagramı görünümü)",
    ext=".bal", version="Ballerina 2201.x (Swan Lake)",
    card=("Ballerina, ağ servisleri ve entegrasyonlar için tasarlanmış, HTTP, gRPC, JSON ve XML'i dilin "
          "birinci sınıf parçası yapan açık kaynaklı bir dildir. Servisler `service /api on new http:Listener(8080)` "
          "gibi doğrudan dilde tanımlanır; kod aynı zamanda sıra diyagramı olarak görselleştirilebilir. Hatalar "
          "istisna değil değerdir: fonksiyonlar `int|error` döndürür ve `check` ile hata yukarı aktarılır."),
    pitfalls=("Hatalar değerdir; `check` ifadesi hatayı çağırana aktarır, bu yüzden fonksiyon `returns error?` bildirmelidir.",
              "`join`, `map`, `string` gibi ayrılmış sözcükler tırnakla kullanılır: `string:'join(\" \", ...parts)`.",
              "Kapsamlı aralık `1 ... 10`, yarı açık aralık `0 ..< 10` biçimindedir."),
    run_cmd="bal run main.bal", toolchain="Ballerina (bal)", comment="//",
    snippets={
        "hello": r"""import ballerina/io;

public function main() {
    io:println("Merhaba, nexus!");
}""",
        "fibonacci": r"""import ballerina/io;

public function main() {
    int a = 0;
    int b = 1;
    string[] fib = [];
    foreach int _ in 0 ..< 10 {
        fib.push(a.toString());
        int t = a + b;
        a = b;
        b = t;
    }
    io:println(string:'join(" ", ...fib));
}""",
        "factorial": r"""import ballerina/io;

function factorial(int n) returns int {
    return n <= 1 ? 1 : n * factorial(n - 1);
}

public function main() {
    io:println("10! = ", factorial(10));
}""",
        "primes": r"""import ballerina/io;

function isPrime(int n) returns boolean {
    if n < 2 {
        return false;
    }
    int i = 2;
    while i * i <= n {
        if n % i == 0 {
            return false;
        }
        i += 1;
    }
    return true;
}

public function main() {
    string[] primes = [];
    foreach int n in 2 ... 30 {
        if isPrime(n) {
            primes.push(n.toString());
        }
    }
    io:println(string:'join(" ", ...primes));
}""",
        "fizzbuzz": r"""import ballerina/io;

public function main() {
    foreach int i in 1 ... 15 {
        if i % 15 == 0 {
            io:println("FizzBuzz");
        } else if i % 3 == 0 {
            io:println("Fizz");
        } else if i % 5 == 0 {
            io:println("Buzz");
        } else {
            io:println(i);
        }
    }
}""",
        "reverse": r"""import ballerina/io;

public function main() {
    string r = "";
    foreach string:Char c in "nexus" {
        r = c + r;
    }
    io:println(r);
}""",
        "sort": r"""import ballerina/io;

public function main() {
    int[] nums = [5, 3, 8, 1, 9, 2];
    int[] sorted = nums.sort();
    string[] parts = [];
    foreach int n in sorted {
        parts.push(n.toString());
    }
    io:println(string:'join(" ", ...parts));
}""",
        "wordcount": r"""import ballerina/io;

public function main() {
    string[] words = re ` `.split("elma armut elma kiraz armut elma");
    map<int> counts = {};
    foreach string w in words {
        counts[w] = (counts[w] ?: 0) + 1;
    }
    foreach string k in counts.keys().sort() {
        io:println(k, ": ", counts[k] ?: 0);
    }
}""",
        "class": r"""import ballerina/io;

class Player {
    string name;
    int score;

    function init(string name, int score) {
        self.name = name;
        self.score = score;
    }

    function describe() returns string {
        return string `${self.name}: ${self.score} puan`;
    }
}

public function main() {
    Player p = new ("Ada", 36);
    io:println(p.describe());
}""",
        "file": r"""import ballerina/io;

public function main() returns error? {
    check io:fileWriteString("nexus_demo.txt", "nexus\n");
    string content = check io:fileReadString("nexus_demo.txt");
    io:println(content.trim());
}""",
        "error": r"""import ballerina/io;

public function main() {
    int|error n = int:fromString("abc");
    if n is error {
        io:println("Hata bulundu");
    } else {
        io:println(n);
    }
}""",
        "gcd": r"""import ballerina/io;

function gcd(int a, int b) returns int {
    return b == 0 ? a : gcd(b, a % b);
}

public function main() {
    io:println("gcd(48, 18) = ", gcd(48, 18));
}""",
        "binsearch": r"""import ballerina/io;

function binarySearch(int[] items, int target) returns int {
    int low = 0;
    int high = items.length() - 1;
    while low <= high {
        int mid = (low + high) / 2;
        if items[mid] == target {
            return mid;
        }
        if items[mid] < target {
            low = mid + 1;
        } else {
            high = mid - 1;
        }
    }
    return -1;
}

public function main() {
    io:println("Bulundu: indeks ", binarySearch([1, 3, 5, 7, 9, 11], 7));
}""",
        "palindrome": r"""import ballerina/io;

public function main() {
    string word = "kayak";
    string r = "";
    foreach string:Char c in word {
        r = c + r;
    }
    if word == r {
        io:println(word, " bir palindrom");
    } else {
        io:println(word, " bir palindrom degil");
    }
}""",
    },
    params=(
        "import ballerina/io;\n\npublic function main() {\n    foreach int i in @A@ ... @B@ {\n        io:println(i);\n"
        "    }\n}",
        "import ballerina/io;\n\npublic function main() {\n    int total = 0;\n    foreach int i in @A@ ... @B@ {\n"
        "        total += i;\n    }\n    io:println(total);\n}",
        "import ballerina/io;\n\npublic function main() {\n    foreach int i in @A@ ... @B@ {\n        if @COND@ {\n"
        "            io:println(i);\n        }\n    }\n}",
        "import ballerina/io;\n\npublic function main() {\n    int total = 0;\n    foreach int i in @A@ ... @B@ {\n"
        "        if @COND@ {\n            total += i;\n        }\n    }\n    io:println(total);\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu",
        "degisken": "int count = 0;\nvar name = \"Ada\";",
        "sabit": "const int MAX_SIZE = 100;",
        "fonksiyon": "function square(int x) returns int {\n    return x * x;\n}",
        "kosul": "if x > 0 {\n    io:println(\"pozitif\");\n} else {\n    io:println(\"pozitif degil\");\n}",
        "dongu_for": "foreach int i in 1 ... 10 {\n    io:println(i);\n}",
        "dongu_while": "while n > 0 {\n    n -= 1;\n}",
        "liste": "int[] items = [1, 2, 3];\nitems.push(4);",
        "sozluk": "map<int> ages = {\"Ada\": 36};\nages[\"Can\"] = 20;",
        "sinif": "type Point record {|\n    int x;\n    int y;\n|};",
        "hata": "int|error n = int:fromString(s);\nint v = check int:fromString(s);",
        "import": "import ballerina/http;",
        "lambda": "var double = function(int x) returns int => x * 2;",
    },
    keywords="import public function returns if else foreach while return check type record class service "
             "resource error",
    builtins="io:println io:fileReadString io:fileWriteString int:fromString string:join length push sort keys "
             "toString http:Listener http:Client",
    signatures=("import ballerina/", "public function main()", "io:println(", " returns ", "string:Char"),
)

HAXE = ek(
    "haxe", "Haxe", ("haxe", "haxe dili", "haxe lang", "openfl haxe", "heaps haxe"),
    year=2005, creator="Nicolas Cannasse",
    paradigm="nesne yönelimli + fonksiyonel; makrolar, cebirsel veri tipleri (enum), soyut tipler",
    typing="statik, güçlü, tip çıkarımlı",
    execution="birçok hedefe çevrilir: JavaScript, C++, C#, Java, Python, Lua, PHP, HashLink, Neko; ayrıca --interp",
    memory="hedef platforma göre (çoğunlukla çöp toplayıcı)",
    used_for="çok platformlu oyunlar (Dead Cells, Northgard), oyun motorları (Heaps, OpenFL, HaxeFlixel), araçlar",
    tooling="haxe derleyicisi, haxelib, HashLink VM, Lix, VS Code Haxe eklentisi",
    ext=".hx", version="Haxe 4.3", filename="Main.hx",
    card=("Haxe, tek bir kaynak koddan JavaScript, C++, C#, Python, Lua ve daha birçok hedefe derlenebilen "
          "çok platformlu bir dildir. ActionScript'e benzeyen sözdizimine güçlü tip çıkarımı, desen eşleme, "
          "makrolar ve soyut tipler ekler. Özellikle oyun geliştirmede popülerdir: Dead Cells, Northgard ve "
          "Papers, Please gibi oyunlar Haxe ile yazılmıştır."),
    pitfalls=("Her program bir sınıfın `static function main()` metoduyla başlar; dosya adı sınıf adıyla aynı olmalıdır (Main.hx).",
              "`trace` dosya adı ve satır numarası ekler; sade çıktı için `Sys.println` kullan (sys hedeflerinde).",
              "`0...10` aralığı yarı açıktır: 10 dahil değildir.",
              "`Std.parseInt` geçersiz girişte istisna atmaz, null döndürür."),
    run_cmd="haxe --main Main --interp", toolchain="Haxe (haxe --interp)", comment="//",
    snippets={
        "hello": r"""class Main {
    static function main() {
        Sys.println("Merhaba, nexus!");
    }
}""",
        "fibonacci": r"""class Main {
    static function main() {
        var a = 0, b = 1;
        var fib = [];
        for (i in 0...10) {
            fib.push(a);
            var t = a + b;
            a = b;
            b = t;
        }
        Sys.println(fib.join(" "));
    }
}""",
        "factorial": r"""class Main {
    static function factorial(n:Int):Int {
        return n <= 1 ? 1 : n * factorial(n - 1);
    }

    static function main() {
        Sys.println("10! = " + factorial(10));
    }
}""",
        "primes": r"""class Main {
    static function isPrime(n:Int):Bool {
        if (n < 2) return false;
        var i = 2;
        while (i * i <= n) {
            if (n % i == 0) return false;
            i++;
        }
        return true;
    }

    static function main() {
        var primes = [for (n in 2...31) if (isPrime(n)) n];
        Sys.println(primes.join(" "));
    }
}""",
        "fizzbuzz": r"""class Main {
    static function main() {
        for (i in 1...16) {
            Sys.println(
                if (i % 15 == 0) "FizzBuzz"
                else if (i % 3 == 0) "Fizz"
                else if (i % 5 == 0) "Buzz"
                else Std.string(i)
            );
        }
    }
}""",
        "reverse": r"""class Main {
    static function main() {
        var chars = "nexus".split("");
        chars.reverse();
        Sys.println(chars.join(""));
    }
}""",
        "sort": r"""class Main {
    static function main() {
        var a = [5, 3, 8, 1, 9, 2];
        a.sort((x, y) -> x - y);
        Sys.println(a.join(" "));
    }
}""",
        "wordcount": r"""class Main {
    static function main() {
        var counts = new Map<String, Int>();
        for (w in "elma armut elma kiraz armut elma".split(" ")) {
            counts[w] = (counts.exists(w) ? counts[w] : 0) + 1;
        }
        var keys = [for (k in counts.keys()) k];
        keys.sort(Reflect.compare);
        for (k in keys) {
            Sys.println('$k: ${counts[k]}');
        }
    }
}""",
        "class": r"""class Player {
    public var name:String;
    public var score:Int;

    public function new(name:String, score:Int) {
        this.name = name;
        this.score = score;
    }

    public function describe():String {
        return '$name: $score puan';
    }
}

class Main {
    static function main() {
        Sys.println(new Player("Ada", 36).describe());
    }
}""",
        "file": r"""class Main {
    static function main() {
        sys.io.File.saveContent("nexus_demo.txt", "nexus\n");
        Sys.println(StringTools.trim(sys.io.File.getContent("nexus_demo.txt")));
    }
}""",
        "error": r"""class Main {
    static function main() {
        try {
            var n = Std.parseInt("abc");
            if (n == null) throw "gecersiz sayi";
            Sys.println(n);
        } catch (e:Dynamic) {
            Sys.println("Hata bulundu");
        }
    }
}""",
        "gcd": r"""class Main {
    static function gcd(a:Int, b:Int):Int {
        return b == 0 ? a : gcd(b, a % b);
    }

    static function main() {
        Sys.println("gcd(48, 18) = " + gcd(48, 18));
    }
}""",
        "binsearch": r"""class Main {
    static function binarySearch(items:Array<Int>, target:Int):Int {
        var low = 0, high = items.length - 1;
        while (low <= high) {
            var mid = (low + high) >> 1;
            if (items[mid] == target) return mid;
            if (items[mid] < target) low = mid + 1 else high = mid - 1;
        }
        return -1;
    }

    static function main() {
        Sys.println("Bulundu: indeks " + binarySearch([1, 3, 5, 7, 9, 11], 7));
    }
}""",
        "palindrome": r"""class Main {
    static function main() {
        var word = "kayak";
        var chars = word.split("");
        chars.reverse();
        if (word == chars.join("")) {
            Sys.println(word + " bir palindrom");
        } else {
            Sys.println(word + " bir palindrom degil");
        }
    }
}""",
    },
    params=(
        "class Main {\n    static function main() {\n        for (i in @A@...@B1@) {\n            Sys.println(i);\n"
        "        }\n    }\n}",
        "class Main {\n    static function main() {\n        var total = 0;\n        for (i in @A@...@B1@) total += i;\n"
        "        Sys.println(total);\n    }\n}",
        "class Main {\n    static function main() {\n        for (i in @A@...@B1@) {\n            if (@COND@) Sys.println(i);\n"
        "        }\n    }\n}",
        "class Main {\n    static function main() {\n        var total = 0;\n        for (i in @A@...@B1@) {\n"
        "            if (@COND@) total += i;\n        }\n        Sys.println(total);\n    }\n}",
        "i % @K@ == 0", "i % @K@ != 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "var count = 0;\nvar name:String = \"Ada\";",
        "sabit": "static inline var MAX_SIZE = 100;\nfinal greeting = \"merhaba\";",
        "fonksiyon": "static function square(x:Int):Int {\n    return x * x;\n}",
        "kosul": "if (x > 0) {\n    trace(\"pozitif\");\n} else {\n    trace(\"pozitif degil\");\n}",
        "dongu_for": "for (i in 0...10) {\n    trace(i);\n}",
        "dongu_while": "while (n > 0) {\n    n--;\n}",
        "liste": "var items = [1, 2, 3];\nitems.push(4);",
        "sozluk": "var ages = [\"Ada\" => 36];\nages[\"Can\"] = 20;",
        "sinif": "class Point {\n    public var x:Float;\n    public function new(x:Float) {\n        this.x = x;\n    }\n}",
        "hata": "try {\n    risky();\n} catch (e:haxe.Exception) {\n    trace(e.message);\n}",
        "import": "import haxe.Json;",
        "lambda": "var double = (x:Int) -> x * 2;",
    },
    keywords="class static function var final new return if else for in while switch case try catch import "
             "package enum",
    builtins="Sys.println trace Std.string Std.parseInt StringTools Reflect.compare Map Array haxe.Json "
             "sys.io.File Math.floor Lambda",
    signatures=("static function main()", "Sys.println(", ":Int", ":String", "...", "class Main {"),
)

HACK = ek(
    "hack", "Hack", ("hacklang", "hack dili", "hhvm", "hack lang", "hhvm hack"), ("hack",),
    year=2014, creator="Facebook (Meta) — Julien Verlaguet, Alok Menghrajani ve ekibi",
    paradigm="PHP'den türeyen nesne yönelimli + fonksiyonel dil; async/await, jenerikler",
    typing="kademeli ama güçlü statik tip denetimi (hh_client)",
    execution="HHVM sanal makinesinde JIT ile çalışır",
    memory="referans sayımı",
    used_for="Meta'nın (Facebook) web arka ucu, büyük ölçekli web servisleri",
    tooling="HHVM, hh_client (tip denetleyici), Hack Standard Library (HSL), hackfmt",
    ext=".hack", version="HHVM 4.x / 2024",
    card=("Hack, Facebook'un PHP kod tabanını güvenle büyütmek için geliştirdiği, HHVM üzerinde çalışan bir "
          "dildir. PHP'ye benzer ama statik tip denetimi, jenerikler, `vec`/`dict`/`keyset` gibi değer tipli "
          "koleksiyonlar, `async`/`await` ve XHP (koda gömülü XML) sunar. Program girişi `<<__EntryPoint>>` "
          "özniteliğiyle işaretlenen fonksiyondur."),
    pitfalls=("Çalışacak fonksiyonu `<<__EntryPoint>>` özniteliğiyle işaretle; dosya düzeyinde kod çalışmaz.",
              "`vec`, `dict`, `keyset` değer tiplidir: fonksiyona geçirilen kopya değişse de asıl değer değişmez.",
              "Hack Standard Library fonksiyonları ad alanlıdır: `use namespace HH\\Lib\\{C, Str, Vec};`."),
    run_cmd="hhvm main.hack", toolchain="HHVM", comment="//",
    snippets={
        "hello": r"""<<__EntryPoint>>
function main(): void {
  echo "Merhaba, nexus!\n";
}""",
        "fibonacci": r"""use namespace HH\Lib\Str;

<<__EntryPoint>>
function main(): void {
  $a = 0;
  $b = 1;
  $fib = vec[];
  for ($i = 0; $i < 10; $i++) {
    $fib[] = $a;
    $t = $a + $b;
    $a = $b;
    $b = $t;
  }
  echo Str\join($fib, ' ')."\n";
}""",
        "factorial": r"""function factorial(int $n): int {
  return $n <= 1 ? 1 : $n * factorial($n - 1);
}

<<__EntryPoint>>
function main(): void {
  echo '10! = '.factorial(10)."\n";
}""",
        "primes": r"""use namespace HH\Lib\{Str, Vec};

function is_prime(int $n): bool {
  if ($n < 2) {
    return false;
  }
  for ($i = 2; $i * $i <= $n; $i++) {
    if ($n % $i === 0) {
      return false;
    }
  }
  return true;
}

<<__EntryPoint>>
function main(): void {
  $primes = Vec\filter(Vec\range(2, 30), $n ==> is_prime($n));
  echo Str\join($primes, ' ')."\n";
}""",
        "fizzbuzz": r"""<<__EntryPoint>>
function main(): void {
  for ($i = 1; $i <= 15; $i++) {
    if ($i % 15 === 0) {
      echo "FizzBuzz\n";
    } else if ($i % 3 === 0) {
      echo "Fizz\n";
    } else if ($i % 5 === 0) {
      echo "Buzz\n";
    } else {
      echo $i."\n";
    }
  }
}""",
        "reverse": r"""<<__EntryPoint>>
function main(): void {
  echo \strrev('nexus')."\n";
}""",
        "sort": r"""use namespace HH\Lib\{Str, Vec};

<<__EntryPoint>>
function main(): void {
  $sorted = Vec\sort(vec[5, 3, 8, 1, 9, 2]);
  echo Str\join($sorted, ' ')."\n";
}""",
        "wordcount": r"""use namespace HH\Lib\{Dict, Str};

<<__EntryPoint>>
function main(): void {
  $counts = dict[];
  foreach (Str\split('elma armut elma kiraz armut elma', ' ') as $w) {
    $counts[$w] = ($counts[$w] ?? 0) + 1;
  }
  foreach (Dict\sort_by_key($counts) as $w => $c) {
    echo $w.': '.$c."\n";
  }
}""",
        "class": r"""final class Player {
  public function __construct(private string $name, private int $score) {}

  public function describe(): string {
    return $this->name.': '.$this->score.' puan';
  }
}

<<__EntryPoint>>
function main(): void {
  echo (new Player('Ada', 36))->describe()."\n";
}""",
        "file": r"""<<__EntryPoint>>
function main(): void {
  \file_put_contents('nexus_demo.txt', "nexus\n");
  echo \trim(\file_get_contents('nexus_demo.txt'))."\n";
}""",
        "error": r"""use namespace HH\Lib\Str;

<<__EntryPoint>>
function main(): void {
  try {
    $n = Str\to_int('abc');
    if ($n is null) {
      throw new \InvalidArgumentException('gecersiz sayi');
    }
    echo $n."\n";
  } catch (\InvalidArgumentException $e) {
    echo "Hata bulundu\n";
  }
}""",
        "gcd": r"""function gcd(int $a, int $b): int {
  return $b === 0 ? $a : gcd($b, $a % $b);
}

<<__EntryPoint>>
function main(): void {
  echo 'gcd(48, 18) = '.gcd(48, 18)."\n";
}""",
        "binsearch": r"""use namespace HH\Lib\C;

function binary_search(vec<int> $items, int $target): int {
  $low = 0;
  $high = C\count($items) - 1;
  while ($low <= $high) {
    $mid = (int)(($low + $high) / 2);
    if ($items[$mid] === $target) {
      return $mid;
    }
    if ($items[$mid] < $target) {
      $low = $mid + 1;
    } else {
      $high = $mid - 1;
    }
  }
  return -1;
}

<<__EntryPoint>>
function main(): void {
  echo 'Bulundu: indeks '.binary_search(vec[1, 3, 5, 7, 9, 11], 7)."\n";
}""",
        "palindrome": r"""<<__EntryPoint>>
function main(): void {
  $word = 'kayak';
  if ($word === \strrev($word)) {
    echo $word." bir palindrom\n";
  } else {
    echo $word." bir palindrom degil\n";
  }
}""",
    },
    params=(
        "<<__EntryPoint>>\nfunction main(): void {\n  for ($i = @A@; $i <= @B@; $i++) {\n    echo $i.\"\\n\";\n  }\n}",
        "<<__EntryPoint>>\nfunction main(): void {\n  $total = 0;\n  for ($i = @A@; $i <= @B@; $i++) {\n    $total += $i;\n"
        "  }\n  echo $total.\"\\n\";\n}",
        "<<__EntryPoint>>\nfunction main(): void {\n  for ($i = @A@; $i <= @B@; $i++) {\n    if (@COND@) {\n"
        "      echo $i.\"\\n\";\n    }\n  }\n}",
        "<<__EntryPoint>>\nfunction main(): void {\n  $total = 0;\n  for ($i = @A@; $i <= @B@; $i++) {\n"
        "    if (@COND@) {\n      $total += $i;\n    }\n  }\n  echo $total.\"\\n\";\n}",
        "$i % @K@ === 0", "$i % @K@ !== 0", "@X@ && @Y@"),
    syntax={
        "yorum": "// satır yorumu\n/* blok yorum */",
        "degisken": "$count = 0;\n$name = 'Ada';",
        "sabit": "const int MAX_SIZE = 100;",
        "fonksiyon": "function square(int $x): int {\n  return $x * $x;\n}",
        "kosul": "if ($x > 0) {\n  echo \"pozitif\\n\";\n} else {\n  echo \"pozitif degil\\n\";\n}",
        "dongu_for": "foreach ($items as $item) {\n  echo $item.\"\\n\";\n}",
        "dongu_while": "while ($n > 0) {\n  $n--;\n}",
        "liste": "$items = vec[1, 2, 3];\n$items[] = 4;",
        "sozluk": "$ages = dict['Ada' => 36];\n$ages['Can'] = 20;",
        "sinif": "final class Point {\n  public function __construct(public float $x, public float $y) {}\n}",
        "hata": "try {\n  risky();\n} catch (\\Exception $e) {\n  echo $e->getMessage();\n}",
        "import": "use namespace HH\\Lib\\{C, Str, Vec};",
        "lambda": "$double = $x ==> $x * 2;",
    },
    keywords="function class final public private return if else for foreach while try catch throw async await "
             "use namespace",
    builtins="echo vec dict keyset Str\\join Str\\split Vec\\map Vec\\filter Vec\\sort C\\count Dict\\sort_by_key "
             "Str\\to_int",
    signatures=("<<__EntryPoint>>", "function main(): void", "vec[", "dict[", "use namespace HH\\Lib", " ==> "),
)

SMALLTALK = ek(
    "smalltalk", "Smalltalk", ("smalltalk dili", "smalltalk 80", "pharo", "squeak", "gnu smalltalk", "gst",
                               "pharo smalltalk"), ("smalltalk",),
    year=1972, creator="Alan Kay, Dan Ingalls ve Adele Goldberg (Xerox PARC)",
    paradigm="saf nesne yönelimli: her şey nesnedir, hesaplama mesaj göndermektir; yansıtmalı (reflective)",
    typing="dinamik, güçlü",
    execution="bayt koda derlenip sanal makinede (JIT) çalışır; canlı 'imaj' ortamı",
    memory="çöp toplayıcı",
    used_for="eğitim, nesne yönelimli tasarım araştırması, Pharo ile web (Seaside) ve veri araçları, finans sistemleri",
    tooling="Pharo, Squeak, GNU Smalltalk (gst), Cuis, VisualWorks",
    ext=".st", version="Pharo 12 / GNU Smalltalk 3.2",
    card=("Smalltalk, Xerox PARC'ta geliştirilen ve nesne yönelimli programlamayı, grafik kullanıcı arayüzlerini "
          "ve canlı geliştirme ortamlarını yaygınlaştıran öncü dildir. Her şey nesnedir; `3 + 4` bile 3 nesnesine "
          "`+ 4` mesajının gönderilmesidir. Söz dizimi çok küçüktür: tekli (`x size`), ikili (`a + b`) ve anahtar "
          "sözcüklü (`dict at: k put: v`) mesajlar ile `[:x | ...]` blokları. Pharo ve Squeak bu geleneği "
          "sürdürür."),
    pitfalls=("İşleç önceliği yoktur: ikili mesajlar soldan sağa işler, `2 + 3 * 4` 20 verir; parantez kullan.",
              "Atama `:=`, ifade sonu nokta; dizgeler tek tırnak, yorumlar çift tırnak içindedir.",
              "Koleksiyonlar 1'den başlar; kalan işleci `\\\\` biçimindedir."),
    run_cmd="gst main.st", toolchain="GNU Smalltalk (gst)", comment='"', index_base=1,
    snippets={
        "hello": r"""Transcript showCr: 'Merhaba, nexus!'.""",
        "fibonacci": r"""| a b t out |
a := 0. b := 1.
out := WriteStream on: String new.
1 to: 10 do: [:i |
    i > 1 ifTrue: [out nextPutAll: ' '].
    out print: a.
    t := a + b. a := b. b := t].
Transcript showCr: out contents.""",
        "factorial": r"""| fact |
fact := nil.
fact := [:n | n <= 1 ifTrue: [1] ifFalse: [n * (fact value: n - 1)]].
Transcript showCr: '10! = ', (fact value: 10) printString.""",
        "primes": r"""| out primes |
primes := (2 to: 30) select: [:n |
    ((2 to: n - 1) detect: [:i | n \\ i = 0] ifNone: [nil]) isNil].
out := WriteStream on: String new.
primes do: [:p | out print: p] separatedBy: [out nextPutAll: ' '].
Transcript showCr: out contents.""",
        "fizzbuzz": r"""1 to: 15 do: [:i |
    Transcript showCr: (i \\ 15 = 0
        ifTrue: ['FizzBuzz']
        ifFalse: [i \\ 3 = 0
            ifTrue: ['Fizz']
            ifFalse: [i \\ 5 = 0
                ifTrue: ['Buzz']
                ifFalse: [i printString]]])].""",
        "reverse": r"""Transcript showCr: 'nexus' reverse.""",
        "sort": r"""| out |
out := WriteStream on: String new.
#(5 3 8 1 9 2) asSortedCollection
    do: [:n | out print: n]
    separatedBy: [out nextPutAll: ' '].
Transcript showCr: out contents.""",
        "wordcount": r"""| bag |
bag := Bag new.
('elma armut elma kiraz armut elma' substrings: ' ') do: [:w | bag add: w].
bag asSet asSortedCollection do: [:w |
    Transcript showCr: w, ': ', (bag occurrencesOf: w) printString].""",
        "class": r"""Object subclass: Player [
    | name score |
    Player class >> name: aName score: aScore [
        ^self new setName: aName score: aScore
    ]
    setName: aName score: aScore [
        name := aName.
        score := aScore
    ]
    describe [
        ^name, ': ', score printString, ' puan'
    ]
]

Transcript showCr: (Player name: 'Ada' score: 36) describe.""",
        "file": r"""| f |
f := FileStream open: 'nexus_demo.txt' mode: FileStream write.
f nextPutAll: 'nexus'; nl.
f close.
f := FileStream open: 'nexus_demo.txt' mode: FileStream read.
Transcript showCr: f nextLine.
f close.""",
        "error": r"""['abc' asNumber + 1]
    on: Error
    do: [:e | Transcript showCr: 'Hata bulundu'].""",
        "gcd": r"""| a b t |
a := 48. b := 18.
[b = 0] whileFalse: [t := a \\ b. a := b. b := t].
Transcript showCr: 'gcd(48, 18) = ', a printString.""",
        "binsearch": r"""| items low high mid found |
items := #(1 3 5 7 9 11).
low := 1. high := items size. found := -1.
[low <= high and: [found = -1]] whileTrue: [
    mid := (low + high) // 2.
    (items at: mid) = 7
        ifTrue: [found := mid]
        ifFalse: [(items at: mid) < 7
            ifTrue: [low := mid + 1]
            ifFalse: [high := mid - 1]]].
Transcript showCr: 'Bulundu: indeks ', found printString.""",
        "palindrome": r"""| w |
w := 'kayak'.
Transcript showCr: (w = w reverse
    ifTrue: [w, ' bir palindrom']
    ifFalse: [w, ' bir palindrom degil']).""",
    },
    notes={"class": "Örnek GNU Smalltalk'ın köşeli parantezli sınıf söz dizimini kullanır; Pharo'da sınıflar "
                    "tarayıcıda (System Browser) tanımlanır.",
           "error": "'abc' asNumber nil döndürür; nil + 1 MessageNotUnderstood (bir Error) fırlatır."},
    params=(
        "@A@ to: @B@ do: [:i | Transcript showCr: i printString].",
        "| total |\ntotal := 0.\n@A@ to: @B@ do: [:i | total := total + i].\nTranscript showCr: total printString.",
        "@A@ to: @B@ do: [:i |\n    (@COND@) ifTrue: [Transcript showCr: i printString]].",
        "| total |\ntotal := 0.\n@A@ to: @B@ do: [:i |\n    (@COND@) ifTrue: [total := total + i]].\n"
        "Transcript showCr: total printString.",
        r"i \\ @K@ = 0", r"i \\ @K@ ~= 0", "(@X@) and: [@Y@]"),
    syntax={
        "yorum": "\"cift tirnak icinde yorum\"",
        "degisken": "| count name |\ncount := 0.\nname := 'Ada'.",
        "fonksiyon": "square: x [\n    ^x * x\n]",
        "kosul": "x > 0\n    ifTrue: [Transcript showCr: 'pozitif']\n    ifFalse: [Transcript showCr: 'pozitif degil'].",
        "dongu_for": "1 to: 10 do: [:i | Transcript showCr: i printString].",
        "dongu_while": "[n > 0] whileTrue: [n := n - 1].",
        "liste": "items := OrderedCollection new.\nitems add: 1; add: 2; add: 3.",
        "sozluk": "ages := Dictionary new.\nages at: 'Ada' put: 36.",
        "sinif": "Object subclass: Point [\n    | x y |\n]",
        "hata": "[self risky] on: Error do: [:e | Transcript showCr: e messageText].",
        "lambda": "#(1 2 3) collect: [:x | x * 2].",
    },
    keywords="self super nil true false thisContext ifTrue ifFalse whileTrue whileFalse do collect select inject "
             "subclass",
    builtins="Transcript showCr printString OrderedCollection Dictionary Bag Set WriteStream asSortedCollection "
             "reverse size at put",
    signatures=("Transcript showCr:", " := ", "[:", "printString", "ifTrue: [", "subclass: "),
)

EIFFEL = ek(
    "eiffel", "Eiffel", ("eiffel dili", "eiffel programlama", "eiffelstudio", "eiffel lang"), ("eiffel",),
    year=1986, creator="Bertrand Meyer",
    paradigm="saf nesne yönelimli; sözleşmeyle tasarım (design by contract), çoklu kalıtım, jenerikler",
    typing="statik, güçlü; void güvenliği (void safety)",
    execution="C'ye çevrilip yerel koda derlenir (EiffelStudio 'finalize'), geliştirmede bayt kod (melting ice)",
    memory="çöp toplayıcı",
    used_for="güvenilirliği kritik sistemler (finans, havacılık), yazılım mühendisliği eğitimi",
    tooling="EiffelStudio (ec), Gobo Eiffel (gec), AutoTest, AutoProof (doğrulama)",
    ext=".e", version="EiffelStudio 24.x", filename="application.e",
    card=("Eiffel, Bertrand Meyer'in 'sözleşmeyle tasarım' (design by contract) yaklaşımını dilin merkezine koyduğu "
          "nesne yönelimli bir dildir: her rutin önkoşullar (`require`), sonkoşullar (`ensure`) ve sınıf "
          "değişmezleri (`invariant`) tanımlayabilir ve bunlar çalışma zamanında denetlenir. Çoklu kalıtım, "
          "jenerik sınıflar ve void güvenliği vardır. Her sınıf kendi dosyasındadır; program bir kök sınıfın "
          "oluşturma yordamıyla (`make`) başlar."),
    pitfalls=("Her sınıf ayrı bir dosyada olmalıdır (player.e içinde PLAYER sınıfı).",
              "Fonksiyonun dönüş değeri `Result` adlı örtük değişkene atanır; `return` yoktur.",
              "Kalan işleci `\\\\`, tam sayı bölme `//`, eşitsizlik `/=` biçimindedir.",
              "HASH_TABLE dizge anahtarları varsayılan olarak referansla karşılaştırır; `compare_objects` çağır."),
    run_cmd="ec -batch -config nexus.ecf -c_compile && ./application", toolchain="EiffelStudio (ec)",
    comment="--", index_base=1,
    snippets={
        "hello": _eif('print ("Merhaba, nexus!%N")'),
        "fibonacci": _eif('b := 1\ncreate out_s.make_empty\nfrom i := 1 until i > 10 loop\n'
                          '    if i > 1 then\n        out_s.append (" ")\n    end\n    out_s.append (a.out)\n'
                          '    t := a + b\n    a := b\n    b := t\n    i := i + 1\nend\nprint (out_s + "%N")',
                          "a, b, t, i: INTEGER\nout_s: STRING"),
        "factorial": _eif('print ("10! = " + factorial (10).out + "%N")', "",
                          "factorial (n: INTEGER): INTEGER\n    do\n        if n <= 1 then\n            Result := 1\n"
                          "        else\n            Result := n * factorial (n - 1)\n        end\n    end"),
        "primes": _eif('create out_s.make_empty\nfrom n := 2 until n > 30 loop\n    if is_prime (n) then\n'
                       '        if not out_s.is_empty then\n            out_s.append (" ")\n        end\n'
                       '        out_s.append (n.out)\n    end\n    n := n + 1\nend\nprint (out_s + "%N")',
                       "n: INTEGER\nout_s: STRING",
                       "is_prime (n: INTEGER): BOOLEAN\n    local\n        i: INTEGER\n    do\n"
                       "        Result := n >= 2\n        from i := 2 until not Result or i * i > n loop\n"
                       "            Result := n \\\\ i /= 0\n            i := i + 1\n        end\n    end"),
        "fizzbuzz": _eif('from i := 1 until i > 15 loop\n    if i \\\\ 15 = 0 then\n        print ("FizzBuzz%N")\n'
                         '    elseif i \\\\ 3 = 0 then\n        print ("Fizz%N")\n    elseif i \\\\ 5 = 0 then\n'
                         '        print ("Buzz%N")\n    else\n        print (i.out + "%N")\n    end\n'
                         '    i := i + 1\nend', "i: INTEGER"),
        "reverse": _eif('print (("nexus").mirrored + "%N")'),
        "sort": _eif('a := <<5, 3, 8, 1, 9, 2>>\nfrom i := a.lower until i > a.upper loop\n'
                     '    from j := i + 1 until j > a.upper loop\n        if a [j] < a [i] then\n'
                     '            t := a [i]\n            a [i] := a [j]\n            a [j] := t\n        end\n'
                     '        j := j + 1\n    end\n    i := i + 1\nend\ncreate out_s.make_empty\n'
                     'across a as x loop\n    if not out_s.is_empty then\n        out_s.append (" ")\n    end\n'
                     '    out_s.append (x.item.out)\nend\nprint (out_s + "%N")',
                     "a: ARRAY [INTEGER]\ni, j, t: INTEGER\nout_s: STRING"),
        "wordcount": _eif('create counts.make (10)\ncounts.compare_objects\n'
                          'across ("elma armut elma kiraz armut elma").split (\' \') as w loop\n'
                          '    if counts.has (w.item) then\n        counts.force (counts.item (w.item) + 1, w.item)\n'
                          '    else\n        counts.force (1, w.item)\n    end\nend\ncreate keys.make\n'
                          'across counts.current_keys as k loop\n    keys.extend (k.item)\nend\n'
                          'across keys as k loop\n    print (k.item + ": " + counts.item (k.item).out + "%N")\nend',
                          "counts: HASH_TABLE [INTEGER, STRING]\nkeys: SORTED_TWO_WAY_LIST [STRING]"),
        "class": r"""-- player.e
class
    PLAYER

create
    make

feature
    name: STRING
    score: INTEGER

    make (a_name: STRING; a_score: INTEGER)
        do
            name := a_name
            score := a_score
        end

    describe: STRING
        do
            Result := name + ": " + score.out + " puan"
        end

end

-- application.e
class
    APPLICATION

create
    make

feature

    make
        do
            print ((create {PLAYER}.make ("Ada", 36)).describe + "%N")
        end

end""",
        "file": _eif('create f.make_create_read_write ("nexus_demo.txt")\nf.put_string ("nexus%N")\nf.close\n'
                     'create f.make_open_read ("nexus_demo.txt")\nf.read_line\nprint (f.last_string + "%N")\nf.close',
                     "f: PLAIN_TEXT_FILE"),
        "error": _eif('if failed then\n    print ("Hata bulundu%N")\nelse\n    s := "abc"\n'
                      '    if not s.is_integer then\n        (create {DEVELOPER_EXCEPTION}).raise\n    end\n'
                      '    print (s.to_integer.out + "%N")\nend',
                      "s: STRING\nfailed: BOOLEAN", rescue="failed := True\nretry"),
        "gcd": _eif('print ("gcd(48, 18) = " + gcd (48, 18).out + "%N")', "",
                    "gcd (x, y: INTEGER): INTEGER\n    local\n        a, b, t: INTEGER\n    do\n        a := x\n"
                    "        b := y\n        from until b = 0 loop\n            t := a \\\\ b\n            a := b\n"
                    "            b := t\n        end\n        Result := a\n    end"),
        "binsearch": _eif('items := <<1, 3, 5, 7, 9, 11>>\nlow := items.lower\nhigh := items.upper\nfound := -1\n'
                          'from until low > high or found /= -1 loop\n    mid := (low + high) // 2\n'
                          '    if items [mid] = 7 then\n        found := mid\n    elseif items [mid] < 7 then\n'
                          '        low := mid + 1\n    else\n        high := mid - 1\n    end\nend\n'
                          'print ("Bulundu: indeks " + found.out + "%N")',
                          "items: ARRAY [INTEGER]\nlow, high, mid, found: INTEGER"),
        "palindrome": _eif('w := "kayak"\nif w ~ w.mirrored then\n    print (w + " bir palindrom%N")\nelse\n'
                           '    print (w + " bir palindrom degil%N")\nend', "w: STRING"),
    },
    notes={"class": "Eiffel'de her sınıf kendi dosyasındadır; örnek iki dosyayı (player.e ve application.e) birlikte "
                    "gösterir.",
           "error": "rescue bölümü istisnayı yakalar; retry rutini baştan çalıştırır, bu kez failed True olduğu "
                    "için mesaj yazılır."},
    params=(
        _eif("from i := @A@ until i > @B@ loop\n    print (i.out + \"%N\")\n    i := i + 1\nend", "i: INTEGER"),
        _eif("from i := @A@ until i > @B@ loop\n    total := total + i\n    i := i + 1\nend\nprint (total.out + \"%N\")",
             "i, total: INTEGER"),
        _eif("from i := @A@ until i > @B@ loop\n    if @COND@ then\n        print (i.out + \"%N\")\n    end\n"
             "    i := i + 1\nend", "i: INTEGER"),
        _eif("from i := @A@ until i > @B@ loop\n    if @COND@ then\n        total := total + i\n    end\n"
             "    i := i + 1\nend\nprint (total.out + \"%N\")", "i, total: INTEGER"),
        r"i \\ @K@ = 0", r"i \\ @K@ /= 0", "(@X@) and (@Y@)"),
    syntax={
        "yorum": "-- satır yorumu",
        "degisken": "local\n    count: INTEGER\n    name: STRING",
        "fonksiyon": "square (x: INTEGER): INTEGER\n    do\n        Result := x * x\n    end",
        "kosul": "if x > 0 then\n    print (\"pozitif%N\")\nelse\n    print (\"pozitif degil%N\")\nend",
        "dongu_for": "across 1 |..| 10 as i loop\n    print (i.item.out + \"%N\")\nend",
        "dongu_while": "from i := 1 until i > 10 loop\n    i := i + 1\nend",
        "liste": "create items.make (10)\nitems.extend (4)",
        "sinif": "class\n    POINT\nfeature\n    x, y: REAL_64\ninvariant\n    x >= 0\nend",
        "hata": "withdraw (amount: INTEGER)\n    require\n        positive: amount > 0\n    do\n        balance := balance - amount\n    ensure\n        balance = old balance - amount\n    end",
        "import": "inherit\n    COMPARABLE",
    },
    keywords="class feature create do end if then elseif else from until loop local Result require ensure "
             "invariant inherit",
    builtins="print io.put_string out ARRAY STRING INTEGER HASH_TABLE LINKED_LIST mirrored is_integer to_integer "
             "PLAIN_TEXT_FILE",
    signatures=("feature\n", "create\n", "Result := ", "\nend", " until ", "%N\")"),
)

PACKS = table(ABAP, APEX, PLSQL, TSQL, SOLIDITY, BALLERINA, HAXE, HACK, SMALLTALK, EIFFEL)
