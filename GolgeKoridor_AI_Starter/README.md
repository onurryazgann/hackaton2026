# GölgeKoridor AI

**Yapay zeka ile sürdürülebilir kentler, gölgeli yaya güzergâhları ve bölgesel biyolojik çeşitlilik.**

Gençlik 2053 Hackathon | Yapay Zeka ile Sürdürülebilir Gelecek Tasarlamak

GölgeKoridor, kentlerin betonlaşmasıyla azalan yeşil alanların korunmasına ve yeni yeşil altyapının doğru noktalarda planlanmasına yardımcı olan bir harita tabanlı karar destek prototipidir. Amaç yalnızca daha fazla ağaç dikmek değil; yaya konforunu, doğal habitatları ve bölgenin ekolojik özelliklerini birlikte değerlendirerek gelecek nesillere yaşanabilir kentler bırakmaktır.

Türkiye'nin 81 ilini kapsayan keşif arayüzü, bölgesel arazi örtüsü analizi, kaynaklı flora kartları ve yaya yolları için örnek ağaç adayları sunar. Karabük Konarı Köyü'ndeki yüksek çözünürlüklü pilotta ise gerçek yapay zeka çıkarımı, yol koridoru önceliklendirmesi ve koşullu yeşil altyapı senaryoları çalışır.

> **Kapsam ayrımı:** Türkiye genelinde kullanılan 10 m ESA WorldCover ürünü ile Konarı pilotunda yerel olarak çalıştırılan yaklaşık 0,30 m SegFormer modeli farklı analiz yollarıdır. Google uydu görüntüleri yalnızca görsel altlıktır; analiz girdisi değildir.

![GölgeKoridor pilot demo ekranı](presentation/real_demo_full.png)

*Geliştirme sürecindeki gerçek pilot ekranı (CP5); güncel arayüz CP12–CP17 ile genişletilmiştir.*

## İçindekiler

