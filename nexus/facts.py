"""nexus/facts.py — gömülü olgu tablosu (offline, model gerekmez).

Model yokken ya da model "bilmiyorum" dediğinde nexus'un hazır kaydı burasıdır.
Saf Python sözlüğüdür: ağ erişimi yok, disk maliyeti yok, RAM maliyeti ~200 KB.

Kapsam: 81 il + plaka kodu, 118 element + sembol/atom numarası,
119 ülke başkenti, ~70 genel bilgi kartı.

Ekleme biçimi:  (["anahtar1", "anahtar2"], "cevap")
Anahtarların HEPSİ soruda geçerse kayıt eşleşir; en uzun anahtar toplamı kazanır.
3 karakterden kısa anahtarlar tam kelime olarak aranır (yanlış eşleşmeyi önler).
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple

_TR_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def _fold(s: str) -> str:
    """Türkçe metni arama biçimine indirger: 'İstanbul'ın' -> 'istanbul in'."""
    s = (s or "").replace("İ", "i").replace("I", "ı").lower()
    s = s.translate(_TR_FOLD)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


# ------------------------------------------------------------- ülke başkentleri
_CAPITALS: Dict[str, str] = {
    'turkiye': 'Ankara',
    'almanya': 'Berlin',
    'fransa': 'Paris',
    'italya': 'Roma',
    'ispanya': 'Madrid',
    'portekiz': 'Lizbon',
    'ingiltere': 'Londra',
    'birlesik krallik': 'Londra',
    'hollanda': 'Amsterdam',
    'belcika': 'Bruksel',
    'avusturya': 'Viyana',
    'isvicre': 'Bern',
    'yunanistan': 'Atina',
    'bulgaristan': 'Sofya',
    'romanya': 'Bukres',
    'macaristan': 'Budapeste',
    'polonya': 'Varsova',
    'cikya': 'Prag',
    'slovakya': 'Bratislava',
    'rusya': 'Moskova',
    'ukrayna': 'Kiev',
    'belarus': 'Minsk',
    'sirbistan': 'Belgrad',
    'hirvatistan': 'Zagreb',
    'slovenya': 'Ljubljana',
    'bosna hersek': 'Saraybosna',
    'karadag': 'Podgorica',
    'kuzey makedonya': 'Uskup',
    'arnavutluk': 'Tiran',
    'danimarka': 'Kopenhag',
    'isvec': 'Stokholm',
    'norvec': 'Oslo',
    'finlandiya': 'Helsinki',
    'izlanda': 'Reykjavik',
    'irlanda': 'Dublin',
    'estonya': 'Tallinn',
    'letonya': 'Riga',
    'litvanya': 'Vilnius',
    'amerika birlesik devletleri': 'Washington',
    'kanada': 'Ottawa',
    'meksika Mexico': 'City',
    'brezilya': 'Brasilia',
    'arjantin Buenos': 'Aires',
    'sili': 'Santiago',
    'peru': 'Lima',
    'kolombiya': 'Bogota',
    'venezuela': 'Karakas',
    'kuba': 'Havana',
    'japonya': 'Tokyo',
    'cin': 'Pekin',
    'hindistan Yeni': 'Delhi',
    'guney kore': 'Seul',
    'kuzey kore': 'Pyongyang',
    'endonezya': 'Cakarta',
    'tayland': 'Bangkok',
    'vietnam': 'Hanoi',
    'filipinler': 'Manila',
    'malezya Kuala': 'Lumpur',
    'singapur': 'Singapur',
    'pakistan': 'Islamabad',
    'iran': 'Tahran',
    'irak': 'Bagdat',
    'suriye': 'Sam',
    'suudi arabistan': 'Riyad',
    'israil': 'Kudus',
    'misir': 'Kahire',
    'fas': 'Rabat',
    'cezayir': 'Cezayir',
    'tunus': 'Tunus',
    'libya': 'Trablus',
    'sud': 'Hartum',
    'etiyopya Addis': 'Ababa',
    'kenya': 'Nairobi',
    'guney afrika': 'Pretoria',
    'nijerya': 'Abuja',
    'gana': 'Akra',
    'senegal': 'Dakar',
    'avustralya': 'Kanberra',
    'yeni zelanda': 'Wellington',
    'kazakistan': 'Astana',
    'ozbekistan': 'Taskent',
    'turkmenistan': 'Asgabat',
    'kirgizistan': 'Biskek',
    'tacikistan': 'Dusenbe',
    'azerbaycan': 'Baku',
    'ermenistan': 'Erivan',
    'gurcistan': 'Tiflis',
    'afganistan': 'Kabil',
    'banglades': 'Dakka',
    'nepal': 'Katmandu',
    'sri lanka': 'Kolombo',
    'mongolya': 'Ulanbatur',
    'kambocya Phnom': 'Penh',
    'laos': 'Vientiane',
    'myanmar': 'Naypyidaw',
    'umman': 'Maskat',
    'katar': 'Doha',
    'kuveyt': 'Kuveyt',
    'bahreyn': 'Manama',
    'urdun': 'Amman',
    'lubnan': 'Beyrut',
    'yemen': 'Sana',
    'somali': 'Mogadisu',
    'tanzanya': 'Dodoma',
    'uganda': 'Kampala',
    'zimbabve': 'Harare',
    'zambiya': 'Lusaka',
    'angola': 'Luanda',
    'mozambik': 'Maputo',
    'kamerun': 'Yaunde',
    'fildisi sahili': 'Yamoussoukro',
    'kongo': 'Kinsasa',
    'bolivya La': 'Paz',
    'ekvador': 'Kito',
    'uruguay': 'Montevideo',
    'paraguay': 'Asuncion',
    'kosta rika San': 'Jose',
    'panama': 'Panama',
    'jamaika': 'Kingston',
}

