# CP17 — Yaya yolları için gölge ağacı adayı

Her il koduna bir örnek aday bağlanır. Dört tür profili vardır: Celtis australis, Acer campestre, Tilia tomentosa, Acer platanoides. İl merkezi için kaba iklim gruplaması proje varsayımıdır; meteorolojik veri veya il bazında yerli tür envanteri ile doğrulanmış bir optimizasyon değildir. Her kartta gölge gerekçesi, koşullar, RHS tür özellikleri, Kew yayılış kaynağı ve ek kaynak bulunur. Kaynaklar türün özelliklerini destekler, il atamasını onaylamaz. Tek aday, tek türle toplu dikim anlamına gelmez. Yerel köken, hastalık ve istilacılık, su, kök alanı, erişilebilirlik, altyapı ve belediye uzmanı kontrolü zorunludur. Gerçek gölge miktarı hesaplanmaz.

## Fotoğraflar
Mevcut CP16 WebP ve lisans manifesti yeniden kullanılır. GitHub'daki mevcut fotoğraf manifesti değiştirilmez. Yeni dört türün fotoğraflarını mevcut dosyaları koruyarak toplamak için:
```cmd
python scripts/build_flora_photos.py --shade-only
```
Görseller referans olarak etiketlenir; eksikler fallback ikonuna döner. Fotoğraflar bu oturumda indirilmedi. Yerel kullanıcı indirmesi ve lisans/görsel kimliği kontrolü gerekir.

## Doğrulama
81 benzersiz il kodu ve dört profil eşlemesi oluşturulurken kontrol edildi. JavaScript sözdizimi kontrolü yapıldı. Flora regresyon testine 81 aday ve sıfırlama kontrolleri eklendi. Gerçek tarayıcı ve Python indirme betiği çalıştırılmadı. Backend, mevcut flora kayıtları, yol öncelik skoru, AI ve planlama hesapları değiştirilmedi.
