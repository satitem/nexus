"""nexus/video/prompt.py — Türkçe istem -> VideoSpec.

Kapalı ama geniş bir sözlük: ortamlar, hava/efektler, aktörler, yazı ve grafikler,
3B nesneler, hareket ve kamera kipleri, stiller. Türkçe ekler (çoğul, hâl ekleri,
ünsüz yumuşaması) ASCII'ye indirgenmiş metin üzerinde düzenli ifadelerle tanınır.
Sinir ağı yok: kurallara dayalı ayrıştırma.
"""

from __future__ import annotations

import re
import zlib
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

from ..textutil import fold, tr_lower
from .spec import ActorSpec, GraphicSpec, ShotSpec, VideoSpec

Color = Tuple[int, int, int]

DEFAULT_SECONDS = 4.0
DEFAULT_FPS = 12
DEFAULT_SIZE = (320, 180)
MAX_W, MAX_H = 640, 360
MAX_SECONDS = 12.0
MAX_FPS = 24
MAX_FRAMES = 240

# ---------------------------------------------------------------- Türkçe ekler
_SUF_LIST = [
    "lar", "ler", "lari", "leri", "larin", "lerin", "larda", "lerde", "lardan", "lerden", "lara",
    "lere", "larla", "lerle", "lariyla", "leriyle", "larindan", "lerinden", "larinda", "lerinde",
    "i", "u", "a", "e", "in", "un", "nin", "nun", "da", "de", "ta", "te", "dan", "den", "tan",
    "ten", "ya", "ye", "yi", "yu", "yla", "yle", "la", "le", "li", "lu", "lik", "luk", "si", "su",
    "sin", "sun", "sini", "sunu", "nda", "nde", "ndan", "nden", "ndaki", "ndeki", "daki", "deki",
    "taki", "teki", "ki", "cik", "cuk", "ni", "nu", "na", "ne", "ini", "unu", "ine", "una", "inde",
    "unda", "inda", "unde", "inden", "undan", "indan", "unden", "iyla", "uyla", "iyle", "uyle",
    "im", "um", "imiz", "umuz", "sinda", "sunda", "sinde", "sunde", "sindan", "sinden", "lerine",
    "larina", "s", "es",
]
_SUF = "(?:" + "|".join(sorted(set(_SUF_LIST), key=len, reverse=True)) + ")?"


def _stem_rx(stem: str) -> str:
    def esc(s: str) -> str:
        return re.escape(s).replace("\\ ", " ").replace(" ", " ?")
    alts = [esc(stem)]
    mut = {"k": "g", "p": "b", "t": "d"}.get(stem[-1:])
    if mut and len(stem) >= 3 and " " not in stem[-3:]:
        alts.append(esc(stem[:-1] + mut) + "(?=[aeiou])")
    return r"\b(?:" + "|".join(alts) + ")" + _SUF + r"\b"


def _pat(p: str) -> str:
    if p.startswith("re:"):
        return p[3:]
    if p.startswith("=:"):            # tam sözcük
        return r"\b" + re.escape(p[2:]).replace("\\ ", " ") + r"\b"
    return _stem_rx(p)


