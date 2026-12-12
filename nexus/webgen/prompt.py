"""nexus/webgen/prompt.py — Türkçe istemi PageSpec'e çevirir (tür, başlık, renk, tema, öğeler, tarih).

Kural tabanlıdır ve temkinlidir: istek bir web sayfası/tarayıcı uygulaması isteği değilse None döner.
"""

from __future__ import annotations

import datetime as _dt
import re
import zlib
from typing import Any, Dict, List, Optional, Tuple

from ..textutil import fold, tr_lower
from .spec import KIND_BY_KEY, PageSpec
from .theme import tr_title, tr_upper

_TR = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")


def _dfold(s: str) -> str:
    """Noktalamayı koruyan katlama (tarih/saat ayrıştırmak için)."""
    return tr_lower(s or "").translate(_TR)


def _rx(p: str) -> "re.Pattern[str]":
    return re.compile(p)


# ---------------------------------------------------------------- tür anahtar kelimeleri
# (tür, katlanmış düzenli ifade, ağırlık). Ağırlık >= 4 "güçlü" sayılır.
_KIND_RULES: List[Tuple[str, "re.Pattern[str]", int]] = [(k, _rx(p), w) for k, p, w in [
    ("scene3d", r"\b(3d|3 ?b|3 boyutlu|uc boyutlu|three ?js|webgl)\b", 8),
    ("game_snake", r"\b(yilan oyun\w*|snake( game)?|yilan)\b", 6),
    ("game_tictactoe", r"\b(xox\w*|x o x|tic tac toe|tictactoe|uc tas)\b", 6),
    ("game_guess", r"\b(sayi tahmin\w*|tahmin oyun\w*|sayi bulma\w*|sayiyi bul\w*|guess (the )?number|number guess\w*)\b", 6),
    ("game_memory", r"\b(hafiza (oyun\w*|kart\w*)|eslestirme (oyun\w*|kart\w*)|kart eslestirme\w*|memory (game|card\w*)|eslesen kart\w*)\b", 6),
    ("game_memory", r"\bkart oyun\w*", 4),
    ("game_breakout", r"\b(tugla kirma\w*|tugla oyun\w*|breakout|arkanoid|pong)\b", 6),
    ("game_snake", r"\b(oyun\w*|game)\b", 1),
    ("quiz", r"\b(quiz\w*|bilgi yarisma\w*|genel kultur (testi|sorulari|oyunu|yarismasi)|trivia|\d+ sorulu\w*|soru cevap oyun\w*|bilgi testi\w*)\b", 6),
    ("quiz", r"\b(sinav\w*|testi)\b", 3),
    ("calculator", r"\b(hesap makin\w*|calculator)\b", 6),
    ("pomodoro", r"\b(pomodoro\w*|odak(lanma)? (sayac\w*|zamanlayic\w*)|calisma zamanlayic\w*)\b", 6),
    ("stopwatch", r"\b(kronometre\w*|stopwatch|sure olcer\w*|tur sayac\w*)\b", 6),
    ("countdown", r"\b(geri say\w*|countdown|kalan sure sayac\w*)\b", 6),
    ("countdown", r"\b\d+ (saniye|sn|dakika|dk|saat|gun)\w* (zamanlayic\w*|sayac\w*|timer)", 7),
    ("stopwatch", r"\b(zamanlayic\w*|timer)\b", 3),
    ("clock", r"\b(dijital saat\w*|analog saat\w*|duvar saati\w*|saat uygulama\w*|canli saat\w*|clock|dunya saatleri|saat (sayfa\w*|site\w*|widget\w*))\b", 6),
    ("clock", r"\bsaat\b", 2),
    ("drawing", r"\b(cizim (tahta\w*|uygulama\w*|sayfa\w*|alan\w*|programi)|boyama (sayfa\w*|uygulama\w*|tahta\w*|programi)|paint|drawing|whiteboard|beyaz tahta\w*|karalama\w*|resim cizme\w*)\b", 6),
    ("piano", r"\b(piyano\w*|piano|synth\w*|sentezleyici\w*|org calan)\b", 6),
    ("markdown", r"\b(markdown\w*|md (editor\w*|duzenleyici\w*))\b", 6),
    ("color_palette", r"\b(renk palet\w*|palet (uretici\w*|olusturucu\w*)|color palette\w*|renk uretici\w*|renk secici\w*|palette generator|renk uyumu)\b", 6),
    ("dashboard", r"\b(dashboard\w*|gosterge panel\w*|yonetim panel\w*|admin panel\w*|kontrol panel\w*|analitik\w*|istatistik (sayfa\w*|panel\w*)|grafikli (sayfa\w*|panel\w*)|satis panel\w*|rapor panel\w*|grafik (sayfa\w*|panel\w*))\b", 5),
    ("todo", r"\b(yapilacak\w*|todo\w*|to do\w*|gorev (listesi|takip\w*|yoneticisi|uygulama\w*)|is listesi|checklist|yapilacaklar)\b", 6),
    ("notes", r"\b(not defter\w*|not alma\w*|not uygulama\w*|notlar uygulama\w*|notepad|notes app|notlarim)\b", 6),
    ("login", r"\b(giris (formu|ekrani|paneli)|login\w*|uye girisi\w*|kayit (formu|ol\w*|sayfasi|ekrani)|oturum ac\w*|sign ?(in|up)|uyelik formu|giris kayit)\b", 5),
    ("login", r"\bgiris sayfa\w*", 3),
    ("contact", r"\b(iletisim (formu|sayfasi|sitesi)|contact( form| page)?|bize ulas\w*|geri bildirim formu|mesaj formu|basvuru formu)\b", 5),
    ("contact", r"\bform\w*", 2),
    ("faq", r"\b(sss|sikca sorulan\w*|sik sorulan\w*|faq|akordeon\w*|soru cevap sayfa\w*|yardim merkezi)\b", 6),
    ("docs", r"\b(dokumantasyon\w*|dokuman sitesi|belgelendirme|docs|documentation|kullanim kilavuzu\w*|kilavuz\w*|api (dokuman\w*|referans\w*)|teknik dokuman\w*|belge sitesi)\b", 5),
    ("pricing", r"\b(fiyat tablo\w*|fiyatlandirma\w*|pricing|abonelik (plan\w*|paket\w*)|uyelik (plan\w*|paket\w*)|fiyat plan\w*|paket fiyat\w*|fiyat listesi)\b", 6),
    ("shop", r"\b(oto galeri\w*|arac galeri\w*|araba galeri\w*)\b", 9),
    ("shop", r"\b(magaza\w*|e ticaret\w*|eticaret\w*|online satis\w*|urun vitrin\w*|vitrin\w*|alisveris (sitesi|sayfasi)|shop|store|butik\w*|dukkan\w*|sepet\w*|satis sitesi)\b", 4),
    ("restaurant", r"\b(restoran\w*|restaurant|kafe\w*|cafe\w*|kahve(?!rengi)\w*|lokanta\w*|pastane\w*|pizzaci\w*|pizza\w*|burgerci\w*|kebapci\w*|menu\w*|meyhane\w*|bistro\w*|firin\w*|kahvalti salonu)\b", 4),
    ("event", r"\b(etkinlik\w*|davetiye\w*|davet\w*|dogum gun\w*|dugun\w*|konser\w*|konferans\w*|festival\w*|parti\w*|mezuniyet\w*|seminer\w*|nikah\w*|kina gecesi|lansman\w*|zirve\w*|wedding|birthday|invitation|event)\b", 4),
    ("blog", r"\b(blog\w*|makale sitesi|yazi sitesi|kisisel gunluk|haber sitesi)\b", 5),
    ("cv", r"\b(ozgecmis\w*|cv\w*|resume|biyografi sayfa\w*)\b", 5),
    ("portfolio", r"\b(portfoy\w*|portfolyo\w*|portfolio|kisisel (site\w*|web\w*|sayfa\w*)|kendi sitem\w*|profil sayfa\w*)\b", 5),
    ("gallery", r"\b(galeri\w*|gallery|sanat (sitesi|sayfasi|galerisi)|sergi(?!le)\w*|uretken sanat|generative art)\b", 5),
    ("page404", r"\b(404\w*|sayfa bulunamadi|bulunamadi sayfa\w*|not found|hata sayfa\w*)\b", 6),
    ("landing", r"\b(landing( page)?|acilis sayfa\w*|tanitim (sayfa\w*|site\w*)|urun tanitim\w*|girisim\w*|startup|sirket\w*|firma\w*|ajans\w*|kurumsal|isletme\w*|saas|uygulama tanitim\w*|mobil uygulama sitesi)\b", 3),
]]

