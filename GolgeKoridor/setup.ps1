param([switch]$Cuda)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 virtual environment creation failed.' }
}
$py = '.\.venv\Scripts\python.exe'
if ($Cuda) {
    & $py -m pip install --disable-pip-version-check --timeout 8 --retries 1 torch torchvision --index-url https://download.pytorch.org/whl/cu128
} else {
    & $py -m pip install --disable-pip-version-check --timeout 8 --retries 1 torch torchvision --index-url https://download.pytorch.org/whl/cpu
}
if ($LASTEXITCODE -ne 0) { throw 'PyTorch install failed; check network and Python compatibility.' }
& $py -m pip install --disable-pip-version-check --timeout 8 --retries 1 -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Project dependency install failed.' }
& $py -c "import torch; print('torch=', torch.__version__, 'cuda_available=', torch.cuda.is_available())"
if ($LASTEXITCODE -ne 0) { throw 'PyTorch import failed.' }
Write-Host 'Setup complete. Next: .\.venv\Scripts\python.exe scripts\prepare_model.py'
