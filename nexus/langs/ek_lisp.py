"""Ek diller — Lisp ailesi ve yığın dilleri: Common Lisp, Scheme, Racket, Emacs Lisp, Fennel, Janet, Hy, Logo, Factor, Forth."""

from __future__ import annotations

from ._ek import ek, table

COMMONLISP = ek(
    "commonlisp", "Common Lisp", ("common lisp", "commonlisp", "lisp", "sbcl", "clisp", "ansi common lisp"),
    fence="lisp", year=1984, creator="ANSI X3J13 komitesi (Guy Steele'in 'Common Lisp the Language' kitabı)",
    paradigm="çok paradigmalı: fonksiyonel, emredici, nesne yönelimli (CLOS), üst programlama (makrolar)",
    typing="dinamik, güçlü; isteğe bağlı tip bildirimleri (declare)",
    execution="derlenir (SBCL yerel kod üretir) ya da yorumlanır; etkileşimli REPL",
    memory="çöp toplayıcı",
    used_for="yapay zekâ araştırması, sembolik hesap, derleyiciler, ITA/Google Flights gibi karmaşık sistemler",
    tooling="SBCL, CCL, CLISP, Quicklisp (paket), ASDF (sistem tanımı), SLIME/Sly (Emacs)",
    ext=".lisp", version="ANSI Common Lisp (SBCL)",
    card=("Common Lisp, 1950'lerin Lisp'inden gelen lehçeleri birleştiren ve 1994'te ANSI standardı olan güçlü bir "
          "dildir. Kod ve veri aynı biçimdedir (S-ifadeleri); bu sayede makrolarla dile yeni sözdizimleri "
          "eklenebilir. CLOS çoklu dağıtımlı nesne sistemi, koşul/yeniden başlatma hata sistemi ve LOOP gibi "
          "zengin yapılar sunar; SBCL hızlı yerel kod üretir."),
    pitfalls=("`describe`, `list`, `count` gibi adlar standartta tanımlıdır; kendi fonksiyonların için farklı ad seç.",
              "`sort` yıkıcıdır, listeyi değiştirebilir; sabit listeyi `(copy-list ...)` ile kopyala.",
              "`format t` ekrana, `format nil` dizgeye yazar; `~a` değer, `~%` satır sonu demektir."),
    run_cmd="sbcl --script main.lisp", toolchain="SBCL (sbcl.org)", comment=";",
    snippets={
        "hello": r'''(format t "Merhaba, nexus!~%")''',
        "fibonacci": r'''(defun fibonacci (n)
  (loop for i below n
        for a = 0 then b
        and b = 1 then (+ a b)
        collect a))

(format t "~{~a~^ ~}~%" (fibonacci 10))''',
        "factorial": r'''(defun factorial (n)
  (if (<= n 1) 1 (* n (factorial (1- n)))))

(format t "10! = ~a~%" (factorial 10))''',
        "primes": r'''(defun primep (n)
  (and (>= n 2)
       (loop for i from 2 while (<= (* i i) n) never (zerop (mod n i)))))

(format t "~{~a~^ ~}~%" (loop for n from 2 to 30 when (primep n) collect n))''',
        "fizzbuzz": r'''(loop for i from 1 to 15 do
  (format t "~a~%"
          (cond ((zerop (mod i 15)) "FizzBuzz")
                ((zerop (mod i 3)) "Fizz")
                ((zerop (mod i 5)) "Buzz")
                (t i))))''',
        "reverse": r'''(format t "~a~%" (reverse "nexus"))''',
        "sort": r'''(format t "~{~a~^ ~}~%" (sort (list 5 3 8 1 9 2) #'<))''',
        "wordcount": r'''(defun split-words (text)
  (loop for start = 0 then (1+ end)
        for end = (position #\Space text :start start)
        collect (subseq text start end)
        while end))

(let ((counts (make-hash-table :test #'equal)))
  (dolist (w (split-words "elma armut elma kiraz armut elma"))
    (incf (gethash w counts 0)))
  (let ((keys (loop for k being the hash-keys of counts collect k)))
    (dolist (k (sort keys #'string<))
      (format t "~a: ~a~%" k (gethash k counts)))))''',
        "class": r'''(defclass player ()
  ((name :initarg :name :reader player-name)
   (score :initarg :score :reader player-score)))

(defmethod describe-player ((p player))
  (format nil "~a: ~a puan" (player-name p) (player-score p)))

(format t "~a~%" (describe-player (make-instance 'player :name "Ada" :score 36)))''',
        "file": r'''(with-open-file (out "nexus_demo.txt" :direction :output :if-exists :supersede)
  (write-line "nexus" out))

(with-open-file (in "nexus_demo.txt")
  (format t "~a~%" (read-line in)))''',
        "error": r'''(handler-case
    (format t "~a~%" (parse-integer "abc"))
  (error () (format t "Hata bulundu~%")))''',
        "gcd": r'''(defun euclid (a b)
  (if (zerop b) a (euclid b (mod a b))))

(format t "gcd(48, 18) = ~a~%" (euclid 48 18))''',
        "binsearch": r'''(defun binary-search (vec target)
  (let ((low 0) (high (1- (length vec))))
    (loop while (<= low high) do
      (let* ((mid (floor (+ low high) 2))
             (v (aref vec mid)))
        (cond ((= v target) (return-from binary-search mid))
              ((< v target) (setf low (1+ mid)))
              (t (setf high (1- mid))))))
    -1))

(format t "Bulundu: indeks ~a~%" (binary-search #(1 3 5 7 9 11) 7))''',
        "palindrome": r'''(let ((word "kayak"))
  (if (string= word (reverse word))
      (format t "~a bir palindrom~%" word)
      (format t "~a bir palindrom degil~%" word)))''',
    },
    params=(
        "(loop for i from @A@ to @B@ do (format t \"~a~%\" i))",
        "(format t \"~a~%\" (loop for i from @A@ to @B@ sum i))",
        "(loop for i from @A@ to @B@ when @COND@ do (format t \"~a~%\" i))",
        "(format t \"~a~%\" (loop for i from @A@ to @B@ when @COND@ sum i))",
        "(zerop (mod i @K@))", "(not (zerop (mod i @K@)))", "(and @X@ @Y@)"),
    syntax={
        "yorum": "; satır yorumu\n#| blok yorum |#",
        "degisken": "(defvar *count* 0)\n(let ((name \"Ada\")) (print name))",
        "sabit": "(defconstant +max-size+ 100)",
        "fonksiyon": "(defun square (x)\n  (* x x))",
        "kosul": "(if (> x 0)\n    (print \"pozitif\")\n    (print \"pozitif degil\"))",
        "dongu_for": "(loop for i from 1 to 10 do (print i))",
        "dongu_while": "(loop while (> n 0) do (decf n))",
        "liste": "(defvar *items* (list 1 2 3))\n(push 0 *items*)",
        "sozluk": "(defvar *ages* (make-hash-table :test #'equal))\n(setf (gethash \"Ada\" *ages*) 36)",
        "sinif": "(defclass point ()\n  ((x :initarg :x :accessor point-x)))",
        "hata": "(handler-case (risky)\n  (error (e) (format t \"~a~%\" e)))",
        "import": "(ql:quickload :alexandria)",
        "lambda": "(mapcar (lambda (x) (* x 2)) '(1 2 3))",
    },
    keywords="defun defvar defparameter defclass defmethod defmacro let let* lambda loop progn setf "
             "handler-case cond",
    builtins="format mapcar reduce remove-if remove-if-not gethash make-hash-table reverse sort length "
             "car cdr cons list",
    signatures=("(defun ", "(format t \"", "(loop for ", "(setf (gethash", "~%\""),
)

