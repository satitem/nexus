"""tools/foto_veri.py — CIFAR-10 / CIFAR-100 (ikili sürüm) -> nexus-foto eğitim metni.

Her fotoğraf sabit uzunlukta bir kayıt olur (karakter düzeyinde dil modeli için):

    <Türkçe etiket, 24 karaktere boşlukla doldurulmuş><32×32 = 1024 renk karakteri>\\n

Renkler, eğitim piksellerinden k-ortalamalarla seçilen bir palete (varsayılan 200 renk) indirgenir;
her renk Unicode özel kullanım alanında (U+E000 + sıra) tek bir karakterdir. Pickle kullanılmaz:
CIFAR'ın "binary version" arşivleri doğrudan bayt olarak okunur.

Çıktılar (--cikti):
  foto.txt          eğitim kayıtları (karıştırılmış; --cevir ile yatay aynalanmışlar da)
  foto-sinama.txt   ayrı tutulan sınama kayıtları (CIFAR test kümesinden)
  foto-ag.json      ağ ayarları: kayıt boyu, palet (eğitim aracı bunu ağ yapılandırmasına koyar)
  foto-ozet.json    sınıf sayıları

    python tools/foto_veri.py --kaynak cifar-10-binary.tar.gz cifar-100-binary.tar.gz --cikti veri/
"""

from __future__ import annotations

import argparse
import json
import sys
import tarfile
from collections import Counter
from pathlib import Path
from typing import Dict, Iterator, List, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nexus.foto.classes import CAP, PAL_BASE, SIDE, tr_name  # noqa: E402

PIX = SIDE * SIDE
REC = CAP + PIX + 1


def _members(path: Path) -> Iterator[Tuple[str, bytes]]:
    """Arşivdeki (ad, bayt) çiftleri; klasör verilirse içindeki dosyalar."""
    if path.is_dir():
        for p in sorted(path.rglob("*")):
            if p.is_file():
                yield p.relative_to(path).as_posix(), p.read_bytes()
        return
    with tarfile.open(path, "r:*") as tf:
        for m in tf:
            if m.isfile():
                f = tf.extractfile(m)
                if f is not None:
                    yield m.name, f.read()


def read_cifar(path: Path) -> Dict[str, Tuple[np.ndarray, List[str]]]:
    """{"train"/"test": (görüntüler [N,32,32,3] uint8, Türkçe etiketler)} — CIFAR-10 ya da 100."""
    files = dict(_members(path))
    names10 = [k for k in files if k.endswith("batches.meta.txt")]
    names100 = [k for k in files if k.endswith("fine_label_names.txt")]
    if names10:
        src, step, off = "cifar10", 1 + 3 * PIX, 0
        labels = [x.strip() for x in files[names10[0]].decode("ascii").splitlines() if x.strip()]
        parts = {"train": sorted(k for k in files if "data_batch_" in k and k.endswith(".bin")),
                 "test": [k for k in files if k.endswith("test_batch.bin")]}
    elif names100:
        src, step, off = "cifar100", 2 + 3 * PIX, 1
        labels = [x.strip() for x in files[names100[0]].decode("ascii").splitlines() if x.strip()]
        parts = {"train": [k for k in files if k.endswith("train.bin")],
                 "test": [k for k in files if k.endswith("test.bin")]}
    else:
        raise SystemExit("%s: CIFAR ikili arşivi değil (batches.meta.txt / fine_label_names.txt yok)" % path)
    tr = [tr_name(src, n) for n in labels]
    out: Dict[str, Tuple[np.ndarray, List[str]]] = {}
    for split, keys in parts.items():
        raw = np.frombuffer(b"".join(files[k] for k in keys), dtype=np.uint8)
        if raw.size % step:
            raise SystemExit("%s: bozuk kayıt boyu (%d bayt, kayıt %d)" % (path, raw.size, step))
        raw = raw.reshape(-1, step)
        lab = raw[:, off].astype(np.int64)
        img = raw[:, step - 3 * PIX:].reshape(-1, 3, SIDE, SIDE).transpose(0, 2, 3, 1)
        out[split] = (np.ascontiguousarray(img), [tr[i] for i in lab])
    print("  %s · %s · eğitim %d · sınama %d · %d sınıf" % (path.name, src, len(out["train"][1]),
                                                            len(out["test"][1]), len(labels)), flush=True)
    return out


def kmeans_palette(img: np.ndarray, k: int, seed: int, sample: int = 400_000, iters: int = 16) -> np.ndarray:
    """Piksellerden k renklik palet (Lloyd k-ortalamalar, belirlenimci)."""
    rng = np.random.default_rng(seed)
    px = img.reshape(-1, 3)
    pts = px[rng.choice(px.shape[0], size=min(sample, px.shape[0]), replace=False)].astype(np.float32)
    cent = pts[rng.choice(pts.shape[0], size=k, replace=False)].copy()
    for _ in range(iters):
        idx = nearest(pts, cent)
        for j in range(k):
            sel = pts[idx == j]
            cent[j] = sel.mean(0) if sel.shape[0] else pts[rng.integers(pts.shape[0])]
    order = np.lexsort((cent[:, 2], cent[:, 1], cent[:, 0]))
    return np.clip(np.rint(cent[order]), 0, 255).astype(np.uint8)