_PAGE_AFTER = _rx(r"\s+(sitesi|sayfasi|sayfa|site|uygulamasi|oyunu|formu|ekrani|app|page|tablosu|paneli|editoru|sayaci)\b")

# ---------------------------------------------------------------- kabul / ret kuralları
_VERB = _rx(
    r"\b(?:yap(?:ar|sana|san|sin|in|iniz|abilir\w*|mani\w*|maniz\w*|alim|acak\w*|mak|malisin|iver|tir\w*)?"
    r"|olustur(?!ul)\w*|hazirla(?!n)\w*|tasarla(?!n)\w*|uret(?:ir|sene|sana|ebilir\w*|mek|meni\w*|in|iver)?"
    r"|kodla(?!n)\w*|yaz(?:ar|sana|san|in|iniz|abilir\w*|mani\w*|mak|iver)?|kur(?:ar|sana|san|abilir\w*|mak|mani\w*|un)?"
    r"|gelistir(?!il)\w*|yarat(?!il)\w*|istiyorum|isterim|istiyoruz|lazim|gerek(?:iyor|li)?|ihtiyacim"
    r"|make|create|build|generate|design|write|code|need)\b")
_STRONG_WEB = _rx(
    r"\b(web ?site\w*|website\w*|internet site\w*|site\w*|web sayfa\w*|internet sayfa\w*|web ?page\w*|landing( page)?"
    r"|acilis sayfa\w*|ana ?sayfa\w*|web uygulama\w*|web app\w*|webapp\w*|web arayuz\w*|single page\w*"
    r"|html5? (?:ile )?(?:bir )?(?:sayfa\w*|site\w*|sablon\w*|template\w*|belge\w*|dosya\w*|kod\w*))\b")
_SAYFA = _rx(r"\bsayfa\w*")
_SITE = _rx(r"\b(site\w*|website\w*|web ?site\w*)")
_WEBWORD = _rx(r"\b(html5?|web|internet)\b")
_TECH = _rx(r"\b(html5?|css3?|javascript|js|web|tarayici\w*|browser\w*|internet|online|website)\b")
_DESCRIPTIVE = _rx(r"\b(olan|iceren|bulunan|barindiran|gosteren)\b")
_BLOCK = _rx(
    r"\b(nasil|nedir|nelerdir|ne demek|ne anlama|ne ise yarar|neden|nicin|niye|hangi\w*"
    r"|kac (para|lira|tl|dolar|euro|gun|saat|dakika|hafta|ay)|ne kadar|maliyet\w*|ogren(?!ci)\w*|ogret(?!men)\w*"
    r"|tavsiye\w*|oner\w*|en iyi|fark(i|lari)?|karsilastir\w*|hosting\w*|domain\w*|alan adi\w*|sunucu\w*|server\w*"
    r"|backend|flask|django|fastapi|express\w*|laravel|spring|rails|node ?js|nodejs|php|asp ?net|wordpress|wix|shopify"
    r"|indir(?!im)\w*|guncelle\w*|duzelt\w*|hackle\w*|video(su|yu|lar\w*)?|animasyon(u|lari|unu)?|gif\w*|klip\w*|mp4"
    r"|stl|obj|gltf|kisa film|yayinla\w*|deploy\w*|excel|word|powerpoint|sunum\w*|slayt\w*|slide\w*)\b")
_SEARCH = _rx(r"\b(ara|arat|arastir\w*|search|bul|sorgula)\b")
_INET = _rx(r"\b(internet\w*|web(de|den)?|google\w*|vikipedi\w*|wikipedia|duckduckgo|bing)\b")
_QPART = {"mi", "mu", "misin", "musun", "misiniz", "musunuz", "midir", "mudur", "miyim", "muyum", "miyiz", "muyuz"}

_BRANDS = ("facebook", "instagram", "google", "gmail", "youtube", "twitter", "tiktok", "netflix", "amazon",
           "apple", "icloud", "microsoft", "outlook", "hotmail", "whatsapp", "telegram", "linkedin", "paypal",
           "trendyol", "hepsiburada", "yemeksepeti", "e devlet", "edevlet", "akbank", "ziraat", "is bankasi",
           "yapi kredi", "vakifbank", "halkbank", "binance", "steam", "discord", "spotify", "snapchat",
           "pinterest", "reddit", "github", "dropbox", "yandex", "turkcell", "vodafone", "turk telekom", "roblox",
           "epic games", "playstation", "xbox")
