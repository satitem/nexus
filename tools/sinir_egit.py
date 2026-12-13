#!/usr/bin/env python3
"""tools/sinir_egit.py — nexus'un sinir ağlarını sıfırdan eğitir (JAX: TPU, GPU ya da CPU).

Her nexus modelinin kendi ağı vardır (nexus/neural/__init__.py · NETS): beş karakter düzeyinde
dil modeli (mini, core, deep, code, musix) ve iki kelime sınıflandırıcı (video, 3d). Hepsi ~10,8 milyon
parametre (d=384, 6 katman, 6 baş). Hiçbir hazır ağırlık kullanılmaz; başlangıç rastgeledir.

Ezber koruması: veri klasöründe `<veri>-sinama.txt` varsa (ör. musix-sinama.txt; eğitimde hiç
görülmeyen eserler) her `--sinama-adim` adımda sınama kaybı ölçülür ve `<model>.npz` olarak
yalnızca sınamada EN İYİ ağırlıklar yazılır. Böylece hedef adım ezber noktasını çok aşsa da
nexus'un kullandığı ağ bozulmaz (denetim noktası yine son adımdan devam eder). Verisi olmayan
ağlar atlanır.

Hız için:
  * her model ayrı bir hızlandırıcı çekirdeğine yerleşir (TPU v5e-8: 8 çekirdek -> 6 ağ aynı anda)
  * eğitim verisi çekirdeğin belleğine bir kez konur, yığınlar orada rastgele seçilir
  * `--parca` adım tek bir jit çağrısında (lax.scan) koşar; TPU'da matris çarpımları bfloat16

Kaldığı yerden devam: `--cikti/ckpt/<model>.ckpt.npz` ya da `--devam` klasörlerindeki en ileri
denetim noktası yüklenir (Kaggle'da önceki sürümün çıktısını girdi olarak ekle). `--sure-saat`
dolunca ya da durdurulunca (Ctrl+C, Colab "Yürütmeyi kes") kaydedip çıkar; hedef adıma (varsayılan
10.000.000) ulaşan ağ durur.

Çıktı: `--cikti/<model>.npz` (nexus'un yüklediği float16 ağırlıklar) + `ckpt/` + `gunluk.csv`.

Örnek:
    python tools/sinir_egit.py --veri sinir-veri --cikti sinir-cikti --sure-saat 8.3
    python tools/sinir_egit.py --veri sv --cikti so --kucuk --adim 300 --modeller nexus-core,nexus-3d
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nexus.neural import ARCH, NETS, NONE_LABEL, TARGET_STEPS  # noqa: E402
from nexus.neural.bpe import FIRST_MERGE  # noqa: E402
from nexus.neural.net import config_bytes  # noqa: E402

TINY = {"d": 64, "n_layer": 2, "n_head": 2}


# ------------------------------------------------------------------ veri
def _read_chunks(path: Path, size: int = 32 << 20):
    with open(path, "r", encoding="utf-8") as f:
        while True:
            s = f.read(size)
            if not s:
                return
            yield s


def build_vocab(path: Path, max_size: int = 256) -> List[str]:
    """En sık karakterler; 0. sıra boş (dolgu / bilinmeyen)."""
    counts = np.zeros(0x30000, dtype=np.int64)
    for s in _read_chunks(path):
        cp = np.frombuffer(s.encode("utf-32-le"), dtype=np.uint32)
        cp = cp[cp < counts.shape[0]]
        counts += np.bincount(cp, minlength=counts.shape[0])
    order = [int(i) for i in np.argsort(-counts, kind="stable") if counts[i] > 0]
    return [""] + [chr(i) for i in order[: max_size - 1]]


def encode_text(path: Path, vocab: List[str], max_chars: int = 0) -> np.ndarray:
    table = np.zeros(0x30000, dtype=np.uint8)
    for i, ch in enumerate(vocab):
        if i and ord(ch) < table.shape[0]:
            table[ord(ch)] = i
    parts, n = [], 0
    for s in _read_chunks(path):
        cp = np.frombuffer(s.encode("utf-32-le"), dtype=np.uint32)
        ids = table[np.minimum(cp, table.shape[0] - 1)]
        parts.append(ids)
        n += ids.shape[0]
        if max_chars and n >= max_chars:
            break
    arr = np.concatenate(parts) if parts else np.zeros(1, np.uint8)
    return arr[:max_chars] if max_chars else arr


def load_words(path: Path, ctx: int, vocab: Optional[List[str]] = None,
               labels: Optional[List[str]] = None) -> Tuple[np.ndarray, np.ndarray, List[str], List[str]]:
    pairs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            w, _, lbl = line.rstrip("\n").partition("\t")
            if w and lbl:
                pairs.append((w[:ctx], lbl))
    if vocab is None:
        chars: Dict[str, int] = {}
        for w, _ in pairs:
            for ch in w:
                chars[ch] = chars.get(ch, 0) + 1
        vocab = [""] + [c for c, _ in sorted(chars.items(), key=lambda kv: (-kv[1], kv[0]))][:255]
    if labels is None:
        labels = sorted({l for _, l in pairs if l != NONE_LABEL}) + [NONE_LABEL]
    stoi = {ch: i for i, ch in enumerate(vocab) if i}
    lid = {l: i for i, l in enumerate(labels)}
    keep = [(w, l) for w, l in pairs if l in lid]
    X = np.zeros((len(keep), ctx), dtype=np.uint8)
    Y = np.zeros(len(keep), dtype=np.int32)
    for i, (w, l) in enumerate(keep):
        ids = [stoi.get(ch, 0) for ch in w]
        X[i, : len(ids)] = ids
        Y[i] = lid[l]
    return X, Y, vocab, labels


# ------------------------------------------------------------------ parametreler
def init_params(cfg: dict, seed: int) -> Dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    d, L, ctx = cfg["d"], cfg["n_layer"], cfg["ctx"]
    V = int(cfg.get("vocab_size") or len(cfg["vocab"]))
    std, pstd = 0.02, 0.02 / math.sqrt(2 * L)

    def n(*shape, sd=std):
        return (rng.standard_normal(shape) * sd).astype(np.float32)

    z = lambda *s: np.zeros(s, np.float32)  # noqa: E731
    o = lambda *s: np.ones(s, np.float32)  # noqa: E731
    P = {"tok_emb": n(V, d), "pos_emb": n(ctx, d, sd=0.01), "lnf_g": o(d), "lnf_b": z(d)}
    for l in range(L):
        pre = "h%d." % l
        P.update({pre + "ln1_g": o(d), pre + "ln1_b": z(d), pre + "qkv_w": n(d, 3 * d), pre + "qkv_b": z(3 * d),
                  pre + "proj_w": n(d, d, sd=pstd), pre + "proj_b": z(d), pre + "ln2_g": o(d), pre + "ln2_b": z(d),
                  pre + "fc_w": n(d, 4 * d), pre + "fc_b": z(4 * d), pre + "out_w": n(4 * d, d, sd=pstd),
                  pre + "out_b": z(d)})
    if cfg["kind"] == "cls":
        P["head_w"] = n(d, len(cfg["labels"]))
        P["head_b"] = z(len(cfg["labels"]))
    return P


def n_params(P: Dict[str, np.ndarray]) -> int:
    return int(sum(v.size for v in P.values()))


# ------------------------------------------------------------------ JAX modeli
def make_forward(cfg: dict, dtype_name: str = "f32"):
    """Ağın ileri geçişi (JAX): forward(P, x[int32 B,T]) -> logitler. numpy sürümü: nexus/neural/net.py."""
    import jax
    import jax.numpy as jnp

    f32 = jnp.float32
    dtype = jnp.bfloat16 if dtype_name == "bf16" else f32
    d, L, H = cfg["d"], cfg["n_layer"], cfg["n_head"]
    hd = d // H
    kind = cfg["kind"]

    def mm(a, w):
        return jnp.dot(a.astype(dtype), w.astype(dtype), preferred_element_type=f32)

    def ln(x, g, b):
        mu = x.mean(-1, keepdims=True)
        var = ((x - mu) ** 2).mean(-1, keepdims=True)
        return (x - mu) * jax.lax.rsqrt(var + 1e-5) * g + b

    def gelu(x):
        return 0.5 * x * (1.0 + jnp.tanh(0.7978845608028654 * (x + 0.044715 * x * x * x)))

    def block(P, x, l, mask):
        pre = "h%d." % l
        b, t, _ = x.shape
        h = ln(x, P[pre + "ln1_g"], P[pre + "ln1_b"])
        qkv = mm(h, P[pre + "qkv_w"]) + P[pre + "qkv_b"]
        q, k, v = jnp.split(qkv, 3, axis=-1)
        q = q.reshape(b, t, H, hd).transpose(0, 2, 1, 3)
        k = k.reshape(b, t, H, hd).transpose(0, 2, 1, 3)
        v = v.reshape(b, t, H, hd).transpose(0, 2, 1, 3)
        att = jnp.einsum("bhqd,bhkd->bhqk", q.astype(dtype), k.astype(dtype),
                         preferred_element_type=f32) * (1.0 / math.sqrt(hd)) + mask
        att = jax.nn.softmax(att, axis=-1)
        y = jnp.einsum("bhqk,bhkd->bhqd", att.astype(dtype), v.astype(dtype), preferred_element_type=f32)
        y = y.transpose(0, 2, 1, 3).reshape(b, t, d)
        x = x + mm(y, P[pre + "proj_w"]) + P[pre + "proj_b"]
        h = ln(x, P[pre + "ln2_g"], P[pre + "ln2_b"])
        return x + mm(gelu(mm(h, P[pre + "fc_w"]) + P[pre + "fc_b"]), P[pre + "out_w"]) + P[pre + "out_b"]

    remat = bool(cfg.get("remat"))

    def run_block(P, h, l, mask):
        if remat:      # büyük ağ: geri yayılımda dikkat matrisleri saklanmaz, yeniden hesaplanır
            f = jax.checkpoint(lambda P_, h_, m_: block(P_, h_, l, m_),
                               policy=jax.checkpoint_policies.dots_with_no_batch_dims_saveable)
            return f(P, h, mask)
        return block(P, h, l, mask)

    def forward(P, x):
        b, t = x.shape
        h = P["tok_emb"][x] + P["pos_emb"][:t]
        if kind == "lm":
            mask = jnp.triu(jnp.full((t, t), -1e9, f32), 1)[None, None]
        else:
            keep = x != 0
            mask = jnp.where(keep, 0.0, -1e9).astype(f32)[:, None, None, :]
        for l in range(L):
            h = run_block(P, h, l, mask)
        h = ln(h, P["lnf_g"], P["lnf_b"])
        if kind == "lm":
            return mm(h, P["tok_emb"].T)
        w = keep.astype(f32)[..., None]
        pooled = (h * w).sum(1) / jnp.maximum(w.sum(1), 1.0)
        return mm(pooled, P["head_w"]) + P["head_b"]

    return forward


def make_chunk(cfg: dict, dtype_name: str, K: int):
    """K eğitim adımını tek jit çağrısında koşan fonksiyon: (durum, veri) -> (durum, ort. kayıp)."""
    import jax
    import jax.numpy as jnp

    f32 = jnp.float32
    T, B = cfg["ctx"], cfg["batch"]
    kind = cfg["kind"]
    peak, warm, total, wd = cfg["lr"], cfg["warmup"], cfg["total_steps"], cfg["weight_decay"]
    forward = make_forward(cfg, dtype_name)

    def loss_fn(P, x, y):
        logits = forward(P, x)
        # log_softmax'ı ayrıca saklamadan: logsumexp - hedef logit (büyük sözlükte bellek yarıya iner)
        nll = jax.nn.logsumexp(logits, axis=-1) - jnp.take_along_axis(logits, y[..., None], axis=-1)[..., 0]
        if kind == "lm":
            m = (y != 0).astype(f32)
            return (nll * m).sum() / jnp.maximum(m.sum(), 1.0)
        return nll.mean()

    rec = int(cfg.get("rec") or 0)

    def sample(key, data):
        if kind == "lm" and rec:                    # sabit uzunluklu kayıtlar: pencere kayıt başında
            idx = jax.random.randint(key, (B,), 0, data.shape[0] // rec)
            starts = idx * rec
            seq = jax.vmap(lambda s: jax.lax.dynamic_slice(data, (s,), (T + 1,)))(starts).astype(jnp.int32)
            return seq[:, :-1], seq[:, 1:]
        if kind == "lm":
            starts = jax.random.randint(key, (B,), 0, data.shape[0] - T - 1)
            seq = jax.vmap(lambda s: jax.lax.dynamic_slice(data, (s,), (T + 1,)))(starts).astype(jnp.int32)
            return seq[:, :-1], seq[:, 1:]
        X, Y = data
        idx = jax.random.randint(key, (B,), 0, X.shape[0])
        return X[idx].astype(jnp.int32), Y[idx]

    def lr_at(step):
        s = step.astype(f32)
        w = jnp.minimum(1.0, (s + 1.0) / warm)
        prog = jnp.clip((s - warm) / max(total - warm, 1), 0.0, 1.0)
        return peak * w * (0.1 + 0.9 * 0.5 * (1.0 + jnp.cos(jnp.pi * prog)))

    def train_step(state, data):
        P, m, v, step, key = state["p"], state["m"], state["v"], state["step"], state["key"]
        key, sk = jax.random.split(key)
        x, y = sample(sk, data)
        loss, g = jax.value_and_grad(loss_fn)(P, x, y)
        gn = jnp.sqrt(sum(jnp.sum(t * t) for t in jax.tree_util.tree_leaves(g)))
        scale = jnp.minimum(1.0, 1.0 / (gn + 1e-6))
        lr = lr_at(step)
        t = (step + 1).astype(f32)
        b1, b2 = 0.9, 0.95
        c1, c2 = 1.0 - b1 ** t, 1.0 - b2 ** t
        nP, nm, nv = {}, {}, {}
        for k in P:
            gk = g[k] * scale
            mk = b1 * m[k] + (1.0 - b1) * gk
            vk = b2 * v[k] + (1.0 - b2) * gk * gk
            upd = (mk / c1) / (jnp.sqrt(vk / c2) + 1e-8)
            if P[k].ndim >= 2:
                upd = upd + wd * P[k]
            nP[k], nm[k], nv[k] = P[k] - lr * upd, mk, vk
        return {"p": nP, "m": nm, "v": nv, "step": step + 1, "key": key}, loss

    def chunk(state, data):
        def body(st, _):
            return train_step(st, data)
        state, losses = jax.lax.scan(body, state, None, length=K)
        return state, losses.mean()

    return jax.jit(chunk, donate_argnums=(0,))


def val_windows(val: np.ndarray, ctx: int, n: int = 256, rec: int = 0) -> Tuple[np.ndarray, np.ndarray]:
    """Sınama metninden eşit aralıklı, sabit pencereler (her ölçümde aynı).
    `rec` verilirse (sabit uzunluklu kayıtlar) pencereler kayıt başlarından alınır."""
    if rec:
        k = int(val.shape[0]) // rec
        if k <= 0 or ctx + 1 > rec:
            return np.zeros((0, ctx), np.int32), np.zeros((0, ctx), np.int32)
        starts = np.unique(np.linspace(0, k - 1, min(n, k)).astype(np.int64)) * rec
        seq = np.stack([val[s:s + ctx + 1] for s in starts]).astype(np.int32)
        return seq[:, :-1], seq[:, 1:]
    span = int(val.shape[0]) - ctx - 1
    if span <= 0:
        return np.zeros((0, ctx), np.int32), np.zeros((0, ctx), np.int32)
    n = max(1, min(n, span // max(1, ctx // 2)))
    starts = np.linspace(0, span, n).astype(np.int64)
    seq = np.stack([val[s:s + ctx + 1] for s in starts]).astype(np.int32)
    return seq[:, :-1], seq[:, 1:]


def make_eval(cfg: dict, dtype_name: str):
    """Sınama kaybı: eval(P, x, y) -> maskeli ortalama karakter kaybı (yalnızca dil modelleri)."""
    import jax
    import jax.numpy as jnp
    forward = make_forward(cfg, dtype_name)

    def ev(P, x, y):
        logp = jax.nn.log_softmax(forward(P, x).astype(jnp.float32), axis=-1)
        nll = -jnp.take_along_axis(logp, y[..., None], axis=-1)[..., 0]
        m = (y != 0).astype(jnp.float32)
        return (nll * m).sum(), m.sum()

    return jax.jit(ev)


# ------------------------------------------------------------------ denetim noktası
def save_ckpt(path: Path, cfg: dict, state_np: dict) -> None:
    arrs = {"config": config_bytes(cfg), "step": np.asarray(state_np["step"], np.int64),
            "key": np.asarray(state_np["key"], np.uint32)}
    for grp in ("p", "m", "v"):
        for k, a in state_np[grp].items():
            arrs[f"{grp}/{k}"] = np.asarray(a, np.float32)
    tmp = path.with_name(path.name + ".tmp.npz")
    np.savez(tmp, **arrs)
    os.replace(tmp, path)


def load_ckpt(path: Path) -> Tuple[dict, dict]:
    with np.load(path, allow_pickle=False) as z:
        cfg = json.loads(bytes(z["config"]).decode("utf-8"))
        st = {"p": {}, "m": {}, "v": {}, "step": int(z["step"]), "key": z["key"].astype(np.uint32)}
        for name in z.files:
            if "/" in name:
                grp, k = name.split("/", 1)
                st[grp][k] = z[name]
    return cfg, st


def export(path: Path, cfg: dict, params_np: dict, step: int, loss: Optional[float]) -> None:
    out = dict(cfg)
    out["steps"] = int(step)
    if cfg.get("base_steps"):
        out["ince_ayar_adim"] = int(step)
        out["steps"] = int(step) + int(cfg["base_steps"])
    if loss is not None and math.isfinite(loss):
        out["loss"] = round(float(loss), 4)
    out["exported"] = time.strftime("%Y-%m-%d %H:%M:%S")
    arrs = {k: np.asarray(v, np.float16) for k, v in params_np.items()}
    arrs["config"] = config_bytes(out)
    tmp = path.with_name(path.name + ".tmp.npz")
    np.savez(tmp, **arrs)
    os.replace(tmp, path)


def find_ckpt(key: str, dirs: List[str]) -> Optional[Path]:
    best, best_step = None, -1
    for d in dirs:
        for p in glob.glob(os.path.join(d, "**", f"{key}.ckpt.npz"), recursive=True):
            try:
                with np.load(p, allow_pickle=False) as z:
                    s = int(z["step"])
            except Exception:
                continue
            if s > best_step:
                best, best_step = Path(p), s
    return best


# ------------------------------------------------------------------ eğitim
class Run:
    def __init__(self, key: str, cfg: dict, state: dict, data, device, ckpt_dir: Path, out_dir: Path):
        self.key, self.cfg, self.state, self.data, self.device = key, cfg, state, data, device
        self.ckpt_path = ckpt_dir / f"{key}.ckpt.npz"
        self.out_path = out_dir / f"{key}.npz"
        self.step = int(cfg.get("_start_step", 0))
        self.fns: Dict[int, object] = {}
        self.pending: List[object] = []
        self.losses: List[float] = []
        self.last_loss: Optional[float] = None
        self.t_last, self.s_last = time.time(), self.step
        self.rate = 0.0
        self.val = None                     # (x, y) sınama pencereleri (cihazda) ya da None
        self.eval_fn = None
        self.last_eval = self.step
        self.best_val = cfg.get("best_val")
        self.best_params = None             # yazılmayı bekleyen en iyi ağırlıklar (numpy)
        self.best_step = int(cfg.get("best_step", 0))
        self.best_written = time.time()

    def fn(self, k: int, dtype: str):
        if k not in self.fns:
            self.fns[k] = make_chunk(self.cfg, dtype, k)
        return self.fns[k]

    def drain(self, keep: int = 0) -> None:
        while len(self.pending) > keep:
            self.losses.append(float(self.pending.pop(0)))

    def snapshot(self) -> dict:
        import jax
        self.drain()
        return jax.device_get(self.state)


def load_start(path: Path, cfg: dict, P: Dict[str, np.ndarray]) -> Dict[str, np.ndarray]:
    """İnce ayar: eğitilmiş ağırlıkları (dışa aktarılmış .npz ya da denetim noktası) başlangıç yapar."""
    with np.load(path, allow_pickle=False) as z:
        old = json.loads(bytes(z["config"]).decode("utf-8"))
        pre = "p/" if any(n.startswith("p/") for n in z.files) else ""
        got = {k: z[pre + k].astype(np.float32) for k in P if pre + k in z.files}
    for k in ("d", "n_layer", "n_head", "ctx", "tokenizer"):
        if old.get(k) != cfg.get(k):
            raise SystemExit(f"--baslangic {path.name}: {k} uyuşmuyor ({old.get(k)} ≠ {cfg.get(k)})")
    if [list(m) for m in old.get("bpe_merges") or []] != [list(m) for m in cfg.get("bpe_merges") or []] \
            or old.get("vocab") != cfg.get("vocab"):
        raise SystemExit(f"--baslangic {path.name}: kodlayıcı (sözlük) uyuşmuyor")
    missing = [k for k in P if k not in got or got[k].shape != P[k].shape]
    if missing:
        raise SystemExit(f"--baslangic {path.name}: eksik/uyumsuz ağırlık {missing[:3]}")
    cfg["base_steps"] = int(old.get("steps") or 0)     # dışa aktarımda toplam adım = taban + ince ayar
    return got


def prepare(key: str, a, resume_dirs: List[str], arch: dict) -> Tuple[dict, dict, object]:
    """Yapılandırma, başlangıç durumu (numpy) ve veri (numpy)."""
    spec = NETS[key]
    veri = Path(a.veri)
    ck = find_ckpt(key, resume_dirs) if not a.sifirdan else None
    old_cfg, old_state = load_ckpt(ck) if ck else (None, None)
    if old_cfg is not None and (old_cfg.get("tokenizer", "char") != spec.tokenizer
                                or old_cfg.get("data") != spec.data):
        # ör. eski karakter düzeyi nexus-code (kod.txt) denetim noktası yeni BPE ağına (kod2) yüklenmez
        print(f"[{key}] {ck} başka bir ağın ({old_cfg.get('data')}, {old_cfg.get('tokenizer', 'char')}) "
              "denetim noktası; yok sayıldı, sıfırdan başlanıyor", flush=True)
        old_cfg, old_state = None, None
    if spec.kind == "lm" and spec.tokenizer == "bpe":
        # tools/kod_veri.py çıktısı: <veri>.u16 (BPE kimlikleri, belgeler arası EOS), -sinama.u16, -bpe.json
        src = veri / f"{spec.data}.u16"
        bpe = json.loads((veri / f"{spec.data}-bpe.json").read_text(encoding="utf-8"))
        merges = old_cfg["bpe_merges"] if old_cfg else bpe["merges"]
        data = np.fromfile(src, dtype=np.uint16)
        if a.max_mb:
            data = data[: int(a.max_mb * 1e6)]
        vsrc = veri / f"{spec.data}-sinama.u16"
        val = np.fromfile(vsrc, dtype=np.uint16) if vsrc.is_file() else None
        if val is not None and val.shape[0] <= spec.ctx * 4:
            val = None
        vocab = []
        extra = {"tokenizer": "bpe", "bpe_merges": merges, "vocab_size": FIRST_MERGE + len(merges)}
    elif spec.kind == "lm":
        src = veri / f"{spec.data}.txt"
        vocab = old_cfg["vocab"] if old_cfg else build_vocab(src)
        data = encode_text(src, vocab, int(a.max_mb * 1e6) if a.max_mb else 0)
        extra = {}
        vsrc = veri / f"{spec.data}-sinama.txt"
        val = encode_text(vsrc, vocab) if vsrc.is_file() and vsrc.stat().st_size > spec.ctx * 4 else None
        meta = veri / f"{spec.data}-ag.json"      # veriye özgü ağ ayarları (ör. nexus-foto: kayıt boyu, palet)
        if meta.is_file() and not old_cfg:
            extra.update(json.loads(meta.read_text(encoding="utf-8")))
            if extra.get("rec") and int(extra["rec"]) != spec.ctx + 1:
                raise SystemExit(f"[{key}] {meta.name}: rec {extra['rec']} ≠ bağlam+1 ({spec.ctx + 1})")
    else:
        src = veri / f"{spec.data}.tsv"
        X, Y, vocab, labels = load_words(src, spec.ctx, old_cfg["vocab"] if old_cfg else None,
                                         old_cfg["labels"] if old_cfg else None)
        data = (X, Y)
        val = None
        extra = {"labels": labels}
    if old_cfg:
        cfg = dict(old_cfg)
        cfg["total_steps"] = a.adim
        cfg["_start_step"] = int(old_state["step"])
        print(f"[{key}] devam: {ck} · adım {old_state['step']:,}", flush=True)
        state = old_state
    else:
        lm = spec.kind == "lm"
        cfg = {"name": key, "kind": spec.kind, "data": spec.data, "ctx": spec.ctx, "batch": spec.batch,
               **(arch if (a.kucuk or not spec.arch) else spec.arch), "vocab": vocab,
               "lr": 6e-4 if lm else 3e-4, "warmup": 2000 if lm else 1000,
               "weight_decay": 0.1, "total_steps": a.adim, **extra}
        if a.lr:
            cfg["lr"] = a.lr
        if a.yigin:
            cfg["batch"] = a.yigin
        if a.kucuk:
            cfg["batch"] = min(cfg["batch"], 8 if lm else 64)
            cfg["warmup"] = max(10, min(cfg["warmup"], a.adim // 10))
        P = init_params(cfg, seed=sum(map(ord, key)))
        if getattr(a, "baslangic", ""):
            P = load_start(Path(a.baslangic), cfg, P)
            cfg["base"] = Path(a.baslangic).name
            cfg["warmup"] = max(10, min(cfg["warmup"], a.adim // 20))
            print(f"[{key}] ince ayar: başlangıç ağırlıkları {a.baslangic}", flush=True)
        state = {"p": P, "m": {k: np.zeros_like(v) for k, v in P.items()},
                 "v": {k: np.zeros_like(v) for k, v in P.items()}, "step": 0,
                 "key": np.array([0, sum(map(ord, key))], dtype=np.uint32)}
        cfg["_start_step"] = 0
    if spec.kind == "lm":
        n = int(data.shape[0])
    else:
        n = int(data[0].shape[0])
    cfg["n_params"] = n_params(state["p"])
    if val is not None:
        cfg["_val"] = val
    unit = "parça" if spec.tokenizer == "bpe" else ("karakter" if spec.kind == "lm" else "örnek")
    print(f"[{key}] {spec.kind} · {cfg['n_params']:,} parametre · veri {n:,} "
          f"{unit} · sözlük {int(cfg.get('vocab_size') or len(cfg['vocab']))}"
          + (f" · sınama {int(val.shape[0]):,} {unit}" if val is not None else ""), flush=True)
    return cfg, state, data


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="nexus sinir ağlarını sıfırdan eğitir (JAX)")
    ap.add_argument("--veri", required=True, help="tools/sinir_veri.py çıktı klasörü")
    ap.add_argument("--cikti", required=True, help="ağırlık + denetim noktası klasörü")
    ap.add_argument("--modeller", default=",".join(NETS), help="virgüllü model anahtarları")
    ap.add_argument("--adim", type=int, default=TARGET_STEPS, help="hedef adım (her ağ)")
    ap.add_argument("--sure-saat", type=float, default=8.3, help="bu oturumda en fazla süre (saat)")
    ap.add_argument("--parca", type=int, default=0, help="tek jit çağrısındaki adım (0 = otomatik)")
    ap.add_argument("--kayit-dakika", type=float, default=30, help="denetim noktası aralığı (dakika)")
    ap.add_argument("--log-saniye", type=float, default=60, help="ilerleme yazdırma aralığı")
    ap.add_argument("--devam", action="append", default=[], help="denetim noktası aranacak ek klasör")
    ap.add_argument("--sifirdan", action="store_true", help="denetim noktalarını yok say")
    ap.add_argument("--baslangic", default="",
                    help="ince ayar: bu ağırlıklardan (.npz) başla — yeni iyileştirici, kısa ısınma")
    ap.add_argument("--max-mb", type=float, default=0, help="dil modeli verisini kısalt (milyon karakter)")
    ap.add_argument("--kucuk", action="store_true", help="küçük mimari (yerel deneme)")
    ap.add_argument("--sinama-adim", type=int, default=2000,
                    help="sınama verisi olan ağlarda kaç adımda bir sınama kaybı ölçülür")
    ap.add_argument("--lr", type=float, default=0, help="en yüksek öğrenme hızı (0 = varsayılan)")
    ap.add_argument("--yigin", type=int, default=0, help="eğitim yığını (yeni ağlarda; 0 = ağın varsayılanı)")
    ap.add_argument("--tur", choices=("oto", "f32", "bf16"), default="oto",
                    help="matris çarpımı türü (oto: TPU'da bf16, diğerlerinde f32)")
    a = ap.parse_args(argv)

    import jax
    backend = jax.default_backend()
    devices = jax.devices()
    dtype = a.tur if a.tur != "oto" else ("bf16" if backend == "tpu" else "f32")
    K = a.parca or (100 if backend in ("tpu", "gpu") else 10)
    out_dir = Path(a.cikti)
    ckpt_dir = out_dir / "ckpt"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    arch = TINY if a.kucuk else ARCH
    keys = [k.strip() for k in a.modeller.split(",") if k.strip() in NETS]
    veri = Path(a.veri)
    missing = [k for k in keys if not any((veri / (NETS[k].data + ext)).is_file()
                                          for ext in (".txt", ".tsv", ".u16"))]
    for k in missing:
        print(f"[{k}] eğitim verisi yok ({NETS[k].data}); atlandı", flush=True)
    keys = [k for k in keys if k not in missing]
    print(f"JAX {jax.__version__} · {backend} · {len(devices)} çekirdek · {dtype} · parça {K} · "
          f"hedef {a.adim:,} adım · süre {a.sure_saat} sa", flush=True)

    runs: List[Run] = []
    for i, key in enumerate(keys):
        cfg, state_np, data_np = prepare(key, a, [str(ckpt_dir)] + a.devam, arch)
        dev = devices[i % len(devices)]
        state = jax.device_put({**state_np, "step": np.int32(state_np["step"]),
                                "key": np.asarray(state_np["key"], np.uint32)}, dev)
        data = jax.device_put(data_np, dev)
        r = Run(key, cfg, state, data, dev, ckpt_dir, out_dir)
        if cfg.get("_val") is not None:
            vx, vy = val_windows(cfg.pop("_val"), cfg["ctx"], rec=int(cfg.get("rec") or 0))
            if vx.shape[0]:
                r.val = (jax.device_put(vx, dev), jax.device_put(vy, dev))
                r.eval_fn = make_eval(cfg, dtype)
        runs.append(r)

    log_path = out_dir / "gunluk.csv"
    new_log = not log_path.exists()
    logf = open(log_path, "a", encoding="utf-8", newline="\n")
    if new_log:
        logf.write("zaman,model,adim,kayip,adim_sn\n")

    def clean_cfg(r: Run) -> dict:
        cfg = {k: v for k, v in r.cfg.items() if not k.startswith("_")}
        if r.best_val is not None:
            cfg["best_val"], cfg["best_step"] = round(float(r.best_val), 5), int(r.best_step)
        return cfg

    def write_best(r: Run) -> None:
        if r.best_params is None:
            return
        cfg = clean_cfg(r)
        cfg["val_loss"] = round(float(r.best_val), 4)
        export(r.out_path, cfg, r.best_params, r.best_step, r.best_val)
        r.best_params = None
        r.best_written = time.time()

    def evaluate(r: Run) -> None:
        """Sınama kaybını ölçer; iyileştiyse ağırlıkları en iyi olarak saklar (ezber koruması)."""
        import jax
        x, y = r.val
        # logit belleği: yığın × bağlam × sözlük. BPE (16384) ağında 256'lık yığın ~16 GB isteyip v5e'nin
        # HBM'ini aşıyordu; yığın, logitler ~1 GB (f32) kalacak şekilde sınırlanır
        V = int(r.cfg.get("vocab_size") or len(r.cfg["vocab"]))
        bs = max(8, min(r.cfg["batch"] * 4, (1 << 28) // max(1, int(x.shape[1]) * V)))
        tot = cnt = 0.0
        for i in range(0, int(x.shape[0]), bs):
            a_, b_ = r.eval_fn(r.state["p"], x[i:i + bs], y[i:i + bs])
            tot += float(a_)
            cnt += float(b_)
        v = tot / max(cnt, 1.0)
        r.last_eval = r.step
        better = r.best_val is None or v < r.best_val
        if better:
            r.best_val, r.best_step = v, r.step
            r.best_params = jax.device_get(r.state["p"])
        print(f"  {r.key:12s} sınama kaybı {v:.4f}  (en iyi {r.best_val:.4f} @ {r.best_step:,})"
              + ("  *" if better else ""), flush=True)
        logf.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')},{r.key}/sinama,{r.step},{v:.5f},\n")
        if better and time.time() - r.best_written >= 120:
            write_best(r)

    def save_all(final: bool = False) -> None:
        for r in runs:
            if r.val is not None and r.step > r.last_eval:
                evaluate(r)
            snap = r.snapshot()
            cfg = clean_cfg(r)
            snap_np = {"p": snap["p"], "m": snap["m"], "v": snap["v"], "step": int(snap["step"]),
                       "key": np.asarray(snap["key"])}
            save_ckpt(r.ckpt_path, cfg, snap_np)
            if r.val is not None:
                write_best(r)                       # yalnızca sınamada en iyi ağırlıklar dışa aktarılır
            else:
                export(r.out_path, cfg, snap["p"], int(snap["step"]), r.last_loss)
        print(f"{'son kayıt' if final else 'kayıt'}: {out_dir}", flush=True)

    t0 = time.time()
    last_log = last_save = t0
    budget = a.sure_saat * 3600
    stopped = False
    try:
        while True:
            active = [r for r in runs if r.step < a.adim]
            if not active or time.time() - t0 > budget:
                break
            for r in active:
                k = min(K, a.adim - r.step)
                r.state, loss = r.fn(k, dtype)(r.state, r.data)
                r.step += k
                r.pending.append(loss)
                if len(r.pending) > 4:
                    r.drain(4)
                if r.val is not None and r.step - r.last_eval >= a.sinama_adim:
                    evaluate(r)
            now = time.time()
            if now - last_log >= a.log_saniye or not [r for r in runs if r.step < a.adim]:
                for r in runs:
                    r.drain()
                    if r.losses:
                        r.last_loss = sum(r.losses) / len(r.losses)
                        r.losses = []
                    dt = now - r.t_last
                    r.rate = (r.step - r.s_last) / dt if dt > 0 else 0.0
                    r.t_last, r.s_last = now, r.step
                    left = (a.adim - r.step) / r.rate / 3600 if r.rate > 0 else float("inf")
                    print(f"  {r.key:12s} adım {r.step:>11,}/{a.adim:,}  kayıp {r.last_loss or float('nan'):.4f}  "
                          f"{r.rate:7.0f} adım/sn  kalan ~{left:.1f} sa", flush=True)
                    logf.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')},{r.key},{r.step},"
                               f"{r.last_loss if r.last_loss is not None else ''},{r.rate:.1f}\n")
                logf.flush()
                last_log = now
            if now - last_save >= a.kayit_dakika * 60:
                save_all()
                last_save = time.time()
    except KeyboardInterrupt:              # Colab "Yürütmeyi kes" / Ctrl+C: kaydetmeden çıkma
        stopped = True
        print("durduruldu: kaydediliyor…", flush=True)
    save_all(final=True)
    logf.close()
    done = all(r.step >= a.adim for r in runs)
    print(("tamamlandı" if done else ("durduruldu" if stopped else "süre doldu") +
           "; sonraki oturum kaldığı yerden devam eder") +
          f" · {(time.time() - t0) / 3600:.2f} sa", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