- [Özellikler ve analiz kapsamı](#1-özellikler-ve-analiz-kapsamı)
- [Yapay zeka modeli ve veri kaynağı](#2-yapay-zeka-modeli-ve-veri-kaynağı)
- [Algoritmalar ve matematiksel yöntemler](#3-algoritmalar-ve-matematiksel-yöntemler)
- [Flora ve gölge ağacı önerileri](#4-flora-ve-gölge-ağacı-önerileri)
- [Veri kaynakları ve lisanslar](#5-veri-kaynakları-ve-lisanslar)
- [Mimari ve teknoloji yığını](#6-mimari-ve-teknoloji-yığını)
- [Kurulum ve çalıştırma](#7-kurulum-ve-çalıştırma)
- [Doğrulama, sınırlamalar ve gelecek çalışmalar](#8-doğrulama-sınırlamalar-ve-gelecek-çalışmalar)
- [Sunum ve ek belgeler](#9-sunum-ve-ek-belgeler)

## 1. Özellikler ve analiz kapsamı

| Özellik | Konarı pilotu | Türkiye genelinde |
| --- | --- | --- |
| Arazi örtüsü | Yerel SegFormer çıkarımı | ESA WorldCover 2021 sınıf rasterı |
| Mekânsal çözünürlük | Yaklaşık 0,30 m/piksel | Yaklaşık 10 m/piksel |
| Ağaç/yapılaşma oranı ve kentsel öncelik puanı | Var | Var |
| OSM yol koridoru önceliği | Var | Yok |
| Koşullu dikim noktaları ve senaryo karşılaştırması | Var | Yok |
| İl bazlı flora ve gölge ağacı adayı | Var | 81 il |
| Dikdörtgen, poligon, harita görünümü seçimi | Var | Var |

Kullanıcı bir il ve analiz alanı (AOI, Area of Interest) seçer. Sonuçta renkli sınıf maskesi, alan oranları, veri tarihi, çözünürlük ve geçerli veri kapsamı gösterilir. Pilot içinde uygun veri varsa yol ve plan katmanları da hesaplanır.

## 2. Yapay zeka modeli ve veri kaynağı

### 2.1. Hangi yapay zeka nerede kullanılıyor?

| Bileşen | Tür | Projedeki işlev |
| --- | --- | --- |
| SatLens / SegFormer-B0 | Ön eğitimli Transformer tabanlı derin öğrenme modeli | Konarı UAV görüntüsünde piksel düzeyinde semantik segmentasyon; gerçek yerel inference |
| ESA WorldCover 2021 v200 | Harici, önceden üretilmiş uzaktan algılama sınıflaması | Pilot dışındaki alanların arazi örtüsünü 10 m veriden özetleme; yeni yerel inference yapılmaz |
| Ağaçlandırma puanı, yol grafı, greedy senaryo seçimi | Deterministik karar destek algoritmaları | Yapay zeka çıktısını ve coğrafi veriyi açıklanabilir önceliklere dönüştürme |
| Flora ve gölge ağacı kartları | Kaynak tabanlı veri seçimi ve kural tabanlı eşleme | İl bağlamında bitki kayıtları ve örnek türler; ayrı bir ML/LLM modeli değildir |

Uygulama çalışırken ChatGPT/GPT, Gemini, Claude veya bir görüntü üretme modeli çağrılmaz. SegFormer hazır ağırlıklarla kullanılır; takımımız modeli sıfırdan eğitmemiş veya yerel veride fine-tune etmemiştir. Katkımız modeli coğrafi işleme, yol analizi, senaryo algoritmaları ve kullanıcı arayüzüyle bütünleştirmektir.

### 2.2. SegFormer: neden bu model?

SegFormer (Xie ve arkadaşları, NeurIPS 2021), çok ölçekli özellikler çıkaran hiyerarşik Transformer encoder ve hafif MLP decoder kullanan bir semantic segmentation mimarisidir. Sınıflandırmanın tüm görüntüye tek etiket vermesi yerine her pikselin arazi sınıfını belirlemesi, ağaç örtüsü ve yollar çevresinde mekânsal hesap yapabilmemizi sağlar.

- **Model:** [boehnen/satlens-segformer](https://huggingface.co/boehnen/satlens-segformer), SegFormer-B0.
- **Orijinal uygulama:** [SatLens](https://github.com/boehnen/satlens) (referans; uygulama kodu kopyalanmadı).
- **Eğitim verisi:** [OpenEarthMap](https://open-earth-map.org/overview_oem), yüksek çözünürlüklü hava/uydu görüntüleri (yaklaşık 0,25–0,50 m GSD).
- **Bilimsel çalışma:** [SegFormer: Simple and Efficient Design for Semantic Segmentation with Transformers](https://arxiv.org/abs/2105.15203).
- **Seçim gerekçesi:** arazi örtüsüne özgü ön eğitim, hafif B0 mimarisi, yerel CPU/GPU çıkarımı ve yol ölçeğinde çalışmaya uygun görüntü çözünürlüğü. Yerel test verisinde diğer modellere üstünlük iddia edilmez.

Model sınıfları:

| ID | Sınıf | ID | Sınıf |
| --- | --- | --- | --- |
| 0 | Background (arka plan) | 5 | Tree (ağaç) |
| 1 | Bareland (çıplak zemin) | 6 | Water (su) |
| 2 | Rangeland (açık otlak/mera) | 7 | Agriculture land (tarım) |
| 3 | Developed space (geliştirilmiş alan) | 8 | Building (bina) |
| 4 | Road (yol) | 255 | NoData (model sınıfı değil) |

### 2.3. Modeli nereden indirdik ve nasıl doğruluyoruz?

Hugging Face Hub üzerinden [sabit revizyondan](https://huggingface.co/boehnen/satlens-segformer/tree/19cdd879e535d76e7fcbbd1e8b54dac9c1da90d6) yalnızca üç dosya indirilir.

| Özellik | Değer |
| --- | --- |
| Model kimliği | `boehnen/satlens-segformer` |
| Revision | `19cdd879e535d76e7fcbbd1e8b54dac9c1da90d6` |
| Ağırlık | `model.safetensors` (14.891.980 bayt) |
| SHA-256 | `68f1c70396d3e1b5a9b752408cadbafa90c655da816564ce7d9646b112392ac0` |
| Ek dosyalar | `config.json`, `preprocessor_config.json` |
| Yerel konum | `models/satlens/` |
| Lisans | Model metadata: MIT; eğitim görüntülerinin hakları ayrıdır |

[scripts/prepare_model.py](scripts/prepare_model.py) içerisindeki `snapshot_download` sabit revizyonu indirir. [SegFormerAdapter](golgekoridor/analysis/data/segformer.py) ağırlık boyutunu, SHA-256 özetini, model mimarisini, sınıf eşlemesini ve 512×512 ön işleme ayarlarını kontrol eder. Çıkarım sırasında model yalnızca yerel dosyadan yüklenir (`local_files_only=True`, `trust_remote_code=False`).

Orijinal SatLens geliştiricisinin bildirdiği validation mIoU değeri 0,596'dır. Bu değer bizim Karabük pilotumuzun doğruluğu değildir.

### 2.4. Türkiye geneli: ESA WorldCover

[ESA WorldCover 2021 v200](https://doi.org/10.5281/zenodo.7254221), Sentinel-1 radar ve Sentinel-2 optik uydu verileri kullanılarak ESA konsorsiyumunca hazırlanmış 11 sınıflı 10 m küresel arazi örtüsü ürünüdür.

[Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/esa-worldcover) STAC API ile seçilen koordinatları kapsayan raster döşemeleri bulunur; Data API ile yalnızca istenen GeoTIFF kesiti alınır. Bu yöntem izinli yüksek çözünürlüklü ortofoto bulunmayan illerde de bölgesel tarama yapılmasını sağlar. Sınıf kodları korunarak nearest-neighbor yeniden örnekleme ve döşeme birleştirme uygulanır. Kod: [worldcover.py](golgekoridor/analysis/application/worldcover.py).

Ağaç örtüsü kod 10, yapılaşmış alan kod 50'dir. Diğer sınıflar çalılık, otlak, tarım, çıplak zemin, kar/buz, su, sulak alan, mangrov ve yosun/likendir. Tekil ağaç, kaldırım ve sokak düzeyi gölge analizi için bu çözünürlük yeterli değildir.

## 3. Algoritmalar ve matematiksel yöntemler

### Uygulamada aktif hesapların kapsamı

Aşağıdaki formüller yalnızca deneysel notlarda bulunan yöntemler değildir: güncel arayüzden erişilebilen backend fonksiyonlarında uygulanır. Ancak her analiz modunda hepsi çalışmaz.

| Hesap | Çalıştığı mod | Kullanıcıya yansıması | Kod izi |
| --- | --- | --- | --- |
| Kentsel ağaçlandırma puanı | Konarı + bölgesel 10 m analiz | Ağaçlandırma ihtiyacı kartı; veri/şehirleşme eşikleri sağlanmazsa puan boş | [greening_priority](golgekoridor/analysis/application/greening.py#L6-L30) → [renderGreening](frontend/app.js#L236-L248) |
| Yol koridoru önceliği | Yalnız Konarı; yerel OSM verisi ve yeterli geçerli piksel gerekli | Renkli yol katmanı, kesim listesi ve kesim puanı | [analyze_roads](golgekoridor/roads/priority.py#L108-L117) → [roads_ui.js](frontend/roads_ui.js) |
| Dengeli / azami gölge aday seçimi | Yalnız Konarı; kaydedilmiş sınıf maskesi, yol verisi ve uygun adaylar gerekli | Koşullu yeşil altyapı senaryosu, iki strateji ve haritadaki aday noktaları | [create_plans / _choose](golgekoridor/planning/scenario.py#L96-L149) → [planning_ui.js](frontend/planning_ui.js) |
| Potansiyel yağmur suyu hacmi | Yalnız Konarı senaryo hesabı | Plan kartında litre cinsinden akış potansiyeli; kullanıcı yağış ve katsayı değerlerini değiştirebilir | [scenario_litres](golgekoridor/planning/scenario.py#L21-L23) → [plan çıktısı](golgekoridor/planning/scenario.py#L133-L139) |

[Analiz butonu](frontend/app.js#L250-L291) seçilen alan pilot sınırları içindeyse `POST /api/analyses`, aksi halde `POST /api/regional-analyses` çağırır. Yalnız pilot yolunda `loadRoads` ve `loadPlans` çalıştırılır. Plan arayüzü `POST /api/analyses/{analysis_id}/plans` isteğiyle hesapları tetikler. Bölgesel modda yol ve plan panelleri [gizlenir](frontend/app.js#L202-L207); bu nedenle 10 m şehir analizine yol, dikim veya su hesabı özelliği atfedilmemelidir.

Bu iz sürme kaynak kodu üzerinden yapılmıştır; yeni bir canlı çalıştırma veya doğruluk testi değildir.

### 3.1. Coğrafi ön işleme, tiling ve piksel sınıflandırması

AOI, WGS84 (EPSG:4326) koordinatlarıyla alınır. Pilot GeoTIFF'in EPSG:32636 koordinatları haritada kullanılan EPSG:3857 gridine dönüştürülür. Yer çözünürlüğünü yaklaşık korumak için orta enlemde Mercator ölçeği düzeltilir:

$$
s_{map} = \frac{s_{ground}}{\cos(\varphi)}
$$

Pilot RGB kanalları bilinear interpolation, veri geçerlilik maskesi nearest-neighbor ile yeniden örneklenir. WorldCover'da ise kategorik sınıf değerlerini korumak için nearest-neighbor kullanılır. Poligon seçiminde sınır dışındaki pikseller maske ile hariç tutulur.

Görüntü, örtüşmeyen 512×512 parçalara (tiles) ayrılır; eksik kenarlar edge padding ile tamamlanır. Bu, büyük görüntülerin tek seferde GPU belleğine yüklenmesini önler. PyTorch `inference_mode` ile modelin logits çıktısı alınır, bilinear interpolation ile piksel gridine büyütülür ve her pikselde en yüksek skorlu sınıf seçilir:

$$
\hat{y}_{ij}=\arg\max_{c\in\{0,\ldots,8\}} z_{ijc}
$$

Burada $z_{ijc}$, $(i,j)$ pikselinin $c$ sınıfına ait model skorudur. CPU veya CUDA otomatik seçilir. Maskeler birleştirilir; geçersiz pikseller 255 olarak işaretlenir. Renkli overlay, RGB görüntü ve sınıf renklerinin %55/%45 bileşimidir.

Kod: [geo_crop.py](golgekoridor/analysis/application/geo_crop.py), [analyze.py](golgekoridor/analysis/application/analyze.py), [segformer.py](golgekoridor/analysis/data/segformer.py), [aoi.py](golgekoridor/analysis/application/aoi.py).

### 3.2. Arazi sınıfı yüzdesi ve veri kapsamı

Her sınıfın geçerli pikseller içindeki payı ve AOI'nin veri kapsamı ayrı hesaplanır:

$$
P_c=100\frac{N_c}{N_{valid}},\qquad
C=100\frac{N_{valid}}{N_{AOI}}
$$

$N_c$: ilgili sınıfın piksel adedi; $N_{valid}$: geçerli piksel adedi; $N_{AOI}$: seçili sınır içindeki toplam piksel adedi.

Pilot genel oranlarında NoData hariç tutulur, geçerli Background sınıfı dahil kalır. Yol tampon analizinde ise hem NoData hem Background hariç tutulur. WorldCover'da yalnız tanımlı sınıf kodları geçerli sayılır. Veri kapsamı, modelin doğruluk yüzdesi değildir.

Pilot yapılaşma göstergesi $B=P_{Developed}+P_{Road}+P_{Building}$; bölgesel gösterge $B=P_{BuiltUp}$ olarak hesaplanır. Bunlar tam eşdeğer sınıf tanımları veya kesin geçirimsiz yüzey ölçümleri değildir.

Kod: [geotiff.py](golgekoridor/analysis/application/geotiff.py), [api/main.py](golgekoridor/api/main.py).

### 3.3. Kentsel ağaçlandırma öncelik puanı (0–100)

[3–30–300 kuralı (Konijnendijk, 2023)](https://doi.org/10.1007/s11676-022-01523-z) içindeki %30 mahalle ağaç taç örtüsü önerisi, başlangıç referansı olarak alınmıştır. Kuralın 3 ağaç ve 300 m bileşenleri uygulanmaz. Proje piksel sınıfı oranını kullanır; gerçek taç örtüsünü ölçmez.

$T$: ağaç oranı (%), $B$: yapılaşma göstergesi (%), $R=30$: referans hedef (%).

$$
A=\max(0,R-T)
$$

$$
D=100\max\left(0,\frac{R-T}{R}\right)
$$

$$
S=0.70D+0.30B
$$

$A$ yüzde puan açığı, $D$ göreli yüzde açık, $S$ kentsel öncelik puanıdır. Kodda göreli açık ve sonuç bir ondalığa yuvarlanır. Önce veri kapsamı %75'in altındaysa veya yapılaşma %20'nin altındaysa puan verilmez; bu koruma açık ve kırsal habitatların otomatik ağaçlandırma hedefi yapılmasını önlemeye yardımcı olur. Diğer durumlarda ağaç oranı hedefe ulaşmışsa puan 0 olur.

| Puan | Öncelik |
| --- | --- |
| 0–25 arası (25 hariç) | Düşük |
| 25–45 arası (45 hariç) | Orta |
| 45–65 arası (65 hariç) | Yüksek |
| 65 ve üzeri | Çok yüksek |

Hedefe ulaşma durumu ayrı etiketlenir. Örnek: ağaç %10, yapılaşma %70 ve yeterli veri kapsamı için açık 20 yüzde puan, göreli açık %66,7 ve puan yaklaşık 67,7/100'dür.

%70/%30 ağırlıkları ve koruma eşikleri ekibin açıklanabilir prototip tasarım kararlarıdır; bilimsel olarak kalibre edilmiş bir şehir standardı veya öğrenilmiş model parametresi değildir.

Kod: [greening.py](golgekoridor/analysis/application/greening.py). Dayanak ve örnekler: [CP11](docs/CP11_NEW_FEATURE_DEMO.md).

### 3.4. Yol koridoru önceliği: tampon, graf ve bağlı bileşenler

Konarı pilotunda [OpenStreetMap](https://www.openstreetmap.org/copyright) gerçek yol eksenleri AOI ile kesiştirilir ve metre cinsinden hesap için UTM 36N (EPSG:32636) sistemine dönüştürülür.

1. Yol çizgileri en fazla 75 m uzunluğunda kesimlere ayrılır.
2. Her kesimin iki yanında 10 m tampon oluşturulur. Tampon AOI ile sınırlandırılır.
3. NoData ve Background dışındaki pikseller üzerinden ağaç oranı ve geçerli kapsam hesaplanır. Kapsam %60'tan düşükse puan üretilmez.
4. Ağaç oranı %25'in altında ve geçerli kapsamı yeterli kesimler graf düğümleri olur. Uç noktaları en fazla 2 m uzaklıktaki düğümler bağlanır. Stack tabanlı derinlik öncelikli dolaşma (DFS) ile bağlı bileşenler ve toplam açık koridor uzunlukları bulunur.

Ağaç oranı $t$ bu bölümde 0–1 aralığındadır; $L$ bağlı açık yol kesimlerinin toplam uzunluğudur (metre).

$$
H=100(1-t)
$$

$$
G=100\min(L/300,1)
$$

$$
S_{road}=0.75H+0.25G
$$

$H$ gölge ihtiyacı proxy'si, $G$ koridor devamlılığı proxy'sidir. 75 ve üzeri yüksek, 50–75 arası (75 hariç) orta, 50 altı düşük önceliktir; yetersiz veride unknown döner. Kodda H ve G, ardından yol puanı bir ondalığa yuvarlanır.

Bu yöntem yalnız ağaç oranına bakmak yerine birbirine bağlı uzun açık güzergâhları da dikkate alır. Güneş açısı, bina gölgesi, yaya yoğunluğu veya gerçek kaldırım genişliği ölçülmez. OSM yol ekseni kaldırımın varlığını garanti etmez.

Kod: [roads/priority.py](golgekoridor/roads/priority.py). Ayrıntı: [CP3 bulguları](docs/CP3_FINDINGS.md).

### 3.5. Koşullu dikim adayları ve greedy çok kriterli seçim

Puanı hesaplanabilen yol kesimleri yüksek puandan düşüğe sıralanır. Kesimlerin %25, %50 ve %75 noktalarında yol doğrultusuna dik olarak her iki yanda 7, 11 ve 15 m uzaklıklar incelenir. İlk uygun uzaklık kabul edilir; en fazla 60 aday üretilir. Aday merkezinin Bareland veya Rangeland sınıfında olması ve varsayımsal taç alanındaki açık sınıf oranının en az %55 olması gerekir. Bu yalnızca görüntüye dayalı aday taramasıdır; otlakların dikime açılmasını öneren saha kararı değildir.

İki plan aynı müdahale adedi üst sınırı ile greedy (açgözlü) algoritma kullanır. Her iterasyonda henüz seçilmemiş, diğer seçilen noktalara en az 10 m uzaklıktaki adaylardan en büyük marjinal puanı veren seçilir. Bu yöntem kolay açıklanabilir ve hızlıdır; küresel optimum garantisi yoktur.

Varsayımsal taç yarıçapı $r=5$ m, yağmur suyu toplama çevresi yarıçapı $q=25$ m'dir. $A_{road}^{new}$ önceki taçlarla çakışmayan, adayın yol tamponuna denk gelen ek taç alanı; $A_{paved}^{new}$ önceki adaylara tahsis edilmemiş yeni yapılaşmış/yol/bina piksel alanıdır.

$$
h=\frac{A_{road}^{new}}{\pi r^2}\frac{S_{road}}{100},
\qquad w=\min\left(\frac{A_{paved}^{new}}{\pi q^2},1\right),
\qquad g=\frac{G}{100}
$$

| Strateji | Aday seçim fonksiyonu |
| --- | --- |
| Maksimum gölge | $h$ |
| Dengeli sürdürülebilirlik | $0.50h+0.35w+0.15g$ |
| Yağış veya akış katsayısı sıfır ise dengeli plan | $0.50h+0.50g$ |

Su bileşeni, yağış ve akış katsayısı pozitif olduğu sürece yeni sert yüzey alanına bağlıdır; pozitif yağış veya katsayı büyüklüğünün değişmesi tek başına aday sıralamasını değiştirmez, hesaplanan akış hacmini değiştirir. Sıfır değerinde dengeli stratejinin ağırlıkları tablodaki gibi değişir.

Alan tekrarlarını engellemek için geometrik union/difference ve raster Boolean maskeleri kullanılır. Yeterli aday yoksa istenen müdahale adedinden daha az nokta seçilebilir. Tür alternatifleri, pilotun üç kaynaklı türünden sırayla atanır; tür bazlı optimizasyon değildir.

Kod: [planning/scenario.py](golgekoridor/planning/scenario.py). Ayrıntı: [CP4 bulguları](docs/CP4_FINDINGS.md).

### 3.6. Potansiyel yağmur suyu hesabı

Her adayın varsayımsal 25 m çevresindeki Developed space, Road ve Building pikselleri potansiyel akış yüzeyi kabul edilir. Tekrarlanan pikseller bir defa sayılır. EPSG:3857 piksel alanının yaklaşık yer alanına dönüşümü:

$$
a_{pixel}=|\Delta x\Delta y|\cos^2(\varphi)
$$

1 mm yağışın 1 m² üzerinde 1 litre suya eşit olması kullanılarak:

$$
V_{L}=P_{mm}\,A_{m^2}\,C_r,\qquad V_{m^3}=V_L/1000
$$

$P$: kullanıcı tarafından girilen yağış (0–200 mm), $A$: benzersiz potansiyel akış yüzeyi (m²), $C_r$: akış katsayısı (0–1). Varsayılan değerler 20 mm, 0,8 ve 3 müdahale; müdahale aralığı 1–10'dur.

Örneğin 20 mm yağış, 100 m² yüzey ve 0,8 katsayı, 1.600 L (1,6 m³) potansiyel yüzey akışı verir. Bu suyun gerçekten yakalanması, depolanması veya ağaca ulaşması hesaplanmaz; eğim, drenaj, giriş yapısı ve saha tasarımı gerekir. [EPA yeşil altyapı rehberi](https://www.epa.gov/green-infrastructure/types-green-infrastructure) tasarım bağlamıdır.

## 4. Flora ve gölge ağacı önerileri

**81 il, 254 örnek kayıt, 171 farklı bilimsel ad.** Bunlar tam il florası veya yerli/endemik tür envanteri değil, kaynak kapsamı belirtilmiş örnek kayıtlardır.

- İlk dört ilde OGM kaynakları, 73 ilde açık lisanslı GBIF occurrence kayıtları, dört ilde resmî il kaynakları kullanılır.
- GBIF seçiminde Türkiye, il adı, Plantae, tür seviyesi, koordinat, coğrafi hata bulunmaması ve açık lisans filtrelenir. Bildirilmiş 10 km üzeri konum belirsizliği ve kültür/esaret işaretli kayıtlar elenir. İlk 100 sonuçtan farklı bilimsel adlara sahip en çok üç kayıt seçilir. İnsan gözlemleri önceliklidir.
- [Fotoğraf betiği](scripts/build_flora_photos.py) önce tekil GBIF medyasını, sonra aynı taksonun diğer GBIF medyalarını, ardından Wikidata P225/P18 ve Wikimedia Commons kaynaklarını dener. CC BY, CC BY-SA ve CC0 lisansları ayrı doğrulanır. Başarılı görseller 640 px WebP olarak saklanır; yazar, lisans ve kaynak [manifestte](frontend/flora_photos.json) tutulur. Eksik görsellerde ikon kullanılır.
- Her il için bir örnek gölge ağacı [shade_trees.json](frontend/shade_trees.json) içindeki kaba iklim gruplamasından seçilir: çitlenbik (*Celtis australis*), ova akçaağacı (*Acer campestre*), gümüşi ıhlamur (*Tilia tomentosa*) veya çınar yapraklı akçaağaç (*Acer platanoides*). Tür özellikleri RHS ve Kew POWO ile kaynaklandırılır; il eşlemesi proje varsayımıdır.

Bu özellikler ayrı bir yapay zeka modeli kullanmaz. Bir gözlem kaydı doğal yayılış, endemiklik, il genelinde temsil gücü veya dikim uygunluğu kanıtı değildir. Fotoğraf da seçilen ilde çekilmiş olmak zorunda değildir. Yerel köken, tür çeşitliliği, su ihtiyacı, istilacılık riski, kök alanı ve belediye/uzman onayı değerlendirilmelidir.

Ayrıntılar: [Flora kataloğu](docs/FLORA_CATALOG.md), [CP16 fotoğraf yöntemi](docs/CP16_REPORT.md), [CP17 gölge ağacı adayları](docs/CP17_REPORT.md).

## 5. Veri kaynakları ve lisanslar

| Kaynak | Kullanım ve erişim | Lisans / atıf |
| --- | --- | --- |
| [Hugging Face SatLens](https://huggingface.co/boehnen/satlens-segformer) | Sabit revizyondan SegFormer ağırlıkları | MIT metadata; eğitim verisi hakları ayrı |
| [OpenEarthMap](https://open-earth-map.org/overview_oem) | Hazır modelin upstream eğitim veri seti | Kaynak veri koşulları geçerli; projede eğitim seti dağıtılmaz |
| [OpenAerialMap STAC](https://api.imagery.hotosm.org/stac/search?collections=openaerialmap&bbox=32.50,41.10,32.80,41.30&limit=10) | 17 Mayıs 2021 Konarı UAV ortofotosu; iki GeoTIFF | CC BY 4.0; OpenAerialMap / Open Imagery Network contributor via WebODM |
| [ESA WorldCover](https://doi.org/10.5281/zenodo.7254221) / [Planetary Computer](https://planetarycomputer.microsoft.com/dataset/esa-worldcover) | 2021 v200 sınıflama; STAC ve raster crop API | CC BY 4.0; © ESA WorldCover project / modified Copernicus Sentinel data |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Pilot yol snapshot'ı, OSM harita altlığı | © OpenStreetMap contributors; ODbL 1.0 (veri), döşeme koşulları ayrı |
| [geoBoundaries](https://www.geoboundaries.org/) | Türkiye 81 il GeoJSON sınırları | CC BY-SA 2.0; [metadata](data/tur_adm1_metadata.json) |
| [Google Maps JavaScript API](https://developers.google.com/maps/documentation/javascript) | Opsiyonel yol/uydu görselleştirme ve alan seçimi | Google kullanım koşulları; piksel analizi yok |
| [GBIF](https://www.gbif.org/developer/occurrence) | İl bazlı flora kayıtları ve referans medya | Tekil kayıt/medya lisansı ve atfı ayrı |
| [OGM](https://www.ogm.gov.tr/), resmî il kaynakları | Flora adları ve bölge bağlamı | Katalogda özgün bağlantı ve kapsam |
| [Kew POWO](https://powo.science.kew.org/), [RHS](https://www.rhs.org.uk/plants), [Wikimedia Commons](https://commons.wikimedia.org/) | Doğal yayılış, tür özellikleri ve referans görseller | Tür ve görsel bazında kaynak/atıf |

Veri izi: [SOURCES.md](docs/SOURCES.md), [MODEL_PROVENANCE.md](docs/MODEL_PROVENANCE.md), [CP1_SOURCES.md](docs/CP1_SOURCES.md). Kaynak verilerin lisansları uygulama kodunun lisansından bağımsızdır.

## 6. Mimari ve teknoloji yığını

```mermaid
flowchart TD
    UI["JavaScript / Leaflet / Google Maps"] --> AOI["AOI: dikdörtgen veya poligon"]
    AOI --> API["FastAPI"]
    API --> Q{"Konarı pilotu mu?"}
    Q -->|Evet| OAM["İzinli yerel GeoTIFF"]
    OAM --> SEG["SegFormer / PyTorch"]
    SEG --> MASK["Piksel sınıf maskesi"]
    Q -->|Hayır| ESA["ESA WorldCover 2021 / STAC"]
    ESA --> STAT["Arazi örtüsü oranları"]
    MASK --> STAT
    STAT --> SCORE["Kentsel öncelik puanı"]
    MASK --> ROAD["OSM + GIS + bağlı bileşenler"]
    ROAD --> PLAN["Greedy senaryo seçimi"]
    SCORE --> UI
    PLAN --> UI
    FLORA["GBIF / OGM / Kew / RHS"] --> UI
```

| Katman | Teknolojiler |
| --- | --- |
| AI | Python 3.12, PyTorch, Transformers 5.0.0, Hugging Face Hub, Safetensors |
| GIS ve hesaplama | Rasterio, Shapely, PyProj, NumPy, Pillow |
| Backend | FastAPI, Uvicorn, HTTPX |
| Frontend | HTML, CSS, JavaScript, Leaflet 1.9.4, Lucide, opsiyonel Google Maps |
| Test | Pytest, Node.js test runner |

Kod, analysis (domain/application/data), roads, planning ve api modüllerine ayrılmıştır. Model bir kez yüklenir, inference kilitle korunur. Çıktılar `outputs/web/<analysis_id>/` altında PNG maske/overlay, JSON rapor ve pilotta GeoTIFF/GeoJSON olarak saklanır. Analiz isteği en fazla 4.194.304 pilot pikseliyle; bölgesel istek en fazla 1.048.576 piksel ve dört kaynak döşemeyle sınırlandırılır.

[Ayrıntılı mimari](docs/ARCHITECTURE.md).

## 7. Kurulum ve çalıştırma

Windows, Python 3.12 ve ilk kurulum için internet gerekir. GPU opsiyoneldir. CUDA 12.8 uyumlu NVIDIA sürücüsü önerilir.

```powershell
git clone https://github.com/onurryazgann/hackaton2026.git
cd hackaton2026\GolgeKoridor_AI_Starter
# NVIDIA GPU:
powershell -ExecutionPolicy Bypass -File .\setup.ps1 -Cuda
# Alternatif olarak CPU:
# powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

Kurulum, sanal ortamı ve PyTorch bağımlılıklarını kurar; model eksikse Hugging Face'den indirir, doğrular ve test/smoke check çalıştırır. Model Git deposunda tutulmadığı için ilk indirme gereklidir.

### Pilot görüntüsünü edinme

Git deposu pilot GeoTIFF dosyalarını içermez. Özel demo paketiniz yoksa izinli orijinal rasterları şu şekilde yerel olarak indirebilirsiniz:

```powershell
New-Item -ItemType Directory -Force data\imagery | Out-Null
Invoke-WebRequest "https://oin-hotosm-prod.s3.amazonaws.com/635a64105f1fd800066121f1/0/635a64105f1fd800066121f2.tif" -OutFile "data\imagery\635a64355f1fd800066121f3.tif"
Invoke-WebRequest "https://oin-hotosm-prod.s3.amazonaws.com/635a638a5f1fd800066121ee/0/635a638a5f1fd800066121ef.tif" -OutFile "data\imagery\635a63dc5f1fd800066121f0.tif"
```

Kaynak atfını koruyun: OpenAerialMap / Open Imagery Network contributor via WebODM, CC BY 4.0. İlk raster canlı pilotun varsayılan kaynağıdır. Kaynak metadata ve OSM snapshot depoda mevcuttur.

```powershell
.\run.bat
```

Başlatıcı 8765–8770 aralığında güncel backend'i doğrular veya uygun porta başlatır. Terminalde gösterilen URL'yi açın. Alternatif:

```powershell
.\.venv\Scripts\python.exe -m uvicorn golgekoridor.api.main:app --host 127.0.0.1 --port 8765
```

- İl seçin; alan menüsünden dikdörtgen veya poligon çizin. Poligonu en az üç köşeyle tamamlayın; Geri al veya Escape ile düzenleyin.
- Konarı için **Pilot görüntüsüne git**, küçük bir alan seçin ve analiz edin. Yol ve plan katmanlarını açın.
- Pilot dışındaki analiz internet üzerinden WorldCover verisini getirir. Yerel pilot, model ve veri hazırsa çevrimdışı kullanılabilir.
- Google Maps anahtarı isteğe bağlıdır; [kurulum kılavuzuna](docs/GOOGLE_MAPS.md) bakın. Anahtar kaynak depoya eklenmemelidir. Anahtarsız açık harita kullanılabilir.

Fotoğraf kataloğunu yenilemek ve yalnızca gölge ağaçlarının eksik fotoğraflarını almak için:

```powershell
.\.venv\Scripts\python.exe scripts/build_flora_photos.py
.\.venv\Scripts\python.exe scripts/build_flora_photos.py --shade-only
```

Ağ kısıtlıysa Python 3.12/Windows uyumlu wheel dosyalarını hazırlayıp `setup.ps1 -WheelDir "C:\path\wheels"` kullanın. GPU için ayrıca `-Cuda` ve uyumlu CUDA wheel seti gerekir. Smoke test, sentetik görüntü ile çalışma kontrolüdür; doğruluk ölçümü değildir.

## 8. Doğrulama, sınırlamalar ve gelecek çalışmalar

### Belgelenmiş örnek sonuçlar

[CP11 doğrulama raporundaki](docs/CP11_NEW_FEATURE_DEMO.md) iki Karabük merkez AOI'si, aynı WorldCover kaynağından 13 Aralık 2026 tarihinde analiz edilmiştir:

| Alan | Ağaç | Yapılaşma | Kapsam | Puan |
| --- | ---: | ---: | ---: | ---: |
| Kentsel örnek 1 | %11,11 | %88,89 | %100 | 70,8 |
| Kentsel örnek 2 | %53,6 | %40,9 | %100 | 0,0 |

Aynı raporda Konarı pilotunda RTX 4060 ile gerçek CUDA çıkarımı, 168×149 piksel seçili alanda 15,35 saniye olarak kaydedilmiştir. Ağaç %19,48, yapılaşma %11,39 bulunduğundan kentsel tarama puanı verilmemiştir. Bu süre tüm pilot API işlemi içindir ve genel hız garantisi değildir.

Testleri çalıştırma:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
node --test tests/*.test.cjs
git diff --check
```

Python testleri sınıf maskesi, GeoTIFF, bölgesel veri, poligon, yol ve planlama hesaplarını; JavaScript testleri flora, sıfırlama ve Google harita entegrasyonunu kapsar. Önceki test kayıtları [PROGRESS.md](docs/PROGRESS.md) ve checkpoint raporlarındadır.

### Bilimsel ve teknik sınırlar

- Karabük pilotu kırsal Konarı Köyü ile sınırlıdır; 2021 görüntüsü güncel şehir merkezi veya bütün Türkiye için yüksek çözünürlüklü sonuç değildir.
- Yerel etiketli referans bulunmadığından IoU, precision/recall veya yerel doğruluk ölçülmemiştir. Upstream mIoU yerel sonuç değildir. Tiling kenar artefaktları ve sınıflandırma hataları mümkündür.
- Gerçek gölge, hava/yüzey sıcaklığı değişimi, hava kalitesi artışı, karbon tutulumu veya biyolojik çeşitlilik artışı ölçülmez. Bunlar sürdürülebilirlik hedefleridir, doğrulanmış proje etkileri değildir.
- Planlar gerçek dikim izni, toprak uygunluğu, altyapı, mülkiyet, erişilebilirlik veya drenaj kontrolü sağlamaz. %30 referansı ve puan ağırlıkları her ekosisteme uygulanacak standartlar değildir.
- Gelecek çalışmalar: farklı şehirlerden izinli yüksek çözünürlüklü güncel görüntüler; saha etiketleriyle model validasyonu; gerçek güneş/gölge, yaya ağı ve mikroiklim verileri; yerel botanik uzmanları ve belediyelerle tür/alan uygunluğu doğrulaması.

Bilimsel bağlam: [Ziter ve arkadaşları, kent ağacı örtüsü ve hava sıcaklığı](https://doi.org/10.1073/pnas.1817561116), [Pardee ve Philpott, yerel bitkiler ve arılar](https://doi.org/10.1007/s11252-014-0349-0). Bu çalışmalardaki etkiler Karabük'e sayısal tahmin olarak aktarılmamıştır. [Tüm sınırlamalar](docs/LIMITATIONS.md).

## 9. Sunum ve ek belgeler

- [5 dakikalık sunum metni](presentation/5_DAKIKA_SUNUM.md)
- [CP5 sunum dosyası](presentation/GolgeKoridor_Pitch_CP5.pptx) ve [55 saniyelik pilot demo videosu](presentation/GolgeKoridor_55s.mp4) (altyazılı ekran montajı)
- [Demo adımları](docs/DEMO.md), [teslim kontrolü](docs/DELIVERY.md)
- [CP1 görüntü analizi](docs/CP1_FINDINGS.md), [CP2 harita](docs/CP2_FINDINGS.md), [CP3 yol analizi](docs/CP3_FINDINGS.md), [CP4 senaryolar](docs/CP4_FINDINGS.md)
- [CP12](docs/CP12_REPORT.md), [CP13](docs/CP13_REPORT.md), [CP14](docs/CP14_REPORT.md), [CP15](docs/CP15_REPORT.md), [CP16](docs/CP16_REPORT.md), [CP17](docs/CP17_REPORT.md): arayüz ve özellik geliştirmeleri.

GölgeKoridor AI, yapay zekayı tek başına bir sonuç üreticisi olarak değil, sürdürülebilir şehir planlamasında açıklanabilir, kaynaklandırılmış ve saha doğrulamasına açık kararların ilk adımı olarak kullanır.