# ---------------------------------------------------------------- sözlük
# (kategori, anahtar, Türkçe etiket, öncelik, kalıplar)
_VOCAB: List[Tuple[str, str, str, int, List[str]]] = [
    # stiller
    ("style", "nightvision", "gece görüşü", 90, ["gece gorus", "night vision", "termal kamera"]),
    ("style", "oldfilm", "eski film", 90, ["eski film", "sessiz film", "nostaljik", "vintage", "old film",
                                            "eski usul", "eski zaman"]),
    ("style", "bw", "siyah beyaz", 90, ["re:\\bsiyah ?beyaz\\w*", "black and white", "monokrom", "monochrome"]),
    ("style", "sepia", "sepya", 90, ["sepya", "sepia"]),
    ("style", "cinematic", "sinematik", 90, ["sinematik", "cinematic", "re:\\bsinema\\b", "film gibi",
                                              "re:\\bsinemaskop\\w*"]),
    ("style", "pastel", "pastel", 90, ["pastel"]),
    ("style", "pixel", "piksel / 8-bit", 90, ["piksel", "pixel", "re:\\b8 ?bit\\w*", "retro oyun",
                                               "re:\\b16 ?bit\\w*"]),
    # kamera
    ("camera", "orbit", "dönen kamera", 85, ["re:\\b(?:etrafinda|cevresinde|etrafinca) don\\w* kamera\\w*",
                                             "re:\\bkamera\\w* (?:etrafinda |)don\\w*", "orbit kamera",
                                             "orbiting camera", "re:\\b360 derece\\w*"]),
    ("camera", "zoom_in", "yakınlaşma", 80, ["re:\\byakinlas\\w*", "re:\\byaklas\\w* kamera\\w*", "zoom in",
                                             "re:\\bzoom\\b", "re:\\bzum\\b", "re:\\bkamera yaklas\\w*"]),
    ("camera", "zoom_out", "uzaklaşma", 80, ["re:\\buzaklas\\w*", "zoom out", "re:\\bgeri cekil\\w*"]),
    ("camera", "pan", "kaydırma (pan)", 80, ["re:\\bkaydirma\\w*", "re:\\bkamera\\w* kay\\w*", "re:\\bpan\\b",
                                              "panoramik", "re:\\byana kay\\w*", "re:\\bkayan kamera\\w*"]),
    ("camera", "shake", "kamera sallanması", 80, ["re:\\bsallanma\\w*", "re:\\bkamera\\w* sallan\\w*",
                                                 "re:\\bsarsint\\w*", "re:\\bdeprem\\w*", "camera shake",
                                                 "re:\\bkamera\\w* titre\\w*"]),
    # hareket kipleri
    ("global", "slowmo", "yavaş çekim", 88, ["re:\\b(?:yavas|agir) ?cekim\\w*", "slow motion", "slowmo",
                                             "re:\\bslow-mo\\b"]),
    ("mod", "ltr", "soldan sağa", 75, ["re:\\bsoldan saga\\b", "left to right"]),
    ("mod", "rtl", "sağdan sola", 75, ["re:\\bsagdan sola\\b", "right to left"]),
    ("mod", "fast", "hızlı", 70, ["re:\\bhizl[iı]\\w*", "re:\\bhizla\\b", "fast", "quick", "re:\\bseri\\b"]),
    ("mod", "slow", "yavaş", 70, ["re:\\byavas\\w*", "slow", "re:\\bagir agir\\b", "re:\\bsakin\\w*"]),
    ("mod", "up", "yukarı", 70, ["re:\\byukari\\w*", "re:\\byuksel\\w*", "re:\\bhavalan\\w*", "re:\\bkalkan\\b",
                                  "upward", "re:\\bgoge\\b"]),
    ("mod", "down", "aşağı", 70, ["re:\\basagi\\w*", "re:\\bdusen\\w*", "re:\\bduser\\w*", "re:\\binen\\b",
                                  "downward", "falling"]),
    ("mod", "orbit", "yörüngede dönen", 72, ["re:\\byorunge\\w*", "orbit", "re:\\betrafinda don\\w*"]),
    ("mod", "rotate", "dönen", 70, ["re:\\bdon(?:en|uyor|sun|erek|du|mekte|meli)\\w*", "re:\\bdonduru\\w*",
                                     "rotating", "spinning", "re:\\bkendi etrafinda\\b",
                                     "re:\\bcevril\\w*", "re:\\bdevrilen\\b", "re:\\bdonme\\w*"]),
    ("mod", "bounce", "zıplayan", 70, ["re:\\bzipla\\w*", "re:\\bzipl\\w*", "re:\\bseken\\w*", "re:\\bsekiyor\\w*",
                                       "bouncing", "re:\\bhopla\\w*", "re:\\bbounce\\w*"]),
    ("mod", "grow", "büyüyen", 70, ["re:\\bbuyuyen\\w*", "re:\\bbuyuyor\\w*", "re:\\bbuyusun\\b", "growing",
                                     "re:\\bacan\\b", "re:\\bacil\\w*", "re:\\bfiliz\\w*"]),
    ("mod", "shrink", "küçülen", 70, ["re:\\bkuculen\\w*", "re:\\bkuculuyor\\w*", "shrinking"]),
    ("mod", "blink", "yanıp sönen", 72, ["re:\\byanip son\\w*", "blinking", "re:\\bparlayip son\\w*",
                                         "re:\\bpirilda\\w*", "flashing"]),
    ("mod", "jitter", "titreyen", 70, ["re:\\btitre\\w*", "shaking", "re:\\btitrek\\w*"]),
    ("mod", "wave", "dalgalanan", 70, ["re:\\bdalgalan\\w*", "re:\\bdalgali\\w*", "waving"]),
    ("mod", "walk", "yürüyen", 68, ["re:\\byuru\\w*", "walking", "re:\\bkosan\\w*", "re:\\bkosuyor\\w*",
                                    "running", "re:\\bgezen\\w*", "re:\\bgeziyor\\w*", "re:\\bilerle\\w*",
                                    "re:\\bgiden\\b", "re:\\bgidiyor\\w*", "re:\\bgecen\\b", "re:\\bgeciyor\\w*",
                                    "re:\\bsurulen\\b", "re:\\bkosu\\w*"]),
    ("mod", "fly", "uçan", 68, ["re:\\bucan\\b", "re:\\bucuyor\\w*", "re:\\bucus\\w*", "flying",
                                "re:\\bsuzul\\w*", "re:\\bkanat cirp\\w*"]),
    ("mod", "swim", "yüzen", 68, ["re:\\byuzen\\b", "re:\\byuzuyor\\w*", "swimming", "re:\\bsuzen\\b",
                                  "re:\\bsalinan\\b", "re:\\bsaliniyor\\w*", "re:\\bsallanan\\b",
                                  "re:\\bsallaniyor\\w*"]),
    ("mod", "dance", "dans eden", 68, ["re:\\bdans\\w*", "dancing"]),
    # 3B anahtar sözcükleri
    ("word3d", "3d", "3B", 95, ["re:\\b3 ?d\\b", "re:\\b3 ?b\\b", "re:\\b3 boyutlu\\w*", "re:\\buc boyutlu\\w*",
                                "re:\\bthree d\\b"]),
    # ortamlar: gökyüzü / zaman
    ("sky", "synthwave", "neon ızgara (synthwave)", 66, ["synthwave", "retrowave", "vaporwave", "outrun",
                                                       "re:\\bneon (?:izgara|grid|sehir)\\w*",
                                                       "re:\\bretro (?:izgara|grid|gunes)\\w*",
                                                       "re:\\b80 ?ler\\w*", "re:\\b80s\\b"]),
    ("sky", "underwater", "sualtı", 65, ["re:\\bsu ?alt\\w*", "underwater", "re:\\bdeniz (?:alti|dibi)\\w*",
                                         "re:\\bokyanus (?:alti|dibi)\\w*", "mercan", "resif", "akvaryum",
                                         "aquarium", "re:\\bdenizin dibi\\w*"]),
    ("sky", "space", "uzay", 64, ["uzay", "space", "galaksi", "galaxy", "nebula", "bulutsu", "kozmos",
                                  "re:\\bevren\\w*", "samanyolu", "re:\\bgok ada\\w*", "cosmos"]),
    ("sky", "sunrise", "gün doğumu", 63, ["gun dogum", "re:\\bgun ?dog\\w*", "re:\\bgunes dog\\w*",
                                          "re:\\bdogan gunes\\w*", "safak", "tan vakti", "re:\\bseher\\w*",
                                          "sunrise", "re:\\bsafakta\\b"]),
    ("sky", "sunset", "gün batımı", 63, ["gun batim", "re:\\bgun ?bat\\w*", "re:\\bgunes bat\\w*",
                                         "re:\\bbatan gunes\\w*", "re:\\baksam\\w*", "alacakaranlik",
                                         "sunset", "dusk", "re:\\bgurup\\w*"]),
    ("sky", "night", "gece", 62, ["gece", "geceleyin", "night", "re:\\byildizli\\w*", "re:\\bkaranlik\\w*",
                                  "re:\\bay ?isig\\w*", "re:\\bgece ?yarisi\\w*", "midnight",
                                  "re:\\byildizlar\\w*"]),
    ("sky", "day", "gündüz", 60, ["gunduz", "re:\\bgunesli\\w*", "re:\\bgun isig\\w*", "re:\\bogle\\w*",
                                  "re:\\bsabah\\w*", "daytime", "re:\\baydinlik\\w*", "re:\\byaz gunu\\w*"]),
    ("skyweak", "day", "gökyüzü", 40, ["re:\\bgok ?yuz\\w*", "re:\\bsky\\b", "re:\\bgokte\\b", "re:\\bgoge\\b",
                                       "re:\\bhava\\w*\\b(?<!havai)"]),
    ("sky", "studio", "stüdyo", 58, ["studyo", "studio", "re:\\bduz arka ?plan\\w*", "re:\\bsade arka ?plan\\w*"]),
    # ortamlar: arazi
    ("terrain", "sea", "deniz", 55, ["deniz", "okyanus", "sea", "ocean", "dalga", "sahil", "plaj", "kumsal",
                                     "beach", "kiyi", "liman", "re:\\bgol(?:de|un|e|u|ler\\w*)?\\b", "lake",
                                     "re:\\bwaves?\\b"]),
    ("terrain", "desert", "çöl", 55, ["re:\\bcol(?:de|den|un|e|u|ler\\w*|deki|lerde)?\\b", "desert", "kumul",
                                      "re:\\bkum tepe\\w*", "sahra", "vaha", "re:\\bdeve\\w*", "kaktus", "cactus"]),
    ("terrain", "snow", "karlı manzara", 55, ["re:\\bkarli\\w*", "re:\\bkis(?:in|ta|tan|a|i|lik)?\\b",
                                              "re:\\bkis manzara\\w*", "winter", "snowy", "buzul", "kutup",
                                              "re:\\bkarla kapli\\w*", "re:\\bkardan adam\\w*"]),
    ("terrain", "city", "şehir", 55, ["sehir", "kent", "city", "gokdelen", "skyline", "cadde", "sokak",
                                      "metropol", "istanbul", "re:\\bnew york\\b", "re:\\bbina(?:lar\\w*|si|nin)?\\b",
                                      "re:\\btrafik\\w*", "re:\\bkasaba\\w*"]),
    ("terrain", "forest", "orman", 55, ["orman", "forest", "re:\\bwoods\\b", "re:\\bkoru\\b",
                                        "re:\\bagaclik\\w*"]),
    ("terrain", "mountains", "dağlar", 55, ["dag", "mountain", "re:\\btepeler\\w*", "zirve", "alpler",
                                            "re:\\bvadi\\w*", "re:\\bsira ?dag\\w*", "re:\\bkayalik\\w*"]),
    ("terrain", "meadow", "çayır", 55, ["cayir", "cimen", "cimenlik", "meadow", "re:\\bgrass\\b", "yesillik",
                                        "re:\\bkir(?:da|lar\\w*|daki)?\\b", "tarla", "bahce", "re:\\bpark(?:ta|ta|i|in)?\\b",
                                        "otlak", "yayla", "re:\\bkirsal\\w*", "re:\\bbaharda\\b", "re:\\bbahar\\b",
                                        "re:\\bkoy(?:de|un|u)?\\b", "re:\\bciftlik\\w*", "re:\\bhills?\\b"]),
    # hava / efektler
    ("effect", "shooting_star", "yıldız kayması", 54, ["re:\\byildiz kaymas\\w*", "re:\\bkayan yildiz\\w*",
                                                     "shooting star", "meteor", "re:\\bkuyruklu yildiz\\w*",
                                                     "re:\\bgoktas\\w*"]),
    ("effect", "aurora", "kuzey ışıkları", 54, ["re:\\bkuzey isik\\w*", "aurora", "re:\\bkutup isik\\w*",
                                                "northern lights"]),
    ("effect", "fireworks", "havai fişek", 54, ["re:\\bhavai ?fisek\\w*", "re:\\bfisek\\w*", "firework",
                                                 "re:\\byilbasi\\w*", "re:\\bkutlama\\w*"]),
    ("effect", "volcano", "yanardağ", 54, ["yanardag", "volkan", "volcano", "re:\\blav(?:lar\\w*|i|in)?\\b",
                                           "lava", "re:\\bpuskur\\w*"]),
    ("effect", "rainbow", "gökkuşağı", 53, ["re:\\bgok ?kusag\\w*", "rainbow"]),
    ("effect", "storm", "fırtına / şimşek", 53, ["firtina", "storm", "simsek", "yildirim", "lightning",
                                                  "thunder", "re:\\bgok gurultu\\w*"]),
    ("effect", "rain", "yağmur", 52, ["yagmur", "rain", "saganak", "re:\\byagisli\\w*", "re:\\bciseleyen\\w*"]),
    ("effect", "snow", "kar", 52, ["re:\\bkar (?:yag\\w*|tane\\w*)", "re:\\bkar\\b", "re:\\bkarlar\\w*",
                                   "re:\\bkara kis\\b", "snow", "snowfall", "re:\\bkar yagisi\\w*", "re:\\bkarda\\b",
                                   "re:\\bkartane\\w*", "re:\\btipi\\w*", "re:\\bkarlarin\\b"]),
    ("effect", "fog", "sis", 52, ["re:\\bsis(?:li|te|in|ler\\w*|i|ten)?\\b", "fog", "re:\\bpus(?:lu)?\\b", "mist"]),
    ("effect", "wind", "rüzgar", 52, ["ruzgar", "wind", "esinti", "breeze", "re:\\brüzgar\\w*"]),
    ("effect", "clouds", "bulutlar", 51, ["bulut", "cloud"]),
    ("effect", "fire", "ateş", 51, ["re:\\bkamp ?ates\\w*", "re:\\bates(?:i|in|te|ten|li|ler\\w*|e)?\\b",
                                    "campfire", "re:\\bfire\\b", "alev", "yangin", "re:\\bsomine\\w*"]),
    ("effect", "smoke", "duman", 51, ["duman", "smoke", "buhar", "steam"]),
    ("effect", "bubbles", "baloncuk", 51, ["baloncuk", "kabarcik", "bubble", "re:\\bkopuk\\w*"]),
    ("effect", "confetti", "konfeti", 51, ["konfeti", "confetti", "re:\\bparti\\w*", "party", "re:\\bkutla\\w*"]),
    ("effect", "leaves", "uçuşan yapraklar", 51, ["yaprak", "sonbahar", "autumn", "leaves", "re:\\bguz\\b"]),
    # yazı ve hareketli grafikler
    ("graphic", "countdown", "geri sayım", 50, ["re:\\bgeri ?say\\w*", "countdown", "re:\\b3 2 1\\b",
                                               "re:\\bgerisayim\\w*"]),
    ("graphic", "loading", "yükleniyor çubuğu", 50, ["re:\\byukleniyor\\w*", "re:\\byukleme (?:cubu|bar)\\w*",
                                                    "loading", "re:\\bilerleme (?:cubu|bar)\\w*", "progress bar",
                                                    "re:\\bdolum cubu\\w*"]),
    ("graphic", "bars", "büyüyen çubuk grafik", 50, ["re:\\bcubuk grafi\\w*", "bar chart", "re:\\bsutun grafi\\w*",
                                                    "re:\\bgrafi(?:k|g)\\w*", "re:\\bistatistik\\w*", "chart"]),
    ("graphic", "logo", "logo gösterimi", 50, ["logo", "amblem", "re:\\blogo reveal\\b", "re:\\bintro\\b",
                                              "re:\\bjenerik ?(?:giris|acilis)\\w*"]),
    ("graphic", "credits", "jenerik", 49, ["jenerik", "credits", "re:\\bkapanis yazi\\w*"]),
    # aktörler
    ("actor", "balloon", "balon", 45, ["re:\\bbalon(?:lar\\w*|u|un|lu)?\\b", "balloon", "re:\\buçan balon\\w*"]),
    ("actor", "stickman", "çöp adam", 45, ["re:\\bcop ?adam\\w*", "stickman", "stick figure", "re:\\badam\\w*",
                                           "re:\\binsan(?:lar\\w*|i)?\\b", "re:\\bkisi(?:ler\\w*)?\\b",
                                           "re:\\bcocuk\\w*", "re:\\bkosucu\\w*", "re:\\bperson\\b",
                                           "re:\\bman\\b", "re:\\bkiz\\b", "re:\\boglan\\w*"]),
    ("actor", "sun", "güneş", 44, ["re:\\bgunes(?!li)\\w*", "re:\\bsun\\b"]),
    ("actor", "moon", "ay", 44, ["re:\\bay(?:i|in|a|da|dan|la|lar\\w*)?\\b", "moon", "dolunay", "hilal",
                                 "re:\\bdolun ay\\w*"]),
    ("actor", "ball", "top", 44, ["top", "ball", "re:\\bbasketbol\\w*", "re:\\bfutbol topu\\w*"]),
    ("actor", "car", "araba", 44, ["araba", "otomobil", "re:\\bcar\\b", "re:\\bcars\\b", "re:\\barac(?:lar\\w*|i)?\\b",
                                   "taksi", "re:\\byaris arabas\\w*", "re:\\botobus\\w*", "re:\\bkamyon\\w*",
                                   "re:\\bmotosiklet\\w*"]),
    ("actor", "train", "tren", 44, ["tren", "train", "lokomotif", "vagon", "re:\\bdemiryol\\w*"]),
    ("actor", "plane", "uçak", 44, ["ucak", "airplane", "re:\\bplane\\b", "re:\\bjet(?:ler\\w*)?\\b"]),
    ("actor", "rocket", "roket", 44, ["roket", "rocket", "fuze", "re:\\buzay mekig\\w*", "re:\\bfirlat\\w*"]),
    ("actor", "boat", "tekne", 44, ["tekne", "kayik", "yelkenli", "re:\\bsandal(?:la|da|i)?\\b", "boat",
                                    "re:\\bsailboat\\w*"]),
    ("actor", "ship", "gemi", 44, ["gemi", "vapur", "re:\\bship\\b", "re:\\bships\\b", "re:\\bferibot\\w*",
                                   "re:\\bkorsan gemi\\w*"]),
    ("actor", "fish", "balık", 44, ["balik", "re:\\bfish\\w*", "re:\\bbalina\\w*", "re:\\byunus\\w*"]),
    ("actor", "bird", "kuş", 44, ["kus", "bird", "marti", "re:\\bkarga\\w*", "re:\\bguvercin\\w*",
                                  "re:\\bkartal\\w*", "re:\\bseagull\\w*"]),
    ("actor", "butterfly", "kelebek", 44, ["kelebek", "butterfly", "re:\\bbutterflies\\b"]),
    ("actor", "pine", "çam ağacı", 45, ["re:\\bcam agac\\w*", "re:\\bcamlar\\w*", "re:\\bpine\\w*",
                                        "re:\\byilbasi agac\\w*", "re:\\bnoel agac\\w*"]),
    ("actor", "tree", "ağaç", 44, ["agac", "re:\\btrees?\\b", "re:\\bpalmiye\\w*", "re:\\bmese\\w*"]),
    ("actor", "flower", "çiçek", 44, ["cicek", "flower", "re:\\bgul(?:ler\\w*|u|un)?\\b", "re:\\blale\\w*",
                                      "re:\\bpapatya\\w*", "re:\\brose\\w*", "re:\\bbloom\\w*"]),
    ("actor", "house", "ev", 44, ["re:\\bev(?:i|in|de|den|ler\\w*|e|cik|imiz)?\\b", "re:\\bhouse\\w*",
                                  "re:\\bkulube\\w*", "re:\\bhome\\b", "re:\\bkoy evi\\w*"]),
    ("actor", "heart", "kalp", 44, ["kalp", "heart", "re:\\bsevgililer\\w*", "re:\\bask(?:im|imiz)?\\b",
                                    "re:\\blove\\b"]),
    ("actor", "star", "yıldız", 43, ["re:\\byildiz(?!li|lar)\\w*", "re:\\bstar\\b", "re:\\bstars\\b"]),
    ("actor", "earth", "dünya", 44, ["dunya", "earth", "re:\\bworld\\b"]),
    ("actor", "planet", "gezegen", 44, ["gezegen", "planet", "saturn", "re:\\bmars\\b", "jupiter", "neptun"]),
    ("actor", "clock", "saat", 44, ["re:(?<![0-9] )\\bsaat(?:i|in|ler\\w*)?\\b", "clock", "re:\\bduvar saati\\w*",
                                    "re:\\bkronometre\\w*"]),
    ("actor", "robot", "robot", 44, ["robot", "android", "re:\\bcyborg\\w*"]),
    ("actor", "cat", "kedi", 44, ["kedi", "re:\\bcat\\b", "re:\\bcats\\b", "re:\\bkitten\\w*", "re:\\bpisi\\w*"]),
    ("actor", "dog", "köpek", 44, ["kopek", "re:\\bdog\\b", "re:\\bdogs\\b", "re:\\bkucu\\b", "re:\\bpuppy\\b"]),
    ("actor", "shape_square", "kare", 30, ["re:\\bkare(?:ler\\w*|yi|nin)?\\b(?! (?:video|format|boyut|ekran))",
                                           "re:\\bsquare\\b"]),
    ("actor", "shape_triangle", "üçgen", 30, ["ucgen", "triangle"]),
    ("actor", "shape_circle", "daire", 30, ["daire", "re:\\bcember\\w*", "circle"]),
    ("actor", "shape_hexagon", "altıgen", 30, ["altigen", "hexagon"]),
]

