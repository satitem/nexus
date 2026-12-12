"""nexus-foto — Türkçe istemden fotoğraf üreten, sıfırdan eğitilmiş küçük sinir ağı.

Ağ (nexus-foto, ~10,8 M parametre) karakter düzeyinde bir dil modelidir: her fotoğraf
"<etiket><1024 renk karakteri>" biçiminde bir metindir (tools/foto_veri.py, CIFAR-10 + CIFAR-100).
Ağ etiketten sonra 32×32 pikseli tek tek, paletten renk seçerek "yazar"; nexus bunu PNG'ye çevirip
büyütür. Ağırlık yoksa ya da istenen konu ağın bildiği 110 konudan biri değilse fotoğraf,
nexus-video'nun kurallı sahne motoruyla çizilir (bu durumda sinir ağı kullanılmaz).

    from nexus import foto
    sonuc = foto.generate("kırmızı bir gül fotoğrafı")
    print(sonuc.files["png"])

Komut satırı: python -m nexus.foto "istem" [--adet 4] [--tohum 7] [--kural]
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from ..artifacts import Artifact, Reply
from ..textutil import fold
from .classes import ALL, CAP, SIDE, subjects

__all__ = ["FotoResult", "find_subject", "generate", "sample_images", "wants_photo", "handle",
           "capabilities", "MAX_IMAGES", "UPSCALE"]

MAX_IMAGES = 9
UPSCALE = 8                      # 32 piksel -> 256 piksel
_SUFFIX = r"(?:lar|ler)?(?:i|u|si|su|yi|yu|in|un|nin|nun|a|e|ya|ye|da|de|ta|te|dan|den|tan|ten|la|le|yla|yle)?"
_SOFT = {"k": "g", "c": "c", "p": "b", "t": "d"}


@dataclass
class FotoResult:
    files: Dict[str, Path]
    subject: Optional[str]
    neural: bool
    count: int
    width: int
    height: int
    elapsed: float
    notes: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------- istem
def _name_rx(name: str) -> str:
    f = fold(name)
    words = f.split()
    last = words[-1]
    stems = [re.escape(last)]
    if len(last) > 2 and last[-1] in _SOFT:                     # köpek -> köpeği, ağaç -> ağacı
        stems.append(re.escape(last[:-1] + _SOFT[last[-1]]))
    head = r"\s+".join(re.escape(w) for w in words[:-1])
    core = "(?:%s)" % "|".join(stems)
    return r"\b" + (head + r"\s+" if head else "") + core + _SUFFIX + r"\b"


_SUBJECT_RX: List[Tuple[str, "re.Pattern[str]", int]] = []


def _subject_table() -> List[Tuple[str, "re.Pattern[str]", int]]:
    if not _SUBJECT_RX:
        for label, names in subjects().items():
            for n in names:
                _SUBJECT_RX.append((label, re.compile(_name_rx(n)), len(fold(n))))
    return _SUBJECT_RX


def find_subject(text: str) -> Optional[str]:
    """İstemdeki konu (Türkçe etiket) ya da None. Türkçede asıl ad sondadır ("denizde gemi"):
    en sonda biten eşleşme, eşitse en uzunu kazanır."""
    f = fold(text or "")
    best: Optional[Tuple[int, int, str]] = None
    for label, rx, size in _subject_table():
        for m in rx.finditer(f):
            key = (-m.end(), -size, label)
            if best is None or key < best:
                best = key
    return best[2] if best else None


def _count(text: str) -> int:
    f = fold(text or "")
    num = r"(\d{1,2}|iki|uc|dort|bes|alti|yedi|sekiz|dokuz)"
    m = (re.search(r"\b" + num + r"\s+(?:tane\s+|adet\s+)?(?:[a-z]+\s+){0,3}?(?:foto\w*|resim\w*|resm\w*|"
                   r"gorsel\w*|ornek\w*)", f)
         or re.search(r"\b(bir|\d{1,2})\s+(?:tane|adet)\b", f))
    if not m:
        return 4
    words = {"bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9}
    v = words.get(m.group(1)) or int(m.group(1))
    return max(1, min(MAX_IMAGES, v))


def _seed(text: str) -> int:
    return int(hashlib.md5(fold(text or "").encode("utf-8")).hexdigest()[:8], 16)


# ---------------------------------------------------------------------- sinir ağı
def stepper(net, n: int, T_max: int):
    """Toplu, KV önbellekli ileri geçiş: step(tokens [n, T], pos) -> son konumun logitleri [n, V].
    Önbellek önceden ayrılır; K devrik ([.., hd, T]) tutulur ki iki dikkat çarpımı da kopyasız BLAS'a
    gitsin (devrik görünümle numpy her adımda tüm önbelleği kopyalıyordu: 1000. pikselde ~3 kat yavaş)."""
    import math
    import numpy as np
    from ..neural.net import _gelu, _ln, _softmax

    P = net.p
    L, H, d = net.n_layer, net.n_head, net.d
    hd = d // H
    Kt = np.zeros((L, n, H, hd, T_max), dtype=np.float32)
    Vc = np.zeros((L, n, H, T_max, hd), dtype=np.float32)
    scale = 1.0 / math.sqrt(hd)

    def step(tokens, pos: int):
        T = tokens.shape[1]
        h = P["tok_emb"][tokens] + P["pos_emb"][pos:pos + T]
        for l in range(L):
            pre = "h%d." % l
            x = _ln(h, P[pre + "ln1_g"], P[pre + "ln1_b"])
            qkv = x @ P[pre + "qkv_w"] + P[pre + "qkv_b"]
            q, k, v = np.split(qkv, 3, axis=-1)
            q = q.reshape(n, T, H, hd).transpose(0, 2, 1, 3)
            Kt[l, :, :, :, pos:pos + T] = k.reshape(n, T, H, hd).transpose(0, 2, 3, 1)
            Vc[l, :, :, pos:pos + T] = v.reshape(n, T, H, hd).transpose(0, 2, 1, 3)
            att = (q @ Kt[l, :, :, :, :pos + T]) * scale
            vv = Vc[l, :, :, :pos + T]
            if T > 1:
                att = att + np.concatenate([np.zeros((T, pos), np.float32),
                                            np.triu(np.full((T, T), -1e9, np.float32), 1)], axis=1)
            y = (_softmax(att) @ vv).transpose(0, 2, 1, 3).reshape(n, T, d)
            h = h + y @ P[pre + "proj_w"] + P[pre + "proj_b"]
            x = _ln(h, P[pre + "ln2_g"], P[pre + "ln2_b"])
            h = h + _gelu(x @ P[pre + "fc_w"] + P[pre + "fc_b"]) @ P[pre + "out_w"] + P[pre + "out_b"]
        h = _ln(h[:, -1], P["lnf_g"], P["lnf_b"])
        return (h @ P["tok_emb"].T).astype(np.float64)

    return step


BATCH = 4                    # birlikte üretilen fotoğraf sayısı (bellek sınırı)

_BLAS_FUNCS = (("scipy_openblas_set_num_threads64_", "scipy_openblas_get_num_threads64_"),
               ("scipy_openblas_set_num_threads", "scipy_openblas_get_num_threads"),
               ("openblas_set_num_threads64_", "openblas_get_num_threads64_"),
               ("openblas_set_num_threads", "openblas_get_num_threads"))


def _openblas_threads():
    """numpy'nin kendi OpenBLAS'ının (set, get) iş parçacığı işlevleri; bulunamazsa None.
    Piksel piksel üretimde her adım ~300 küçük matris çarpımıdır: OpenBLAS'ın her birini 20 iş
    parçacığına bölmesi hesabın kendisinden pahalıdır (ölçüldü: 4 fotoğraf 43 sn → tek iş parçacığıyla 17 sn)."""
    import ctypes
    import glob
    import numpy as np
    base = os.path.dirname(np.__file__)
    for folder in (base + ".libs", os.path.join(base, ".libs"), os.path.join(os.path.dirname(base), "numpy.libs")):
        for path in sorted(glob.glob(os.path.join(folder, "*openblas*"))):
            try:
                lib = ctypes.CDLL(path)      # zaten yüklü kitaplığın aynısını verir
            except OSError:
                continue
            for setn, getn in _BLAS_FUNCS:
                if hasattr(lib, setn) and hasattr(lib, getn):
                    return getattr(lib, setn), getattr(lib, getn)
    return None


@contextlib.contextmanager
def _single_thread_blas():
    funcs = None
    try:
        funcs = _openblas_threads()
    except Exception:
        funcs = None
    if funcs is None:
        yield
        return
    setn, getn = funcs
    old = int(getn())
    setn(1)
    try:
        yield
    finally:
        setn(old)


def sample_images(net, label: str, n: int = 4, seed: int = 0, temperature: float = 1.0, top_k: int = 0,
                  progress: Optional[Callable[[int, int], None]] = None):
    """Etiketten n fotoğraf: [n, side, side, 3] uint8. KV önbellekli, toplu (numpy).
    En çok BATCH fotoğraf birlikte üretilir: önbellek 4 fotoğrafta ~77 MB, 9'da ~174 MB olurdu."""
    import numpy as np
    sizes = [min(BATCH, n - i) for i in range(0, max(1, n), BATCH)]
    parts = []
    with _single_thread_blas():
        for k, m in enumerate(sizes):
            prog = None
            if progress is not None:
                def prog(i: int, tot: int, _k: int = k) -> None:
                    progress(_k * tot + i, len(sizes) * tot)
            parts.append(_sample_images(net, label, m, seed + k, temperature, top_k, prog))
    return np.concatenate(parts)


