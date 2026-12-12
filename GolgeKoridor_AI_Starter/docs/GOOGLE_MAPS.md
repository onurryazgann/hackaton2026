# Google yol ve uydu haritası

Bu mod, Google Maps JavaScript API ile Karabük merkezini haritada **göstermek** içindir. Google görüntüsünün pikseli indirilmez, önbelleğe alınmaz, SegFormer'a gönderilmez. Analiz sadece yerel izinli Konarı Köyü GeoTIFF dosyasını kullanır. Google görünümündeyken alan çizimi gizlenir; analiz için **Açık haritaya dön** ve **Pilot görüntüsüne git**.

## Anahtarı edin ve çalıştır

1. [Google Maps Demo Key sayfasından](https://developers.google.com/maps/documentation/javascript/demo-key) kişisel Google hesabınla deneme anahtarı al. Uygun hesaplar için fatura bilgisi gerektirmez, günlük sınırlıdır ve üretim amaçlı değildir. Verilmezse standart Google Cloud anahtarı, etkin Maps JavaScript API ve faturalandırma gerekir.
2. Anahtarı GitHub'a veya bu dosyaya yazma. PowerShell'de bu klasörde şu komutları çalıştır:

   ```powershell
   $env:GOOGLE_MAPS_API_KEY = Read-Host 'Google Maps API anahtari'
   .\run.bat
   ```

3. `run.bat` tarayıcıda yeni sayfayı açar ve kullandığı URL'yi terminale yazar. Önce **Karabük merkez**, sonra **Google uydu** düğmesine tıkla. **Google yol** ile yol haritasına geç. Anahtar bulunmazsa sayfa bir açıklama gösterir ve açık harita çalışmaya devam eder. Eski sunucu 8765 portunu kullanıyorsa başlatıcı 8766–8770 arasındaki ilk uygun portu seçer; eski sekmeyi değil yeni açılan sayfayı kullan.

Standart Cloud anahtarı kullanıyorsan Maps JavaScript API ile sınırlandır ve web sitesi yönlendirenleri arasına `http://127.0.0.1:8765/*` ve kullanacağın alan adını ekle. Tarayıcı anahtarları ağ isteklerinde görünür; sunucu ortam değişkeni anahtarı kaynak depodan uzak tutar, fakat HTTP yönlendiren ve API kısıtları yine gereklidir. Demo anahtarının izin verilen kullanımını ve erişilebilirliğini Google sayfasında doğrula.

Google modunda harita görüntüsüyle yerel AI maskesini birleştirmiyoruz. Google'ın harita görsellerinin makine yorumlaması ve çevrimdışı döşeme çıkarımı ayrı kullanım kısıtlarına tabidir. Karabük merkez için gerçek AI analizi yapmak istersen ayrı izinli yüksek çözünürlüklü uydu/ortofoto verisi ve kaynak kaydı gerekir.

## Alan seçimi

Google uydu ve yol görünümünde **Alan seç** düğmesine basıp haritada sürükleyerek dikdörtgen çizebilirsiniz. **Görünümü seç** o anda görünen harita sınırlarını seçer. Seçim koordinatları haritanın altında görünür ve açık haritaya geçince de korunur. Karabük merkez ve diğer pilot dışı alanlarda AI düğmesi devre dışı kalır. Konarı pilotu içinde seçim yaparsanız analiz yerel izinli GeoTIFF ile yapılır; Google görüntü pikselleri modele gönderilmez.