SCHEME = ek(
    "scheme", "Scheme", ("scheme", "scheme dili", "r7rs", "guile", "chicken scheme", "chez scheme",
                         "chibi scheme", "mit scheme"),
    year=1975, creator="Guy L. Steele ve Gerald Jay Sussman (MIT)",
    paradigm="fonksiyonel öncelikli, minimal Lisp lehçesi; birinci sınıf devamlılıklar (call/cc)",
    typing="dinamik, güçlü",
    execution="yorumlanır ya da derlenir (Chez, Chicken, Gambit yerel kod üretir)",
    memory="çöp toplayıcı; kuyruk çağrısı optimizasyonu standarttır",
    used_for="programlama eğitimi (SICP), dil araştırması, betik dili (Guile, GIMP Script-Fu)",
    tooling="Chibi, Guile, Chicken, Chez Scheme, Gambit, MIT Scheme; R7RS kütüphaneleri",
    ext=".scm", version="R7RS-small",
    card=("Scheme, Lisp ailesinin küçük ve zarif üyesidir; standardı bir avuç temel yapı üzerine kuruludur. "
          "Sözcüksel kapsam, kuyruk çağrısı optimizasyonu ve birinci sınıf devamlılıklar (call/cc) ilk kez "
          "Scheme ile yaygınlaştı. MIT'nin efsanevi 'Structure and Interpretation of Computer Programs' (SICP) "
          "dersinin dilidir; Guile, Chicken ve Chez gibi birçok gerçekleştirimi vardır."),
    pitfalls=("R7RS-small standart kütüphanesi küçüktür: sıralama, karma tablolar gibi şeyler SRFI'lerden ya da gerçekleştirimden gelir.",
              "`display` satır sonu koymaz; ardından `(newline)` çağır.",
              "Boş liste `'()` doğru (true) sayılır; yalnızca `#f` yanlıştır."),
    run_cmd="chibi-scheme main.scm", toolchain="R7RS Scheme (chibi-scheme ya da guile)", comment=";",
    snippets={
        "hello": r'''(import (scheme base) (scheme write))

(display "Merhaba, nexus!")
(newline)''',
        "fibonacci": r'''(import (scheme base) (scheme write))

(define (fibonacci n)
  (let loop ((i 0) (a 0) (b 1) (acc '()))
    (if (= i n)
        (reverse acc)
        (loop (+ i 1) b (+ a b) (cons a acc)))))

(define (print-joined items)
  (let loop ((xs items) (first #t))
    (unless (null? xs)
      (unless first (display " "))
      (display (car xs))
      (loop (cdr xs) #f)))
  (newline))

(print-joined (fibonacci 10))''',
        "factorial": r'''(import (scheme base) (scheme write))

(define (factorial n)
  (if (<= n 1) 1 (* n (factorial (- n 1)))))

(display "10! = ")
(display (factorial 10))
(newline)''',
        "primes": r'''(import (scheme base) (scheme write))

(define (prime? n)
  (and (>= n 2)
       (let loop ((i 2))
         (cond ((> (* i i) n) #t)
               ((= 0 (modulo n i)) #f)
               (else (loop (+ i 1)))))))

(define (print-joined items)
  (let loop ((xs items) (first #t))
    (unless (null? xs)
      (unless first (display " "))
      (display (car xs))
      (loop (cdr xs) #f)))
  (newline))

(print-joined
 (let loop ((n 30) (acc '()))
   (if (< n 2) acc (loop (- n 1) (if (prime? n) (cons n acc) acc)))))''',
        "fizzbuzz": r'''(import (scheme base) (scheme write))

(do ((i 1 (+ i 1))) ((> i 15))
  (display (cond ((= 0 (modulo i 15)) "FizzBuzz")
                 ((= 0 (modulo i 3)) "Fizz")
                 ((= 0 (modulo i 5)) "Buzz")
                 (else i)))
  (newline))''',
        "reverse": r'''(import (scheme base) (scheme write))

(display (list->string (reverse (string->list "nexus"))))
(newline)''',
        "sort": r'''(import (scheme base) (scheme write))

(define (insert x sorted)
  (cond ((null? sorted) (list x))
        ((<= x (car sorted)) (cons x sorted))
        (else (cons (car sorted) (insert x (cdr sorted))))))

(define (insertion-sort xs)
  (if (null? xs) '() (insert (car xs) (insertion-sort (cdr xs)))))

(let loop ((xs (insertion-sort '(5 3 8 1 9 2))) (first #t))
  (unless (null? xs)
    (unless first (display " "))
    (display (car xs))
    (loop (cdr xs) #f)))
(newline)''',
        "wordcount": r'''(import (scheme base) (scheme write))

(define (split-words s)
  (let loop ((chars (string->list s)) (cur '()) (acc '()))
    (define (flush) (if (null? cur) acc (cons (list->string (reverse cur)) acc)))
    (cond ((null? chars) (reverse (flush)))
          ((char=? (car chars) #\space) (loop (cdr chars) '() (flush)))
          (else (loop (cdr chars) (cons (car chars) cur) acc)))))

(define (count-words words)
  (let loop ((ws words) (counts '()))
    (if (null? ws)
        counts
        (let ((entry (assoc (car ws) counts)))
          (if entry
              (begin (set-cdr! entry (+ (cdr entry) 1)) (loop (cdr ws) counts))
              (loop (cdr ws) (cons (cons (car ws) 1) counts)))))))

(define (insert-pair p sorted)
  (cond ((null? sorted) (list p))
        ((string<? (car p) (car (car sorted))) (cons p sorted))
        (else (cons (car sorted) (insert-pair p (cdr sorted))))))

(define counts (count-words (split-words "elma armut elma kiraz armut elma")))

(for-each (lambda (p) (display (car p)) (display ": ") (display (cdr p)) (newline))
          (let loop ((ps counts) (acc '()))
            (if (null? ps) acc (loop (cdr ps) (insert-pair (car ps) acc)))))''',
        "class": r'''(import (scheme base) (scheme write))

(define-record-type player
  (make-player name score)
  player?
  (name player-name)
  (score player-score))

(define (describe p)
  (string-append (player-name p) ": " (number->string (player-score p)) " puan"))

(display (describe (make-player "Ada" 36)))
(newline)''',
        "file": r'''(import (scheme base) (scheme write) (scheme file))

(with-output-to-file "nexus_demo.txt"
  (lambda () (display "nexus") (newline)))

(display (call-with-input-file "nexus_demo.txt" read-line))
(newline)''',
        "error": r'''(import (scheme base) (scheme write))

(guard (e (#t (display "Hata bulundu") (newline)))
  (let ((n (string->number "abc")))
    (if (not n) (error "gecersiz sayi" "abc"))
    (display n)
    (newline)))''',
        "gcd": r'''(import (scheme base) (scheme write))

(define (euclid a b)
  (if (= b 0) a (euclid b (modulo a b))))

(display "gcd(48, 18) = ")
(display (euclid 48 18))
(newline)''',
        "binsearch": r'''(import (scheme base) (scheme write))

(define (binary-search vec target)
  (let loop ((low 0) (high (- (vector-length vec) 1)))
    (if (> low high)
        -1
        (let* ((mid (quotient (+ low high) 2))
               (v (vector-ref vec mid)))
          (cond ((= v target) mid)
                ((< v target) (loop (+ mid 1) high))
                (else (loop low (- mid 1))))))))

(display "Bulundu: indeks ")
(display (binary-search #(1 3 5 7 9 11) 7))
(newline)''',
        "palindrome": r'''(import (scheme base) (scheme write))

(define word "kayak")

(display word)
(if (string=? word (list->string (reverse (string->list word))))
    (display " bir palindrom")
    (display " bir palindrom degil"))
(newline)''',
    },
    params=(
        "(import (scheme base) (scheme write))\n\n(do ((i @A@ (+ i 1))) ((> i @B@))\n  (display i)\n  (newline))",
        "(import (scheme base) (scheme write))\n\n(let loop ((i @A@) (total 0))\n  (if (> i @B@)\n"
        "      (begin (display total) (newline))\n      (loop (+ i 1) (+ total i))))",
        "(import (scheme base) (scheme write))\n\n(do ((i @A@ (+ i 1))) ((> i @B@))\n  (when @COND@\n"
        "    (display i)\n    (newline)))",
        "(import (scheme base) (scheme write))\n\n(let loop ((i @A@) (total 0))\n  (if (> i @B@)\n"
        "      (begin (display total) (newline))\n      (loop (+ i 1) (if @COND@ (+ total i) total))))",
        "(= 0 (modulo i @K@))", "(not (= 0 (modulo i @K@)))", "(and @X@ @Y@)"),
    syntax={
        "yorum": "; satır yorumu\n#| blok yorum |#",
        "degisken": "(define count 0)\n(set! count (+ count 1))",
        "fonksiyon": "(define (square x)\n  (* x x))",
        "kosul": "(if (> x 0)\n    (display \"pozitif\")\n    (display \"pozitif degil\"))",
        "dongu_for": "(do ((i 0 (+ i 1))) ((= i 10))\n  (display i))",
        "liste": "(define items (list 1 2 3))\n(define more (cons 0 items))",
        "sozluk": "(define ages '((\"Ada\" . 36)))\n(cdr (assoc \"Ada\" ages))",
        "sinif": "(define-record-type point (make-point x y) point? (x point-x) (y point-y))",
        "hata": "(guard (e (#t (display \"hata\")))\n  (risky))",
        "import": "(import (scheme base) (scheme write))",
        "lambda": "(map (lambda (x) (* x 2)) '(1 2 3))",
    },
    keywords="define lambda let let* letrec if cond else begin set! do guard import define-record-type",
    builtins="display newline car cdr cons list map for-each reverse append vector-ref string-append "
             "number->string string->number",
    signatures=("(import (scheme base)", "(define (", "(display ", "(newline)"),
)

