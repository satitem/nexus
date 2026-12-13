"""nexus/neural (numpy çıkarım), tools/sinir_veri.py ve tools/sinir_egit.py testleri.

Ağırlıklar burada küçük ve rastgele kurulur (eğitilmiş ağ gerekmez); JAX gerektiren
eşitlik testi yalnızca JAX kuruluysa, PyTorch eşitlik testi yalnızca PyTorch kuruluysa koşar.
"""

from __future__ import annotations

import os
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None

try:
    import jax  # noqa: F401
    HAVE_JAX = True
except Exception:
    HAVE_JAX = False

try:
    import torch  # noqa: F401
    HAVE_TORCH = True
except Exception:
    HAVE_TORCH = False

from nexus import neural as NN  # noqa: E402

TINY = {"d": 32, "n_layer": 2, "n_head": 2}


def _tiny_weights(folder: Path, key: str, vocab, labels=None, steps: int = 7):
    import sinir_egit as E
    spec = NN.NETS[key]
    cfg = {"name": key, "kind": spec.kind, "ctx": spec.ctx if spec.kind == "cls" else 64, "batch": 2,
           **TINY, "vocab": vocab}
    if spec.kind == "cls":
        cfg["labels"] = labels
    P = E.init_params(cfg, seed=3)
    E.export(folder / f"{key}.npz", cfg, P, steps, 1.25)
    return cfg, P


VOCAB = [""] + list(" abcçdefgğhıijklmnoöprsştuüvyzAİKÜ.,'")
LABELS = ["kırmızı", "küp", "masa", NN.NONE_LABEL]


