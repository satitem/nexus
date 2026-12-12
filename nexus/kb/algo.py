"""nexus/kb/algo.py — veri yapıları ve algoritmalar bilgi kartları.

Her kart: (konu_kimliği, başlık, anahtarlar, gövde). Anahtarlar textutil.fold() biçimindedir.
Saf veri: hiçbir nexus modülünü import etmez.
"""

from __future__ import annotations

from typing import List, Tuple

Card = Tuple[str, str, Tuple[str, ...], str]


def _md(*lines: str) -> str:
    """Satırları Markdown gövdesine birleştirir."""
    return "\n".join(lines)


CARDS: List[Card] = [
    # ------------------------------------------------------------ temel veri yapıları
    ("dizi", "Dizi (array)",
     ("dizi veri yapisi", "array", "arrays", "programlamada dizi", "dinamik dizi",
      "dynamic array", "statik dizi", "dizi indeksi"),
     _md(
         "**Dizi (array)**, aynı türden öğeleri bellekte **bitişik** (yan yana) tutan en temel "
         "veri yapısıdır. i. öğenin adresi `başlangıç + i × öğe_boyutu` ile hesaplandığı için "
         "indeksle erişim **O(1)**'dir.",
         "",
         "- Okuma/yazma `a[i]`: O(1)",
         "- Sırasız dizide arama: O(n); sıralıysa ikili arama ile O(log n)",
         "- Ortaya ekleme/silme: O(n), çünkü sonraki öğeler kaydırılır",
         "- **Dinamik dizi** (Python `list`, Java `ArrayList`, C++ `std::vector`): dolunca daha "
         "büyük bir alan ayırıp öğeleri oraya kopyalar; kapasite sabit bir çarpanla büyüdüğü "
         "için sona ekleme **amortize O(1)**'dir",
         "",
         "Ne zaman: indeksle sık erişim ve sırayla gezinme gerektiğinde; bitişik bellek "
         "işlemci önbelleği (cache) dostudur. Sık sık ortadan ekleme/silme yapılıyorsa başka "
         "bir yapı düşün.",
         "",
         "Tuzak: çoğu dilde indeks 0'dan başlar, n öğeli dizinin son indeksi `n - 1`'dir "
         "(off-by-one). C'de sınır denetimi yoktur; dizinin dışına yazmak tanımsız davranıştır.",
     )),

    ("bagli liste", "Bağlı liste (linked list)",
     ("bagli liste", "linked list", "bagli listeler", "bagli listeyi", "tek yonlu bagli liste",
      "cift yonlu bagli liste", "doubly linked list", "singly linked list"),
     _md(
         "**Bağlı liste**, her düğümün veriyi ve bir sonraki düğümün adresini (işaretçi/"
         "referans) tuttuğu doğrusal yapıdır; öğeler bellekte dağınık durabilir. **Çift yönlü** "
         "listede her düğüm bir öncekini de gösterir.",
         "",
         "- Başa ekleme/silme: O(1)",
         "- Elindeki bir düğümün arkasına ekleme: O(1); çift yönlü listede düğümü silme de O(1)",
         "- i. öğeye erişim ve arama: O(n), çünkü baştan yürümek gerekir",
         "- Her düğümde ek işaretçi belleği; dağınık yerleşim önbellek dostu değildir",
         "",
         "Ne zaman: sık ekleme/silme yapılan kuyruklar, deque, LRU önbellek (hash tablosu + "
         "çift yönlü liste). Yalnızca indeksle erişim gerekiyorsa dizi pratikte daha hızlıdır.",
         "",
         "```python",
         "class Node:",
         "    def __init__(self, value, next=None):",
         "        self.value = value",
         "        self.next = next",
         "",
         "head = Node(1, Node(2, Node(3)))   # 1 -> 2 -> 3",
         "```",
         "Tuzak: silerken `next` bağlantısını kaybetmek ve boş liste (`None`) durumunu "
         "denetlemeyi unutmak.",
     )),

    ("yigin", "Yığın (stack)",
     ("stack", "yigin veri yapisi", "stack veri yapisi", "yigin yapisi", "stack yapisi",
      "lifo", "last in first out"),
     _md(
         "**Yığın (stack)**, **LIFO** (son giren ilk çıkar) ilkesiyle çalışan yapıdır: öğe "
         "yalnızca tepeye eklenir (`push`) ve tepeden alınır (`pop`); `peek` tepedeki öğeye "
         "bakar.",
         "",
         "- push, pop, peek: O(1) (dinamik diziyle push amortize O(1))",
         "- Dizi ya da bağlı listeyle kolayca kurulur",
         "",
         "Kullanım: fonksiyon çağrı yığını, geri al (undo), parantez eşleştirme, ifade "
         "değerlendirme (postfix), özyinelemesiz DFS, geri izleme (backtracking).",
         "",
         "```python",
         "stack = []",
         "stack.append(1)     # push",
         "stack.append(2)",
         "top = stack.pop()   # 2 (LIFO)",
         "```",
         "Tuzak: boş yığından `pop` hata verir (Python'da `IndexError`); önce boş olup "
         "olmadığını denetle. Programın çağrı yığını (stack bellek) da LIFO çalışır, ama bu "
         "kart veri yapısını anlatır.",
     )),

    ("kuyruk", "Kuyruk (queue)",
     ("kuyruk veri yapisi", "queue", "kuyruk yapisi", "fifo", "first in first out",
      "dairesel kuyruk", "circular queue", "deque"),
     _md(
         "**Kuyruk (queue)**, **FIFO** (ilk giren ilk çıkar) ilkesiyle çalışır: öğe arkaya "
         "eklenir (`enqueue`), önden alınır (`dequeue`).",
         "",
         "- enqueue/dequeue: O(1) — bağlı liste, dairesel dizi (ring buffer) veya deque ile",
         "- Düz dizinin başından silmek O(n)'dir; Python'da `list.pop(0)` yerine "
         "`collections.deque` kullan",
         "",
         "Kullanım: BFS, görev ve yazdırma kuyrukları, üretici-tüketici düzeni, olay işleme, "
         "ağ tamponları.",
         "",
         "```python",
         "from collections import deque",
         "q = deque()",
         "q.append(\"a\")         # enqueue",
         "q.append(\"b\")",
         "first = q.popleft()   # \"a\" (FIFO)",
         "```",
         "Çeşitleri: **deque** (iki uçtan ekleme/çıkarma), **öncelik kuyruğu** (en öncelikli "
         "önce çıkar, heap ile yapılır), **dairesel kuyruk** (sabit boyutlu dizide baş ve son "
         "indeksleri modüler ilerler).",
     )),

    ("hash tablosu", "Hash tablosu (hash table)",
     ("hash tablosu", "hash table", "hash map", "hashmap", "karma tablosu", "hash tablolari",
      "hash tablo", "dictionary veri yapisi"),
     _md(
         "**Hash tablosu**, anahtar-değer çiftlerini tutar; bir **hash fonksiyonu** anahtarı "
         "bir kova (bucket) indeksine çevirir: `indeks = hash(anahtar) mod kapasite`.",
         "",
         "- Ekleme, arama, silme: ortalama **O(1)**, en kötü **O(n)** (her şey aynı kovaya "
         "düşerse)",
         "- **Çakışma (collision)** çözümü: zincirleme (her kovada liste) ya da açık adresleme "
         "(doğrusal/karesel yoklama)",
         "- **Yük faktörü** (öğe/kova) eşiği aşınca tablo büyütülür ve öğeler yeniden "
         "dağıtılır (rehash); bu adım O(n) sürer ama ekleme amortize O(1) kalır",
         "",
         "Örnekler: Python `dict`/`set`, Java `HashMap`, C++ `unordered_map`, C# `Dictionary`.",
         "",
         "Tuzaklar: anahtarın hash'i tablodayken değişmemeli (değişmez anahtar kullan); eşit "
         "nesneler aynı hash'i vermeli (Java'da `equals` ve `hashCode` birlikte). Sıralı "
         "gezinme gerekiyorsa ağaç tabanlı yapı (`TreeMap`, `std::map`) seç. Python `dict` "
         "3.7'den beri ekleme sırasını korur; bu, hash tablolarının genel bir özelliği değildir.",
     )),

    ("ikili agac", "İkili ağaç (binary tree)",
     ("ikili agac", "ikili agaci", "binary tree", "agac veri yapisi", "tree veri yapisi",
      "agac gezinme", "tree traversal", "inorder traversal"),
     _md(
         "**İkili ağaç**, her düğümün en fazla iki çocuğu (sol ve sağ) olduğu hiyerarşik "
         "yapıdır. En üstteki düğüm **kök**, çocuğu olmayanlar **yaprak**tır; **yükseklik**, "
         "kökten en uzak yaprağa giden yoldaki kenar sayısıdır.",
         "",
         "Gezinme yöntemleri (her biri O(n)):",
         "- **Preorder**: kök → sol → sağ",
         "- **Inorder**: sol → kök → sağ (ikili arama ağacında sıralı çıktı verir)",
         "- **Postorder**: sol → sağ → kök",
         "- **Seviye sırası** (level order): BFS ile katman katman",
         "",
         "**Tam (complete)** ağaçta son seviye hariç her seviye doludur ve son seviye soldan "
         "dolar (heap böyledir); **dolu (full)** ağaçta her düğümün 0 ya da 2 çocuğu vardır. "
         "Yüksekliği h "
         "olan ikili ağaçta en fazla 2^(h+1) − 1 düğüm bulunur.",
         "",
         "```python",
         "def inorder(node):",
         "    if node is None:",
         "        return []",
         "    return inorder(node.left) + [node.value] + inorder(node.right)",
         "```",
         "Tuzak: çok derin (dengesiz) ağaçta özyinelemeli gezinme yığın taşmasına yol açabilir.",
     )),

    ("ikili arama agaci", "İkili arama ağacı (BST)",
     ("ikili arama agaci", "binary search tree", "bst", "ikili arama agaclari",
      "ikili arama agacini", "arama agaci"),
     _md(
         "**İkili arama ağacı (BST)**, her düğümde sol alt ağaçtaki tüm anahtarların düğümden "
         "küçük, sağ alt ağaçtakilerin büyük olduğu ikili ağaçtır. Inorder gezinme anahtarları "
         "sıralı verir.",
         "",
         "- Arama, ekleme, silme: O(h); dengeli ağaçta h ≈ log n, yani **O(log n)**",
         "- En kötü durum **O(n)**: sıralı veri sırayla eklenirse ağaç bir zincire (bağlı "
         "listeye) dönüşür",
         "- Silmenin 3 durumu: yaprak → doğrudan sil; tek çocuk → çocuğu yerine bağla; iki "
         "çocuk → inorder ardılı (sağ alt ağacın en küçüğü) ile değiştir",
         "",
         "Çözüm: kendini dengeleyen ağaçlar (**AVL**, **kırmızı-siyah**). Java `TreeMap` "
         "kırmızı-siyah ağaçtır; C++ `std::map` da yaygın gerçeklemelerde öyledir.",
         "",
         "Ne zaman: sıralı gezinme, en küçük/en büyük, aralık sorguları (`a <= x <= b`) ve "
         "'bir sonraki büyük öğe' gerektiğinde. Yalnızca eşitlik araması yapıyorsan hash "
         "tablosu ortalamada daha hızlıdır.",
     )),

    ("heap", "Heap ve öncelik kuyruğu",
     ("heap", "heap veri yapisi", "oncelik kuyrugu", "priority queue", "binary heap",
      "min heap", "max heap", "ikili yigin"),
     _md(
         "**Heap**, her düğümün çocuklarından küçük-eşit (**min-heap**) ya da büyük-eşit "
         "(**max-heap**) olduğu tam (complete) ikili ağaçtır; kökte hep en küçük (ya da en büyük) "
         "öğe durur. Genelde dizide tutulur: `i` düğümünün çocukları `2i+1` ve `2i+2`, "
         "ebeveyni `(i-1)//2`.",
         "",
         "- En küçüğe bakma: O(1)",
         "- Ekleme (yukarı kaydırma) ve kökü çıkarma (aşağı kaydırma): **O(log n)**",
         "- Diziden heap kurma (heapify): **O(n)**",
         "- Rastgele öğe arama: O(n) — heap bir arama yapısı değildir",
         "",
         "**Öncelik kuyruğu**, en öncelikli öğeyi önce veren soyut yapıdır ve çoğunlukla heap "
         "ile gerçeklenir: Dijkstra, `A*`, zamanlayıcılar, en büyük k öğe.",
         "",
         "```python",
         "import heapq",
         "h = [5, 1, 4]",
         "heapq.heapify(h)         # O(n)",
         "heapq.heappush(h, 2)",
         "print(heapq.heappop(h))  # 1",
         "```",
         "Not: Python `heapq` yalnızca min-heap sunar; max-heap için değerleri negatif sakla. "
         "Bellekteki 'heap' bölgesiyle (dinamik bellek) adı dışında ilgisi yoktur.",
     )),

    ("graf", "Graf (graph)",
     ("graf", "graph", "graf teorisi", "graph theory", "komsuluk listesi", "komsuluk matrisi",
      "adjacency list", "adjacency matrix"),
     _md(
         "**Graf**, düğümlerden (vertex, V) ve onları bağlayan kenarlardan (edge, E) oluşur. "
         "Kenarlar **yönlü** ya da **yönsüz**, **ağırlıklı** ya da ağırlıksız olabilir. Ağaç, "
         "döngü içermeyen bağlı yönsüz graftır.",
         "",
         "Gösterim:",
         "- **Komşuluk listesi**: her düğümün komşu listesi; bellek O(V + E); seyrek graflar "
         "için idealdir",
         "- **Komşuluk matrisi**: V×V tablo; bellek O(V²); iki düğüm arasında kenar sorgusu "
         "O(1); yoğun graflara uygundur",
         "",
         "Temel algoritmalar: gezinme (BFS, DFS), en kısa yol (ağırlıksızda BFS, negatif "
         "olmayan ağırlıkta Dijkstra, negatif ağırlıkta Bellman-Ford), minimum yayılan ağaç "
         "(Kruskal, Prim), topolojik sıralama (DAG), bağlı bileşenler.",
         "",
         "```python",
         "graph = {\"A\": [\"B\", \"C\"], \"B\": [\"D\"], \"C\": [\"D\"], \"D\": []}",
         "```",
         "Kullanım: yol bulma, sosyal ağlar, bağımlılık çözümleme, ağ yönlendirme. Tuzak: "
         "döngülü grafta ziyaret edilen düğümleri işaretlemezsen sonsuz döngüye girersin.",
     )),

    ("trie", "Trie (önek ağacı)",
     ("trie", "onek agaci", "prefix tree", "prefix agaci", "trie veri yapisi", "digital tree"),
     _md(
         "**Trie (önek ağacı)**, dizgeleri karakter karakter saklayan ağaçtır: kökten bir "
         "düğüme giden yol bir öneki temsil eder, kelimenin bittiği düğüm 'kelime sonu' olarak "
         "işaretlenir.",
         "",
         "- Ekleme ve arama: **O(L)** (L = kelime uzunluğu), sözlükteki kelime sayısından "
         "bağımsız",
         "- 'Bu önekle başlayan kelimeler' sorgusu çok hızlıdır: öneki yürü, sonra alt ağacı gez",
         "- Bellek fazla olabilir (her düğümde çocuk tablosu); sıkıştırılmış trie (radix tree) "
         "bunu azaltır",
         "",
         "Kullanım: otomatik tamamlama, yazım denetimi, IP yönlendirmede en uzun önek "
         "eşleşmesi, kelime oyunları.",
         "",
         "```python",
         "root = {}",
         "def insert(word):",
         "    node = root",
         "    for ch in word:",
         "        node = node.setdefault(ch, {})",
         "    node[\"$\"] = True   # kelime sonu",
         "```",
         "Tuzak: kelime sonu işaretini unutursan 'araba' eklenince 'ara' da sözlükte varmış "
         "gibi görünür.",
     )),

    # ------------------------------------------------------------ sıralama
    ("kabarcik siralama", "Kabarcık sıralaması (bubble sort)",
     ("kabarcik siralama", "kabarcik siralamasi", "bubble sort", "baloncuk siralama",
      "baloncuk siralamasi", "bubble sort algoritmasi"),
     _md(
         "**Kabarcık sıralaması**, komşu iki öğeyi karşılaştırır ve yanlış sıradaysa yer "
         "değiştirir; her turda kalan en büyük öğe sona 'kabarcık gibi' yükselir.",
         "",
         "- Zaman: ortalama ve en kötü **O(n²)**; en iyi **O(n)** (sıralı dizi + 'hiç takas "
         "olmadıysa dur' iyileştirmesiyle)",
         "- Bellek O(1) (yerinde) ve **kararlı** (eşit öğelerin sırası korunur)",
         "",
         "```python",
         "def bubble_sort(a):",
         "    for i in range(len(a) - 1):",
         "        swapped = False",
         "        for j in range(len(a) - 1 - i):",
         "            if a[j] > a[j + 1]:",
         "                a[j], a[j + 1] = a[j + 1], a[j]",
         "                swapped = True",
         "        if not swapped: break",
         "```",
         "Ne zaman: öğretim amaçlı ya da çok küçük, neredeyse sıralı diziler. Gerçek işte "
         "dilin hazır sıralamasını kullan (Python `sorted`, Timsort tabanlı, O(n log n)).",
         "",
         "Tuzak: iç döngü sınırını `len(a) - 1 - i` yerine `len(a)` yazmak `a[j + 1]` ile "
         "dizinin dışına taşar.",
     )),

    ("eklemeli siralama", "Eklemeli sıralama (insertion sort)",
     ("eklemeli siralama", "eklemeli siralamasi", "insertion sort", "araya eklemeli siralama",
      "ekleme siralamasi", "insertion sort algoritmasi"),
     _md(
         "**Eklemeli sıralama**, diziyi soldan sağa gezer ve her öğeyi solundaki zaten sıralı "
         "kısımda doğru yere, büyükleri birer sağa kaydırarak yerleştirir — elde iskambil "
         "kâğıdı dizmek gibi.",
         "",
         "- Zaman: ortalama ve en kötü **O(n²)**, en iyi **O(n)** (sıralı girdi)",
         "- Bellek O(1), **kararlı** ve **çevrimiçi** (veri geldikçe sıralayabilir)",
         "- Süre, ters sıralı çift (inversion) sayısıyla orantılıdır: O(n + inversiyon); "
         "neredeyse sıralı veride çok hızlıdır",
         "",
         "```python",
         "def insertion_sort(a):",
         "    for i in range(1, len(a)):",
         "        key, j = a[i], i - 1",
         "        while j >= 0 and a[j] > key:",
         "            a[j + 1] = a[j]",
         "            j -= 1",
         "        a[j + 1] = key",
         "```",
         "Ne zaman: küçük diziler (birkaç düzine öğe) ve neredeyse sıralı veri. Bu yüzden "
         "Timsort ve introsort gibi hibrit algoritmalar küçük parçalarda eklemeli sıralamaya "
         "geçer. Tuzak: `a[j] > key` yerine `>=` yazmak kararlılığı bozar.",
     )),

    ("secmeli siralama", "Seçmeli sıralama (selection sort)",
     ("secmeli siralama", "secmeli siralamasi", "selection sort", "secme siralamasi",
      "secerek siralama", "selection sort algoritmasi"),
     _md(
         "**Seçmeli sıralama**, her adımda sıralanmamış kısmın en küçük öğesini bulur ve o "
         "kısmın başındaki öğeyle yer değiştirir.",
         "",
         "- Zaman: her durumda **O(n²)** karşılaştırma; sıralı girdide bile hızlanmaz",
         "- Takas sayısı en fazla **n − 1**: yazmanın pahalı olduğu ortamlarda avantajdır",
         "- Bellek O(1); klasik dizi gerçeklemesi **kararlı değildir**",
         "",
         "```python",
         "def selection_sort(a):",
         "    for i in range(len(a) - 1):",
         "        m = min(range(i, len(a)), key=a.__getitem__)   # en küçüğün indeksi",
         "        a[i], a[m] = a[m], a[i]",
         "```",
         "Kararsızlık örneği: `[3a, 3b, 1]` → ilk adımda 3a ile 1 yer değiştirir: "
         "`[1, 3b, 3a]` — iki 3'ün sırası bozuldu.",
         "",
         "Ne zaman: öğretim amaçlı; pratikte eklemeli sıralama genelde daha hızlıdır.",
     )),

    ("birlestirmeli siralama", "Birleştirmeli sıralama (merge sort)",
     ("birlestirmeli siralama", "birlestirmeli siralamasi", "merge sort", "mergesort",
      "birlestirme siralamasi", "merge sort algoritmasi"),
     _md(
         "**Birleştirmeli sıralama**, böl ve yönet yaklaşımıdır: diziyi ikiye böl, iki yarıyı "
         "özyinelemeli sırala, sonra iki sıralı yarıyı tek geçişte birleştir (merge).",
         "",
         "Örnek: `[5, 2, 4, 1]` → `[5, 2]` `[4, 1]` → `[2, 5]` `[1, 4]` → `[1, 2, 4, 5]`",
         "",
         "- Zaman: en iyi, ortalama ve en kötü **O(n log n)** — garanti; bağıntı "
         "T(n) = 2T(n/2) + O(n)",
         "- Bellek: dizilerde **O(n)** ek alan",
         "- **Kararlıdır**; bağlı listelerde ek dizi gerektirmeden iyi çalışır; belleğe "
         "sığmayan verinin dış sıralamasında (external sort) temel yöntemdir",
         "",
         "Ne zaman: kararlılık ve garanti süre gerektiğinde. Python'un ve Java'nın nesne "
         "sıralamasında kullanılan Timsort, birleştirmeli ve eklemeli sıralamanın hibrididir.",
         "",
         "Tuzak: birleştirmede eşitlikte soldaki öğeyi önce almazsan (`<=` yerine `<`) "
         "kararlılık bozulur.",
     )),

    ("hizli siralama", "Hızlı sıralama (quicksort)",
     ("hizli siralama", "hizli siralamasi", "quicksort", "quick sort", "quicksort algoritmasi",
      "pivot secimi"),
     _md(
         "**Hızlı sıralama** (Tony Hoare; 1959'da geliştirildi, 1961'de yayımlandı) bir "
         "**pivot** seçer, diziyi pivottan "
         "küçükler ve büyükler olarak bölümler (partition), sonra iki parçayı özyinelemeli "
         "sıralar.",
         "",
         "- Zaman: ortalama **O(n log n)**, en kötü **O(n²)** (pivot hep en küçük/en büyük "
         "çıkarsa; ör. sıralı dizide hep ilk öğeyi seçmek)",
         "- Bellek: yerinde; özyineleme yığını ortalama O(log n) — küçük parçada özyineleme, "
         "büyüğünde döngü kullanılırsa en kötü durumda da O(log n)",
         "- **Kararlı değildir**, ama önbellek dostu olduğu için pratikte çok hızlıdır",
         "",
         "Önlemler: rastgele pivot ya da 'üçün ortancası'; çok tekrarlı veride üç yollu "
         "bölümleme. C++ `std::sort` genelde **introsort** kullanır: derinlik sınırı aşılınca "
         "heap sort'a, küçük parçalarda eklemeli sıralamaya geçer.",
         "",
         "```python",
         "def quicksort(a):",
         "    if len(a) <= 1:",
         "        return a",
         "    p = a[len(a) // 2]",
         "    return (quicksort([x for x in a if x < p]) + [x for x in a if x == p]",
         "            + quicksort([x for x in a if x > p]))",
         "```",
         "Bu kısa sürüm anlaşılırdır ama O(n) ek bellek kullanır; gerçek uygulamalar yerinde "
         "bölümler.",
     )),

    ("heap sort", "Heap sort (yığın sıralaması)",
     ("heap sort", "heapsort", "yigin siralamasi", "yigin siralama", "heap siralamasi",
      "heap sort algoritmasi"),
     _md(
         "**Heap sort**, diziyi önce yerinde bir **max-heap**'e çevirir (O(n)); sonra kökteki "
         "en büyük öğeyi heap'in son öğesiyle takas eder, heap'i bir küçültür ve kökü aşağı "
         "kaydırarak (sift-down) düzeltir. Bu n − 1 kez tekrarlanır.",
         "",
         "- Zaman: en iyi, ortalama ve en kötü **O(n log n)** — garanti",
         "- Bellek: **O(1)** ek alan (yerinde)",
         "- **Kararlı değildir**; dağınık bellek erişimi yüzünden pratikte genelde quicksort'tan "
         "yavaştır",
         "",
         "Ne zaman: en kötü durum garantisi ve sabit bellek birlikte gerektiğinde (gömülü "
         "sistemler); introsort'ta quicksort'un yedeği olarak.",
         "",
         "```python",
         "import heapq",
         "def heap_sort(items):",
         "    h = list(items)",
         "    heapq.heapify(h)                  # min-heap, O(n)",
         "    return [heapq.heappop(h) for _ in range(len(h))]",
         "```",
         "Bu kısa sürüm ek liste kullanır; klasik heap sort aynı dizi içinde çalışır. İpucu: "
         "yalnızca en küçük k öğe gerekiyorsa tümünü sıralama — heapify + k kez pop "
         "O(n + k log n) sürer.",
     )),

    ("sayarak siralama", "Sayarak sıralama, radix ve kova sıralaması",
     ("sayarak siralama", "counting sort", "radix sort", "radix siralama", "taban siralamasi",
      "bucket sort", "kova siralamasi"),
     _md(
         "Karşılaştırmaya dayalı sıralamalar en kötü durumda **Ω(n log n)**'den hızlı olamaz. "
         "Anahtarlar küçük aralıklı tam sayılarsa bu sınır aşılabilir:",
         "",
         "- **Sayarak sıralama (counting sort)**: her değerin kaç kez geçtiğini say, önek "
         "toplamlarıyla konumları bul, öğeleri yerleştir. Zaman ve bellek **O(n + k)** "
         "(k = değer aralığı); kararlı yazılabilir. k çok büyükse verimsizdir.",
         "- **Radix sort**: sayıları basamak basamak (genelde en düşük basamaktan, LSD) "
         "kararlı bir sıralamayla dizer; d basamak ve b tabanı için **O(d·(n + b))**.",
         "- **Kova sıralaması (bucket sort)**: [0, 1) aralığına düzgün dağılmış değerleri "
         "kovalara dağıtıp her kovayı sıralar; ortalama O(n), kötü dağılımda O(n²).",
         "",
         "```python",
         "def counting_sort(a, k):          # 0 <= x < k",
         "    count = [0] * k",
         "    for x in a:",
         "        count[x] += 1",
         "    return [v for v in range(k) for _ in range(count[v])]",
         "```",
         "Bu kısa sürüm yalnızca tam sayıları sıralar; nesneleri anahtara göre kararlı "
         "sıralamak için önek toplamı yöntemi gerekir. Tuzak: radix sort'ta basamak "
         "sıralaması **kararlı** değilse sonuç yanlış çıkar.",
     )),

    ("siralama algoritmalari", "Sıralama algoritmaları karşılaştırması",
     ("siralama algoritmalari", "siralama algoritmasi", "sorting algorithms",
      "sorting algorithm", "kararli siralama", "stable sort", "siralama algoritmalarini"),
     _md(
         "Sık kullanılan sıralama algoritmalarının zaman ve bellek özeti (n öğe sayısı, k değer "
         "aralığı):",
         "",
         "| Algoritma | En iyi | Ortalama | En kötü | Ek bellek | Kararlı |",
         "|---|---|---|---|---|---|",
         "| Kabarcık | O(n) | O(n²) | O(n²) | O(1) | Evet |",
         "| Eklemeli | O(n) | O(n²) | O(n²) | O(1) | Evet |",
         "| Seçmeli | O(n²) | O(n²) | O(n²) | O(1) | Hayır |",
         "| Merge sort | O(n log n) | O(n log n) | O(n log n) | O(n) | Evet |",
         "| Quicksort | O(n log n) | O(n log n) | O(n²) | O(log n) | Hayır |",
         "| Heap sort | O(n log n) | O(n log n) | O(n log n) | O(1) | Hayır |",
         "| Timsort | O(n) | O(n log n) | O(n log n) | O(n) | Evet |",
         "| Sayarak | O(n + k) | O(n + k) | O(n + k) | O(n + k) | Evet |",
         "",
         "**Kararlı** sıralama, eşit anahtarlı öğelerin ilk sırasını korur; önce ada sonra "
         "yaşa göre sıralamak gibi çok aşamalı sıralamalarda önemlidir.",
         "",
         "Seçim: genel amaçlı iş için dilin hazır sıralaması (Python `sorted`, Java "
         "`Arrays.sort`, C++ `std::sort`); kararlılık gerekiyorsa merge sort/Timsort "
         "(`std::stable_sort`); sabit bellek + garanti için heap sort; küçük aralıklı tam "
         "sayılar için sayarak sıralama.",
     )),

    # ------------------------------------------------------------ arama
    ("dogrusal arama", "Doğrusal arama (linear search)",
     ("dogrusal arama", "linear search", "lineer arama", "sirali arama", "sequential search",
      "dogrusal aramasi"),
     _md(
         "**Doğrusal arama**, öğeleri baştan sona tek tek hedefle karşılaştırır; bulunca "
         "indeksi döndürür, sona gelirse 'yok' der.",
         "",
         "- Zaman: en iyi O(1) (ilk öğe), ortalama ve en kötü **O(n)**",
         "- Bellek O(1); verinin **sıralı olması gerekmez**, bağlı listede de çalışır",
         "",
         "```python",
         "def linear_search(a, target):",
         "    for i, x in enumerate(a):",
         "        if x == target:",
         "            return i",
         "    return -1",
         "```",
         "Ne zaman: küçük ya da sırasız koleksiyon, tek seferlik arama. Aynı veride çok sayıda "
         "arama yapılacaksa önce sırala + ikili arama (O(log n)) ya da hash tablosu/küme "
         "(ortalama O(1)) kullan.",
         "",
         "Python'da listede `in` ve `list.index()` doğrusal arama yapar; `set` ve `dict` "
         "üzerinde `in` ise hash tabanlıdır.",
     )),

    ("ikili arama", "İkili arama (binary search)",
     ("ikili arama", "binary search", "ikili arama algoritmasi", "binary search algoritmasi",
      "ikili aramayi", "yariya bolme aramasi", "bisection"),
     _md(
         "**İkili arama**, **sıralı** bir dizide hedefi ortadaki öğeyle karşılaştırır; hedef "
         "küçükse sol yarıda, büyükse sağ yarıda devam eder. Her adımda aralık yarıya iner.",
         "",
         "- Zaman **O(log n)**: 1 milyon öğede en fazla 20 adım; bellek O(1)",
         "- Ön koşul: veri sıralı olmalı ve indeksle O(1) erişim olmalı (bağlı listede verimsiz)",
         "",
         "```python",
         "def binary_search(a, target):",
         "    lo, hi = 0, len(a) - 1",
         "    while lo <= hi:",
         "        mid = (lo + hi) // 2",
         "        if a[mid] == target: return mid",
         "        if a[mid] < target: lo = mid + 1",
         "        else: hi = mid - 1",
         "    return -1",
         "```",
         "Tuzaklar: `lo <= hi` yerine `<` yazmak ya da `mid ± 1`'i unutmak (atlanan öğe veya "
         "sonsuz döngü); C/Java'da `(lo + hi) / 2` taşabilir, `lo + (hi - lo) / 2` yaz. Hazır "
         "araçlar: Python `bisect`, C++ `std::lower_bound`, Java `Arrays.binarySearch`.",
     )),

    ("dizge arama", "Dizge arama algoritmaları (KMP, Rabin-Karp)",
     ("dizge arama", "string matching", "kmp", "kmp algoritmasi", "knuth morris pratt",
      "rabin karp", "boyer moore", "metin arama algoritmasi"),
     _md(
         "**Dizge arama**, n uzunluklu bir metinde m uzunluklu bir deseni bulmaktır. Saf "
         "yöntem her konumda deseni baştan karşılaştırır: en kötü **O(n·m)**.",
         "",
         "- **KMP (Knuth-Morris-Pratt, 1977)**: desen için 'en uzun uygun önek = sonek' "
         "tablosunu (önek fonksiyonu) O(m)'de hazırlar; uyuşmazlıkta metinde geri gitmez. "
         "Toplam **O(n + m)** garanti.",
         "- **Rabin-Karp**: m uzunluklu pencerenin **kayan hash**'ini O(1)'de günceller, hash "
         "eşitse karakter karakter doğrular. Ortalama O(n + m), en kötü O(n·m); çoklu desende "
         "kullanışlıdır.",
         "- **Boyer-Moore**: sağdan sola karşılaştırır, kötü karakter/iyi sonek kurallarıyla "
         "ileri atlar; pratikte çok hızlıdır, grep gibi araçlar türevlerini kullanır.",
         "- **Aho-Corasick**: çok sayıda deseni trie + başarısızlık bağlantılarıyla tek geçişte "
         "arar.",
         "",
         "Önek fonksiyonu örneği: `\"ababaca\"` → `[0, 0, 1, 2, 3, 0, 1]`.",
         "",
         "Pratikte dilin hazır araması (`str.find`, `in`, `indexOf`) çoğu iş için yeterli ve "
         "optimize edilmiştir; elle yazmadan önce onu dene.",
     )),

    # ------------------------------------------------------------ graf algoritmaları
    ("bfs", "Genişlik öncelikli arama (BFS)",
     ("bfs", "genislik oncelikli arama", "breadth first search", "genislik oncelikli",
      "enine arama", "bfs algoritmasi"),
     _md(
         "**BFS (genişlik öncelikli arama)**, başlangıç düğümünden başlar; önce tüm "
         "komşuları, sonra onların komşularını ziyaret eder — katman katman ilerler. Bir "
         "**kuyruk** (FIFO) ve 'ziyaret edildi' kaydı kullanır.",
         "",
         "- Zaman **O(V + E)** (komşuluk listesiyle), bellek O(V)",
         "- **Ağırlıksız** grafta başlangıçtan her düğüme **en kısa yolu** (en az kenar) bulur",
         "- Kullanım: labirentte en kısa yol, sosyal ağda 'kaç adım uzakta', ağacın seviye "
         "sırası, iki parçalı (bipartite) graf denetimi",
         "",
         "```python",
         "from collections import deque",
         "dist, queue = {start: 0}, deque([start])",
         "while queue:",
         "    u = queue.popleft()",
         "    for v in graph[u]:",
         "        if v not in dist:              # kuyruğa eklerken işaretle",
         "            dist[v] = dist[u] + 1",
         "            queue.append(v)",
         "```",
         "Tuzak: düğümü kuyruktan çıkarırken değil **eklerken** işaretle; yoksa aynı düğüm "
         "kuyruğa defalarca girer. Python'da `list.pop(0)` O(n)'dir, `deque` kullan.",
     )),

    ("dfs", "Derinlik öncelikli arama (DFS)",
     ("dfs", "derinlik oncelikli arama", "depth first search", "derinlik oncelikli",
      "derinlemesine arama", "dfs algoritmasi"),
     _md(
         "**DFS (derinlik öncelikli arama)**, bir daldan gidebildiği kadar derine iner, "
         "çıkmaza gelince geri dönüp sıradaki dala geçer. Özyinelemeyle ya da açık bir "
         "**yığın** (stack) ile yazılır.",
         "",
         "- Zaman **O(V + E)**, bellek O(V) (ziyaret kümesi + yığın derinliği)",
         "- **En kısa yolu garanti etmez** (ağırlıksız grafta bunun için BFS)",
         "- Kullanım: bağlı bileşenler, döngü tespiti, topolojik sıralama, labirent üretimi, "
         "köprü/eklem noktası bulma, geri izleme problemleri",
         "",
         "```python",
         "def dfs(graph, u, seen=None):",
         "    if seen is None:",
         "        seen = set()",
         "    seen.add(u)",
         "    for v in graph[u]:",
         "        if v not in seen:",
         "            dfs(graph, v, seen)",
         "    return seen",
         "```",
         "Tuzaklar: varsayılan argümana `seen=set()` yazmak (küme çağrılar arasında "
         "paylaşılır); çok derin graflarda özyineleme sınırına takılmak (Python'da varsayılan "
         "1000) — o zaman açık yığınla yinelemeli yaz.",
     )),

    ("dijkstra", "Dijkstra algoritması",
     ("dijkstra", "dijkstra algoritmasi", "en kisa yol algoritmasi", "en kisa yol problemi",
      "shortest path", "en kisa yolu bulma"),
     _md(
         "**Dijkstra algoritması** (Edsger W. Dijkstra; 1956'da tasarlandı, 1959'da "
         "yayımlandı), **negatif olmayan** ağırlıklı bir grafta tek kaynaktan tüm düğümlere en "
         "kısa yolları bulur.",
         "",
         "Nasıl çalışır: kaynağın uzaklığı 0, diğerlerininki ∞. Öncelik kuyruğundan uzaklığı "
         "en küçük düğüm `u` alınır ve uzaklığı kesinleşir; her komşu `v` için "
         "`d[u] + w < d[v]` ise `d[v]` güncellenir (gevşetme, relaxation).",
         "",
         "- İkili heap ile **O((V + E) log V)**; dizi ile O(V²) (yoğun graflara uygun); "
         "Fibonacci heap ile O(E + V log V)",
         "- Yolu geri çıkarmak için her düğümün önceki düğümünü sakla",
         "",
         "Kullanım: harita rotalama, ağ yönlendirme (OSPF), oyunlarda yol bulma.",
         "",
         "Tuzaklar: **negatif ağırlıklı** kenar varsa yanlış sonuç verebilir → Bellman-Ford "
         "kullan. Heap'te aynı düğümün güncelliğini yitirmiş eski kayıtları kalabilir; "
         "çıkarılan kayıtta `d > dist[u]` ise atla. Tek hedef ve iyi bir sezgisel tahmin varsa "
         "`A*` daha az düğüm gezer.",
     )),

    ("bellman ford", "Bellman-Ford ve Floyd-Warshall",
     ("bellman ford", "bellman ford algoritmasi", "floyd warshall", "floyd warshall algoritmasi",
      "negatif dongu", "negative cycle", "negatif agirlikli en kisa yol"),
     _md(
         "**Bellman-Ford**, negatif ağırlıklı kenarlar olsa da tek kaynaktan en kısa yolları "
         "bulur. Tüm kenarları **V − 1** tur gevşetir (`d[u] + w < d[v]` ise güncelle). V − 1 "
         "turdan sonra hâlâ gevşetilebilen bir kenar varsa, kaynaktan ulaşılabilen bir "
         "**negatif döngü** vardır ve en kısa yol tanımsızdır.",
         "",
         "- Zaman **O(V·E)**, bellek O(V); Dijkstra'dan yavaş ama daha genel",
         "- Kullanım: negatif maliyetli graflar, döviz arbitrajı tespiti (logaritmik "
         "ağırlıklarla negatif döngü arama), mesafe vektörü yönlendirme (RIP)",
         "",
         "**Floyd-Warshall**, **tüm düğüm çiftleri** arasındaki en kısa yolları dinamik "
         "programlamayla bulur: `d[i][j] = min(d[i][j], d[i][k] + d[k][j])`, k en dış "
         "döngüdedir. Zaman **O(V³)**, bellek O(V²); negatif kenara izin verir, negatif döngü "
         "`d[i][i] < 0` olarak görünür. Küçük ve yoğun graflar için uygundur.",
         "",
         "Tuzak: Floyd-Warshall'da k döngüsünü içe almak algoritmayı bozar; Dijkstra'yı "
         "negatif kenarlı grafta kullanmak sessizce yanlış sonuç verebilir.",
     )),

    ("a yildiz", "A yıldız arama algoritması (A-star)",
     ("a yildiz", "a yildiz algoritmasi", "a star algoritmasi", "a star arama", "astar",
      "a star search", "pathfinding", "yol bulma algoritmasi"),
     _md(
         "`A*` (A yıldız; Hart, Nilsson ve Raphael, 1968), başlangıçtan tek bir hedefe en kısa "
         "yolu arayan, Dijkstra'yı bir **sezgisel** (heuristic) tahminle yönlendiren "
         "algoritmadır. Her düğüm için `f(n) = g(n) + h(n)` hesaplanır: `g` başlangıçtan n'ye "
         "bilinen maliyet, `h` n'den hedefe tahmini maliyet. Öncelik kuyruğundan hep `f`'si "
         "en küçük düğüm açılır.",
         "",
         "- `h` **kabul edilebilir** ise (gerçek maliyeti asla aşmıyorsa) bulunan yol en "
         "kısadır; **tutarlı** ise her düğüm en fazla bir kez açılır",
         "- `h = 0` → Dijkstra'ya dönüşür; `h` ne kadar isabetliyse o kadar az düğüm gezilir",
         "- Izgarada tipik sezgiseller: 4 yönlü harekette **Manhattan** `|dx| + |dy|`, 8 yönlüde "
         "Chebyshev/oktil, serbest harekette Öklid uzaklığı",
         "",
         "Kullanım: oyunlarda yol bulma, robotik, harita rotalama, 8 taş bulmacası (8-puzzle).",
         "",
         "Tuzak: gerçek maliyeti aşan bir `h` daha hızlı ama en kısa olmayan yol verebilir; "
         "büyük haritalarda açık listedeki düğümler yüzünden bellek kullanımı yükselir.",
     )),

    ("minimum yayilan agac", "Minimum yayılan ağaç (Kruskal, Prim)",
     ("minimum yayilan agac", "minimum spanning tree", "mst", "kruskal", "kruskal algoritmasi",
      "prim algoritmasi", "en kucuk yayilan agac"),
     _md(
         "**Minimum yayılan ağaç (MST)**, bağlı, yönsüz, ağırlıklı bir grafın tüm düğümlerini "
         "döngüsüz bağlayan ve toplam kenar ağırlığı en küçük olan alt ağaçtır; V düğüm için "
         "tam **V − 1** kenar içerir. Tüm ağırlıklar farklıysa MST tektir.",
         "",
         "- **Kruskal**: kenarları ağırlığa göre sırala, döngü oluşturmayanları sırayla ekle "
         "(döngü denetimi **union-find** ile). **O(E log E)**",
         "- **Prim**: bir düğümden başla, ağaca bağlanan en hafif kenarı öncelik kuyruğuyla "
         "seçerek büyüt. İkili heap ile **O(E log V)**; yoğun grafta dizi ile O(V²)",
         "",
         "İkisi de açgözlüdür ve **kesit özelliği** sayesinde doğrudur: bir kesiti geçen en "
         "hafif kenar bir MST'de mutlaka bulunur.",
         "",
         "Kullanım: kablo/boru/ağ döşeme maliyetini en aza indirme, kümeleme, metrik gezgin "
         "satıcı problemi için 2-yaklaşım.",
         "",
         "Tuzak: MST iki düğüm arasındaki **en kısa yolu vermez** — o iş Dijkstra'nındır. Graf "
         "bağlı değilse sonuç bir minimum yayılan orman olur.",
     )),

    ("union find", "Union-Find (ayrık kümeler)",
     ("union find", "disjoint set", "disjoint set union", "dsu", "ayrik kume", "ayrik kumeler",
      "birlesim bul"),
     _md(
         "**Union-Find (ayrık küme birleşimi, DSU)**, öğeleri ayrık kümelerde tutar ve iki "
         "işlemi çok hızlı yapar: `find(x)` x'in kümesinin temsilcisini (kökünü) bulur, "
         "`union(a, b)` iki kümeyi birleştirir.",
         "",
         "**Yol sıkıştırma** (find sırasında düğümleri köke yaklaştırma) ve **rütbe/boyuta göre "
         "birleştirme** (küçük ağacı büyüğün altına bağlama) birlikte kullanılınca işlem başına "
         "amortize süre **O(α(n))** olur; α ters Ackermann fonksiyonudur ve pratikte 4'ü "
         "aşmaz, yani neredeyse sabittir.",
         "",
         "```python",
         "parent = list(range(n))",
         "def find(x):",
         "    while parent[x] != x:",
         "        parent[x] = parent[parent[x]]   # yol yarılama",
         "        x = parent[x]",
         "    return x",
         "def union(a, b):",
         "    parent[find(a)] = find(b)",
         "```",
         "Kullanım: Kruskal'da döngü denetimi, bağlı bileşen sayma, ağ bağlantısı, görüntüde "
         "bölge etiketleme.",
         "",
         "Tuzak: kümeleri birleştirir ama **ayıramaz**. Yukarıdaki kısa `union` rütbe "
         "kullanmaz; büyük veride rütbe/boyut ekle.",
     )),

    ("topolojik siralama", "Topolojik sıralama",
     ("topolojik siralama", "topolojik siralamasi", "topological sort", "topological sorting",
      "topolojik sira", "kahn algoritmasi"),
     _md(
         "**Topolojik sıralama**, yönlü döngüsüz bir grafın (**DAG**) düğümlerini her `u → v` "
         "kenarı için `u` önce gelecek şekilde dizer. Grafta döngü varsa topolojik sıra "
         "**yoktur**; çoğu zaman birden fazla geçerli sıra vardır.",
         "",
         "İki yöntem, ikisi de **O(V + E)**:",
         "- **Kahn algoritması**: giriş derecesi 0 olan düğümleri kuyruğa koy; birini çıkar, "
         "sıraya ekle, kenarlarını sil, derecesi 0'a düşenleri kuyruğa ekle. Sonunda tüm "
         "düğümler sıralanmadıysa grafta döngü vardır.",
         "- **DFS ile**: düğümleri DFS bitiş (postorder) sırasıyla topla, listeyi ters çevir.",
         "",
         "Kullanım: derleme ve görev bağımlılıkları (make, paket yöneticileri), ders "
         "önkoşulları, hesap tablosunda hücre hesaplama sırası.",
         "",
         "```python",
         "from graphlib import TopologicalSorter   # Python 3.9+",
         "ts = TopologicalSorter({\"app\": {\"lib\"}, \"lib\": {\"core\"}})",
         "print(list(ts.static_order()))           # ['core', 'lib', 'app']",
         "```",
         "Tuzak: döngüyü sessizce yok saymak; `graphlib` döngüde `CycleError` fırlatır.",
     )),

    # ------------------------------------------------------------ teknikler
    ("ozyineleme", "Özyineleme (recursion)",
     ("ozyineleme", "recursion", "rekursiyon", "ozyinelemeli fonksiyon", "recursive",
      "recursive fonksiyon", "rekursif", "ozyinelemeyi"),
     _md(
         "**Özyineleme**, bir fonksiyonun problemi kendisinin daha küçük bir kopyasına "
         "indirgeyip **kendini çağırmasıdır**. Her özyinelemeli çözümde iki parça olmalıdır:",
         "1. **Taban durum** (base case): özyinelemeyi durduran en küçük durum",
         "2. **Özyinelemeli adım**: problemi tabana yaklaştıran çağrı",
         "",
         "```python",
         "def factorial(n):",
         "    if n <= 1:          # taban durum",
         "        return 1",
         "    return n * factorial(n - 1)",
         "```",
         "Her çağrı **çağrı yığınında** (call stack) bir çerçeve kaplar; bellek O(derinlik)'tir. "
         "Taban durum yoksa ya da ulaşılamıyorsa yığın taşar: Python'da `RecursionError` "
         "(varsayılan sınır 1000), Java'da `StackOverflowError`.",
         "",
         "Ne zaman: ağaç/graf gezinme, böl ve yönet (merge sort, quicksort), geri izleme, "
         "doğası özyinelemeli tanımlar.",
         "",
         "Tuzaklar: saf özyinelemeli Fibonacci aynı alt problemleri tekrar tekrar çözdüğü için "
         "**üstel** zamanlıdır (yaklaşık 1,618ⁿ) → memoization ile O(n). Python kuyruk çağrısı "
         "optimizasyonu (TCO) yapmaz; çok derin özyinelemeyi döngüye çevir.",
     )),

    ("dinamik programlama", "Dinamik programlama",
     ("dinamik programlama", "dynamic programming", "dinamik programlamayi",
      "dinamik programlama ornegi", "dp problemi", "dp algoritmasi"),
     _md(
         "**Dinamik programlama (DP)**, problemi **örtüşen alt problemlere** böler, her alt "
         "problemi **bir kez** çözüp sonucu saklar. İki koşul gerekir: örtüşen alt problemler "
         "ve **optimal alt yapı** (en iyi çözüm, alt problemlerin en iyi çözümlerinden "
         "kurulur). Terim 1950'lerde Richard Bellman'dan gelir.",
         "",
         "- **Yukarıdan aşağı (memoization)**: özyinelemeli çözüm + sonuç önbelleği",
         "- **Aşağıdan yukarı (tabulation)**: küçük durumlardan başlayıp tabloyu doldurma",
         "",
         "Adımlar: 1) durumu tanımla (`dp[i]` neyi ifade ediyor), 2) geçiş bağıntısını yaz, "
         "3) taban durumları belirle, 4) hesaplama sırasını seç, 5) cevabı tablodan oku.",
         "",
         "Klasikler: 0/1 sırt çantası (O(n·W)), en uzun ortak alt dizi (LCS, O(n·m)), "
         "düzenleme uzaklığı (Levenshtein), bozuk para problemi, en uzun artan alt dizi.",
         "",
         "```python",
         "def fib(n):",
         "    a, b = 0, 1          # yalnızca son iki durum tutulur",
         "    for _ in range(n):",
         "        a, b = b, a + b",
         "    return a",
         "```",
         "Tuzak: eksik durum tanımı yanlış sonuç verir; tablo çok büyükse bellek taşar — çoğu "
         "zaman yalnızca önceki satırı tutmak yeter.",
     )),

    ("memoization", "Memoization (sonuçları önbelleğe alma)",
     ("memoization", "memoizasyon", "memoize", "memoisation", "memo tablosu",
      "memoizasyon teknigi"),
     _md(
         "**Memoization**, saf (yan etkisiz) bir fonksiyonun sonuçlarını argümanlarına göre "
         "bir tabloda saklar; aynı argümanla yeniden çağrılınca hesaplamak yerine kayıtlı "
         "sonucu döndürür. Dinamik programlamanın **yukarıdan aşağı** yazımıdır; terimi 1968'de "
         "Donald Michie ortaya attı.",
         "",
         "```python",
         "from functools import lru_cache",
         "",
         "@lru_cache(maxsize=None)",
         "def fib(n):",
         "    return n if n < 2 else fib(n - 1) + fib(n - 2)",
         "```",
         "Saf özyinelemeli Fibonacci üstel zamanlıdır; memoization ile her `fib(k)` bir kez "
         "hesaplanır → **O(n)** zaman, O(n) bellek.",
         "",
         "Ne zaman: örtüşen alt problemler varsa ve durum uzayı belleğe sığıyorsa. Aşağıdan "
         "yukarı tablolama ise özyineleme derinliği sorununu ortadan kaldırır.",
         "",
         "Tuzaklar: yan etkili ya da zamana bağlı fonksiyonları önbelleğe almak (bayat sonuç); "
         "argümanlar hashlenebilir olmalı (Python'da `list` olmaz, `tuple` olur); sınırsız "
         "önbellek belleği şişirir, gerekirse `maxsize` ver. Çok büyük `n`'de yine özyineleme "
         "sınırına takılabilirsin.",
     )),

    ("acgozlu algoritma", "Açgözlü (greedy) algoritma",
     ("acgozlu algoritma", "acgozlu algoritmalar", "greedy", "greedy algoritma",
      "greedy algorithm", "acgozlu yaklasim"),
     _md(
         "**Açgözlü algoritma**, her adımda o an en iyi görünen (yerel olarak optimal) seçimi "
         "yapar ve geri dönmez. Doğru olması için problemde **açgözlü seçim özelliği** ve "
         "**optimal alt yapı** bulunmalıdır; bu genelde bir ispat (değiş-tokuş argümanı) ister.",
         "",
         "Doğru çalıştığı klasikler:",
         "- Etkinlik seçimi: bitiş zamanı en erken olanı seç",
         "- Huffman kodlaması",
         "- Minimum yayılan ağaç: Kruskal, Prim",
         "- Dijkstra (negatif olmayan ağırlıklar)",
         "- Kesirli sırt çantası: değer/ağırlık oranı en yüksekten başla",
         "",
         "Yanıldığı yerler: **0/1 sırt çantası** (DP gerekir) ve bazı para sistemlerinde para "
         "üstü. Örnek: {1, 3, 4} birimlerle 6 → açgözlü 4 + 1 + 1 (3 adet), en iyisi 3 + 3 "
         "(2 adet). {1, 5, 10, 25, 50} gibi standart sistemlerde açgözlü doğru sonuç verir.",
         "",
         "Artı: basit ve hızlıdır (çoğu zaman sıralama yüzünden O(n log n)). Tuzak: 'mantıklı "
         "görünüyor' diye ispatsız kullanmak.",
     )),

    ("bol ve yonet", "Böl ve yönet (divide and conquer)",
     ("bol ve yonet", "divide and conquer", "bol ve fethet", "bol yonet", "bol ve yonet yontemi",
      "bol ve yonet algoritmasi"),
     _md(
         "**Böl ve yönet**, problemi aynı türden **bağımsız** alt problemlere böler (divide), "
         "onları özyinelemeli çözer (conquer) ve sonuçları birleştirir (combine).",
         "",
         "Örnekler:",
         "- Merge sort: ikiye böl, sırala, birleştir → O(n log n)",
         "- Quicksort: pivotla bölümle → ortalama O(n log n)",
         "- İkili arama: tek yarıya in → O(log n)",
         "- Hızlı üs alma: `x^n = (x^(n/2))²` → O(log n) çarpma",
         "- Karatsuba çarpımı, Strassen matris çarpımı, en yakın nokta çifti",
         "",
         "Süre genelde **T(n) = a·T(n/b) + f(n)** biçiminde yazılır ve **Master teoremi** ile "
         "çözülür; merge sort için a = 2, b = 2, f(n) = O(n) → O(n log n).",
         "",
         "DP'den farkı: böl ve yönette alt problemler **örtüşmez**; örtüşüyorsa (ör. saf "
         "Fibonacci) aynı iş tekrarlanır ve memoization/DP gerekir.",
         "",
         "Tuzak: parçaları en küçüğe kadar bölmek; pratikte küçük parçalarda basit bir "
         "algoritmaya geçmek (ör. eklemeli sıralama) daha hızlıdır.",
     )),

    ("geri izleme", "Geri izleme (backtracking)",
     ("geri izleme", "backtracking", "backtrack", "geri izleme algoritmasi",
      "geriye donus algoritmasi"),
     _md(
         "**Geri izleme (backtracking)**, çözümü adım adım kurar; bir seçimin geçerli bir "
         "çözüme götüremeyeceği anlaşılınca o seçimi geri alır ve sıradaki seçeneği dener. "
         "Arama ağacında DFS gibidir; **budama** (pruning) ile umutsuz dallara hiç girilmez.",
         "",
         "Klasik problemler: N-vezir, Sudoku, permütasyon/kombinasyon üretme, alt küme "
         "toplamı, labirent çözme, ızgarada kelime arama.",
         "",
         "```python",
         "def permute(items, path, out):",
         "    if len(path) == len(items):",
         "        out.append(list(path))       # kopyasını ekle",
         "    for x in items:",
         "        if x not in path:            # öğeler farklı varsayıldı",
         "            path.append(x)           # seç",
         "            permute(items, path, out)",
         "            path.pop()               # geri al",
         "```",
         "Karmaşıklık genelde üsteldir (permütasyonlar n!, alt kümeler 2ⁿ); budama pratikte "
         "büyük fark yaratır ama en kötü durumu değiştirmeyebilir.",
         "",
         "Tuzak: 'geri al' adımını unutmak (durum kirlenir) ya da sonucu kopyalamadan eklemek "
         "(`out.append(path)` sonradan değişen listeyi ekler).",
     )),

    ("iki isaretci", "İki işaretçi tekniği (two pointers)",
     ("iki isaretci", "iki isaretci teknigi", "two pointers", "two pointer",
      "two pointer teknigi", "iki gosterge"),
     _md(
         "**İki işaretçi** tekniği, bir dizi üzerinde iki indeksi birlikte hareket ettirerek iç "
         "içe döngü (O(n²)) gerektiren işleri tek geçişte (**O(n)**) yapar.",
         "",
         "- **Karşılıklı uçlar**: biri baştan, biri sondan; sıralı dizide toplamı hedefe eşit "
         "çifti bulma, palindrom denetimi, diziyi yerinde ters çevirme",
         "- **Hızlı/yavaş**: aynı yönde farklı hızda; sıralı diziden tekrarları silme, bağlı "
         "listede döngü bulma (Floyd'un kaplumbağa ve tavşan yöntemi), listenin ortası",
         "",
         "```python",
         "def pair_with_sum(a, target):   # a sıralı olmalı",
         "    i, j = 0, len(a) - 1",
         "    while i < j:",
         "        s = a[i] + a[j]",
         "        if s == target: return i, j",
         "        if s < target: i += 1",
         "        else: j -= 1",
         "    return None",
         "```",
         "Tuzak: karşılıklı uç kalıbı genelde **sıralı** veri ister; sırasız veride önce sırala "
         "(O(n log n)) ya da hash kümesi kullan.",
     )),

    ("kayan pencere", "Kayan pencere tekniği (sliding window)",
     ("kayan pencere", "kayan pencere teknigi", "sliding window", "sliding window teknigi",
      "kayar pencere"),
     _md(
         "**Kayan pencere**, bir dizi ya da dizgedeki **ardışık** bir aralığı (pencere) tutar; "
         "pencere kayarken her şeyi baştan hesaplamak yerine yalnızca giren ve çıkan öğeyi "
         "günceller. İki işaretçi tekniğinin özel bir hâlidir.",
         "",
         "- **Sabit boyut**: k uzunluklu alt dizilerin en büyük toplamı, O(n·k) yerine **O(n)**",
         "- **Değişken boyut**: sağ ucu genişlet, koşul bozulunca sol ucu daralt; ör. "
         "'tekrarsız en uzun alt dizge', pozitif sayılarda 'toplamı ≥ S olan en kısa alt dizi'",
         "",
         "```python",
         "def max_window_sum(a, k):",
         "    s = best = sum(a[:k])",
         "    for i in range(k, len(a)):",
         "        s += a[i] - a[i - k]      # gireni ekle, çıkanı çıkar",
         "        best = max(best, s)",
         "    return best",
         "```",
         "Tuzaklar: değişken pencere koşulun tek yönlü (monoton) değişmesine dayanır; negatif "
         "sayılar varsa 'toplam ≥ S' penceresi çalışmaz, önek toplamı gibi başka bir yöntem "
         "gerekir. `k > len(a)` ve `k <= 0` durumlarını ayrıca denetle.",
     )),

    ("onek toplami", "Önek toplamı (prefix sum)",
     ("onek toplami", "onek toplamlari", "prefix sum", "prefix sums", "kumulatif toplam",
      "fark dizisi", "difference array"),
     _md(
         "**Önek toplamı**, `P[i] = a[0] + … + a[i-1]` dizisini bir kez O(n)'de hesaplar; "
         "sonra herhangi bir `[l, r)` aralığının toplamı **O(1)**'de bulunur: `P[r] - P[l]`.",
         "",
         "```python",
         "from itertools import accumulate",
         "a = [3, 1, 4, 1, 5]",
         "P = [0] + list(accumulate(a))   # [0, 3, 4, 8, 9, 14]",
         "print(P[4] - P[1])              # a[1] + a[2] + a[3] = 6",
         "```",
         "- q aralık sorgusu: O(n + q) (saf yöntemle O(n·q))",
         "- 2B önek toplamı: dikdörtgen bölge toplamı O(1) (görüntü işlemede 'integral image')",
         "- **Fark dizisi**: aralığa sabit ekleme işlemlerini O(1)'de biriktirir, sonda önek "
         "toplamıyla uygular",
         "- 'Toplamı k olan alt dizi sayısı': önek toplamı + hash tablosu ile O(n), negatif "
         "sayılarda da çalışır",
         "",
         "Tuzak: `P` dizisi n + 1 uzunluktadır ve `P[0] = 0`'dır; sınırlarda off-by-one hatası "
         "sık yapılır. Dizi sık güncelleniyorsa Fenwick ağacı ya da segment ağacı kullan "
         "(güncelleme ve sorgu O(log n)).",
     )),

    ("bit islemleri", "Bit işlemleri (bitwise)",
     ("bit islemleri", "bitwise", "bit manipulasyonu", "bit manipulation", "bitsel islemler",
      "bit operatorleri", "bit maskesi", "bitmask"),
     _md(
         "**Bit işlemleri**, tam sayıların ikili gösterimi üzerinde doğrudan çalışır ve çok "
         "hızlıdır: `a & b` VE, `a | b` VEYA, `a ^ b` XOR, `~a` DEĞİL, `a << k` sola kaydırma "
         "(taşma yoksa a × 2ᵏ), `a >> k` sağa kaydırma (negatif olmayan a için ⌊a / 2ᵏ⌋).",
         "",
         "Sık kullanılan kalıplar:",
         "- `(n & 1) == 1` → tek sayı; `n > 0 and (n & (n - 1)) == 0` → 2'nin kuvveti",
         "- `x | (1 << i)` i. biti yak, `x & ~(1 << i)` söndür, `x ^ (1 << i)` tersle, "
         "`(x >> i) & 1` oku",
         "- `n & (n - 1)` en sağdaki 1 bitini siler; `x & -x` en düşük 1 bitini verir",
         "- x XOR x = 0 ve x XOR 0 = x: çiftler arasında tek kalan öğe, hepsi XOR'lanarak bulunur",
         "",
         "Kullanım: bayrak/izin maskeleri (chmod 755), alt küme sayma (bitmask DP), hash "
         "fonksiyonları, alt ağ maskeleri.",
         "",
         "Tuzaklar: C, C++, Java ve JavaScript'te `==` önceliği `&`'ten yüksektir; "
         "`n & 1 == 0` aslında `n & (1 == 0)` olur → parantez kullan. C'de işaretli sayıyı "
         "sola kaydırıp taşırmak tanımsız davranıştır. Python tam sayıları sınırsızdır: "
         "`~5 == -6`.",
     )),

    ("np tamlik", "NP-tamlık ve P vs NP",
     ("np tamlik", "np tam", "np complete", "np completeness", "p vs np", "p ve np", "np hard",
      "np zor"),
     _md(
         "**P**, deterministik bir makinede **polinom zamanda çözülebilen** karar "
         "problemleridir. **NP**, verilen bir çözümün (sertifikanın) polinom zamanda "
         "**doğrulanabildiği** problemlerdir; P ⊆ NP.",
         "",
         "- **NP-zor (NP-hard)**: NP'deki her problem buna polinom zamanda indirgenebilir; "
         "kendisinin NP'de olması gerekmez (ör. durma problemi)",
         "- **NP-tam (NP-complete)**: hem NP'de hem NP-zor. Birini polinom zamanda çözmek tüm "
         "NP'yi çözmek demektir",
         "",
         "İlk NP-tam problem **SAT**'tır (Cook-Levin teoremi; Cook 1971, Levin bağımsız "
         "olarak 1973). Karp 1972'de 21 problemin NP-tam olduğunu gösterdi. Örnekler: 3-SAT, "
         "gezgin satıcının karar sürümü, Hamilton döngüsü, graf boyama (k ≥ 3), alt küme "
         "toplamı, klik.",
         "",
         "**P = NP mi?** Açık bir problemdir; Clay Enstitüsü'nün 1 milyon dolar ödüllü "
         "Milenyum Problemlerinden biridir. Araştırmacıların çoğu P ≠ NP olduğunu düşünür.",
         "",
         "Pratikte NP-tam bir problemle karşılaşınca: küçük girdide tam arama/geri izleme, "
         "sezgisel ve yaklaşık algoritmalar, sözde-polinom DP (sırt çantası O(n·W)) ya da "
         "SAT/ILP çözücüler kullan.",
     )),

    ("dengeli agac", "Dengeli ağaçlar (AVL, kırmızı-siyah, B-ağacı)",
     ("dengeli agac", "avl agaci", "avl tree", "kirmizi siyah agac", "red black tree",
      "self balancing tree", "kendini dengeleyen agac", "b agaci"),
     _md(
         "**Kendini dengeleyen ağaçlar**, ekleme ve silmeden sonra rotasyonlarla yüksekliği "
         "**O(log n)** tutar; böylece arama, ekleme ve silme en kötü durumda da **O(log n)** "
         "olur (dengesiz ikili arama ağacında O(n)).",
         "",
         "- **AVL ağacı** (Adelson-Velski ve Landis, 1962): her düğümde sol ve sağ alt ağacın "
         "yükseklik farkı en fazla 1'dir. Daha sıkı dengelidir: arama biraz daha hızlı, "
         "güncellemede daha çok rotasyon.",
         "- **Kırmızı-siyah ağaç**: renk kurallarıyla kökten yaprağa en uzun yol en kısanın en "
         "fazla 2 katıdır. Güncellemede daha az rotasyon yapar; Java `TreeMap`/`TreeSet` ve "
         "Linux çekirdeğinin birçok bölümü kullanır.",
         "- **B-ağacı / B+ ağacı**: düğüm başına çok anahtar tutan, disk bloklarına uygun "
         "dengeli ağaç; veritabanı indekslerinin (PostgreSQL, MySQL InnoDB) ve birçok dosya "
         "sisteminin temelidir.",
         "",
         "Ne zaman: sıralı veri, garanti O(log n) ve aralık sorguları gerektiğinde. Elle "
         "yazmak hataya açıktır; standart kütüphaneyi kullan (`TreeMap`, `std::map`, "
         "`std::set`).",
     )),
]