RACKET = ek(
    "racket", "Racket", ("racket lang", "racket dili", "plt scheme", "drracket"), ("racket",),
    year=1995, creator="Matthias Felleisen ve PLT ekibi",
    paradigm="çok paradigmalı Lisp: fonksiyonel, nesne yönelimli, dil yönelimli programlama",
    typing="dinamik (Racket) ya da statik (Typed Racket)",
    execution="derlenir (Chez Scheme arka ucu, yerel kod) — DrRacket ortamında etkileşimli",
    memory="çöp toplayıcı",
    used_for="programlama eğitimi (How to Design Programs), dil tasarımı ve DSL'ler, betikler",
    tooling="racket, raco (paket ve derleme), DrRacket IDE, Scribble (belgeleme)",
    ext=".rkt", version="Racket 8.x",
    card=("Racket, Scheme'den doğan ama kendi başına bir ekosisteme dönüşen, 'dil yapmak için dil' olarak "
          "tanımlanan bir Lisp'tir. Her dosya `#lang` satırıyla hangi dilde yazıldığını bildirir; aynı "
          "programda Typed Racket, öğretim dilleri ya da kendi DSL'leriniz bir arada çalışabilir. DrRacket "
          "IDE'si ve 'How to Design Programs' kitabıyla eğitimde çok kullanılır."),
    pitfalls=("Her dosya `#lang racket` (ya da başka bir #lang) satırıyla başlamalıdır.",
              "`string->number` geçersiz girdide hata değil `#f` döndürür.",
              "Değişmez (immutable) karma tablolar `hash-set` ile yeni tablo döndürür; yerinde güncelleme için `make-hash` + `hash-set!` kullan."),
    run_cmd="racket main.rkt", toolchain="Racket (racket-lang.org)", comment=";",
    snippets={
        "hello": r'''#lang racket

(displayln "Merhaba, nexus!")''',
        "fibonacci": r'''#lang racket

(define (fibonacci n)
  (for/fold ([acc '()] [a 0] [b 1] #:result (reverse acc))
            ([_ (in-range n)])
    (values (cons a acc) b (+ a b))))

(displayln (string-join (map number->string (fibonacci 10)) " "))''',
        "factorial": r'''#lang racket

(define (factorial n)
  (if (<= n 1) 1 (* n (factorial (sub1 n)))))

(printf "10! = ~a\n" (factorial 10))''',
        "primes": r'''#lang racket

(define (prime? n)
  (and (>= n 2)
       (for/and ([i (in-range 2 (add1 (integer-sqrt n)))])
         (not (zero? (remainder n i))))))

(displayln (string-join (map number->string (filter prime? (range 2 31))) " "))''',
        "fizzbuzz": r'''#lang racket

(for ([i (in-range 1 16)])
  (displayln
   (cond [(zero? (remainder i 15)) "FizzBuzz"]
         [(zero? (remainder i 3)) "Fizz"]
         [(zero? (remainder i 5)) "Buzz"]
         [else i])))''',
        "reverse": r'''#lang racket

(displayln (list->string (reverse (string->list "nexus"))))''',
        "sort": r'''#lang racket

(displayln (string-join (map number->string (sort '(5 3 8 1 9 2) <)) " "))''',
        "wordcount": r'''#lang racket

(define counts (make-hash))
(for ([w (string-split "elma armut elma kiraz armut elma")])
  (hash-update! counts w add1 0))
(for ([w (sort (hash-keys counts) string<?)])
  (printf "~a: ~a\n" w (hash-ref counts w)))''',
        "class": r'''#lang racket

(define player%
  (class object%
    (init-field name score)
    (super-new)
    (define/public (describe)
      (format "~a: ~a puan" name score))))

(displayln (send (new player% [name "Ada"] [score 36]) describe))''',
        "file": r'''#lang racket

(with-output-to-file "nexus_demo.txt"
  (lambda () (displayln "nexus"))
  #:exists 'replace)
(displayln (string-trim (file->string "nexus_demo.txt")))''',
        "error": r'''#lang racket

(with-handlers ([exn:fail? (lambda (e) (displayln "Hata bulundu"))])
  (let ([n (string->number "abc")])
    (unless n (error "gecersiz sayi"))
    (displayln n)))''',
        "gcd": r'''#lang racket

(define (euclid a b)
  (if (zero? b) a (euclid b (remainder a b))))

(printf "gcd(48, 18) = ~a\n" (euclid 48 18))''',
        "binsearch": r'''#lang racket

(define (binary-search vec target)
  (let loop ([low 0] [high (sub1 (vector-length vec))])
    (if (> low high)
        -1
        (let* ([mid (quotient (+ low high) 2)]
               [v (vector-ref vec mid)])
          (cond [(= v target) mid]
                [(< v target) (loop (add1 mid) high)]
                [else (loop low (sub1 mid))])))))

(printf "Bulundu: indeks ~a\n" (binary-search #(1 3 5 7 9 11) 7))''',
        "palindrome": r'''#lang racket

(define word "kayak")
(if (string=? word (list->string (reverse (string->list word))))
    (printf "~a bir palindrom\n" word)
    (printf "~a bir palindrom degil\n" word))''',
    },
    params=(
        "#lang racket\n\n(for ([i (in-range @A@ @B1@)])\n  (displayln i))",
        "#lang racket\n\n(displayln (for/sum ([i (in-range @A@ @B1@)]) i))",
        "#lang racket\n\n(for ([i (in-range @A@ @B1@)] #:when @COND@)\n  (displayln i))",
        "#lang racket\n\n(displayln (for/sum ([i (in-range @A@ @B1@)] #:when @COND@) i))",
        "(zero? (remainder i @K@))", "(not (zero? (remainder i @K@)))", "(and @X@ @Y@)"),
    syntax={
        "yorum": "; satır yorumu\n#| blok yorum |#",
        "degisken": "(define count 0)\n(set! count (add1 count))",
        "fonksiyon": "(define (square x)\n  (* x x))",
        "kosul": "(if (> x 0) \"pozitif\" \"pozitif degil\")",
        "dongu_for": "(for ([i (in-range 10)])\n  (displayln i))",
        "liste": "(define items '(1 2 3))\n(cons 0 items)",
        "sozluk": "(define ages (make-hash))\n(hash-set! ages \"Ada\" 36)",
        "sinif": "(struct point (x y) #:transparent)",
        "hata": "(with-handlers ([exn:fail? (lambda (e) (displayln (exn-message e)))])\n  (risky))",
        "import": "(require racket/string)",
        "lambda": "(map (lambda (x) (* x 2)) '(1 2 3))",
    },
    keywords="#lang define lambda let let* cond for for/list for/fold struct class define/public send "
             "require provide match",
    builtins="displayln printf format map filter foldl sort string-join string-split hash-ref make-hash "
             "range vector-ref",
    signatures=("#lang racket", "(displayln ", "(for ([", "(define/public"),
)