def _sample_images(net, label, n, seed, temperature, top_k, progress):
    import numpy as np

    cfg = net.cfg
    cap, side, base = int(cfg["cap"]), int(cfg["side"]), int(cfg["pal_base"])
    pal = np.asarray(cfg["palette"], dtype=np.uint8)
    pix = side * side
    if cap + pix - 1 > net.ctx:
        raise ValueError("ağ bağlamı bir fotoğrafa yetmiyor")
    V = len(net.chars)
    pal_ids = np.array([net.stoi.get(chr(base + i), 0) for i in range(len(pal))], dtype=np.int64)
    ok = pal_ids > 0
    if not ok.any():
        raise ValueError("ağ sözlüğünde palet rengi yok")
    tok2pal = np.zeros(V, dtype=np.int64)
    tok2pal[pal_ids[ok]] = np.nonzero(ok)[0]
    allowed = np.full(V, -np.inf, dtype=np.float64)
    allowed[pal_ids[ok]] = 0.0
    step = stepper(net, n, cap + pix)

    rng = np.random.default_rng(seed)
    prefix = np.asarray(net.encode(label[:cap].ljust(cap)), dtype=np.int64)
    logits = step(np.tile(prefix, (n, 1)), 0)
    out = np.zeros((n, pix), dtype=np.int64)
    t = max(1e-3, float(temperature))
    for i in range(pix):
        z = logits / t + allowed
        if top_k and top_k < int(ok.sum()):
            kth = np.partition(z, -top_k, axis=1)[:, -top_k][:, None]
            z = np.where(z >= kth, z, -np.inf)
        tok = np.argmax(z + rng.gumbel(size=z.shape), axis=1)
        out[:, i] = tok2pal[tok]
        if progress is not None and (i % 32 == 31 or i == pix - 1):
            progress(i + 1, pix)
        if i < pix - 1:
            logits = step(tok[:, None], cap + i)
    return pal[out].reshape(n, side, side, 3)


