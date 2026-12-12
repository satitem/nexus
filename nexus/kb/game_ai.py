"""nexus/kb/game_ai.py — oyun/mobil geliştirme, 3B grafik, yapay zekâ ve güvenlik kartları.

Saf veri: yalnızca `CARDS` listesini tanımlar, hiçbir nexus modülünü import etmez.
Kart biçimi: `(konu_kimliği, başlık, anahtarlar, gövde)` — ayrıntı `nexus/kb/__init__.py` içinde.

Gövdeler okunaklı olsun diye kaynakta satır satır yazılır; `_md()` paragraf içindeki
yumuşak satır sonlarını tek boşluğa çevirir (web arayüzü her `\\n` karakterini `<br>` yapar).
Liste satırları, boş satırlar ve kod blokları olduğu gibi korunur.
"""

from __future__ import annotations

import re
import textwrap
from typing import List, Tuple

Card = Tuple[str, str, Tuple[str, ...], str]

_LIST_ITEM = re.compile(r"^(?:[-*] |\d+\. )")


def _md(body: str) -> str:
    """Girintiyi siler, paragraf içi satır sonlarını birleştirir (kod blokları hariç)."""
    out: List[str] = []
    in_code = False
    for raw in textwrap.dedent(body).strip().split("\n"):
        line = raw.rstrip()
        if line.lstrip().startswith("```"):
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue
        text = line.strip()
        if not text:
            out.append("")
        elif (out and out[-1] and not _LIST_ITEM.match(text)
              and not out[-1].lstrip().startswith("```")):
            out[-1] = out[-1] + " " + text
        else:
            out.append(text)
    return "\n".join(out)


def _card(topic: str, title: str, keys: Tuple[str, ...], body: str) -> Card:
    return (topic, title, keys, _md(body))


