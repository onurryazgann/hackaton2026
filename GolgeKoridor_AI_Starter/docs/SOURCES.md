# Kaynaklar ve veri izi — 12 Aralık 2026

| Kaynak | Veri / kanıt | Kapsam ve lisans / sınır |
|---|---|---|
| [OpenAerialMap STAC pilot kaydı](https://api.imagery.hotosm.org/stac/search?collections=openaerialmap&bbox=32.50,41.10,32.80,41.30&limit=10) | 17 Mayıs 2021 Konarı Köyü UAV ortofotosu, EPSG:32636; iki kaynak raster `data/imagery/`; kayıt `data/karabuk_oam_stac_search.json` | CC BY 4.0, OpenAerialMap / Open Imagery Network contributor via WebODM. İl/ülke kapsamı değil. Ayrıntı `CP1_SOURCES.md`. |
| [SatLens model kartı](https://huggingface.co/boehnen/satlens-segformer) | `boehnen/satlens-segformer`, pinli revizyon ve SHA256 `docs/MODEL_PROVENANCE.md` | Ön eğitimli OpenEarthMap SegFormer; model metadata MIT, veri hakları ayrı. Upstream validation mIoU yerel Karabük sonucu değildir. |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | `data/roads/konari_osm.xml`, 12 Aralık 2026 anlık görüntüsü, `konari_metadata.json` içinde erişim ve SHA256 | © OpenStreetMap contributors, ODbL 1.0. Yol ekseni/kaldırım eksikliği var. |
| [geoBoundaries](https://www.geoboundaries.org/) | Yerel 81 il GeoJSON `data/tur_provinces.geojson` | CC BY-SA 2.0 attribution; analiz görüntüsü kapsamı değildir. |
| [Kew POWO: Carpinus betulus](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:295248-1), [Quercus cerris](https://powo.science.kew.org/taxon/295941-1), [Tilia tomentosa](https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:835608-1) | Türkiye'de doğal yayılış kayıtları; `data/species.json` | Türün pilot konumda doğal/yetişebilir olduğunu kanıtlamaz. |
| [OGM Karabük raporu](https://www.ogm.gov.tr/sertifikasyon/Zonguldak/KARAB%C3%9CK-FAUNA.pdf) | Bölgesel meşe, gürgen, ıhlamur cinsi bağlamı | Cins kaydı üç türün pilot mikro sahadaki varlığını doğrulamaz. |
| [US EPA yeşil altyapı türleri](https://www.epa.gov/green-infrastructure/types-green-infrastructure) | Yağmur bahçesi ve biyoretansiyonun yüzey akışı için tasarım bağlamı | ABD genel bilgi; pilot hacmi veya başarısı değil. |
| [Tacoma sokak ağaçları çalışması](https://www.nature.com/articles/s41598-024-51921-y) | 2022 yazında Tacoma'da ölçülen hava sıcaklığı ile saha taç örtüsü arasındaki ilişki | Farklı şehir/iklim; Karabük sıcaklığı veya müdahalenin nedensel etkisi değil. Sunumda transfer edilmiş °C tasarrufu iddiası yok. |

Hesapların kod içindeki `assumptions` alanı ve `CP4_FINDINGS.md` varsayım/ölçüm ayrımını açıklar. Saha doğrulama sonradan yapılacak iştir.
