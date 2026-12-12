# Google yol ve uydu haritası

Google Maps JavaScript API yalnızca uydu/yol altlığını göstermek ve koordinatlı alan seçmek için kullanılır; pikselleri indirilmez veya modele gönderilmez. Konarı pilotunda izinli 0,3 m OAM ortofotosu üzerinde gerçek SegFormer çıkarımı, diğer bölgelerde ESA WorldCover 2021 açık sınıflamasından 10 m bölgesel özet çalışır. İki çıktı birbirinden açıkça ayrılır.

## Anahtarı edin ve çalıştır

1. [Google Maps Demo Key sayfasından](https://developers.google.com/maps/documentation/javascript/demo-key) kişisel Google hesabınla deneme anahtarı al. Uygun hesaplar için fatura bilgisi gerekmez; desteklenen API başına günlük 100 istek sınırı vardır ve üretim amaçlı değildir. Verilmezse standart Google Cloud anahtarı, etkin Maps JavaScript API ve faturalandırma gerekir.
2. Anahtarı GitHub'a veya bu dosyaya yazma. PowerShell'de bu klasörde şu komutları çalıştır:

   ```powershell
   $env:GOOGLE_MAPS_API_KEY = Read-Host 'Google Maps API anahtari'
   .\run.bat
   ```

3. `run.bat` tarayıcıda yeni sayfayı açar ve kullandığı URL'yi terminale yazar. Önce **Karabük merkez**, sonra **Google uydu** düğmesine tıkla. **Google yol** ile yol haritasına geç. Anahtar bulunmazsa sayfa bir açıklama gösterir ve açık harita çalışmaya devam eder. Eski sunucu 8765 portunu kullanıyorsa başlatıcı 8766–8770 arasındaki ilk uygun portu seçer; eski sekmeyi değil yeni açılan sayfayı kullan.

Standart Cloud anahtarı kullanıyorsan Maps JavaScript API ile sınırlandır ve web sitesi yönlendirenleri arasına `http://127.0.0.1:8765/*` ve kullanacağın alan adını ekle. Tarayıcı anahtarları ağ isteklerinde görünür; sunucu ortam değişkeni anahtarı kaynak depodan uzak tutar, fakat HTTP yönlendiren ve API kısıtları yine gereklidir. Demo anahtarının izin verilen kullanımını ve erişilebilirliğini Google sayfasında doğrula.

Google uydu görüntüsünden arazi sınıfı türetilmez. Google Maps içerik koşulları görüntü analizi ve makine yorumlamasına izin vermez. Karabük merkezinde ve diğer illerde 10 m bölgesel sonuç kaldırım, yol gölgesi veya dikim yeri olarak yorumlanamaz; aynı ayrıntıda sonuç için ayrıca izinli yüksek çözünürlüklü ortofoto gerekir.

## Alan seçimi

Google uydu ve yol görünümünde **Alan seç** ile dikdörtgen çizin veya **Görünümü seç** kullanın. Konarı pilot sınırlarının içinde yerel SegFormer, diğer kara alanlarında ağdan ESA WorldCover 2021 verisi kullanılır. Büyük alanlar 10 m analiz sınırını aşarsa daha yakına zoom yapıp küçük alan seçin. ESA sınıflaması 2021 tarihlidir ve 10 m pikselleri yol/tekil ağaç düzeyinde güvenilir değildir. Harita altlığı olarak görünen Google görüntüsünün tarihi farklı olabilir.
