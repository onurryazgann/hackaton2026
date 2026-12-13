# CP0 verification — 12 December 2026

| Checkpoint | Status | Evidence |
|---|---|---|
| CP0 model preparation | PASSED (Linux CPU and Windows CUDA) | Python 3.12.16/3.12.10, torch 2.15.0+cpu/2.11.0+cu128, transformers 5.0.0. Official pinned files and SHA-256 verified. Windows RTX 4060 produced a 512×512 synthetic smoke mask on CUDA. |
| CP1 real imagery and grid | PASSED as a rural pilot, limited | Two licensed Karabük village orthomosaics; five real 512×512 crops at 0.30 m, visual mask checks, EPSG:32636 class GeoTIFFs, WGS84 bounds, valid/NoData accounting. No local labeled IoU or urban-center coverage. |
| CP2 interactive map | PASSED as a rural pilot | 81 province boundaries; AOI crop/overlay on a real GeoTIFF; CUDA analysis and browser UI verified. See CP2_FINDINGS.md. |
| CP3 GIS roads | PASSED as a rural pilot | Real OSM XML snapshot, access filters, UTM metric clipping and 10 m buffers, valid Tree ratios, priority GeoJSON, browser details, 13 tests. See CP3_FINDINGS.md. |
| CP4 conditional scenarios | PASSED as a rural pilot scenario | Two fixed-count strategies, unique canopy/paved-area accounting, sourced conditional native alternatives, 16 tests and live browser. See CP4_FINDINGS.md. |
| CP5 release candidate | CPU dependency and live Google demo verified 13 December | Earlier CUDA repeat setup, offline pilot browser, 10-slide PPTX and 55 s MP4 verified. After network recovery fresh CPU venv, real inference, tests and live Google satellite AOI were verified below. No GitHub/site upload. |

## Commands and outputs

- `.venv/bin/python -m pytest -q`: **4 passed** (fake adapter application tests).
- `.venv/bin/python -m compileall -q golgekoridor scripts tests`: passed.
- `.venv/bin/python scripts/prepare_model.py`: official revision `19cdd879e535d76e7fcbbd1e8b54dac9c1da90d6` downloaded; SHA-256 `68f1c70396d3e1b5a9b752408cadbafa90c655da816564ce7d9646b112392ac0` verified.
- `.venv/bin/python scripts/check_model.py --device cpu`: loaded real weights, 512×512 mask, nine classes, runtime about 0.3 seconds after model load. This input was synthetic noise; its all-Water prediction is not an accuracy result.
- `.venv/bin/python scripts/check_model.py --device auto`: correctly fell back to CPU; `mask_ids.png` (L), `mask_color.png` (RGB), and `overlay.png` (RGB) are all 512×512. Nine class counts total 262,144 pixels. Runtime 0.317 seconds after model load in this run.
- The first download attempt failed because the environment's SOCKS proxy needed `socksio`. Added `httpx[socks]` to requirements and reran successfully.
- Disabled Transformers 5's newly default fast image processor to retain the original slow preprocessing path. Added checks of config architecture, label mapping, processor size, weight size and SHA-256 before loading.

## Remaining platform and accuracy work

- On Windows, `torch.cuda.is_available() == True`, RTX 4060 Laptop GPU, CUDA 12.8, Windows CUDA smoke passed (`device=cuda`, 512×512, 262,144 pixels).
- Windows `setup.ps1` was updated to use the available `python` executable and reuse the venv. Installation equivalent commands were run manually; the one-shot PowerShell script itself was **not** executed end-to-end because CP1's private raster data was prepared separately.
- `python -m pytest -q` in the Windows venv: **8 passed** after CP1 additions. `compileall` passed.
- A system-wide `pip --user rasterio` attempt failed with access denied outside the workspace. The project-local venv installation succeeded; no administrator permission was needed.
- See `docs/CP1_FINDINGS.md` for real-image sample results and visual limitations. Synthetic smoke and fake-adapter tests do not measure tree/road accuracy.

## 13 Aralık 2026 — Google uydu görünümünde pilot analizi

