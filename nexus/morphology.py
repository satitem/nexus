"""Kural tabanlı Türkçe ve İngilizce morfem (kök + ek) analizi.

Örnek:
    evlendirecekler → ev + len + dir + ecek + ler
    (kök + fiil yap. + ettir. + gelecek z. + çoğul)

Türkçe ekler, ünlü uyumunu ve ünsüz benzeşmesini dinamik uygulayan
şablonlarla tanımlanır:
    A  → a/e (iki yönlü uyum)        I → ı/i/u/ü (dört yönlü uyum)
    D  → d/t (sert ünsüzden sonra t) C → c/ç
    (y), (n), (s) → yalnızca ünlüden sonra gelen kaynaştırma ünsüzü
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from typing import Dict, List, Optional, Tuple

VOWELS = "aeıioöuü"
BACK = "aıou"
ROUNDED = "oöuü"
HARD = "fstkçşhp"
TR_CHARS = set("çğıöşü")


def tr_lower(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


# ---------------------------------------------------------------------------
# Türkçe kök sözlüğü (N = isim/sıfat, V = fiil)
# ---------------------------------------------------------------------------
_NOUNS = """
ev göz kitap okul araba masa kalem kale kapı pencere su ağaç çiçek güneş ay yıl gün
hafta saat zaman insan adam kadın çocuk kız oğul anne baba kardeş arkadaş dost
öğretmen öğrenci iş yer yol şehir köy ülke dünya deniz dağ taş toprak hava ateş
el ayak baş kol yüz diş kulak burun dil kalp can ses söz renk ad isim sayı para
bilgi bilgisayar program kod dosya ekran klavye sistem ağ veri dizi sınıf nesne
yazılım donanım bellek sunucu hata test sürüm proje kitaplık uygulama
güzel iyi kötü büyük küçük uzun kısa yeni eski genç yaşlı sıcak soğuk temiz kirli
hızlı yavaş kolay zor açık kapalı ak kara mavi yeşil kırmızı sarı beyaz siyah
doğru yanlış tatlı acı tuz şeker ekmek süt et balık meyve elma armut çay kahve
yemek oda mutfak bahçe sokak cadde kent devlet halk millet bilim sanat müzik
resim film oyun spor top kuş kedi köpek at inek koyun ağız kemik kan sağlık
hasta doktor ilaç hastane mektup gazete dergi haber soru cevap ders sınav not
akıl fikir düşünce duygu sevgi aşk barış savaş ölüm hayat yaşam umut korku
sabah akşam gece öğle bugün yarın dün kış yaz bahar güz demir altın gümüş
bal kum buz kar yağmur rüzgar bulut gök yıldız ışık gölge karanlık dert
türk türkçe ingilizce dil kelime cümle harf hece kök ek anlam
"""
_VERBS = """
gel git al ver gör bak yap et ol bil sev söyle de oku yaz çiz koş yürü dur otur
kalk yat uyu uyan ye iç sat öde düşün anla öğren öğret çalış dinle konuş sor
bekle başla bit aç kapa kapat kes kır sil yık bul kaybet kazan getir götür çık
gir in bin düş at tut bırak aç sakla göster seç ara yaşa öl doğ büyü küçül
sevin üzül kız gül ağla bağır sus duy hisset tanı unut hatırla çalıştır derle
kur yükle indir sil kaydet gönder iste koy taşı it çek dön dök kok tat dokun
giy soy yıka pişir kızart ısıt soğut aş geç kaç kov yen yor yorul dinlen
"""

ROOTS: Dict[str, str] = {}
for _w in _NOUNS.split():
    ROOTS.setdefault(_w, "N")
for _w in _VERBS.split():
    ROOTS[_w] = "V"

_SOFTEN = {"b": "p", "c": "ç", "d": "t", "ğ": "k", "g": "k"}


# ---------------------------------------------------------------------------
# Türkçe ek şablonları: (şablon, kaynak durum, hedef durum, kısa etiket, açıklama)
# Durumlar: N = isim, P = iyelikli isim, C = hâl ekli isim,
#           V = fiil gövdesi, T = çekimli fiil, S = şahıs ekli fiil (son),
#           A = zarf (son)
# ---------------------------------------------------------------------------
_TR_SUFFIX_TABLE: List[Tuple[str, str, str, str, str]] = [
    # isimden fiil yapım
    ("lAn", "N", "V", "fiil yap.", "isimden fiil yapım eki (-lAn)"),
    ("lAş", "N", "V", "fiil yap.", "isimden fiil yapım eki (-lAş): olma/dönüşme"),
    ("lA", "N", "V", "fiil yap.", "isimden fiil yapım eki (-lA)"),
    # çatı ekleri
    ("DIr", "V", "V", "ettir.", "ettirgen çatı eki (-DIr): yaptırma"),
    ("t", "V", "V", "ettir.", "ettirgen çatı eki (-t): ünlüyle biten gövdeden sonra"),
    ("Il", "V", "V", "edilgen", "edilgen çatı eki (-Il)"),
    ("In", "V", "V", "dönüşlü", "dönüşlü/edilgen çatı eki (-In)"),
    ("Iş", "V", "V", "işteş", "işteş çatı eki (-Iş): karşılıklı yapma"),
    ("(y)Abil", "V", "V", "yeterlilik", "yeterlilik fiili (-(y)Abil): yapabilme"),
    ("mA", "V", "V", "olumsuz", "olumsuzluk eki (-mA)"),
    ("(y)AmA", "V", "V", "yetersizlik", "olumsuz yeterlilik eki (-(y)AmA): yapamama"),
    # zaman / kip ekleri
    ("(y)AcAk", "V", "T", "gelecek z.", "gelecek zaman eki (-(y)AcAk)"),
    ("(y)AcAğ", "V", "T", "gelecek z.", "gelecek zaman eki (k→ğ yumuşaması)"),
    ("Iyor", "V", "T", "şimdiki z.", "şimdiki zaman eki (-Iyor)"),
    ("DI", "V", "T", "geçmiş z.", "görülen geçmiş zaman eki (-DI)"),
    ("mIş", "V", "T", "duyulan geç. z.", "duyulan (öğrenilen) geçmiş zaman eki (-mIş)"),
    ("mAz", "V", "T", "olumsuz geniş z.", "olumsuz geniş zaman eki (-mAz)"),
    ("Ar", "V", "T", "geniş z.", "geniş zaman eki (-Ar)"),
    ("Ir", "V", "T", "geniş z.", "geniş zaman eki (-Ir)"),
    ("r", "V", "T", "geniş z.", "geniş zaman eki (-r): ünlüden sonra"),
    ("mAlI", "V", "T", "gereklilik", "gereklilik kipi (-mAlI)"),
    ("sA", "V", "T", "şart", "şart kipi (-sA)"),
    # ek-fiil (çekimli fiile ya da isme)
    ("(y)DI", "T", "T", "hikâye", "ek-fiil hikâye (-(y)DI)"),
    ("(y)mIş", "T", "T", "rivayet", "ek-fiil rivayet (-(y)mIş)"),
    ("(y)sA", "T", "T", "şart", "ek-fiil şart (-(y)sA)"),
    ("(y)DI", "NPC", "T", "ek-fiil", "ek-fiil hikâye (-(y)DI): 'idi'"),
    ("(y)mIş", "NPC", "T", "ek-fiil", "ek-fiil rivayet (-(y)mIş): 'imiş'"),
    ("DIr", "NPC", "T", "ek-fiil", "ek-fiil geniş zaman / kesinlik (-DIr)"),
    # şahıs ekleri
    ("sInIz", "T", "S", "2. çoğul ş.", "2. çoğul şahıs eki (-sInIz)"),
    ("nIz", "T", "S", "2. çoğul ş.", "2. çoğul şahıs eki (-nIz)"),
    ("(y)Im", "T", "S", "1. tekil ş.", "1. tekil şahıs eki (-(y)Im)"),
    ("m", "T", "S", "1. tekil ş.", "1. tekil şahıs eki (-m)"),
    ("sIn", "T", "S", "2. tekil ş.", "2. tekil şahıs eki (-sIn)"),
    ("n", "T", "S", "2. tekil ş.", "2. tekil şahıs eki (-n)"),
    ("(y)Iz", "T", "S", "1. çoğul ş.", "1. çoğul şahıs eki (-(y)Iz)"),
    ("k", "T", "S", "1. çoğul ş.", "1. çoğul şahıs eki (-k)"),
    ("lAr", "T", "T", "çoğul", "3. çoğul şahıs eki (-lAr)"),
    # isim çekim ekleri
    ("lArI", "N", "P", "3. çoğul iyelik", "3. çoğul iyelik eki (-lArI)"),
    ("lAr", "N", "N", "çoğul", "çokluk eki (-lAr)"),
    ("ImIz", "N", "P", "1. çoğul iyelik", "1. çoğul iyelik eki (-(I)mIz)"),
    ("mIz", "N", "P", "1. çoğul iyelik", "1. çoğul iyelik eki (-mIz): ünlüden sonra"),
    ("InIz", "N", "P", "2. çoğul iyelik", "2. çoğul iyelik eki (-(I)nIz)"),
    ("nIz", "N", "P", "2. çoğul iyelik", "2. çoğul iyelik eki (-nIz): ünlüden sonra"),
    ("Im", "N", "P", "1. tekil iyelik", "1. tekil iyelik eki (-(I)m)"),
    ("m", "N", "P", "1. tekil iyelik", "1. tekil iyelik eki (-m): ünlüden sonra"),
    ("(n)In", "NP", "C", "tamlayan h.", "ilgi (tamlayan) hâli eki (-(n)In)"),
    ("n", "N", "P", "2. tekil iyelik", "2. tekil iyelik eki (-n): ünlüden sonra"),
    ("(s)I", "N", "P", "3. iyelik", "3. tekil iyelik eki (-(s)I)"),
    ("(y)I", "NP", "C", "belirtme h.", "belirtme hâli eki (-(y)I)"),
    ("(y)A", "NP", "C", "yönelme h.", "yönelme hâli eki (-(y)A)"),
    ("DAn", "NP", "C", "ayrılma h.", "ayrılma hâli eki (-DAn)"),
    ("DA", "NP", "C", "bulunma h.", "bulunma hâli eki (-DA)"),
    ("(y)lA", "NP", "C", "vasıta h.", "vasıta hâli eki (-(y)lA): ile"),
    ("ki", "NPC", "N", "aitlik", "aitlik / ilgi eki (-ki)"),
    ("ken", "NPC", "A", "zarf", "zarf yapım eki (-ken)"),
    ("ken", "T", "A", "zarf-fiil", "zarf-fiil eki (-ken)"),
    # isimden isim yapım
    ("lIk", "N", "N", "isim yap.", "isimden isim yapım eki (-lIk)"),
    ("lIğ", "N", "N", "isim yap.", "isimden isim yapım eki (-lIk, k→ğ)"),
    ("lI", "N", "N", "sıfat yap.", "sahiplik bildiren sıfat yapım eki (-lI)"),
    ("sIz", "N", "N", "yokluk", "yokluk bildiren sıfat yapım eki (-sIz)"),
    ("CI", "N", "N", "meslek", "meslek/uğraş bildiren yapım eki (-CI)"),
    ("CIk", "N", "N", "küçültme", "küçültme eki (-CIk)"),
    ("CA", "N", "N", "eşitlik", "eşitlik / tarz eki (-CA)"),
    ("DAş", "N", "N", "ortaklık", "ortaklık bildiren yapım eki (-DAş)"),
    # fiilden isim yapım / fiilimsiler
    ("mAk", "V", "N", "mastar", "mastar eki (-mAk)"),
    ("mA", "V", "N", "isim-fiil", "isim-fiil eki (-mA)"),
    ("(y)Iş", "V", "N", "isim-fiil", "isim-fiil eki (-(y)Iş)"),
    ("(y)IcI", "V", "N", "isim yap.", "fiilden isim yapım eki (-(y)IcI): yapan kişi"),
    ("gI", "V", "N", "isim yap.", "fiilden isim yapım eki (-gI)"),
    ("(y)An", "V", "N", "sıfat-fiil", "sıfat-fiil eki (-(y)An)"),
    ("DIk", "V", "N", "sıfat-fiil", "sıfat-fiil eki (-DIk)"),
    ("DIğ", "V", "N", "sıfat-fiil", "sıfat-fiil eki (-DIk, k→ğ)"),
    ("(y)Ip", "V", "A", "zarf-fiil", "zarf-fiil eki (-(y)Ip)"),
    ("(y)ArAk", "V", "A", "zarf-fiil", "zarf-fiil eki (-(y)ArAk)"),
    ("(y)IncA", "V", "A", "zarf-fiil", "zarf-fiil eki (-(y)IncA)"),
]

# ünlüyle biten gövde gerektiren tek harfli ekler
_AFTER_VOWEL_ONLY = {"t", "r", "m", "n", "mIz", "nIz"}
# ünsüzle biten gövde gerektirenler
_AFTER_CONS_ONLY = {"Ar", "Ir", "Im", "ImIz", "InIz"}
# başındaki ünlüsü ünlüden sonra düşen ekler (oku-yor)
_VOWEL_DROP = {"Iyor"}


def _last_vowel(text: str) -> Optional[str]:
    for ch in reversed(text):
        if ch in VOWELS:
            return ch
    return None


def realize(pattern: str, prev: str) -> Optional[str]:
    """Bir ek şablonunu, önceki metne göre yüzey biçimine çevirir."""
    ends_vowel = bool(prev) and prev[-1] in VOWELS
    if pattern in _AFTER_VOWEL_ONLY and not ends_vowel:
        return None
    if pattern in _AFTER_CONS_ONLY and ends_vowel:
        return None
    body = pattern
    out = ""
    if body.startswith("("):
        buf, body = body[1], body[3:]
        if ends_vowel:
            out = buf
    elif ends_vowel and body[0] in "AI" + VOWELS:
        if pattern in _VOWEL_DROP:
            body = body[1:]
        else:
            return None
    for ch in body:
        ctx = prev + out
        lv = _last_vowel(ctx) or "e"
        if ch == "A":
            out += "a" if lv in BACK else "e"
        elif ch == "I":
            if lv in BACK:
                out += "u" if lv in ROUNDED else "ı"
            else:
                out += "ü" if lv in ROUNDED else "i"
        elif ch in "DC":
            hard = bool(ctx) and ctx[-1] in HARD
            out += ("t" if hard else "d") if ch == "D" else ("ç" if hard else "c")
        else:
            out += ch
    return out


# ---------------------------------------------------------------------------
# Sonuç veri yapıları
# ---------------------------------------------------------------------------
@dataclass
class Morpheme:
    surface: str
    label: str
    description: str
    kind: str  # "root" | "prefix" | "suffix" | "infix"


@dataclass
class MorphResult:
    word: str
    language: str  # "tr" | "en"
    morphemes: List[Morpheme] = field(default_factory=list)
    lemma: str = ""
    known_root: bool = True
    notes: List[str] = field(default_factory=list)

    @property
    def segmented(self) -> str:
        return " + ".join(m.surface for m in self.morphemes)

    @property
    def labels(self) -> str:
        return " + ".join(m.label for m in self.morphemes)

    def format(self) -> str:
        return f"{self.word} → {self.segmented} ({self.labels})"

    def hyphenated(self) -> str:
        return "-".join(m.surface for m in self.morphemes)


# ---------------------------------------------------------------------------
# Türkçe analiz
# ---------------------------------------------------------------------------
def _root_candidates(word: str) -> List[Tuple[int, str, str, str]]:
    """(bitiş indeksi, yüzey, sözlük biçimi, not) listesi döndürür."""
    cands = []
    for end in range(1, len(word) + 1):
        pre = word[:end]
        rest = word[end:]
        if pre in ROOTS:
            cands.append((end, pre, pre, ""))
        if rest and rest[0] in VOWELS and pre[-1] in _SOFTEN:
            hard = pre[:-1] + _SOFTEN[pre[-1]]
            if hard in ROOTS:
                cands.append((end, pre, hard, f"ünsüz yumuşaması: {hard} → {pre}"))
        if rest[:4] in ("ıyor", "iyor", "uyor", "üyor"):
            for v in "ae":
                if pre + v in ROOTS and ROOTS[pre + v] == "V":
                    cands.append((end, pre, pre + v, f"ünlü daralması: {pre + v} → {pre}{rest[0]}"))
    return cands


def _parse_suffixes(word: str, pos: int, state: str, prev: str, depth: int = 0):
    """word[pos:] kısmını ek dizisine ayıran tüm yolları üretir."""
    if pos == len(word):
        yield []
        return
    if depth > 9 or state == "A":
        return
    for pattern, src, dst, short, desc in _TR_SUFFIX_TABLE:
        if state not in src:
            continue
        surf = realize(pattern, prev)
        if not surf or not word.startswith(surf, pos):
            continue
        for tail in _parse_suffixes(word, pos + len(surf), dst, prev + surf, depth + 1):
            yield [(surf, short, desc)] + tail


_NATURAL_AFTER = {"geçmiş z.", "hikâye", "şart"}  # geldi-m, gelse-k


def _score(sufs) -> Tuple[int, int]:
    """Tek harfli belirsiz ekleri cezalandır, sonra daha ayrıntılı ayrımı seç."""
    singles, prev = 0, ""
    for s, label, _ in sufs:
        if len(s) == 1 and prev not in _NATURAL_AFTER:
            singles += 1
        prev = label
    return (-singles, len(sufs))


def analyze_turkish(word: str) -> MorphResult:
    w = tr_lower(word.strip())
    res = MorphResult(word=w, language="tr")
    if w in ROOTS:
        pos_name = "fiil kökü" if ROOTS[w] == "V" else "isim kökü"
        res.morphemes = [Morpheme(w, "kök", pos_name, "root")]
        res.lemma = w
        return res

    best = None
    for end, surf, lemma, note in _root_candidates(w):
        for sufs in _parse_suffixes(w, end, ROOTS[lemma], surf):
            cand = (_score(sufs), surf, lemma, note, sufs)
            if best is None or cand[0] > best[0]:
                best = cand
    if best is not None:
        _, surf, lemma, note, sufs = best
        pos_name = "fiil kökü" if ROOTS[lemma] == "V" else "isim kökü"
        res.morphemes = [Morpheme(surf, "kök", f"{pos_name}: {lemma}", "root")]
        res.morphemes += [Morpheme(s, l, d, "suffix") for s, l, d in sufs]
        res.lemma = lemma
        if note:
            res.notes.append(note)
        return res

    # Sözlükte kök yok: sondan başa açgözlü ek soyma (en az 2 harflik kök)
    res.known_root = False
    best_fb = None
    for end in range(2, len(w) + 1):
        root = w[:end]
        if not any(c in VOWELS for c in root):
            continue
        for state in ("N", "V"):
            for sufs in _parse_suffixes(w, end, state, root):
                cand = (_score(sufs), -end, root, state, sufs)
                if best_fb is None or cand[:2] > best_fb[:2]:
                    best_fb = cand
                break
    if best_fb is not None and best_fb[4]:
        _, _, root, state, sufs = best_fb
        res.morphemes = [Morpheme(root, "kök?", "tahmini kök (sözlükte yok)", "root")]
        res.morphemes += [Morpheme(s, l, d, "suffix") for s, l, d in sufs]
        res.lemma = root
    else:
        res.morphemes = [Morpheme(w, "kök?", "ek bulunamadı", "root")]
        res.lemma = w
    res.notes.append("Kök sözlükte bulunamadı; analiz tahminidir.")
    return res


# ---------------------------------------------------------------------------
# İngilizce analiz
# ---------------------------------------------------------------------------
EN_ROOTS = set("""
forget act form play read write work help hope care use love like move make take give
nation natur govern develop manage teach learn speak think know understand believe
agree appear connect correct comfort complete create decide depend direct do educat
employ end enjoy equal fair faith friend fear grace happy harm heart help honest
human kind legal logic loyal mean member mind mix nerve normal obey order pay peace
pleasant polite possible power public real regular respect rest sad self sense
sleep social soft success taste thank threat true trust usual value view wonder
child hood brother king free wise bold dark light quick slow deep wide strong weak
build break run walk talk jump paint sing compute program code test debug compile
cover lock load install deploy format inform organ modern global central local
""".split())

EN_PREFIXES = [
    ("counter", "karşı önek"), ("inter", "arası önek"), ("trans", "öte/geçiş öneki"),
    ("super", "üstün önek"), ("under", "alt/eksik önek"), ("over", "aşırı önek"),
    ("anti", "karşıt önek"), ("multi", "çok önek"), ("semi", "yarı önek"),
    ("mis", "yanlış önek"), ("non", "olumsuz önek"), ("pre", "ön önek"),
    ("dis", "olumsuz önek"), ("sub", "alt önek"), ("un", "olumsuz önek"),
    ("re", "tekrar önek"), ("in", "olumsuz önek"), ("im", "olumsuz önek"),
    ("ir", "olumsuz önek"), ("il", "olumsuz önek"), ("de", "giderme önek"),
    ("en", "fiil yapım öneki"), ("co", "birlikte önek"), ("ex", "eski/dış önek"),
]
EN_SUFFIXES = [
    ("ation", "isim yapım eki"), ("ition", "isim yapım eki"), ("tion", "isim yapım eki"),
    ("sion", "isim yapım eki"), ("ment", "isim yapım eki"), ("ness", "isim yapım eki"),
    ("ship", "durum bildiren isim eki"), ("hood", "durum bildiren isim eki"),
    ("able", "sıfat yapım eki"), ("ible", "sıfat yapım eki"), ("less", "yokluk eki"),
    ("ful", "dolu/sıfat yapım eki"), ("ous", "sıfat yapım eki"), ("ive", "sıfat yapım eki"),
    ("ize", "fiil yapım eki"), ("ise", "fiil yapım eki"), ("ify", "fiil yapım eki"),
    ("ity", "isim yapım eki"), ("ism", "akım/öğreti eki"), ("ist", "kişi eki"),
    ("ing", "-ing (süreç/isim-fiil)"), ("ed", "geçmiş zaman/ortaç eki"),
    ("est", "en üstünlük eki"), ("er", "kişi/karşılaştırma eki"), ("or", "kişi eki"),
    ("al", "sıfat yapım eki"), ("ic", "sıfat yapım eki"), ("ly", "zarf yapım eki"),
    ("en", "fiil yapım eki"), ("es", "çoğul / 3. tekil eki"), ("s", "çoğul / 3. tekil eki"),
    ("y", "sıfat yapım eki"), ("iz", "fiil yapım eki (ize, e düşmesi)"),
]


def _en_root_match(word: str, start: int):
    """(bitiş, yüzey, sözlük biçimi, not) üretir."""
    for end in range(start + 2, len(word) + 1):
        surf = word[start:end]
        if surf in EN_ROOTS:
            yield end, surf, surf, ""
        if surf + "e" in EN_ROOTS and end < len(word):
            yield end, surf, surf + "e", f"e düşmesi: {surf}e → {surf}"
        if surf.endswith("i") and surf[:-1] + "y" in EN_ROOTS:
            yield end, surf, surf[:-1] + "y", f"y→i değişimi: {surf[:-1]}y → {surf}"


def _en_suffix_chain(word: str, pos: int, depth: int = 0):
    if pos == len(word):
        yield []
        return
    if depth >= 4:
        return
    for suf, label in EN_SUFFIXES:
        if word.startswith(suf, pos):
            for tail in _en_suffix_chain(word, pos + len(suf), depth + 1):
                yield [(suf, label)] + tail


def analyze_english(word: str) -> MorphResult:
    w = word.strip().lower()
    res = MorphResult(word=w, language="en")
    best = None

    def prefix_paths(pos: int, acc, depth=0):
        yield pos, acc
        if depth < 2:
            for p, label in EN_PREFIXES:
                if w.startswith(p, pos) and len(w) - pos - len(p) >= 3:
                    yield from prefix_paths(pos + len(p), acc + [(p, label)], depth + 1)

    for ppos, prefs in prefix_paths(0, []):
        for end, surf, lemma, note in _en_root_match(w, ppos):
            infix = []
            nxt = end
            # ünsüz ikizleşmesi: forget + t + able
            if (end < len(w) and w[end] == surf[-1] and surf[-1] not in "aeiouy"
                    and surf[-2:-1] in tuple("aeiou")):
                infix = [(w[end], "harf ikizleşmesi")]
                nxt = end + 1
            for chain in _en_suffix_chain(w, nxt):
                for inf in ([infix, []] if infix else [[]]):
                    if inf == [] and infix:
                        continue
                    singles = sum(1 for s, _ in chain if len(s) == 1)
                    score = (1, -singles, len(prefs) + len(chain) + len(inf))
                    if best is None or score > best[0]:
                        best = (score, prefs, surf, lemma, note, inf, chain)
    if best is None:
        res.known_root = False
        res.morphemes = [Morpheme(w, "kök?", "sözlükte bulunamadı", "root")]
        res.lemma = w
        res.notes.append("Kök sözlükte bulunamadı.")
        return res
    _, prefs, surf, lemma, note, inf, chain = best
    res.morphemes = [Morpheme(p, l, l, "prefix") for p, l in prefs]
    res.morphemes.append(Morpheme(surf, "kök", f"kök: {lemma}", "root"))
    res.morphemes += [Morpheme(s, l, l, "infix") for s, l in inf]
    res.morphemes += [Morpheme(s, l, l, "suffix") for s, l in chain]
    res.lemma = lemma
    if note:
        res.notes.append(note)
    return res


# ---------------------------------------------------------------------------
# Genel arayüz
# ---------------------------------------------------------------------------
def detect_language(word: str) -> str:
    return "tr" if set(tr_lower(word)) & TR_CHARS else "auto"


@lru_cache(maxsize=None)
def analyze(word: str, language: str = "auto") -> MorphResult:
    """Kelimeyi analiz eder. language: 'tr', 'en' veya 'auto'."""
    word = word.strip()
    if not word:
        raise ValueError("Boş kelime analiz edilemez.")
    if language == "auto":
        language = detect_language(word)
    if language == "tr":
        return analyze_turkish(word)
    if language == "en":
        return analyze_english(word)
    tr, en = analyze_turkish(word), analyze_english(word)
    if tr.known_root and (not en.known_root or len(tr.morphemes) >= len(en.morphemes)):
        return tr
    if en.known_root:
        return en
    return tr


def format_analysis(word: str, language: str = "auto") -> str:
    return analyze(word, language).format()


if __name__ == "__main__":  # python -m nexus.morphology kelime...
    import sys

    for arg in sys.argv[1:] or ["evlendirecekler", "unforgettable"]:
        print(format_analysis(arg))


# ---------------------------------------------------------------------------
# Genişletilmiş sözlük (lexicon.py) — saf veri, döngüsel import yok
# ---------------------------------------------------------------------------
from .lexicon import EN_ROOTS_EXTRA as _EN_EXTRA
from .lexicon import TR_NOUNS as _TR_NOUNS_EXTRA
from .lexicon import TR_VERBS as _TR_VERBS_EXTRA

for _w in _TR_NOUNS_EXTRA.split():
    ROOTS.setdefault(_w, "N")
for _w in _TR_VERBS_EXTRA.split():
    ROOTS[_w] = "V"
EN_ROOTS |= set(_EN_EXTRA.split())