def nearest(pts: np.ndarray, cent: np.ndarray, chunk: int = 1 << 18) -> np.ndarray:
    c = cent.astype(np.float32)
    cc = (c * c).sum(1)
    out = np.empty(pts.shape[0], np.int64)
    for i in range(0, pts.shape[0], chunk):
        p = pts[i:i + chunk].astype(np.float32)
        out[i:i + chunk] = np.argmin(cc[None, :] - 2.0 * p @ c.T, axis=1)
    return out


def quantize(img: np.ndarray, palette: np.ndarray) -> np.ndarray:
    """[N,32,32,3] -> [N,1024] palet sırası; 6 bitlik bir arama tablosuyla hızlı."""
    g = (np.arange(64, dtype=np.float32) * 4 + 2)
    cube = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
    lut = nearest(cube, palette).astype(np.uint8)
    q = (img >> 2).astype(np.int64)
    return lut[(q[..., 0] << 12) | (q[..., 1] << 6) | q[..., 2]].reshape(img.shape[0], PIX)


def records(idx: np.ndarray, caps: List[str]) -> bytes:
    """Kayıtları UTF-8 bayt olarak üretir (renkler U+E000.. -> 3 bayt)."""
    table = np.array([list(chr(PAL_BASE + i).encode("utf-8")) for i in range(256)], dtype=np.uint8)
    body = table[idx].reshape(idx.shape[0], -1)
    out = bytearray()
    for i in range(idx.shape[0]):
        cap = caps[i][:CAP].ljust(CAP)
        out += cap.encode("utf-8") + body[i].tobytes() + b"\n"
    return bytes(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CIFAR -> nexus-foto eğitim metni")
    ap.add_argument("--kaynak", nargs="+", required=True, help="cifar-10-binary.tar.gz / cifar-100-binary.tar.gz")
    ap.add_argument("--cikti", required=True)
    ap.add_argument("--renk", type=int, default=200, help="palet boyu (en çok 220)")
    ap.add_argument("--cevirme", action="store_true", help="yatay aynalanmış kopyaları ekleme")
    ap.add_argument("--sinama-her", type=int, default=5, help="test kümesinin her N'inci fotoğrafı sınamaya")
    ap.add_argument("--tohum", type=int, default=1)
    a = ap.parse_args(argv)
    if not 2 <= a.renk <= 220:
        raise SystemExit("--renk 2..220 olmalı (sözlük en çok 255 karakter; etiket harfleri de sığmalı)")
    out = Path(a.cikti)
    out.mkdir(parents=True, exist_ok=True)

    tr_img, tr_cap, te_img, te_cap = [], [], [], []
    for k in a.kaynak:
        d = read_cifar(Path(k))
        tr_img.append(d["train"][0]); tr_cap += d["train"][1]
        te_img.append(d["test"][0]); te_cap += d["test"][1]
    train = np.concatenate(tr_img)
    test = np.concatenate(te_img)
    pal = kmeans_palette(train, a.renk, a.tohum)
    print("  palet: %d renk" % len(pal), flush=True)

    q = quantize(train, pal)
    caps = list(tr_cap)
    if not a.cevirme:
        flip = q.reshape(-1, SIDE, SIDE)[:, :, ::-1].reshape(-1, PIX)
        q = np.concatenate([q, flip])
        caps = caps + caps
    order = np.random.default_rng(a.tohum).permutation(q.shape[0])
    with open(out / "foto.txt", "wb") as f:
        for i in range(0, order.shape[0], 20_000):
            sel = order[i:i + 20_000]
            f.write(records(q[sel], [caps[j] for j in sel]))
    keep = np.arange(0, test.shape[0], max(1, a.sinama_her))
    vq = quantize(test[keep], pal)
    (out / "foto-sinama.txt").write_bytes(records(vq, [te_cap[j] for j in keep]))

    err = float(np.abs(pal[quantize(train[:2000], pal)].reshape(-1, 3).astype(np.int64)
                       - train[:2000].reshape(-1, 3)).mean())
    counts = Counter(tr_cap)
    (out / "foto-ag.json").write_text(json.dumps(
        {"rec": REC, "cap": CAP, "side": SIDE, "pal_base": PAL_BASE, "palette": pal.tolist(),
         "classes": sorted(counts)}, ensure_ascii=False), encoding="utf-8")
    (out / "foto-ozet.json").write_text(json.dumps(
        {"egitim": int(q.shape[0]), "sinama": int(keep.shape[0]), "sinif": len(counts), "kayit": REC,
         "renk": int(len(pal)), "ortalama_renk_hatasi": round(err, 2), "aynali": not a.cevirme,
         "siniflar": dict(sorted(counts.items()))}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("  foto.txt %d kayıt · sınama %d · %d sınıf · kayıt %d karakter · palet hatası %.1f/255"
          % (q.shape[0], keep.shape[0], len(counts), REC, err), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