_FRAMEWORKS = _rx(r"\b(react|vue|angular|svelte|bootstrap|tailwind|jquery|next ?js|nuxt|three ?js)\b")
_SERVER_LANGS = _rx(r"\b(python|java|c#|c\+\+|ruby|go|rust|kotlin|swift)\b")

# ---------------------------------------------------------------- renkler
_COLORS: List[Tuple[str, str, str]] = [
    ("gece mavisi", "#1e2a78", "gece mavisi"), ("gok mavisi", "#4fa3e0", "gök mavisi"),
    ("acik mavi", "#5fa8f5", "açık mavi"), ("koyu mavi", "#1e3799", "koyu mavi"),
    ("petrol mavisi", "#0a7e8c", "petrol mavisi"), ("buz mavisi", "#7cc6e8", "buz mavisi"),
    ("koyu yesil", "#1e7a46", "koyu yeşil"), ("acik yesil", "#6fcf87", "açık yeşil"),
    ("nane yesili", "#3eb489", "nane yeşili"), ("zeytin yesili", "#708238", "zeytin yeşili"),
    ("cimen yesili", "#4caf50", "çimen yeşili"), ("neon yesil", "#39ff14", "neon yeşil"),
    ("koyu kirmizi", "#a4161a", "koyu kırmızı"), ("acik pembe", "#ff8fab", "açık pembe"),
    ("neon pembe", "#ff2bd6", "neon pembe"), ("koyu mor", "#4a148c", "koyu mor"), ("acik mor", "#a985e0", "açık mor"),
    ("kahverengi", "#8b5a2b", "kahverengi"), ("kahve rengi", "#8b5a2b", "kahve rengi"),
    ("lacivert", "#1f3a93", "lacivert"), ("kirmizi", "#e63946", "kırmızı"), ("mavi", "#3a86ff", "mavi"),
    ("yesil", "#2ecc71", "yeşil"), ("mor", "#8e44ad", "mor"), ("turuncu", "#f77f00", "turuncu"),
    ("pembe", "#ff4d8d", "pembe"), ("sari", "#ffbe0b", "sarı"), ("turkuaz", "#00b4d8", "turkuaz"),
    ("siyah", "#2b2d42", "siyah"), ("beyaz", "#e9ecef", "beyaz"), ("gri", "#7f8c8d", "gri"),
    ("altin", "#d4a017", "altın"), ("gumus", "#a8a9ad", "gümüş"), ("bordo", "#800020", "bordo"),
    ("bej", "#c8ad7f", "bej"), ("lila", "#b399d4", "lila"), ("eflatun", "#a05195", "eflatun"),
    ("haki", "#8a9a5b", "haki"), ("mercan", "#ff7f50", "mercan"), ("fusya", "#d61f69", "fuşya"),
    ("indigo", "#4b3fd6", "indigo"), ("zumrut", "#009b77", "zümrüt"), ("bronz", "#cd7f32", "bronz"),
    ("magenta", "#c2185b", "magenta"), ("camgobegi", "#00bcd4", "camgöbeği"), ("lavanta", "#9b88d6", "lavanta"),
    ("red", "#e63946", "kırmızı"), ("blue", "#3a86ff", "mavi"), ("green", "#2ecc71", "yeşil"),
    ("purple", "#8e44ad", "mor"), ("orange", "#f77f00", "turuncu"), ("pink", "#ff4d8d", "pembe"),
    ("yellow", "#ffbe0b", "sarı"), ("teal", "#14a3a3", "camgöbeği"), ("black", "#2b2d42", "siyah"),
    ("white", "#e9ecef", "beyaz"), ("gray", "#7f8c8d", "gri"), ("grey", "#7f8c8d", "gri"),
    ("gold", "#d4a017", "altın"), ("navy", "#1f3a93", "lacivert"), ("cyan", "#00bcd4", "camgöbeği"),
    ("violet", "#7f5af0", "mor"),
]
# Yiyecekle karışabilen renkler yalnızca "rengi/renkli/tonu" ile birlikte sayılır.
_FOOD_COLORS: List[Tuple[str, str, str]] = [
    ("somon", "#fa8072", "somon"), ("seftali", "#ffb38a", "şeftali"), ("krem", "#e8d8b0", "krem"),
    ("bakir", "#b87333", "bakır"), ("visne", "#a4133c", "vişne"), ("limon", "#d4e157", "limon"),
    ("hardal", "#c9a227", "hardal"), ("nar", "#c0392b", "nar"), ("lime", "#9ccc65", "lime"),
]
_COLOR_SUFFIX = r"(?:msi|imsi|umsu|li|lu|si|su|i|u)?"

_DARK = _rx(r"\b(koyu|karanlik|siyah|gece) (tema\w*|mod\w*|renkli|zemin\w*|arka ?plan\w*)\b|\b(karanlik|dark( mode| theme)?)\b"
            r"|\bkoyu\b(?! (mavi|yesil|kirmizi|mor|pembe|gri|turuncu|sari|lacivert|kahverengi|renk))")
_LIGHT = _rx(r"\b(acik|aydinlik|beyaz) (tema\w*|mod\w*|zemin\w*|arka ?plan\w*)\b|\b(aydinlik|light( mode| theme)?)\b")

# ---------------------------------------------------------------- sayılar
_NUMWORDS = {"bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
             "on": 10, "onbir": 11, "on bir": 11, "oniki": 12, "on iki": 12, "on bes": 15, "onbes": 15,
             "yirmi": 20, "otuz": 30}
_COUNT_NOUNS = r"(soru\w*|urun\w*|cift\w*|kart\w*|eser\w*|gorsel\w*|resim\w*|paket\w*|plan\w*|yazi\w*|gonderi\w*|makale\w*|madde\w*)"

# ---------------------------------------------------------------- tarih
_MONTHS = {"ocak": 1, "subat": 2, "mart": 3, "nisan": 4, "mayis": 5, "haziran": 6, "temmuz": 7, "agustos": 8,
           "eylul": 9, "ekim": 10, "kasim": 11, "aralik": 12, "january": 1, "february": 2, "march": 3,
           "april": 4, "may": 5, "june": 6, "july": 7, "august": 8, "september": 9, "october": 10,
           "november": 11, "december": 12}
_MONTH_TR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
             "Kasım", "Aralık"]