# 3B nesneler (nexus-3d'nin bildiği ve 2B aktörü olmayanlar)
_SHAPES3D: List[Tuple[str, str, List[str]]] = [
    ("cube", "küp", ["kup", "re:\\bkutu\\w*", "re:\\bcube\\w*", "re:\\bbox\\b"]),
    ("sphere", "küre", ["kure", "re:\\bsphere\\w*", "re:\\bikosfer\\w*", "re:\\bbilye\\w*"]),
    ("cylinder", "silindir", ["silindir", "cylinder"]),
    ("cone", "koni", ["koni", "re:\\bcone\\w*", "re:\\bdondurma kulah\\w*"]),
    ("torus", "simit", ["simit", "torus", "re:\\bdonut\\w*", "re:\\bhalka\\w*", "re:\\bring\\b"]),
    ("pyramid", "piramit", ["piramit", "pyramid"]),
    ("prism", "prizma", ["prizma", "prism"]),
    ("capsule", "kapsül", ["kapsul", "capsule"]),
    ("tube", "boru", ["re:\\bboru\\w*", "re:\\btube\\b"]),
    ("gear", "dişli çark", ["re:\\bdisli\\w*", "re:\\bcark\\w*", "re:\\bgear\\w*"]),
    ("mobius", "Möbius şeridi", ["mobius"]),
    ("cup", "kupa", ["re:\\bkupa\\w*", "fincan", "re:\\bmug\\b", "re:\\bcup\\b"]),
    ("vase", "vazo", ["vazo", "vase"]),
    ("bottle", "şişe", ["re:\\bsise\\w*", "bottle"]),
    ("bowl", "kâse", ["re:\\bkase\\w*", "bowl"]),
    ("glass", "bardak", ["bardak", "re:\\bglass\\b"]),
    ("candle", "mum", ["re:\\bmum(?:u|lar\\w*)?\\b", "candle"]),
    ("table", "masa", ["masa", "re:\\btable\\b"]),
    ("chair", "sandalye", ["sandalye", "chair"]),
    ("tower", "kule", ["kule", "tower"]),
    ("castle", "kale", ["re:\\bkale(?:si|ler\\w*|nin)?\\b", "castle"]),
    ("snowman", "kardan adam", ["re:\\bkardan ?adam\\w*", "snowman"]),
    ("bridge", "köprü", ["kopru", "bridge"]),
    ("lamp", "lamba", ["lamba", "lamp"]),
    ("sword", "kılıç", ["kilic", "sword"]),
    ("dice", "zar", ["re:\\bzar(?:lar\\w*|i)?\\b", "dice"]),
    ("chess", "satranç tahtası", ["satranc", "chess"]),
    ("maze", "labirent", ["labirent", "maze"]),
    ("molecule", "molekül", ["molekul", "molecule", "re:\\bh2o\\b", "re:\\bmetan\\b"]),
    ("dna", "DNA sarmalı", ["re:\\bdna\\b"]),
    ("stairs", "merdiven", ["merdiven", "stairs"]),
    ("helix", "sarmal", ["re:\\bsarmal\\w*", "helix", "re:\\byay\\b"]),
    ("arrow3d", "ok", ["re:\\bok(?:u|lar)?\\b(?= )"]),
    ("disk", "disk", ["re:\\bdisk\\w*"]),
    ("text3d", "3B yazı", ["re:\\b3 ?d yazi\\w*"]),
]