# ------------------------------------------------------------- il plaka kodları
_PLATES: Dict[str, int] = {
    'Adana': 1,
    'Adıyaman': 2,
    'Afyonkarahisar': 3,
    'Ağrı': 4,
    'Amasya': 5,
    'Ankara': 6,
    'Antalya': 7,
    'Artvin': 8,
    'Aydın': 9,
    'Balıkesir': 10,
    'Bilecik': 11,
    'Bingöl': 12,
    'Bitlis': 13,
    'Bolu': 14,
    'Burdur': 15,
    'Bursa': 16,
    'Çanakkale': 17,
    'Çankırı': 18,
    'Çorum': 19,
    'Denizli': 20,
    'Diyarbakır': 21,
    'Edirne': 22,
    'Elazığ': 23,
    'Erzincan': 24,
    'Erzurum': 25,
    'Eskişehir': 26,
    'Gaziantep': 27,
    'Giresun': 28,
    'Gümüşhane': 29,
    'Hakkâri': 30,
    'Hatay': 31,
    'Isparta': 32,
    'Mersin': 33,
    'İstanbul': 34,
    'İzmir': 35,
    'Kars': 36,
    'Kastamonu': 37,
    'Kayseri': 38,
    'Kırklareli': 39,
    'Kırşehir': 40,
    'Kocaeli': 41,
    'Konya': 42,
    'Kütahya': 43,
    'Malatya': 44,
    'Manisa': 45,
    'Kahramanmaraş': 46,
    'Mardin': 47,
    'Muğla': 48,
    'Muş': 49,
    'Nevşehir': 50,
    'Niğde': 51,
    'Ordu': 52,
    'Rize': 53,
    'Sakarya': 54,
    'Samsun': 55,
    'Siirt': 56,
    'Sinop': 57,
    'Sivas': 58,
    'Tekirdağ': 59,
    'Tokat': 60,
    'Trabzon': 61,
    'Tunceli': 62,
    'Şanlıurfa': 63,
    'Uşak': 64,
    'Van': 65,
    'Yozgat': 66,
    'Zonguldak': 67,
    'Aksaray': 68,
    'Bayburt': 69,
    'Karaman': 70,
    'Kırıkkale': 71,
    'Batman': 72,
    'Şırnak': 73,
    'Bartın': 74,
    'Ardahan': 75,
    'Iğdır': 76,
    'Yalova': 77,
    'Karabük': 78,
    'Kilis': 79,
    'Osmaniye': 80,
    'Düzce': 81,
}

