"""nexus/devtools.py — geliştirici araçları (deterministik, çevrimdışı, anında).

Sayı tabanları, bit işlemleri, base64, URL kodlama, hash, UUID/şifre/rastgele, JSON, regex,
birim çevirme, zaman damgası/tarih, renkler, HTTP durum kodları, portlar, ASCII/Unicode, chmod,
cron, IP/alt ağ, metin araçları, sayı araçları, karmaşıklık tablosu, sürüm karşılaştırma ve
sayı biçimlendirme.

Her araç ayrı bir düz fonksiyondur (birim testi kolay). `handle()` yalnızca mesaj bir aracı
AÇIKÇA istiyorsa yanıt verir; emin değilse None döner (yanlış yakalama, kaçırmaktan kötüdür).
Saf stdlib; ağ yok, dosya yazmaz, modül düzeyinde büyük önbellek tutmaz.
"""

from __future__ import annotations

import base64
import binascii
import calendar
import colorsys
import datetime as _dt
import hashlib
import ipaddress
import json
import math
import os
import random
import re
import secrets
import string
import time
import unicodedata
import uuid
import zlib
from typing import Callable, Dict, List, Optional, Sequence, Tuple
from urllib.parse import quote, unquote, unquote_plus

from .artifacts import Reply
from .paths import slugify as _slugify
from .textutil import fold, fold_word, tr_lower

__all__ = [
    "handle", "DevToolError",
    "parse_number", "fmt_tr", "parse_int", "to_base", "convert_base", "bitwise",
    "b64_encode", "b64_decode", "url_encode", "url_decode", "hash_text", "HASH_ALGOS",
    "uuid_list", "gen_password", "rand_ints", "roll_dice", "coin_flip",
    "json_pretty", "json_minify", "regex_test",
    "convert_unit", "UNITS",
    "parse_date", "days_between", "add_days", "add_months", "weekday_tr", "fmt_date_tr",
    "timestamp_info", "date_to_timestamp", "is_leap",
    "parse_color", "rgb_to_hex", "rgb_to_hsl", "hsl_to_rgb", "color_info", "CSS_COLORS",
    "HTTP_STATUS", "http_status", "PORTS", "port_lookup", "service_ports",
    "char_info", "ascii_table",
    "chmod_info", "chmod_symbolic_explain",
    "cron_parse", "cron_explain", "cron_next",
    "ip_info", "prefix_info",
    "text_stats", "tr_upper", "reverse_text", "sort_lines", "slug", "lorem_ipsum",
    "is_prime", "factorize", "divisors", "gcd_list", "lcm_list", "fibonacci",
    "to_roman", "from_roman", "number_to_words_tr", "number_to_words_en",
    "COMPLEXITY", "complexity_lookup",
    "compare_versions", "semver_range",
    "format_number",
]


class DevToolError(ValueError):
    """Kullanıcıya gösterilecek Türkçe hata (araç doğru seçildi ama girdi geçersiz)."""


# ============================================================== ortak yardımcılar

def _fl(s: str) -> str:
    """Uzunluğu koruyan katlama: küçük harf + Türkçe harfler ASCII (indeksler ham metinle aynı)."""
    t = fold_word(s)
    if len(t) == len(s):            # hızlı yol (neredeyse her zaman)
        return t
    out = []
    for ch in s:
        f = fold_word(ch)
        out.append(f if len(f) == 1 else ch)
    return "".join(out)


_APOS = "'’‘`´"