_MONTH_RX = "|".join(sorted(_MONTHS, key=len, reverse=True))
# (katlanmış ifade, (ay, gün) ya da özel kural, etiket, başlık)
_HOLIDAYS: List[Tuple[str, Any, str, str]] = [
    (r"\byilbas\w*|\byeni yil\w*|\bnew year", (1, 1), "Yılbaşı", "Yılbaşına Geri Sayım"),
    (r"\bsevgililer gun\w*|\bvalentine", (2, 14), "Sevgililer Günü", "Sevgililer Günü'ne Geri Sayım"),
    (r"\bcocuk bayram\w*", (4, 23), "23 Nisan", "23 Nisan'a Geri Sayım"),
    (r"\bisci bayram\w*|\bemek ve dayanisma", (5, 1), "1 Mayıs", "1 Mayıs'a Geri Sayım"),
    (r"\bgenclik ve spor\w*", (5, 19), "19 Mayıs", "19 Mayıs'a Geri Sayım"),
    (r"\bzafer bayram\w*", (8, 30), "Zafer Bayramı", "Zafer Bayramı'na Geri Sayım"),
    (r"\bcumhuriyet bayram\w*", (10, 29), "Cumhuriyet Bayramı", "Cumhuriyet Bayramı'na Geri Sayım"),
    (r"\bcadilar bayram\w*|\bhalloween", (10, 31), "Cadılar Bayramı", "Cadılar Bayramı'na Geri Sayım"),
    (r"\bnoel\w*|\bchristmas", (12, 25), "Noel", "Noel'e Geri Sayım"),
    (r"\banneler gun\w*", "mother", "Anneler Günü", "Anneler Günü'ne Geri Sayım"),
    (r"\bbabalar gun\w*", "father", "Babalar Günü", "Babalar Günü'ne Geri Sayım"),
]


def _nth_sunday(year: int, month: int, n: int) -> _dt.date:
    d = _dt.date(year, month, 1)
    d += _dt.timedelta(days=(6 - d.weekday()) % 7)
    return d + _dt.timedelta(weeks=n - 1)


def _fmt_dt(d: _dt.datetime, with_time: bool) -> str:
    s = "%d %s %d" % (d.day, _MONTH_TR[d.month], d.year)
    return s + (" %02d:%02d" % (d.hour, d.minute) if with_time else "")


def _time_of(t: str) -> Optional[Tuple[int, int]]:
    m = re.search(r"\b(?:saat\s*)?([01]?\d|2[0-3])[:.]([0-5]\d)\b(?![./]\d)", t)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.search(r"\bsaat\s+([01]?\d|2[0-3])\b(?![:.]\d)", t)
    if m:
        return int(m.group(1)), 0
    return None


def parse_when(text: str, now: Optional[_dt.datetime] = None) -> Optional[Tuple[_dt.datetime, str, str]]:
    """İstemdeki açık tarih/saati bulur: (zaman, etiket, başlık önerisi) ya da None."""
    now = now or _dt.datetime.now().replace(microsecond=0)
    t = _dfold(text)
    tm = _time_of(t)
    hh, mi = tm if tm else (0, 0)

    def future(y: int, m: int, d: int, roll: bool) -> Optional[_dt.datetime]:
        try:
            cand = _dt.datetime(y, m, d, hh, mi)
        except ValueError:
            return None
        if roll and cand <= now:
            try:
                cand = _dt.datetime(y + 1, m, d, hh, mi)
            except ValueError:
                return None
        return cand

    for rx, rule, label, title in _HOLIDAYS:
        if re.search(rx, t):
            if rule == "mother" or rule == "father":
                for y in (now.year, now.year + 1):
                    dd = _nth_sunday(y, 5, 2) if rule == "mother" else _nth_sunday(y, 6, 3)
                    cand = _dt.datetime(dd.year, dd.month, dd.day, hh, mi)
                    if cand > now:
                        return cand, label, title
                continue
            cand = future(now.year, rule[0], rule[1], True)
            if cand:
                return cand, label, title
    m = re.search(r"\b(\d{4})-(\d{1,2})-(\d{1,2})(?:[t ](\d{1,2}):(\d{2}))?", t)
    if m:
        if m.group(4):
            hh, mi = int(m.group(4)), int(m.group(5))
        c = future(int(m.group(1)), int(m.group(2)), int(m.group(3)), False)
        if c:
            return c, _fmt_dt(c, bool(tm or m.group(4))), "Geri Sayım"
    m = re.search(r"\b(\d{1,2})[./](\d{1,2})[./](\d{4})\b", t)
    if m:
        c = future(int(m.group(3)), int(m.group(2)), int(m.group(1)), False)
        if c:
            return c, _fmt_dt(c, bool(tm)), "Geri Sayım"
    m = re.search(r"\b(\d{1,2})\s+(%s)\w*(?:\s+(\d{4}))?" % _MONTH_RX, t)
    if m:
        y = int(m.group(3)) if m.group(3) else now.year
        c = future(y, _MONTHS[m.group(2)], int(m.group(1)), not m.group(3))
        if c:
            return c, _fmt_dt(c, bool(tm)), "Geri Sayım"
    m = re.search(r"\b(%s)\w*\s+(\d{4})\b" % _MONTH_RX, t)
    if m:
        c = future(int(m.group(2)), _MONTHS[m.group(1)], 1, False)
        if c:
            return c, _fmt_dt(c, bool(tm)), "Geri Sayım"
    m = re.search(r"\b(20\d{2})\s*(?:'?\s*(?:ye|ya|e|a)\b|yil\w*)", t)
    if m:
        c = future(int(m.group(1)), 1, 1, False)
        if c:
            return c, "%d" % c.year, "%d Yılına Geri Sayım" % c.year
    base: Optional[_dt.date] = None
    if re.search(r"\byarin\w*", t):
        base = now.date() + _dt.timedelta(days=1)
    elif re.search(r"\bhafta ?sonu\w*", t):
        base = now.date() + _dt.timedelta(days=(5 - now.weekday()) % 7 or 7)
    elif re.search(r"\bhaftaya\b", t):
        base = now.date() + _dt.timedelta(days=7)
    elif tm:
        base = now.date()
    if base is not None:
        c = _dt.datetime(base.year, base.month, base.day, hh, mi)
        if c <= now and not re.search(r"\b(yarin|haftaya|hafta ?sonu)", t):
            c += _dt.timedelta(days=1)
        return c, _fmt_dt(c, True), "Geri Sayım"
    return None


_UNITS = {"saniye": 1, "sn": 1, "dakika": 60, "dk": 60, "saat": 3600, "sa": 3600, "gun": 86400, "hafta": 604800}


