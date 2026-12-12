"""nexus-video — saf Python ile prosedürel metinden videoya motoru.

Dürüst not: bu bir sinir ağı değildir. Türkçe (ve İngilizce) istem, kapalı ama geniş bir
sözlükle (ortamlar, hava olayları, nesneler, yazılar, kamera ve stil) çözümlenir; sahneler
kurallarla canlandırılır ve MP4 (H.264, ffmpeg ile) olarak kodlanır. GIF89a yalnızca istemde
"gif" geçerse, --gif verilirse ya da ffmpeg bulunamazsa üretilir.

    from nexus import video
    sonuc = video.generate("gün batımında denizde yüzen bir tekne")
    print(sonuc.files["mp4"])

Komut satırı: python -m nexus.video "istem" [--saniye 5] [--gif] ...
"""

from __future__ import annotations

import time
from collections import Counter
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from ..artifacts import Artifact, Reply
from .spec import ActorSpec, GraphicSpec, ShotSpec, VideoResult, VideoSpec

__all__ = ["VideoSpec", "VideoResult", "ShotSpec", "ActorSpec", "GraphicSpec", "parse", "generate",
           "capabilities", "ffmpeg_path", "handle", "MAX_SECONDS", "MAX_FPS", "MAX_FRAMES"]

MAX_SECONDS = 12.0
MAX_FPS = 24
MAX_FRAMES = 240
MAX_W, MAX_H = 640, 360
PALETTE_SAMPLES = 8


def parse(text: str) -> VideoSpec:
    """İstemi VideoSpec'e çevirir (hiçbir girdide hata fırlatmaz)."""
    from . import prompt as P
    spec = P.parse(text)
    modes = {g.mode for s in spec.shots for g in s.graphics}
    if "neon" in modes and "neon" in spec.unknown:
        spec.unknown.remove("neon")
    return spec


def ffmpeg_path() -> Optional[str]:
    """NEXUS_FFMPEG ortam değişkeni ya da PATH'teki ffmpeg."""
    from .encode import ffmpeg_path as _fp
    return _fp()


def _apply_options(spec: VideoSpec, seconds: Optional[float], fps: Optional[int],
                   size: Optional[Tuple[int, int]], seed: Optional[int]) -> None:
    notes = spec.notes
    if size:
        w, h = int(size[0]), int(size[1])
        if w > MAX_W or h > MAX_H:
            k = min(MAX_W / float(w), MAX_H / float(h))
            w, h = int(w * k), int(h * k)
            notes.append("Boyut sınırı nedeniyle %dx%d kullanıldı." % (w - w % 2, h - h % 2))
        spec.width = max(32, w) - (max(32, w) % 2)
        spec.height = max(32, h) - (max(32, h) % 2)
    if fps:
        f = int(fps)
        if f > MAX_FPS:
            notes.append("FPS en çok %d olabilir." % MAX_FPS)
        spec.fps = max(4, min(MAX_FPS, f))
    if seconds:
        s = float(seconds)
        if s > MAX_SECONDS:
            notes.append("Süre en çok %g sn olabilir." % MAX_SECONDS)
        s = max(0.5, min(MAX_SECONDS, s))
        old = spec.seconds or s
        for shot in spec.shots:
            shot.seconds = shot.seconds * s / old if old else s / max(1, len(spec.shots))
        spec.seconds = s
    if spec.seconds * spec.fps > MAX_FRAMES:
        spec.fps = max(4, int(MAX_FRAMES / spec.seconds))
        notes.append("Kare sınırı (%d) için fps %d yapıldı." % (MAX_FRAMES, spec.fps))
    if seed is not None:
        spec.seed = int(seed) & 0x7FFFFFFF


