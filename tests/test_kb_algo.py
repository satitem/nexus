"""nexus/kb/algo.py testleri: kart biçimi, anahtar eşleşmesi, Türkçe gövde, kod örnekleri."""

from __future__ import annotations

import ast
import contextlib
import io
import os
import random
import re
import unittest
from typing import Callable, Dict, List, Tuple

import nexus
from nexus import kb
from nexus.kb import algo
from nexus.langs import LANG_KEYS
from nexus.textutil import fold

# Spec'in istediği konular (algo.py ≥ 26 kart).
REQUIRED_TOPICS = {
    "dizi", "bagli liste", "yigin", "kuyruk", "hash tablosu", "ikili agac", "ikili arama agaci",
    "heap", "graf", "trie", "kabarcik siralama", "eklemeli siralama", "secmeli siralama",
    "birlestirmeli siralama", "hizli siralama", "heap sort", "dogrusal arama", "bfs", "dfs",
    "dijkstra", "dinamik programlama", "ozyineleme", "acgozlu algoritma", "bol ve yonet",
    "iki isaretci", "kayan pencere", "bit islemleri", "memoization", "np tamlik",
}

TR_CHARS = set("çğıöşüÇĞİÖŞÜ")

# Doğal sorular -> beklenen kart (answer.py'deki anahtar puanlamasıyla en yüksek puanı almalı).
ROUTING: List[Tuple[str, str]] = [
    ("Dizi veri yapısı nedir?", "dizi"),
    ("linked list nedir", "bagli liste"),
    ("dinamik dizi nasıl büyür", "dizi"),
    ("Bağlı liste nasıl çalışır", "bagli liste"),
    ("çift yönlü bağlı liste örneği", "bagli liste"),
    ("stack nedir", "yigin"),
    ("LIFO ne demek", "yigin"),
    ("kuyruk veri yapısı nasıl çalışır", "kuyruk"),
    ("queue ve deque", "kuyruk"),
    ("hash tablosu nasıl çalışır", "hash tablosu"),
    ("HashMap nasıl çalışır?", "hash tablosu"),
    ("ikili ağaç nedir", "ikili agac"),
    ("binary tree traversal", "ikili agac"),
    ("ikili arama ağacı nedir", "ikili arama agaci"),
    ("binary search tree silme işlemi", "ikili arama agaci"),
    ("BST'de arama", "ikili arama agaci"),
    ("min heap nasıl çalışır", "heap"),
    ("öncelik kuyruğu nedir", "heap"),
    ("graf nedir", "graf"),
    ("komşuluk listesi mi matrisi mi", "graf"),
    ("trie veri yapısı", "trie"),
    ("önek ağacı ile otomatik tamamlama", "trie"),
    ("bubble sort nedir", "kabarcik siralama"),
    ("kabarcık sıralaması nasıl yapılır", "kabarcik siralama"),
    ("insertion sort algoritması", "eklemeli siralama"),
    ("eklemeli sıralama", "eklemeli siralama"),
    ("selection sort", "secmeli siralama"),
    ("seçmeli sıralama kararlı mı", "secmeli siralama"),
    ("merge sort nasıl çalışır", "birlestirmeli siralama"),
    ("birleştirmeli sıralama", "birlestirmeli siralama"),
    ("quicksort en kötü durum", "hizli siralama"),
    ("hızlı sıralama algoritması", "hizli siralama"),
    ("heap sort nedir", "heap sort"),
    ("counting sort ve radix sort", "sayarak siralama"),
    ("sıralama algoritmaları karşılaştırması", "siralama algoritmalari"),
    ("kararlı sıralama ne demek", "siralama algoritmalari"),
    ("doğrusal arama", "dogrusal arama"),
    ("linear search nedir", "dogrusal arama"),
    ("ikili arama nasıl yapılır", "ikili arama"),
    ("binary search", "ikili arama"),
    ("KMP algoritması", "dizge arama"),
    ("rabin-karp nedir", "dizge arama"),
    ("BFS algoritması", "bfs"),
    ("breadth-first search", "bfs"),
    ("DFS ile döngü bulma", "dfs"),
    ("derinlik öncelikli arama", "dfs"),
    ("Dijkstra algoritması nedir", "dijkstra"),
    ("en kısa yol algoritması hangisi", "dijkstra"),
    ("Bellman-Ford negatif ağırlık", "bellman ford"),
    ("Floyd-Warshall nedir", "bellman ford"),
    ("A yıldız algoritması", "a yildiz"),
    ("a star pathfinding unity", "a yildiz"),
    ("Kruskal algoritması", "minimum yayilan agac"),
    ("minimum spanning tree", "minimum yayilan agac"),
    ("union find nedir", "union find"),
    ("disjoint set union", "union find"),
    ("topolojik sıralama", "topolojik siralama"),
    ("topological sort python", "topolojik siralama"),
    ("özyineleme nedir", "ozyineleme"),
    ("recursion örneği", "ozyineleme"),
    ("dinamik programlama nedir", "dinamik programlama"),
    ("dynamic programming", "dinamik programlama"),
    ("memoization nedir", "memoization"),
    ("greedy algoritma", "acgozlu algoritma"),
    ("açgözlü algoritma örneği", "acgozlu algoritma"),
    ("böl ve yönet", "bol ve yonet"),
    ("divide and conquer", "bol ve yonet"),
    ("backtracking nedir", "geri izleme"),
    ("geri izleme ile sudoku", "geri izleme"),
    ("two pointers tekniği", "iki isaretci"),
    ("iki işaretçi", "iki isaretci"),
    ("sliding window", "kayan pencere"),
    ("kayan pencere tekniği", "kayan pencere"),
    ("prefix sum nedir", "onek toplami"),
    ("önek toplamı", "onek toplami"),
    ("bit manipülasyonu", "bit islemleri"),
    ("bitwise operatörleri", "bit islemleri"),
    ("P vs NP problemi", "np tamlik"),
    ("NP-tam ne demek", "np tamlik"),
    ("NP-hard nedir", "np tamlik"),
    ("AVL ağacı", "dengeli agac"),
    ("red-black tree nedir", "dengeli agac"),
    ("B-ağacı nedir", "dengeli agac"),
    ("kendini dengeleyen ağaç", "dengeli agac"),
]