def _duration(t: str) -> Optional[int]:
    total = 0
    for m in re.finditer(r"\b(\d+(?:[.,]\d+)?)\s*(saniye|sn|dakika|dk|saat|sa|gun|hafta)(?:lik|luk|lık|lük)?\b", t):
        try:
            total += float(m.group(1).replace(",", ".")) * _UNITS[m.group(2)]
        except ValueError:
            pass
    return int(total) if total > 0 else None


def _dur_title(sec: int) -> Tuple[str, str]:
    if sec % 86400 == 0:
        n, u, suf = sec // 86400, "gün", "Günlük"
    elif sec % 3600 == 0:
        n, u, suf = sec // 3600, "saat", "Saatlik"
    elif sec % 60 == 0:
        n, u, suf = sec // 60, "dakika", "Dakikalık"
    else:
        n, u, suf = sec, "saniye", "Saniyelik"
    return "%d %s" % (n, u), "%d %s Geri Sayım" % (n, suf)


def parse_countdown(text: str, now: Optional[_dt.datetime] = None) -> Dict[str, Any]:
    """Geri sayım hedefi: {"mode":"date","target":[y,a,g,s,d,sn],"label",...} ya da
    {"mode":"duration","seconds":N,"label",...}. Hiçbir şey yoksa bir sonraki yılbaşı."""
    now = now or _dt.datetime.now().replace(microsecond=0)
    t = _dfold(text)
    when = parse_when(text, now)
    if when:
        d, label, title = when
        return {"mode": "date", "target": [d.year, d.month, d.day, d.hour, d.minute, 0], "label": label,
                "title": title}
    sec = _duration(t)
    if sec:
        sec = min(sec, 365 * 86400)
        label, title = _dur_title(sec)
        if re.search(r"\bsonra\w*", t) or sec > 86400:
            d = now + _dt.timedelta(seconds=sec)
            return {"mode": "date", "target": [d.year, d.month, d.day, d.hour, d.minute, d.second],
                    "label": _fmt_dt(d, True), "title": "Geri Sayım"}
        return {"mode": "duration", "seconds": sec, "label": label, "title": title}
    ny = _dt.datetime(now.year + 1, 1, 1)
    return {"mode": "date", "target": [ny.year, 1, 1, 0, 0, 0], "label": "Yılbaşı", "title": "Yılbaşına Geri Sayım"}


# ---------------------------------------------------------------- başlık / öğeler / bölümler

_STOP = {"bir", "bana", "benim", "icin", "ile", "yeni", "lutfen", "guzel", "sik", "modern", "basit", "sade", "harika",
         "tek", "html", "css", "javascript", "web", "internet", "site", "sitesi", "sayfa", "sayfasi", "ve", "de", "da",
         "bu", "su", "o", "cok", "en", "olan", "adinda", "adli", "isimli", "kucuk", "buyuk", "hizli", "temiz",
         "profesyonel", "kurumsal", "kisisel", "online", "dijital", "renkli", "koyu", "acik", "tema", "temali"}
_BOUNDARY = _rx(r"^(yap\w*|olustur\w*|hazirla\w*|tasarla\w*|uret\w*|kodla\w*|yaz\w*|kur\w*|istiyorum|olsun|site\w*|"
                r"sayfa\w*|icin|icinde|iceren|olan|portfoy\w*|blog\w*|restoran\w*|kafe\w*|ve bir|lutfen|bana)$")

_QUOTE_RX = [re.compile(r'"([^"\n]{1,80})"'), re.compile(r"“([^”\n]{1,80})”"), re.compile(r"«([^»\n]{1,80})»"),
             re.compile(r"(?:(?<=\s)|^)[‘']([^'’\n]{1,80}?)[’'](?=$|\s|[.,;:!?)]|[a-zçğıöşü]{1,8}\b)")]
_NAMED_RX = re.compile(r"((?:[^\s,;:.!?]+\s+){0,4}?[^\s,;:.!?]+)\s+(?:adında|adinda|adlı|adli|isimli|isminde|ismiyle|adıyla|adiyla)\b", re.I)
_ADI_RX = re.compile(r"\b(?:adı|adi|ismi)\s+['\"“]?(.{1,60}?)['\"”]?\s+olan\b", re.I)
_FOR_RX = re.compile(r"((?:[^\s,;:.!?]+\s+){0,3}?[^\s,;:.!?]+)\s+için\b", re.I)
_TITLE_RX = re.compile(r"\bbaşl(?:ığı|ık)\b\s*[:=]?\s*['\"“]?(.{2,60}?)['\"”]?(?:\s+olsun\b|\s*$|[.;])", re.I)
_SUB_RX = re.compile(r"\b(?:slogan(?:ı|i)?|alt ?başl(?:ığı|ık))\b\s*[:=]?\s*['\"“]?(.{2,90}?)['\"”]?(?:\s+olsun\b|\s*$|[.;])", re.I)
_POSS_RX = re.compile(r"\b([A-ZÇĞİÖŞÜ][a-zçğıöşü]+(?:\s+[A-ZÇĞİÖŞÜ][a-zçğıöşü]+){0,2})['’](n?[ıiuü]n)\b")
_COUPLE_RX = re.compile(r"\b([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)\s+(?:ile|ve|&)\s+([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)['’]n?[ıiuü]n\s+(?:düğün|nikah|nikâh)", re.I)
_ITEM_RX = re.compile(
    r"(?:(?:menü(?:de|sünde|müzde)|menu(?:de|sunde)|ürünler(?:de|imizde)|listede|görevlerde|yapılacaklarda|seçeneklerde"
    r"|paketlerde|planlarda|yemeklerde|projelerde|yazılarda|maddelerde|sorularda|özelliklerde)\s*[:\-–]?"
    r"|(?:menü(?:sü|müz)?|menu|ürünler(?:im|imiz)?|liste(?:m|si)?|görevler(?:im)?|yapılacaklar|seçenekler|paketler|planlar"
    r"|yemekler|projeler(?:im)?|yazılar(?:ım)?|maddeler|sorular|özellikler)\s*:)\s*(.+?)\s*"
    r"(?:\b(?:olsun|bulunsun|yer alsın|olacak|olmalı|içersin|koy|ekle|var)\b|$|[.;!?])", re.I)
_SECTION_RX = re.compile(r"([^.;:!?]*?)\s+(?:bölüm(?:leri|ü|üm|lerim)?|bolum(?:leri|u)?|kısım(?:ları)?|kısmı|kisim(?:lari)?|sekme(?:leri|si)?)\b", re.I)
_SPLIT_RX = re.compile(r"\s*(?:,|;|\bve\b|\bile\b|\band\b|&|/|\+)\s*", re.I)


