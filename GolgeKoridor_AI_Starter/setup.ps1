param([switch]$Cuda, [string]$WheelDir)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Check([string]$step) { if ($LASTEXITCODE -ne 0) { throw "$step failed (exit $LASTEXITCODE). Check your network/proxy or use -WheelDir with compatible Python 3.12 wheels." } }
if (-not (Test-Path '.venv\Scripts\python.exe')) {
    python -c "import sys; assert sys.version_info[:2] == (3,12), 'Python 3.12 required'"; Check 'Python version'
    python -m venv .venv; Check 'Create venv'
}
$p = '.\.venv\Scripts\python.exe'
if ($WheelDir) {
    $wheels = (Resolve-Path -LiteralPath $WheelDir -ErrorAction Stop).Path
    & $p -m pip install --no-index --find-links $wheels torch torchvision; Check 'Offline PyTorch wheels'
    & $p -m pip install --no-index --find-links $wheels -r requirements.txt; Check 'Offline project wheels'
} else {
    if ($Cuda) { & $p -m pip install --timeout 15 --retries 2 torch torchvision --index-url https://download.pytorch.org/whl/cu128; Check 'CUDA PyTorch index' }
    else { & $p -m pip install --timeout 15 --retries 2 torch torchvision --index-url https://download.pytorch.org/whl/cpu; Check 'CPU PyTorch index' }
    & $p -m pip install -r requirements.txt; Check 'Project requirements'
}
& $p -c "import torch; print('torch',torch.__version__,'CUDA',torch.cuda.is_available())"; Check 'Torch import'
if (Test-Path 'models\satlens\model.safetensors') {
    & $p -c "from golgekoridor.analysis.data.segformer import DEFAULT_MODEL, verify_files; verify_files(DEFAULT_MODEL); print('Bundled model verified')"; Check 'Model hash'
} else {
    & $p scripts/prepare_model.py; Check 'Model download'
}
& $p -m pytest -q; Check 'Tests'
& $p scripts/check_model.py; Check 'Model smoke'