# Bu modülün HİÇBİR anahtarıyla eşleşmemesi gereken mesajlar (yanlış kaçırma = hijack).
NEGATIVE = [
    "merhaba", "nasılsın", "bugün hava nasıl", "film öner", "dizi öner", "güzel bir dizi var mı",
    "bir yığın iş var", "kedinin kuyruğu uzun", "kuyrukta bekliyorum", "python nedir",
    "12*(3+4)", "en yakın eczane nerede", "Ankara'ya en kısa yol hangisi", "yıldız falı",
    "grafik kartı önerisi", "ağaç dikmek istiyorum", "sıralama nasıl yapılır",
    "telefon araması", "arama motoru", "pencereyi aç", "bit pazarı nerede",
    "hash nedir", "oyunu preorder ettim", "kayan yıldız", "pencere kaydırma",
    "kelime öbeği", "tavşan ve kaplumbağa masalı", "bölüm sonu canavarı",
    "hızlı tren saatleri", "kova burcu", "yığın yığın kitap", "çift sayılar",
    "liste yap", "kod yaz", "test", "hata", "dinamik bir hayat", "açgözlü olma",
]


def _key_regex(key: str) -> "re.Pattern[str]":
    return re.compile(r"(?<![a-z0-9])" + re.escape(key) + r"(?![a-z0-9])")


def _matches(key: str, text: str) -> bool:
    return bool(_key_regex(key).search(" " + fold(text) + " "))