_COLORS: Dict[str, Tuple[str, Color]] = {
    "kirmizi": ("kırmızı", (225, 45, 50)), "mavi": ("mavi", (45, 115, 235)),
    "lacivert": ("lacivert", (30, 45, 120)), "yesil": ("yeşil", (45, 175, 75)),
    "mor": ("mor", (140, 70, 200)), "turuncu": ("turuncu", (250, 135, 30)),
    "pembe": ("pembe", (245, 115, 175)), "sari": ("sarı", (250, 210, 45)),
    "turkuaz": ("turkuaz", (40, 205, 200)), "siyah": ("siyah", (30, 30, 34)),
    "beyaz": ("beyaz", (245, 245, 245)), "gri": ("gri", (135, 135, 142)),
    "altin": ("altın", (235, 185, 45)), "altin rengi": ("altın", (235, 185, 45)),
    "gumus": ("gümüş", (195, 198, 208)), "kahverengi": ("kahverengi", (135, 85, 45)),
    "kahve rengi": ("kahverengi", (135, 85, 45)), "bordo": ("bordo", (125, 25, 45)),
    "lila": ("lila", (195, 155, 225)), "eflatun": ("eflatun", (175, 125, 205)),
    "camgobegi": ("camgöbeği", (0, 195, 225)), "haki": ("haki", (140, 140, 80)),
    "bej": ("bej", (222, 202, 165)), "krem": ("krem", (250, 240, 212)),
    "mercan": ("mercan", (250, 125, 100)), "fusya": ("fuşya", (230, 45, 155)),
    "bronz": ("bronz", (200, 130, 60)), "zeytin yesili": ("zeytin yeşili", (110, 125, 45)),
    "acik mavi": ("açık mavi", (130, 195, 250)), "koyu mavi": ("koyu mavi", (25, 55, 145)),
    "acik yesil": ("açık yeşil", (135, 225, 115)), "koyu yesil": ("koyu yeşil", (25, 105, 45)),
    "gok mavisi": ("gök mavisi", (120, 185, 245)), "lime": ("limon yeşili", (170, 230, 50)),
    "red": ("kırmızı", (225, 45, 50)), "blue": ("mavi", (45, 115, 235)), "green": ("yeşil", (45, 175, 75)),
    "yellow": ("sarı", (250, 210, 45)), "orange": ("turuncu", (250, 135, 30)),
    "purple": ("mor", (140, 70, 200)), "pink": ("pembe", (245, 115, 175)),
    "white": ("beyaz", (245, 245, 245)), "black": ("siyah", (30, 30, 34)),
    "gray": ("gri", (135, 135, 142)), "grey": ("gri", (135, 135, 142)), "gold": ("altın", (235, 185, 45)),
    "silver": ("gümüş", (195, 198, 208)), "brown": ("kahverengi", (135, 85, 45)),
    "cyan": ("camgöbeği", (0, 195, 225)), "magenta": ("fuşya", (230, 45, 155)),
    "renkli": ("renkli", (0, 0, 0)), "rengarenk": ("rengarenk", (0, 0, 0)), "colorful": ("renkli", (0, 0, 0)),
}

_NUMBERS = {
    "bir": 1, "iki": 2, "uc": 3, "dort": 4, "bes": 5, "alti": 6, "yedi": 7, "sekiz": 8, "dokuz": 9,
    "on": 10, "onbir": 11, "oniki": 12, "onbes": 15, "yirmi": 20, "otuz": 30, "kirk": 40, "elli": 50,
    "birkac": 3, "bircok": 9, "yuzlerce": 15, "binlerce": 18, "cok sayida": 10, "bir suru": 10,
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "many": 9, "several": 3, "a few": 3,
}

