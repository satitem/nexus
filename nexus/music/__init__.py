"""nexus/music — nexus-musix: metinden Türkçe şarkı (makam + usul + güfte).

Dış model, hazır ses bankası ya da dış API yoktur:
  * besteci: nexus-musix sinir ağı (eğitilmişse; ~10,8 M parametre, SymbTr makam müziği derlemi)
    ya da kural tabanlı besteci (compose.py; makam dizisi, seyir, güçlü/karar, usul vuruşları)
  * ses: kendi sentezleyicisi (synth.py; ney, ud, kanun, keman, def) — 53 komalı perdeler
  * çıktı: WAV, ffmpeg varsa MP3, MIDI (perde bükmeli), güfte (.lrc + .txt), nota metni

İnsan sesiyle şarkı söyleme yoktur: melodiyi çalgı çalar, güfte zamanlı metin olarak verilir.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from ..artifacts import Artifact, Reply
from ..textutil import fold
from . import lyrics as LY
from .compose import compose as compose_score, fit_lyrics
from .score import Score, encode, header, parse, syl_text
from .synth import INSTRUMENTS, SR, note_times, render, write_wav
from .theory import (DEFAULT_MAKAMS, DEFAULT_USULS, MAKAMS, USULS, find_makam, find_usul,
                     makam_by_key, makam_for_mood, usul_by_key)

MAX_SECONDS = 180
DEFAULT_SECONDS = 55
BASE_TEMPO = {"nimsofyan": 100, "sofyan": 80, "semai": 100, "yuruksemai": 120, "turkaksagi": 100,
              "aksak": 96, "agiraksak": 72, "devrihindi": 92, "curcuna": 108, "duyek": 88,
              "musemmen": 100, "aksaksemai": 104}


# konu belirtilmezse güfte konusu makamın havasından seçilir
MAKAM_THEME = {"huzzam": "hasret", "saba": "hasret", "hicaz": "hasret", "segah": "hasret",
               "kurdilihicazkar": "hasret", "ussak": "ask", "nihavent": "ask", "buselik": "ask",
               "rast": "nese", "mahur": "nese", "karcigar": "nese", "huseyni": "deniz", "hicazkar": "deniz"}


@dataclass
class SongSpec:
    makam: str
    usul: str
    tempo: int
    seconds: float
    instrument: str = "ney"
    percussion: bool = True
    accompany: bool = True
    lyric_lines: List[str] = field(default_factory=list)
    user_lyrics: bool = False
    theme: str = ""
    seed: int = 0
    notes: List[str] = field(default_factory=list)


@dataclass
class SongResult:
    spec: SongSpec
    score: Score
    files: Dict[str, Path]
    seconds: float
    elapsed: float
    neural: bool
    title: str
    notes: List[str]


# ---------------------------------------------------------------------- istem
_QUOTE_RX = re.compile(r"[\"“”«»]([^\"“”«»]{3,})[\"“”«»]|'([^']{6,})'")
_LYRIC_RX = re.compile(r"(?i)\b(?:s[öo]zleri|s[öo]zler|s[öo]z[üu]|g[üu]fte(?:si)?|lyrics)\s*[:=]\s*")


def _seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16)


def extract_lyrics(text: str) -> Tuple[str, str]:
    """(istemin geri kalanı, güfte) — tırnak içi ya da "sözleri: ..." sonrası."""
    m = _LYRIC_RX.search(text)
    if m:
        return text[:m.start()], text[m.end():].strip().strip("\"“”'")
    q = _QUOTE_RX.search(text)
    if q:
        body = q.group(1) or q.group(2) or ""
        return text[:q.start()] + " " + text[q.end():], body.strip()
    return text, ""


def parse_prompt(text: str, seconds: Optional[float] = None, seed: Optional[int] = None) -> SongSpec:
    rest, lyr = extract_lyrics(text or "")
    f = fold(rest)
    notes: List[str] = []
    mk = find_makam(rest) or makam_for_mood(rest)
    sd = _seed(text or "") if seed is None else int(seed)
    if not mk:
        mk = DEFAULT_MAKAMS[sd % len(DEFAULT_MAKAMS)]
    us = find_usul(rest)
    if not us:
        us = "duyek" if re.search(r"\b(?:oyun|dans|neseli|halay|kocek)", f) else DEFAULT_USULS[(sd >> 4) % len(DEFAULT_USULS)]
    tempo = BASE_TEMPO.get(us, 90)
    m = re.search(r"\b(\d{2,3})\s*(?:bpm|vurus)\b|\btempo\s*[:=]?\s*(\d{2,3})\b", f)
    if m:
        tempo = int(m.group(1) or m.group(2))
    elif re.search(r"\b(?:hizli|cosku|oynak|canli)", f):
        tempo = int(tempo * 1.25)
    elif re.search(r"\b(?:yavas|agir(?! ?aksak)|sakin|huzunlu)", f):
        tempo = int(tempo * 0.82)
    tempo = max(40, min(200, tempo))
    secs = seconds
    m = re.search(r"\b(\d{1,3})\s*(?:sn|saniye|sa?n)\b", f)
    if secs is None and m:
        secs = float(m.group(1))
    m = re.search(r"\b(\d{1,2})\s*(?:dk|dakika)\b", f)
    if secs is None and m:
        secs = float(m.group(1)) * 60
    if secs is None:
        secs = DEFAULT_SECONDS
    if secs > MAX_SECONDS:
        notes.append("Süre en çok %d sn olabilir." % MAX_SECONDS)
    secs = max(15.0, min(float(MAX_SECONDS), float(secs)))
    inst = "ney"
    for name in INSTRUMENTS:
        if re.search(r"\b" + name + r"\w*", f):
            inst = name
            break
    perc = not re.search(r"\b(?:davulsuz|vurmalisiz|ritimsiz|defsiz|sadece melodi)\b", f)
    acc = not re.search(r"\b(?:eslikciz|eslik(?:siz| yok)|tek calgi|yalniz)\b", f)
    lines = LY.split_lines(lyr)
    theme = LY.theme_for(rest) or MAKAM_THEME.get(mk, "")
    return SongSpec(mk, us, tempo, secs, inst, perc, acc, lines, bool(lines), theme, sd, notes)


def _bars_per_line(spec: SongSpec, n_lines: int) -> int:
    usul = USULS[spec.usul]
    bar_s = float(usul.bar) * 4 * 60.0 / spec.tempo
    verses = max(3, (max(n_lines, 6) + 1) // 2)
    best, err = 2, 1e9
    for bpl in (1, 2, 3, 4):
        total = (verses + 1) * 2 * bpl * bar_s + 2 * bar_s     # kıtalar + nakarat tekrarı + saz
        e = abs(total - spec.seconds)
        if e < err:
            best, err = bpl, e
    return best


# ---------------------------------------------------------------------- sinir ağı
def _neural_score(spec: SongSpec) -> Optional[Score]:
    """nexus-musix ağı yüklüyse ağın bestesi; yoksa / başarısızsa None."""
    try:
        from .. import neural as NN
        net = NN.get("nexus-musix")
    except Exception:
        return None
    if net is None:
        return None
    prompt = header(spec.makam, spec.usul, "sarki", spec.tempo) + "\n"
    text = prompt
    try:
        for i in range(12):
            more = net.generate(text[-(net.ctx // 2):] if i else text, max_new=600, temperature=0.85,
                                top_k=10, seed=spec.seed + i, stop=("♪",))
            text += more
            sc = parse(text)
            if "♪" in more or sc.seconds() >= spec.seconds:
                break
    except Exception:
        return None
    sc = parse(text)
    sc.makam, sc.usul, sc.form, sc.tempo = spec.makam, spec.usul, "sarki", spec.tempo
    # süreyi aşan kuyruğu kes
    q = 60.0 / spec.tempo
    t = 0.0
    keep = []
    for n in sc.notes:
        t += float(n.dur) * 4 * q
        keep.append(n)
        if t >= spec.seconds:
            break
    sc.notes = keep
    sounding = [n for n in sc.notes if not n.rest]
    if len(sounding) < 12 or sc.seconds() < 8:
        return None
    if spec.user_lyrics:                               # kullanıcının güftesini ağın melodisine yerleştir
        for n in sc.notes:
            n.syl = ""
        fit_lyrics(sc.notes, [s for ln in spec.lyric_lines for s in LY.syllables(ln)])
    return sc


# ---------------------------------------------------------------------- üretim
def ffmpeg_path() -> Optional[str]:
    try:
        from ..video.encode import ffmpeg_path as fp
        return fp()
    except Exception:
        return shutil.which("ffmpeg")


def _lrc(score: Score, title: str) -> str:
    times = note_times(score.notes, score.tempo)
    out = ["[ti:%s]" % title, "[by:nexus-musix]"]
    cur, t_line = "", None
    for n, (t0, _) in zip(score.notes, times):
        if (n.label or n.rest) and cur.strip():
            out.append("[%02d:%05.2f]%s" % (int(t_line // 60), t_line % 60, cur.strip()))
            cur, t_line = "", None
        if n.syl and not n.rest:
            if t_line is None:
                t_line = t0
            cur += syl_text(n.syl)
    if cur.strip() and t_line is not None:
        out.append("[%02d:%05.2f]%s" % (int(t_line // 60), t_line % 60, cur.strip()))
    return "\n".join(out) + "\n"


def _sections_text(score: Score) -> List[str]:
    """Bölüm başlıklı güfte satırları ("[ZEMİN]", dizeler, boş satır ...); güftesiz bölümler atlanır."""
    blocks: List[Tuple[str, List[str]]] = []
    cur = ""
    for n in score.notes:
        if n.label or not blocks:
            if cur.strip() and blocks:
                blocks[-1][1].append(cur.strip())
            cur = ""
            blocks.append((n.label or "", []))
        if n.rest and cur.strip():
            blocks[-1][1].append(cur.strip())
            cur = ""
        if n.syl and not n.rest:
            cur += syl_text(n.syl)
    if cur.strip() and blocks:
        blocks[-1][1].append(cur.strip())
    out: List[str] = []
    for label, lines in blocks:
        if not lines:
            continue
        if out:
            out.append("")
        if label:
            out.append("[%s]" % label)
        out += lines
    return out


def generate(text: str, *, seconds: Optional[float] = None, seed: Optional[int] = None,
             out_stem: Optional[Path] = None, formats: Tuple[str, ...] = ("wav", "mp3", "mid", "lrc", "txt"),
             use_net: bool = True, progress: Optional[Callable[[int, int], None]] = None) -> SongResult:
    t0 = time.perf_counter()
    spec = parse_prompt(text, seconds, seed)
    makam, usul = MAKAMS[spec.makam], USULS[spec.usul]
    notes = list(spec.notes)
    score = _neural_score(spec) if use_net else None
    neural = score is not None
    if score is None:
        lines = spec.lyric_lines or LY.bank_lines(spec.theme, 6, spec.seed)
        score = compose_score(spec.makam, spec.usul, tempo=spec.tempo, seed=spec.seed, lyric_lines=lines,
                        bars_per_line=_bars_per_line(spec, len(lines)))
    lyr = score.lyrics_lines()
    title = (lyr[0] if lyr else "%s Şarkı" % makam.name)[:60]
    if out_stem is None:
        from ..paths import unique_stem
        out_stem = unique_stem("muzik", "%s-%s" % (makam.key, title), (".wav", ".mp3", ".mid", ".lrc", ".txt"))
    out_stem = Path(out_stem)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    files: Dict[str, Path] = {}
    fmts = set(formats)
    if fmts & {"wav", "mp3"}:
        pcm = render(score, instrument=spec.instrument, usul=usul if spec.percussion else None,
                     accompany=spec.accompany, progress=progress)
        wav = Path(str(out_stem) + ".wav")
        write_wav(str(wav), pcm, SR)
        files["wav"] = wav
        if "mp3" in fmts:
            ff = ffmpeg_path()
            if ff:
                mp3 = Path(str(out_stem) + ".mp3")
                try:
                    r = subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(wav), "-codec:a", "libmp3lame",
                                        "-q:a", "3", str(mp3)], capture_output=True, timeout=120)
                    if r.returncode == 0 and mp3.is_file():
                        files["mp3"] = mp3
                    else:
                        notes.append("MP3 dönüştürülemedi; WAV üretildi.")
                except (OSError, subprocess.SubprocessError):
                    notes.append("MP3 dönüştürülemedi; WAV üretildi.")
            else:
                notes.append("MP3 için ffmpeg gerekli; WAV üretildi.")
        if "wav" not in fmts and "mp3" in files:
            wav.unlink()
            del files["wav"]
    if "mid" in fmts:
        from .midi import write_midi
        mid = Path(str(out_stem) + ".mid")
        write_midi(str(mid), score, instrument=spec.instrument, usul=usul if spec.percussion else None,
                   accompany=spec.accompany, title=title)
        files["mid"] = mid
    if "lrc" in fmts and lyr:
        p = Path(str(out_stem) + ".lrc")
        p.write_text(_lrc(score, title), encoding="utf-8")
        files["lrc"] = p
    if "txt" in fmts:
        p = Path(str(out_stem) + ".txt")
        head_ = ["%s" % title, "Makam: %s · Usul: %s (%d/%d) · Tempo: %d · Çalgı: %s"
                 % (makam.name, usul.name, usul.num, usul.den, score.tempo, spec.instrument),
                 "Besteci: %s" % ("nexus-musix sinir ağı" if neural else "nexus-musix kural tabanlı besteci"), ""]
        p.write_text("\n".join(head_ + _sections_text(score)) + "\n\n--- nota (53 koma) ---\n" + encode(score),
                     encoding="utf-8")
        files["txt"] = p
    return SongResult(spec, score, files, score.seconds(), time.perf_counter() - t0, neural, title, notes)


# ---------------------------------------------------------------------- sohbet becerisi
_NOUN = re.compile(r"\b(?:sarki\w*|beste\w*|melodi\w*|muzik\w*|turku\w*|ezgi\w*|nexus musix|musix|"
                   r"makaminda|makamindan|song|melody|music)\b")
_VERB = re.compile(r"\b(?:yap\w*|uret\w*|bestele\w*|olustur\w*|cal|calar misin|calsana|calabilir\w*|soyle\w*|"
                   r"hazirla\w*|yaz|yazar misin|yazsana|istiyorum|isterim|compose|make|create|generate|play)\b")
_BLOCK = re.compile(r"\b(?:nasil|nedir|ne demek|nelerdir|kimdir|kim|kimin|hangi\w*|oner\w*|tavsiye\w*|indir\w*|"
                    r"dinle\w*|spotify|youtube|akor\w*|liste\w*|tarih\w*|anlami\w*|kac|ogren\w*|kod\w*|"
                    r"python|javascript|program\w*|uygulama\w*|video\w*|3d|3b)\b")


def wants_music(text: str) -> bool:
    if not text or not text.strip() or text.strip().startswith("/"):
        return False
    rest, lyr = extract_lyrics(text)
    f = fold(rest)
    if not _NOUN.search(f) or _BLOCK.search(f):
        return False
    return bool(_VERB.search(f))


def capabilities() -> str:
    mk = ", ".join(m.name for m in MAKAMS.values())
    us = ", ".join("%s (%d/%d)" % (u.name, u.num, u.den) for u in USULS.values())
    return "\n".join([
        "**nexus-musix** — makam ve usulle Türkçe şarkı besteler; dosya olarak verir.",
        "",
        "- **Makamlar:** " + mk,
        "- **Usuller:** " + us,
        "- **Çalgılar:** ney, ud, kanun, keman (+ def vuruşları); ud bir oktav pestten eşlik eder",
        "- **Biçim:** SAZ · ZEMİN · NAKARAT · MEYAN · NAKARAT · SAZ; 53 komalı perdeler",
        "- **Güfte:** `sözleri: ...` ya da tırnak içinde ver; yoksa nexus kendi kısa dizelerini kullanır",
        "- **Dosyalar:** WAV, MP3 (ffmpeg varsa), MIDI (perde bükmeli), güfte (.lrc), nota metni (.txt)",
        "- **Sinir ağı:** nexus-musix (~10,8 M parametre) eğitilmişse melodiyi o besteler; yoksa kurallar",
        "",
        "_İnsan sesiyle söyleme yoktur: melodiyi çalgı çalar, güfte zamanlı metin olarak verilir._",
        "",
        "**Örnekler:** \"hicaz makamında hüzünlü bir şarkı\" · \"uşşak aksak şarkı yap, ud ile\" · "
        "\"rast sofyan neşeli şarkı, sözleri: Sabah oldu uyan gönül / Bahar geldi dallar çiçek\"",
    ])


def _fmt_files(files: Dict[str, Path]) -> List[str]:
    names = {"mp3": "MP3", "wav": "WAV", "mid": "MIDI", "lrc": "Güfte (.lrc)", "txt": "Güfte + nota"}
    return ["- %s: `%s`" % (names[k], files[k]) for k in ("mp3", "wav", "mid", "lrc", "txt") if k in files]


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Şarkı isteğini yanıtlar; istek müzik değilse None döner."""
    if not isinstance(text, str) or not text.strip():
        return None
    state = state if isinstance(state, dict) else {}
    forced = bool(state.get("music.force"))
    if not forced and not wants_music(text):
        return None
    if state.get("artifacts.disabled"):
        return Reply("Bu modda dosya üretilmiyor; şarkı için **nexus-musix** modelini kullan.", source="music")
    try:
        res = generate(text, progress=state.get("music.progress"))
    except Exception as exc:  # üretim hatası sohbeti çökertmesin
        return Reply("Şarkı üretilemedi: %s" % exc, source="music")
    spec, sc = res.spec, res.score
    makam, usul = MAKAMS[spec.makam], USULS[spec.usul]
    lines = ["**nexus-musix · %s**" % res.title, "",
             "`%s makamı · %s usulü (%d/%d) · tempo %d · %s%s · %.0f sn · üretim %.1f sn`"
             % (makam.name, usul.name, usul.num, usul.den, sc.tempo, spec.instrument,
                (" + " + ("kanun" if spec.instrument == "ud" else "ud")) if spec.accompany else "",
                res.seconds, res.elapsed), ""]
    block: List[str] = []
    for x in _sections_text(sc) + [""]:
        if not x:                                      # bölüm sonu: satırları tek paragrafta alt alta yaz
            if block:
                lines.append("  \n".join(block))
                lines.append("")
            block = []
        elif x.startswith("["):
            block.append("**%s**" % x.strip("[]"))
        else:
            block.append(x)
    lines.append("**Dosyalar**")
    lines += _fmt_files(res.files)
    for n in res.notes:
        lines.append("_%s_" % n)
    if res.neural:
        from .. import neural as NN
        lines += ["", "_%s_" % NN.footer("nexus-musix")]
        if not spec.user_lyrics:
            lines.append("_Güfte de ağın kendi üretimi; anlamsız heceler içerebilir._")
    else:
        src = "senin güften" if spec.user_lyrics else "nexus'un kendi kısa dizeleri"
        lines += ["", "_Kural tabanlı besteci (makam dizisi, seyir, usul); güfte: %s. "
                  "nexus-musix sinir ağı eğitilince melodiyi o besteler._" % src]
    lines += ["_İnsan sesiyle söyleme yok: melodiyi %s çalar._" % spec.instrument, "Açmak için: `/ac`"]
    main = res.files.get("mp3") or res.files.get("wav")
    art = Artifact(kind="audio", title=res.title, path=str(main) if main else None,
                   files={k: str(v) for k, v in res.files.items()},
                   data={"makam": spec.makam, "usul": spec.usul, "tempo": sc.tempo, "seconds": res.seconds,
                         "neural": res.neural})
    if main:
        state["music.last"] = str(main)
    return Reply("\n".join(lines), artifacts=[art], source="music")
