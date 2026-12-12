"""tools/build_forms.py — 5.000.000 yeni Türkçe kelime biçimi için kök tablosu üretir.

    python tools/build_forms.py [--hedef 5000000]

Girdi: yerel_veri/vikipedi_kelimeler.tsv.gz (tools/build_wiki.py çıktısı: Vikipedi kelime sıklıkları).
Çıktı: nexus/data/forms/stems.tsv.gz (taban<TAB>tür<TAB>uyum<TAB>kalıp sınırı) + metadata.json.

Kökler gerçektir: isimler Vikipedi'de çoğul ve hâl ekli biçimleriyle görülmüş kelimelerdir; fiiller
Vikipedi'de mastarıyla (-mak/-mek) görülmüş köklerdir. Düzensiz/yumuşamalı tabanlar (kitab-ı,
gid-iyor, gel-ir) yalnız Vikipedi'de görülmüşse kullanılır. Bilinen 705.813 kelimede olmayan biçimler
sayılır ve tam --hedef kadarına ulaşınca durulur. Çıktı belirlenimcidir.
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nexus import biglex, textutil, wordbank  # noqa: E402
from nexus.turkform import BASE_PATTERNS, VOWELS, forms_of, harmony_of  # noqa: E402

TRX = re.compile(r"^[a-zçğıöşüâîû]{2,30}$")
NINF = re.compile(r"^(?:l[ae]r)?(?:[ıiuü]?m|[ıiuü]?n|[ıiuü]?m[ıiuü]z|[ıiuü]?n[ıiuü]z|s?[ıiuü])?"
                  r"(?:n?[ıiuü]n|y?[ae]|y?[ıiuü]|n?[dt][ae]n?|y?l[ae]|ki|n[ae])?$")
VSUF = re.compile(r"^(?:[dt][ıiuü]|m[ıiuü]ş|[ıiuü]?yor|y?[ae]c[ae]k|[ae]r|[ıiuü]r|s[ae]|m[ae]l[ıi]|"
                  r"m[ae]z|m[ae]k|m[ae]|y?[ıiuü]n[ıiuü]z|y?[ıiuü]p|[ae]n|y[ae]n)"
                  r"(?:[ıiuü]?m|s[ıiuü]n|[ıiuü]?z|l[ae]r|[dt][ıiuü])?$")
SOFT = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}


def load_counts(path: Path) -> Dict[str, int]:
    out: Dict[str, int] = {}
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for line in fh:
            w, _, n = line.rstrip("\n").partition("\t")
            if TRX.match(w):
                out[w] = int(n)
    return out


def known_words() -> Set[str]:
    have = {textutil.tr_lower(r["kelime"]) for r in wordbank.iter_records()}
    raw = gzip.decompress((ROOT / "nexus" / "data" / "vocab60k.tsv.gz").read_bytes()).decode("utf-8")
    have.update(textutil.tr_lower(line.split("\t")[0]) for line in raw.splitlines() if line)
    have.update(biglex.iter_words())
    return have


def harm_tuple(back: bool, rnd: bool) -> str:
    return ("1" if back else "0") + ("1" if rnd else "0")


def best(cands: List[str], counts: Dict[str, int], minimum: int = 3) -> Optional[str]:
    seen = [(counts.get(c, 0), c) for c in dict.fromkeys(cands)]
    seen = [x for x in seen if x[0] >= minimum]
    return max(seen)[1] if seen else None


STOP = set("""
bir ile için gibi kadar her çok daha ve ama veya ya de da ki mi mı mu mü ne bu şu o ben sen biz siz
onlar onun bunun şunun bunu şunu onu kendi kendisi hem ise iken diye göre karşı rağmen beri dolayı
önce sonra üzere değil var yok evet hayır ancak fakat çünkü eğer belki hep hiç bazı birçok birkaç
hangi hangisi kim kimi nasıl neden niçin nere nerede şey şeyi tüm bütün diğer öbür aynı başka the of
and in to on at by for with from as is was are an la le el di du des der die das und von zu den en daki deki taki teki ndaki ndeki nın nin nun nün dan den tan ten
""".split())


def bad_shape(w: str) -> bool:
    """Türkçede yalın hâlde olamayacak sonlar: ikiz ünsüz (kett), -b/-c (kitab), ünsüz+d (kurd)."""
    if len(w) >= 2 and w[-1] == w[-2] and w[-1] not in VOWELS:
        return True
    if w[-1] in "bc":
        return True
    if w[-1] == "d" and len(w) >= 2 and w[-2] not in VOWELS:
        return True
    return False


def has_vowel(w: str) -> bool:
    return any(ch in VOWELS for ch in w)


def ok_letters(w: str) -> bool:
    return not any(ch in "qwx" for ch in w)


def A(back: bool) -> str:
    return "a" if back else "e"


def I(back: bool, rnd: bool) -> str:
    return ("u" if rnd else "ı") if back else ("ü" if rnd else "i")


def D(w: str) -> str:
    return "t" if w[-1] in "fstkçşhp" else "d"


AOR_IR = set("al bil bul dur gel gör kal ol öl san var ver vur".split())   # tek heceli -Ir alanlar


def verb_bases(counts: Dict[str, int]) -> List[Tuple[int, str, List[Tuple[str, str, str]]]]:
    """[(sıklık, kök, [(taban, tür, uyum), ...])] — mastarı ve en az iki çekimi görülmüş fiiller."""
    out = []
    infs = {w: n for w, n in counts.items() if len(w) >= 5 and (w.endswith("mak") or w.endswith("mek"))}
    stems = {w[:-3] for w in infs}

    def c(x: str) -> int:
        return counts.get(x, 0)

    for inf, n in infs.items():
        stem = inf[:-3]
        if n < 3 or not ok_letters(stem) or not has_vowel(stem) or stem in STOP:
            continue
        back, rnd = harmony_of(stem)
        if inf.endswith("mak") != back:
            continue
        if stem[-2:] in ("ma", "me"):
            continue                                   # olumsuz kök (gelme, dokunulma): -mamak hep olumsuzdur
        if stem.endswith(("abil", "ebil")):
            continue                                   # yeterlilik (gelebil): taban "vb" olarak eklenir
        if stem.endswith(("ama", "eme")) and (stem[:-3] in stems or stem[:-4] in stems):
            continue                                   # olumsuz yeterlilik (sağlayama)
        if len(stem) == 2 and n < 100:
            continue
        last = stem[-1]
        heads = [stem] + ([stem[:-1] + SOFT[last]] if last in "tç" else [])
        y = "y" if last in VOWELS else ""
        a, i = A(back), I(back, rnd)
        vbase = max(heads, key=lambda h: (c(h + y + a + "n") + c(h + y + i + "p") + c(h + y + a + "r" + a + "k"), h == stem))
        evidence = [stem + D(stem) + i, stem + "m" + i + "ş", vbase + y + a + "n", vbase + y + i + "p",
                    stem + "m" + a + "s" + i, stem + D(stem) + i + "ğ" + i, vbase + y + a + "r" + a + "k",
                    stem + "m" + a + "y" + a, stem + "m" + a + "k" + D("k") + a]
        if sum(1 for e in evidence if c(e) >= 3) < (5 if len(stem) == 2 else 3):
            continue
        h = harm_tuple(back, rnd)
        bases = [(stem, "v", h), (vbase, "vv", h)]
        mono = sum(1 for ch in stem if ch in VOWELS) == 1
        # Görülmüş taban önce; yoksa kurala göre kurulur (şimdiki, gelecek, geniş zaman ve -ebil
        # Türkçede tamamen düzenlidir; yalnız tek heceli düzensizler Vikipedi'de zaten görülür).
        if last in VOWELS:
            prog = best([stem[:-1] + v + "yor" for v in "ıiuü"] + [stem + "yor"], counts)
            if not prog and len(stem) >= 3:
                prog = stem[:-1] + I(*harmony_of(stem[:-1])) + "yor"
            fut = best([stem + ("yacak" if back else "yecek")], counts) or \
                (stem + ("yacak" if back else "yecek") if len(stem) >= 3 else None)
            aor = best([stem + "r"], counts) or (stem + "r" if len(stem) >= 3 else None)
        else:
            prog = best([hd + v + "yor" for hd in heads for v in "ıiuü"], counts) or vbase + i + "yor"
            fut = best([hd + ("acak" if back else "ecek") for hd in heads], counts) or \
                vbase + ("acak" if back else "ecek")
            aor = best([hd + v + "r" for hd in heads for v in "aeıiuü"], counts)
            if not aor and stem not in AOR_IR:
                aor = vbase + (a if mono else i) + "r"
        ab = vbase + y + ("abil" if back else "ebil")
        bases.append((ab, "vb", "00"))
        if prog:
            bases.append((prog, "vp", "11"))
        if fut:
            bases.append((fut, "vf", harm_tuple(*harmony_of(fut))))
        if aor:
            bases.append((aor, "va", harm_tuple(*harmony_of(aor))))
        out.append((n, stem, bases))
    out.sort(key=lambda t: (-t[0], t[1]))
    return out


MIN_NOUN = 5
DERIV = re.compile(r"(?:l[ıiuü]|s[ıiuü]z|[cç][ıiuü]|l[ıiuü]k|s[ae]l|[ıiuü]c[ıiuü]|[ıiuü]ş|[gk][ıiuü]|"
                   r"m[ae]|[gk][ae]n)$")
NOT_DERIV = re.compile(r"(?:nki|[dt][ae]ki|m[ıiuü]ş|yor|[ıiuü]yor)$")   # içindeki, nunki, ermiş


def noun_bases(counts: Dict[str, int], verb_stems: Set[str],
               verb_heads: Optional[Set[str]] = None) -> List[Tuple[int, str, List[Tuple[str, str, str]]]]:
    """Çoğulu ve en az üç hâl ekli biçimi (ünlü uyumuna uygun) Vikipedi'de görülmüş isimler."""
    def c(x: str) -> int:
        return counts.get(x, 0)

    verb_heads = verb_heads or verb_stems
    cands: Dict[str, Tuple[int, bool, bool, int]] = {}
    for w, n in counts.items():
        if n < MIN_NOUN or not (2 <= len(w) <= 20) or w in STOP or not ok_letters(w) or not has_vowel(w):
            continue
        if bad_shape(w) or (w in verb_stems and n < 500):
            continue
        if w.endswith(("mak", "mek")) or NINF.match(w):
            continue
        rnd = harmony_of(w)[1]
        lb, lf = c(w + "lar"), c(w + "ler")
        if max(lb, lf) < 3:
            continue
        back = lb >= lf
        a, i, d = A(back), I(back, rnd), D(w)
        vowel_end = w[-1] in VOWELS
        if vowel_end:
            evidence = [w + d + a, w + d + a + "n", w + "y" + i, w + "y" + a, w + "n" + i + "n",
                        w + "s" + i, w + "l" + a + "r" + i, w + "l" + a + "r" + d + a, w + "y" + l_a(a)]
        else:
            heads = [w] + ([w[:-1] + SOFT[w[-1]]] if w[-1] in SOFT else []) + ([w[:-1] + "g"] if w.endswith("nk") else [])
            evidence = [w + d + a, w + d + a + "n", w + "l" + a, w + "l" + a + "r" + i, w + "l" + a + "r" + d + a,
                        max(c(hd + i) for hd in heads) and "", max(c(hd + a) for hd in heads) and "",
                        max(c(hd + i + "n") for hd in heads) and ""]
            extra = sum(1 for hd in heads for e in (i, a, i + "n", i + "n" + d + a, i + "m") if c(hd + e) >= 3)
            evidence = [e for e in evidence if e] + ["#"] * min(extra, 3)
        hits = sum(1 for e in evidence if e == "#" or c(e) >= 3)
        need = 5 if len(w) == 2 else 3
        if hits >= need:
            cands[w] = (n, back, rnd, 0)                # 1. kat: güçlü kanıt
        elif hits == need - 1 and len(w) >= 5 and DERIV.search(w) and not NOT_DERIV.search(w):
            cands[w] = (n, back, rnd, 1)                # 2. kat: türemiş sıfat/isim (başarılı, bağımsız)
    out = []
    for w, (n, back, rnd, tier) in cands.items():
        if any(w[:k] in cands and NINF.match(w[k:]) for k in range(2, len(w))):
            continue                                    # zaten çekimli (kitaplar, kitabın ...)
        if n < 2000 and any(w[:k] in verb_heads and VSUF.match(w[k:]) for k in range(2, len(w))):
            continue                                    # fiil çekimi (geldi, gelen); sık olanlar ad olmuştur
        h = harm_tuple(back, rnd)
        bases = [(w, "n", h)]
        if w[-1] in VOWELS:
            bases.append((w, "nv", h))
        else:
            bases.append((w, "nc", h))
            heads = [w] + ([w[:-1] + SOFT[w[-1]]] if w[-1] in SOFT else []) + \
                ([w[:-1] + "g"] if w.endswith("nk") else [])
            acc = best([hd + v for hd in heads for v in "ıiuü"], counts)
            if acc:
                vb, vr = acc[-1] in "ıu", acc[-1] in "uü"
                bases.append((acc[:-1], "ns", harm_tuple(vb, vr)))
        out.append((tier, n, w, bases))
    out.sort(key=lambda t: (t[0], -t[1], t[2]))
    return [(n, w, bases) for _t, n, w, bases in out]


