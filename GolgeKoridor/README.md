# GölgeKoridor — CP0 model hazırlığı

Bu klasörde şu anda yalnızca model hazırlama ve doğrulama kodu var. Web uygulaması ve gerçek görüntü analizi henüz tamamlanmadı.

Python 3.12 ve ağ erişimi olan Windows ortamında:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
# NVIDIA sürücüsü ve uygun donanım varsa -Cuda seçeneği
.\.venv\Scripts\python.exe scripts\prepare_model.py
.\.venv\Scripts\python.exe scripts\check_model.py
.\.venv\Scripts\python.exe -m pytest -q
```

Yasal olarak edinilmiş model dosyaları zaten varsa `--model-dir` ile `config.json`, `preprocessor_config.json`, `model.safetensors` içeren klasörü göster. SHA-256 ve sınıf eşlemesi doğrulanmadan inference çalışmaz. Synthetic smoke testi doğruluk testi değildir. Kaynak: https://huggingface.co/boehnen/satlens-segformer/tree/19cdd879e535d76e7fcbbd1e8b54dac9c1da90d6

Gerçek durum ve engeller: [docs/PROGRESS.md](docs/PROGRESS.md).
