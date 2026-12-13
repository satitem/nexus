"""nexus/neural — her nexus modelinin kendi, sıfırdan eğitilmiş küçük sinir ağı (isteğe bağlı).

Hazır model ya da dış API yoktur: ağların mimarisi ve eğitim kodu bu depodadır
(tools/sinir_egit.py, JAX; Kaggle TPU defteri: kaggle/nexus_sinir_egitim.ipynb). Eğitilen
ağırlıklar `NEXUS_SINIR` klasöründe (varsayılan ~/.nexus/sinir) `<model>.npz` olarak durur;
dosya yoksa nexus eskisi gibi yalnızca kurallarla çalışır. Çıkarım yalnızca numpy ister.

Ağlar (nexus-code dışında hepsi ~10,8 milyon parametre: d=384, 6 katman, 6 dikkat başı):
  * nexus-mini  — dil modeli, Vikipedi madde girişleri  -> kayıtsız "X nedir" için tanım taslağı
  * nexus-core  — dil modeli, Türkçe Vikipedi            -> tanım taslağı
  * nexus-deep  — dil modeli, Türkçe Vikipedi, 512 karakter bağlam -> daha uzun taslak
  * nexus-code  — ~60 M parametreli BPE dil modeli (d=640, 10 katman), gerçek kod (Rosetta Code,
                  CodeSearchNet, github-code-clean) + 135 dil paketi -> kod isteğini önce ağ yazar;
                  aday derleyici/ayrıştırıcıdan (çalıştırmadan) geçmezse hazır örnek gösterilir
  * nexus-video — kelime sınıflandırıcı                   -> anlaşılmayan kelimeyi video sözlüğüne eşler
  * nexus-3d    — kelime sınıflandırıcı                   -> anlaşılmayan kelimeyi 3B sözlüğüne eşler
  * nexus-musix — dil modeli, makam müziği notası (SymbTr) -> makam/usul/güfteli şarkı notası
                  (eğitimde ayrı tutulan eserlerle sınanır; ezber başlayınca en iyi ağırlık saklanır)
  * nexus-foto  — dil modeli, fotoğraf "metni" (CIFAR-10/100: etiket + 32×32 palet rengi)
                  -> Türkçe istemden 32×32 fotoğraf (nexus/foto); her örnek tam bir fotoğraftır
"""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence

TARGET_STEPS = 10_000_000
ARCH = {"d": 384, "n_layer": 6, "n_head": 6}
# nexus-code 2: gerçek kod verisiyle (Rosetta Code, CodeSearchNet, github-code-clean) eğitilen
# ~60 M parametreli BPE ağı; bellek için eğitimde bloklar yeniden hesaplanır (remat)
CODE_ARCH = {"d": 640, "n_layer": 10, "n_head": 10, "remat": True}
CODE_VOCAB = 16384
NONE_LABEL = "<yok>"


@dataclass(frozen=True)
class NetSpec:
    key: str            # nexus model anahtarı
    kind: str           # "lm" | "cls"
    data: str           # eğitim verisi adı (tools/sinir_veri.py)
    ctx: int            # bağlam (karakter)
    batch: int          # eğitim yığını
    role: str           # Türkçe görev tanımı
    arch: Optional[dict] = None     # ağa özgü mimari (yoksa ARCH)
    tokenizer: str = "char"         # "char" | "bpe" (nexus/neural/bpe.py)


NETS: Dict[str, NetSpec] = {s.key: s for s in (
    NetSpec("nexus-mini", "lm", "wiki-giris", 256, 16, "kayıtsız tanım sorularına taslak (Vikipedi girişleri)"),
    NetSpec("nexus-core", "lm", "wiki", 256, 16, "kayıtsız tanım sorularına taslak (Türkçe Vikipedi)"),
    NetSpec("nexus-deep", "lm", "wiki", 512, 8, "daha uzun bağlamlı tanım taslağı (Türkçe Vikipedi)"),
    NetSpec("nexus-code", "lm", "kod2", 512, 64, "kod isteklerine ağın kendi yazdığı kod (derleyiciyle denetlenir)",
            arch=CODE_ARCH, tokenizer="bpe"),
    NetSpec("nexus-video", "cls", "video-kelime", 32, 256, "anlaşılmayan kelimeyi video sözlüğüne eşler"),
    NetSpec("nexus-3d", "cls", "3d-kelime", 32, 256, "anlaşılmayan kelimeyi 3B sözlüğüne eşler"),
    NetSpec("nexus-musix", "lm", "musix", 512, 8, "makam, usul ve güfteli Türkçe şarkı notası besteler"),
    NetSpec("nexus-foto", "lm", "foto", 1048, 8, "Türkçe istemden 32×32 fotoğraf üretir (CIFAR-10/100)"),
)}

# Metin değil görüntü yazan dil modelleri (`/sinir yaz` bunlarda anlamsız olur)
IMAGE_DATA = ("foto",)

# Metin taslağı (define / code_draft) üretebilen dil modelleri
TEXT_DATA = ("wiki", "wiki-giris")