# ------------------------------------------------------------- elementler
_ELEMENTS: Dict[str, Tuple[str, int]] = {
    'Hidrojen': ('H', 1),
    'Helyum': ('He', 2),
    'Lityum': ('Li', 3),
    'Berilyum': ('Be', 4),
    'Bor': ('B', 5),
    'Karbon': ('C', 6),
    'Azot': ('N', 7),
    'Oksijen': ('O', 8),
    'Flor': ('F', 9),
    'Neon': ('Ne', 10),
    'Sodyum': ('Na', 11),
    'Magnezyum': ('Mg', 12),
    'Alüminyum': ('Al', 13),
    'Silisyum': ('Si', 14),
    'Fosfor': ('P', 15),
    'Kükürt': ('S', 16),
    'Klor': ('Cl', 17),
    'Argon': ('Ar', 18),
    'Potasyum': ('K', 19),
    'Kalsiyum': ('Ca', 20),
    'Skandiyum': ('Sc', 21),
    'Titanyum': ('Ti', 22),
    'Vanadyum': ('V', 23),
    'Krom': ('Cr', 24),
    'Mangan': ('Mn', 25),
    'Demir': ('Fe', 26),
    'Kobalt': ('Co', 27),
    'Nikel': ('Ni', 28),
    'Bakır': ('Cu', 29),
    'Çinko': ('Zn', 30),
    'Galyum': ('Ga', 31),
    'Germanyum': ('Ge', 32),
    'Arsenik': ('As', 33),
    'Selenyum': ('Se', 34),
    'Brom': ('Br', 35),
    'Kripton': ('Kr', 36),
    'Rubidyum': ('Rb', 37),
    'Stronsiyum': ('Sr', 38),
    'İtriyum': ('Y', 39),
    'Zirkonyum': ('Zr', 40),
    'Niyobyum': ('Nb', 41),
    'Molibden': ('Mo', 42),
    'Teknesyum': ('Tc', 43),
    'Rutenyum': ('Ru', 44),
    'Rodyum': ('Rh', 45),
    'Paladyum': ('Pd', 46),
    'Gümüş': ('Ag', 47),
    'Kadmiyum': ('Cd', 48),
    'İndiyum': ('In', 49),
    'Kalay': ('Sn', 50),
    'Antimon': ('Sb', 51),
    'Tellür': ('Te', 52),
    'İyot': ('I', 53),
    'Ksenon': ('Xe', 54),
    'Sezyum': ('Cs', 55),
    'Baryum': ('Ba', 56),
    'Lantan': ('La', 57),
    'Seryum': ('Ce', 58),
    'Praseodim': ('Pr', 59),
    'Neodim': ('Nd', 60),
    'Prometyum': ('Pm', 61),
    'Samaryum': ('Sm', 62),
    'Evropyum': ('Eu', 63),
    'Gadolinyum': ('Gd', 64),
    'Terbiyum': ('Tb', 65),
    'Disprozyum': ('Dy', 66),
    'Holmiyum': ('Ho', 67),
    'Erbiyum': ('Er', 68),
    'Tulyum': ('Tm', 69),
    'İterbiyum': ('Yb', 70),
    'Lutesyum': ('Lu', 71),
    'Hafniyum': ('Hf', 72),
    'Tantal': ('Ta', 73),
    'Tungsten': ('W', 74),
    'Renyum': ('Re', 75),
    'Osmiyum': ('Os', 76),
    'İridyum': ('Ir', 77),
    'Platin': ('Pt', 78),
    'Altın': ('Au', 79),
    'Cıva': ('Hg', 80),
    'Talyum': ('Tl', 81),
    'Kurşun': ('Pb', 82),
    'Bizmut': ('Bi', 83),
    'Polonyum': ('Po', 84),
    'Astatin': ('At', 85),
    'Radon': ('Rn', 86),
    'Fransiyum': ('Fr', 87),
    'Radyum': ('Ra', 88),
    'Aktinyum': ('Ac', 89),
    'Toryum': ('Th', 90),
    'Protaktinyum': ('Pa', 91),
    'Uranyum': ('U', 92),
    'Neptünyum': ('Np', 93),
    'Plütonyum': ('Pu', 94),
    'Amerikyum': ('Am', 95),
    'Küriyum': ('Cm', 96),
    'Berkeliyum': ('Bk', 97),
    'Kaliforniyum': ('Cf', 98),
    'Aynştaynyum': ('Es', 99),
    'Fermiyum': ('Fm', 100),
    'Mendelevyum': ('Md', 101),
    'Nobelyum': ('No', 102),
    'Lavrensiyum': ('Lr', 103),
    'Rutherfordyum': ('Rf', 104),
    'Dubniyum': ('Db', 105),
    'Seaborgiyum': ('Sg', 106),
    'Bohriyum': ('Bh', 107),
    'Hasiyum': ('Hs', 108),
    'Meitneryum': ('Mt', 109),
    'Darmştadtiyum': ('Ds', 110),
    'Roentgenyum': ('Rg', 111),
    'Kopernikyum': ('Cn', 112),
    'Nihonyum': ('Nh', 113),
    'Flerovyum': ('Fl', 114),
    'Moskovyum': ('Mc', 115),
    'Livermoryum': ('Lv', 116),
    'Tennessin': ('Ts', 117),
    'Oganesson': ('Og', 118),
}

