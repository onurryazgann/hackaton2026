# CP16 — Flora görsel kartları

## Kapsam
- 81 il, 254 kayıt; 218 bilimsel adı olan kayıt, 171 farklı bilimsel ad, 36 tür düzeyi belirtilmemiş kayıt (mevcut katalog anlık görüntüsü).
- Yatay kartlar, gerçek yerel WebP varlıkları için görsel alanı, Lucide fallback, ayrıntı penceresi, bağımsız fotoğraf kredisi/lisansı ve özgün gözlem bağlantısı.
- HTML sayısal karakter referansları metin olarak güvenle çözülür; tekrar eden adlar kaldırılır. Bilimsel kapsam Info penceresinde ve detayda korunur.
- Fotoğraf kolektörü önce tekil GBIF gözlem medyasını, sonra tam eşleşen GBIF takson gözlemlerini, sonra tam P225 eşleşmeli Wikidata P18 / Commons görsellerini dener. Görsel lisansı ayrı kontrol edilir; yalnızca desteklenen CC BY, CC BY-SA ve CC0, kaynak ve kredi bilgisi bulunan görseller kabul edilir. Referans görseli kaydın şehrinde çekilmiş fotoğraf veya yerli yayılış kanıtı değildir. Commons P18 raster görseli her durumda fotoğraf olmayabilir. Otomatik takson eşleşmesi bağımsız botanik teşhis yerine geçmez.
- Tür düzeyi belirtilmeyen girdilerde fotoğraf uydurulmaz. Eksik veya hatalı görselde bitki ikonu kullanılır.

## Yerel fotoğraf üretimi

```powershell
python scripts/build_flora_photos.py
```

Pillow ve httpx mevcut requirements içinde. İsterseniz önce `--limit 3 --workers 1` ile pilot deneyin. Script başarılı medyayı 640 px WebP olarak `frontend/flora_photos/` dizinine, krediyi `frontend/flora_photos.json` dosyasına yazar. Tekrar çalıştırınca mevcut başarılı yerel dosyaları tekrar indirmez. Ağ hatalarında eksikler fallback olarak kalır. Sonuçların lisans ve görsel kimliği insan tarafından ayrıca gözden geçirilmelidir.

## Doğrulama ve mevcut kısıt
Bu oturumda dış API'lere erişim DNS engeli nedeniyle başarısız oldu; gerçek görseller indirilmedi, başlangıç manifesti boştur. Kaynak toplama betiği ve görsel arayüzü teslim edilmiştir fakat fotoğraf paketi tamamlanmamıştır. Tarayıcı ve gerçek API uçtan uca testi bekleniyor. Python betiği için gerçek servis doğrulaması gereklidir. Frontend regresyon testi: `node --test tests/flora_ui.test.cjs`.