CARDS: List[Card] = [
    # ------------------------------------------------------------ mobil geliştirme
    _card("android gelistirme", "Android uygulama geliştirme",
          ("android gelistirme", "android uygulama", "android uygulamasi", "android studio",
           "jetpack compose", "android programlama", "android sdk", "apk dosyasi"),
          """
          **Android** uygulamaları resmî IDE olan **Android Studio** (IntelliJ tabanlı) ile
          yazılır. Google 2019'dan beri **Kotlin**'i öncelikli dil kabul eder; Java da
          desteklenir. Derleme sistemi Gradle'dır.

          **Yapı:** Uygulama bileşenleri Activity (ekran), Service (arka plan işi),
          BroadcastReceiver ve ContentProvider'dır; hepsi `AndroidManifest.xml` içinde
          bildirilir. Arayüz için modern yol bildirimsel **Jetpack Compose**, eski yol XML
          layout dosyalarıdır. Çıktı APK'dır; Google Play'e yeni uygulamalar AAB (Android App
          Bundle) olarak yüklenir.

          **İş akışı:** `New Project → Empty Activity` oluştur, emülatörde ya da USB hata
          ayıklaması açık telefonda çalıştır (telefon `adb devices` listesinde görünmeli).

          **Dikkat:** Ana (UI) iş parçacığında ağ veya disk işi yapma: ağ çağrısı
          `NetworkOnMainThreadException` fırlatır, uzun işler ANR ("uygulama yanıt vermiyor")
          uyarısına yol açar; coroutine (`viewModelScope.launch`) kullan. Kamera ve konum gibi
          tehlikeli izinler Android 6.0'dan beri çalışma anında ayrıca istenmelidir.
          """),

    _card("ios gelistirme", "iOS uygulama geliştirme",
          ("ios gelistirme", "ios uygulama", "ios uygulamasi", "iphone uygulamasi", "xcode",
           "swiftui", "uikit", "testflight"),
          """
          iOS uygulamaları Apple'ın IDE'si **Xcode** ile geliştirilir; Xcode yalnızca macOS'ta
          çalışır. Ana dil **Swift**'tir (2014), eski projelerde Objective-C de bulunur.

          **Arayüz:** Bildirimsel **SwiftUI** (2019) ya da olgun, emir kipli **UIKit**.
          Uygulama simülatörde veya kabloyla bağlı cihazda çalıştırılır. Kamera, konum gibi
          izinlerin açıklama metinleri `Info.plist` içinde yazılmalıdır; yazılmazsa uygulama
          izne eriştiği anda kapanır.

          **Dağıtım:** App Store ve TestFlight (beta) için yıllık ücretli Apple Developer
          Program üyeliği gerekir; ücretsiz Apple kimliğiyle yalnızca kendi cihazında, kısa
          süreli imzayla test edebilirsin. Her sürüm App Review incelemesinden geçer.

          **Dikkat:** Arayüz güncellemeleri ana iş parçacığında yapılmalıdır (`@MainActor`
          ya da `DispatchQueue.main.async`); ağır işi `async/await` ile arka plana al.
          Windows'ta iOS derlemesi yapılamaz; Flutter ve React Native gibi çapraz platform
          araçlar da son derleme ve imza için bir Mac (ya da bulut Mac hizmeti) ister.
          """),

    _card("flutter", "Flutter",
          ("flutter", "flutter widget", "flutter uygulamasi", "statefulwidget",
           "statelesswidget", "hot reload"),
          """
          **Flutter**, Google'ın açık kaynak arayüz çatısıdır (1.0 sürümü: Aralık 2018).
          **Dart** diliyle tek kod tabanından Android, iOS, web, Windows, macOS ve Linux
          uygulaması üretir.

          **Nasıl çalışır:** Platformun yerel bileşenlerini kullanmaz; her pikseli kendi
          çizim motoruyla (Skia, yeni sürümlerde Impeller) kendisi çizer, bu yüzden görünüm
          her platformda aynıdır. Arayüz iç içe **widget**'lardan kurulur: durumsuz
          `StatelessWidget` ve `setState` ile yeniden çizilen durumlu `StatefulWidget`.
          Geliştirirken *hot reload* değişikliği saniyeler içinde uygular; yayın sürümünde Dart
          kodu makine koduna (AOT) derlenir.

          **Ne zaman:** Tek ekip, çok platform, özel tasarımlı arayüz. Eksileri: uygulama
          boyutu yerel uygulamadan büyüktür, platforma özel API'ler için eklenti (plugin) ya
          da platform kanalı gerekir.

          **Başlangıç:** `flutter create uygulamam`, ardından klasörde `flutter run`. Kurulum
          sorunlarını `flutter doctor` listeler.

          **Dikkat:** `build()` sık çağrılır; içinde ağ isteği ya da ağır hesap yapma. Büyüyen
          uygulamada durumu Provider, Riverpod veya Bloc gibi bir yapıyla yönet.
          """),

    _card("react native", "React Native",
          ("react native", "reactnative", "expo go", "expo cli", "metro bundler"),
          """
          **React Native**, Meta'nın (Facebook) 2015'te açık kaynak yaptığı,
          **JavaScript/TypeScript ve React** ile Android ve iOS uygulaması yazmayı sağlayan
          çatıdır.

          **Nasıl çalışır:** `<View>`, `<Text>` gibi bileşenler gerçek yerel arayüz öğelerine
          (Android View, iOS UIView) dönüşür; uygulama mantığı bir JavaScript motorunda
          (varsayılan Hermes) çalışır. Yeni mimari (Fabric, TurboModules, JSI) JS ile yerel
          kod arasındaki eski asenkron köprünün yükünü azaltır. Kod değişiklikleri
          *Fast Refresh* ile anında görünür.

          **Ne zaman:** Ekip zaten React ve web biliyorsa, iş mantığını web ile paylaşmak
          istiyorsan. **Expo** ile Xcode veya Android Studio kurmadan başlanabilir:
          `npx create-expo-app uygulamam`, sonra telefondaki Expo Go ile QR kodu tara.

          **Flutter ile farkı:** React Native yerel bileşenleri kullanır ve platformun
          görünümüne uyar; Flutter her şeyi kendisi çizer ve her yerde aynı görünür.

          **Dikkat:** Uzun listelerde `ScrollView` yerine `FlatList` kullan; JS iş
          parçacığını ağır hesapla meşgul etmek dokunma tepkilerini ve animasyonları
          takılmaya uğratır.
          """),

    _card("mobil uygulama gelistirme", "Mobil uygulama geliştirme: yerel mi, çapraz platform mu?",
          ("mobil uygulama gelistirme", "mobil uygulama yapmak", "mobil uygulama nasil yapilir",
           "mobil uygulama yapma", "native mi cross platform", "cross platform uygulama",
           "capraz platform uygulama", "hibrit uygulama"),
          """
          Mobil uygulama yapmanın üç ana yolu vardır:

          - **Yerel (native):** Android'de Kotlin + Android Studio, iOS'ta Swift + Xcode.
            En iyi performans ve yeni platform özelliklerine ilk gün erişim; ama iki ayrı kod
            tabanı.
          - **Çapraz platform:** Flutter (Dart, arayüzü kendisi çizer) veya React Native
            (JS/TS, yerel bileşenler). Tek kod tabanı, çoğu uygulama için yeterli performans.
          - **Web tabanlı:** PWA ya da Capacitor/Ionic gibi bir kabuk içinde web uygulaması.
            Web bilgisi yeter; cihaz özelliklerine erişim ve akıcılık daha sınırlıdır.

          **Seçim:** Oyun yapacaksan Unity veya Godot gibi bir oyun motoru kullan. Yoğun
          grafik, sensör, AR ya da platforma özgü deneyim gerekiyorsa yerel geliştir. Küçük
          ekip, iki platform ve standart arayüz için Flutter veya React Native iyi bir
          başlangıçtır. İçerik ağırlıklıysa ve mağaza şart değilse PWA yeterlidir.

          **Dikkat:** Hangi yolu seçersen seç, iOS sürümü sonunda bir Mac'te (veya bulut Mac
          hizmetinde) derlenip imzalanır. Google Play geliştirici hesabı bir kerelik, Apple
          Developer Program üyeliği yıllık ücretlidir.
          """),

    # ------------------------------------------------------------ oyun motorları
    _card("oyun motoru secimi", "Oyun motoru seçimi",
          ("oyun motoru", "oyun motoru secimi", "hangi oyun motoru", "hangi oyun motorunu",
           "oyun motorlari", "en iyi oyun motoru", "oyun motoru karsilastirma"),
          """
          **Oyun motoru**; çizim (render), fizik, ses, girdi, sahne düzenleyici ve farklı
          platformlara dışa aktarma gibi ortak işleri hazır veren yazılımdır. Sıfırdan motor
          yazmak çok öğreticidir ama bir oyunu bitirmeyi çok uzatır.

          - **Unity** (C#): 2B ve 3B, mobilde çok yaygın; dev varlık mağazası ve kaynak bolluğu.
          - **Unreal Engine** (C++ ve Blueprint): üst düzey 3B grafik, büyük ekipler; güçlü
            donanım ister.
          - **Godot** (GDScript, C#): ücretsiz, açık kaynak (MIT), hafif; 2B'de çok güçlü.
          - **GameMaker**: 2B odaklı, hızlı prototip.
          - **Roblox Studio** (Luau): hazır sunucu, çok oyunculu altyapı ve oyuncu kitlesi.
          - **Tarayıcı:** Phaser (2B), three.js ve Babylon.js (3B) ile JavaScript.

          **Kaba kural:** Öğrenmek ve 2B için Godot; mobil oyun ve geniş iş ilanı için Unity;
          gerçekçi 3B için Unreal; hızlıca oyuncuya ulaşmak için Roblox.

          **Dikkat:** En iyi motor, oyununu bitirmeni sağlayandır. İlk projeyi küçük tut
          (bir ekranlık bir oyun), motor değiştirmek yerine bitirmeye odaklan.
          """),

    _card("unity", "Unity",
          ("unity", "unity3d", "unity engine", "unity motoru", "unity oyun motoru",
           "monobehaviour", "unity editor"),
          """
          **Unity**, Unity Technologies'in 2005'te çıkardığı 2B/3B oyun motorudur; betik dili
          **C#**'tır. Mobil oyunların büyük kısmı ve pek çok bağımsız oyun Unity ile yapılır;
          20'den fazla platforma derleme yapar.

          **Yapı:** Sahnede (Scene) **GameObject**'ler ve onlara takılan **Component**'ler
          (Transform, Rigidbody, Collider, kendi betiklerin) bulunur. Betikler
          `MonoBehaviour`'dan türer; yaşam döngüsü `Awake` → `OnEnable` → `Start`, sonra her
          karede `Update` ve `LateUpdate`, sabit aralıkla (varsayılan 0,02 sn) `FixedUpdate`.
          Tekrar kullanılan nesneler **Prefab** olarak saklanır. Render hatları: URP (hafif,
          mobil) ve HDRP (yüksek kalite).

          ```csharp
          public class Spinner : MonoBehaviour {
              public float speed = 90f;   // derece/saniye
              void Update() => transform.Rotate(0f, speed * Time.deltaTime, 0f);
          }
          ```

          **Dikkat:** `GetComponent` ve `Find` çağrılarını `Update` içinde yapma, `Awake`'te
          bir kez alıp sakla. Fiziksel kuvvetleri `FixedUpdate`'te uygula. Yok edilmiş bir
          nesneye erişmek `MissingReferenceException` verir.
          """),

    _card("unreal engine", "Unreal Engine",
          ("unreal engine", "unreal", "ue5", "ue4", "unreal motoru", "unreal oyun motoru",
           "unreal blueprint", "blueprint sistemi"),
          """
          **Unreal Engine**, Epic Games'in oyun motorudur; ilk kez 1998'de *Unreal* oyunuyla
          çıktı, güncel ana sürüm **UE5**'tir (2022). Fortnite gibi büyük oyunlarda, film ve
          mimari görselleştirmede kullanılır.

          **Programlama:** Oyun mantığı **C++** ile ya da düğümleri bağlayarak çalışan görsel
          **Blueprint** sistemiyle yazılır; çoğu ekip ikisini birlikte kullanır. Temel
          kavramlar: Level, Actor (sahnedeki nesne), Component, Pawn ve Character (kontrol
          edilen varlık), PlayerController, GameMode.

          **Öne çıkanlar:** Nanite (çok yüksek poligonlu sanallaştırılmış geometri), Lumen
          (dinamik global aydınlatma), Chaos fizik motoru, MetaHuman. Kaynak kodu, Epic hesabı
          GitHub'a bağlanınca erişilebilir.

          **Ne zaman / eksi:** Gerçekçi 3B ve büyük projelerde güçlüdür; editör güçlü bir
          ekran kartı, bol RAM ve disk ister, küçük 2B oyunlar için ağırdır. Lisans: oyun
          başına brüt gelirin 1 milyon doları aşan kısmından %5 telif (şartlar değişebilir,
          güncelini kontrol et).

          **Dikkat:** Her karede çalışan `Tick` içine ağır iş koyma. `UObject` işaretçilerini
          `UPROPERTY()` ile işaretlemezsen çöp toplayıcı nesneyi silebilir ve işaretçi boşa
          düşer.
          """),

    _card("godot", "Godot",
          ("godot", "godot engine", "godot motoru", "godot oyun motoru", "godot 4",
           "gdextension"),
          """
          **Godot**, tamamen ücretsiz ve **MIT lisanslı** açık kaynak bir oyun motorudur
          (2014'te açık kaynak oldu, 4.0 sürümü 2023'te çıktı). Telif ya da abonelik yoktur,
          editör küçüktür ve hızlı açılır.

          **Yapı:** Her şey **düğüm (node)** ağaçlarından oluşan **sahnelerdir**; bir sahne
          başka bir sahnenin içine örnek (instance) olarak eklenebilir. Düğümler birbirine
          **sinyallerle** haber verir. Diller: Python'a benzeyen **GDScript**, C# (.NET) ve
          GDExtension ile C++.

          ```gdscript
          extends Sprite2D
          @export var speed := 200.0
          func _process(delta):
              position.x += speed * delta
          ```

          `_ready()` düğüm sahneye girince bir kez, `_process(delta)` her karede,
          `_physics_process(delta)` sabit fizik adımında (varsayılan saniyede 60) çalışır.

          **Ne zaman:** 2B oyunlarda çok güçlü ve öğrenmesi kolay; büyük bütçeli 3B projelerde
          Unreal kadar olgun değil. Konsollara dışa aktarma resmî olarak değil, üçüncü taraf
          firmalar aracılığıyla yapılır.

          **Dikkat:** Godot 3 ile 4 arasında API çok değişti (`KinematicBody2D` →
          `CharacterBody2D`, `export` → `@export`); öğreticinin sürümünü kontrol et.
          """),

    _card("roblox studio", "Roblox Studio",
          ("roblox studio", "roblox nedir", "roblox gelistirme", "roblox gelistirici",
           "roblox oyun yapma", "roblox oyunu yapmak", "roblox oyun gelistirme", "remoteevent"),
          """
          **Roblox Studio**, Roblox platformu için oyun ("deneyim") yapılan ücretsiz
          editördür. Betik dili **Luau**: Lua 5.1'den türetilmiş, kademeli tip denetimi ve
          performans iyileştirmeleri eklenmiş bir dildir. Sunucu, çok oyunculu altyapı ve
          yayınlama hazır gelir.

          **Yapı:** Oyun bir nesne ağacıdır: `Workspace` (3B dünya), `Players`,
          `ReplicatedStorage` (paylaşılan), `ServerScriptService` (sunucu kodu),
          `StarterPlayer` ve `StarterGui`. Üç betik türü vardır: `Script` (sunucuda),
          `LocalScript` (oyuncunun cihazında), `ModuleScript` (paylaşılan modül).

          **İstemci–sunucu:** İstemcide yapılan değişiklik sunucuya yansımaz; iletişim
          `RemoteEvent` ve `RemoteFunction` ile kurulur. İstemciden gelen her veriyi sunucuda
          doğrula, yoksa oyun hileye açık olur. Kalıcı veri `DataStoreService` ile saklanır.

          ```lua
          local Players = game:GetService("Players")
          Players.PlayerAdded:Connect(function(player)
              print(player.Name .. " oyuna katıldı")
          end)
          ```

          **Dikkat:** Eski `wait()` yerine `task.wait()` kullan; içinde bekleme olmayan
          sonsuz döngü oyunu dondurur.
          """),

    # ------------------------------------------------------------ oyun programlama
    _card("oyun dongusu", "Oyun döngüsü (game loop)",
          ("oyun dongusu", "oyun dongusunu", "game loop", "fixed timestep", "sabit zaman adimi"),
          """
          **Oyun döngüsü**, oyun açık kaldığı sürece her karede tekrarlanan ana döngüdür:
          **girdiyi oku → dünyayı güncelle → çiz**. 60 FPS hedefinde bir kareye yaklaşık
          16,7 ms düşer.

          **Sabit zaman adımı:** Fizik ve oyun mantığı değişken kare süresiyle güncellenirse
          sonuç makineden makineye değişir. Yaygın çözüm, geçen süreyi biriktirip mantığı
          sabit adımlarla çalıştırmak, çizimi ise serbest bırakmaktır:

          ```python
          acc = 0.0
          while running:
              acc += min(elapsed(), 0.25)   # geçen süre (sn), aşırı sıçramayı kes
              handle_input()
              while acc >= STEP:            # örn. STEP = 1 / 60
                  update(STEP); acc -= STEP
              render(acc / STEP)            # kalan oranla ara değer (interpolasyon)
          ```

          **Motorlarda:** Unity `Update` + `FixedUpdate`, Godot `_process` +
          `_physics_process`, tarayıcıda `requestAnimationFrame`.

          **Dikkat:** Bir kare çok uzun sürerse biriken süre büyür ve oyun her karede daha çok
          güncelleme yapmaya çalışarak iyice yavaşlar ("ölüm sarmalı"); bu yüzden biriken
          süreye üst sınır konur.
          """),

    _card("delta time", "Delta time (kare süresi)",
          ("delta time", "deltatime", "time deltatime", "delta zaman", "delta zamani",
           "kare hizindan bagimsiz", "frame rate independent"),
          """
          **Delta time (Δt, dt)**, bir önceki kareden bu yana geçen süredir. Hareketi kare
          sayısına değil süreye bağlamak için kullanılır: `konum += hız * dt`. Böylece nesne
          30 FPS'te de 144 FPS'te de saniyede aynı yolu alır.

          **Örnek:** Hız saniyede 5 birim olsun. 60 FPS'te dt ≈ 0,0167 sn ve kare başına
          ≈ 0,083 birim; 30 FPS'te dt ≈ 0,0333 sn ve kare başına ≈ 0,167 birim. İki durumda da
          toplam saniyede 5 birimdir.

          **Motorlarda:** Unity `Time.deltaTime`, Godot `_process(delta)`, Unreal
          `Tick(float DeltaSeconds)`; JavaScript'te `requestAnimationFrame` zaman damgalarının
          farkı (milisaniye cinsinden!).

          **Dikkat:**
          - Fizik motoruna hız (velocity) veriyorsan onu dt ile çarpma; motor değeri zaten
            saniye başına hız olarak işler.
          - `a = lerp(a, b, 0.1)` kare hızına bağlıdır; bağımsız sürümü
            `a = lerp(a, b, 1 - exp(-k * dt))`.
          - Pencere sürüklenince ya da duraklatmadan dönünce dt çok büyür; üst sınır koy
            (örn. `dt = min(dt, 0.1)`).
          """),

    _card("fizik motoru", "Fizik motoru ve çarpışma algılama",
          ("fizik motoru", "physics engine", "carpisma algilama", "carpisma tespiti",
           "collision detection", "rigidbody", "hitbox", "aabb"),
          """
          **Fizik motoru**, nesnelerin kütle, hız, kuvvet ve çarpışmalarını her adımda sayısal
          olarak hesaplar. Bir adımda kuvvetler hıza, hız konuma işlenir (çoğunlukla yarı
          örtük Euler yöntemiyle), ardından çarpışmalar bulunup çözülür.

          **Çarpışma algılama iki aşamalıdır:**
          - **Geniş faz (broad phase):** Kaba kutular (AABB), uzamsal ızgara ya da BVH ağacıyla
            çarpışabilecek çiftleri hızlıca ayıklar; her çifti tek tek denemek O(n²) olurdu.
          - **Dar faz (narrow phase):** Aday çiftleri kesin şekillerle sınar (SAT, GJK); temas
            noktası ve iç içe geçme derinliği bulunur, nesneler itmeyle (impulse) ayrılır.

          İki AABB'nin çakışma testi: `a.min.x <= b.max.x and a.max.x >= b.min.x` (y ve z
          eksenleri için de aynısı).

          **Motorlar:** Box2D (2B), PhysX (Unity'nin 3B fiziği), Chaos (Unreal 5), Bullet,
          Jolt; Godot'un da kendi fizik motoru vardır.

          **Dikkat:** Çok hızlı nesneler tek adımda ince bir duvarın içinden geçebilir
          (*tunneling*); sürekli çarpışma algılamayı (CCD) aç veya adımı küçült. Çarpışma için
          detaylı görsel mesh yerine kutu, küre, kapsül gibi basit şekiller kullan.
          """),

    _card("sprite tilemap", "Sprite ve tilemap",
          ("sprite sheet", "sprite nedir", "sprite animasyonu", "sprite atlas", "tilemap",
           "tile map", "karo haritasi", "tileset"),
          """
          **Sprite**, 2B oyunlarda karakter, mermi veya eşya gibi tek bir görüntüdür.
          Animasyon kareleri tek bir **sprite sheet** (atlas) dokusunda yan yana tutulur ve
          sırayla gösterilir; tek doku kullanmak çizim çağrısı (draw call) sayısını da azaltır.

          **Tilemap**, dünyayı eşit boyutlu karolardan (tile; örn. 16×16 veya 32×32 piksel)
          kurar. Harita, her hücrede hangi karonun olduğunu tutan bir sayı ızgarasıdır: az
          bellek harcar, seviye tasarımını ve katı karolarla çarpışmayı kolaylaştırır. Araçlar:
          Tiled, Unity Tilemap, Godot TileMap/TileMapLayer.

          ```python
          TILE = 32
          level = ["#####", "#..@#", "#####"]
          for y, row in enumerate(level):
              for x, ch in enumerate(row):
                  draw(tiles[ch], x * TILE, y * TILE)   # sembole karşılık gelen karo
          ```

          **Dikkat:** Piksel sanatında doku filtresini *nearest/point* yap, yoksa görüntü
          bulanıklaşır. Atlastaki karolar arasında renk taşmasını (*bleeding*) önlemek için
          kenar boşluğu (padding) bırak ve kamerayı tam piksel konumlarına hizala.
          """),

    # ------------------------------------------------------------ 3B grafik
    _card("shader", "Shader (gölgelendirici)",
          ("shader", "shaderlar", "golgelendirici", "vertex shader", "fragment shader",
           "pixel shader", "glsl", "hlsl"),
          """
          **Shader**, ekran kartında (GPU) binlerce kopya hâlinde paralel çalışan küçük bir
          programdır. Grafik hattında iki temel tür vardır:

          - **Vertex shader:** Her köşe (vertex) için bir kez çalışır; köşeyi model uzayından
            kırpma (clip) uzayına dönüştürür, normal ve UV gibi verileri sonraki aşamaya aktarır.
          - **Fragment (pixel) shader:** Üçgenin kapladığı her piksel parçası için çalışır ve
            rengini hesaplar: doku okuma, ışıklandırma, efektler.

          Ayrıca geometry, tessellation ve genel amaçlı hesap için **compute shader** vardır.
          Diller: GLSL (OpenGL, WebGL; Vulkan için SPIR-V'ye derlenir), HLSL (DirectX, Unity),
          MSL (Metal), WGSL (WebGPU); Godot'un GLSL'ye benzeyen kendi dili vardır.

          ```glsl
          precision mediump float;
          uniform float uTime;
          varying vec2 vUv;
          void main() {
              gl_FragColor = vec4(vUv, 0.5 + 0.5 * sin(uTime), 1.0);
          }
          ```

          **Dikkat:** Fragment shader her piksel için çalıştığından küçük bir pahalı işlem bile
          milyonlarca kez tekrarlanır; dallanmayı (`if`) ve gereksiz doku okumalarını azalt,
          mobilde sayı hassasiyetine (`mediump`) dikkat et.
          """),

    _card("mesh vertex poligon", "Mesh, vertex ve poligon",
          ("mesh nedir", "3d mesh", "polygon mesh", "mesh modeli", "vertex", "poligon sayisi",
           "low poly", "ucgen ag"),
          """
          **Mesh (ağ)**, 3B bir nesnenin yüzeyini tanımlayan geometridir. **Vertex** (köşe
          noktası; konumun yanında çoğu zaman normal, UV ve renk taşır), **edge** (kenar) ve
          **face/poligon** (yüz) öğelerinden oluşur. GPU'lar yüzeyleri üçgenlerle çizer; dörtgen
          (quad) ve diğer çokgenler çizimden önce üçgenlere bölünür.

          **Saklama:** Köşeler bir diziye, üçgenler ise bu diziye işaret eden indekslere
          (index buffer) yazılır; böylece paylaşılan köşe tekrar saklanmaz. Üçgen köşelerinin
          sırası (*winding*, çoğunlukla saat yönünün tersi) yüzün önünü belirler; arka yüzler
          çizilmeyebilir (backface culling).

          **Örnek:** Bir küpün 8 köşe konumu, 6 yüzü ve 12 üçgeni vardır. Ama her yüz kendi
          normalini ve UV'sini istediği için küp GPU'ya genellikle 24 vertex olarak gönderilir.

          **Ne zaman:** *Low poly* (az poligonlu) modeller mobil ve stilize oyunlar için
          hızlıdır; *high poly* model ise ayrıntıyı normal map dokusuna aktarmak (bake) için
          kullanılır.

          **Dikkat:** Kapalı olmayan (non-manifold) ya da yönü ters çevrilmiş üçgenler
          gölgelendirme hatalarına ve 3B baskıda dilimleme sorunlarına yol açar.
          """),

    _card("doku uv", "Doku (texture) ve UV haritalama",
          ("texture", "texturing", "doku haritasi", "doku kaplama", "uv haritalama",
           "uv mapping", "uv unwrap", "mipmap"),
          """
          **Texture (doku)**, yüzeye kaplanan görüntüdür; en küçük birimine *texel* denir. Her
          köşenin görüntünün neresine denk geldiğini **UV koordinatları** söyler: U yatay, V
          dikey eksendir ve değerler genellikle 0–1 aralığındadır. Modelin yüzeyini düz bir
          kâğıt gibi açma işlemine **UV açma (unwrap)**, kesilen kenarlara *dikiş (seam)* denir.

          **Nasıl kullanılır:** Fragment shader UV'ye göre dokudan renk okur (örnekleme).
          Filtreleme: nearest (keskin, piksel sanatı), bilinear, trilinear, anisotropic.
          **Mipmap**, dokunun boyutu yarı yarıya küçülen kopyalarıdır; uzaktaki yüzeylerde
          titremeyi önler ve yaklaşık %33 ek bellek harcar. Kenar davranışı *repeat* (döşe)
          ya da *clamp* (kenarda sabitle) olur.

          **PBR doku seti:** base color (albedo), normal, roughness, metallic, ambient
          occlusion.

          **Dikkat:** V ekseninin başlangıcı araçlara göre değişir (OpenGL'de sol alt köşe,
          DirectX ve glTF'de sol üst köşe); doku ters görünüyorsa `v = 1 - v` uygula. Eski
          donanım ve WebGL 1, mipmap ve döşeme için 2'nin kuvveti boyutlar (256, 512, 1024)
          ister.
          """),

    _card("normal vektoru", "Normal vektörü",
          ("normal vektoru", "normal vektor", "normal vektorleri", "normal vector",
           "yuzey normali", "vertex normal", "normal map", "normal haritasi"),
          """
          **Normal vektörü**, bir yüzeye dik (90°) olan ve genellikle uzunluğu 1'e
          normalize edilen vektördür. 3B grafikte yüzeyin ışığa nasıl tepki vereceğini belirler.

          **Hesap:** Köşeleri A, B, C olan üçgenin normali çapraz çarpımla bulunur:
          `N = normalize((B - A) × (C - A))`. Köşe sırası (winding) ters olursa normal de ters
          yöne bakar.

          **Işıklandırma:** Basit dağınık (Lambert) ışık `parlaklık = max(0, N · L)` ile
          hesaplanır (L: yüzeyden ışığa doğru birim vektör). Her yüzün kendi normalini
          kullanmak köşeli (*flat*), komşu yüz normallerinin ortalamasını köşe normali yapmak
          yumuşak (*smooth*) görünüm verir.

          **Normal map:** Normal yönlerini RGB renk olarak saklayan dokudur (tanjant uzayında
          baskın renk mor-mavidir). Az poligonlu modele geometri eklemeden ayrıntı görünümü
          kazandırır.

          **Dikkat:** Ters dönmüş normaller yüzü siyah ya da görünmez yapar (Blender'da Edit
          Mode'da `Shift+N` ile dışa doğru yeniden hesapla). Model eksenlere göre farklı
          oranlarda ölçeklenirse normaller model matrisiyle değil, matrisin tersinin devriğiyle
          (inverse transpose) dönüştürülmelidir.
          """),

    _card("rasterlestirme isin izleme", "Rasterleştirme ve ışın izleme (ray tracing)",
          ("rasterization", "rasterizasyon", "rasterlestirme", "ray tracing", "raytracing",
           "isin izleme", "path tracing", "isin takibi"),
          """
          3B sahneyi görüntüye çevirmenin iki temel yolu vardır.

          **Rasterleştirme (rasterization):** Her üçgen ekrana izdüşürülür ve kapladığı
          piksellere bölünür; derinlik tamponu (z-buffer) hangi yüzeyin önde olduğunu seçer.
          Çok hızlıdır ve gerçek zamanlı oyunların temelidir. Gölge, yansıma ve dolaylı ışık
          ise yaklaşık tekniklerle (gölge haritası, ekran uzayı yansıması, önceden hesaplanmış
          ışık) taklit edilir.

          **Işın izleme (ray tracing):** Kameradan her piksel için ışın gönderilir ve çarptığı
          yüzey bulunur; oradan gölge, yansıma ve kırılma için yeni ışınlar atılır. Fiziksel
          olarak doğru sonuç verir ama pahalıdır; sahne BVH gibi hızlandırma yapılarıyla
          aranır. **Path tracing**, ışığın tüm sekmelerini rastgele örnekleyen (Monte Carlo)
          türüdür; az örnekle gürültülü olduğundan gürültü giderici (denoiser) kullanılır.

          **Günümüzde:** Oyunlar karma yaklaşım kullanır: temel görüntü rasterleştirmeyle,
          yansıma ve gölge gibi kısımlar donanım hızlandırmalı ışın izlemeyle (DXR, Vulkan Ray
          Tracing; NVIDIA RTX kartlarında 2018'den beri) çizilir. Blender'da Eevee
          rasterleştirme tabanlı, Cycles ise bir path tracer'dır.

          **Dikkat:** Işın izleme açıkken FPS düşüşü normaldir; bu yüzden DLSS ve FSR gibi
          çözünürlük yükseltme teknikleriyle birlikte kullanılır.
          """),

    _card("grafik apileri", "Grafik API'leri: OpenGL, Vulkan, DirectX ve Metal",
          ("opengl", "vulkan", "directx", "direct3d", "dx12", "grafik api", "grafik apisi",
           "metal api"),
          """
          Bunlar uygulamanın ekran kartına çizim ve hesap komutları göndermesini sağlayan
          **grafik API**'leridir; oyun motorları bunların üzerinde çalışır.

          - **OpenGL** (1992; önce SGI, bugün Khronos Group): Çapraz platform, öğrenmesi
            görece kolay, işin çoğunu sürücü üstlenir. Son ana sürümü 4.6'dır (2017). Mobil
            türevi OpenGL ES, tarayıcıdaki WebGL de ona dayanır.
          - **Vulkan** (2016; Khronos): Düşük seviyeli ve açık (explicit); bellek,
            senkronizasyon ve komut tamponlarını sen yönetirsin. Çok çekirdekli işlemcilerden
            iyi yararlanır, ama ekrana tek bir üçgen çizmek bile yüzlerce satır kod ister.
          - **DirectX / Direct3D** (Microsoft): Windows ve Xbox. D3D11 daha yüksek seviyeli,
            D3D12 (2015) ise Vulkan gibi düşük seviyelidir.
          - **Metal** (Apple, 2014): iOS ve macOS'un yerel API'si; Apple, macOS'ta OpenGL'i
            2018'de kullanımdan kaldırılmış (deprecated) ilan etti.

          **Ne seçmeli:** Oyun yapmak istiyorsan bir motor kullan, API'yi motor halleder.
          Grafik programlamayı öğrenmek için OpenGL ya da WebGL ile başla; tam kontrol ve
          performans gerektiğinde Vulkan veya D3D12.

          **Dikkat:** OpenGL bir durum makinesidir: bağlı (bind) bırakılan doku ya da tampon
          sonraki çizimleri de etkiler; beklenmedik görüntüde önce bağlama sırasını kontrol et.
          """),

    _card("webgl threejs", "WebGL ve three.js",
          ("webgl", "three js", "threejs", "webgpu", "babylon js", "babylonjs"),
          """
          **WebGL**, tarayıcıda eklentisiz GPU çizimi sağlayan JavaScript API'sidir: WebGL 1
          OpenGL ES 2.0'a, WebGL 2 ise OpenGL ES 3.0'a dayanır ve `<canvas>` üzerine çizer.
          Ham WebGL'de shader, tampon ve matris işleri elle yapılır; bu yüzden çoğu proje bir
          kütüphane kullanır.

          **three.js** (Ricardo Cabello, 2010) en yaygın 3B kütüphanesidir: sahne, kamera,
          çizici (renderer), geometri + malzeme = Mesh, ışıklar ve glTF yükleyici. Alternatif:
          Babylon.js. Yeni nesil tarayıcı API'si **WebGPU**'dur (Chrome'da 2023'ten beri).

          ```js
          const scene = new THREE.Scene();
          const camera = new THREE.PerspectiveCamera(60, innerWidth / innerHeight, 0.1, 100);
          const renderer = new THREE.WebGLRenderer({ antialias: true });
          renderer.setSize(innerWidth, innerHeight); document.body.appendChild(renderer.domElement);
          const cube = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshNormalMaterial());
          scene.add(cube); camera.position.z = 3;
          renderer.setAnimationLoop(() => { cube.rotation.y += 0.01; renderer.render(scene, camera); });
          ```

          **Dikkat:** Sayfayı `file://` ile açınca doku ve model yüklemeleri tarayıcı
          güvenliğine (CORS) takılır; yerel bir sunucu kullan: `python -m http.server`.
          """),

    _card("blender", "Blender",
          ("blender", "blender 3d", "blender programi", "blender yazilimi",
           "blender modelleme", "blender python", "bpy", "blender kisayollari"),
          """
          **Blender**, ücretsiz ve açık kaynak (GPL) bir 3B yazılımıdır; Blender Foundation
          tarafından geliştirilir. Modelleme, heykel (sculpt), UV ve doku boyama, iskelet (rig)
          ve animasyon, simülasyon, Geometry Nodes, kompozit ve video kurgu tek programdadır.
          Render motorları: gerçekçi path tracer **Cycles** ve gerçek zamanlı **Eevee**.

          **Temel kısayollar:** `Tab` Object/Edit Mode, `G` taşı, `R` döndür, `S` ölçekle
          (ardından `X`, `Y`, `Z` ile eksen kilidi), `E` extrude, `Ctrl+R` loop cut, `Ctrl+A`
          dönüşümü uygula, `Shift+A` nesne ekle, `F12` render.

          **Python ile (bpy):** Arayüzdeki her işlem betiklenebilir:

          ```python
          import bpy
          bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
          bpy.context.object.name = "Kutu"
          ```

          **Dışa aktarma:** glTF/GLB (web ve oyun motorları), FBX, OBJ, STL (3B baskı).

          **Dikkat:** Ölçek ve dönüşü uygulamadan (`Ctrl+A → All Transforms`) dışa aktarmak
          oyun motorunda yanlış boyuta, bozuk fiziğe ve modifier hatalarına yol açar.
          Varsayılan birim sisteminde 1 birim 1 metredir.
          """),

    _card("3d dosya bicimleri", "3B dosya biçimleri: OBJ, STL, glTF, FBX",
          ("obj dosyasi", "obj formati", "stl dosyasi", "stl formati", "gltf", "glb dosyasi",
           "fbx", "3d dosya formatlari"),
          """
          - **OBJ** (Wavefront): Metin tabanlı ve basit. `v` köşe, `vt` UV, `vn` normal,
            `f` yüz satırlarından oluşur; malzemeler ayrı bir `.mtl` dosyasındadır. İndeksler
            **1'den** başlar. Animasyon taşımaz.
          - **STL** (3D Systems, 1987): Yalnızca üçgenler ve yüz normalleri; renk, UV ve
            **birim bilgisi yoktur** (dilimleyiciler genellikle milimetre varsayar). ASCII ya
            da ikili (binary) olur; 3B baskının ortak biçimidir.
          - **glTF 2.0** (Khronos, 2017): "3B'nin JPEG'i". JSON + `.bin` + dokular ya da tek
            dosyalık ikili **GLB**. PBR malzeme, sahne ağacı, animasyon ve iskelet taşır; web
            ve oyun motorları için en iyi seçimdir.
          - **FBX** (Autodesk): Kapalı biçim, animasyon aktarımında yaygın.
          - Diğerleri: **3MF** (modern 3B baskı), **PLY** (tarama verisi), **USD** (Pixar,
            büyük sahne iş akışları).

          En küçük OBJ dosyası (tek üçgen):

          ```text
          v 0 0 0
          v 1 0 0
          v 0 1 0
          f 1 2 3
          ```

          **Dikkat:** OBJ'de `f` indekslerini 0'dan başlatmak modeli bozar. STL'ye aktarırken
          birimi kontrol et: metre ile milimetre arasındaki 1000 kat fark parçayı minicik ya
          da dev gösterir.
          """),

    _card("3d yazdirma", "3B yazdırma (3D baskı)",
          ("3d yazici", "3b yazici", "3 boyutlu yazici", "3d baski", "3d printer",
           "3d yazdirma", "dilimleyici programi", "slicer programi"),
          """
          **3B yazdırma**, nesneyi katman katman malzeme ekleyerek üreten bir **eklemeli
          imalat** yöntemidir.

          **Başlıca teknolojiler:**
          - **FDM/FFF:** Isıtılmış nozülden eritilmiş filament (PLA, PETG, ABS, TPU) sıkılır.
            Ucuz ve en yaygın türdür.
          - **Reçine (SLA, MSLA, DLP):** Sıvı reçine UV ışıkla katman katman sertleştirilir;
            çok ince ayrıntı verir, yıkama ve son kürleme ister.
          - **SLS:** Toz malzeme (örn. naylon) lazerle sinterlenir; endüstriyeldir.

          **İş akışı:** 3B model (STL veya 3MF) → **dilimleyici** (Cura, PrusaSlicer,
          OrcaSlicer) modeli katmanlara böler ve **G-code** üretir → yazıcı bu komutları
          uygular. Önemli ayarlar: katman yüksekliği (0,4 mm nozülde tipik olarak 0,2 mm),
          doluluk oranı (çoğu parça için %15–20), destek yapıları ve ilk katmanın tutunması
          için düz, seviyelenmiş tabla.

          **Dikkat:** Model kapalı (su geçirmez, manifold) olmalıdır; nozül çapından ince
          duvarlar basılamaz. Dikeyle yaklaşık 45°'den fazla açı yapan çıkıntılar (overhang)
          destek ister. STL birimsizdir; yanlış ölçek parçayı 1000 kat küçük ya da büyük
          getirebilir.
          """),

    _card("pbr", "PBR (fiziksel tabanlı render)",
          ("pbr", "physically based rendering", "fiziksel tabanli render", "pbr malzeme",
           "roughness", "metallic roughness", "principled bsdf", "brdf"),
          """
          **PBR (Physically Based Rendering)**, malzemenin ışıkla etkileşimini fiziksel
          ilkelere (enerjinin korunumu, Fresnel etkisi, mikro yüzey pürüzlülüğü) göre
          hesaplayan gölgelendirme yaklaşımıdır. Böylece aynı malzeme her ışık ortamında
          inandırıcı görünür.

          **Metal/roughness iş akışı (en yaygın):**
          - **Base color (albedo):** Gölgesiz, ışıksız yüzey rengi.
          - **Metallic:** 0 = yalıtkan (plastik, ahşap), 1 = metal; ara değerler çoğunlukla
            yalnızca geçiş bölgelerinde kullanılır.
          - **Roughness:** 0 = ayna gibi pürüzsüz, 1 = tamamen mat.
          - **Normal** ve **ambient occlusion** dokuları ayrıntı ve temas gölgesi ekler.

          İçeride çoğunlukla Cook-Torrance mikro yüzey BRDF'si, ortam ışığı için de görüntü
          tabanlı aydınlatma (IBL, HDRI) kullanılır. glTF 2.0 malzemeleri, Unity ve Unreal'in
          standart malzemeleri ve Blender'ın **Principled BSDF** düğümü bu modeli izler.

          **Dikkat:** Base color dokusuna gölge ya da parlama boyama; ışığı motor hesaplar.
          Metallic ve roughness dokuları renk değil veridir: bunları sRGB yerine doğrusal
          (linear, Blender'da Non-Color) olarak içe aktar.
          """),

    _card("lod culling", "LOD, culling ve draw call optimizasyonu",
          ("level of detail", "lod", "detay seviyesi", "draw call", "frustum culling",
           "occlusion culling", "gpu instancing", "oyun optimizasyonu"),
          """
          Gerçek zamanlı grafikte amaç, görünmeyeni ekran kartına hiç göndermemek ve görüneni
          olabildiğince ucuza çizmektir.

          - **LOD (Level of Detail):** Aynı modelin birkaç sürümü hazırlanır; kameradan
            uzaklaştıkça daha az poligonlu sürüme geçilir. Ekranda birkaç piksel kaplayan uzak
            bir heykel için 100.000 yerine 1.000 üçgen yeterlidir.
          - **Frustum culling:** Kameranın görüş alanı (kesik piramit) dışındaki nesneler
            çizilmez; motorlar bunu otomatik yapar.
          - **Occlusion culling:** Başka nesnelerin arkasında tamamen kalanlar çizilmez.
          - **Draw call azaltma:** Her çizim çağrısı işlemciye yük bindirir. Aynı malzemeyi
            paylaşan nesneleri birleştir (batching), aynı mesh'in çok kopyasını tek çağrıda
            çiz (GPU instancing), dokuları atlasta topla.

          **Önce ölç:** Unity Profiler ve Frame Debugger, Unreal'de `stat unit` ve
          `stat gpu`, RenderDoc ile darboğazın işlemcide mi ekran kartında mı olduğunu bul.

          **Dikkat:** Ani LOD geçişleri göze batar ("pop"); geçiş mesafelerini ayarla ya da
          yumuşak geçiş (cross-fade) kullan. Saydam nesneler sıralama gerektirir ve aynı
          pikseli defalarca çizdirir (overdraw), bol kullanılırsa pahalıdır.
          """),

    _card("donusum matrisleri", "Dönüşüm matrisleri ve koordinat uzayları (MVP)",
          ("mvp matrisi", "model view projection", "donusum matrisi", "homojen koordinat",
           "homojen koordinatlar", "koordinat uzaylari", "projeksiyon matrisi",
           "perspektif projeksiyon"),
          """
          3B grafikte bir köşe ekrana gelene kadar birkaç **koordinat uzayından** geçer:
          **model (yerel) → dünya → görünüm (kamera) → kırpma (clip) → NDC → ekran.**

          Her geçiş 4×4 bir **homojen** matrisle yapılır:
          - **Model matrisi:** Nesnenin konumu, dönüşü ve ölçeği (TRS).
          - **View (görünüm) matrisi:** Dünyayı kameraya göre konumlar; kamera dönüşümünün
            tersidir.
          - **Projection matrisi:** Perspektif (uzaktaki küçük görünür) ya da ortografik
            izdüşüm. Ardından GPU `x, y, z` değerlerini `w`'ye böler (perspektif bölme).

          Sütun vektörü kuralında (OpenGL, GLSL) `clip = P * V * M * v` yazılır ve en sağdaki
          önce uygulanır; satır vektörü kullanan sistemlerde (klasik DirectX) sıra terstir.
          Noktalar `w = 1` (ötelemeden etkilenir), yönler `w = 0` (etkilenmez) ile yazılır.

          ```glsl
          gl_Position = uProjection * uView * uModel * vec4(aPosition, 1.0);
          ```

          **Dikkat:** Matris çarpımı değişmeli değildir; önce döndürüp sonra ötelemek ile
          tersi farklı sonuç verir (genelde `M = T * R * S`). Perspektif matriste yakın düzlemi
          (near) çok küçük seçmek derinlik hassasiyetini bozar ve yüzeyler titreşir
          (z-fighting).
          """),

    _card("kuaterniyon", "Kuaterniyon ve gimbal kilidi",
          ("quaternion", "kuaterniyon", "gimbal lock", "gimbal kilidi", "euler acilari",
           "slerp", "3d rotasyon"),
          """
          3B dönüşler çoğu zaman **Euler açılarıyla** (yaw, pitch, roll) düşünülür; ama Euler
          açıları uygulama sırasına bağlıdır ve **gimbal kilidi** yaşar: orta eksen 90°
          döndüğünde diğer iki eksen aynı hizaya gelir, bir serbestlik derecesi kaybolur ve
          iki yön arasındaki geçişler tuhaflaşır.

          **Kuaterniyon** (Hamilton, 1843) `q = w + xi + yj + zk` biçiminde dört sayıdır.
          Birim kuaterniyon bir dönüşü gösterir: `n` ekseni etrafında `θ` açısı için
          `q = (cos(θ/2), n·sin(θ/2))`. Avantajları: gimbal kilidi yok, yalnızca 4 sayı
          (dönüş matrisinde 9), dönüşler çarpmayla birleştirilir, iki yön arasında **slerp**
          ile pürüzsüz ve sabit hızlı geçiş yapılır.

          **Motorlarda:** Unity `Quaternion.Euler(0, 90, 0)` ve `Quaternion.Slerp`, Godot
          `Quaternion` ve `Basis`, Unreal `FQuat`. Editörde açılar Euler olarak görünür,
          içeride kuaterniyon saklanır.

          **Dikkat:** Kuaterniyon çarpımı değişmeli değildir (`a*b ≠ b*a`), sıra önemlidir.
          Biriken kayan nokta hatasına karşı arada normalize et. `q` ve `-q` aynı dönüşü
          gösterir; slerp kısa yoldan gitsin diye iki kuaterniyonun nokta çarpımı negatifse
          birinin işaretini çevir.
          """),

    _card("prosedurel uretim", "Prosedürel üretim ve Perlin gürültüsü",
          ("prosedurel uretim", "procedural generation", "perlin noise", "perlin gurultusu",
           "simplex noise", "prosedurel harita", "rastgele harita uretimi",
           "wave function collapse"),
          """
          **Prosedürel üretim**, içeriği (harita, arazi, zindan, doku, bitki) elle değil
          algoritmayla üretmektir. Minecraft dünyaları, No Man's Sky gezegenleri ve roguelike
          zindanlar böyle oluşur; az depolamayla çok büyük çeşitlilik sağlar.

          **Tohum (seed):** Aynı tohum aynı rastgele sayı dizisini, dolayısıyla aynı dünyayı
          verir; dünyayı saklamak yerine tohumu saklarsın.

          ```python
          import random
          rng = random.Random(42)                    # aynı tohum → aynı harita
          grid = [[rng.random() < 0.45 for _ in range(40)] for _ in range(20)]
          ```

          **Perlin gürültüsü** (Ken Perlin, 1980'ler), saf rastgelelik yerine **yumuşak
          geçişli** rastgele değerler üretir; arazi yüksekliği, bulut ve doku için idealdir.
          Farklı frekanslardaki katmanlar (oktav) toplanarak doğal görünüm elde edilir: her
          oktavda frekans genellikle 2 katına çıkar, genlik yarıya iner. Simplex ve OpenSimplex
          daha yeni alternatiflerdir.

          **Diğer yöntemler:** Hücresel otomat (mağara), Wave Function Collapse (karo
          kurallarından harita), L-sistemleri (bitki), BSP ile oda bölme.

          **Dikkat:** Tamamen rastgele içerik çabuk sıkıcılaşır; oynanabilirlik denetimi ve
          erişilebilir çıkış gibi tasarım kuralları ekle.
          """),

    _card("fps vsync", "FPS, kare süresi ve V-Sync",
          ("fps", "kare hizi", "frame rate", "vsync", "v sync", "screen tearing",
           "ekran yirtilmasi", "frame time"),
          """
          **FPS (frames per second)**, saniyede çizilen kare sayısıdır. Performansı ölçmek
          için **kare süresi** daha açıklayıcıdır: `1000 / FPS` ms; 30 FPS = 33,3 ms,
          60 FPS = 16,7 ms, 144 FPS ≈ 6,9 ms. Ortalama FPS yüksek olsa bile ara sıra uzayan
          kareler takılma (stutter) hissi verir; bu yüzden "%1 low" değerlerine de bakılır.
          (Oyun türü olarak FPS ise *first-person shooter*, yani birinci şahıs nişancı demektir.)

          **Ekran yırtılması (tearing):** Ekran kartı, monitör görüntüyü yenilerken yeni kareyi
          gönderirse ekranda iki farklı karenin parçaları birlikte görünür.

          **V-Sync**, kareleri monitörün yenilenmesine (örn. 60 Hz) kilitleyerek yırtılmayı
          önler; ama girdi gecikmesini artırır ve FPS yenileme hızının altına düşünce (çift
          tamponlamada) birden yarıya inebilir. **Uyarlanır senkron** (G-SYNC, FreeSync)
          monitörün yenileme hızını ekran kartına uydurur; yırtılmayı ve takılmayı birlikte
          azaltır.

          **Geliştirici için:** Oyun mantığını FPS'e değil zamana (delta time) bağla ve hedef
          kare süresini (örn. 16,7 ms) profilleyerek işlemci ve ekran kartı işleri arasında
          paylaştır.
          """),

    _card("ecs", "ECS (Entity Component System)",
          ("entity component system", "ecs mimarisi", "ecs nedir", "unity dots", "bevy engine",
           "data oriented design", "veri odakli tasarim"),
          """
          **ECS**, oyun nesnelerini sınıf hiyerarşileriyle değil, veri odaklı bir düzenle kuran
          mimaridir:
          - **Entity (varlık):** Yalnızca bir kimlik numarası.
          - **Component (bileşen):** Saf veri: `Position`, `Velocity`, `Health`. Davranış
            içermez.
          - **System (sistem):** Belirli bileşenlere sahip tüm varlıklar üzerinde çalışan
            mantık: "Position ve Velocity bileşeni olan herkesi hareket ettir".

          ```python
          for e in world.query(Position, Velocity):   # hareket sistemi (sözde kod)
              e[Position].x += e[Velocity].x * dt
              e[Position].y += e[Velocity].y * dt
          ```

          **Neden:** Aynı türden bileşenler bellekte art arda dizildiği için işlemci önbelleği
          verimli kullanılır ve on binlerce varlık hızla işlenir; sistemler kolayca paralel
          çalışır. Yeni davranış, kalıtım ağacı yerine bileşen ekleyip çıkararak kurulur.

          **Örnekler:** Unity DOTS (Entities), Bevy (Rust), EnTT (C++), Flecs. Unity'nin klasik
          GameObject + MonoBehaviour modeli bileşen tabanlıdır ama veri ve davranış aynı
          sınıfta durduğu için saf ECS sayılmaz.

          **Ne zaman:** Çok sayıda benzer nesne (mermi, birim, parçacık) ve yüksek performans
          gerektiğinde. Küçük oyunlarda klasik yaklaşım daha basittir.
          """),

    # ------------------------------------------------------------ oyun yapay zekâsı ve ağ
    _card("oyun yapay zekasi", "Oyun yapay zekâsı: durum makinesi ve davranış ağacı",
          ("sonlu durum makinesi", "durum makinesi", "finite state machine", "state machine",
           "davranis agaci", "behavior tree", "behaviour tree", "oyun yapay zekasi"),
          """
          Oyunlardaki düşman ve NPC davranışları çoğunlukla öğrenen modellerle değil,
          tasarımcının kontrol edebildiği kurallarla yazılır.

          **Sonlu durum makinesi (FSM):** Karakter her an tek bir durumdadır (devriye, kovala,
          saldır, kaç) ve koşullar sağlanınca diğerine geçer. Basit ve hızlıdır; durum sayısı
          arttıkça geçişler karmaşıklaşır (hiyerarşik FSM bunu hafifletir).

          ```python
          if hp < 20:                               state = "flee"
          elif state == "patrol" and sees_player:   state = "chase"
          elif state == "chase" and dist < 2:       state = "attack"
          ```

          **Davranış ağacı (behavior tree):** Davranış, her güncellemede kökten yapraklara
          doğru değerlendirilen bir ağaçtır. *Sequence* çocuklarını sırayla çalıştırır ve
          biri başarısız olunca durur; *Selector* ilk başarılı çocukta durur; yapraklar koşul
          ya da eylemdir ve Success, Failure veya Running döndürür. Modülerdir, Unreal'de hazır
          gelir; Halo 2 ile yaygınlaştı.

          **Diğerleri:** Utility AI (her eyleme puan verip en yükseğini seçme), GOAP (hedefe
          götüren eylem planını arama; F.E.A.R., 2005), yol bulma için navmesh ve A*.

          **Dikkat:** Kusursuz nişan alan yapay zekâ eğlenceli değildir; tepki gecikmesi ve
          bilinçli küçük hatalar ekle.
          """),

    _card("navmesh", "Navmesh ve oyunlarda yol bulma",
          ("navmesh", "navigation mesh", "navigasyon agi", "navigasyon mesh",
           "oyunlarda yol bulma", "npc yol bulma", "flow field", "navmeshagent"),
          """
          **Navmesh (navigasyon ağı)**, oyun dünyasında karakterlerin yürüyebileceği alanı
          birbirine bağlı dışbükey çokgenlerle gösteren sadeleştirilmiş bir ağdır. 3B
          oyunlarda yol bulma, ızgara yerine bu ağ üzerinde yapılır.

          **Nasıl çalışır:**
          1. **Pişirme (bake):** Sahne geometrisinden; ajanın yarıçapı, boyu, çıkabileceği
             basamak yüksekliği ve eğim sınırına göre yürünebilir yüzey çıkarılır (Recast
             gibi araçlar).
          2. **Yol arama:** Çokgenler graf düğümü olur ve üzerinde `A*` çalışır.
          3. **Düzleştirme:** Bulunan çokgen koridoru huni (funnel) algoritmasıyla köşelerden
             geçen kısa bir çizgiye çevrilir.
          4. **Yürütme:** Ajan yolu izlerken diğer ajanlarla çarpışmamak için yerel kaçınma
             (RVO/ORCA) uygular.

          **Motorlarda:** Unity `NavMeshAgent.SetDestination(target)`, Unreal Navigation
          System ve AI MoveTo, Godot `NavigationAgent2D` / `NavigationAgent3D`.

          **Ne zaman:** Tek tek akıllı ajanlar için navmesh ve `A*`; aynı hedefe giden
          yüzlerce birim için (strateji oyunları) tüm haritada bir kez hesaplanan
          **akış alanı (flow field)** daha ucuzdur.

          **Dikkat:** Kapı, köprü gibi hareketli engellerde navmesh'i güncelle (Unity'de
          NavMeshObstacle ile *carving*). Ajan yarıçapı yanlış pişirilirse karakterler
          duvarlara sürtünür ya da dar geçitlerden geçemez.
          """),

    _card("netcode", "Çok oyunculu oyunlarda ağ kodu (netcode)",
          ("netcode", "multiplayer oyun", "cok oyunculu oyun", "client side prediction",
           "istemci tahmini", "lag compensation", "rollback netcode", "tick rate"),
          """
          Çok oyunculu oyunlarda gecikme (ping) kaçınılmazdır; **netcode**, bu gecikmeyi
          hissettirmeden herkesin aynı dünyayı görmesini sağlayan teknikler bütünüdür.

          **Mimari:** Çoğu oyunda **yetkili sunucu** (authoritative server) vardır: istemciler
          yalnızca girdi gönderir, kararları sunucu verir; bu hileyi zorlaştırır. Sunucu dünyayı
          sabit bir hızla günceller (**tick rate**, tipik olarak saniyede 20–128). Strateji
          oyunları ise çoğu zaman *lockstep* kullanır: yalnızca girdiler paylaşılır, bu yüzden
          simülasyon her makinede deterministik olmalıdır.

          **Gecikmeyi gizleme:**
          - **İstemci tarafı tahmin:** Kendi karakterin girdiye anında tepki verir; sunucu
            cevabı farklı gelirse düzeltilir (reconciliation).
          - **Ara değerleme (interpolation):** Diğer oyuncular biraz geçmişten (örn. ~100 ms)
            iki bilinen konum arasında yumuşakça çizilir.
          - **Gecikme telafisi (lag compensation):** Sunucu, isabeti atış anında atıcının
            gördüğü geçmiş konumlara göre denetler.
          - **Rollback:** Dövüş oyunlarında (GGPO) rakibin girdisi tahmin edilir; tahmin
            yanlışsa birkaç kare geri sarılıp yeniden simüle edilir.

          **Dikkat:** Hızlı oyunlar genellikle UDP üstüne kendi güvenilirlik katmanını kurar.
          İstemciden gelen hiçbir veriye (konum, hasar, para) güvenme, sunucuda doğrula.
          """),

    # ------------------------------------------------------------ makine öğrenmesi
    _card("sinir agi", "Yapay sinir ağı",
          ("sinir agi", "sinir aglari", "yapay sinir agi", "neural network", "derin ogrenme",
           "deep learning", "perceptron"),
          """
          **Yapay sinir ağı**, birbirine bağlı yapay nöron katmanlarından oluşan ve veriden
          öğrenen bir modeldir. Her nöron girdilerinin ağırlıklı toplamına bir sapma (bias)
          ekler ve sonucu bir **aktivasyon fonksiyonundan** geçirir: `y = f(w · x + b)`. Çok
          katmanlı ağlarla çalışmaya *derin öğrenme* denir.

          **Nasıl öğrenir:**
          1. **İleri yayılım:** Girdi katman katman ilerler ve bir tahmin üretilir.
          2. **Kayıp (loss):** Tahminle doğru cevap arasındaki hata ölçülür (regresyonda MSE,
             sınıflandırmada çapraz entropi).
          3. **Geri yayılım:** Zincir kuralıyla her ağırlığın kayba etkisi (gradyan) bulunur.
          4. **Güncelleme:** SGD veya Adam gibi bir optimizasyon algoritması ağırlıkları
             gradyanın tersi yönünde biraz değiştirir. Döngü veri üzerinde defalarca (epoch)
             tekrarlanır.

          **Türler:** Tam bağlı ağ (MLP), görüntü için CNN, diziler için RNN/LSTM, dil
          modelleri için Transformer.

          **Ne zaman:** Görüntü, ses ve metin gibi kuralı elle yazılamayan ve bol verisi olan
          problemler. Az veride ve tablo verisinde karar ağacı tabanlı yöntemler (örn.
          gradient boosting) çoğu zaman daha iyi sonuç verir.

          **Dikkat:** Girdileri ölçeklemeden (normalize) eğitmek öğrenmeyi yavaşlatır ya da
          bozar; doğrusal olmayan aktivasyon kullanılmazsa katman eklemek işe yaramaz.
          """),

    _card("aktivasyon fonksiyonu", "Aktivasyon fonksiyonları",
          ("aktivasyon fonksiyonu", "activation function", "etkinlestirme fonksiyonu", "relu",
           "leaky relu", "sigmoid fonksiyonu", "softmax", "tanh fonksiyonu"),
          """
          **Aktivasyon fonksiyonu**, nörondaki ağırlıklı toplamı doğrusal olmayan bir değere
          çevirir. Bu olmasaydı katman eklemek işe yaramazdı: art arda dizilen doğrusal
          katmanlar tek bir doğrusal katmana eşittir.

          - **ReLU:** `max(0, x)`. Hızlıdır, gizli katmanlarda varsayılan seçimdir. Sürekli
            negatif girdi alan nöron "ölebilir" (dying ReLU); **Leaky ReLU** negatif tarafa
            küçük bir eğim (örn. 0,01) vererek bunu önler.
          - **Sigmoid:** `1 / (1 + e^(-x))`, çıktı 0 ile 1 arası; ikili sınıflandırmanın çıkış
            katmanında olasılık için kullanılır. Türevi en fazla 0,25 olduğundan derin
            ağlarda gradyanı söndürür.
          - **Tanh:** Çıktı -1 ile 1 arası ve sıfır merkezli; RNN'lerde yaygındır.
          - **Softmax:** Bir vektörü toplamı 1 olan olasılık dağılımına çevirir; çok sınıflı
            sınıflandırmanın çıkış katmanıdır.
          - **GELU, SiLU (Swish):** Transformer ve modern ağlarda kullanılan yumuşak ReLU
            benzerleri.

          **Seçim:** Gizli katmanlarda ReLU (ya da GELU) ile başla. Çıkış katmanını probleme
          göre seç: regresyonda aktivasyonsuz (doğrusal), ikili sınıflandırmada sigmoid, çok
          sınıflı problemlerde softmax.

          **Dikkat:** Softmax'i elle yazarken taşmayı önlemek için önce en büyük değeri çıkar:
          `exp(x - max(x))`.
          """),

    _card("geri yayilim", "Geri yayılım (backpropagation)",
          ("geri yayilim", "geriye yayilim", "backpropagation", "backprop", "kaybolan gradyan",
           "vanishing gradient", "patlayan gradyan", "exploding gradient"),
          """
          **Geri yayılım**, bir sinir ağında kaybın her ağırlığa göre türevini (gradyanını)
          verimli biçimde hesaplayan algoritmadır; 1986'da Rumelhart, Hinton ve Williams'ın
          makalesiyle yaygınlaştı.

          **Nasıl çalışır:**
          1. İleri geçişte her katmanın çıktısı hesaplanır ve saklanır.
          2. Kayıp hesaplanır.
          3. Çıkıştan girişe doğru **zincir kuralı** uygulanır: her katman, sonraki katmandan
             gelen gradyanı kendi yerel türeviyle çarpıp bir öncekine iletir.
          4. Bulunan gradyanlarla ağırlıklar gradyan inişiyle güncellenir.

          Küçük örnek: `y = w · x` ve kayıp `L = (y - t)²` ise `∂L/∂w = 2(y - t) · x` olur.
          Modern kütüphaneler bunu **otomatik türevle** (autograd) yapar; PyTorch'ta
          `loss.backward()` ve ardından `optimizer.step()`.

          **Kaybolan ve patlayan gradyan:** Çok sayıda katman boyunca küçük türevler çarpılınca
          gradyan sıfıra yaklaşır ve ilk katmanlar öğrenemez; büyük türevler çarpılınca gradyan
          patlar. Çareler: ReLU ailesi aktivasyonlar, uygun ağırlık başlatma (He, Xavier),
          batch ya da layer normalization, artık bağlantılar (ResNet), gradyan kırpma.

          **Dikkat:** PyTorch'ta her adımda `optimizer.zero_grad()` çağırmazsan gradyanlar
          adımlar boyunca birikir.
          """),

    _card("gradyan inisi", "Gradyan inişi (gradient descent)",
          ("gradyan inisi", "gradyan inisini", "gradient descent", "ogrenme orani",
           "learning rate", "sgd", "adam optimizer", "stokastik gradyan"),
          """
          **Gradyan inişi**, bir kayıp fonksiyonunu en aza indirmek için parametreleri
          gradyanın (en dik artış yönünün) tersine küçük adımlarla taşıyan optimizasyon
          yöntemidir: `θ ← θ - η · ∇L(θ)`. Buradaki **η öğrenme oranıdır**.

          **Öğrenme oranı:** Çok büyükse kayıp salınır ya da ıraksar; çok küçükse eğitim çok
          yavaşlar. Pratikte eğitim ilerledikçe azaltılır (learning rate schedule).

          **Türleri:**
          - **Toplu (batch):** Tüm veriyle tek adım; kararlı ama pahalı.
          - **Stokastik (SGD):** Her örnekle bir adım; gürültülü ama hızlı.
          - **Mini-batch:** Örn. 32–256 örneklik gruplar; günümüzün standardı.
          - Geliştirmeler: **momentum** ve **Adam** (2014; varsayılan öğrenme oranı
            genellikle 0,001).

          ```python
          x, lr = 5.0, 0.1
          for _ in range(50):
              x -= lr * 2 * x      # f(x) = x², türevi f'(x) = 2x
          print(x)                 # ≈ 7.1e-05, minimum olan 0'a yaklaştı
          ```

          **Dikkat:** Dışbükey olmayan fonksiyonlarda yerel minimumlara ve eyer noktalarına
          takılabilir. Özellikleri aynı ölçeğe getirmek (normalize etmek) yakınsamayı ciddi
          biçimde hızlandırır.
          """),

    _card("asiri ogrenme", "Aşırı öğrenme (overfitting)",
          ("overfitting", "underfitting", "asiri ogrenme", "asiri uyum", "dropout",
           "duzenlilestirme", "regularization", "early stopping"),
          """
          **Aşırı öğrenme (overfitting)**, modelin eğitim verisini gürültüsüyle birlikte
          ezberleyip yeni veriye genelleyememesidir: eğitim hatası çok düşük, doğrulama
          hatası yüksektir. Tersi **underfitting**'dir: model o kadar basittir ki eğitim
          verisinde bile kötü sonuç verir.

          **Nasıl anlaşılır:** Eğitim ve doğrulama kaybını aynı grafikte çiz. Eğitim kaybı
          düşmeye devam ederken doğrulama kaybı yükselmeye başladıysa aşırı öğrenme başlamıştır.

          **Çözümler:**
          - Daha fazla veri ya da veri artırma (augmentation: döndürme, kırpma, gürültü)
          - Düzenlileştirme: L2 (weight decay), L1, **dropout**
          - **Erken durdurma (early stopping):** Doğrulama kaybı iyileşmeyince eğitimi kes
          - Daha küçük ya da basit model, daha az özellik
          - Güvenilir ölçüm için çapraz doğrulama

          Bu durum **yanlılık–varyans dengesinin** (bias–variance trade-off) sonucudur: çok
          karmaşık model düşük yanlılık ama yüksek varyans taşır.

          **Dikkat:** Test verisi normalizasyona ya da özellik seçimine sızarsa (*data
          leakage*) skorlar yapay biçimde iyi görünür; model gerçekte aşırı öğrenmiş olabilir.
          """),

    _card("cnn", "Evrişimli sinir ağı (CNN)",
          ("evrisimli sinir agi", "konvolusyonel sinir agi", "convolutional neural network",
           "cnn modeli", "cnn mimarisi", "cnn agi", "max pooling", "evrisim katmani"),
          """
          **CNN (Convolutional Neural Network)**, ızgara biçimli veriler, özellikle görüntüler
          için tasarlanmış sinir ağıdır.

          **Nasıl çalışır:** Küçük bir **filtre/çekirdek** (örn. 3×3) görüntü üzerinde
          kaydırılır; her konumda ağırlıklı toplam alınarak bir **özellik haritası** oluşur.
          Aynı filtre her yerde kullanıldığından (ağırlık paylaşımı) parametre sayısı tam bağlı
          katmana göre çok azdır ve nesne görüntünün neresinde olursa olsun tanınır.
          **Pooling** katmanı (örn. 2×2 max pooling) boyutu yarıya indirir. İlk katmanlar kenar
          ve renk, sonrakiler doku ve parça, en derin katmanlar nesne düzeyinde özellik öğrenir.

          **Çıktı boyutu:** `(W - K + 2P) / S + 1` (W: girdi boyu, K: çekirdek, P: dolgu,
          S: adım). 32×32 girdi, K=3, P=1, S=1 ise çıktı yine 32×32 olur.

          **Kullanım:** Görüntü sınıflandırma, nesne tespiti (YOLO), segmentasyon (U-Net),
          tıbbi görüntüleme. Tarihçe: LeNet-5 (1998); AlexNet'in 2012 ImageNet başarısı derin
          öğrenme patlamasını başlattı. Bugün Vision Transformer'lar da güçlü bir alternatiftir.

          **Dikkat:** Az veriyle sıfırdan eğitmek yerine önceden eğitilmiş bir modeli ince
          ayarla (transfer learning); eğitimde kullandığın görüntü normalizasyonunu tahmin
          sırasında da aynen uygula.
          """),

    _card("rnn lstm", "RNN, LSTM ve GRU",
          ("rnn", "lstm", "gru", "tekrarlayan sinir agi", "recurrent neural network",
           "uzun kisa sureli bellek"),
          """
          **RNN (tekrarlayan sinir ağı)**, metin, ses ve zaman serisi gibi **sıralı veriyi**
          adım adım işler ve bir **gizli durum** taşır: `h_t = tanh(W · x_t + U · h_(t-1) + b)`.
          Böylece önceki adımları "hatırlar". Eğitim, zaman boyunca geri yayılımla (BPTT)
          yapılır.

          **Sorun:** Uzun dizilerde gradyanlar her adımda çarpıla çarpıla kaybolur ya da
          patlar; düz RNN uzak geçmişi unutur. Patlamaya karşı gradyan kırpma (clipping)
          uygulanır.

          **LSTM** (Hochreiter ve Schmidhuber, 1997) ayrı bir **hücre durumu** ve üç kapı
          ekler: *unutma* (neyi silsin), *giriş* (neyi yazsın), *çıkış* (neyi göstersin).
          Bilgi hücre durumunda neredeyse değişmeden akabildiği için uzun bağımlılıkları
          öğrenebilir. **GRU** (2014) iki kapılı (güncelleme ve sıfırlama), daha az parametreli
          bir sadeleştirmedir.

          **Bugün:** Dil işlemede yerlerini büyük ölçüde **Transformer**'lara (2017, dikkat
          mekanizması) bıraktılar, çünkü Transformer diziyi paralel işler ve uzak bağlantıları
          doğrudan kurar. RNN ve LSTM hâlâ küçük modellerde, akış (streaming) verisinde ve
          gömülü cihazlarda kullanılır.
          """),

    _card("tokenizasyon embedding", "Tokenizasyon ve embedding",
          ("tokenization", "tokenizasyon", "tokenizer", "embedding", "gomme vektoru",
           "word2vec", "kelime vektoru", "bpe"),
          """
          **Tokenizasyon**, metni modelin işleyebileceği parçalara (token) bölmektir. Kelime
          düzeyi sözlüğü şişirir, karakter düzeyi dizileri uzatır; bu yüzden modern dil
          modelleri **alt-kelime** yöntemleri kullanır: BPE, WordPiece, Unigram
          (SentencePiece). Sık kelimeler tek token olur, nadir kelimeler parçalanır. Türkçe
          gibi eklemeli dillerde "evlerimizden" gibi bir kelime birkaç parçaya bölünebilir;
          aynı içerik Türkçede İngilizceye göre genellikle daha çok token tutar.

          **Embedding (gömme)**, her token'ı (ya da cümleyi) yüzlerce boyutlu yoğun bir sayı
          vektörüne eşler; bu vektörler eğitimle öğrenilir. Anlamca yakın öğeler uzayda yakın
          düşer; benzerlik çoğunlukla **kosinüs benzerliğiyle** ölçülür. Klasik örnek
          (word2vec, 2013): `kral - erkek + kadın ≈ kraliçe`.

          **Kullanım:** Anlamsal arama, öneri, kümeleme ve RAG (belgeleri vektörle bulup dil
          modeline bağlam olarak verme).

          **Dikkat:** Token sayısı modele özeldir; bir modelin tokenizer'ıyla hesaplanan
          sınır başka modelde tutmaz. Farklı modellerin embedding'leri birbiriyle
          karşılaştırılamaz: dizini hangi modelle kurduysan sorguda da onu kullan.
          """),

    _card("pekistirmeli ogrenme", "Pekiştirmeli öğrenme (reinforcement learning)",
          ("pekistirmeli ogrenme", "takviyeli ogrenme", "reinforcement learning", "q learning",
           "q ogrenme", "odul fonksiyonu", "ml agents"),
          """
          **Pekiştirmeli öğrenmede** bir **ajan**, bir **ortamda** **eylemler** yapar; ortam
          ona yeni bir **durum** ve bir **ödül** döndürür. Amaç, uzun vadede toplam (indirimli)
          ödülü en büyük yapan **politikayı**, yani durumdan eyleme giden kuralı öğrenmektir.
          Etiketli veri yoktur; ajan deneme-yanılmayla öğrenir.

          **Temel kavramlar:** İndirim katsayısı γ (0 ile 1 arası; gelecekteki ödülün
          bugünkü değeri) ve **keşif–sömürü** dengesi (ε-greedy: ε olasılıkla rastgele bir
          eylem dene, kalan durumlarda en iyi bilinen eylemi seç).

          **Q-öğrenme** her durum-eylem çiftinin değerini günceller:
          `Q(s,a) ← Q(s,a) + α · [r + γ · max Q(s',a') - Q(s,a)]`

          **Kilometre taşları:** DeepMind'ın DQN'i Atari oyunlarını ekran piksellerinden
          öğrendi (2013/2015), AlphaGo Lee Sedol'u 4-1 yendi (2016), PPO algoritması (2017)
          yayıldı; dil modelleri de insan geri bildirimiyle (RLHF) ince ayarlanır.

          **Oyunlarda:** Bot eğitimi ve otomatik oyun testi (örn. Unity ML-Agents). Ticari
          oyunların çoğunda düşman yapay zekâsı ise hâlâ durum makineleri ve davranış
          ağaçlarıyla elle yazılır.

          **Dikkat:** Ajan, ödül fonksiyonundaki açıkları bulup istenmeyen yollardan puan
          toplayabilir (*reward hacking*); ödülü dikkatle tasarla.
          """),

    _card("egitim dogrulama test", "Eğitim, doğrulama ve test ayrımı",
          ("egitim dogrulama test", "train test split", "dogrulama seti", "validation set",
           "test seti", "egitim seti", "capraz dogrulama", "cross validation"),
          """
          Makine öğrenmesinde veri üç ayrı kümeye bölünür:
          - **Eğitim (train):** Model parametrelerini öğrenir.
          - **Doğrulama (validation):** Hiperparametre seçimi, model karşılaştırma ve erken
            durdurma için kullanılır.
          - **Test:** Yalnızca en sonda ve **bir kez**, modelin yeni veride ne kadar başarılı
            olacağını tahmin etmek için kullanılır.

          Tipik oranlar 70/15/15 ya da 80/10/10'dur. Veri azsa **k-katlı çapraz doğrulama**
          (genellikle k = 5 veya 10) yapılır: veri k parçaya bölünür, her parça sırayla
          doğrulama kümesi olur ve sonuçların ortalaması alınır.

          ```python
          from sklearn.model_selection import train_test_split
          X_tr, X_te, y_tr, y_te = train_test_split(
              X, y, test_size=0.2, stratify=y, random_state=42)
          ```

          **Dikkat:**
          - Test kümesine bakarak ayar yapmak onu doğrulama kümesine çevirir; skor iyimser çıkar.
          - Normalizasyon gibi dönüşümleri yalnızca eğitim verisiyle uydur, sonra diğerlerine uygula.
          - Zaman serilerinde karıştırma yapma: geçmişle eğit, gelecekle test et.
          - Aynı kişiye ait örnekler iki kümeye birden düşmemeli; dengesiz sınıflarda
            `stratify` ile oranları koru.
          """),

    # ------------------------------------------------------------ güvenlik
    _card("hash ve sifreleme", "Hash ve şifreleme farkı",
          ("hashleme", "hashing", "hash fonksiyonu", "kriptografik hash", "hash ile sifreleme",
           "hash ve sifreleme", "sifreleme ile hash", "sifreleme ve hash"),
          """
          **Hash (özet) fonksiyonu**, herhangi uzunluktaki veriden sabit uzunlukta bir özet
          üretir ve **tek yönlüdür**: özetten veriye geri dönülemez. Aynı girdi her zaman aynı
          özeti verir; tek bir bit değişince özet tamamen değişir (çığ etkisi). Örneğin SHA-256
          her girdi için 256 bitlik (64 onaltılık karakter) özet üretir.

          **Şifreleme** ise **iki yönlüdür**: veri bir anahtarla şifrelenir ve doğru anahtarla
          aynen geri çözülür. Amacı gizliliktir.

          **Base64** gibi kodlamalar ne hash ne şifrelemedir; herkes anahtarsız geri çevirebilir.

          **Hangisi ne zaman:**
          - Dosya bütünlüğü, imza öncesi özet, önbellek anahtarı → hash (SHA-256, SHA-3, BLAKE2)
          - Mesajın değiştirilmediğini gizli bir anahtarla kanıtlamak → HMAC
          - Veriyi saklayıp sonra yeniden okumak → şifreleme (örn. AES-GCM)
          - Parola saklamak → ne düz hash ne şifreleme: tuzlu ve yavaş parola özeti (Argon2,
            bcrypt)

          **Dikkat:** MD5 ve SHA-1'e karşı pratik çakışma (collision) saldırıları
          gösterilmiştir; güvenlik amacıyla kullanma.
          """),

    _card("simetrik asimetrik sifreleme", "Simetrik ve asimetrik şifreleme",
          ("simetrik sifreleme", "asimetrik sifreleme", "acik anahtarli sifreleme",
           "public key", "acik anahtar", "ozel anahtar", "aes sifreleme", "rsa sifreleme"),
          """
          **Simetrik şifrelemede** şifreleme ve çözme için **aynı gizli anahtar** kullanılır:
          AES (128 veya 256 bit), ChaCha20. Çok hızlıdır, büyük veriye uygundur; sorun,
          anahtarı karşı tarafa güvenle ulaştırmaktır.

          **Asimetrik (açık anahtarlı) şifrelemede** bir **anahtar çifti** vardır: herkese
          verilen **açık anahtar** ve sende kalan **özel anahtar**. Açık anahtarla şifrelenen
          veriyi yalnızca özel anahtar çözer; özel anahtarla atılan **dijital imzayı** herkes
          açık anahtarla doğrulayabilir. Örnekler: RSA (en az 2048 bit), eliptik eğri
          yöntemleri (ECDH, Ed25519). Simetriğe göre çok yavaştır.

          **Pratikte ikisi birlikte (hibrit):** HTTPS/TLS'te taraflar asimetrik bir yöntemle
          (ECDHE) ortak oturum anahtarında anlaşır, sunucu kimliğini sertifika imzasıyla
          kanıtlar; asıl veri simetrik AES-GCM veya ChaCha20-Poly1305 ile şifrelenir.

          **Güç karşılaştırması:** 128 bit simetrik güvenlik kabaca 3072 bit RSA ya da 256
          bitlik eliptik eğri anahtarına denktir.

          **Dikkat:** Kendi şifreleme algoritmanı yazma, denenmiş bir kütüphane kullan. AES'i
          ECB modunda kullanma (veri desenlerini sızdırır) ve GCM'de aynı anahtarla aynı
          nonce'u asla ikinci kez kullanma.
          """),

    _card("parola saklama", "Parola saklama (salt, bcrypt, Argon2)",
          ("parola saklama", "sifre saklama", "parola hashleme", "sifre hashleme", "bcrypt",
           "argon2", "pbkdf2", "salt nedir"),
          """
          Parolalar **asla düz metin** olarak ya da geri çözülebilir biçimde (şifrelenerek)
          saklanmaz. Yalnızca MD5 veya SHA-256 ile özet almak da yetmez: bu fonksiyonlar çok
          hızlıdır, ekran kartıyla saniyede milyarlarca tahmin denenebilir.

          **Doğru yöntem:**
          1. **Salt (tuz):** Her kullanıcı için rastgele bir değer (en az 16 bayt) üret. Aynı
             parolalar farklı özet verir, hazır tablolar (rainbow table) işe yaramaz. Salt gizli
             değildir, özetin yanında saklanır.
          2. **Yavaş, ayarlanabilir parola özeti:** Argon2 (2015 Password Hashing
             Competition kazananı; ilk tercih Argon2id türü), scrypt, bcrypt (maliyet 10–12 ve üstü; girdinin
             yalnızca ilk 72 baytını kullanır) ya da yüksek yinelemeli PBKDF2.
          3. Girişte aynı işlemi tekrarla ve sonucu **sabit zamanlı** karşılaştır.

          ```python
          import hashlib, hmac, os
          salt = os.urandom(16)
          h = hashlib.scrypt(pw.encode(), salt=salt, n=16384, r=8, p=1)   # salt + h saklanır
          ok = hmac.compare_digest(h, hashlib.scrypt(pw.encode(), salt=salt, n=16384, r=8, p=1))
          ```

          **Dikkat:** Parolaya düşük bir üst uzunluk sınırı koyma; karmaşık kurallar yerine
          uzun parolaları teşvik et. Özetler sızarsa kullanıcılardan parolalarını
          değiştirmelerini iste.
          """),

    _card("oauth2", "OAuth 2.0 ve OpenID Connect",
          ("oauth", "oauth2", "openid connect", "oidc", "pkce", "access token",
           "authorization code", "google ile giris"),
          """
          **OAuth 2.0** (RFC 6749, 2012) bir **yetkilendirme** çerçevesidir: kullanıcı,
          parolasını vermeden bir uygulamaya kendi verilerine sınırlı erişim izni (scope)
          verir. "Google ile giriş yap" gibi **kimlik doğrulama** için üstüne kurulan
          **OpenID Connect (OIDC)** kullanılır; kullanıcının kim olduğunu söyleyen bir ID token
          (JWT) ekler.

          **Roller:** kaynak sahibi (kullanıcı), istemci (uygulama), yetkilendirme sunucusu ve
          kaynak sunucusu (API).

          **Authorization Code + PKCE akışı (önerilen):**
          1. Uygulama kullanıcıyı yetkilendirme sunucusuna yönlendirir (`client_id`,
             `redirect_uri`, `scope`, `state`, `code_challenge`).
          2. Kullanıcı giriş yapıp onay verir; tarayıcı tek kullanımlık bir **kodla** geri döner.
          3. Uygulama kodu ve `code_verifier` değerini token uç noktasına gönderir; kısa
             ömürlü **access token** ve isteğe bağlı **refresh token** alır.

          Makineler arası iletişimde *client credentials*, TV gibi cihazlarda *device code*
          akışı kullanılır. *Implicit* ve *password* akışları artık önerilmez.

          **Dikkat:** `redirect_uri` değerini tam eşleşmeyle kaydet, `state` ile CSRF'yi önle;
          token'ları URL'de ya da log dosyalarında taşıma.
          """),

    _card("iki adimli dogrulama", "İki adımlı doğrulama (2FA / MFA)",
          ("iki adimli dogrulama", "iki asamali dogrulama", "iki faktorlu dogrulama", "2fa",
           "mfa", "totp", "authenticator", "passkey"),
          """
          **İki adımlı (çok faktörlü) doğrulama**, girişte parolaya ek olarak farklı türden
          ikinci bir kanıt ister. Faktör türleri: **bildiğin** (parola, PIN), **sahip olduğun**
          (telefon, güvenlik anahtarı) ve **olduğun** (parmak izi, yüz). Parola çalınsa bile
          hesap korunur.

          **Yöntemler (zayıftan güçlüye):**
          - **SMS kodu:** Hiç yoktan iyidir; SIM kart kopyalama (SIM swap) ve yönlendirme
            saldırılarına açıktır.
          - **TOTP uygulaması** (Google Authenticator, Microsoft Authenticator, Aegis):
            Sunucuyla paylaşılan gizli anahtar ve saatten her **30 saniyede** yeni bir 6 haneli
            kod üretir (RFC 6238); internetsiz çalışır.
          - **Push onayı:** Kolaydır; ama art arda gönderilen bildirimlerle yapılan "yorma"
            saldırılarına dikkat et.
          - **FIDO2/WebAuthn güvenlik anahtarı ve passkey:** Sitenin alan adına bağlı, açık
            anahtarlı doğrulama; oltalamaya (phishing) karşı en dayanıklı yöntemdir.

          **Dikkat:** Kurulumda verilen **yedek kodları** güvenli bir yere kaydet; telefon
          kaybolursa tek kurtuluş yolu olabilir. Doğrulama kodunu telefonla ya da mesajla
          isteyen kimseye verme: gerçek kurumlar bu kodu asla sormaz.
          """),

    _card("acik kaynak lisanslari", "Açık kaynak lisansları (MIT, Apache, GPL)",
          ("acik kaynak lisans", "acik kaynak lisansi", "acik kaynak lisanslari", "mit lisansi",
           "gpl", "apache lisansi", "copyleft", "yazilim lisansi"),
          """
          Açık kaynak lisansı, kodu kimin, nasıl kullanabileceğini, değiştirebileceğini ve
          dağıtabileceğini belirler. İki ana aile vardır.

          **İzin verici (permissive):**
          - **MIT:** Çok kısadır; telif bildirimi ve lisans metni korunduğu sürece kapalı
            kaynak ürünlerde bile kullanım serbesttir. Garanti verilmez.
          - **Apache 2.0:** MIT'e benzer; ek olarak açık bir **patent lisansı** verir,
            değiştirilen dosyaların belirtilmesini ve varsa NOTICE dosyasının korunmasını ister.
          - **BSD (2 ve 3 maddeli):** MIT'e çok yakındır.

          **Copyleft:**
          - **GPL (v2 1991, v3 2007):** GPL'li kod içeren bir programı **dağıtırsan** tüm
            programın kaynağını aynı lisansla vermek zorundasın.
          - **LGPL:** Kütüphaneye (özellikle dinamik) bağlanan programın kapalı kalmasına
            izin verir.
          - **AGPL:** Yazılımı ağ üzerinden hizmet olarak sunmak da kaynak paylaşma
            yükümlülüğü doğurur.
          - **MPL 2.0:** Dosya düzeyinde copyleft.

          **Dikkat:** Lisans dosyası olmayan kod "tüm hakları saklı" sayılır; herkese açık
          olması kullanılabilir olduğu anlamına gelmez. Apache 2.0, GPLv3 ile uyumludur ama
          GPLv2 ile uyumlu değildir. Bu genel bilgidir, hukuki danışmanlık değildir.
          """),

    # ------------------------------------------------------------ veri gösterimi
    _card("unicode utf8", "Unicode ve UTF-8",
          ("unicode", "utf 8", "utf8", "utf 16", "karakter kodlamasi", "character encoding",
           "kod noktasi", "code point"),
          """
          **Unicode**, dünyadaki yazı sistemlerinin karakterlerine birer **kod noktası** atayan
          standarttır: `U+0041` = A, `U+015F` = ş, `U+1F600` = gülen yüz emojisi. Kod alanı
          U+0000 ile U+10FFFF arasıdır (1.114.112 kod noktası).

          **UTF-8**, kod noktalarını baytlara çeviren en yaygın kodlamadır: değişken
          uzunluklu (1–4 bayt) ve ASCII ile geriye uyumludur. ASCII harfleri 1 bayt, Türkçe
          harfler (ç, ğ, ı, ö, ş, ü) 2 bayt, çoğu emoji 4 bayt tutar; örneğin `ş` → `C5 9F`.
          **UTF-16** karakter başına 2 ya da 4 bayt kullanır; Windows API'leri, Java ve
          JavaScript dizeleri içeride UTF-16'dır.

          **Dikkat:**
          - UTF-8 baytları Windows-1254 ya da 1252 sanılarak okunursa bozuk metin (mojibake)
            oluşur: `ş` → `ÅŸ`. Dosya açarken kodlamayı açıkça belirt:
            `open(path, encoding="utf-8")`.
          - U+FFFF üstündeki karakterler UTF-16'da iki birim (vekil çift) tutar: JavaScript'te
            `"\\u{1F600}".length === 2`, Python 3'te ise `len("\\U0001F600") == 1`.
          - Aynı görünen metin farklı kodlanabilir (`é` tek kod noktası ya da `e` + birleşen
            işaret); karşılaştırmadan önce NFC biçimine normalize et.
          - Büyük/küçük harf dönüşümü dile duyarlıdır: çoğu programlama dilinde
            `"I".lower()` sonucu `ı` değil `i` olur.
          """),

    _card("kayan nokta sayilar", "Kayan nokta sayılar ve 0.1 + 0.2 sorunu",
          ("kayan nokta", "floating point", "ieee 754", "0 1+0 2", "0 1 + 0 2",
           "float hassasiyeti", "double hassasiyeti", "yuvarlama hatasi"),
          """
          Bilgisayarlar ondalıklı sayıları çoğunlukla **IEEE 754** kayan nokta biçiminde
          saklar. `double` (64 bit): 1 işaret, 11 üs ve 52 kesir biti; yaklaşık 15–17 anlamlı
          basamak. `float` (32 bit) ise yaklaşık 7 basamak verir.

          **Neden `0.1 + 0.2` sonucu `0.3` değil?** 0,1 ikili tabanda sonsuz tekrar eden bir
          kesirdir (onluk tabanda 1/3 gibi) ve en yakın ikili değere yuvarlanır. Küçük hatalar
          toplanınca `0.1 + 0.2` sonucu `0.30000000000000004` olur. Bu bir hata değil, biçimin
          doğal sonucudur.

          **Ne yapmalı:**
          - Eşitliği tolerans ile sına: `math.isclose(a, b)` ya da `abs(a - b) < 1e-9`.
          - Para için kayan nokta kullanma: `decimal.Decimal("0.10")` ya da kuruş cinsinden
            tamsayı kullan.
          - Gösterirken yuvarla: `f"{x:.2f}"`.

          **Bilinmesi gerekenler:** `NaN` kendisine bile eşit değildir. `double`, 2⁵³
          (9.007.199.254.740.992) değerine kadar her tamsayıyı tam gösterir, `float` ise 2²⁴
          (16.777.216) değerine kadar. JavaScript'in `Number` türü `double` olduğundan
          `Number.MAX_SAFE_INTEGER` = 2⁵³ - 1'dir.

          **Oyunlarda:** Orijinden çok uzaklaşınca `float` hassasiyeti düşer ve nesneler
          titrer; dünyayı oyuncuya göre kaydırmak (*floating origin*) yaygın çözümdür.
          """),

    _card("saat dilimi utc", "Saat dilimleri ve UTC",
          ("saat dilimi", "saat dilimleri", "utc", "gmt", "timezone", "time zone", "yaz saati",
           "iso 8601"),
          """
          **UTC (Eşgüdümlü Evrensel Zaman)**, atom saatlerine dayanan dünya referans saatidir;
          günlük kullanımda GMT ile aynı kabul edilir. Yerel saatler UTC'ye göre farkla
          (offset) ifade edilir. **Türkiye 2016'dan beri yıl boyunca UTC+3** kullanır, yaz
          saati uygulaması yoktur.

          **Saat dilimi ile fark aynı şey değildir:** Bir bölgenin farkı yaz saati yüzünden
          yıl içinde değişebilir (Berlin kışın UTC+1, yazın UTC+2). Bu kurallar IANA tz
          veritabanında tutulur: `Europe/Istanbul`, `America/New_York`. Farklar tam saat olmak
          zorunda da değildir: Hindistan UTC+5:30, Nepal UTC+5:45.

          **Altın kural:** Zamanı **UTC olarak sakla**, kullanıcıya **yerel saatle göster**.
          Metin olarak taşırken ISO 8601 kullan: `2025-10-29T14:30:00+03:00` (`Z` = UTC). Unix
          zaman damgası 1970-01-01 00:00:00 UTC'den beri geçen saniyedir ve saat diliminden
          bağımsızdır.

          ```python
          from datetime import datetime, timezone
          now = datetime.now(timezone.utc)   # saat dilimi bilgisi taşıyan zaman
          print(now.isoformat())
          ```

          **Dikkat:** Yaz saati geçişlerinde bazı yerel saatler hiç yaşanmaz ya da iki kez
          yaşanır. 32 bit işaretli zaman damgası 19 Ocak 2038'de taşar (2038 problemi).
          """),
]
