# 81 il flora kartı: veri kapsamı

13 Aralık 2026 anlık veri paketi: 81 ilde toplam 254 örnek ad/kayıt. İlk dört ilin OGM kayıtları korundu (Ankara, İzmir, Konya, Karabük). Diğer 77 ilin 73'ünde 217 GBIF occurrence kaydı, dört ilde 21 resmî il kaynağı adı gösterilir. Kilis'te açık lisans koşullarına uyan tek kayıt vardır; sayı doldurmak için başka tür uydurulmadı.

GBIF kayıtları `data/flora_gbif_raw.json` içinde il kodu, bilimsel ad, occurrence key, kayıt türü, lisans, varsa veri kümesi ve konum belirsizliğiyle saklanır. `python scripts/build_flora_catalog.py` bu anlık kaydı ve resmî il kaynaklarını `frontend/flora_catalog.json` dosyasına dönüştürür. Her GBIF satırındaki **Kaydı aç** bağlantısı tekil occurrence sayfasına gider; bağlantı ve lisans satırda gösterilir. Fotoğraf veya medya yeniden kullanılmaz.

## Seçim ve yorum

- Sorgu: `country=TR`, il adı (GBIF'de çoğunlukla Türkçe karakter olmadan), `taxonKey=6` (Plantae), `taxonRank=SPECIES`, `hasCoordinate=true`, `hasGeospatialIssue=false`, açık lisans `CC_BY_4_0` veya `CC0_1_0`; il adı kaydın `stateProvince` alanında kontrol edildi. İlk 100 sonuçtan farklı bilimsel adlara sahip en çok üç kayıt seçildi. Konum belirsizliği verildiyse 10 km üstü elendi; belirsizlik alanı bulunmayan koleksiyon/veri kayıtları ayrıca etiketlendi. `captive`/`cultivated` işaretli kayıtlar seçilmedi.
- İnsan gözlemleri önce, koleksiyon örnekleri sonra seçildi. `OCCURRENCE` türündeki kayıtlar kanıt türü belirsiz olarak gösterilir. Bu akış **tam veya temsili flora örneklemesi değildir**: sıralama, açık lisans ve veri yayımlama yoğunluğu iller arasında farklılık yaratır. Kayıtlarda olası kültür, yabancı/istilacı tür ve taksonomik hata olabilir. GBIF'deki `wild` işareti bile yerli/doğal yayılış kanıtı sayılmaz.
- Bu veri hiçbir ilde, seçili dikdörtgen içinde veya yaya yolu üzerinde türün bulunduğunu, dikime uygunluğunu, ekolojik yararını ya da sıcaklık etkisini göstermez. Ağaçlandırma için bağımsız yerel flora, köken, istilacılık, toprak/su, altyapı ve uzman incelemesi gerekir.

GBIF API: https://www.gbif.org/developer/occurrence ; veri atfı: https://www.gbif.org/citation-guidelines . Dağıtılan tekil occurrence kayıtlarının özgün atfı ve lisansı ilgili kaydın bağlantısında bulunur. Toplu akademik kullanım veya yayın için GBIF indirmesi ve DOI atfı oluşturulmalıdır.

## GBIF kaydı yerine resmî il anlatımı

| İl | Kaynak ve kapsam |
|---|---|
| Kırıkkale | [Kırıkkale Valiliği, flora ve fauna](https://www.kirikkale.gov.tr/jeolojik-yapi-iklim); ildeki genel bitki adları, tür teşhisi yok. |
| Bartın | [Bartın İl Kültür ve Turizm Müdürlüğü, bitki örtüsü](https://bartin.ktb.gov.tr/TR-68967/bitki-ortusu.html); orman ağaç adları. |
| Iğdır | [2024 il çevre raporu, flora bölümü](https://webdosya.csb.gov.tr/db/ced/icerikler/igdir_-cdr2024-20250915143124.pdf#page=60); genel bitki adları. |
| Düzce | [Düzce İl Kültür ve Turizm Müdürlüğü, bitki örtüsü](https://duzce.ktb.gov.tr/TR-211369/iklimi-ve-bitki-ortusu.html); il orman ağaç adları. |

İlk dört ildeki kaynak ve kapsam açıklamaları katalog dosyasında ayrıdır; Konya girdisi bölge müdürlüğünün üç ili kapsayan kaynağıdır, il envanteri değildir. Özellikle ad düzeyindeki resmî listelerde bilimsel tür kimliği boş tutuldu.

## CP16: referans görselleri

Gözlem kayıtları değiştirilmez. Görseller ayrı bir manifestte tutulur; görselin lisansı kayıt lisansından ayrıdır. Görseller ve kredi bilgileri yalnızca başarılı indirme sonrasında `frontend/flora_photos.json` dosyasına yazılır. Ayrıntılar ve oluşturma komutu için [CP16 raporu](CP16_REPORT.md).
