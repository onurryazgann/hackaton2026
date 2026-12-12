# Checkpoint durumu — 12 Aralık 2026

| CP | Durum | Kanıt / engel |
|---|---|---|
| CP0 ortam ve model | BLOCKED | CP0 betikleri ve kimlik doğrulaması hazır. Ağ erişimi ve başlangıç ZIP aktarımı engelli; gerçek ağırlık, bağımlılıklar ve inference henüz test edilmedi. |
| CP1–CP5 | NOT_STARTED | Kullanıcının isteği uyarınca CP0 sonrasında durulacak. |

## Gözlenen ortam

- Workspace başlangıçta boştu ve Git deposu değildi. Başlangıç ZIP Library'de bulundu fakat transfer `download failed: DNS` döndü; ZIP'in içeriği incelenemedi ve önceki test raporu devralınmadı.
- Python 3.12.10; `py -0p` kurulu Python bulamadı, `python` çalışıyor. NVIDIA RTX 4060 Laptop GPU, sürücü 616.92, 8188 MiB.
- `torch`, `transformers`, `huggingface_hub`, `safetensors`, `pytest` mevcut değil. `powershell -ExecutionPolicy Bypass -File .\setup.ps1` venv oluşturdu fakat PyTorch CPU indeksinde `getaddrinfo failed` nedeniyle `No matching distribution found for torch` ile durdu. Hata sonrasında betikteki gereksiz pip yükseltmesi kaldırılıp ağ denemeleri sınırlandı.
- HF pinned commit ve LFS SHA256 resmi model reposunda doğrulandı; dosya yerel olarak doğrulanamadı.

## Çalıştırılan kontroller

- `python -m unittest discover -s tests -v`: 3/3 başarılı.
- `python -m compileall -q golgekoridor scripts tests`: başarılı.
- `python scripts/check_model.py`: beklenen açık hata; üç model dosyası eksik. Gerçek inference geçmedi.
- `python scripts/prepare_model.py`: `No module named 'huggingface_hub'` ile açıklayıcı şekilde durdu.
- Düzeltilmiş `setup.ps1` yeniden çalıştırıldı; PyTorch CPU indeksine DNS erişimi olmadığı için yine durdu. Bu bir sürüm uyumsuzluğu kanıtı değil, ağ engelidir.

## CP0 bitirme koşulları

1. Başlangıç ZIP'i edinildiğinde içeriğini bu klasörle karşılaştır ve kullanıcı çalışmasını koru.
2. Ağ erişiminde `setup.ps1`, `prepare_model.py`, `check_model.py` ve pytest çalıştır; gerçek ağırlık SHA256/labels/logits/mask sonucunu kaydet.
3. CUDA varsa gerçek GPU smoke testi ve CPU fallback testi yap. Bu işlemler tamamlanmadan CP0 `PASSED` olamaz.
