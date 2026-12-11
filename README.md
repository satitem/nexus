# nexus 🧠⚡

Terminalde çalışan, tamamen yerel (offline) AI asistanı.

**Kendi motoru var. Dış model yok, API anahtarı yok, bulut yok, internet yok.**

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
- Hafif bellek kullanımı: veri katmanı < 1 MB, taban Python belleği ~25 MB.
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
| `/clear` | Ekranı temizler |
| `/help` | Yardım ekranı |
| `/exit` | Çıkış |

## Lisans
MIT — bkz. [LICENSE](LICENSE)
