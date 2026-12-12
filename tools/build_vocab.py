"""tools/build_vocab.py — nexus-code'un 60.000 kelimelik sözlüğünü yerel kaynaklardan üretir.

Kullanım:
    python tools/build_vocab.py [--out nexus/data/vocab60k.tsv.gz] [--report] [--sample 300]

Hiçbir şey indirmez; yalnızca bu makinede zaten bulunan dosyaları okur:
  * İngilizce: zxcvbn sıklık listeleri (english_wikipedia, us_tv_and_film) + Grazie en.dic
    (yalnızca doğrulama), nexus'un kendi İngilizce kökleri.
  * Türkçe: Windows tr-TR .mui dosyaları (PE kaynak tabloları), Chromium/Electron tr.pak
    dosyaları, diğer Türkçe yerelleştirme dosyaları (OBS .ini, Steam, Notepad++ .xml, Qt .qm,
    NVIDIA .json ...), nexus'un kendi kökleri ve answer.py / facts.py metinleri.
  * Kod: dil paketlerinin keywords/builtins alanları, Pygments sözcük tabloları, Python stdlib.

Eksik kaynaklar raporlanır ve atlanır. Çıktı deterministiktir: aynı girdiler → bayt bayt aynı
dosya (kararlı sıralama, gzip mtime=0). Biçim: her satır `kelime<TAB>dil<TAB>etiketler`.
"""

from __future__ import annotations

import argparse
import ast
import builtins as _builtins_mod
import collections
import fnmatch
import glob
import gzip
import hashlib
import html
import importlib
import io
import json
import keyword
import os
import random
import re
import struct
import sys
import time
import zipfile
from typing import Callable, Dict, Iterable, List, Optional, Set, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from nexus.textutil import tr_lower  # noqa: E402

DEFAULT_OUT = os.path.join(ROOT, "nexus", "data", "vocab60k.tsv.gz")

TARGET_TOTAL = 60000
TARGET_TR = 24000
TARGET_CODE = 10000

LANG_KEYS = (
    "python", "javascript", "typescript", "java", "c", "cpp", "csharp",
    "go", "rust", "kotlin", "swift", "php", "ruby", "dart",
    "lua", "luau", "gdscript", "r", "julia", "perl", "scala",
    "haskell", "elixir", "clojure", "fsharp", "zig", "nim", "vbnet",
    "fortran", "pascal", "assembly", "sql", "bash", "powershell", "batch",
)
_LANG_ORDER = {k: i for i, k in enumerate(LANG_KEYS)}

# Büyük/küçük harf duyarsız dillerin tanımlayıcıları küçük harfe indirilir.
CASE_INSENSITIVE = {"sql", "batch", "fortran", "pascal", "assembly"}


# ---------------------------------------------------------------------------
# Kaynak yolları (ortam değişkenleri / argümanlarla değiştirilebilir)
# ---------------------------------------------------------------------------
def _env_list(name: str, default: List[str]) -> List[str]:
    val = os.environ.get(name)
    if not val:
        return default
    return [p for p in val.split(os.pathsep) if p]


_LOCALAPPDATA = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
_APPDATA = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
_WINDIR = os.environ.get("WINDIR") or r"C:\Windows"

DEFAULT_ZXCVBN = os.path.join(_LOCALAPPDATA, "Overwolf", "CefBrowserCache", "ZxcvbnData", "3")
DEFAULT_GRAZIE = (r"C:\Program Files\Android\Android Studio\plugins\grazie\lib"
                  r"\intellij.libraries.ai.grazie.spell.gec.engine.local.jar")
DEFAULT_MUI_DIRS = [
    os.path.join(_WINDIR, "System32", "tr-TR"),
    os.path.join(_WINDIR, "SysWOW64", "tr-TR"),
    os.path.join(_WINDIR, "tr-TR"),
]
DEFAULT_PAK_GLOBS = [
    r"C:\Program Files\Google\Chrome\Application\*\Locales\tr.pak",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\*\Locales\tr.pak",
]
DEFAULT_SCAN_ROOTS = [
    (r"C:\Program Files", 6),
    (r"C:\Program Files (x86)", 6),
    (_LOCALAPPDATA, 6),
    (_APPDATA, 5),
]
# Taramada aranan Türkçe yerelleştirme dosyaları (küçük harf desenler)
LOCALE_PATTERNS = ("tr.pak", "*_turkish.txt", "*_turkish-json.js", "tr-tr.ini", "tr_tr.json",
                   "tr-tr.json", "turkish.xml", "*_tr.qm", "tr.json")
SCAN_SKIP_DIRS = {"steamapps", "userdata", "appcache", "node_modules", "windowsapps", ".git",
                  "__pycache__", "site-packages", "cache", "caches", "logs", "temp", "tmp",
                  "depotcache", "shadercache", "querycache", "sdk-manifests", "jbr", "include",
                  "packages", "crashdumps", "gpucache", "code cache", "indexeddb", "local storage",
                  "service worker", "blob_storage", "session storage"}


# ---------------------------------------------------------------------------
# Türkçe yardımcı veriler
# ---------------------------------------------------------------------------
TR_LETTERS = "abcçdefgğhıijklmnoöprsştuüvyzâîû"
TR_SPECIFIC = set("çğıöşüÇĞİÖŞÜ")
_TR_GENUINE = set("çğıöşüÇĞÖŞÜİ")      # büyük "I" hariç: "INMARSAT" → "ınmarsat" kanıt sayılmaz
TR_VOWELS = set("aeıioöuüâîû")
_TR_WORD_RE = re.compile(r"^[a-zçğıöşüâîû]+$")
_TR_ALLOWED = set(TR_LETTERS)          # q, w, x Türk alfabesinde yok → reddedilir

# İngilizce ile çakışan ama Türkçede çok sık geçen çekirdek kelimeler (tr+en olarak tutulur).
TR_CORE = """
ve veya ya da ile ama fakat ancak lakin çünkü eğer ki de mi mı mu mü gibi kadar için göre
rağmen diye hem ne ise yani hatta bile sadece yalnız belki madem oysa halbuki
ben sen biz siz onlar bu şu bunlar şunlar beni seni onu bizi sizi onları bana sana ona bize size
onlara benim senin onun bizim sizin onların kendi kendim kendin kendisi
kim nasıl neden niçin niye nerede nereye nereden hangi hangisi kaç
bir iki üç dört beş altı yedi sekiz dokuz on yirmi otuz kırk elli altmış yetmiş seksen doksan
yüz bin milyon milyar sıfır
var yok evet hayır tamam peki olur değil lütfen teşekkürler teşekkür merhaba selam günaydın
görüşürüz hoşça kal
çok az daha en pek hiç her hep artık şimdi sonra önce bugün yarın dün şey herkes hiçbir bazı
birkaç tüm bütün iyi kötü güzel büyük küçük yeni eski ilk son
""".split()

TR_TWO_LETTER = set("""
ad ağ ak al an ar as aş at av ay az bu da de ek el en er et ev ha iç il in iş it iz ki ne
od ok ol on ot öç öd öl ön öz su şu üç ün üs ve ya ye uç un us ut mi mı mu mü ah oh eh
ab af ip ır is ok ud
""".split())

# Ortak Türkçe ek yüzeyleri: kök + ek ailesi kanıtı için (soldan sağa denenir).
TR_SUFFIXES = sorted(set("""
lar ler ı i u ü yı yi yu yü nı ni nu nü a e ya ye na ne da de ta te nda nde dan den tan ten
ndan nden ın in un ün nın nin nun nün yla yle la le sı si su sü ları leri ım im um üm ımız
imiz ınız iniz dır dir dur dür tır tir tur tür lı li lu lü sız siz suz süz lık lik luk lük
lığı liği luğu lüğü cı ci cu cü çı çi çu çü daki deki taki teki ki ken yken ma me mak mek
maz mez yor ıyor iyor uyor üyor dı di du dü tı ti tu tü mış miş muş müş acak ecek yacak yecek
malı meli sa se ar er ır ir ur ür ndı ndi ıl il ul ül ış iş uş üş ıp ip up üp yıp yip yup
yüp arak erek yarak yerek an en yan yen dık dik duk dük tık tik tuk tük ınca ince unca ünce
abil ebil yabil yebil sın sin sun sün lım lim ndaki ndeki nı ları dığı diği duğu düğü tığı
tiği tuğu tüğü ması mesi lerin ların lere lara lerde larda lerden lardan leriniz larınız
lerimiz larımız dır dir lan len laş leş ca ce ça çe cık cik cuk cük ımı imi umu ümü sını
sini sunu sünü ıyla iyle uyla üyle sıyla siyle suyla süyle ini ını unu ünü
""".split()), key=lambda s: (-len(s), s))
_SOFT = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}
# Tek başına kelime olmayan ek biçimleri ("%1 dır", "</b>'nın" artıkları)
TR_BARE_SUFFIX = set("""
dır dir dur dür tır tir tur tür ıdır idir udur üdür lar ler ları leri nın nin nun nün ın un ün
sı si sü yı yi yu yü nı nu nü dan den tan ten ndan nden nda nde yla yle sını sini ları lık lik
luk lük lığı liği sız siz suz süz cı ci cu cü çı çi çu çü daki deki taki teki ken yken ıyla iyle
""".split())
# İngilizce listelerdeki web/biçimlendirme artıkları
EN_STOP = {"https", "http", "www", "nbsp", "ndash", "mdash", "amp", "quot", "lt", "gt", "jpg",
           "jpeg", "png", "gif", "svg", "px", "isbn", "utc", "html", "htm", "php", "asp"}