def _key_score(keys: Tuple[str, ...], text: str) -> float:
    """answer.py'deki anahtar puanının aynısı: eşleşen her anahtar 3 + 1.5 × kelime sayısı."""
    q = " " + " ".join(fold(text).split()) + " "
    score = 0.0
    for k in keys:
        if _key_regex(k).search(q):
            score += 3.0 + len(k.split()) * 1.5
    return score


def _full_score(topic: str, keys: Tuple[str, ...], body: str, text: str) -> float:
    """answer.py `_entry_score` benzeri: anahtar puanı + 0.6 × (gövde/konu kelime örtüşmesi)."""
    q_tokens = set(fold(text).split())
    overlap = len((set(fold(body).split()) | set(fold(topic).split())) & q_tokens)
    return _key_score(keys, text) + overlap * 0.6


def _existing_entries() -> List[Tuple[str, Tuple[str, ...], str]]:
    """answer.py içindeki Entry(konu, anahtarlar, gövde) kayıtları (import etmeden, ast ile)."""
    path = os.path.join(os.path.dirname(nexus.__file__), "answer.py")
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    out: List[Tuple[str, Tuple[str, ...], str]] = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "Entry" and len(node.args) >= 2):
            continue
        topic, keys = node.args[0], node.args[1]
        if not (isinstance(topic, ast.Constant) and isinstance(topic.value, str)
                and isinstance(keys, ast.Tuple)):
            continue
        vals = tuple(k.value for k in keys.elts
                     if isinstance(k, ast.Constant) and isinstance(k.value, str))
        body = node.args[2].value if (len(node.args) > 2 and isinstance(node.args[2], ast.Constant)
                                      and isinstance(node.args[2].value, str)) else ""
        out.append((topic.value, vals, body))
    return out


def _split_body(body: str) -> Tuple[str, List[Tuple[str, List[str]]]]:
    """Gövdeyi (kod dışı metin, [(dil etiketi, kod satırları)]) olarak ayırır."""
    prose: List[str] = []
    blocks: List[Tuple[str, List[str]]] = []
    current = None  # type: ignore[var-annotated]
    for line in body.split("\n"):
        if line.startswith("```"):
            if current is None:
                current = (line[3:].strip(), [])
            else:
                blocks.append(current)
                current = None
            continue
        if current is None:
            prose.append(line)
        else:
            current[1].append(line)
    if current is not None:
        blocks.append(("<kapanmamış>", current[1]))
    return "\n".join(prose), blocks


def _python_block(body: str) -> str:
    blocks = [b for b in _split_body(body)[1] if b[0] == "python"]
    return "\n".join(blocks[0][1]) if blocks else ""


def _run(code: str, preset: Dict[str, object]) -> Tuple[Dict[str, object], str]:
    ns: Dict[str, object] = dict(preset)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, "<kart>", "exec"), ns)  # noqa: S102 — kendi kart örneklerimiz
    return ns, buf.getvalue()


class _Node:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right


class _Tagged:
    """Yalnızca sayıya göre karşılaştırılan etiketli öğe (kararlılık denetimi)."""

    def __init__(self, num: int, tag: str) -> None:
        self.num, self.tag = num, tag

    def __lt__(self, other: "_Tagged") -> bool:
        return self.num < other.num

    def __gt__(self, other: "_Tagged") -> bool:
        return self.num > other.num


def _random_lists() -> List[List[int]]:
    rng = random.Random(1234)
    lists: List[List[int]] = [[], [1], [2, 1], [1, 2, 3], [3, 2, 1], [5, 5, 5], [4, 1, 4, 1]]
    for _ in range(40):
        lists.append([rng.randint(-20, 20) for _ in range(rng.randint(0, 25))])
    return lists


