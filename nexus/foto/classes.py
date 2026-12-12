"""nexus/foto/classes.py — nexus-foto'nun bildiği konular (CIFAR-10 + CIFAR-100 sınıfları).

Her satır: (CIFAR adı, Türkçe ad, ek eşanlamlılar). Türkçe ad eğitim verisindeki etikettir
(küçük harf, en çok CAP karakter); istem bu adlarla ve eşanlamlılarla eşlenir.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

CAP = 24          # etiket alanı (karakter, sağdan boşlukla doldurulur)
SIDE = 32         # fotoğraf kenarı (piksel)
PAL_BASE = 0xE000  # palet renkleri Unicode özel kullanım alanında karakter olarak yazılır

CIFAR10: List[Tuple[str, str, Tuple[str, ...]]] = [
    ("airplane", "uçak", ("tayyare", "yolcu uçağı", "airplane", "plane")),
    ("automobile", "araba", ("otomobil", "oto", "araç", "car")),
    ("bird", "kuş", ("serçe", "bird")),
    ("cat", "kedi", ("pisi", "kedicik", "cat")),
    ("deer", "geyik", ("karaca", "deer")),
    ("dog", "köpek", ("kuçu", "köpekçik", "dog")),
    ("frog", "kurbağa", ("frog",)),
    ("horse", "at", ("tay", "horse")),
    ("ship", "gemi", ("vapur", "tekne", "ship", "boat")),
    ("truck", "kamyon", ("tır", "truck")),
]

CIFAR100: List[Tuple[str, str, Tuple[str, ...]]] = [
    ("apple", "elma", ("apple",)),
    ("aquarium_fish", "akvaryum balığı", ("japon balığı",)),
    ("baby", "bebek", ("baby",)),
    ("bear", "ayı", ("bear",)),
    ("beaver", "kunduz", ()),
    ("bed", "yatak", ("bed",)),
    ("bee", "arı", ("bal arısı", "bee")),
    ("beetle", "böcek", ("uğur böceği", "beetle")),
    ("bicycle", "bisiklet", ("bicycle", "bike")),
    ("bottle", "şişe", ("bottle",)),
    ("bowl", "kase", ("çanak", "bowl")),
    ("boy", "erkek çocuk", ("oğlan", "boy")),
    ("bridge", "köprü", ("bridge",)),
    ("bus", "otobüs", ("bus",)),
    ("butterfly", "kelebek", ("butterfly",)),
    ("camel", "deve", ("camel",)),
    ("can", "teneke kutu", ("konserve",)),
    ("castle", "kale", ("şato", "castle")),
    ("caterpillar", "tırtıl", ()),
    ("cattle", "inek", ("sığır", "dana", "cow")),
    ("chair", "sandalye", ("chair",)),
    ("chimpanzee", "şempanze", ("maymun", "monkey")),
    ("clock", "saat", ("duvar saati", "clock")),
    ("cloud", "bulut", ("bulutlar", "cloud")),
    ("cockroach", "hamamböceği", ()),
    ("couch", "kanepe", ("koltuk", "sofa")),
    ("crab", "yengeç", ("crab",)),
    ("crocodile", "timsah", ("crocodile",)),
    ("cup", "fincan", ("bardak", "kupa", "cup")),
    ("dinosaur", "dinozor", ("dinosaur",)),
    ("dolphin", "yunus", ("dolphin",)),
    ("elephant", "fil", ("elephant",)),
    ("flatfish", "dil balığı", ("kalkan balığı",)),
    ("forest", "orman", ("forest",)),
    ("fox", "tilki", ("fox",)),
    ("girl", "kız çocuk", ("kız", "girl")),
    ("hamster", "hamster", ()),
    ("house", "ev", ("bina", "house")),
    ("kangaroo", "kanguru", ()),
    ("keyboard", "klavye", ("keyboard",)),
    ("lamp", "lamba", ("abajur", "lamp")),
    ("lawn_mower", "çim biçme makinesi", ("çim makinesi",)),
    ("leopard", "leopar", ("pars",)),
    ("lion", "aslan", ("lion",)),
    ("lizard", "kertenkele", ()),
    ("lobster", "ıstakoz", ()),
    ("man", "adam", ("erkek", "man")),
    ("maple_tree", "akçaağaç", ()),
    ("motorcycle", "motosiklet", ("motor", "motorcycle")),
    ("mountain", "dağ", ("dağlar", "mountain")),
    ("mouse", "fare", ("sıçan", "mouse")),
    ("mushroom", "mantar", ("mushroom",)),
    ("oak_tree", "meşe ağacı", ("ağaç", "tree")),
    ("orange", "portakal", ("orange",)),
    ("orchid", "orkide", ()),
    ("otter", "su samuru", ()),
    ("palm_tree", "palmiye", ("hurma ağacı",)),
    ("pear", "armut", ()),
    ("pickup_truck", "kamyonet", ("pikap",)),
    ("pine_tree", "çam ağacı", ("çam",)),
    ("plain", "ova", ("çayır", "kır", "tarla")),
    ("plate", "tabak", ()),
    ("poppy", "gelincik", ("gelincik çiçeği",)),
    ("porcupine", "oklu kirpi", ("kirpi",)),
    ("possum", "opossum", ()),
    ("rabbit", "tavşan", ("rabbit",)),
    ("raccoon", "rakun", ()),
    ("ray", "vatoz", ()),
    ("road", "yol", ("cadde", "sokak", "road")),
    ("rocket", "roket", ("füze", "rocket")),
    ("rose", "gül", ("rose",)),
    ("sea", "deniz", ("sahil", "okyanus", "sea")),
    ("seal", "fok", ()),
    ("shark", "köpekbalığı", ("shark",)),
    ("shrew", "sivri fare", ()),
    ("skunk", "kokarca", ()),
    ("skyscraper", "gökdelen", ("skyscraper",)),
    ("snail", "salyangoz", ()),
    ("snake", "yılan", ("snake",)),
    ("spider", "örümcek", ("spider",)),
    ("squirrel", "sincap", ()),
    ("streetcar", "tramvay", ()),
    ("sunflower", "ayçiçeği", ("günebakan",)),
    ("sweet_pepper", "biber", ("dolmalık biber",)),
    ("table", "masa", ("table",)),
    ("tank", "tank", ()),
    ("telephone", "telefon", ("phone",)),
    ("television", "televizyon", ("tv",)),
    ("tiger", "kaplan", ("tiger",)),
    ("tractor", "traktör", ()),
    ("train", "tren", ("train",)),
    ("trout", "alabalık", ("balık", "fish")),
    ("tulip", "lale", ("tulip",)),
    ("turtle", "kaplumbağa", ("turtle",)),
    ("wardrobe", "gardırop", ("dolap",)),
    ("whale", "balina", ("whale",)),
    ("willow_tree", "söğüt", ("söğüt ağacı",)),
    ("wolf", "kurt", ("wolf",)),
    ("woman", "kadın", ("woman",)),
    ("worm", "solucan", ()),
]

ALL = CIFAR10 + CIFAR100


def tr_name(source: str, name: str) -> str:
    """CIFAR adını ("cifar10"/"cifar100", İngilizce ad) Türkçe etikete çevirir."""
    table = CIFAR10 if source == "cifar10" else CIFAR100
    for en, tr, _ in table:
        if en == name:
            return tr
    raise KeyError("bilinmeyen CIFAR sınıfı: %s/%s" % (source, name))


def subjects() -> Dict[str, Tuple[str, ...]]:
    """Türkçe etiket -> (etiket + eşanlamlılar); aynı etiket iki kümede olsa da tek kayıt."""
    out: Dict[str, Tuple[str, ...]] = {}
    for _, tr, al in ALL:
        out[tr] = tuple(dict.fromkeys((tr,) + tuple(al)))
    return out