def upscale(img, k: int = UPSCALE):
    """[h, w, 3] uint8 -> çift doğrusal büyütme (numpy)."""
    import numpy as np
    h, w, _ = img.shape
    a = img.astype(np.float32)

    def axis(n_in: int, n_out: int):
        x = np.clip((np.arange(n_out) + 0.5) / k - 0.5, 0, n_in - 1)
        i0 = np.floor(x).astype(np.int64)
        i1 = np.minimum(i0 + 1, n_in - 1)
        return i0, i1, (x - i0).astype(np.float32)

    y0, y1, fy = axis(h, h * k)
    x0, x1, fx = axis(w, w * k)
    rows = a[y0] * (1 - fy)[:, None, None] + a[y1] * fy[:, None, None]
    out = rows[:, x0] * (1 - fx)[None, :, None] + rows[:, x1] * fx[None, :, None]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def grid(images, gap: int = 8, bg=(24, 24, 28)):
    import numpy as np
    n = len(images)
    cols = 2 if n == 4 else min(n, 3)
    rows = (n + cols - 1) // cols
    h, w, _ = images[0].shape
    out = np.empty((rows * h + (rows + 1) * gap, cols * w + (cols + 1) * gap, 3), np.uint8)
    out[:] = bg
    for i, im in enumerate(images):
        r, c = divmod(i, cols)
        y, x = gap + r * (h + gap), gap + c * (w + gap)
        out[y:y + h, x:x + w] = im
    return out


