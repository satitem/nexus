"""nexus-code 2: BPE kodlayıcı, Türkçe->İngilizce görev başlığı, çalıştırmadan sözdizimi denetimi,
ağın kendi yazdığı kodun yanıta girmesi ve eğitim verisi (tools/kod_veri.py) belgeleri."""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from nexus import langs, runner  # noqa: E402
from nexus.neural import bpe as B  # noqa: E402
from nexus.neural import kod as K  # noqa: E402

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None


class BpeTest(unittest.TestCase):
    SAMPLE = ("def fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n"
              "    return a\n// Kabarcık sıralaması (C)\nint main(void) { return 0; }\n\tx := 1\r\n🙂\n")

    def test_roundtrip_without_merges(self):
        b = B.BPE([])
        ids = b.encode(self.SAMPLE)
        self.assertEqual(b.decode(ids), self.SAMPLE)
        self.assertTrue(all(B.BYTE0 <= i < B.FIRST_MERGE for i in ids))

    def test_trained_merges_compress_and_roundtrip(self):
        counts = B.count_pieces([self.SAMPLE * 20])
        merges = B.train_merges(dict(counts), 60)
        self.assertGreater(len(merges), 10)
        b = B.BPE(merges)
        ids = b.encode(self.SAMPLE)
        self.assertEqual(b.decode(ids), self.SAMPLE)
        self.assertLess(len(ids), len(self.SAMPLE.encode("utf-8")) * 0.8)

    def test_pretokens_keep_indent_and_identifiers(self):
        p = B.pretokenize("x  = my_var\n    return 12345")
        self.assertIn(" my_var", p)
        self.assertIn("\n    ", p)
        self.assertEqual("".join(p), "x  = my_var\n    return 12345")

    def test_merges_from_tokenizers_format(self):
        a, b = B.piece_to_chars("d"), B.piece_to_chars("e")
        ab, f = B.piece_to_chars("de"), B.piece_to_chars("f")
        merges = B.merges_from_tokenizers([f"{a} {b}", [ab, f]])
        bpe = B.BPE(merges)
        self.assertEqual(bpe.encode("def"), [B.FIRST_MERGE + 1])
        self.assertEqual(bpe.decode(bpe.encode("def")), "def")


class TitleTest(unittest.TestCase):
    def test_known_tasks(self):
        self.assertEqual(K.english_title("Kabarcık sıralaması"), "Bubble sort")
        self.assertEqual(K.english_title("Tahmin oyunu"), "Guess the number")
        self.assertEqual(K.english_title("Yığın veri yapısı"), "Stack")
        self.assertEqual(K.english_title("Banka hesabı"), "Bank account")
        self.assertEqual(K.english_title("Json dosyası oku"), "Read JSON file")

    def test_untranslatable_stays_turkish(self):
        self.assertIsNone(K.english_title("zıpzıp kurbağa motoru"))
        self.assertEqual(K.task_title("zıpzıp kurbağa motoru"), "zıpzıp kurbağa motoru")
        self.assertEqual(K.task_title("x", "fibonacci"), "Fibonacci sequence")

    def test_prompt_format_matches_training_header(self):
        from kod_veri import header
        pack = langs.get("c")
        self.assertEqual(K.prompt_for("Bubble sort", pack), header(pack, "Bubble sort"))


class SyntaxCheckTest(unittest.TestCase):
    def test_python_checked_without_running(self):
        flag = Path(tempfile.gettempdir()) / "nexus_check_should_not_exist.txt"
        code = f"open(r'{flag}', 'w').write('x')\n"
        res = runner.check_syntax("python", code)
        self.assertTrue(res.ok)
        self.assertFalse(flag.exists(), "sözdizimi denetimi kodu çalıştırdı")
        self.assertFalse(runner.check_syntax("python", "print(1\n").ok)

    def test_brainfuck_and_unknown(self):
        self.assertTrue(runner.check_syntax("brainfuck", "+[>+<-].").ok)
        self.assertFalse(runner.check_syntax("brainfuck", "+[>+<-.").ok)
        self.assertIsNone(runner.check_syntax("haskell-yok", "x").ok)
        self.assertTrue(runner.has_syntax_checker("python"))

    def test_c_and_cpp_checked_without_linking(self):
        for key, ok, bad in (("c", "int add(int a, int b) { return a + b; }\n", "int f( { return ; }\n"),
                             ("cpp", "#include <string>\nstd::string f() { return \"x\"; }\n", "int f( {\n")):
            if not runner.has_syntax_checker(key):
                continue
            res = runner.check_syntax(key, ok)          # main yok: bağlama yapılsaydı geçemezdi
            self.assertTrue(res.ok, (key, res.message))
            self.assertIn("syntax", res.tool.replace("/Zs", "syntax"))
            self.assertFalse(runner.check_syntax(key, bad).ok)

    def test_compile_time_languages_never_checked(self):
        for key in ("haskell", "nim", "zig", "elixir", "perl", "clojure", "commonlisp", "dlang", "crystal"):
            self.assertFalse(runner.has_syntax_checker(key), key)


