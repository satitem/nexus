#!/usr/bin/env python3
"""tools/sinir_egit_torch.py — nexus'un sinir ağlarını PyTorch ile eğitir (CUDA ekran kartı ya da işlemci).

`tools/sinir_egit.py` (JAX) ile aynı ağ, aynı AdamW + ısınma + kosinüs, aynı denetim noktası ve ağırlık
biçimi: JAX ile başlanan eğitim burada sürdürülebilir, tersi de. Windows'ta JAX ekran kartını
kullanamadığı için yazıldı (CUDA'lı PyTorch Windows'ta çalışır). Ekran kartında matris çarpımları
bfloat16, geri kalan her şey float32.

Gereken: `pip install torch numpy` (ekran kartı için CUDA'lı torch: download.pytorch.org/whl/cu128).

Örnek (yalnız video ağı, 5.000 adım, bitince nexus'un ağırlık klasörüne de kopyalar):
    python tools/sinir_egit_torch.py --veri ~/.nexus/sinir-veri --cikti ~/.nexus/sinir-egitim \\
        --modeller nexus-video --adim 5000 --kur
"""

from __future__ import annotations

import argparse
import math
import os
import shutil
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import sinir_egit as SE  # noqa: E402  (veri, başlangıç, denetim noktası, dışa aktarma ortak)
from nexus.neural import NETS, TARGET_STEPS, weights_dir  # noqa: E402


def forward(P: Dict[str, "object"], x, cfg: dict):
    """Ağın ileri geçişi (PyTorch). x: [B, T] tamsayı. numpy sürümü: nexus/neural/net.py."""
    import torch
    import torch.nn.functional as F

    d, L, H = cfg["d"], cfg["n_layer"], cfg["n_head"]
    hd = d // H
    lm = cfg["kind"] == "lm"
    b, t = x.shape
    h = P["tok_emb"][x] + P["pos_emb"][:t]
    keep = None
    attn_mask = None
    if not lm:
        keep = x != 0
        attn_mask = keep[:, None, None, :]          # True = bakılabilir (dolgu karakterlerine bakılmaz)
    for l in range(L):
        pre = "h%d." % l
        a = F.layer_norm(h, (d,), P[pre + "ln1_g"], P[pre + "ln1_b"], 1e-5)
        qkv = a @ P[pre + "qkv_w"] + P[pre + "qkv_b"]
        q, k, v = qkv.split(d, dim=-1)
        q = q.reshape(b, t, H, hd).transpose(1, 2)
        k = k.reshape(b, t, H, hd).transpose(1, 2)
        v = v.reshape(b, t, H, hd).transpose(1, 2)
        y = F.scaled_dot_product_attention(q, k, v, attn_mask=attn_mask, is_causal=lm)
        y = y.transpose(1, 2).reshape(b, t, d)
        h = h + (y @ P[pre + "proj_w"] + P[pre + "proj_b"])
        a = F.layer_norm(h, (d,), P[pre + "ln2_g"], P[pre + "ln2_b"], 1e-5)
        a = F.gelu(a @ P[pre + "fc_w"] + P[pre + "fc_b"], approximate="tanh")
        h = h + (a @ P[pre + "out_w"] + P[pre + "out_b"])
    h = F.layer_norm(h, (d,), P["lnf_g"], P["lnf_b"], 1e-5)
    if lm:
        return h @ P["tok_emb"].t()
    w = keep.to(h.dtype)[..., None]
    pooled = (h * w).sum(1) / w.sum(1).clamp_min(1.0)
    return pooled @ P["head_w"] + P["head_b"]


def lr_at(cfg: dict, step: int) -> float:
    """JAX sürümüyle aynı: doğrusal ısınma, sonra kosinüsle tepe değerin %10'una."""
    peak, warm, total = cfg["lr"], cfg["warmup"], cfg["total_steps"]
    w = min(1.0, (step + 1.0) / warm)
    prog = min(1.0, max(0.0, (step - warm) / max(total - warm, 1)))
    return peak * w * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * prog)))