def _nx(raw: str) -> str:
    """Sayı içeren kalıplar için: katlanmış, kesme işaretleri boşluk, sondaki ?!. atılmış."""
    s = _fl(raw)
    for ch in _APOS:
        s = s.replace(ch, " ")
    s = re.sub(r"[?!…]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s.rstrip(".").strip()


def _words(s: str) -> List[str]:
    """Katlanmış metni kelimelere böler; kesme sonrası ek ayrı kelime olur, noktalama atılır."""
    for ch in _APOS:
        s = s.replace(ch, " ")
    s = re.sub(r"[?!.,;:()\[\]{}\"…]+", " ", s)
    return [w for w in s.split() if w]


def _jwords(s: str) -> List[str]:
    """Kelimeler; kesme işareti atılıp ek köke yapıştırılır: "base64'e" → 'base64e'."""
    for ch in _APOS:
        s = s.replace(ch, "")
    s = re.sub(r"[?!.,;:()\[\]{}\"…]+", " ", s)
    return [w for w in s.split() if w]


_SUFFIX_RE = re.compile(r"^(?:i|ı|u|ü|yi|yu|e|a|ye|ya|de|da|te|ta|den|dan|ten|tan|in|un|nin|nun|"
                        r"si|su|le|la|yle|yla|ler|lar|dir|tir|dur|tur)$")


def _unwrap(payload: str) -> str:
    """Yükün çevresindeki boşlukları ve eşleşen tırnak/backtick/çit (```) sarmalını atar."""
    p = payload.strip()
    m = re.match(r"^```[\w+#.-]*[ \t]*\n?(.*?)\n?```$", p, re.S)
    if m:
        return m.group(1).strip("\n")
    if len(p) >= 2 and p[0] == p[-1] and p[0] in "\"'`“”" and p.count(p[0]) == 2:
        return p[1:-1]
    if len(p) >= 2 and p[0] == "“" and p[-1] == "”":
        return p[1:-1]
    return p


def _colon_split(raw: str, lo: str, allow_newline: bool = False,
                 max_head: int = 60) -> Optional[Tuple[str, str]]:
    """'baş: yük' biçimini ayırır → (katlanmış baş, ham yük). Baş kısa olmalı."""
    idx = lo.find(":")
    if allow_newline:
        nl = lo.find("\n")
        if nl >= 0 and (idx < 0 or nl < idx):
            idx = nl
    if idx <= 0:
        return None
    head = lo[:idx].strip()
    if not head or len(head) > max_head or "\n" in head:
        return None
    return head, _unwrap(raw[idx + 1:])


_QUESTIONY = re.compile(r"\b(?:nedir|ne demek|ne anlama|nasil|neden|niye|niçin|nicin|mi|mu|midir|"
                        r"mudur|farki|fark|vs|guvenli|kirilir|kirilabilir|nerede|kim|hangisi|"
                        r"what|how|why|is it)\b")


def _is_question(s: str) -> bool:
    """Yük aslında bir soru mu? ('md5 nedir' → evet)."""
    t = fold(s)
    return bool(_QUESTIONY.search(t)) or s.strip().endswith("?")


# --------------------------------------------------------------- sayı okuma / yazma

def _split_number(s: str) -> Tuple[bool, str, str]:
    """'1.234.567,89' → (False, '1234567', '89').

    Kural: iki ayraç birlikteyse sondaki ondalıktır; tek virgül ondalıktır (Türkçe); tek nokta
    ondalıktır (programcı alışkanlığı); birden çok nokta/virgül binlik ayracıdır (3'lü gruplar)."""
    t = (s or "").strip().replace("−", "-").replace("_", "").replace(" ", "")
    neg = False
    if t[:1] in ("+", "-"):
        neg = t[0] == "-"
        t = t[1:]
    if not t or not re.fullmatch(r"\d+(?:[.,]\d+)*", t):
        raise DevToolError(f"`{s}` geçerli bir sayı değil.")

    def groups_ok(parts: List[str]) -> bool:
        return 1 <= len(parts[0]) <= 3 and all(len(p) == 3 for p in parts[1:])

    frac = ""
    if "." in t and "," in t:
        dec = "," if t.rfind(",") > t.rfind(".") else "."
        th = "." if dec == "," else ","
        ip, _, frac = t.rpartition(dec)
        if dec in ip or not groups_ok(ip.split(th)):
            raise DevToolError(f"`{s}` sayısındaki ayraçlar tutarsız.")
        ip = ip.replace(th, "")
    elif "," in t or "." in t:
        sep = "," if "," in t else "."
        parts = t.split(sep)
        if len(parts) == 2:
            ip, frac = parts
        elif groups_ok(parts):
            ip = "".join(parts)
        else:
            raise DevToolError(f"`{s}` sayısındaki ayraçlar tutarsız.")
    else:
        ip = t
    return neg, (ip.lstrip("0") or "0"), frac


def parse_number(s: str):
    """'1,5' → 1.5 · '1.234.567' → 1234567 · '-3' → -3 (int ya da float)."""
    neg, ip, fp = _split_number(s)
    if fp:
        v = float(ip + "." + fp)
    else:
        v = int(ip)
    return -v if neg else v


def _group(digits: str, sep: str) -> str:
    out = []
    while len(digits) > 3:
        out.insert(0, digits[-3:])
        digits = digits[:-3]
    out.insert(0, digits)
    return sep.join(out)


def _tr_int(digits: str) -> str:
    """Binlik ayraç yalnızca 5+ basamakta (1024 → '1024', 10000 → '10.000'); 1.024/1,024 karışmasın."""
    return _group(digits, ".") if len(digits) > 4 else digits


def fmt_tr(x, max_dec: int = 6) -> str:
    """Sayıyı Türkçe biçimde yazar: 12345.5 → '12.345,5'; çok büyük/küçükse '1,5 × 10^-7'."""
    if isinstance(x, bool):
        x = int(x)
    if isinstance(x, int):
        return ("-" if x < 0 else "") + _tr_int(str(abs(x)))
    if x != x or x in (float("inf"), float("-inf")):
        return "tanımsız" if x != x else ("∞" if x > 0 else "-∞")
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    ax = abs(x)
    if ax >= 1e15 or ax < 1e-6:
        mant, exp = ("%.6e" % ax).split("e")
        mant = mant.rstrip("0").rstrip(".").replace(".", ",")
        return f"{sign}{mant} × 10^{int(exp)}"
    if ax >= 1:
        s = "%.*f" % (max_dec, ax)
    else:
        lead = -int(math.floor(math.log10(ax)))          # 0.0012 → 3
        s = "%.*f" % (max_dec + lead - 1, ax)
    ip, _, fp = s.partition(".")
    fp = fp.rstrip("0")
    if not fp and ip.strip("0") == "" and ax > 0:
        return f"{sign}{ax:.3g}".replace(".", ",")
    return sign + _tr_int(ip) + ("," + fp if fp else "")


# ============================================================== 1. sayı tabanları

_PREFIX = {"0x": 16, "0b": 2, "0o": 8}
_BASE_TR = {2: "ikilik", 8: "sekizlik", 10: "onluk", 16: "onaltılık"}
_BASE_PFX = {2: "0b", 8: "0o", 10: "", 16: "0x"}


def parse_int(s: str, base: Optional[int] = None) -> int:
    """'0xff', '0b1010', '0o17', '255', '-12', ('ff', 16) → int. Geçersizse DevToolError."""
    t = (s or "").strip().lower().replace("_", "")
    neg = t.startswith("-")
    if t[:1] in "+-":
        t = t[1:]
    p = t[:2]
    if p in _PREFIX and (base is None or base == _PREFIX[p]):
        base = _PREFIX[p]
        t = t[2:]
    base = base or 10
    if not t or len(t) > 1100:
        raise DevToolError(f"`{s}` geçerli bir tam sayı değil.")
    try:
        n = int(t, base)
    except ValueError:
        raise DevToolError(f"`{s}` {base} tabanında ({_BASE_TR.get(base, '')}) geçerli bir sayı değil.")
    return -n if neg else n


def to_base(n: int, base: int) -> str:
    """Tam sayıyı öneksiz yazar: to_base(255, 16) → 'FF', to_base(-5, 2) → '-101'."""
    fmt = {2: "b", 8: "o", 10: "d", 16: "X"}.get(base)
    if fmt is None:
        if not 2 <= base <= 36:
            raise DevToolError("Taban 2 ile 36 arasında olmalı.")
        digits = string.digits + string.ascii_uppercase
        m, out = abs(n), ""
        while True:
            m, r = divmod(m, base)
            out = digits[r] + out
            if not m:
                break
        return ("-" if n < 0 else "") + out
    return ("-" if n < 0 else "") + format(abs(n), fmt)


def convert_base(value, base: Optional[int] = None) -> Dict[str, str]:
    """Bir sayıyı dört tabanda verir: {'dec','bin','oct','hex'} (öneksiz)."""
    n = parse_int(value, base) if isinstance(value, str) else int(value)
    return {"dec": str(n), "bin": to_base(n, 2), "oct": to_base(n, 8), "hex": to_base(n, 16)}


_BASE_ROOTS = (("hexadecimal", 16), ("heksadesimal", 16), ("onaltili", 16), ("hex", 16),
               ("sekizli", 8), ("octal", 8), ("oktal", 8), ("ikili", 2), ("binary", 2),
               ("onlu", 10), ("decimal", 10), ("desimal", 10), ("ondalik", 10))
_BASE_EXACT = {"oct": 8, "dec": 10, "hexa": 16}
_TO_RESTS = {"e", "a", "ye", "ya", "ge", "ga", "ke", "ka"}
_FROM_RESTS = {"den", "dan", "ten", "tan", "kten", "ktan", "nden", "ndan"}
_NEUTRAL_RESTS = {"", "k", "kte", "kta", "de", "da", "te", "ta", "ki", "s"}


def _base_word(w: str) -> Optional[Tuple[int, str]]:
    """'ikilikten' → (2, 'from') · 'hexe' → (16, 'to') · 'onluk' → (10, '')."""
    if w in _BASE_EXACT:
        return _BASE_EXACT[w], ""
    for root, b in _BASE_ROOTS:
        if w.startswith(root):
            rest = w[len(root):]
            if rest in _TO_RESTS:
                return b, "to"
            if rest in _FROM_RESTS:
                return b, "from"
            if rest in _NEUTRAL_RESTS:
                return b, ""
            return None
    return None


_BASE_FILLER = {
    "cevir", "cevirir", "cevirin", "donustur", "misin", "musun", "kac", "kactir", "nedir", "ne",
    "eder", "yap", "taban", "tabani", "tabaninda", "tabanina", "tabanindan", "tabanda", "sayi",
    "sayisi", "sayisini", "sayiyi", "sistem", "sistemi", "sistemine", "sisteminde",
    "sisteminden", "olarak", "to", "in", "from", "into", "convert", "->", "→", "=", "degeri",
    "karsiligi", "goster", "icin", "lutfen", "bu", "base", "yaz", "gosterimi", "halinde",
    "hali", "formatinda", "formatina", "cinsinden", "i", "yi", "u", "yu", "nin", "in", "un",
    "nun", "ni", "nu", "sayisinin", "ile",
}


def _base_pre(lo: str) -> str:
    """'2 tabanına' → 'ikilige', 'base 16' → 'hex' gibi sayısal taban ifadelerini sözcüğe çevirir."""
    names = {"2": "ikili", "8": "sekizli", "10": "onlu", "16": "onaltili"}

    def rep(m: "re.Match") -> str:
        root = names[m.group(1)]
        rest = m.group(2) or ""
        if rest.startswith(("ina", "na")):
            return root + "ge"
        if rest.startswith(("indan", "ndan", "dan")):
            return root + "kten"
        return root + "k"

    lo = re.sub(r"\b(2|8|10|16)\s*(?:'?\s*(?:lik|luk|li|lu)\s+)?taban(\w*)", rep, lo)
    lo = re.sub(r"\bbase\s*-?\s*(2|8|10|16)\b",
                lambda m: {"2": "binary", "8": "octal", "10": "decimal", "16": "hex"}[m.group(1)], lo)
    return lo


def _t_bases(raw: str, lo: str) -> Optional[str]:
    s = _base_pre(lo)
    for ch in _APOS:
        s = s.replace(ch, "'")
    toks = [t for t in re.split(r"[\s?!,;:()]+", s.strip().rstrip(".")) if t]
    if not toks or len(toks) > 9:
        return None
    vals, bases = [], []
    for i, t in enumerate(toks):
        stem, _, suf = t.partition("'")
        bw = _base_word(stem + suf)
        if bw:
            bases.append((i, bw[0], bw[1]))
        elif re.fullmatch(r"[-+]?(?:0x[0-9a-f_]+|0b[01_]+|0o[0-7_]+|[0-9a-f]+)", stem) \
                and (not suf or _SUFFIX_RE.match(suf)) and stem not in _BASE_FILLER:
            vals.append((i, stem))
        elif (stem + suf) in _BASE_FILLER or (stem in _BASE_FILLER and (not suf or _SUFFIX_RE.match(suf))):
            continue
        else:
            return None
    if not bases or len(bases) > 2:
        return None
    if len(vals) != 1:
        return None
    vi, vtxt = vals[0]
    pfx = vtxt.lstrip("+-")[:2]
    src = _PREFIX.get(pfx)
    froms = [b for i, b, d in bases if d == "from"]
    tos = [b for i, b, d in bases if d == "to"]
    neutral = [(i, b) for i, b, d in bases if d == ""]
    if src is None:
        if froms:
            src = froms[0]
        elif len(neutral) == 2 and not tos:
            src = neutral[0][1] if neutral[0][0] < vi else None
        elif any(i < vi for i, b in neutral) and (tos or len(bases) == 2):
            src = [b for i, b in neutral if i < vi][0]
    has_letters = bool(re.search(r"[a-f]", vtxt.lstrip("+-")[2:] if pfx in _PREFIX else vtxt))
    if src is None:
        if has_letters:
            if not any(b == 16 for _, b, _ in bases):
                return None
            src = 16
        else:
            src = 10
    if has_letters and src != 16 and pfx not in _PREFIX:
        return None
    if not any(c.isdigit() for c in vtxt) and src != 16:
        return None
    dst = tos[0] if tos else None
    if dst is None:
        others = [b for _, b, _ in bases if b != src]
        dst = others[0] if others else None
    if dst == 10 and src == 10 and pfx not in _PREFIX and not froms:
        body = vtxt.lstrip("+-")
        if set(body) <= {"0", "1"} and len(body) > 1:
            src = 2
    try:
        n = parse_int(vtxt, src)
    except DevToolError as e:
        return f"**Sayı tabanı dönüştürme**\n\n{e}"
    return _reply_bases(vtxt, n, src, dst)


def _grouped(bits: str, size: int = 4) -> str:
    neg = bits.startswith("-")
    b = bits.lstrip("-")
    pad = (-len(b)) % size
    b = "0" * pad + b
    return ("-" if neg else "") + " ".join(b[i:i + size] for i in range(0, len(b), size))


def _reply_bases(src_txt: str, n: int, src: int, dst: Optional[int]) -> str:
    d = convert_base(n)
    key = {2: "bin", 8: "oct", 10: "dec", 16: "hex"}

    def lit(b: int) -> str:
        v = d[key[b]]
        return ("-" if v.startswith("-") else "") + _BASE_PFX[b] + v.lstrip("-")

    lines = [f"**Sayı tabanı dönüştürme** — `{src_txt}` ({_BASE_TR[src]} tabanda)", ""]
    if dst and dst != src:
        lines += [f"Sonuç ({_BASE_TR[dst]}): **{lit(dst)}**", ""]
    lines.append(f"- Onluk (10): `{d['dec']}`")
    bin_line = f"- İkilik (2): `{lit(2)}`"
    if len(d["bin"].lstrip("-")) > 4:
        bin_line += f" · gruplu: `{_grouped(d['bin'])}`"
    lines.append(bin_line)
    lines.append(f"- Sekizlik (8): `{lit(8)}`")
    lines.append(f"- Onaltılık (16): `{lit(16)}`")
    lines.append(f"\n_Bit uzunluğu: {abs(n).bit_length()}_")
    return "\n".join(lines)


# ============================================================== 2. bit işlemleri

def bitwise(a: int, op: str, b: Optional[int] = None) -> int:
    """op: '&' '|' '^' '<<' '>>' '~' (ve 'xor' 'and' 'or' 'not')."""
    op = {"xor": "^", "and": "&", "or": "|", "not": "~", "ve": "&", "veya": "|"}.get(op, op)
    if op == "~":
        return ~a
    if b is None:
        raise DevToolError("İkinci işlenen eksik.")
    if op == "&":
        return a & b
    if op == "|":
        return a | b
    if op == "^":
        return a ^ b
    if op in ("<<", ">>"):
        if b < 0:
            raise DevToolError("Kaydırma miktarı negatif olamaz.")
        if b > 4096:
            raise DevToolError("Kaydırma miktarı en fazla 4096 olabilir.")
        return a << b if op == "<<" else a >> b
    raise DevToolError(f"Bilinmeyen bit işlemi: {op}")


_BNUM = r"[-+]?(?:0x[0-9a-f_]+|0b[01_]+|0o[0-7_]+|\d+)"
_BIT_PREFIX = r"(?P<pre>(?:bitwise|bit\s*(?:duzeyinde|duzeyi|islemi|islem)?)\s*:?\s*)?"
_BIT_TAIL = r"\s*(?:=\s*)?(?:kac|kactir|nedir|ne\s+eder|eder|sonucu(?:\s+ne)?|hesapla)?\s*[?=]?\s*$"
_BIT_BIN = re.compile(r"^\s*" + _BIT_PREFIX + r"(?P<a>" + _BNUM + r")\s*"
                      r"(?P<op><<|>>|&|\||\^|\bxor\b|\band\b|\bor\b|\bveya\b|\bve\b)\s*"
                      r"(?P<b>" + _BNUM + r")" + _BIT_TAIL)
_BIT_NOT = re.compile(r"^\s*" + _BIT_PREFIX + r"(?P<op>~|\bnot\b)\s*(?P<a>" + _BNUM + r")" + _BIT_TAIL)


def _t_bitwise(raw: str, lo: str) -> Optional[str]:
    s = lo.strip()
    m = _BIT_BIN.match(s)
    if m:
        op = m.group("op")
        if op in ("^", "and", "or", "ve", "veya") and not m.group("pre"):
            return None              # '2^10' üs alma sanılabilir; 've/veya' sohbet olabilir
        try:
            a, b = parse_int(m.group("a")), parse_int(m.group("b"))
            r = bitwise(a, op, b)
        except DevToolError as e:
            return f"**Bit işlemi**\n\n{e}"
        return _reply_bits(m.group("a"), op, m.group("b"), a, b, r)
    m = _BIT_NOT.match(s)
    if m:
        if m.group("op") == "not" and not m.group("pre"):
            return None
        try:
            a = parse_int(m.group("a"))
        except DevToolError as e:
            return f"**Bit işlemi**\n\n{e}"
        return _reply_bits(None, "~", m.group("a"), a, None, ~a)
    return None


def _twos(n: int, width: int) -> str:
    return format(n & ((1 << width) - 1), "0%db" % width)


def _reply_bits(at: Optional[str], op: str, bt: str, a: int, b: Optional[int], r: int) -> str:
    sym = {"xor": "^", "and": "&", "or": "|", "ve": "&", "veya": "|", "not": "~"}.get(op, op)
    name = {"&": "VE (AND)", "|": "VEYA (OR)", "^": "XOR (özel veya)", "<<": "sola kaydırma",
            ">>": "sağa kaydırma", "~": "DEĞİL (NOT)"}[sym]
    expr = f"~{bt}" if sym == "~" else f"{at} {sym} {bt}"
    lines = [f"**Bit işlemi — {name}**", "", f"`{expr}` = **{r}**", ""]
    nums = [x for x in (a, b, r) if x is not None]
    if sym in ("&", "|", "^") and all(x >= 0 for x in nums):
        w = max(4, max(x.bit_length() for x in nums))
        w += (-w) % 4
        if w <= 64:
            lines += ["```text",
                      f"  {_grouped(format(a, '0%db' % w))}  ({a})",
                      f"{sym} {_grouped(format(b, '0%db' % w))}  ({b})",
                      f"= {_grouped(format(r, '0%db' % w))}  ({r})",
                      "```"]
    elif sym in ("<<", ">>") and a >= 0 and max(a, r).bit_length() <= 64:
        w = max(4, max(a, r).bit_length())
        w += (-w) % 4
        lines += ["```text",
                  f"{_grouped(format(a, '0%db' % w))}  ({a})",
                  f"{_grouped(format(r, '0%db' % w))}  ({r})   {sym} {b}",
                  "```"]
        if sym == "<<":
            lines.append(f"_x << n = x × 2^n → {a} × {2 ** b if b <= 64 else '2^' + str(b)}_")
        else:
            lines.append(f"_x >> n = x // 2^n (aşağı yuvarlanır)_")
    else:
        lines.append(f"- İkilik: `{'-' if r < 0 else ''}0b{format(abs(r), 'b')}`")
        lines.append(f"- Onaltılık: `{'-' if r < 0 else ''}0x{format(abs(r), 'X')}`")
        if r < 0 and r >= -(1 << 63):
            w = 8 if r >= -128 else 16 if r >= -(1 << 15) else 32 if r >= -(1 << 31) else 64
            lines.append(f"- {w} bit ikiye tümleyen: `{_grouped(_twos(r, w))}` "
                         f"(`0x{format(r & ((1 << w) - 1), '0%dX' % (w // 4))}`)")
        if sym == "~":
            lines.append("\n_~x = -x - 1 (Python'da sınırsız tam sayılarla ikiye tümleyen)_")
    return "\n".join(lines)


# ============================================================== 3. base64

def b64_encode(text: str, urlsafe: bool = False) -> str:
    """UTF-8 metni base64'e kodlar."""
    data = text.encode("utf-8")
    out = base64.urlsafe_b64encode(data) if urlsafe else base64.b64encode(data)
    return out.decode("ascii")


def b64_decode(data: str) -> bytes:
    """base64 (standart ya da URL-güvenli, dolgusuz da olur) → bayt. Geçersizse DevToolError."""
    s = re.sub(r"\s+", "", data or "")
    if not s:
        raise DevToolError("Çözülecek base64 verisi boş.")
    if not re.fullmatch(r"[A-Za-z0-9+/\-_]*={0,2}", s):
        bad = next(c for c in s if not re.match(r"[A-Za-z0-9+/\-_=]", c))
        raise DevToolError(f"Geçersiz base64: `{bad}` karakteri base64 alfabesinde yok.")
    body = s.rstrip("=")
    if len(body) % 4 == 1:
        raise DevToolError("Geçersiz base64: uzunluk hatalı (4'ün katı olacak şekilde eksik/fazla karakter).")
    s = body + "=" * ((-len(body)) % 4)
    try:
        if "-" in s or "_" in s:
            return base64.urlsafe_b64decode(s)
        return base64.b64decode(s, validate=True)
    except (binascii.Error, ValueError) as e:
        raise DevToolError(f"Geçersiz base64 ({e}).")


def _bytes_view(b: bytes) -> Tuple[str, bool]:
    """Baytları UTF-8 metin olarak (yoksa onaltılık) gösterir → (metin, utf8_mi)."""
    try:
        return b.decode("utf-8"), True
    except UnicodeDecodeError:
        return " ".join("%02x" % x for x in b[:256]) + (" …" if len(b) > 256 else ""), False


_ENC_ACT = re.compile(r"^(?:kodla\w*|encode\w*|sifrele\w*|cevir\w*|donustur\w*|yap|kodlama\w*|enkod\w*)$")
_DEC_ACT = re.compile(r"^(?:coz\w*|decode\w*|desifre\w*|ac|dekod\w*|geri)$")
_CMD_FILLER = {"et", "ile", "olarak", "sunu", "bunu", "su", "bu", "metni", "metin", "yaziyi",
               "lutfen", "bana", "misin", "musun", "string", "text", "the", "this", "to", "from",
               "icin", "cevir", "donustur", "hali", "halini", "halinde", "formatina",
               "formatinda", "ver"}


def _kw_dir(tok: str, roots: Sequence[str]) -> Optional[str]:
    """'base64e' → 'to', 'base64ten' → 'from', 'base64' → ''; kök yoksa None."""
    for r in roots:
        if tok.startswith(r):
            rest = tok[len(r):]
            if rest in ("", "u", "yu", "i", "yi", "un", "in", "nin", "nun", "le", "la", "yle", "yla"):
                return ""
            if rest in ("e", "a", "ye", "ya"):
                return "to"
            if rest in ("ten", "tan", "den", "dan"):
                return "from"
            return None
    return None


def _payload_cmd(raw: str, lo: str, roots: Sequence[str],
                 combos: Optional[Dict[str, str]] = None) -> Optional[Tuple[str, str]]:
    """'base64 kodla: x' / 'base64 kodla x' / 'base64'ü çöz: x' → (yön 'enc'|'dec'|'', yük)."""
    combos = combos or {}

    def classify(words: List[str]) -> Optional[str]:
        kw = None
        act = None
        for w in words:
            if w in combos and kw is None:
                kw, act = "", combos[w]
                continue
            d = _kw_dir(w, roots)
            if d is not None and kw is None:
                kw = d
                continue
            if _DEC_ACT.match(w):
                act = "dec" if act is None else act
            elif _ENC_ACT.match(w):
                if w.startswith(("cevir", "donustur")):
                    act = act or "conv"
                else:
                    act = "enc" if act is None else act
            elif w in _CMD_FILLER:
                continue
            else:
                return None
        if kw is None:
            return None
        if act == "conv" or act is None:
            if kw == "from":
                return "dec"
            if kw == "to" or act == "conv":
                return "enc"
            return ""
        return act

    cs = _colon_split(raw, lo, allow_newline=True)
    if cs:
        head, payload = cs
        hw = _jwords(head)
        if 1 <= len(hw) <= 6:
            d = classify(hw)
            if d is not None:
                return d, payload
    # boşluklu biçim: '<kök> <eylem> yük' ya da '<birleşik> yük' (urlencode x)
    m = re.match(r"^\s*(\S+)\s+(\S+)\s+(.+)$", lo, re.S)
    if m:
        w1, w2 = _jwords(m.group(1)), _jwords(m.group(2))
        if len(w1) == 1 and len(w2) == 1:
            d = classify(w1 + w2)
            if d in ("enc", "dec"):
                payload = _unwrap(raw[m.start(3):])
                if payload and not _is_question(payload):
                    return d, payload
    m = re.match(r"^\s*(\S+)\s+(.+)$", lo, re.S)
    if m and _jwords(m.group(1)) and _jwords(m.group(1))[0] in combos:
        payload = _unwrap(raw[m.start(2):])
        if payload and not _is_question(payload):
            return combos[_jwords(m.group(1))[0]], payload
    return None


def _t_base64(raw: str, lo: str) -> Optional[str]:
    m = re.search(r"\bbase[ -]64", lo)
    if m:       # 'base 64' / 'base-64' → 'base64' (ham metinde de aynı konumda)
        lo = lo[:m.start()] + "base64" + lo[m.end():]
        raw = raw[:m.start()] + "base64" + raw[m.end():]
    if "base64" not in lo and "b64" not in lo:
        return None
    r = _payload_cmd(raw, lo, ("base64", "b64"))
    if not r:
        return None
    mode, payload = r
    if not payload:
        return "**Base64**\n\nİşlenecek metin boş. Örnek: `base64 kodla: merhaba` · `base64 çöz: bWVyaGFiYQ==`"
    if mode == "":
        mode = "enc"
    if mode == "dec":
        try:
            b = b64_decode(payload)
        except DevToolError as e:
            return f"**Base64 çözme**\n\n{e}"
        view, ok = _bytes_view(b)
        if ok:
            return (f"**Base64 çözme** ({len(b)} bayt)\n\n```text\n{view}\n```")
        return (f"**Base64 çözme** ({len(b)} bayt) — sonuç geçerli UTF-8 metin değil, "
                f"onaltılık baytlar:\n\n```text\n{view}\n```")
    enc = b64_encode(payload)
    lines = [f"**Base64 kodlama** ({len(payload.encode('utf-8'))} bayt UTF-8 → {len(enc)} karakter)",
             "", "```text", enc, "```"]
    url = b64_encode(payload, urlsafe=True)
    if url != enc:
        lines += ["", f"URL-güvenli biçim: `{url}`"]
    return "\n".join(lines)


# ============================================================== 4. URL kodlama

def url_encode(text: str, plus: bool = False) -> str:
    """Yüzde kodlama (RFC 3986): 'a b&c' → 'a%20b%26c'. plus=True: boşluk '+' olur."""
    if plus:
        return quote(text, safe="").replace("%20", "+")
    return quote(text, safe="")


def url_decode(text: str, plus: bool = False) -> str:
    """'a%20b' → 'a b'. plus=True: '+' boşluk sayılır (form verisi)."""
    return unquote_plus(text) if plus else unquote(text)


def _t_url(raw: str, lo: str) -> Optional[str]:
    if not re.search(r"\b(?:url|uri|urlencode|urldecode|percent|yuzde)", lo):
        return None
    r = _payload_cmd(raw, lo, ("url", "uri", "percent", "yuzde"),
                     combos={"urlencode": "enc", "urldecode": "dec", "urlencoding": "enc",
                             "urldecoding": "dec", "encodeuricomponent": "enc",
                             "decodeuricomponent": "dec"})
    if not r:
        return None
    mode, payload = r
    if mode not in ("enc", "dec"):
        return None          # 'url: https://...' → web okuma isteği olabilir, karışma
    if not payload:
        return "**URL kodlama**\n\nİşlenecek metin boş. Örnek: `url kodla: a b&c` · `url çöz: a%20b`"
    if mode == "dec":
        out = url_decode(payload)
        lines = ["**URL çözme (yüzde kodlama)**", "", "```text", out, "```"]
        if "+" in payload:
            lines += ["", f"Form verisi olarak (`+` = boşluk): `{url_decode(payload, plus=True)}`"]
        return "\n".join(lines)
    out = url_encode(payload)
    lines = ["**URL kodlama (yüzde kodlama, RFC 3986)**", "", "```text", out, "```"]
    if " " in payload:
        lines += ["", f"Form/sorgu biçimi (boşluk = `+`): `{url_encode(payload, plus=True)}`"]
    return "\n".join(lines)


# ============================================================== 5. hash

HASH_ALGOS = {
    "md5": "MD5", "sha1": "SHA-1", "sha224": "SHA-224", "sha256": "SHA-256", "sha384": "SHA-384",
    "sha512": "SHA-512", "sha3_224": "SHA3-224", "sha3_256": "SHA3-256", "sha3_384": "SHA3-384",
    "sha3_512": "SHA3-512", "blake2b": "BLAKE2b", "blake2s": "BLAKE2s", "crc32": "CRC32",
}


def hash_text(text: str, algo: str = "sha256") -> str:
    """Metnin (UTF-8) özetini onaltılık verir. algo: HASH_ALGOS anahtarları."""
    a = algo.lower().replace("-", "").replace(" ", "")
    a = {"sha3224": "sha3_224", "sha3256": "sha3_256", "sha3384": "sha3_384",
         "sha3512": "sha3_512"}.get(a, a)
    data = text.encode("utf-8")
    if a == "crc32":
        return "%08x" % (zlib.crc32(data) & 0xFFFFFFFF)
    if a not in HASH_ALGOS:
        raise DevToolError(f"Bilinmeyen hash algoritması: {algo}")
    return hashlib.new(a, data).hexdigest()


_HASH_NAME = (r"(md5|sha-?1|sha-?224|sha-?256|sha-?384|sha-?512|sha ?(?:1|224|256|384|512)|"
              r"sha3[-_ ]?(?:224|256|384|512)|blake2[bs]|crc-?32|crc 32)")
_HASH_EXTRA = r"(?:hash\w*|ozet\w*|hesapla|al|degeri\w*|checksum|of|ile|olarak|uret|cikar|bul|sum|digest|ver|goster)"
_HASH_COLON = re.compile(r"^\s*(?:(?:metnin|metninin|sunun|bunun|su|bu)\s+)?" + _HASH_NAME +
                         r"(?:'?(?:u|i|si|ini|unu|le|ile|yle|yi))?(?:\s+" + _HASH_EXTRA + r")*\s*[:\n]")
_HASH_SPACE = re.compile(r"^\s*" + _HASH_NAME + r"(?:\s+" + _HASH_EXTRA + r")*\s+(?=\S)")


def _hash_key(name: str) -> str:
    k = re.sub(r"[-_ ]", "", name)
    if k.startswith("sha3") and len(k) > 4:
        return "sha3_" + k[4:]
    return k


def _t_hash(raw: str, lo: str) -> Optional[str]:
    if not re.search(r"md5|sha|blake2|crc", lo):
        return None
    m = _HASH_COLON.match(lo)
    if m and m.end() <= 60:
        payload = _unwrap(raw[m.end():])
    else:
        m = _HASH_SPACE.match(lo)
        if not m:
            return None
        payload = _unwrap(raw[m.end():])
        if not payload or _is_question(payload):
            return None
    key = _hash_key(m.group(1))
    digest = hash_text(payload, key)
    name = HASH_ALGOS.get(key, key.upper())
    show = payload if len(payload) <= 60 else payload[:57] + "…"
    show = show.replace("`", "ˋ").replace("\n", " ⏎ ")
    lines = [f"**{name} özeti** — `{show}` ({len(payload.encode('utf-8'))} bayt, UTF-8)", "",
             "```text", digest, "```"]
    if key in ("md5", "sha1"):
        lines.append(f"\n_Not: {name} çakışmalara karşı kırılmıştır; parola saklama ya da imza için "
                     f"kullanma (SHA-256+ / bcrypt / Argon2 tercih et)._")
    return "\n".join(lines)


# ============================================================== 6. UUID / şifre / rastgele

def uuid_list(n: int = 1) -> List[str]:
    """n adet rastgele UUID (sürüm 4)."""
    return [str(uuid.uuid4()) for _ in range(max(1, min(int(n), 50)))]


_SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/~"


def gen_password(length: int = 16, symbols: bool = True, digits_only: bool = False,
                 rng: Optional[random.Random] = None) -> str:
    """Kriptografik güçlü parola (secrets). Her sınıftan en az bir karakter içerir."""
    if not 4 <= length <= 256:
        raise DevToolError("Şifre uzunluğu 4 ile 256 arasında olmalı.")
    r = rng or secrets.SystemRandom()
    if digits_only:
        return "".join(r.choice(string.digits) for _ in range(length))
    pools = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if symbols:
        pools.append(_SYMBOLS)
    alphabet = "".join(pools)
    chars = [r.choice(p) for p in pools]
    chars += [r.choice(alphabet) for _ in range(length - len(chars))]
    r.shuffle(chars)
    return "".join(chars)


def rand_ints(a: int, b: int, n: int = 1, rng: Optional[random.Random] = None) -> List[int]:
    """[a, b] aralığında n rastgele tam sayı (sınırlar dahil)."""
    if a > b:
        a, b = b, a
    r = rng or secrets.SystemRandom()
    return [r.randint(a, b) for _ in range(max(1, min(int(n), 100)))]


def roll_dice(n: int = 1, sides: int = 6, rng: Optional[random.Random] = None) -> List[int]:
    """n adet `sides` yüzlü zar."""
    if not 1 <= n <= 50:
        raise DevToolError("Zar sayısı 1 ile 50 arasında olmalı.")
    if not 2 <= sides <= 1000:
        raise DevToolError("Zarın yüz sayısı 2 ile 1000 arasında olmalı.")
    r = rng or secrets.SystemRandom()
    return [r.randint(1, sides) for _ in range(n)]


def coin_flip(rng: Optional[random.Random] = None) -> str:
    """'Yazı' ya da 'Tura'."""
    r = rng or secrets.SystemRandom()
    return r.choice(("Yazı", "Tura"))


_SMALL_TR = {"bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8,
             "dokuz": 9, "on": 10, "a": 1, "an": 1, "one": 1, "two": 2, "three": 3}
_GEN_WORDS = (r"uret\w*|olustur\w*|yarat\w*|ver|verir\w*|versene|generate|create|make|getir|sec|yap|"
              r"oner\w*|lazim|gerek\w*")
_GEN_RE = re.compile(r"\b(?:" + _GEN_WORDS + r")\b")


def _all_words_match(s: str, pattern: str) -> bool:
    rx = re.compile(r"^(?:" + pattern + r")$")
    return all(rx.match(w) for w in s.split())


def _t_uuid(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    if not re.search(r"\b(?:uuid|guid)", s):
        return None
    noun = r"uuid4?|uuidv4|guid|uuids|guids|uuidler|uuidleri|guidler|v4"
    base = r"\d+|bir|iki|uc|bes|on|tane|adet|yeni|rastgele|random|bana|lutfen|misin|musun|me|a|an|new|" + noun
    if _GEN_RE.search(s):
        if not _all_words_match(s, base + "|" + _GEN_WORDS + "|give"):
            return None
    elif not _all_words_match(s, r"\d+|bir|iki|uc|bes|on|tane|adet|yeni|rastgele|random|new|" + noun):
        return None
    mc = re.search(r"\b(\d+|iki|uc|bes|on)\b", s)
    n = 1
    if mc:
        c = mc.group(1)
        n = int(c) if c.isdigit() else _SMALL_TR.get(c, 1)
    if n > 50:
        return "**UUID üretici**\n\nTek seferde en fazla 50 UUID üretebilirim."
    ids = uuid_list(n)
    return ("**UUID üretici** (sürüm 4, rastgele)\n\n```text\n" + "\n".join(ids) + "\n```\n"
            "_Yerelde `uuid.uuid4()` ile üretildi._")


_PW_WORDS = (r"\d+|sifre\w*|parola\w*|password\w*|passwd|pin|pin\w*|karakter\w*|hane\w*|uzunlu\w*|uzun|"
             r"guclu|saglam|rastgele|random|guvenli|yeni|bir|bana|tane|adet|lutfen|misin|musun|"
             r"sembol\w*|ozel|isaret\w*|rakam\w*|harf\w*|sadece|yalnizca|olmadan|icermeyen|iceren|"
             r"ile|ve|of|a|an|me|strong|secure|length|chars?|characters?|digits?|with|without|no|"
             r"symbols?|generator|uretici|uretec\w*|basamakli|olsun|" + _GEN_WORDS)


def _t_password(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    if not re.search(r"\b(?:sifre|parola|password|passwd|pin)", s):
        return None
    if not (_GEN_RE.search(s) or re.search(r"\b(?:generator|uretici|uretec\w*)\b", s)):
        return None
    if not _all_words_match(s, _PW_WORDS):
        return None
    m = re.search(r"(\d+)\s*(?:karakter\w*|hane\w*|basamakli|uzunlu\w*|chars?|characters?|digits?)", s) \
        or re.search(r"(?:uzunlu\w*|length)\s*(\d+)", s) or re.search(r"\b(\d+)\b", s)
    length = int(m.group(1)) if m else None
    pin = bool(re.search(r"\bpin\b|sadece rakam|yalnizca rakam|digits? only|\brakamli\b", s))
    no_sym = bool(re.search(r"sembolsuz|sembol olmadan|sembol icermeyen|ozel karaktersiz|"
                            r"ozel karakter olmadan|without symbols|no symbols|isaretsiz", s))
    if length is None:
        length = 6 if pin else 16
    try:
        pw = gen_password(length, symbols=not no_sym, digits_only=pin)
    except DevToolError as e:
        return f"**Şifre üretici**\n\n{e}"
    alpha = 10 if pin else (62 + (0 if no_sym else len(_SYMBOLS)))
    bits = length * math.log2(alpha)
    kind = "PIN (yalnızca rakam)" if pin else ("harf + rakam" if no_sym else "harf + rakam + sembol")
    note = ""
    if pin:
        note = "\n_PIN yalnızca deneme sayısı sınırlı yerlerde (kart, telefon) güvenlidir; çevrimiçi hesaplar için parola kullan._"
    elif bits < 60:
        note = "\n_Uyarı: bu uzunluk tahmine karşı zayıf kalabilir; en az 12-16 karakter öneririm._"
    return (f"**Şifre üretici** — {length} karakter, {kind}\n\n```text\n{pw}\n```\n"
            f"Yaklaşık entropi: **{bits:.0f} bit**. Python `secrets` ile yerelde üretildi; "
            f"hiçbir yere gönderilmedi, kaydedilmedi.{note}")


def _t_random(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    if not re.search(r"\b(?:rastgele|rasgele|random|sayi tut|rakam tut)\b", s):
        return None
    if not re.search(r"\b(?:sayi\w*|rakam\w*|number\w*|integer|int|tut)\b", s):
        return None
    allowed = re.compile(r"^(?:-?\d+|-|ile|ve|and|between|from|to|arasi\w*|arasinda\w*|rastgele|rasgele|"
                         r"random|sayi\w*|rakam\w*|number\w*|integer|int|bir|bana|tane|adet|sec|"
                         r"uret|ver|tut|lutfen|misin|musun|bul|cek|getir|a|an|in|of|pick|generate|"
                         r"den|dan|ten|tan|e|a|ye|ya|kadar|dahil|olan|uret\w*|ver\w*|sec\w*)$")
    s2 = re.sub(r"(\d)\s*-\s*(\d)", r"\1 - \2", s)
    s2 = re.sub(r"(\d)(den|dan|ten|tan|e|a|ye|ya)\b", r"\1 \2", s2)
    for w in s2.split():
        if not allowed.match(w):
            return None
    nums = [int(x) for x in re.findall(r"(?<![\d-])-?\d+", re.sub(r"(\d) - (\d)", r"\1 \2", s2))]
    cnt = 1
    mcount = re.search(r"\b(\d+)\s+(?:tane|adet)\b", s2) or \
        re.search(r"(?:rastgele|rasgele|random)\s+(\d+)\s+(?:sayi|number)", s2)
    if mcount:
        cnt = int(mcount.group(1))
        nums.remove(cnt)
    if len(nums) >= 2:
        a, b = nums[0], nums[1]
    elif len(nums) == 1:
        a, b = 1, nums[0]
    else:
        a, b = 1, 100
    if max(abs(a), abs(b)) > 10 ** 15:
        return "**Rastgele sayı**\n\nSınırlar en fazla 10^15 olabilir."
    if cnt > 100:
        return "**Rastgele sayı**\n\nTek seferde en fazla 100 sayı üretebilirim."
    if a > b:
        a, b = b, a
    vals = rand_ints(a, b, cnt)
    shown = ", ".join(str(v) for v in vals)
    head = f"**Rastgele sayı** — {a} ile {b} arası (sınırlar dahil)"
    if cnt == 1:
        return f"{head}\n\n🎲 **{shown}**"
    return f"{head}, {cnt} adet\n\n**{shown}**"


def _t_dice(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    n, sides = 1, 6
    m = re.fullmatch(r"(?:(?:bir|hadi|bi)\s+)?(?:(\d+|iki|uc|dort|bes|alti)\s+(?:tane\s+|adet\s+)?)?"
                     r"(?:(\d+)\s+yuzlu\s+)?zar(?:i|lari)?\s+(?:at|atar\w*|salla|firlat|yuvarla)"
                     r"(?:\s+(?:misin|musun|lutfen|bakalim|hadi))*(?:\s+(\d+))?", s)
    if m:
        c = m.group(1) or m.group(3)
        if c:
            n = int(c) if c.isdigit() else _SMALL_TR.get(c, 1)
        if m.group(2):
            sides = int(m.group(2))
    else:
        m = re.fullmatch(r"roll\s+(?:(\d+|a|an|one|two|three)\s+)?(?:dice|die)"
                         r"|(?:roll\s+)?(\d*)d(\d+)(?:\s+(?:roll|at|zar at|zari at))?", s)
        if not m:
            return None
        if m.group(3) and not (s.startswith("roll") or s.endswith(("roll", " at"))):
            return None
        c = m.group(1) or m.group(2)
        if c:
            n = int(c) if c.isdigit() else _SMALL_TR.get(c, 1)
        if m.group(3):
            sides = int(m.group(3))
    try:
        vals = roll_dice(n, sides)
    except DevToolError as e:
        return f"**Zar**\n\n{e}"
    label = f"{n} zar" + ("" if sides == 6 else f" (d{sides})")
    if n == 1:
        return f"**Zar atıldı** — {label}\n\n🎲 **{vals[0]}**"
    return (f"**Zar atıldı** — {label}\n\n🎲 " + " · ".join(f"**{v}**" for v in vals) +
            f"\n\nToplam: **{sum(vals)}**")


def _t_coin(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    tail = r"(?:\s+(?:at|atar\w*|firlat|oyna\w*|yap|lutfen|misin|musun|bakalim|hadi))*"
    ok = re.fullmatch(r"(?:(?:bir|hadi|bi)\s+)?yazi\s*(?:mi\s+)?tura(?:\s+mi)?" + tail, s) \
        or re.fullmatch(r"(?:(?:bir|hadi|bi)\s+)?(?:bozuk\s+|madeni\s+)?para\s+(?:at|atar\w*|firlat)"
                        r"(?:\s+(?:lutfen|misin|musun|bakalim|hadi))*", s) \
        or re.fullmatch(r"flip\s+a\s+coin|coin\s*flip|heads\s+or\s+tails|toss\s+a\s+coin", s)
    if not ok:
        return None
    return f"**Yazı tura** 🪙\n\nSonuç: **{coin_flip()}**"


# ============================================================== 7. JSON

_JSON_MSG = (
    ("Expecting property name enclosed in double quotes",
     "çift tırnak içinde bir anahtar (özellik adı) bekleniyordu"),
    ("Expecting value", "bir değer bekleniyordu"),
    ("Expecting ',' delimiter", "',' ayırıcısı bekleniyordu"),
    ("Expecting ':' delimiter", "':' ayırıcısı bekleniyordu"),
    ("Unterminated string starting at", "kapanmamış metin (string) — kapanış tırnağı yok"),
    ("Extra data", "geçerli JSON bittikten sonra fazladan veri var"),
    ("Invalid control character at",
     "metin içinde geçersiz kontrol karakteri (kaçışsız satır sonu ya da sekme)"),
    ("Invalid \\uXXXX escape", "geçersiz \\uXXXX kaçış dizisi"),
    ("Invalid \\escape", "geçersiz kaçış dizisi (ters bölü)"),
    ("Illegal trailing comma before end of object",
     "nesnenin sonunda fazladan virgül var (son elemandan sonra virgül olmaz)"),
    ("Illegal trailing comma before end of array",
     "dizinin sonunda fazladan virgül var (son elemandan sonra virgül olmaz)"),
)


class _JsonConstError(ValueError):
    pass


def _json_reject_const(name: str):
    raise _JsonConstError(name)


def _json_load(src: str, warnings: Optional[List[str]] = None):
    """Katı JSON okuma: NaN/Infinity reddedilir, yinelenen anahtarlar uyarı olur.

    Hata → DevToolError (satır, sütun ve Türkçe açıklama ile)."""
    def pairs_hook(pairs):
        seen = set()
        for k, _ in pairs:
            if k in seen and warnings is not None and len(warnings) < 5:
                warnings.append(f"yinelenen anahtar: `{k}` (son değer geçerli olur)")
            seen.add(k)
        return dict(pairs)

    try:
        return json.loads(src, parse_constant=_json_reject_const, object_pairs_hook=pairs_hook)
    except _JsonConstError as e:
        raise DevToolError(f"`{e}` JSON standardında yok (yalnızca JavaScript/Python kabul eder); "
                           f"sayı ya da null kullan.")
    except json.JSONDecodeError as e:
        msg = e.msg
        tr = next((t for en, t in _JSON_MSG if msg.startswith(en)), msg)
        lines = src.splitlines() or [""]
        ln = min(max(e.lineno, 1), len(lines))
        line = lines[ln - 1]
        col = max(e.colno, 1)
        start = max(0, col - 40)
        snippet = line[start:start + 80]
        caret = " " * (col - 1 - start) + "^"
        pre = f"{ln} | "
        ctx = f"```text\n{pre}{snippet}\n{' ' * len(pre)}{caret}\n```"
        hints = _json_hints(src)
        out = f"**Satır {e.lineno}, sütun {e.colno}:** {tr}.\n\n{ctx}"
        if hints:
            out += "\n" + "\n".join(f"- İpucu: {h}" for h in hints)
        raise DevToolError(out)
    except RecursionError:
        raise DevToolError("JSON çok derin iç içe (özyineleme sınırı aşıldı).")


def _json_hints(src: str) -> List[str]:
    h = []
    if re.search(r"'[^'\n]*'\s*:", src) or (src.count("'") >= 2 and '"' not in src):
        h.append("JSON'da anahtarlar ve metinler çift tırnakla (`\"`) yazılır; tek tırnak geçersizdir.")
    if re.search(r",\s*[}\]]", src):
        h.append("Son elemandan sonra virgül konmaz (`[1, 2,]` geçersiz).")
    if re.search(r"(?m)^\s*//|/\*", src):
        h.append("JSON yorum satırı (`//`, `/* */`) desteklemez.")
    if re.search(r"[{,]\s*[A-Za-z_]\w*\s*:", src):
        h.append("Anahtarlar tırnaksız olamaz: `{\"ad\": 1}` biçiminde yaz.")
    if re.search(r"\b(?:True|False|None)\b", src):
        h.append("JSON'da `true`, `false`, `null` küçük harflidir (Python'daki True/False/None değil).")
    return h


def json_pretty(src: str, indent: int = 2, sort_keys: bool = False) -> str:
    """JSON'u girintili yazar (UTF-8 karakterler korunur). Hatalıysa DevToolError."""
    obj = _json_load(src)
    return json.dumps(obj, indent=indent, ensure_ascii=False, sort_keys=sort_keys)


def json_minify(src: str) -> str:
    """JSON'u tek satıra sıkıştırır."""
    obj = _json_load(src)
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def _json_summary(obj) -> str:
    def depth(o, d=1):
        if isinstance(o, dict) and o:
            return max(depth(v, d + 1) for v in o.values())
        if isinstance(o, list) and o:
            return max(depth(v, d + 1) for v in o)
        return d
    if isinstance(obj, dict):
        kind = f"nesne, {len(obj)} anahtar"
    elif isinstance(obj, list):
        kind = f"dizi, {len(obj)} eleman"
    elif isinstance(obj, str):
        kind = "metin"
    elif isinstance(obj, bool):
        kind = "mantıksal değer"
    elif obj is None:
        kind = "null"
    else:
        kind = "sayı"
    try:
        d = depth(obj)
    except RecursionError:
        d = 0
    return f"{kind}, derinlik {d}" if isinstance(obj, (dict, list)) else kind


_JSON_ACT = re.compile(r"^(?:bicimlendir\w*|bicimle\w*|formatla\w*|format|guzellestir\w*|duzenle\w*|"
                       r"girintile\w*|pretty\w*|beautify|prettify|dogrula\w*|kontrol\w*|validate|"
                       r"denetle\w*|gecerli\w*|kucult\w*|minify|sikistir\w*|lint|tek|satir\w*|"
                       r"hatasi|hatayi|hata|bul|neresi|nerede|incele|check|parse|coz\w*|oku)$")
_JSON_FILL = {"bu", "su", "sunu", "bunu", "metni", "veriyi", "lutfen", "et", "yap", "mi", "mu",
              "misin", "musun", "kodu", "kodunu", "verisi", "verisini", "icin", "ve", "ile", "the",
              "this", "bana", "ver", "goster"}


def _json_cmd(raw: str, lo: str) -> Optional[Tuple[str, str]]:
    def classify(words: List[str]) -> Optional[str]:
        has_json, act = False, ""
        for w in words:
            if re.match(r"^json(?:u|i|un|in|da|de|a|e|ı|daki)?$", w):
                has_json = True
            elif _JSON_ACT.match(w):
                if re.match(r"kucult|minify|sikistir|tek|satir", w):
                    act = "min"
                elif re.match(r"dogrula|kontrol|validate|denetle|gecerli|lint|check|hata|bul|nere|incele", w):
                    act = act or "check"
                else:
                    act = act or "pretty"
            elif w in _JSON_FILL:
                continue
            else:
                return None
        return (act or "pretty") if has_json else None

    cs = _colon_split(raw, lo, allow_newline=True)
    if cs:
        hw = _jwords(cs[0])
        if 1 <= len(hw) <= 7:
            a = classify(hw)
            if a:
                return a, cs[1]
    m = re.match(r"^\s*((?:\S+\s+){0,4}?\S+)\s*(?=[\[{])", lo)
    if m:
        hw = _jwords(m.group(1))
        if 1 <= len(hw) <= 5:
            a = classify(hw)
            if a:
                return a, _unwrap(raw[m.end():])
    return None


def _t_json(raw: str, lo: str) -> Optional[str]:
    if "json" not in lo:
        return None
    r = _json_cmd(raw, lo)
    if not r:
        return None
    act, payload = r
    if not payload.strip():
        return "**JSON aracı**\n\nJSON metni boş. Örnek: `json biçimlendir: {\"a\": 1, \"b\": [1, 2]}`"
    warns: List[str] = []
    try:
        obj = _json_load(payload, warns)
    except DevToolError as e:
        return f"**JSON geçersiz ✗**\n\n{e}"
    summary = _json_summary(obj)
    if act == "min":
        out = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        title = f"**JSON küçültüldü** ({summary}; {len(payload)} → {len(out)} karakter)"
        lang = "json"
    else:
        out = json.dumps(obj, ensure_ascii=False, indent=2)
        title = (f"**JSON geçerli ✓** ({summary})" if act == "check"
                 else f"**JSON biçimlendirildi** ({summary}) — geçerli ✓")
        lang = "json"
    trunc = ""
    if len(out) > 20000:
        out = out[:20000]
        trunc = "\n_(çıktı 20.000 karakterde kesildi)_"
    text = f"{title}\n\n```{lang}\n{out}\n```{trunc}"
    if warns:
        text += "\n" + "\n".join(f"- Uyarı: {w}" for w in warns)
    return text


# ============================================================== 8. regex testi

_RE_MSG = (
    ("missing ), unterminated subpattern", "kapanmamış grup — `)` eksik"),
    ("unbalanced parenthesis", "eşi olmayan `)` — fazladan kapanış parantezi"),
    ("nothing to repeat", "tekrarlanacak bir şey yok (`*`, `+`, `?` ya da `{n}` boşta kalmış)"),
    ("multiple repeat", "art arda niceleyici (ör. `a**`); gerekiyorsa `(?:a*)*` yerine tek niceleyici kullan"),
    ("unterminated character set", "kapanmamış karakter kümesi — `]` eksik"),
    ("bad escape", "geçersiz kaçış dizisi"),
    ("bad character range", "geçersiz karakter aralığı (ör. `[z-a]`: başlangıç sondan büyük)"),
    ("look-behind requires fixed-width pattern", "geriye bakış (lookbehind) sabit genişlikte olmalı"),
    ("unknown extension", "bilinmeyen grup uzantısı `(?...)`"),
    ("missing group name", "grup adı eksik"),
    ("bad character in group name", "grup adında geçersiz karakter"),
    ("redefinition of group name", "aynı grup adı iki kez tanımlanmış"),
    ("unknown group name", "tanımsız grup adına başvuru"),
    ("invalid group reference", "geçersiz grup başvurusu (o numarada grup yok)"),
    ("global flags not at the start of the expression", "genel bayraklar (`(?i)` gibi) desenin başında olmalı"),
    ("min repeat greater than max repeat", "`{m,n}` içinde m, n'den büyük"),
    ("missing :", "`(?` sonrası eksik"),
    ("unexpected end of pattern", "desen beklenmedik biçimde bitti"),
)

_REDOS = re.compile(r"\((?:[^()\\]|\\.)*[+*}](?:[^()\\]|\\.)*\)\s*(?:[+*]|\{\d*,)")


def _re_error_tr(e: "re.error") -> str:
    msg = getattr(e, "msg", str(e))
    tr = next((t for en, t in _RE_MSG if msg.startswith(en)), None)
    pos = getattr(e, "pos", None)
    where = f" (konum {pos})" if pos is not None else ""
    if tr:
        return f"{tr}{where}. _Python iletisi: {msg}_"
    return f"{msg}{where}"


def regex_test(pattern: str, text: str, flags: int = 0, max_list: int = 20) -> Dict[str, object]:
    """Deseni metinde dener.

    Döner: {'fullmatch': bool, 'first': {'span','text','groups','named'} | None,
            'all': [(span, metin), ...] (en çok max_list), 'count': int, 'groups': int}."""
    if len(pattern) > 1000:
        raise DevToolError("Desen çok uzun (en fazla 1000 karakter).")
    if len(text) > 20000:
        raise DevToolError("Metin çok uzun (en fazla 20.000 karakter).")
    try:
        rx = re.compile(pattern, flags)
    except re.error as e:
        raise DevToolError("Geçersiz desen: " + _re_error_tr(e))
    if _REDOS.search(pattern) and len(text) > 20:
        raise DevToolError(
            "Bu desende iç içe niceleyici var (ör. `(a+)+`); 20 karakterden uzun metinde "
            "**felaket geri izleme** (ReDoS) ile dakikalarca takılabilir, bu yüzden çalıştırmadım. "
            "İç grubu sadeleştir (`(a+)+` → `a+`) ya da daha kısa bir metinle dene.")
    first = rx.search(text)
    allm: List[Tuple[Tuple[int, int], str]] = []
    count = 0
    for m in rx.finditer(text):
        count += 1
        if len(allm) < max_list:
            allm.append((m.span(), m.group(0)))
        if count >= 10000:
            break
    fi = None
    if first:
        fi = {"span": first.span(), "text": first.group(0), "groups": first.groups(),
              "named": first.groupdict()}
    return {"fullmatch": rx.fullmatch(text) is not None, "first": fi, "all": allm,
            "count": count, "groups": rx.groups}


def _show(s: Optional[str], limit: int = 80) -> str:
    if s is None:
        return "_(eşleşmedi)_"
    if s == "":
        return "_(boş)_"
    t = s if len(s) <= limit else s[:limit - 1] + "…"
    t = t.replace("\n", "⏎")
    if "`" in t:
        return "``" + t + "``" if not t.endswith("`") else "`` " + t + " ``"
    return f"`{t}`"


_RE_TEXT_SPLIT = re.compile(r"\s(?:metin|text|string|girdi|input|icinde|test\s+metni|ornek)\s*:\s?", re.I)


def _t_regex(raw: str, lo: str) -> Optional[str]:
    cs = _colon_split(raw, lo, allow_newline=False, max_head=40)
    if not cs:
        return None
    hw = _jwords(cs[0])
    allowed = re.compile(r"^(?:regex\w*|regexp|re|desen|duzenli|ifade\w*|test\w*|dene|kontrol|pattern|"
                         r"python|js|javascript)$")
    if not hw or not any(re.match(r"regex|regexp|desen|duzenli", w) for w in hw) or len(hw) > 4:
        return None
    if not all(allowed.match(w) for w in hw) or (("python" in hw or "js" in hw or "javascript" in hw)
                                                 and not any(w.startswith("regex") for w in hw)):
        return None
    body = raw[raw.find(":") + 1:]
    m = _RE_TEXT_SPLIT.search(_fl(body))
    if m:
        pat, txt = body[:m.start()].strip(), body[m.end():]
        txt = _unwrap(txt) if txt.strip() else ""
    else:
        pat, txt = body.strip(), None
    if len(pat) >= 2 and pat[0] == pat[-1] == "`":
        pat = pat[1:-1]
    flags = 0
    fm = re.fullmatch(r"/(.+)/([imsxau]*)", pat, re.S)
    if fm:
        pat = fm.group(1)
        for ch in fm.group(2):
            flags |= {"i": re.I, "m": re.M, "s": re.S, "x": re.X, "a": re.A, "u": 0}[ch]
    if not pat:
        return "**Regex testi**\n\nDesen boş. Örnek: `regex: ^a.*z$ metin: abcz`"
    try:
        compiled = re.compile(pat, flags)
    except re.error as e:
        return f"**Regex testi** — desen {_show(pat)}\n\n**Geçersiz desen:** {_re_error_tr(e)}"
    if txt is None:
        return (f"**Regex testi** — desen {_show(pat)} geçerli ✓ ({compiled.groups} yakalama grubu)."
                f"\n\nDenemek için metin ekle: `regex: {pat} metin: örnek metin`")
    try:
        r = regex_test(pat, txt, flags)
    except DevToolError as e:
        return f"**Regex testi** — desen {_show(pat)}\n\n{e}"
    lines = [f"**Regex testi** — desen {_show(pat)}, metin {_show(txt, 60)}", ""]
    lines.append(f"- **Tam eşleşme (fullmatch):** {'evet ✓' if r['fullmatch'] else 'hayır ✗'}")
    fi = r["first"]
    if fi:
        a, b = fi["span"]
        lines.append(f"- **İlk eşleşme (search):** {_show(fi['text'])} — konum {a}–{b}")
        if fi["groups"]:
            gs = ", ".join(f"{i}: {_show(g)}" for i, g in enumerate(fi["groups"], 1))
            lines.append(f"- **Gruplar:** {gs}")
        if fi["named"]:
            ns = ", ".join(f"`{k}` = {_show(v)}" for k, v in fi["named"].items())
            lines.append(f"- **Adlı gruplar:** {ns}")
        cnt = r["count"]
        more = "" if cnt <= len(r["all"]) else f" (ilk {len(r['all'])} gösteriliyor)"
        lines.append(f"- **Tüm eşleşmeler ({cnt}{'+' if cnt >= 10000 else ''}):** "
                     + ", ".join(_show(t, 40) for _, t in r["all"]) + more)
    else:
        lines.append("- **Eşleşme yok.** Desen metnin hiçbir yerinde bulunmadı.")
    if flags:
        names = [n for f, n in ((re.I, "IGNORECASE"), (re.M, "MULTILINE"), (re.S, "DOTALL"),
                                (re.X, "VERBOSE"), (re.A, "ASCII")) if flags & f]
        lines.append(f"\n_Bayraklar: {', '.join(names)}_")
    lines.append("\n_Python `re` motoru kullanıldı (JavaScript/PCRE ile küçük farklar olabilir)._")
    return "\n".join(lines)


# ============================================================== 9. birim çevirme

# birim → (tür, temele çarpan, gösterim adı). Temel: m, kg, bayt, s, m/s. Sıcaklık ayrı.
UNITS: Dict[str, Tuple[str, float, str]] = {
    "nm": ("uzunluk", 1e-9, "nm"), "um": ("uzunluk", 1e-6, "µm"), "mm": ("uzunluk", 1e-3, "mm"),
    "cm": ("uzunluk", 1e-2, "cm"), "dm": ("uzunluk", 0.1, "dm"), "m": ("uzunluk", 1.0, "m"),
    "km": ("uzunluk", 1000.0, "km"), "in": ("uzunluk", 0.0254, "inç"), "ft": ("uzunluk", 0.3048, "ft"),
    "yd": ("uzunluk", 0.9144, "yd"), "mi": ("uzunluk", 1609.344, "mil"),
    "nmi": ("uzunluk", 1852.0, "deniz mili"),
    "mg": ("kütle", 1e-6, "mg"), "g": ("kütle", 1e-3, "g"), "kg": ("kütle", 1.0, "kg"),
    "t": ("kütle", 1000.0, "ton"), "lb": ("kütle", 0.45359237, "lb"),
    "oz": ("kütle", 0.028349523125, "oz"), "st": ("kütle", 6.35029318, "stone"),
    "bit": ("veri", 0.125, "bit"), "B": ("veri", 1.0, "bayt"),
    "kbit": ("veri", 125.0, "kilobit"), "Mbit": ("veri", 125000.0, "megabit"),
    "Gbit": ("veri", 1.25e8, "gigabit"),
    "KB": ("veri", 1e3, "KB"), "MB": ("veri", 1e6, "MB"), "GB": ("veri", 1e9, "GB"),
    "TB": ("veri", 1e12, "TB"), "PB": ("veri", 1e15, "PB"),
    "KiB": ("veri", 1024.0, "KiB"), "MiB": ("veri", 1024.0 ** 2, "MiB"),
    "GiB": ("veri", 1024.0 ** 3, "GiB"), "TiB": ("veri", 1024.0 ** 4, "TiB"),
    "PiB": ("veri", 1024.0 ** 5, "PiB"),
    "ns": ("zaman", 1e-9, "ns"), "us": ("zaman", 1e-6, "µs"), "ms": ("zaman", 1e-3, "ms"),
    "s": ("zaman", 1.0, "sn"), "min": ("zaman", 60.0, "dk"), "h": ("zaman", 3600.0, "saat"),
    "d": ("zaman", 86400.0, "gün"), "wk": ("zaman", 604800.0, "hafta"),
    "yr": ("zaman", 31536000.0, "yıl"),
    "m/s": ("hız", 1.0, "m/s"), "km/h": ("hız", 1000.0 / 3600.0, "km/sa"),
    "km/s": ("hız", 1000.0, "km/s"), "mph": ("hız", 0.44704, "mph"),
    "kn": ("hız", 1852.0 / 3600.0, "knot"), "ft/s": ("hız", 0.3048, "ft/s"),
    "C": ("sıcaklık", 1.0, "°C"), "F": ("sıcaklık", 1.0, "°F"), "K": ("sıcaklık", 1.0, "K"),
}

_UNIT_ALIASES: Dict[str, str] = {}


def _ua(key: str, *names: str) -> None:
    for n in names:
        _UNIT_ALIASES[n] = key


_ua("nm", "nanometre", "nanometer", "nanometers", "nanometres")
_ua("um", "um", "µm", "μm", "mikron", "mikrometre", "micrometer", "micrometre", "micron")
_ua("mm", "mm", "milimetre", "millimeter", "millimetre", "millimeters", "millimetres")
_ua("cm", "cm", "santim", "santimetre", "centimeter", "centimetre", "centimeters", "centimetres")
_ua("dm", "dm", "desimetre", "decimeter", "decimetre")
_ua("m", "m", "metre", "meter", "meters", "metres", "mt")
_ua("km", "km", "kilometre", "kilometer", "kilometers", "kilometres")
_ua("in", "inc", "inch", "inches", "pus", "parmak")
_ua("ft", "ft", "feet", "foot", "fit", "ayak")
_ua("yd", "yd", "yard", "yards", "yarda")
_ua("mi", "mil", "mile", "miles", "mi", "karamili")
_ua("nmi", "nmi", "denizmili", "nautical")
_ua("mg", "mg", "miligram", "milligram", "milligrams", "miligramm")
_ua("g", "g", "gr", "gram", "grams", "gramme")
_ua("kg", "kg", "kilo", "kilogram", "kilograms", "kilogramme", "kgs")
_ua("t", "ton", "tons", "tonne", "tonnes", "metrikton")
_ua("lb", "lb", "lbs", "pound", "pounds", "libre", "paund")
_ua("oz", "oz", "ounce", "ounces", "ons")
_ua("st", "stone", "stones")
_ua("bit", "bit", "bits")
_ua("B", "byte", "bytes", "bayt")
_ua("kbit", "kbit", "kilobit", "kilobits", "kb/bit")
_ua("Mbit", "mbit", "megabit", "megabits")
_ua("Gbit", "gbit", "gigabit", "gigabits")
_ua("KB", "kb", "kilobyte", "kilobytes", "kilobayt", "kbyte")
_ua("MB", "mb", "megabyte", "megabytes", "megabayt", "mbyte")
_ua("GB", "gb", "gigabyte", "gigabytes", "gigabayt", "gbyte")
_ua("TB", "tb", "terabyte", "terabytes", "terabayt")
_ua("PB", "pb", "petabyte", "petabytes", "petabayt")
_ua("KiB", "kib", "kibibyte", "kibibytes")
_ua("MiB", "mib", "mebibyte", "mebibytes")
_ua("GiB", "gib", "gibibyte", "gibibytes")
_ua("TiB", "tib", "tebibyte", "tebibytes")
_ua("PiB", "pib", "pebibyte", "pebibytes")
_ua("ns", "ns", "nanosaniye", "nanosecond", "nanoseconds")
_ua("us", "us", "µs", "μs", "mikrosaniye", "microsecond", "microseconds")
_ua("ms", "ms", "msn", "milisaniye", "millisecond", "milliseconds")
_ua("s", "s", "sn", "sec", "secs", "saniye", "second", "seconds")
_ua("min", "dk", "dak", "dakika", "min", "mins", "minute", "minutes")
_ua("h", "sa", "saat", "h", "hr", "hrs", "hour", "hours")
_ua("d", "gun", "day", "days")
_ua("wk", "hafta", "week", "weeks", "wk")
_ua("yr", "yil", "year", "years", "yr")
_ua("m/s", "m/s", "m/sn", "mps", "metre/saniye", "meter/second", "metre/sn")
_ua("km/h", "km/sa", "km/saat", "km/h", "kmh", "kph", "km/st", "kilometre/saat", "kilometer/hour",
    "kmsa")
_ua("km/s", "km/s", "km/sn", "kilometre/saniye")
_ua("mph", "mph", "mil/saat", "mi/h", "mil/sa", "mile/hour", "miles/hour")
_ua("kn", "knot", "knots", "kn", "kt", "dugum", "denizmili/saat")
_ua("ft/s", "ft/s", "fps/ft", "feet/second")
_ua("C", "c", "°c", "celsius", "santigrat", "derece", "℃", "degc", "derecec")
_ua("F", "f", "°f", "fahrenheit", "fahrenhayt", "℉", "degf", "derecef")
_ua("K", "k", "kelvin", "°k")

_UNIT_PHRASES = (
    (r"deniz mili\s*/\s*saat|deniz mili saat", "denizmili/saat"), (r"deniz mil\w*", "denizmili"),
    (r"kara mil\w*", "karamili"),
    (r"nautical miles?", "nautical"), (r"metrik ton", "metrikton"),
    (r"(?:derece|degrees?)\s+(?:celsius|santigrat|c)\b", "°c"),
    (r"(?:derece|degrees?)\s+(?:fahrenheit|fahrenhayt|f)\b", "°f"),
    (r"kilometre\s+saat\w*", "km/h"), (r"mil(?:es)?\s+per\s+hour", "mph"),
    (r"km\s+per\s+hour", "km/h"), (r"meters?\s+per\s+second", "m/s"),
    (r"°\s+([cfk])\b", r"°\1"),
)
_TR_UNIT_SUFFIX = ("dir", "dur", "tir", "tur", "yi", "yu", "ye", "ya", "den", "dan", "ten", "tan",
                   "e", "a", "i", "u", "ya")


def _unit_key(tok: str) -> Optional[Tuple[str, str]]:
    """'kilometreyi' → ('km', 'yi') · 'mile' → ('mi', '') · bilinmiyorsa None."""
    t = tok.strip(".,;!?")
    if "'" in t:
        stem, _, suf = t.partition("'")
        k = _UNIT_ALIASES.get(stem)
        return (k, suf) if k else None
    if t in _UNIT_ALIASES:
        return _UNIT_ALIASES[t], ""
    for suf in _TR_UNIT_SUFFIX:
        if t.endswith(suf) and len(t) - len(suf) >= 2:
            k = _UNIT_ALIASES.get(t[:-len(suf)])
            if k and len(t[:-len(suf)]) >= 3:
                return k, suf
    return None


def convert_unit(value: float, src: str, dst: str) -> float:
    """value birimini dönüştürür. src/dst: UNITS anahtarı ya da takma ad ('km', 'mil', '°F')."""
    def key(u: str) -> str:
        if u in UNITS:
            return u
        k = _UNIT_ALIASES.get(_fl(u).strip())
        if not k:
            raise DevToolError(f"Bilinmeyen birim: {u}")
        return k
    a, b = key(src), key(dst)
    ca, cb = UNITS[a][0], UNITS[b][0]
    if ca != cb:
        raise DevToolError(f"Farklı türde birimler çevrilemez: {UNITS[a][2]} ({ca}) → {UNITS[b][2]} ({cb}).")
    if ca == "sıcaklık":
        c = {"C": value, "F": (value - 32.0) * 5.0 / 9.0, "K": value - 273.15}[a]
        if c < -273.15 - 1e-9:
            raise DevToolError("Mutlak sıfırın (-273,15 °C) altında sıcaklık olmaz.")
        return {"C": c, "F": c * 9.0 / 5.0 + 32.0, "K": c + 273.15}[b]
    return value * UNITS[a][1] / UNITS[b][1]


_UNIT_CONNECT = {"kac", "kactir", "to", "in", "into", "=", "->", "→", "ne", "kadar", "esittir",
                 "is", "how", "many", "much", "eder", "yapar", "?", "in"}
_UNIT_TRAIL = {"cevir", "donustur", "convert", "eder", "yapar", "cinsinden", "olarak", "kac",
               "lutfen", "misin", "musun", "hesapla", "nedir", "olur", "ediyor", "yapiyor"}


def _parse_unit_query(lo: str) -> Optional[Tuple[float, str, str, str]]:
    s = lo
    for pat, rep in _UNIT_PHRASES:
        s = re.sub(pat, rep, s)
    s = re.sub(r"\s*/\s*", "/", s)
    s = s.replace("’", "'").replace("‘", "'")
    s = re.sub(r"(\d)\s*(°)", r"\1 \2", s)
    s = re.sub(r"(\d)([a-zµμ℃℉])", r"\1 \2", s)
    s = re.sub(r"[?!]+", " ", s).strip().rstrip(".")
    toks = s.split()
    if not 2 <= len(toks) <= 9:
        return None
    i = 0
    vtxt = "1"
    if re.fullmatch(r"[-+−]?\d+(?:[.,]\d+)*(?:'\w+)?", toks[0]):
        vtxt = toks[0].split("'")[0]
        i = 1
    elif toks[0] in ("bir", "one", "a", "an"):
        i = 1
    elif toks[0] in ("yarim", "half"):
        vtxt, i = "0,5", 1
    if i >= len(toks):
        return None
    u1 = _unit_key(toks[i])
    if not u1:
        return None
    i += 1
    conn = []
    while i < len(toks) and toks[i] in _UNIT_CONNECT and toks[i] not in ("eder", "yapar"):
        conn.append(toks[i])
        i += 1
    if i >= len(toks):
        return None
    u2 = _unit_key(toks[i])
    if not u2:
        return None
    i += 1
    trail = toks[i:]
    if any(t not in _UNIT_TRAIL for t in trail):
        return None
    has_kac = "kac" in conn or "kac" in trail or "kactir" in conn
    explicit = bool(conn) or any(t in ("cevir", "donustur", "convert", "cinsinden", "olarak") for t in trail) \
        or u2[1] in ("e", "a", "ye", "ya", "dir", "dur", "tir", "tur")
    if not explicit:
        if u2[0] == "mi" or toks[i - 1] in ("mi", "m", "s", "h", "c", "f", "k", "g", "in"):
            return None             # 'X km mi' gibi soru eki karışmasın
    if i - 1 == 1 and vtxt == "1" and not re.match(r"\d", toks[0]) and toks[0] not in ("bir", "one", "a", "an", "yarim", "half"):
        if not has_kac:
            return None              # sayısız biçim yalnızca 'mil kaç km'
    if toks[0] in ("a", "an") and "how" not in conn and "in" not in conn and "to" not in conn:
        return None
    try:
        v = parse_number(vtxt)
    except DevToolError:
        return None
    return float(v), u1[0], u2[0], vtxt


def _humanize_seconds(sec: float) -> str:
    if sec < 60 or sec != sec:
        return ""
    total = int(round(sec))
    parts = []
    for name, size in (("yıl", 31536000), ("gün", 86400), ("saat", 3600), ("dakika", 60), ("saniye", 1)):
        q, total = divmod(total, size)
        if q:
            parts.append(f"{q} {name}")
    return " ".join(parts[:4])


def _t_units(raw: str, lo: str) -> Optional[str]:
    q = _parse_unit_query(lo)
    if not q:
        return None
    v, a, b, vtxt = q
    cat = UNITS[a][0]
    try:
        r = convert_unit(v, a, b)
    except DevToolError as e:
        return f"**Birim çevirme**\n\n{e}"
    na, nb = UNITS[a][2], UNITS[b][2]
    shown_v = fmt_tr(parse_number(vtxt) if vtxt else v)
    paras = [f"**Birim çevirme** ({cat})", f"{shown_v} {na} = **{fmt_tr(r)} {nb}**"]
    notes = []
    if cat == "sıcaklık":
        formula = {("C", "F"): "°F = °C × 9/5 + 32", ("F", "C"): "°C = (°F − 32) × 5/9",
                   ("C", "K"): "K = °C + 273,15", ("K", "C"): "°C = K − 273,15",
                   ("F", "K"): "K = (°F − 32) × 5/9 + 273,15",
                   ("K", "F"): "°F = (K − 273,15) × 9/5 + 32"}.get((a, b))
        if formula:
            notes.append(f"Formül: {formula}")
    elif a != b and v != 1 and "yr" not in (a, b):
        notes.append(f"1 {na} = {fmt_tr(UNITS[a][1] / UNITS[b][1])} {nb}")
    if cat == "zaman" and b not in ("s", "ms", "us", "ns"):
        hz = _humanize_seconds(v * UNITS[a][1])
        if hz and abs(r - round(r)) > 1e-9:
            paras.append(f"= {hz}")
    if cat == "veri" and a in ("KB", "MB", "GB", "TB", "PB") and b in ("KB", "MB", "GB", "TB", "PB"):
        ai, bi = a[0] + "iB", b[0] + "iB"
        r2 = v * UNITS[ai][1] / UNITS[bi][1]
        paras.append(f"İkili (1024 tabanlı, Windows'un gösterdiği) yorumla: {shown_v} {ai} = "
                     f"**{fmt_tr(r2)} {bi}**")
        notes.append("SI: 1 KB = 1000 bayt · ikili: 1 KiB = 1024 bayt")
    if "yr" in (a, b):
        notes.append("1 yıl = 365 gün alındı")
    if "t" in (a, b):
        notes.append("ton = metrik ton (1000 kg)")
    if notes:
        paras.append("_" + " · ".join(notes) + "_")
    return "\n\n".join(paras)


# ============================================================== 10. zaman damgası ve tarihler

_TR_DAYS = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")
_TR_MONTHS = ("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül",
              "Ekim", "Kasım", "Aralık")
_MONTH_KEYS = {
    "ocak": 1, "subat": 2, "mart": 3, "nisan": 4, "mayis": 5, "haziran": 6, "temmuz": 7,
    "agustos": 8, "eylul": 9, "ekim": 10, "kasim": 11, "aralik": 12,
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6, "july": 7,
    "august": 8, "september": 9, "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "sept": 9,
    "oct": 10, "nov": 11, "dec": 12,
}
_MONTH_RX = "|".join(sorted(_MONTH_KEYS, key=len, reverse=True))
_TZ_TR = _dt.timezone(_dt.timedelta(hours=3))

_DATE_RX = (r"(?:(?P<y1>\d{4})[-/.](?P<m1>\d{1,2})[-/.](?P<d1>\d{1,2})"
            r"|(?P<d2>\d{1,2})[./-](?P<m2>\d{1,2})[./-](?P<y2>\d{4})"
            r"|(?P<d3>\d{1,2})\s+(?P<mn>" + _MONTH_RX + r")\w*\s+(?P<y3>\d{4})"
            r"|(?P<rel>bugun|yarin|dun|today|tomorrow|yesterday))")
_DATE_RE = re.compile(r"(?<![\d.])" + _DATE_RX + r"(?![\d])")


def weekday_tr(d: _dt.date) -> str:
    """Türkçe gün adı: date(2025,10,29) → 'Çarşamba'."""
    return _TR_DAYS[d.weekday()]


def fmt_date_tr(d: _dt.date) -> str:
    """'29 Ekim 2025, Çarşamba'."""
    return f"{d.day} {_TR_MONTHS[d.month - 1]} {d.year}, {weekday_tr(d)}"


def parse_date(s: str, today: Optional[_dt.date] = None) -> Optional[_dt.date]:
    """'2025-10-29', '29.10.2025', '29 Ekim 2025', 'bugün' → date; tanınmazsa None.

    Geçersiz tarih (ör. 2025-02-30) → DevToolError."""
    m = _DATE_RE.search(_fl(s).replace("'", " "))
    if not m:
        return None
    return _date_from_match(m, today)


def _date_from_match(m: "re.Match", today: Optional[_dt.date] = None) -> _dt.date:
    today = today or _dt.date.today()
    g = m.groupdict()
    if g.get("rel"):
        off = {"bugun": 0, "today": 0, "yarin": 1, "tomorrow": 1, "dun": -1, "yesterday": -1}[g["rel"]]
        return today + _dt.timedelta(days=off)
    if g.get("y1"):
        y, mo, d = int(g["y1"]), int(g["m1"]), int(g["d1"])
    elif g.get("y2"):
        y, mo, d = int(g["y2"]), int(g["m2"]), int(g["d2"])
    else:
        y, mo, d = int(g["y3"]), _MONTH_KEYS[g["mn"]], int(g["d3"])
    try:
        return _dt.date(y, mo, d)
    except ValueError:
        raise DevToolError(f"Geçersiz tarih: {d:02d}.{mo:02d}.{y} (böyle bir gün yok).")


def days_between(a: _dt.date, b: _dt.date) -> int:
    """b − a gün sayısı (a'dan b'ye; ters sıradaysa negatif)."""
    return (b - a).days


def add_days(base: _dt.date, n: int) -> _dt.date:
    """Tarihe n gün ekler (negatif = geri)."""
    try:
        return base + _dt.timedelta(days=n)
    except OverflowError:
        raise DevToolError("Sonuç 1–9999 yılları dışında kalıyor.")


def add_months(base: _dt.date, n: int) -> _dt.date:
    """Tarihe n ay ekler; ayın son gününü aşarsa son güne kırpar (31 Ocak + 1 ay → 28/29 Şubat)."""
    total = base.year * 12 + (base.month - 1) + n
    y, m = divmod(total, 12)
    if not 1 <= y <= 9999:
        raise DevToolError("Sonuç 1–9999 yılları dışında kalıyor.")
    d = min(base.day, calendar.monthrange(y, m + 1)[1])
    return _dt.date(y, m + 1, d)


def is_leap(y: int) -> bool:
    """Gregoryen artık yıl: 4'e bölünür; 100'e bölünüyorsa 400'e de bölünmeli."""
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)


def timestamp_info(ts: float) -> Dict[str, str]:
    """Unix zaman damgası (saniye) → {'utc','tr','iso','weekday'} metinleri."""
    try:
        u = _dt.datetime(1970, 1, 1, tzinfo=_dt.timezone.utc) + _dt.timedelta(seconds=ts)
    except OverflowError:
        raise DevToolError("Zaman damgası 1–9999 yılları dışında.")
    t = u.astimezone(_TZ_TR)
    return {"utc": u.strftime("%Y-%m-%d %H:%M:%S") + " UTC",
            "tr": t.strftime("%d.%m.%Y %H:%M:%S") + " (UTC+3, Türkiye'nin 2016'dan beri sabit saati)",
            "iso": u.isoformat().replace("+00:00", "Z"),
            "weekday": weekday_tr(t.date()),
            "weekday_utc": weekday_tr(u.date())}


def date_to_timestamp(d: _dt.datetime, utc_offset_hours: float = 0.0) -> int:
    """Tarih-saat → Unix zaman damgası (varsayılan UTC kabul edilir)."""
    tz = _dt.timezone(_dt.timedelta(hours=utc_offset_hours))
    if d.tzinfo is None:
        d = d.replace(tzinfo=tz)
    return int((d - _dt.datetime(1970, 1, 1, tzinfo=_dt.timezone.utc)).total_seconds())


def _julian_note(d: _dt.date) -> str:
    if d < _dt.date(1582, 10, 15):
        return ("\n\n_Not: Gregoryen takvim 15 Ekim 1582'de başladı; daha eski tarihler geriye doğru "
                "(proleptik) hesaplandı. O dönemin belgelerindeki Jülyen tarihleri farklıdır._")
    return ""


_TS_WORDS = r"(?:timestamp\w*|unix\w*|epoch\w*|zaman\s+damgas\w*|unix\s+zaman\w*|posix)"


def _t_dates(raw: str, lo: str, today: Optional[_dt.date] = None,
             now: Optional[float] = None) -> Optional[str]:
    s = _nx(raw)
    today = today or _dt.date.today()

    # --- şimdiki zaman damgası
    if re.fullmatch(r"(?:(?:simdi|simdiki|su\s+anki|su\s+an|guncel|current|now|anlik)\s+)+" + _TS_WORDS +
                    r"(?:\s+(?:nedir|ne|kac|ver|goster|lutfen))*|" + _TS_WORDS +
                    r"\s+(?:simdi|now|su\s+an|nedir\s+simdi)(?:\s+(?:nedir|ne|kac))?|"
                    r"(?:unix\s+time|epoch\s+time)\s+now", s):
        t = time.time() if now is None else now
        info = timestamp_info(int(t))
        return (f"**Şu anki Unix zaman damgası**\n\n- Saniye: **{int(t)}**\n"
                f"- Milisaniye: `{int(t * 1000)}`\n- {info['utc']}\n- {info['tr']}")

    # --- sayı → tarih
    m = re.fullmatch(r"(?:" + _TS_WORDS + r"\s*:?\s*)?(-?\d{1,16})(?:\s+(?:ms|milisaniye|sn|saniye))?"
                     r"(?:\s+" + _TS_WORDS + r")?(?:\s+(?:ms|milisaniye))?(?:\s+(?:tarihe\s+cevir|cevir|"
                     r"nedir|ne|hangi\s+tarih|tarihi|tarih|kac|to\s+date|date|donustur))*", s)
    if m and re.search(_TS_WORDS, s):
        raw_n = int(m.group(1))
        ms = bool(re.search(r"\b(?:ms|milisaniye)\b", s)) or abs(raw_n) >= 10 ** 11
        sec = raw_n / 1000.0 if ms else float(raw_n)
        try:
            info = timestamp_info(sec)
        except DevToolError as e:
            return f"**Unix zaman damgası**\n\n{e}"
        unit = "milisaniye" if ms else "saniye"
        return (f"**Unix zaman damgası** — `{raw_n}` ({unit})\n\n- **{info['utc']}** "
                f"({info['weekday_utc']})\n- {info['tr']}, {info['weekday']}\n- ISO 8601: `{info['iso']}`")

    # --- artık yıl
    m = re.fullmatch(r"(\d{1,4})\s+(?:yili\s+|senesi\s+)?(?:artik|leap)\s+(?:yil|year)\w*(?:\s+(?:mi|mu|midir|mi\s+degil\s+mi))?"
                     r"|is\s+(\d{1,4})\s+a\s+leap\s+year", s)
    if m:
        y = int(m.group(1) or m.group(2))
        if not 1 <= y <= 9999:
            return None
        ok = is_leap(y)
        why = ("4'e bölünüyor" + (", 100'e bölünüyor ama 400'e de bölünüyor" if y % 100 == 0 else
                                  ", 100'e bölünmüyor")) if ok else (
            "4'e bölünmüyor" if y % 4 else "4'e bölünüyor ama 100'e bölünüp 400'e bölünmüyor")
        return (f"**Artık yıl kontrolü** — {y}: **{'Evet, artık yıl' if ok else 'Hayır, artık yıl değil'}**"
                f"\n\n{y} {why}. Şubat {'29' if ok else '28'} gün, yıl {'366' if ok else '365'} gün.")

    dates = list(_DATE_RE.finditer(s))
    # --- iki tarih arası
    if len(dates) == 2 and re.search(r"\b(?:arasi\w*|arasinda\w*|ile|and|between|from|to|-|fark\w*|kac\s+gun|"
                                     r"kac\s+hafta|kac\s+ay|kac\s+yil|ne\s+kadar|days?)\b|\s-\s", s):
        rest = _DATE_RE.sub(" ", s)
        if not _all_words_match(rest.strip() or "ile", r"ile|ve|and|between|from|to|-|–|arasi\w*|"
                                r"arasinda\w*|kac|gun|gunu|hafta|ay|yil|var|vardir|fark\w*|ne|kadar|"
                                r"how|many|days?|weeks?|is|there|are|tarih\w*|den|dan|ten|tan|e|a|"
                                r"ye|ya|itibaren|kadar|gecti|gecmis|sure\w*|zaman|hesapla|lutfen|"
                                r"nedir|tarihleri|tarihler|dahil"):
            return None
        try:
            d1, d2 = (_date_from_match(x, today) for x in dates)
        except DevToolError as e:
            return f"**Tarih hesaplama**\n\n{e}"
        n = days_between(d1, d2)
        an = abs(n)
        w, rd = divmod(an, 7)
        lines = [f"**Tarih farkı** — {fmt_date_tr(d1)} → {fmt_date_tr(d2)}", "",
                 f"Aradaki fark: **{an} gün**" + (" (ikinci tarih daha önce)" if n < 0 else "")]
        if an >= 7:
            lines.append(f"- = {w} hafta" + (f" {rd} gün" if rd else ""))
        lo_d, hi_d = (d1, d2) if n >= 0 else (d2, d1)
        months = (hi_d.year - lo_d.year) * 12 + hi_d.month - lo_d.month
        if hi_d.day < lo_d.day:
            months -= 1
        if months >= 1:
            y, mo = divmod(months, 12)
            anchor = add_months(lo_d, months)
            extra = (hi_d - anchor).days
            parts = ([f"{y} yıl"] if y else []) + ([f"{mo} ay"] if mo else []) + ([f"{extra} gün"] if extra else [])
            lines.append(f"- = {' '.join(parts)}")
        lines.append(f"- İki uç gün de sayılırsa: {an + 1} gün")
        lines.append(f"- = {fmt_tr(an * 24)} saat")
        return "\n".join(lines) + _julian_note(min(d1, d2))

    # --- tarih + N gün/hafta/ay/yıl sonra/önce
    m = re.fullmatch(r"(?:(?P<base>.+?)\s+(?:tarihinden|tarihten|den|dan|ten|tan|itibaren|from|after)?\s*)?"
                     r"(?P<n>\d{1,6}|bir|iki|uc|dort|bes|on)\s+(?P<u>gun|hafta|ay|yil|days?|weeks?|months?|years?)"
                     r"\s+(?P<dir>sonra\w*|once\w*|ileri|geri|later|after|ago|before|from\s+now|sonraki|evvel)"
                     r"(?:\s+(?:hangi\s+gun\w*|ne\s+zaman|hangi\s+tarih\w*|tarih\w*|ne|nedir|olur|"
                     r"gunlerden\s+ne|hangi\s+gune\s+denk\s+gel\w*|denk\s+gel\w*|ne\s+olur|kac))*", s)
    if m:
        base_txt = (m.group("base") or "").strip()
        if base_txt:
            bm = _DATE_RE.fullmatch(base_txt.replace("bugunden", "bugun").replace("bugune", "bugun"))
            if not bm:
                bm2 = re.fullmatch(r"(bugun|today|yarin|dun)(?:den|dan|e|a)?", base_txt)
                if not bm2:
                    bm = _DATE_RE.fullmatch(re.sub(r"(?:den|dan|ten|tan|tarihinden|tarihten)$", "", base_txt).strip())
                    if not bm:
                        return None
                else:
                    bm = _DATE_RE.fullmatch(bm2.group(1))
            try:
                base = _date_from_match(bm, today)
            except DevToolError as e:
                return f"**Tarih hesaplama**\n\n{e}"
        else:
            base = today
        nn = m.group("n")
        n = int(nn) if nn.isdigit() else _SMALL_TR.get(nn, 1)
        u = m.group("u")
        back = bool(re.match(r"once|geri|ago|before|evvel", m.group("dir")))
        sign = -1 if back else 1
        try:
            if u.startswith(("gun", "day")):
                res = add_days(base, sign * n)
                unit = "gün"
            elif u.startswith(("hafta", "week")):
                res = add_days(base, sign * 7 * n)
                unit = "hafta"
            elif u.startswith(("ay", "month")):
                res = add_months(base, sign * n)
                unit = "ay"
            else:
                res = add_months(base, sign * 12 * n)
                unit = "yıl"
        except DevToolError as e:
            return f"**Tarih hesaplama**\n\n{e}"
        base_name = "Bugünden" if (base == today and not base_txt) or base_txt.startswith(("bugun", "today")) \
            else f"{fmt_date_tr(base)} tarihinden"
        txt = (f"**Tarih hesaplama** — {base_name} {n} {unit} {'önce' if back else 'sonra'}\n\n"
               f"**{fmt_date_tr(res)}** (`{res.isoformat()}`)")
        if unit in ("ay", "yıl") and res.day != base.day:
            txt += "\n\n_Hedef ayda o gün olmadığı için ayın son gününe kırpıldı._"
        return txt + _julian_note(res)

    # --- tek tarih: hangi gün / kaç gün kaldı / timestamp
    if len(dates) == 1:
        dm = dates[0]
        rest = (s[:dm.start()] + " " + s[dm.end():]).strip()
        try:
            if re.fullmatch(r"(?:tarihi\s+|tarih\s+)?(?:hangi\s+gun\w*|haftanin\s+hangi\s+gunu\w*|"
                            r"gunlerden\s+ne\w*|ne\s+gunu\w*|hangi\s+gune\s+denk\s+gel\w*|"
                            r"which\s+day|what\s+day|day\s+of\s+(?:the\s+)?week)"
                            r"(?:\s+(?:idi|di|dir|olur|oluyor|mi|nedir|ydi|is\s+it|was\s+it|is))*", rest):
                if dm.group("rel") in ("bugun", "today") and "gunlerden" in rest:
                    return None        # 'bugün günlerden ne' → mevcut motorun tarih/saat yanıtı
                d = _date_from_match(dm, today)
                if dm.group("rel") and d == today and not re.search(r"\d", s):
                    return (f"**Bugün:** {fmt_date_tr(d)}")
                return f"**Hangi gün?** — {fmt_date_tr(d)}\n\n**{weekday_tr(d)}**" + _julian_note(d)
            if re.fullmatch(r"(?:e|a|ye|ya|ne|na|tarihine)?\s*(?:kac\s+gun\s+(?:var|kaldi|kaldi\s+mi|gecti)"
                            r"(?:\s+(?:mi|nedir))?|ne\s+kadar\s+(?:var|kaldi)|how\s+many\s+days\s+(?:until|to|left))",
                            rest) and not dm.group("rel"):
                d = _date_from_match(dm, today)
                n = days_between(today, d)
                if n > 0:
                    return (f"**Kalan gün** — {fmt_date_tr(d)}\n\nBugünden itibaren **{n} gün** var "
                            f"({n // 7} hafta {n % 7} gün).")
                if n == 0:
                    return f"**Kalan gün** — {fmt_date_tr(d)}\n\nO tarih **bugün**."
                return f"**Kalan gün** — {fmt_date_tr(d)}\n\nO tarih **{-n} gün önceydi**."
            mts = re.fullmatch(r"(?:(\d{1,2}):(\d{2})(?::(\d{2}))?\s*)?(?:utc\s*)?" + _TS_WORDS +
                               r"(?:\s+(?:nedir|ne|kac|degeri|cevir|olarak|karsiligi))*", rest)
            if mts and not dm.group("rel"):
                d = _date_from_match(dm, today)
                hh, mm_, ss = int(mts.group(1) or 0), int(mts.group(2) or 0), int(mts.group(3) or 0)
                if hh > 23 or mm_ > 59 or ss > 59:
                    return "**Unix zaman damgası**\n\nGeçersiz saat."
                dt0 = _dt.datetime(d.year, d.month, d.day, hh, mm_, ss)
                tu = date_to_timestamp(dt0, 0)
                tt = date_to_timestamp(dt0, 3)
                return (f"**Tarih → Unix zaman damgası** — {fmt_date_tr(d)} {hh:02d}:{mm_:02d}:{ss:02d}\n\n"
                        f"- UTC kabul edilirse: **{tu}**\n- Türkiye saati (UTC+3) kabul edilirse: **{tt}**")
        except DevToolError as e:
            return f"**Tarih hesaplama**\n\n{e}"
    return None


# ============================================================== 11. renkler

CSS_COLORS: Dict[str, str] = {
    "black": "#000000", "white": "#FFFFFF", "red": "#FF0000", "green": "#008000",
    "lime": "#00FF00", "blue": "#0000FF", "yellow": "#FFFF00", "cyan": "#00FFFF",
    "aqua": "#00FFFF", "magenta": "#FF00FF", "fuchsia": "#FF00FF", "gray": "#808080",
    "grey": "#808080", "silver": "#C0C0C0", "maroon": "#800000", "olive": "#808000",
    "navy": "#000080", "purple": "#800080", "teal": "#008080", "orange": "#FFA500",
    "pink": "#FFC0CB", "brown": "#A52A2A", "gold": "#FFD700", "indigo": "#4B0082",
    "violet": "#EE82EE", "tomato": "#FF6347", "coral": "#FF7F50", "salmon": "#FA8072",
    "khaki": "#F0E68C", "crimson": "#DC143C", "turquoise": "#40E0D0", "beige": "#F5F5DC",
    "lavender": "#E6E6FA", "chocolate": "#D2691E", "tan": "#D2B48C", "orchid": "#DA70D6",
    "plum": "#DDA0DD", "skyblue": "#87CEEB", "steelblue": "#4682B4", "slategray": "#708090",
    "darkgreen": "#006400", "darkblue": "#00008B", "darkred": "#8B0000", "lightgray": "#D3D3D3",
    "lightblue": "#ADD8E6", "lightgreen": "#90EE90", "darkorange": "#FF8C00", "hotpink": "#FF69B4",
    "deeppink": "#FF1493", "royalblue": "#4169E1", "dodgerblue": "#1E90FF", "forestgreen": "#228B22",
    "seagreen": "#2E8B57", "mintcream": "#F5FFFA", "ivory": "#FFFFF0", "wheat": "#F5DEB3",
    "sienna": "#A0522D", "peru": "#CD853F", "firebrick": "#B22222", "goldenrod": "#DAA520",
    "rebeccapurple": "#663399", "dimgray": "#696969", "darkgray": "#A9A9A9",
}
_TR_COLORS: Dict[str, str] = {
    "kirmizi": "red", "mavi": "blue", "yesil": "green", "sari": "yellow", "siyah": "black",
    "beyaz": "white", "turuncu": "orange", "mor": "purple", "pembe": "pink",
    "kahverengi": "brown", "kahve": "brown", "gri": "gray", "lacivert": "navy", "bordo": "maroon",
    "turkuaz": "turquoise", "altin": "gold", "altin sarisi": "gold", "gumus": "silver",
    "bej": "beige", "camgobegi": "cyan", "fusya": "fuchsia", "zeytin yesili": "olive",
    "civit mavisi": "indigo", "civit": "indigo", "gok mavisi": "skyblue", "acik mavi": "lightblue",
    "koyu mavi": "darkblue", "acik yesil": "lightgreen", "koyu yesil": "darkgreen",
    "koyu kirmizi": "darkred", "acik gri": "lightgray", "mercan": "coral",
    "somon": "salmon", "cikolata": "chocolate", "orkide": "orchid", "menekse": "violet",
    "lavanta": "lavender", "fildisi": "ivory", "kizil": "crimson",
    "deniz yesili": "seagreen", "orman yesili": "forestgreen",
    "koyu turuncu": "darkorange", "domates kirmizisi": "tomato",
}


def _clamp(v: float, lo_: float, hi: float) -> float:
    return max(lo_, min(hi, v))


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """(255, 136, 0) → '#FF8800'."""
    return "#%02X%02X%02X" % (int(r), int(g), int(b))


def rgb_to_hsl(r: int, g: int, b: int) -> Tuple[int, int, int]:
    """RGB (0-255) → HSL (derece, %, %) yuvarlanmış."""
    h, l_, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    return int(round(h * 360)) % 360, int(round(s * 100)), int(round(l_ * 100))


def hsl_to_rgb(h: float, s: float, l_: float) -> Tuple[int, int, int]:
    """HSL (derece, %, %) → RGB (0-255)."""
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, _clamp(l_, 0, 100) / 100.0, _clamp(s, 0, 100) / 100.0)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def parse_color(s: str) -> Tuple[int, int, int, Optional[float]]:
    """'#f80', '#ff8800', '#ff880080', 'rgb(255,136,0)', 'rgba(..)', 'hsl(32,100%,50%)',
    'orange', 'turuncu' → (r, g, b, alfa|None). Tanınmazsa DevToolError."""
    t = _fl(s.strip())
    m = re.fullmatch(r"#?([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", t)
    if m and (t.startswith("#") or len(m.group(1)) in (6, 8)):
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        a = int(h[6:8], 16) / 255.0 if len(h) == 8 else None
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a
    m = re.fullmatch(r"rgba?\s*\(?\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})"
                     r"(?:\s*[,/]\s*([\d.]+%?))?\s*\)?", t)
    if m:
        r, g, b = (int(m.group(i)) for i in (1, 2, 3))
        if max(r, g, b) > 255:
            raise DevToolError("RGB bileşenleri 0 ile 255 arasında olmalı.")
        a = None
        if m.group(4):
            av = m.group(4)
            a = float(av[:-1]) / 100.0 if av.endswith("%") else float(av)
            a = _clamp(a, 0.0, 1.0)
        return r, g, b, a
    m = re.fullmatch(r"hsla?\s*\(?\s*(-?[\d.]+)(?:deg)?\s*[, ]\s*([\d.]+)%?\s*[, ]\s*([\d.]+)%?"
                     r"(?:\s*[,/]\s*([\d.]+%?))?\s*\)?", t)
    if m:
        h, s_, l_ = float(m.group(1)), float(m.group(2)), float(m.group(3))
        if s_ > 100 or l_ > 100:
            raise DevToolError("HSL doygunluk ve açıklık değerleri 0–100 % arasında olmalı.")
        r, g, b = hsl_to_rgb(h, s_, l_)
        a = None
        if m.group(4):
            av = m.group(4)
            a = _clamp(float(av[:-1]) / 100.0 if av.endswith("%") else float(av), 0.0, 1.0)
        return r, g, b, a
    name = re.sub(r"\s+", " ", t)
    if name in _TR_COLORS:
        name = _TR_COLORS[name]
    key = name.replace(" ", "")
    if key in CSS_COLORS:
        h = CSS_COLORS[key]
        return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), None
    raise DevToolError(f"Renk tanınmadı: {s}")


def _nearest_css(r: int, g: int, b: int) -> Tuple[str, float]:
    best, bd = "", 1e9
    for n, h in CSS_COLORS.items():
        if n in ("grey", "aqua", "fuchsia"):
            continue
        rr, gg, bb = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
        # kaba algısal ağırlıklı uzaklık ("redmean")
        rm = (r + rr) / 2.0
        d = math.sqrt((2 + rm / 256) * (r - rr) ** 2 + 4 * (g - gg) ** 2 + (2 + (255 - rm) / 256) * (b - bb) ** 2)
        if d < bd:
            best, bd = n, d
    return best, bd


def _rel_lum(r: int, g: int, b: int) -> float:
    def ch(c: int) -> float:
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def color_info(s: str) -> Dict[str, object]:
    """Renk bilgisi: hex, rgb, hsl, css adı (birebir), en yakın css adı, okunur yazı rengi."""
    r, g, b, a = parse_color(s)
    hx = rgb_to_hex(r, g, b)
    exact = [n for n, h in CSS_COLORS.items() if h == hx and n not in ("grey", "aqua", "fuchsia")]
    near, dist = _nearest_css(r, g, b)
    lum = _rel_lum(r, g, b)
    c_black = (lum + 0.05) / 0.05
    c_white = 1.05 / (lum + 0.05)
    return {"rgb": (r, g, b), "alpha": a, "hex": hx, "hsl": rgb_to_hsl(r, g, b),
            "css": exact[0] if exact else None, "nearest": near,
            "text": "siyah" if c_black >= c_white else "beyaz",
            "contrast": round(max(c_black, c_white), 2)}


_COLOR_WORDS = (r"rgb\w*|rgba|hsl\w*|hsla|hex\w*|renk\w*|rengi\w*|rengin\w*|kodu\w*|kod|color|colour|"
                r"code|css|ne|nedir|hangi|cevir|donustur|to|in|of|olarak|karsiligi|degeri|degerleri|"
                r"the|what|is|ver|goster|lutfen|bana|icin|nin|in|un|nun|bu|su|degeri\w*")


def _t_color(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    target = None
    m = re.search(r"(?<![\w#])#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})\b", s)
    spec = None
    if m:
        spec = m.group(0)
        rest = (s[:m.start()] + " " + s[m.end():]).strip()
        if not rest and len(m.group(1)) not in (6, 8):
            return None
    else:
        m = re.search(r"\b(?:rgba?|hsla?)\s*\([^)]*\)|\b(?:rgba?|hsla?)\s+\d{1,3}(?:\s*[, ]\s*[\d.]+%?){2,3}", s)
        if m:
            spec = m.group(0)
            rest = (s[:m.start()] + " " + s[m.end():]).strip()
        else:
            # renk adı + renk kodu sözcüğü
            if not re.search(r"\b(?:hex\w*|rgb\w*|hsl\w*|renk\s+kod\w*|color\s+code|kodu|css)\b", s):
                return None
            names = sorted(list(_TR_COLORS) + list(CSS_COLORS), key=len, reverse=True)
            found = None
            for n in names:
                mm = re.search(r"(?<!\w)" + re.escape(n) + r"(?:nin|nun|in|un|ın|ün|n|i|u)?(?!\w)", s)
                if mm:
                    found = (n, mm)
                    break
            if not found:
                return None
            spec = found[0]
            rest = (s[:found[1].start()] + " " + s[found[1].end():]).strip()
    tm = re.search(r"\b(hex|rgb|hsl)\w*\b(?=[^#(]*$)", rest)
    if tm:
        target = tm.group(1)
    if rest and not _all_words_match(rest, _COLOR_WORDS):
        return None
    try:
        info = color_info(spec)
    except DevToolError as e:
        return f"**Renk dönüştürme**\n\n{e}"
    r, g, b = info["rgb"]
    h, sat, lig = info["hsl"]
    hx = info["hex"]
    a = info["alpha"]
    lines = [f"**Renk dönüştürme** — `{spec.strip()}`", ""]
    main = {"hex": f"`{hx}`", "rgb": f"`rgb({r}, {g}, {b})`", "hsl": f"`hsl({h}, {sat}%, {lig}%)`"}
    if target:
        lines += [f"Sonuç: **{main[target].strip('`')}**", ""]
    lines.append(f"- HEX: `{hx}`" + (f" · kısa: `#{hx[1]}{hx[3]}{hx[5]}`"
                                     if hx[1] == hx[2] and hx[3] == hx[4] and hx[5] == hx[6] else ""))
    lines.append(f"- RGB: `rgb({r}, {g}, {b})`")
    lines.append(f"- HSL: `hsl({h}, {sat}%, {lig}%)`")
    if a is not None:
        lines.append(f"- Alfa (saydamlık): `{a:.2f}` → `rgba({r}, {g}, {b}, {a:.2f})`")
    if info["css"]:
        lines.append(f"- CSS adı: `{info['css']}`")
    else:
        lines.append(f"- En yakın CSS adı: `{info['nearest']}` ({CSS_COLORS[info['nearest']]})")
    lines.append(f"- Bu zeminde okunur yazı rengi: **{info['text']}** (kontrast {fmt_tr(info['contrast'])}:1)")
    return "\n".join(lines)


# ============================================================== 12. HTTP durum kodları

# kod → (İngilizce ad, Türkçe anlam, tipik neden / çözüm)
HTTP_STATUS: Dict[int, Tuple[str, str, str]] = {
    100: ("Continue", "Devam", "İstemci `Expect: 100-continue` ile sordu; sunucu gövdenin gönderilmesini onaylıyor. Müdahale gerekmez."),
    101: ("Switching Protocols", "Protokol değiştiriliyor", "Sunucu `Upgrade` isteğini kabul etti (ör. WebSocket bağlantısı kuruluyor)."),
    102: ("Processing", "İşleniyor (WebDAV)", "İstek alındı, uzun sürüyor; son yanıt sonra gelecek. Günümüzde nadir."),
    103: ("Early Hints", "Erken ipuçları", "Son yanıttan önce `Link` başlıklarıyla ön yükleme ipucu gönderilir (performans)."),
    200: ("OK", "Başarılı", "İstek başarıyla işlendi; yanıt gövdesi istenen veridir."),
    201: ("Created", "Oluşturuldu", "Yeni kaynak oluşturuldu (çoğunlukla POST/PUT); `Location` başlığı yeni adresi verir."),
    202: ("Accepted", "Kabul edildi", "İstek kuyruğa alındı ama iş henüz bitmedi (asenkron işlem); durumu ayrıca sorgula."),
    203: ("Non-Authoritative Information", "Yetkili olmayan bilgi", "Yanıt, asıl sunucudan değil bir vekilden (proxy) değiştirilmiş olarak geldi."),
    204: ("No Content", "İçerik yok", "Başarılı ama gövde yok (ör. DELETE ya da kaydet işlemi). Gövde bekleyen istemci kodu hata verebilir."),
    205: ("Reset Content", "İçeriği sıfırla", "Başarılı; istemci formu/görünümü sıfırlamalı."),
    206: ("Partial Content", "Kısmi içerik", "`Range` isteğine parça yanıt: video akışı, kaldığı yerden devam eden indirme."),
    207: ("Multi-Status", "Çoklu durum (WebDAV)", "Birden çok kaynağın durumu XML gövdede ayrı ayrı bildirilir."),
    208: ("Already Reported", "Zaten raporlandı (WebDAV)", "Aynı üye daha önce listelendiği için tekrar edilmedi."),
    226: ("IM Used", "IM kullanıldı", "Sunucu, kaynağa delta kodlaması (instance manipulation) uyguladı. Nadir."),
    300: ("Multiple Choices", "Birden çok seçenek", "Kaynağın birden fazla temsili var; istemci birini seçmeli."),
    301: ("Moved Permanently", "Kalıcı olarak taşındı", "Kaynak kalıcı olarak `Location` adresine taşındı; arama motorları yeni adresi kaydeder. Tarayıcılar POST'u GET'e çevirebilir — yöntemi korumak için 308 kullan."),
    302: ("Found", "Bulundu (geçici yönlendirme)", "Kaynak geçici olarak başka adreste (`Location`). Kalıcı taşımada 301/308 kullan."),
    303: ("See Other", "Diğerine bak", "Sonuç başka adreste GET ile alınmalı; form gönderimi sonrası yönlendirme (POST/Redirect/GET deseni)."),
    304: ("Not Modified", "Değişmedi", "Önbellekteki kopya güncel (`If-None-Match` / `If-Modified-Since`); gövde gönderilmez. Hata değildir."),
    306: ("(Unused)", "Kullanılmıyor", "Eskiden 'Switch Proxy' idi; artık ayrılmış ve kullanılmıyor."),
    305: ("Use Proxy", "Vekil kullan (kullanımdan kalktı)", "Güvenlik nedeniyle kullanımdan kaldırıldı; tarayıcılar uygulamaz."),
    307: ("Temporary Redirect", "Geçici yönlendirme (yöntem korunur)", "302 gibi ama istek yöntemi ve gövdesi değişmeden yeni adrese gider."),
    308: ("Permanent Redirect", "Kalıcı yönlendirme (yöntem korunur)", "301 gibi ama POST yine POST olarak yönlendirilir."),
    400: ("Bad Request", "Hatalı istek", "İstek bozuk: geçersiz JSON/parametre, yanlış `Content-Type`, çok büyük çerez. Çözüm: gövdeyi ve parametreleri doğrula, API belgesindeki biçimle karşılaştır."),
    401: ("Unauthorized", "Kimlik doğrulanmadı", "Kimlik bilgisi yok ya da geçersiz (token süresi dolmuş, yanlış API anahtarı). Çözüm: giriş yap, `Authorization` başlığını ekle/yenile. (Adı 'Unauthorized' olsa da anlamı 'kimliğin doğrulanmadı'.)"),
    402: ("Payment Required", "Ödeme gerekli", "Standartta ileride kullanım için ayrılmış; bazı API'ler kota bitince ya da ödeme gerektiğinde döndürür."),
    403: ("Forbidden", "Yasak / erişim reddedildi", "Kim olduğun biliniyor ama yetkin yok: rol/izin eksik, IP engeli, WAF kuralı, sunucuda dosya izni. Yeniden giriş çoğu zaman çözmez; yetkileri ve sunucu izinlerini kontrol et."),
    404: ("Not Found", "Bulunamadı", "Adres yanlış yazılmış, kaynak silinmiş ya da rota tanımlı değil. Çözüm: URL'yi ve büyük/küçük harfi, sunucudaki rota tanımlarını, dosyanın gerçekten dağıtıldığını kontrol et."),
    405: ("Method Not Allowed", "Yönteme izin verilmiyor", "Uç bu HTTP yöntemini kabul etmiyor (ör. yalnız GET kabul eden adrese POST). `Allow` başlığı izinli yöntemleri listeler."),
    406: ("Not Acceptable", "Kabul edilemez", "`Accept` başlıklarına uygun bir temsil üretilemiyor (ör. yalnızca JSON varken XML istendi)."),
    407: ("Proxy Authentication Required", "Vekil kimlik doğrulaması gerekli", "Aradaki vekil sunucu (proxy) önce kimlik doğrulaması istiyor; vekil ayarlarını kontrol et."),
    408: ("Request Timeout", "İstek zaman aşımı", "İstemci isteği sunucunun beklediği sürede tamamlamadı (yavaş ağ, açık kalan bağlantı). Tekrar denemek çoğu zaman yeter."),
    409: ("Conflict", "Çakışma", "İstek kaynağın mevcut durumuyla çelişiyor: aynı kayıt zaten var, sürüm çakışması, eşzamanlı düzenleme."),
    410: ("Gone", "Kalıcı olarak kaldırıldı", "Kaynak bilerek ve kalıcı olarak kaldırıldı; geri gelmeyecek (404'ten farkı bu)."),
    411: ("Length Required", "Uzunluk gerekli", "Sunucu `Content-Length` başlığı istiyor."),
    412: ("Precondition Failed", "Önkoşul sağlanmadı", "`If-Match` / `If-Unmodified-Since` gibi koşullar tutmadı (kaynak bu arada değişmiş)."),
    413: ("Content Too Large", "İçerik çok büyük (Payload Too Large)", "Gövde sunucu sınırını aşıyor (ör. nginx `client_max_body_size`, PHP `upload_max_filesize`). Sınırı artır ya da dosyayı parçala."),
    414: ("URI Too Long", "Adres çok uzun", "URL sunucunun sınırını aşıyor; genelde GET ile çok veri gönderilmiştir — POST gövdesine taşı."),
    415: ("Unsupported Media Type", "Desteklenmeyen içerik türü", "`Content-Type` desteklenmiyor (ör. JSON bekleyen uca form verisi). Başlığı `application/json` yap."),
    416: ("Range Not Satisfiable", "İstenen aralık karşılanamıyor", "`Range` başlığındaki bayt aralığı dosyanın dışında."),
    417: ("Expectation Failed", "Beklenti karşılanamadı", "`Expect` başlığındaki beklenti karşılanamıyor."),
    418: ("I'm a teapot", "Ben bir çaydanlığım", "1998 tarihli 1 Nisan şakası (RFC 2324, HTCPCP); gerçek bir hata değildir. Bazı siteler bot engeli için kullanır."),
    421: ("Misdirected Request", "Yanlış yönlendirilmiş istek", "İstek bu yanıtı üretemeyen bir sunucuya gitti (HTTP/2 bağlantı yeniden kullanımı, TLS sertifikası/SNI uyuşmazlığı)."),
    422: ("Unprocessable Content", "İşlenemeyen içerik (Unprocessable Entity)", "Sözdizimi doğru ama anlamsal doğrulama başarısız: eksik zorunlu alan, geçersiz e-posta vb. Yanıttaki alan hatalarını oku."),
    423: ("Locked", "Kilitli (WebDAV)", "Kaynak kilitli; kilit kalkınca tekrar dene."),
    424: ("Failed Dependency", "Bağımlılık başarısız (WebDAV)", "Bu istek, başarısız olan başka bir isteğe bağlıydı."),
    425: ("Too Early", "Çok erken", "Sunucu, tekrar oynatılabilecek erken veriyi (TLS 1.3 0-RTT) işlemeyi reddetti."),
    426: ("Upgrade Required", "Yükseltme gerekli", "İstemci başka bir protokole geçmeli (`Upgrade` başlığına bak, ör. TLS)."),
    428: ("Precondition Required", "Önkoşul gerekli", "Kayıp güncellemeyi önlemek için sunucu koşullu istek (`If-Match`) istiyor."),
    429: ("Too Many Requests", "Çok fazla istek", "Hız sınırına (rate limit) takıldın. `Retry-After` başlığına uy, istekleri yavaşlat, üstel geri çekilme (exponential backoff) uygula."),
    431: ("Request Header Fields Too Large", "İstek başlıkları çok büyük", "Başlıklar (çoğunlukla çerezler) sunucu sınırını aşıyor; çerezleri temizle."),
    451: ("Unavailable For Legal Reasons", "Yasal nedenlerle erişilemez", "Kaynak yasal bir karar ya da sansür nedeniyle engellendi (kod, Fahrenheit 451'e gönderme)."),
    500: ("Internal Server Error", "Sunucu iç hatası", "Sunucu kodunda yakalanmamış bir hata oluştu. Çözüm: sunucu loglarındaki yığın izine (stack trace) bak; son dağıtımı, ortam değişkenlerini, veritabanı bağlantısını kontrol et."),
    501: ("Not Implemented", "Uygulanmamış", "Sunucu bu yöntemi/özelliği hiç desteklemiyor."),
    502: ("Bad Gateway", "Hatalı ağ geçidi", "Aradaki vekil/ağ geçidi (nginx, yük dengeleyici, Cloudflare) arkadaki uygulamadan geçersiz yanıt aldı ya da ona bağlanamadı: uygulama çökmüş/kapalı, yanlış port/adres. Çözüm: arka uç süreç çalışıyor mu, upstream adresi doğru mu, loglara bak."),
    503: ("Service Unavailable", "Hizmet kullanılamıyor", "Sunucu aşırı yüklü ya da bakımda; geçici bir durum. `Retry-After` başlığı ne zaman deneneceğini söyleyebilir."),
    504: ("Gateway Timeout", "Ağ geçidi zaman aşımı", "Vekil, arka uçtan zamanında yanıt alamadı (yavaş sorgu, kilitlenen iş). Çözüm: arka ucu hızlandır, uzun işleri kuyruğa al, gerekirse `proxy_read_timeout` değerini gözden geçir."),
    505: ("HTTP Version Not Supported", "HTTP sürümü desteklenmiyor", "Sunucu istekteki HTTP sürümünü desteklemiyor."),
    506: ("Variant Also Negotiates", "Varyant da müzakere ediyor", "Sunucunun içerik müzakeresi yapılandırması hatalı (döngüsel referans)."),
    507: ("Insufficient Storage", "Yetersiz depolama (WebDAV)", "Sunucuda isteği tamamlayacak yer kalmadı."),
    508: ("Loop Detected", "Döngü algılandı (WebDAV)", "İstek işlenirken sonsuz döngü bulundu."),
    510: ("Not Extended", "Genişletilmemiş", "İsteğin ek uzantılar içermesi gerekiyor (RFC 2774; artık tarihî)."),
    511: ("Network Authentication Required", "Ağ kimlik doğrulaması gerekli", "Ağa erişmek için önce giriş gerekiyor: otel/kafe Wi-Fi giriş sayfası (captive portal)."),
    # standart dışı ama sık görülenler
    499: ("Client Closed Request", "İstemci isteği kapattı (standart dışı, nginx)", "İstemci, sunucu yanıt vermeden bağlantıyı kapattı (sayfa kapatıldı, istemci zaman aşımı)."),
    520: ("Web Server Returned an Unknown Error", "Bilinmeyen sunucu hatası (standart dışı, Cloudflare)", "Kaynak sunucu Cloudflare'e boş ya da beklenmedik bir yanıt döndürdü."),
    521: ("Web Server Is Down", "Sunucu kapalı (standart dışı, Cloudflare)", "Cloudflare kaynak sunucuya bağlanamadı: sunucu kapalı ya da Cloudflare IP'lerini engelliyor."),
    522: ("Connection Timed Out", "Bağlantı zaman aşımı (standart dışı, Cloudflare)", "Cloudflare kaynak sunucuyla TCP bağlantısını kuramadı (aşırı yük, güvenlik duvarı)."),
    524: ("A Timeout Occurred", "Zaman aşımı (standart dışı, Cloudflare)", "Bağlantı kuruldu ama kaynak sunucu yanıtı zamanında (varsayılan 100 sn) vermedi."),
    525: ("SSL Handshake Failed", "SSL el sıkışması başarısız (standart dışı, Cloudflare)", "Cloudflare ile kaynak sunucu arasında TLS el sıkışması başarısız."),
    526: ("Invalid SSL Certificate", "Geçersiz SSL sertifikası (standart dışı, Cloudflare)", "Kaynak sunucunun sertifikası geçersiz (Full Strict modunda)."),
}

_HTTP_CLASS = {1: ("1xx", "Bilgilendirme", "istek alındı, işlem sürüyor"),
               2: ("2xx", "Başarı", "istek başarıyla alındı ve işlendi"),
               3: ("3xx", "Yönlendirme", "isteği tamamlamak için başka bir adrese gidilmeli"),
               4: ("4xx", "İstemci hatası", "sorun istekte: adres, kimlik, yetki ya da veri hatalı"),
               5: ("5xx", "Sunucu hatası", "istek geçerli ama sunucu işleyemedi")}


def http_status(code: int) -> Optional[Dict[str, str]]:
    """Kod bilgisi: {'code','name','tr','detail','class'}; bilinmiyorsa None."""
    if code in HTTP_STATUS:
        n, tr, det = HTTP_STATUS[code]
        c = _HTTP_CLASS.get(code // 100, ("?", "?", ""))
        return {"code": str(code), "name": n, "tr": tr, "detail": det, "class": f"{c[0]} {c[1]}"}
    return None


def _t_http(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    m = re.fullmatch(r"(?:http\s*)?([1-5])xx(?:\s+(?:hata\w*|kod\w*|durum\w*|status|ne|nedir|ne\s+demek|"
                     r"ne\s+anlama\s+gelir|anlami|codes?))*", s)
    if m:
        c = _HTTP_CLASS[int(m.group(1))]
        codes = [k for k in sorted(HTTP_STATUS) if k // 100 == int(m.group(1)) and k not in (499,) and k < 520]
        listing = ", ".join(f"{k} {HTTP_STATUS[k][0]}" for k in codes[:12])
        return (f"**HTTP {c[0]} — {c[1]}**\n\n{c[1]} sınıfı: {c[2]}.\n\nBu sınıftaki başlıca kodlar: {listing}.")
    hw = r"(?:http|https|status|durum|hata|error|kod)"
    pats = (
        r"(?:http|https)\s*(?:durum\s*)?(?:kodu?\s*)?(?:status\s*)?(?:code\s*)?(\d{3})(?:\s+(?:hata\w*|kod\w*))?",
        r"(?:status|durum)\s*(?:kodu?|code)?\s*(\d{3})",
        r"(?:hata|error)\s*(?:kodu?|code)?\s*(\d{3})",
        r"(\d{3})\s+(?:http|https)(?:\s+(?:status|durum|hata\w*|kod\w*|code|error))*",
        r"(\d{3})\s+(?:status|durum)\s*(?:kodu?|code)?",
        r"(\d{3})\s+(?:hata\w*|error|kodu|code)(?:\s+(?:kodu|code))?",
        r"(\d{3})",
    )
    tail = (r"(?:\s+(?:ne\s+demek\w*|nedir|ne\s+anlama\s+gel\w*|anlami\w*|ne|neden\w*|nasil\s+cozulur|"
            r"nasil\s+duzeltilir|cozumu|cozum|alıyorum|aliyorum|veriyor|verdi|aldim|hatasi|hatası|"
            r"meaning|mean|means|what\s+is|not\s+found|bad\s+gateway|forbidden|unauthorized|ok|"
            r"sebebi|nedeni|ne\s+yapmaliyim|icin|ile|karsilasiyorum|aliyorum\s+neden|"
            r"what\s+does\s+it\s+mean|kodu|anlam\w*))*")
    for i, p in enumerate(pats):
        m = re.fullmatch(p + tail, s)
        if not m:
            m = re.fullmatch(r"(?:what\s+is\s+|what\s+does\s+)?(?:http\s+)?" + p + r"(?:\s+mean)?", s)
        if m:
            code = int(m.group(1))
            if i == len(pats) - 1:
                # çıplak sayı + soru: yalnızca 4xx/5xx ya da 'ne demek' gibi açık soru
                named = code in HTTP_STATUS and fold(HTTP_STATUS[code][0]) in fold(s)
                if not named and not re.search(r"ne\s+demek|nedir|ne\s+anlama|anlami|hatasi|meaning|mean", s):
                    return None
                if code // 100 not in (4, 5) and not re.search(r"ne\s+demek|ne\s+anlama|anlami", s):
                    return None
            info = http_status(code)
            if not info:
                if i == len(pats) - 1 or not re.search(hw, s):
                    return None
                cl = _HTTP_CLASS.get(code // 100)
                if not cl:
                    return f"**HTTP {code}**\n\nGeçerli HTTP durum kodları 100–599 arasındadır."
                return (f"**HTTP {code}** — standart listede yok.\n\n{cl[0]} sınıfı ({cl[1]}): {cl[2]}. "
                        f"Sunucuya ya da servise özgü bir kod olabilir.")
            return (f"**HTTP {code} {info['name']}** — {info['tr']}\n\n"
                    f"- Sınıf: {info['class']}\n- {info['detail']}")
    return None


# ============================================================== 13. portlar

# (port, protokol, servis, açıklama)
PORTS: List[Tuple[int, str, str, str]] = [
    (20, "TCP", "FTP (veri)", "FTP aktif kip veri kanalı"),
    (21, "TCP", "FTP (kontrol)", "Dosya aktarımı (şifresiz; SFTP/FTPS tercih et)"),
    (22, "TCP", "SSH / SFTP / SCP", "Güvenli uzak kabuk ve dosya aktarımı"),
    (23, "TCP", "Telnet", "Şifresiz uzak terminal (güvensiz, SSH kullan)"),
    (25, "TCP", "SMTP", "Sunucular arası e-posta aktarımı"),
    (53, "TCP/UDP", "DNS", "Alan adı çözümleme (sorgular çoğunlukla UDP)"),
    (67, "UDP", "DHCP (sunucu)", "IP adresi dağıtımı — sunucu tarafı"),
    (68, "UDP", "DHCP (istemci)", "IP adresi dağıtımı — istemci tarafı"),
    (69, "UDP", "TFTP", "Basit dosya aktarımı (ağdan önyükleme)"),
    (80, "TCP", "HTTP", "Şifresiz web"),
    (110, "TCP", "POP3", "E-posta alma (şifresiz)"),
    (123, "UDP", "NTP", "Saat eşitleme"),
    (135, "TCP", "MS RPC", "Windows uzak yordam çağrısı uç eşleyicisi"),
    (137, "UDP", "NetBIOS ad hizmeti", "Eski Windows ağ adlandırma"),
    (138, "UDP", "NetBIOS datagram", "Eski Windows ağ hizmeti"),
    (139, "TCP", "NetBIOS oturum", "Eski Windows dosya paylaşımı (SMB over NetBIOS)"),
    (143, "TCP", "IMAP", "E-posta erişimi (şifresiz)"),
    (161, "UDP", "SNMP", "Ağ cihazı izleme"),
    (162, "UDP", "SNMP Trap", "SNMP uyarı bildirimleri"),
    (179, "TCP", "BGP", "İnternet yönlendirme protokolü"),
    (389, "TCP", "LDAP", "Dizin hizmeti (Active Directory)"),
    (443, "TCP", "HTTPS", "TLS ile şifreli web (HTTP/3 ise UDP 443)"),
    (445, "TCP", "SMB", "Windows dosya/yazıcı paylaşımı"),
    (465, "TCP", "SMTPS", "TLS ile e-posta gönderimi (örtük TLS)"),
    (514, "UDP", "Syslog", "Sistem günlüklerini ağ üzerinden toplama"),
    (587, "TCP", "SMTP Submission", "İstemciden e-posta gönderimi (STARTTLS)"),
    (636, "TCP", "LDAPS", "TLS ile LDAP"),
    (853, "TCP", "DNS over TLS", "Şifreli DNS (DoT)"),
    (873, "TCP", "rsync", "Dosya eşitleme daemon'u"),
    (993, "TCP", "IMAPS", "TLS ile IMAP"),
    (995, "TCP", "POP3S", "TLS ile POP3"),
    (1080, "TCP", "SOCKS", "SOCKS vekil sunucu"),
    (1194, "UDP", "OpenVPN", "OpenVPN varsayılanı (TCP de olabilir)"),
    (1433, "TCP", "Microsoft SQL Server", "MSSQL veritabanı"),
    (1521, "TCP", "Oracle DB", "Oracle veritabanı dinleyicisi"),
    (1883, "TCP", "MQTT", "IoT mesajlaşma (TLS ile 8883)"),
    (2049, "TCP/UDP", "NFS", "Ağ dosya sistemi"),
    (2375, "TCP", "Docker API", "Docker daemon (şifresiz — dışarı açma!)"),
    (2376, "TCP", "Docker API (TLS)", "TLS ile Docker daemon"),
    (2379, "TCP", "etcd", "etcd istemci API'si (Kubernetes durumu)"),
    (3000, "TCP", "Geliştirme sunucusu / Grafana", "Node.js/React/Express geliştirme sunucuları ve Grafana varsayılanı"),
    (3306, "TCP", "MySQL / MariaDB", "MySQL ve MariaDB veritabanı"),
    (3389, "TCP/UDP", "RDP", "Windows Uzak Masaüstü"),
    (3478, "UDP/TCP", "STUN / TURN", "WebRTC NAT geçişi"),
    (5000, "TCP", "Flask geliştirme sunucusu", "Flask varsayılanı (macOS'ta AirPlay de kullanır)"),
    (5060, "UDP/TCP", "SIP", "VoIP sinyalleşme (TLS ile 5061)"),
    (5173, "TCP", "Vite", "Vite geliştirme sunucusu"),
    (5432, "TCP", "PostgreSQL", "PostgreSQL veritabanı"),
    (5672, "TCP", "AMQP (RabbitMQ)", "RabbitMQ mesaj kuyruğu (yönetim paneli 15672)"),
    (5900, "TCP", "VNC", "Uzak masaüstü (VNC)"),
    (6379, "TCP", "Redis", "Redis anahtar-değer deposu"),
    (6443, "TCP", "Kubernetes API", "Kubernetes API sunucusu"),
    (8000, "TCP", "Django / geliştirme HTTP", "Django `runserver` ve `python -m http.server` varsayılanı"),
    (8080, "TCP", "HTTP alternatif", "Vekil sunucular, Tomcat, geliştirme sunucuları"),
    (8443, "TCP", "HTTPS alternatif", "Alternatif HTTPS (Tomcat vb.)"),
    (8888, "TCP", "Jupyter", "Jupyter Notebook varsayılanı"),
    (9090, "TCP", "Prometheus", "Prometheus izleme"),
    (9092, "TCP", "Kafka", "Apache Kafka aracısı"),
    (9200, "TCP", "Elasticsearch", "Elasticsearch REST API"),
    (9418, "TCP", "Git", "git:// protokolü"),
    (11211, "TCP", "Memcached", "Memcached önbellek"),
    (15672, "TCP", "RabbitMQ yönetim", "RabbitMQ web yönetim paneli"),
    (19132, "UDP", "Minecraft Bedrock", "Minecraft Bedrock sunucusu"),
    (25565, "TCP", "Minecraft Java", "Minecraft Java sunucusu"),
    (27017, "TCP", "MongoDB", "MongoDB veritabanı"),
    (51820, "UDP", "WireGuard", "WireGuard VPN varsayılanı"),
]

_SERVICE_ALIASES: Dict[str, List[int]] = {
    "ftp": [21, 20], "ssh": [22], "sftp": [22], "scp": [22], "telnet": [23], "smtp": [25, 587, 465],
    "dns": [53], "dhcp": [67, 68], "tftp": [69], "http": [80, 8080], "https": [443, 8443],
    "web": [80, 443], "pop3": [110, 995], "pop": [110, 995], "ntp": [123], "rpc": [135],
    "netbios": [137, 138, 139], "imap": [143, 993], "snmp": [161, 162], "bgp": [179],
    "ldap": [389, 636], "ldaps": [636], "smb": [445], "samba": [445], "smtps": [465],
    "syslog": [514], "rsync": [873], "imaps": [993], "pop3s": [995], "socks": [1080],
    "openvpn": [1194], "vpn": [1194, 51820], "mssql": [1433], "sql server": [1433],
    "sqlserver": [1433], "oracle": [1521], "mqtt": [1883], "nfs": [2049], "docker": [2375, 2376],
    "etcd": [2379], "grafana": [3000], "react": [3000], "node": [3000], "nodejs": [3000],
    "express": [3000], "mysql": [3306], "mariadb": [3306], "rdp": [3389],
    "uzak masaustu": [3389], "remote desktop": [3389], "stun": [3478], "turn": [3478],
    "flask": [5000], "sip": [5060], "vite": [5173], "postgres": [5432], "postgresql": [5432],
    "rabbitmq": [5672, 15672], "amqp": [5672], "vnc": [5900], "redis": [6379],
    "kubernetes": [6443], "k8s": [6443], "django": [8000], "tomcat": [8080], "jupyter": [8888],
    "prometheus": [9090], "kafka": [9092], "elasticsearch": [9200], "elastic": [9200],
    "git": [9418], "memcached": [11211], "minecraft": [25565, 19132], "minecraft bedrock": [19132],
    "bedrock": [19132], "mongodb": [27017], "mongo": [27017], "wireguard": [51820],
    "dot": [853], "dns over tls": [853],
}


_SERVICE_DISPLAY = {"grafana": "Grafana", "react": "React geliştirme sunucusu", "node": "Node.js geliştirme sunucusu",
                    "nodejs": "Node.js geliştirme sunucusu", "express": "Express", "web": "Web (HTTP/HTTPS)",
                    "vpn": "VPN", "mariadb": "MariaDB", "postgres": "PostgreSQL", "mongo": "MongoDB",
                    "uzak masaustu": "Uzak Masaüstü (RDP)", "remote desktop": "Uzak Masaüstü (RDP)",
                    "sql server": "SQL Server", "minecraft": "Minecraft", "tomcat": "Tomcat",
                    "elastic": "Elasticsearch", "k8s": "Kubernetes", "samba": "Samba (SMB)"}


def port_lookup(port: int) -> List[Tuple[int, str, str, str]]:
    """Port numarasına kayıtlı servisler."""
    return [p for p in PORTS if p[0] == port]


def service_ports(name: str) -> List[Tuple[int, str, str, str]]:
    """Servis adına göre portlar: 'mysql' → [(3306, 'TCP', ...)]."""
    key = _fl(name).strip()
    out = []
    for n in _SERVICE_ALIASES.get(key, []):
        out += port_lookup(n)
    return out


def _port_range(n: int) -> str:
    if n < 1024:
        return "iyi bilinen portlar (0–1023; Linux'ta dinlemek için yönetici yetkisi gerekir)"
    if n < 49152:
        return "kayıtlı portlar (1024–49151)"
    return "dinamik / geçici portlar (49152–65535; işletim sistemi istemci bağlantılarına atar)"


def _t_port(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    if not re.search(r"\bport(?:u|unu|un|ta|tan|a|lari|larini|lar|lari|numarasi|no|s)?\b", s):
        return None
    m = re.search(r"\b(\d{1,6})\b", s)
    fill = (r"port\w*|numara\w*|no|hangi|kac|kactir|nedir|ne|neyin|ne\s+icin|kullanilir|kullanir|"
            r"default|varsayilan|standart|olan|of|the|what|is|which|uses?|servis\w*|hizmet\w*|"
            r"protokol\w*|kim|icin|tcp|udp|acik|dinler|dinliyor|calisir|calisiyor|bu|lutfen|"
            r"degeri|var|mi|mu|in|un|nin|nun|i|u|si|su|hangisi|kullanan|kullaniyor")
    if m:
        n = int(m.group(1))
        rest = (s[:m.start()] + " " + s[m.end():]).strip()
        if not _all_words_match(rest, fill):
            return None
        if n > 65535:
            return f"**Port {n}**\n\nGeçersiz: port numaraları 0–65535 arasındadır (16 bit)."
        hits = port_lookup(n)
        if n == 0:
            return ("**Port 0**\n\nAyrılmış port numarasıdır; gerçek bir servis dinlemez. Programda 0 portuna "
                    "bağlanmak (`bind(('', 0))`) \"işletim sistemi boş bir port seçsin\" demektir.")
        if not hits:
            return (f"**Port {n}**\n\nBu port bilinen servis listemde yok. Aralık: {_port_range(n)}.\n\n"
                    f"_Bir makinede hangi programın dinlediğini görmek için: Windows'ta `netstat -ano | "
                    f"findstr :{n}`, Linux'ta `ss -ltnp | grep :{n}`._")
        lines = [f"**Port {n}**", ""]
        for p, proto, svc, desc in hits:
            lines.append(f"- **{svc}** ({proto}) — {desc}")
        lines.append(f"\n_Aralık: {_port_range(n)}._")
        return "\n".join(lines)
    # servis adı → port
    names = sorted(_SERVICE_ALIASES, key=len, reverse=True)
    for name in names:
        mm = re.search(r"(?<!\w)" + re.escape(name) + r"(?:in|nin|un|nun|i|u|e|a|da|de)?(?!\w)", s)
        if mm:
            rest = (s[:mm.start()] + " " + s[mm.end():]).strip()
            if not _all_words_match(rest, fill):
                return None
            hits = service_ports(name)
            if not hits:
                return None
            disp = _SERVICE_DISPLAY.get(name) or re.split(r" / | \(", hits[0][2])[0]
            lines = [f"**{disp} portu**", ""]
            for p, proto, svc, desc in hits:
                lines.append(f"- **{p}** ({proto}) — {svc}: {desc}")
            lines.append("\n_Varsayılan değerlerdir; yapılandırmada değiştirilebilir._")
            return "\n".join(lines)
    return None


# ============================================================== 14. ASCII / Unicode

_CTRL_NAMES = ("NUL", "SOH", "STX", "ETX", "EOT", "ENQ", "ACK", "BEL", "BS", "HT", "LF", "VT", "FF",
               "CR", "SO", "SI", "DLE", "DC1", "DC2", "DC3", "DC4", "NAK", "SYN", "ETB", "CAN", "EM",
               "SUB", "ESC", "FS", "GS", "RS", "US")
_CTRL_TR = {0: "boş karakter (C'de dizgi sonu `\\0`)", 7: "zil `\\a`", 8: "geri silme `\\b`",
            9: "yatay sekme `\\t`", 10: "satır sonu `\\n` (Unix)", 11: "dikey sekme `\\v`",
            12: "sayfa sonu `\\f`", 13: "satır başı `\\r` (Windows'ta `\\r\\n`)", 27: "kaçış (ESC, ANSI renk kodları)",
            32: "boşluk", 127: "sil (DEL)"}


def char_info(ch: str) -> Dict[str, object]:
    """Tek karakter bilgisi: kod noktası, U+ biçimi, UTF-8/UTF-16 baytları, Unicode adı, kategori."""
    if len(ch) != 1:
        raise DevToolError("Tek bir karakter ver.")
    cp = ord(ch)
    try:
        name = unicodedata.name(ch)
    except ValueError:
        name = _CTRL_NAMES[cp] if cp < 32 else ("DEL" if cp == 127 else "(adsız)")
    try:
        u8 = ch.encode("utf-8")
    except UnicodeEncodeError:
        u8 = b""
    u16 = ch.encode("utf-16-be", "surrogatepass")
    return {"char": ch, "code": cp, "hex": "U+%04X" % cp, "utf8": " ".join("%02X" % b for b in u8),
            "utf16": " ".join("%04X" % int.from_bytes(u16[i:i + 2], "big") for i in range(0, len(u16), 2)),
            "name": name, "category": unicodedata.category(ch), "ascii": cp < 128,
            "html": f"&#{cp};", "escape": ("\\u%04x" % cp) if cp <= 0xFFFF else ("\\U%08x" % cp)}


def ascii_table() -> str:
    """Yazdırılabilir ASCII tablosu (32–126), kod bloğu metni."""
    rows = []
    for start in range(32, 127, 6):
        cells = []
        for c in range(start, min(start + 6, 127)):
            ch = "SP" if c == 32 else chr(c)
            cells.append(f"{c:3d} {c:02X} {ch:<2}")
        rows.append("   ".join(cells))
    return "\n".join(rows)


def _char_block(ch: str) -> List[str]:
    i = char_info(ch)
    shown = i["char"] if i["category"][0] not in ("C", "Z") else ("(boşluk)" if i["code"] == 32 else "(görünmez)")
    lines = [f"- Karakter: `{shown}`" if shown[0] != "`" else f"- Karakter: `` {shown} ``",
             f"- Kod noktası: **{i['code']}** (onluk) · `{i['hex']}` · ikilik `{format(i['code'], 'b')}`"]
    if i["ascii"]:
        lines.append(f"- ASCII: **evet** (0–127) · sekizlik `{format(i['code'], 'o')}`")
    else:
        lines.append("- ASCII: **hayır** (ASCII yalnızca 0–127'yi kapsar)")
    lines.append(f"- UTF-8 baytları: `{i['utf8']}` ({len(i['utf8'].split())} bayt) · UTF-16: `{i['utf16']}`")
    lines.append(f"- Unicode adı: `{i['name']}` · kategori `{i['category']}`")
    lines.append(f"- HTML: `{i['html']}` · kaçış: `{i['escape']}`")
    if i["code"] in _CTRL_TR:
        lines.append(f"- Anlamı: {_CTRL_TR[i['code']]}")
    elif i["code"] < 32:
        lines.append(f"- Kontrol karakteri: {_CTRL_NAMES[i['code']]}")
    return lines


_UNI_KW = r"(?:ascii|unicode|utf\s*-?\s*8|utf\s*-?\s*16|kod\s+noktas\w*|code\s*point|codepoint)"
_UNI_FILL = (r"ascii|unicode|utf-?8|utf-?16|utf|8|16|kod\w*|noktas\w*|code|point|codepoint|harf\w*|"
             r"karakter\w*|sembol\w*|isaret\w*|degeri\w*|numara\w*|nedir|ne|kac|kactir|hangi|of|the|"
             r"is|what|char|character|value|karsilig\w*|bayt\w*|bytes?|icin|nin|in|un|nun|i|u|si|"
             r"tablosu|table|goster|ver|lutfen|bul|olan|hangisi|nasil|yazilir|emoji\w*|ifadesi")


def _t_unicode(raw: str, lo: str) -> Optional[str]:
    st = raw.strip()
    # U+XXXX / \uXXXX doğrudan
    m = re.fullmatch(r"(?:(?:unicode|karakter|char)\s*:?\s*)?(?:[Uu]\+|\\[uU])([0-9A-Fa-f]{4,8})"
                     r"(?:\s+(?:nedir|ne|hangi\s+karakter\w*|karakteri|ne\s+demek|nasil\s+gorunur|"
                     r"goster|what\s+is))*\s*\??", st)
    if m:
        cp = int(m.group(1), 16)
        if cp > 0x10FFFF:
            return "**Unicode**\n\nGeçersiz kod noktası: Unicode en fazla U+10FFFF'e kadar gider."
        if 0xD800 <= cp <= 0xDFFF:
            return "**Unicode**\n\nU+D800–U+DFFF vekil (surrogate) aralığıdır; tek başına karakter değildir."
        return f"**Unicode — U+{cp:04X}**\n\n" + "\n".join(_char_block(chr(cp)))
    s = _fl(st)
    if not re.search(r"\b" + _UNI_KW, s):
        return None
    if re.fullmatch(r"(?:ascii|ascıı)\s+(?:tablosu|table|listesi|kodlari\s+tablosu)(?:\s+(?:goster|ver|nedir|lutfen))*", s):
        return ("**ASCII tablosu** (yazdırılabilir 32–126; sütunlar: onluk, onaltılık, karakter)\n\n"
                "```text\n" + ascii_table() + "\n```\n_0–31 ve 127 kontrol karakterleridir (LF=10, CR=13, TAB=9, ESC=27)._")
    # iki nokta: 'ascii: metin' → her karakter
    cs = _colon_split(raw, lo, max_head=30)
    if cs and all(re.match(r"^(?:" + _UNI_FILL + r")$", w) for w in _jwords(cs[0])) and cs[1]:
        text = cs[1]
        if len(text) > 64:
            return "**Karakter kodları**\n\nEn fazla 64 karakterlik metin ver."
        rows = []
        for ch in text:
            i = char_info(ch)
            rows.append(f"{ch if i['category'][0] not in ('C', 'Z') else ' '}  {i['code']:>6}  {i['hex']:<8} UTF-8: {i['utf8']}")
        return f"**Karakter kodları** — `{text}`\n\n```text\n" + "\n".join(rows) + "\n```"
    toks = st.split()
    if not 2 <= len(toks) <= 8:
        return None
    cand = []
    for idx, t in enumerate(toks):
        tf = _fl(t)
        base = re.split(r"['’]", t)[0]
        bf = _fl(base)
        if re.fullmatch(r"(?:" + _UNI_FILL + r")", tf.strip("?.,!:")) or re.fullmatch(r"(?:" + _UNI_FILL + r")", bf):
            if not (len(base) == 1 and idx == 0):
                continue
        cand.append((idx, t))
    if len(cand) != 1:
        return None
    _, t = cand[0]
    t = t.rstrip("?!.,") if len(t) > 1 else t
    base = re.split(r"['’]", t)[0] if len(t) > 1 else t
    if len(base) >= 2 and base[0] == base[-1] and base[0] in "\"'`":
        base = base[1:-1]
    if base.isdigit():
        n = int(base)
        if n > 0x10FFFF:
            return "**Unicode**\n\nGeçersiz kod noktası (en fazla 1114111)."
        if 0xD800 <= n <= 0xDFFF:
            return "**Unicode**\n\nBu aralık (55296–57343) vekil (surrogate) aralığıdır, karakter değildir."
        title = f"**{'ASCII' if n < 128 else 'Unicode'} {n}**"
        extra = "" if n < 128 or "ascii" not in s else "\n\n_ASCII 0–127 arasıdır; bu değer Unicode olarak yorumlandı._"
        return title + "\n\n" + "\n".join(_char_block(chr(n))) + extra
    if len(base) == 1:
        return f"**Karakter kodu** — `{base}`\n\n" + "\n".join(_char_block(base))
    if 2 <= len(base) <= 8 and not any(c.isalnum() and ord(c) < 128 for c in base):
        lines = [f"**Unicode dizisi** — `{base}` ({len(base)} kod noktası)", ""]
        for ch in base:
            i = char_info(ch)
            lines.append(f"- `{i['hex']}` {i['name']} · UTF-8 `{i['utf8']}`")
        return "\n".join(lines)
    return None


# ============================================================== 15. chmod

_PERM_TR = {"r": "okuma", "w": "yazma", "x": "çalıştırma"}


def chmod_info(mode: str) -> Dict[str, object]:
    """'755' / '0755' / '4755' / 'rwxr-xr-x' / '-rw-r--r--' → sayısal + sembolik + sınıf açıklamaları."""
    m = mode.strip()
    special = 0
    if re.fullmatch(r"0?[0-7]{3,4}", m):
        v = int(m, 8)
        special, perms = v >> 9, v & 0o777
        if len(m.lstrip("0")) > 4 or v > 0o7777:
            raise DevToolError("chmod değeri en fazla 4 sekizlik basamak olabilir.")
    elif re.fullmatch(r"[-dlcbps]?[r-][w-][xsS-][r-][w-][xsS-][r-][w-][xtT-]", m):
        sym = m[-9:]
        perms = 0
        for i, c in enumerate(sym):
            bit = 1 << (8 - i)
            if c in "rwxst":
                perms |= bit
        if sym[2] in "sS":
            special |= 4
        if sym[5] in "sS":
            special |= 2
        if sym[8] in "tT":
            special |= 1
        if sym[2] == "S":
            perms &= ~0o100
        if sym[5] == "S":
            perms &= ~0o010
        if sym[8] == "T":
            perms &= ~0o001
    else:
        raise DevToolError(f"`{mode}` geçerli bir izin değeri değil (ör. 755 ya da rwxr-xr-x).")
    sym = ""
    for i in range(9):
        sym += "rwx"[i % 3] if perms & (1 << (8 - i)) else "-"
    s = list(sym)
    if special & 4:
        s[2] = "s" if s[2] == "x" else "S"
    if special & 2:
        s[5] = "s" if s[5] == "x" else "S"
    if special & 1:
        s[8] = "t" if s[8] == "x" else "T"
    classes = []
    for name, shift in (("Sahip (u)", 6), ("Grup (g)", 3), ("Diğerleri (o)", 0)):
        bits = (perms >> shift) & 7
        words = [_PERM_TR[c] for c, b in (("r", 4), ("w", 2), ("x", 1)) if bits & b]
        classes.append((name, bits, ", ".join(words) if words else "hiçbir izin yok"))
    octal = ("%o" % special if special else "") + "%03o" % perms
    return {"octal": octal, "symbolic": "".join(s), "classes": classes, "special": special}


_CHMOD_NOTES = {
    "755": "Dizinler ve çalıştırılabilir betikler için yaygın: sahibi her şeyi yapar, diğerleri okur/çalıştırır.",
    "644": "Normal dosyalar için yaygın: sahibi yazar, herkes okur.",
    "600": "Özel dosyalar (ör. SSH özel anahtarı `~/.ssh/id_rsa`): yalnızca sahibi okur/yazar.",
    "700": "Yalnızca sahibine açık dizin/betik (ör. `~/.ssh` dizini).",
    "777": "Herkese tam yetki — güvenlik açığıdır; neredeyse hiçbir zaman gerekmez.",
    "666": "Herkes yazabilir — güvenlik açısından risklidir.",
    "400": "Salt okunur, yalnızca sahibi (ör. AWS `.pem` anahtarı).",
    "440": "Sahip ve grup okur (ör. `/etc/sudoers`).",
    "664": "Sahip ve grup yazar, diğerleri okur (ortak çalışma dosyaları).",
    "775": "Sahip ve grup her şeyi yapar, diğerleri okur/çalıştırır (ortak dizinler).",
    "750": "Sahip tam, grup okur/çalıştırır, diğerlerine kapalı.",
    "640": "Sahip yazar, grup okur, diğerlerine kapalı (ör. log/yapılandırma dosyaları).",
    "1777": "Yapışkan bit + herkese açık: `/tmp` gibi; herkes dosya oluşturur ama yalnızca kendi dosyasını silebilir.",
    "4755": "setuid: program, çalıştıranın değil dosya sahibinin yetkisiyle çalışır (ör. `passwd`).",
    "2755": "setgid: dizinde oluşturulan dosyalar dizinin grubunu devralır.",
}


def chmod_symbolic_explain(expr: str) -> List[str]:
    """'u+x', 'go-w', 'a=r', '+x' gibi sembolik chmod ifadesini Türkçe açıklar."""
    out = []
    who_tr = {"u": "sahip", "g": "grup", "o": "diğerleri", "a": "herkes"}
    op_tr = {"+": "ekle", "-": "kaldır", "=": "tam olarak şuna ayarla"}
    for part in expr.split(","):
        m = re.fullmatch(r"([ugoa]*)([+=-])([rwxXst]*)", part.strip())
        if not m:
            raise DevToolError(f"`{part}` geçerli bir sembolik chmod ifadesi değil.")
        who = m.group(1) or "a"
        whos = ", ".join(who_tr[c] for c in who)
        perms = [{"r": "okuma", "w": "yazma", "x": "çalıştırma", "X": "çalıştırma (yalnızca dizinlere "
                  "ya da zaten çalıştırılabilir dosyalara)", "s": "setuid/setgid", "t": "yapışkan bit"}[c]
                 for c in m.group(3)]
        pt = ", ".join(perms) if perms else "hiçbir izin"
        note = " (umask'a göre; `chmod +x` pratikte herkese çalıştırma ekler)" if not m.group(1) else ""
        out.append(f"`{part.strip()}` → {whos}: {pt} — {op_tr[m.group(2)]}{note}")
    return out


def _t_chmod(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    perm_rx = r"[-dlcbps]?[r-][w-][xsS-][r-][w-][xsS-][r-][w-][xtT-]"
    fill = (r"chmod|izin\w*|yetki\w*|kac|kactir|nedir|ne|demek|anlami\w*|ne\s+anlama\s+gelir|sayisal|"
            r"octal|sekizlik|sembolik|karsiligi|hesapla|cevir|degeri|dosya|dizin|klasor|linux|unix|mode|"
            r"permission\w*|ile|to|of|is|what|olarak|icin|verir|ver|-r|-R|sudo|bu|lutfen|means?|mean|"
            r"anlama|gelir|nasil|okunur|aciklar\w*|acikla")
    m = re.search(r"(?<![\w-])(" + perm_rx + r")(?![\w-])", raw.strip())
    if m and (raw.count("-") >= 1 or m.group(1) == "rwxrwxrwx"):
        spec = m.group(1)
        rest = _fl((raw[:m.start()] + " " + raw[m.end():]).strip())
        rest = _nx(rest) if rest else ""
        if rest and not _all_words_match(rest, fill):
            return None
    else:
        m = re.fullmatch(r"(?:sudo\s+)?chmod\s+(?:-r\s+)?(0?[0-7]{3,4})(?:\s+\S+)?(?:\s+(?:" + fill + r"))*", s) or \
            re.fullmatch(r"(0?[0-7]{3,4})\s+(?:chmod|izin\w*|dosya\s+izn\w*|yetki\w*)(?:\s+(?:" + fill + r"))*", s) or \
            re.fullmatch(r"(?:chmod|dosya\s+izni|izin)\s+(0?[0-7]{3,4})(?:\s+(?:" + fill + r"))*", s)
        if not m:
            m2 = re.fullmatch(r"(?:sudo\s+)?chmod\s+((?:[ugoa]*[+=-][rwxXst]*,?)+)(?:\s+\S+)?(?:\s+(?:" + fill + r"))*", s)
            if not m2:
                return None
            try:
                lines = chmod_symbolic_explain(m2.group(1))
            except DevToolError as e:
                return f"**chmod**\n\n{e}"
            return "**chmod (sembolik)**\n\n" + "\n".join(f"- {x}" for x in lines)
        spec = m.group(1)
    try:
        info = chmod_info(spec)
    except DevToolError as e:
        return f"**chmod**\n\n{e}"
    o = info["octal"]
    lines = [f"**chmod {o}** = `{info['symbolic']}`", ""]
    for name, bits, words in info["classes"]:
        lines.append(f"- **{name}** = {bits}: {words}")
    sp = info["special"]
    if sp:
        names = [n for b, n in ((4, "setuid (4)"), (2, "setgid (2)"), (1, "yapışkan bit / sticky (1)")) if sp & b]
        lines.append(f"- **Özel bitler:** {', '.join(names)}")
    key = o.lstrip("0") if len(o) == 4 and o[0] == "0" else o
    if key in _CHMOD_NOTES:
        lines.append(f"\n{_CHMOD_NOTES[key]}")
    lines.append("\n_Basamak = okuma 4 + yazma 2 + çalıştırma 1. Dizinlerde 'çalıştırma' içine girebilme (cd) iznidir._")
    lines.append(f"_Kullanım: `chmod {o} dosya`_")
    return "\n".join(lines)


# ============================================================== 16. cron

_CRON_FIELDS = (("dakika", 0, 59), ("saat", 0, 23), ("ayın günü", 1, 31), ("ay", 1, 12),
                ("haftanın günü", 0, 7))
_CRON_MON = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8,
             "sep": 9, "oct": 10, "nov": 11, "dec": 12}
_CRON_DOW = {"sun": 0, "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6}
_CRON_MACROS = {"@yearly": "0 0 1 1 *", "@annually": "0 0 1 1 *", "@monthly": "0 0 1 * *",
                "@weekly": "0 0 * * 0", "@daily": "0 0 * * *", "@midnight": "0 0 * * *",
                "@hourly": "0 * * * *"}
_DOW_TR = ("Pazar", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi")


def _cron_field(txt: str, idx: int) -> List[int]:
    name, lo_, hi = _CRON_FIELDS[idx]
    names = _CRON_MON if idx == 3 else _CRON_DOW if idx == 4 else {}
    out = set()
    for part in txt.lower().split(","):
        if not part:
            raise DevToolError(f"{name} alanında boş öğe var.")
        m = re.fullmatch(r"(\*|[a-z0-9]+(?:-[a-z0-9]+)?)(?:/(\d+))?", part)
        if not m:
            raise DevToolError(f"{name} alanı geçersiz: `{part}`.")
        rng, step = m.group(1), int(m.group(2)) if m.group(2) else 1
        if step < 1:
            raise DevToolError(f"{name} alanında adım 0 olamaz.")

        def val(t: str) -> int:
            if t in names:
                return names[t]
            if not t.isdigit():
                raise DevToolError(f"{name} alanında tanınmayan değer: `{t}`.")
            v = int(t)
            if not lo_ <= v <= hi:
                raise DevToolError(f"{name} {lo_}–{hi} arasında olmalı (`{t}` geçersiz).")
            return v
        if rng == "*":
            a, b = lo_, hi
        elif "-" in rng:
            a, b = (val(x) for x in rng.split("-"))
            if a > b:
                raise DevToolError(f"{name} aralığı ters: `{rng}`.")
        else:
            a = val(rng)
            b = hi if m.group(2) else a
        out.update(range(a, b + 1, step))
    if idx == 4 and 7 in out:
        out.discard(7)
        out.add(0)
    return sorted(out)


def cron_parse(expr: str) -> Dict[str, object]:
    """5 alanlı cron ifadesini çözer (makrolar dahil; 6 alan → ilk alan saniye sayılır)."""
    e = expr.strip()
    low = e.lower()
    if low == "@reboot":
        return {"reboot": True, "expr": e}
    if low in _CRON_MACROS:
        e = _CRON_MACROS[low]
    parts = e.split()
    seconds = None
    if len(parts) == 6:
        seconds, parts = parts[0], parts[1:]
    if len(parts) != 5:
        raise DevToolError(f"Cron ifadesi 5 alanlı olmalı (dakika saat gün ay haftagünü); {len(parts)} alan var.")
    if any(re.search(r"[lw#]", p.lower()) and not re.fullmatch(r"[a-z]+(?:-[a-z]+)?", p.lower()) for p in parts):
        raise DevToolError("`L`, `W`, `#` gibi Quartz uzantıları desteklenmiyor (standart cron'da yok).")
    parts = ["*" if p == "?" else p for p in parts]
    fields = [_cron_field(p, i) for i, p in enumerate(parts)]
    return {"reboot": False, "expr": " ".join(parts), "fields": fields, "raw": parts,
            "dom_star": parts[2].startswith("*"), "dow_star": parts[4].startswith("*"),
            "seconds": seconds}


def _cron_day_ok(spec: Dict[str, object], d: _dt.date) -> bool:
    f = spec["fields"]
    dom_ok = d.day in f[2]
    dow_ok = ((d.weekday() + 1) % 7) in f[4]
    if spec["dom_star"] or spec["dow_star"]:
        return dom_ok and dow_ok
    return dom_ok or dow_ok          # ikisi de kısıtlıysa Vixie cron "VEYA" uygular


def cron_next(expr: str, now: Optional[_dt.datetime] = None, count: int = 5) -> List[_dt.datetime]:
    """Sonraki `count` çalışma zamanı (dakika çözünürlüğü, en fazla ~5 yıl ileri arar)."""
    spec = cron_parse(expr)
    if spec["reboot"]:
        return []
    now = now or _dt.datetime.now()
    start = now.replace(second=0, microsecond=0) + _dt.timedelta(minutes=1)
    f = spec["fields"]
    out: List[_dt.datetime] = []
    d = start.date()
    for _ in range(366 * 5):
        if d.month in f[3] and _cron_day_ok(spec, d):
            for h in f[1]:
                for mi in f[0]:
                    t = _dt.datetime(d.year, d.month, d.day, h, mi)
                    if t >= start:
                        out.append(t)
                        if len(out) >= count:
                            return out
        d += _dt.timedelta(days=1)
    return out


def _cron_list(vals: List[int], conv: Callable[[int], str]) -> str:
    if len(vals) > 2 and vals == list(range(vals[0], vals[-1] + 1)):
        return f"{conv(vals[0])}–{conv(vals[-1])}"
    if len(vals) > 8:
        return ", ".join(conv(v) for v in vals[:8]) + f" … ({len(vals)} değer)"
    return ", ".join(conv(v) for v in vals)


def _cron_field_tr(raw_f: str, vals: List[int], idx: int) -> str:
    name = _CRON_FIELDS[idx][0]
    if raw_f == "*":
        return {0: "her dakika", 1: "her saat", 2: "ayın her günü", 3: "her ay", 4: "haftanın her günü"}[idx]
    m = re.fullmatch(r"\*/(\d+)", raw_f)
    if m:
        unit = {0: "dakikada", 1: "saatte", 2: "günde", 3: "ayda", 4: "günde"}[idx]
        return f"her {m.group(1)} {unit} bir"
    if idx == 3:
        return _cron_list(vals, lambda v: _TR_MONTHS[v - 1])
    if idx == 4:
        return _cron_list(vals, lambda v: _DOW_TR[v])
    if idx == 2:
        return "ayın " + _cron_list(vals, str) + ". günü"
    return _cron_list(vals, str)


def cron_explain(expr: str) -> str:
    """Cron ifadesini Türkçe açıklar (özet cümle + alan listesi)."""
    spec = cron_parse(expr)
    if spec["reboot"]:
        return "Sistem her açıldığında bir kez çalışır (`@reboot`)."
    f, rf = spec["fields"], spec["raw"]
    mins, hours = f[0], f[1]
    day_part = ""
    if rf[2] == "*" and rf[4] == "*":
        day_part = "Her gün"
    elif rf[2] == "*" and rf[4] != "*":
        day_part = _cron_list(f[4], lambda v: _DOW_TR[v]) + " günleri"
    elif rf[4] == "*":
        day_part = f"Ayın {_cron_list(f[2], str)}. günü"
    else:
        day_part = (f"Ayın {_cron_list(f[2], str)}. günü VEYA "
                    f"{_cron_list(f[4], lambda v: _DOW_TR[v])} günleri")
    if rf[3] != "*":
        day_part += f" ({_cron_list(f[3], lambda v: _TR_MONTHS[v - 1])} aylarında)"
    if rf[0] == "*" and rf[1] == "*":
        time_part = "her dakika"
    elif re.fullmatch(r"\*/\d+", rf[0]) and rf[1] == "*":
        time_part = f"her {rf[0][2:]} dakikada bir"
    elif len(mins) == 1 and rf[1] == "*":
        time_part = f"her saatin {mins[0]}. dakikasında"
    elif len(mins) == 1 and re.fullmatch(r"\*/\d+", rf[1]):
        time_part = f"her {rf[1][2:]} saatte bir, {mins[0]}. dakikada"
    elif len(mins) == 1 and len(hours) <= 6:
        time_part = "saat " + ", ".join(f"{h:02d}:{mins[0]:02d}" for h in hours)
    elif len(mins) <= 4 and len(hours) <= 3:
        time_part = "saat " + ", ".join(f"{h:02d}:{m:02d}" for h in hours for m in mins)
    else:
        time_part = f"dakika: {_cron_field_tr(rf[0], mins, 0)}; saat: {_cron_field_tr(rf[1], hours, 1)}"
    if day_part == "Her gün" and time_part.startswith("her "):
        summary = time_part[0].upper() + time_part[1:] + "."
    else:
        summary = f"{day_part}, {time_part}."
    lines = [summary, ""]
    for i, (name, lo_, hi) in enumerate(_CRON_FIELDS):
        lines.append(f"- `{rf[i]}` — {name}: {_cron_field_tr(rf[i], f[i], i)}")
    if spec["seconds"] is not None:
        lines.append(f"- (6 alan verildi: ilk alan `{spec['seconds']}` saniye kabul edildi — Spring/Quartz biçimi)")
    if not spec["dom_star"] and not spec["dow_star"]:
        lines.append("\n_Dikkat: ayın günü ve haftanın günü birlikte kısıtlanınca cron ikisinden BİRİ tutunca çalışır (VEYA)._")
    return "\n".join(lines)


def _t_cron(raw: str, lo: str, now: Optional[_dt.datetime] = None) -> Optional[str]:
    s = lo.strip()
    expr = None
    m = re.match(r"^\s*(?:crontab|cron)(?:\s+(?:ifadesi|ifade|expression|zamanlamasi|satiri|job))?\s*[:=]?\s*(.+?)\s*$", s, re.S)
    tail_rx = (r"(?:\s+(?:ne\s+demek\w*|nedir|ne\s+zaman\s+calisir|ne\s+zaman|acikla|anlami\w*|"
               r"ne\s+anlama\s+gelir|calisir|calisma\s+zamani|zamanlari|ifadesi|cron|crontab|mean|"
               r"what\s+does\s+it\s+mean|explain))*\s*\??$")
    if m:
        body = m.group(1)
        mm = re.match(r"^(@\w+|(?:\S+\s+){4,5}\S+?)" + tail_rx, body)
        if not mm:
            return None
        expr = mm.group(1)
    else:
        mm = re.match(r"^(@(?:yearly|annually|monthly|weekly|daily|midnight|hourly|reboot)|"
                      r"(?:[\d*/,\-a-z?]+\s+){4}[\d*/,\-a-z?]+)" + tail_rx, s)
        if not mm:
            return None
        expr = mm.group(1)
        if not expr.startswith("@"):
            if "*" not in expr or not re.search(r"cron|ne\s+demek|nedir|ne\s+zaman|acikla|anlam|mean|explain", s) \
                    and not re.fullmatch(r"(?:[\d*/,\-]+\s+){4}[\d*/,\-]+", expr):
                return None
            if not all(re.fullmatch(r"[\d*/,\-?]+|[a-z]{3}(?:-[a-z]{3})?", p) for p in expr.split()):
                return None
    if not expr.startswith("@") and not (5 <= len(expr.split()) <= 6):
        return None
    try:
        exp = cron_explain(expr)
        nxt = cron_next(expr, now=now)
    except DevToolError as e:
        return f"**Cron ifadesi** — `{expr}`\n\n**Geçersiz:** {e}"
    lines = [f"**Cron ifadesi** — `{expr}`", "", exp]
    if nxt:
        lines += ["", "**Sonraki çalışmalar** (bu bilgisayarın yerel saatine göre):"]
        lines += [f"- {t.strftime('%d.%m.%Y %H:%M')} {weekday_tr(t.date())}" for t in nxt]
    elif not expr.lower().startswith("@reboot"):
        lines += ["", "_Önümüzdeki 5 yıl içinde hiç çalışmıyor (ör. 30 Şubat gibi imkânsız bir gün)._"]
    return "\n".join(lines)


# ============================================================== 17. IP / alt ağ

_V4_SPECIAL = (
    ("0.0.0.0/8", "\"bu ağ\" / belirtilmemiş adres"), ("127.0.0.0/8", "geri döngü (loopback, localhost)"),
    ("10.0.0.0/8", "özel ağ (RFC 1918)"), ("172.16.0.0/12", "özel ağ (RFC 1918)"),
    ("192.168.0.0/16", "özel ağ (RFC 1918)"), ("100.64.0.0/10", "CGNAT paylaşılan adres alanı (RFC 6598)"),
    ("169.254.0.0/16", "bağlantı-yerel (link-local, APIPA — DHCP yoksa Windows kendine atar)"),
    ("192.0.2.0/24", "belgelendirme (TEST-NET-1)"), ("198.51.100.0/24", "belgelendirme (TEST-NET-2)"),
    ("203.0.113.0/24", "belgelendirme (TEST-NET-3)"), ("198.18.0.0/15", "performans testi (RFC 2544)"),
    ("224.0.0.0/4", "çok noktaya yayın (multicast)"), ("255.255.255.255/32", "sınırlı yayın (broadcast)"),
    ("240.0.0.0/4", "ayrılmış (gelecek kullanım)"),
)
_V6_SPECIAL = (
    ("::1/128", "geri döngü (loopback)"), ("::/128", "belirtilmemiş adres"),
    ("::ffff:0:0/96", "IPv4 eşlemeli adres"), ("fe80::/10", "bağlantı-yerel (link-local)"),
    ("fc00::/7", "benzersiz yerel adres (ULA, özel ağ)"), ("ff00::/8", "çok noktaya yayın (multicast)"),
    ("2001:db8::/32", "belgelendirme"), ("2002::/16", "6to4"), ("2000::/3", "genel tekil (global unicast)"),
)


def _addr_type(addr) -> str:
    table = _V4_SPECIAL if addr.version == 4 else _V6_SPECIAL
    for net, desc in table:
        if addr in ipaddress.ip_network(net):
            return desc
    return "genel (internette yönlendirilebilir)" if addr.version == 4 else "ayrılmış / diğer"


def ip_info(text: str) -> Dict[str, object]:
    """'192.168.1.10/24', '10.0.0.1 255.0.0.0', '8.8.8.8', '2001:db8::1/64' → ağ bilgisi."""
    t = text.strip()
    m = re.fullmatch(r"(\d{1,3}(?:\.\d{1,3}){3})\s+(\d{1,3}(?:\.\d{1,3}){3})", t)
    if m:
        t = f"{m.group(1)}/{m.group(2)}"
    try:
        iface = ipaddress.ip_interface(t)
    except ValueError:
        raise DevToolError(f"Geçersiz IP adresi/ağ: `{text}` — IPv4'te her bölüm 0–255, önek /0–/32 "
                           f"olmalı; IPv6'da önek en fazla /128.")
    net = iface.network
    addr = iface.ip
    info: Dict[str, object] = {"version": addr.version, "address": str(addr), "prefix": net.prefixlen,
                               "network": str(net.network_address), "cidr": str(net),
                               "total": net.num_addresses, "type": _addr_type(addr),
                               "has_prefix": "/" in t}
    if addr.version == 4:
        p = net.prefixlen
        info["netmask"] = str(net.netmask)
        info["wildcard"] = str(net.hostmask)
        info["broadcast"] = str(net.broadcast_address)
        if p <= 30:
            info["hosts"] = net.num_addresses - 2
            info["first"] = str(net.network_address + 1)
            info["last"] = str(net.broadcast_address - 1)
        elif p == 31:
            info["hosts"] = 2
            info["first"], info["last"] = str(net.network_address), str(net.broadcast_address)
        else:
            info["hosts"] = 1
            info["first"] = info["last"] = str(net.network_address)
        o1 = int(str(addr).split(".")[0])
        info["class"] = ("A" if o1 < 128 else "B" if o1 < 192 else "C" if o1 < 224 else
                         "D (multicast)" if o1 < 240 else "E (ayrılmış)")
        info["binary_mask"] = ".".join(format(int(x), "08b") for x in str(net.netmask).split("."))
    else:
        info["exploded"] = addr.exploded
        info["compressed"] = addr.compressed
        info["last"] = str(net.broadcast_address)
    return info


def prefix_info(prefix: int, version: int = 4) -> Dict[str, object]:
    """'/24' → maske, toplam adres, kullanılabilir host sayısı."""
    if version == 4:
        if not 0 <= prefix <= 32:
            raise DevToolError("IPv4 önek uzunluğu 0–32 arasında olmalı.")
        net = ipaddress.ip_network(f"0.0.0.0/{prefix}")
        total = net.num_addresses
        hosts = total - 2 if prefix <= 30 else (2 if prefix == 31 else 1)
        return {"prefix": prefix, "netmask": str(net.netmask), "wildcard": str(net.hostmask),
                "total": total, "hosts": hosts}
    if not 0 <= prefix <= 128:
        raise DevToolError("IPv6 önek uzunluğu 0–128 arasında olmalı.")
    return {"prefix": prefix, "total": 2 ** (128 - prefix)}


_IP_FILL = (r"ip|ipv4|ipv6|adres\w*|subnet\w*|alt|ag|agi|agin|agini|network|ozel|mi|mu|private|public|"
            r"genel|sinif\w*|cidr|maske\w*|mask|netmask|host\w*|kac|nedir|ne|bilgi\w*|hesapla|hesabi|"
            r"araligi|aralik|broadcast|yayin|hangi|detay\w*|analiz|et|goster|icin|kullanilabilir|is|"
            r"what|info|calc\w*|yerel|lokal|local|dis|ic|gecerli|valid|bu|lutfen|kac|tane|var|kullanici|"
            r"cihaz|bilgisayar|ver|tip\w*|turu|nedir|bir|in|un|nin|nun|i|u|si|su|a|e|ya|ye|ile|of|the")


def _fmt_big(n: int) -> str:
    if n >= 10 ** 15:
        e = n.bit_length() - 1
        if n == 1 << e:
            return f"2^{e} (≈ {fmt_tr(float(n))})"
        return fmt_tr(float(n))
    return fmt_tr(n)


def _t_ip(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    # yalnızca önek: '/24 kaç host'
    m = re.fullmatch(r"/(\d{1,3})\s+(?:(?:" + _IP_FILL + r")\s*)+", s)
    if m and re.search(r"host|ip|adres|maske|mask|subnet|cidr|ag", s):
        p = int(m.group(1))
        v6 = "ipv6" in s
        try:
            pi = prefix_info(p, 6 if v6 else 4)
        except DevToolError as e:
            return f"**Alt ağ**\n\n{e}"
        if v6:
            return f"**IPv6 /{p}**\n\n- Toplam adres: **{_fmt_big(pi['total'])}**"
        return (f"**/{p} alt ağı (IPv4)**\n\n- Maske: `{pi['netmask']}` · joker (wildcard): `{pi['wildcard']}`\n"
                f"- Toplam adres: **{fmt_tr(pi['total'])}** · kullanılabilir host: **{fmt_tr(pi['hosts'])}**"
                + ("\n\n_/31: noktadan noktaya bağlantılar için iki adres de kullanılır (RFC 3021)._" if p == 31 else ""))
    # maske → önek: '255.255.255.0 kaç bit / cidr'
    m = re.fullmatch(r"(255\.\d{1,3}\.\d{1,3}\.\d{1,3}|0\.0\.0\.0)\s+(?:maske\w*\s+)?(?:kac\s+bit\w*|cidr\w*|onek\w*|"
                     r"prefix|kac\s+host\w*|slash|nedir)(?:\s+(?:" + _IP_FILL + r"))*", s)
    if m:
        try:
            net = ipaddress.ip_network(f"0.0.0.0/{m.group(1)}")
        except ValueError:
            return f"**Alt ağ maskesi**\n\n`{m.group(1)}` geçerli bir maske değil (birler bitişik olmalı)."
        pi = prefix_info(net.prefixlen)
        return (f"**Alt ağ maskesi** `{m.group(1)}` = **/{net.prefixlen}**\n\n"
                f"- Toplam adres: {fmt_tr(pi['total'])} · kullanılabilir host: {fmt_tr(pi['hosts'])}")
    m = re.search(r"(?<![\w.:])(\d{1,3}(?:\.\d{1,3}){3}(?:/\d{1,2}|\s+\d{1,3}(?:\.\d{1,3}){3})?)(?![\w.])", s)
    v6 = None
    if not m:
        v6 = re.search(r"(?<![\w:])((?:[0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4}(?:/\d{1,3})?)(?![\w:])", s)
        if not v6:
            return None
        spec = v6.group(1)
        if "::" not in spec and spec.count(":") < 7:
            return None
        rest = (s[:v6.start()] + " " + s[v6.end():]).strip()
    else:
        spec = m.group(1)
        rest = (s[:m.start()] + " " + s[m.end():]).strip()
    has_prefix = "/" in spec or " " in spec
    if not has_prefix and not re.search(r"\b(?:ip\w*|adres\w*|subnet|alt\s+ag|ag|network|ozel|private|"
                                        r"public|genel|sinif\w*|cidr|maske\w*|host\w*|yerel|lokal)\b", rest):
        return None
    if rest and not _all_words_match(rest, _IP_FILL):
        return None
    try:
        info = ip_info(spec)
    except DevToolError as e:
        return f"**IP / alt ağ**\n\n{e}"
    if info["version"] == 4:
        lines = [f"**IPv4 — {info['address']}" + (f"/{info['prefix']}**" if has_prefix else "**"), ""]
        lines.append(f"- Tür: {info['type']}")
        if has_prefix:
            lines += [f"- Ağ: `{info['cidr']}` · ağ adresi `{info['network']}`",
                      f"- Maske: `{info['netmask']}` (/{info['prefix']}) · joker: `{info['wildcard']}`",
                      f"- Yayın (broadcast): `{info['broadcast']}`",
                      f"- Host aralığı: `{info['first']}` – `{info['last']}`",
                      f"- Toplam adres: **{fmt_tr(info['total'])}** · kullanılabilir host: **{fmt_tr(info['hosts'])}**",
                      f"- Maske (ikilik): `{info['binary_mask']}`"]
        lines.append(f"- Eski sınıf düzeni: {info['class']} sınıfı _(sınıflı adresleme 1993'ten beri kullanılmıyor; CIDR geçerli)_")
        return "\n".join(lines)
    lines = [f"**IPv6 — {info['compressed']}" + (f"/{info['prefix']}**" if "/" in spec else "**"), "",
             f"- Tür: {info['type']}", f"- Açık yazım: `{info['exploded']}`",
             f"- Kısa yazım: `{info['compressed']}`"]
    if "/" in spec:
        lines += [f"- Ağ: `{info['cidr']}`", f"- Aralık: `{info['network']}` – `{info['last']}`",
                  f"- Toplam adres: **{_fmt_big(info['total'])}**"]
        if info["prefix"] == 64:
            lines.append("\n_/64, IPv6'da standart alt ağ boyutudur (SLAAC için gerekir)._")
    return "\n".join(lines)


# ============================================================== 18. metin araçları

_TR_ORDER = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"
_TR_RANK = {c: i for i, c in enumerate(_TR_ORDER)}


def tr_upper(s: str) -> str:
    """Türkçe'ye duyarlı büyütme: i → İ, ı → I."""
    return s.replace("i", "İ").replace("ı", "I").upper()


def _tr_title(s: str) -> str:
    out = []
    for w in re.split(r"(\s+)", s):
        if w and not w.isspace():
            out.append(tr_upper(w[0]) + tr_lower(w[1:]))
        else:
            out.append(w)
    return "".join(out)


def text_stats(text: str) -> Dict[str, int]:
    """Karakter, boşluksuz karakter, harf, rakam, kelime, satır, cümle ve UTF-8 bayt sayıları."""
    return {
        "chars": len(text),
        "chars_no_space": len(re.sub(r"\s", "", text)),
        "letters": sum(1 for c in text if c.isalpha()),
        "digits": sum(1 for c in text if c.isdigit()),
        "words": len(re.findall(r"\w+(?:['’-]\w+)*", text)),
        "lines": len(text.splitlines()) if text else 0,
        "sentences": len([x for x in re.split(r"[.!?…]+", text) if x.strip()]),
        "bytes": len(text.encode("utf-8")),
    }


def reverse_text(s: str) -> str:
    """Metni ters çevirir; birleşik işaretler (ör. aksanlar) harfiyle birlikte kalır."""
    clusters: List[str] = []
    for ch in s:
        if clusters and (unicodedata.combining(ch) or ch in "‍️"):
            clusters[-1] += ch
        else:
            clusters.append(ch)
    return "".join(reversed(clusters))


def _tr_key(s: str):
    low = tr_lower(s)
    return ([(0, _TR_RANK[c]) if c in _TR_RANK else (1, ord(c)) for c in low], s)


def sort_lines(items: Sequence[str], reverse: bool = False, unique: bool = False,
               numeric: bool = False) -> List[str]:
    """Türkçe alfabe sırasıyla sıralar (ç, ğ, ı, ö, ş, ü doğru yerde). numeric: sayıya göre."""
    seq = list(items)
    if unique:
        seen, uniq = set(), []
        for x in seq:
            if x not in seen:
                seen.add(x)
                uniq.append(x)
        seq = uniq
    if numeric:
        def nkey(x: str):
            m = re.search(r"-?\d+(?:[.,]\d+)?", x)
            if not m:
                return (1, 0.0, _tr_key(x))
            try:
                v = float(parse_number(m.group(0)))
            except DevToolError:
                v = 0.0
            return (0, v, _tr_key(x))
        return sorted(seq, key=nkey, reverse=reverse)
    return sorted(seq, key=_tr_key, reverse=reverse)


def slug(text: str) -> str:
    """URL dostu kısaltma: 'Başlık Örneği!' → 'baslik-ornegi'."""
    return _slugify(text, max_len=200, default="")


_LOREM_FIRST = ("Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor "
                "incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud "
                "exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure "
                "dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. "
                "Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt "
                "mollit anim id est laborum.")
_LOREM_WORDS = ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor "
                "incididunt ut labore et dolore magna aliqua enim ad minim veniam quis nostrud "
                "exercitation ullamco laboris nisi aliquip ex ea commodo consequat duis aute irure in "
                "reprehenderit voluptate velit esse cillum eu fugiat nulla pariatur excepteur sint "
                "occaecat cupidatat non proident sunt culpa qui officia deserunt mollit anim id est "
                "laborum curabitur pretium tincidunt lacus nunc pulvinar sapien vitae rhoncus mauris "
                "integer vel porta felis praesent blandit quam a nibh ornare sagittis").split()


def lorem_ipsum(paragraphs: int = 1, words: Optional[int] = None) -> str:
    """Deterministik lorem ipsum: ilk paragraf klasik metindir, sonrakiler sabit tohumla üretilir."""
    if words is not None:
        if not 1 <= words <= 2000:
            raise DevToolError("Kelime sayısı 1 ile 2000 arasında olmalı.")
        base = _LOREM_FIRST.replace(",", "").replace(".", "").split()
        r = random.Random(1234)
        seq = list(base)
        while len(seq) < words:
            seq.append(r.choice(_LOREM_WORDS))
        txt = " ".join(seq[:words])
        return txt[0].upper() + txt[1:] + "."
    if not 1 <= paragraphs <= 30:
        raise DevToolError("Paragraf sayısı 1 ile 30 arasında olmalı.")
    out = [_LOREM_FIRST]
    for p in range(1, paragraphs):
        r = random.Random(1000 + p)
        sents = []
        for _ in range(r.randint(4, 6)):
            n = r.randint(6, 14)
            ws = [r.choice(_LOREM_WORDS) for _ in range(n)]
            if n > 8 and r.random() < 0.5:
                ws[r.randint(3, n - 3)] += ","
            s = " ".join(ws)
            sents.append(s[0].upper() + s[1:] + ".")
        out.append(" ".join(sents))
    return "\n\n".join(out[:paragraphs])


_TEXT_ACTIONS = (
    ("count", r"(?:karakter\w*|harf\w*|kelime\w*|satir\w*)\s+(?:say\w*|sayisi\w*|sayaci)|"
              r"kac\s+(?:karakter|harf|kelime|satir)\w*|(?:metin\s+)?uzunlu\w*|"
              r"(?:word|character|char|letter)\s+count|count|length|say|istatistik\w*"),
    ("upper", r"(?:tum\w*\s+)?buyuk\s+harf\w*(?:\s+(?:cevir|yap|yaz|donustur)\w*)?|buyut|upper(?:case)?"),
    ("lower", r"(?:tum\w*\s+)?kucuk\s+harf\w*(?:\s+(?:cevir|yap|yaz|donustur)\w*)?|lower(?:case)?"),
    ("title", r"baslik\s+harf\w*|title\s*case|(?:her\s+kelimenin\s+)?ilk\s+harf\w*\s+buyu\w*|"
              r"basliga\s+cevir|bas\s+harf\w*\s+buyu\w*"),
    ("reverse", r"(?:metni|metin|yaziyi|yazi|cumleyi)\s+(?:ters|tersine|tersten)\s+(?:cevir|yaz|yazdir)\w*"),
    ("sort", r"(?:satir\w*|listeyi|liste|kelime\w*|isim\w*|ogeleri)\s+(?:alfabetik\s+|tersten\s+|ters\s+|"
             r"sayisal\s+|buyukten\s+kucuge\s+|kucukten\s+buyuge\s+|z\s*den\s+a\s*ya\s+)?(?:olarak\s+)?sirala\w*|"
             r"(?:alfabetik|sayisal)\s+sirala\w*|sirala|sort(?:\s+lines)?"),
    ("dedupe", r"(?:tekrar\w*|yinelenen\w*|cift\s+satir\w*|ayni\s+satir\w*)(?:\s+satir\w*)?\s+(?:sil|kaldir|temizle|at)\w*|"
               r"benzersiz(?:\s+satir\w*)?|uniq|dedupe|tekrarsiz"),
    ("slug", r"(?:url\s+)?slug\w*(?:\s+(?:yap|olustur|uret|cevir|donustur)\w*)?|slugify"),
)


def _t_text(raw: str, lo: str) -> Optional[str]:
    cs = _colon_split(raw, lo, allow_newline=True, max_head=50)
    if not cs:
        return None
    head, payload = cs
    h = " ".join(_words(head))
    h = re.sub(r"^(?:su|bu|sunu|bunu|lutfen|bana)\s+", "", h)
    h = re.sub(r"\s+(?:lutfen|misin|musun|et)$", "", h)
    act = None
    for name, rx in _TEXT_ACTIONS:
        if re.fullmatch(r"(?:" + rx + r")(?:\s+(?:metni|metin|yaziyi|asagidakini|sunu|bunu))?", h) or \
                re.fullmatch(r"(?:metni|metnin|metindeki|yazinin|sunu|bunu|asagidakini)\s+(?:" + rx + r")", h):
            act = name
            break
    if not act:
        return None
    if not payload:
        return "**Metin aracı**\n\nİşlenecek metin boş. Örnek: `karakter say: merhaba dünya`"
    if len(payload) > 100000:
        return "**Metin aracı**\n\nMetin çok uzun (en fazla 100.000 karakter)."
    if act == "count":
        st = text_stats(payload)
        return ("**Metin istatistiği**\n\n"
                f"- Karakter: **{fmt_tr(st['chars'])}** (boşluksuz: {fmt_tr(st['chars_no_space'])})\n"
                f"- Harf: {fmt_tr(st['letters'])} · rakam: {fmt_tr(st['digits'])}\n"
                f"- Kelime: **{fmt_tr(st['words'])}** · satır: {fmt_tr(st['lines'])} · cümle: {fmt_tr(st['sentences'])}\n"
                f"- UTF-8 bayt: {fmt_tr(st['bytes'])}")
    if act in ("upper", "lower", "title", "reverse"):
        out = {"upper": tr_upper, "lower": tr_lower, "title": _tr_title, "reverse": reverse_text}[act](payload)
        title = {"upper": "Büyük harf (Türkçe kurallı: i → İ)", "lower": "Küçük harf (Türkçe kurallı: I → ı)",
                 "title": "Her kelimenin ilk harfi büyük", "reverse": "Ters çevrilmiş metin"}[act]
        return f"**{title}**\n\n```text\n{out}\n```"
    if act == "slug":
        s_ = slug(payload)
        if not s_:
            return "**Slug**\n\nMetinde harf ya da rakam yok; slug üretilemedi."
        return f"**Slug** (URL dostu)\n\n```text\n{s_}\n```"
    items = payload.splitlines()
    sep = "\n"
    if len(items) <= 1 and "," in payload:
        items = [x.strip() for x in payload.split(",")]
        sep = ", "
    items = [x for x in items if x.strip() != ""] if sep == "\n" else [x for x in items if x]
    if act == "dedupe":
        out_items = list(dict.fromkeys(items))
        removed = len(items) - len(out_items)
        body = sep.join(out_items)
        return f"**Tekrarlar silindi** ({removed} tekrar kaldırıldı, {len(out_items)} öğe kaldı)\n\n```text\n{body}\n```"
    rev = bool(re.search(r"ters|buyukten\s+kucuge|z\s*den\s+a", h))
    numeric = "sayisal" in h or (items and all(re.fullmatch(r"\s*-?\d+(?:[.,]\d+)?\s*", x) for x in items))
    uniq = "benzersiz" in h
    out_items = sort_lines(items, reverse=rev, unique=uniq, numeric=bool(numeric))
    kind = "sayısal" if numeric else "Türkçe alfabe sırası"
    return (f"**Sıralandı** ({len(out_items)} öğe, {kind}{', ters' if rev else ''})\n\n```text\n"
            + sep.join(out_items) + "\n```")


def _t_lorem(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    if "lorem" not in s:
        return None
    m = re.fullmatch(r"(?:(\d+)\s+(paragraf\w*|kelime\w*|cumle\w*|words?|paragraphs?)\s+)?(?:lik\s+|luk\s+)?"
                     r"lorem(?:\s+ipsum)?(?:\s+(?:metni|metin|yazisi|text))?"
                     r"(?:\s+(\d+)\s+(paragraf\w*|kelime\w*|cumle\w*|words?|paragraphs?))?"
                     r"(?:\s+(?:ver|uret\w*|olustur\w*|yaz|getir|goster|lazim|generate|lutfen|misin|musun))*", s)
    if not m:
        return None
    n = m.group(1) or m.group(3)
    unit = m.group(2) or m.group(4) or "paragraf"
    try:
        if unit.startswith(("kelime", "word")):
            txt = lorem_ipsum(words=int(n) if n else 50)
            label = f"{n or 50} kelime"
        elif unit.startswith("cumle"):
            k = int(n) if n else 3
            if not 1 <= k <= 100:
                raise DevToolError("Cümle sayısı 1 ile 100 arasında olmalı.")
            pars = lorem_ipsum(paragraphs=min(30, k // 4 + 2))
            sents = re.findall(r"[^.]+\.", pars.replace("\n\n", " "))
            txt = " ".join(x.strip() for x in sents[:k])
            label = f"{k} cümle"
        else:
            k = int(n) if n else 1
            txt = lorem_ipsum(paragraphs=k)
            label = f"{k} paragraf"
    except DevToolError as e:
        return f"**Lorem ipsum**\n\n{e}"
    return f"**Lorem ipsum** — {label}\n\n{txt}\n\n_Yer tutucu metindir; anlamı yoktur (Cicero'dan bozularak türetilmiş Latince)._"


# ============================================================== 19. sayı araçları

_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
# 3317044064679887385961981 ve üstü: 12 taban artık kanıt değildir (o sayı bu tabanların hepsine
# karşı güçlü sözde asaldır); ek tabanlarla olasılıksal test.
_MR_EXTRA = (41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131)
_SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)


def is_prime(n: int) -> bool:
    """Miller–Rabin; n < 3,3 × 10^24 için kesin (12 sabit taban), daha büyükte çok yüksek olasılıkla."""
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    bases = _MR_BASES if n < 3317044064679887385961981 else _MR_BASES + _MR_EXTRA
    for a in bases:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n: int) -> int:
    """Pollard–Brent rho: n'nin önemsiz olmayan bir bölenini bulur (n bileşik, tek)."""
    if n % 2 == 0:
        return 2
    for c in range(1, 200):
        y, r, q, g = 2, 1, 1, 1
        m = 128
        x = ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
            if r > 1 << 22:
                break
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if 1 < g < n:
            return g
    raise DevToolError("Bu sayı makul sürede çarpanlarına ayrılamadı.")


_FACTOR_LIMIT = 10 ** 24


def factorize(n: int) -> Dict[int, int]:
    """Asal çarpanlar: 360 → {2: 3, 3: 2, 5: 1}. |n| ≤ 10^24."""
    if n < 1:
        raise DevToolError("Çarpanlara ayırma için pozitif bir tam sayı ver.")
    if n > _FACTOR_LIMIT:
        raise DevToolError("Sayı çok büyük (en fazla 10^24 desteklenir).")
    out: Dict[int, int] = {}
    for p in _SMALL_PRIMES:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
    f = 101
    while f * f <= n and f < 20000:
        while n % f == 0:
            out[f] = out.get(f, 0) + 1
            n //= f
        f += 2
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        r = math.isqrt(m)
        if r * r == m:
            stack += [r, r]
            continue
        d = _rho(m)
        stack += [d, m // d]
    return dict(sorted(out.items()))


def divisors(n: int, limit: int = 100000) -> List[int]:
    """Tüm pozitif bölenler (sıralı). Bölen sayısı `limit`i aşarsa DevToolError."""
    fac = factorize(n)
    count = 1
    for e in fac.values():
        count *= e + 1
    if count > limit:
        raise DevToolError(f"{count} bölen var; listelemek için çok fazla.")
    ds = [1]
    for p, e in fac.items():
        ds = [d * p ** k for d in ds for k in range(e + 1)]
    return sorted(ds)


def gcd_list(nums: Sequence[int]) -> int:
    """EBOB (en büyük ortak bölen)."""
    g = 0
    for x in nums:
        g = math.gcd(g, int(x))
    return g


def lcm_list(nums: Sequence[int]) -> int:
    """EKOK (en küçük ortak kat). Biri 0 ise 0."""
    l_ = 1
    for x in nums:
        x = abs(int(x))
        if x == 0:
            return 0
        l_ = l_ * x // math.gcd(l_, x)
    return l_


_FIB_MAX = 20000


def fibonacci(n: int) -> int:
    """n. Fibonacci sayısı, F(0)=0, F(1)=1 (hızlı ikiye katlama, O(log n))."""
    if n < 0:
        raise DevToolError("Negatif sıra numarası desteklenmiyor.")
    if n > _FIB_MAX:
        raise DevToolError(f"En fazla F({_FIB_MAX}) hesaplıyorum (o bile ~4180 basamak).")

    def fd(k: int) -> Tuple[int, int]:
        if k == 0:
            return 0, 1
        a, b = fd(k >> 1)
        c = a * (2 * b - a)
        d = a * a + b * b
        return (d, c + d) if k & 1 else (c, d)
    return fd(n)[0]


_ROMAN = ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"),
          (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))
_ROMAN_RE = re.compile(r"M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})")


def to_roman(n: int) -> str:
    """1–3999 → Roma rakamı: 1987 → 'MCMLXXXVII'."""
    if not 1 <= n <= 3999:
        raise DevToolError("Standart Roma rakamları 1 ile 3999 arasını yazar (sıfır ve negatif yok).")
    out = []
    for v, s in _ROMAN:
        while n >= v:
            out.append(s)
            n -= v
    return "".join(out)


def from_roman(s: str) -> int:
    """'MCMLXXXVII' → 1987. Kurala aykırı yazım (ör. 'IIII', 'IC') → DevToolError."""
    t = s.strip().upper()
    if not t or not _ROMAN_RE.fullmatch(t):
        raise DevToolError(f"`{s}` kurallı bir Roma rakamı değil.")
    total, i = 0, 0
    for v, sym in _ROMAN:
        while t.startswith(sym, i):
            total += v
            i += len(sym)
    return total


_ONES_TR = ("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz")
_TENS_TR = ("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
_SCALES_TR = ("", "bin", "milyon", "milyar", "trilyon", "katrilyon", "kentilyon")
_DIGITS_TR = ("sıfır",) + _ONES_TR[1:]


def _tr_999(n: int) -> str:
    h, r = divmod(n, 100)
    t, o = divmod(r, 10)
    parts = []
    if h:
        parts.append(("" if h == 1 else _ONES_TR[h] + " ") + "yüz")
    if t:
        parts.append(_TENS_TR[t])
    if o:
        parts.append(_ONES_TR[o])
    return " ".join(parts)


def number_to_words_tr(value) -> str:
    """Sayıyı Türkçe yazıyla: 1234 → 'bin iki yüz otuz dört'; '-3,14' → 'eksi üç virgül bir dört'.

    Tam kısım 10^21'den küçük olmalı (kentilyon basamağına kadar)."""
    if isinstance(value, int):
        neg, ip, fp = value < 0, str(abs(value)), ""
    else:
        neg, ip, fp = _split_number(str(value))
    n = int(ip)
    if n >= 10 ** 21:
        raise DevToolError("En fazla 21 basamaklı tam kısım yazabilirim (kentilyonlar).")
    if n == 0:
        words = "sıfır"
    else:
        groups = []
        i = 0
        while n:
            n, g = divmod(n, 1000)
            if g:
                if i == 1 and g == 1:
                    groups.insert(0, "bin")
                else:
                    groups.insert(0, _tr_999(g) + (" " + _SCALES_TR[i] if i else ""))
            i += 1
        words = " ".join(groups)
    if fp:
        words += " virgül " + " ".join(_DIGITS_TR[int(c)] for c in fp)
    if neg and (int(ip) or (fp and int(fp))):
        words = "eksi " + words
    return words


_ONES_EN = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
            "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
            "nineteen")
_TENS_EN = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
_SCALES_EN = ("", "thousand", "million", "billion", "trillion", "quadrillion", "quintillion")


def _en_999(n: int) -> str:
    h, r = divmod(n, 100)
    parts = []
    if h:
        parts.append(_ONES_EN[h] + " hundred")
    if r:
        if r < 20:
            parts.append(_ONES_EN[r])
        else:
            t, o = divmod(r, 10)
            parts.append(_TENS_EN[t] + ("-" + _ONES_EN[o] if o else ""))
    return " ".join(parts)


def number_to_words_en(value) -> str:
    """İngilizce yazıyla: 1234 → 'one thousand two hundred thirty-four'."""
    if isinstance(value, int):
        neg, ip, fp = value < 0, str(abs(value)), ""
    else:
        neg, ip, fp = _split_number(str(value))
    n = int(ip)
    if n >= 10 ** 21:
        raise DevToolError("En fazla 21 basamaklı tam kısım.")
    if n == 0:
        words = "zero"
    else:
        groups, i = [], 0
        while n:
            n, g = divmod(n, 1000)
            if g:
                groups.insert(0, _en_999(g) + (" " + _SCALES_EN[i] if i else ""))
            i += 1
        words = " ".join(groups)
    if fp:
        words += " point " + " ".join(_ONES_EN[int(c)] for c in fp)
    if neg and (int(ip) or (fp and int(fp))):
        words = "minus " + words
    return words


def _superscript(n: int) -> str:
    return str(n).translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))


def _fact_str(fac: Dict[int, int]) -> str:
    return " × ".join(f"{p}{_superscript(e) if e > 1 else ''}" for p, e in fac.items())


def _big_int_str(n: int) -> str:
    s = str(n)
    if len(s) <= 120:
        return s
    return f"{s[:40]}…{s[-40:]} ({len(s)} basamak)"


_NUM = r"-?\d[\d.,]*"


def _int_tok(t: str) -> Optional[int]:
    t = t.replace(".", "") if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", t) else t
    return int(t) if re.fullmatch(r"-?\d+", t) else None


def _t_prime(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    m = re.fullmatch(r"(\d[\d.]*)\s+(?:sayisi\s+)?(?:bir\s+)?asal(?:\s+sayi)?\s*(?:mi|mu|midir|mi\s*dir|mi\s+degil\s+mi|mi\s+acaba)"
                     r"|asal\s+mi\s+(\d[\d.]*)|is\s+(\d[\d.]*)\s+(?:a\s+)?prime(?:\s+number)?|(\d[\d.]*)\s+is\s+prime",
                     s)
    if not m:
        return None
    n = _int_tok(next(g for g in m.groups() if g))
    if n is None:
        return None
    if n > 10 ** 200:
        return "**Asallık testi**\n\nSayı çok büyük (en fazla 200 basamak)."
    if n < 2:
        return (f"**{n} asal mı?** — **Hayır.**\n\nAsal sayılar 1'den büyük olmalıdır; 0 ve 1 tanım gereği "
                f"asal değildir.")
    if is_prime(n):
        note = ""
        if n >= 3317044064679887385961981:
            note = "\n\n_Miller–Rabin testi bu büyüklükte olasılıksaldır (yanılma olasılığı ihmal edilebilir)._"
        extra = " (en küçük ve tek çift asal)" if n == 2 else ""
        return f"**{n} asal mı?** — **Evet**, {n} bir asal sayıdır{extra}.{note}"
    sd = next((p for p in _SMALL_PRIMES if n % p == 0), None)
    if n <= _FACTOR_LIMIT:
        fac = factorize(n)
        return (f"**{n} asal mı?** — **Hayır.**\n\nEn küçük asal böleni **{min(fac)}** · "
                f"{n} = {_fact_str(fac)}")
    if sd:
        return f"**{_big_int_str(n)} asal mı?** — **Hayır.**\n\nEn küçük asal böleni **{sd}** (ör. {n} ÷ {sd} = {_big_int_str(n // sd)})."
    return f"**{_big_int_str(n)} asal mı?** — **Hayır** (Miller–Rabin testi bileşik olduğunu kanıtladı)."


def _t_factors(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    m = re.fullmatch(r"(\d[\d.]*)(?:\s+(?:in|nin|un|nun|i|yi|u|yu|sayisinin|sayisini|sayisi))?\s+"
                     r"(asal\s+)?(carpan\w*|bolen\w*)(?:\s+(?:ayir\w*|nedir|neler\w*|bul|hesapla|goster|listele|"
                     r"kac\s+tane|sayisi|nelerdir|ver|lutfen|ayirma))*"
                     r"|(?:factor(?:ize)?|prime\s+factors\s+of|divisors\s+of)\s+(\d+)"
                     r"|(\d[\d.]*)(?:\s+(?:in|nin|un|nun))?\s+kac\s+(?:tane\s+)?(bolen\w*)\s+(?:var\w*)", s)
    if not m:
        return None
    nt = m.group(1) or m.group(4) or m.group(5)
    n = _int_tok(nt)
    if n is None:
        return None
    if n < 1:
        return "**Çarpanlar**\n\nPozitif bir tam sayı ver."
    if n > _FACTOR_LIMIT:
        return "**Çarpanlar**\n\nSayı çok büyük (en fazla 10^24 desteklenir)."
    try:
        fac = factorize(n)
    except DevToolError as e:
        return f"**Çarpanlar**\n\n{e}"
    count = 1
    for e in fac.values():
        count *= e + 1
    lines = [f"**{n} — asal çarpanlar ve bölenler**", ""]
    if n == 1:
        lines.append("1'in asal çarpanı yoktur; tek böleni 1'dir.")
        return "\n".join(lines)
    lines.append(f"{n} = **{_fact_str(fac)}**" + ("  _(kendisi asal)_" if len(fac) == 1 and list(fac.values())[0] == 1 else ""))
    lines.append(f"\n- Bölen sayısı: **{count}**")
    if count <= 120:
        ds = divisors(n)
        lines.append(f"- Bölenler: {', '.join(str(d) for d in ds)}")
        lines.append(f"- Bölenlerin toplamı: {fmt_tr(sum(ds))}")
    return "\n".join(lines)


def _t_gcd(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    s = re.sub(r"[(),;]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    kw = re.search(r"\b(ebob\w*|obeb\w*|gcd|hcf|ekok\w*|okek\w*|lcm|en\s+buyuk\s+ortak\s+bolen\w*|"
                   r"en\s+kucuk\s+ortak\s+kat\w*)", s)
    if not kw:
        return None
    k = kw.group(1)
    want_lcm = bool(re.match(r"ekok|okek|lcm|en\s+kucuk", k))
    rest = (s[:kw.start()] + " " + s[kw.end():]).strip()
    words = rest.split()
    nums = []
    for w in words:
        v = _int_tok(w)
        if v is not None:
            nums.append(v)
        elif not re.fullmatch(r"ve|ile|in|nin|un|nun|i|u|yu|yi|si|su|sayilar\w*|nedir|kac|kactir|hesapla|bul|"
                              r"of|and|the|ne|ver|lutfen|olan|degeri|sonucu|=|\?|bu|su|bunlarin", w):
            return None
    if len(nums) < 2:
        return None
    if len(nums) > 20:
        return "**EBOB / EKOK**\n\nEn fazla 20 sayı ver."
    if any(abs(x) > 10 ** 30 for x in nums):
        return "**EBOB / EKOK**\n\nSayılar en fazla 10^30 olabilir."
    g = gcd_list(nums)
    l_ = lcm_list(nums)
    ns = ", ".join(str(x) for x in nums)
    main = (f"**EKOK({ns}) = {l_}** (en küçük ortak kat)" if want_lcm
            else f"**EBOB({ns}) = {g}** (en büyük ortak bölen)")
    other = (f"EBOB (en büyük ortak bölen) = {g}" if want_lcm else f"EKOK (en küçük ortak kat) = {l_}")
    extra = ""
    if len(nums) == 2 and all(x > 0 for x in nums):
        extra = f"\n\n_İki sayı için: EBOB × EKOK = {nums[0]} × {nums[1]} = {nums[0] * nums[1]}_"
    return f"{main}\n\n- {other}{extra}"


def _t_fib(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    if "fib" not in s:
        return None
    s = re.sub(r"[()]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"(\d)\.(?=\s|$)", r"\1", s)          # '30. fibonacci' → '30 fibonacci'
    ordsuf = r"(?:\s+(?:inci|nci|uncu|ncu|ıncı|nci|uncu|th|st|nd|rd))?"
    noun = r"(?:\s+(?:sayi\w*|terim\w*|eleman\w*|number))?"
    tail = r"(?:\s+(?:nedir|kac|kactir|ne|hesapla|bul|ne\s+olur|degeri|goster|ver|is|lutfen))*"
    m = re.fullmatch(r"(?:fibonacci|fib)(?:\s+(?:sayisi|dizisi|terimi|number))?\s+(\d+)" + ordsuf + noun + tail, s) or \
        re.fullmatch(r"(\d+)" + ordsuf + r"\s+(?:fibonacci|fib)" + noun + tail, s) or \
        re.fullmatch(r"(?:fibonacci|fib)(?:\s+(?:nin|in|dizisinin))?\s+(\d+)" + ordsuf +
                     r"\s+(?:terim\w*|sayi\w*|eleman\w*)" + tail, s)
    if m:
        n = int(m.group(1))
        try:
            v = fibonacci(n)
        except DevToolError as e:
            return f"**Fibonacci**\n\n{e}"
        paras = [f"**Fibonacci** — F({n}) = **{_big_int_str(v)}**"]
        if n <= 30:
            paras.append(f"Dizi: {' '.join(str(fibonacci(i)) for i in range(n + 1))}")
        paras.append("_Kabul: F(0) = 0, F(1) = 1 (her terim önceki ikisinin toplamı)._")
        return "\n\n".join(paras)
    m = re.fullmatch(r"(?:ilk|first)\s+(\d+)\s+(?:fibonacci|fib)(?:\s+(?:sayi\w*|terim\w*|eleman\w*|numbers?|dizisi))?"
                     r"(?:\s+(?:nedir|neler\w*|listele|goster|yaz|yazdir|ver|lutfen|hesapla|nelerdir))*", s)
    if m:
        n = int(m.group(1))
        if not 1 <= n <= 500:
            return "**Fibonacci**\n\n1 ile 500 arasında terim sayısı ver."
        seq = [str(fibonacci(i)) for i in range(n)]
        body = " ".join(seq)
        return (f"**İlk {n} Fibonacci sayısı** (F(0)'dan başlayarak)\n\n```text\n{body}\n```")
    return None


def _t_roman(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    rw = r"(?:roma|romen|roman|rome)"
    tail = r"(?:\s+(?:yaz\w*|cevir\w*|donustur\w*|nedir|kac|kactir|ne|goster|olarak|nasil\s+yazilir|ile|karsiligi|lutfen|numeral\w*|ver))*"
    m = re.fullmatch(r"(\d+)(?:\s+(?:i|yi|u|yu|sayisini|sayisi|yili))?\s+" + rw +
                     r"(?:\s+(?:rakam\w*|sayi\w*|numeral\w*|harf\w*|ile))?" + tail, s) or \
        re.fullmatch(rw + r"(?:\s+(?:rakam\w*|sayi\w*|numeral\w*))?\s+(?:ile\s+)?(\d+)" + tail, s) or \
        re.fullmatch(r"(\d+)\s+in\s+roman(?:\s+numerals?)?", s)
    if m:
        n = int(m.group(1))
        try:
            r = to_roman(n)
        except DevToolError as e:
            return f"**Roma rakamı**\n\n{e}"
        return f"**Roma rakamı** — {n} = **{r}**\n\n_{_roman_breakdown(r)}_"
    # Roma → sayı
    st = raw.strip().rstrip("?!. ")
    m = re.fullmatch(r"([MDCLXVImdclxvi]+)(?:['’]\w*)?\s*(?:(?:kaç|kac|kaçtır|kactir|nedir|ne\s+demek|=|eder|sayısı|sayisi|"
                     r"roma\s+rakamı|roma\s+rakami|romen\s+rakamı|romen\s+rakami|roman\s+numeral|in\s+numbers|"
                     r"sayıya\s+çevir|sayiya\s+cevir|kaç\s+eder|kac\s+eder)\s*)+", st)
    m2 = re.fullmatch(rw + r"\s+(?:rakam\w*\s+)?([mdclxvi]+)(?:\s+(?:kac|kactir|nedir|ne|sayiya\s+cevir|cevir|"
                      r"eder|ne\s+demek))*", s)
    tok = None
    if m:
        tok = m.group(1)
        has_rw = bool(re.search(rw, s))
        if not (tok.isupper() and len(tok) >= 2) and not has_rw:
            return None
    elif m2:
        tok = m2.group(1)
    if not tok:
        return None
    try:
        v = from_roman(tok)
    except DevToolError:
        if m2 or re.search(rw, s):
            return f"**Roma rakamı**\n\n`{tok.upper()}` kurallı bir Roma rakamı değil (ör. 4 = IV, 9 = IX, 40 = XL; aynı harf en fazla 3 kez yan yana gelir)."
        return None
    return f"**Roma rakamı** — {tok.upper()} = **{v}**\n\n_{_roman_breakdown(tok.upper())}_"


def _roman_breakdown(r: str) -> str:
    parts, i = [], 0
    for v, sym in _ROMAN:
        while r.startswith(sym, i):
            parts.append(f"{sym}={v}")
            i += len(sym)
    return " + ".join(parts)


def _t_words(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    m = re.fullmatch(r"(" + _NUM + r")(?:\s+(?:sayisini|sayisinin|sayisi|i|yi|u|yu|nin|in|un|nun|rakamini|rakamlarini))?\s+"
                     r"(?:(ingilizce|english)\s+)?(?:yaziyla|yazi\s+ile|harflerle|kelimelerle|okunusu\w*|nasil\s+okunur|"
                     r"nasil\s+yazilir|yaziya\s+(?:cevir|dok|dokul\w*)|yaziya|in\s+words|okunus\w*|soyle\w*|oku)"
                     r"(?:\s+(?:yaz|yazar\s+misin|goster|nedir|ver|lutfen|cevir|soyle|yazilir|nasil|ingilizce))*", s)
    if not m:
        m2 = re.fullmatch(r"(?:yaziyla|yazi\s+ile)\s+(" + _NUM + r")", s)
        if not m2:
            return None
        num, eng = m2.group(1), False
    else:
        num = m.group(1)
        eng = bool(m.group(2)) or "in words" in s or "ingilizce" in s
    try:
        w = number_to_words_en(num) if eng else number_to_words_tr(num)
    except DevToolError as e:
        return f"**Yazıyla**\n\n{e}"
    other = number_to_words_tr(num) if eng else number_to_words_en(num)
    head = "**Yazıyla (İngilizce)**" if eng else "**Yazıyla**"
    return f"{head} — `{num}`\n\n**{w}**\n\n_{'Türkçe' if eng else 'İngilizce'}: {other}_"


def format_number(s: str) -> Dict[str, str]:
    """'1234567.891' → {'tr': '1.234.567,891', 'en': '1,234,567.891', 'si': '1 234 567,891',
    'sci': '1,234567891 × 10^6'}."""
    neg, ip, fp = _split_number(s)
    sign = "-" if neg and (int(ip) or (fp and int(fp))) else ""
    tr = sign + _group(ip, ".") + ("," + fp if fp else "")
    en = sign + _group(ip, ",") + ("." + fp if fp else "")
    si = sign + _group(ip, " ") + ("," + fp if fp else "")
    digits = (ip + fp).lstrip("0")
    if not digits:
        sci = "0"
    else:
        if int(ip):
            exp = len(ip) - 1
        else:
            exp = -(len(fp) - len(fp.lstrip("0")) + 1)
        sig = digits.rstrip("0") or "0"
        mant = sig[0] + ("," + sig[1:] if len(sig) > 1 else "")
        sci = f"{sign}{mant} × 10^{exp}"
    return {"tr": tr, "en": en, "si": si, "sci": sci}


def _t_numfmt(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    act = (r"(?:bicimlendir\w*|bicimle|formatla\w*|format|binlik\s+ayra\w*(?:\s+(?:ekle|koy|ile\s+yaz))?|"
           r"basamaklar\w*\s+ayir\w*|binliklere\s+ayir\w*|okunakli\s+yaz|ayrac\w*\s+(?:ekle|koy)|"
           r"noktala\w*|grupla\w*)")
    m = re.fullmatch(r"(" + _NUM + r")(?:\s+(?:sayisini|sayisi|i|yi|u|yu))?\s+" + act + r"(?:\s+(?:lutfen|et|yap))*", s) or \
        re.fullmatch(r"(?:sayi\s+)?" + act + r"\s+(" + _NUM + r")", s)
    if not m:
        return None
    num = m.group(1)
    try:
        f = format_number(num)
    except DevToolError as e:
        return f"**Sayı biçimlendirme**\n\n{e}"
    lines = [f"**Sayı biçimlendirme** — `{num}`", "",
             f"- Türkçe: **{f['tr']}**", f"- İngilizce: **{f['en']}**",
             f"- Boşluklu (SI): `{f['si']}`", f"- Bilimsel: `{f['sci']}`"]
    try:
        lines.append(f"- Okunuşu: {number_to_words_tr(num)}")
    except DevToolError:
        pass
    if re.fullmatch(r"-?\d+\.\d{3}", num):
        lines.append("\n_Not: tek nokta ondalık ayırıcı kabul edildi; binlik ayırıcıysa `1.234.567` gibi yaz._")
    return "\n".join(lines)


# ============================================================== 20. karmaşıklık tablosu

# (anahtar, başlık, tür, en iyi, ortalama, en kötü, ek bellek, not, takma adlar)
# tür "ds" ise en iyi/ortalama/en kötü yerine işlemler: [(işlem, ortalama, en kötü), ...]
COMPLEXITY: List[Dict[str, object]] = [
    {"key": "bubble", "title": "Kabarcık sıralama (bubble sort)", "group": "sort", "best": "O(n)", "avg": "O(n²)",
     "worst": "O(n²)", "space": "O(1)", "note": "En iyi durum: zaten sıralı dizi + erken çıkış (takas olmadıysa dur). Kararlı.",
     "aliases": ("bubble sort", "bubblesort", "kabarcik siralama", "kabarcik siralamasi", "kabarcik")},
    {"key": "insertion", "title": "Eklemeli sıralama (insertion sort)", "group": "sort", "best": "O(n)", "avg": "O(n²)",
     "worst": "O(n²)", "space": "O(1)", "note": "Neredeyse sıralı ve küçük dizilerde çok hızlıdır. Kararlı.",
     "aliases": ("insertion sort", "eklemeli siralama", "eklemeli siralamasi", "ekleme siralamasi",
                 "araya ekleme siralamasi", "insertion")},
    {"key": "selection", "title": "Seçmeli sıralama (selection sort)", "group": "sort", "best": "O(n²)",
     "avg": "O(n²)", "worst": "O(n²)", "space": "O(1)", "note": "Takas sayısı en fazla n−1; kararlı değildir.",
     "aliases": ("selection sort", "secmeli siralama", "secmeli siralamasi", "secme siralamasi", "selection")},
    {"key": "merge", "title": "Birleştirmeli sıralama (merge sort)", "group": "sort", "best": "O(n log n)",
     "avg": "O(n log n)", "worst": "O(n log n)", "space": "O(n)", "note": "Kararlı; bağlı listelerde ve harici sıralamada tercih edilir.",
     "aliases": ("merge sort", "mergesort", "birlestirmeli siralama", "birlestirmeli siralamasi",
                 "birlestirme siralamasi", "merge")},
    {"key": "quick", "title": "Hızlı sıralama (quicksort)", "group": "sort", "best": "O(n log n)",
     "avg": "O(n log n)", "worst": "O(n²)", "space": "O(log n)",
     "note": "En kötü durum kötü pivot seçiminde (ör. sıralı dizi + ilk eleman pivot); rastgele pivot ya da üçün ortancası bunu pratikte önler. Kararlı değildir.",
     "aliases": ("quicksort", "quick sort", "hizli siralama", "hizli siralamasi", "quick")},
    {"key": "heapsort", "title": "Yığın sıralama (heap sort)", "group": "sort", "best": "O(n log n)",
     "avg": "O(n log n)", "worst": "O(n log n)", "space": "O(1)", "note": "Yerinde ve en kötü durumda da O(n log n); kararlı değildir.",
     "aliases": ("heap sort", "heapsort", "yigin siralamasi", "yigin siralama", "heap siralama", "heap siralamasi")},
    {"key": "counting", "title": "Sayarak sıralama (counting sort)", "group": "sort", "best": "O(n + k)",
     "avg": "O(n + k)", "worst": "O(n + k)", "space": "O(n + k)", "note": "k = değer aralığı; küçük tam sayı aralıklarında doğrusal.",
     "aliases": ("counting sort", "sayma siralamasi", "sayarak siralama", "sayma siralama")},
    {"key": "radix", "title": "Taban sıralaması (radix sort)", "group": "sort", "best": "O(d·(n + b))",
     "avg": "O(d·(n + b))", "worst": "O(d·(n + b))", "space": "O(n + b)", "note": "d = basamak sayısı, b = taban (ör. 10 ya da 256).",
     "aliases": ("radix sort", "radix", "taban siralamasi", "basamak siralamasi")},
    {"key": "bucket", "title": "Kova sıralaması (bucket sort)", "group": "sort", "best": "O(n + k)",
     "avg": "O(n + k)", "worst": "O(n²)", "space": "O(n + k)", "note": "Düzgün dağılımlı verilerde hızlı; hepsi tek kovaya düşerse O(n²).",
     "aliases": ("bucket sort", "kova siralamasi", "kova siralama")},
    {"key": "shell", "title": "Shell sıralaması", "group": "sort", "best": "O(n log n)",
     "avg": "boşluk dizisine bağlı", "worst": "O(n²)", "space": "O(1)",
     "note": "En kötü O(n²) Shell'in orijinal boşluk dizisi içindir; Knuth dizisiyle O(n^1.5).",
     "aliases": ("shell sort", "shellsort", "kabuk siralamasi")},
    {"key": "timsort", "title": "Timsort", "group": "sort", "best": "O(n)", "avg": "O(n log n)",
     "worst": "O(n log n)", "space": "O(n)", "note": "Python `sorted()` ve Java'nın nesne sıralaması kullanır; kararlı.",
     "aliases": ("timsort", "tim sort", "python sorted", "python sort")},
    {"key": "introsort", "title": "Introsort", "group": "sort", "best": "O(n log n)", "avg": "O(n log n)",
     "worst": "O(n log n)", "space": "O(log n)", "note": "Quicksort ile başlar, derinlik artınca heap sort'a geçer (C++ `std::sort` uygulamaları).",
     "aliases": ("introsort", "std sort", "intro sort")},
    {"key": "linear", "title": "Doğrusal arama (linear search)", "group": "search", "best": "O(1)", "avg": "O(n)",
     "worst": "O(n)", "space": "O(1)", "note": "Sırasız verilerde tek seçenek.",
     "aliases": ("linear search", "dogrusal arama", "lineer arama", "sirali arama", "sequential search")},
    {"key": "binary", "title": "İkili arama (binary search)", "group": "search", "best": "O(1)", "avg": "O(log n)",
     "worst": "O(log n)", "space": "O(1)", "note": "Dizi SIRALI olmalı. Özyinelemeli sürüm O(log n) yığın kullanır.",
     "aliases": ("binary search", "ikili arama", "ikiye bolerek arama", "binary arama", "yarilama arama")},
    {"key": "jump", "title": "Atlamalı arama (jump search)", "group": "search", "best": "O(1)", "avg": "O(√n)",
     "worst": "O(√n)", "space": "O(1)", "note": "Sıralı dizi gerekir; adım boyu √n.",
     "aliases": ("jump search", "atlamali arama")},
    {"key": "interp", "title": "Enterpolasyon araması", "group": "search", "best": "O(1)", "avg": "O(log log n)",
     "worst": "O(n)", "space": "O(1)", "note": "Sıralı ve düzgün dağılımlı verilerde ortalama O(log log n).",
     "aliases": ("interpolation search", "enterpolasyon arama", "enterpolasyon aramasi", "interpolasyon arama")},
    {"key": "array", "title": "Dizi (dinamik dizi / Python list)", "group": "ds", "kind": "ds",
     "ops": (("Erişim (indeksle)", "O(1)", "O(1)"), ("Arama", "O(n)", "O(n)"),
             ("Sona ekleme", "O(1) amortize", "O(n) (yeniden boyutlama)"), ("Başa/araya ekleme", "O(n)", "O(n)"),
             ("Silme", "O(n)", "O(n)")), "space": "O(n)",
     "note": "Sondan silme (`pop()`) O(1)'dir.",
     "aliases": ("dizi", "array", "dinamik dizi", "dynamic array", "arraylist", "python list", "python listesi", "vector")},
    {"key": "linkedlist", "title": "Bağlı liste", "group": "ds", "kind": "ds",
     "ops": (("Erişim (indeksle)", "O(n)", "O(n)"), ("Arama", "O(n)", "O(n)"), ("Başa ekleme", "O(1)", "O(1)"),
             ("Düğümü bilinen yere ekleme/silme", "O(1)", "O(1)"), ("Sona ekleme (kuyruk işaretçisiyle)", "O(1)", "O(1)")),
     "space": "O(n)", "note": "Tek yönlü listede bir düğümü silmek için öncekini bulmak O(n) sürer.",
     "aliases": ("linked list", "bagli liste", "baglantili liste", "linkedlist")},
    {"key": "stack", "title": "Yığıt (stack)", "group": "ds", "kind": "ds",
     "ops": (("push", "O(1)", "O(1)"), ("pop", "O(1)", "O(1)"), ("peek (tepeye bakma)", "O(1)", "O(1)"),
             ("Arama", "O(n)", "O(n)")), "space": "O(n)", "note": "Dizi tabanlıysa push amortize O(1).",
     "aliases": ("stack", "yigit", "yigin veri yapisi", "yigin")},
    {"key": "queue", "title": "Kuyruk (queue)", "group": "ds", "kind": "ds",
     "ops": (("enqueue (ekleme)", "O(1)", "O(1)"), ("dequeue (çıkarma)", "O(1)", "O(1)"), ("Arama", "O(n)", "O(n)")),
     "space": "O(n)", "note": "Python'da `list.pop(0)` O(n)'dir; `collections.deque` kullan.",
     "aliases": ("queue", "kuyruk", "deque")},
    {"key": "hash", "title": "Hash tablosu (dict / HashMap)", "group": "ds", "kind": "ds",
     "ops": (("Arama", "O(1)", "O(n)"), ("Ekleme", "O(1)", "O(n)"), ("Silme", "O(1)", "O(n)")), "space": "O(n)",
     "note": "En kötü durum: tüm anahtarlar aynı kovaya çarpışırsa. Ortalama O(1) iyi bir hash fonksiyonu varsayar.",
     "aliases": ("hash tablosu", "hash table", "hash map", "hashmap", "hash tablo", "karma tablosu", "sozluk",
                 "dictionary", "python dict", "dict", "hashset", "hash set", "hash")},
    {"key": "bst", "title": "İkili arama ağacı (BST)", "group": "ds", "kind": "ds",
     "ops": (("Arama", "O(log n)", "O(n)"), ("Ekleme", "O(log n)", "O(n)"), ("Silme", "O(log n)", "O(n)")),
     "space": "O(n)", "note": "Dengesiz ağaç (ör. sıralı ekleme) bağlı listeye dönüşür → O(n).",
     "aliases": ("ikili arama agaci", "binary search tree", "bst")},
    {"key": "balanced", "title": "Dengeli ağaç (AVL / kırmızı-siyah)", "group": "ds", "kind": "ds",
     "ops": (("Arama", "O(log n)", "O(log n)"), ("Ekleme", "O(log n)", "O(log n)"), ("Silme", "O(log n)", "O(log n)")),
     "space": "O(n)", "note": "Java `TreeMap`, C++ `std::map` kırmızı-siyah ağaç kullanır.",
     "aliases": ("avl", "avl agaci", "red black tree", "red black", "kirmizi siyah agac", "dengeli agac",
                 "balanced bst", "treemap")},
    {"key": "heap", "title": "İkili yığın (binary heap / öncelik kuyruğu)", "group": "ds", "kind": "ds",
     "ops": (("Ekleme", "O(1) ortalama", "O(log n)"), ("En küçüğü/büyüğü çıkarma", "O(log n)", "O(log n)"),
             ("En küçüğe/büyüğe bakma", "O(1)", "O(1)"), ("Diziden yığın kurma (heapify)", "O(n)", "O(n)")),
     "space": "O(n)", "note": "Python `heapq`, Java `PriorityQueue`.",
     "aliases": ("binary heap", "ikili yigin", "oncelik kuyrugu", "priority queue", "min heap", "max heap", "heap", "heapq")},
    {"key": "trie", "title": "Trie (önek ağacı)", "group": "ds", "kind": "ds",
     "ops": (("Ekleme", "O(m)", "O(m)"), ("Arama", "O(m)", "O(m)"), ("Önekle başlayanları bulma", "O(m + sonuç)", "O(m + sonuç)")),
     "space": "O(toplam karakter)", "note": "m = anahtar uzunluğu; anahtar sayısından bağımsızdır.",
     "aliases": ("trie", "onek agaci", "prefix tree")},
    {"key": "btree", "title": "B-ağacı / B+ ağacı", "group": "ds", "kind": "ds",
     "ops": (("Arama", "O(log n)", "O(log n)"), ("Ekleme", "O(log n)", "O(log n)"), ("Silme", "O(log n)", "O(log n)")),
     "space": "O(n)", "note": "Veritabanı indekslerinin temeli; disk okumasını en aza indirir.",
     "aliases": ("b tree", "b agaci", "btree", "b+ tree", "b+ agaci")},
    {"key": "unionfind", "title": "Birleşim-bul (union-find / disjoint set)", "group": "ds", "kind": "ds",
     "ops": (("find", "O(α(n)) amortize", "O(log n)"), ("union", "O(α(n)) amortize", "O(log n)")),
     "space": "O(n)", "note": "Yol sıkıştırma + rütbe ile; α ters Ackermann fonksiyonu (pratikte ≤ 4).",
     "aliases": ("union find", "disjoint set", "ayrik kume", "birlesim bul", "dsu")},
    {"key": "bfs", "title": "Genişlik öncelikli arama (BFS)", "group": "graph", "best": "O(V + E)", "avg": "O(V + E)",
     "worst": "O(V + E)", "space": "O(V)", "note": "Ağırlıksız grafta en kısa yolu bulur. V = düğüm, E = kenar.",
     "aliases": ("bfs", "genislik oncelikli arama", "breadth first search", "enine arama", "genislik oncelikli")},
    {"key": "dfs", "title": "Derinlik öncelikli arama (DFS)", "group": "graph", "best": "O(V + E)", "avg": "O(V + E)",
     "worst": "O(V + E)", "space": "O(V)", "note": "Döngü bulma, topolojik sıralama, bağlı bileşenler.",
     "aliases": ("dfs", "derinlik oncelikli arama", "depth first search", "derinlik oncelikli")},
    {"key": "dijkstra", "title": "Dijkstra", "group": "graph", "best": "O((V + E) log V)", "avg": "O((V + E) log V)",
     "worst": "O((V + E) log V)", "space": "O(V)",
     "note": "İkili yığınla. Dizi ile O(V²), Fibonacci yığınıyla O(E + V log V). Negatif ağırlıklı kenarla çalışmaz.",
     "aliases": ("dijkstra",)},
    {"key": "bellman", "title": "Bellman–Ford", "group": "graph", "best": "O(E)", "avg": "O(V·E)", "worst": "O(V·E)",
     "space": "O(V)", "note": "Negatif kenarlarla çalışır, negatif döngüyü tespit eder. En iyi durum erken çıkışla.",
     "aliases": ("bellman ford", "bellman")},
    {"key": "floyd", "title": "Floyd–Warshall", "group": "graph", "best": "O(V³)", "avg": "O(V³)", "worst": "O(V³)",
     "space": "O(V²)", "note": "Tüm düğüm çiftleri arası en kısa yollar.",
     "aliases": ("floyd warshall", "floyd")},
    {"key": "astar", "title": "A* araması", "group": "graph", "best": "sezgisele bağlı", "avg": "sezgisele bağlı",
     "worst": "O(b^d)", "space": "O(b^d)", "note": "b = dallanma, d = çözüm derinliği. İyi (kabul edilebilir) sezgisel aramayı çok daraltır.",
     "aliases": ("a*", "a star", "a yildiz", "astar")},
    {"key": "prim", "title": "Prim (en küçük kapsayan ağaç)", "group": "graph", "best": "O(E log V)",
     "avg": "O(E log V)", "worst": "O(E log V)", "space": "O(V)", "note": "İkili yığınla; komşuluk matrisiyle O(V²).",
     "aliases": ("prim",)},
    {"key": "kruskal", "title": "Kruskal (en küçük kapsayan ağaç)", "group": "graph", "best": "O(E log E)",
     "avg": "O(E log E)", "worst": "O(E log E)", "space": "O(V)", "note": "Kenar sıralama baskındır; birleşim-bul ile. O(E log E) = O(E log V).",
     "aliases": ("kruskal",)},
    {"key": "topo", "title": "Topolojik sıralama", "group": "graph", "best": "O(V + E)", "avg": "O(V + E)",
     "worst": "O(V + E)", "space": "O(V)", "note": "Yalnızca yönlü döngüsüz graflarda (DAG). Kahn ya da DFS.",
     "aliases": ("topological sort", "topolojik siralama", "topolojik siralamasi")},
    {"key": "kmp", "title": "KMP metin arama", "group": "string", "best": "O(n + m)", "avg": "O(n + m)",
     "worst": "O(n + m)", "space": "O(m)", "note": "n = metin, m = desen uzunluğu.",
     "aliases": ("kmp", "knuth morris pratt")},
    {"key": "rabinkarp", "title": "Rabin–Karp", "group": "string", "best": "O(n + m)", "avg": "O(n + m)",
     "worst": "O(n·m)", "space": "O(1)", "note": "Kayan hash; en kötü durum çok sayıda hash çakışmasında.",
     "aliases": ("rabin karp", "rabin-karp")},
    {"key": "fib", "title": "Fibonacci hesaplama", "group": "misc", "best": "O(log n)", "avg": "—", "worst": "O(φⁿ)",
     "space": "O(1)–O(n)",
     "note": "Saf özyineleme O(φⁿ) ≈ O(1,618ⁿ) (çoğu kaynakta üst sınır O(2ⁿ)); memoization/döngü O(n); matris ya da hızlı ikiye katlama O(log n) çarpma.",
     "aliases": ("fibonacci",)},
    {"key": "knapsack", "title": "0/1 sırt çantası (DP)", "group": "misc", "best": "O(n·W)", "avg": "O(n·W)",
     "worst": "O(n·W)", "space": "O(n·W) ya da O(W)", "note": "W = kapasite; sözde-polinom (W sayısal büyüklüktür).",
     "aliases": ("knapsack", "sirt cantasi", "0 1 knapsack", "sirt cantasi problemi")},
    {"key": "lcs", "title": "En uzun ortak alt dizi (LCS)", "group": "misc", "best": "O(n·m)", "avg": "O(n·m)",
     "worst": "O(n·m)", "space": "O(n·m)", "note": "Yalnızca uzunluk gerekiyorsa iki satırla O(min(n, m)) bellek.",
     "aliases": ("lcs", "en uzun ortak alt dizi", "longest common subsequence")},
    {"key": "edit", "title": "Düzenleme mesafesi (Levenshtein)", "group": "misc", "best": "O(n·m)", "avg": "O(n·m)",
     "worst": "O(n·m)", "space": "O(n·m)", "note": "İki satırla O(min(n, m)) bellek.",
     "aliases": ("edit distance", "levenshtein", "duzenleme mesafesi")},
    {"key": "euclid", "title": "Öklid algoritması (EBOB)", "group": "misc", "best": "O(1)", "avg": "O(log min(a, b))",
     "worst": "O(log min(a, b))", "space": "O(1)", "note": "En kötü durum ardışık Fibonacci sayılarıdır (Lamé teoremi).",
     "aliases": ("oklid", "euclid", "ebob algoritmasi", "gcd algoritmasi", "oklid algoritmasi")},
    {"key": "sieve", "title": "Eratosthenes kalburu", "group": "misc", "best": "O(n log log n)",
     "avg": "O(n log log n)", "worst": "O(n log log n)", "space": "O(n)", "note": "n'ye kadar tüm asalları bulur.",
     "aliases": ("eratosthenes", "eratosten", "eratosten kalburu", "sieve", "eratosthenes kalburu")},
    {"key": "matmul", "title": "Matris çarpımı", "group": "misc", "best": "O(n³)", "avg": "O(n³)", "worst": "O(n³)",
     "space": "O(n²)", "note": "Saf yöntem. Strassen: O(n^log₂7) ≈ O(n^2.807).",
     "aliases": ("matris carpimi", "matrix multiplication", "strassen", "matris carpma")},
    {"key": "quickselect", "title": "Quickselect (k. en küçük)", "group": "misc", "best": "O(n)", "avg": "O(n)",
     "worst": "O(n²)", "space": "O(1)", "note": "Medyanların medyanı pivotuyla en kötü O(n).",
     "aliases": ("quickselect", "hizli secim")},
    {"key": "fastpow", "title": "Hızlı üs alma (kare alarak)", "group": "misc", "best": "O(log n)", "avg": "O(log n)",
     "worst": "O(log n)", "space": "O(1)", "note": "Python `pow(a, n, m)` bunu kullanır.",
     "aliases": ("hizli us alma", "fast exponentiation", "binary exponentiation", "us alma", "kare alarak us alma")},
    {"key": "perm", "title": "Tüm permütasyonlar / alt kümeler", "group": "misc", "best": "O(n·n!)",
     "avg": "O(n·n!)", "worst": "O(n·n!)", "space": "O(n)", "note": "Alt kümelerin tamamı: O(n·2ⁿ).",
     "aliases": ("permutasyon", "permutasyonlar", "permutation", "permutations", "alt kume", "alt kumeler", "subsets", "powerset")},
    {"key": "tsp", "title": "Gezgin satıcı problemi (TSP)", "group": "misc", "best": "O(n²·2ⁿ)", "avg": "O(n²·2ⁿ)",
     "worst": "O(n!)", "space": "O(n·2ⁿ)", "note": "Kaba kuvvet O(n!); Held–Karp dinamik programlama O(n²·2ⁿ). NP-zor.",
     "aliases": ("tsp", "gezgin satici", "traveling salesman", "travelling salesman", "held karp")},
]

_CX_WORDS = re.compile(r"\b(?:karmasiklig\w*|karmasiklik\w*|big o|big-o|bigo|o notasyon\w*|complexity|"
                       r"zaman maliyet\w*|time complexity|space complexity|kac adimda|asimptotik)\b")
_CX_GROUPS = {"sort": ("siralama algoritmalari", "siralama algoritmasi", "sorting algorithms", "siralamalar",
                       "siralama"),
              "ds": ("veri yapilari", "data structures", "veri yapisi"),
              "graph": ("graf algoritmalari", "graph algorithms"),
              "search": ("arama algoritmalari", "search algorithms")}


def complexity_lookup(text: str) -> List[Dict[str, object]]:
    """Metinde geçen algoritma/veri yapılarının karmaşıklık kayıtları (en uzun eşleşme önce)."""
    t = " " + fold(text) + " "
    found: List[Tuple[int, Dict[str, object]]] = []
    taken: List[Tuple[int, int]] = []
    pairs = sorted(((a, e) for e in COMPLEXITY for a in e["aliases"]), key=lambda x: -len(x[0]))
    for alias, e in pairs:
        suf = r"(?:[a-z]{0,6})" if len(alias) >= 5 and " " not in alias[-3:] else ""
        for m in re.finditer(r"(?<![\w*+])" + re.escape(alias) + suf + r"(?![\w*+])", t):
            span = (m.start(), m.end())
            if any(not (span[1] <= a or span[0] >= b) for a, b in taken):
                continue
            taken.append(span)
            if all(e is not x for _, x in found):
                found.append((m.start(), e))
    return [e for _, e in sorted(found, key=lambda x: x[0])]


def _cx_table(entries: Sequence[Dict[str, object]]) -> str:
    algos = [e for e in entries if e.get("kind") != "ds"]
    dss = [e for e in entries if e.get("kind") == "ds"]
    out = []
    if algos:
        out.append("| Algoritma | En iyi | Ortalama | En kötü | Ek bellek |")
        out.append("|---|---|---|---|---|")
        for e in algos:
            out.append(f"| {e['title']} | {e['best']} | {e['avg']} | {e['worst']} | {e['space']} |")
    for e in dss:
        if out:
            out.append("")
        out.append(f"**{e['title']}** (bellek: {e['space']})")
        out.append("")
        out.append("| İşlem | Ortalama | En kötü |")
        out.append("|---|---|---|")
        for op, avg, worst in e["ops"]:
            out.append(f"| {op} | {avg} | {worst} |")
    if len(entries) <= 3:
        notes = [f"- **{e['title']}:** {e['note']}" for e in entries if e.get("note")]
        if notes:
            out.append("")
            out += notes
    return "\n".join(out)


def _t_complexity(raw: str, lo: str) -> Optional[str]:
    f = fold(raw)
    if not _CX_WORDS.search(f) and not re.search(r"\bo\s*\(\s*n", f):
        return None
    entries = complexity_lookup(raw)
    title = "Karmaşıklık"
    if not entries:
        for g, names in _CX_GROUPS.items():
            if any(re.search(r"\b" + re.escape(n) + r"\w*\b", f) for n in names):
                entries = [e for e in COMPLEXITY if e["group"] == g]
                title = {"sort": "Sıralama algoritmaları", "ds": "Veri yapıları", "graph": "Graf algoritmaları",
                         "search": "Arama algoritmaları"}[g]
                break
    if not entries:
        if re.fullmatch(r"(?:(?:big o|karmasiklik|complexity)\s+)?(?:tablosu|table|cheat sheet|ozeti|listesi)"
                        r"(?:\s+(?:ver|goster|lutfen))*|(?:algoritma\s+)?karmasiklik\s+tablosu(?:\s+(?:ver|goster))*", f):
            entries = [e for e in COMPLEXITY if e["group"] in ("sort", "search")]
            title = "Karmaşıklık tablosu (sıralama + arama)"
        else:
            return None
    if len(entries) > 8 and title == "Karmaşıklık":
        entries = entries[:8]
    head = f"**{title}**" if title != "Karmaşıklık" else "**Zaman/bellek karmaşıklığı (Big-O)**"
    return head + "\n\n" + _cx_table(entries) + "\n\n_n = eleman sayısı. Ek bellek, girdinin kendisi dışındaki alandır._"


# ============================================================== 21. sürüm karşılaştırma

_VER_RE = re.compile(r"v?(\d+)((?:\.\d+){0,3})(?:-([0-9a-z.-]+))?(?:\+([0-9a-z.-]+))?", re.I)


def _parse_ver(s: str) -> Tuple[Tuple[int, ...], Optional[List[str]], str]:
    m = _VER_RE.fullmatch(s.strip())
    if not m:
        raise DevToolError(f"`{s}` geçerli bir sürüm numarası değil.")
    nums = (int(m.group(1)),) + tuple(int(x) for x in m.group(2).split(".")[1:] if x != "")
    pre = m.group(3).split(".") if m.group(3) else None
    return nums, pre, m.group(4) or ""


def compare_versions(a: str, b: str) -> int:
    """SemVer 2.0 önceliği: -1 (a < b), 0, 1. Eksik parçalar 0 sayılır; ön sürüm < kararlı sürüm;
    derleme üst verisi (+...) yok sayılır."""
    na, pa, _ = _parse_ver(a)
    nb, pb, _ = _parse_ver(b)
    n = max(len(na), len(nb))
    na += (0,) * (n - len(na))
    nb += (0,) * (n - len(nb))
    if na != nb:
        return -1 if na < nb else 1
    if pa is None and pb is None:
        return 0
    if pa is None:
        return 1
    if pb is None:
        return -1
    for x, y in zip(pa, pb):
        if x == y:
            continue
        xd, yd = x.isdigit(), y.isdigit()
        if xd and yd:
            return -1 if int(x) < int(y) else 1
        if xd != yd:
            return -1 if xd else 1          # sayısal tanımlayıcı alfasayısaldan küçüktür
        return -1 if x < y else 1
    if len(pa) == len(pb):
        return 0
    return -1 if len(pa) < len(pb) else 1


def semver_range(spec: str) -> Tuple[str, str]:
    """npm aralığı: '^1.2.3' → ('>=1.2.3', '<2.0.0') · '~1.2.3' → ('>=1.2.3', '<1.3.0')."""
    t = spec.strip()
    op, body = t[0], t[1:]
    if op not in "^~":
        raise DevToolError("Aralık `^` ya da `~` ile başlamalı.")
    nums, pre, _ = _parse_ver(body)
    if len(nums) > 3:
        raise DevToolError("SemVer en fazla üç sayı içerir (MAJOR.MINOR.PATCH).")
    given = len(nums)
    M, m_, p = (list(nums) + [0, 0, 0])[:3]
    low = f">={M}.{m_}.{p}" + (f"-{'.'.join(pre)}" if pre else "")
    if op == "~":
        hi = f"<{M + 1}.0.0" if given == 1 else f"<{M}.{m_ + 1}.0"
    else:
        if M > 0 or given == 1:
            hi = f"<{M + 1}.0.0"
        elif m_ > 0 or given == 2:
            hi = f"<0.{m_ + 1}.0"
        else:
            hi = f"<0.0.{p + 1}"
    return low, hi


def _t_semver(raw: str, lo: str) -> Optional[str]:
    s = _nx(raw)
    vword = re.search(r"\b(?:surum\w*|versiyon\w*|version\w*|semver|release|npm|package)\b", s)
    # ^ / ~ aralıkları
    m = re.fullmatch(r"(?:(?:npm|semver|package\s*json|surum)\s+)?([\^~]v?\d+(?:\.\d+){0,2}(?:-[0-9a-z.]+)?)"
                     r"(?:\s+(?:ne\s+demek\w*|nedir|ne|aralig\w*|kapsar\w*|hangi\s+surum\w*|anlami\w*|demek|"
                     r"ne\s+anlama\s+gelir|npm|semver|mean\w*|range|surum\w*|aralik|icin|neleri|kapsiyor|"
                     r"package\s*json))*", s)
    if m and ("." in m.group(1) or vword):
        spec = m.group(1)
        try:
            lo_, hi = semver_range(spec)
        except DevToolError as e:
            return f"**SemVer aralığı**\n\n{e}"
        kind = ("şapka (^): soldaki ilk sıfır olmayan parçayı sabit tutar, gerisi güncellenebilir"
                if spec[0] == "^" else "tilde (~): yalnızca yama (patch) güncellemelerine izin verir "
                                       "(yalnız ana sürüm verildiyse küçük sürümlere de)")
        return (f"**SemVer aralığı** — `{spec}`\n\n**{lo_} {hi}**\n\n_{kind.capitalize()}._")
    vers = [x for x in re.finditer(r"(?<![\w.])v?\d+(?:\.\d+){1,3}(?:-[0-9a-z.]+)?(?:\+[0-9a-z.]+)?(?![\w.])", s)]
    if len(vers) != 2:
        return None
    cmp_words = re.search(r"hangisi\s+(?:daha\s+)?(?:buyuk|kucuk|yeni|eski|guncel|ileri|sonra)\w*|karsilastir\w*|"
                          r"kiyasla\w*|\bvs\b|\bversus\b|buyuk\s+mu|kucuk\s+mu|yeni\s+mi|eski\s+mi|daha\s+(?:yeni|eski)|"
                          r"compare|which\s+is\s+(?:newer|older|greater|bigger|higher)|newer|\s[<>]=?\s", s)
    if not cmp_words:
        return None
    va, vb = vers[0].group(0), vers[1].group(0)
    if all(_DATE_RE.fullmatch(v) for v in (va, vb)):
        return None
    if not vword and not (va.startswith("v") or vb.startswith("v")):
        if va.count(".") < 2 and vb.count(".") < 2:
            return None          # '1.5 ile 1.10' ondalık sayı olabilir
    rest = (s[:vers[0].start()] + " " + s[vers[0].end():vers[1].start()] + " " + s[vers[1].end():]).strip()
    if not _all_words_match(rest, r"ile|ve|vs|versus|mi|mu|hangisi|daha|buyuk\w*|kucuk\w*|yeni\w*|eski\w*|"
                                  r"guncel\w*|ileri|sonra|karsilastir\w*|kiyasla\w*|surum\w*|versiyon\w*|"
                                  r"version\w*|semver|release|npm|package|compare|which|is|newer|older|"
                                  r"greater|bigger|higher|or|and|<|>|<=|>=|\?|=|hangi\w*|olan|than|the|"
                                  r"surumu|sence|acaba|from|to|nin|in|un|nun|den|dan|e|a|ye|ya"):
        return None
    try:
        c = compare_versions(va, vb)
    except DevToolError as e:
        return f"**Sürüm karşılaştırma**\n\n{e}"
    if c == 0:
        res = f"**{va} = {vb}** — eşit öncelikte (derleme üst verisi `+…` sıralamayı etkilemez)."
    else:
        big, small = (va, vb) if c > 0 else (vb, va)
        res = f"**{big}** daha büyük (daha yeni): `{big} > {small}`"
    na, pa, _ = _parse_ver(va)
    nb, pb, _ = _parse_ver(vb)
    notes = []
    if any(len(str(x)) != len(str(y)) for x, y in zip(na, nb)):
        notes.append("Parçalar metin olarak değil sayı olarak karşılaştırılır (10 > 9, yani 1.10 > 1.9).")
    if pa or pb:
        notes.append("Ön sürüm (`-alpha`, `-rc.1`) aynı numaralı kararlı sürümden küçüktür.")
    note = ("\n\n_" + " ".join(notes) + "_") if notes else ""
    nonsem = "" if len(na) == 3 and len(nb) == 3 else "\n\n_En az biri 3 parçalı SemVer değil; eksik parçalar 0 sayıldı._"
    return f"**Sürüm karşılaştırma** (SemVer)\n\n{res}{note}{nonsem}"


# ============================================================== giriş noktası

_LANG_WORDS = {
    "python", "java", "javascript", "typescript", "kotlin", "swift", "rust", "golang", "ruby", "php",
    "perl", "lua", "luau", "dart", "scala", "haskell", "elixir", "erlang", "clojure", "julia",
    "fortran", "cobol", "pascal", "delphi", "matlab", "powershell", "bash", "zig", "nim", "ocaml",
    "fsharp", "csharp", "cpp", "c++", "c#", "f#", "gdscript", "vbnet", "groovy", "crystal",
    "racket", "scheme", "lisp", "prolog", "solidity", "assembly", "nodejs",
}
_PARTICIPLE = re.compile(r"\b(?:yazan|bulan|hesaplayan|ceviren|donusturen|ureten|olusturan|yapan|sayan|"
                         r"siralayan|ayiran|cozen|kodlayan|test\s+eden|kontrol\s+eden|dogrulayan|"
                         r"bicimlendiren|gosteren|yazdiran|donduren|alan|veren)\b")
_CODE_REQ = re.compile(r"\b(?:kod(?:u|unu|lari|larini)?|program(?:i|ini)?|fonksiyon(?:u|unu)?|script(?:i|ini)?|"
                       r"betik|metod(?:u|unu)?|sinif(?:i|ini)?)\s+(?:yaz\w*|olustur\w*|uret\w*|ornegi\w*)\b|"
                       r"\b(?:ornek\s+kod\w*|kod\s+ornegi\w*|nasil\s+kodlanir|nasil\s+programlanir|"
                       r"implement\w*|uygula(?:masi|masini)?)\b")


def _code_intent(head: str) -> bool:
    """Mesaj kod yazdırma isteği mi? ('python'da md5 hesaplayan fonksiyon yaz' → evet)."""
    if _PARTICIPLE.search(head) or _CODE_REQ.search(head):
        return True
    toks = set(_words(head))
    if toks & _LANG_WORDS and re.search(r"\b(?:yaz|yazar|yazin|yazsana|kod\w*|program\w*|ornek\w*|"
                                        r"fonksiyon\w*|nasil)\b", head):
        return True
    return False


# (ad, fonksiyon) — sıra önemli: en özgül araç önce
_TOOLS: Tuple[Tuple[str, Callable[..., Optional[str]]], ...] = (
    ("json", _t_json), ("regex", _t_regex), ("base64", _t_base64), ("url", _t_url), ("hash", _t_hash),
    ("text", _t_text), ("cron", _t_cron), ("uuid", _t_uuid), ("password", _t_password),
    ("dice", _t_dice), ("coin", _t_coin), ("random", _t_random), ("lorem", _t_lorem),
    ("dates", _t_dates), ("http", _t_http), ("port", _t_port), ("chmod", _t_chmod), ("ip", _t_ip),
    ("semver", _t_semver), ("color", _t_color), ("unicode", _t_unicode),
    ("complexity", _t_complexity), ("prime", _t_prime), ("factors", _t_factors), ("gcd", _t_gcd),
    ("fibonacci", _t_fib), ("roman", _t_roman), ("words", _t_words), ("numfmt", _t_numfmt),
    ("units", _t_units), ("bases", _t_bases), ("bitwise", _t_bitwise),
)
TOOL_NAMES: Tuple[str, ...] = tuple(n for n, _ in _TOOLS)
_PAYLOAD_TOOLS = {"json", "regex", "base64", "url", "hash", "text", "unicode"}


def detect(text: str, state: Optional[dict] = None) -> Optional[Tuple[str, str]]:
    """(araç adı, Markdown yanıt) ya da None. Hata ayıklama ve test için; motor `handle`ı kullanır."""
    raw = (text or "").strip()
    if not raw or len(raw) > 200000:
        return None
    lo = _fl(raw)
    cut = min([i for i in (lo.find(":"), lo.find("\n")) if i >= 0] or [len(lo)])
    if _code_intent(lo[:cut]):
        return None
    st = state if isinstance(state, dict) else {}
    long_msg = len(raw) > 3000
    for name, fn in _TOOLS:
        if long_msg and name not in _PAYLOAD_TOOLS:
            continue                  # uzun yapıştırmalarda yalnızca 'komut: yük' araçları
        if name == "dates":
            out = fn(raw, lo, today=st.get("devtools.today"), now=st.get("devtools.now_ts"))
        elif name == "cron":
            out = fn(raw, lo, now=st.get("devtools.now"))
        else:
            out = fn(raw, lo)
        if out:
            return name, out
    return None


def handle(text: str, state: Optional[dict] = None) -> Optional[Reply]:
    """Geliştirici aracı isteğini yanıtlar; istek bu modüle ait değilse None.

    `state` (isteğe bağlı): son kullanılan araç `state["devtools.last"]`a yazılır. Testler için
    `devtools.today` (date), `devtools.now` (datetime, cron) ve `devtools.now_ts` (float) okunur."""
    try:
        r = detect(text, state)
    except Exception as exc:                      # sohbet asla çökmesin
        if os.environ.get("NEXUS_DEVTOOLS_STRICT"):
            raise
        if isinstance(state, dict):
            state["devtools.error"] = f"{type(exc).__name__}: {exc}"
        return None
    if not r:
        return None
    name, body = r
    if isinstance(state, dict):
        state["devtools.last"] = name
    return Reply(text=body, source="devtools")
