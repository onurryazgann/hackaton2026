# Kapsam ve kanıt sınırları

- **Coğrafya ve tarih:** Gerçek analiz yalnız Karabük Konarı Köyü'nün 17 Mayıs 2021 ortofotosunda. 81 il listesi navigasyon; bütün illerde AI verisi yok. Karabük kent merkezindeki ısı veya 2026 değişimi ölçülmedi.
- **AI:** SegFormer çıktı sınıfları görsel tahmin. Yerel etiketli referans olmadığından IoU, precision, recall ve kalibrasyon yok. Ağaç sınıfı gölge, sıcaklık, gölgeleme saati veya ağaç sağlığı değil.
- **GIS:** OSM kayıtları eksik olabilir. Yol ekseni kaldırım, yaya sayısı, erişilebilirlik veya mülkiyet sınırı değil. Açık sınıf pikselleri dikim izni değil.
- **Su:** Yağış kullanıcı girdisi; 25 m yarıçap gerçek havza değil. Akış katsayısı kullanıcı varsayımı. Hesaplanan litre fiziksel bağlantı varsa yönlendirilebilir teorik potansiyel; tutulan su, su tasarrufu, depolama kapasitesi veya azaltılan taşkın ölçümü değil.
- **Tür:** Üç türün Türkiye'de doğal yayılışı kaynaklı; Karabük pilot mikro iklimi, toprak, kök hacmi, su ihtiyacı, kentsel dayanım, altyapı, ekolojik etkisi ve istilacılık riski doğrulanmadı. Adlar koşullu alternatif.
- **Optimizasyon:** Greedy sıralama ve ağırlıklar prototip; gerçek maliyet para birimi, saha onayı, eşit sayıda müdahale maliyet eşitliği veya kalibre sosyal/termal etki yok. Güneş/gölge 3D, LST, NDVI ve habitat bağlantısı hesaplanmıyor.
- **Çevrimdışı:** Paket model ve pilot görüntüsünü içerir, fakat temiz bilgisayarda Python bağımlılıklarının ilk kurulumu internet gerektirebilir. Yerel pilot modu uzak harita döşemelerini kapatır; pilot dışındaki altlık görünmez.
- **Uygulama:** Noktalar saha ön taraması. Herhangi bir dikim için belediye/ilgili kurum, parsel sahibi, erişilebilirlik, trafik güvenliği, yeraltı hatları, drenaj eğimi ve uygun fidan uzman incelemesi gerekir.