@unittest.skipIf(np is None, "numpy yok")
class NetTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.cfg_lm, cls.P_lm = _tiny_weights(cls.dir, "nexus-core", VOCAB)
        _tiny_weights(cls.dir, "nexus-code", VOCAB)
        cls.cfg_cls, cls.P_cls = _tiny_weights(cls.dir, "nexus-3d", VOCAB, LABELS)

    @classmethod
    def tearDownClass(cls) -> None:
        NN.reset()
        cls.tmp.cleanup()

    def test_load_and_codec(self) -> None:
        from nexus.neural.net import Net
        net = Net(str(self.dir / "nexus-core.npz"))
        self.assertEqual(net.kind, "lm")
        self.assertEqual(net.steps, 7)
        self.assertEqual(net.n_params, sum(v.size for v in self.P_lm.values()))
        self.assertEqual(net.decode(net.encode("ankara küp")), "ankara küp")
        self.assertEqual(net.encode("§"), [0])           # bilinmeyen karakter -> 0

    def test_kv_cache_matches_full_forward(self) -> None:
        from nexus.neural.net import Net
        net = Net(str(self.dir / "nexus-core.npz"))
        got = net.generate("ankara", max_new=80, temperature=0)   # bağlam (64) dolar: yeniden doldurma da sınanır
        ids, out = net.encode("ankara"), []
        hist = list(ids)
        for _ in range(80):
            ctx = hist[-(net.ctx // 2):] if len(hist) > net.ctx else hist
            lg = net.lm_logits(ctx)[-1].astype("float64")
            lg[0] = -1e9
            out.append(int(lg.argmax()))
            hist.append(out[-1])
        self.assertEqual(got[:30], net.decode(out)[:30])
        self.assertEqual(len(got), 80)

    def test_classifier_probs(self) -> None:
        from nexus.neural.net import Net
        net = Net(str(self.dir / "nexus-3d.npz"))
        p = net.cls_probs(["kırmızı", "küp", "x", ""])
        self.assertEqual(p.shape, (4, len(LABELS)))
        self.assertTrue(np.allclose(p.sum(1), 1.0, atol=1e-5))

    def test_registry_with_weights(self) -> None:
        old = os.environ.get("NEXUS_SINIR")
        os.environ["NEXUS_SINIR"] = str(self.dir)
        NN.reset()
        try:
            self.assertIsNotNone(NN.get("nexus-core"))
            self.assertIsNone(NN.get("nexus-mini"))
            st = NN.status()
            self.assertIn("**yüklü**", st)
            self.assertIn("ağırlık dosyası yok", st)
            d = NN.define("nexus-core", "istanbul")
            if d is not None:
                self.assertTrue(d.startswith("İstanbul"))
            self.assertIsNone(NN.define("nexus-code", "istanbul"))   # kod ağı tanım yazmaz
            self.assertIsNone(NN.define("nexus-3d", "istanbul"))
            self.assertTrue(NN.continue_text("nexus-core", "ankara").startswith("ankara"))
            rows = NN.explain_words("nexus-3d", ["kırmzı", "küp"])
            self.assertEqual(len(rows), 2)
            self.assertIn(rows[0][1], LABELS)
            self.assertIn("parametre", NN.footer("nexus-core"))
            # Aynı istem aynı taslağı verir (tohum istemden türetilir).
            self.assertEqual(NN.continue_text("nexus-core", "ev"), NN.continue_text("nexus-core", "ev"))
        finally:
            if old is None:
                os.environ.pop("NEXUS_SINIR", None)
            else:
                os.environ["NEXUS_SINIR"] = old
            NN.reset()

    def test_engine_commands(self) -> None:
        from nexus.answer import AnswerEngine
        from nexus.models import get_model
        old = os.environ.get("NEXUS_SINIR")
        os.environ["NEXUS_SINIR"] = str(self.dir)
        NN.reset()
        try:
            e = AnswerEngine(get_model("nexus-core"))
            self.assertIn("nexus sinir ağları", e.answer("/sinir"))
            r = e.answer_ex("/sinir yaz ankara")
            self.assertEqual(r.source, "sinir")
            self.assertIn("```text", r.text)
            self.assertIn("kelime ağı yok", e.answer("/sinir eşle küp"))
            t = AnswerEngine(get_model("nexus-3d"))
            self.assertIn("kelime eşleme", t.answer("/sinir eşle kırmzı küp"))
            self.assertIn("Kullanım", e.answer("/sinir bilinmeyen"))
        finally:
            if old is None:
                os.environ.pop("NEXUS_SINIR", None)
            else:
                os.environ["NEXUS_SINIR"] = old
            NN.reset()


class NoWeightsTest(unittest.TestCase):
    def test_absent_weights_change_nothing(self) -> None:
        old = os.environ.get("NEXUS_SINIR")
        with tempfile.TemporaryDirectory() as d:
            os.environ["NEXUS_SINIR"] = d
            NN.reset()
            try:
                for key in NN.all_keys():
                    self.assertIsNone(NN.get(key))
                self.assertIsNone(NN.define("nexus-core", "ankara"))
                self.assertEqual(NN.normalize("nexus-3d", ["kırmzı"]), {})
                self.assertIsNone(NN.code_draft("nexus-code", "json oku"))
                self.assertIn("_yok_", NN.status())
            finally:
                if old is None:
                    os.environ.pop("NEXUS_SINIR", None)
                else:
                    os.environ["NEXUS_SINIR"] = old
                NN.reset()

    def test_specs(self) -> None:
        from nexus.models import MODELS
        self.assertEqual(set(NN.NETS), {m.key for m in MODELS})       # her modelin kendi ağı
        self.assertEqual(NN.TARGET_STEPS, 10_000_000)
        self.assertEqual({s.kind for s in NN.NETS.values()}, {"lm", "cls"})

    def test_code_draft_prompt_in_language(self) -> None:
        """code_draft(lang=...) istemi eğitim verisi biçimindedir: "<yorum> <istek> (<Dil>)"."""
        from nexus import langs

        class FakeLM:
            kind = "lm"
            prompts: list = []

            def generate(self, prompt, max_new=240, temperature=0.8, top_k=20, seed=None, stop=None, min_chars=0):
                FakeLM.prompts.append((prompt, tuple(stop or ())))
                return (":- initialization(main, main).\n\nkuyruk([]).\nmain :- kuyruk(Q), "
                        "format(\"~w~n\", [Q]), halt.\n\n% ")

        NN.reset()
        NN._cache["nexus-code"] = FakeLM()
        try:
            prolog = langs.get("prolog")
            code = NN.code_draft("nexus-code", "kuyruk yapısı", lang=prolog)
            self.assertEqual(FakeLM.prompts[-1][0], "% kuyruk yapısı (Prolog)\n")
            self.assertIn("\n\n% ", FakeLM.prompts[-1][1])
            self.assertTrue(code.startswith("% kuyruk yapısı (Prolog)\n:- initialization"))
            self.assertFalse(code.endswith("% "))                     # durdurma dizgesi kırpılır
            code = NN.code_draft("nexus-code", "json oku", lang=langs.get("python"))
            self.assertEqual(FakeLM.prompts[-1][0], "# json oku\ndef ")   # Python: eski biçim
            self.assertIsNone(NN.code_draft("nexus-core", "json oku", lang=prolog))
        finally:
            NN.reset()

    def test_unknown_task_gets_language_draft(self) -> None:
        """nexus-code'da hazır örneği olmayan dilli istek, o dilde sinir ağı taslağı alır."""
        from nexus.answer import AnswerEngine
        from nexus.models import get_model

        class FakeLM:
            kind = "lm"
            n_params, steps = 10_844_160, 700_000

            def generate(self, prompt, max_new=240, temperature=0.8, top_k=20, seed=None, stop=None, min_chars=0):
                return ('package main\n\nimport "core:fmt"\n\nmain :: proc() {\n'
                        '    tahta: [8][8]u8\n    fmt.println(len(tahta))\n}\n')

        NN.reset()
        NN._cache["nexus-code"] = FakeLM()
        try:
            text = AnswerEngine(get_model("nexus-code")).answer("odin dilinde satranç motoru yaz")
            self.assertIn("hazır bir örneğim yok", text)
            self.assertIn("Sinir ağı taslağı", text)
            self.assertIn("```odin", text)
            text = AnswerEngine(get_model("nexus-core")).answer("odin dilinde satranç motoru yaz")
            self.assertNotIn("Sinir ağı taslağı", text)                # yalnızca nexus-code
        finally:
            NN.reset()

    def test_draft_gate_rejects_wrong_language_and_memorized(self) -> None:
        """Bilinmeyen işte ağ başka dile kayarsa ya da paketteki başka bir örneği aynen yazarsa
        taslak gösterilmez (Colab'da 700k adımlık ağ "Rust yığın" isteğine Swift yazdı)."""
        from nexus import langs

        swift = ('struct Player {\n    var name: String\n    var score: Int\n\n'
                 '    init(name: String, score: Int) {\n        self.name = name\n    }\n\n'
                 '    func describe() -> String {\n        return "\\(name)"\n    }\n}\n'
                 'let player = Player(name: "Ada", score: 36)\nprint(player.describe())\n')
        haskell_primes = langs.get("haskell").snippets["primes"]

        class FakeLM:
            kind = "lm"
            out = ""
            calls = 0

            def generate(self, prompt, max_new=240, temperature=0.8, top_k=20, seed=None, stop=None, min_chars=0):
                FakeLM.calls += 1
                return FakeLM.out

        NN.reset()
        NN._cache["nexus-code"] = FakeLM()
        try:
            FakeLM.out, FakeLM.calls = swift, 0
            self.assertIsNone(NN.code_draft("nexus-code", "Yığın veri yapısı", lang=langs.get("rust")))
            self.assertEqual(FakeLM.calls, 3)                          # 3 tohum denendi
            self.assertIsNotNone(NN.code_draft("nexus-code", "Oyuncu", lang=langs.get("swift")))
            FakeLM.out = haskell_primes
            self.assertIsNone(NN.code_draft("nexus-code", "Satranç tahtası", lang=langs.get("haskell")))
        finally:
            NN.reset()

    def test_normalize_uses_net(self) -> None:
        """normalize() ağın olasılıklarını gerçekten kullanır (eskiden tanımsız değişken yüzünden
        hata sessizce yutulup hep {} dönüyordu)."""
        class FakeNet:
            kind = "cls"
            labels = [NN.NONE_LABEL, "kırmızı", "küp"]
            seen = []

            def cls_probs(self, words):
                FakeNet.seen = list(words)
                return np.array([[0.05, 0.9, 0.05] if w.startswith("k") and "rm" in w else [0.9, 0.05, 0.05]
                                 for w in words], dtype=np.float32)

        NN.reset()
        NN._cache["nexus-video"] = FakeNet()
        try:
            self.assertEqual(NN.normalize("nexus-video", ["kırmzı", "deniz"]), {"kırmzı": "kırmızı"})
            self.assertEqual(FakeNet.seen, ["kirmzi", "deniz"])          # video girdisi ASCII'ye katlanır
        finally:
            NN.reset()

    def test_apply_mapping_folded(self) -> None:
        m = {"kirmzi": "kırmızı", "kübü": "küp"}
        self.assertEqual(NN.apply_mapping("Kırmzı kübü yap", m), "kırmızı küp yap")
        self.assertEqual(NN.apply_mapping("kirmzi kubu", m), "kırmızı küp")
        self.assertEqual(NN.apply_mapping("kırmızıdır", m), "kırmızıdır")     # kelime içi değişmez
        self.assertEqual(NN.apply_mapping("aynen", {}), "aynen")


@unittest.skipIf(np is None, "numpy yok")
class TrainingToolsTest(unittest.TestCase):
    def test_vocab_and_encoding(self) -> None:
        import sinir_egit as E
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.txt"
            p.write_text("aaa bb ç\nİstanbul ğ", encoding="utf-8")
            vocab = E.build_vocab(p)
            self.assertEqual(vocab[0], "")
            self.assertEqual(vocab[1], "a")
            ids = E.encode_text(p, vocab)
            self.assertEqual("".join(vocab[i] for i in ids), "aaa bb ç\nİstanbul ğ")
            self.assertEqual(len(E.encode_text(p, vocab, max_chars=5)), 5)

    def test_words_and_checkpoint_roundtrip(self) -> None:
        import sinir_egit as E
        from nexus.neural.net import Net
        with tempfile.TemporaryDirectory() as d:
            tsv = Path(d) / "w.tsv"
            tsv.write_text("kırmzı\tkırmızı\nküpü\tküp\nev\t<yok>\nbozuk\n", encoding="utf-8")
            X, Y, vocab, labels = E.load_words(tsv, 32)
            self.assertEqual(labels[-1], NN.NONE_LABEL)
            self.assertEqual(X.shape, (3, 32))
            self.assertEqual(labels[Y[0]], "kırmızı")
            cfg = {"name": "nexus-3d", "kind": "cls", "ctx": 32, "batch": 4, **TINY, "vocab": vocab,
                   "labels": labels}
            P = E.init_params(cfg, 1)
            st = {"p": P, "m": {k: v * 0 for k, v in P.items()}, "v": {k: v * 0 for k, v in P.items()},
                  "step": 42, "key": np.array([0, 9], np.uint32)}
            ck = Path(d) / "nexus-3d.ckpt.npz"
            E.save_ckpt(ck, cfg, st)
            cfg2, st2 = E.load_ckpt(ck)
            self.assertEqual(st2["step"], 42)
            self.assertEqual(cfg2["labels"], labels)
            self.assertTrue(np.array_equal(st2["p"]["head_w"], P["head_w"]))
            self.assertEqual(E.find_ckpt("nexus-3d", [d]), ck)
            E.export(Path(d) / "nexus-3d.npz", cfg, P, 42, 0.5)
            net = Net(str(Path(d) / "nexus-3d.npz"))
            self.assertEqual((net.steps, net.cfg["loss"]), (42, 0.5))

    def test_word_data_generation(self) -> None:
        import sinir_veri as SV
        l3 = SV.labels_3d()
        lv = SV.labels_video()
        for w in ("küp", "kırmızı", "masa", "silindir"):
            self.assertIn(w, l3)
        self.assertIn("kup", lv)
        self.assertGreater(len(l3), 300)
        self.assertGreater(len(lv), 300)
        rng = random.Random(1)
        self.assertEqual(SV._suffix("küp", random.Random(5))[:3], "küp")
        self.assertIn(SV._harmony("kitap"), [(True, False)])
        self.assertIn(SV._harmony("göz"), [(False, True)])
        v = [SV._variant("kırmızı", rng) for _ in range(50)]
        self.assertTrue(all(0 < len(x) <= 31 for x in v))
        self.assertGreater(len(set(v)), 10)


@unittest.skipUnless(HAVE_JAX and np is not None, "JAX kurulu değil")
class JaxParityTest(unittest.TestCase):
    def test_jax_matches_numpy_and_trains(self) -> None:
        import jax.numpy as jnp
        import sinir_egit as E
        from nexus.neural.net import Net
        with tempfile.TemporaryDirectory() as d:
            for key, labels in (("nexus-core", None), ("nexus-3d", LABELS)):
                cfg, P = _tiny_weights(Path(d), key, VOCAB, labels)
                net = Net(str(Path(d) / f"{key}.npz"))
                fwd = E.make_forward(net.cfg)
                Pj = {k: jnp.asarray(v) for k, v in net.p.items()}
                if net.kind == "lm":
                    ids = net.encode("ankara küp")
                    diff = np.abs(np.asarray(fwd(Pj, jnp.asarray([ids], jnp.int32)))[0] - net.lm_logits(ids)).max()
                else:
                    x = net.encode_words(["kırmızı", "küp"])
                    import jax
                    diff = np.abs(np.asarray(jax.nn.softmax(fwd(Pj, jnp.asarray(x, jnp.int32)), -1))
                                  - net.cls_probs(["kırmızı", "küp"])).max()
                self.assertLess(float(diff), 1e-4)
            # Küçük bir eğitim: kayıp düşmeli.
            text = ("ankara türkiye'nin başkentidir. " * 200)
            (Path(d) / "veri").mkdir()
            (Path(d) / "veri" / "wiki.txt").write_text(text, encoding="utf-8")
            rc = E.main(["--veri", str(Path(d) / "veri"), "--cikti", str(Path(d) / "out"), "--modeller",
                         "nexus-core", "--kucuk", "--adim", "60", "--parca", "20", "--log-saniye", "0"])
            self.assertEqual(rc, 0)
            net = Net(str(Path(d) / "out" / "nexus-core.npz"))
            self.assertEqual(net.steps, 60)
            self.assertLess(net.cfg["loss"], 3.0)
            # Devam: 60 adımlık denetim noktasından 80'e.
            E.main(["--veri", str(Path(d) / "veri"), "--cikti", str(Path(d) / "out"), "--modeller",
                    "nexus-core", "--kucuk", "--adim", "80", "--parca", "20", "--log-saniye", "0"])
            self.assertEqual(Net(str(Path(d) / "out" / "nexus-core.npz")).steps, 80)


@unittest.skipUnless(HAVE_TORCH and np is not None, "PyTorch kurulu değil")
class TorchParityTest(unittest.TestCase):
    def test_torch_matches_numpy_trains_and_resumes(self) -> None:
        import torch
        import sinir_egit as E
        import sinir_egit_torch as T
        from nexus.neural.net import Net
        with tempfile.TemporaryDirectory() as d:
            for key, labels in (("nexus-core", None), ("nexus-3d", LABELS)):
                cfg, P = _tiny_weights(Path(d), key, VOCAB, labels)
                net = Net(str(Path(d) / f"{key}.npz"))
                Pt = {k: torch.tensor(v) for k, v in net.p.items()}
                with torch.no_grad():
                    if net.kind == "lm":
                        ids = net.encode("ankara küp")
                        out = T.forward(Pt, torch.tensor([ids]), net.cfg)[0].numpy()
                        diff = np.abs(out - net.lm_logits(ids)).max()
                    else:
                        x = net.encode_words(["kırmızı", "küp", "masa"])
                        out = torch.softmax(T.forward(Pt, torch.tensor(x), net.cfg), -1).numpy()
                        diff = np.abs(out - net.cls_probs(["kırmızı", "küp", "masa"])).max()
                self.assertLess(float(diff), 1e-4)
            # Küçük eğitim (işlemcide): kayıp düşmeli, dosyalar JAX biçiminde olmalı.
            veri, out = Path(d) / "veri", Path(d) / "out"
            veri.mkdir()
            (veri / "wiki.txt").write_text("ankara türkiye'nin başkentidir. " * 200, encoding="utf-8")
            args = ["--veri", str(veri), "--cikti", str(out), "--modeller", "nexus-core", "--kucuk",
                    "--log-saniye", "0", "--cihaz", "cpu"]
            self.assertEqual(T.main(args + ["--adim", "60"]), 0)
            net = Net(str(out / "nexus-core.npz"))
            self.assertEqual(net.steps, 60)
            self.assertLess(net.cfg["loss"], 3.0)
            cfg, st = E.load_ckpt(out / "ckpt" / "nexus-core.ckpt.npz")
            self.assertEqual(st["step"], 60)
            self.assertGreater(float(np.abs(st["v"]["tok_emb"]).sum()), 0.0)
            # Devam: 60 adımlık denetim noktasından 80'e; nexus klasörüne kurulum (--kur).
            os.environ["NEXUS_SINIR"] = str(Path(d) / "kurulu")
            try:
                T.main(args + ["--adim", "80", "--kur"])
            finally:
                del os.environ["NEXUS_SINIR"]
            self.assertEqual(Net(str(out / "nexus-core.npz")).steps, 80)
            self.assertEqual(Net(str(Path(d) / "kurulu" / "nexus-core.npz")).steps, 80)


if __name__ == "__main__":
    unittest.main()