# ------------------------------------------------------------- genel bilgi
_GENERAL: List[Tuple[List[str], str]] = [
    (['turkiye', 'baskent'], "Türkiye'nin başkenti **Ankara**'dır."),
    (['turkiye', 'para birimi'], "Türkiye'nin para birimi **Türk lirası (TRY, ₺)**'dır."),
    (['turkiye', 'nufus'], "Türkiye'nin nüfusu 2024 sayımına göre yaklaşık **85 milyon**dur."),
    (['turkiye', 'kac il'], "Türkiye'de **81 il** vardır."),
    (['turkiye', 'en yuksek dag'], "Türkiye'nin en yüksek dağı **Ağrı Dağı**'dır (5.137 m)."),
    (['turkiye', 'en uzun nehir'], "Türkiye sınırları içindeki en uzun nehir **Kızılırmak**'tır (1.355 km)."),
    (['turkiye', 'en buyuk gol'], "Türkiye'nin en büyük gölü **Van Gölü**'dür."),
    (['turkiye', 'kurul'], "Türkiye Cumhuriyeti **29 Ekim 1923**'te kurulmuştur."),
    (['istanbul', 'feth'], "İstanbul **1453**'te Fatih Sultan Mehmet tarafından fethedilmiştir."),
    (['tbmm', 'kurul'], "Türkiye Büyük Millet Meclisi **23 Nisan 1920**'de açılmıştır."),
    (['ataturk', 'dogum'], "Mustafa Kemal Atatürk **1881**'de Selanik'te doğmuştur."),
    (['ataturk', 'olum'], "Mustafa Kemal Atatürk **10 Kasım 1938**'de İstanbul'da vefat etmiştir."),
    (['dunya', 'en buyuk okyanus'], "Dünyanın en büyük okyanusu **Büyük Okyanus (Pasifik)**'tir."),
    (['dunya', 'en uzun nehir'], "Dünyanın en uzun nehri **Nil**'dir (yaklaşık 6.650 km)."),
    (['dunya', 'en yuksek dag'], "Dünyanın en yüksek dağı **Everest**'tir (8.849 m)."),
    (['dunya', 'en buyuk col'], "Dünyanın en büyük sıcak çölü **Sahra**'dır."),
    (['dunya', 'kac kita'], 'Dünyada **7 kıta** vardır: Asya, Afrika, Kuzey Amerika, Güney Amerika, Antarktika, Avrupa, Avustralya.'),
    (['dunya', 'kac okyanus'], 'Dünyada **5 okyanus** vardır: Pasifik, Atlantik, Hint, Güney, Arktik.'),
    (['gunes sisteminde', 'kac gezegen'], 'Güneş sisteminde **8 gezegen** vardır: Merkür, Venüs, Dünya, Mars, Jüpiter, Satürn, Uranüs, Neptün.'),
    (['en buyuk gezegen'], "Güneş sisteminin en büyük gezegeni **Jüpiter**'dir."),
    (['en kucuk gezegen'], "Güneş sisteminin en küçük gezegeni **Merkür**'dür."),
    (['dunyaya en yakin gezegen'], "Dünya'ya en yakın gezegen **Venüs**'tür."),
    (['gunes', 'yildiz mi'], 'Evet, Güneş bir **yıldız**dır — orta büyüklükte bir sarı cüce.'),
    (['isik hizi'], "Işığın boşluktaki hızı **299.792.458 m/s** (yaklaşık 300.000 km/s)'dir."),
    (['suyun', 'formul'], "Suyun kimyasal formülü **H₂O**'dur."),
    (['tuzun', 'formul'], "Yemek tuzunun kimyasal formülü **NaCl** (sodyum klorür)'dür."),
    (['karbondioksit', 'formul'], "Karbondioksitin formülü **CO₂**'dir."),
    (['pi sayisi'], "Pi sayısı (π) yaklaşık **3,14159265**'tir."),
    (['altin', 'sembol'], "Altının kimyasal sembolü **Au**'dur (79)."),
    (['gumus', 'sembol'], "Gümüşün kimyasal sembolü **Ag**'dir (47)."),
    (['demir', 'sembol'], "Demirin kimyasal sembolü **Fe**'dir (26)."),
    (['bir yil', 'kac gun'], 'Bir yıl **365 gün**dür (artık yıllarda 366).'),
    (['bir yil', 'kac hafta'], 'Bir yıl **52 hafta**dır.'),
    (['bir gun', 'kac saat'], 'Bir gün **24 saat**tir.'),
    (['bir saat', 'kac dakika'], 'Bir saat **60 dakika**dır.'),
    (['bir dakika', 'kac saniye'], 'Bir dakika **60 saniye**dir.'),
    (['bir hafta', 'kac gun'], 'Bir hafta **7 gün**dür.'),
    (['mevsimler'], 'Dört mevsim vardır: **ilkbahar, yaz, sonbahar, kış**.'),
    (['insan', 'kac kemik'], 'Yetişkin bir insanda **206 kemik** vardır.'),
    (['insan', 'kac dis'], 'Yetişkin bir insanda **32 diş** vardır.'),
    (['insan', 'kalp'], 'İnsan kalbi günde yaklaşık **100.000 kez** atar.'),
    (['insan', 'kac kromozom'], 'İnsanda **46 kromozom** (23 çift) vardır.'),
    (['kan', 'neden kirmizi'], 'Kan, alyuvarlardaki **hemoglobin** demir içerdiği için kırmızı görünür.'),
    (['su', 'kac derece kaynar'], "Su deniz seviyesinde **100 °C**'de kaynar, **0 °C**'de donar."),
    (['internet'], 'İnternet, birbirine bağlı bilgisayar ağlarının oluşturduğu küresel ağdır; TCP/IP protokolüyle çalışır.'),
    (['cpu'], 'CPU (işlemci), program komutlarını yürüten merkezi işlem birimidir.'),
    (['ram'], 'RAM, çalışan programların verilerini tutan geçici (uçucu) bellektir; güç kesilince silinir.'),
    (['ssd'], 'SSD, veriyi flash yongalarda saklayan, hareketli parçası olmayan hızlı bir depolama birimidir.'),
    (['python'], 'Python, okunabilirliği ön planda tutan, yorumlanan, genel amaçlı bir programlama dilidir.'),
    (['git'], 'Git, kod değişikliklerini sürüm sürüm izleyen dağıtık bir sürüm kontrol sistemidir.'),
    (['html'], 'HTML, web sayfalarının yapısını tanımlayan işaretleme dilidir.'),
    (['sql'], 'SQL, ilişkisel veritabanlarında sorgu yazmak için kullanılan dildir.'),
    (['algoritma'], 'Algoritma, bir problemi çözmek için izlenen sonlu, kesin ve sıralı adımlar bütünüdür.'),
    (['yapay zeka'], 'Yapay zeka, makinelerin öğrenme, çıkarım ve karar verme gibi insana özgü işleri yapabilmesini sağlayan alandır.'),
    (['makine ogrenmesi'], 'Makine öğrenmesi, veriden örüntü öğrenip tahmin yapan modeller geliştiren yapay zeka alt alanıdır.'),
    (['dna'], 'DNA, canlıların kalıtsal bilgisini taşıyan çift sarmal yapılı moleküldür.'),
    (['fotosentez'], 'Fotosentez, bitkilerin ışık enerjisiyle su ve karbondioksitten glikoz üretme sürecidir.'),
    (['yercekimi'], "Yerçekimi, kütlesi olan cisimlerin birbirini çekmesidir; Dünya'da ivmesi yaklaşık 9,81 m/s²'dir."),
    (['atom'], 'Atom, maddenin kimyasal özelliklerini taşıyan en küçük yapı taşıdır; çekirdek ve elektronlardan oluşur.'),
    (['elektrik'], 'Elektrik, yüklü parçacıkların (genellikle elektronların) hareketinden doğan enerji biçimidir.'),
    (['osmanli', 'kurul'], "Osmanlı Devleti **1299**'da Osman Bey tarafından kurulmuştur."),
    (['osmanli', 'yikil'], "Osmanlı Devleti **1922**'de saltanatın kaldırılmasıyla fiilen sona ermiştir."),
    (['ikinci dunya savasi', 'basla'], "II. Dünya Savaşı **1939**'da başlamış, **1945**'te sona ermiştir."),
    (['birinci dunya savasi', 'basla'], "I. Dünya Savaşı **1914**'te başlamış, **1918**'de sona ermiştir."),
    (['ay', 'dunyaya uzaklik'], "Ay'ın Dünya'ya ortalama uzaklığı yaklaşık **384.400 km**'dir."),
    (['dunya', 'yuzolcumu'], "Dünya'nın yüzölçümü yaklaşık **510 milyon km²**'dir."),
    (['dunya', 'yuzde kac su'], "Dünya yüzeyinin yaklaşık **%71'i su**, **%29'u karadır**."),
    (['ataturk', 'oldu'], "Mustafa Kemal Atatürk **10 Kasım 1938**'de İstanbul Dolmabahçe Sarayı'nda vefat etmiştir."),
    (['ataturk', 'vefat'], "Mustafa Kemal Atatürk **10 Kasım 1938**'de vefat etmiştir."),
    (['ataturk', 'dogdu'], "Mustafa Kemal Atatürk **1881**'de Selanik'te doğmuştur."),
    (['istanbul', 'feth'], "İstanbul **1453**'te Fatih Sultan Mehmet tarafından fethedilmiştir."),
    (['osmanli', 'kurul'], "Osmanlı Devleti **1299**'da Osman Bey tarafından kurulmuştur."),
    (['osmanli', 'yikil'], "Osmanlı Devleti **1922**'de saltanatın kaldırılmasıyla fiilen sona ermiştir."),
    (['cumhuriyet', 'ilan'], "Türkiye Cumhuriyeti **29 Ekim 1923**'te ilan edilmiştir."),
    (['turkiye', 'baskenti'], "Türkiye'nin başkenti **Ankara**'dır."),
    (['turkiye', 'yuzolcumu'], "Türkiye'nin yüzölçümü **783.562 km²**'dir."),
    (['turkiye', 'komsu'], "Türkiye'nin 8 komşusu vardır: Yunanistan, Bulgaristan, Gürcistan, Ermenistan, Azerbaycan (Nahçıvan), İran, Irak, Suriye."),
    (['turkiye', 'en kalabalik'], "Türkiye'nin en kalabalık ili **İstanbul**'dur."),
    (['turkiye', 'en buyuk il'], "Türkiye'nin yüzölçümü en büyük ili **Konya**'dır."),
    (['turkiye', 'en kucuk il'], "Türkiye'nin yüzölçümü en küçük ili **Yalova**'dır."),
    (['turkiye', 'en uzun'], "Türkiye'nin en uzun nehri **Kızılırmak**'tır (1.355 km)."),
    (['dunya', 'kac ulke'], "Birleşmiş Milletler'e göre dünyada **195 ülke** vardır (193 üye + 2 gözlemci)."),
    (['bir saat', 'kac saniye'], "Bir saat **3.600 saniye**dir."),
    (['bir yil', 'kac saat'], "Bir yıl **8.760 saat**tir."),
    (['insan', 'kac litre kan'], "Yetişkin bir insanda ortalama **5 litre** kan vardır."),
    (['insan', 'vucut isisi'], "İnsan vücut sıcaklığı normalde **36,5–37 °C** civarındadır."),
    (['dunya', 'kac yasinda'], "Dünya yaklaşık **4,54 milyar** yaşındadır."),
    (['gunes', 'kac derece'], "Güneş'in yüzey sıcaklığı yaklaşık **5.500 °C**, çekirdeği **15 milyon °C**'dir."),
    (['ay', 'kac gun'], "Ay, Dünya çevresindeki turunu yaklaşık **27,3 gün**de tamamlar."),
    (['dunya', 'kac gezegen'], "Güneş sisteminde **8 gezegen** vardır."),
    (['en hizli hayvan'], "Karada en hızlı hayvan **çita**dır (yaklaşık 110 km/s); havada **gökdoğan** (390 km/s üzeri)."),
    (['en buyuk hayvan'], "Yaşayan en büyük hayvan **mavi balina**dır (30 m'ye, 150 tona kadar)."),
    (['en buyuk memeli'], "En büyük memeli **mavi balina**dır."),
    (['altin', 'neden degerli'], "Altın; paslanmaması, kolay işlenmesi ve nadir bulunması nedeniyle tarih boyunca değer saklama aracı olmuştur."),
    (['internet', 'nasil calisir'], "İnternet, veriyi küçük paketlere bölüp TCP/IP ile yönlendirir; her paket hedefe ayrı ayrı ve en kısa yoldan gider."),
    (['yapay zeka', 'ogrenir'], "Yapay zeka modelleri, örneklerdeki örüntüleri matematiksel olarak ayarlayarak (ağırlıkları güncelleyerek) öğrenir."),
    (['python', 'kurulum'], "Python'u python.org'dan indirip kurabilirsin; kurulumda 'Add Python to PATH' kutusunu işaretle."),
    (['git', 'commit'], "`git commit -m \"mesaj\"` komutu, hazırlanan (staged) değişiklikleri yerel depoya kaydeder."),
    (['git', 'push'], "`git push origin main` komutu, yerel commit'leri uzak depoya (GitHub) gönderir."),
    (['git', 'clone'], "`git clone <url>` komutu, uzak bir depoyu bilgisayarına indirir."),
    (['json'], "JSON, anahtar-değer çiftleriyle veri taşıyan, insan ve makine tarafından okunabilir hafif bir formattır."),
    (['api'], "API, iki yazılımın birbirine tanımlı kurallarla istek göndermesini sağlayan arayüzdür."),
    (['veritabani'], "Veritabanı, veriyi düzenli biçimde saklayıp hızlı sorgulamaya izin veren sistemdir."),
    (['sqlite'], "SQLite, sunucu gerektirmeyen, tek dosyada çalışan gömülü bir ilişkisel veritabanıdır."),
    (['ram', 'ne kadar'], "Bu sürümde nexus sabit bir RAM üst sınırı koymaz; kullanım aktif modele ve yüklü verilere göre dinamik olarak değişir."),
]