EMACSLISP = ek(
    "emacslisp", "Emacs Lisp", ("emacs lisp", "elisp", "emacslisp", "emacs lisp dili"),
    fence="elisp", year=1985, creator="Richard Stallman (GNU Emacs)",
    paradigm="Lisp lehçesi: emredici + fonksiyonel; düzenleyici otomasyonu için",
    typing="dinamik, güçlü",
    execution="yorumlanır, bayt koda derlenir; Emacs 28+ ile yerel derleme (native-comp)",
    memory="çöp toplayıcı",
    used_for="GNU Emacs eklentileri ve yapılandırması (init.el), metin işleme otomasyonu",
    tooling="GNU Emacs, ELPA/MELPA paketleri, ERT (test), `emacs --script` ile toplu çalıştırma",
    ext=".el", version="Emacs 28+",
    card=("Emacs Lisp, GNU Emacs düzenleyicisinin kendisini ve binlerce eklentisini yazmak için kullanılan Lisp "
          "lehçesidir. Emacs'ın neredeyse her özelliği Elisp ile yazılmıştır, bu yüzden kullanıcılar düzenleyiciyi "
          "çalışırken değiştirebilir. Tamponlar (buffer), noktalar ve kipler (mode) gibi düzenleyiciye özgü "
          "veri türleri vardır; Emacs 27'den beri sözcüksel kapsam varsayılandır (lexical-binding)."),
    pitfalls=("`message` toplu kipte standart hataya yazar; standart çıktıya yazmak için `princ` kullan.",
              "Dosyanın başına `;;; -*- lexical-binding: t -*-` koymazsan dinamik kapsam kullanılır.",
              "Birçok yardımcı (`cl-...`, `seq-...`, `string-join`) için `(require 'cl-lib)` / `subr-x` gerekir."),
    run_cmd="emacs -Q --script main.el", toolchain="GNU Emacs (toplu kip)", comment=";",
    snippets={
        "hello": r'''(princ "Merhaba, nexus!\n")''',
        "fibonacci": r'''(defun fibonacci (n)
  (let ((a 0) (b 1) (seq nil))
    (dotimes (_ n)
      (push a seq)
      (setq b (prog1 (+ a b) (setq a b))))
    (nreverse seq)))

(princ (concat (mapconcat #'number-to-string (fibonacci 10) " ") "\n"))''',
        "factorial": r'''(defun factorial (n)
  (if (<= n 1) 1 (* n (factorial (1- n)))))

(princ (format "10! = %d\n" (factorial 10)))''',
        "primes": r'''(require 'seq)

(defun prime-p (n)
  (and (>= n 2)
       (let ((i 2) (ok t))
         (while (and ok (<= (* i i) n))
           (when (zerop (% n i)) (setq ok nil))
           (setq i (1+ i)))
         ok)))

(princ (concat (mapconcat #'number-to-string (seq-filter #'prime-p (number-sequence 2 30)) " ") "\n"))''',
        "fizzbuzz": r'''(dolist (i (number-sequence 1 15))
  (princ (format "%s\n"
                 (cond ((zerop (% i 15)) "FizzBuzz")
                       ((zerop (% i 3)) "Fizz")
                       ((zerop (% i 5)) "Buzz")
                       (t i)))))''',
        "reverse": r'''(princ (concat (reverse "nexus") "\n"))''',
        "sort": r'''(princ (concat (mapconcat #'number-to-string (sort (list 5 3 8 1 9 2) #'<) " ") "\n"))''',
        "wordcount": r'''(require 'subr-x)

(let ((counts (make-hash-table :test #'equal)))
  (dolist (w (split-string "elma armut elma kiraz armut elma" " "))
    (puthash w (1+ (gethash w counts 0)) counts))
  (dolist (k (sort (hash-table-keys counts) #'string<))
    (princ (format "%s: %d\n" k (gethash k counts)))))''',
        "class": r'''(require 'cl-lib)

(cl-defstruct player name score)

(defun player-describe (p)
  (format "%s: %d puan" (player-name p) (player-score p)))

(princ (concat (player-describe (make-player :name "Ada" :score 36)) "\n"))''',
        "file": r'''(with-temp-file "nexus_demo.txt"
  (insert "nexus\n"))

(princ (with-temp-buffer
         (insert-file-contents "nexus_demo.txt")
         (buffer-string)))''',
        "error": r'''(require 'cl-lib)

(condition-case nil
    (princ (format "%d\n" (cl-parse-integer "abc")))
  (error (princ "Hata bulundu\n")))''',
        "gcd": r'''(defun euclid (a b)
  (if (zerop b) a (euclid b (% a b))))

(princ (format "gcd(48, 18) = %d\n" (euclid 48 18)))''',
        "binsearch": r'''(defun binary-search (vec target)
  (let ((low 0) (high (1- (length vec))) (found -1))
    (while (and (< found 0) (<= low high))
      (let* ((mid (/ (+ low high) 2))
             (v (aref vec mid)))
        (cond ((= v target) (setq found mid))
              ((< v target) (setq low (1+ mid)))
              (t (setq high (1- mid))))))
    found))

(princ (format "Bulundu: indeks %d\n" (binary-search [1 3 5 7 9 11] 7)))''',
        "palindrome": r'''(let ((word "kayak"))
  (princ (format (if (string= word (reverse word))
                     "%s bir palindrom\n"
                   "%s bir palindrom degil\n")
                 word)))''',
    },
    params=(
        "(dolist (i (number-sequence @A@ @B@))\n  (princ (format \"%d\\n\" i)))",
        "(princ (format \"%d\\n\" (apply #'+ (number-sequence @A@ @B@))))",
        "(dolist (i (number-sequence @A@ @B@))\n  (when @COND@\n    (princ (format \"%d\\n\" i))))",
        "(let ((total 0))\n  (dolist (i (number-sequence @A@ @B@))\n    (when @COND@\n      (setq total (+ total i))))\n"
        "  (princ (format \"%d\\n\" total)))",
        "(zerop (% i @K@))", "(/= 0 (% i @K@))", "(and @X@ @Y@)"),
    syntax={
        "yorum": "; satır yorumu\n;; tam satır açıklaması",
        "degisken": "(defvar my-count 0)\n(setq my-count (1+ my-count))",
        "sabit": "(defconst my-max-size 100)",
        "fonksiyon": "(defun square (x)\n  \"X'in karesi.\"\n  (* x x))",
        "kosul": "(if (> x 0)\n    (message \"pozitif\")\n  (message \"pozitif degil\"))",
        "dongu_for": "(dotimes (i 10)\n  (message \"%d\" i))",
        "dongu_while": "(while (> n 0)\n  (setq n (1- n)))",
        "liste": "(setq items (list 1 2 3))\n(push 0 items)",
        "sozluk": "(setq ages (make-hash-table :test #'equal))\n(puthash \"Ada\" 36 ages)",
        "hata": "(condition-case err\n    (risky)\n  (error (message \"%s\" (error-message-string err))))",
        "import": "(require 'cl-lib)",
        "lambda": "(mapcar (lambda (x) (* x 2)) '(1 2 3))",
    },
    keywords="defun defvar defconst setq let let* lambda dolist dotimes while condition-case require "
             "interactive progn",
    builtins="message princ format mapcar mapconcat insert buffer-string gethash puthash "
             "make-hash-table split-string number-to-string",
    signatures=("(defun ", "(interactive)", "(require '", "(princ ", "(setq "),
)

FENNEL = ek(
    "fennel", "Fennel", ("fennel", "fennel lang", "fennel dili"),
    year=2016, creator="Calvin Rose (sonra Phil Hagelberg bakımında)",
    paradigm="Lisp sözdizimli, Lua'ya derlenen fonksiyonel/emredici dil",
    typing="dinamik (Lua'nın tipleri)",
    execution="Lua'ya derlenir; Lua, LuaJIT ya da gömülü Lua ortamlarında çalışır",
    memory="Lua çöp toplayıcısı",
    used_for="LÖVE oyunları, Neovim yapılandırması, TIC-80, gömülü Lua betikleri",
    tooling="fennel derleyicisi/REPL, fnlfmt, fennel-ls, Neovim için hotpot/aniseed",
    ext=".fnl", version="Fennel 1.x (Lua 5.4)",
    card=("Fennel, Lua'nın hızını ve gömülebilirliğini Lisp sözdizimi ve makrolarla birleştiren küçük bir dildir; "
          "kod doğrudan Lua'ya çevrildiği için ek çalışma zamanı yükü yoktur. Lua kütüphaneleriyle tamamen "
          "uyumludur ve LÖVE oyunları, TIC-80 hayali konsolu ve Neovim yapılandırmalarında kullanılır. "
          "Değişmez yerel değişkenler (`local`) ve değiştirilebilirler (`var`) ayrıdır."),
    pitfalls=("Tablolar Lua'daki gibi 1'den başlar; `(. t 1)` ilk elemandır.",
              "`local` ile tanımlanan değer `set` ile değiştirilemez; değişecekse `var` kullan.",
              "Metin birleştirme `..` ile yapılır: `(.. \"a\" \"b\")`."),
    run_cmd="fennel main.fnl", toolchain="Fennel + Lua", comment=";", index_base=1,
    snippets={
        "hello": r'''(print "Merhaba, nexus!")''',
        "fibonacci": r'''(fn fibonacci [n]
  (var (a b) (values 0 1))
  (local seq [])
  (for [_ 1 n]
    (table.insert seq a)
    (set (a b) (values b (+ a b))))
  seq)

(print (table.concat (fibonacci 10) " "))''',
        "factorial": r'''(fn factorial [n]
  (if (<= n 1) 1 (* n (factorial (- n 1)))))

(print (.. "10! = " (factorial 10)))''',
        "primes": r'''(fn prime? [n]
  (if (< n 2)
      false
      (do
        (var ok true)
        (var i 2)
        (while (and ok (<= (* i i) n))
          (when (= 0 (% n i)) (set ok false))
          (set i (+ i 1)))
        ok)))

(local primes [])
(for [n 2 30]
  (when (prime? n) (table.insert primes n)))
(print (table.concat primes " "))''',
        "fizzbuzz": r'''(for [i 1 15]
  (print (if (= 0 (% i 15)) "FizzBuzz"
             (= 0 (% i 3)) "Fizz"
             (= 0 (% i 5)) "Buzz"
             i)))''',
        "reverse": r'''(print (string.reverse "nexus"))''',
        "sort": r'''(local numbers [5 3 8 1 9 2])
(table.sort numbers)
(print (table.concat numbers " "))''',
        "wordcount": r'''(local counts {})
(each [w (string.gmatch "elma armut elma kiraz armut elma" "%S+")]
  (tset counts w (+ 1 (or (. counts w) 0))))

(local words (icollect [w _ (pairs counts)] w))
(table.sort words)
(each [_ w (ipairs words)]
  (print (.. w ": " (. counts w))))''',
        "class": r'''(local Player {})
(set Player.__index Player)

(fn Player.new [name score]
  (setmetatable {:name name :score score} Player))

(fn Player.describe [self]
  (string.format "%s: %d puan" self.name self.score))

(print (: (Player.new "Ada" 36) :describe))''',
        "file": r'''(with-open [f (io.open "nexus_demo.txt" "w")]
  (f:write "nexus\n"))

(with-open [f (io.open "nexus_demo.txt" "r")]
  (print (f:read "*l")))''',
        "error": r'''(let [(ok _) (pcall (fn [] (or (tonumber "abc") (error "gecersiz sayi"))))]
  (if ok
      (print "Hata yok")
      (print "Hata bulundu")))''',
        "gcd": r'''(fn euclid [a b]
  (if (= b 0) a (euclid b (% a b))))

(print (.. "gcd(48, 18) = " (euclid 48 18)))''',
        "binsearch": r'''(fn binary-search [data target]
  (var (low high) (values 1 (length data)))
  (var found nil)
  (while (and (not found) (<= low high))
    (let [mid (math.floor (/ (+ low high) 2))
          v (. data mid)]
      (if (= v target) (set found mid)
          (< v target) (set low (+ mid 1))
          (set high (- mid 1)))))
  found)

(print (.. "Bulundu: indeks " (binary-search [1 3 5 7 9 11] 7)))''',
        "palindrome": r'''(local word "kayak")
(if (= word (string.reverse word))
    (print (.. word " bir palindrom"))
    (print (.. word " bir palindrom degil")))''',
    },
    params=(
        "(for [i @A@ @B@]\n  (print i))",
        "(var total 0)\n(for [i @A@ @B@]\n  (set total (+ total i)))\n(print total)",
        "(for [i @A@ @B@]\n  (when @COND@\n    (print i)))",
        "(var total 0)\n(for [i @A@ @B@]\n  (when @COND@\n    (set total (+ total i))))\n(print total)",
        "(= 0 (% i @K@))", "(not= 0 (% i @K@))", "(and @X@ @Y@)"),
    syntax={
        "yorum": "; satır yorumu",
        "degisken": "(local name \"Ada\")\n(var count 0)\n(set count (+ count 1))",
        "fonksiyon": "(fn square [x]\n  (* x x))",
        "kosul": "(if (> x 0)\n    (print \"pozitif\")\n    (print \"pozitif degil\"))",
        "dongu_for": "(for [i 1 10]\n  (print i))",
        "dongu_while": "(while (> n 0)\n  (set n (- n 1)))",
        "liste": "(local items [1 2 3])\n(table.insert items 4)",
        "sozluk": "(local ages {:Ada 36})\n(tset ages :Can 20)",
        "hata": "(match (pcall risky)\n  (true v) v\n  (false err) (print err))",
        "import": "(local json (require :json))",
        "lambda": "(icollect [_ x (ipairs [1 2 3])] (* x 2))",
    },
    keywords="fn local var set let if when do each for while match lambda macro require icollect",
    builtins="print table.insert table.concat table.sort string.format string.reverse pairs ipairs "
             "tonumber tostring pcall setmetatable",
    signatures=("(fn ", "(local ", "(icollect [", "(print (.. "),
)

