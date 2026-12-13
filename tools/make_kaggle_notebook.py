"""tools/make_kaggle_notebook.py — nexus'un iki Kaggle defterini üretir.

    python tools/make_kaggle_notebook.py

kaggle/nexus_kaggle.ipynb        nexus'u çalıştırır: ortam, GitHub'dan indirme, testler, yerel Vikipedi,
                                 `sor("...")` yardımcısı, etkileşimli sohbet. İşlemci yeterli.
kaggle/nexus_sinir_egitim.ipynb  her modelin sinir ağını sıfırdan eğitir (JAX; TPU v5e-8 önerilir):
                                 veri hazırlama, 10.000.000 adım hedefi, süre dolunca kaydet,
                                 önceki sürümün çıktısından kaldığı yerden devam.
colab/nexus_sinir_egitim_colab.ipynb  aynı eğitim Google Colab TPU'da; veri, denetim noktaları ve
                                 ağırlıklar Google Drive'da durur, her oturum kaldığı yerden sürer.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "kaggle" / "nexus_kaggle.ipynb"
OUT_TRAIN = ROOT / "kaggle" / "nexus_sinir_egitim.ipynb"
OUT_COLAB = ROOT / "colab" / "nexus_sinir_egitim_colab.ipynb"

MD_INTRO = """# nexus — Kaggle'da çalıştır

