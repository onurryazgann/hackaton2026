# GölgeKoridor — Karabük kırsal pilotu (CP5)

## Güncel arayüz (CP12–CP15)

Haritada **Alan seç** menüsünden dikdörtgen veya poligon çizin; poligonda en az üç köşe ekleyip **Poligonu tamamla** düğmesine basın. **Geri al** son köşeyi siler, Escape çizimi iptal eder. **Görünümü seç** mevcut harita kapsamını alır. **Katmanlar** menüsü altlıkları, analiz maskesini, yolları, planları ve maske saydamlığını yönetir.

Sonuç ekranı pilotta izinli 2021 Konarı ortofotosuna uygulanan SegFormer tahminini, pilot dışında ESA WorldCover 2021'in 10 m yayımlanmış sınıflamasını açıkça ayırır. Google uydu görüntüsü analiz girdisi değildir. Öncelik kartı puanı, ağaç ve yapılaşma oranlarını, %30 başlangıç referansını, açığı ve karşılaştırma çubuklarını gösterir. Bölüm başlıklarındaki bilgi düğmeleri yöntem ve kaynakları fareyle, tıklamayla veya klavyeyle açar; Escape kapatır. Veri tarihi, çözünürlük, atıf ve temel sınırlamalar sonuçta görünür kalır.

Windows'ta `run.bat` ile açılan **güncel portu** kullanın; eski sekmenin yenilenmesi çalışan eski Python sürecini güncellemez. Kontrol: `.\.venv\Scripts\python.exe -m pytest -q` ve `node --test tests/*.test.cjs`. [CP12](docs/CP12_REPORT.md), [CP13](docs/CP13_REPORT.md), [CP14](docs/CP14_REPORT.md) ve [CP15](docs/CP15_REPORT.md) raporları değişiklikleri ve sınırları açıklar.
Türkiye'deki 81 ili keşfetmek ve Karabük Konarı Köyü'ndeki izinli UAV ortofotosu üzerinde gerçek SegFormer arazi sınıflandırmasını çalıştırmak için yerel harita demosu. Gerçek OSM yol geometrilerinden açıklanabilir koridor önceliği ve aynı müdahale adediyle iki koşullu yeşil altyapı senaryosu hesaplanır. Yağış, akış katsayısı ve müdahale adedi değiştirilebilir. Konarı dışındaki bölgelerde ayrı bir 10 m ESA WorldCover 2021 arazi örtüsü özeti sunulur; yol ve dikim noktası hesabı burada yapılmaz. Yerel etiketli referans bulunmadığından IoU veya yerel doğruluk ölçülmedi.

Doğrulanmış özel pakette pinlenmiş model ağırlıkları `models/satlens/`, iki lisanslı Karabük GeoTIFF'i `data/imagery/`, OSM pilot snapshot'ı `data/roads/`, kaynaklı koşullu tür listesi `data/species.json`, gerçek ekran, sunum ve video bulunur. Public kaynak depoya büyük özel veri/model kopyaları otomatik gönderilmez. Windows RTX 4060 üzerinde gerçek görüntü/yol/plan analizi ve `pytest -q` testleri geçti.

## Harita demosunu aç

Windows PowerShell'de bu klasöre girin. İlk kurulumda `powershell -ExecutionPolicy Bypass -File .\setup.ps1 -Cuda` çalıştırın. Daha sonra `run.bat` dosyasına çift tıklayın ya da şu komutla başlatın:

```powershell
.\.venv\Scripts\python.exe -m uvicorn golgekoridor.api.main:app --host 127.0.0.1 --port 8765
```

Tarayıcıda `http://127.0.0.1:8765/` açın. İnternet yoksa **Çevrimdışı pilot** düğmesini seçin. **Pilot görüntüsüne git** → **Alan seç** → görüntü üzerinde küçük dikdörtgen çizin → **AI ile analiz et**. Yol kesimini, maskeyi ve koşullu iki planı görün. Yağış, katsayı ve müdahale adedini değiştirin. Yerel il sınırları, ortofoto, model ve OSM snapshot çevrimdışı çalışır; pilot dışındaki harita döşemeleri görünmez. İlk Python paket kurulumu internet isteyebilir. Test: `.\.venv\Scripts\python.exe -m pytest -q`. [Jüri demosu](docs/DEMO.md) ve [CP4 hesapları](docs/CP4_FINDINGS.md).

## Ne yapar, ne yapmaz?

Kullanıcı AOI sınırını EPSG:4326 olarak seçer. FastAPI izinli GeoTIFF'i georeferenced kırpar, 0,30 m gridde gerçek ön eğitimli SegFormer çıkarımı yapar; 9 sınıflı mask, şeffaf overlay, NoData ve sınıf oranlarını saklar. OSM gerçek yol ekseni 75 m parçalara ve 10 m metrik tamponlara ayrılır; geçerli Tree sınıf oranı ve komşu açık kesimler kalibre edilmemiş öncelik göstergesi verir. CP4'te açık görünümlü piksellerde koşullu noktalar, örnek 5 m taç/25 m toplama yarıçapı, yağış ve eşit müdahale sayısıyla iki strateji karşılaştırılır. Çakışan alan iki kez sayılmaz. Tür listesi Türkiye doğal yayılış kaynaklıdır; pilot uygunluğu bilinmez.

Bu prototip **gerçek gölge/sıcaklık, tutulmuş yağmur suyu, yerel IoU, gerçek kaldırım veya dikim izni ölçmez**. 2021 kırsal görüntüyü Karabük kent merkezi ya da güncel ısı eğilimi gibi sunmayın. [Sınırlar](docs/LIMITATIONS.md), [kaynaklar](docs/SOURCES.md), [kararlar](docs/DECISIONS.md), [mimari](docs/ARCHITECTURE.md).