JANET = ek(
    "janet", "Janet", ("janet lang", "janet dili", "janet programlama"), ("janet",),
    year=2017, creator="Calvin Rose",
    paradigm="Lisp ailesinden fonksiyonel + emredici; fiberler, PEG ayrıştırıcılar",
    typing="dinamik, güçlü",
    execution="bayt koda derlenip küçük bir sanal makinede çalışır; C programlarına gömülebilir",
    memory="çöp toplayıcı",
    used_for="betikler, komut satırı araçları, gömülü dil, sistem otomasyonu",
    tooling="janet yorumlayıcısı/REPL, jpm (paket ve derleme), spork (standart ek kütüphane)",
    ext=".janet", version="Janet 1.3x",
    card=("Janet, Lisp sözdizimine sahip, tek bir C dosyasından derlenebilen küçük ve taşınabilir bir dildir. "
          "Değişmez ve değiştirilebilir veri yapıları (tuple/array, struct/table), fiberlerle eşzamanlılık ve "
          "düzenli ifadelerden güçlü PEG ayrıştırma ifadeleri sunar. C programlarına gömülebilir ya da tek "
          "başına betik dili olarak kullanılabilir; jpm ile bağımsız çalıştırılabilir dosyalar üretir."),
    pitfalls=("`[1 2 3]` değişmez tuple, `@[1 2 3]` değiştirilebilir dizidir; `array/push` yalnızca diziye uygulanır.",
              "Sayılar 64 bit ondalıktır (double); çok büyük tam sayılarda hassasiyet kaybolur.",
              "`print` argümanlarını aralarına boşluk koymadan yan yana yazar."),
    run_cmd="janet main.janet", toolchain="Janet (janet-lang.org)", comment="#",
    snippets={
        "hello": r'''(print "Merhaba, nexus!")''',
        "fibonacci": r'''(defn fibonacci [n]
  (var a 0)
  (var b 1)
  (def seq @[])
  (repeat n
    (array/push seq a)
    (def t (+ a b))
    (set a b)
    (set b t))
  seq)

(print (string/join (map string (fibonacci 10)) " "))''',
        "factorial": r'''(defn factorial [n]
  (if (<= n 1) 1 (* n (factorial (- n 1)))))

(print "10! = " (factorial 10))''',
        "primes": r'''(defn prime? [n]
  (and (>= n 2)
       (all |(not= 0 (% n $)) (range 2 (+ 1 (math/floor (math/sqrt n)))))))

(print (string/join (map string (filter prime? (range 2 31))) " "))''',
        "fizzbuzz": r'''(for i 1 16
  (print (cond
           (= 0 (% i 15)) "FizzBuzz"
           (= 0 (% i 3)) "Fizz"
           (= 0 (% i 5)) "Buzz"
           i)))''',
        "reverse": r'''(print (string/reverse "nexus"))''',
        "sort": r'''(print (string/join (map string (sort @[5 3 8 1 9 2])) " "))''',
        "wordcount": r'''(def counts @{})
(each w (string/split " " "elma armut elma kiraz armut elma")
  (put counts w (+ 1 (get counts w 0))))
(each w (sort (keys counts))
  (print w ": " (counts w)))''',
        "class": r'''(def Player
  @{:describe (fn [self] (string (self :name) ": " (self :score) " puan"))})

(def player (table/setproto @{:name "Ada" :score 36} Player))
(print (:describe player))''',
        "file": r'''(spit "nexus_demo.txt" "nexus\n")
(print (string/trim (slurp "nexus_demo.txt")))''',
        "error": r'''(try
  (do
    (def n (scan-number "abc"))
    (unless n (error "gecersiz sayi"))
    (print n))
  ([err] (print "Hata bulundu")))''',
        "gcd": r'''(defn euclid [a b]
  (if (= b 0) a (euclid b (% a b))))

(print "gcd(48, 18) = " (euclid 48 18))''',
        "binsearch": r'''(defn binary-search [data target]
  (var low 0)
  (var high (- (length data) 1))
  (var found -1)
  (while (and (< found 0) (<= low high))
    (def mid (math/floor (/ (+ low high) 2)))
    (def v (get data mid))
    (cond
      (= v target) (set found mid)
      (< v target) (set low (+ mid 1))
      (set high (- mid 1))))
  found)

(print "Bulundu: indeks " (binary-search [1 3 5 7 9 11] 7))''',
        "palindrome": r'''(def word "kayak")
(if (= word (string/reverse word))
  (print word " bir palindrom")
  (print word " bir palindrom degil"))''',
    },
    params=(
        "(for i @A@ @B1@\n  (print i))",
        "(print (sum (range @A@ @B1@)))",
        "(for i @A@ @B1@\n  (when @COND@\n    (print i)))",
        "(print (sum (filter (fn [i] @COND@) (range @A@ @B1@))))",
        "(= 0 (% i @K@))", "(not= 0 (% i @K@))", "(and @X@ @Y@)"),
    syntax={
        "yorum": "# satır yorumu",
        "degisken": "(def name \"Ada\")\n(var count 0)\n(set count (+ count 1))",
        "fonksiyon": "(defn square [x]\n  (* x x))",
        "kosul": "(if (> x 0)\n  (print \"pozitif\")\n  (print \"pozitif degil\"))",
        "dongu_for": "(for i 0 10\n  (print i))",
        "dongu_while": "(while (> n 0)\n  (-- n))",
        "liste": "(def items @[1 2 3])\n(array/push items 4)",
        "sozluk": "(def ages @{\"Ada\" 36})\n(put ages \"Can\" 20)",
        "hata": "(try\n  (risky)\n  ([err] (print \"hata: \" err)))",
        "import": "(import spork/json)",
        "lambda": "(map |(* $ 2) [1 2 3])",
    },
    keywords="def defn var set fn let if when cond each for while try do import loop",
    builtins="print string string/join string/split array/push map filter reduce keys sort get put slurp",
    signatures=("(defn ", "(string/join", "(array/push", "@[", "@{"),
)