- Google haritasında çizilen AOI, Konarı pilot sınırları içindeyse `POST /api/analyses` ile yerel izinli OAM GeoTIFF'i analiz eder. Artık analiz düğmesi haritayı açık görünüme zorla geçirmez.
- Gerçek kaynak RGB ve sınıf maskesi Google haritasına aynı EPSG:4326 sınırlarında iki ayrı katman olarak eklenir; OSM yol kesimleri ve senaryo noktaları da gösterilir. Google görüntüsü modele gönderilmez. Pilot dışındaki Google alanlarında analiz devre dışıdır.
- `node --test tests/google_map_integration.test.cjs`: **1 passed** (Google üzerinde AOI, sonuç katmanları, opaklık, temizleme). Dört JS dosyasında `node --check`, Python `compileall` ve `git diff --check` geçti.
- İnternet bağlantısı düzeldikten sonra temiz Windows `.venv` içinde CPU PyTorch ve proje bağımlılıkları kuruldu. Beş gerçek CP1 örneği CPU ile işlendi. `.venv\Scripts\python.exe -m pytest -q`: **18 passed** (1 Starlette deprecation warning). `node --test tests/google_map_integration.test.cjs`: **1 passed**. JS söz dizimi, Python `compileall` ve `git diff --check` geçti.
- FastAPI TestClient ile gerçek 726×706 piksellik AOI işlendi: %100 geçerli alan, 6 OSM yol kesimi ve 15 senaryo adayı. İşlem yaklaşık 10,1 saniye sürdü. Bunlar model doğruluk ölçümü değildir.
- Chrome üzerinde `http://127.0.0.1:8765/` açıldı ve Google uydu görüntüsü gerçekten yüklendi. Haritada 41.23169, 32.77842 - 41.23306, 32.78013 AOI'si çizilip analiz edildi. 480×509 piksellik OAM ortofotosu, sınıf maskesi, 4 OSM kesimi ve iki üçer noktalı senaryo Google uydu katmanında görsel olarak doğrulandı. Anahtar yalnızca çalışan sunucunun ortam değişkeninde tutuldu; dosyaya yazılmadı.
- CUDA kurulumu bu temiz ortamda tekrar yapılmadı; bu çalıştırma CPU doğrulamasıdır. Yerel etiketli doğruluk veya sıcaklık etkisi ölçülmedi.

## 13 Aralık 2026 — pilot dışı bölgesel arazi örtüsü

- Kullanıcı düzeltmesi: Pilot dışı seçimde düğmenin kapalı kalması hedeflenen yaygın alan seçimini engelliyordu. `POST /api/regional-analyses` eklendi; ESA WorldCover 2021 v200 (CC BY 4.0) 10 m sınıflaması Planetary Computer'ın koordinatlı GeoTIFF kırpma servisinden alınır. Bitişik döşemeler birleştirilir; NoData ve piksel sınırı kontrol edilir.
- Konarı içinde yerel SegFormer ve yol/plan senaryoları sürer. Diğer kara alanlarında ağaç örtüsü ve yapılaşmış alan oranları ile arazi örtüsü maskesi gösterilir; yol ve dikim noktası hesabı yapılmaz. Google pikselleri analize alınmaz. Çevrimdışı pilot dışında ağ gerekir.
- Karabük kent merkezinden 32.62,41.19,32.66,41.22 AOI'siyle gerçek veri API çağrısı: HTTP 200, 336×334 piksel, %100 geçerli, ağaç %23,78, yapılaşmış alan %40,43. 33° doğu döşeme sınırındaki alan da iki kaynak döşemesiyle işlendi. Bu yüzdeler 2021 sınıflama ürününün seçili örneğidir; yerel doğruluk veya sokak gölgesi değildir.

## 13 Aralık 2026 - CP0 hata teşhisi ve başlatıcı düzeltmesi (canlı doğrulama bekliyor)