class CardFormatTests(unittest.TestCase):
    def test_card_count_and_required_topics(self) -> None:
        topics = {c[0] for c in algo.CARDS}
        self.assertGreaterEqual(len(algo.CARDS), 26)
        self.assertFalse(REQUIRED_TOPICS - topics, f"eksik konular: {REQUIRED_TOPICS - topics}")

    def test_validate_card(self) -> None:
        for card in algo.CARDS:
            self.assertEqual(kb.validate_card(card, "algo"), [], card[0])

    def test_loader_reports_no_algo_problems(self) -> None:
        probs = kb.problems()
        self.assertEqual([p for p in probs if p.startswith("algo")], [])
        # Başka bir modül bizim konu kimliğimizi kullanırsa yükleyici onu düşürür.
        self.assertEqual([p for p in probs if "algo modülünde de var" in p], [])
        loaded = {c[0] for c in kb.all_cards()}
        self.assertFalse({c[0] for c in algo.CARDS} - loaded)

    def test_unique_topics_and_keys(self) -> None:
        topics = [c[0] for c in algo.CARDS]
        self.assertEqual(len(topics), len(set(topics)))
        seen: Dict[str, str] = {}
        for topic, _title, keys, _body in algo.CARDS:
            self.assertEqual(len(keys), len(set(keys)), topic)
            for k in keys:
                self.assertNotIn(k, seen, f"'{k}' hem {seen.get(k)} hem {topic} kartında")
                seen[k] = topic

    def test_keys_are_folded_and_count(self) -> None:
        for topic, _title, keys, _body in algo.CARDS:
            self.assertTrue(3 <= len(keys) <= 8, f"{topic}: {len(keys)} anahtar")
            for k in keys:
                self.assertEqual(fold(k), k, f"{topic}: '{k}' fold() biçiminde değil")
            self.assertEqual(fold(topic), topic)

    def test_no_collision_with_existing_engine_or_languages(self) -> None:
        existing = _existing_entries()
        self.assertTrue(existing, "answer.py içinde Entry kaydı bulunamadı")
        ex_topics = {e[0] for e in existing}
        ex_keys = {k for e in existing for k in e[1]}
        for topic, _title, keys, _body in algo.CARDS:
            self.assertNotIn(topic, ex_topics)
            self.assertNotIn(topic, LANG_KEYS)
            for k in keys:
                self.assertNotIn(k, ex_keys, f"{topic}: '{k}' answer.py'de zaten anahtar")
                self.assertNotIn(k, LANG_KEYS, f"{topic}: '{k}' bir dil anahtarı")

    def test_no_duplicate_keys_with_other_kb_modules(self) -> None:
        # Aynı anahtar iki modülde olursa motor berabere kalır; komşu modüller yoksa test boş geçer.
        mine = {k: c[0] for c in algo.CARDS for k in c[2]}
        algo_topics = {c[0] for c in algo.CARDS}
        for topic, _title, keys, _body in kb.all_cards():
            if topic in algo_topics:
                continue
            for k in keys:
                self.assertNotIn(k, mine, f"'{k}': {topic} ile {mine.get(k)} çakışıyor")

    def test_titles(self) -> None:
        for topic, title, keys, _body in algo.CARDS:
            self.assertEqual(title, title.strip())
            self.assertTrue(title[0].isupper() or title[0] == "`", title)
            self.assertNotIn("*", title, "başlıkta * Markdown'ı bozar")
            # Başlık sorulunca kart bulunmalı.
            self.assertTrue(any(_matches(k, title + " nedir?") for k in keys),
                            f"{topic}: başlık hiçbir anahtarı içermiyor")


