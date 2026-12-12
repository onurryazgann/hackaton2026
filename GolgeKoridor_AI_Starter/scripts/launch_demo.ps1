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

$expectedKey = [Environment]::GetEnvironmentVariable('GOOGLE_MAPS_API_KEY')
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
        try {
            $response = Invoke-RestMethod -Uri ($candidate + 'api/google-map-config') -TimeoutSec 2
            if ($expectedKey -and $response.api_key -ne $expectedKey) { continue }
            if ($null -ne $response.enabled) { $url = $candidate; break }
        } catch { }
        continue
    }

    $out = Join-Path $root 'outputs'
    New-Item -ItemType Directory -Path $out -Force | Out-Null
    $proc = Start-Process -FilePath $python -ArgumentList '-m','uvicorn','golgekoridor.api.main:app','--host','127.0.0.1','--port',"$port" -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput (Join-Path $out "server_$port.stdout.log") -RedirectStandardError (Join-Path $out "server_$port.stderr.log") -PassThru
    $proc.Id | Set-Content -LiteralPath (Join-Path $out "server_$port.pid")
    for ($i=0; $i -lt 40; $i++) {
        Start-Sleep -Milliseconds 500
        try {
            $response = Invoke-RestMethod -Uri ($candidate + 'api/google-map-config') -TimeoutSec 2
            if ($null -ne $response.enabled) { $url = $candidate; break }
        } catch {
            if ($proc.HasExited) { break }
        }
    }
    if (-not $url) {
        Write-Error "Sunucu acilmadi. outputs/server_$port.stderr.log dosyasini kontrol edin."
        exit 1
    }
    break
}

if (-not $url) { Write-Error '8765-8770 araliginda bos demo portu yok.'; exit 1 }
if (-not $NoBrowser) { Start-Process -FilePath $url }
Write-Host "GolgeKoridor hazir: $url"