class FakeBpeNet:
    """generate_many'si sabit adaylar döndüren BPE ağı yerine geçer."""
    kind = "lm"
    n_params, steps = 60_000_000, 40_000
    cfg = {"loss": 1.0}

    def __init__(self, outs):
        self.outs = outs
        self.bpe = B.BPE([])
        self.prompts = []

    def generate_many(self, prompt, temps, max_new=400, top_k=40, seed=None):
        self.prompts.append(prompt)
        return [(o, -0.5 - i * 0.1) for i, o in enumerate(self.outs[:len(temps)])]


GOOD_PY = "def fib(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n\n\nprint(fib(10))\n"
BAD_PY = "def fib(n:\n    return n\n"


class WriteCodeTest(unittest.TestCase):
    def _with(self, net):
        return mock.patch("nexus.neural.get", lambda key: net if key == "nexus-code" else None)

    def test_first_passing_candidate_is_returned(self):
        net = FakeBpeNet([BAD_PY, GOOD_PY])
        with self._with(net):
            w = K.write_code("Fibonacci", langs.get("python"), task_key="fibonacci")
        self.assertTrue(w.checked)
        self.assertEqual(w.code, GOOD_PY.strip())
        self.assertEqual(net.prompts[0], "# Fibonacci sequence (Python)\n")

    def test_all_fail(self):
        with self._with(FakeBpeNet([BAD_PY, BAD_PY + "x"])):
            w = K.write_code("Fibonacci", langs.get("python"))
        self.assertFalse(w.checked)
        self.assertTrue(w.message)

    def test_java_method_is_wrapped_in_class(self):
        meth = "public static int gcd(int a, int b) {\n    return b == 0 ? a : gcd(b, a % b);\n}"
        with self._with(FakeBpeNet([meth])):
            w = K.write_code("En büyük ortak bölen", langs.get("java"))
        self.assertTrue(w.code.startswith("import java.util.*;\n\npublic class Main {\n"))
        self.assertIn("    public static int gcd", w.code)
        if runner.has_syntax_checker("java"):
            self.assertTrue(w.checked, w.message)

    def test_complete_leaves_classes_and_other_languages(self):
        cls = "import java.io.*;\npublic final class Foo {\n}"
        self.assertEqual(K._complete(cls, langs.get("java")), cls)
        self.assertEqual(K._complete("int f() { return 1; }", langs.get("c")), "int f() { return 1; }")
        got = K._complete("import java.io.File;\n\nvoid f() {}", langs.get("java"))
        self.assertEqual(got, "import java.util.*;\nimport java.io.File;\n\npublic class Main {\n    void f() {}\n}")

    def test_not_ready_for_char_net(self):
        class CharNet:
            kind = "lm"
        with self._with(CharNet()):
            self.assertFalse(K.ready())
            self.assertIsNone(K.write_code("x", langs.get("python")))


class AnswerRoutingTest(unittest.TestCase):
    def setUp(self):
        from nexus import models as M
        from nexus.answer import AnswerEngine
        self.engine = AnswerEngine(profile=M.get_model("nexus-code"))

    def _ask(self, net, text):
        with mock.patch("nexus.neural.get", lambda key: net if key == "nexus-code" else None):
            return self.engine.answer_ex(text)

    def test_net_writes_first(self):
        r = self._ask(FakeBpeNet([GOOD_PY]), "python'da fibonacci yaz")
        self.assertIn("ağı kendisi yazdı", r.text)
        self.assertIn("Mantığı doğrulanmadı", r.text)
        self.assertIn("print(fib(10))", r.text)
        self.assertIn("python compile()", r.text)
        last = self.engine.state.get("codegen.last")
        self.assertEqual(last["code"], GOOD_PY.strip())

    def test_ready_word_shows_pack_example(self):
        r = self._ask(FakeBpeNet([GOOD_PY]), "hazır python fibonacci")
        self.assertNotIn("ağı kendisi yazdı", r.text)
        self.assertIn("Beklenen çıktı", r.text)

    def test_failed_candidates_fall_back_to_pack(self):
        r = self._ask(FakeBpeNet([BAD_PY]), "python'da fibonacci yaz")
        self.assertIn("Beklenen çıktı", r.text)
        self.assertIn("denetiminden geçmedi", r.text)

    def test_loops_stay_templates(self):
        net = FakeBpeNet([GOOD_PY])
        r = self._ask(net, "python'da 1'den 5'e kadar yazdır")
        self.assertEqual(net.prompts, [])
        self.assertNotIn("ağı kendisi yazdı", r.text)


