# GölgeKoridor — slayt slayt konuşma metni

Sunum: https://chatgpt.com/space/page_b50ce30d07ac81918507bf650fbdea31

**Plan:** 4 dakika anlatım + 1 dakika demo. Güncel sürüm 10 slayttır. Metinler sunumun konuşmacı notlarında da bulunur. Süreler prova hedefidir.

| Slayt | Konu | Süre |
|---|---|---|
| 1 | GölgeKoridor | 0:00–0:20 |
| 2 | Gelecek nesillere yaşayan bir doğa bırakmak | 0:20–0:40 |
| 3 | Yapay alanlar büyürken doğal alanlar baskı altında | 0:40–1:05 |
| 4 | Bir köyde başladık, keşif ve taramayı genişlettik | 1:05–1:35 |
| 5 | Görüntüyü, analiz edilebilir arazi sınıflarına ayırıyoruz | 1:35–2:05 |
| 6 | Ağaç örtüsündeki açığı ve önceliği açıklıyoruz | 2:05–2:35 |
| 7 | Yeşillendirme kararına bitki bilgisini de katıyoruz | 2:35–3:00 |
| 8 | Harita, model ve kaynaklar tek bir analiz akışında | 3:00–3:25 |
| 9 | İnsanı ve ekosistemi birlikte düşünmek | 3:25–4:00 |
| 10 | Bir il seçelim. Alanı inceleyelim. Kaynağı görelim. | 4:00–5:00 |

## Slayt 1 — GölgeKoridor

**Süre:** 0:00–0:20

GölgeKoridor’u, yapay zekâyı sürdürülebilir bir geleceğin hizmetine sunmak için geliştirdik. İnsanların betonların arasında sıkışmadığı, doğanın yaşam alanlarının korunduğu kentler hayal ediyoruz. Bölgesel bitki çeşitliliğini destekleyerek yeşil alanları ve bize özgü ekosistemleri gelecek nesillere aktarabilmek istiyoruz. Bu amaçla haritalama, arazi analizi ve bitki verilerini bir araya getirdik.

## Slayt 2 — Gelecek nesillere yaşayan bir doğa bırakmak

**Süre:** 0:20–0:40

Bizim çıkış noktamız gelecek nesillere yaşayan bir doğa bırakmak. Kentleri planlarken insan yaşamıyla birlikte bitkilerin ve diğer canlıların yaşam alanlarını da düşünmek istiyoruz. Yeşil örtünün nerede desteğe ihtiyaç duyduğunu ve bölgesel bitkileri birlikte ele alarak bu hedefe somut bir başlangıç yaptık.

## Slayt 3 — Yapay alanlar büyürken doğal alanlar baskı altında

**Süre:** 0:40–1:05

Bu ihtiyacın tarihsel bir karşılığı var. Bakanlığın CORINE değerlendirmesine göre Türkiye’de 1990–2018 arasında yapay alanlar yaklaşık 603 bin hektar arttı; orman ve yarı doğal alanlar sınıfı yaklaşık 1,55 milyon hektar azaldı. Bu karşılaştırma arazi planlamasının önemini gösteriyor. Biz bu baskıyı gözeten, veriyle desteklenen yeşil alan kararlarına katkı sunmak istiyoruz.

## Slayt 4 — Bir köyde başladık, keşif ve taramayı genişlettik

**Süre:** 1:05–1:35

İlk aşamada Karabük Konarı’ndaki izinli görüntüyle analiz zincirini kurduk. Ardından sistemi 81 il sınırı, il seçimi ve ülke genelindeki alan taramasıyla genişlettik. Leaflet ile Google yol ve uydu haritalarını ortak seçim akışına bağladık. Kullanıcı dikdörtgen veya kendi poligonunu çiziyor, analiz katmanını harita üzerinde inceleyebiliyor. Harita burada yalnızca görsel değil, kullanıcının araştıracağı alanı tanımladığı temel araç.

## Slayt 5 — Görüntüyü, analiz edilebilir arazi sınıflarına ayırıyoruz

**Süre:** 1:35–2:05

Yapay zekâ tarafında ön eğitimli SegFormer modelini sisteme entegre ettik. İzinli ortofotoyu koordinatlarını koruyarak kırpıyor, araziyi dokuz sınıfa ayırıyor ve sonucu tekrar haritaya yerleştiriyoruz. PyTorch ve Transformers üzerinden GPU veya CPU’da gerçek çıkarım yapıyoruz. Pilot dışındaki alanlar için ESA WorldCover’ın yayımlanmış 10 metrelik verisini ayrı bir analiz yolu olarak bağladık. Böylece farklı veri kaynaklarını aynı kullanıcı akışında buluşturduk.

## Slayt 6 — Ağaç örtüsündeki açığı ve önceliği açıklıyoruz

**Süre:** 2:05–2:35

