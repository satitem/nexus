"""Assembly (x86-64, NASM sözdizimi, Linux) dil paketi.

Her program bağımsızdır: libc kullanılmaz, çıktı doğrudan `write` sistem çağrısıyla yazılır.
Ortak yazdırma yordamları aşağıdaki parçalardan programlara eklenir.
"""

from ._schema import LangPack

_EXIT = """
    mov eax, 60             ; sys_exit
    xor edi, edi
    syscall"""

# print_str: rsi = adres, rdx = uzunluk (rax, rcx, rdi, r11 korunur)
_STR = """
print_str:
    push rax
    push rcx
    push rdi
    push r11
    mov eax, 1              ; sys_write
    mov edi, 1              ; stdout
    syscall
    pop r11
    pop rdi
    pop rcx
    pop rax
    ret"""

# print_uint: rax = işaretsiz sayı, onluk olarak yazar (rax dışındakiler korunur)
_UINT = """
print_uint:
    push rbx
    push rcx
    push rdx
    push rsi
    push rdi
    push r11
    lea rcx, [numbuf + 24]
    mov ebx, 10
.digit:
    xor edx, edx
    div rbx                 ; rax = rax / 10, rdx = kalan
    add dl, '0'
    dec rcx
    mov [rcx], dl
    test rax, rax
    jnz .digit
    mov rsi, rcx
    lea rdx, [numbuf + 24]
    sub rdx, rcx
    mov eax, 1
    mov edi, 1
    syscall
    pop r11
    pop rdi
    pop rsi
    pop rdx
    pop rcx
    pop rbx
    ret"""

# print_int: rax = işaretli sayı
_INT = """
print_int:
    test rax, rax
    jns print_uint
    push rax
    push rsi
    push rdx
    lea rsi, [minus]
    mov edx, 1
    call print_str
    pop rdx
    pop rsi
    pop rax
    neg rax
    jmp print_uint"""

# print_nl / print_sp: satır sonu ve boşluk yazar (rsi ve rdx bozulur)
_NL = """
print_nl:
    lea rsi, [newline]
    mov edx, 1
    jmp print_str

print_sp:
    lea rsi, [space]
    mov edx, 1
    jmp print_str"""

_DATA = """
section .data
    newline db 10
    space   db " "
    minus   db "-"

section .bss
    numbuf  resb 24"""


def _prog(data: str, body: str, helpers: str) -> str:
    """Program = veri bölümü + _start gövdesi + çıkış + yardımcı yordamlar."""
    head = ("default rel\n" + data + "\n" if data else "default rel\n")
    return (head + "\nsection .text\n    global _start\n\n_start:\n" + body + "\n" + _EXIT
            + "\n" + helpers + "\n" + _DATA)


_ALL = _STR + "\n" + _UINT + "\n" + _NL
_ALL_INT = _ALL + "\n" + _INT

