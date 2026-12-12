"""nexus/video/encode.py — PNG yazıcı (zlib), kare dizisi ve ffmpeg ile MP4.

MP4 yalnızca makinede ffmpeg varsa üretilir (ortam değişkeni NEXUS_FFMPEG veya PATH);
kareler rgb24 olarak standart girdiden borulanır.
"""

from __future__ import annotations

import os
import shutil
import struct
import subprocess
import zlib
from pathlib import Path
from typing import List, Optional, Sequence, Tuple


def png_bytes(w: int, h: int, rgb: bytes, level: int = 6) -> bytes:
    """RGB24 -> PNG (filtre 0, zlib)."""
    n3 = w * 3
    raw = b"".join(b"\x00" + bytes(rgb[y * n3:(y + 1) * n3]) for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, level)) + chunk(b"IEND", b""))


def write_png(path, w: int, h: int, rgb: bytes) -> Path:
    p = Path(path)
    p.write_bytes(png_bytes(w, h, rgb))
    return p


def write_png_array(path, img, level: int = 6, strip: int = 128) -> Path:
    """numpy [h, w, 3] uint8 -> PNG; Paeth filtresi (büyük, pürüzsüz fotoğraflarda çok daha küçük dosya).

    Satır şeritleriyle sıkıştırır: 4K bir fotoğrafta ek bellek birkaç MB'tır."""
    import numpy as np
    a = np.ascontiguousarray(img, dtype=np.uint8)
    h, w = a.shape[:2]
    n3 = w * 3
    flat = a.reshape(h, n3)
    comp = zlib.compressobj(level)
    body = bytearray()
    prev = np.zeros(n3, np.int16)
    for r0 in range(0, h, strip):
        x = flat[r0:r0 + strip].astype(np.int16)
        up = np.vstack([prev[None, :], x[:-1]])
        left = np.zeros_like(x)
        left[:, 3:] = x[:, :-3]
        ul = np.zeros_like(x)
        ul[:, 3:] = up[:, :-3]
        p = left + up - ul
        pa, pb, pc = np.abs(p - left), np.abs(p - up), np.abs(p - ul)
        pred = np.where((pa <= pb) & (pa <= pc), left, np.where(pb <= pc, up, ul))
        rows = np.empty((x.shape[0], n3 + 1), np.uint8)
        rows[:, 0] = 4
        rows[:, 1:] = (x - pred) & 0xFF
        body += comp.compress(rows.tobytes())
        prev = x[-1]
    body += comp.flush()

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    p = Path(path)
    p.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                  + chunk(b"IDAT", bytes(body)) + chunk(b"IEND", b""))
    return p


