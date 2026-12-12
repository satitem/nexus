"""tools/make_kaggle_notebook.py — nexus'u Kaggle'da çalıştıran defteri (kaggle/nexus_kaggle.ipynb) üretir.

    python tools/make_kaggle_notebook.py

Defter: ortamı gösterir (CPU/GPU/TPU), nexus'u GitHub'dan indirir, isteğe bağlı testleri ve yerel
Vikipedi kurulumunu çalıştırır, `sor("...")` yardımcısı ve etkileşimli sohbet döngüsü verir.
nexus kural tabanlıdır (sinir ağı yok): TPU/GPU'yu kullanmaz, işlemcide çalışır.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "kaggle" / "nexus_kaggle.ipynb"

MD_INTRO = """# nexus — Kaggle'da çalıştır

**nexus**: Türkçe öncelikli, tamamen yerel, kural tabanlı yapay zekâ asistanı
([satitem/nexus](https://github.com/satitem/nexus), CC0).

**Önce şu ayar:** sağ panel → *Settings* → **Internet: On** (nexus GitHub'dan indirilir;
Kaggle bunun için telefon doğrulaması ister).

**Hızlandırıcı (Accelerator) hakkında dürüst not:** nexus kural tabanlıdır — sinir ağı ve tensör
hesabı yoktur. TPU ve GPU yalnızca sinir ağı hesabını hızlandırır; nexus'u "TPU'nun içine" koymak
mümkün değildir. *Accelerator: None* önerilir. TPU seçilirse de çalışır (TPU makinesinin işlemcisinde),
ama TPU boşta kalır ve haftalık TPU kotan harcanır. TPU makinesinin tek faydası çok çekirdekli
işlemcisidir: aşağıdaki **yerel Vikipedi kurulumu** orada daha hızlı biter.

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
    print("Not: nexus kural tabanlıdır (sinir ağı yok); hızlandırıcıyı kullanmaz, işlemcide çalışır.")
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


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [],
            "source": text.splitlines(keepends=True)}


CODE_CELLS = [C_ENV, C_INSTALL, C_TEST, C_WIKI, C_HELPER, C_EXAMPLES, C_CHAT, C_ZIP]


def build() -> dict:
    return {
        "cells": [md(MD_INTRO)] + [code(c) for c in CODE_CELLS],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes((json.dumps(build(), ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print("Defter:", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