class Run:
    """Tek bir ağın eğitimi: parametreler, AdamW durumu ve ekran kartındaki veri."""

    def __init__(self, key: str, cfg: dict, state: dict, data, device, dtype, ckpt_dir: Path, out_dir: Path):
        import torch
        self.key, self.cfg, self.device, self.dtype = key, cfg, device, dtype
        self.lm = cfg["kind"] == "lm"
        self.step = int(state["step"])
        self.ckpt_path = ckpt_dir / f"{key}.ckpt.npz"
        self.out_path = out_dir / f"{key}.npz"
        self.names = list(state["p"])
        self.P = {k: torch.tensor(np.asarray(state["p"][k], np.float32), device=device).requires_grad_(True)
                  for k in self.names}
        fused = device.type == "cuda"
        decay = [self.P[k] for k in self.names if self.P[k].ndim >= 2]
        plain = [self.P[k] for k in self.names if self.P[k].ndim < 2]
        self.opt = torch.optim.AdamW([{"params": decay, "weight_decay": cfg["weight_decay"]},
                                      {"params": plain, "weight_decay": 0.0}],
                                     lr=lr_at(cfg, self.step), betas=(0.9, 0.95), eps=1e-8, fused=fused)
        if self.step > 0:                       # devam: Adam momentlerini geri yükle
            for k in self.names:
                p = self.P[k]
                st = torch.tensor(float(self.step), dtype=torch.float32, device=device if fused else "cpu")
                self.opt.state[p] = {
                    "step": st,
                    "exp_avg": torch.tensor(np.asarray(state["m"][k], np.float32), device=device),
                    "exp_avg_sq": torch.tensor(np.asarray(state["v"][k], np.float32), device=device)}
        if self.lm:
            self.data = torch.from_numpy(np.ascontiguousarray(data)).to(device)
            self.n = int(self.data.shape[0])
        else:
            X, Y = data
            self.X = torch.from_numpy(np.ascontiguousarray(X)).to(device)
            self.Y = torch.from_numpy(np.asarray(Y, np.int64)).to(device)
            self.n = int(self.X.shape[0])
        self.gen = torch.Generator(device=device)
        self.gen.manual_seed(sum(map(ord, key)) * 1_000_003 + self.step)
        self.loss_sum = torch.zeros((), device=device)
        self.loss_n = 0
        self.last_loss: Optional[float] = None
        self.t_last, self.s_last, self.rate = time.time(), self.step, 0.0

    def batch(self):
        import torch
        B, T = self.cfg["batch"], self.cfg["ctx"]
        rec = int(self.cfg.get("rec") or 0)
        if self.lm and rec:                         # sabit uzunluklu kayıtlar (nexus-foto)
            starts = torch.randint(0, self.n // rec, (B,), device=self.device, generator=self.gen) * rec
            idx = starts[:, None] + torch.arange(T + 1, device=self.device)[None, :]
            seq = self.data[idx].long()
            return seq[:, :-1], seq[:, 1:]
        if self.lm:
            starts = torch.randint(0, self.n - T - 1, (B,), device=self.device, generator=self.gen)
            idx = starts[:, None] + torch.arange(T + 1, device=self.device)[None, :]
            seq = self.data[idx].long()
            return seq[:, :-1], seq[:, 1:]
        idx = torch.randint(0, self.n, (B,), device=self.device, generator=self.gen)
        return self.X[idx].long(), self.Y[idx]

    def train_step(self) -> None:
        import torch
        import torch.nn.functional as F
        x, y = self.batch()
        with torch.autocast(device_type=self.device.type, dtype=torch.bfloat16, enabled=self.dtype == "bf16"):
            logits = forward(self.P, x, self.cfg)
        logits = logits.float()
        if self.lm:
            loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.reshape(-1), ignore_index=0)
        else:
            loss = F.cross_entropy(logits, y)
        self.opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(list(self.P.values()), 1.0, foreach=True)
        lr = lr_at(self.cfg, self.step)
        for g in self.opt.param_groups:
            g["lr"] = lr
        self.opt.step()
        self.step += 1
        self.loss_sum += loss.detach()
        self.loss_n += 1

    def take_loss(self) -> Optional[float]:
        if self.loss_n:
            self.last_loss = float(self.loss_sum.item()) / self.loss_n
            self.loss_sum.zero_()
            self.loss_n = 0
        return self.last_loss

    def state_np(self) -> dict:
        m, v = {}, {}
        for k in self.names:
            st = self.opt.state.get(self.P[k], {})
            z = np.zeros(tuple(self.P[k].shape), np.float32)
            m[k] = st["exp_avg"].detach().float().cpu().numpy() if "exp_avg" in st else z
            v[k] = st["exp_avg_sq"].detach().float().cpu().numpy() if "exp_avg_sq" in st else z
        p = {k: self.P[k].detach().float().cpu().numpy() for k in self.names}
        return {"p": p, "m": m, "v": v, "step": self.step,
                "key": np.array([0, sum(map(ord, self.key))], dtype=np.uint32)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="nexus sinir ağlarını sıfırdan eğitir (PyTorch)")
    ap.add_argument("--veri", required=True, help="tools/sinir_veri.py çıktı klasörü")
    ap.add_argument("--cikti", required=True, help="ağırlık + denetim noktası klasörü")
    ap.add_argument("--modeller", default=",".join(NETS), help="virgüllü model anahtarları")
    ap.add_argument("--adim", type=int, default=TARGET_STEPS, help="hedef adım (her ağ)")
    ap.add_argument("--sure-saat", type=float, default=1000.0, help="bu oturumda en fazla süre (saat)")
    ap.add_argument("--kayit-dakika", type=float, default=15, help="denetim noktası aralığı (dakika)")
    ap.add_argument("--log-saniye", type=float, default=30, help="ilerleme yazdırma aralığı")
    ap.add_argument("--devam", action="append", default=[], help="denetim noktası aranacak ek klasör")
    ap.add_argument("--sifirdan", action="store_true", help="denetim noktalarını yok say")
    ap.add_argument("--max-mb", type=float, default=0, help="dil modeli verisini kısalt (milyon karakter)")
    ap.add_argument("--kucuk", action="store_true", help="küçük mimari (yerel deneme)")
    ap.add_argument("--lr", type=float, default=0, help="en yüksek öğrenme hızı (0 = varsayılan)")
    ap.add_argument("--tur", choices=("oto", "f32", "bf16"), default="oto",
                    help="matris çarpımı türü (oto: ekran kartında bf16, işlemcide f32)")
    ap.add_argument("--cihaz", default="oto", help="oto · cuda · cpu")
    ap.add_argument("--kur", action="store_true",
                    help="her kayıtta ağırlığı nexus'un klasörüne de kopyala (NEXUS_SINIR ya da ~/.nexus/sinir)")
    a = ap.parse_args(argv)

    import torch
    if a.cihaz == "oto":
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    else:
        device = torch.device(a.cihaz)
    dtype = a.tur if a.tur != "oto" else ("bf16" if device.type == "cuda" else "f32")
    if device.type == "cuda":
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
    name = torch.cuda.get_device_name(device) if device.type == "cuda" else "işlemci"
    out_dir = Path(a.cikti).expanduser()
    ckpt_dir = out_dir / "ckpt"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    a.veri = str(Path(a.veri).expanduser())
    arch = SE.TINY if a.kucuk else SE.ARCH
    keys = [k.strip() for k in a.modeller.split(",") if k.strip() in NETS]
    print(f"PyTorch {torch.__version__} · {name} · {dtype} · hedef {a.adim:,} adım", flush=True)

    runs: List[Run] = []
    for key in keys:
        cfg, state_np, data_np = SE.prepare(key, a, [str(ckpt_dir)] + a.devam, arch)
        runs.append(Run(key, cfg, state_np, data_np, device, dtype, ckpt_dir, out_dir))
        del data_np

    log_path = out_dir / "gunluk.csv"
    new_log = not log_path.exists()
    logf = open(log_path, "a", encoding="utf-8", newline="\n")
    if new_log:
        logf.write("zaman,model,adim,kayip,adim_sn\n")

    def save_all(final: bool = False) -> None:
        for r in runs:
            r.take_loss()
            cfg = {k: v for k, v in r.cfg.items() if not k.startswith("_")}
            snap = r.state_np()
            SE.save_ckpt(r.ckpt_path, cfg, snap)
            SE.export(r.out_path, cfg, snap["p"], r.step, r.last_loss)
            if a.kur:
                dst = weights_dir()
                dst.mkdir(parents=True, exist_ok=True)
                tmp = dst / f"{r.key}.npz.tmp"
                shutil.copyfile(r.out_path, tmp)
                os.replace(tmp, dst / f"{r.key}.npz")
        print(f"{'son kayıt' if final else 'kayıt'}: {out_dir}" +
              (f" (+ {weights_dir()})" if a.kur else ""), flush=True)

    t0 = time.time()
    last_log = last_save = t0
    budget = a.sure_saat * 3600
    try:
        while True:
            active = [r for r in runs if r.step < a.adim]
            if not active or time.time() - t0 > budget:
                break
            for r in active:
                r.train_step()
            now = time.time()
            if now - last_log >= a.log_saniye or not [r for r in runs if r.step < a.adim]:
                for r in runs:
                    loss = r.take_loss()
                    dt = now - r.t_last
                    r.rate = (r.step - r.s_last) / dt if dt > 0 else 0.0
                    r.t_last, r.s_last = now, r.step
                    left = (a.adim - r.step) / r.rate / 3600 if r.rate > 0 else float("inf")
                    print(f"  {r.key:12s} adım {r.step:>11,}/{a.adim:,}  kayıp {loss or float('nan'):.4f}  "
                          f"{r.rate:7.1f} adım/sn  kalan ~{left:.2f} sa", flush=True)
                    logf.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')},{r.key},{r.step},"
                               f"{loss if loss is not None else ''},{r.rate:.1f}\n")
                logf.flush()
                last_log = now
            if now - last_save >= a.kayit_dakika * 60:
                save_all()
                last_save = time.time()
    except KeyboardInterrupt:
        print("durduruldu; kaydediliyor...", flush=True)
    save_all(final=True)
    logf.close()
    done = all(r.step >= a.adim for r in runs)
    print(("tamamlandı" if done else "durdu; aynı komutla kaldığı yerden devam eder") +
          f" · {(time.time() - t0) / 3600:.2f} sa", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
