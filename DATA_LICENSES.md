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

Vikipedi içeriği gösterilirken kaynağı ("Vikipedi, CC BY-SA 4.0") yanıtta belirtilir.
