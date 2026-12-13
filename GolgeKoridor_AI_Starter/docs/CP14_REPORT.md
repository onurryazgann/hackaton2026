# CP14 — Poligon seçimi ve coğrafi analiz

## Durum

Poligon seçimi etkin. Chrome üzerinde açık harita ve Google uydu görünümünde çizim ile uçtan uca analiz doğrulandı. CP15'e geçilmedi.

## Uygulama

- Leaflet ve Google haritası aynı GeoJSON Polygon AOI akışını kullanır: köşe ekleme, ön izleme, geri alma, tamamlama, Escape/iptal ve temizleme.
- GeoJSON doğrulaması kapalı halka, 3–500 köşe, sonlu koordinatlar, geçerli ve kesişmeyen şekil, alan sınırı ve bbox eşleştirmesini denetler. Eski bbox istekleri çalışır.
- Konarı SegFormer ve ESA WorldCover rasterları geometri maskesi ile kırpılır. Poligon dışı pikseller istatistik paydasından çıkar ve PNG katmanında saydam kalır.
- Yol kesimleri, metrik tamponlar ve planlama adayları poligonla sınırlanır.
- Çizim yeniden başladığında önceki oturumdan kalan köşe sayısı ve düğme durumları sıfırlanır. Bu, canlı kontrolde saptanan yanıltıcı “3 köşe seçildi” durumunu giderir.

## Doğrulama

- Chrome, http://127.0.0.1:8767/: Açık haritada üç köşeli 8.167 m² poligon tamamlandı; SegFormer analizi tamamlandı, %34,2 ağaç ve %100 geçerli görüntü gösterildi. Maske şeklin içinde kaldı.
- Aynı Chrome oturumunda Google uydu üzerinde yeni 4.363 m² poligon çizildi; analiz tamamlandı, %27,8 ağaç ve %100 geçerli görüntü gösterildi. Google görüntüsü yalnızca harita altlığı olarak kullanıldı.
- Başlangıçta sıfır köşe, pasif geri alma/tamamlama; üçüncü köşede etkin tamamlama ve ardından etkin “Analiz et” arayüzde görüldü.
- Python ve Node otomatik testleri, JavaScript sözdizimi ve diff boşluk kontrolü ayrıca çalıştırıldı.

## Sınır

Canlı tarayıcı denemesi Konarı pilotunda yapıldı. Bölgesel poligon davranışı otomatik testlerle kapsanır; her il ve bağlantı koşulu için canlı tarama yapılmadı.