- Yerel temiz çalışma ağacı başlangıçta c8890ccce110dc0208c02f3947aec5262cdee133 commit'indeydi. GitHub DNS bu oturumun kabuğunda çözülemediğinden uzak HEAD tekrar kontrol edilemedi.
- Açık Chrome sekmesinde 127.0.0.1:8766/openapi.json canlı incelendi: /api/regional-analyses ve /api/runtime yok. Önceki outputs/server_8766.stdout.log aynı endpoint'e yapılan POST isteklerinin 404, /api/google-map-config isteğinin 200 döndüğünü gösteriyor. Kesin 404 nedeni çalışan eski backend sürümü ile yeni frontend uyumsuzluğu.
- Backend'e /api/runtime eklendi (mutlak proje kökü, çalışan main.py SHA-256 özeti, bölgesel API bayrağı). launch_demo.ps1 mevcut süreci yalnızca kök, dosya özeti, OpenAPI rotası ve Google anahtarı uyuşuyorsa kullanır. Eski veya başka sunucuları kapatmadan sonraki porta geçer; yeni süreç port çakışmasıyla çıkarsa da sonraki portu dener. Bölgesel POST 404 için kullanıcıya yeniden başlatma yönergesi eklendi.
- FastAPI TestClient: /api/runtime, /docs, /api/pilot 200; /openapi.json bölgesel POST içeriyor. pytest -q: 21 geçti. Google harita JS entegrasyon testi: 1 geçti. PowerShell söz dizimi, Python derleme ve git diff --check geçti.
- Bu aracın kabuk ağ alanında loopback HTTP zaman aşımına uğruyor; 8765'te yeni süreç WinError 10048 ile port çakışması yaşadı. Bu yüzden yeni backend'e gerçek HTTP POST ve güncel arayüzde Google uydu akışı henüz doğrulanmadı. Çalışan 8766 sürecine ve diğer uygulamalara müdahale edilmedi. Bu ortamda GOOGLE_MAPS_API_KEY bulunmuyor; eski Chrome sekmesindeki Google haritası canlı fakat yeni sunucuya anahtar aktarılmadı.
- Sonraki adım: Anahtarın tanımlı olduğu Windows oturumunda run.bat başlatıp açılan yeni portta /api/runtime ve /openapi.json kontrolü; verilen bbox ile doğrudan POST; Google uydu/yol, açık harita, Karabük merkez, çevrimdışı pilot arayüz testleri ve yeniden başlatma testi. CP1 ve sonraki CP2/CP3 bu canlı doğrulama bitmeden tamamlandı olarak işaretlenmemeli.

## 13 Aralık 2026 - Google uydu anahtarı takip düzeltmesi

- Canlı 127.0.0.1:8767 arayüzünde bölgesel analiz sonucu ve katman görüldü. Google uydu düğmesi "GOOGLE_MAPS_API_KEY gerekli" mesajı veriyor. Yeni backend anahtarsız başlatılmış; analiz endpoint'iyle ilgili bir hata değil.
- scripts/launch_demo.ps1, oturum değişkeni boşsa aynı makinedeki GölgeKoridor API'sinin başlık ve Konarı pilot kimliğini doğrulayarak önceki oturum anahtarını yalnızca süreç belleğinde yeni sunucuya aktaracak şekilde güncellendi. Anahtar dosyaya veya konsola yazılmaz. Eski sunucu kapalıysa anahtarın kullanıcı oturumunda yeniden tanımlanması gerekir. Google Cloud HTTP referrer kısıtı yeni porta izin vermiyorsa ayrıca güncellenmelidir.
- PowerShell sözdizimi ve git diff --check geçti. Yeni Google uydu akışının canlı doğrulaması bekliyor; Explorer üzerinden run.bat çalıştırma girişimi yeni port/log oluşturmadı.
- Canlı takip: run.bat ikinci denemede 8768 portunu açtı. Yeni sunucuda Google uydu gerçek görüntüsü yüklendi. Karabük merkezde 32.62379-32.62852 D / 41.20426-41.20749 K alanı uydu üzerinde çizildi, AI ile analiz et tamamlandı: ESA WorldCover 2021 40x36 hücre, %100 geçerli, ağaç %11.0, yapılaşmış %88.9, 1.8 sn. Maskenin uydu altlığı üzerinde görünmesi ekranla doğrulandı. Google yol -> Google uydu geçişinde sonuç katmanı korundu. Son tarayıcı sekmesi 127.0.0.1:8768/ üzerinde uydu ve sonuç katmanını gösteriyor.
- Anahtar aktarımı yalnızca eski yerel demo süreci açıkken mümkündür. Tüm süreçler kapatıldığında GOOGLE_MAPS_API_KEY yeniden tanımlanmalıdır; kalıcı anahtar deposu oluşturulmadı.

## 13 Aralık 2026 - CP6–CP11 flora ve kentsel tarama prototipi