HY = ek(
    "hy", "Hy", ("hylang", "hy lang", "hy dili"), ("hy",),
    year=2013, creator="Paul Tagliamonte",
    paradigm="Lisp sözdizimli, Python'a derlenen çok paradigmalı dil",
    typing="dinamik (Python'un tipleri)",
    execution="Python AST'sine derlenir; CPython üzerinde çalışır",
    memory="Python'un referans sayımı + çöp toplayıcısı",
    used_for="Python kütüphaneleriyle Lisp tarzı betikler, makrolarla DSL'ler",
    tooling="hy (pip install hy), hy2py (Python'a çevirme), Hy REPL",
    ext=".hy", version="Hy 1.0",
    card=("Hy, Python'un üzerine Lisp sözdizimi giydiren bir dildir: `.hy` dosyaları Python soyut sözdizimi "
          "ağacına derlenir, bu yüzden tüm Python kütüphaneleri doğrudan kullanılabilir ve Python kodu Hy "
          "modüllerini içe aktarabilir. Makrolar sayesinde dile yeni yapılar eklenebilir. Python'u bilen biri "
          "için Lisp'e yumuşak bir geçiş sunar."),
    pitfalls=("Metot çağrısı `(.metot nesne argüman)` biçimindedir: `(.join \" \" liste)`.",
              "`cond` 1.0'da düz çiftler alır: `(cond test1 sonuc1 test2 sonuc2 True varsayilan)`.",
              "Tire içeren adlar Python'da alt çizgiye çevrilir (`my-func` → `my_func`)."),
    run_cmd="hy main.hy", toolchain="Hy (pip install hy) + Python 3", comment=";",
    snippets={
        "hello": r'''(print "Merhaba, nexus!")''',
        "fibonacci": r'''(defn fibonacci [n]
  (setv a 0 b 1 seq [])
  (for [_ (range n)]
    (.append seq a)
    (setv [a b] [b (+ a b)]))
  seq)

(print (.join " " (map str (fibonacci 10))))''',
        "factorial": r'''(defn factorial [n]
  (if (<= n 1) 1 (* n (factorial (- n 1)))))

(print (+ "10! = " (str (factorial 10))))''',
        "primes": r'''(defn is-prime [n]
  (and (>= n 2)
       (all (gfor i (range 2 (+ (int (** n 0.5)) 1)) (% n i)))))

(print (.join " " (gfor n (range 2 31) :if (is-prime n) (str n))))''',
        "fizzbuzz": r'''(for [i (range 1 16)]
  (print (cond
           (= 0 (% i 15)) "FizzBuzz"
           (= 0 (% i 3)) "Fizz"
           (= 0 (% i 5)) "Buzz"
           True i)))''',
        "reverse": r'''(print (.join "" (reversed "nexus")))''',
        "sort": r'''(print (.join " " (map str (sorted [5 3 8 1 9 2]))))''',
        "wordcount": r'''(import collections [Counter])

(setv counts (Counter (.split "elma armut elma kiraz armut elma")))
(for [w (sorted counts)]
  (print (+ w ": " (str (get counts w)))))''',
        "class": r'''(defclass Player []
  (defn __init__ [self name score]
    (setv self.name name self.score score))
  (defn describe [self]
    (+ self.name ": " (str self.score) " puan")))

(print (.describe (Player "Ada" 36)))''',
        "file": r'''(with [f (open "nexus_demo.txt" "w")]
  (.write f "nexus\n"))

(with [f (open "nexus_demo.txt")]
  (print (.strip (.read f))))''',
        "error": r'''(try
  (print (int "abc"))
  (except [ValueError]
    (print "Hata bulundu")))''',
        "gcd": r'''(defn euclid [a b]
  (while b
    (setv [a b] [b (% a b)]))
  a)

(print (+ "gcd(48, 18) = " (str (euclid 48 18))))''',
        "binsearch": r'''(defn binary-search [data target]
  (setv low 0 high (- (len data) 1))
  (while (<= low high)
    (setv mid (// (+ low high) 2))
    (cond
      (= (get data mid) target) (return mid)
      (< (get data mid) target) (setv low (+ mid 1))
      True (setv high (- mid 1))))
  -1)

(print (+ "Bulundu: indeks " (str (binary-search [1 3 5 7 9 11] 7))))''',
        "palindrome": r'''(setv word "kayak")
(if (= word (.join "" (reversed word)))
  (print (+ word " bir palindrom"))
  (print (+ word " bir palindrom degil")))''',
    },
    params=(
        "(for [i (range @A@ @B1@)]\n  (print i))",
        "(print (sum (range @A@ @B1@)))",
        "(for [i (range @A@ @B1@)]\n  (when @COND@\n    (print i)))",
        "(print (sum (gfor i (range @A@ @B1@) :if @COND@ i)))",
        "(= 0 (% i @K@))", "(!= 0 (% i @K@))", "(and @X@ @Y@)"),
    syntax={
        "yorum": "; satır yorumu",
        "degisken": "(setv count 0 name \"Ada\")",
        "fonksiyon": "(defn square [x]\n  (* x x))",
        "kosul": "(if (> x 0)\n  (print \"pozitif\")\n  (print \"pozitif degil\"))",
        "dongu_for": "(for [i (range 10)]\n  (print i))",
        "dongu_while": "(while (> n 0)\n  (-= n 1))",
        "liste": "(setv items [1 2 3])\n(.append items 4)",
        "sozluk": "(setv ages {\"Ada\" 36})\n(setv (get ages \"Can\") 20)",
        "sinif": "(defclass Point []\n  (defn __init__ [self x y]\n    (setv self.x x self.y y)))",
        "hata": "(try\n  (risky)\n  (except [e Exception]\n    (print e)))",
        "import": "(import json os.path [join])",
        "lambda": "(list (map (fn [x] (* x 2)) [1 2 3]))",
    },
    keywords="defn defclass setv fn let if when cond for while try except import with gfor lfor",
    builtins="print str int len range sorted reversed map filter sum open get Counter",
    signatures=("(defn ", "(setv ", "(.join ", "(import ", "(gfor "),
)