class KodVeriTest(unittest.TestCase):
    def setUp(self):
        import kod_veri
        self.kv = kod_veri
        self.table = kod_veri.lang_table()

    def test_language_aliases(self):
        for name, key in (("C sharp", "csharp"), ("UNIX Shell", "bash"), ("Visual Basic .NET", "vbnet"),
                          ("Brainf***", "brainfuck"), ("Python", "python"), ("F#", "fsharp"), ("GO", "go")):
            self.assertEqual(self.table[self.kv.norm(name)].key, key, name)

    def test_rosetta_docs_two_titles(self):
        rows = [{"task_name": "Sorting algorithms/Bubble sort", "language_name": "Python",
                 "code": "def bubble(a):\n    return sorted(a)\n"}]
        docs = [d for _, d, val in self.kv.rosetta_docs(rows, self.table) if not val]
        if docs:
            self.assertTrue(docs[0].startswith("# Sorting algorithms: Bubble sort (Python)\n"))
            self.assertTrue(docs[-1].startswith("# Bubble sort (Python)\n"))

    def test_gcc_license_and_minified_filters(self):
        code = "\n".join(f"x{i} = {i}" for i in range(60))
        rows = [{"code": code, "path": "a/b/ok.py", "language": "Python", "license": "mit"},
                {"code": code, "path": "gpl.py", "language": "Python", "license": "gpl-3.0"},
                {"code": "x" * 500, "path": "min.js", "language": "JavaScript", "license": "mit"}]
        docs = list(self.kv.gcc_docs(rows, self.table))
        self.assertEqual(len(docs), 1)
        self.assertTrue(docs[0][1].startswith("# file: ok.py (Python)\n"))

    def test_csn_first_sentence(self):
        rows = [{"language": "go", "func_documentation_string": "Add returns the sum. More text here.",
                 "whole_func_string": "func Add(a, b int) int {\n\treturn a + b\n}"}]
        docs = list(self.kv.csn_docs(rows, self.table))
        self.assertTrue(docs[0][1].startswith("// Add returns the sum (Go)\nfunc Add"))
        self.assertIn("\treturn", docs[0][1])          # Go sekmeleri korunur

    @unittest.skipIf(np is None, "numpy yok")
    def test_end_to_end_small(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            self.kv.collect(None, out, 0)
            merges = self.kv.learn_merges(out / "kod2-metin.txt", B.FIRST_MERGE + 200, 2)
            n = self.kv.encode_file(out / "kod2-metin.txt", out / "kod2.u16", merges, 1)
            ids = np.fromfile(out / "kod2.u16", dtype=np.uint16)
            self.assertEqual(int(ids.shape[0]), n)
            self.assertIn(B.EOS, set(ids[:5000].tolist()))
            first = B.BPE(merges).decode(ids[:ids.tolist().index(B.EOS)].tolist())
            self.assertTrue(first.startswith("# "), first[:40])


@unittest.skipIf(np is None, "numpy yok")
class NetBpeTest(unittest.TestCase):
    def test_generate_many_with_tiny_random_bpe_net(self):
        from nexus.neural.net import Net, config_bytes
        rng = np.random.default_rng(0)
        d, L, V, ctx = 16, 1, B.FIRST_MERGE + 4, 64
        P = {"tok_emb": rng.standard_normal((V, d)) * 0.02, "pos_emb": rng.standard_normal((ctx, d)) * 0.01,
             "lnf_g": np.ones(d), "lnf_b": np.zeros(d)}
        pre = "h0."
        P.update({pre + "ln1_g": np.ones(d), pre + "ln1_b": np.zeros(d), pre + "qkv_w": rng.standard_normal((d, 3 * d)),
                  pre + "qkv_b": np.zeros(3 * d), pre + "proj_w": rng.standard_normal((d, d)), pre + "proj_b": np.zeros(d),
                  pre + "ln2_g": np.ones(d), pre + "ln2_b": np.zeros(d), pre + "fc_w": rng.standard_normal((d, 4 * d)),
                  pre + "fc_b": np.zeros(4 * d), pre + "out_w": rng.standard_normal((4 * d, d)), pre + "out_b": np.zeros(d)})
        cfg = {"kind": "lm", "d": d, "n_layer": L, "n_head": 2, "ctx": ctx, "tokenizer": "bpe",
               "bpe_merges": [[B.BYTE0 + ord("a"), B.BYTE0 + ord("b")]] * 4, "steps": 5}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "nexus-code.npz")
            arrs = {k: np.asarray(v, np.float16) for k, v in P.items()}
            arrs["config"] = config_bytes(cfg)
            np.savez(path, **arrs)
            net = Net(path)
            outs = net.generate_many("# x (Python)\n", [0.5, 1.0, 0.0], max_new=20, seed=3)
            self.assertEqual(len(outs), 3)
            x = rng.standard_normal((1, 3, d)).astype(np.float32)
            self.assertTrue(np.allclose(net._lin(x, "h0.qkv_w"), x @ net.p["h0.qkv_w"], atol=1e-3))
            # tek aday üretimi de aynı ağda çalışır (KV önbelleksiz/önbellekli yollar tutarlı)
            self.assertIsInstance(net.generate("ab", max_new=5, seed=1), str)


if __name__ == "__main__":
    unittest.main()
