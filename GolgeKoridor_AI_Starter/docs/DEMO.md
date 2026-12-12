# Jüri demosu — 12 Aralık 2026

## Açılış (yaklaşık 60 saniye)

1. `run.bat` ile yerel uygulamayı başlatın. GPU varsa sağlık rozeti gösterir; CPU yolu da desteklenir. İlk model yüklemesi bir süre alabilir.
2. İnternet zayıfsa **Çevrimdışı pilot**; ardından **Pilot görüntüsüne git**. Konarı Köyü'nün 2021 ortofotosunu seçtiğinizi açıkça söyleyin.
3. **Alan seç** ile ortofotonun içinden yaklaşık 100–200 m'lik küçük dikdörtgen çizin. **AI ile analiz et**. Ön eğitimli gerçek SegFormer sınıf maskesini ve model revizyonunu gösterin.
4. OSM yol kesimine tıklayın: yol ekseni, 10 m tampon, Tree oranı ve kalibre edilmemiş öncelik. Ağaç oranı gerçek gölge değildir.
5. Yağışı 20'den 40 mm'ye çıkarın: litre değeri iki katına çıkar. Bu su toplandığı anlamına gelmez.
6. **Dengeli sürdürülebilirlik** stratejisini seçip aynı müdahale sayısında iki planı karşılaştırın. Üç türün kaynak bağlantısı ve saha kontrolü notunu gösterin.

## Hata halinde

- Model eksik: `setup.ps1 -Cuda` veya CPU kurulumu, `scripts/prepare_model.py` ve sağlık uç noktasını kontrol edin. Kırık ağırlıkla sahte sonuç göstermeyin.
- Kapsam dışı alan: Karabük pilotuna dönüp küçük dikdörtgen seçin. Diğer illerde yüksek çözünürlüklü analiz verisi doğrulanmadı.
- Harita döşemeleri yüklenmiyor: **Çevrimdışı pilot**; il vektörü, pilot rasteri, model ve OSM snapshot yereldir. Temiz kurulumun ilk bağımlılık indirimi internet ister.
- OSM yolu veya açık sınıf piksel yok: panelin boş/veri yok mesajını gösterin; başka pilot AOI seçin.

## Doğrulanmış canlı örnek

Yerel çevrimdışı modda 719×660 piksel AOI, GPU analiz 6,6 sn, 6 OSM kesimi, 14 görsel aday. 20 mm/0,8/3 için iki planın varsayımsal yol koridoru taç alanı 201,7 ve 201,6 m²; teorik yönlendirilebilir akış 9712,2 ve 18.130,8 L. Bu bir **tek AOI ve varsayım örneğidir**; sıcaklık veya tutulmuş su ölçümü değildir. Gerçek ekran `presentation/real_demo_full.png` içindedir.