LOGO = ek(
    "logo", "Logo", ("logo dili", "logo programlama", "ucblogo", "fmslogo", "kaplumbaga grafigi"), ("logo",),
    year=1967, creator="Wally Feurzeig, Seymour Papert ve Cynthia Solomon",
    paradigm="Lisp ailesinden eğitim dili; prosedürel, listeler ve kaplumbağa grafiği",
    typing="dinamik (kelimeler ve listeler)",
    execution="yorumlanır (UCBLogo, FMSLogo)",
    memory="çöp toplayıcı",
    used_for="çocuklara ve yeni başlayanlara programlama ve geometri öğretimi (kaplumbağa grafiği)",
    tooling="UCBLogo (Berkeley Logo), FMSLogo, MSWLogo; NetLogo ve Scratch Logo'dan esinlenmiştir",
    ext=".lg", version="UCBLogo 6",
    card=("Logo, Seymour Papert'in çocukların matematiği keşfederek öğrenmesi fikriyle 1967'de geliştirilen bir "
          "eğitim dilidir; ekrandaki 'kaplumbağaya' FORWARD ve RIGHT gibi komutlar vererek çizim yapmasıyla ünlüdür. "
          "Lisp kökenlidir: kelimeler ve listelerle çalışır, prosedürler `to ... end` ile tanımlanır. Scratch, "
          "NetLogo ve birçok eğitim aracı Logo'dan esinlenmiştir; Türkiye'de de bilişim derslerinde kullanılmıştır."),
    pitfalls=("Değişkenin değeri `:x`, adı `\"x` ile yazılır: `make \"x 5` sonra `print :x`.",
              "Parantez ve köşeli parantezler sözcük ayırıcıdır; özel karakterli metinleri `|...|` içine al.",
              "UCBLogo betik bitince etkileşimli kipe geçer; dosyanın sonuna `bye` koy."),
    run_cmd="ucblogo main.lg", toolchain="UCBLogo (Berkeley Logo)", comment=";", index_base=1,
    snippets={
        "hello": r'''print [Merhaba, nexus!]
bye''',
        "fibonacci": r'''to fibonacci :n
  localmake "a 0
  localmake "b 1
  localmake "seq []
  repeat :n [
    make "seq lput :a :seq
    localmake "t :a + :b
    make "a :b
    make "b :t
  ]
  output :seq
end

print fibonacci 10
bye''',
        "factorial": r'''to factorial :n
  if :n <= 1 [output 1]
  output :n * factorial :n - 1
end

(print [10! =] factorial 10)
bye''',
        "primes": r'''to prime? :n
  if :n < 2 [output "false]
  localmake "i 2
  while [:i * :i <= :n] [
    if (remainder :n :i) = 0 [output "false]
    make "i :i + 1
  ]
  output "true
end

make "primes []
for [n 2 30] [if prime? :n [make "primes lput :n :primes]]
print :primes
bye''',
        "fizzbuzz": r'''for [i 1 15] [
  ifelse (remainder :i 15) = 0 [print "FizzBuzz] [
    ifelse (remainder :i 3) = 0 [print "Fizz] [
      ifelse (remainder :i 5) = 0 [print "Buzz] [print :i]
    ]
  ]
]
bye''',
        "reverse": r'''print reverse "nexus
bye''',
        "sort": r'''to insert :x :sorted
  if emptyp :sorted [output (list :x)]
  if :x <= first :sorted [output fput :x :sorted]
  output fput first :sorted insert :x butfirst :sorted
end

to sortlist :items
  if emptyp :items [output []]
  output insert first :items sortlist butfirst :items
end

print sortlist [5 3 8 1 9 2]
bye''',
        "wordcount": r'''to insertword :x :sorted
  if emptyp :sorted [output (list :x)]
  if beforep :x first :sorted [output fput :x :sorted]
  output fput first :sorted insertword :x butfirst :sorted
end

make "seen []
foreach [elma armut elma kiraz armut elma] [
  ifelse memberp ? :seen [pprop "counts ? (gprop "counts ?) + 1] [pprop "counts ? 1  make "seen insertword ? :seen]
]
foreach :seen [(print word ? ": gprop "counts ?)]
bye''',
        "class": r'''; Logo'da sınıf yoktur: özellik listesi "nesne", prosedür "metot" olur.
to describe :player
  output (sentence (word gprop :player "name ":) gprop :player "score "puan)
end

pprop "ada "name "Ada
pprop "ada "score 36
print describe "ada
bye''',
        "file": r'''openwrite "nexus_demo.txt
setwrite "nexus_demo.txt
print "nexus
setwrite []
close "nexus_demo.txt
openread "nexus_demo.txt
setread "nexus_demo.txt
make "line readword
setread []
close "nexus_demo.txt
print :line
bye''',
        "error": r'''catch "error [print 1 + "abc]
if not emptyp error [print [Hata bulundu]]
bye''',
        "gcd": r'''to euclid :a :b
  if :b = 0 [output :a]
  output euclid :b remainder :a :b
end

(print "|gcd(48, 18) =| euclid 48 18)
bye''',
        "binsearch": r'''to search :data :target
  localmake "low 1
  localmake "high count :data
  while [:low <= :high] [
    localmake "mid int (:low + :high) / 2
    if (item :mid :data) = :target [output :mid]
    ifelse (item :mid :data) < :target [make "low :mid + 1] [make "high :mid - 1]
  ]
  output -1
end

(print [Bulundu: indeks] search {1 3 5 7 9 11} 7)
bye''',
        "palindrome": r'''make "word "kayak
ifelse equalp :word reverse :word [(print :word [bir palindrom])] [(print :word [bir palindrom degil])]
bye''',
    },
    params=(
        "for [i @A@ @B@] [print :i]\nbye",
        "make \"total 0\nfor [i @A@ @B@] [make \"total :total + :i]\nprint :total\nbye",
        "for [i @A@ @B@] [if @COND@ [print :i]]\nbye",
        "make \"total 0\nfor [i @A@ @B@] [if @COND@ [make \"total :total + :i]]\nprint :total\nbye",
        "(remainder :i @K@) = 0", "(remainder :i @K@) <> 0", "(and @X@ @Y@)"),
    syntax={
        "yorum": "; satır yorumu",
        "degisken": "make \"count 0\nmake \"count :count + 1",
        "fonksiyon": "to square :x\n  output :x * :x\nend",
        "kosul": "ifelse :x > 0 [print \"pozitif] [print [pozitif degil]]",
        "dongu_for": "for [i 1 10] [print :i]",
        "dongu_while": "while [:n > 0] [make \"n :n - 1]",
        "liste": "make \"items [1 2 3]\nmake \"items lput 4 :items",
        "sozluk": "pprop \"ages \"Ada 36\nprint gprop \"ages \"Ada",
        "giris": "make \"name readword",
    },
    keywords="to end make localmake output print repeat for while if ifelse foreach stop",
    builtins="forward back right left penup pendown first butfirst lput fput item count sentence word "
             "remainder",
    signatures=("to ", "\nend\n", "make \"", "forward ", "repeat "),
)

FACTOR = ek(
    "factor", "Factor", ("factor lang", "factor dili", "factorcode"), ("factor",),
    year=2003, creator="Slava Pestov",
    paradigm="yığın tabanlı birleşimsel (concatenative), fonksiyonel, nesne yönelimli",
    typing="dinamik, güçlü; yığın etkisi bildirimleri derlemede denetlenir",
    execution="derlenir (optimize eden yerel derleyici) + etkileşimli dinleyici (listener)",
    memory="kuşaksal çöp toplayıcı",
    used_for="dil araştırması, betikler, birleşimsel programlama öğrenimi",
    tooling="Factor ortamı (listener, yardım tarayıcısı), `factor main.factor` ile betik çalıştırma",
    ext=".factor", version="Factor 0.99",
    card=("Factor, Forth'tan esinlenen ama çöp toplayıcı, sınıflar ve zengin kütüphanelerle gelen modern bir "
          "yığın dilidir. Fonksiyonlar (kelimeler) değerleri yığından alır ve sonucu yığına bırakır; her kelime "
          "`( girdi -- çıktı )` biçiminde yığın etkisini bildirir. Alıntılar (quotation) `[ ... ]` ve "
          "birleştiriciler (`each`, `map`, `if`) ile fonksiyonel tarzda kod yazılır."),
    pitfalls=("Her kelimenin yığın etkisi `( a b -- c )` gövdeyle tutmalıdır; tutmazsa derleme hatası alırsın.",
              "Kullandığın her kelimenin sözlüğünü (vocabulary) `USING:` satırına eklemelisin.",
              "Sözcükler boşlukla ayrılır: `[ 1 + ]` doğru, `[1 +]` yanlıştır."),
    run_cmd="factor main.factor", toolchain="Factor (factorcode.org)", comment="!",
    snippets={
        "hello": r'''USING: io ;
IN: main

"Merhaba, nexus!" print''',
        "fibonacci": r'''USING: io kernel math math.parser sequences ;
IN: main

: fib ( n -- m )
    dup 2 < [ [ 1 - fib ] [ 2 - fib ] bi + ] unless ;

10 <iota> [ fib number>string ] map " " join print''',
        "factorial": r'''USING: io kernel math math.parser sequences ;
IN: main

: factorial ( n -- n! )
    dup 1 <= [ drop 1 ] [ dup 1 - factorial * ] if ;

"10! = " 10 factorial number>string append print''',
        "primes": r'''USING: io math.parser math.primes sequences ;
IN: main

30 primes-upto [ number>string ] map " " join print''',
        "fizzbuzz": r'''USING: combinators io kernel math math.parser sequences ;
IN: main

: fizz ( n -- str )
    {
        { [ dup 15 mod zero? ] [ drop "FizzBuzz" ] }
        { [ dup 3 mod zero? ] [ drop "Fizz" ] }
        { [ dup 5 mod zero? ] [ drop "Buzz" ] }
        [ number>string ]
    } cond ;

15 <iota> [ 1 + fizz print ] each''',
        "reverse": r'''USING: io sequences ;
IN: main

"nexus" reverse print''',
        "sort": r'''USING: io math.parser sequences sorting ;
IN: main

{ 5 3 8 1 9 2 } sort [ number>string ] map " " join print''',
        "wordcount": r'''USING: assocs io kernel math.parser math.statistics sequences sorting splitting ;
IN: main

"elma armut elma kiraz armut elma" " " split histogram
>alist sort-keys [ number>string ": " glue print ] assoc-each''',
        "class": r'''USING: accessors io kernel math.parser sequences ;
IN: main

TUPLE: player name score ;

: describe ( player -- str )
    [ name>> ": " append ] [ score>> number>string " puan" append ] bi append ;

"Ada" 36 player boa describe print''',
        "file": r'''USING: io io.encodings.utf8 io.files ;
IN: main

"nexus" "nexus_demo.txt" utf8 set-file-contents
"nexus_demo.txt" utf8 file-contents print''',
        "error": r'''USING: continuations io kernel math math.parser ;
IN: main

[ "abc" string>number 1 + drop ] [ drop "Hata bulundu" print ] recover''',
        "gcd": r'''USING: io kernel math math.parser sequences ;
IN: main

: euclid ( a b -- c )
    dup zero? [ drop ] [ [ mod ] keep swap euclid ] if ;

"gcd(48, 18) = " 48 18 euclid number>string append print''',
        "binsearch": r'''USING: binary-search io kernel math.order math.parser sequences ;
IN: main

! binary-search sözlüğünün search kelimesi ikili arama yapar.
"Bulundu: indeks " { 1 3 5 7 9 11 } [ 7 <=> ] search drop number>string append print''',
        "palindrome": r'''USING: io kernel sequences ;
IN: main

"kayak" dup dup reverse =
[ " bir palindrom" append ] [ " bir palindrom degil" append ] if print''',
    },
    params=(
        "USING: io kernel math math.parser sequences ;\nIN: main\n\n"
        "@B1@ @A@ - <iota> [ @A@ + number>string print ] each",
        "USING: io kernel math math.parser sequences ;\nIN: main\n\n"
        "@B1@ @A@ - <iota> [ @A@ + ] map sum number>string print",
        "USING: io kernel math math.parser sequences ;\nIN: main\n\n"
        "@B1@ @A@ - <iota> [ @A@ + dup @COND@ [ number>string print ] [ drop ] if ] each",
        "USING: io kernel math math.parser sequences ;\nIN: main\n\n"
        "@B1@ @A@ - <iota> [ @A@ + ] map [ @COND@ ] filter sum number>string print",
        "@K@ mod zero?", "@K@ mod zero? not", "dup @X@ swap @Y@ and"),
    syntax={
        "yorum": "! satır yorumu",
        "degisken": "SYMBOL: counter\n0 counter set",
        "sabit": "CONSTANT: max-size 100",
        "fonksiyon": ": square ( x -- y ) dup * ;",
        "kosul": "x 0 > [ \"pozitif\" print ] [ \"pozitif degil\" print ] if",
        "dongu_for": "10 <iota> [ number>string print ] each",
        "dongu_while": "[ dup 0 > ] [ 1 - ] while",
        "liste": "{ 1 2 3 } [ 2 * ] map",
        "sozluk": "H{ { \"Ada\" 36 } } \"Ada\" of",
        "sinif": "TUPLE: point x y ;",
        "hata": "[ risky ] [ drop \"hata\" print ] recover",
        "import": "USING: io kernel sequences ;",
        "lambda": "{ 1 2 3 } [ 2 * ] map",
    },
    keywords="USING: IN: TUPLE: SYMBOL: CONSTANT: if when unless each map filter reduce times dup drop swap",
    builtins="print number>string string>number append join reverse sort sum length nth bi keep",
    signatures=("USING: ", "IN: ", " ;\n", "[ dup ", "number>string"),
)

