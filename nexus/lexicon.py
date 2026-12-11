"""nexus genişletilmiş sözlüğü — morfoloji motoru ve n-gram korpusu buradan beslenir.

Saf veri dosyasıdır: hiçbir modülü import etmez, bu yüzden döngüsel bağımlılık
oluşturmaz. `morphology.py` dosyasının sonunda bu listeler ROOTS/EN_ROOTS
sözlüklerine eklenir.

Kategoriler: ev/yaşam, giyim, ulaşım, sağlık, eğitim, iş/ofis, ticaret,
yeme-içme, hayvan/bitki, doğa/coğrafya, zaman, insan/meslek, vücut, teknoloji,
sanat/spor, soyut kavramlar, sıfatlar, dilbilgisi.
"""

TR_NOUNS = """
kahvaltı akşam öğle ara öğün çay bardak yemek kaşık çatal bıçak takım
buzdolabı bulaşık makine çamaşır elektrik süpürge saç kurutma klima kalorifer
radyatör kombi şofben termosifon jeneratör akü pil şarj adaptör uzatma
kablo priz anahtar düğme sigorta ampul avize abajur spot lamba fener mum kibrit çakmak
perde tül stor panjur jaluzi halı kilim yolluk paspas battaniye yorgan yastık kılıf
çarşaf nevresim alez havlu bornoz terlik pijama gecelik çamaşır çorap kazak hırka
yelek gömlek tişört pantolon etek elbise ceket palto mont kaban atkı bere eldiven kemer
kravat papyon ayakkabı bot sandalet çizme spor topuklu babet
çanta valiz bavul sırt cüzdan saat gözlük güneş lens
yüzük kolye küpe bilezik broş kayış toka firkete tarak ayna makyaj ruj allık
parfüm krem losyon şampuan boya tıraş jilet diş fırça macun
sabun duş jeli lif banyo küvet lavabo musluk başlık
gider boru sayaç doğalgaz fatura makbuz dekont
kira depozito aidat apartman site blok daire kat bodrum zemin asma çatı teras
balkon kapı pencere çerçeve cam pervaz sineklik kepenk garaj otopark
bahçe çit duvar zil kapıcı posta kutu merdiven asansör koridor avlu
sokak cadde bulvar meydan kaldırım yaya geçit trafik ışık kavşak köprü tünel geçit
otobüs minibüs metro tramvay tren istasyon durak terminal havalimanı uçak helikopter
gemi vapur tekne kayık yelkenli sandal feribot liman iskele rıhtım
araba otomobil kamyon kamyonet traktör motosiklet bisiklet scooter paten kaykay
tekerlek direksiyon motor şanzıman fren gaz debriyaj vites far stop sinyal
benzin mazot yakıt istasyon pompa lastik jant kaporta tampon bagaj kaput
yol harita navigasyon adres konum mesafe hız limit ceza ehliyet ruhsat sigorta muayene
hastane poliklinik acil servis ameliyathane yoğun bakım laboratuvar röntgen tomografi
emar ultrason iğne serum alçı sargı bezi pamuk tentürdiyot yara bandı termometre
tansiyon alet stetoskop maske önlük sedye tekerlekli sandalye koltuk değnek
doktor hemşire eczacı diş hekimi veteriner psikolog fizyoterapist ameliyat reçete
ilaç tablet kapsül şurup merhem damla sprey aşı vitamin mineral takviye
okul sınıf derslik tahta sıra öğretmen masa ders kitap defter kalem silgi kalemtıraş
cetvel pergel iletki hesap makine sözlük atlas projeksiyon akıllı
teneffüs zil program karne diploma sertifika sınav soru kağıt cevap anahtar
üniversite fakülte bölüm kürsü hoca profesör doçent asistan öğrenci yurt kantin kütüphane
atölye staj tez makale dergi yayın kongre seminer konferans panel
iş ofis masa sandalye toplantı oda sunum yazıcı tarayıcı fotokopi makine
dosya klasör zımba delgeç ataç tükenmez kurşun not defteri ajanda
takvim randevu gündem karar tutanak rapor form dilekçe evrak imza kaşe
maaş bordro prim ikramiye avans mesai fazla izin istifa çıkarma
sözleşme teklif ihale irsaliye sipariş teslimat kargo paket koli bant etiket
banka hesap kart kredi havale eft çek senet faiz taksit ödeme
vergi dairesi beyanname fiş gelir gider bütçe kasa muhasebe
şirket limited anonim ortaklık hisse senedi borsa yatırım fon portföy kâr zarar bilanço
market süpermarket bakkal manav kasap fırın pastane şarküteri eczane kırtasiye
kuyruk raf reyon poşet sepet arabası fiyat indirim kampanya
restoran lokanta kafe büfe kafeterya menü garson bahşiş rezervasyon
otel motel pansiyon hostel resepsiyon oda servisi bufesi
sinema tiyatro opera bale konser sahne koltuk bilet gişe salon fuaye
müze sergi galeri tablo heykel eser koleksiyon rehber broşür
stadyum saha tribün kale file hakem düdük bayrak skor tabela soyunma
salon fitness ağırlık koşu bandı kürek halter dambıl mat dolap
havuz plaj şezlong şemsiye kum deniz dalga cankurtaran simit mayo bikini
kamp çadır uyku tulumu matara termos pusula ocak tüp
piknik mangal kömür ızgara tabak peçete
doğa orman ağaç yaprak dal gövde kök kabuk tohum filiz çiçek meyve döküm
hayvan kuş böcek balık sürüngen memeli yırtıcı otçul evcil yabani vahşi kümes ahır
çiftlik tarla sera sulama gübre hasat ürün mahsul ambar silo
dağ tepe yamaç vadi ova plato yayla uçurum mağara kaya kumul çöl vaha
okyanus göl nehir ırmak dere akarsu kaynak pınar kuyu sahil kıyı
ada yarımada boğaz körfez akıntı gelgit dip yüzey derinlik
hava durum tahmin sıcaklık nem basınç rüzgar fırtına kasırga hortum sel kuraklık
deprem artçı sarsıntı fay hattı tsunami volkan lav kül duman yıldırım gürültü
güneş ay yıldız gezegen uydu kuyruklu meteor galaksi evren uzay atmosfer
mevsim ilkbahar yaz sonbahar kış sabah öğle akşam gece gündüz şafak alacakaranlık
gün hafta yıl asır çağ zaman an saniye dakika takvim tarih dün bugün yarın
insan adam kadın çocuk bebek kız oğlan genç yaşlı yetişkin aile anne baba kardeş
abla abi dede nine torun hala teyze amca dayı kuzen eş dost arkadaş komşu misafir
öğretmen öğrenci mühendis avukat hakim savcı polis asker itfaiyeci
pilot şoför aşçı garson berber kuaför terzi marangoz demirci çiftçi balıkçı tüccar
satıcı müdür işçi memur patron çalışan emekli vatandaş yurttaş yönetici başkan
parmak el kol omuz göğüs sırt karın bel kalça bacak diz ayak topuk tırnak
deri et kemik kan damar sinir kas beyin kalp akciğer karaciğer böbrek mide bağırsak
yürek boğaz dil diş dudak ağız burun göz kulak kaş kirpik saç sakal bıyık yüz çene
alın boyun beden vücut organ hücre doku gen dna virüs mikrop bakteri
sağlık hastalık klinik tedavi tahlil
hasta yara ağrı acı ateş öksürük grip nezle alerji kırık çürük migren tansiyon
şeker diyabet kanser tümör enfeksiyon iltihap apandisit ülser astım bronşit
su süt ayran çay kahve şerbet içecek ekmek peynir zeytin tereyağı
yoğurt kaymak bal reçel tuz biber baharat tarçın kekik nane maydanoz soğan
sarımsak domates salatalık patlıcan kabak patates havuç lahana ıspanak marul
fasulye nohut mercimek pirinç bulgur makarna un hamur börek çörek simit pasta
kek kurabiye çikolata dondurma tatlı lokum helva baklava kıyma tavuk kuzu
koyun dana sucuk salam sosis pastırma yumurta zeytinyağı ayçiçeği sirke limon
portakal elma armut muz üzüm kiraz vişne şeftali kayısı erik çilek ahududu böğürtlen
karpuz kavun incir nar ayva fındık ceviz badem fıstık kestane hurma
kedi köpek at eşek katır inek öküz boğa keçi oğlak
horoz civciv hindi ördek kaz güvercin serçe kartal şahin baykuş karga tilki
kurt ayı aslan kaplan pars fil zürafa maymun yılan kertenkele kaplumbağa kurbağa
arı sinek sivrisinek karınca örümcek kelebek solucan akrep yengeç ahtapot
balina yunus köpekbalığı penguen deve geyik ceylan domuz sıçan fare tavşan sincap
çalı gül lale papatya menekşe
sümbül karanfil orkide zambak nergis fidan çim yosun mantar kaktüs sarmaşık
bilgi bilgisayar program yazılım donanım kod dosya klasör ekran klavye fare
tarayıcı hoparlör kulaklık mikrofon kamera telefon tablet dizüstü sunucu ağ internet
site sayfa bağlantı menü sekme veritabanı kayıt alan tablo sorgu
algoritma fonksiyon değişken dizi liste küme sınıf nesne metot modül paket
derleyici yorumlayıcı hata uyarı test sürüm güncelleme yedek güvenlik
şifre parola kullanıcı yetki izin oturum bulut zeka model eğitim veri
bilim sanat edebiyat şiir roman hikaye masal destan türkü şarkı müzik melodi ritim
nota enstrüman gitar piyano keman flüt davul saz bağlama ney ud kanun resim
mimari film dizi rol oyuncu yönetmen senaryo festival
spor futbol basketbol voleybol tenis yüzme koşu atletizm güreş boks kayak
takım antrenör gol sayı madalya kupa şampiyona olimpiyat
oyun oyuncak bebek top misket satranç tavla iskambil zar eğlence şaka
soru cevap sorun çözüm neden sonuç amaç hedef plan fikir düşünce görüş inanç
duygu sevgi aşk nefret kıskançlık öfke korku kaygı umut umutsuzluk mutluluk hüzün
üzüntü sevinç gurur utanç merak sabır cesaret korkaklık dürüstlük yalan doğru yanlış
iyi kötü güzel çirkin büyük küçük uzun kısa geniş dar yüksek alçak derin sığ
ağır hafif hızlı yavaş sıcak soğuk ılık temiz kirli açık kapalı dolu boş yeni eski
zengin fakir güçlü zayıf sağlam sert yumuşak pürüzlü düz eğri
tatlı ekşi tuzlu tatsız kokulu kokusuz renkli renksiz parlak mat karanlık aydınlık
renk kırmızı mavi yeşil sarı siyah beyaz gri mor turuncu pembe kahverengi lacivert
isim ad soyad kelime sözcük cümle paragraf metin harf hece yapım çekim
anlam mana tanım örnek kural dil lehçe aksan çeviri tercüme ansiklopedi
rakam toplam fark çarpım bölüm kesir oran yüzde ölçü birim metre kilo litre
uzunluk genişlik yükseklik ağırlık hacim çevre merkez nokta çizgi açı yön
kuzey güney doğu batı sağ sol ön arka üst alt iç dış orta yan
"""