def _entries() -> List[Tuple[List[str], str]]:
    """Tüm kayıtları (anahtar listesi, cevap) biçimine çevirir."""
    out: List[Tuple[List[str], str]] = []

    for ulke, bask in _CAPITALS.items():
        k = _fold(ulke)
        out.append(([k, "baskent"], f"{ulke.title()} ülkesinin başkenti **{bask}**."))
        out.append(([k, "nerede"], f"{ulke.title()} ülkesinin başkenti **{bask}**."))

    for il, kod in _PLATES.items():
        k = _fold(il)
        out.append(([k, "plaka"], f"{il} plaka kodu **{kod:02d}**."))

    for ad, (sym, no) in _ELEMENTS.items():
        k = _fold(ad)
        out.append(([k, "element"], f"{ad} bir elementtir: sembolü **{sym}**, atom numarası **{no}**."))
        out.append(([k, "sembol"], f"{ad} elementinin sembolü **{sym}** (atom numarası {no})."))

    out.extend(_GENERAL)
    return out


_ENTRIES: List[Tuple[List[str], str]] = _entries()


_VOWELS = "aeiıoöuü"


def _variants(key: str) -> List[str]:
    """Türkçe ünlü düşmesini tolere eder: 'nehir' -> 'nehr' (nehri, nehrin)."""
    out = [key]
    if len(key) >= 5:
        for i, ch in enumerate(key):
            if ch in _VOWELS and 0 < i < len(key) - 1:
                if key[i - 1] not in _VOWELS and key[i + 1] not in _VOWELS:
                    out.append(key[:i] + key[i + 1:])
    return out


def _hit(key: str, q: str, padded: str) -> bool:
    """Kısa anahtarlar tam kelime olarak, uzunlar alt dize olarak aranır."""
    if len(key) <= 3:
        return f" {key} " in padded
    return any(v in q for v in _variants(key))


def lookup(question: str) -> Optional[str]:
    """Soruyu olgu tablosunda arar. Eşleşme yoksa None döner."""
    q = _fold(question)
    if not q:
        return None
    padded = f" {q} "
    best: Optional[Tuple[int, str]] = None
    for keys, answer in _ENTRIES:
        if all(_hit(k, q, padded) for k in keys):
            score = sum(len(k) for k in keys)
            if best is None or score > best[0]:
                best = (score, answer)
    return best[1] if best else None


def size() -> int:
    """Kayıt sayısı (tanılama için)."""
    return len(_ENTRIES)