def _clean_name(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "").strip().strip("'\"“”‘’«».,;:!?-")).strip()
    return s[:60].strip()


def _cap_run(words: List[str], at_start: bool) -> Optional[str]:
    """Kelime listesinin sonundaki büyük harfle başlayan dizi (özel ad)."""
    run: List[str] = []
    for w in reversed(words):
        if w[:1].isupper() or w[:1].isdigit():
            run.insert(0, w)
        else:
            break
    if not run:
        return None
    if len(run) == 1 and at_start and len(words) == 1:
        f = fold(run[0])
        if re.search(r"(m|im|um|imiz|umuz|niz|iniz)$", f) or f in _STOP:
            return None
    return " ".join(run)


def _title(raw: str) -> Tuple[Optional[str], List[Tuple[int, int]]]:
    for rx in _QUOTE_RX:
        m = rx.search(raw)
        if m and _clean_name(m.group(1)):
            return _clean_name(m.group(1)), [m.span()]
    m = _TITLE_RX.search(raw)
    if m and _clean_name(m.group(1)):
        return _clean_name(m.group(1)), [m.span()]
    m = _ADI_RX.search(raw)
    if m and _clean_name(m.group(1)):
        return _clean_name(m.group(1)), [m.span()]
    m = _NAMED_RX.search(raw)
    if m:
        words = [w for w in m.group(1).split()]
        name = _cap_run(words, m.start() == 0)
        if not name:
            keep = [w for w in words if fold(w) not in _STOP and not _BOUNDARY.match(fold(w))]
            name = " ".join(keep[-2:]) if keep else None
        if name:
            return _clean_name(name), [m.span()]
    m = _FOR_RX.search(raw)
    if m:
        words = m.group(1).split()
        name = _cap_run(words, m.start() == 0)
        if name and fold(name) not in _STOP:
            return _clean_name(name), [m.span()]
    return None, []


def _split_list(span: str) -> List[str]:
    out: List[str] = []
    for part in _SPLIT_RX.split(span):
        p = _clean_name(re.sub(r"\b(gibi|vb|vs|falan|olsun|bulunsun)\b\.?", "", part, flags=re.I))
        p = re.sub(r"^(bir|birkaç|biraz)\s+", "", p, flags=re.I)
        if 2 <= len(p) <= 40 and fold(p) not in _STOP:
            out.append(tr_upper(p[:1]) + p[1:])
    seen, uniq = set(), []
    for p in out:
        k = fold(p)
        if k not in seen:
            seen.add(k)
            uniq.append(p)
    return uniq[:16]


def _items(raw: str) -> Tuple[List[str], List[Tuple[int, int]]]:
    m = _ITEM_RX.search(raw)
    if not m:
        return [], []
    its = _split_list(m.group(1))
    if any(_BOUNDARY.match(fold(i)) or re.search(r"\b(olan|site\w*|sayfa\w*|yap\w*)\b", fold(i)) for i in its):
        return [], []
    return (its, [m.span()]) if its else ([], [])


def _sections(raw: str) -> Tuple[List[str], List[Tuple[int, int]]]:
    m = _SECTION_RX.search(raw)
    if not m:
        return [], []
    words = m.group(1).split()
    keep: List[str] = []
    for w in reversed(words):
        fw = fold(w)
        if _BOUNDARY.match(fw) or fw in ("bir", "icinde"):
            break
        keep.insert(0, w)
    secs = _split_list(" ".join(keep))
    if not secs:
        return [], []
    start = m.start(1) + len(m.group(1)) - len(" ".join(keep)) if keep else m.start()
    return secs[:10], [(max(0, start), m.end())]


def _blank(raw: str, spans: List[Tuple[int, int]]) -> str:
    chars = list(raw)
    for a, b in spans:
        for i in range(max(0, a), min(len(chars), b)):
            chars[i] = " "
    return "".join(chars)


def _colors(f: str) -> Tuple[Optional[str], Optional[str]]:
    m = re.search(r"#([0-9a-f]{6}|[0-9a-f]{3})\b", f)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return "#" + h, "#" + h
    best: Optional[Tuple[int, str, str]] = None
    for key, hexv, name in _COLORS:
        m = re.search(r"\b%s%s\b" % (re.escape(key), _COLOR_SUFFIX), f)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), hexv, name)
    for key, hexv, name in _FOOD_COLORS:
        m = re.search(r"\b%s (rengi\w*|renkli|ton\w*)\b" % re.escape(key), f)
        if m and (best is None or m.start() < best[0]):
            best = (m.start(), hexv, name)
    return (best[1], best[2]) if best else (None, None)


def _theme(f: str) -> Optional[str]:
    if _DARK.search(f):
        return "dark"
    if _LIGHT.search(f):
        return "light"
    return None


def _counts(f: str) -> Dict[str, int]:
    for w, n in sorted(_NUMWORDS.items(), key=lambda kv: -len(kv[0])):
        f = re.sub(r"\b%s\s+(?=%s)" % (re.escape(w), _COUNT_NOUNS), "%d " % n, f)
    out: Dict[str, int] = {}
    pats = [("soru", r"(\d+)\s*soru\w*"), ("urun", r"(\d+)\s*urun\w*"), ("cift", r"(\d+)\s*cift\w*"),
            ("kart", r"(\d+)\s*kart\w*"), ("eser", r"(\d+)\s*(?:eser|gorsel|resim|calisma)\w*"),
            ("paket", r"(\d+)\s*(?:paket|plan|seviye)\w*"), ("yazi", r"(\d+)\s*(?:yazi|gonderi|makale)\w*")]
    for key, p in pats:
        m = re.search(r"\b" + p, f)
        if m:
            try:
                out[key] = int(m.group(1))
            except ValueError:
                pass
    return out


# ---------------------------------------------------------------- tür tespiti

def detect_kind(text: str) -> Tuple[Optional[str], int]:
    """(tür, en güçlü eşleşme ağırlığı) — eşleşme yoksa (None, 0)."""
    f = fold(text)
    scores: Dict[str, List[int]] = {}
    for kind, rx, w in _KIND_RULES:
        for m in rx.finditer(f):
            bonus = 2 if _PAGE_AFTER.match(f, m.end()) else 0
            s = scores.setdefault(kind, [0, 0, m.start()])
            s[0] += w + bonus
            s[1] = max(s[1], w)
            s[2] = min(s[2], m.start())
    if not scores:
        return None, 0
    kind = max(scores, key=lambda k: (scores[k][0], -scores[k][2]))
    return kind, scores[kind][1]