class _GifOut:
    """GIF çıktısı: paleti birkaç örnek kareden kurar (bellekte yalnızca onlar tutulur),
    kareleri sırayla yazar; yarıda kalırsa dosyayı siler."""

    def __init__(self, path: Path, tl, spec: VideoSpec) -> None:
        from .gif import GifWriter, Keyer, Quantizer, frame_delays, histogram, median_cut
        n = tl.n
        dither = 0.0 if spec.style in ("pixel",) else 8.0
        self.keyer = Keyer(spec.width, spec.height, dither=dither)
        samples = sorted({int(round(k * (n - 1) / max(1, PALETTE_SAMPLES - 1)))
                          for k in range(PALETTE_SAMPLES)})
        hist: Counter = Counter()
        for i in samples:
            histogram(self.keyer.keys(tl.frame(i), dither=False), hist, step=2)
        palette = median_cut(hist, 255) or [(0, 0, 0)]
        self.quant = Quantizer(palette)
        self.delays = frame_delays(n, spec.fps)
        self.path = Path(path)
        self.fp = open(self.path, "wb")
        try:
            self.writer = GifWriter(self.fp, spec.width, spec.height, palette)
        except BaseException:
            self.abort()
            raise

    def add(self, i: int, rgb: bytes) -> None:
        self.writer.add(self.quant.indices(self.keyer.keys(rgb)), self.delays[i])

    def close(self) -> Path:
        try:
            self.writer.close()
        finally:
            self.fp.close()
        return self.path

    def abort(self) -> None:
        self.fp.close()
        try:
            self.path.unlink()             # yarım dosya bırakma
        except OSError:
            pass


def _default_stem(title: str) -> Path:
    from ..paths import unique_stem
    return unique_stem("video", title or "nexus-video", (".gif", ".mp4", ".png"))


def generate(text: str, *, seconds: Optional[float] = None, fps: Optional[int] = None,
             size: Optional[Tuple[int, int]] = None, formats: Sequence[str] = ("mp4", "png"),
             out_stem: Optional[Path] = None, seed: Optional[int] = None,
             progress: Optional[Callable[[int, int], None]] = None, uhd: bool = True) -> VideoResult:
    """İstemden video üretir. Dosyalar `out_stem` + uzantı olarak yazılır.

    Varsayılan MP4 + PNG afiş. GIF istemde "gif" geçerse ya da `formats` içindeyse üretilir;
    ffmpeg yoksa ya da MP4 yazılamazsa video GIF olarak verilir.
    uhd (varsayılan): MP4 ve afiş 4K'ya (uzun kenar 3840) büyütülür; GIF ve kareler çizim boyutunda kalır."""
    from .compose import Timeline
    from .encode import Mp4Writer, write_png

    t0 = time.perf_counter()
    spec = parse(text)
    _apply_options(spec, seconds, fps, size, seed)
    fmts = [f.lower() for f in formats]
    if spec.want_mp4 and "mp4" not in fmts:
        fmts.append("mp4")
    if spec.want_gif and "gif" not in fmts:
        fmts.append("gif")
    if "gif" not in fmts and "mp4" not in fmts:
        fmts.append("mp4")
    notes: List[str] = list(spec.notes)
    stem = Path(out_stem) if out_stem is not None else _default_stem(spec.title)
    stem.parent.mkdir(parents=True, exist_ok=True)
    tl = Timeline(spec, notes)
    n = tl.n
    w, h = spec.width, spec.height
    files: Dict[str, Path] = {}
    out_w, out_h = w, h
    if uhd:
        from ..foto.buyut import target_size
        out_h, out_w = target_size(h, w)
        out_w, out_h = out_w - out_w % 2, out_h - out_h % 2

    # 1) MP4 kodlayıcı (ffmpeg); yoksa video GIF olur
    mp4_writer = None
    if "mp4" in fmts:
        ff = ffmpeg_path()
        if ff:
            mp4_writer = Mp4Writer(Path(str(stem) + ".mp4"), w, h, spec.fps, ff, out_size=(out_w, out_h))
            if mp4_writer.proc is None:
                notes.append("MP4 yazılamadı (%s); GIF üretildi." % mp4_writer.error)
                mp4_writer = None
        else:
            notes.append("MP4 için ffmpeg bulunamadı; GIF üretildi.")
        if mp4_writer is None and "gif" not in fmts:
            fmts.append("gif")

    # 2) kareleri sırayla üret ve kodla (GIF paleti yalnızca GIF gerekirse kurulur)
    gif = _GifOut(Path(str(stem) + ".gif"), tl, spec) if "gif" in fmts else None
    poster_i = n // 2
    poster: Optional[bytes] = None
    try:
        for i in range(n):
            rgb = tl.frame(i)
            if i == poster_i:
                poster = rgb
            if gif is not None:
                gif.add(i, rgb)
            if mp4_writer is not None:
                mp4_writer.write(rgb)
            if progress is not None:
                progress(i + 1, n)
        if gif is not None:
            files["gif"] = gif.close()
    except BaseException:
        if gif is not None:
            gif.abort()
        if mp4_writer is not None:
            mp4_writer.abort()
        raise
    if mp4_writer is not None:
        out = mp4_writer.close()
        if out is not None:
            files["mp4"] = out
        else:
            notes.append("MP4 yazılamadı: %s" % (mp4_writer.error or "bilinmeyen hata"))
            if "gif" not in files:         # video hiç kalmasın diye GIF'e dön (kareler aynı)
                gif = _GifOut(Path(str(stem) + ".gif"), tl, spec)
                try:
                    for i in range(n):
                        gif.add(i, tl.frame(i))
                    files["gif"] = gif.close()
                except BaseException:
                    gif.abort()
                    raise
                notes.append("Yerine GIF üretildi.")
    if "png" in fmts and poster is not None:
        from ..foto.buyut import available
        if (out_w, out_h) != (w, h) and available():
            import numpy as np
            from ..foto.buyut import to_4k
            from .encode import write_png_array
            files["png"] = write_png_array(Path(str(stem) + ".png"),
                                           to_4k(np.frombuffer(bytes(poster), np.uint8).reshape(h, w, 3)))
        else:
            files["png"] = write_png(Path(str(stem) + ".png"), w, h, poster)
    if "frames" in fmts:
        folder = Path(str(stem) + "_kareler")
        folder.mkdir(parents=True, exist_ok=True)
        for i in range(n):
            write_png(folder / ("kare_%03d.png" % i), w, h, tl.frame(i))
        files["frames"] = folder
    spec.notes = notes
    big = "mp4" in files     # 4K boyutu MP4'ün boyutudur (afiş numpy yoksa küçük kalabilir)
    return VideoResult(files=files, width=w, height=h, fps=spec.fps, frames=n,
                       seconds=spec.seconds, spec=spec, elapsed=round(time.perf_counter() - t0, 2),
                       notes=notes, out_width=out_w if big else w, out_height=out_h if big else h)


