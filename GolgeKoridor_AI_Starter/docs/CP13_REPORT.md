# CP13 — Harita araçları ve katman yönetimi

## Yapılanlar

- Alan seçimi, görünümü seçme, temizleme ve hazır konumlar haritanın sol üst araçlarına taşındı. Dikdörtgen seçimi çalışır; çokgen seçeneği uygulaması tamamlanana kadar devre dışıdır.
- Google uydu, Google yol, açık harita ve çevrimdışı pilot tek altlık menüsünde toplandı. Altlık değiştirirken mevcut analiz sonucu ve katman seçimleri korunur.
- Arazi örtüsü maskesi, yaya koridorları ve planlama noktaları için katman kontrolleri aynı menüye taşındı; veri oluşmadan kontroller etkinleşmez. Maske saydamlığı burada ayarlanır.
- Yakınlaştırma, uzaklaştırma, tam ekran ve ölçek eklendi. Google görünümünde Leaflet kontrolleri gizlenir; Google'ın atıf ve kullanım bağlantıları görünür kalır.
- Seçili dikdörtgen alanı enleme göre küresel yüzey alanıyla hesaplanır; büyüklüğe göre m², hektar veya km² gösterilir.

## Doğrulama

- Chrome'da `http://127.0.0.1:8766/` üzerinden Google uyduya geçiş, dikdörtgen çizimi ve canlı bölgesel analiz denendi. Yaklaşık 11,13 ha seçimi için ESA WorldCover 2021 sonucu 3,0 saniyede tamamlandı; ağaç örtüsü %39,6, yapılaşmış alan %25,2 ve geçerli veri %100 göründü.
- Sonuç oluşmadan katman seçeneklerinin pasif, sonuçtan sonra maskenin ve saydamlığın etkin; yol/plan verisi oluşmadığında bu seçeneklerin pasif olduğu kontrol edildi. Google yol altlığına geçerken sonuç paneli korundu.
- Kontrol çakışması düzeltildikten sonra Chrome yenilenerek Google uydu üzerinde Leaflet ölçeği/atıfı ile Google kamera düğmesinin artık görünmediği; Google kaynak atfının kaldığı doğrulandı.
- JavaScript sözdizimi, `git diff --check` ve Python testleri kontrol edildi: `pytest -q` sonucu 29 başarılı. Starlette kaynaklı bir deprecation uyarısı mevcut.

## Sınır

Google uydu görüntüsü analiz girdisi değildir. Pilot dışında sonuç ESA WorldCover 2021'in 10 m sınıflamasına dayanır. Çokgen çizimi bir sonraki aşamaya bırakılmıştır.
