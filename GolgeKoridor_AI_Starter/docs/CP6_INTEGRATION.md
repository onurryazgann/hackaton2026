# CP6 – Entegrasyon kontrolü

- İl seçimi `frontend/app.js` içindeki `chooseCity` ile `TR-01`–`TR-81` kodları üzerinden yönetiliyor. İl sınırları `/api/provinces` GeoJSON dosyasından geliyor.
- Pilot `/api/analyses` çıktısında `classes.Tree`, `Road`, `Building`, `Developed space` ve `coverage_percent` bulunuyor. Bölgesel `/api/regional-analyses` çıktısında `classes.Tree`, `BuiltUp`, `land_cover` ve aynı kapsam alanı var. İki çözünürlük ve sınıf tanımı farklıdır.
- `data/species.json` üç koşullu Karabük planlama adayı içeriyor; bunlar ilde tür düzeyinde doğrulanmış varlık kayıtları değildir. `golgekoridor/planning/scenario.py` bu veriyi mevcut koşullu senaryo için kullanıyor. Bu dosya tür kataloğuna doğrudan dönüştürülmemeli.
- Yeni flora kataloğu ayrı, yerel JSON ve arayüz paneli olarak; öncelik algoritması ise analiz çıktısını değiştirmeden ayrı modül ve sonuç paneli olarak eklenmeli. Mevcut model, yol ve su senaryoları korunmalı.
- Başlangıç regresyonu: 21 Python testi, 1 Google harita JS entegrasyon testi geçti. Önceki canlı uydu bölgesel analizi `docs/PROGRESS.md` içinde kayıtlı.

Durum: Verified (entegrasyon planı). Kaynak kapsamı ve sonraki adımlar aşağıdaki ilerleme kaydında.
