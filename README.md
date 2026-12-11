# nexus 🧠⚡

Terminalde çalışan, tamamen yerel (offline) AI asistanı.

**Kendi motoru var. Dış model yok, API anahtarı yok, bulut yok. Yerel öncelikli çalışır; istenirse /web ile doğrulama amaçlı web kaynağına bakabilir.**

```
 ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
 ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
 ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
 ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
 ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
 ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
```

## Özellikler
- Tamamen yerel çalışma: ağ bağlantısı ve bulut servisi gerekmez.
- Kendi motoru ile yanıt üretimi: olgu + bilgi kartı + morfoloji + aritmetik.
- Ölçeklenebilir veri katmanı: büyük kelime bankası `.json.gz` parçalarıyla diskte tutulur, veriler ihtiyaç oldukça yüklenir.
- Terminal dostu kullanım: Rich + prompt_toolkit, akışkan çıktı, komutlar.

## Model tablosu

| # | Model | Alt sistemler | RAM (yaklaşık) |
|---|---|---|---:|
| 1 | `nexus-mini` | olgu + aritmetik | ~26 MB |
| 2 | `nexus-core` | hepsi | ~27 MB |
| 3 | `nexus-code` | kod önceliği | ~28 MB |
| 4 | `nexus-deep` | geniş arama | ~29 MB |

## Alt sistem tablosu

| Dosya | Görev |
|---|---|
| `facts.py` | Hazır olgu tablosu (kısa doğrudan yanıtlar) |
| `knowledge.py` | Bilgi kartları ve dil/kavram açıklamaları |
| `morphology.py` | Türkçe/İngilizce kök + ek çözümlemesi |
| `answer.py` | Yönlendirme, arama, aritmetik ve yanıt çerçevesi |

## Kurulum

### Linux / macOS
```bash
curl -sSL https://raw.githubusercontent.com/satitem/nexus/main/install.sh | bash
```

### Windows (PowerShell)
```powershell
irm https://raw.githubusercontent.com/satitem/nexus/main/install.ps1 | iex
```

### Elle kurulum
```bash
pip install --user --upgrade nexus-ai
# olmazsa:
pip install --user --upgrade "git+https://github.com/satitem/nexus.git"
```

## Kullanım
```bash
nexus
nexus -m 2
nexus -m nexus-code
nexus --list
nexus --morph evlendirecekler
```

## Komutlar

| Komut | Açıklama |
|---|---|
| `/morph <kelime>` | Kelimeyi kök + eklerine ayırır |
| `/models` | Model değiştirir |
| `/web on|off|test` | Web katmanını açar/kapatır, üç kaynağı test eder |
| `/clear` | Ekranı temizler |
| `/help` | Yardım ekranı |
| `/exit` | Çıkış |

## Lisans
MIT — bkz. [LICENSE](LICENSE)


## Kelime bankası ve lisans
- `nexus/data/wordbank/` altında 150.000 benzersiz Türkçe kelime, kök ve ek zinciri bilgisi `.json.gz` parçaları halinde tutulur.
- Kayıt alanları: `kelime`, `kök`, `ekler` (ör. `ev-len-dir-ecek-ler`), `tür`.
- Kaynak: Kaikki.org Turkish Wiktionary dökümü — https://kaikki.org/dictionary/Turkish/
- Lisans: Wiktionary verisi **CC BY-SA 3.0 / GFDL**.
- Dağıtım özeti ve sayımlar: `nexus/data/wordbank/metadata.json`.