_cache: Dict[str, object] = {}
_errors: Dict[str, str] = {}


def weights_dir() -> Path:
    env = os.environ.get("NEXUS_SINIR")
    return Path(env).expanduser() if env else Path.home() / ".nexus" / "sinir"


def weights_path(key: str) -> Path:
    return weights_dir() / f"{key}.npz"


def numpy_ok() -> bool:
    try:
        import numpy  # noqa: F401
        return True
    except Exception:
        return False


def reset() -> None:
    """Yüklü ağları unutur (ağırlık klasörü değişince)."""
    _cache.clear()
    _errors.clear()


def get(key: str):
    """Modelin ağı (Net) ya da None — ağırlık yoksa, numpy yoksa veya dosya bozuksa."""
    if key not in NETS:
        return None
    if key in _cache:
        return _cache[key]
    net = None
    path = weights_path(key)
    if path.is_file() and numpy_ok():
        try:
            from .net import Net
            net = Net(str(path))
            if net.kind != NETS[key].kind:
                _errors[key] = "ağ türü uyuşmuyor (%s)" % net.kind
                net = None
        except Exception as exc:          # bozuk dosya nexus'u çökertmesin
            _errors[key] = str(exc)
            net = None
    _cache[key] = net
    return net


def _fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def status() -> str:
    """Ağların durumu (Markdown)."""
    lines = ["**nexus sinir ağları** — sıfırdan eğitilmiş, her modelin kendi ağı (hedef: "
             f"{_fmt_int(TARGET_STEPS)} adım; ~10,8 M parametre, nexus-code ~60 M)", "",
             f"Ağırlık klasörü: `{weights_dir()}`", ""]
    if not numpy_ok():
        lines.append("_numpy kurulu değil; ağlar için `pip install numpy` gerekir._")
        lines.append("")
    for key, spec in NETS.items():
        net = get(key)
        if net is not None:
            loss = net.cfg.get("loss")
            extra = f" · kayıp {loss:.3f}" if isinstance(loss, (int, float)) else ""
            lines.append(f"- **{key}** — {spec.role}: **yüklü** · {_fmt_int(net.n_params)} parametre · "
                         f"{_fmt_int(net.steps)} adım eğitildi{extra}")
        else:
            why = _errors.get(key, "ağırlık dosyası yok")
            lines.append(f"- **{key}** — {spec.role}: _yok_ ({why})")
    lines += ["", "Eğitim: Kaggle'da `kaggle/nexus_sinir_egitim.ipynb` (TPU) ya da "
              "`python tools/sinir_egit.py`. Ağırlık yoksa nexus yalnızca kurallarla çalışır."]
    return "\n".join(lines)


def footer(key: str) -> str:
    """Ağ çıktısının altına yazılan dürüst not."""
    net = get(key)
    if net is None:
        return ""
    return (f"{key} sinir ağı · {_fmt_int(net.n_params)} parametre · {_fmt_int(net.steps)} adım eğitildi · "
            "sıfırdan eğitilmiş küçük bir ağın tahmini; doğruluğu garanti değil")


def _tr_cap(s: str) -> str:
    if not s:
        return s
    first = {"i": "İ", "ı": "I"}.get(s[0], s[0].upper())
    return first + s[1:]


def _cls_input(key: str, w: str) -> str:
    """Video sözlüğü ASCII'ye katlanmış çalışır; 3B sözlüğü Türkçe harfleri korur."""
    from ..textutil import fold_word, tr_lower
    return fold_word(w) if key == "nexus-video" else tr_lower(w)


def explain_words(key: str, words: Sequence[str]) -> List[tuple]:
    """`/sinir eşle`: her kelime için (kelime, etiket, olasılık)."""
    spec = NETS.get(key)
    net = get(key)
    if spec is None or spec.kind != "cls" or net is None or not words:
        return []
    probs = net.cls_probs([_cls_input(key, w) for w in words])
    out = []
    for w, row in zip(words, probs):
        i = int(row.argmax())
        out.append((w, net.labels[i] if i < len(net.labels) else NONE_LABEL, float(row[i])))
    return out


def _seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16)


_SENT_END = re.compile(r"(?<=[.!?])\s")


def _trim_sentences(text: str, max_chars: int) -> str:
    """Taslağı son tam cümlede keser."""
    text = text.replace("\n\n", "\n").strip()
    if len(text) > max_chars:
        text = text[:max_chars]
    cut = [m.start() for m in _SENT_END.finditer(text + " ")]
    if cut:
        text = text[:cut[-1]]
    return text.strip()


def define(model_key: str, topic: str, max_chars: int = 320) -> Optional[str]:
    """Konu için dil modelinden tanım taslağı ("Konu, ...") ya da None."""
    spec = NETS.get(model_key)
    if spec is None or spec.kind != "lm" or spec.data not in TEXT_DATA:
        return None
    net = get(model_key)
    topic = (topic or "").strip()
    if net is None or not topic:
        return None
    head = _tr_cap(topic)
    try:
        body = net.generate(head, max_new=max_chars + 40, temperature=0.7, top_k=12,
                            seed=_seed(model_key + head), stop=(". ", ".\n"), min_chars=60)
    except Exception:
        return None
    text = _trim_sentences(head + body, max_chars)
    return text if len(text) > len(head) + 10 else None