class KeyMatchingTests(unittest.TestCase):
    def test_every_key_found_in_sample_question(self) -> None:
        for topic, _title, keys, _body in algo.CARDS:
            for k in keys:
                for q in (f"{k} nedir?", f"Bana {k} hakkında bilgi ver.", f"{k.upper()} örneği"):
                    self.assertTrue(_matches(k, q), f"{topic}: '{k}' / '{q}'")
                # Daha uzun bir kelimenin içinde eşleşmemeli.
                self.assertFalse(_matches(k, f"x{k.replace(' ', '')}y nedir"), k)

    def test_routing_table(self) -> None:
        # (konu, anahtarlar, gövde): bu modül + answer.py'deki mevcut kartlar
        cand = [(c[0], c[2], c[3]) for c in algo.CARDS]
        cand += [("answer:" + t, ks, b) for t, ks, b in _existing_entries()]
        for q, expected in ROUTING:
            # 1) Yalnızca anahtar puanı: beklenen kart en az berabere en üstte olmalı.
            keyed = {t: _key_score(ks, q) for t, ks, _b in cand}
            self.assertGreater(keyed[expected], 0, f"'{q}': anahtar eşleşmedi")
            self.assertEqual(keyed[expected], max(keyed.values()), f"'{q}': {keyed}")
            # 2) Motorun bugünkü tam puanı (anahtar + gövde örtüşmesi): açık ara birinci.
            scored = sorted(((_full_score(t, ks, b, q), t) for t, ks, b in cand), reverse=True)
            self.assertEqual(scored[0][1], expected, f"'{q}' -> {scored[:3]}")
            self.assertGreater(scored[0][0], scored[1][0], f"'{q}' berabere: {scored[:3]}")

    def test_negative_messages_match_no_key(self) -> None:
        for q in NEGATIVE:
            hits = [(c[0], k) for c in algo.CARDS for k in c[2] if _matches(k, q)]
            self.assertEqual(hits, [], f"'{q}' yanlışlıkla eşleşti")


class BodyTests(unittest.TestCase):
    ASCII_TR = ("icin", "degil", "dugum", "dugumu", "agac", "agaci", "siralama", "sirali",
                "ogeler", "ogeyi", "ozyineleme", "karmasiklik", "cozum", "kucuk", "buyuk",
                "yonlu", "dongu", "dongusu", "karsilastir", "gecis", "kume", "yigin",
                "ornek", "ornegi", "zamanli", "dogru", "dogrusal", "bolum")

    def test_length_and_turkish(self) -> None:
        for topic, _title, _keys, body in algo.CARDS:
            self.assertTrue(200 <= len(body) <= 1400, f"{topic}: {len(body)}")
            self.assertEqual(body, body.strip(), topic)
            self.assertTrue(TR_CHARS & set(body), f"{topic}: Türkçe karakter yok")
            self.assertNotIn("\t", body)
            self.assertNotIn("\r", body)

    def test_markdown_well_formed(self) -> None:
        for topic, _title, _keys, body in algo.CARDS:
            prose, blocks = _split_body(body)
            self.assertLessEqual(len(blocks), 1, f"{topic}: en fazla bir kod bloğu")
            for tag, lines in blocks:
                self.assertRegex(tag, r"^[a-z]+$", f"{topic}: kod bloğunda dil etiketi yok")
                self.assertTrue(1 <= len(lines) <= 8, f"{topic}: kod bloğu {len(lines)} satır")
            for line in prose.split("\n"):
                self.assertEqual(line.count("`") % 2, 0, f"{topic}: kapanmamış ` : {line}")
                plain = re.sub(r"`[^`]*`", "", line)
                self.assertEqual(plain.count("**") % 2, 0, f"{topic}: kapanmamış ** : {line}")
                self.assertNotIn("*", plain.replace("**", ""), f"{topic}: tek * : {line}")
                self.assertNotIn("_", plain, f"{topic}: kod dışı _ : {line}")

    def test_prose_not_ascii_folded(self) -> None:
        bad = re.compile(r"(?<![\w])(" + "|".join(self.ASCII_TR) + r")(?![\w])")
        for topic, _title, _keys, body in algo.CARDS:
            prose = re.sub(r"`[^`]*`", "", _split_body(body)[0])
            m = bad.search(prose)
            self.assertIsNone(m, f"{topic}: ASCII'leşmiş Türkçe: {m.group(0) if m else ''}")

    def test_python_blocks_parse(self) -> None:
        for topic, _title, _keys, body in algo.CARDS:
            for tag, lines in _split_body(body)[1]:
                self.assertEqual(tag, "python", topic)
                ast.parse("\n".join(lines), filename=topic)


