# Yükleme hazırlığı — 13 Aralık 2026 13.00 (Türkiye saati)

Sadece takım kaptanı yükleme yapabilir. GitHub public repo adresi, giriş kodu ve takım bilgileri bu özel pakette yok; hiçbir dış yükleme yapılmadı. Kaptan son kontrolü süre dolmadan tamamlamalıdır.

| Gereken | Hazır durum | Sınır / kontrol |
|---|---|---|
| Proje adı | `GölgeKoridor` | 12 karakter, en çok 80 |
| “Ne yaptınız?” açıklaması | Aşağıdaki metin | En çok 600 karakter; karakter sayısı `submission_text.txt` içinde |
| GitHub | Public depo **henüz yok** | Kod + README; özel model/raster, venv ve çıktıları açık depoya yüklemeyin. URL profil değil repo olmalı. |
| Video | `presentation/GolgeKoridor_55s.mp4` | 55 sn, MP4, 250 MB sınırının altında; sessiz altyazılı montaj. Önizlemeyi kaptan izlemeli. |
| Sunum | `presentation/GolgeKoridor_Pitch_CP5.pptx` | 10 slayt, 50 MB sınırının altında; gerçek pilot, belirsizlik, kaynaklar. |
| Fotoğraflar | Gerçek demo ekranı `presentation/real_demo_full.png` | En çok 5. Takım fotoğrafı eklenmedi; insanların görüntüsü için izin gerekir. |

Temiz Windows Python 3.12 CPU venv denemesinde PyTorch CPU indeksine proxy bağlantısı kesildi; varsayılan PyPI denemesi de `files.pythonhosted.org` üzerinden bağlantı sıfırlanmasıyla bitti. Mevcut kurulu CUDA venv'de `setup.ps1 -Cuda`, 16 test, hash ve smoke geçmiştir; yeni makinede ilk kurulumu **henüz doğrulanmadı**. Gerekli ağ erişimi veya uyumlu offline wheel klasörü sağlanmalıdır. `setup.ps1 -WheelDir` bunu destekler.

Kaptan [takım yükleme sayfasına](https://yzkarabuk.com/etkinlikler/genclik-2053-hackathon/takimlar) kendi başvuru bilgileriyle girip kaydedilmiş açıklama, repo, fotoğraf, video önizlemesi ve sunum dosya adını görmeli. Video yüklemesinin %100 ve önizlemeye ulaşmasını beklemeli. Bu paketin oluşturulması siteye yükleme değildir.