Makaleleri yalnızca arka plan olarak bırakmadık, yönteme dönüştürdük. 3-30-300 yaklaşımının yüzde 30 taç örtüsü bileşenini başlangıç referansı aldık. Örneğin seçili küçük bir alanda ağaç sınıfı yüzde 11,11 ise referansla fark 18,89 puan. Göreli açık ve yapılaşmayı birleştirerek öncelik puanı üretiyoruz. Ağırlıklar bizim prototip varsayımımız; düşük veri kapsamı veya kentsel kanıt yetersizliğinde puan vermiyoruz. Bu bir saha incelemesine başlama göstergesi.

## Slayt 7 — Yeşillendirme kararına bitki bilgisini de katıyoruz

**Süre:** 2:35–3:00

Bir alanı yeşillendirirken bitkinin o çevreyle ilişkisini de düşünmeliyiz. Bu amaçla 81 il için OGM, resmî kaynaklar ve açık lisanslı GBIF kayıtlarından toplam 254 örnek bitki kaydı topladık. Kaynak bağlantılarını ve referans fotoğraflarını arayüze ekledik. Ayrıca koşulları belirtilmiş ağaç adayları gösteriyoruz. Hedefimiz yerel doğayı araştırmayı kolaylaştırmak; kesin tür seçimi için yerel köken, iklim, su ihtiyacı ve saha uygunluğu ayrıca doğrulanmalı.

## Slayt 8 — Harita, model ve kaynaklar tek bir analiz akışında

**Süre:** 3:00–3:25

Teknik katkımız bu parçaları çalışan bir karar destek akışına bağlamak. Rasterio ile görüntüyü, Shapely ve PyProj ile geometriyi ve koordinat dönüşümlerini yönetiyoruz. FastAPI analiz servisini sunuyor. Harita seçimi değiştiğinde sonuçları yeniliyor, veri kapsamını ve kaynağını ekranda gösteriyoruz. OSM yol kesimleri ve koşullu planlar da pilotta bu yapıya bağlı. Farklı kaynaklar kullanıcının aynı alan üzerinde araştırma yapmasını sağlıyor.

## Slayt 9 — İnsanı ve ekosistemi birlikte düşünmek

**Süre:** 3:25–4:00

Vizyonumuz insan için daha yaşanabilir alanları, doğa için ekolojik uyumu ve kaynakların bilinçli kullanımını birlikte düşünmek. Prototip bugün haritalama, arazi analizi, flora keşfi ve koşullu yeşil altyapı senaryolarını bir araya getiriyor. Yağmur suyunu tutarak su tasarrufu sağlamak da geliştirmek istediğimiz yönlerden biri. Hackathon süresinde saha uygulaması ve gerçek tasarruf ölçümüne ulaşamadık. Bir sonraki adım uzmanlarla doğrulama ve çevresel kazanımı sahada ölçmek.

## Slayt 10 — Bir il seçelim. Alanı inceleyelim. Kaynağı görelim.

**Süre:** 4:00–5:00

0–15 saniye: Türkiye haritasında iki farklı ile geçin ve flora kartının değiştiğini gösterin. 15–35 saniye: Google yol/uydu veya açık haritada önceden seçili bir alanın maskesini, ağaç oranını ve öncelik kartını gösterin. 35–45 saniye: Bir bitkinin kaynak ve fotoğraf ayrıntısını açın. 45–60 saniye: İkinci sekmedeki Konarı pilotunda önceden üretilmiş gerçek SegFormer sonucunu gösterin. Kapanış: GölgeKoridor ile yeşil alanı yalnızca görmek değil, onu veriye dayanarak planlamak istiyoruz.

## Demo hazırlığı

- İki sekmeyi önceden açın: Türkiye/il taraması ve Konarı AI sonucu. Sonuçları yükleyip modelin ilk açılışını tamamlayın.
- İlk bölümde iki farklı il seçerek ülke kapsamını gösterin; ardından küçük ve önceden doğrulanmış bir alanın sonucuna geçin.
- Zaman kalırsa poligon seçim aracını ve Google yol/uydu geçişini gösterin. Bir dakikada tüm butonlara basmaya çalışmayın.
- Bölgesel sonuç için “WorldCover verisinden tarama”, Konarı maskesi için “SegFormer ile ürettiğimiz pilot sonuç” ifadelerini kullanın.
- İnternet aksarsa yerel çevrimdışı pilotu açın; analiz beklerken hazır sonucu, önceden hesaplandığını belirterek gösterin.

## Jüri soruları için kısa yanıtlar

**Modeli siz mi eğittiniz?** Ön eğitimli SegFormer modelini kullandık. Katkımız; modelin hazırlanması ve doğrulanması, koordinatlı görüntü kırpma, gerçek çıkarım, maske ve istatistik üretimi ile harita/karar destek entegrasyonu. Bu depoda yeniden eğitim veya fine-tuning kaydı yok.

