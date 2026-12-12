# Teknik kararlar — 12 Aralık 2026

| Karar | Gerekçe ve sınır |
|---|---|
| Karabük Konarı Köyü pilotu | İzinli, koordinatlı yüksek çözünürlüklü ortofoto bulundu. Kent merkezi ve KBÜ için eşdeğer veri doğrulanmadı; bu alanları analiz ediyormuş gibi göstermiyoruz. |
| Pinlenmiş SegFormer | OpenEarthMap sınıflarına uygun gerçek ön eğitimli model; kendi eğitilmiş modelimiz değil. Yerel etiket olmadığından doğruluk/IoU bilinmiyor. |
| Tek origin FastAPI + yerel Leaflet | Kurulum ve demo akışı basit; tarayıcı ekran görüntüsü modele gönderilmiyor. |
| OSM yol ekseni | Gerçek yaya güzergâhı/kaldırım etiketleri eksik; eksen yalnız koridor vekili. |
| Metrik EPSG:32636 | Mesafe ve geometrik alan metreyle; raster EPSG:3857 ve WGS84 web görüntüsü ayrı. |
| Koşullu su ve tür senaryosu | Fiziksel drenaj, mülkiyet ve saha uygunluğu yok. Miktar gerçekleşen su değil, örnek potansiyel. |
| Yerel çevrimdışı pilot düğmesi | İnternet yokken il GeoJSON, ortofoto önizleme, model ve yol anlık görüntüsüyle pilot analiz. OSM/OAM harita döşemeleri kaldırılır; pilot dışı harita görünmez. |
| Özel teslim arşivi | Model ve izinli pilot rasteri arşive konur; `.gitignore` bunları public kaynak depodan dışlar. Kamuya açık GitHub için README/kod, kaynak lisansları ve uygun veri dağıtımı ayrıca gözden geçirilmeli. |

Git geçmişi/branch oluşturulmadı; çalışma dizini Git deposu değil. Kamuya yükleme veya site gönderimi yapılmadı.