class SnippetBehaviourTests(unittest.TestCase):
    """Kartlardaki Python örnekleri gerçekten anlatıldığı gibi çalışmalı."""

    def _sort_check(self, topic: str, name: str, in_place: bool) -> None:
        ns, _ = _run(_python_block(_card(topic)[3]), {})
        fn = ns[name]
        for data in _random_lists():
            work = list(data)
            got = fn(work)
            self.assertEqual(work if in_place else got, sorted(data), f"{topic}: {data}")

    def test_sorting_snippets(self) -> None:
        self._sort_check("kabarcik siralama", "bubble_sort", True)
        self._sort_check("eklemeli siralama", "insertion_sort", True)
        self._sort_check("secmeli siralama", "selection_sort", True)
        self._sort_check("hizli siralama", "quicksort", False)
        self._sort_check("heap sort", "heap_sort", False)

    def test_stability_claims(self) -> None:
        # Seçmeli sıralama örneği: [3a, 3b, 1] -> [1, 3b, 3a]
        ns, _ = _run(_python_block(_card("secmeli siralama")[3]), {})
        a = [_Tagged(3, "a"), _Tagged(3, "b"), _Tagged(1, "x")]
        ns["selection_sort"](a)
        self.assertEqual([x.tag for x in a], ["x", "b", "a"])
        self.assertIn("`[1, 3b, 3a]`", _card("secmeli siralama")[3])
        # Kabarcık ve eklemeli sıralama kararlıdır.
        for topic, name in (("kabarcik siralama", "bubble_sort"),
                            ("eklemeli siralama", "insertion_sort")):
            ns, _ = _run(_python_block(_card(topic)[3]), {})
            a = [_Tagged(2, "a"), _Tagged(1, "b"), _Tagged(2, "c"), _Tagged(1, "d")]
            ns[name](a)
            self.assertEqual([x.tag for x in a], ["b", "d", "a", "c"], topic)

    def test_counting_sort(self) -> None:
        ns, _ = _run(_python_block(_card("sayarak siralama")[3]), {})
        rng = random.Random(7)
        for _ in range(20):
            data = [rng.randrange(10) for _ in range(rng.randint(0, 30))]
            self.assertEqual(ns["counting_sort"](data, 10), sorted(data))

    def test_searches(self) -> None:
        ns, _ = _run(_python_block(_card("ikili arama")[3]), {})
        lin, _ = _run(_python_block(_card("dogrusal arama")[3]), {})
        for n in range(0, 12):
            a = list(range(0, 2 * n, 2))
            for i, x in enumerate(a):
                self.assertEqual(ns["binary_search"](a, x), i)
                self.assertEqual(lin["linear_search"](a, x), i)
            for miss in (-1, 1, 2 * n + 1):
                self.assertEqual(ns["binary_search"](a, miss), -1)
                self.assertEqual(lin["linear_search"](a, miss), -1)

    def test_binary_search_step_claim(self) -> None:
        # "1 milyon öğede en fazla 20 adım"
        n, lo, hi, steps = 10 ** 6, 0, 10 ** 6 - 1, 0
        while lo <= hi:  # en kötü durum: hep sağa git
            steps += 1
            mid = (lo + hi) // 2
            lo = mid + 1
        self.assertEqual(steps, 20)
        self.assertEqual(n.bit_length(), 20)

    def test_data_structure_snippets(self) -> None:
        ns, _ = _run(_python_block(_card("bagli liste")[3]), {})
        head = ns["head"]
        self.assertEqual([head.value, head.next.value, head.next.next.value], [1, 2, 3])
        self.assertIsNone(head.next.next.next)
        ns, _ = _run(_python_block(_card("yigin")[3]), {})
        self.assertEqual((ns["top"], ns["stack"]), (2, [1]))
        ns, _ = _run(_python_block(_card("kuyruk")[3]), {})
        self.assertEqual((ns["first"], list(ns["q"])), ("a", ["b"]))
        _, out = _run(_python_block(_card("heap")[3]), {})
        self.assertEqual(out.strip(), "1")
        ns, _ = _run(_python_block(_card("graf")[3]), {})
        self.assertEqual(sorted(ns["graph"]), ["A", "B", "C", "D"])
        ns, _ = _run(_python_block(_card("trie")[3]), {})
        ns["insert"]("araba")
        node = ns["root"]
        for ch in "ara":
            node = node[ch]
        self.assertNotIn("$", node)  # 'ara' eklenmedi: işaret yok
        for ch in "ba":
            node = node[ch]
        self.assertTrue(node["$"])

    def test_tree_snippet(self) -> None:
        ns, _ = _run(_python_block(_card("ikili agac")[3]), {})
        tree = _Node(4, _Node(2, _Node(1), _Node(3)), _Node(6, _Node(5)))
        self.assertEqual(ns["inorder"](tree), [1, 2, 3, 4, 5, 6])

    def test_graph_snippets(self) -> None:
        graph = {"A": ["B", "C"], "B": ["D"], "C": ["D", "E"], "D": ["F"], "E": [], "F": []}
        ns, _ = _run(_python_block(_card("bfs")[3]), {"graph": graph, "start": "A"})
        self.assertEqual(ns["dist"], {"A": 0, "B": 1, "C": 1, "D": 2, "E": 2, "F": 3})
        ns, _ = _run(_python_block(_card("dfs")[3]), {})
        self.assertEqual(ns["dfs"](graph, "C"), {"C", "D", "E", "F"})
        self.assertEqual(ns["dfs"](graph, "E"), {"E"})  # varsayılan argüman paylaşılmıyor
        _, out = _run(_python_block(_card("topolojik siralama")[3]), {})
        self.assertEqual(out.strip(), "['core', 'lib', 'app']")

    def test_union_find_snippet(self) -> None:
        ns, _ = _run(_python_block(_card("union find")[3]), {"n": 6})
        find, union = ns["find"], ns["union"]
        union(0, 1)
        union(2, 3)
        union(1, 3)
        self.assertEqual(len({find(i) for i in range(4)}), 1)
        self.assertNotEqual(find(4), find(0))
        self.assertEqual(len({find(i) for i in range(6)}), 3)

    def test_technique_snippets(self) -> None:
        ns, _ = _run(_python_block(_card("ozyineleme")[3]), {})
        self.assertEqual([ns["factorial"](n) for n in range(6)], [1, 1, 2, 6, 24, 120])
        ns, _ = _run(_python_block(_card("dinamik programlama")[3]), {})
        self.assertEqual([ns["fib"](n) for n in range(11)],
                         [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55])
        ns, _ = _run(_python_block(_card("memoization")[3]), {})
        self.assertEqual(ns["fib"](90), 2880067194370816120)
        ns, _ = _run(_python_block(_card("geri izleme")[3]), {})
        out: List[List[int]] = []
        ns["permute"]([1, 2, 3], [], out)
        self.assertEqual(sorted(out), sorted([[1, 2, 3], [1, 3, 2], [2, 1, 3],
                                              [2, 3, 1], [3, 1, 2], [3, 2, 1]]))
        ns, _ = _run(_python_block(_card("iki isaretci")[3]), {})
        self.assertEqual(ns["pair_with_sum"]([1, 2, 4, 7, 11, 15], 15), (2, 4))  # 4 + 11
        self.assertIsNone(ns["pair_with_sum"]([1, 2, 4], 100))
        ns, _ = _run(_python_block(_card("kayan pencere")[3]), {})
        rng = random.Random(3)
        for _ in range(30):
            a = [rng.randint(-9, 9) for _ in range(rng.randint(1, 20))]
            k = rng.randint(1, len(a))
            brute = max(sum(a[i:i + k]) for i in range(len(a) - k + 1))
            self.assertEqual(ns["max_window_sum"](a, k), brute)
        ns, out = _run(_python_block(_card("onek toplami")[3]), {})
        self.assertEqual(ns["P"], [0, 3, 4, 8, 9, 14])
        self.assertEqual(out.strip(), "6")

    def test_every_python_snippet_is_exercised(self) -> None:
        with_code = {c[0] for c in algo.CARDS if _python_block(c[3])}
        covered = {"kabarcik siralama", "eklemeli siralama", "secmeli siralama", "hizli siralama",
                   "heap sort", "sayarak siralama", "ikili arama", "dogrusal arama",
                   "bagli liste", "yigin", "kuyruk", "heap", "graf", "trie", "ikili agac", "bfs",
                   "dfs", "topolojik siralama", "union find", "ozyineleme",
                   "dinamik programlama", "memoization", "geri izleme", "iki isaretci",
                   "kayan pencere", "onek toplami"}
        self.assertEqual(with_code, covered)