def _question_blocked(f: str) -> bool:
    toks = f.split()
    for i, t in enumerate(toks):
        if t in _QPART:
            prev = toks[i - 1] if i else ""
            if not _VERB.fullmatch(prev):
                return True
    return False


def is_page_request(text: str) -> bool:
    """Mesaj bir web sayfası / tarayıcı uygulaması üretme isteği mi?"""
    return _accept(text)[0]


def _accept(raw: str) -> Tuple[bool, Optional[str], int]:
    title, tspans = _title(raw)
    its, ispans = _items(raw)
    secs, sspans = _sections(raw)
    body = _blank(raw, tspans + ispans + sspans)
    f = fold(body)
    ffull = fold(raw)
    kind, strength = detect_kind(body)
    if re.search(r"https?://|\bwww\.", raw, re.I):
        return False, kind, strength
    if _BLOCK.search(f) or _question_blocked(f):
        return False, kind, strength
    if _SEARCH.search(f) and _INET.search(f):
        return False, kind, strength
    if re.search(r"\b(vikipedi\w*|wikipedia)\b", ffull):
        return False, kind, strength
    verb = bool(_VERB.search(f))
    web = bool(_STRONG_WEB.search(f) or (_SAYFA.search(f) and _WEBWORD.search(f)))
    tech = bool(_TECH.search(f))
    if web and verb:
        return True, kind, strength
    if kind and strength >= 4 and tech:
        return True, kind, strength
    if kind and tech and verb:
        return True, kind, strength
    if kind and strength >= 4 and _SITE.search(f):
        return True, kind, strength
    if kind and strength >= 4 and _SAYFA.search(f):
        toks = f.split()
        last = toks[-1] if toks else ""
        if verb or _DESCRIPTIVE.search(f) or last.startswith("sayfa"):
            return True, kind, strength
    return False, kind, strength


# ---------------------------------------------------------------- varyantlar ve varsayılanlar

_RESTAURANT = {
    "cafe": ("Köşe Kafe", "Özenle demlenmiş kahveler, ev yapımı tatlılar"),
    "pizza": ("Napoli Pizza", "Taş fırında, ince hamur, bol malzeme"),
    "bakery": ("Tatlı Fırın", "Her sabah taze, sıcacık lezzetler"),
    "restaurant": ("Lezzet Durağı", "Taze, mevsimlik ve ev yapımı lezzetler"),
}
_EVENT = {
    "birthday": ("Doğum Günü Partisi", "Pasta, müzik ve bol kahkaha! Seni de aramızda görmek istiyoruz.", "Doğum Günü"),
    "wedding": ("Düğün Davetiyesi", "Bu mutlu günümüzde sizleri de aramızda görmekten onur duyarız.", "Düğünü"),
    "concert": ("Yaz Konseri", "Açık havada, yıldızların altında unutulmaz bir gece.", "Konseri"),
    "conference": ("Teknoloji Zirvesi", "Konuşmalar, atölyeler ve tanışma fırsatlarıyla dolu bir gün.", "Konferansı"),
    "graduation": ("Mezuniyet Töreni", "Emeklerimizi birlikte kutlayalım!", "Mezuniyet Töreni"),
    "party": ("Büyük Parti", "Müzik, dans ve sürprizler seni bekliyor.", "Partisi"),
    "generic": ("Etkinlik Daveti", "Sizi de aramızda görmekten mutluluk duyarız.", "Etkinliği"),
}


def _restaurant_variant(f: str) -> str:
    if re.search(r"\b(kafe\w*|cafe\w*|kahve(?!rengi)\w*|kahvalti\w*)", f):
        return "cafe"
    if re.search(r"\b(pizza\w*|pizzaci\w*)", f):
        return "pizza"
    if re.search(r"\b(pastane\w*|firin\w*|bakery|unlu mamul\w*)", f):
        return "bakery"
    return "restaurant"


def _event_variant(f: str) -> str:
    for v, rx in (("birthday", r"dogum gun\w*|birthday"), ("wedding", r"dugun\w*|nikah\w*|evlen\w*|wedding|kina"),
                  ("concert", r"konser\w*|festival\w*|concert"),
                  ("conference", r"konferans\w*|seminer\w*|zirve\w*|lansman\w*|panel\b|summit"),
                  ("graduation", r"mezuniyet\w*"), ("party", r"parti\w*|kutlama\w*|party")):
        if re.search(r"\b(%s)" % rx, f):
            return v
    return "generic"


def _topic(raw: str) -> Optional[str]:
    """'araba kiralama sitesi' -> 'Araba Kiralama' (landing konusu)."""
    words = re.findall(r"[\wçğıöşüÇĞİÖŞÜâîû&+#-]+", raw)
    for i, w in enumerate(words):
        if re.match(r"^(site|sitesi|sayfası|sayfasi|websitesi)$", fold(w)):
            keep: List[str] = []
            for p in reversed(words[max(0, i - 4):i]):
                fp = fold(p)
                if fp in _STOP or _BOUNDARY.match(fp) or fp.isdigit() or _colors(fp)[0] or detect_kind(fp)[1] >= 3:
                    break
                keep.insert(0, p)
            if keep:
                return tr_title(" ".join(keep[-3:]))
    return None