# ---------------------------------------------------------------------- yetenekler
_CAT_TITLES = (
    ("sky", "Ortam ve zaman"), ("terrain", "Arazi"), ("effect", "Hava ve efektler"),
    ("actor", "Nesneler ve karakterler"), ("graphic", "Yazı ve hareketli grafik"),
    ("mod", "Hareket"), ("camera", "Kamera"), ("style", "Stil"),
)


def capabilities() -> str:
    """nexus-video'nun anladıklarının Türkçe Markdown listesi."""
    from . import prompt as P
    groups: Dict[str, List[str]] = {}
    for row in P._VOCAB:
        cat, label = row[0], row[2]
        if cat == "skyweak":
            continue
        lst = groups.setdefault(cat, [])
        if label not in lst:
            lst.append(label)
    shapes = []
    for row in getattr(P, "_SHAPES3D", []):
        if row[1] not in shapes:
            shapes.append(row[1])
    lines = ["**nexus-video neler yapabilir?**", "",
             "Kurallarla çalışan prosedürel bir metinden-videoya motorudur; görüntüyü üreten bir sinir ağı değildir "
             "(isteğe bağlı küçük ağı yalnızca anlaşılmayan kelimeleri sözlüğe eşler). "
             "İstemi aşağıdaki sözlükle çözümler, sahneyi katman katman canlandırır ve MP4 "
             "üretir (istemde \"gif\" geçerse ya da ffmpeg yoksa GIF).", ""]
    for cat, title in _CAT_TITLES:
        items = groups.get(cat)
        if items:
            lines.append("- **%s:** %s" % (title, ", ".join(items)))
    if shapes:
        lines.append("- **3B çekim (nexus-3d ile):** %s ve nexus-3d'nin bildiği diğer şekiller"
                     % ", ".join(shapes[:18]))
    lines += [
        "- **Birden çok çekim:** \"önce gün doğuyor, sonra kuşlar uçuyor\" (sonra / ardından / en sonunda)",
        "- **Biçim:** varsayılan 4 sn · 12 fps · 320×180 çizilir, MP4 ve afiş 4K'ya (3840×2160) büyütülür; "
        "\"kare\", \"dikey\", \"hd\", \"640x360\", "
        "\"5 saniyelik\", \"24 fps\", \"gif olarak\"",
        "- **Yazı:** tırnak içindeki metin başlık olur (Türkçe harfler desteklenir)",
        "", "**Örnekler:** \"gün batımında denizde yüzen bir tekne\" · \"dönen kırmızı küp\" · "
        "\"gece şehirde yağmur, sonra gökkuşağı\" · \"'Merhaba Dünya' yazısı neon\"",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------- sohbet becerisi
def _fmt_files(files: Dict[str, Path]) -> List[str]:
    names = {"gif": "GIF", "mp4": "MP4", "png": "Afiş (PNG)", "frames": "Kareler"}
    out = []
    for k in ("mp4", "gif", "png", "frames"):
        if k in files:
            out.append("- %s: `%s`" % (names[k], files[k]))
    return out


def _neural_retry(text: str):
    """nexus-video ağı (varsa) anlaşılmayan kelimeleri video sözlüğüne eşler: (metin, not)."""
    try:
        from . import prompt as P
        from .. import neural as NN
        if NN.get("nexus-video") is None:
            return text, ""
        unknown = P.parse(text).unknown
        mapping = NN.normalize("nexus-video", unknown) if unknown else {}
        if not mapping:
            return text, ""
        text2 = NN.apply_mapping(text, mapping)
        if len(P.parse(text2).unknown) < len(unknown):
            return text2, NN.mapping_note(mapping)
    except Exception:
        pass
    return text, ""


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Video oluşturma isteğini yanıtlar; istek video değilse None döner."""
    if not isinstance(text, str) or not text.strip():
        return None
    from . import prompt as P
    state = state if isinstance(state, dict) else {}
    forced = bool(state.get("video.force"))
    if P.capability_question(text):
        return Reply(capabilities(), source="video")
    if not forced and not P.wants_video(text):
        return None
    if state.get("artifacts.disabled"):
        return Reply("Bu modda dosya üretilmiyor; video için **nexus-video** modelini ya da "
                     "tekli sohbeti kullan.", source="video")
    formats = ["mp4", "png"]
    if state.get("video.gif"):
        formats.append("gif")
    text, nnote = _neural_retry(text)
    try:
        res = generate(text, formats=formats, progress=state.get("video.progress"))
    except Exception as exc:  # üretim hatası sohbeti çökertmesin
        return Reply("Video üretilemedi: %s" % exc, source="video")
    spec = res.spec
    lines = ["**nexus-video · %s**" % (spec.title or "video"), ""]
    if nnote:
        lines += [nnote, ""]
    if spec.understood:
        lines.append("Anladıklarım: " + ", ".join(spec.understood))
    if spec.unknown:
        lines.append("Anlamadıklarım: " + ", ".join(spec.unknown))
    lines += ["", "`%g sn · %s · %d kare · %d fps · üretim %.1f sn`"
              % (res.seconds, res.size_text, res.frames, res.fps, res.elapsed), "",
              "**Dosyalar**"]
    lines += _fmt_files(res.files)
    for n in res.notes:
        lines.append("_%s_" % n)
    lines += ["", "_nexus-video kurallarla çalışan prosedürel bir motordur; isteğe bağlı küçük sinir ağı "
              "yalnızca anlaşılmayan kelimeleri sözlüğe eşler._",
              "Açmak için: `/ac`"]
    main = res.files.get("mp4") or res.files.get("gif")
    art = Artifact(kind="video", title=spec.title, path=str(main) if main else None,
                   files={k: str(v) for k, v in res.files.items()},
                   data={"width": res.out_width or res.width, "height": res.out_height or res.height,
                         "fps": res.fps,
                         "frames": res.frames, "seconds": res.seconds})
    if main:
        state["video.last"] = str(main)
    return Reply("\n".join(lines), artifacts=[art], source="video")