PACK = LangPack(
    key="assembly",
    name="Assembly (x86-64 NASM, Linux)",
    aliases=("assembly", "assembler", "asm", "nasm", "x86 assembly", "x86 64 assembly"),
    weak_aliases=(),
    fence="nasm",
    year=1949,
    creator="Kathleen Booth (ilk assembly dili, 1947-49); NASM: Simon Tatham ve Julian Hall, 1996",
    paradigm="düşük seviyeli, buyurgan; makine komutlarının sembolik yazımı",
    typing="tipsiz: yalnızca bayt, sözcük (word) ve yazmaç genişlikleri vardır",
    execution="assembler (nasm) makine koduna çevirir, linker (ld) çalıştırılabilir dosya üretir",
    memory="tamamen elle: yığın (stack), .data/.bss bölümleri ve sistem çağrılarıyla bellek",
    used_for="işletim sistemi çekirdekleri, önyükleyiciler, sürücüler, performans kritik döngüler, tersine mühendislik, eğitim",
    tooling="nasm (assembler), ld (linker), gdb (hata ayıklayıcı), objdump (disassembler), strace",
    ext=".asm",
    version="NASM 2.15+, x86-64 Linux (System V, raw syscall)",
    card=(
        "Assembly, işlemcinin makine komutlarını insanın okuyabileceği sembollerle yazmayı sağlayan "
        "düşük seviyeli dildir; her mimarinin (x86-64, ARM, RISC-V) kendi komut kümesi vardır. "
        "Bu paketteki örnekler x86-64 Linux için NASM sözdizimindedir: değerler rax, rbx gibi "
        "yazmaçlarda tutulur, çıktı `syscall` ile çekirdeğe yaptırılır (write = 1, exit = 60). "
        "Tip yoktur; aynı bayt dizisi sayı da metin de olabilir. Bellek, yığın ve .data/.bss "
        "bölümleri üzerinden tamamen elle yönetilir. Bugün tüm program yazmak için nadiren "
        "kullanılır; önyükleyiciler, çekirdekler, sürücüler, SIMD optimizasyonları ve derleyici "
        "çıktısını anlamak için vazgeçilmezdir."
    ),
    pitfalls=(
        "`syscall` komutu rcx ve r11 yazmaçlarını bozar; döngü sayacını rcx'te tutma ya da önce yığına kaydet.",
        "`div rbx` bölünen olarak rdx:rax çiftini kullanır; önce `xor edx, edx` yapılmazsa sonuç yanlış çıkar ya da işlemci hata (#DE) verir.",
        "32 bitlik yazmaca yazmak (`mov eax, 1`) rax'ın üst yarısını sıfırlar, 8/16 bitlik yazmaca yazmak sıfırlamaz.",
        "`out`, `word`, `byte` gibi adlar komut ya da anahtar sözcüktür; etiket adı olarak kullanılamaz.",
        "Bu örnekler Linux sistem çağrılarını kullanır; Windows ve macOS'ta çağrı numaraları ve bağlama (linking) farklıdır.",
    ),
    filename="main.asm",
    run_cmd="nasm -felf64 main.asm && ld main.o -o main && ./main",
    toolchain="NASM + GNU ld (Linux x86-64)",
    comment=";",
    index_base=0,
    snippets={
        "hello": """section .data
    msg     db "Merhaba, nexus!", 10
    msg_len equ $ - msg

section .text
    global _start

_start:
    mov eax, 1              ; sys_write
    mov edi, 1              ; stdout
    lea rsi, [rel msg]
    mov edx, msg_len
    syscall

    mov eax, 60             ; sys_exit
    xor edi, edi
    syscall""",
        "fibonacci": _prog("", """    xor r12d, r12d          ; a = 0
    mov r13d, 1             ; b = 1
    mov r14d, 10            ; kalan sayı adedi
.loop:
    mov rax, r12
    call print_uint
    dec r14
    jz .done
    call print_sp
    lea rax, [r12 + r13]    ; sonraki = a + b
    mov r12, r13
    mov r13, rax
    jmp .loop
.done:
    call print_nl""", _ALL),
        "factorial": _prog("""
section .data
    prefix     db "10! = "
    prefix_len equ $ - prefix""", """    mov eax, 1
    mov ecx, 2
.mul:
    cmp ecx, 10
    jg .print
    imul rax, rcx
    inc ecx
    jmp .mul
.print:
    mov r12, rax            ; sonuç
    lea rsi, [prefix]
    mov edx, prefix_len
    call print_str
    mov rax, r12
    call print_uint
    call print_nl""", _ALL),
        "primes": _prog("", """    mov r12d, 2             ; aday sayı
    xor r13d, r13d          ; bulunan asal sayısı
.candidate:
    mov ebx, 2              ; bölen
.trial:
    mov rax, rbx
    imul rax, rbx
    cmp rax, r12
    ja .is_prime            ; bölen * bölen > aday: asal
    mov rax, r12
    xor edx, edx
    div rbx
    test rdx, rdx
    jz .next_candidate      ; tam bölündü: asal değil
    inc rbx
    jmp .trial
.is_prime:
    test r13, r13
    jz .no_space
    call print_sp
.no_space:
    mov rax, r12
    call print_uint
    inc r13
    cmp r13, 10
    je .done
.next_candidate:
    inc r12
    jmp .candidate
.done:
    call print_nl""", _ALL),
        "fizzbuzz": _prog('\nsection .data\n    fizz db "Fizz"\n    buzz db "Buzz"', """    mov r12d, 1
.loop:
    cmp r12, 15
    jg .done
    xor r13d, r13d          ; bu satıra yazı yazıldı mı
    mov rax, r12
    xor edx, edx
    mov ecx, 3
    div rcx
    test rdx, rdx
    jnz .check5
    lea rsi, [fizz]
    mov edx, 4
    call print_str
    mov r13d, 1
.check5:
    mov rax, r12
    xor edx, edx
    mov ecx, 5
    div rcx
    test rdx, rdx
    jnz .number
    lea rsi, [buzz]
    mov edx, 4
    call print_str
    mov r13d, 1
.number:
    test r13, r13
    jnz .end_line
    mov rax, r12
    call print_uint
.end_line:
    call print_nl
    inc r12
    jmp .loop
.done:""", _ALL),
        "reverse": _prog("""
section .data
    text     db "nexus"
    text_len equ $ - text

section .bss
    reversed resb text_len""", """    lea rsi, [text]
    lea rdi, [reversed + text_len - 1]
    mov ecx, text_len
.copy:
    mov al, [rsi]           ; baştan oku, sondan yaz
    mov [rdi], al
    inc rsi
    dec rdi
    dec ecx
    jnz .copy
    lea rsi, [reversed]
    mov edx, text_len
    call print_str
    call print_nl""", _ALL),
        "sort": _prog("""
section .data
    numbers dq 5, 3, 8, 1, 9, 2
    count   equ ($ - numbers) / 8""", """    lea rbx, [numbers]
    mov r12d, count - 1     ; kabarcık sıralama geçişleri
.outer:
    xor ecx, ecx
.inner:
    cmp rcx, r12
    jae .outer_next
    mov rax, [rbx + rcx*8]
    mov rdx, [rbx + rcx*8 + 8]
    cmp rax, rdx
    jle .no_swap
    mov [rbx + rcx*8], rdx
    mov [rbx + rcx*8 + 8], rax
.no_swap:
    inc rcx
    jmp .inner
.outer_next:
    dec r12
    jnz .outer
    xor r13d, r13d          ; yazdırma indeksi
.print:
    cmp r13, count
    jae .done
    test r13, r13
    jz .no_space
    call print_sp
.no_space:
    mov rax, [rbx + r13*8]
    call print_uint
    inc r13
    jmp .print
.done:
    call print_nl""", _ALL),
        "file": _prog("""
section .data
    fname    db "nexus_demo.txt", 0
    text     db "nexus", 10
    text_len equ $ - text

section .bss
    buf      resb 64""", """    mov eax, 2              ; sys_open(ad, O_WRONLY|O_CREAT|O_TRUNC, 0644)
    lea rdi, [fname]
    mov esi, 0x241
    mov edx, 420            ; 0644 sekizlik
    syscall
    mov r12, rax            ; dosya tanıtıcısı
    mov eax, 1              ; sys_write
    mov rdi, r12
    lea rsi, [text]
    mov edx, text_len
    syscall
    mov eax, 3              ; sys_close
    mov rdi, r12
    syscall
    mov eax, 2              ; sys_open(ad, O_RDONLY)
    lea rdi, [fname]
    xor esi, esi
    syscall
    mov r12, rax
    xor eax, eax            ; sys_read
    mov rdi, r12
    lea rsi, [buf]
    mov edx, 64
    syscall
    mov r13, rax            ; okunan bayt sayısı
    mov eax, 3
    mov rdi, r12
    syscall
    lea rsi, [buf]
    mov rdx, r13
    call print_str""", _STR),
        "error": _prog("""
section .data
    input     db "abc"
    input_len equ $ - input
    err_msg   db "Hata bulundu", 10
    err_len   equ $ - err_msg""", """    lea rsi, [input]
    mov ecx, input_len
    xor eax, eax
.parse:
    movzx edx, byte [rsi]
    sub edx, '0'
    cmp edx, 9
    ja .error               ; rakam değil (işaretsiz karşılaştırma)
    imul eax, eax, 10
    add eax, edx
    inc rsi
    dec ecx
    jnz .parse
    call print_uint         ; geçerli sayı
    call print_nl
    jmp .end
.error:
    lea rsi, [err_msg]
    mov edx, err_len
    call print_str
.end:""", _ALL),
        "gcd": _prog("""
section .data
    prefix     db "gcd(48, 18) = "
    prefix_len equ $ - prefix""", """    mov eax, 48
    mov ebx, 18
.loop:
    test rbx, rbx
    jz .done
    xor edx, edx
    div rbx                 ; rdx = a mod b
    mov rax, rbx
    mov rbx, rdx
    jmp .loop
.done:
    mov r12, rax
    lea rsi, [prefix]
    mov edx, prefix_len
    call print_str
    mov rax, r12
    call print_uint
    call print_nl""", _ALL),
        "binsearch": _prog("""
section .data
    items      dq 1, 3, 5, 7, 9, 11
    item_count equ ($ - items) / 8
    msg        db "Bulundu: indeks "
    msg_len    equ $ - msg
    none_msg   db "Bulunamadi", 10
    none_len   equ $ - none_msg""", """    lea rbx, [items]
    xor r12d, r12d          ; alt sınır
    mov r13, item_count - 1 ; üst sınır
    mov r14d, 7             ; aranan değer
.search:
    cmp r12, r13
    jg .not_found
    lea rax, [r12 + r13]
    shr rax, 1              ; orta = (alt + üst) / 2
    mov rdx, [rbx + rax*8]
    cmp rdx, r14
    je .found
    jl .go_right
    lea r13, [rax - 1]
    jmp .search
.go_right:
    lea r12, [rax + 1]
    jmp .search
.found:
    mov r15, rax
    lea rsi, [msg]
    mov edx, msg_len
    call print_str
    mov rax, r15
    call print_uint
    call print_nl
    jmp .end
.not_found:
    lea rsi, [none_msg]
    mov edx, none_len
    call print_str
.end:""", _ALL),
        "palindrome": _prog("""
section .data
    candidate db "kayak"
    cand_len  equ $ - candidate
    yes_msg   db " bir palindrom", 10
    yes_len   equ $ - yes_msg
    no_msg    db " bir palindrom degil", 10
    no_len    equ $ - no_msg""", """    lea rsi, [candidate]
    lea rdi, [candidate + cand_len - 1]
.compare:
    cmp rsi, rdi
    jae .is_palindrome
    mov al, [rsi]
    cmp al, [rdi]
    jne .not_palindrome
    inc rsi
    dec rdi
    jmp .compare
.is_palindrome:
    lea r12, [yes_msg]
    mov r13d, yes_len
    jmp .print
.not_palindrome:
    lea r12, [no_msg]
    mov r13d, no_len
.print:
    lea rsi, [candidate]
    mov edx, cand_len
    call print_str
    mov rsi, r12
    mov rdx, r13
    call print_str""", _ALL),
    },
    omits={
        "wordcount": "Kelime sayımı için metin bölme, karşılaştırma ve sıralama gerekir; libc olmadan bu örnek çok uzar.",
        "class": "Assembly'de sınıf kavramı yoktur; veri yapıları bellek düzeni (struc) ile elle kurulur.",
    },
    range_print=_prog("", """    mov r12, @A@            ; i
    mov r13, @B@
.loop:
    cmp r12, r13
    jg .done
    mov rax, r12
    call print_int
    call print_nl
    inc r12
    jmp .loop
.done:""", _ALL_INT),
    range_sum=_prog("", """    mov r12, @A@            ; i
    mov r13, @B@
    xor r14d, r14d          ; toplam
.loop:
    cmp r12, r13
    jg .done
    add r14, r12
    inc r12
    jmp .loop
.done:
    mov rax, r14
    call print_int
    call print_nl""", _ALL_INT),
    loop_print=_prog("", """    mov r12, @A@            ; i
    mov r13, @B@
.loop:
    cmp r12, r13
    jg .done
    @COND@
    mov rax, r12
    call print_int
    call print_nl
.skip:
    inc r12
    jmp .loop
.done:""", _ALL_INT),
    loop_sum=_prog("", """    mov r12, @A@            ; i
    mov r13, @B@
    xor r14d, r14d          ; toplam
.loop:
    cmp r12, r13
    jg .done
    @COND@
    add r14, r12
.skip:
    inc r12
    jmp .loop
.done:
    mov rax, r14
    call print_int
    call print_nl""", _ALL_INT),
    # Koşullar ifade değil komut dizisidir: koşul sağlanmazsa .skip etiketine atlar.
    cond_mod="""mov rax, r12            ; i % @K@ == 0 değilse atla
    cqo
    mov ecx, @K@
    idiv rcx
    test rdx, rdx
    jnz .skip""",
    cond_notmod="""mov rax, r12            ; i % @K@ == 0 ise atla
    cqo
    mov ecx, @K@
    idiv rcx
    test rdx, rdx
    jz .skip""",
    cond_and="""@X@
    @Y@""",
    notes={
        "file": "0x241 = O_WRONLY | O_CREAT | O_TRUNC; dosya izni 0644 sekizlik = 420 onluk.",
    },
    syntax={
        "yorum": "; noktalı virgülden sonrası yorumdur\nmov eax, 1      ; satır sonu yorumu",
        "degisken": "section .data\n    count dq 42         ; 8 baytlık değişken\nsection .bss\n    buffer resb 64      ; 64 bayt ayır",
        "sabit": "MAX equ 100\nmsg_len equ $ - msg   ; derleme zamanı sabiti",
        "fonksiyon": "square:                 ; rdi -> rax\n    mov rax, rdi\n    imul rax, rdi\n    ret\n; çağırma: mov edi, 7 / call square",
        "kosul": "cmp rax, 10\njl .kucuk              ; rax < 10 ise atla\n; ... büyük ya da eşit\n.kucuk:",
        "dongu_for": "mov ecx, 5\n.dongu:\n    ; gövde\n    dec ecx\n    jnz .dongu",
        "dongu_while": ".while:\n    cmp rax, 0\n    je .bitti\n    dec rax\n    jmp .while\n.bitti:",
        "liste": "section .data\n    numbers dq 5, 3, 8\n; erişim: mov rax, [numbers + 8*rcx]",
        "metin": "section .data\n    msg db \"Merhaba\", 10, 0\n    msg_len equ $ - msg",
        "sinif": "struc Point\n    .x resq 1\n    .y resq 1\nendstruc\n; mov rax, [rdi + Point.x]",
        "import": "%include \"macros.inc\"\nextern printf            ; libc ile bağlanırken",
        "giris": "xor eax, eax           ; sys_read\nxor edi, edi           ; stdin\nlea rsi, [buf]\nmov edx, 64\nsyscall",
    },
    extras={
        "cli_args": _prog("", """    mov r12, [rsp]          ; argc
    lea r13, [rsp + 8]      ; argv dizisi
    mov rax, r12
    call print_uint         ; argüman sayısı
    call print_nl""", _ALL),
        "input": _prog("""
section .data
    prompt     db "Adin ne? "
    prompt_len equ $ - prompt
    hello      db "Merhaba, "
    hello_len  equ $ - hello

section .bss
    name       resb 64""", """    lea rsi, [prompt]
    mov edx, prompt_len
    call print_str
    xor eax, eax            ; sys_read(stdin)
    xor edi, edi
    lea rsi, [name]
    mov edx, 64
    syscall
    mov r12, rax            ; okunan bayt (satır sonu dahil)
    lea rsi, [hello]
    mov edx, hello_len
    call print_str
    lea rsi, [name]
    mov rdx, r12
    call print_str""", _STR),
        "random": _prog("""
section .data
    msg     db "Zar: "
    msg_len equ $ - msg""", """    rdtsc                   ; zaman sayacı: basit tohum
    xor edx, edx
    mov ecx, 6
    div rcx
    lea r12, [rdx + 1]      ; 1..6
    lea rsi, [msg]
    mov edx, msg_len
    call print_str
    mov rax, r12
    call print_uint
    call print_nl""", _ALL),
    },
    keywords=(
        "section", "global", "extern", "default", "rel", "db", "dw", "dd", "dq", "resb", "resw",
        "resd", "resq", "equ", "times", "byte", "word", "dword", "qword", "struc", "endstruc",
        "macro", "endmacro", "include", "bits",
    ),
    builtins=(
        "mov", "lea", "add", "sub", "imul", "mul", "idiv", "div", "inc", "dec", "neg", "and",
        "or", "xor", "not", "shl", "shr", "sar", "cmp", "test", "jmp", "je", "jne", "jz", "jnz",
        "jg", "jge", "jl", "jle", "ja", "jae", "jb", "jbe", "call", "ret", "push", "pop",
        "syscall", "cqo", "movzx", "movsx", "nop", "rax", "rbx", "rcx", "rdx", "rsi", "rdi",
        "rsp", "rbp", "r8", "r9", "r10", "r11", "r12",
    ),
    signatures=(
        "section .text", "global _start", "syscall", "mov rax,", "mov eax,", "db \"",
        "_start:", "section .data",
    ),
)
