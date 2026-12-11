# nexus 🧠⚡

> Terminalde çalışan, **tamamen yerel (offline)** AI programlama asistanı.
> A fully **local (offline)** AI programming assistant for your terminal.

API anahtarı yok, bulut yok — modeller [Ollama](https://ollama.com) ile kendi bilgisayarınızda çalışır.

```
 ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
 ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
 ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
 ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
 ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
 ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
```

---

## 🇹🇷 Türkçe

### Özellikler
- 🖥️ Claude Code tarzı renkli terminal arayüzü (Rich + prompt_toolkit)
- 🔒 %100 yerel: 4 küçük model, internet ve API anahtarı gerekmez (ilk model indirmesi hariç)
- 🪶 Hafif: varsayılan model ~300 MB RAM ile 512 MB sınırına sığar
- 🧩 Morfemik kelime öğretimi: `/morph evlendirecekler` → `ev + len + dir + ecek + ler`
- 📚 29 programlama dili için gömülü bilgi tabanı (Python, C++, Rust, Go, PowerShell, Bash, SQL, COBOL, Haskell...)
- 🎨 Kod blokları için Pygments sözdizimi renklendirme, akan (streaming) yanıtlar
- ⌨️ Çok satırlı giriş, komut tamamlama, kalıcı geçmiş (`~/.nexus_history`)

### Kurulum

**Linux / macOS**
```bash
curl -sSL https://raw.githubusercontent.com/<kullanici>/nexus/main/install.sh | bash
```

**Windows (PowerShell)**
```powershell
irm https://raw.githubusercontent.com/<kullanici>/nexus/main/install.ps1 | iex
```

**Elle kurulum (tüm sistemler)**
```bash
# 1) Ollama: https://ollama.com/download
ollama pull smollm2:135m
# 2) nexus
pip install nexus-ai            # veya: pip install git+https://github.com/<kullanici>/nexus.git
# veya kaynak koddan:
git clone https://github.com/<kullanici>/nexus.git && cd nexus && pip install .
```

### Kullanım
```bash
nexus                    # arayüzü aç, modeli ok tuşlarıyla seç
nexus -m 2               # doğrudan qwen2:0.5b ile başlat
nexus --list             # modelleri listele
nexus --morph kitaplarımızdan unforgettable   # sadece morfem analizi
```

| Komut | Açıklama |
|---|---|
| `/morph <kelime>` | Kelimeyi kök + eklerine ayırır |
| `/models` | Model değiştir |
| `/clear` | Ekranı ve sohbet geçmişini temizle |
| `/help` | Yardım |
| `/exit` | Çıkış (`/quit`, Ctrl+D) |

`Enter` gönderir, `Alt+Enter` (veya `Esc` ardından `Enter`) yeni satır ekler.

### Model karşılaştırması

| # | Model | Parametre | İndirme | RAM (yaklaşık) | Hız | Kalite | 512 MB'a sığar mı? |
|---|---|---|---|---|---|---|---|
| 1 | `smollm2:135m` | 135M | ~270 MB | ~300 MB | ★★★★★ | ★★☆☆☆ | ✅ |
| 2 | `qwen2:0.5b` | 500M | ~352 MB | ~480 MB | ★★★★☆ | ★★★☆☆ | ✅ (sınırda) |
| 3 | `tinyllama:latest` | 1.1B | ~638 MB | ~800 MB | ★★★☆☆ | ★★★☆☆ | ❌ uyarı verir |
| 4 | `phi3.5:mini` | 3.8B | ~2.2 GB | ~2.8 GB | ★★☆☆☆ | ★★★★★ | ❌ uyarı verir |

> RAM değerleri tahminidir; bağlam boyutu ve donanıma göre değişir. nexus düşük bellek için
> `num_thread=2`, `num_batch=128` ve geçmişi son 12 mesajla sınırlar.

### Ekran görüntüleri (ASCII)

```
nexus (smollm2:135m) › /morph evlendirecekler
╭──────────────────── /morph · Türkçe ────────────────────╮
│ evlendirecekler → ev + len + dir + ecek + ler            │
│ (kök + fiil yap. + ettir. + gelecek z. + çoğul)          │
╰──────────────────────────────────────────────────────────╯
  Morfem  Tür         Açıklama
  ev      kök         isim kökü: ev
  len     fiil yap.   isimden fiil yapım eki (-lAn)
  dir     ettir.      ettirgen çatı eki (-DIr): yaptırma
  ecek    gelecek z.  gelecek zaman eki (-(y)AcAk)
  ler     çoğul       3. çoğul şahıs eki (-lAr)
```

```
nexus (qwen2:0.5b) › Rust'ta ownership nedir?
nexus ›
Rust'ta her değerin tek bir sahibi (owner) vardır. Sahip kapsamdan çıkınca değer bırakılır.
┌──────────────────────────────────────┐
│ fn main() {                          │
│     let s = String::from("merhaba"); │
│     let t = s; // sahiplik t'ye geçti │
│ }                                    │
└──────────────────────────────────────┘
```

---

## 🇬🇧 English

### Features
- Claude Code–style colourful TUI (Rich + prompt_toolkit), streaming answers
- 100% local: 4 small Ollama models, no API keys, no cloud
- Lightweight: default model fits in ~300 MB RAM (512 MB budget); warnings for heavier models
- Morpheme teaching: `/morph unforgettable` → `un + forget + t + able`
- Built-in knowledge base for 29 programming languages
- Pygments syntax highlighting, multi-line input, command completion, persistent history

### Installation
- **Linux/macOS:** `curl -sSL https://raw.githubusercontent.com/<user>/nexus/main/install.sh | bash`
- **Windows:** `irm https://raw.githubusercontent.com/<user>/nexus/main/install.ps1 | iex`
- **Manual:** install [Ollama](https://ollama.com/download), run `ollama pull smollm2:135m`, then `pip install nexus-ai` (or `pip install .` from a clone).

### Usage
```bash
nexus                 # open the TUI and pick a model with arrow keys
nexus -m qwen2        # start with a specific model
nexus --morph unforgettable evlendirecekler
```
Commands: `/morph <word>`, `/models`, `/clear`, `/help`, `/exit`.

### Model comparison
See the table above: `smollm2:135m` (fastest, ~300 MB), `qwen2:0.5b` (multilingual, ~480 MB),
`tinyllama:latest` (~800 MB), `phi3.5:mini` (best quality, ~2.8 GB).

## License
MIT — see [LICENSE](LICENSE).
