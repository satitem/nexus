#!/usr/bin/env python3
"""tools/kod_veri.py — nexus-code 2 eğitim verisi: gerçek kod + BPE kelime parçaları.

nexus-code'un kendisi kod yazabilsin diye ağ, hazır örnekleri değil gerçek programları görür:
  * Rosetta Code (christopher/rosetta-code, GFDL 1.3): aynı görev yüzlerce dilde; başlık = görev adı
  * CodeSearchNet (code-search-net/code_search_net: python java javascript go php ruby):
    açıklama satırı + fonksiyon
  * github-code-clean (codeparrot/github-code-clean): 30 dilde dosyalar; YALNIZCA serbest lisanslılar
    (MIT, Apache-2.0, BSD, ISC, CC0, Unlicense), küçültülmüş/üretilmiş dosyalar atılır
  * nexus dil paketlerinin örnekleri (Türkçe başlıklarla; az tekrarla)
Hepsi Hugging Face'ten girişsiz iner (`--indir`). Her belge, nexus'un istem biçimindedir:
    "<yorum> <başlık> (<Dil>)\\n<kod>" + belge sonu (EOS)

Sonra bayt düzeyinde BPE öğrenilir (`tokenizers` varsa yalnızca birleştirme sırası için; yoksa saf
Python) ve tüm veri nexus/neural/bpe.py'deki AYNI kodlayıcıyla kodlanır (eğitim = çıkarım).

Çıktı (--cikti): kod2.u16 (uint16 kimlikler), kod2-sinama.u16 (ayrı tutulan belgeler),
kod2-bpe.json (birleştirmeler), kod2-ozet.json (kaynak/dil başına boyutlar).

Örnek (Colab):
    python tools/kod_veri.py --indir --hf /content/hf --cikti /content/sinir-veri
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nexus.neural.bpe import (BPE, EOS, FIRST_MERGE, count_pieces, merges_from_tokenizers,  # noqa: E402
                              piece_to_chars, pretokenize, train_merges)

HF = "https://huggingface.co/datasets"
ROSETTA = ("christopher/rosetta-code", "data/train-00000-of-00001-8b4da49264116bbf.parquet")
CSN_LANGS = ("python", "java", "javascript", "go", "php", "ruby")
GCC_REPO = "codeparrot/github-code-clean"
PERMISSIVE = frozenset(("mit", "apache-2.0", "bsd-3-clause", "bsd-2-clause", "isc", "cc0-1.0", "unlicense"))
SEP = "\x1e"                      # belge ayırıcı (metin dosyasında)

# Kaynak ve dil başına üst sınırlar (milyon karakter) — Python/Java/PHP veriyi boğmasın
CSN_CAP_MB = {"python": 300, "java": 200, "javascript": 120, "go": 150, "php": 90, "ruby": 40}
GCC_CAP_MB = 70
GCC_TOTAL_MB = 900

ALIASES = {
    "c#": "csharp", "csharp": "csharp", "f#": "fsharp", "fsharp": "fsharp", "visualbasicnet": "vbnet",
    "visualbasic": "vbnet", "vbnet": "vbnet", "unixshell": "bash", "shell": "bash", "bash": "bash",
    "batchfile": "batch", "x8664assembly": "assembly", "x86assembly": "assembly", "assembly": "assembly",
    "freepascal": "pascal", "pascal": "pascal", "objectivec": "objectivec", "vvlang": "vlang", "v": "vlang",
    "mathematica": "wolfram", "wolframlanguage": "wolfram", "octave": "octave", "q": "qkdb", "make": "makefile",
    "makefile": "makefile", "vimscript": "vimscript", "brainf": "brainfuck", "brainfuck": "brainfuck",
    "plpgsql": "plpgsql", "plsql": "plsql", "transactsql": "tsql", "tsql": "tsql",
    "microsoftsmallbasic": "smallbasic", "smallbasic": "smallbasic", "aarch64assembly": "armasm",
    "armassembly": "armasm", "riscvassembly": "riscv", "mipsassembly": "mips", "actionscript": "actionscript",
    "visualfoxpro": "foxpro", "gamemakerlanguage": "gml", "io": "iolang", "j": "jlang", "d": "dlang",
    "standardml": "sml", "quickbasic": "qbasic", "go": "go", "fortran": "fortran", "cmake": "cmake",
}


def norm(name: str) -> str:
    return re.sub(r"[^a-z0-9+#]", "", (name or "").lower())


def lang_table() -> Dict[str, object]:
    from nexus import langs
    table: Dict[str, object] = {}
    packs = {p.key: p for p in langs.all_packs()}
    for p in packs.values():
        table[norm(p.key)] = p
        table[norm(p.name)] = p
        table[norm(p.name.split("(")[0])] = p
    for k, v in ALIASES.items():
        if v in packs:
            table[k] = packs[v]
    return table


def header(pack, title: str) -> str:
    c = (pack.comment or "#").strip()
    title = re.sub(r"\s+", " ", title).strip()
    return f"{c} {title} ({pack.name})\n"


def _clean_code(code: str) -> str:
    code = (code or "").replace("\r\n", "\n").replace("\r", "\n").replace(SEP, "")
    lines = [ln.rstrip() for ln in code.split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    while lines and not lines[0]:
        lines.pop(0)
    return "\n".join(lines)


def _is_val(key: str, every: int = 200) -> bool:
    return int(hashlib.md5(key.encode("utf-8")).hexdigest()[:8], 16) % every == 0


# ------------------------------------------------------------------ belgeler
def rosetta_docs(rows: Iterable[dict], table: Dict[str, object]) -> Iterator[Tuple[str, str, bool]]:
    """(dil, belge, sınama mı) — her çözüm iki başlıkla: tam ad ve son bölüm (ör. "Bubble sort")."""
    for r in rows:
        pack = table.get(norm(r.get("language_name", "")))
        code = _clean_code(r.get("code", ""))
        name = (r.get("task_name") or "").strip()
        if pack is None or not name or len(code) < 10 or len(code) > 20_000:
            continue
        val = _is_val("rosetta:" + name, 60)          # görevin tamamı (tüm dilleri) sınamaya ayrılır
        full = name.replace("/", ": ")
        short = name.split("/")[-1].strip()
        yield pack.key, header(pack, full) + code, val
        if not val:
            yield pack.key, header(pack, short if len(short) >= 6 and short != full else full) + code, False


def _first_sentence(doc: str) -> str:
    doc = (doc or "").strip().split("\n\n")[0]
    doc = re.sub(r"\s+", " ", doc)
    doc = re.split(r"(?<=[.!?])\s", doc)[0]
    doc = re.sub(r"[@{][^ ]*", "", doc).strip(" .:-")
    return doc[:160]


def csn_docs(rows: Iterable[dict], table: Dict[str, object]) -> Iterator[Tuple[str, str, bool]]:
    for r in rows:
        pack = table.get(norm(r.get("language", "")))
        desc = _first_sentence(r.get("func_documentation_string", ""))
        code = _clean_code(r.get("whole_func_string") or r.get("func_code_string") or "")
        if pack is None or len(desc) < 8 or len(code) < 30 or len(code) > 12_000:
            continue
        yield pack.key, header(pack, desc[:1].upper() + desc[1:]) + code, _is_val("csn:" + code[:200])


_GENERATED = re.compile(r"auto-?generated|do not edit|generated by|@generated", re.I)


def gcc_docs(rows: Iterable[dict], table: Dict[str, object]) -> Iterator[Tuple[str, str, bool]]:
    for r in rows:
        if (r.get("license") or "").lower() not in PERMISSIVE:
            continue
        pack = table.get(norm(r.get("language", "")))
        code = r.get("code") or ""
        if pack is None or not (300 <= len(code) <= 30_000):
            continue
        lines = code.split("\n")
        if max(len(ln) for ln in lines) > 400 or len(code) / max(1, len(lines)) > 100:
            continue                                   # küçültülmüş / veri dosyası
        if _GENERATED.search(code[:600]):
            continue
        path = (r.get("path") or "").split("/")[-1]
        yield pack.key, header(pack, f"file: {path}") + _clean_code(code), _is_val("gcc:" + code[:200])


def pack_docs() -> Iterator[Tuple[str, str, bool]]:
    """nexus dil paketleri: Türkçe başlık ×3, görevlerde İngilizce Rosetta adı ×1."""
    from nexus import langs
    from nexus.langs._schema import TASKS
    from nexus.neural.kod import TASK_EN
    titles = {t.key: t.title for t in TASKS}
    for pack in langs.all_packs():
        for key, code in sorted(pack.snippets.items()):
            code = _clean_code(code)
            if not code:
                continue
            for _ in range(3):
                yield pack.key, header(pack, titles.get(key, key)) + code, False
            if key in TASK_EN:
                yield pack.key, header(pack, TASK_EN[key]) + code, False
        for attr in ("syntax", "extras"):
            d = getattr(pack, attr, None)
            if isinstance(d, dict):
                for key, val in sorted(d.items()):
                    code = val if isinstance(val, str) else (val[-1] if isinstance(val, (tuple, list)) and val
                                                              and isinstance(val[-1], str) else "")
                    code = _clean_code(code)
                    if code:
                        yield pack.key, header(pack, key) + code, False


# ------------------------------------------------------------------ indirme / okuma
def download(url: str, dest: Path) -> Path:
    if dest.is_file() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "nexus-kod-veri"})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        got = 0
        while True:
            b = r.read(1 << 22)
            if not b:
                break
            f.write(b)
            got += len(b)
    os.replace(tmp, dest)
    print(f"  indi: {dest.name} {got / 1e6:.1f} MB ({time.time() - t0:.0f} sn)"
          + ("" if not total or total == got else f" UYARI beklenen {total}"), flush=True)
    return dest


def sources(hf: Path, gcc_parca: int) -> Dict[str, List[Path]]:
    return {
        "rosetta": [hf / "rosetta" / Path(ROSETTA[1]).name],
        "csn": [hf / "csn" / f"{lg}-train.parquet" for lg in CSN_LANGS],
        "gcc": [hf / "gcc" / f"train-{i:05d}-of-00880.parquet" for i in range(gcc_parca)],
    }


def fetch_all(hf: Path, gcc_parca: int) -> None:
    src = sources(hf, gcc_parca)
    download(f"{HF}/{ROSETTA[0]}/resolve/main/{ROSETTA[1]}", src["rosetta"][0])
    for lg, p in zip(CSN_LANGS, src["csn"]):
        download(f"{HF}/code-search-net/code_search_net/resolve/main/{lg}/train-00000-of-00001.parquet", p)
    for i, p in enumerate(src["gcc"]):
        download(f"{HF}/{GCC_REPO}/resolve/main/data/train-{i:05d}-of-00880.parquet", p)


def parquet_rows(path: Path, columns: List[str]) -> Iterator[dict]:
    import pyarrow.parquet as pq
    f = pq.ParquetFile(str(path))
    have = [c for c in columns if c in f.schema_arrow.names]
    for batch in f.iter_batches(batch_size=4096, columns=have):
        cols = {c: batch.column(c).to_pylist() for c in have}
        for i in range(batch.num_rows):
            yield {c: cols[c][i] for c in have}


# ------------------------------------------------------------------ toplama
def collect(hf: Optional[Path], out: Path, gcc_parca: int, limit_mb: float = 0,
            oran: float = 1.0, rosetta_tekrar: int = 1) -> Dict[str, object]:
    """Belgeleri <out>/kod2-metin.txt ve kod2-sinama-metin.txt dosyalarına yazar.

    `oran` CodeSearchNet ve github-code-clean üst sınırlarını küçültür; `rosetta_tekrar` Rosetta
    çözümlerini (doğru, tam programlar) eğitim dosyasına o kadar kez yazar — ince ayar verisi için.
    """
    table = lang_table()
    stats: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
    per_lang: Dict[Tuple[str, str], int] = defaultdict(int)
    gcc_total = 0
    limit = int(limit_mb * 1e6) if limit_mb else 0
    total = 0
    f_tr = open(out / "kod2-metin.txt", "w", encoding="utf-8", newline="\n")
    f_va = open(out / "kod2-sinama-metin.txt", "w", encoding="utf-8", newline="\n")

    def put(source: str, lang: str, doc: str, val: bool, cap_mb: float = 0) -> bool:
        nonlocal total, gcc_total
        if cap_mb and per_lang[(source, lang)] >= cap_mb * 1e6:
            return False
        (f_va if val else f_tr).write(doc + SEP)
        n = len(doc)
        per_lang[(source, lang)] += n
        stats[source][lang] += n
        total += n
        if source == "gcc":
            gcc_total += n
        return True

    t0 = time.time()
    for lang, doc, val in pack_docs():
        put("nexus", lang, doc, val)
    print(f"  nexus paketleri: {sum(stats['nexus'].values()) / 1e6:.1f} M karakter", flush=True)
    if hf is not None:
        src = sources(hf, gcc_parca)
        p = src["rosetta"][0]
        if p.is_file():
            rows = parquet_rows(p, ["task_name", "language_name", "code"])
            for lang, doc, val in rosetta_docs(rows, table):
                for _ in range(1 if val else max(1, rosetta_tekrar)):
                    put("rosetta", lang, doc, val)
            print(f"  rosetta: {sum(stats['rosetta'].values()) / 1e6:.1f} M karakter, "
                  f"{len(stats['rosetta'])} dil", flush=True)
        for lg, p in zip(CSN_LANGS, src["csn"]):
            if not p.is_file():
                continue
            for lang, doc, val in csn_docs(parquet_rows(p, ["language", "func_documentation_string",
                                                            "whole_func_string"]), table):
                if not put("csn", lang, doc, val, CSN_CAP_MB.get(lg, 50) * oran) and not val:
                    break
            print(f"  csn {lg}: {stats['csn'][lg] / 1e6:.1f} M karakter", flush=True)
        for p in src["gcc"]:
            if not p.is_file() or gcc_total >= GCC_TOTAL_MB * oran * 1e6:
                continue
            for lang, doc, val in gcc_docs(parquet_rows(p, ["code", "path", "language", "license"]), table):
                put("gcc", lang, doc, val, GCC_CAP_MB * oran)
                if gcc_total >= GCC_TOTAL_MB * oran * 1e6:
                    break
            print(f"  gcc {p.name}: toplam {gcc_total / 1e6:.1f} M karakter", flush=True)
            if limit and total >= limit:
                break
    f_tr.close()
    f_va.close()
    summary = {s: {"toplam_mb": round(sum(d.values()) / 1e6, 2), "dil": len(d),
                   "diller_mb": {k: round(v / 1e6, 2) for k, v in sorted(d.items(), key=lambda kv: -kv[1])}}
               for s, d in stats.items()}
    print(f"  toplam {total / 1e6:.1f} M karakter · {time.time() - t0:.0f} sn", flush=True)
    return summary


def iter_docs(path: Path, block: int = 8 << 20) -> Iterator[str]:
    rest = ""
    with open(path, encoding="utf-8") as f:
        while True:
            s = f.read(block)
            if not s:
                break
            parts = (rest + s).split(SEP)
            rest = parts.pop()
            for d in parts:
                if d:
                    yield d
    if rest:
        yield rest


# ------------------------------------------------------------------ BPE
def learn_merges(path: Path, vocab: int, sample_mb: float) -> List[Tuple[int, int]]:
    n_merges = vocab - FIRST_MERGE
    budget = int(sample_mb * 1e6)
    size = path.stat().st_size
    keep_every = max(1, int(size / max(budget, 1)))
    t0 = time.time()

    def sample() -> Iterator[str]:
        got = 0
        for i, d in enumerate(iter_docs(path)):
            if i % keep_every:
                continue
            got += len(d)
            yield d
            if got >= budget:
                return

    try:
        from tokenizers import Tokenizer, models, pre_tokenizers, trainers
    except Exception:
        Tokenizer = None
    if Tokenizer is not None:
        tok = Tokenizer(models.BPE())
        tok.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
        trainer = trainers.BpeTrainer(vocab_size=256 + n_merges, min_frequency=2, show_progress=False,
                                      initial_alphabet=[chr(0x100 + i) for i in range(256)], special_tokens=[])

        def mapped() -> Iterator[str]:
            for d in sample():
                yield " ".join(piece_to_chars(p) for p in pretokenize(d))

        tok.train_from_iterator(mapped(), trainer=trainer)
        merges = merges_from_tokenizers(json.loads(tok.to_str())["model"]["merges"])
        how = "tokenizers"
    else:
        counts = count_pieces(sample())
        top = dict(counts.most_common(200_000))
        merges = train_merges(top, n_merges)
        how = "saf Python"
    print(f"  BPE: {len(merges):,} birleştirme ({how}, {time.time() - t0:.0f} sn)", flush=True)
    return merges[:n_merges]


_W_BPE: Optional[BPE] = None


def _w_init(merges) -> None:
    global _W_BPE
    _W_BPE = BPE(merges)


def _w_encode(docs: List[str]) -> np.ndarray:
    out: List[int] = []
    for d in docs:
        out.extend(_W_BPE.encode(d))
        out.append(EOS)
    return np.asarray(out, dtype=np.uint16)


def _blocks(path: Path, chars: int = 2_000_000) -> Iterator[List[str]]:
    cur, n = [], 0
    for d in iter_docs(path):
        cur.append(d)
        n += len(d)
        if n >= chars:
            yield cur
            cur, n = [], 0
    if cur:
        yield cur


def encode_file(src: Path, dst: Path, merges, workers: int) -> int:
    t0 = time.time()
    n = 0
    with open(dst, "wb") as f:
        if workers > 1:
            import multiprocessing as mp
            with mp.get_context("fork" if hasattr(os, "fork") else "spawn").Pool(
                    workers, initializer=_w_init, initargs=(merges,)) as pool:
                for arr in pool.imap(_w_encode, _blocks(src), chunksize=1):
                    arr.tofile(f)
                    n += int(arr.shape[0])
        else:
            _w_init(merges)
            for blk in _blocks(src):
                arr = _w_encode(blk)
                arr.tofile(f)
                n += int(arr.shape[0])
    print(f"  kodlandı: {dst.name} {n:,} parça ({src.stat().st_size / max(n, 1):.2f} bayt/parça, "
          f"{time.time() - t0:.0f} sn)", flush=True)
    return n


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="nexus-code 2 eğitim verisi (gerçek kod + BPE)")
    ap.add_argument("--cikti", required=True, help="sinir-veri klasörü")
    ap.add_argument("--hf", default="", help="indirilen parquet dosyalarının klasörü")
    ap.add_argument("--indir", action="store_true", help="kaynakları Hugging Face'ten indir")
    ap.add_argument("--gcc-parca", type=int, default=4, help="github-code-clean parça sayısı (~357 MB)")
    ap.add_argument("--sozluk", type=int, default=16384, help="BPE sözlük boyu (en çok 65535)")
    ap.add_argument("--ornek-mb", type=float, default=300, help="BPE öğrenme örneği (milyon karakter)")
    ap.add_argument("--isci", type=int, default=0, help="kodlama işçisi (0 = çekirdek sayısı)")
    ap.add_argument("--sinir-mb", type=float, default=0, help="toplam veriyi kısalt (deneme)")
    ap.add_argument("--ince-ayar", action="store_true",
                    help="ince ayar verisi: Rosetta ×2 + paketler, CodeSearchNet/GitHub yalnızca %%5 "
                         "(eğitilmiş ağın kodlayıcısıyla; --bpe gerekli)")
    ap.add_argument("--bpe", default="", help="var olan kod2-bpe.json (BPE yeniden öğrenilmez)")
    ap.add_argument("--oran", type=float, default=0, help="CodeSearchNet/GitHub üst sınır çarpanı")
    ap.add_argument("--rosetta-tekrar", type=int, default=0, help="Rosetta çözümlerinin tekrar sayısı")
    a = ap.parse_args(argv)
    if a.ince_ayar and not a.bpe:
        raise SystemExit("--ince-ayar için --bpe (eğitilmiş ağın kod2-bpe.json dosyası) gerekli")
    oran = a.oran or (0.05 if a.ince_ayar else 1.0)
    tekrar = a.rosetta_tekrar or (2 if a.ince_ayar else 1)
    if a.sozluk > 65535:
        raise SystemExit("--sozluk en çok 65535 (uint16)")
    out = Path(a.cikti)
    out.mkdir(parents=True, exist_ok=True)
    hf = Path(a.hf) if a.hf else None
    if a.indir:
        if hf is None:
            raise SystemExit("--indir için --hf klasörü gerekli")
        print("indiriliyor…", flush=True)
        fetch_all(hf, a.gcc_parca)
    print("belgeler toplanıyor…", flush=True)
    summary = collect(hf, out, a.gcc_parca, a.sinir_mb, oran, tekrar)
    if a.bpe:
        merges = [tuple(m) for m in json.loads(Path(a.bpe).read_text(encoding="utf-8"))["merges"]]
        print(f"BPE: {a.bpe} ({len(merges):,} birleştirme)", flush=True)
    else:
        print("BPE öğreniliyor…", flush=True)
        merges = learn_merges(out / "kod2-metin.txt", a.sozluk, a.ornek_mb)
    (out / "kod2-bpe.json").write_text(json.dumps({"merges": merges, "vocab_size": FIRST_MERGE + len(merges)}),
                                       encoding="utf-8")
    workers = a.isci or (os.cpu_count() or 1)
    print(f"kodlanıyor ({workers} işçi)…", flush=True)
    n_tr = encode_file(out / "kod2-metin.txt", out / "kod2.u16", merges, workers)
    n_va = encode_file(out / "kod2-sinama-metin.txt", out / "kod2-sinama.u16", merges, workers)
    summary["parca"] = {"egitim": n_tr, "sinama": n_va, "sozluk": FIRST_MERGE + len(merges)}
    (out / "kod2-ozet.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary["parca"]), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
