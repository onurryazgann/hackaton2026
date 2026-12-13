# CP11 — Flora ve kentsel ağaçlandırma taraması

## Canlı gösterim (yaklaşık 60 saniye, analiz önceden hazırsa)

1. `run.bat` ile açılan **yeni portu** kullanın. 8768 gibi eski bir sekmeyi yenilemek çalışan Python sürecini güncellemez.
2. Karabük'ü seçin. İl raporundan gelen altı bitki adını, kapsam notunu ve OGM kaynak bağlantısını gösterin. Bunların seçili sokak için dikim önerisi olmadığını söyleyin.
3. **Karabük merkez** düğmesini seçip küçük bir kentsel dikdörtgen çizin. **AI ile analiz et** düğmesine basın. Pilot dışındaki bu sonuç 2021 ESA WorldCover **10 m sınıflamasıdır**; yerel SegFormer çıkarımı değildir.
4. Ağaç ve yapılaşma oranlarını, %30 başlangıç referansını, göreli açığı ve açıklanabilir 0–100 prototip puanı gösterin. Google uydu/yol görünümüne geçip analiz sonucunun korunduğunu gösterin. Google görüntüsü analiz verisi değildir.
5. İkinci alanı karşılaştırın. Aşağıdaki **gerçek** iki sonuç aynı gün ve aynı veri kaynağıyla üretildi; seçili sınırlar değişirse yüzdeler değişebilir.

| Karabük merkez AOI (K; D) | Ağaç | BuiltUp | Kapsam | Puan | Yorum |
|---|---:|---:|---:|---:|---|
| 41.20426, 32.62379 – 41.20749, 32.62852 | %11,11 | %88,89 | %100 | 70,8/100 | Çok yüksek; küçük ve yapılaşmış örnek |
| 41.20669, 32.61008 – 41.21315, 32.62146 | %53,6 | %40,9 | %100 | 0,0/100 | %30 referansına ulaşmış |

İlk satır 13 Aralık 2026'da güncel 8769 backend'ine gerçek `/api/regional-analyses` isteğiyle; ikinci satır aynı backend'in Chrome arayüzünde gerçek alan seçimiyle doğrulandı. Sıcaklık, gölge, boş dikim alanı veya uygulanabilir ağaç sayısı ölçülmedi. Sunumda puanı **dikim izni** diye yorumlamayın.

## Yöntem ve dayanak