def read_png(data: bytes) -> Tuple[int, int, bytes]:
    """Kendi yazdığımız biçim (RGB8, filtre 0..4) için asgari PNG okuyucu."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("PNG imzası yok")
    pos = 8
    w = h = 0
    idat = bytearray()
    while pos < len(data):
        n = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + n]
        crc = struct.unpack(">I", data[pos + 8 + n:pos + 12 + n])[0]
        if zlib.crc32(tag + body) & 0xFFFFFFFF != crc:
            raise ValueError("PNG CRC hatası")
        if tag == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
            if depth != 8 or ctype != 2:
                raise ValueError("yalnızca RGB8 destekleniyor")
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break
        pos += 12 + n
    raw = zlib.decompress(bytes(idat))
    n3 = w * 3
    out = bytearray()
    prev = bytearray(n3)
    for y in range(h):
        f = raw[y * (n3 + 1)]
        row = bytearray(raw[y * (n3 + 1) + 1:(y + 1) * (n3 + 1)])
        for i in range(n3):
            a = row[i - 3] if i >= 3 else 0
            b = prev[i]
            c = prev[i - 3] if i >= 3 else 0
            if f == 1:
                row[i] = (row[i] + a) & 255
            elif f == 2:
                row[i] = (row[i] + b) & 255
            elif f == 3:
                row[i] = (row[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 255
        out += row
        prev = row
    return w, h, bytes(out)


def contact_sheet(frames: Sequence[bytes], w: int, h: int, cols: int = 0, gap: int = 4,
                  bg=(24, 24, 28)) -> Tuple[int, int, bytes]:
    """Kareleri yan yana dizer (görsel kontrol için)."""
    n = len(frames)
    cols = cols or n
    rows = (n + cols - 1) // cols
    W = cols * w + (cols + 1) * gap
    H = rows * h + (rows + 1) * gap
    out = bytearray(bytes(bg) * (W * H))
    for k, fr in enumerate(frames):
        cx = gap + (k % cols) * (w + gap)
        cy = gap + (k // cols) * (h + gap)
        for y in range(h):
            d = ((cy + y) * W + cx) * 3
            out[d:d + w * 3] = fr[y * w * 3:(y + 1) * w * 3]
    return W, H, bytes(out)


def ffmpeg_path() -> Optional[str]:
    env = os.environ.get("NEXUS_FFMPEG")
    if env:
        return env if Path(env).exists() else None
    return shutil.which("ffmpeg")


class Mp4Writer:
    """rgb24 kareleri ffmpeg'e borular; hata olursa yarım dosyayı siler."""

    def __init__(self, path: Path, w: int, h: int, fps: int, ffmpeg: str,
                 out_size: Optional[Tuple[int, int]] = None) -> None:
        """out_size verilirse ffmpeg kareleri Lanczos ile o boyuta büyütüp hafifçe keskinleştirir (4K)."""
        self.path = Path(path)
        self.error: Optional[str] = None
        self.frames = 0
        self.out_size = out_size if out_size and tuple(out_size) != (w, h) else None
        vf: List[str] = []
        if self.out_size:
            vf = ["-vf", "scale=%d:%d:flags=lanczos,unsharp=5:5:0.5:5:5:0.0" % self.out_size,
                  "-preset", "veryfast"]
        cmd = ([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", "%dx%d" % (w, h), "-r", str(fps), "-i", "-"] + vf
               + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-crf", "20",
                  str(self.path)])
        flags = 0
        if os.name == "nt":
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        try:
            self.proc: Optional[subprocess.Popen] = subprocess.Popen(
                cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                creationflags=flags)
        except OSError as e:
            self.proc = None
            self.error = "ffmpeg başlatılamadı: %s" % e

    def write(self, rgb: bytes) -> None:
        if self.proc is None or self.error:
            return
        try:
            assert self.proc.stdin is not None
            self.proc.stdin.write(rgb)
            self.frames += 1
        except (OSError, ValueError) as e:
            self.error = "ffmpeg kareleri kabul etmedi: %s" % e

    def close(self, timeout: Optional[float] = None) -> Optional[Path]:
        if timeout is None:
            timeout = 600.0 if self.out_size else 60.0
        if self.proc is None:
            return None
        err = b""
        try:
            assert self.proc.stdin is not None
            try:
                self.proc.stdin.close()
            except OSError:
                pass
            err = self.proc.stderr.read() if self.proc.stderr else b""
            self.proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
            self.error = "ffmpeg zaman aşımına uğradı"
        if self.proc.stderr:
            try:
                self.proc.stderr.close()
            except OSError:
                pass
        if not self.error and self.proc.returncode != 0:
            msg = err.decode("utf-8", "replace").strip().splitlines()
            self.error = "ffmpeg hata verdi" + (": " + msg[-1][:160] if msg else "")
        if self.error or not self.path.exists() or self.path.stat().st_size == 0:
            try:
                if self.path.exists():
                    self.path.unlink()
            except OSError:
                pass
            if not self.error:
                self.error = "ffmpeg çıktı üretmedi"
            return None
        return self.path

    def abort(self) -> None:
        if self.proc is not None:
            try:
                self.proc.kill()
                self.proc.wait()
            except OSError:
                pass
            for s in (self.proc.stdin, self.proc.stderr):
                try:
                    if s:
                        s.close()
                except OSError:
                    pass
        try:
            if self.path.exists():
                self.path.unlink()
        except OSError:
            pass