- CP6 (tamamlandı): Mevcut il seçimi, pilot ve bölgesel analiz yanıtları incelendi; entegrasyon ve sınıf farkları `docs/CP6_INTEGRATION.md` dosyasında. Başlangıçta 21 Python ve 1 Google JS testi geçiyordu.
- CP7 (kısmi): OGM'nin Karabük flora bölümünde geçen altı yaygın bitki adı ayrı bir JSON kataloğuna kaynak URL'siyle eklendi. Bunlar bilimsel tür düzeyinde doğrulanmış il dağılımı veya dikim tavsiyesi değildir. Diğer 80 il için doğrulanmış veri toplanmadı; boş durum gösterilir. `data/species.json` içindeki mevcut koşullu planlama adayları değiştirilmedi.
- CP8 (kod tamamlandı, canlı doğrulama bekliyor): İl seçimi olayına bağlı flora kartı ve kaynak bağlantısı eklendi. Başka il seçimi ve Türkiye görünümüne dönüş kartı günceller.
- CP9 (tamamlandı): Pilot SegFormer ve bölgesel WorldCover sonuçlarına aynı açıklamalı 0–100 prototip puan hesabı eklendi. Kapsam %75 altındaysa veya yapılaşma göstergesi %20 altındaysa puan uygulanmaz; ağaç oranı referans %30'a ulaşmışsa açık puanı sıfırdır. Aksi halde puan = %70 göreli ağaç açığı + %30 yapılaşmış alan oranı. Bu ağırlıklar proje varsayımıdır. Referans Konijnendijk (2023) 3-30-300 yaklaşımındaki mahalle %30 taç örtüsüdür; mevcut piksel sınıflaması gerçek mahalle taç örtüsü ölçümüyle aynı değildir.
- CP10 (kod tamamlandı, canlı doğrulama bekliyor): Sonuç kartında veri oranları, referans, yüzde puan farkı, göreli açık, gerekçe ve yöntem sınırı gösterilir. Isı, kesin gölge, dikim konumu, tür uygunluğu ve ağaç sayısı iddia edilmez.
- CP11: `pytest -q`: 27 geçti, 1 Starlette deprecation uyarısı. Google JS entegrasyon testi 1 geçti; `node --check` (app.js/flora.js), `compileall` ve `git diff --check` geçti. API entegrasyon testinde yeni yanıt alanı da doğrulandı.
- Canlı arayüz henüz doğrulanamadı: Kabuğun başlattığı 8769 süreci loga göre açıldı fakat Chrome 127.0.0.1:8769 için `ERR_CONNECTION_REFUSED`/`ERR_CONNECTION_TIMED_OUT` gösterdi. Kabuk loopback istekleri de zaman aşımına uğradı. Eski 8765–8768 portları bağlanırken WinError 10048 verdi; mevcut başka uygulamalar veya sunucular durdurulmadı. Bu nedenle yeni flora kartı ve puanın tarayıcıda göründüğü ileri sürülmüyor. Önceki 8768 Google uydu canlı analizi yukarıdaki kayıtta doğrulanmıştır, ancak yeni değişiklikler için tekrar edilmelidir.
- Sıradaki iş: Windows masaüstü oturumunda `run.bat` ile güncel backend'i açmak, `/api/runtime` ve `/openapi.json` rotalarını kontrol etmek; Karabük ve başka ilde flora boş durumunu, Google uydu üzerinde gerçek bölgesel analizin yeni puan kartını ve Konarı pilotunu tarayıcıda doğrulamak. 81 il kataloğu ancak il bazında güvenilir kaynaklarla genişletilmeli.

## 13 Aralık 2026 - CP7 kaynak kapsamı ve CP8 arayüz testi

- Flora kataloğu dört pilot seçimi için kaynak kapsamı ayrı tutularak genişletildi: Ankara'da OGM doğal yayılış kaydındaki tüylü meşe; İzmir'de OGM Balçova alanındaki kızılçam ve dört maki adı; Konya'da Konya, Karaman ve Aksaray'ı kapsayan OGM bölge orman adları; Karabük'te il flora raporundan altı ad. Kayıtlar seçilen AOI'ye özgü değildir ve dikim tavsiyesi değildir. Diğer 77 ilde veri bekleniyor mesajı gösterilir.
- İl değişiminde panelin kaynak bağlantısı, kapsam notu ve adları yenilenir; kayıtsız ilde bağlantı gizlenir, Türkiye görünümünde panel kapanır. `tests/flora_ui.test.cjs` bu geçişleri denetler.
- Terminalden `launch_demo.ps1 -NoBrowser` 8769 için başarılı başlangıç logu yazdı ancak sonraki işlem ve tarayıcı bağlantısında port `ERR_CONNECTION_REFUSED` verdi. Yeni arayüzün canlı görsel doğrulaması bu oturumda tamamlanmadı; 8765-8768 portlarında başka süreçler korunuyor.

## 13 Aralık 2026 - 8768 canlı kontrol ve sürüm uyumsuzluğu

