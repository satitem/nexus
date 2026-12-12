"""Clojure dil paketi — Clojure 1.10+ (JVM) üzerinde `clojure -M main.clj` ile çalışan örnekler."""

from __future__ import annotations

from ._schema import LangPack

PACK = LangPack(
    key="clojure",
    name="Clojure",
    aliases=("clojure", "clj"),
    weak_aliases=(),
    fence="clojure",
    year=2007,
    creator="Rich Hickey",
    paradigm="fonksiyonel, Lisp ailesi: homoikonik (kod = veri), makrolar, değişmez veri yapıları; Java ile doğrudan birlikte çalışma (interop)",
    typing="dinamik ve güçlü; isteğe bağlı tip ipuçları (`^String`) yansımayı (reflection) önlemek ve başarım için; clojure.spec ile çalışma anı doğrulama",
    execution="JVM üzerinde: her form yüklenirken (REPL'de de) anında JVM bayt koduna derlenir; isteğe bağlı AOT derleme; ClojureScript JavaScript'e derler",
    memory="otomatik: JVM çöp toplayıcısı; kalıcı (persistent) veri yapıları yapısal paylaşımla kopyalamayı azaltır",
    used_for="veri işleme hatları, web arka ucu, eşzamanlı sistemler, finans ve analitik, REPL güdümlü geliştirme; ClojureScript ile tarayıcı arayüzü",
    tooling="Clojure CLI + deps.edn (`clojure`/`clj`), Leiningen (project.clj), clojure.test (test), nREPL + CIDER/Calva (REPL), clj-kondo (lint), Babashka (hızlı betik)",
    ext=".clj",
    version="Clojure 1.10+",
    card=(
        "Clojure, Rich Hickey'nin 2007'de yayımladığı, JVM üzerinde çalışan modern bir Lisp lehçesidir: "
        "kod dilin kendi veri yapılarıyla (liste, vektör, eşleme) yazılır ve makrolarla genişletilebilir. "
        "Dinamik ama güçlü tiplidir; Java sınıflarını doğrudan çağırır, tip ipuçları çoğunlukla yansımayı "
        "(reflection) önlemek için eklenir. Temel koleksiyonları değişmez ve kalıcıdır (persistent): "
        "\"değiştirmek\" yapısal paylaşımla yeni bir sürüm üretir; diziler çoğunlukla tembeldir (lazy), "
        "bellek JVM çöp toplayıcısıyla yönetilir. Eşzamanlılık için atom, ref (yazılımsal işlemsel bellek, "
        "STM), agent ve future sunar; değişmez veri kilit ihtiyacını büyük ölçüde azaltır. Veri dönüştürme "
        "hatlarında, web arka uçlarında ve REPL güdümlü etkileşimli geliştirmede güçlüdür. Ekosistemi "
        "Clojars ile birlikte tüm Maven/Java kütüphanelerini kapsar; ClojureScript JavaScript'e derler, "
        "Babashka ise JVM başlatma süresini beklemeden betik çalıştırır."
    ),
    pitfalls=(
        "Tembel diziler yan etkiyi geciktirir: dosyadaki `(map println [1 2 3])` sonucu kullanılmadığı için hiçbir şey yazdırmaz; yan etki için `doseq` ya da `run!` kullan.",
        "`println` argümanlarını boşlukla ayırır ve koleksiyonları parantezleriyle basar: `(println [1 2 3])` çıktısı `[1 2 3]` olur; düz satır için `(clojure.string/join \" \" xs)` kullan.",
        "Koleksiyonlar değişmezdir: `(conj v 4)` ya da `(assoc m :k 1)` `v`/`m`'yi değiştirmez, yeni değer döndürür; sonucu bir bağlamaya al, değişen durum için `atom` + `swap!` kullan.",
        "`{}` eşlemeleri ve `frequencies` sonucu sıralı değildir (8 öğeyi aşınca ekleme sırası da kaybolur); alfabetik çıktı için `(into (sorted-map) m)` kullan.",
        "`(/ 7 2)` `3.5` değil `7/2` kesrini (Ratio) döndürür; tam sayı bölmesi için `(quot 7 2)`, ondalık sonuç için `(/ 7.0 2)` yaz.",
    ),
    filename="main.clj",
    run_cmd="clojure -M main.clj",
    toolchain="Clojure CLI (clojure.org) + Java JDK; alternatif: Babashka (bb)",
    comment=";",
    index_base=0,
    snippets={
        "hello": '(println "Merhaba, nexus!")',
        "fibonacci": '''(require '[clojure.string :as str])

;; Sonsuz ve tembel Fibonacci dizisinden ilk n sayıyı alır.
(defn fibonacci [n]
  (->> [0 1]
       (iterate (fn [[a b]] [b (+ a b)]))
       (map first)
       (take n)))

(println (str/join " " (fibonacci 10)))''',
        "factorial": '''(defn factorial [n]
  (reduce * (range 1 (inc n))))

(println (str "10! = " (factorial 10)))''',
        "primes": '''(require '[clojure.string :as str])

(defn prime? [n]
  (and (> n 1)
       (not-any? #(zero? (rem n %))
                 (take-while #(<= (* % %) n) (range 2 n)))))

(println (str/join " " (filter prime? (range 2 31))))''',
        "fizzbuzz": '''(defn fizzbuzz [i]
  (cond
    (zero? (mod i 15)) "FizzBuzz"
    (zero? (mod i 3)) "Fizz"
    (zero? (mod i 5)) "Buzz"
    :else i))

(doseq [i (range 1 16)]
  (println (fizzbuzz i)))''',
        "reverse": '''(require '[clojure.string :as str])

(def text "nexus")

(println (str/reverse text))''',
        "sort": '''(require '[clojure.string :as str])

(def numbers [5 3 8 1 9 2])

(println (str/join " " (sort numbers)))''',
        "wordcount": '''(require '[clojure.string :as str])

(def text "elma armut elma kiraz armut elma")

(let [counts (frequencies (str/split text #"\\s+"))]
  (doseq [[word n] (into (sorted-map) counts)]
    (println (str word ": " n))))''',
        "class": '''(defprotocol Describable
  (describe [this]))

(defrecord Player [name score]
  Describable
  (describe [_]
    (str name ": " score " puan")))

(let [player (->Player "Ada" 36)]
  (println (describe player)))''',
        "file": '''(require '[clojure.string :as str])

(spit "nexus_demo.txt" "nexus\\n")

(let [content (slurp "nexus_demo.txt")]
  (println (str/trim content)))''',
        "error": '''(try
  (let [number (Long/parseLong "abc")]
    (println number))
  (catch NumberFormatException _
    (println "Hata bulundu")))''',
        "gcd": '''(defn gcd [a b]
  (if (zero? b)
    a
    (recur b (rem a b))))

(println (str "gcd(48, 18) = " (gcd 48 18)))''',
        "binsearch": '''(defn binary-search [items target]
  (loop [low 0
         high (dec (count items))]
    (when (<= low high)
      (let [mid (quot (+ low high) 2)
            value (nth items mid)]
        (cond
          (= value target) mid
          (< value target) (recur (inc mid) high)
          :else (recur low (dec mid)))))))

(let [index (binary-search [1 3 5 7 9 11] 7)]
  (if index
    (println (str "Bulundu: indeks " index))
    (println "Bulunamadi")))''',
        "palindrome": '''(require '[clojure.string :as str])

(defn palindrome? [text]
  (= text (str/reverse text)))

(let [word "kayak"]
  (if (palindrome? word)
    (println (str word " bir palindrom"))
    (println (str word " palindrom degil"))))''',
    },
    notes={
        "wordcount": "`frequencies` sırasız bir eşleme döndürür; alfabetik çıktı için sonuç `sorted-map`'e aktarılır.",
        "class": "`defrecord` alanları değişmezdir ve `(:name player)` gibi anahtarla okunur; davranış `defprotocol` ile eklenir.",
        "file": "`spit` dosyayı yazar, `slurp` tamamını okur; büyük dosyalarda `clojure.java.io/reader` ile `line-seq` kullanılır.",
        "error": "Clojure 1.11+ ile gelen `parse-long` istisna fırlatmaz, geçersiz metinde `nil` döndürür.",
        "binsearch": "Hazır karşılığı da vardır: `(java.util.Collections/binarySearch [1 3 5 7 9 11] 7)` sonucu `3`'tür.",
    },
    range_print='''(doseq [i (range @A@ @B1@)]
  (println i))''',
    range_sum='''(println (reduce + (range @A@ @B1@)))''',
    loop_print='''(doseq [i (range @A@ @B1@)
        :when @COND@]
  (println i))''',
    loop_sum='''(println (reduce + (for [i (range @A@ @B1@)
                         :when @COND@]
                     i)))''',
    cond_mod="(zero? (mod i @K@))",
    cond_notmod="(not (zero? (mod i @K@)))",
    cond_and="(and @X@ @Y@)",
    syntax={
        "yorum": ''';; satırın tamamını kaplayan yorum
(inc 1) ; satır sonu yorumu
#_(println "bu form okunur ama yok sayilir")
(comment
  (println "REPL denemeleri: dosya yüklenince çalışmaz"))''',
        "degisken": '''(def language "Clojure")       ; isim alanı düzeyinde bağlama (var)
(let [age 36
      ratio 0.75]               ; yerel ve değişmez bağlamalar
  (println language age ratio))
(def counter (atom 0))          ; değişen durum için atom
(swap! counter inc)''',
        "sabit": '''(def ^:const max-size 100)   ; derlemede satır içine yerleştirilir
(def greeting "Merhaba")     ; tüm bağlamalar zaten değişmezdir''',
        "fonksiyon": '''(defn add
  "İki sayıyı toplar; tek argümanla çağrılırsa 0 ekler."
  ([a] (add a 0))
  ([a b] (+ a b)))''',
        "kosul": '''(if (pos? x) "pozitif" "pozitif degil")
(cond
  (> x 0) "pozitif"
  (= x 0) "sifir"
  :else "negatif")''',
        "dongu_for": '''(doseq [i (range 5)]
  (println i))

(dotimes [i 3] (println i))
(for [x (range 5)] (* x x))  ; döngü değil: tembel dizi üretir (0 1 4 9 16)''',
        "dongu_while": '''(loop [n 5]
  (when (pos? n)
    (println n)
    (recur (dec n))))

(while (pos? @counter) (swap! counter dec))  ; yan etkili sürüm''',
        "liste": '''(def items [1 2 3])        ; vektör (indeksli erişim)
(conj items 4)             ; => [1 2 3 4], items değişmez
(first items) (nth items 1) (count items)
(map #(* % %) items)       ; => (1 4 9)
'(1 2 3)                   ; bağlı liste''',
        "sozluk": '''(def ages {"Ada" 36})
(def more-ages (assoc ages "Linus" 54))   ; yeni eşleme döner
(get ages "Ada" 0)                         ; => 36
(doseq [[person age] more-ages]
  (println person age))''',
        "metin": '''(require '[clojure.string :as str])
(def lang "nexus")
(str "Merhaba, " lang "!")
(format "%s: %d puan" "Ada" 36)
(str/upper-case lang) (count lang) (str/replace lang "x" "ks")''',
        "sinif": '''(defprotocol Shape (area [this]))
(defrecord Rect [w h]
  Shape
  (area [_] (* w h)))
(area (->Rect 2 3))   ; => 6
(:w (->Rect 2 3))     ; => 2, alanlar anahtarla okunur''',
        "hata": '''(try
  (Long/parseLong text)
  (catch NumberFormatException e
    (println "Hata:" (.getMessage e)))
  (finally
    (println "bitti")))''',
        "import": '''(ns nexus.app
  (:require [clojure.string :as str]
            [clojure.set :refer [union]])
  (:import (java.time LocalDate)))

(require '[clojure.java.io :as io])   ; betik / REPL içinde''',
        "giris": '''(print "Adin: ")
(flush)                       ; print satır sonu eklemez, tamponu boşalt
(def user-name (read-line))''',
        "lambda": '''(def square (fn [x] (* x x)))
(square 4)                    ; => 16
(map #(* % 2) [1 2 3])        ; kısa yazım => (2 4 6)''',
    },
    extras={
        "http_get": '''(import '(java.net URI)
        '(java.net.http HttpClient HttpRequest HttpResponse$BodyHandlers))

;; Java 11+ HttpClient; en kısa yol: (slurp "https://example.com")
(let [client (HttpClient/newHttpClient)
      request (-> (HttpRequest/newBuilder (URI/create "https://example.com"))
                  (.GET)
                  (.build))
      response (.send client request (HttpResponse$BodyHandlers/ofString))]
  (println (.statusCode response) (count (.body response))))''',
        "json": ''';; Standart kütüphanede JSON yok; bağımlılık (deps.edn):
;; {:deps {org.clojure/data.json {:mvn/version "2.4.0"}}}
(require '[clojure.data.json :as json])

(def data {:name "nexus" :langs 35})

(def text (json/write-str data))
(println text)                                  ; {"name":"nexus","langs":35}

(def parsed (json/read-str text :key-fn keyword))
(println (:langs parsed))                       ; 35''',
        "async": ''';; future işi arka planda başlatır, @ (deref) sonucu bekler.
;; Kanallar ve go blokları için core.async kütüphanesi kullanılır.
(defn fetch [label delay-ms]
  (Thread/sleep (long delay-ms))
  (str label " bitti"))

(let [a (future (fetch "a" 200))
      b (future (fetch "b" 100))]
  (println @a)
  (println @b))

(shutdown-agents)   ; arka plan iş parçacıklarını kapat, JVM hemen çıksın''',
        "web_server": ''';; JDK'nın yerleşik HTTP sunucusu (com.sun.net.httpserver)
(import '(com.sun.net.httpserver HttpServer HttpHandler)
        '(java.net InetSocketAddress))

(def server (HttpServer/create (InetSocketAddress. "127.0.0.1" 8080) 0))

(.createContext server "/"
                (reify HttpHandler
                  (handle [_ exchange]
                    (let [body (.getBytes "Merhaba, nexus!" "UTF-8")]
                      (.add (.getResponseHeaders exchange) "Content-Type" "text/plain; charset=utf-8")
                      (.sendResponseHeaders exchange 200 (count body))
                      (with-open [out (.getResponseBody exchange)]
                        (.write out body))))))

(.start server)
(println "http://127.0.0.1:8080 dinleniyor")''',
        "db": ''';; Bağımlılıklar (deps.edn): com.github.seancorfield/next.jdbc ve org.xerial/sqlite-jdbc
(require '[next.jdbc :as jdbc]
         '[next.jdbc.result-set :as rs])

(def ds (jdbc/get-datasource {:dbtype "sqlite" :dbname "nexus.db"}))

(jdbc/execute! ds ["CREATE TABLE IF NOT EXISTS players (name TEXT, score INTEGER)"])
(jdbc/execute! ds ["INSERT INTO players VALUES (?, ?)" "Ada" 36])

(doseq [row (jdbc/execute! ds ["SELECT name, score FROM players"]
                           {:builder-fn rs/as-unqualified-maps})]
  (println (:name row) (:score row)))''',
        "cli_args": ''';; Çalıştır: clojure -M main.clj Ada 3
;; Bayraklı (--count gibi) argümanlar için org.clojure/tools.cli kullanılır.
(let [[user-name times] *command-line-args*
      n (if times (Long/parseLong times) 1)]
  (dotimes [_ n]
    (println (str "Merhaba, " (or user-name "dunya") "!"))))''',
        "regex": '''(def text "Ada 36, Linus 54")

(doseq [[_ person age] (re-seq #"([A-Za-z]+) ([0-9]+)" text)]
  (println person (Long/parseLong age)))

(println (re-find #"\\d+" text))                       ; ilk eşleşme: 36
(println (boolean (re-matches #"[a-z]+" "nexus")))    ; tam eşleşme: true''',
        "datetime": '''(import '(java.time LocalDateTime)
        '(java.time.format DateTimeFormatter))

(let [now (LocalDateTime/now)]
  (println (.format now (DateTimeFormatter/ofPattern "dd.MM.yyyy HH:mm")))
  (println (.toLocalDate (.plusDays now 7))))''',
        "random": '''(println (inc (rand-int 6)))                  ; 1-6 arası zar
(println (rand-nth ["tas" "kagit" "makas"]))
(println (shuffle [1 2 3 4 5]))
(println (rand))                              ; 0.0 <= x < 1.0''',
        "unit_test": '''(ns nexus.add-test
  (:require [clojure.test :refer [deftest is testing run-tests]]))

(defn add [a b]
  (+ a b))

(deftest add-test
  (testing "iki sayinin toplami"
    (is (= 5 (add 2 3)))
    (is (= 0 (add -1 1)))))

(run-tests)''',
        "input": '''(print "Adin: ")
(flush)
(let [user-name (read-line)]
  (println (str "Merhaba, " user-name "!")))''',
        "thread": '''(defn work [n]
  (* n n))

(println (pmap work (range 5)))      ; paralel map: (0 1 4 9 16)

(def counter (atom 0))
(let [workers (doall (repeatedly 4 #(future (dotimes [_ 1000] (swap! counter inc)))))]
  (run! deref workers))
(println @counter)                    ; 4000: atom güncellemeleri atomiktir

(shutdown-agents)''',
        "gui": '''(import '(javax.swing JFrame JLabel JButton SwingUtilities)
        '(java.awt FlowLayout)
        '(java.awt.event ActionListener))

(SwingUtilities/invokeLater
 (fn []
   (let [frame (JFrame. "nexus")
         button (JButton. "Kapat")]
     (.addActionListener button
                         (reify ActionListener
                           (actionPerformed [_ event]
                             (.dispose frame))))
     (doto frame
       (.setLayout (FlowLayout.))
       (.add (JLabel. "Merhaba, nexus!"))
       (.add button)
       (.pack)
       (.setDefaultCloseOperation JFrame/DISPOSE_ON_CLOSE)
       (.setVisible true)))))''',
        "game_loop": '''(defn update-state [state dt]
  (update state :x + (* (:speed state) dt)))

(loop [state {:x 0.0 :speed 40.0}
       last-time (System/nanoTime)
       frame 0]
  (when (< frame 60)
    (let [now (System/nanoTime)
          dt (/ (- now last-time) 1e9)
          next-state (update-state state dt)]           ; güncelle
      (println (format "x = %.2f" (:x next-state)))   ; çiz
      (Thread/sleep 16)                                ; ~60 kare/sn
      (recur next-state now (inc frame)))))''',
        "3d": '''(require '[clojure.string :as str])

;; Bir küpün OBJ dosyasını yazar (Blender ve benzeri araçlarla açılır).
(def vertices (for [x [0 1] y [0 1] z [0 1]] [x y z]))
(def faces [[1 2 4 3] [5 7 8 6] [1 5 6 2] [3 4 8 7] [1 3 7 5] [2 6 8 4]])

(def obj-lines
  (concat (for [v vertices] (str "v " (str/join " " v)))
          (for [f faces] (str "f " (str/join " " f)))))

(spit "cube.obj" (str (str/join "\\n" obj-lines) "\\n"))
(println "cube.obj kaydedildi")''',
    },
    keywords=(
        "def", "if", "do", "let", "quote", "var", "fn", "loop", "recur", "throw", "try", "catch",
        "finally", "new", "set!", "monitor-enter", "monitor-exit", "letfn", "case", "deftype",
        "reify", "nil", "true", "false", "defn", "defmacro", "ns", "when", "cond", "defrecord",
        "defprotocol", "doseq", "dotimes",
    ),
    builtins=(
        "println", "print", "prn", "str", "format", "map", "filter", "reduce", "remove", "first",
        "rest", "next", "cons", "conj", "assoc", "dissoc", "get", "count", "range", "take", "drop",
        "iterate", "repeat", "concat", "apply", "partial", "comp", "identity", "frequencies", "sort",
        "reverse", "into", "keys", "vals", "merge", "vector", "vec", "list", "set", "atom", "deref",
        "future", "promise", "agent", "ref", "dosync", "slurp", "spit", "inc", "dec", "mod", "rem",
        "quot", "max", "min", "for", "seq", "nth", "update", "partition", "mapcat", "interleave",
        "shuffle", "keyword", "symbol", "name", "require", "import", "clojure", "join", "split",
        "trim", "Long", "Math", "String", "Thread", "Exception",
    ),
    signatures=(
        "(defn ", "(ns ", "(println ", "(let [", "(def ", "(doseq [", "(fn [", "(:require [",
        "(defrecord ", "clojure.string", "#(", "(str ",
    ),
)
