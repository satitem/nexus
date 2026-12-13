"""nexus/neural/net.py — sıfırdan yazılmış küçük Transformer; çıkarım yalnızca numpy ile.

Mimari (eğitim kodu tools/sinir_egit.py ile birebir aynı):
  * karakter düzeyinde girdi (kelime dağarcığı = en sık ~255 karakter, 0 = boşluk/bilinmeyen)
    ya da (yapılandırmada "tokenizer": "bpe") bayt düzeyinde BPE kelime parçaları (nexus/neural/bpe.py)
  * öğrenilen konum gömmesi, ön-LN Transformer blokları (çok başlı dikkat + GELU MLP)
  * "lm"  : nedensel dil modeli; çıkış katmanı karakter gömmesine bağlı (tied)
  * "cls" : kelime sınıflandırıcı; dolgu dışı konumların ortalaması -> etiket

Ağırlık dosyası tek bir .npz: katman dizileri (float16) + "config" (JSON, uint8 baytlar).
"""

from __future__ import annotations

import json
import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

_GELU_C = math.sqrt(2.0 / math.pi)


def _ln(x: np.ndarray, g: np.ndarray, b: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    mu = x.mean(-1, keepdims=True)
    var = ((x - mu) ** 2).mean(-1, keepdims=True)
    return (x - mu) / np.sqrt(var + eps) * g + b


def _gelu(x: np.ndarray) -> np.ndarray:
    return 0.5 * x * (1.0 + np.tanh(_GELU_C * (x + 0.044715 * x * x * x)))


def _softmax(x: np.ndarray) -> np.ndarray:
    x = x - x.max(-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(-1, keepdims=True)


def config_bytes(cfg: dict) -> np.ndarray:
    """Yapılandırmayı .npz içine pickle'sız koymak için uint8 dizisi."""
    return np.frombuffer(json.dumps(cfg, ensure_ascii=False).encode("utf-8"), dtype=np.uint8).copy()


class Net:
    """Eğitilmiş bir ağı yükler; lm için metin üretir, cls için kelime sınıflar."""

    def __init__(self, path: str) -> None:
        with np.load(path, allow_pickle=False) as z:
            self.cfg: dict = json.loads(bytes(z["config"]).decode("utf-8"))
            self.p: Dict[str, np.ndarray] = {k: z[k].astype(np.float32) for k in z.files if k != "config"}
        c = self.cfg
        self.path = path
        self.kind: str = c["kind"]
        self.d: int = int(c["d"])
        self.n_layer: int = int(c["n_layer"])
        self.n_head: int = int(c["n_head"])
        self.ctx: int = int(c["ctx"])
        self.bpe = None
        self.pt: Dict[str, np.ndarray] = {}
        if c.get("tokenizer") == "bpe":
            from .bpe import BPE
            self.bpe = BPE(c.get("bpe_merges") or [])
            self.chars: List[str] = []
            # Ağırlık matrisleri devrik ve bitişik saklanır: üretimde yığın küçüktür (birkaç aday) ve
            # OpenBLAS "küçük x büyük" çarpımı çok yavaş yapar; "büyük x küçük" hâli ~10 kat hızlıdır
            # (ölçüldü: 4x640 @ 640x2560 -> 10 ms, devrik 0,8 ms). self.p aynı belleğin görünümünü tutar.
            for k in list(self.p):
                if k.endswith("_w") and self.p[k].ndim == 2:
                    self.pt[k] = np.ascontiguousarray(self.p[k].T)
                    self.p[k] = self.pt[k].T
        else:
            self.chars = list(c["vocab"])
        self.stoi = {ch: i for i, ch in enumerate(self.chars) if i > 0}
        self.labels: List[str] = list(c.get("labels", []))
        self.steps: int = int(c.get("steps", 0))

    # ------------------------------------------------------------------ yardımcılar
    @property
    def n_params(self) -> int:
        return int(sum(v.size for v in self.p.values()))

    def encode(self, text: str) -> List[int]:
        if self.bpe is not None:
            return self.bpe.encode(text)
        return [self.stoi.get(ch, 0) for ch in text]

    def decode(self, ids: Sequence[int]) -> str:
        if self.bpe is not None:
            return self.bpe.decode(ids)
        n = len(self.chars)
        return "".join(self.chars[i] for i in ids if 0 < i < n)

    # ------------------------------------------------------------------ ileri geçiş
    def _block(self, x: np.ndarray, l: int, mask: Optional[np.ndarray],
               cache: Optional[List[Tuple[np.ndarray, np.ndarray]]] = None) -> np.ndarray:
        P = self.p
        pre = "h%d." % l
        B, T, d = x.shape
        H = self.n_head
        hd = d // H
        h = _ln(x, P[pre + "ln1_g"], P[pre + "ln1_b"])
        qkv = h @ P[pre + "qkv_w"] + P[pre + "qkv_b"]
        q, k, v = np.split(qkv, 3, axis=-1)
        q = q.reshape(B, T, H, hd).transpose(0, 2, 1, 3)
        k = k.reshape(B, T, H, hd).transpose(0, 2, 1, 3)
        v = v.reshape(B, T, H, hd).transpose(0, 2, 1, 3)
        if cache is not None:
            if len(cache) > l:
                pk, pv = cache[l]
                k = np.concatenate([pk, k], axis=2)
                v = np.concatenate([pv, v], axis=2)
                cache[l] = (k, v)
            else:
                cache.append((k, v))
        att = (q @ k.transpose(0, 1, 3, 2)) * (1.0 / math.sqrt(hd))
        if mask is not None:
            att = att + mask
        y = (_softmax(att) @ v).transpose(0, 2, 1, 3).reshape(B, T, d)
        x = x + y @ P[pre + "proj_w"] + P[pre + "proj_b"]
        h = _ln(x, P[pre + "ln2_g"], P[pre + "ln2_b"])
        return x + _gelu(h @ P[pre + "fc_w"] + P[pre + "fc_b"]) @ P[pre + "out_w"] + P[pre + "out_b"]

    def _block_kv(self, x: np.ndarray, l: int, pos: int, kc: np.ndarray, vc: np.ndarray) -> np.ndarray:
        """Önceden ayrılmış önbellekle blok: x [B,T,d] konum `pos`tan başlar; kc/vc [B,H,Tmax,hd]."""
        P = self.p
        pre = "h%d." % l
        B, T, d = x.shape
        H = self.n_head
        hd = d // H
        h = _ln(x, P[pre + "ln1_g"], P[pre + "ln1_b"])
        qkv = self._lin(h, pre + "qkv_w") + P[pre + "qkv_b"]
        q, k, v = np.split(qkv, 3, axis=-1)
        q = q.reshape(B, T, H, hd).transpose(0, 2, 1, 3)
        kc[:, :, pos:pos + T] = k.reshape(B, T, H, hd).transpose(0, 2, 1, 3)
        vc[:, :, pos:pos + T] = v.reshape(B, T, H, hd).transpose(0, 2, 1, 3)
        K = kc[:, :, :pos + T]
        V = vc[:, :, :pos + T]
        att = (q @ K.transpose(0, 1, 3, 2)) * (1.0 / math.sqrt(hd))
        if T > 1:
            att = att + np.concatenate([np.zeros((T, pos), np.float32),
                                        np.triu(np.full((T, T), -1e9, dtype=np.float32), 1)], axis=1)
        y = (_softmax(att) @ V).transpose(0, 2, 1, 3).reshape(B, T, d)
        x = x + self._lin(y, pre + "proj_w") + P[pre + "proj_b"]
        h = _ln(x, P[pre + "ln2_g"], P[pre + "ln2_b"])
        return x + self._lin(_gelu(self._lin(h, pre + "fc_w") + P[pre + "fc_b"]), pre + "out_w") + P[pre + "out_b"]

    def _lin(self, x: np.ndarray, key: str) -> np.ndarray:
        """x @ W; devrik kopya varsa (BPE ağı) hızlı yol: (Wᵀ @ xᵀ)ᵀ."""
        wt = self.pt.get(key)
        if wt is None:
            return x @ self.p[key]
        flat = x.reshape(-1, x.shape[-1])
        return (wt @ flat.T).T.reshape(x.shape[:-1] + (wt.shape[0],))

    def lm_logits(self, ids: Sequence[int]) -> np.ndarray:
        """Tam dizi için her konumdaki sonraki-karakter logitleri: [T, V]."""
        x = np.asarray(ids, dtype=np.int64)[None, -self.ctx:]
        T = x.shape[1]
        P = self.p
        h = P["tok_emb"][x] + P["pos_emb"][:T]
        mask = np.triu(np.full((T, T), -1e9, dtype=np.float32), 1)
        for l in range(self.n_layer):
            h = self._block(h, l, mask)
        h = _ln(h, P["lnf_g"], P["lnf_b"])
        return (h @ P["tok_emb"].T)[0]

    def generate(self, prompt: str, max_new: int = 240, temperature: float = 0.8, top_k: int = 20,
                 seed: Optional[int] = None, stop: Optional[Sequence[str]] = None,
                 min_chars: int = 0) -> str:
        """İstemin devamını üretir (KV önbellekli). `stop` dizgelerinden biri görülünce durur."""
        if self.kind != "lm":
            raise ValueError("bu ağ bir dil modeli değil")
        rng = random.Random(seed)
        ids = self.encode(prompt)[-(self.ctx // 2):] or [0]
        P = self.p
        out: List[int] = []
        cache: List[Tuple[np.ndarray, np.ndarray]] = []
        pos = 0
        pending = ids
        for _ in range(max_new):
            if pos + len(pending) > self.ctx:          # bağlam doldu: son yarıyla baştan doldur
                full = (ids + out)[-(self.ctx // 2):]
                cache, pos, pending = [], 0, full
            x = np.asarray(pending, dtype=np.int64)[None]
            T = x.shape[1]
            h = P["tok_emb"][x] + P["pos_emb"][pos:pos + T]
            mask = None
            if T > 1:
                mask = np.concatenate([np.zeros((T, pos), np.float32),
                                       np.triu(np.full((T, T), -1e9, dtype=np.float32), 1)], axis=1)
            for l in range(self.n_layer):
                h = self._block(h, l, mask, cache)
            pos += T
            h = _ln(h[:, -1], P["lnf_g"], P["lnf_b"])
            logits = (h @ P["tok_emb"].T)[0].astype(np.float64)
            logits[0] = -1e9                            # bilinmeyen karakter üretme
            nxt = self._sample(logits, temperature, top_k, rng)
            if self.bpe is not None and nxt == 1:       # BPE: belge sonu
                break
            out.append(nxt)
            pending = [nxt]
            if stop and len(out) >= min_chars:
                tail = self.decode(out[-8:])
                if any(tail.endswith(s) for s in stop):
                    break
        return self.decode(out)

    def generate_many(self, prompt: str, temps: Sequence[float], max_new: int = 400, top_k: int = 40,
                      seed: Optional[int] = None) -> List[Tuple[str, float]]:
        """Aynı istemden len(temps) aday birlikte (tek yığın, KV önbellekli) üretilir; her aday kendi
        sıcaklığıyla örneklenir. Dönen: [(metin, ortalama log-olasılık)] — olasılık sıcaklıksız ölçülür.
        BPE ağında belge sonu (EOS) gelen aday biter."""
        if self.kind != "lm":
            raise ValueError("bu ağ bir dil modeli değil")
        n = len(temps)
        if n == 0:
            return []
        eos = 1 if self.bpe is not None else -1
        ids = self.encode(prompt)[-(self.ctx // 2):] or [0]
        max_new = max(1, min(max_new, self.ctx - len(ids)))
        P = self.p
        rngs = [random.Random((seed or 0) * 1000 + i) for i in range(n)]
        outs: List[List[int]] = [[] for _ in range(n)]
        lp = [0.0] * n
        done = [False] * n
        H, hd = self.n_head, self.d // self.n_head
        tmax = len(ids) + max_new
        # önceden ayrılmış KV önbelleği (her adımda büyüyen diziyi kopyalamamak için)
        kc = [np.zeros((n, H, tmax, hd), np.float32) for _ in range(self.n_layer)]
        vc = [np.zeros((n, H, tmax, hd), np.float32) for _ in range(self.n_layer)]
        x = np.asarray([ids] * n, dtype=np.int64)
        pos = 0
        for _ in range(max_new):
            T = x.shape[1]
            h = P["tok_emb"][x] + P["pos_emb"][pos:pos + T]
            for l in range(self.n_layer):
                h = self._block_kv(h, l, pos, kc[l], vc[l])
            pos += T
            h = _ln(h[:, -1], P["lnf_g"], P["lnf_b"])
            logits = (P["tok_emb"] @ h.T).T.astype(np.float64)
            logits[:, 0] = -1e9
            nxt = []
            for i in range(n):
                if done[i]:
                    nxt.append(eos if eos >= 0 else 0)
                    continue
                row = logits[i]
                tok = self._sample(row, float(temps[i]), top_k, rngs[i])
                z = row - row.max()
                lp[i] += float(z[tok] - math.log(np.exp(z).sum()))
                if tok == eos:
                    done[i] = True
                else:
                    outs[i].append(tok)
                nxt.append(tok)
            if all(done) or pos >= self.ctx:
                break
            x = np.asarray(nxt, dtype=np.int64)[:, None]
        return [(self.decode(o), lp[i] / max(1, len(o) + (1 if done[i] else 0))) for i, o in enumerate(outs)]

    @staticmethod
    def _sample(logits: np.ndarray, temperature: float, top_k: int, rng: random.Random) -> int:
        if temperature <= 0:
            return int(np.argmax(logits))
        k = max(1, min(top_k, logits.shape[0]))
        top = np.argpartition(-logits, k - 1)[:k]
        z = logits[top] / temperature
        z = np.exp(z - z.max())
        z /= z.sum()
        r = rng.random()
        acc = 0.0
        for i, pz in zip(top, z):
            acc += pz
            if r <= acc:
                return int(i)
        return int(top[-1])

    # ------------------------------------------------------------------ sınıflandırıcı
    def encode_words(self, words: Sequence[str]) -> np.ndarray:
        x = np.zeros((len(words), self.ctx), dtype=np.int64)
        for i, w in enumerate(words):
            ids = self.encode(w)[: self.ctx]
            x[i, : len(ids)] = ids
        return x

    def cls_probs(self, words: Sequence[str]) -> np.ndarray:
        """Her kelime için etiket olasılıkları: [N, etiket sayısı]."""
        if self.kind != "cls":
            raise ValueError("bu ağ bir sınıflandırıcı değil")
        x = self.encode_words(words)
        P = self.p
        B, T = x.shape
        h = P["tok_emb"][x] + P["pos_emb"][:T]
        keep = (x != 0)
        mask = np.where(keep, 0.0, -1e9).astype(np.float32)[:, None, None, :]
        for l in range(self.n_layer):
            h = self._block(h, l, mask)
        h = _ln(h, P["lnf_g"], P["lnf_b"])
        w = keep.astype(np.float32)[..., None]
        pooled = (h * w).sum(1) / np.maximum(w.sum(1), 1.0)
        return _softmax(pooled @ P["head_w"] + P["head_b"])