_EN_SING = {"bird", "car", "tree", "star", "cat", "dog", "flower", "boat", "ship", "plane", "house",
            "heart", "balloon", "rocket", "robot", "planet", "clock", "train", "ball", "cloud", "fish"}

_SIZE_WORDS = {"buyuk": 1.35, "dev": 1.6, "kocaman": 1.6, "koca": 1.4, "devasa": 1.7, "big": 1.35,
               "huge": 1.6, "kucuk": 0.7, "minik": 0.6, "ufak": 0.7, "ufacik": 0.55, "kucucuk": 0.55,
               "small": 0.7, "tiny": 0.55, "mini": 0.6}

PLURAL_COUNT = {"bird": 5, "fish": 7, "tree": 4, "pine": 5, "flower": 5, "car": 3, "butterfly": 3,
                "balloon": 7, "house": 3, "star": 5, "heart": 5, "ball": 3, "boat": 2, "ship": 2, "cat": 2,
                "dog": 2, "robot": 2, "stickman": 3, "plane": 2, "rocket": 2, "planet": 2, "clock": 1,
                "shape_square": 3, "shape_triangle": 3, "shape_circle": 4, "shape_hexagon": 3, "earth": 1,
                "sun": 1, "moon": 1, "train": 1}

MAX_COUNT = {"fish": 24, "bird": 24, "butterfly": 10, "balloon": 16, "flower": 14, "tree": 12,
             "pine": 14, "star": 14, "heart": 14, "car": 6, "house": 6, "stickman": 8, "boat": 5, "ship": 3,
             "cat": 5, "dog": 5, "robot": 5, "ball": 8, "plane": 5, "rocket": 4, "planet": 4, "clock": 3,
             "train": 2, "sun": 1, "moon": 1, "earth": 2}

_FILLER = set("""
bir ve ile olan olsun bu su o da de ki cok gibi icin ama ya veya yada en daha her hep biraz sey seyler
the a an of with and in on at to is are be it its this that some video videosu videoyu videolar
videolari videosunu videoda animasyon animasyonu animasyonlu animasyonunu gif gifi klip klibi kisa film
hareketli gorsel goruntu resim yap yapar yapin yapiniz yapsana yapabilir misin musun mi mu yapar misin
olustur olusturur olustursana uret uretir ciz cizer hazirla hazirlar cek ceker istiyorum isterim
lutfen bana benim icin nexus saniye saniyelik sn san fps kare boyut boyutlu format formatta tane adet
eden yapan gelen var icinde uzerinde ustunde altinda yaninda onunde arkasinda dogru boyunca etrafinda
arasinda guzel harika hos sevimli tatli sirin super muhtesem make create generate render show me please
an animation clip gif movie little cute nice beautiful olan olarak sekilde bi tane iste haydi hadi
sahne sahnesi sahnede kisa uzun mp4 yazi yazisi yazili yazan yazsin metin baslik ekran olsun dursun
gorunsun gorunen gozuken ilk once ardindan sonra sonunda daha vardir var yok veya hem yine tekrar
renk renkli renginde rengi tonlarinda tonlu tonda ton yukseklik genislik dikey yatay hd reels shorts
tiktok story hikaye instagram youtube intro outro buyuk kucuk dev minik ufak kocaman efekt efekti efektli
efektiyle tarz tarzi tarzinda tarzda stil stili stilinde stilde stiliyle daktilo kamera kameranin kamerayla
oluyor olur oldu cubugu cubuk surusu suru dan den tan ten gibi gorunumlu gorunumunde modunda mod modu
seklinde arka plan plani planda zemin uzerinde sonra bitiyor basliyor baslar biter ortaya cikan cikiyor
kadar uzerine dogru beraber birlikte etrafinda ortasinda ortada icin yanyana yan yana ustune altina
""".split())

_TRIGGER_NOUN = re.compile(
    r"\b(?:video\w*|animasyon\w*|gif\w*|klip\w*|kisa film\w*|hareketli (?:gorsel|resim|goruntu|grafik)\w*|"
    r"animation\w*|animated|clip|movie|mp4|nexus video|hareketli)\b")
_TRIGGER_VERB = re.compile(
    r"\b(?:yap|yapar|yapin|yapiniz|yapsana|yapabilir\w*|yapar misin|yaparmisin|yapmani|yapalim|yapsin|"
    r"olustur\w*|uret\w*|ciz|cizer|cizin|cizsene|cizebilir\w*|hazirla\w*|cek|ceker|cekin|cekebilir\w*|"
    r"cekermisin|istiyorum|isterim|ister misin|lazim|goster|gosterir misin|canlandir\w*|make|create|"
    r"generate|render|draw|animate)\b")
_BLOCK = re.compile(
    r"\b(?:nasil|nedir|ne demek|nelerdir|anlami\w*|ne ise yarar|neden|niye|kimdir|hangi\w*|oner\w*|"
    r"tavsiye\w*|indir\w*|izle\w*|izlenir|seyret\w*|duzenle\w*|editor\w*|program\w*|uygulama\w*|"
    r"yukle(?!niyor|me cubu|me bar)\w*|paylas\w*|donustur\w*|cevir\w*|sikistir\w*|kirp\w*|oynat\w*|player|codec|karti|"
    r"kartı|ogren\w*|ogret\w*|ders\w*|kac|fiyat\w*|kod\w*|script\w*|fonksiyon\w*|python|javascript|"
    r"typescript|html|css|java|kotlin|swift|rust|golang|php|ruby|csharp|c\+\+|c#|react|sql|"
    r"site\w*|sayfa\w*|web\w*|tarayici\w*|browser|ffmpeg|opencv|pillow|moviepy|premiere|after effects|"
    r"capcut|davinci|blender|unity|unreal|godot|altyazi\w*|subtitle\w*|kaydet\w*|kayit\w*|link\w*)\b")
_CAP_Q = re.compile(r"\b(?:nexus video|nexus-video)\b.*\b(?:nedir|ne yapabil\w*|neler\w*|yetenek\w*|"
                    r"ozellik\w*|ne ise yarar|yardim)\b|\b(?:video\w*|animasyon\w*) (?:yeteneklerin\w*|"
                    r"neler yapabil\w*)\b")

_QUOTE_RX = re.compile(r"[\"“”«»]([^\"“”«»]{1,90})[\"“”«»]|(?:(?<=^)|(?<=[\s(\[:,]))['‘’]([^'‘’\n]{1,90}?)['‘’]"
                       r"(?=$|[\s,.!?;:)\]]|[a-zA-ZçğıöşüÇĞİÖŞÜ]{1,5}\b)")


@lru_cache(maxsize=1)
def _compiled():
    """Sözlüğü ilk kullanımda derler (öncelik ve kalıp uzunluğuna göre sıralı)."""
    rows = []
    for cat, key, label, prio, pats in _VOCAB:
        for p in pats:
            rows.append((prio, len(p), cat, key, label, re.compile(_pat(p))))
    for key, label, pats in _SHAPES3D:
        for p in pats:
            rows.append((46, len(p), "shape3d", key, label, re.compile(_pat(p))))
    rows.sort(key=lambda r: (-r[0], -r[1]))
    colors = sorted(_COLORS.items(), key=lambda kv: -len(kv[0]))
    color_rx = [(k, v, re.compile(r"\b" + re.escape(k) + r"(?:a|e|ya|ye)?(?: renkli| renginde| rengi)?\b"))
                for k, v in colors]
    return rows, color_rx


# ---------------------------------------------------------------- yardımcılar
def extract_quotes(text: str) -> Tuple[str, List[str]]:
    """Tırnak içindeki metinleri çıkarır, yerlerine 'qqN' koyar."""
    found: List[str] = []

    def rep(m) -> str:
        s = (m.group(1) or m.group(2) or "").strip()
        if not s:
            return " "
        found.append(s)
        return " qq%d " % (len(found) - 1)

    out = _QUOTE_RX.sub(rep, text or "")
    return out, found


def split_clauses(text: str) -> List[str]:
    """'sonra', 'ardından', 'daha sonra', 'en sonunda' ve cümle sonu noktalamasıyla böler."""
    low = tr_lower(text)
    marks = []
    for m in re.finditer(r"(?<![0-9])[.!?;]+(?![0-9])|\b(?:daha sonra|en sonunda|ondan sonra|ve sonra|"
                         r"sonrasında|sonra da|sonra|ardından|sonunda|and then|then|after that|finally)\b",
                         low):
        marks.append((m.start(), m.end()))
    parts = []
    pos = 0
    for a, b in marks:
        parts.append(text[pos:a])
        pos = b
    parts.append(text[pos:])
    return [p.strip(" ,\t\n") for p in parts if p.strip(" ,\t\n")]