- Chrome 127.0.0.1:8768 üstünde yeni `flora.js` ve katalog sunuldu. Karabük seçimi altı ad, kapsam notu ve OGM bağlantısını canlı gösterdi.
- Konarı içindeki 41.23153,32.77700–41.23314,32.77904 AOI'si gerçek CUDA modelinde 64.8 saniyede tamamlandı; 569×599 piksel, %36.27 ağaç, sekiz OSM kesimi ve iki plan görüldü. Ancak aynı isteğin `report.json` çıktısında `greening_priority` alanı yok. Böylece 8768'in frontend'i güncel dosyalardan sunarken bellekte eski backend kodunu çalıştırdığı kanıtlandı; öncelik kartının gizlenmesinin nedeni budur.
- Frontend artık eski backend yanıtında sessizce kartı gizlemek yerine yeniden başlatma uyarısı gösterir. Güncel backend ile canlı puan doğrulaması için `run.bat` açılıp onun açtığı yeni porta gidilmesi gerekir. Mevcut 8768 süreci durdurulmadı.

## 13 Aralık 2026 - CP11 doğrulaması ve yeni özellik sunumu

- Durum: **Verified** (dört il için kaynak kapsamlı flora kartı, pilot/bölgesel öncelik akışı ve sunum örnekleri). 81 il kataloğu **Pending**; eksik illere uydurma kayıt eklenmedi.
- 8768'deki eski backend, `/api/runtime` hash'ini her istekte dosyadan yeniden okuyarak kendisini yanlışlıkla güncel gösteriyordu. Hash sunucu açılışında sabitlendi ve `runtime_generation=startup-hash-v2` kontrolü başlatıcıya eklendi. `run.bat` artık eski 8768'i atlayıp güncel 8769'a geçiyor. Kullanıcının 8768 adresi ile bulgu tekrarlandı.
- Chrome 8769 gerçek alan seçiminde Karabük merkez 41.20669,32.61008–41.21315,32.62146: 96×72 WorldCover piksel, %53,6 ağaç, %40,9 yapılaşmış, %100 kapsam, 2,2 sn; hedefe ulaşmış 0/100 kartı görüntülendi. Google uyduya geçince kart ve maske korundu. Karabük ve İzmir flora kartları ile İzmir OGM bağlantısı açılarak doğrulandı.
- Aynı gün 8769 canlı API'sinde 41.20426,32.62379–41.20749,32.62852 merkez alanı: %11,11 ağaç, %88,89 BuiltUp, %100 kapsam, 70,8/100 “Çok yüksek”, 1,855 sn. Konarı kırsal pilotunda 168×149 CUDA SegFormer: %19,48 ağaç, %11,39 yapılaşma, bir OSM kesimi, 15,35 sn; kentsel eşik altında puan uygulanmadı. Pozitif ve korunmalı sonuçlar API'de, sıfır puan kartı Chrome arayüzünde doğrulandı.
- `pytest -q`: 29 geçti, 1 Starlette deprecation uyarısı. Flora ve Google JS testleri: ikisi geçti. `node --check frontend/app.js`, `git diff --check` geçti. Bilimsel referans, gerçek örnekli kısa demo, lisans/kapsam ve sınırlamalar `docs/CP11_NEW_FEATURE_DEMO.md` içinde; README bağlantısı eklendi. Değişen dosyalar: API runtime, başlatıcı, iki test, README, bu kayıt ve CP11 demo belgesi.
- Kalan işler: 77 il için kaynaklı flora veri toplama; bilimsel tür kimliği/yerel yayılış ve saha uygunluğu ayrı bir veri çalışmasıdır. Puanın 70/30 ağırlıkları ile %20/%75 eşikleri kalibre edilmedi; kesin dikim kararı verilmez. Mevcut harita/yol/su işlevleri korunmuştur. Sonraki checkpoint bu paket dışında, kullanıcı tarafından belirlenecek.


## 13 Aralık 2026 - 81 il kaynaklı flora kartı

- Önceki dört OGM kaydı korunarak 73 il için 217 tekil açık lisanslı GBIF occurrence kaydı eklendi. Kırıkkale, Bartın, Iğdır ve Düzce için resmî il bitki örtüsü kaynaklarından 21 ad kullanıldı. 81 ilde toplam 254 örnek satır vardır; Kilis'te tek GBIF kaydı bulunur.
- İl kaydı, doğal/yerli tür dağılımı veya dikim tavsiyesi değildir. Her GBIF satırı bağlantı, lisans ve kayıt türüyle açılır. Seçim ölçütleri ve sınırlamalar `docs/FLORA_CATALOG.md` içinde.
- Katalog oluşturma: `python scripts/build_flora_catalog.py`. 81 il kartı ve kaynak bağlantılarını denetleyen Node testi güncellendi.