- Konijnendijk (2023), [3–30–300 kuralında](https://doi.org/10.1007/s11676-022-01523-z) mahalle başına en az %30 ağaç taç örtüsü önerir. Burada yalnızca **30** bileşeni başlangıç referansı olarak alınır. Piksel sınıfı oranı gerçek mahalle taç örtüsü ölçümü değildir; kurak ve açık habitatlarda aynı hedef otomatik uygulanmaz.
- [Ziter ve arkadaşları (2019)](https://doi.org/10.1073/pnas.1817561116), inceledikleri ABD kentinde blok ölçeğindeki taç örtüsü ile yaz gündüz hava sıcaklığı arasında ilişki buldu. Bu proje o çalışmanın sıcaklık etkisini Karabük'e aktarmıyor ve sıcaklık tahmini üretmiyor.
- Göreli açık = `max(0, (30 - tree) / 30) × 100`. Kentsel tarama puanı = `0,70 × göreli açık + 0,30 × yapılaşma göstergesi`. %70/%30 ağırlıkları, %20 yapılaşma ve %75 geçerli veri eşikleri **proje varsayımıdır**, bilimsel kalibrasyon değildir. Ağaç oranı %30'a ulaşmışsa puan sıfır; yetersiz veri veya kentsel kanıt varsa puan boş kalır.
- Pilot SegFormer'da Developed space + Road + Building birbirinden ayrı sınıflardır; bölgesel WorldCover'da yalnız BuiltUp kullanılır. Bu iki yapılaşma tanımı eşdeğer değildir. Puan, aynı alanın sabit sınıf oranlarından hesaplanır ve harita altlığına bağlı değildir.
- [Pardee ve Philpott (2014)](https://doi.org/10.1007/s11252-014-0349-0) inceledikleri kent bahçelerinde yerel bitkiler ve arı toplulukları arasında bağlam bağımlı ilişkiler buldu. Bu, katalogdaki bir adın Karabük'teki belirli sokakta polinatör yararı sağlayacağını kanıtlamaz. Flora paneli yalnızca kaynakta raporlanan yerel/bölgesel adları ve kapsamı gösterir; doğrulanmamış bilimsel adlar boş kalır.

## Kapsam ve test

- Flora: Karabük (il raporu, 6 ad), İzmir (Balçova alanı, 5 ad), Konya (üç ili kapsayan OGM bölgesi, 4 ad), Ankara (OGM doğal yayılış örneği, 1 tür). Kalan 77 ilde veri bekleniyor. İl kaydı ile doğal yayılış, kent uygunluğu ve saha izni ayrı kavramlardır. Kaynak URL'leri `frontend/flora_catalog.json` içinde; lisans belirsizse kaynak metni yeniden dağıtılmaz, yalnız ad ve bağlantı gösterilir.
- `pytest -q`, `node --test tests/flora_ui.test.cjs tests/google_map_integration.test.cjs`, `node --check frontend/app.js` ve `git diff --check` ile regresyonu denetleyin. Gerçek Chrome'da Karabük ve İzmir kartları, İzmir OGM bağlantısının açılması, 8769 gerçek bölgesel analiz kartı ve Google uydu katmanına geçiş doğrulandı.
- 8769'da Konarı pilotunda 41.2321,32.7776–41.2325,32.7782 alanı gerçek CUDA SegFormer ile 168×149 piksel ve 15,35 saniyede analiz edildi. Ağaç %19,48, yapılaşma göstergesi %11,39, bir OSM yol kesimi; kırsal/kentsel kanıt yetersiz olduğundan `score: null` ve açık habitat uyarısı döndü. Bu, puan korumasının yüksek çözünürlüklü yolda da çalıştığını doğrular; kullanıcı arayüzünde bu ikinci isteğin kartı ayrıca açılmadı.
- 8768 eski backend'in `/api/runtime` özeti dosyayı her istekte yeniden okuduğundan güncel görünüyordu. Yeni `runtime_generation` işareti ve başlangıçta sabitlenen hash ile `run.bat` eski süreci atlayıp 8769'u açtı. Sonraki kod değişikliklerinde aynı yöntem eski sürecin tekrar kullanılmasını önler.
- Yeni puan mevcut sınıf yüzdelerinden deterministik ve ek model çıkarımı yapmadan hesaplanır. Bu oturumda bölgesel iki istek yaklaşık 2,2 ve 1,855 saniye sürdü; farklı alan ve ağ koşulları nedeniyle bunlar kontrollü önce/sonra hız karşılaştırması değildir.

## Sınırlamalar

WorldCover 2021 çözünürlüğü kaldırım veya tek ağacı güvenilir biçimde ayırmaz. Yerel IoU ölçümü yoktur. Kapsam yüzdesi doğruluk değildir. Düşük puan/sıfır puan her alanın iyi planlandığını; yüksek puan dikime uygun boş arazi olduğunu göstermez. Tarım, bozkır, sulak alan ve suyu korumak gerekir. Mikro saha için toprak, altyapı, mülkiyet, eğim, güvenlik ve ekolojik uzman incelemesi gerekir. 81 ilde kaynaklı flora kataloğu henüz tamamlanmadı.


## Sonraki veri güncellemesi (13 Aralık 2026)

CP11 metnindeki “kalan 77 ilde veri bekleniyor” satırları o checkpoint'in durumunu anlatır. Sonraki güncellemede 81 ilin tamamına kaynak bağlantılı örnek kayıt eklendi; türlerin yerli veya dikime uygun olduğu sonucuna varılmadı. Güncel kapsam ve veri seçimi: [81 il flora kartı](FLORA_CATALOG.md). Sunumda bir GBIF gözlemini il bitki envanteri veya otomatik dikim önerisi olarak anlatmayın.