TR_VERBS = """
gel git al ver gör bak yap et ol bil sev söyle de oku yaz çiz koş yürü dur otur
kalk yat uyu uyan ye iç sat öde düşün anla öğren öğret çalış dinle konuş sor
bekle başla bitir aç kapa kapat kes kır sil yık bul kaybet kazan getir götür çık
gir in bin düş at tut bırak sakla göster seç ara yaşa öl doğ büyü küçül
sevin üzül kız gül ağla bağır sus duy hisset tanı unut hatırla çalıştır derle
kur yükle indir kaydet gönder iste koy taşı it çek dön dök kok tat dokun
giy soy yıka pişir kızart ısıt soğut aş geç kaç kov yen yorul dinlen
uyandır salla sallan zıpla tırman sürükle fırlat yakala vur düzelt
boya temizle kirlet doldur boşalt düzenle karıştır ayır birleştir böl paylaş
say ölç tart hesapla karşılaştır sırala grupla eşleştir değiştir çevir uyarla
başlat durdur iptal onayla reddet kabul öner
açıkla anlat tanımla özetle genişlet kısalt geliştir boz
dene sına değerlendir yargıla planla tasarla
bas yayınla senkronize yedekle
kaydol tara filtrele
güncelle yükselt düşür sabitle dondur çöz şifrele kilitle
çağır karşıla tanış selamla vedalaş teşekkür özür
yardım kurtar koru savun saldır saklan kovala
hoşlan nefret kıskan güven inan şüphe merak umut kork
gülümse inle fısılda cevapla tartış
doy acık susa kan terle öksür hapşır
kaynat fırınla doğra çırp yoğur
satın kirala biriktir harca
risk yatırım üret tüket tedarik dağıt topla
inşa yık tamir monte sök çak vidala kaynak lehimle
döşe zımpara cilala
ek dik sula buda biç hasat gübrele ilaçla
besle sağ tımar
servis taşır
karala işaretle vurgula
ezberle tekrar uygula kavra
sızlan şikayet
sarıl öp tokalaş tanıt ziyaret
acele yavaşla hızlan devam ertele
ele ayıkla
sun teklif anlaş
eleştir öv yer
doğrula çürüt kanıtla
"""