# ---------------------------------------------------------------------- üretim
def _default_stem(title: str) -> Path:
    from ..paths import unique_stem
    return unique_stem("foto", title or "nexus-foto", (".png",))


def _procedural(text: str, stem: Path, seed: Optional[int], uhd: bool = True) -> Tuple[Path, int, int, List[str]]:
    """nexus-video'nun sahne motoruyla tek kare (sinir ağı değil); uhd ise 4K'ya büyütülür."""
    from .. import video as VID
    from ..video.compose import Timeline
    from ..video.encode import write_png
    spec = VID.parse(text)
    notes: List[str] = []
    VID._apply_options(spec, 1.0, 4, (spec.width * 2, spec.height * 2), seed)
    tl = Timeline(spec, notes)
    rgb = tl.frame(tl.n // 2)
    notes = [n for n in notes if "başlık kartı" not in n]
    if uhd:
        import numpy as np
        from ..video.encode import write_png_array
        from .buyut import to_4k
        big = to_4k(np.frombuffer(bytes(rgb), np.uint8).reshape(spec.height, spec.width, 3))
        path = write_png_array(Path(str(stem) + ".png"), big)
        return path, big.shape[1], big.shape[0], notes
    path = write_png(Path(str(stem) + ".png"), spec.width, spec.height, rgb)
    return path, spec.width, spec.height, notes


def generate(text: str, *, n: Optional[int] = None, seed: Optional[int] = None,
             out_stem: Optional[Path] = None, use_net: bool = True,
             progress: Optional[Callable[[int, int], None]] = None, uhd: bool = True) -> FotoResult:
    """İstemden fotoğraf üretir: ağ konuyu biliyorsa n fotoğraf (ızgara + tek tek), yoksa kurallı sahne.

    uhd (varsayılan): her fotoğraf 4K'ya (uzun kenar 3840) büyütülür; ızgara hızlı bakış için küçük kalır."""
    t0 = time.perf_counter()
    subject = find_subject(text)
    count = max(1, min(MAX_IMAGES, int(n))) if n else _count(text)
    seed = _seed(text) if seed is None else int(seed)
    stem = Path(out_stem) if out_stem is not None else _default_stem(subject or text[:40])
    stem.parent.mkdir(parents=True, exist_ok=True)
    notes: List[str] = []
    if uhd:
        from .buyut import available
        if not available():
            uhd = False
            notes.append("4K büyütme için numpy gerekli (pip install numpy); fotoğraf küçük boyutta kaldı.")
    net = None
    if use_net:
        from .. import neural as NN
        net = NN.get("nexus-foto")
        if net is not None and not {"cap", "side", "palette", "pal_base"} <= set(net.cfg):
            notes.append("nexus-foto ağırlık dosyası fotoğraf ayarlarını içermiyor; kurallı çizim kullanıldı.")
            net = None
    known = set(net.cfg.get("classes") or [x[1] for x in ALL]) if net is not None else set()
    if net is not None and subject in known:
        from ..video.encode import write_png
        imgs = sample_images(net, subject, count, seed, progress=progress)
        files: Dict[str, Path] = {}
        if count > 1:                                   # hızlı bakış ızgarası (256 piksellik kareler)
            g = grid([upscale(im) for im in imgs])
            files["png"] = write_png(Path(str(stem) + ".png"), g.shape[1], g.shape[0], g.tobytes())
        width = height = 0
        for i, im in enumerate(imgs, 1):
            if uhd:
                from ..video.encode import write_png_array
                from .buyut import to_4k
                one = to_4k(im)
                path = write_png_array(Path("%s-%d.png" % (stem, i) if count > 1 else str(stem) + ".png"), one)
            else:
                one = upscale(im)
                path = write_png(Path("%s-%d.png" % (stem, i) if count > 1 else str(stem) + ".png"),
                                 one.shape[1], one.shape[0], one.tobytes())
            files["png%d" % i if count > 1 else "png"] = path
            height, width = one.shape[:2]
            del one
        return FotoResult(files, subject, True, count, width, height,
                          round(time.perf_counter() - t0, 2), notes)
    if net is not None and subject is None:
        notes.append("nexus-foto ağı istemde bildiği bir konu bulamadı; sahne kurallarla çizildi.")
    elif net is not None:
        notes.append("nexus-foto ağı \"%s\" konusunu bilmiyor; sahne kurallarla çizildi." % subject)
    path, w, h, more = _procedural(text, stem, seed, uhd)
    return FotoResult({"png": path}, subject, False, 1, w, h, round(time.perf_counter() - t0, 2), notes + more)


# ---------------------------------------------------------------------- sohbet becerisi
_NOUN = re.compile(r"\b(?:foto\w*|fotograf\w*|resim|resmi|resmini|resimler\w*|gorsel\w*|goruntu\w*|"
                   r"nexus foto|image|photo\w*|picture)\b")
_VERB = re.compile(r"\b(?:yap\w*|ciz\w*|uret\w*|olustur\w*|ver|versene|verir misin|goster\w*|hazirla\w*|"
                   r"istiyorum|isterim|make|create|generate|draw)\b")
_BLOCK = re.compile(r"\b(?:nasil|nedir|ne demek|nelerdir|kimdir|kim|hangi\w*|oner\w*|tavsiye\w*|indir\w*|"
                    r"yukle\w*|cek\w*|duzenle\w*|kirp\w*|boyutlandir\w*|format\w*|donustur\w*|sikistir\w*|"
                    r"kod\w*|python|javascript|program\w*|uygulama\w*|video\w*|animasyon\w*|hareketli|gif\w*|"
                    r"3d|3b|sayfa\w*|site\w*|web|html|galeri\w*|sarki\w*|muzik\w*)\b")
_CAPS = re.compile(r"\b(?:neler yapabilir\w*|ne yapabilir\w*|yetenek\w*|hangi konu\w*|neleri bilir\w*)\b")


def wants_photo(text: str) -> bool:
    """Açık fotoğraf/resim üretme isteği mi? (muhafazakâr)"""
    if not text or not text.strip() or text.strip().startswith("/"):
        return False
    f = fold(text)
    if not _NOUN.search(f) or _BLOCK.search(f):
        return False
    if _VERB.search(f):
        return True
    # "denizde gemi fotoğrafı" / "kedi resmi": bilinen konu + iyelikli fotoğraf adı
    return bool(re.search(r"\b(?:fotograf(?:i|lari)|foto(?:su|lari)|resm(?:i|ini)|resimleri|gorsel(?:i|leri))\b", f)
                and find_subject(text))


def capabilities() -> str:
    labels = sorted({x[1] for x in ALL}, key=fold)
    return "\n".join([
        "**nexus-foto** — Türkçe istemden fotoğraf üretir (sıfırdan eğitilmiş küçük sinir ağı).",
        "",
        "- **Nasıl:** ~10,8 M parametreli ağ, etiketten sonra 32×32 pikseli tek tek palet rengi seçerek "
        "üretir; nexus her fotoğrafı 4K'ya (3840×3840) büyütür. Varsayılan 4 aday, \"9 fotoğraf\" gibi sayı "
        "verilebilir.",
        "- **Bildiği %d konu (CIFAR-10 + CIFAR-100):** %s" % (len(labels), ", ".join(labels)),
        "- **Bilmediği konu ya da ağ yoksa:** sahne nexus-video'nun kurallı çizim motoruyla tek kare "
        "olarak çizilir (gün batımı, deniz, şehir, yağmur, roket...; bu durumda sinir ağı kullanılmaz).",
        "",
        "_Dürüst not: ağ 32×32 piksel üretir; 4K büyütme (Lanczos + keskinleştirme, sinir ağı değil) "
        "pürüzsüz ve büyük yapar ama yeni ayrıntı eklemez. Ağ yalnızca bu konuları öğrendi; renk/sayı gibi "
        "ayrıntıları anlamaz._",
        "",
        "**Örnekler:** \"kedi fotoğrafı yap\" · \"bir gül resmi çiz\" · \"9 tane at fotoğrafı\" · "
        "\"gün batımında deniz fotoğrafı\"",
    ])


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Fotoğraf isteğini yanıtlar; istek fotoğraf değilse None döner."""
    if not isinstance(text, str) or not text.strip():
        return None
    state = state if isinstance(state, dict) else {}
    forced = bool(state.get("photo.force"))
    f = fold(text)
    if _CAPS.search(f) and ("foto" in f or forced):
        return Reply(capabilities(), source="photo")
    if not forced and not wants_photo(text):
        return None
    if state.get("artifacts.disabled"):
        return Reply("Bu modda dosya üretilmiyor; fotoğraf için **nexus-foto** modelini kullan.", source="photo")
    try:
        res = generate(text, progress=state.get("photo.progress"))
    except Exception as exc:  # üretim hatası sohbeti çökertmesin
        return Reply("Fotoğraf üretilemedi: %s" % exc, source="photo")
    title = res.subject or "sahne"
    lines = ["**nexus-foto · %s**" % title, ""]
    if res.neural:
        lines.append("`%d fotoğraf · %d×%d piksel üretildi, %d×%d boyutuna büyütüldü · %.1f sn`"
                     % (res.count, SIDE, SIDE, res.width, res.height, res.elapsed))
    else:
        lines.append("`kurallı sahne · %d×%d · %.1f sn`" % (res.width, res.height, res.elapsed))
    lines += ["", "**Dosyalar**"]
    main = res.files.get("png")
    if main:
        lines.append("- %s: `%s`" % ("Izgara (küçük önizleme)" if res.count > 1 else "Fotoğraf (PNG)", main))
    extra = [k for k in res.files if k != "png"]
    if extra:
        lines.append("- Tek tek (%d×%d): %s" % (res.width, res.height, ", ".join("`%s`" % res.files[k].name for k in extra)))
    for n in res.notes:
        lines.append("_%s_" % n)
    if res.neural:
        from .. import neural as NN
        lines += ["", "_%s_" % NN.footer("nexus-foto"),
                  "_32×32 piksellik fotoğraflar 4K'ya büyütüldü; büyütme yeni ayrıntı eklemediği için yumuşak "
                  "görünür. Ağ renk ve ayrıntı istemini anlamaz._"]
    else:
        lines += ["", "_Bu görüntü sinir ağıyla değil, nexus-video'nun kurallı sahne motoruyla çizildi._"]
    lines.append("Açmak için: `/ac`")
    art = Artifact(kind="image", title=title, path=str(main) if main else None,
                   files={k: str(v) for k, v in res.files.items()},
                   data={"subject": res.subject, "neural": res.neural, "count": res.count,
                         "width": res.width, "height": res.height})
    if main:
        state["photo.last"] = str(main)
    return Reply("\n".join(lines), artifacts=[art], source="photo")