**nexus**: Türkçe öncelikli, tamamen yerel, kural tabanlı yapay zekâ asistanı
([satitem/nexus](https://github.com/satitem/nexus), CC0).

**Önce şu ayar:** sağ panel → *Settings* → **Internet: On** (nexus GitHub'dan indirilir;
Kaggle bunun için telefon doğrulaması ister).

**Hızlandırıcı (Accelerator):** bu defter için *None* yeterli. nexus'un asıl motoru kural tabanlıdır;
modellerin küçük sinir ağları (~10,8 M parametre) cevap verirken numpy ile işlemcide çalışır. TPU,
ağları **eğitmek** içindir: bunun için `nexus_sinir_egitim.ipynb` defterini kullan. Eğitilmiş ağları
burada kullanmak için o defterin çıktısını *Add Input* ile ekle — `nexus-sinir/` klasörü kendiliğinden
bulunur (`sor("/sinir")` durumu gösterir).

Hücreleri sırayla çalıştır (*Run All* de olur; sohbet döngüsü yalnız etkileşimli oturumda soru sorar).
"""

C_ENV = r'''# 1) Ortam: Python, işlemci, bellek, hızlandırıcı
import glob, multiprocessing, os, platform, shutil, sys

print("Python", sys.version.split()[0], "·", platform.platform())
print("İşlemci çekirdeği:", multiprocessing.cpu_count())
try:
    import psutil
    print("RAM: %.0f GB" % (psutil.virtual_memory().total / 1e9))
except Exception:
    pass
TPU = bool(os.environ.get("TPU_NAME") or os.environ.get("TPU_ACCELERATOR_TYPE")
           or os.environ.get("XRT_TPU_CONFIG") or glob.glob("/dev/accel*"))
GPU = shutil.which("nvidia-smi") is not None
print("Hızlandırıcı:", "TPU" if TPU else ("GPU" if GPU else "yok (yalnız CPU)"))
if TPU or GPU:
    print("Not: bu defter hızlandırıcıyı kullanmaz (cevaplar işlemcide). Eğitim için: nexus_sinir_egitim.ipynb")
'''

C_INSTALL = r'''# 2) nexus'u indir ve yükle
import os, subprocess, sys

KAGGLE = os.path.isdir("/kaggle/working")
CALISMA = "/kaggle/working" if KAGGLE else os.path.abspath(".")
HEDEF = os.environ.get("NEXUS_KAYNAK") or os.path.join(CALISMA, "nexus-kaynak")
REPO = "https://github.com/satitem/nexus.git"

if not os.path.isdir(os.path.join(HEDEF, "nexus")):
    r = subprocess.run(["git", "clone", "--depth", "1", REPO, HEDEF], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-800:])
        raise SystemExit("İndirilemedi. Kaggle'da sağ panel → Settings → Internet: On yapıp bu hücreyi tekrar çalıştır.")
if not os.environ.get("NEXUS_KURULUM_ATLA"):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "rich>=13", "prompt_toolkit>=3", "pygments>=2"],
                   check=False)
if HEDEF not in sys.path:
    sys.path.insert(0, HEDEF)
os.environ.setdefault("PYTHONUTF8", "1")
os.environ["NEXUS_OUT"] = os.path.join(CALISMA, "nexus-ciktilar")   # video, 3D, web, kod çıktıları

# Eğitilmiş sinir ağları: eğitim defterinin çıktısı girdi olarak eklendiyse onu kullan
import glob
for npz in sorted(glob.glob("/kaggle/input/**/nexus-sinir/nexus-*.npz", recursive=True)):
    os.environ["NEXUS_SINIR"] = os.path.dirname(npz)
if os.environ.get("NEXUS_SINIR"):
    print("Sinir ağları:", os.environ["NEXUS_SINIR"])
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "numpy"], check=False)

import nexus
print("nexus", nexus.__version__, "hazır →", os.path.dirname(nexus.__file__))
'''

C_TEST = r'''# 3) (İsteğe bağlı) birim testleri — ~1 dakika
TESTLERI_CALISTIR = True

if TESTLERI_CALISTIR:
    import subprocess, sys
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "."],
                       cwd=HEDEF, capture_output=True, text=True, env=dict(os.environ, PYTHONUTF8="1"))
    satirlar = (r.stdout + r.stderr).strip().splitlines()
    print("\n".join(satirlar[-6:]))
'''

C_WIKI = r'''# 4) (İsteğe bağlı) Yerel Türkçe Vikipedi — ~1 GB indirme + kurulum (CPU'da ~15-25 dk, TPU makinesinde daha kısa)
#    Kurulunca "Atatürk kimdir", "fotosentez nedir" gibi sorular internetsiz cevaplanır.
VIKIPEDI_KUR = False

import multiprocessing, os, subprocess, sys, urllib.request

VIKI_DB = os.path.join(CALISMA, "yerel_veri", "vikipedi.db")
if VIKIPEDI_KUR and not os.path.exists(VIKI_DB):
    dump = "/tmp/trwiki-latest-pages-articles.xml.bz2" if KAGGLE else os.path.join(CALISMA, "trwiki.xml.bz2")
    if not os.path.exists(dump):
        url = "https://dumps.wikimedia.org/trwiki/latest/trwiki-latest-pages-articles.xml.bz2"
        print("İndiriliyor:", url)
        req = urllib.request.Request(url, headers={"User-Agent": "nexus-kaggle/1.5"})
        with urllib.request.urlopen(req) as r, open(dump + ".part", "wb") as f:
            while True:
                blok = r.read(1 << 22)
                if not blok:
                    break
                f.write(blok)
        os.replace(dump + ".part", dump)
    isci = max(2, multiprocessing.cpu_count() - 1)
    subprocess.run([sys.executable, "-B", os.path.join(HEDEF, "tools", "build_wiki.py"), dump,
                    "--cikti", os.path.dirname(VIKI_DB), "--isci", str(isci), "--config-yazma"],
                   check=True, cwd=HEDEF)
if os.path.exists(VIKI_DB):
    os.environ["NEXUS_WIKI_DB"] = VIKI_DB
    from nexus import wiki
    wiki.reset()
    print("Yerel Vikipedi:", wiki.stats())
else:
    print("Yerel Vikipedi kurulmadı (VIKIPEDI_KUR = True yaparak kurabilirsin). "
          "nexus yine çalışır; ansiklopedi sorularında Internet açıksa web'e bakar.")
'''

C_HELPER = r'''# 5) Sohbet yardımcısı: sor("soru") ya da sor("soru", "nexus-code")
from nexus.answer import AnswerEngine
from nexus.models import MODELS, get_model

try:
    from IPython.display import Markdown, display
except Exception:                       # Jupyter dışında düz metin
    Markdown, display = str, print

MODEL = "nexus-deep"                    # nexus-mini · nexus-core · nexus-code · nexus-deep · nexus-video · nexus-3d
_motorlar = {}


def sor(soru, model=None):
    m = get_model(model or MODEL)
    if m is None:
        print("Böyle bir model yok. Modeller:", ", ".join(x.key for x in MODELS))
        return None
    motor = _motorlar.setdefault(m.key, AnswerEngine(m))
    cevap = motor.answer_ex(soru)
    display(Markdown("**%s** · _%s_\n\n%s" % (m.display, cevap.source or "nexus", cevap.text)))
    for a in cevap.artifacts:
        if a.path:
            print("📁 %s: %s" % (a.kind, a.path))
    return cevap


print("Modeller:", " · ".join(m.display for m in MODELS))
'''

C_EXAMPLES = r'''# 6) Örnekler
sor("kaç kelime biliyorsun")
sor("öğretmenlerimizden kelimesi var mı")
sor("pyhton da fibonaci yaz", "nexus-code")
sor("kırmızı küp", "nexus-3d");
'''

C_CHAT = r'''# 7) Etkileşimli sohbet — yaz, Enter'a bas. "/model nexus-code" modeli değiştirir, "çık" bitirir.
print("nexus sohbet (%s) — çıkmak için: çık" % get_model(MODEL).display)
while True:
    try:
        s = input("sen › ").strip()
    except Exception:                   # Run All / kayıtlı çalıştırmada girdi yok
        print("(Etkileşimli girdi yok; sohbet için bu hücreyi düzenleme ekranında çalıştır.)")
        break
    if s.lower() in ("çık", "cik", "exit", "quit", "/cikis"):
        break
    if s in ("/models", "/modeller"):
        print("Modeller:", " · ".join(m.display for m in MODELS), "— değiştirmek için: /model nexus-code")
        continue
    if s.startswith("/model "):
        yeni = get_model(s.split(None, 1)[1])
        if yeni:
            MODEL = yeni.key
        print("Model:", yeni.display if yeni else "bulunamadı")
        continue
    if s:
        sor(s)
'''

C_ZIP = r'''# 8) Üretilen dosyaları (video, 3D, web, kod) tek zip yap → sağ panel Output'tan indir
import shutil
kok = os.environ["NEXUS_OUT"]
if os.path.isdir(kok) and any(os.scandir(kok)):
    print("Zip:", shutil.make_archive(os.path.join(CALISMA, "nexus-ciktilar"), "zip", kok))
else:
    print("Henüz üretilmiş dosya yok.")
'''


T_INTRO = """# nexus — sinir ağlarını sıfırdan eğit (TPU)

nexus'un altı modelinin her birinin kendi küçük sinir ağı var (~10,8 milyon parametre, d=384, 6 katman).
Hazır ağırlık yok: bu defter ağları **rastgele başlangıçtan** eğitir.

| Model | Ağ | Eğitim verisi |
|---|---|---|
| nexus-mini | karakter dil modeli (256 bağlam) | Türkçe Vikipedi madde girişleri |
| nexus-core | karakter dil modeli (256 bağlam) | Türkçe Vikipedi |
| nexus-deep | karakter dil modeli (512 bağlam) | Türkçe Vikipedi |
| nexus-code | ~60 M parametreli BPE dil modeli (512 bağlam, d=640, 10 katman) | Rosetta Code, CodeSearchNet, github-code-clean (yalnız serbest lisans) + nexus'un 135 dil örneği |
| nexus-video | kelime sınıflandırıcı | nexus-video sözlüğünden üretilen yazım hatalı/ekli kelimeler |
| nexus-3d | kelime sınıflandırıcı | nexus-3d sözlüğünden üretilen yazım hatalı/ekli kelimeler |

**Ayarlar (sağ panel → Settings):** *Accelerator:* **TPU v5e-8** · *Internet:* **On**.
Altı ağ TPU'nun ayrı çekirdeklerinde aynı anda eğitilir.

**Arka planda çalıştır:** *Save Version → Save & Run All (Commit)*. Oturum süresi (TPU'da 9 saat)
dolmadan ağlar kaydedilir. Hedef: her ağ için **10.000.000 adım**; bitmezse
**kaldığı yerden devam:** yeni sürümde *Add Input → Your Work →* bu defterin önceki sürümü
seçilip yeniden *Save & Run All*. Denetim noktaları kendiliğinden bulunur.

**Çıktı:** `/kaggle/working/nexus-sinir/<model>.npz` (+ `nexus-sinir.zip`). Kendi bilgisayarında
kullanmak için bu dosyaları `~/.nexus/sinir/` klasörüne koy (ya da `NEXUS_SINIR` ortam
değişkeniyle göster); nexus'ta `/sinir` durumu gösterir. Ağırlık yoksa nexus yalnızca kurallarla çalışır.
"""

T_ENV = r'''# 1) Ortam: JAX ve hızlandırıcı
import os, subprocess, sys, time
T0 = time.time()
try:
    import jax
except Exception:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "jax"], check=False)
    import jax
print("JAX", jax.__version__, "·", jax.default_backend(), "·", len(jax.devices()), "çekirdek")
print(jax.devices())
OTURUM_SAAT = 9.0 if jax.default_backend() == "tpu" else 12.0
if jax.default_backend() == "cpu":
    print("UYARI: hızlandırıcı yok — eğitim işlemcide çok yavaş olur. Settings → Accelerator → TPU v5e-8")
'''

T_INSTALL = r'''# 2) nexus'u indir
KAGGLE = os.path.isdir("/kaggle/working")
CALISMA = "/kaggle/working" if KAGGLE else os.path.abspath(".")
HEDEF = os.environ.get("NEXUS_KAYNAK") or os.path.join(CALISMA, "nexus-kaynak")
REPO = "https://github.com/satitem/nexus.git"
if not os.path.isdir(os.path.join(HEDEF, "nexus")):
    r = subprocess.run(["git", "clone", "--depth", "1", REPO, HEDEF], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-800:])
        raise SystemExit("İndirilemedi. Settings → Internet: On yapıp bu hücreyi tekrar çalıştır.")
for p in (HEDEF, os.path.join(HEDEF, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("PYTHONUTF8", "1")
import nexus
print("nexus", nexus.__version__, "→", HEDEF)
'''

T_SETTINGS = r'''# 3) Ayarlar
HEDEF_ADIM = 10_000_000          # her ağ için toplam eğitim adımı
MODELLER = "nexus-mini,nexus-core,nexus-deep,nexus-code,nexus-video,nexus-3d"
VERI = "/tmp/sinir-veri" if KAGGLE else os.path.join(CALISMA, "sinir-veri")   # büyük; çıktıya girmez
CIKTI = os.path.join(CALISMA, "nexus-sinir")                                   # ağırlıklar + denetim noktaları
DEVAM = ["/kaggle/input"] if os.path.isdir("/kaggle/input") else []            # önceki sürümün çıktısı
WIKI_MB, GIRIS_MB, KOD_MB, KELIME_ORNEK = 600, 200, 300, 3_000_000
os.makedirs(VERI, exist_ok=True)
os.makedirs(CIKTI, exist_ok=True)
'''

T_DATA = r'''# 4) Eğitim verisi: Türkçe Vikipedi dökümü (~1 GB) + kod + video/3B kelime örnekleri
import multiprocessing, urllib.request
dump = os.path.join(VERI, "trwiki-latest-pages-articles.xml.bz2")
gerekli = ["wiki.txt", "wiki-giris.txt", "video-kelime.tsv", "3d-kelime.tsv"]
if "nexus-code" in MODELLER and not os.path.exists(os.path.join(VERI, "kod2.u16")):
    import kod_veri          # 1.9.0: gerçek kod verisi (Rosetta Code, CodeSearchNet, github-code-clean) + BPE
    kod_veri.main(["--indir", "--hf", os.path.join(VERI, "hf"), "--cikti", VERI])
if not all(os.path.exists(os.path.join(VERI, f)) for f in gerekli):
    if not os.path.exists(dump):
        url = "https://dumps.wikimedia.org/trwiki/latest/trwiki-latest-pages-articles.xml.bz2"
        print("İndiriliyor:", url, flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "nexus-kaggle/1.6"})
        with urllib.request.urlopen(req) as r, open(dump + ".part", "wb") as f:
            while True:
                blok = r.read(1 << 22)
                if not blok:
                    break
                f.write(blok)
        os.replace(dump + ".part", dump)
    import sinir_veri
    sinir_veri.main(["--cikti", VERI, "--dump", dump, "--isci", str(max(2, multiprocessing.cpu_count() - 1)),
                     "--sadece", "wiki,kelime", "--wiki-mb", str(WIKI_MB), "--giris-mb", str(GIRIS_MB),
                     "--kelime-ornek", str(KELIME_ORNEK)])
for f in gerekli:
    print("%-18s %8.1f MB" % (f, os.path.getsize(os.path.join(VERI, f)) / 1e6))
print("veri hazır · %.1f dk" % ((time.time() - T0) / 60))
'''

T_TRAIN = r'''# 5) Eğitim — oturum süresi dolmadan kaydeder (ilerleme her dakika yazılır)
import sinir_egit
kalan_saat = OTURUM_SAAT - (time.time() - T0) / 3600 - 0.45       # kayıt + çıktı yükleme payı
print("Bu oturumdaki eğitim süresi: %.2f saat" % kalan_saat, flush=True)
args = ["--veri", VERI, "--cikti", CIKTI, "--modeller", MODELLER, "--adim", str(HEDEF_ADIM),
        "--sure-saat", "%.3f" % max(0.1, kalan_saat), "--kayit-dakika", "30"]
for d in DEVAM:
    args += ["--devam", d]
sinir_egit.main(args)
'''

T_SUMMARY = r'''# 6) Sonuç: ağırlıklar, kısa deneme ve indirilecek zip
import glob, shutil, zipfile
os.environ["NEXUS_SINIR"] = CIKTI
from nexus import neural
neural.reset()
from nexus.answer import AnswerEngine
from nexus.models import get_model
print(AnswerEngine(get_model("nexus-core")).answer("/sinir"))
for m, soru in (("nexus-core", "/sinir yaz Ankara"), ("nexus-mini", "/sinir yaz İstanbul"),
                ("nexus-deep", "/sinir yaz Türkiye"), ("nexus-code", "/sinir yaz def fibonacci(n):"),
                ("nexus-3d", "/sinir eşle kırmzı kübü silndir"), ("nexus-video", "/sinir eşle gün batımnda teknee")):
    print("\n=== %s · %s\n%s" % (m, soru, AnswerEngine(get_model(m)).answer(soru)[:900]))
zip_yol = os.path.join(CALISMA, "nexus-sinir.zip")
with zipfile.ZipFile(zip_yol, "w", zipfile.ZIP_STORED) as z:
    for f in sorted(glob.glob(os.path.join(CIKTI, "nexus-*.npz"))):
        z.write(f, os.path.basename(f))
    if os.path.exists(os.path.join(CIKTI, "gunluk.csv")):
        z.write(os.path.join(CIKTI, "gunluk.csv"), "gunluk.csv")
print("\nİndir:", zip_yol, "%.1f MB" % (os.path.getsize(zip_yol) / 1e6))
print("Kaynak klasörü çıktıya girmesin diye siliniyor:", HEDEF)
shutil.rmtree(HEDEF, ignore_errors=True)
'''


K_INTRO = """# nexus — sinir ağlarını sıfırdan eğit (Google Colab TPU)

nexus'un sekiz modelinin kendi küçük sinir ağları (~10,8 milyon parametre) rastgele başlangıçtan
eğitilir; hazır ağırlık ya da dış model yoktur. Hangi ağların eğitileceği 4. hücrede (`MODELLER`). Ayrıntı: [satitem/nexus](https://github.com/satitem/nexus).

1. **Çalışma zamanı → Çalışma zamanı türünü değiştir → TPU** (Google AI Pro / Colab Pro ile daha
   güçlü TPU ve daha uzun oturum gelir).
2. **Çalışma zamanı → Tümünü çalıştır.** 2. hücre Google Drive izni ister: izin ver.
3. Her şey Drive'da `nexus-sinir/` klasöründe durur: hazırlanan veri (`veri/`), denetim noktaları
   ve ağırlıklar (`egitim/`), ilerleme günlüğü (`egitim/gunluk.csv`).

**Oturum koparsa ya da süre dolarsa:** defteri yeniden aç, *Tümünü çalıştır*. Veri yeniden
hazırlanmaz, eğitim Drive'daki son denetim noktasından (en fazla 20 dakika geriden) sürer.
Hedef her ağ için **10.000.000 adım**. Colab'da sekme açık kalmalı.

**Drive izni verilemezse** (ör. gece gözetimsiz başlatıldıysa): terminalde `touch /content/drive-yok`
yazıp *Tümünü çalıştır*; eğitim VM diskine yazılır, 8. hücre Drive izni verilene kadar (en çok 8 saat)
bekler ve sonra yeni ağırlıkları Drive'a kopyalar (eski dosyalar `nexus-sinir/yedek-*` klasörüne).

**Ağırlıkları kullanmak:** `egitim/nexus-*.npz` dosyalarını bilgisayarında `~/.nexus/sinir/`
klasörüne koy; nexus'ta `/sinir` durumu gösterir.
"""

K_ENV = r'''# 1) Ortam: JAX ve TPU
import os, subprocess, sys, time
T0 = time.time()
try:
    import jax
except Exception:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "jax[tpu]"], check=False)
    import jax
print("JAX", jax.__version__, "·", jax.default_backend(), "·", len(jax.devices()), "çekirdek")
print(jax.devices())
if jax.default_backend() != "tpu":
    print("UYARI: TPU yok — Çalışma zamanı → Çalışma zamanı türünü değiştir → TPU, sonra Tümünü çalıştır.")
'''

K_DRIVE = r'''# 2) Google Drive: veri, denetim noktaları ve ağırlıklar burada kalır (izin penceresinde izin ver)
from google.colab import drive
KOK = "/content/drive/MyDrive/nexus-sinir"
if os.path.exists("/content/drive-yok"):     # Drive izni verilmeyen oturum: çıktı VM diskine yazılır
    KOK = "/content/nexus-sinir"
    print("UYARI: Drive bağlı değil; çıktı VM diskinde (oturum kapanınca silinir):", KOK)
else:
    drive.mount("/content/drive")
os.makedirs(os.path.join(KOK, "veri"), exist_ok=True)
os.makedirs(os.path.join(KOK, "egitim"), exist_ok=True)
print("Drive klasörü:", KOK)
'''

K_INSTALL = r'''# 3) nexus'u indir
HEDEF = "/content/nexus-kaynak"
if not os.path.isdir(os.path.join(HEDEF, "nexus")):
    r = subprocess.run(["git", "clone", "--depth", "1", "https://github.com/satitem/nexus.git", HEDEF],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-800:])
        raise SystemExit("nexus indirilemedi.")
# Eski kod yaması (kod-yama.tgz) artık uygulanmaz: 1.8.0'dan beri tüm kod GitHub'da; eski yama yeni kodu ezerdi.
for p in (HEDEF, os.path.join(HEDEF, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("PYTHONUTF8", "1")
import nexus
print("nexus", nexus.__version__)
'''

K_SETTINGS = r'''# 4) Ayarlar
HEDEF_ADIM = 10_000_000          # her ağ için toplam eğitim adımı
MODELLER = "nexus-mini,nexus-core,nexus-deep,nexus-code,nexus-video,nexus-3d,nexus-musix,nexus-foto"
OTURUM_SAAT = 11.5               # bu oturumda en fazla eğitim süresi (Colab oturum sınırının altında tut)
VERI = "/content/sinir-veri"     # hızlı yerel disk; Drive'daki kopyadan doldurulur
CIKTI = os.path.join(KOK, "egitim")
WIKI_MB, GIRIS_MB, KOD_MB, KELIME_ORNEK = 600, 200, 300, 3_000_000
GEREKLI = ["wiki.txt", "wiki-giris.txt", "video-kelime.tsv", "3d-kelime.tsv"]   # kod2: 5. hücre ayrı kurar
MUSIX = ["musix.txt", "musix-sinama.txt"]   # nexus-musix: SymbTr makam müziği derlemi (CC BY-NC-SA 4.0)
CIFAR = ["cifar-10-binary.tar.gz", "cifar-100-binary.tar.gz"]   # nexus-foto: CIFAR-10/100 (Krizhevsky 2009)
os.makedirs(VERI, exist_ok=True)
'''

K_DATA = r'''# 5) Eğitim verisi — ilk oturumda hazırlanıp Drive'a yazılır (~30 dk), sonraki oturumlarda kopyalanır
import multiprocessing, shutil, urllib.request
DRIVE_VERI = os.path.join(KOK, "veri")
KOD2 = ["kod2.u16", "kod2-sinama.u16", "kod2-bpe.json"]   # 1.9.0: gerçek kod verisi + BPE (tools/kod_veri.py)
if "nexus-code" in MODELLER and not os.path.exists(os.path.join(VERI, "kod2.u16")):
    if all(os.path.exists(os.path.join(DRIVE_VERI, f)) for f in KOD2):
        for f in KOD2:
            shutil.copyfile(os.path.join(DRIVE_VERI, f), os.path.join(VERI, f))
        print("kod verisi (kod2, BPE) Drive'dan kopyalandı")
    else:                                         # ~3,3 GB parquet indirilir (yalnız bu VM'e), ~5 dk
        import kod_veri
        kod_veri.main(["--indir", "--hf", "/content/hf", "--cikti", VERI])
        for f in KOD2 + ["kod2-ozet.json"]:
            shutil.copyfile(os.path.join(VERI, f), os.path.join(DRIVE_VERI, f))
        shutil.rmtree("/content/hf", ignore_errors=True)
        print("kod verisi (kod2, BPE) hazırlandı ve Drive'a yazıldı")
if "nexus-musix" in MODELLER:
    if all(os.path.exists(os.path.join(DRIVE_VERI, f)) for f in MUSIX):
        for f in MUSIX:
            shutil.copyfile(os.path.join(DRIVE_VERI, f), os.path.join(VERI, f))
    else:
        if not os.path.isdir("/content/symbtr/txt"):
            subprocess.run("git clone -q --depth 1 --filter=blob:none --sparse https://github.com/MTG/SymbTr.git "
                           "/content/symbtr && cd /content/symbtr && git sparse-checkout set txt",
                           shell=True, check=True)
        import musix_veri
        musix_veri.main(["--kaynak", "/content/symbtr/txt", "--cikti", VERI])
        for f in MUSIX + ["musix-ozet.json"]:
            shutil.copyfile(os.path.join(VERI, f), os.path.join(DRIVE_VERI, f))
    print("musix verisi hazır")
if "nexus-foto" in MODELLER and not os.path.exists(os.path.join(VERI, "foto.txt")):
    FOTO = os.path.join(KOK, "foto")              # ikili arşivler (~330 MB) Drive'da saklanır; veri her oturumda kurulur
    os.makedirs(FOTO, exist_ok=True)
    arsivler = [os.path.join(FOTO, f) for f in CIFAR]
    for a in arsivler:
        if not os.path.exists(a):
            print("İndiriliyor:", os.path.basename(a), flush=True)
            urllib.request.urlretrieve("https://www.cs.toronto.edu/~kriz/" + os.path.basename(a), a + ".part")
            os.replace(a + ".part", a)
    import foto_veri
    foto_veri.main(["--kaynak", *arsivler, "--cikti", VERI])
    print("foto verisi hazır")
if all(m.strip() in ("nexus-musix", "nexus-foto", "nexus-code") for m in MODELLER.split(",")):
    GEREKLI = []                                  # yalnızca musix/foto/code: Vikipedi verisi gerekmez
if all(os.path.exists(os.path.join(DRIVE_VERI, f)) for f in GEREKLI):
    for f in GEREKLI:
        if not os.path.exists(os.path.join(VERI, f)):
            shutil.copyfile(os.path.join(DRIVE_VERI, f), os.path.join(VERI, f))
    print("veri Drive'dan kopyalandı")
else:
    dump = "/content/trwiki-latest-pages-articles.xml.bz2"
    if not os.path.exists(dump):
        url = "https://dumps.wikimedia.org/trwiki/latest/trwiki-latest-pages-articles.xml.bz2"
        print("İndiriliyor:", url, flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "nexus-colab/1.6"})
        with urllib.request.urlopen(req) as r, open(dump + ".part", "wb") as f:
            while True:
                blok = r.read(1 << 22)
                if not blok:
                    break
                f.write(blok)
        os.replace(dump + ".part", dump)
    import sinir_veri
    sinir_veri.main(["--cikti", VERI, "--dump", dump, "--isci", str(max(2, multiprocessing.cpu_count() - 1)),
                     "--sadece", "wiki,kelime", "--wiki-mb", str(WIKI_MB), "--giris-mb", str(GIRIS_MB),
                     "--kelime-ornek", str(KELIME_ORNEK)])
    for f in GEREKLI:
        shutil.copyfile(os.path.join(VERI, f), os.path.join(DRIVE_VERI, f))
    os.remove(dump)
    print("veri Drive'a yazıldı")
for f in GEREKLI:
    print("%-18s %8.1f MB" % (f, os.path.getsize(os.path.join(VERI, f)) / 1e6))
print("veri hazır · %.1f dk" % ((time.time() - T0) / 60))
'''

K_TRAIN = r'''# 6) Eğitim — her 20 dakikada Drive'a kaydeder; süre dolunca son kez kaydedip durur
for _m in [m for m in list(sys.modules) if m == "sinir_egit" or m == "nexus" or m.startswith("nexus.")]:
    del sys.modules[_m]                           # yeniden çalıştırmada güncel kodu yükle
import sinir_egit
kalan_saat = OTURUM_SAAT - (time.time() - T0) / 3600
print("Bu oturumdaki eğitim süresi: %.2f saat" % kalan_saat, flush=True)
sinir_egit.main(["--veri", VERI, "--cikti", CIKTI, "--modeller", MODELLER, "--adim", str(HEDEF_ADIM),
                 "--sure-saat", "%.3f" % max(0.1, kalan_saat), "--kayit-dakika", "20"])
'''

K_SUMMARY = r'''# 7) Sonuç: ağların durumu ve kısa deneme
os.environ["NEXUS_SINIR"] = CIKTI
from nexus import neural
neural.reset()
from nexus.answer import AnswerEngine
from nexus.models import get_model
print(AnswerEngine(get_model("nexus-core")).answer("/sinir"))
for m, soru in (("nexus-core", "/sinir yaz Ankara"), ("nexus-mini", "/sinir yaz İstanbul"),
                ("nexus-deep", "/sinir yaz Türkiye"), ("nexus-code", "/sinir yaz def fibonacci(n):"),
                ("nexus-3d", "/sinir eşle kırmzı kübü silndir"), ("nexus-video", "/sinir eşle gün batımnda teknee"),
                ("nexus-musix", "hicaz makamında 20 saniyelik bir şarkı"), ("nexus-foto", "kedi fotoğrafı yap")):
    print("\n=== %s · %s\n%s" % (m, soru, AnswerEngine(get_model(m)).answer(soru)[:900]))
print("\nAğırlıklar:", CIKTI)
'''

K_DRIVE_COPY = r'''# 8) Drive izni bu oturumda verilmediyse: izin verilene kadar (en çok 8 saat) bekle, sonra yeni ağırlıkları Drive'a kopyala
DRIVE_KOK = "/content/drive/MyDrive/nexus-sinir"
if KOK != DRIVE_KOK:
    import glob
    t_bas = time.time()
    while not os.path.isdir("/content/drive/MyDrive") and time.time() - t_bas < 8 * 3600:
        try:
            drive.mount("/content/drive", timeout_ms=600_000)
        except Exception:
            print(time.strftime("%H:%M"), "Drive izni bekleniyor: açılan pencerede 'Google Drive'a bağlan'", flush=True)
            time.sleep(30)
    if os.path.isdir("/content/drive/MyDrive"):
        hedef = os.path.join(DRIVE_KOK, "egitim")
        # eski dosyalar egitim/ dışına yedeklenir: devam ederken eski denetim noktası seçilmesin
        yedek = os.path.join(DRIVE_KOK, "yedek-" + time.strftime("%Y%m%d-%H%M"))
        modeller = [m.strip() for m in MODELLER.split(",") if m.strip()]
        for f in sorted(glob.glob(os.path.join(CIKTI, "**", "*"), recursive=True)):
            ad = os.path.basename(f)
            if not os.path.isfile(f) or ".tmp." in ad:
                continue
            rel = os.path.relpath(f, CIKTI)
            if ad == "gunluk.csv":
                rel = "gunluk-" + time.strftime("%Y%m%d-%H%M") + ".csv"
            elif not any(ad.startswith(m + ".") for m in modeller):
                continue
            d = os.path.join(hedef, rel)
            if os.path.exists(d):
                os.makedirs(os.path.dirname(os.path.join(yedek, rel)), exist_ok=True)
                shutil.move(d, os.path.join(yedek, rel))
                print("eski dosya yedeklendi:", os.path.join(yedek, rel))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copyfile(f, d)
            print("Drive'a kopyalandı: %s (%.1f MB)" % (d, os.path.getsize(d) / 1e6))
    else:
        print("Drive izni gelmedi; ağırlıklar yalnızca VM diskinde:", CIKTI)
else:
    print("Drive bağlı; ağırlıklar zaten Drive'da:", CIKTI)
'''


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [],
            "source": text.splitlines(keepends=True)}


CODE_CELLS = [C_ENV, C_INSTALL, C_TEST, C_WIKI, C_HELPER, C_EXAMPLES, C_CHAT, C_ZIP]


TRAIN_CELLS = [T_ENV, T_INSTALL, T_SETTINGS, T_DATA, T_TRAIN, T_SUMMARY]
COLAB_CELLS = [K_ENV, K_DRIVE, K_INSTALL, K_SETTINGS, K_DATA, K_TRAIN, K_SUMMARY, K_DRIVE_COPY]


def build(kind: str = "run") -> dict:
    if kind == "train":
        cells = [md(T_INTRO)] + [code(c) for c in TRAIN_CELLS]
    elif kind == "colab":
        cells = [md(K_INTRO)] + [code(c) for c in COLAB_CELLS]
    else:
        cells = [md(MD_INTRO)] + [code(c) for c in CODE_CELLS]
    meta = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    }
    if kind == "colab":
        meta["accelerator"] = "TPU"
        meta["colab"] = {"provenance": [], "gpuType": "V5E1"}
    return {
        "cells": cells,
        "metadata": meta,
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for path, kind in ((OUT, "run"), (OUT_TRAIN, "train"), (OUT_COLAB, "colab")):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((json.dumps(build(kind), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
        print("Defter:", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