EN_ROOTS_EXTRA = """
accept achieve add adjust admit adopt advise affect agree allow answer appear apply
argue arrange arrive ask attack attend avoid bake balance bear beat become begin
believe belong bend bet bind bite blame bleed blend bless blow boil borrow bother
break breathe bring build burn burst buy calculate call calm cancel capture carry
catch cause celebrate change charge chase check choose claim clean clear climb close
collect combine come comfort command comment commit compare compete complain complete
concern confirm connect consider consist contain continue control convince cook cool
copy correct cost count cover crash create cross cry cure cut damage dance deal decide
declare decrease defeat defend define delay deliver demand deny depend describe
deserve design destroy detail develop die differ dig direct disagree discover discuss
dismiss display divide doubt drag draw dream dress drink drive drop dry earn eat
edit educate elect employ empty enable encourage end enjoy enter escape establish
estimate examine exchange excite excuse exist expand expect explain explore express
extend face fail fall feed feel fight fill film find finish fire fit fix float flow
fly focus fold follow forbid force forget forgive form found freeze gain gather get
give go govern grab grow guarantee guess guide handle hang happen harm hate have hear
help hide hit hold hope hunt hurt identify ignore imagine improve include increase
indicate influence inform insist install intend introduce invent invest invite involve
join judge jump keep kick kill kiss know land last laugh launch lead learn leave lend
let lie lift light like limit link listen live load lock look lose love lower maintain
make manage mark marry match matter mean measure meet mention mind miss mix move name
need notice obtain occur offer open operate order organize own pack paint park pass
pay perform permit pick place plan plant play please point prepare present press
prevent print produce promise protect prove provide publish pull punish push put
question quit raise reach read realize receive recognize recommend record reduce
refer refuse regard regret relate release remain remember remind remove repair repeat
replace reply report represent request require rescue reserve resist rest return reveal
review ride ring rise risk roll run save say search see seek seem select sell send
separate serve set settle shake share shine shoot show shut sign sing sink sit sleep
slide smell solve sort sound speak spend split spread stand start stay steal step
stick stop store stretch strike study succeed suggest supply support suppose surprise
survive swim switch take talk teach tell tend test thank think throw tie touch train
travel treat trust try turn understand unite update use visit wait wake walk want warn
wash watch wear welcome win wish wonder work worry write
"""
