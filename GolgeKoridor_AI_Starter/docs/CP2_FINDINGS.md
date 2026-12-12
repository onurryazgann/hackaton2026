# CP2: etkileşimli harita ve gerçek pilot analizi — 12 Aralık 2026

**Durum: pilot kapsamıyla doğrulandı.** Sol panelde geoBoundaries Türkiye ADM1 sınırlarıyla 81 il seçilebilir. Sağ panel Leaflet ile yakınlaştırma/kaydırma, OpenStreetMap altlık ve yüksek yakınlaştırmada OpenAerialMap mozaik katmanı sunar. Analize izin verilen yer, bilgisayarda yerel ve lisanslı GeoTIFF'i bulunan **Karabük Konarı Köyü kırsal pilotudur**. İl seçimi ülke çapında analiz verisi olduğu anlamına gelmez.

Pilot düğmesi ortofotoya tek tıklamada yakınlaştırır. Dikdörtgen çizme veya görünümü seçme ile AOI belirlenir. AOI pilot sınırlarının dışındaysa analiz düğmesi kapalıdır; API de dış alanı 422 ile reddeder. Seçim içindeyse sunucu gerçek RGB GeoTIFF'i koordinata göre EPSG:3857 gridine kırpar, geçerli pikselleri izler, pinlenmiş SegFormer modelini GPU'da çalıştırır ve PNG kaplama ile sınıf ID GeoTIFF'ini aynı gridde kaydeder. Çıktı 255 NoData'yı sınıf 0 Background'dan ayırır. Şeffaf önizleme ve sonuç aynı harita koordinatlarına yerleşir.

## Kanıt

- Windows RTX 4060, `pytest -q`: **10 passed**; `node --check frontend/app.js` ve `compileall` geçti.
- FastAPI canlı uç noktaları `/`, `/api/health`, `/api/pilot`, `/api/provinces`, `/api/pilot/preview.png` başarılı; yanlış AOI 422 ve bilinmeyen kaynak 404 döndürdü.
- Tarayıcıda 81 il haritası, Karabük pilotu, AOI dikdörtgeni, yükleme durumu, gerçek CUDA analizi, sonuç kaplaması, 8 renkli sınıf lejandı ve kaynak bilgisi gözle kontrol edildi.
- Bir görsel deneyde 348×348 piksel, %100 geçerli görüntü, ağaç sınıfı %32,8, yol sınıfı %0,2, sıcak modelle toplam 0,4 sn görüldü. Bu yüzdeler **model çıktısıdır**, gerçek ağaç/gölge/sıcaklık veya doğruluk oranı değildir. İlk istekte ağırlık yükleme süresi daha uzun olabilir.
- Entegrasyon testi gerçek CUDA modeliyle kaynak içi alanı işler; tüm sınıf sayılarının geçerli piksel toplamıyla, NoData'nın GeoTIFF ile ve EPSG:3857 çıktı sınırının istenen WGS84 AOI ile uyuştuğunu denetler.

## Açık sınırlar

- Karabük merkez, KBÜ ve diğer 80 il için doğrulanmış yüksek çözünürlüklü analiz verisi yok. Genel harita yalnızca konum keşfi içindir.
- Elle işaretlenmiş yerel referans pikseller olmadığından yerel IoU/precision/recall/accuracy ölçülmedi. Nicel doğruluk iddiası yok; özgün modelin dış doğrulaması buradaki sahayı garanti etmez.
- AOI üst sınırı 4.194.304 pikseldir. Sıfır dolu görüntü dışı alan ve kaynak maskesi geçersiz sayılır; çok koyu gerçek iç pikseller için muhafazakâr bir yaklaşım olabilir.
- Açık katmanların yoğunluğu, bağlantı ve döşeme servisleri erişimiyle değişebilir. Pilot ortofoto ve model yerel dosyalardan sunulur.
- CP3 (yürüyüş yolu ağı) ve CP4 (öneri/etki) bu aşamada uygulanmadı.

## Kaynak ve lisans

- İl sınırları: geoBoundaries `TUR/ADM1`, kaynak OSM Boundaries, veri metadatasında CC BY-SA 2.0; `data/tur_adm1_metadata.json`. Harita üzerinde kaynak gösterilir.
- Ortofoto: OpenAerialMap / Open Imagery Network STAC kaynak ID `635a64355f1fd800066121f3`, 17 Mayıs 2021, metadata `CC-BY-4.0`; `data/karabuk_oam_stac_search.json` ve `docs/CP1_SOURCES.md`.
- Arayüz: Leaflet 1.9.4, lisans metni `frontend/vendor/leaflet/LICENSE`.

## Çalıştırma

Windows'ta `.venv` kuruluysa `run.bat` veya `powershell -ExecutionPolicy Bypass -File .\setup.ps1 -Cuda` sonrasında `run.bat`; açılan adres `http://127.0.0.1:8765/`. Model ağırlıkları `models/satlens/`, pilot rasterleri `data/imagery/` içinde olmalıdır. İnternet OSM/OAM harita döşemeleri için gerekir.
