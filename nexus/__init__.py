"""nexus — terminalde çalışan, yerel öncelikli AI asistanı. Kendi kural tabanlı motorunu kullanır;
dış model ve API anahtarı gerektirmez, isterse /web ile kaynak doğrulaması yapabilir.

1.5.0: 35 programlama dili, nexus-video, nexus-3d, 60.000 kelimelik sözlük + 150.000 kayıtlı
kelime bankası, web araması ve sayfa üretimi.
1.6.0: her modelin kendi, sıfırdan eğitilen küçük sinir ağı (nexus/neural, ~10,8 M parametre; isteğe bağlı).
1.7.0: nexus-musix (Türkçe şarkı) ve nexus-foto (fotoğraf) modelleri; fotoğraf ve videoda 4K çıktı.
1.8.0: nexus-code 135 programlama dili (100 yeni dil paketi), 135 dille yeniden eğitilen kod ağı.
1.8.1: kod ağı 700.000 adım eğitildi; hazır örneği olmayan istekte taslak istenen dilde, dil denetimli.
1.9.0: nexus-code 2 — gerçek kodla eğitilen ~60 M parametreli BPE ağı kodu önce kendisi yazar;
derleyici/ayrıştırıcıdan (çalıştırmadan) geçen aday gösterilir, geçmezse paketteki örnek.
"""

__version__ = "1.9.0"
__all__ = ["__version__"]