FORTH = ek(
    "forth", "Forth", ("forth", "gforth", "forth dili", "ans forth"),
    year=1970, creator="Charles H. Moore",
    paradigm="yığın tabanlı, birleşimsel, etkileşimli; kendini genişleten sözlük",
    typing="tipsiz (yığın hücreleri)",
    execution="yorumlanır/derlenir (iş parçacıklı kod) — çok küçük çekirdekler",
    memory="elle (sözlük alanı, ALLOT)",
    used_for="gömülü sistemler, önyükleyiciler (Open Firmware), uzay araçları, mikrodenetleyiciler",
    tooling="Gforth, SwiftForth, VFX Forth, Mecrisp (mikrodenetleyici), FlashForth",
    ext=".fs", version="Forth 2012 (Gforth)",
    card=("Forth, Charles Moore'un 1970'te geliştirdiği, birkaç kilobaytlık bir çekirdekle çalışabilen yığın tabanlı "
          "bir dildir. Kod, sözlüğe eklenen 'kelimelerden' oluşur; `: kare dup * ;` yeni bir kelime tanımlar ve "
          "dil kendini bu şekilde genişletir. Ters Lehçe gösterimi (5 3 +) kullanır. Gömülü sistemlerde, Open "
          "Firmware önyükleyicisinde ve uzay görevlerinde (Philae) kullanılmıştır."),
    pitfalls=("`.` sayıyı arkasına bir boşlukla basar; boşluksuz basmak için `0 .r` kullan.",
              "`.\"` yalnızca tanım (`: ... ;`) içinde güvenle kullanılır; doğrudan yazdırmak için `.( ...)` var.",
              "Yığın dengesini bozan kelime sessizce yanlış sonuç üretir; yığın etkisi yorumlarını `( a b -- c )` yaz."),
    run_cmd="gforth main.fs", toolchain="Gforth (GNU Forth)", comment="\\",
    snippets={
        "hello": r''': main ." Merhaba, nexus!" cr ;
main
bye''',
        "fibonacci": r''': fibonacci ( n -- )
  0 1 rot 0 ?do
    over .
    tuck +
  loop
  2drop ;

10 fibonacci cr
bye''',
        "factorial": r''': factorial ( n -- n! ) dup 1 > if dup 1- recurse * else drop 1 then ;

: main ." 10! = " 10 factorial 0 .r cr ;
main
bye''',
        "primes": r''': prime? ( n -- f )
  dup 2 < if drop false exit then
  dup 2 ?do
    dup i mod 0= if drop false unloop exit then
  loop
  drop true ;

: main 31 2 do i prime? if i . then loop cr ;
main
bye''',
        "fizzbuzz": r''': fizzbuzz
  16 1 do
    i 15 mod 0= if ." FizzBuzz" else
    i 3 mod 0= if ." Fizz" else
    i 5 mod 0= if ." Buzz" else
    i 0 .r then then then cr
  loop ;
fizzbuzz
bye''',
        "reverse": r''': reverse-type ( addr u -- )
  begin dup while 1- 2dup + c@ emit repeat 2drop ;

: main s" nexus" reverse-type cr ;
main
bye''',
        "sort": r'''create nums 5 , 3 , 8 , 1 , 9 , 2 ,
6 constant n

: nth ( i -- addr ) cells nums + ;

: sort-nums
  n 1 do
    n i - 0 do
      i nth @ i 1+ nth @ > if
        i nth @ i 1+ nth @ i nth ! i 1+ nth !
      then
    loop
  loop ;

: main sort-nums n 0 do i nth @ . loop cr ;
main
bye''',
        "class": r'''\ Forth'ta sınıf yoktur: yapı (structure) alanları + kelimeler kullanılır.
begin-structure player
  field: p-name-addr
  field: p-name-len
  field: p-score
end-structure

create ada player allot
s" Ada" ada p-name-len ! ada p-name-addr !
36 ada p-score !

: describe ( p -- )
  dup p-name-addr @ over p-name-len @ type ." : "
  p-score @ 0 .r ."  puan" cr ;

ada describe
bye''',
        "file": r'''create buf 64 allot
0 value fid

: main
  s" nexus_demo.txt" w/o create-file throw to fid
  s" nexus" fid write-line throw
  fid close-file throw
  s" nexus_demo.txt" r/o open-file throw to fid
  buf 64 fid read-line throw drop
  buf swap type cr
  fid close-file throw ;
main
bye''',
        "error": r''': parse-num ( addr u -- n ) s>number? 0= if -24 throw then drop ;

: main
  s" abc" ['] parse-num catch
  if 2drop ." Hata bulundu" else . then cr ;
main
bye''',
        "gcd": r''': euclid ( a b -- c ) begin dup while tuck mod repeat drop ;

: main ." gcd(48, 18) = " 48 18 euclid 0 .r cr ;
main
bye''',
        "binsearch": r'''create data 1 , 3 , 5 , 7 , 9 , 11 ,
variable low  variable high  variable mid

: search ( target -- index )
  0 low !  5 high !
  begin low @ high @ <= while
    low @ high @ + 2/ mid !
    mid @ cells data + @ over = if drop mid @ exit then
    mid @ cells data + @ over < if mid @ 1+ low ! else mid @ 1- high ! then
  repeat
  drop -1 ;

: main ." Bulundu: indeks " 7 search 0 .r cr ;
main
bye''',
        "palindrome": r''': palindrome? ( addr u -- f )
  true -rot
  dup 2/ 0 ?do
    over i + c@  2 pick 2 pick + i - 1- c@ <> if rot drop false -rot then
  loop 2drop ;

: main
  s" kayak" 2dup palindrome?
  if type ."  bir palindrom" else type ."  bir palindrom degil" then cr ;
main
bye''',
    },
    omits={"wordcount": "Forth'ta hazır sözlük/eşleme ya da dizge bölme yapısı yoktur; kelime tablosu elle "
                        "kurulmalıdır (uzun ve kırılgan bir örnek olur)."},
    params=(
        ": main @B1@ @A@ do i . cr loop ;\nmain\nbye",
        ": main 0 @B1@ @A@ do i + loop . cr ;\nmain\nbye",
        ": main @B1@ @A@ do @COND@ if i . cr then loop ;\nmain\nbye",
        ": main 0 @B1@ @A@ do @COND@ if i + then loop . cr ;\nmain\nbye",
        "i @K@ mod 0=", "i @K@ mod 0<>", "@X@ @Y@ and"),
    syntax={
        "yorum": "\\ satır yorumu\n( yığın etkisi ya da kısa yorum )",
        "degisken": "variable count\n0 count !\ncount @ 1+ count !",
        "sabit": "100 constant max-size",
        "fonksiyon": ": square ( n -- n*n ) dup * ;",
        "kosul": ": sign ( n -- ) 0> if .\" pozitif\" else .\" pozitif degil\" then ;",
        "dongu_for": ": count10 10 0 do i . loop ;",
        "dongu_while": ": down ( n -- ) begin dup while 1- repeat drop ;",
        "liste": "create items 1 , 2 , 3 ,\nitems 2 cells + @ .",
        "hata": "['] risky catch if .\" hata\" then",
        "metin": "s\" nexus\" type",
    },
    keywords=": ; if else then do loop ?do begin while repeat until variable constant create value",
    builtins="dup drop swap over rot . emit type cr @ ! cells allot mod",
    signatures=(": main", " ;\nmain", " ?do", "\nbye", " cr ;"),
)

PACKS = table(COMMONLISP, SCHEME, RACKET, EMACSLISP, FENNEL, JANET, HY, LOGO, FACTOR, FORTH)
