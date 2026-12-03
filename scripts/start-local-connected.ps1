param(
    [string]$Python = 'python',
    [int]$Port = 8000
)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot
try {
    $rootEnv = Join-Path $repoRoot '.env'
    if (-not (Test-Path -LiteralPath $rootEnv -PathType Leaf)) { throw 'Root .env is required for connected mode.' }
    $databaseLine = Get-Content -LiteralPath $rootEnv | Where-Object { $_ -match '^\s*DATABASE_URL\s*=\s*[^\s#]+' } | Select-Object -First 1
    if (-not $databaseLine) { throw 'Connected mode requires DATABASE_URL; refusing to use an isolated or fabricated database.' }
    $env:VITE_APP_MODE = 'connected'
    $env:CORS_ORIGINS = 'http://localhost:3000,http://localhost:5173'
    $env:PYTHONPATH = $repoRoot + [IO.Path]::PathSeparator + $env:PYTHONPATH
    Write-Host 'PredictIQ LOCAL CONNECTED mode: using the configured Supabase PostgreSQL database.'
    Write-Host "Health endpoint: http://127.0.0.1:$Port/api/health"
    & $Python -m uvicorn backend.app.main:app --host 127.0.0.1 --port $Port
    if ($LASTEXITCODE -ne 0) { throw "Backend exited with code $LASTEXITCODE" }
} finally { Pop-Location }