# Yalnızca büyük harfle yazılan (özel ad) İngilizce kelimeler ilk N sırada ise tutulur
EN_PROPER_KEEP = 8000
# Parola/isim listelerinden alınacak ek kelimeler için en düşük en.dic sıklık sınıfı
EN_EXTRA_MIN_FR = 50
_LOAN_ONSETS = {"bl", "br", "dr", "fl", "fr", "gl", "gr", "kl", "kr", "pl", "pr", "sk", "sl",
                "sm", "sn", "sp", "st", "sv", "tr", "ps", "ks", "sf", "şp", "şt", "tv", "kv",
                "gn", "ft"}
# Türkçede (ek sınırında bile) görülmeyen harf çiftleri; "kütüp-hane", "an-ne" gibi çiftler serbest
_BAD_DIGRAPHS = ("ch", "ck", "gh", "wh", "ea", "ou", "ue", "ae", "oa", "ie", "ei", "au", "eu",
                 "yy", "cz", "tz", "dz", "sz")

# ---------------------------------------------------------------------------
# Küçük yardımcılar
# ---------------------------------------------------------------------------
_U16 = struct.Struct("<H")
_U32 = struct.Struct("<I")


def _u16(d: bytes, o: int) -> int:
    return _U16.unpack_from(d, o)[0]


def _u32(d: bytes, o: int) -> int:
    return _U32.unpack_from(d, o)[0]


