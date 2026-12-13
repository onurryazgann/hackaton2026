param([switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    Write-Error 'Python ortami yok. Once setup.ps1 -Cuda calistirin.'
    exit 1
}
& $python -c "import importlib.util, sys; required=('uvicorn','fastapi','rasterio','torch','transformers','shapely','pyproj'); missing=[name for name in required if importlib.util.find_spec(name) is None]; print('Eksik Python paketleri: ' + ', '.join(missing) if missing else 'Python paketleri hazir'); sys.exit(bool(missing))"
if ($LASTEXITCODE -ne 0) {
    Write-Error 'Kurulum tamamlanmamis. Internet erisimi olan bir ortamda setup.ps1 -Cuda (GPU) veya setup.ps1 (CPU) calistirin; ag engelliyse setup.ps1 -WheelDir ile uyumlu wheel paketleri kullanin.'
    exit 1
}

$expectedKey = [string][Environment]::GetEnvironmentVariable('GOOGLE_MAPS_API_KEY')
if (-not $expectedKey) {
    $localKeyFile = Join-Path $root '.env.local'
    if (Test-Path -LiteralPath $localKeyFile) {
        $expectedKey = (Get-Content -LiteralPath $localKeyFile -Raw).Trim()
        $env:GOOGLE_MAPS_API_KEY = $expectedKey
    }
}
# A previous local demo may have been started with a session-only Maps key.
# Recover its browser key in memory when launching a new backend on another port.
# Never write it to a file or print it to the console.
if (-not $expectedKey) {
    foreach ($existingPort in 8765..8770) {
        $existing = "http://127.0.0.1:$existingPort/"
        try {
            $spec = Invoke-RestMethod -Uri ($existing + 'openapi.json') -TimeoutSec 1
            if ($spec.info.title -ne 'GölgeKoridor pilot API') { continue }
            $existingPilot = Invoke-RestMethod -Uri ($existing + 'api/pilot') -TimeoutSec 1
            if ($existingPilot.source_id -ne '635a64355f1fd800066121f3') { continue }
            $config = Invoke-RestMethod -Uri ($existing + 'api/google-map-config') -TimeoutSec 1
            if ($config.enabled -and $config.api_key) {
                $expectedKey = [string]$config.api_key
                $env:GOOGLE_MAPS_API_KEY = $expectedKey
                break
            }
        } catch { }
    }
}
$backendHash = (Get-FileHash -LiteralPath (Join-Path $root 'golgekoridor\api\main.py') -Algorithm SHA256).Hash
$expectedRoot = [IO.Path]::GetFullPath($root).TrimEnd('\')
function Test-CurrentServer([string]$candidate) {
    try {
        $identity = Invoke-RestMethod -Uri ($candidate + 'api/runtime') -TimeoutSec 1
        if (-not [string]::Equals($identity.root.TrimEnd('\'), $expectedRoot, [StringComparison]::OrdinalIgnoreCase)) { return $false }
        if ($identity.runtime_generation -ne 'startup-hash-v2' -or $identity.backend_sha256 -ne $backendHash -or $identity.regional_analyses -ne $true) { return $false }
        $spec = Invoke-RestMethod -Uri ($candidate + 'openapi.json') -TimeoutSec 1
        if (-not $spec.paths.PSObject.Properties['/api/regional-analyses']) { return $false }
        $config = Invoke-RestMethod -Uri ($candidate + 'api/google-map-config') -TimeoutSec 1
        return $config.api_key -eq $expectedKey
    } catch { return $false }
}
$url = $null
foreach ($port in 8765..8770) {
    $candidate = "http://127.0.0.1:$port/"
    $occupied = $false
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        try {
            $occupied = $tcp.ConnectAsync('127.0.0.1', $port).Wait(250) -and $tcp.Connected
        } finally { $tcp.Dispose() }
    } catch { $occupied = $false }

    if ($occupied) {
        if (Test-CurrentServer $candidate) { $url = $candidate; break }
        Write-Host "Port $port dolu; bu klasordeki guncel backend dogrulanamadi, sonraki porta geciliyor."
        continue
    }

    $out = Join-Path $root 'outputs'
    New-Item -ItemType Directory -Path $out -Force | Out-Null
    $proc = Start-Process -FilePath $python -ArgumentList '-m','uvicorn','golgekoridor.api.main:app','--host','127.0.0.1','--port',"$port" -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput (Join-Path $out "server_$port.stdout.log") -RedirectStandardError (Join-Path $out "server_$port.stderr.log") -PassThru
    $proc.Id | Set-Content -LiteralPath (Join-Path $out "server_$port.pid")
    for ($i=0; $i -lt 20; $i++) {
        Start-Sleep -Milliseconds 500
        if ($proc.HasExited) { break }
        try {
            if (Test-CurrentServer $candidate) { $url = $candidate; break }
        } catch { }
    }
    if (-not $url) {
        if ($proc.HasExited) {
            Write-Host "Port $port icin sunucu baslamadi; sonraki port deneniyor. outputs/server_$port.stderr.log"
            continue
        }
        Stop-Process -Id $proc.Id -ErrorAction SilentlyContinue
        Write-Error "Sunucu dogrulanamadi. outputs/server_$port.stderr.log dosyasini kontrol edin."
        exit 1
    }
    break
}

if (-not $url) { Write-Error '8765-8770 araliginda bos demo portu yok.'; exit 1 }
if (-not $NoBrowser) { Start-Process -FilePath $url }
Write-Host "GolgeKoridor hazir: $url"