def _num_token(tok: str) -> Optional[int]:
    if tok.isdigit():
        return int(tok)
    return _NUMBERS.get(tok)


def _clamp(v: float, a: float, b: float) -> float:
    return a if v < a else (b if v > b else v)


# ---------------------------------------------------------------- genel ayarlar (boyut, süre, fps, stil)
def _parse_globals(full: str, folded: str, spec: VideoSpec, notes: List[str]) -> None:
    w, h = DEFAULT_SIZE
    size_set = False
    m = re.search(r"\b(\d{2,4})\s*[x×*]\s*(\d{2,4})\b", tr_lower(full))
    if m:
        w, h = int(m.group(1)), int(m.group(2))
        size_set = True
        spec.understood.append("boyut %dx%d" % (w, h))
    elif re.search(r"\b(?:full ?hd|1080p|4k|2k|1440p|uhd)\b", folded):
        w, h = 1920, 1080
        size_set = True
    elif re.search(r"\b(?:dikey|reels|shorts|tiktok|portre|vertical|instagram (?:story|hikaye\w*))\b|9:16",
                   folded + " " + full):
        w, h = 180, 320
        spec.understood.append("dikey format")
    elif re.search(r"\bkare (?:video|format|boyut|ekran|gif|animasyon)\w*|\b(?:square)\b|1:1|\binstagram\b",
                   folded + " " + full):
        w, h = 240, 240
        spec.understood.append("kare format")
    elif re.search(r"\b(?:hd|720p|yuksek cozunurluk\w*|(?:buyuk|genis) (?:boy\w*|video\w*|gif\w*|animasyon\w*|"
                   r"ekran\w*|format\w*|klip\w*))\b", folded):
        w, h = 480, 270
        spec.understood.append("HD boyut")
    if w > MAX_W or h > MAX_H:
        k = min(MAX_W / float(w), MAX_H / float(h))
        nw, nh = int(w * k), int(h * k)
        notes.append("Boyut %dx%d sınırı aştığı için %dx%d'e küçültüldü." % (w, h, nw - nw % 2, nh - nh % 2))
        w, h = nw, nh
    w = int(_clamp(w, 32, MAX_W))
    h = int(_clamp(h, 32, MAX_H))
    spec.width, spec.height = w - w % 2, h - h % 2
    _ = size_set

    fps = DEFAULT_FPS
    m = re.search(r"\b(\d{1,3})\s*(?:fps|kare ?/ ?sn|kare/saniye)\b|\bsaniyede (\d{1,3}) kare\b", folded)
    if m:
        fps = int(m.group(1) or m.group(2))
        if fps > MAX_FPS:
            notes.append("FPS %d yerine en çok %d kullanıldı." % (fps, MAX_FPS))
        fps = int(_clamp(fps, 4, MAX_FPS))
        spec.understood.append("%d fps" % fps)
    spec.fps = fps

    sp = 1.0
    if re.search(r"\b(?:yavas|agir) ?cekim\w*|\bslow ?motion\b|\bslowmo\b", folded):
        sp = 0.4
    spec.speed = sp
    spec.want_mp4 = bool(re.search(r"\bmp4\b|\bmp 4\b", folded))
    spec.want_gif = bool(re.search(r"\bgif\w*", folded))


def _durations(folded: str) -> List[Tuple[float, bool, int, int]]:
    """(saniye, 'lik' biçimi mi, başlangıç, bitiş) listesi."""
    out = []
    num = r"(\d+(?:[.,]\d+)?|bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|onbes|yirmi|otuz|yarim)"
    for m in re.finditer(num + r"\s*(saniye\w*|sn\w*|sec\w*|seconds?|dakika\w*|dk\w*|minute\w*)\b", folded):
        raw, unit = m.group(1), m.group(2)
        if raw == "yarim":
            v = 0.5
        elif raw[0].isdigit():
            v = float(raw.replace(",", "."))
        else:
            v = float(_NUMBERS.get(raw, 1))
        if unit.startswith(("dakika", "dk", "minute")):
            v *= 60.0
        lik = bool(re.search(r"l[iu]k\w*$", unit))
        out.append((v, lik, m.start(), m.end()))
    m = re.search(r"\byarim dakika\w*", folded)
    if m:
        out.append((30.0, True, m.start(), m.end()))
    return out


