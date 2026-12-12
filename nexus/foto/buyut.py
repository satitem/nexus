"""nexus/foto/buyut.py — fotoğrafları 4K'ya büyüten kurallı büyütücü (sinir ağı değil).

Yöntem: Lanczos-3 yeniden örnekleme, adım adım ×2 (ilk adım kesirli: 32 → 60 → 120 → … → 3840),
her ara adımda hafif keskinleştirme (unsharp mask). Tek seferde ×120 büyütmeye göre kenarlar daha
temiz kalır. Büyütme yeni ayrıntı uydurmaz; küçük fotoğrafı pürüzsüz ve keskin biçimde büyütür.

Bellek: son adım satır şeritleriyle yapılır (tam boy float dizi tutulmaz).

    from nexus.foto.buyut import to_4k
    big = to_4k(img)          # [h, w, 3] uint8 -> uzun kenarı 3840 piksel
"""

from __future__ import annotations

import math
from typing import Tuple

UHD = 3840                 # 4K uzun kenar
SHARPEN = 0.25             # ara adımlardaki keskinleştirme miktarı
_SHARP_MIN = 240           # bundan küçük adımlarda keskinleştirme yok (pikselleri büyütürdü)
_SHARP_MAX = 1100          # büyük adımlarda da yok: etkisi küçük, belleği çok
_STRIP = 192               # son adımda bir seferde işlenen çıktı satırı

__all__ = ["UHD", "available", "to_4k", "resize", "target_size"]


def available() -> bool:
    """4K büyütücü numpy ister (pip install nexus-ai[sinir]); yoksa çıktı küçük boyutta kalır."""
    try:
        import numpy  # noqa: F401
        return True
    except ImportError:
        return False


def target_size(h: int, w: int, long_side: int = UHD) -> Tuple[int, int]:
    k = long_side / float(max(h, w))
    return max(1, int(round(h * k))), max(1, int(round(w * k)))


def _taps(n_in: int, n_out: int, a: int = 3):
    """Lanczos-a ağırlıkları: her çıktı için 2a giriş indeksi ve ağırlığı (büyütme yönünde)."""
    import numpy as np
    scale = n_out / float(n_in)
    x = (np.arange(n_out, dtype=np.float64) + 0.5) / scale - 0.5
    left = np.floor(x).astype(np.int64) - a + 1
    idx = left[:, None] + np.arange(2 * a)[None, :]
    d = x[:, None] - idx
    w = np.sinc(d) * np.sinc(d / a)
    w[np.abs(d) >= a] = 0.0
    w /= w.sum(axis=1, keepdims=True)
    return np.clip(idx, 0, n_in - 1), w.astype(np.float32)


def _rows(a, idx, w):
    """Eksen 0 boyunca yeniden örnekle: a [H, W, C] -> [len(idx), W, C]."""
    out = a[idx[:, 0]]
    out *= w[:, 0, None, None]
    for k in range(1, idx.shape[1]):
        t = a[idx[:, k]]
        t *= w[:, k, None, None]
        out += t
    return out


def _cols(a, idx, w):
    """Eksen 1 boyunca yeniden örnekle: a [H, W, C] -> [H, len(idx), C]."""
    out = a[:, idx[:, 0]]
    out *= w[None, :, 0, None]
    for k in range(1, idx.shape[1]):
        t = a[:, idx[:, k]]
        t *= w[None, :, k, None]
        out += t
    return out


def resize(a, out_h: int, out_w: int):
    """float32 [H, W, C] -> float32 [out_h, out_w, C] (Lanczos-3)."""
    iy, wy = _taps(a.shape[0], out_h)
    ix, wx = _taps(a.shape[1], out_w)
    return _cols(_rows(a, iy, wy), ix, wx)


def _blur(a):
    """[1 4 6 4 1]/16 ile ayrılabilir bulanıklaştırma (kenar tekrarı)."""
    import numpy as np
    p = np.pad(a, ((2, 2), (0, 0), (0, 0)), mode="edge")
    v = (p[:-4] + p[4:] + 4.0 * (p[1:-3] + p[3:-1]) + 6.0 * p[2:-2]) * (1.0 / 16.0)
    p = np.pad(v, ((0, 0), (2, 2), (0, 0)), mode="edge")
    return (p[:, :-4] + p[:, 4:] + 4.0 * (p[:, 1:-3] + p[:, 3:-1]) + 6.0 * p[:, 2:-2]) * (1.0 / 16.0)


def _sharpen(a, amount: float):
    """a += amount * (a - bulanık(a)), yerinde."""
    import numpy as np
    b = _blur(a)
    b -= a
    b *= -amount
    a += b
    return np.clip(a, 0.0, 255.0, out=a)


def _plan(h: int, w: int, out_h: int, out_w: int):
    """Ara boyutlar: önce kesirli bir adım, sonra hedefe kadar tam ×2 adımlar."""
    ratio = max(out_h / float(h), out_w / float(w))
    n = max(0, int(math.floor(math.log2(ratio)))) if ratio > 1 else 0
    sizes = [(max(1, int(round(out_h / 2 ** i))), max(1, int(round(out_w / 2 ** i)))) for i in range(n, 0, -1)]
    if sizes and sizes[0] == (h, w):
        sizes = sizes[1:]
    return sizes


def to_4k(img, long_side: int = UHD, sharpen: float = SHARPEN):
    """[h, w, 3] uint8 -> uzun kenarı long_side olan [H, W, 3] uint8 (en-boy oranı korunur)."""
    import numpy as np
    src = np.asarray(img)
    if src.ndim != 3 or src.shape[2] != 3:
        raise ValueError("RGB [h, w, 3] dizi bekleniyor")
    h, w = src.shape[:2]
    out_h, out_w = target_size(h, w, long_side)
    a = src.astype(np.float32)
    for (sh, sw) in _plan(h, w, out_h, out_w):
        a = resize(a, sh, sw)
        if sharpen and _SHARP_MIN <= min(sh, sw) <= _SHARP_MAX:
            a = _sharpen(a, sharpen)
        else:
            np.clip(a, 0.0, 255.0, out=a)
    out = np.empty((out_h, out_w, 3), np.uint8)
    iy, wy = _taps(a.shape[0], out_h)
    ix, wx = _taps(a.shape[1], out_w)
    for r0 in range(0, out_h, _STRIP):          # son adım şeritlerle: tam boy float dizi tutulmaz
        r1 = min(out_h, r0 + _STRIP)
        part = _cols(_rows(a, iy[r0:r1], wy[r0:r1]), ix, wx)
        np.clip(np.rint(part, out=part), 0, 255, out=part)
        out[r0:r1] = part.astype(np.uint8)
    return out