**Neden iki analiz kaynağı var?** Pilot, izinli yüksek çözünürlüklü görüntüde model çıkarımını gösteriyor. Bölgesel akış, seçilen diğer alanlarda 10 m WorldCover sınıflamasını kullanarak erişimi genişletiyor.

**%30 nereden geliyor?** Konijnendijk'in 3-30-300 yaklaşımında mahalle taç örtüsü için önerilen bileşen. Prototip bunu tarama referansı olarak kullanıyor; WorldCover piksel sınıf oranı doğrudan mahalle taç örtüsü ölçümü değil. %70/%30 puan ağırlıkları proje varsayımı.

**Katalogdaki tüm bitkiler yerli mi?** Hayır. Kaynaklı il/bölge adları ve GBIF örnek kayıtları var; gözlem kaydı, yerli yayılış veya dikim uygunluğu garantisi değil. Yerel köken ve saha uyumu ayrıca kontrol edilmeli.

**Su tasarrufu ne durumda?** Pilot koşullu senaryoda potansiyel akış hesabı var. Saha kurulumu, su toplama ve gerçekleşen tasarruf ölçümü sonraki aşama.


## Yeni grafik için jüri notu

Grafik, CORINE sınıflarındaki 1990–2018 net değişimini gösterir. “Yapay alan” yalnızca beton yüzey demek değildir. “Orman ve yarı doğal alan” sınıfı da yalnızca ağaçları kapsamaz; maki, çayır ve seyrek bitkili/bitkisiz açık alanları içerir. İki sınıftaki değişimlerin tamamının birbirine dönüşüm olduğunu söylemeyin. Endemik tür kaybı ölçümü değildir; son veri yılı 2018 olduğu için 2026 durumu gibi sunmayın.

## Kaynak notları

- Slayt 1: Takımın proje amacı; çevresel etki henüz ölçülmedi.
- Slayt 2: Takım vizyonu; katalog doğrulanmış endemik tür envanteri değildir.
- Slayt 3: ÇŞİDB, https://cevreselgostergeler.csb.gov.tr/genel-arazi-ortusu-dagilimi-i-85766 ; Çevresel Göstergeler 2024, bölüm 8.1. Yapay alan +602640 ha, orman/yarı doğal alan -1550586 ha. Grafikte ha/1000 kullanılır. Yalnız iki sınıf gösterilir. Yarı doğal sınıf seyrek bitkili/bitkisiz açık alanları da kapsar. Azalışın tamamı kentleşmeye bağlanmaz. Bu, 2018’de biten tarihsel karşılaştırmadır.
- Slayt 4: README; docs/CP14_REPORT.md; docs/GOOGLE_MAPS.md; data/tur_provinces.geojson. 81 ilde canlı model testi yapıldığı iddia edilmez.
- Slayt 5: analysis/data/segformer.py; MODEL_PROVENANCE.md. Ön eğitimli model: boehnen/satlens-segformer. Eğitim tarafınıza ait değildir. Ortofoto OAM/OIN 17.05.2021 CC BY 4.0; WorldCover 2021 v200. Google pikselleri modele gönderilmez.
- Slayt 6: Konijnendijk (2023), DOI 10.1007/s11676-022-01523-z. greening.py; docs/CP11_NEW_FEATURE_DEMO.md. Örnek AOI: 41.20426,32.62379–41.20749,32.62852. Mahalle taç örtüsü ile sınıf piksel oranı eşdeğer değildir; yerel doğruluk veya sıcaklık etkisi ölçülmemiştir.
- Slayt 7: docs/FLORA_CATALOG.md; docs/CP16_REPORT.md; docs/CP17_REPORT.md; frontend/flora_photos.json. Fotoğraf: betsyyyy, https://www.gbif.org/occurrence/6234473546, CC BY 4.0. Katalog temsili bir il envanteri değildir.
- Slayt 8: requirements.txt; docs/ARCHITECTURE.md; CP14_REPORT.md; roads/priority.py; planning/scenario.py. Teknik testler kullanım ve geometriyi sınar; model doğruluğu anlamına gelmez.
- Slayt 9: Proje vizyonu; planning/scenario.py; docs/CP4_FINDINGS.md. Su hacimleri varsayımsal potansiyeldir. İnsan, doğa ve kaynaklar üzerindeki etkiler henüz ölçülmüş kazanım değildir.
- Slayt 10: Demo öncesinde iki sekme ve analiz sonuçları hazır olmalı. Yeni çıkarım başlatılırsa kalan sürede diğer özelliklere geçin. Kaydedilmiş sonucu canlı çıkarım diye anlatmayın. Bölgesel WorldCover ile pilot SegFormer kaynağını birer cümleyle belirtin.

