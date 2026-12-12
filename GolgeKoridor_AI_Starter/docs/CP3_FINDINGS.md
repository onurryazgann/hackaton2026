# CP3: OSM yol önceliği — 12 Aralık 2026

**Durum: Konarı Köyü kırsal pilotunda doğrulandı.** OpenStreetMap API v0.6 üzerinden küçük pilot alanı için 12 Aralık 2026'da indirilen gerçek OSM XML anlık görüntüsünde 1324 düğüm, 175 way ve 19 `highway` geometrisi vardır. Veri `data/roads/konari_osm.xml` ve kaynak/sha256/zaman bilgisi `konari_metadata.json` içinde tutulur. Her analiz sırasında yeni ağ isteği yapılmaz. Geniş çaplı API indirmesi amaçlanmaz.

Yol türleri ve `foot/access/sidewalk` etiketleri filtrelenir; açıkça yasaklı veya özel yollar elenir. Pilotta `footway` veya kaldırım etiketi yoktur: gösterilen yerleşim ve üçüncül yol geometrileri **yol eksenine dayanan belirsiz yaya koridoru temsilidir**. Bunlar gerçek kaldırım, yürüme güvenliği veya yaya sayısı kanıtı değildir. OSM verisi eksik olabilir.

Kesişim ve uzunluk hesabı EPSG:32636 metre gridinde yapılır. Yol AOI sınırına kırpılır ve en çok 75 m parçalara ayrılır. Her parçanın 10 m iki taraflı tamponu AOI'ye kırpılır; tampon EPSG:3857 mask gridine dönüştürülerek sınıf pikselleri ölçülür. `valid = mask != 255 (NoData) ve mask != 0 (Background)`; `Tree oranı = Tree/valid`. Geçerli tampon pikselleri <%60 ise öncelik **bilinmiyor**. NoData ve Background ayrı raporlanır. Yol geometrisi SegFormer Road sınıfından üretilmez; OSM kimliğiyle izlenebilir.

Prototip skor: `shade_need = 100 × (1 − Tree/valid)`; komşu düşük ağaç oranlı (<%25) yol parçalarının bağlı uzunluğundan `corridor_gain = 100 × min(gap_length/300 m, 1)`; `priority = 0,75 × shade_need + 0,25 × corridor_gain`. Komşuluk uç noktalar arasında en fazla 2 m uzaklıkla yaklaşık belirlenir. Ağırlıklar bilimsel olarak kalibre edilmemiştir. Bu skor gerçek gölge, sıcaklık, gün içi güneş açısı, insan trafiği veya dikim uygunluğu değildir. Haritada kırmızı yüksek, turuncu orta, yeşil düşük, gri belirsiz olarak görünür. Liste/harita tıklaması gerekçeyi ve veri kalitesini açar.

## Gerçek çalıştırma

- Windows RTX 4060 ile gerçek OSM + SegFormer API uçtan uca çalıştı. Tarayıcıda seçili AOI'de **4 yol kesimi** göründü. Örnek OSM `627772915`, 75 m kesim, 10 m tampon, geçerli görüntü %100, ağaç sınıfı %17,4, bağlı düşük ağaçlı kesim 195,08 m, öncelik **78,2/100**. Kesim seçilince bu nedenler göründü.
- `pytest -q`: **13 passed**. Sentetik testler metrik uzunluğu, erişim filtresini, NoData'yı ve bilinmeyen skoru; gerçek entegrasyon testi sınıf sayılarını, OSM geometrisini, GeoJSON'u ve CUDA aygıtını kontrol eder.
- `node --check frontend/app.js frontend/roads_ui.js` (ayrı çağrılar) ve `compileall` geçti. Bunlar yerel segmentasyon doğruluğunu ölçmez.

## Açık sınırlamalar

- Yerel etiketli referans yok; Tree/Road sınıfları için Karabük IoU, precision veya recall bilinmiyor. Yanlış ağaç sınıfı puanı da etkiler.
- Kaldırım ve yaya erişimi özelinde OSM etiketleri yok. Kesimler saha teyidi olmadan uygulama kararı değildir; mülkiyet, altyapı, eğim ve güvenlik kontrolü gerekir.
- Konarı Köyü, Karabük merkezi veya KBÜ kampüsü değildir. Bu AOI'ye ait skor başka illere genellenmez.
- Yaya önemi, durak/okul, termal risk, su potansiyeli ve ekolojik değer verisi henüz skora eklenmedi. CP4 planlama ve bütçe aşamasına bırakıldı.

Kaynak: OpenStreetMap contributors, ODbL 1.0; [OSM atıf ve lisans](https://www.openstreetmap.org/copyright), [API bbox tanımı](https://wiki.openstreetmap.org/wiki/API_v0.6). Veri türevi/dağıtımı bu lisans ve atıf koşullarına tabidir. Raster kaynağı için `docs/CP1_SOURCES.md`.
