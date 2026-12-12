# CP4: koşullu yeşil altyapı senaryoları — 12 Aralık 2026

**Durum: Karabük Konarı Köyü kırsal pilotunda çalışan senaryo, saha projesi değil.** CP3'ün gerçek OSM kesimlerini ve SegFormer sınıf maskesini kullanır. `POST /api/analyses/{id}/plans` aynı saklanan maskeden, yeni AI çıkarımı yapmadan, kullanıcı girdilerine göre iki alternatif hesaplar. Girdi: olay yağışı 0–200 mm (varsayılan 20), akış katsayısı 0–1 (0,8), müdahale adedi 1–10 (3). Geçersiz değer 422; yol veya maske yoksa 404.

## Adaylar ve iki strateji

OSM yol ekseni üzerinde çeyrek, orta ve üç çeyrek noktalardan iki yana 7, 11 veya 15 m ötelenmiş noktalar taranır. Nokta `Bareland` veya `Rangeland` tahmini üzerinde olmalı, varsayımsal 5 m taç dairesinde bu açık sınıflar en az %55 olmalıdır. `Tree`, `Road`, `Water`, `Building`, `Agriculture`, `Developed`, `Background` ve `NoData` merkezleri elenir. En fazla 60 görsel aday incelenir; aynı planda merkezler arası en az 10 m tutulur. Bu filtre dikilebilir alanı, parsel hakkını veya kaldırımı **kanıtlamaz**. Hiç aday yoksa boş durum döner. Yeterli aday yoksa iki planda da talep edilenden az nokta olabilir ve gerçek adet açıkça gösterilir.

Her iki strateji aynı seçilen üst sınırı kullanır. Azami gölge, yeni eklenen varsayımsal taç dairesinin yol koridoru alanı ile CP3 önceliğini çarpar. Dengeli strateji, bu gölge vekiline 0,50; henüz sayılmamış 25 m yarıçaplı sert yüzey sınıfı piksellerine 0,35; CP3 bağlanan koridor vekiline 0,15 prototip ağırlık verir. Yağış veya katsayı sıfırsa su ölçütü çıkarılır, gölge ve koridor 0,50/0,50 olur. Ağırlıklar kalibre edilmemiştir. Noktaların tür adları ölçülmüş dikim seçimi değil, üç alternatifin dönüşümlü görsel etiketidir.

Taç daireleri EPSG:32636 metrik uzayında geometrik birleşimle hesaplanır; çakışan alan iki kez sayılmaz. Su için `Developed space`, `Road`, `Building` tahmini pikselleri ve 25 m yarıçap kesişimi alınır; seçilen noktaların pikselleri boolean birleşimle bir kez sayılır. EPSG:3857 piksel alanı pilot orta enleminde `cos(enlem)^2` ile yaklaşık yer alanına çevrilir. `1 mm × 1 m² = 1 L`: potansiyel litre = olay yağışı (mm) × eşsiz sert yüzey vekili (m²) × kullanıcının akış katsayısı. Bu **toplanmış/depolanmış su değil**, fiziksel yönlendirme, eğim, giriş tasarımı ve mülkiyet onayı sağlanırsa örnek üst potansiyeldir. Gerçek havza sınırı, depolama hacmi, sızma, taşkın ve su ihtiyacı modellenmedi. `5 m` taç ile `25 m` toplama yarıçapları kaynaklı tür özelliği değil, iki stratejiye eşit uygulanan senaryo varsayımıdır.

## Tür alternatiflerinin kanıt sınırı

`data/species.json` içindeki **Carpinus betulus**, **Quercus cerris**, **Tilia tomentosa** için Kew POWO Türkiye doğal yayılış kaydı kullanıldı. OGM Karabük raporu gürgen, meşe ve ıhlamur **cinsleri** için bölgesel bağlam sağlar; üç türün tam pilot noktada yetiştiğini göstermez. İklim uygunluğu, su gereksinimi, kök hacmi, taç çapı, kentsel dayanım, çiçeklenme, ekolojik değer ve istilacılık riski saha özelinde **bilinmiyor** olarak tutulur. Toprak, yeraltı hatları, yol güvenliği, yerel fidan temini, mülkiyet ve yetkili kurum onayı kontrol edilmeden dikim önerisi uygulanmaz.

Kaynaklar: [Kew POWO C. betulus](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:295248-1), [Q. cerris](https://powo.science.kew.org/taxon/295941-1), [T. tomentosa](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:835608-1), [OGM Karabük bölge raporu](https://www.ogm.gov.tr/sertifikasyon/Zonguldak/KARAB%C3%9CK-FAUNA.pdf); [US EPA yağmur suyu toplama hesaplayıcısı](https://www.epa.gov/soakuptherain/soak-rain-rain-barrels).

## Kontrol çıktısı

- Gerçek GPU + OSM pilotunda 749×600 piksel analiz; 6 yol kesimi, 14 görsel aday. 20 mm, 0,8, 3 müdahale için azami gölge: 201,7 m² yol koridoru taç vekili, 763,6 m² eşsiz sert yüzey vekili, **12.218,3 L** teorik akış potansiyeli. Dengeli plan: 201,7 m², 1616,8 m², **25.868,1 L**. Aynı gölge alanına rağmen su vekili farklı; iki planın gerçek çevresel etkisi ölçülmedi.
- Tarayıcıda yağışı 40 mm'ye değiştirince hacimler sırasıyla **24.436,6 L** ve **51.736,3 L** oldu; senaryo düğmesi ve kaynak bağlantıları göründü.
- `pytest -q`: **16 passed**. Çakışma birleşimi, sıfır yağış, sınır doğrulama, dışlanan sınıflar ve CP3'ün saklanan gerçek maskesinden API sonuçları test edildi. `node --check` ve `compileall` geçti. Yerel etiketli veri yok; IoU veya yerel doğruluk iddiası yapılmaz.

Bu örnek, **17 Mayıs 2021 tarihli kırsal** görüntüye bağlıdır; Karabük merkezi veya 2026 güncel sıcaklık/etki analizi değildir. Güneş açıları, yaya yoğunluğu ve biyolojik çeşitlilik nicelenmedi.
