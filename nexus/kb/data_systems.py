"""nexus/kb/data_systems.py — veri, ağ, sistem ve altyapı bilgi kartları.

Veritabanları (ilişkisel, NoSQL, indeks, ACID, CAP ...), Linux, ağ (TCP/UDP, IP, DNS, NAT ...),
bulut/konteyner/altyapı ve yedekleme konularını kapsar. Saf veri: nexus modülü import etmez.
Kart biçimi için `nexus/kb/__init__.py` dosyasına bak.
"""

from __future__ import annotations

import re
import textwrap
from typing import List, Tuple

Card = Tuple[str, str, Tuple[str, ...], str]

_BLOCK_START = re.compile(r"(?:[-*] |\d+\. |\|)")


def _b(text: str) -> str:
    """Girintiyi atar; kaynakta bölünmüş paragraf/madde satırlarını tek satıra birleştirir.

    Kod blokları, tablo satırları ve boş satırlar olduğu gibi kalır (web arayüzü her `\\n`
    karakterini satır sonu sayar, rich ise yumuşak satır sonunu boşluk yapar)."""
    out: List[str] = []
    in_code = False
    joinable = False
    for raw in textwrap.dedent(text).strip().split("\n"):
        line = raw.rstrip()
        if line.lstrip().startswith("```"):
            in_code = not in_code
            out.append(line.strip())
            joinable = False
        elif in_code:
            out.append(line)
        elif not line.strip():
            out.append("")
            joinable = False
        else:
            s = line.strip()
            if joinable and not _BLOCK_START.match(s):
                out[-1] += " " + s
            else:
                out.append(s)
            joinable = not s.startswith("|")
    return "\n".join(out)