def code_draft(model_key: str, request: str, max_chars: int = 700, lang=None) -> Optional[str]:
    """nexus-code ağından istek yorumuyla başlayan kod taslağı ya da None.

    `lang` (nexus.langs paketi) verilirse istem, ağın eğitim verisindeki biçimdir:
    "<yorum> <istek> (<Dil adı>)" + satır sonu; ağ o dilin söz diziminde devam eder.
    """
    if model_key != "nexus-code":
        return None
    net = get(model_key)
    if net is None:
        return None
    req = re.sub(r"\s+", " ", request.strip())[:120]
    stop: tuple = ("\n\n\n",)
    if lang is not None and getattr(lang, "key", "python") != "python":
        c = getattr(lang, "comment", "") or "#"
        prompt = f"{c} {req} ({lang.name})\n"
        stop = ("\n\n\n", f"\n\n{c} ")          # sonraki örneğin başlığında dur
    else:
        prompt = "# " + req + "\ndef "
    tries = 3 if lang is not None else 1
    for i in range(tries):
        try:
            body = net.generate(prompt, max_new=max_chars, temperature=0.6, top_k=10,
                                seed=_seed(prompt) + i, stop=stop, min_chars=80)
        except Exception:
            return None
        for s in stop:
            if body.endswith(s):
                body = body[:-len(s)]
        code = (prompt + body).rstrip()
        if len(code) <= len(prompt) + 20:
            continue
        if lang is None or _draft_fits(code, prompt, lang):
            return code
    return None


def _draft_fits(code: str, prompt: str, lang) -> bool:
    """Taslak gösterilmeye değer mi: istenen dilde mi (dil tahmininin ilk 3'ünde) ve paketteki
    başka bir görevin ezberi değil mi? (700k adımlık ağ bilinmeyen işte bazen başka dile kayar
    ya da bildiği bir örneği aynen yazar; ikisi de "o dilde taslak" diye gösterilmemeli.)"""
    try:
        from .. import codegen
        guesses = codegen.guess_language(code)
    except Exception:
        return True
    if guesses and lang.key not in [k for k, _ in guesses[:3]]:
        return False
    head = code[len(prompt) - (4 if prompt.endswith("def ") else 0):].strip()[:60]
    if len(head) >= 30:
        for snip in (getattr(lang, "snippets", None) or {}).values():
            if snip and snip.strip()[:60] == head:
                return False
    return True


def continue_text(model_key: str, prompt: str, max_chars: int = 400) -> Optional[str]:
    """`/sinir yaz <metin>`: metnin devamı (yalnızca dil modelleri)."""
    spec = NETS.get(model_key)
    if spec is None or spec.kind != "lm" or spec.data in IMAGE_DATA:
        return None
    net = get(model_key)
    if net is None or not prompt.strip():
        return None
    try:
        return prompt + net.generate(prompt, max_new=max_chars, temperature=0.8, top_k=20,
                                     seed=_seed(model_key + prompt))
    except Exception:
        return None


def normalize(model_key: str, words: Sequence[str], threshold: float = 0.6) -> Dict[str, str]:
    """Sınıflandırıcı ağla anlaşılmayan kelimeleri sözlük kelimesine eşler: {kelime: etiket}."""
    spec = NETS.get(model_key)
    if spec is None or spec.kind != "cls":
        return {}
    net = get(model_key)
    words = [w for w in dict.fromkeys(words) if w and len(w) <= spec.ctx]
    if net is None or not words:
        return {}
    try:
        probs = net.cls_probs([_cls_input(model_key, w) for w in words])
    except Exception:
        return {}
    out: Dict[str, str] = {}
    for w, row in zip(words, probs):
        i = int(row.argmax())
        lbl = net.labels[i] if i < len(net.labels) else NONE_LABEL
        if lbl != NONE_LABEL and float(row[i]) >= threshold and lbl != w:
            out[w] = lbl
    return out


_WORD_RX = re.compile(r"[^\W\d_]+", re.UNICODE)


def apply_mapping(text: str, mapping: Dict[str, str]) -> str:
    """Metindeki kelimeleri eşlemeye göre değiştirir; karşılaştırma ASCII-katlanmış yapılır
    (ayrıştırıcılar anlaşılmayan kelimeyi "kirmzi" gibi katlanmış verebilir)."""
    if not mapping:
        return text
    from ..textutil import fold_word
    folded = {fold_word(k): v for k, v in mapping.items()}
    return _WORD_RX.sub(lambda m: folded.get(fold_word(m.group(0)), m.group(0)), text)


def mapping_note(mapping: Dict[str, str]) -> str:
    return "_Sinir ağı düzeltmesi: " + ", ".join(f"{a} → **{b}**" for a, b in mapping.items()) + "_"


def all_keys() -> List[str]:
    return list(NETS)
