# Veri lisansları / Data licenses

nexus'un **kodu** ve nexus için yazılmış her şey **CC0 1.0 Universal** ("No Rights Reserved",
kamu malı) ile yayınlanır — bkz. [LICENSE](LICENSE).

Paketteki bazı **veri dosyaları** başka kaynaklardan türetilmiştir. CC0, başkasına ait veriyi kamu
malı yapamayacağı için bu dosyalar kendi kaynaklarının lisansıyla gelir:

| Dosya | Kaynak | Lisans |
|---|---|---|
| `nexus/data/wordbank/*` | Kaikki.org — Türkçe Vikisözlük (Wiktionary) | CC BY-SA 3.0 / GFDL |
| `nexus/data/lexicon/*` — `w` etiketli kelimeler | Türkçe Vikipedi metninden sayılan kelime sıklıkları | CC BY-SA 4.0 |
| `nexus/data/forms/stems.tsv.gz` | Kökler: Türkçe Vikipedi kelime sıklıklarından seçilmiş isim/fiil kökleri (biçimler nexus'un çekim kurallarıyla üretilir) | CC BY-SA 4.0 |
| `nexus/data/lexicon/*` — `v` etiketli kelimeler | Vosk konuşma tanıma modellerinin sözlükleri (Alpha Cephei) | Apache 2.0 |
| `nexus/data/vocab60k.tsv.gz` — İngilizce kelimeler | zxcvbn sıklık listeleri (Dropbox) | MIT |
| `yerel_veri/vikipedi.db` (repoda değil, `tools/build_wiki.py` ile yerelde kurulur) | Türkçe Vikipedi | CC BY-SA 4.0 |
| `musix.txt` eğitim verisi ve `~/.nexus/sinir/nexus-musix.npz` (repoda değil; `tools/musix_veri.py` + `tools/sinir_egit.py`) | SymbTr makam müziği nota derlemi (MTG, Universitat Pompeu Fabra; K. Karaosmanoğlu, "A Turkish makam music symbolic database for music information retrieval: SymbTr", ISMIR 2012) | CC BY-NC-SA 4.0 — ağırlıkları ticari olmayan amaçla, kaynak belirterek ve aynı lisansla paylaş |
| `foto.txt` eğitim verisi ve `~/.nexus/sinir/nexus-foto.npz` (repoda değil; `tools/foto_veri.py` + `tools/sinir_egit.py`) | CIFAR-10 ve CIFAR-100 (A. Krizhevsky, "Learning Multiple Layers of Features from Tiny Images", 2009; University of Toronto) | Açık bir lisans belirtilmemiştir; kullanırken yukarıdaki teknik rapor kaynak gösterilir |
| `~/.nexus/sinir/*.npz` sinir ağı ağırlıkları (repoda değil; `tools/sinir_egit.py` ile eğitilir) | Dil modelleri: Türkçe Vikipedi metni (mini, core, deep) ve eğitimin yapıldığı makinedeki Python kaynak dosyaları + nexus'un dil paketleri (code). Kelime ağları: nexus'un kendi video/3B sözlükleri (video, 3d) | Vikipedi'den eğitilenler için CC BY-SA 4.0 kaynak belirtilir; kod ağı, eğitim makinesindeki paketlerin kendi lisanslarına tabi kaynaklardan öğrenir |

| `kod2*.u16` eğitim verisi ve `~/.nexus/sinir/nexus-code.npz` (repoda değil; `tools/kod_veri.py` + `tools/sinir_egit.py`) | Rosetta Code (`christopher/rosetta-code`, Hugging Face); CodeSearchNet (`code-search-net/code_search_net`; H. Husain ve ark., 2019); github-code-clean (`codeparrot/github-code-clean`) — **yalnızca serbest lisanslı dosyalar** (MIT, Apache-2.0, BSD, ISC, CC0, Unlicense …); nexus'un 135 dil paketi | Rosetta Code: GFDL 1.3; CodeSearchNet ve github-code-clean: her dosya kendi deposunun serbest lisansıyla. Ağ bu kaynaklardan öğrenir; ürettiği kod bunlardan birinin parçasına benzeyebilir |

Vikipedi içeriği gösterilirken kaynağı ("Vikipedi, CC BY-SA 4.0") yanıtta belirtilir.