CARDS: List[Card] = [
    # ------------------------------------------------------------ veritabanları
    ("iliskisel veritabani", "İlişkisel veritabanı",
     ("iliskisel veritabani", "iliskisel veri tabani", "relational database", "rdbms",
      "iliskisel model", "tablo iliskisi"),
     _b("""
        İlişkisel veritabanı, veriyi satır ve sütunlardan oluşan tablolarda tutan ve tabloları
        anahtarlarla birbirine bağlayan veritabanıdır; model Edgar F. Codd'un 1970 tarihli
        makalesine dayanır. Her tablonun bir şeması vardır (sütun adları, tipleri, kısıtlar).
        Birincil anahtar satırı benzersiz tanımlar, yabancı anahtar başka tablodaki satıra
        başvurur; sorgular SQL ile yazılır, tablolar `JOIN` ile birleştirilir. Yaygın sistemler:
        PostgreSQL, MySQL/MariaDB, SQLite, Microsoft SQL Server, Oracle.

        **Ne zaman:** yapılı veri, tutarlılığın şart olduğu işler (ödeme, sipariş, stok),
        ilişkili veriler üzerinde esnek sorgular. **Bedeli:** şema önceden tasarlanır ve tek
        sunucunun ötesine yatay ölçeklemek zordur (bkz. sharding).

        ```sql
        CREATE TABLE siparis (
          id INTEGER PRIMARY KEY,
          musteri_id INTEGER NOT NULL REFERENCES musteri(id),
          tutar NUMERIC(10, 2) NOT NULL
        );
        ```
        **Tuzak:** para tutarlarını `FLOAT` sütunda tutmak yuvarlama hatası üretir;
        `NUMERIC`/`DECIMAL` kullan.
        """)),

    ("birincil yabanci anahtar", "Birincil ve yabancı anahtar",
     ("birincil anahtar", "yabanci anahtar", "primary key", "foreign key",
      "referans butunlugu", "on delete cascade"),
     _b("""
        Birincil anahtar (primary key), tablodaki her satırı benzersiz tanımlayan sütun ya da
        sütun grubudur: boş (NULL) olamaz, tekrarlanamaz, tablo başına bir tanedir. Yapay anahtar
        (otomatik artan sayı, UUID) çoğu zaman doğal anahtardan (e-posta, kimlik numarası) daha
        güvenlidir, çünkü doğal değerler değişebilir.

        Yabancı anahtar (foreign key), bir sütunun başka tablonun birincil (ya da benzersiz)
        anahtarına başvurmasıdır; veritabanı var olmayan bir kayda başvuruyu reddeder (referans
        bütünlüğü). Bağlı kayıt silinince ne olacağı seçilir: `ON DELETE CASCADE` (bağlı satırları
        da sil), `SET NULL`, `RESTRICT` / `NO ACTION` (varsayılan: engelle).

        ```sql
        CREATE TABLE yorum (
          id INTEGER PRIMARY KEY,
          yazi_id INTEGER NOT NULL REFERENCES yazi(id) ON DELETE CASCADE,
          metin TEXT NOT NULL
        );
        ```
        **Tuzaklar:** PostgreSQL yabancı anahtar sütununa kendiliğinden indeks eklemez, eklemezsen
        JOIN ve silme yavaşlar; SQLite'ta yabancı anahtar denetimi varsayılan olarak kapalıdır,
        her bağlantıda `PRAGMA foreign_keys = ON;` gerekir.
        """)),

    ("normalizasyon", "Normalizasyon (normal formlar)",
     ("normalizasyon", "veritabani normalizasyonu", "normal form", "normal formlar",
      "1nf", "2nf", "3nf", "bcnf"),
     _b("""
        Normalizasyon, ilişkisel şemayı tekrar eden veriyi ve güncelleme anomalilerini (bir
        bilgiyi birçok satırda değiştirmek zorunda kalmak, bir satırı silerken başka bilgiyi de
        kaybetmek) azaltacak şekilde tablolara bölme sürecidir.

        - **1NF:** her hücrede tek (atomik) değer; "tel1, tel2" gibi listeler, tekrar eden
          sütun grupları yok.
        - **2NF:** 1NF + anahtar olmayan her sütun bileşik anahtarın tamamına bağlı (kısmi
          bağımlılık yok).
        - **3NF:** 2NF + anahtar olmayan sütunlar birbirine bağlı değil (geçişli bağımlılık yok):
          `posta_kodu → sehir` varsa şehir ayrı tabloya gider.
        - **BCNF:** her belirleyici (determinant) bir aday anahtardır; 3NF'nin daha katı biçimi.

        Örnek: sipariş tablosunda müşteri adresini her satırda tekrar tutarsan adres değişince
        yüzlerce satırı güncellemen gerekir; adresi `musteri` tablosuna taşı, siparişte yalnızca
        `musteri_id` kalsın. Uygulamaların çoğu için 3NF yeterlidir. Denormalizasyon, okuma hızı
        için bilinçli tekrar yapmaktır (raporlar, özet tablolar); bedeli kopyaları tutarlı tutma
        yüküdür.

        Not: makine öğrenmesindeki normalizasyon (değerleri belli bir aralığa ölçekleme) ayrı
        bir kavramdır.
        """)),

    ("transaction acid", "Transaction ve ACID",
     ("acid", "transaction", "rollback", "veritabani islemi", "izolasyon seviyesi",
      "isolation level", "dirty read"),
     _b("""
        Transaction (veritabanı işlemi), "ya hepsi ya hiçbiri" mantığıyla çalışan sorgu
        grubudur: ya tüm adımlar kalıcı olur (`COMMIT`) ya da hiçbiri (`ROLLBACK`). ACID dört
        garantiyi anlatır:

        - **Atomicity (bölünmezlik):** yarım kalan işlem tamamen geri alınır.
        - **Consistency (tutarlılık):** kısıtlar (anahtar, `CHECK`, `NOT NULL`) her işlemden
          sonra geçerlidir.
        - **Isolation (yalıtım):** eşzamanlı işlemler birbirinin yarım hâlini görmez.
        - **Durability (kalıcılık):** onaylanan veri çökmede kaybolmaz (WAL/redo log sayesinde).

        Yalıtım seviyeleri (SQL standardı): READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ,
        SERIALIZABLE. Seviye yükseldikçe kirli okuma (dirty read), tekrarlanamayan okuma ve
        hayalet satır (phantom) anomalileri kapanır ama eşzamanlılık azalır. Varsayılanlar:
        PostgreSQL READ COMMITTED, MySQL InnoDB REPEATABLE READ.

        ```sql
        BEGIN;
        UPDATE hesap SET bakiye = bakiye - 100 WHERE id = 1;
        UPDATE hesap SET bakiye = bakiye + 100 WHERE id = 2;
        COMMIT;  -- hata olursa: ROLLBACK;
        ```
        **Tuzak:** işlemi uzun süre açık tutmak (ör. kullanıcı girdisi beklerken) kilitleri
        tutar, diğer sorguları bekletir ve kilitlenme (deadlock) riskini artırır.
        """)),

    ("nosql veritabanlari", "NoSQL veritabanları",
     ("nosql", "nosql veritabani", "dokuman veritabani", "document database",
      "anahtar deger", "key value store", "graf veritabani", "wide column"),
     _b("""
        NoSQL ("Not only SQL"), tablo-satır modelini kullanmayan veritabanlarının ortak adıdır.
        Dört ana tür vardır:

        - **Doküman:** JSON benzeri belgeler (MongoDB, CouchDB, Firestore).
        - **Anahtar-değer:** anahtarla çok hızlı okuma/yazma (Redis, DynamoDB, etcd).
        - **Geniş sütun:** devasa, dağıtık tablolar (Cassandra, HBase, ScyllaDB).
        - **Graf:** düğümler ve kenarlar; ilişki ağırlıklı sorgular (Neo4j).

        Çoğu esnek şema ve yatay ölçekleme (çok sunucuya yayılma) için tasarlanmıştır; karşılığında
        JOIN, çok kayıtlı transaction ya da anında tutarlılık gibi özelliklerin bazılarını sınırlı
        sunar (bkz. CAP teoremi). **Ne zaman:** erişim kalıbı basit ve belli (anahtarla oku/yaz),
        veri hacmi ya da yazma hızı çok yüksek, şema sık değişiyor. Karmaşık raporlar ve sıkı
        tutarlılık gerekiyorsa ilişkisel veritabanı genelde daha iyi bir başlangıçtır.

        **Tuzak:** "şemasız" demek şema yok demek değildir, şema uygulama koduna taşınır. NoSQL'de
        veri modelini tablolara göre değil, yapacağın sorgulara göre tasarla.
        """)),

    ("mongodb", "MongoDB",
     ("mongodb", "mongo", "mongoose", "bson", "aggregation pipeline", "mongosh"),
     _b("""
        MongoDB, 2009'da çıkan, belge (document) tabanlı bir NoSQL veritabanıdır. Veriler
        koleksiyonlarda BSON (ikili JSON) belgeleri olarak saklanır; her belgenin benzersiz bir
        `_id` alanı vardır ve aynı koleksiyondaki belgelerin alanları farklı olabilir.

        ```js
        db.kullanicilar.insertOne({ ad: "Ayşe", yas: 28, roller: ["admin"] })
        db.kullanicilar.find({ yas: { $gt: 18 } }).sort({ ad: 1 })
        db.kullanicilar.createIndex({ eposta: 1 }, { unique: true })
        ```
        Güçlü yanları: esnek şema, ikincil indeksler, aggregation pipeline (`$match`, `$group`,
        `$lookup`), replica set ile yüksek erişilebilirlik, sharding ile yatay ölçekleme. 4.0
        sürümünden beri çok belgeli ACID transaction da destekler. Node.js'te yaygın ODM: Mongoose.

        **Modelleme kuralı:** birlikte okunan küçük veriyi belgeye göm (embed), sınırsız büyüyen
        ya da paylaşılan veriyi ayrı koleksiyonda tutup referansla. **Tuzaklar:** bir belge en
        fazla 16 MB olabilir, sınırsız büyüyen gömülü diziler bu sınıra dayanır; indekssiz
        sorgular tüm koleksiyonu tarar (`explain()` ile kontrol et).
        """)),

    ("redis", "Redis",
     ("redis", "in memory veritabani", "bellek ici veritabani", "redis cache",
      "redis pub sub", "valkey"),
     _b("""
        Redis, veriyi bellekte (RAM) tutan, çok hızlı bir anahtar-değer veri deposudur (2009,
        Salvatore Sanfilippo). Değerler yalnızca metin değil, veri yapılarıdır: string, list,
        set, sorted set, hash, stream, bitmap, HyperLogLog. Komutlar tek bir iş parçacığında
        sırayla yürütüldüğü için tek tek komutlar atomiktir.

        ```text
        SET oturum:42 "ayse" EX 3600
        GET oturum:42
        INCR sayac:istek
        ZADD skor 1500 "oyuncu1"
        ZRANGE skor 0 9 REV WITHSCORES
        ```
        Yukarıda: 1 saat (3600 sn) sonra kendiliğinden silinen oturum anahtarı, atomik sayaç ve
        ilk 10'u veren sıralama tablosu. Kullanım alanları: önbellek (TTL ile), oturum deposu,
        sıralama tabloları, hız sınırlama sayaçları, pub/sub, basit kuyruklar. Önbellek olarak
        en yaygın kalıp cache-aside'dır: önce Redis'e bak, yoksa veritabanından oku ve
        `SET anahtar değer EX 300` ile süreli yaz. Kalıcılık isteğe
        bağlıdır: RDB anlık görüntüleri ve/veya AOF günlüğü. 2024'teki lisans değişikliğinden
        sonra açık kaynak çatalı Valkey başlatıldı.

        **Tuzaklar:** `maxmemory` ve bir tahliye politikası (ör. `allkeys-lru`) ayarlanmazsa
        bellek dolar; üretimde `KEYS *` sunucuyu bloklar, yerine `SCAN` kullan.
        """)),

    ("orm", "ORM (nesne-ilişkisel eşleme)",
     ("orm", "object relational mapping", "nesne iliskisel esleme", "sqlalchemy",
      "hibernate", "entity framework", "prisma", "n+1 sorgu"),
     _b("""
        ORM (Object-Relational Mapping), veritabanı tablolarını programlama dilindeki sınıflara,
        satırları nesnelere eşler; SQL'i elle yazmak yerine nesne ve metotlarla sorgu kurarsın.
        Örnekler: SQLAlchemy ve Django ORM (Python), Hibernate/JPA (Java), Entity Framework Core
        (C#), Prisma ve TypeORM (Node.js), Eloquent (Laravel), GORM (Go), Diesel (Rust).

        **Artıları:** tekrarlayan SQL azalır, sorgular varsayılan olarak parametrelidir (SQL
        injection'a karşı koruma), şema değişiklikleri migration araçlarıyla kodla birlikte
        yönetilir. **Eksileri:** arka planda üretilen SQL görünmez; dikkat edilmezse yavaş
        sorgular çıkar.

        En bilinen tuzak **N+1 sorgu**: listeyi tek sorguyla çekip her eleman için ilişkiyi ayrı
        sorgulamak.
        ```python
        # 1 + N sorgu: her yazarın kitapları ayrıca çekilir
        for y in Yazar.objects.all():
            print(y.ad, [k.baslik for k in y.kitaplar.all()])
        # Çözüm (Django): Yazar.objects.prefetch_related("kitaplar")
        ```
        SQLAlchemy'de karşılığı `selectinload` / `joinedload`, Django'da tekil ilişkiler için
        `select_related`. ORM'in ürettiği SQL'i loglayıp kontrol et; karmaşık raporlarda ham SQL
        yazmaktan çekinme.
        """)),

    ("veritabani migration", "Veritabanı migration'ları (şema göçü)",
     ("migration", "migrasyon", "veritabani migration", "sema gocu", "sema degisikligi",
      "alembic", "flyway", "liquibase"),
     _b("""
        Migration, veritabanı şemasındaki her değişikliği (tablo/sütun ekleme, indeks, veri
        dönüşümü) sırası belli, sürümlü bir betik olarak saklama yöntemidir; şema da kod gibi
        sürüm kontrolüne girer ve her ortamda aynı adımlarla kurulur. Araç, uygulanmış
        migration'ları veritabanındaki bir tabloda tutar (Alembic `alembic_version`, Django
        `django_migrations`, Flyway `flyway_schema_history`) ve yalnızca eksik olanları sırayla
        çalıştırır. Araçlar: Alembic, Django migrations, Flyway, Liquibase, Laravel/Rails
        migrations, EF Core migrations, Prisma Migrate.

        ```bash
        alembic revision --autogenerate -m "kullaniciya telefon sutunu"
        alembic upgrade head
        python manage.py makemigrations && python manage.py migrate   # Django
        ```
        **Kurallar:** uygulanmış (paylaşılmış) bir migration'ı düzenleme, yenisini yaz; otomatik
        üretilen migration'ı çalıştırmadan önce oku (sütun yeniden adlandırma "sil + ekle"
        olarak algılanıp veriyi silebilir). Kesintisiz dağıtım için **genişlet-daralt**
        (expand/contract): önce yeni sütunu ekle, kod iki biçimi de desteklesin, veriyi taşı,
        en son eski sütunu kaldır. Büyük tablolarda indeks eklemek uzun kilit alabilir;
        PostgreSQL'de `CREATE INDEX CONCURRENTLY` kullan.
        """)),

    ("postgresql mysql sqlite", "PostgreSQL, MySQL ve SQLite",
     ("postgresql", "postgres", "mysql", "sqlite", "mariadb", "hangi veritabani",
      "veritabani secimi"),
     _b("""
        Üçü de ilişkisel veritabanıdır ve SQL konuşur; fark mimaride ve hedef kullanımdadır.

        | | PostgreSQL | MySQL / MariaDB | SQLite |
        |---|---|---|---|
        | Mimari | istemci-sunucu | istemci-sunucu | gömülü kütüphane, tek dosya |
        | Öne çıkan | standartlara sıkı uyum, JSONB, zengin indeksler, eklentiler (PostGIS) | yaygın barındırma, okuma ağırlıklı web | sıfır kurulum, mobil/masaüstü, test |
        | Eşzamanlı yazma | çok yazar (MVCC) | çok yazar (InnoDB, satır kilidi) | aynı anda tek yazar |
        | Lisans | PostgreSQL lisansı (MIT benzeri) | GPLv2 + ticari | kamu malı |

        **Seçim:** tek kullanıcılı uygulama, gömülü cihaz, prototip → SQLite; genel amaçlı sunucu
        ve karmaşık sorgular → PostgreSQL; kullandığın ekosistem (ör. WordPress) MySQL istiyorsa
        MySQL ya da onun 2009'da ayrılan çatalı MariaDB.

        **Tuzaklar:** SQLite'ta tipler esnektir (type affinity), `INTEGER` sütuna metin
        yazılabilir; 3.37 sürümünden beri `STRICT` tablolar bunu engeller. MySQL'deki eski
        `utf8` en fazla 3 bayttır, emoji için `utf8mb4` kullan.
        """)),

    ("cap teoremi", "CAP teoremi",
     ("cap teoremi", "cap theorem", "brewer teoremi", "pacelc", "eventual consistency",
      "nihai tutarlilik"),
     _b("""
        CAP teoremi, kopyaları birden çok düğümde tutulan (dağıtık) bir veri sisteminde ağ
        bölünmesi (**P**artition: düğümler birbirine ulaşamıyor) yaşandığında şu ikisinden
        yalnızca birinin garanti edilebileceğini söyler:

        - **C**onsistency (tutarlılık): her okuma en son başarılı yazmayı görür.
        - **A**vailability (erişilebilirlik): çalışan her düğüm her isteğe cevap verir.

        Eric Brewer 2000'de varsayım olarak ortaya attı, Seth Gilbert ve Nancy Lynch 2002'de
        kanıtladı. "Üçünden ikisini seç" diye özetlenir, ama gerçek ağlarda bölünme
        kaçınılmaz olduğundan seçim bölünme anında yapılır: **CP** sistemler (ör. etcd,
        ZooKeeper, HBase) tutarlılığı korumak için bazı istekleri reddeder; **AP** sistemler
        (ör. varsayılan ayarlarıyla Cassandra) cevap vermeye devam eder, kopyalar bir süre
        farklı veri gösterebilir ve sonra uzlaşır (nihai tutarlılık, eventual consistency).
        **PACELC** genişletmesi: bölünme yokken bile (Else) gecikme (Latency) ile tutarlılık
        arasında bir denge vardır.

        **Tuzak:** CAP'teki "C" ile ACID'deki "C" farklıdır: biri kopyalar arası güncelliği,
        diğeri kısıtların korunmasını anlatır.
        """)),

    ("sharding replikasyon", "Sharding ve replikasyon",
     ("sharding", "shard", "veritabani replikasyonu", "database replication", "read replica",
      "okuma replikasi", "replication lag", "master slave"),
     _b("""
        Replikasyon aynı verinin kopyalarını birden çok sunucuda tutar; sharding ise veriyi
        parçalara bölüp her parçayı farklı sunucuya koyar. Farklı sorunları çözerler ve çoğu
        zaman birlikte kullanılırlar (her shard kendi içinde replikalıdır).

        **Replikasyon:** en yaygın biçimi tek liderli yapıdır (primary → replica, eski adıyla
        master/slave): yazmalar lidere gider, değişiklikler replikalara aktarılır. Okumalar
        replikalara dağıtılarak ölçeklenir, lider düşerse bir replika onun yerine geçer
        (failover). Asenkron replikasyonda replika biraz geriden gelir (replication lag):
        kullanıcı yazdığını hemen replikadan okursa eski veriyi görebilir. Senkron replikasyon
        tutarlıdır ama yazmayı yavaşlatır.

        **Sharding (yatay bölümleme):** her shard satırların bir alt kümesini tutar, böylece
        yazma kapasitesi ve depolama da ölçeklenir. Kritik karar shard anahtarıdır: aralığa göre
        bölme (A-M, N-Z) sıcak noktalar yaratabilir, hash ile bölme yükü dengeler ama aralık
        sorgularını zorlaştırır. Shard'lar arası JOIN ve transaction pahalıdır.

        **Kural:** önce sorgu ve indeks iyileştirme, önbellek ve okuma replikası dene; sharding
        en son ve en karmaşık adımdır.
        """)),

    ("veritabani indeksi", "Veritabanı indeksi",
     ("veritabani indeksi", "database index", "b tree", "btree", "bilesik indeks",
      "composite index", "explain analyze"),
     _b("""
        İndeks, tablonun bir ya da birkaç sütunu üzerinde tutulan ek bir veri yapısıdır; kitabın
        sonundaki dizin gibi, tüm tabloyu taramadan aranan satırı bulmayı sağlar. İlişkisel
        veritabanlarında varsayılan tür B-ağacıdır (çoğunlukla B+ ağacı): arama O(log n)'dir,
        aralık sorguları ve `ORDER BY` de hızlanır. Hash indeks yalnızca eşitlik içindir.

        **Bedeli:** her `INSERT`/`UPDATE`/`DELETE` indeksleri de günceller ve disk alanı harcar;
        her sütuna indeks koymak yazmayı yavaşlatır.

        **Bileşik indekste sıra önemlidir:** `(soyad, ad)` indeksi `WHERE soyad = ?` sorgusunda
        kullanılır, yalnızca `WHERE ad = ?` sorgusunda genelde kullanılamaz (en soldaki önek
        kuralı). İndeksi devre dışı bırakan kalıplar: sütunu fonksiyona sokmak
        (`WHERE LOWER(eposta) = ?`, ifade indeksi yoksa), baştaki joker (`LIKE '%abc'`), tip
        uyumsuzluğu.

        ```sql
        CREATE INDEX idx_siparis_musteri ON siparis (musteri_id, tarih);
        EXPLAIN SELECT * FROM siparis WHERE musteri_id = 42 ORDER BY tarih;
        ```
        Sorgunun indeksi kullanıp kullanmadığını `EXPLAIN` ile, PostgreSQL'de gerçek süreleri
        `EXPLAIN ANALYZE` ile gör.
        """)),

    ("baglanti havuzu", "Bağlantı havuzu (connection pool)",
     ("baglanti havuzu", "connection pool", "connection pooling", "pgbouncer",
      "max connections", "too many connections"),
     _b("""
        Veritabanı bağlantısı açmak pahalıdır: TCP el sıkışması, TLS, kimlik doğrulama ve
        PostgreSQL'de her bağlantı için ayrı bir sunucu süreci. Bağlantı havuzu açık bağlantıları
        saklayıp isteklere ödünç verir; iş bitince bağlantı kapanmaz, havuza döner. Çoğu sürücü
        ve ORM'de yerleşiktir: HikariCP (Java), SQLAlchemy `create_engine` (varsayılan
        `pool_size=5`, `max_overflow=10`), node-postgres `Pool`; sunucu tarafında PgBouncer.

        **Boyut:** büyük havuz daha hızlı demek değildir; veritabanı aynı anda ancak işlemci
        çekirdeği kadar sorguyu gerçekten çalıştırır. PostgreSQL wiki'sindeki başlangıç
        formülü: `bağlantı ≈ (çekirdek sayısı × 2) + etkin disk sayısı`.

        **Sınır:** PostgreSQL'de varsayılan `max_connections` 100, MySQL'de 151'dir; tüm
        uygulama örneklerinin havuzları toplamı bunu aşmamalı (ör. 20 örnek × 10 bağlantı = 200 →
        "too many connections").

        **Tuzaklar:** bağlantıyı havuza geri vermemek (sızıntı; `with` ya da `try/finally`
        kullan), arada kopmuş bağlantıyı kullanmak (SQLAlchemy `pool_pre_ping=True`), uzun
        transaction'larla havuzu tıkamak.
        """)),

    ("veri ambari etl", "Veri ambarı, ETL ve OLAP",
     ("veri ambari", "data warehouse", "etl", "elt", "olap", "oltp", "veri golu", "data lake"),
     _b("""
        Veri ambarı (data warehouse), farklı kaynaklardan toplanan, geçmişi saklayan ve analiz
        için optimize edilmiş, okuma ağırlıklı bir veritabanıdır.

        - **OLTP** (günlük işlemler): sipariş kaydı gibi çok sayıda küçük okuma/yazma,
          normalize şema, satır tabanlı depolama (PostgreSQL, MySQL).
        - **OLAP** (analiz): milyonlarca satır üzerinde toplama ve gruplama, sütun tabanlı
          depolama, denormalize **yıldız şema**: ortada olay tablosu (fact: satışlar), çevresinde
          boyut tabloları (dimension: müşteri, ürün, tarih).

        **ETL**: çıkar (extract) → dönüştür (transform) → yükle (load). Modern bulut ambarlarında
        çoğu zaman önce ham veri yüklenip dönüşüm ambarın içinde yapılır (**ELT**, ör. dbt ile).
        Araçlar: BigQuery, Snowflake, Amazon Redshift, ClickHouse; tek makinede DuckDB.
        **Veri gölü** (data lake) ise ham dosyaları (Parquet, JSON, CSV) nesne depolamada tutar;
        şema okuma anında uygulanır.

        **Tuzak:** ağır analiz sorgularını canlı (OLTP) veritabanında çalıştırmak üretimi
        yavaşlatır; okuma replikası ya da ayrı bir ambar kullan.
        """)),

    ("tam metin arama", "Tam metin arama (Elasticsearch)",
     ("tam metin arama", "full text search", "elasticsearch", "opensearch", "ters indeks",
      "inverted index", "elk stack"),
     _b("""
        Tam metin arama, metni kelimelere ayırıp (tokenization) küçük harfe çevirerek ve kök
        bulma gibi analizlerden geçirerek bir **ters indeks** (inverted index: kelime → geçtiği
        belgeler) kurar. Böylece "içinde X geçen belgeler" sorusu tüm metni taramadan cevaplanır
        ve sonuçlar alaka puanına (ör. BM25) göre sıralanır. `LIKE '%kelime%'` ise genelde indeks
        kullanamaz, yavaştır ve alaka sıralaması yapmaz.

        Araçlar: Elasticsearch ve çatalı OpenSearch (Apache Lucene üzerine kurulu, dağıtık, JSON
        REST API), Meilisearch, Typesense; veritabanı içinde PostgreSQL `tsvector`/`tsquery` +
        GIN indeksi, SQLite FTS5, MySQL `FULLTEXT`. Elasticsearch neredeyse gerçek zamanlıdır:
        yeni belge varsayılan olarak yaklaşık 1 saniye içinde aranabilir olur. Kullanım: site içi
        arama, otomatik tamamlama, log analizi (ELK: Elasticsearch, Logstash, Kibana).

        **Tuzaklar:** arama indeksini birincil veritabanı yapma, asıl veri ilişkisel
        veritabanında kalsın ve indeks ondan beslensin; Türkçe metinde doğru analizör (ör.
        `turkish`) seçilmezse "İ/ı" dönüşümü ve ekler yüzünden sonuçlar kaçar.
        """)),

    # ------------------------------------------------------------ Linux / işletim sistemi
    ("linux temelleri", "Linux temelleri",
     ("linux", "linux temelleri", "linux dagitimi", "linux distro", "linux dizin yapisi",
      "ubuntu", "debian", "fedora"),
     _b("""
        Linux, Linus Torvalds'ın 1991'de yazmaya başladığı açık kaynaklı (GPLv2) bir işletim
        sistemi çekirdeğidir. Günlük dilde "Linux", çekirdek + GNU araçları + paket yöneticisinden
        oluşan bir **dağıtımı** anlatır: Ubuntu, Debian, Fedora, Arch, Alpine.

        **Dizin yapısı:** her şey tek bir kökten (`/`) dallanır. `/home` kullanıcı dosyaları,
        `/etc` ayarlar, `/var` loglar ve değişken veri, `/usr` programlar, `/tmp` geçici
        dosyalar, `/dev` aygıtlar, `/proc` çekirdek ve süreç bilgisi. "Her şey bir dosyadır":
        aygıtlar da dosya gibi okunup yazılır.

        **Yönetim:** yönetici hesabı `root`'tur; günlük işte normal kullanıcıyla çalışıp
        gerektiğinde `sudo` kullan. Paketler: Debian/Ubuntu `apt`, Fedora `dnf`, Arch `pacman`,
        Alpine `apk`. Servisler çoğu dağıtımda systemd ile yönetilir (`systemctl status nginx`).
        Sık komutlar: `ls -la`, `cd`, `cp`, `mv`, `grep -rn`, `find`, `ps aux`, `top`, `df -h`,
        `du -sh`, `journalctl -u servis`.

        **Tuzak:** Linux dosya adlarında büyük/küçük harf ayrımı vardır (`Rapor.txt` ile
        `rapor.txt` iki ayrı dosyadır); Windows'ta çalışan bir proje Linux sunucuda bu yüzden
        "dosya bulunamadı" hatası verebilir.
        """)),

    ("systemd servisleri", "systemd ve Linux servisleri",
     ("systemd", "systemctl", "journalctl", "linux servisi", "unit dosyasi", "service dosyasi"),
     _b("""
        systemd, çoğu modern Linux dağıtımının (Ubuntu, Debian, Fedora, Arch) başlatma sistemidir:
        açılışta PID 1 olarak çalışır, servisleri bağımlılık sırasıyla başlatır, çökeni yeniden
        başlatabilir ve logları journald'de toplar. Bir servis, ör.
        `/etc/systemd/system/uygulama.service` adlı bir unit dosyasıyla tanımlanır:

        ```ini
        [Unit]
        Description=Uygulamam
        After=network.target
        [Service]
        ExecStart=/usr/bin/python3 /opt/app/main.py
        Restart=on-failure
        [Install]
        WantedBy=multi-user.target
        ```
        Komutlar: dosyayı değiştirince `sudo systemctl daemon-reload`; açılışta ve hemen başlatmak
        için `sudo systemctl enable --now uygulama`; durum için `systemctl status uygulama`; canlı
        log için `journalctl -u uygulama -f`.

        **Tuzak:** `ExecStart` bir kabukta çalışmaz; `|`, `>`, `&&` gibi kabuk özellikleri
        işlemez. Programın tam yolunu yaz, gerekirse `/bin/sh -c '...'` kullan; ortam
        değişkenlerini `Environment=` ya da `EnvironmentFile=` ile ver.
        """)),

    ("dosya izinleri", "Linux dosya izinleri (chmod, chown)",
     ("dosya izinleri", "dosya izni", "chmod", "chown", "file permissions", "linux izinleri",
      "rwx", "umask"),
     _b("""
        Unix/Linux'ta her dosyanın sahibi (user), grubu (group) ve diğerleri (others) için üç
        izin vardır: **r** okuma (4), **w** yazma (2), **x** çalıştırma (1). `ls -l` çıktısındaki
        `-rwxr-xr--` ifadesinde ilk karakter türdür (`-` dosya, `d` dizin, `l` bağlantı), sonra
        üçerli gruplar gelir. Sekizlik gösterim toplamdır: `rwx` = 7, `r-x` = 5, `r--` = 4, yani
        `chmod 754 betik.sh`. Sembolik biçim: `chmod u+x betik.sh`, `chmod go-w dosya`.

        Dizinlerde **r** içeriği listelemek, **x** dizine girip içindekilere erişmek demektir.
        Sahiplik `chown kullanici:grup dosya` ile değişir. Özel bitler: setuid (4), setgid (2),
        sticky (1); `/tmp` sticky'dir (`drwxrwxrwt`): herkes yazabilir ama herkes yalnızca kendi
        dosyasını silebilir. `umask` yeni dosyaların varsayılan iznini kısar: 022 ile dosyalar
        644, dizinler 755 doğar.

        **Tuzak:** "çalışmıyor, `chmod 777` yap" önerisi herkese yazma izni verir ve güvenlik
        açığıdır. Gerekeni ver: betik için 755, SSH özel anahtarı ya da parola dosyası için 600.
        """)),

    ("dosya sistemleri", "Dosya sistemleri (NTFS, ext4, FAT32, exFAT)",
     ("dosya sistemi", "file system", "ntfs", "ext4", "fat32", "exfat", "apfs", "btrfs"),
     _b("""
        Dosya sistemi, diskteki blokları dosya ve dizin olarak düzenleyen katmandır; adları,
        izinleri, zaman damgalarını ve boş alanı yönetir.

        - **NTFS:** Windows'un ana dosya sistemi; izinler, günlükleme (journaling), büyük dosyalar.
        - **ext4:** birçok Linux dağıtımının varsayılanı; günlüklemeli.
        - **Btrfs / ZFS:** anlık görüntü (snapshot) ve sağlama toplamı (checksum) ile bozulma tespiti.
        - **APFS:** macOS ve iOS.
        - **FAT32:** her cihazda okunur ama tek dosya en fazla 4 GB eksi 1 bayt olabilir.
        - **exFAT:** USB bellek ve SD kart için; 4 GB sınırı yoktur, Windows, macOS ve güncel
          Linux destekler.

        Günlükleme, elektrik kesildiğinde dosya sisteminin tutarlı kalmasına yardım eder.

        **Tuzaklar:** 4 GB'tan büyük bir video ya da oyun dosyası FAT32 biçimli belleğe
        kopyalanamaz ("dosya çok büyük"); belleği exFAT veya NTFS olarak biçimlendir
        (biçimlendirme içindeki veriyi siler, önce yedekle). Linux'ta dosya adları harf duyarlı,
        Windows'ta duyarsızdır. Kontrol: Windows `chkdsk`, Linux `df -T` ve `lsblk -f`.
        """)),

    ("raid", "RAID",
     ("raid", "raid 0", "raid 1", "raid 5", "raid 10", "disk dizisi", "mdadm"),
     _b("""
        RAID, birden çok diski tek bir mantıksal disk gibi kullanarak hız, yedeklilik ya da
        ikisini birden sağlar.

        - **RAID 0 (şeritleme):** veri disklere bölünür; hızlıdır, kapasite toplamdır ama tek
          disk ölürse tüm veri gider.
        - **RAID 1 (aynalama):** aynı veri iki diskte; bir disk ölebilir, kapasite yarıya iner.
        - **RAID 5:** en az 3 disk, dağıtılmış eşlik (parity); bir disk kaybına dayanır,
          kapasite n−1 disk.
        - **RAID 6:** en az 4 disk, çift eşlik; iki disk kaybına dayanır.
        - **RAID 10 (1+0):** aynalanmış çiftlerin şeritlenmesi; en az 4 disk, hızlı ve dayanıklı,
          kapasite yarı.

        Donanım denetleyicisi, yazılım RAID (Linux `mdadm`, Windows Depolama Alanları) ya da ZFS
        ile kurulur. Büyük disklerde RAID 5'in yeniden oluşturulması (rebuild) uzun sürer ve bu
        sırada ikinci bir disk hatası tüm diziyi kaybettirir; bu yüzden büyük dizilerde RAID 6
        ya da 10 tercih edilir.

        **En önemli tuzak:** RAID yedek değildir. Yanlışlıkla silme, fidye yazılımı ve dosya
        bozulması tüm disklere anında yansır; ayrıca 3-2-1 kuralına uygun yedek tut.
        """)),

    # ------------------------------------------------------------ ağ
    ("tcp udp", "TCP ve UDP",
     ("tcp", "udp", "uclu el sikisma", "three way handshake", "3 way handshake", "datagram"),
     _b("""
        TCP ve UDP, taşıma katmanı (OSI 4) protokolleridir; ikisi de port numarasıyla
        uygulamaları ayırır ama çalışma biçimleri çok farklıdır.

        **TCP** bağlantı yönelimlidir: üçlü el sıkışma (SYN → SYN-ACK → ACK) ile bağlantı kurar,
        baytları sıralı, eksiksiz ve tekrarsız teslim eder (sıra numarası, onay, yeniden
        gönderim), akış ve tıkanıklık kontrolü yapar. Bedeli gecikmedir: kaybolan bir paket
        arkasındakileri de bekletir (head-of-line blocking). Başlığı en az 20 bayttır.

        **UDP** bağlantısızdır: datagramı gönderir, teslim ya da sıra garantisi yoktur, başlığı
        yalnızca 8 bayttır. Hızlı ve basittir; güvenilirlik gerekiyorsa uygulama kendisi sağlar.

        **Kullanım:** TCP → web (HTTP/1.1, HTTP/2), e-posta, SSH, dosya aktarımı. UDP → DNS
        sorguları, çevrimiçi oyunlar, sesli/görüntülü görüşme, canlı yayın, QUIC (HTTP/3 UDP
        üzerinde çalışır).

        **Tuzak:** TCP mesaj sınırlarını korumaz, bir bayt akışıdır: `recv()` bir mesajın
        yarısını ya da iki mesajı birden döndürebilir. Kendi çerçevelemeni yap (uzunluk öneki
        ya da satır sonu gibi ayırıcı).
        """)),

    ("osi modeli", "OSI modeli ve TCP/IP katmanları",
     ("osi modeli", "osi model", "osi katmanlari", "ag katmanlari", "tcp ip modeli",
      "ip modeli", "network layers"),
     _b("""
        OSI, ağ iletişimini 7 katmana ayıran başvuru modelidir (ISO, 1984). Yukarıdan aşağıya:

        - **7 Uygulama:** HTTP, DNS, SMTP
        - **6 Sunum:** veri biçimi, kodlama, sıkıştırma, şifreleme
        - **5 Oturum:** oturumu açma, sürdürme, kapama
        - **4 Taşıma:** TCP, UDP, port numaraları
        - **3 Ağ:** IP adresleri, yönlendirme (router)
        - **2 Veri bağı:** Ethernet, Wi-Fi, MAC adresi (switch)
        - **1 Fiziksel:** kablo, fiber, radyo sinyali

        İnternette fiilen kullanılan **TCP/IP modeli** 4 katmanlıdır: uygulama, taşıma,
        internet, ağ erişimi (bağlantı). Her katman veriye kendi başlığını ekler (kapsülleme):
        TCP segmenti → IP paketi → Ethernet çerçevesi.

        **Faydası:** sorunu katman katman daraltmak. Kablo/Wi-Fi bağlı mı (1-2), IP ve ağ
        geçidi doğru mu, `ping` gidiyor mu (3), port açık mı (4), uygulama doğru cevap veriyor
        mu (7)? "L4 yük dengeleyici", "L7 güvenlik duvarı" gibi terimler bu numaralardan gelir.

        Akılda tutmak için aşağıdan yukarı İngilizce kısaltma: "Please Do Not Throw Sausage
        Pizza Away" (Physical, Data link, Network, Transport, Session, Presentation, Application).
        """)),

    ("ip alt ag", "IP adresi ve alt ağ (subnet)",
     ("ip adresi", "alt ag", "alt ag maskesi", "subnet", "subnet mask", "cidr", "ipv4", "ipv6"),
     _b("""
        IPv4 adresi 32 bittir ve noktalı onluk yazılır (192.168.1.10). CIDR gösteriminde `/24`,
        adresin ilk 24 bitinin ağı, kalan 8 bitin cihazı (host) gösterdiğini söyler; maskesi
        255.255.255.0'dır. Bir /24 ağda 256 adres vardır: ilki ağ adresi (192.168.1.0), sonuncusu
        yayın adresi (192.168.1.255) olduğundan 254 cihaz adresi kalır. Genel kural: kullanılabilir
        cihaz sayısı = 2^(32 − önek) − 2 (/31 ve /32 özel durumdur).

        **Özel (private) aralıklar** (RFC 1918): 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16. Bu
        adresler internette yönlendirilmez, dışarı NAT ile çıkar. 127.0.0.1 makinenin kendisidir
        (loopback). Aynı alt ağdaki cihazlar doğrudan konuşur, başka ağa giden trafik varsayılan
        ağ geçidine (gateway, genelde modem) gider.

        **IPv6** 128 bittir ve onaltılık yazılır (2001:db8::1; `::` ardışık sıfır gruplarını
        kısaltır). IPv4 adres kıtlığını çözer; yerel ağlar standart olarak /64 alt ağ kullanır.

        İpucu: belirli bir ağın aralığını hesaplatmak için `192.168.1.10/24` gibi yazabilirsin.
        """)),

    ("port soket", "Port ve soket",
     ("port numarasi", "ag portu", "socket", "soket programlama", "localhost", "port dinleme",
      "acik port"),
     _b("""
        Port, aynı IP adresindeki farklı uygulamaları ayıran 16 bitlik numaradır (0-65535).
        0-1023 iyi bilinen portlardır (80 HTTP, 443 HTTPS, 22 SSH, 53 DNS), 1024-49151 kayıtlı,
        49152-65535 dinamik/geçici portlardır (istemci tarafında kullanılır). Soket, bir
        uygulamanın ağ uç noktasıdır; bir TCP bağlantısı dörtlüyle tanımlanır: kaynak IP:port,
        hedef IP:port. Sunucu bir portu `bind` + `listen` ile dinler, istemci `connect` eder.

        ```python
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", 8080))
        s.listen()
        conn, addr = s.accept()   # bir istemci bağlanana kadar bekler
        ```
        `127.0.0.1` (localhost) ile dinleyen sunucuya yalnızca aynı makineden, `0.0.0.0` ile
        dinleyene tüm ağ arayüzlerinden erişilir. Linux'ta 1024 altındaki portları dinlemek
        varsayılan olarak yönetici yetkisi ister. Hangi süreç hangi portta: Linux `ss -tlnp`,
        Windows `netstat -ano | findstr :8080`.

        **Tuzak:** "Address already in use" (EADDRINUSE) hatası, portun başka bir süreçte açık
        olduğunu gösterir; o süreci kapat ya da başka port seç.
        """)),

    ("dns", "DNS (alan adı sistemi)",
     ("dns", "alan adi sistemi", "domain name system", "dns kaydi", "nameserver", "a kaydi",
      "cname", "mx kaydi"),
     _b("""
        DNS, alan adlarını (`ornek.com`) IP adreslerine çeviren dağıtık ve hiyerarşik bir
        sistemdir. Çözümleme sırası: tarayıcı ve işletim sistemi önbelleği → çözümleyici
        (resolver; ISS'nin ya da 1.1.1.1, 8.8.8.8 gibi genel bir servis) → kök sunucular → TLD
        sunucusu (`.com`) → alan adının yetkili (authoritative) sunucusu. Her cevap TTL süresi
        kadar önbellekte kalır; bu yüzden DNS değişiklikleri her yere hemen yansımaz.

        **Kayıt tipleri:** A (IPv4), AAAA (IPv6), CNAME (başka bir ada takma ad), MX (e-posta
        sunucusu), TXT (doğrulama, SPF), NS (yetkili sunucular), SOA, SRV. DNS 53 numaralı portu
        kullanır; sorgular çoğunlukla UDP ile, büyük cevaplar ve bölge aktarımları TCP ile gider.

        **Hata ayıklama:** `nslookup ornek.com`, `dig ornek.com A +short`; Windows'ta yerel
        önbelleği `ipconfig /flushdns` temizler.

        **Tuzaklar:** alan adının kökünde (`ornek.com`) CNAME kullanılamaz, yalnızca alt adlarda
        (`www.ornek.com`) kullanılır. Sunucu taşırken TTL'i birkaç gün önceden düşürmezsen eski
        adres saatlerce önbelleklerde kalır.
        """)),

    ("dhcp", "DHCP",
     ("dhcp", "dhcp sunucusu", "dinamik ip", "statik ip", "sabit ip", "ip kiralama"),
     _b("""
        DHCP, ağa bağlanan cihaza IP adresini, alt ağ maskesini, varsayılan ağ geçidini ve DNS
        sunucularını otomatik veren protokoldür (UDP; sunucu 67, istemci 68). Akış dört adımdır
        (DORA): Discover (istemci yayınla sunucu arar) → Offer (sunucu adres önerir) → Request
        (istemci o adresi ister) → Acknowledge (sunucu onaylar). Adres süreli kiralanır (lease)
        ve süre dolmadan yenilenir. Evde DHCP sunucusu genelde modem/yönlendiricidir.

        **Statik IP:** sunucu, yazıcı, NAS ya da port yönlendirme yapılan cihazlar sabit adres
        ister. Çakışmayı önlemek için ya DHCP havuzunun dışından bir adres seç ya da modemde
        DHCP rezervasyonu yap (cihazın MAC adresine hep aynı IP).

        **Komutlar:** Windows `ipconfig /all`, `ipconfig /release` + `ipconfig /renew`; Linux
        `ip addr`, NetworkManager kullanan sistemlerde `nmcli`.

        **Tuzak:** cihaz 169.254.x.x ile başlayan bir adres aldıysa (link-local/APIPA) DHCP
        sunucusuna ulaşamamış demektir; kabloyu, Wi-Fi bağlantısını ve modemi kontrol et.
        """)),

    ("nat port yonlendirme", "NAT ve port yönlendirme",
     ("nat", "port yonlendirme", "port forwarding", "cgnat", "network address translation",
      "upnp", "modem port acma"),
     _b("""
        NAT (ağ adresi çevirisi), özel ağdaki birçok cihazın tek bir genel IP adresini
        paylaşmasını sağlar: yönlendirici giden bağlantıda kaynak adres/portu kendi genel
        adresiyle değiştirir, dönüş trafiğini bir tablo sayesinde doğru cihaza geri iletir. IPv4
        adres kıtlığının ana çaresidir; yan etkisi, dışarıdan içeriye kendiliğinden bağlantı
        açılamamasıdır.

        İçerideki bir sunucuya (oyun sunucusu, NAS, web) dışarıdan erişmek için **port
        yönlendirme** kurulur: modemde "dış port 25565 → 192.168.1.20:25565" gibi bir kural. UPnP,
        uygulamaların bu kuralı kendiliğinden açmasına izin verir; kolaydır ama güvenlik riski
        taşıyabilir.

        **CGNAT** (operatör düzeyinde NAT, 100.64.0.0/10 aralığı) varsa modemin WAN adresi genel
        değildir ve port yönlendirme işe yaramaz. Çözümler: operatörden genel/statik IP istemek,
        IPv6 kullanmak ya da tünel/relay hizmetleri. Modemin WAN adresi ile "IP adresim ne"
        sitelerinin gösterdiği adres farklıysa büyük olasılıkla CGNAT arkasındasın.

        **Tuzak:** port yönlendirilen cihazın IP'si DHCP ile değişirse kural boşa düşer; DHCP
        rezervasyonu yap.
        """)),

    ("vpn", "VPN (sanal özel ağ)",
     ("vpn", "sanal ozel ag", "virtual private network", "wireguard", "openvpn", "ipsec",
      "split tunnel"),
     _b("""
        VPN, iki nokta arasında internet üzerinden şifreli bir tünel kurar; trafiğin tünelden
        geçer ve karşı taraftaki ağın içindeymiş gibi görünürsün.

        **Kullanım:** şirket ağına uzaktan erişim, iki ofisi birbirine bağlama (site-to-site),
        güvenilmeyen Wi-Fi'da trafiği koruma, ticari VPN'lerle IP adresini gizleme. Tailscale ve
        ZeroTier gibi araçlar cihazların arasında eşler arası (mesh) VPN kurar.

        **Protokoller:** WireGuard (yeni, hızlı, küçük kod tabanı, UDP), OpenVPN (TLS tabanlı,
        esnek, UDP ya da TCP), IPsec/IKEv2 (işletim sistemlerinde yerleşik).

        **Sınırlar:** VPN sağlayıcısı trafiğinin meta verisini (ve şifresiz kısmını) görebilir,
        yani güveni internet servis sağlayıcısından VPN şirketine taşırsın. HTTPS içeriği zaten
        şifreler. VPN anonimlik garantisi vermez: çerezler, hesap girişleri ve tarayıcı parmak
        izi seni yine tanıtır.

        **Tuzaklar:** tam tünel (full tunnel) açıkken yerel ağdaki yazıcıya ya da NAS'a erişim
        kesilebilir, bölünmüş tünel (split tunnel) ayarına bak; DNS sorguları tünel dışından
        gidiyorsa (DNS sızıntısı) gezdiğin adresler görünür kalır.
        """)),

    ("ag sorun giderme", "Ağ sorunlarını giderme (ping, tracert, nslookup)",
     ("ag sorun giderme", "ag sorunu", "ping", "traceroute", "tracert", "netstat",
      "test netconnection", "internet baglantisi sorunu"),
     _b("""
        Ağ sorunlarını gidermenin en hızlı yolu, sorunu katmanlara bölüp aşağıdan yukarıya
        doğru tek tek elemektir:

        1. **Yerel ağ:** IP alındı mı? Windows `ipconfig /all`, Linux `ip addr`. 169.254.x.x
           görüyorsan DHCP'ye ulaşılamıyor.
        2. **Ağ geçidi ve internet:** önce `ping 192.168.1.1` (modem), sonra `ping 1.1.1.1`.
           Bazı sunucular ICMP'yi engeller; cevap gelmemesi her zaman kapalı demek değildir.
        3. **DNS:** `ping 1.1.1.1` çalışıyor ama `ping google.com` çalışmıyorsa sorun DNS'tedir:
           `nslookup google.com`.
        4. **Yol:** `tracert` (Windows) ya da `traceroute` (Linux, macOS) paketin hangi atlamada
           (hop) takıldığını gösterir.
        5. **Port:** sunucu ayakta ama servis cevap vermiyor mu? PowerShell
           `Test-NetConnection site.com -Port 443`, Linux `nc -zv site.com 443`.
        6. **Uygulama:** `curl -v https://site.com` TLS ve HTTP cevabını ayrıntılı gösterir.

        Kendi makinende dinlenen portları `netstat -ano` (Windows) ya da `ss -tlnp` (Linux) ile
        gör. Ping süresi milisaniye cinsinden gecikmedir; oyunlarda ve görüntülü görüşmede
        dalgalanma (jitter) ve paket kaybı da ortalama gecikme kadar önemlidir.
        """)),

    ("ssh", "SSH (Secure Shell)",
     ("ssh", "secure shell", "ssh anahtari", "ssh key", "ssh keygen", "openssh", "scp", "sftp"),
     _b("""
        SSH, uzak bir makineye şifreli bağlantı üzerinden komut satırı erişimi sağlayan
        protokoldür; varsayılan port 22/TCP. Parola yerine anahtar çifti önerilir: özel anahtar
        (private) sende kalır, açık anahtar (public) sunucudaki `~/.ssh/authorized_keys`
        dosyasına eklenir.

        ```bash
        ssh-keygen -t ed25519 -C "dizustu"
        ssh-copy-id kullanici@sunucu
        ssh kullanici@sunucu
        scp rapor.txt kullanici@sunucu:/tmp/
        ssh -L 8080:localhost:80 kullanici@sunucu   # yerel 8080 -> uzaktaki 80
        ```
        İlk bağlantıda sunucunun parmak izi `~/.ssh/known_hosts` dosyasına kaydedilir; sonradan
        değişirse SSH uyarır (sunucu yeniden kurulmuş ya da araya biri girmiş olabilir). Sık
        bağlandığın sunucular için `~/.ssh/config` dosyasına `Host` girdisi yaz. Dosya aktarımı
        için `scp` ya da `sftp` kullanılır. Sunucuda güvenlik için `PasswordAuthentication no`
        ve `PermitRootLogin no` ayarlarını düşün.

        **Tuzak:** özel anahtar dosyasının izinleri fazla açıksa (ör. 644) OpenSSH anahtarı
        reddeder; `chmod 600 ~/.ssh/id_ed25519`.
        """)),

    # ------------------------------------------------------------ altyapı / bulut
    ("kubernetes", "Kubernetes (k8s)",
     ("kubernetes", "k8s", "kubectl", "helm", "konteyner orkestrasyonu",
      "container orchestration", "kubernetes pod"),
     _b("""
        Kubernetes, konteynerleri çok sayıda sunucuya dağıtıp çalıştıran, ölçekleyen ve çökeni
        yeniden başlatan açık kaynak bir orkestrasyon sistemidir; Google kökenlidir, 2014'te
        duyuruldu ve bugün CNCF projesidir. Bildirimsel çalışır: istenen durumu YAML ile
        yazarsın, kontrol döngüleri gerçek durumu ona yaklaştırır.

        **Temel nesneler:** Pod (birlikte çalışan bir ya da birkaç konteyner, en küçük birim),
        Deployment (kopya sayısı ve sürüm güncellemesi), Service (pod'lara sabit ağ adresi ve
        yük dağıtımı), Ingress (HTTP yönlendirme), ConfigMap ve Secret (ayarlar), Namespace,
        PersistentVolume (kalıcı disk).

        ```bash
        kubectl apply -f uygulama.yaml
        kubectl get pods
        kubectl logs -f <pod-adi>
        kubectl scale deployment web --replicas=3
        ```
        Helm, Kubernetes için paket yöneticisidir. **Ne zaman:** çok servisli, yüksek
        erişilebilirlik isteyen sistemler. Tek sunucuda birkaç konteyner için Docker Compose
        yeterlidir; Kubernetes'in öğrenme ve işletme maliyeti yüksektir.

        **Tuzak:** Secret nesneleri varsayılan olarak yalnızca base64 ile kodlanır, şifrelenmez.
        """)),

    ("nginx ters vekil", "Nginx ve ters vekil (reverse proxy)",
     ("nginx", "ters vekil", "reverse proxy", "ters proxy", "vekil sunucu", "proxy sunucu",
      "forward proxy", "caddy"),
     _b("""
        Ters vekil (reverse proxy), istemcilerle arka uç sunucuları arasında durup istekleri
        onlara ileten sunucudur; istemci yalnızca vekili görür. Görevleri: TLS sonlandırma
        (HTTPS), yük dağıtımı, statik dosya sunma, sıkıştırma, önbellek, hız sınırlama ve tek
        alan adı altında birden çok servisi yönlendirme. İleri vekil (forward proxy) ise
        tersine, istemciler adına dışarı çıkar (kurum ağı, filtreleme). Nginx (2004, Igor
        Sysoev) olay güdümlü mimarisiyle çok sayıda bağlantıyı az bellekle taşır; alternatifler:
        Apache httpd, Caddy (otomatik HTTPS), HAProxy, Traefik.

        ```nginx
        server {
            listen 80;
            server_name ornek.com;
            location / {
                proxy_pass http://127.0.0.1:8000;
                proxy_set_header Host $host;
            }
        }
        ```
        Ayarı uygulamadan önce `nginx -t` ile test et, sonra `sudo systemctl reload nginx`.

        **Tuzak:** arka uç, istemcinin gerçek IP'si yerine vekilin adresini görür; vekilde
        `X-Forwarded-For` / `X-Real-IP` başlıklarını ilet, uygulamada bu başlıklara yalnızca
        güvendiğin vekilden geldiklerinde güven.
        """)),

    ("cdn", "CDN (içerik dağıtım ağı)",
     ("cdn", "icerik dagitim agi", "content delivery network", "edge sunucu", "cloudflare",
      "cloudfront"),
     _b("""
        CDN, statik içeriği (resim, CSS, JavaScript, video) dünyanın farklı yerlerindeki uç
        (edge) sunuculara kopyalar; kullanıcı içeriği kendisine en yakın sunucudan alır, gecikme
        düşer ve ana sunucu (origin) rahatlar. İlk istek origin'e gider, cevap uçta önbelleğe
        alınır; ne kadar tutulacağını `Cache-Control: max-age=...` gibi HTTP başlıkları belirler.
        Ek görevleri: DDoS koruması, TLS, sıkıştırma, görüntü optimizasyonu. Örnekler: Cloudflare,
        Akamai, Amazon CloudFront, Fastly.

        **Ne zaman:** kullanıcıların coğrafi olarak dağınık olduğu siteler, büyük statik dosyalar,
        ani trafik artışları.

        **Tuzaklar:** dosya değiştiğinde eski sürüm önbellekte kalır. Çözüm, dosya adına içerik
        özeti koymak (`app.3f9a1c.js`) ve uzun `max-age` vermek ya da önbelleği temizlemektir
        (purge). Kullanıcıya özel sayfaları (sepet, profil) yanlışlıkla önbelleğe almak veri
        sızıntısına yol açar; bunlar için `Cache-Control: private` ya da `no-store` kullan.
        """)),

    ("yuk dengeleyici", "Yük dengeleyici (load balancer)",
     ("load balancer", "yuk dengeleyici", "yuk dengeleme", "load balancing", "yuk dagitici",
      "sticky session", "haproxy"),
     _b("""
        Yük dengeleyici, gelen istekleri birden çok sunucuya dağıtır: toplam kapasite artar ve
        bir sunucu çökerse trafik diğerlerine gider. **Katman 4** dengeleyici yalnızca IP ve
        porta bakar (TCP/UDP; hızlı), **katman 7** dengeleyici HTTP isteğini okur ve URL, başlık
        ya da çereze göre yönlendirebilir.

        **Algoritmalar:** round robin (sırayla), ağırlıklı round robin, en az bağlantı (least
        connections), IP hash ya da tutarlı hash (aynı istemci aynı sunucuya). **Sağlık
        denetimi** (health check) cevap vermeyen sunucuyu havuzdan çıkarır, düzelince geri alır.
        Örnekler: Nginx, HAProxy, Envoy, AWS ELB/ALB, Kubernetes Service.

        **Oturum:** yapışkan oturum (sticky session), oturumu sunucu belleğinde tutan
        uygulamalarda gerekir ama yük dağılımını bozar ve sunucu düşünce oturum kaybolur. Daha
        iyisi sunucuları durumsuz yapıp oturumu Redis ya da veritabanında tutmaktır.

        **Tuzak:** yük dengeleyicinin kendisi tek hata noktası olabilir; yedekli kur (aktif-pasif
        çift, sanal IP) ya da bulut sağlayıcısının yönetilen dengeleyicisini kullan.
        """)),

    ("rate limiting", "API hız sınırlama (rate limiting)",
     ("rate limiting", "rate limit", "hiz sinirlama", "istek sinirlama", "token bucket",
      "leaky bucket", "throttling", "api limiti"),
     _b("""
        Hız sınırlama, bir istemcinin belirli sürede yapabileceği istek sayısını kısıtlar:
        kötüye kullanımı, kaba kuvvet (brute force) giriş denemelerini ve aşırı yükü önler,
        kaynakları adil paylaştırır. İstemci API anahtarı, kullanıcı kimliği ya da IP adresiyle
        tanınır.

        **Algoritmalar:** sabit pencere (dakikada 100; pencere sınırında kısa süreli çift patlama
        olabilir), kayan pencere (daha adil), token bucket (kova sabit hızla jetonla dolar,
        kapasitesi kadar ani patlamaya izin verir), leaky bucket (istekleri sabit hızla işler,
        trafiği düzler).

        ```python
        import time
        def izin_var_mi(r, kullanici, limit=100):   # r = redis.Redis(); sabit pencere
            k = f"rl:{kullanici}:{int(time.time() // 60)}"
            n = r.incr(k)
            r.expire(k, 60)
            return n <= limit                         # False ise 429 dön
        ```
        Sınır aşılınca HTTP **429 Too Many Requests** dön ve `Retry-After` başlığı ekle. Birden
        çok sunucu varsa sayaç ortak bir yerde (ör. Redis) tutulmalıdır.

        **İstemci tarafı:** 429 ya da 503 alınca hemen tekrar deneme; üstel geri çekilme
        (exponential backoff) ve rastgele sapma (jitter) ile bekleyip yeniden dene.
        """)),

    ("bulut bilisim", "Bulut bilişim: IaaS, PaaS, SaaS",
     ("bulut bilisim", "cloud computing", "iaas", "paas", "saas", "bulut servisleri", "aws",
      "azure"),
     _b("""
        Bulut bilişim, sunucu, depolama, veritabanı ve yazılımı ihtiyaç anında, internet
        üzerinden ve genelde kullandığın kadar öde modeliyle kiralamaktır. Hizmet modelleri,
        kimin neyi yönettiğine göre ayrılır:

        - **IaaS** (altyapı): sanal makine, disk, ağ kiralarsın; işletim sistemi ve üstü senin
          sorumluluğundadır. Ör. AWS EC2, Azure Virtual Machines, Google Compute Engine.
        - **PaaS** (platform): kodunu verirsin, sunucuyu ve çalışma ortamını sağlayıcı yönetir.
          Ör. Heroku, Google App Engine, Azure App Service.
        - **SaaS** (yazılım): hazır uygulamayı tarayıcıdan kullanırsın. Ör. Gmail, Microsoft
          365, Salesforce.

        Serverless/FaaS (ör. AWS Lambda) PaaS'tan bir adım ötedir. Dağıtım modelleri: genel
        (public), özel (private) ve hibrit bulut. **Artıları:** hızlı başlangıç, esnek ölçekleme,
        donanım yatırımı yok. **Riskler:** kontrolsüz fatura, sağlayıcıya bağımlılık (vendor
        lock-in), verinin hangi ülkede tutulduğu (KVKK gibi mevzuat).

        **Tuzak:** paylaşılan sorumluluk modeli; sağlayıcı altyapıyı korur, ama herkese açık
        bırakılmış bir depolama kovası ya da gevşek erişim (IAM) ayarı senin sorumluluğundadır.
        Denemelere başlamadan bütçe uyarısı kur.
        """)),

    ("serverless", "Serverless (sunucusuz) ve FaaS",
     ("serverless", "sunucusuz", "faas", "function as a service", "aws lambda",
      "cloud functions", "cold start", "soguk baslangic"),
     _b("""
        Serverless, sunucuların hâlâ var olduğu ama onları senin yönetmediğin modeldir: kodunu
        fonksiyon olarak yüklersin, sağlayıcı bir istek ya da olay geldikçe çalıştırır,
        otomatik ölçekler ve yalnızca çalışma süresi ve istek sayısı kadar ücret alır. Örnekler:
        AWS Lambda (2014), Azure Functions, Google Cloud Functions, Cloudflare Workers.
        Tetikleyiciler: HTTP isteği, kuyruk mesajı, dosya yükleme, zamanlayıcı.

        ```python
        def handler(event, context):   # AWS Lambda, Python
            ad = event.get("ad", "dünya")
            return {"statusCode": 200, "body": f"Merhaba {ad}"}
        ```
        **İyi olduğu yer:** düzensiz trafik, olay işleme, küçük API'ler, zamanlanmış işler.
        **Zayıf yanları:** soğuk başlangıç (cold start: uzun süre çağrılmamış fonksiyonun ilk
        isteği yavaştır), çalışma süresi sınırı (Lambda'da en fazla 15 dakika), durumsuzluk
        (yerel disk ve bellek kalıcı değildir, durumu veritabanında tut), yerelde test ve hata
        ayıklama zorluğu, sağlayıcıya bağımlılık.

        **Tuzak:** sürekli ve yüksek trafikte serverless, konteyner ya da sanal makineden
        pahalıya gelebilir; her fonksiyon örneği kendi veritabanı bağlantısını açarsa bağlantı
        sınırı hızla dolar (bağlantı havuzu ya da vekil kullan).
        """)),

    ("sanal makine konteyner", "Sanal makine ve konteyner farkı",
     ("sanal makine", "virtual machine", "hypervisor", "hipervizor", "sanallastirma",
      "virtualization", "virtualbox", "vmware"),
     _b("""
        Sanal makine (VM), bir hipervizör üzerinde donanımı taklit eder; her VM kendi tam
        işletim sistemini, çekirdeği dahil, çalıştırır. Tip 1 hipervizör doğrudan donanımda
        çalışır (VMware ESXi, Microsoft Hyper-V, KVM), tip 2 bir işletim sisteminin üstünde
        (VirtualBox, VMware Workstation). Konteyner ise çekirdeği ana makineyle paylaşır;
        süreçler Linux namespace'leri (yalıtım) ve cgroups (kaynak sınırı) ile ayrılır.

        | | Sanal makine | Konteyner |
        |---|---|---|
        | Açılış | saniyeler-dakikalar | genelde bir saniyenin altında |
        | Boyut | GB'lar | MB'lar |
        | Yalıtım | güçlü (ayrı çekirdek) | daha zayıf (ortak çekirdek) |
        | İşletim sistemi | herhangi biri | ana makinenin çekirdeğiyle uyumlu |

        Linux konteynerleri Windows ve macOS'ta çalışırken arka planda yine küçük bir Linux VM
        kullanılır (Docker Desktop, WSL 2). **Seçim:** farklı işletim sistemi, güçlü yalıtım,
        eski yazılım → VM; mikroservisler, CI, aynı ortamı her yerde çalıştırmak → konteyner.
        İkisi rakip değildir: bulutta konteynerler çoğunlukla VM'lerin içinde çalışır.
        """)),

    ("kod olarak altyapi", "Kod olarak altyapı (IaC): Terraform, Ansible",
     ("kod olarak altyapi", "infrastructure as code", "iac", "terraform", "opentofu",
      "ansible", "pulumi"),
     _b("""
        Kod olarak altyapı (Infrastructure as Code), sunucu, ağ, veritabanı ve DNS gibi
        kaynakları panelden tıklayarak değil, sürüm kontrolündeki metin dosyalarıyla
        tanımlamaktır: değişiklikler gözden geçirilebilir, ortamlar tekrar üretilebilir ve
        altyapı kendi kendini belgeler.

        **İki yaklaşım:** kaynak oluşturma (bildirimsel; istenen sonucu yazarsın, araç farkı
        hesaplar): Terraform/OpenTofu, AWS CloudFormation, Pulumi. Yapılandırma yönetimi (var
        olan makineleri ayarlar): Ansible (ajansız, SSH üzerinden YAML playbook), Chef, Puppet.

        ```bash
        terraform init     # sağlayıcı eklentilerini indirir
        terraform plan     # neyin değişeceğini gösterir
        terraform apply    # değişikliği uygular
        ```
        Terraform gerçek durumu bir **state** dosyasında tutar; ekipte bu dosya kilitlemeli uzak
        bir depoda (ör. S3) saklanmalıdır. HashiCorp 2023'te Terraform'un lisansını BSL'ye
        çevirince açık kaynak çatalı OpenTofu doğdu. İyi tanım idempotenttir: aynı tanımı iki kez
        uygulamak ikinci seferde hiçbir şey değiştirmez.

        **Tuzaklar:** konsoldan elle değişiklik yapmak (drift: kod ile gerçek ayrışır), state
        dosyasını git'e koymak (gizli bilgiler içerebilir), parolaları düz metin değişkenlerde
        tutmak.
        """)),

    # ------------------------------------------------------------ geliştirme ortamı
    ("ortam degiskenleri", "Ortam değişkenleri (environment variables)",
     ("ortam degiskeni", "ortam degiskenleri", "environment variable", "environment variables",
      "env dosyasi", "dotenv", "path degiskeni"),
     _b("""
        Ortam değişkenleri, işletim sisteminin her sürece verdiği ad=değer çiftleridir; alt
        süreçler ebeveynin değişkenlerinin bir kopyasını devralır. Ayarı koddan ayırmak için
        kullanılır: veritabanı adresi, API anahtarı, port, çalışma modu. `PATH`, yazdığın
        komutun aranacağı dizinlerin listesidir (Linux'ta `:`, Windows'ta `;` ile ayrılır).

        ```bash
        export PORT=8080        # bash: bu oturum ve alt süreçleri
        echo $PORT
        set PORT=8080           # Windows cmd
        $env:PORT = "8080"      # PowerShell
        ```
        Kodda okuma: Python `os.environ.get("PORT", "8000")`, Node.js `process.env.PORT`.
        Geliştirmede değişkenler çoğu zaman bir `.env` dosyasından yüklenir (python-dotenv,
        Node.js 20.6+ `--env-file`). Kalıcı yapmak için Linux'ta `~/.bashrc` ya da `~/.profile`,
        Windows'ta `setx` ya da Sistem Özellikleri kullanılır.

        **Tuzaklar:** `.env` dosyasını git'e ekleme (`.gitignore`'a yaz); değişkeni kalıcı olarak
        değiştirdikten sonra açık terminaller eski değeri görür, yenisini aç; değerler her zaman
        metindir, `"false"` boş olmadığı için Python ve JavaScript'te doğru (truthy) sayılır.
        """)),

    ("makefile cmake", "Makefile ve CMake",
     ("makefile", "cmake", "gnu make", "make komutu", "cmakelists", "build sistemi",
      "derleme sistemi"),
     _b("""
        Make, hedefleri (target) bağımlılıklarına göre yeniden üreten bir derleme aracıdır: bir
        dosya bağımlılıklarından eskiyse yalnızca o adımı yeniden çalıştırır. Kural biçimi
        `hedef: bağımlılıklar` ve altında **TAB** ile girintilenmiş komutlardır:

        ```make
        CC = gcc
        app: main.o util.o
        \t$(CC) -o app main.o util.o
        %.o: %.c
        \t$(CC) -c $< -o $@
        .PHONY: clean
        clean:
        \trm -f app *.o
        ```
        (`$@` hedefin adı, `$<` ilk bağımlılık.) CMake ise bir derleme sistemi üreticisidir:
        `CMakeLists.txt` dosyasından Makefile, Ninja ya da Visual Studio projesi üretir; böylece
        aynı proje Windows, Linux ve macOS'ta derlenir. Modern kullanım: `cmake -S . -B build`
        ve `cmake --build build`; hedef tabanlı yaz (`add_executable`, `target_link_libraries`,
        `target_include_directories`).

        **Tuzaklar:** Makefile'da girinti boşlukla yapılırsa "missing separator" hatası alırsın;
        dosya üretmeyen hedefleri `.PHONY` olarak işaretle; CMake'te kaynak dizininde değil,
        ayrı bir `build/` klasöründe derle.
        """)),

    ("paket yoneticileri", "Paket yöneticileri (npm, pip, cargo)",
     ("paket yoneticisi", "paket yoneticileri", "package manager", "bagimlilik yonetimi",
      "dependency management", "lock dosyasi", "lockfile", "kilit dosyasi"),
     _b("""
        Paket yöneticisi, kütüphaneleri bir depodan indirir, sürüm kısıtlarını çözer,
        bağımlılıkların bağımlılıklarını da kurar ve projeyi başka makinede aynen kurulabilir
        kılar.

        | Dil | Araç | Bildirim dosyası | Kilit dosyası |
        |---|---|---|---|
        | JavaScript | npm, pnpm, yarn | package.json | package-lock.json |
        | Python | pip (+ venv), Poetry, uv | requirements.txt, pyproject.toml | poetry.lock, uv.lock |
        | Rust | cargo | Cargo.toml | Cargo.lock |
        | Go | go mod | go.mod | go.sum |
        | PHP | Composer | composer.json | composer.lock |
        | C# | NuGet | .csproj | packages.lock.json (isteğe bağlı) |
        | Java | Maven, Gradle | pom.xml, build.gradle | genelde yok |

        Sistem düzeyinde: apt, dnf, pacman, Homebrew, winget, Chocolatey.

        **Kilit dosyası** her bağımlılığın tam sürümünü sabitler; uygulamalarda git'e ekle, CI'da
        `npm ci` gibi kilide sadık kurulum yap. Python'da her projeye ayrı sanal ortam aç
        (`python -m venv .venv`), sistem Python'una paket kurma.

        **Tuzak:** npm'deki `^1.2.3` aralığı 2.0.0'ı almaz ama 1.x içindeki daha yeni sürümleri
        alır; kilit dosyası yoksa iki makine farklı sürümler kurabilir.
        """)),

    ("yedekleme stratejisi", "Yedekleme stratejisi (3-2-1 kuralı)",
     ("yedekleme", "yedekleme stratejisi", "backup", "yedek alma", "3 2 1 kurali",
      "veri yedekleme", "artimli yedek", "felaket kurtarma"),
     _b("""
        Yedekleme, verinin silinme, donanım arızası, hırsızlık ya da fidye yazılımına karşı geri
        yüklenebilir kopyalarını düzenli olarak almaktır.

        **3-2-1 kuralı:** verinin en az **3** kopyası olsun, **2** farklı ortamda dursun (ör.
        harici disk + bulut/NAS) ve **1**'i başka bir fiziksel yerde (offsite) bulunsun. Fidye
        yazılımlarına karşı en az bir kopya çevrimdışı ya da değiştirilemez (immutable) olmalı.

        **Yedek türleri:** tam (full) her şeyi kopyalar; artımlı (incremental) yalnızca son
        yedekten beri değişenleri alır (hızlı ve küçük, ama geri yükleme zinciri uzar); fark
        (differential) son tam yedekten beri değişenleri alır. **RPO** (kabul edilebilir en fazla
        veri kaybı süresi) ve **RTO** (sistemin yeniden ayağa kalkma süresi) hedefleri yedek
        sıklığını ve yöntemini belirler.

        **Veritabanları:** çalışan veritabanının dosyalarını düz kopyalamak tutarsız yedek
        üretebilir; aracın kendi yöntemini kullan: `pg_dump`, `mysqldump --single-transaction`,
        SQLite `.backup` komutu.

        **Tuzaklar:** senkronizasyon (OneDrive, Dropbox) tek başına yedek değildir, silme ve
        bozulma da diğer cihazlara yayılır; RAID de yedek değildir. En önemli kural: geri
        yüklemeyi düzenli olarak dene, denenmemiş yedek yedek sayılmaz.
        """)),
]