## Teslim dosyaları

- [10 slayt PPTX](presentation/GolgeKoridor_Pitch_CP5.pptx) — düzenlenebilir, gerçek görüntü ve senaryo ayrımı.
- [55 saniye MP4](presentation/GolgeKoridor_55s.mp4) — sessiz altyazılı gerçek pilot ekran montajı; canlı kesintisiz kayıt değil.
- [Gerçek ekran](presentation/real_demo_full.png), [video metni](presentation/VIDEO_SCRIPT.md), [466 karakterlik proje açıklaması](presentation/submission_text.txt), [yükleme kontrolü](docs/DELIVERY.md).

Public GitHub repo ve hackathon sitesi yüklemesi yapılmadı. Takım üyelerinin adları bu pakette bilinmiyor; README'ye kaptan tarafından doğrulanarak eklenmeli. `.gitignore` model, venv, pilot GeoTIFF ve geçici çıktıları dışlar; özel teslim ZIP'i bunları yerel demo için içerir. GitHub'a paylaşmadan önce dağıtım hakları/atıflar ve gizli dosyalar tekrar kontrol edilmelidir.

## CP6–CP11: Flora ve kentsel ağaçlandırma taraması

İl seçimiyle kaynak kapsamı belirtilmiş flora kartı açılır. **81 ilin tamamında** kaynak bağlantılı örnek kayıt vardır: ilk dört ilin OGM kaynakları, 73 ilin açık lisanslı GBIF kayıtları ve dört ilin resmî il anlatımı. GBIF gözlemi bir türün yerli olduğunu veya dikime uygunluğunu kanıtlamaz; bazı kayıtlar yalnızca koleksiyon/varlık kaydıdır. Her satırın türü, lisansı ve bağlantısı görünür. [Kaynak ve kapsam](docs/FLORA_CATALOG.md). Analiz sonrasında %30 başlangıç referansına göre açıklanabilir kentsel tarama puanı gösterilir; yeni model, dikim yeri veya tür uygunluğu tahmini değildir. [Yöntem ve kısa demo](docs/CP11_NEW_FEATURE_DEMO.md).

`run.bat` boş bir port seçebilir. Sunumda başlatıcının açtığı adresi kullanın; eski sekmeyi yenilemek çalışan Python kodunu güncellemez.

## Windows / Python 3.12
**Google yol/uydu görünümünde** herhangi bir kara alanı seçebilirsiniz. Konarı pilotunda yerel SegFormer ile 0,3 m ortofoto analizi yapılır; diğer bölgelerde yayımlanmış ESA WorldCover 2021 sınıflaması 10 m ölçekte getirilir. Her iki sonuç da aynı haritada gösterilir. Google pikselleri analiz edilmez. Anahtar alma, günlük sınır ve çalıştırma: [Google harita kılavuzu](docs/GOOGLE_MAPS.md). Bu görünüm AI kapsamını pilot dışına genişletmez.

Open PowerShell in this folder. CPU (default):
```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```
NVIDIA GPU (CUDA 12.8 wheels; compatible NVIDIA driver required):
```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -Cuda
```
İlk kurulum PyTorch ve diğer Python paketlerini indirir. Kurum/proxy ağı `download.pytorch.org` veya `files.pythonhosted.org` erişimini keserse, Python 3.12 ve Windows mimarinize uygun tüm wheel dosyalarını güvenilir bir ağda hazırlayıp `powershell -ExecutionPolicy Bypass -File .\setup.ps1 -WheelDir "C:\path\wheels"` kullanın. CUDA için `-Cuda` ve CUDA 12.8 uyumlu wheel seti gerekir. Wheel klasörü yeterli değilse kurulum açık hata verir; mevcut model ağırlıkları ve pilot görüntü pakette zaten vardır.
If GPU setup fails, use CPU in a fresh virtual environment. Once setup passes, run a licensed, high-resolution RGB aerial image:
```powershell
.\.venv\Scripts\python.exe scripts\check_model.py --image "C:\path\sample.png"
```
Outputs: raw class ID mask, color mask, overlay, JSON class percentages and runtime. Smoke test without an image uses synthetic noise; it is NOT an accuracy test. No model downloads occur during inference. Generic RGB input has no georeferencing; the separate CP1 GeoTIFF path preserves CRS and affine transform. The model expects imagery near its training GSD (0.25–0.5 m/pixel). The simple tiled generic path can produce seams; no confidence calibration has been performed.

For the included licensed Konarı Köyü pilot, Windows GPU:
```powershell
.\.venv\Scripts\python.exe scripts\run_cp1.py --device cuda
.\.venv\Scripts\python.exe -m pytest -q
```
`outputs/cp1/` contains five georeferenced 512×512 class GeoTIFFs (255 = NoData), RGB images, transparent overlays, class counts and source metadata. This is a **rural Karabük pilot**, not a KBÜ or city-center analysis. See [CP1 findings](docs/CP1_FINDINGS.md) and [source attribution](docs/CP1_SOURCES.md). The visualization is visually checked but no quantified accuracy or canopy/shade claim follows from it.

Model: https://huggingface.co/boehnen/satlens-segformer/tree/main (MIT metadata; upstream data terms vary). Source: https://github.com/boehnen/satlens (reference only, no code copied). Dataset: https://open-earth-map.org/overview_oem (check imagery/data licenses before public distribution or commercial use). Upstream author reports validation mIoU 0.596; not local accuracy. Model weights pinned to a revision and SHA256. Download only from the original model repository.

Architecture and checkpoint plan: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
Measured checkpoint results and pending work: [docs/PROGRESS.md](docs/PROGRESS.md).
