# CP5 teslim kontrolü — 12 Aralık 2026

**Durum: teslim adayı hazır; temiz kurulum ağ engeli nedeniyle BLOCKED.** Bu belgedeki durum siteye yükleme değildir.

## Geçen kontroller

- Windows RTX 4060 mevcut venv'de `setup.ps1 -Cuda` tekrar çalıştı: model SHA256/config kontrolü, 16 pytest, 512×512 gerçek ağırlıklı CUDA smoke başarılı. Synthetic smoke `Water` sınıfı 262.144 piksel verdi; doğruluk ölçümü değil.
- Uvicorn soğuk başlatma `scripts/launch_demo.ps1 -NoBrowser` ile 127.0.0.1:8765 sağlık uç noktasına ulaştı.
- Tarayıcıda **Çevrimdışı pilot** açılınca uzak OSM/OAM döşemeleri kaldırıldı; yerel il vektörü, ortofoto, 719×660 GPU maskesi, 6 OSM yol kesimi ve 14 adaydan 3'er noktalı iki plan göründü. Tek AOI'de işlem 6,6 sn. Bu performans donanım/AOI'ye özgü.
- `GolgeKoridor_Pitch_CP5.pptx`: 10 slayt, 2,38 MB, ZIP yapısı ve `python-pptx` ile tekrar açma kontrolü geçti. PowerPoint COM ile PDF açma/dışa aktarma bu ortamda 80070005 erişim hatası verdi; PowerPoint içinde görsel gözden geçirme yapılmadı.
- `GolgeKoridor_55s.mp4`: H.264 1280×720, 12 fps, **55,00 sn**, yaklaşık 0,53 MB; gerçek görüntü/arayüzden üretilmiş sessiz altyazılı montaj. Kesintisiz canlı kayıt veya gerçek etki ölçümü olarak sunulmuyor.
- `submission_text.txt` açıklaması **466 karakter**. Bütün dosyalar hackathon boyut ve süre sınırlarından küçük.

## Blokaj: ilk kurulum

Özel CP5 arşivi boş bir Windows Temp klasörüne çıkarıldı; `setup.ps1` taze Python 3.12 venv oluşturdu. PyTorch CPU indeksine HTTPS proxy zaman aşımı nedeniyle `torch` indirilemedi. Ardından varsayılan PyPI denemesinde `files.pythonhosted.org` bağlantısı sıfırlandı. Bu, yerel dosya veya yönetici yetkisi hatası değil; ilk paket indiriminin ağ/proxy erişimi engeli. `setup.ps1 -WheelDir "C:\path\wheels"` güvenilir kaynaktan edinilmiş Windows/Python 3.12 uyumlu tüm wheel dosyalarıyla çevrimdışı kurulum yolu sağlar. Bu yol henüz gerçek wheel setiyle test edilmedi. Kurulu venv'de uygulama çalışmaktadır.

## Teslim öncesi insan kontrolü

Kaptan gerçek takım adları/üyeleri ve GitHub repo URL'sini eklemeli. Public GitHub'da model/raster hakları ve `.gitignore` gözden geçirilmeli. PPTX ve MP4 dosyasını cihazında açıp görsel/oynatma kontrolünü yapmalı. [Yükleme sayfasında](https://yzkarabuk.com/etkinlikler/genclik-2053-hackathon/takimlar) son tarih 13 Aralık Pazar 13.00 Türkiye saati; açıklama, repo, video önizlemesi, sunum ve fotoğrafın göründüğünü kaptan kontrol etmeli. Herhangi bir dış yükleme yapılmadı.
