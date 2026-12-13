# CP15 — Bilgi pencereleri, öncelik kartı ve analiz durumunun sıfırlanması

## Durum

Uygulama düzeltmesi hazır; gerçek tarayıcıda son regresyon kontrolü bekleniyor. Önceki CP15 kontrol listesinde Lucide bilgi ikonları, öncelik kartı, sonuç sadeleştirmesi ve bilimsel sınırların korunması tamamlanmıştı. Eski analiz açıklamasının temizlenmesi ve final doğrulama açık kalmıştı.

## Düzeltme

- Ortak `resetResult()` akışı önceki teknik açıklamayı, kaynak metnini, sayısal değerleri, bölgesel özeti, ağaçlandırma kartını ve yol ayrıntısını temizler. İstek iptali, katman temizliği ve yeni AOI akışı korunur.
- `resetAnalysisInfo()` eski analiz modu metnini, öncelik gerekçesini, dinamik kartları ve açık bilgi pencerelerini sıfırlar. Kalıcı yöntem açıklamaları ve bilimsel kaynak bağlantıları değiştirilmez.
- Google görünümünde eski sonuç kaldırıldığında Google'ın yalnızca altlık olduğunu açıklayan tarafsız seçim mesajına dönülür. Mevcut katman temizliği korunur.
- Backend, model, skor formülü, poligon geometrisi ve veri kaynakları değiştirilmedi.

## Doğrulama

- Değiştirilen üç frontend JavaScript dosyası ve iki test dosyası JavaScript sözdizimi açısından kontrol edildi.
- Yeni `cp15_reset.test.cjs` ve genişletilen `google_map_integration.test.cjs` içindeki test senaryoları V8 üzerinde Node yardımcıları için test adaptörü ve DOM/harita taklitleri ile çalıştırıldı; iki senaryo geçti. Bu, gerçek Node CLI veya Chrome çalıştırması değildir.
- Önceki 33 Python ve 2 JavaScript testi bu oturumda tam paket olarak yeniden çalıştırılmadı. Yerel sunucuya erişim yoktu.

## Yerel final kontrolü

Proje kökünde:

```sh
node --test tests/*.test.cjs
python -m pytest -q
```

Chrome'da hem açık haritada hem Google uydu görünümünde bir pilot analizi yapın; ardından yeni bölgesel dikdörtgen veya poligon seçin. Eski SegFormer açıklaması, metrikler, gerekçe, katmanlar ve açık bilgi pencereleri kalmamalıdır. Yeni sonuçta WorldCover açıklaması görünmelidir. Ters yönde, temizleme ve Türkiye görünümüne dönüşte de deneyin. Bilimsel açıklama bağlantıları yeni sonuçta çalışmalıdır. Bu son gerçek tarayıcı kontrolü geçmeden CP15 tamamen doğrulanmış sayılmaz.