class FactClaimTests(unittest.TestCase):
    """Gövdelerdeki hesaplanabilir iddialar."""

    def test_kmp_prefix_function_example(self) -> None:
        body = _card("dizge arama")[3]
        m = re.search(r'`"(\w+)"` → `\[([\d, ]+)\]`', body)
        self.assertIsNotNone(m)
        pattern, claimed = m.group(1), [int(x) for x in m.group(2).split(",")]
        pi = [0] * len(pattern)
        for i in range(1, len(pattern)):
            k = pi[i - 1]
            while k and pattern[i] != pattern[k]:
                k = pi[k - 1]
            pi[i] = k + (pattern[i] == pattern[k])
        self.assertEqual(pi, claimed)

    def test_greedy_coin_examples(self) -> None:
        def best(coins: Tuple[int, ...], amount: int) -> int:
            inf = float("inf")
            dp = [0] + [inf] * amount
            for x in range(1, amount + 1):
                dp[x] = min((dp[x - c] + 1 for c in coins if c <= x), default=inf)
            return int(dp[amount])

        def greedy(coins: Tuple[int, ...], amount: int) -> int:
            n = 0
            for c in sorted(coins, reverse=True):
                n, amount = n + amount // c, amount % c
            return n

        self.assertEqual((greedy((1, 3, 4), 6), best((1, 3, 4), 6)), (3, 2))
        std = (1, 5, 10, 25, 50)
        for amount in range(1, 300):
            self.assertEqual(greedy(std, amount), best(std, amount), amount)

    def test_bit_tricks(self) -> None:
        self.assertEqual(~5, -6)
        for n in range(1, 2000):
            self.assertEqual((n & (n - 1)) == 0, bin(n).count("1") == 1)
            self.assertEqual(n & -n, 1 << (len(bin(n)) - len(bin(n).rstrip("0"))))

    def test_binary_tree_node_bound(self) -> None:
        # Yüksekliği h olan ikili ağaçta en fazla 2^(h+1) - 1 düğüm (mükemmel ağaç).
        for h in range(6):
            nodes = sum(2 ** level for level in range(h + 1))
            self.assertEqual(nodes, 2 ** (h + 1) - 1)


def _card(topic: str) -> Tuple[str, str, Tuple[str, ...], str]:
    for c in algo.CARDS:
        if c[0] == topic:
            return c
    raise KeyError(topic)


if __name__ == "__main__":
    unittest.main()