# ---------------------------------------------------------------- tek cümle ayrıştırma
def _parse_clause(clause: str, quotes: List[str], shot: ShotSpec, consumed_words: List[str]) -> None:
    rows, color_rx = _compiled()
    f = fold(clause)
    f = re.sub(r"\bqq (\d+)\b", r"qq\1", f)
    n = len(f)
    used = bytearray(n)
    hits: List[Tuple[int, int, str, str, str]] = []

    def free(a: int, b: int) -> bool:
        return not any(used[a:b])

    def take(a: int, b: int) -> None:
        used[a:b] = b"\x01" * (b - a)

    # süre / sayı ifadelerini önce tüket (ör. "1 saat" saat aktörü değildir)
    for m in re.finditer(r"\b\d+(?:[.,]\d+)?\s*(?:saniye\w*|sn\w*|sec\w*|seconds?|dakika\w*|dk\w*|fps|saat\w*|"
                         r"x\s*\d+)\b|\b\d{2,4}\s*[x×*]\s*\d{2,4}\b", f):
        take(m.start(), m.end())
    for m in re.finditer(r"\b(?:kare|dikey|yatay) (?:video|format|boyut|ekran)\w*|\byarim dakika\w*|"
                         r"\bhareketli (?:grafik|gorsel|resim|goruntu)\w*", f):
        take(m.start(), m.end())

    for prio, _ln, cat, key, label, rx in rows:
        for m in rx.finditer(f):
            a, b = m.start(), m.end()
            if b <= a or not free(a, b):
                continue
            take(a, b)
            hits.append((a, b, cat, key, label))

    # renkler (tam sözcük)
    colors: List[Tuple[int, int, str, Color]] = []
    for k, (label, col), rx in color_rx:
        for m in rx.finditer(f):
            if free(m.start(), m.end()):
                take(m.start(), m.end())
                colors.append((m.start(), m.end(), label, col))

    hits.sort()
    tokens = [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"\S+", f)]

    def tok_index(pos: int) -> int:
        for i, (a, b, _t) in enumerate(tokens):
            if a <= pos < b or pos < a:
                return i
        return len(tokens)

    # 3B mi?
    has3d = any(h[2] == "word3d" for h in hits)
    shapes3d = [h for h in hits if h[2] == "shape3d"]
    actor_hits = [h for h in hits if h[2] == "actor"]

    # modlar / kamera / efekt / ortam
    for a, b, cat, key, label in hits:
        if cat == "mod":
            if key not in shot.motions:
                shot.motions.append(key)
                shot.understood.append(label)
        elif cat == "camera":
            if key not in shot.camera:
                shot.camera.append(key)
                shot.understood.append(label)
        elif cat == "sky":
            if shot.sky is None or (shot.sky == "day" and key != "day"):
                shot.sky = key
            if label not in shot.understood:
                shot.understood.append(label)
        elif cat == "skyweak":
            if shot.sky is None:
                shot.sky = "day"
            if "gökyüzü" not in shot.understood:
                shot.understood.append("gökyüzü")
        elif cat == "terrain":
            if shot.terrain is None:
                shot.terrain = key
            if label not in shot.understood:
                shot.understood.append(label)
        elif cat == "effect":
            if key not in shot.effects:
                shot.effects.append(key)
                shot.understood.append(label)

    # grafikler
    qids = [int(x) for x in re.findall(r"\bqq(\d+)\b", f) if int(x) < len(quotes)]
    gkeys = [h for h in hits if h[2] == "graphic"]
    title_mode = ""
    for mode, rx in (("typewriter", r"\b(?:daktilo\w*|typewriter|harf harf|tek tek yazil\w*|yaziliyor\w*)\b"),
                     ("neon", r"\bneon\b"), ("marquee", r"\bkayan yazi\w*|\bmarquee\b|\bakan yazi\w*"),
                     ("wave", r"\bdalgalan\w*|\bdalgali\b"), ("bounce", r"\bzipla\w*|\bzipl\w*"),
                     ("blink", r"\byanip son\w*"), ("grow", r"\bbuyuyen\b|\bbuyuyerek\b"),
                     ("glitch", r"\bglitch\w*|\bbozulan\b")):
        if re.search(rx, f):
            title_mode = mode
            break
    credits = any(h[3] == "credits" for h in gkeys)
    for a, b, cat, key, label in gkeys:
        if key == "credits":
            continue
        g = GraphicSpec(kind=key)
        if key == "countdown":
            m = re.search(r"\b(\d{1,2}|uc|bes|on|yedi|dokuz|dort|alti|sekiz|iki)\s*(?:ten|tan|den|dan)?\s+"
                          r"(?:geri|asagi)", f) or re.search(r"geri ?sayim\w*\s+(\d{1,2})\b", f)
            num = 3
            if m:
                tok = m.group(1)
                num = int(tok) if tok.isdigit() else _NUMBERS.get(tok, 3)
            g.number = int(_clamp(num, 1, 10))
        if qids and key in ("logo", "bars", "loading"):
            g.text = quotes[qids[0]]
        shot.graphics.append(g)
        shot.understood.append(label)
    if qids and not any(g.kind in ("logo",) for g in shot.graphics):
        texts = [quotes[i] for i in qids]
        used_for_other = any(g.text for g in shot.graphics)
        if not used_for_other or len(texts) > 1:
            g = GraphicSpec(kind="title", text=" / ".join(texts) if credits else texts[-1],
                            mode="credits" if credits else title_mode)
            shot.graphics.append(g)
            shot.understood.append("yazı: “%s”" % (g.text if len(g.text) < 40 else g.text[:37] + "…"))
    elif credits and not qids:
        shot.graphics.append(GraphicSpec(kind="title", text="", mode="credits"))
        shot.understood.append("jenerik")
    # aktörler: sayı, renk, boyut ekle
    def near_tokens(i: int, back: int = 3):
        return [tokens[j][2] for j in range(max(0, i - back), i)]

    color_used = set()
    for a, b, cat, key, label in actor_hits:
        ti = tok_index(a)
        txt = f[a:b]
        act = ActorSpec(kind=key, label=label)
        if key.startswith("shape_"):
            act.variant = key[6:]
            act.kind = "shape"
        if key in ("boat", "ship"):
            act.variant = key
            act.kind = "boat"
        if key in ("pine", "tree"):
            act.variant = "pine" if key == "pine" else ""
            act.kind = "tree"
        if key in ("earth", "planet"):
            act.variant = "earth" if key == "earth" else ("saturn" if "saturn" in txt else
                                                          ("mars" if "mars" in txt else ""))
            act.kind = "planet"
        if key == "fish" and ("balina" in txt or "whale" in txt):
            act.variant = "whale"
        if key == "fish" and "yunus" in txt:
            act.variant = "dolphin"
        if key == "car" and ("otobus" in txt or "kamyon" in txt):
            act.variant = "bus"
        plural = bool(re.search(r"l[ae]r", txt[3:])) or (txt.endswith("s") and txt[:-1] in _EN_SING)
        if re.search(r"\bsuru\w*|\bfilo\w*|\bsurusu\b", f[b:b + 12]) or re.search(r"suru", txt):
            act.count = max(act.count, 10 if key in ("fish", "bird") else 5)
            act.variant = act.variant or "flock"
        cnt = None
        for t in reversed(near_tokens(ti, 3)):
            v = _num_token(t)
            if v is not None:
                cnt = v
                break
        if cnt is not None and cnt > 1:
            act.count = cnt
        elif plural and act.count == 1:
            act.count = PLURAL_COUNT.get(act.kind if act.kind != "shape" else key, 3)
        lim = MAX_COUNT.get(act.kind, 8)
        if act.count > lim:
            act.count = lim
        for t in near_tokens(ti, 3):
            if t in _SIZE_WORDS:
                act.size *= _SIZE_WORDS[t]
        # renk: önceki 3 sözcük, yoksa sonraki 2 sözcük
        best = None
        for (ca, cb, cl, col) in colors:
            ci = tok_index(ca)
            if ti - 3 <= ci < ti and (ca, cb) not in color_used:
                best = (ca, cb, cl, col)
        if best is None:
            for (ca, cb, cl, col) in colors:
                ci = tok_index(ca)
                if ti < ci <= ti + 2 and (ca, cb) not in color_used:
                    best = (ca, cb, cl, col)
                    break
        if best is not None:
            color_used.add((best[0], best[1]))
            act.color_name = best[2]
            act.color = None if best[2] in ("renkli", "rengarenk") else best[3]
            if act.color is None:
                act.variant = act.variant or "colorful"
        shot.actors.append(act)
        lab = label
        if act.count > 1:
            lab = "%d %s" % (act.count, label)
        if act.color_name:
            lab = "%s %s" % (act.color_name, lab)
        shot.understood.append(lab)

    # 3B: '3d' sözcüğü ya da yalnız 3B bilinen şekil
    if shapes3d or (has3d and (actor_hits or True)):
        if shapes3d or actor_hits or has3d:
            sub = re.sub(r"\bqq\d+\b", " ", clause)
            shot.model3d = sub.strip() or clause
            labs = [h[4] for h in shapes3d] or [h[4] for h in actor_hits] or ["3B sahne"]
            shot.model3d_label = ", ".join(dict.fromkeys(labs))
            col = None
            for (ca, cb, cl, c) in colors:
                if (ca, cb) not in color_used and cl not in ("renkli", "rengarenk"):
                    col = c
                    shot.understood.append(cl)
                    color_used.add((ca, cb))
                    break
            shot.model3d_color = col
            shot.explicit3d = has3d
            if shapes3d:
                shot.understood.append("3B: " + shot.model3d_label)
            elif has3d:
                shot.understood.append("3B")
            if has3d and actor_hits:
                # 3B istenen aktörler 3B modelde çizilir
                shot.actors = []
                shot.understood = [u for u in shot.understood
                                   if not any(u.endswith(h[4]) for h in actor_hits)]
                shot.understood.append("3B: " + shot.model3d_label)

    # kalan renkler (ortama/arka plana uygulanmaz ama anlaşıldı)
    for (ca, cb, cl, col) in colors:
        if (ca, cb) not in color_used and cl not in shot.understood:
            if shot.graphics and shot.graphics[-1].color is None:
                shot.graphics[-1].color = col
                shot.understood.append(cl + " yazı")
            else:
                shot.understood.append(cl)

    # tüketilmeyen sözcükler (bilinmeyenler için)
    for i, (a, b, t) in enumerate(tokens):
        if not any(used[a:b]):
            consumed_words.append("?" + t)


# ---------------------------------------------------------------- ana giriş
def seed_of(text: str) -> int:
    return zlib.crc32(fold(text or "").encode("utf-8")) & 0x7FFFFFFF


def parse(text: str) -> VideoSpec:
    """Türkçe istemi VideoSpec'e çevirir. Hiçbir girdi için hata fırlatmaz."""
    text = (text or "")[:600]
    spec = VideoSpec(shots=[], prompt=text)
    notes: List[str] = []
    try:
        _parse_into(text, spec, notes)
    except Exception as e:  # güvenlik ağı: ayrıştırma asla çökmesin
        spec.shots = [ShotSpec(text=text)]
        notes.append("İstem tam ayrıştırılamadı (%s); başlık kartı üretilecek." % type(e).__name__)
    spec.notes = notes + spec.notes
    return spec


_UNQUOTED_RX = re.compile(r"((?:[A-ZÇĞİÖŞÜ0-9][\wçğıöşüÇĞİÖŞÜ!?.,]*\s+){1,5})(?=(?:yazısı|yazılı|yazan|yazsın|"
                          r"yazı|yazıyla|logosu|logolu)\b)")