def _read(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as fh:
            return fh.read()
    except OSError:
        return None


class Report:
    """Kaynak ve süzgeç istatistikleri (--report)."""

    def __init__(self) -> None:
        self.sources: List[Tuple[str, str, str]] = []   # (grup, yol, durum)
        self.counts: Dict[str, int] = collections.OrderedDict()
        self.notes: List[str] = []

    def src(self, group: str, path: str, status: str) -> None:
        self.sources.append((group, path, status))

    def count(self, key: str, val: int) -> None:
        self.counts[key] = val


# ---------------------------------------------------------------------------
# 1) Türkçe metin kaynakları
# ---------------------------------------------------------------------------
_RUN16 = re.compile(rb"(?:[\x09\x0a\x0d\x20-\x7e\xa0-\xff]\x00|[\x1e\x1f\x30\x31\x5e\x5f]\x01"
                    rb"|[\x13\x14\x18\x19\x1c\x1d\x26]\x20){3,}")
_RUN16BE = re.compile(rb"(?:\x00[\x09\x0a\x0d\x20-\x7e\xa0-\xff]|\x01[\x1e\x1f\x30\x31\x5e\x5f]"
                      rb"|\x20[\x13\x14\x18\x19\x1c\x1d\x26]){3,}")


def _pe_resources(data: bytes) -> Optional[List[Tuple[object, bytes]]]:
    """PE dosyasının kaynak dizinini dolaşır: [(tür, veri)]. Basit, yalnızca okuma."""
    if data[:2] != b"MZ" or len(data) < 0x40:
        return None
    pe = _u32(data, 0x3C)
    if data[pe:pe + 4] != b"PE\0\0":
        return None
    coff = pe + 4
    nsec = _u16(data, coff + 2)
    optsz = _u16(data, coff + 16)
    opt = coff + 20
    magic = _u16(data, opt)
    dd = opt + (96 if magic == 0x10B else 112)
    if _u32(data, dd - 4) < 3:
        return None
    res_rva = _u32(data, dd + 16)
    if not res_rva:
        return None
    secs = []
    for i in range(nsec):
        s = opt + optsz + 40 * i
        secs.append((_u32(data, s + 12), max(_u32(data, s + 8), _u32(data, s + 16)), _u32(data, s + 20)))

    def r2o(rva: int) -> Optional[int]:
        for va, size, raw in secs:
            if va <= rva < va + size:
                return rva - va + raw
        return None

    base = r2o(res_rva)
    if base is None:
        return None
    out: List[Tuple[object, bytes]] = []

    def walk(off: int, typ: object, depth: int) -> None:
        if depth > 3 or off + 16 > len(data):
            return
        n = _u16(data, off + 12) + _u16(data, off + 14)
        for i in range(n):
            e = off + 16 + 8 * i
            name, tgt = _u32(data, e), _u32(data, e + 4)
            key = ("#%d" % (name & 0x7FFFFFFF)) if name & 0x80000000 else name
            t = key if depth == 0 else typ
            if tgt & 0x80000000:
                walk(base + (tgt & 0x7FFFFFFF), t, depth + 1)
            else:
                rva, size = _u32(data, base + tgt), _u32(data, base + tgt + 4)
                o = r2o(rva)
                if o is not None:
                    out.append((t, data[o:o + size]))

    walk(base, None, 0)
    return out


def _string_table(blob: bytes) -> List[str]:
    o, res = 0, []
    while o + 2 <= len(blob):
        n = _u16(blob, o)
        o += 2
        if n:
            res.append(blob[o:o + 2 * n].decode("utf-16-le", "replace"))
            o += 2 * n
    return res


def _message_table(blob: bytes) -> List[str]:
    res: List[str] = []
    nb = _u32(blob, 0)
    for b in range(min(nb, 100000)):
        lo, hi, off = _u32(blob, 4 + 12 * b), _u32(blob, 8 + 12 * b), _u32(blob, 12 + 12 * b)
        for _ in range(lo, hi + 1):
            if off + 4 > len(blob):
                break
            ln, fl = _u16(blob, off), _u16(blob, off + 2)
            if ln < 4:
                break
            raw = blob[off + 4:off + ln]
            if fl & 1:
                res.append(raw.decode("utf-16-le", "replace").rstrip("\0"))
            else:
                try:
                    res.append(raw.decode("utf-8").rstrip("\0"))
                except UnicodeDecodeError:
                    res.append(raw.decode("cp1254", "replace").rstrip("\0"))
            off += ln
    return res


def _runs16(blob: bytes) -> List[str]:
    return [m.group().decode("utf-16-le", "replace") for m in _RUN16.finditer(blob)]


def mui_strings(path: str) -> List[str]:
    """Bir .mui (PE kaynak DLL) dosyasındaki metinler."""
    data = _read(path)
    if not data:
        return []
    try:
        res = _pe_resources(data)
    except Exception:
        res = None
    if not res:
        return _runs16(data)
    out: List[str] = []
    for typ, blob in res:
        try:
            if typ == 6:          # RT_STRING
                out.extend(_string_table(blob))
            elif typ == 11:       # RT_MESSAGETABLE
                out.extend(_message_table(blob))
            else:                 # iletişim kutusu, menü, HTML, ...
                out.extend(_runs16(blob))
        except Exception:
            out.extend(_runs16(blob))
    return out


def pak_strings(data: bytes) -> Optional[List[str]]:
    """Chromium .pak (v4/v5; Edge'in 32 bit kimlikli v5 düzeni dahil) metinleri."""
    if len(data) < 12:
        return None
    ver = _u32(data, 0)
    layouts = []
    if ver == 5:
        enc = data[4]
        layouts.append((enc, _u16(data, 8), 12, "<HI", 6))
        layouts.append((enc, _u32(data, 8), 16, "<II", 8))
    elif ver == 4:
        layouts.append((data[8], _u32(data, 4), 9, "<HI", 6))
    else:
        return None
    for enc, n, off, fmt, sz in layouts:
        try:
            ents = [struct.unpack_from(fmt, data, off + sz * i)[1] for i in range(n + 1)]
        except struct.error:
            continue
        if not ents or any(b < a for a, b in zip(ents, ents[1:])) or ents[-1] > len(data):
            continue
        out = []
        for i in range(n):
            blob = data[ents[i]:ents[i + 1]]
            if not blob:
                continue
            if enc == 2:
                out.append(blob.decode("utf-16-le", "replace"))
                continue
            try:
                out.append(blob.decode("utf-8"))
            except UnicodeDecodeError:
                continue
        return out
    return None


def qm_strings(data: bytes) -> List[str]:
    """Qt .qm çevirileri: etiket 0x03 + 32 bit uzunluk (BE) + UTF-16BE metin."""
    out: List[str] = []
    i = data.find(b"\x03")
    while 0 <= i < len(data) - 5:
        n = struct.unpack_from(">I", data, i + 1)[0]
        if 2 <= n <= 20000 and n % 2 == 0 and i + 5 + n <= len(data):
            try:
                txt = data[i + 5:i + 5 + n].decode("utf-16-be")
            except UnicodeDecodeError:
                txt = ""
            if txt and all(c.isprintable() or c in "\n\t\r" for c in txt):
                out.append(txt)
                i = data.find(b"\x03", i + 5 + n)
                continue
        i = data.find(b"\x03", i + 1)
    return out


_MOJIBAKE = re.compile("[ÃÄÅÂ][\u0080-\u017f\u2018-\u203a]")


def fix_mojibake(s: str) -> str:
    """UTF-8 baytları tek baytlı kod sayfasıyla çözülmüşse geri çevirir: 'dosyasÄ±' → 'dosyası'."""
    if not _MOJIBAKE.search(s):
        return s
    for enc in ("cp1254", "cp1252", "latin-1"):
        try:
            return s.encode(enc).decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue
    return s


def _json_values(obj: object, out: List[str]) -> None:
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for k in sorted(obj, key=str):
            _json_values(obj[k], out)
    elif isinstance(obj, list):
        for v in obj:
            _json_values(v, out)


def _decode_text(data: bytes) -> str:
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace")
    if data[:3] == b"\xef\xbb\xbf":
        data = data[3:]
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1254", "replace")


def locale_file_strings(path: str, data: bytes) -> List[str]:
    """Yerelleştirme dosyasındaki değer metinleri (anahtarlar değil)."""
    low = path.lower()
    if low.endswith(".pak"):
        return pak_strings(data) or []
    if low.endswith(".qm"):
        return qm_strings(data)
    text = _decode_text(data)
    out: List[str] = []
    if low.endswith(".js"):
        # webpack paketi: JSON.parse(`{...}`) — JS kaçışları (\\uXXXX, \\xXX) önce çözülür
        text = re.sub(r"\\u([0-9A-Fa-f]{4})|\\x([0-9A-Fa-f]{2})",
                      lambda m: chr(int(m.group(1) or m.group(2), 16)), text)
        out.extend(m.group(1) for m in re.finditer(r'"\s*:\s*"((?:[^"\\]|\\.)*)"', text))
        return out
    if low.endswith(".json"):
        a, b = text.find("{"), text.rfind("}")
        if a >= 0 and b > a:
            try:
                _json_values(json.loads(text[a:b + 1]), out)
                return out
            except ValueError:
                pass
        out.extend(m.group(1) for m in re.finditer(r'"\s*:\s*"((?:[^"\\]|\\.)*)"', text))
        return out
    if low.endswith(".ini"):
        for line in text.splitlines():
            if "=" in line and not line.lstrip().startswith((";", "#", "[")):
                val = line.split("=", 1)[1].strip()
                if len(val) >= 2 and val[0] == val[-1] == '"':
                    val = val[1:-1]
                out.append(val)
        return out
    if low.endswith(".xml"):
        for m in re.finditer(r'\b(?:name|value|text|title|description|tooltip)="([^"]*)"', text):
            out.append(html.unescape(m.group(1)))
        for m in re.finditer(r">([^<>]{2,})<", text):
            out.append(html.unescape(m.group(1)))
        return out
    if low.endswith(".txt"):          # Steam VDF: "anahtar" "değer"
        for m in re.finditer(r'"[^"\n]*"[ \t]+"((?:[^"\\\n]|\\.)*)"', text):
            out.append(m.group(1))
        return out
    return [ln for ln in text.splitlines() if ln.strip()]


def scan_locale_files(roots: List[Tuple[str, int]], rep: Report) -> List[str]:
    """Kök dizinlerde derinlik sınırlı arama: Türkçe yerelleştirme dosyaları."""
    found: List[str] = []
    for root, maxd in roots:
        if not os.path.isdir(root):
            rep.src("tarama", root, "yok")
            continue
        stack = [(root, 0)]
        while stack:
            d, depth = stack.pop()
            try:
                entries = sorted(os.scandir(d), key=lambda e: e.name)
            except OSError:
                continue
            for e in entries:
                try:
                    if e.is_dir(follow_symlinks=False):
                        if depth < maxd and e.name.lower() not in SCAN_SKIP_DIRS:
                            stack.append((e.path, depth + 1))
                    elif any(fnmatch.fnmatchcase(e.name.lower(), p) for p in LOCALE_PATTERNS):
                        found.append(os.path.normpath(e.path))
                except OSError:
                    continue
    return sorted(set(found), key=lambda p: p.lower())


def nexus_strings() -> List[str]:
    """nexus'un kendi Türkçe metinleri: answer.py / facts.py içindeki dize sabitleri."""
    out: List[str] = []
    for name in ("answer.py", "facts.py"):
        src = _read(os.path.join(ROOT, "nexus", name))
        if not src:
            continue
        try:
            tree = ast.parse(src.decode("utf-8"))
        except (SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                out.append(node.value)
    return out


# ---------------------------------------------------------------------------
# 2) Metin → kelime adayları
# ---------------------------------------------------------------------------
_TAG_RE = re.compile(r"<[^<>]{0,300}>")
_URL_RE = re.compile(r"\b[a-zA-Z][a-zA-Z0-9+.-]*://\S+|\bwww\.\S+|\S+@\S+\.\S+")
_PH_RE = re.compile(r"(?:%\d+(?:![^!\s]*!)?|%\d*\$?[a-zA-Z]|\$\d+|\$[A-Za-z_]\w*|\{[^{}]{0,80}\})"
                    r"(?:['’][^\W\d_]+|[^\W\d_]*)|\\[ntr]|%%")   # yapışık ek de atılır: "%1ıdır", "%1'in"
_AMP_RE = re.compile(r"&(?=[^\W\d_])")
_SPLIT_PUNCT = re.compile(r"[\s,;:!?()\[\]\"“”«»„…|*+=<>~^/\\•·]+")
_CAMEL = re.compile(r"[a-zçğıöşü][A-ZÇĞİÖŞÜ]")
_GLUED_ACRONYM = re.compile(r"^[A-ZÇĞİÖŞÜ]{2,}[a-zçğıöşü]")
_APOS = "'’‘`´"


def text_chunks(s: str) -> List[str]:
    """Bir kaynak metni ham kelime parçalarına böler (orijinal büyük/küçük harf korunur)."""
    if "&" in s and ";" in s:
        s = html.unescape(s)
    s = _TAG_RE.sub(" ", s)
    s = _URL_RE.sub(" ", s)
    s = _PH_RE.sub(" ", s)
    s = _AMP_RE.sub("", s)
    out = []
    for ch in _SPLIT_PUNCT.split(s):
        if ch[:1] in _APOS:
            continue                       # "</code>'ıdır": silinen bir öğenin eki
        ch = ch.strip(".-–—_'’‘`´")
        if not ch:
            continue
        if any(c.isdigit() for c in ch) or any(c in ch for c in "._@#$%&"):
            continue                       # dosya adı, sürüm, tanımlayıcı, ürün kodu
        for a in _APOS:
            if a in ch:
                ch = ch.split(a, 1)[0]     # Windows'un → Windows (kesme işaretinden sonrası ek)
        for part in ch.split("-"):
            part = part.strip("–—")
            if len(part) >= 2 and part.isalpha():
                out.append(part)
    return out


def raw_token_ok(tok: str) -> bool:
    if _CAMEL.search(tok):
        return False                       # DeviceManager, iPhone
    if tok.isupper() and len(tok) <= 4 and not (set(tok) & TR_SPECIFIC):
        return False                       # USB, DNS (kısaltma)
    if _GLUED_ACRONYM.match(tok):
        return False                       # IPçakışması, USBbellek (boşluksuz kısaltma)
    return True


# ---------------------------------------------------------------------------
# 3) İngilizce: zxcvbn listeleri + Grazie hunspell doğrulaması
# ---------------------------------------------------------------------------
def read_lines(path: str) -> Optional[List[str]]:
    data = _read(path)
    if data is None:
        return None
    return [ln.strip() for ln in _decode_text(data).splitlines() if ln.strip()]


class Hunspell:
    """en.dic/en.aff üzerinden ters ek çözümleme ile kelime doğrulama (yalnızca okuma)."""

    def __init__(self, jar: str):
        z = zipfile.ZipFile(jar)
        aff = z.read("dictionary/en.aff").decode("utf-8", "replace")
        self.sfx: List[Tuple[str, str, str, "re.Pattern[str]"]] = []
        self.pfx: List[Tuple[str, str, str, "re.Pattern[str]"]] = []
        for line in aff.splitlines():
            parts = line.split()
            if len(parts) >= 5 and parts[0] in ("SFX", "PFX"):
                kind, flag, strip, add, cond = parts[:5]
                strip = "" if strip == "0" else strip
                add = add.split("/")[0]
                add = "" if add == "0" else add
                if kind == "SFX":
                    self.sfx.append((flag, strip, add, re.compile("(?:%s)$" % cond)))
                else:
                    self.pfx.append((flag, strip, add, re.compile("^(?:%s)" % cond)))
        self._zip = z
        self._dic_raw: List[str] = []
        offensive = z.read("dictionary/vulgar_or_offensive.txt").decode("utf-8", "replace")
        self.offensive = {w.strip() for w in offensive.splitlines() if w.strip()}
        self.entries: Dict[str, List[Tuple[str, str, bool]]] = {}

    def _stems(self, w: str) -> List[Tuple[str, Optional[str]]]:
        out: List[Tuple[str, Optional[str]]] = [(w, None)]
        for flag, strip, add, cond in self.sfx:
            if w.endswith(add) and len(w) > len(add):
                stem = w[:len(w) - len(add)] + strip
                if cond.search(stem):
                    out.append((stem, flag))
        for flag, strip, add, cond in self.pfx:
            if add and w.startswith(add) and len(w) > len(add):
                stem = strip + w[len(add):]
                if cond.search(stem):
                    out.append((stem, flag))
        return out

    def prepare(self, words: Iterable[str]) -> None:
        """Yalnızca gereken kökleri belleğe alır (500 bin satırın tamamını değil)."""
        if not self._dic_raw:
            self._dic_raw = self._zip.read("dictionary/en.dic").decode("utf-8", "replace").split("\n")[1:]
        need: Set[str] = set()
        for w in words:
            for stem, _f in self._stems(w):
                need.add(stem)
        for line in self._dic_raw:
            if not line:
                continue
            head = line.split(" ", 1)[0]
            word, _, flags = head.partition("/")
            lw = word.lower()
            if lw in need:
                m = re.search(r"\bfr:(\d+)", line)
                self.entries.setdefault(lw, []).append((word, flags, int(m.group(1)) if m else 0))
        self._dic_raw = []

    def lookup(self, w: str) -> List[Tuple[str, str, int]]:
        """w'yi üreten sözlük girdileri: (orijinal biçim, bayraklar, sıklık sınıfı fr; yoksa 0)."""
        hits = []
        for stem, flag in self._stems(w):
            for word, flags, fr in self.entries.get(stem, ()):
                if flag is None or flag in flags:
                    hits.append((word, flags, fr))
        return hits


def build_english(zx_dir: str, hs: Optional[Hunspell], rep: Report
                  ) -> Tuple[List[str], Set[str]]:
    """Sıklık sırasıyla İngilizce kelimeler + ham liste kümesi (Türkçe dışlaması için).

    zxcvbn listeleri birbirinden tekilleştirilmiştir: "computer", "hello", "select" parola
    listesine; "will", "mark", "rose" isim listelerine taşınmıştır. Bu listelerden yalnızca
    en.dic'te küçük harfli ve sıklık sınıfı (fr) ≥ EN_EXTRA_MIN_FR olan gerçek kelimeler alınır
    ve fr değerinden tahmin edilen sıraya yerleştirilir.
    """
    lists = []
    for name in ("english_wikipedia.txt", "us_tv_and_film.txt"):
        p = os.path.join(zx_dir, name)
        lines = read_lines(p)
        rep.src("ingilizce", p, "%d satır" % len(lines) if lines is not None else "yok")
        lists.append(lines or [])
    names: Set[str] = set()
    extra_src: List[str] = []
    for name in ("passwords.txt", "male_names.txt", "female_names.txt", "surnames.txt"):
        p = os.path.join(zx_dir, name)
        lines = read_lines(p)
        rep.src("ingilizce-ek" if name == "passwords.txt" else "isimler", p,
                "%d satır" % len(lines) if lines is not None else "yok")
        if name != "passwords.txt":
            names.update(x.lower() for x in (lines or []))
        extra_src.extend(x.lower() for x in (lines or []))

    best: Dict[str, float] = {}
    for lines in lists:
        n = max(len(lines), 1)
        for i, w in enumerate(lines):
            w = w.lower()
            r = (i + 1) / n
            if w not in best or r < best[w]:
                best[w] = r
    raw_set = set(best)
    try:
        from nexus import morphology as MO
        roots_extra = sorted(MO.EN_ROOTS)
    except Exception:
        roots_extra = []
    cands = sorted(best, key=lambda w: (best[w], w))
    extra_c = []
    seen_x: Set[str] = set(cands)
    roots_set = set(roots_extra)
    for w in roots_extra + extra_src:       # nexus'un İngilizce kökleri + parola/isim listeleri
        if w not in seen_x and re.match(r"^[a-z]{2,}$", w):
            seen_x.add(w)
            extra_c.append(w)
    if hs is not None:
        hs.prepare(cands + extra_c)
    out: List[Tuple[float, str]] = []
    rej = collections.Counter()
    for pos, w in enumerate(cands):
        if not re.match(r"^[a-z]+$", w):
            rej["biçim"] += 1
            continue
        if len(w) < 2 and w not in ("a", "i"):
            rej["kısa"] += 1
            continue
        if w in EN_STOP:
            rej["web/biçim artığı"] += 1
            continue
        if hs is not None:
            if w in hs.offensive:
                rej["kaba/saldırgan"] += 1
                continue
            hits = hs.lookup(w)
            if not hits:
                rej["sözlükte yok"] += 1
                continue
            has_lower = any(h[0][:1].islower() for h in hits)
            if not has_lower and all(h[0].isupper() for h in hits) and len(w) > 1:
                rej["kısaltma"] += 1
                continue
            if w in names and not has_lower:
                rej["kişi adı"] += 1
                continue
            if not has_lower and pos >= EN_PROPER_KEEP:
                rej["özel ad (seyrek)"] += 1   # Vikipedi'nin yer/kişi adları kuyruğu
                continue
        elif w in names:
            rej["kişi adı"] += 1
            continue
        out.append((float(len(out)), w))

    # Ek kelimeler: fr sınıfından tahmini sıra
    if hs is not None and extra_c:
        by_fr: Dict[int, List[int]] = collections.defaultdict(list)
        for pos_f, w in out:
            fr = max((h[2] for h in hs.lookup(w) if h[0] == w), default=0)
            if fr:
                by_fr[fr].append(int(pos_f))
        est: Dict[int, float] = {}
        for f in range(EN_EXTRA_MIN_FR, 130):
            vals = sorted(by_fr.get(f - 1, []) + by_fr.get(f, []) + by_fr.get(f + 1, []))
            est[f] = float(vals[len(vals) // 2]) if len(vals) >= 5 else -1.0
        last = float(len(out))
        for f in range(EN_EXTRA_MIN_FR, 130):       # boş sınıflar komşudan; fr arttıkça sıra küçülür
            if est[f] < 0:
                est[f] = last
            last = est[f]
        for f in range(128, EN_EXTRA_MIN_FR - 1, -1):
            est[f] = max(est[f], est[f + 1])
        added = 0
        tail = float(len(out))
        for w in extra_c:
            if w in EN_STOP or w in hs.offensive:
                continue
            fr = max((h[2] for h in hs.lookup(w) if h[0] == w), default=0)
            if fr >= EN_EXTRA_MIN_FR:
                out.append((est[fr] + 0.5, w))
            elif w in roots_set and hs.lookup(w):
                out.append((tail, w))      # nexus kökü, seyrek: sona
            else:
                continue
            raw_set.add(w)
            added += 1
        rep.count("en_ek_parola_isim_listesi", added)
    out.sort()
    for k, v in sorted(rej.items()):
        rep.count("en_red_" + k, v)
    rep.count("en_aday", len(cands))
    rep.count("en_gecerli", len(out))
    return [w for _p, w in out], raw_set


# ---------------------------------------------------------------------------
# 4) Türkçe aday seçimi
# ---------------------------------------------------------------------------
def tr_shape_ok(w: str) -> bool:
    """Türkçe görünümlü mü (çöp süzgeci)."""
    n = len(w)
    if n < 2 or n > 24 or not _TR_WORD_RE.match(w):
        return False
    if not set(w) <= _TR_ALLOWED:
        return False
    if n == 2:
        return w in TR_TWO_LETTER
    if not any(c in TR_VOWELS for c in w):
        return False
    if re.search(r"(.)\1\1", w):
        return False
    if w[0] == "ğ" or re.search(r"[^aeıioöuüâîû]ğ", w):
        return False
    if any(d in w for d in _BAD_DIGRAPHS):
        return False
    if w[0] not in TR_VOWELS and w[1] not in TR_VOWELS and w[:2] not in _LOAN_ONSETS:
        return False
    run = 0
    for c in w:
        run = 0 if c in TR_VOWELS else run + 1
        if run >= 5 or (run == 4 and "str" not in w):
            return False                   # "enstrüman", "ekstra" serbest
    if n >= 3 and w[-1] not in TR_VOWELS and w[-2] not in TR_VOWELS and w[-3] not in TR_VOWELS:
        if w[-3:] not in ("nst", "kst", "rst"):
            return False                   # sonda 3 ünsüz: Türkçede yok (ingilizce "ngth")
    return True


def curated_ok(w: str) -> bool:
    """Küratörlü kökler için yalnızca biçim denetimi (çöp süzgeci uygulanmaz)."""
    return 2 <= len(w) <= 24 and bool(_TR_WORD_RE.match(w))


def _family(word: str, pool: Set[str]) -> int:
    """word + Türkçe ek biçimlerinden kaçı derlemde geçiyor."""
    hits = 0
    for s in TR_SUFFIXES:
        if word + s in pool:
            hits += 1
    last = word[-1]
    if last in _SOFT:
        soft = word[:-1] + _SOFT[last]
        for s in ("ı", "i", "u", "ü", "a", "e", "ın", "in", "un", "ün", "ım", "im", "um", "üm",
                  "ları", "leri"):
            if soft + s in pool:
                hits += 1
    return hits


def _has_stem(word: str, pool: Set[str]) -> bool:
    """word = (derlemde geçen kök) + Türkçe ek mi."""
    for s in TR_SUFFIXES:
        if word.endswith(s) and len(word) - len(s) >= 3:
            stem = word[:-len(s)]
            if stem in pool:
                return True
            if stem[-1] in "bcdğ" and s[0] in TR_VOWELS:
                hard = stem[:-1] + {"b": "p", "c": "ç", "d": "t", "ğ": "k"}[stem[-1]]
                if hard in pool:
                    return True
    return False


def select_turkish(docs: List[Tuple[str, List[str]]], en_raw: Set[str],
                   hs: Optional[Hunspell], roots: Dict[str, str], code_lower: Set[str],
                   rep: Report) -> Tuple[List[Tuple[str, int]], Set[str]]:
    """Türkçe metinlerden kelime seçer.

    Dönüş: ([(kelime, belge sıklığı)] sıralı, tr+en olarak tutulacak kelimeler).
    Sıra: kaç ayrı belgede (her .mui dosyası, her yerelleştirme dosyası; tüm .pak'lar tek
    belge) geçtiği, sonra kaç ayrı metinde geçtiği.
    """
    doc_ids: Dict[str, int] = {}
    str_docs: Dict[str, Set[int]] = {}
    for name, lst in docs:
        di = doc_ids.setdefault(name, len(doc_ids))
        for s in lst:
            s = fix_mojibake(s.strip())
            if 2 <= len(s) <= 4000:
                str_docs.setdefault(s, set()).add(di)
    ordered = sorted(str_docs)
    rep.count("tr_belge", len(doc_ids))
    rep.count("tr_kaynak_metin", len(ordered))

    raw_tokens: List[List[str]] = [[t for t in text_chunks(s) if raw_token_ok(t)] for s in ordered]

    # Küçük harfle yazılmış biçimler (I/ı belirsizliğini çözmek için)
    lower_seen: Set[str] = set()
    for toks in raw_tokens:
        for t in toks:
            if t == t.lower():
                lower_seen.add(t)

    def norm_tok(t: str) -> Tuple[str, bool]:
        """(küçük harfli kelime, Türkçe harf gerçekten yazılmış mı)."""
        genuine = bool(set(t) & _TR_GENUINE)
        if "I" in t:
            alt = t.replace("I", "i").replace("İ", "i").lower()
            if alt in lower_seen:
                return alt, genuine        # Internet → internet (Türkçe ı değil)
        return tr_lower(t), genuine

    tokenized = [[norm_tok(t) for t in toks] for toks in raw_tokens]
    del raw_tokens
    roots_set = set(roots)
    core = set(TR_CORE)
    # 1. geçiş: Türkçe harf içeren metinler kesin Türkçedir
    tr_flags = [bool(set(s) & TR_SPECIFIC) for s in ordered]
    df1: Dict[str, int] = collections.Counter()
    for toks, is_tr in zip(tokenized, tr_flags):
        if is_tr:
            for w in set(w for w, _g in toks):
                df1[w] += 1
    known1 = {w for w, c in df1.items() if (c >= 2 and w not in en_raw) or w in roots_set or w in core}
    # 2. geçiş: Türkçe harfsiz kısa metinler — kelimelerinin çoğu Türkçe ise kabul
    extra = 0
    for i, (toks, is_tr) in enumerate(zip(tokenized, tr_flags)):
        if is_tr or not toks:
            continue
        good = sum(1 for w, _g in toks if w in known1)
        if good and good * 2 > len(toks):
            tr_flags[i] = True
            extra += 1
    rep.count("tr_metin_turkce_harfli", sum(1 for f in tr_flags if f) - extra)
    rep.count("tr_metin_ek_kabul", extra)

    df_str: Dict[str, int] = collections.Counter()
    w_docs: Dict[str, Set[int]] = {}
    genuine: Set[str] = set()
    for s, toks, is_tr in zip(ordered, tokenized, tr_flags):
        if not is_tr:
            continue
        ds = str_docs[s]
        for w, g in set(toks):
            if g:
                genuine.add(w)
        for w in set(w for w, _g in toks):
            df_str[w] += 1
            cur = w_docs.get(w)
            if cur is None:
                w_docs[w] = set(ds)
            else:
                cur.update(ds)
    del tokenized, str_docs
    df_doc = {w: len(v) for w, v in w_docs.items()}
    del w_docs
    pool = set(df_str)
    rep.count("tr_ham_kelime", len(pool))
    fam_pool = {w for w in pool if w not in en_raw}

    if hs is not None:
        hs.prepare(sorted(w for w in pool if w.isascii()))

    rej = collections.Counter()
    strong: Set[str] = set()          # kesin Türkçe (kök+ek kanıtı için kök adayı)
    weak: Dict[str, bool] = {}        # ASCII aday → İngilizce sözlükte mi
    for w in sorted(pool):
        curated = w in roots_set or w in core
        if not (curated_ok(w) if curated else tr_shape_ok(w)) or (w in TR_BARE_SUFFIX and not curated):
            rej["biçim/çöp"] += 1
            continue
        if w in en_raw and not curated:
            rej["ingilizce listede"] += 1
            continue
        if curated or (w in genuine and any(ch in TR_SPECIFIC for ch in w)):
            strong.add(w)
            continue
        # Türkçe harfsiz (ya da ı'sı yalnızca büyük I'dan gelen) kelime
        if w in code_lower:
            rej["kod tanımlayıcı (ascii)"] += 1
            continue
        if df_str[w] < 2:
            rej["tek metin (ascii)"] += 1
            continue
        en_hits = hs.lookup(w) if hs is not None else []
        en_like = any(fr for _x, _f, fr in en_hits)
        need = (2 if en_like else 1) + (2 if len(w) <= 3 else 1 if len(w) == 4 else 0)
        if _family(w, fam_pool) >= need:
            strong.add(w)
        else:
            weak[w] = en_like
    chosen: Set[str] = set(strong)
    for w in sorted(weak):
        if not weak[w] and len(w) >= 6 and _has_stem(w, strong):
            chosen.add(w)               # dosyalar = dosya + lar
        else:
            rej["ingilizce sözlükte" if weak[w] else "kanıt yok (ascii)"] += 1

    # ASCII'leştirilmiş tekrarları ele: "ogrenci" yanında "öğrenci" çok daha sıksa
    from nexus.textutil import fold_word
    by_fold: Dict[str, List[str]] = collections.defaultdict(list)
    for w in sorted(chosen):
        by_fold[fold_word(w)].append(w)
    for f, ws in sorted(by_fold.items()):
        if len(ws) < 2:
            continue
        top = max(ws, key=lambda x: (df_doc.get(x, 0), df_str[x], x))
        for w in ws:
            if w == top or w in roots_set or w in core:
                continue
            if w == f and df_str[w] * 4 <= df_str[top]:
                chosen.discard(w)          # tamamen ASCII'leştirilmiş tekrar
                rej["ascii tekrar"] += 1
            elif df_doc.get(w, 0) <= 2 and df_doc.get(top, 0) >= 10 * max(df_doc.get(w, 0), 1):
                chosen.discard(w)          # "parcacığı" ↔ "parçacığı": eksik Türkçe harf
                rej["yazım hatası (eksik Türkçe harf)"] += 1
    # Yazım hatası: komşu harfleri yer değiştirmiş, çok daha sık bir biçimi olan seyrek kelime
    for w in sorted(chosen):
        if df_doc.get(w, 0) > 2 or w in roots_set or w in core:
            continue
        for i in range(len(w) - 1):
            v = w[:i] + w[i + 1] + w[i] + w[i + 2:]
            if v != w and v in chosen and df_doc.get(v, 0) >= 10 * max(df_doc.get(w, 0), 1):
                chosen.discard(w)
                rej["yazım hatası (yer değiştirme)"] += 1
                break

    both = {w for w in chosen if w in en_raw}
    # Derlemde hiç geçmeyen küratörlü kökler de girer (sıklık 0)
    for w in sorted(roots_set | core):
        if w not in chosen and curated_ok(w):
            chosen.add(w)
            if w in en_raw:
                both.add(w)
    for k, v in sorted(rej.items()):
        rep.count("tr_red_" + k, v)
    ranked = sorted(chosen, key=lambda w: (-df_doc.get(w, 0), -df_str.get(w, 0), w))
    rep.count("tr_secilen", len(ranked))
    return [(w, df_doc.get(w, 0)) for w in ranked], both


def generated_turkish(roots: Dict[str, str], taken: Set[str], need: int) -> List[str]:
    """vocab._tr_forms ile üretilen çekimli biçimler (önce 1 ekli, sonra 2 ekli)."""
    if need <= 0:
        return []
    from nexus.vocab import _tr_forms
    items: List[Tuple[int, int, int, str]] = []
    for ri, (root, typ) in enumerate(roots.items()):
        for seq, (w, _state, depth) in enumerate(_tr_forms(root, typ, max_depth=2)):
            if w not in taken and tr_shape_ok(w):
                items.append((depth, ri, seq, w))
    items.sort()
    out: List[str] = []
    seen: Set[str] = set()
    for _d, _ri, _s, w in items:
        if w in seen:
            continue
        seen.add(w)
        out.append(w)
        if len(out) >= need:
            break
    return out


# ---------------------------------------------------------------------------
# 5) Kod tanımlayıcıları
# ---------------------------------------------------------------------------
_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_ALT_RE = re.compile(r"\((?:\?:)?((?:[A-Za-z_][A-Za-z0-9_]*\|)+[A-Za-z_][A-Za-z0-9_]*)\)")

PYGMENTS_LEXERS = {
    "python": ["python"], "javascript": ["javascript"], "typescript": ["typescript"],
    "java": ["java"], "c": ["c"], "cpp": ["cpp"], "csharp": ["csharp"], "go": ["go"],
    "rust": ["rust"], "kotlin": ["kotlin"], "swift": ["swift"], "php": ["php"],
    "ruby": ["ruby"], "dart": ["dart"], "lua": ["lua"], "luau": ["luau"],
    "gdscript": ["gdscript"], "r": ["r", "splus"], "julia": ["julia"], "perl": ["perl"],
    "scala": ["scala"], "haskell": ["haskell"], "elixir": ["elixir"], "clojure": ["clojure"],
    "fsharp": ["fsharp"], "zig": ["zig"], "nim": ["nim"], "vbnet": ["vb.net"],
    "fortran": ["fortran"], "pascal": ["delphi"], "assembly": ["nasm", "gas"],
    "sql": ["sql", "mysql", "postgresql", "tsql"], "bash": ["bash"],
    "powershell": ["powershell"], "batch": ["batch"],
}
PY_COMMON_MODULES = (
    "os", "os.path", "sys", "re", "json", "math", "cmath", "random", "datetime", "time",
    "collections", "itertools", "functools", "pathlib", "string", "typing", "subprocess",
    "threading", "asyncio", "socket", "logging", "unittest", "csv", "sqlite3", "hashlib", "shutil",
    "glob", "statistics", "decimal", "fractions", "heapq", "bisect", "copy", "pprint", "textwrap",
    "struct", "io", "enum", "dataclasses", "abc", "operator", "contextlib", "argparse",
    "tempfile", "uuid", "base64", "zipfile", "gzip", "pickle", "queue", "array", "secrets",
    "platform", "inspect", "types", "warnings", "traceback", "urllib.parse", "urllib.request",
    "http.client", "http.server", "html", "xml.etree.ElementTree", "configparser", "calendar",
    "difflib", "unicodedata", "codecs", "weakref", "numbers", "zlib", "tarfile", "fnmatch",
    "shlex", "timeit", "ast", "keyword", "concurrent.futures", "multiprocessing", "ssl",
    "email", "locale", "signal", "select", "getpass", "doctest", "tokenize", "dis",
)
PY_CAPS_MODULES = {"logging", "re", "subprocess", "socket", "string", "math", "os"}
PY_DUNDERS = ("__init__", "__name__", "__main__", "__str__", "__repr__", "__len__", "__eq__",
              "__call__", "__iter__", "__next__", "__enter__", "__exit__", "__getitem__",
              "__setitem__", "__dict__", "__class__", "__doc__", "__file__", "__all__",
              "__slots__", "__new__", "__del__", "__add__", "__lt__", "__hash__", "__bool__",
              "__contains__", "__import__")


class CodeIds:
    """tanımlayıcı → (en iyi öncelik, dil kümesi)."""

    def __init__(self) -> None:
        self.prio: Dict[str, int] = {}
        self.langs: Dict[str, Set[str]] = collections.defaultdict(set)
        self.stats: Dict[str, int] = collections.Counter()

    def add(self, ident: object, lang: str, prio: int, src: str) -> None:
        if not isinstance(ident, str):
            return
        ident = ident.strip()
        if lang in CASE_INSENSITIVE:
            ident = ident.lower()
        if len(ident) < 2 or len(ident) > 30 or not _IDENT.match(ident) or not ident.strip("_"):
            return
        if ident.startswith("_") and ident not in PY_DUNDERS:
            return
        if ident not in self.prio or prio < self.prio[ident]:
            self.prio[ident] = prio
        if lang not in self.langs[ident]:
            self.langs[ident].add(lang)
            self.stats[src] += 1


def _lexer_words(cls: type) -> List[Tuple[str, int]]:
    """Pygments lexer sınıfının belirteç tablolarındaki (kelime, öncelik) çiftleri."""
    from pygments.lexer import words as _words
    from pygments.token import Keyword, Name
    out: List[Tuple[str, int]] = []
    for klass in cls.__mro__:
        toks = klass.__dict__.get("tokens")
        if not isinstance(toks, dict):
            continue
        for _state in sorted(toks, key=str):
            for rule in toks[_state]:
                if not isinstance(rule, tuple) or len(rule) < 2:
                    continue
                rx, tt = rule[0], rule[1]
                if tt in Keyword:
                    prio = 1
                elif tt in Name.Builtin or tt in Name.Constant or tt in Keyword.Type:
                    prio = 2
                else:
                    continue
                if isinstance(rx, _words):
                    out.extend((w, prio) for w in rx.words)
                elif isinstance(rx, str):
                    for m in _ALT_RE.finditer(rx):
                        out.extend((w, prio) for w in m.group(1).split("|"))
    return out


def _pygments_builtin_lists() -> List[Tuple[str, str, int]]:
    """Pygments _*_builtins modüllerindeki (kelime, dil, öncelik) üçlüleri."""
    out: List[Tuple[str, str, int]] = []

    def add_iter(lang: str, items: Iterable[object], prio: int) -> None:
        for it in items:
            if isinstance(it, str):
                for part in it.split("."):
                    out.append((part, lang, prio))

    def mod(name: str):
        try:
            return importlib.import_module("pygments.lexers." + name)
        except Exception:
            return None

    m = mod("_php_builtins")
    if m is not None and isinstance(getattr(m, "MODULES", None), dict):
        for k in sorted(m.MODULES):
            add_iter("php", m.MODULES[k], 4)
    m = mod("_lua_builtins")
    if m is not None and isinstance(getattr(m, "MODULES", None), dict):
        for k in sorted(m.MODULES):
            add_iter("lua", m.MODULES[k], 3)
    m = mod("_luau_builtins")
    if m is not None:
        for attr in sorted(dir(m)):
            val = getattr(m, attr)
            if attr.isupper() and isinstance(val, (set, frozenset, list, tuple)):
                add_iter("luau", sorted(val), 3)
    m = mod("_julia_builtins")
    if m is not None:
        for attr in ("KEYWORD_LIST", "BUILTIN_LIST", "LITERAL_LIST"):
            add_iter("julia", getattr(m, attr, ()), 2 if attr == "KEYWORD_LIST" else 3)
    m = mod("_cocoa_builtins")                 # SwiftLexer'ın kullandığı Cocoa adları
    if m is not None:
        for attr in ("COCOA_PRIMITIVES", "COCOA_PROTOCOLS", "COCOA_INTERFACES"):
            add_iter("swift", sorted(getattr(m, attr, ())), 4)
    for name in ("_mysql_builtins", "_postgres_builtins", "_tsql_builtins", "_sql_builtins"):
        m = mod(name)
        if m is None:
            continue
        for attr in sorted(dir(m)):
            val = getattr(m, attr)
            if attr.isupper() and isinstance(val, (set, frozenset, list, tuple)):
                prio = 2 if "KEYWORD" in attr else 4
                add_iter("sql", sorted(v for v in val if isinstance(v, str)), prio)
    return out


def build_code(rep: Report, use_packs: bool = True) -> CodeIds:
    ids = CodeIds()
    # a) dil paketleri (en önemli)
    packs = []
    if use_packs:
        try:
            from nexus import langs as L
            packs = L.all_packs()
        except Exception as exc:            # paketler henüz yazılıyor olabilir
            rep.notes.append("dil paketleri yüklenemedi: %s" % exc)
    rep.count("kod_paket_sayisi", len(packs))
    for p in packs:
        for w in p.keywords:
            ids.add(w, p.key, 0, "paket")
        for w in p.builtins:
            ids.add(w, p.key, 1, "paket")
    # b) Python'un kendisi
    for w in keyword.kwlist:
        ids.add(w, "python", 0, "python")
    for w in getattr(keyword, "softkwlist", ()):
        ids.add(w, "python", 1, "python")
    for w in dir(_builtins_mod):
        ids.add(w, "python", 1, "python")
    for w in PY_DUNDERS:
        ids.add(w, "python", 2, "python")
    for w in sorted(getattr(sys, "stdlib_module_names", ())):
        ids.add(w, "python", 2, "python")
    for name in PY_COMMON_MODULES:
        try:
            mod = importlib.import_module(name)
        except Exception:
            continue
        for part in name.split("."):
            ids.add(part, "python", 2, "python")
        keep_caps = name in PY_CAPS_MODULES
        for w in sorted(dir(mod)):
            if w.startswith("_"):
                continue
            if w.upper() == w and len(w) > 4 and not keep_caps:
                continue                   # WSAEADDRINUSE gibi sabitler gürültü
            ids.add(w, "python", 3, "python")
    # c) Pygments
    try:
        from pygments.lexers import get_lexer_by_name
        have_pyg = True
    except Exception:
        have_pyg = False
        rep.notes.append("pygments yok: kod listesi yalnızca paketlerden ve Python'dan")
    if have_pyg:
        for lang in LANG_KEYS:
            for alias in PYGMENTS_LEXERS.get(lang, ()):
                try:
                    cls = type(get_lexer_by_name(alias))
                except Exception:
                    continue
                for w, prio in _lexer_words(cls):
                    ids.add(w, lang, prio, "pygments")
        for w, lang, prio in _pygments_builtin_lists():
            ids.add(w, lang, prio, "pygments")
    for k, v in sorted(ids.stats.items()):
        rep.count("kod_kaynak_" + k, v)
    rep.count("kod_tanimlayici", len(ids.prio))
    return ids


def code_rank_key(ids: CodeIds, w: str) -> Tuple[int, int, int, str]:
    return (ids.prio[w], -len(ids.langs[w]), len(w), w)


# ---------------------------------------------------------------------------
# 6) Birleştirme
# ---------------------------------------------------------------------------
def assemble(tr_ranked: List[Tuple[str, int]], tr_both: Set[str], en_list: List[str],
             ids: CodeIds, roots: Dict[str, str], rep: Report,
             total: int = TARGET_TOTAL, target_tr: int = TARGET_TR, target_code: int = TARGET_CODE
             ) -> List[Tuple[str, str, str]]:
    """Üç bloğu (tr, en, code) tam `total` girdi olacak şekilde birleştirir.

    Türkçe bloğu `target_tr` (gerçek metin yetmezse üretilmiş biçimlerle doldurulur), kod bloğu
    en çok `target_code` (İngilizce bloğuna giren tanımlayıcılar orada en+code olur), kalan
    yer İngilizce. İngilizce yetmezse Türkçe bloğu büyür.
    """
    code_sorted = sorted(ids.prio, key=lambda w: code_rank_key(ids, w))
    ranked_words = [w for w, _c in tr_ranked]
    must = set(roots) | set(TR_CORE)          # nexus'un küratörlü kökleri her zaman girer
    must_n = sum(1 for w in ranked_words if w in must)
    n_tr = min(target_tr, total)
    while True:
        budget = max(n_tr - must_n, 0)
        tr_attested = []
        k = 0
        for w in ranked_words:
            if w in must:
                tr_attested.append(w)
            elif k < budget:
                tr_attested.append(w)
                k += 1
        gen = generated_turkish(roots, set(tr_attested) | set(en_list) | set(ids.prio),
                                n_tr - len(tr_attested))
        tr_words = tr_attested + gen
        tr_set = set(tr_words)
        en_avail = [w for w in en_list if w not in tr_set]
        code_avail = [w for w in code_sorted if w not in tr_set]
        rest = total - len(tr_words)
        n_en = max(rest - target_code, 0)
        for _ in range(50):                # kod bloğu ↔ İngilizce kesimi dengesi (monoton)
            en_set = set(en_avail[:n_en])
            n_code = min(target_code, sum(1 for w in code_avail if w not in en_set), rest)
            if n_en == rest - n_code:
                break
            n_en = rest - n_code
        en_cut = en_avail[:n_en]
        en_set = set(en_cut)
        code_only = [w for w in code_avail if w not in en_set][:rest - len(en_cut)]
        missing = total - len(tr_words) - len(en_cut) - len(code_only)
        if missing <= 0 or len(tr_words) < n_tr:
            break
        n_tr += missing                    # İngilizce de yetmedi → Türkçe bloğu büyür
    gen_set = set(gen)
    rows: List[Tuple[str, str, str]] = []

    def code_tags(w: str) -> str:
        return ",".join(sorted(ids.langs[w], key=lambda k: _LANG_ORDER.get(k, 99)))

    for w in tr_words:
        langs = ["tr"]
        if w in tr_both:
            langs.append("en")
        if w in ids.prio:
            langs.append("code")
        tags = []
        if w in gen_set:
            tags.append("gen")
        if w in ids.prio:
            tags.append(code_tags(w))
        rows.append((w, "+".join(langs), ",".join(tags)))
    for w in en_cut:
        if w in ids.prio:
            rows.append((w, "en+code", code_tags(w)))
        else:
            rows.append((w, "en", ""))
    for w in code_only:
        rows.append((w, "code", code_tags(w)))
    rep.count("blok_tr", len(tr_words))
    rep.count("blok_tr_uretilen", len(gen))
    rep.count("blok_en", len(en_cut))
    rep.count("blok_code", len(code_only))
    rep.count("en_code_ortak", sum(1 for r in rows if r[1] == "en+code"))
    rep.count("tr_en_ortak", sum(1 for r in rows if r[1].startswith("tr+en")))
    return rows


def serialize(rows: List[Tuple[str, str, str]]) -> bytes:
    text = "".join("%s\t%s\t%s\n" % r for r in rows).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=9, mtime=0) as gz:
        gz.write(text)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# 7) Ana akış
# ---------------------------------------------------------------------------
def collect_turkish_sources(args: argparse.Namespace, rep: Report) -> List[Tuple[str, List[str]]]:
    out: List[Tuple[str, List[str]]] = []
    seen_hash: Set[str] = set()

    def add_file(group: str, path: str, fn: Callable[[str, bytes], List[str]]) -> None:
        data = _read(path)
        if data is None:
            rep.src(group, path, "okunamadı")
            return
        h = hashlib.sha1(data).hexdigest()
        if h in seen_hash:
            rep.src(group, path, "kopya (atlandı)")
            return
        seen_hash.add(h)
        try:
            st = fn(path, data)
        except Exception as exc:
            rep.src(group, path, "hata: %s" % type(exc).__name__)
            return
        rep.src(group, path, "%d metin" % len(st))
        out.append(("<chromium-pak>" if path.lower().endswith(".pak") else path, st))

    # .mui — her dosya ayrı bir belge
    for d in args.mui_dir:
        files = sorted(glob.glob(os.path.join(d, "*.mui")), key=str.lower) if os.path.isdir(d) else []
        if not files:
            rep.src("mui", d, "yok")
            continue
        n_str = 0
        for f in files:
            st = mui_strings(f)
            n_str += len(st)
            out.append((f, st))
        rep.src("mui", d, "%d dosya, %d metin" % (len(files), n_str))
    # .pak ve diğer yerelleştirme dosyaları (tüm .pak'lar tek "Chromium" belgesi sayılır)
    files: List[str] = []
    for g in args.pak_glob:
        hits = sorted(glob.glob(g), key=str.lower)
        if not hits:
            rep.src("pak", g, "yok")
        files.extend(hits)
    files.extend(args.locale_file)
    if not args.no_scan:
        files.extend(scan_locale_files([(r, d) for r, d in args.scan_root], rep))
    uniq: List[str] = []
    seen_p: Set[str] = set()
    for f in files:
        k = os.path.normcase(os.path.normpath(f))
        if k not in seen_p:
            seen_p.add(k)
            uniq.append(f)
    for f in uniq:
        add_file("yerel", f, locale_file_strings)
    # nexus'un kendi metinleri
    ns = nexus_strings()
    rep.src("nexus", "answer.py + facts.py", "%d metin" % len(ns))
    out.append(("nexus", ns))
    return out


def build(args: argparse.Namespace) -> Tuple[bytes, Report, List[Tuple[str, str, str]]]:
    rep = Report()
    t0 = time.time()
    hs: Optional[Hunspell] = None
    if args.grazie and os.path.isfile(args.grazie):
        try:
            hs = Hunspell(args.grazie)
            rep.src("doğrulama", args.grazie, "en.dic yüklendi")
        except Exception as exc:
            rep.src("doğrulama", args.grazie, "hata: %s" % exc)
    else:
        rep.src("doğrulama", str(args.grazie), "yok (İngilizce doğrulama atlandı)")

    en_list, en_raw = build_english(args.zxcvbn, hs, rep)
    rep.count("sure_ingilizce_sn", round(time.time() - t0, 1))
    try:
        from nexus import morphology as MO
        roots = dict(MO.ROOTS)
    except Exception:
        roots = {}
    t1 = time.time()
    ids = build_code(rep, use_packs=not args.no_packs)
    rep.count("sure_kod_sn", round(time.time() - t1, 1))
    code_lower = {w.lower() for w in ids.prio}
    t1 = time.time()
    tr_src = collect_turkish_sources(args, rep)
    rep.count("sure_tr_kaynak_sn", round(time.time() - t1, 1))
    t1 = time.time()
    tr_ranked, tr_both = select_turkish(tr_src, en_raw, hs, roots, code_lower, rep)
    rep.count("sure_tr_secim_sn", round(time.time() - t1, 1))
    del tr_src
    rows = assemble(tr_ranked, tr_both, en_list, ids, roots, rep,
                    total=args.total, target_tr=args.target_tr, target_code=args.target_code)
    blob = serialize(rows)
    rep.count("toplam", len(rows))
    rep.count("bayt_gz", len(blob))
    rep.count("sure_sn", int(time.time() - t0))
    return blob, rep, rows


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="python tools/build_vocab.py",
                                 description="nexus 60.000 kelimelik sözlüğünü yerel kaynaklardan üretir.")
    ap.add_argument("--out", default=DEFAULT_OUT, help="çıktı dosyası (.tsv.gz)")
    ap.add_argument("--report", action="store_true", help="bileşim ve kaynak istatistiklerini yaz")
    ap.add_argument("--sample", type=int, default=0, help="N rastgele Türkçe girdi yazdır (kalite kontrolü)")
    ap.add_argument("--seed", type=int, default=1234)
    ap.add_argument("--zxcvbn", default=os.environ.get("NEXUS_VOCAB_ZXCVBN", DEFAULT_ZXCVBN))
    ap.add_argument("--grazie", default=os.environ.get("NEXUS_VOCAB_GRAZIE", DEFAULT_GRAZIE))
    ap.add_argument("--mui-dir", action="append", default=None)
    ap.add_argument("--pak-glob", action="append", default=None)
    ap.add_argument("--locale-file", action="append", default=[])
    ap.add_argument("--scan-root", action="append", default=None, type=_root_arg,
                    help="taranacak kök (YOL veya YOL:DERİNLİK)")
    ap.add_argument("--no-scan", action="store_true", help="dizin taraması yapma (yalnızca açık yollar)")
    ap.add_argument("--no-packs", action="store_true",
                    help="nexus/langs paketlerini okuma (tekrarlanabilirlik testleri için)")
    ap.add_argument("--total", type=int, default=TARGET_TOTAL)
    ap.add_argument("--target-tr", type=int, default=TARGET_TR)
    ap.add_argument("--target-code", type=int, default=TARGET_CODE)
    a = ap.parse_args(argv)
    if a.mui_dir is None:
        a.mui_dir = _env_list("NEXUS_VOCAB_MUI", DEFAULT_MUI_DIRS)
    if a.pak_glob is None:
        a.pak_glob = _env_list("NEXUS_VOCAB_PAK", DEFAULT_PAK_GLOBS)
    if a.scan_root is None:
        a.scan_root = DEFAULT_SCAN_ROOTS
    return a


def _root_arg(val: str) -> Tuple[str, int]:
    m = re.match(r"^(.*):(\d+)$", val)
    if m and len(m.group(1)) > 2:
        return m.group(1), int(m.group(2))
    return val, 6


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    blob, rep, rows = build(args)
    out = os.path.abspath(args.out)
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "wb") as fh:
        fh.write(blob)
    os.replace(tmp, out)
    sha = hashlib.sha256(blob).hexdigest()
    print("✓ %d girdi → %s (%.1f KB, sha256 %s…)" % (len(rows), out, len(blob) / 1024, sha[:16]))
    if args.report:
        print("\n# Kaynaklar")
        for group, path, status in rep.sources:
            print("  [%s] %s — %s" % (group, path, status))
        print("\n# Sayılar")
        for k, v in rep.counts.items():
            print("  %-34s %s" % (k, v))
        for n in rep.notes:
            print("  not: %s" % n)
    if args.sample:
        rnd = random.Random(args.seed)
        tr_rows = [r for r in rows if r[1].startswith("tr") and "gen" not in r[2].split(",")]
        pick = rnd.sample(tr_rows, min(args.sample, len(tr_rows)))
        print("\n# %d rastgele Türkçe (gerçek metinden) girdi" % len(pick))
        for i in range(0, len(pick), 10):
            print("  " + " ".join(r[0] for r in pick[i:i + 10]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