def parse(text: str, force: bool = False, now: Optional[_dt.datetime] = None) -> Optional[PageSpec]:
    """İstemi PageSpec'e çevirir; sayfa isteği değilse None. `force=True` her metinden sayfa çıkarır."""
    if not isinstance(text, str) or not text.strip():
        return None
    raw = re.sub(r"\s+", " ", text.strip())[:2000]
    ok, kind, strength = _accept(raw)
    if not ok and not force:
        return None
    f = fold(raw)
    notes: List[str] = []
    understood: List[str] = []
    generic_game = False
    if kind is None:
        kind = "landing"
    elif kind == "game_snake" and strength < 4:
        generic_game = True
    info = KIND_BY_KEY[kind]

    title, tspans = _title(raw)
    items, ispans = _items(raw)
    sections, sspans = _sections(raw)
    rest = fold(_blank(raw, tspans + ispans))
    accent, color_name = _colors(re.sub(_DARK.pattern + "|" + _LIGHT.pattern, " ", rest))
    theme = _theme(rest)
    extra: Dict[str, Any] = {"prompt": raw, "seed": zlib.crc32(f.encode("utf-8")) & 0xFFFFFFFF}
    subtitle = ""
    m = _SUB_RX.search(raw)
    if m:
        subtitle = _clean_name(m.group(1))

    counts = _counts(f)
    if kind in ("quiz", "faq") and "soru" in counts:
        extra["count"] = counts["soru"]
    elif kind == "shop" and "urun" in counts:
        extra["count"] = counts["urun"]
    elif kind == "game_memory" and ("cift" in counts or "kart" in counts):
        extra["count"] = counts.get("cift") or max(2, counts["kart"] // 2)
    elif kind == "gallery" and "eser" in counts:
        extra["count"] = counts["eser"]
    elif kind == "pricing" and "paket" in counts:
        extra["count"] = counts["paket"]
    elif kind == "blog" and "yazi" in counts:
        extra["count"] = counts["yazi"]

    brand = next((b for b in _BRANDS if re.search(r"\b%s\b" % re.escape(b), f)), None)
    if brand:
        notes.append("Gerçek bir markayı taklit eden sayfa üretmiyorum; özgün, markasız bir tasarım hazırladım.")
        if title and brand in fold(title):
            title = None
    if _FRAMEWORKS.search(f):
        notes.append("Harici kütüphane kullanmadım: React/Vue/Bootstrap yerine saf HTML, CSS ve JavaScript; "
                     "sayfa tek dosyada, internetsiz çalışır.")
    elif _SERVER_LANGS.search(f) and kind not in ("scene3d",):
        notes.append("Tarayıcıda çalışan tek dosyalık bir sayfa hazırladım (sunucu tarafı kodu yok).")
    if generic_game:
        notes.append("Hangi oyunu istediğini anlayamadım; yılan oyunu hazırladım. Diğerleri: XOX, sayı tahmin, "
                     "hafıza kartları, tuğla kırma.")

    default_title, default_sub = info.title, info.subtitle
    if kind == "restaurant":
        v = _restaurant_variant(f)
        extra["variant"] = v
        default_title, default_sub = _RESTAURANT[v]
    elif kind == "event":
        v = _event_variant(f)
        extra["variant"] = v
        default_title, default_sub, suffix_label = _EVENT[v]
        mc = _COUPLE_RX.search(raw)
        mp = _POSS_RX.search(raw)
        if not title and mc and v == "wedding":
            title = "%s & %s" % (mc.group(1), mc.group(2))
            default_sub = "Evleniyoruz! Bu mutlu günümüzde sizi de aramızda görmek istiyoruz."
        elif not title and mp:
            title = "%s'%s %s" % (mp.group(1), mp.group(2), suffix_label)
        when = parse_when(raw, now)
        if when:
            d = when[0]
            if not _time_of(_dfold(raw)) and d.hour == 0 and d.minute == 0:
                d = d.replace(hour=9 if v == "conference" else 19, minute=30 if v == "conference" else 0)
            extra["event_date"] = {"target": [d.year, d.month, d.day, d.hour, d.minute, 0]}
            understood.append("tarih: %s" % _fmt_dt(d, True))
        else:
            base = (now or _dt.datetime.now()).date() + _dt.timedelta(days=30)
            extra["event_date"] = {"target": [base.year, base.month, base.day, 9 if v == "conference" else 19,
                                              30 if v == "conference" else 0, 0]}
            notes.append("İstemde tarih bulamadım; etkinliği 30 gün sonrasına koydum (sayfada kolayca değiştirilebilir).")
    elif kind == "countdown":
        cd = parse_countdown(raw, now)
        extra["countdown"] = cd
        default_title = cd.get("title") or default_title
        understood.append("hedef: %s" % (cd["label"] if cd["mode"] == "date" else cd["label"] + " (süre)"))
    elif kind in ("portfolio", "cv", "blog") and not title:
        mp = _POSS_RX.search(raw)
        if mp:
            title = mp.group(1)
    elif kind == "game_guess":
        m = re.search(r"\b(-?\d+)\s+(?:ile|ila|ve)?\s*(-?\d+)\s+arasi\w*", f)
        if m:
            extra["range"] = [int(m.group(1)), int(m.group(2))]
        else:
            m = re.search(r"\b(\d+)\s*(?:e|a|ye|ya)?\s+kadar\b", f)
            if m:
                extra["range"] = [1, int(m.group(1))]
        if "range" in extra:
            understood.append("aralık: %d–%d" % tuple(extra["range"]))
    elif kind == "game_snake":
        if re.search(r"\b(hizli|zor)\b", f):
            extra["speed"] = "fast"
        elif re.search(r"\b(yavas|kolay)\b", f):
            extra["speed"] = "slow"
    elif kind == "pomodoro":
        m = re.search(r"\b(\d+)\s*(?:dakika|dk)\w*", f)
        if m:
            extra["work_minutes"] = max(1, min(120, int(m.group(1))))
    elif kind == "scene3d":
        from .kinds.scene import scene_prompt   # döngüsel içe aktarım yok; tembel
        extra["scene_prompt"] = scene_prompt(raw)
    elif kind == "login" and brand:
        title = None

    topic_used = False
    if not title and kind == "landing":
        tp = _topic(raw)
        if tp:
            title, topic_used = tp, True
    if title and title == title.lower():
        title = tr_title(title)
    if title and fold(title) in _STOP:
        title = None
    final_title = title or default_title
    if not subtitle:
        if topic_used:
            subtitle = "%s artık çok daha kolay. Hızlı, modern ve güvenilir." % final_title
        elif kind == "quiz" and extra.get("count"):
            subtitle = "%d soruluk genel kültür testi — kaç doğru yapabileceksin?" % int(extra["count"])
        else:
            subtitle = default_sub

    understood.insert(0, "tür: %s" % info.desc)
    if title:
        understood.insert(1, "başlık: %s" % title)
    if accent:
        understood.append("renk: %s" % color_name)
    if theme:
        understood.append("tema: %s" % ("koyu" if theme == "dark" else "açık"))
    if items:
        understood.append("öğeler: %s" % ", ".join(items[:8]))
    if sections:
        understood.append("bölümler: %s" % ", ".join(sections))
    if extra.get("count") and kind not in ("countdown",):
        understood.append("sayı: %d" % int(extra["count"]))
    if notes:
        extra["notes"] = notes
    return PageSpec(kind=kind, title=final_title, subtitle=subtitle, accent=accent or info.accent,
                    theme=theme or info.theme, sections=sections, items=items, extra=extra,
                    understood=understood)