def _unquoted_titles(body: str, quotes: List[str]) -> str:
    """Tırnaksız 'Merhaba Dünya yazısı' -> büyük harfle başlayan sözcükleri metin sayar."""
    def rep(m) -> str:
        txt = m.group(1).strip()
        first = txt.split()[0]
        if first.lower() in ("bir", "ve", "ile") or len(txt) < 2:
            return m.group(0)
        quotes.append(txt)
        return " qq%d " % (len(quotes) - 1)
    return _UNQUOTED_RX.sub(rep, body)


def _parse_into(text: str, spec: VideoSpec, notes: List[str]) -> None:
    body, quotes = extract_quotes(text)
    if not quotes:
        body = _unquoted_titles(body, quotes)
    folded_all = fold(body)
    _parse_globals(text, folded_all, spec, notes)
    spec.seed = seed_of(text)
    rows, _c = _compiled()
    # global stil
    for prio, _ln, cat, key, label, rx in rows:
        if cat == "style" and rx.search(folded_all):
            spec.style = key
            spec.understood.append(label)
            break
    if not spec.style and re.search(r"\bneon\b", folded_all) and not re.search(
            r"\bneon (?:izgara|grid|sehir)\w*", folded_all) and not quotes:
        spec.style = "neon"
        spec.understood.append("neon")
    if spec.speed < 1.0:
        spec.understood.append("yavaş çekim")

    clauses = split_clauses(body) or [body]
    unknown: List[str] = []
    shots: List[ShotSpec] = []
    durs_all = _durations(folded_all)
    for cl in clauses[:8]:
        shot = ShotSpec(text=cl)
        words: List[str] = []
        _parse_clause(cl, quotes, shot, words)
        fcl = fold(cl)
        d = _durations(fcl)
        if d and len(clauses) > 1 and not d[0][1]:
            shot.seconds = d[0][0]
        for wd in words:
            if wd.startswith("?"):
                t = wd[1:]
                if len(t) >= 3 and not t.isdigit() and t not in _FILLER and not re.match(r"qq\d+$", t) \
                        and t not in _NUMBERS and t not in _SIZE_WORDS and t not in unknown:
                    unknown.append(t)
        if shot.has_content() or shot.camera or shot.motions:
            shots.append(shot)
    if not shots:
        shots = [ShotSpec(text=body.strip())]
    # yalnız kip/kamera içeren cümle: önceki çekimin içeriğini devralır
    for i in range(1, len(shots)):
        s, p = shots[i], shots[i - 1]
        if not s.has_content():
            s.sky, s.terrain = p.sky, p.terrain
            s.effects = list(p.effects)
            s.actors = [ActorSpec(**vars(a)) for a in p.actors]
            s.graphics = list(p.graphics)
            s.model3d, s.model3d_label, s.model3d_color = p.model3d, p.model3d_label, p.model3d_color
            s.explicit3d = p.explicit3d
            if not s.motions:
                s.motions = list(p.motions)
        elif not s.actors and not s.model3d and not s.graphics and (s.sky or s.effects) and \
                (p.actors or p.model3d) and not s.terrain:
            # "denizde bir tekne, sonra gün batımı" -> tekne kalır
            s.actors = [ActorSpec(**vars(a)) for a in p.actors]
            s.model3d, s.model3d_label, s.model3d_color = p.model3d, p.model3d_label, p.model3d_color
            s.explicit3d = p.explicit3d
            if not s.motions:
                s.motions = list(p.motions)
            if s.sky not in ("space", "underwater", "synthwave", "studio"):
                s.terrain = s.terrain or p.terrain
        if s.terrain is None and s.sky in (None, "day", "sunrise", "sunset", "night") and p.terrain \
                and not s.actors and not s.model3d:
            s.terrain = p.terrain
        if s.sky is None and p.sky and s.terrain == p.terrain and p.sky not in ("studio",):
            s.sky = p.sky
    spec.shots = shots

    # süre
    total_lik = [d for d in durs_all if d[1]]
    if total_lik:
        secs = total_lik[0][0]
    elif durs_all and len(shots) == 1:
        secs = durs_all[0][0]
    elif all(s.seconds > 0 for s in shots):
        secs = sum(s.seconds for s in shots)
    else:
        secs = DEFAULT_SECONDS if len(shots) == 1 else min(MAX_SECONDS, 3.0 * len(shots))
        if any(g.kind == "countdown" for s in shots for g in s.graphics):
            n = max(g.number for s in shots for g in s.graphics if g.kind == "countdown")
            secs = max(secs, min(MAX_SECONDS, n + 1.0))
    if durs_all:
        spec.understood.append("%g sn" % secs)
    if secs > MAX_SECONDS:
        notes.append("Süre %g sn yerine en çok %g sn yapıldı." % (secs, MAX_SECONDS))
        secs = MAX_SECONDS
    if secs < 0.5:
        notes.append("Süre en az 0,5 sn olabilir.")
        secs = 0.5
    if secs * spec.fps > MAX_FRAMES:
        fps = int(MAX_FRAMES / secs)
        notes.append("Kare sınırı (%d) için fps %d'e düşürüldü." % (MAX_FRAMES, fps))
        spec.fps = max(4, fps)
    spec.seconds = round(secs, 3)
    # çekim süreleri
    stated = [s.seconds for s in shots if s.seconds > 0]
    if stated and len(stated) < len(shots):
        rest = max(0.5 * (len(shots) - len(stated)), secs - sum(stated))
        share = rest / (len(shots) - len(stated))
        for s in shots:
            if s.seconds <= 0:
                s.seconds = share
    elif not stated:
        for s in shots:
            s.seconds = secs / len(shots)
    tot = sum(s.seconds for s in shots) or 1.0
    for s in shots:
        s.seconds = s.seconds * secs / tot

    for s in shots:
        for u in s.understood:
            if u not in spec.understood:
                spec.understood.append(u)
    spec.unknown = unknown[:12]
    spec.title = make_title(text, quotes, shots)


def make_title(text: str, quotes: List[str], shots: List[ShotSpec]) -> str:
    """Yanıt başlığı ve dosya adı için kısa başlık."""
    for s in shots:
        for g in s.graphics:
            if g.text:
                return g.text[:60]
    t = re.sub(r"[\"“”«»]", "", text or "").strip()
    t = re.sub(r"(?i)\bnexus[- ]video\b[:,]?", "", t)
    kill = (r"\s*\b(?:bana|lütfen|bir|bi)\b\s*$|\s+(?:video(?:su|yu|sunu)?|animasyon(?:u|unu)?|gif(?:'?i)?|klip|"
            r"klibi|kısa film|hareketli görsel)?\s*(?:yap(?:ar mısın|sana|ın|abilir misin)?|oluştur(?:ur musun)?|"
            r"üret|çiz|hazırla|çek|istiyorum|göster)?\s*[.!?]*\s*$")
    for _ in range(3):
        t2 = re.sub(r"(?i)" + kill, "", t).strip()
        t2 = re.sub(r"(?i)\s+(?:video(?:su)?|animasyon(?:u)?|gif(?:'?i)?|klip)\s*$", "", t2).strip()
        if t2 == t:
            break
        t = t2
    t = re.sub(r"^(?:bana|lütfen)\s+", "", t, flags=re.I).strip(" ,.-")
    if not t:
        return "nexus-video"
    t = t[0].upper() + t[1:] if not t[0].isupper() else t
    if t[0] == "i":
        t = "İ" + t[1:]
    return t[:60].rstrip()


def wants_video(text: str) -> bool:
    """Açık video/animasyon/GIF oluşturma isteği mi? (muhafazakâr)"""
    if not text or not text.strip() or text.strip().startswith("/"):
        return False
    body, quotes = extract_quotes(text)
    f = fold(body)
    if "nexus video" in f and not _BLOCK.search(f):
        return True
    if not _TRIGGER_NOUN.search(f):
        return False
    if _BLOCK.search(f):
        return False
    if _TRIGGER_VERB.search(f):
        return True
    # "<şey> videosu / animasyonu / gif'i" kalıbı: içerik anlaşılmalı
    if re.search(r"\b(?:videosu|animasyonu|gif ?i|gifi|klibi|animasyon|video|gif|klip|animation|"
                 r"hareketli)\b", f):
        spec = parse(text)
        return any(s.has_content() for s in spec.shots) or bool(quotes)
    return False


def capability_question(text: str) -> bool:
    return bool(_CAP_Q.search(fold(text or "")))