def l_a(a: str) -> str:
    return "l" + a


def build(wiki: Path, target: int, out_dir: Path) -> Dict[str, object]:
    t0 = time.time()
    counts = load_counts(wiki)
    known = known_words()
    verbs = verb_bases(counts)
    nouns = noun_bases(counts, {s for _n, s, _b in verbs},
                       {b for _n, _s, bs in verbs for b, t, _h in bs if t in ("v", "vv")})
    print("  fiil kökü %d · isim kökü %d · %.0f sn" % (len(verbs), len(nouns), time.time() - t0), flush=True)
    # Sıra: önce fiiller, sonra isimler (sıklığa göre). Bir biçim her zaman tabanının ilk iki
    # harfiyle başlar; bu yüzden çakışmalar yalnız aynı iki harfle başlayan tabanlar arasında olur:
    # gruplara bölerek gerçek dizgilerle TAM sayılır, bellekte hep tek grup tutulur.
    order: List[Tuple[str, str, str, str, str]] = []
    for kind, group in (("fiil", verbs), ("isim", nouns)):
        for _n, stem, bases in group:
            for base, btype, harm in bases:
                order.append((base, btype, harm, kind, stem))
    buckets: Dict[str, List[int]] = {}
    for i, row in enumerate(order):
        buckets.setdefault(row[0][:2], []).append(i)
    flags: List[bytearray] = [bytearray()] * len(order)
    for idxs in buckets.values():
        seen: Set[str] = set()
        for i in idxs:
            base, btype, harm = order[i][:3]
            fl = bytearray(len(BASE_PATTERNS[btype]))
            for k, form in enumerate(forms_of(base, btype, harm[0] == "1", harm[1] == "1")):
                if form not in known and form not in seen:
                    seen.add(form)
                    fl[k] = 1
            flags[i] = fl
    rows: List[Tuple[str, str, str, int]] = []
    new = 0
    stems_used: Dict[str, Set[str]] = {"fiil": set(), "isim": set()}
    for i, (base, btype, harm, kind, stem) in enumerate(order):
        fl = flags[i]
        got = sum(fl)
        limit = 0
        if new + got >= target:
            for k, bit in enumerate(fl, 1):
                new += bit
                if new == target:
                    limit = k
                    break
            rows.append((base, btype, harm, limit))
            stems_used[kind].add(stem)
            break
        new += got
        rows.append((base, btype, harm, 0))
        stems_used[kind].add(stem)
    rows.sort(key=lambda r: (r[0].encode("utf-8"), r[1]))
    out_dir.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        for base, btype, harm, limit in rows:
            gz.write(("%s\t%s\t%s\t%d\n" % (base, btype, harm, limit)).encode("utf-8"))
    (out_dir / "stems.tsv.gz").write_bytes(buf.getvalue())
    by_type: Dict[str, int] = {}
    for r in rows:
        by_type[r[1]] = by_type.get(r[1], 0) + 1
    meta = {
        "sürüm": "1.5.0",
        "sayılar": {"yeni_biçim": new, "fiil_kökü": len(stems_used["fiil"]), "isim_kökü": len(stems_used["isim"]),
                    "taban": len(rows), "bilinen_önceki": len(known)},
        "taban_türleri": by_type,
        "tüm_sözlük_farklı_kelime": len(known) + new,
        "kaynak": "Kökler ve düzensiz tabanlar: Türkçe Vikipedi kelime sıklıkları (CC BY-SA 4.0); "
                  "biçimler nexus'un kurallı çekim motoruyla (nexus/turkform.py) üretilir.",
        "not": "Biçimler dosyada tutulmaz; kelime sorulunca kök + ek olarak tanınır.",
    }
    (out_dir / "metadata.json").write_bytes((json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    meta["süre_sn"] = round(time.time() - t0, 1)
    meta["bayt_gz"] = len(buf.getvalue())
    return meta


def verify(known: Optional[Set[str]] = None, sample: int = 20000) -> Dict[str, int]:
    """Yazılmış kök tablosunu nexus.turkform ile yükleyip yeni biçimleri baştan TAM sayar ve
    rastgele biçimlerin tanıyıcıdan geçtiğini denetler."""
    import random
    from nexus import turkform
    turkform.unload()
    known = known if known is not None else known_words()
    buckets: Dict[str, List[tuple]] = {}
    for e in turkform.iter_bases():
        buckets.setdefault(e[0][:2], []).append(e)
    total, checked, bad = 0, 0, 0
    rng = random.Random(1)
    for entries in buckets.values():
        seen: Set[str] = set()
        for base, btype, back, rnd, limit in entries:
            for form in forms_of(base, btype, back, rnd, limit):
                if form not in known and form not in seen:
                    seen.add(form)
                    total += 1
                    if rng.random() < sample / 5_000_000:
                        checked += 1
                        bad += 0 if turkform.is_form(form) else 1
    return {"yeni_biçim": total, "örnek_denetlenen": checked, "tanınmayan": bad}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="5.000.000 yeni Türkçe biçim için kök tablosu")
    ap.add_argument("--vikipedi", default=str(ROOT / "yerel_veri" / "vikipedi_kelimeler.tsv.gz"))
    ap.add_argument("--hedef", type=int, default=5000000)
    ap.add_argument("--cikti", default=str(ROOT / "nexus" / "data" / "forms"))
    args = ap.parse_args(argv)
    print(json.dumps(build(Path(args.vikipedi), args.hedef, Path(args.cikti)), ensure_ascii=False, indent=2))
    if Path(args.cikti).resolve() == (ROOT / "nexus" / "data" / "forms").resolve():
        print("doğrulama:", json.dumps(verify(), ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
