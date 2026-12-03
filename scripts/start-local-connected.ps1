param(
    [string]$Python = 'python',
    [int]$Port = 8000,
    [string]$ModelPath = '',
    [string]$StorePath = ''
)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot
try {
    $rootEnv = Join-Path $repoRoot '.env'
    if (-not (Test-Path -LiteralPath $rootEnv -PathType Leaf)) { throw 'Root .env is required for connected mode.' }
    $databaseLine = Get-Content -LiteralPath $rootEnv | Where-Object { $_ -match '^\s*DATABASE_URL\s*=\s*[^\s#]+' } | Select-Object -Last 1
    if (-not $databaseLine) { throw 'Connected mode requires DATABASE_URL; refusing to use an isolated or fabricated database.' }
    $databaseOverrides = @('DATABASE_URL', 'DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD', 'DB_SSLMODE') |
        Where-Object { Test-Path -LiteralPath "Env:\$_" }
    if ($databaseOverrides.Count -gt 0) {
        throw "Clear process-level database variables before starting connected mode: $($databaseOverrides -join ', '). The launcher intentionally loads the repository root .env."
    }
    $env:VITE_APP_MODE = 'connected'
    $env:CORS_ORIGINS = 'http://localhost:3000,http://localhost:5173'
    $env:PYTHONPATH = $repoRoot + [IO.Path]::PathSeparator + $env:PYTHONPATH
    $localPackages = Join-Path $repoRoot '.runtime\python'
    if (Test-Path -LiteralPath $localPackages -PathType Container) {
        $env:PYTHONPATH = $localPackages + [IO.Path]::PathSeparator + $env:PYTHONPATH
    }
    $researchPackages = Join-Path (Split-Path -Parent $repoRoot) 'Dec01_Conclave_Sprint\.runtime-py312'
    if (Test-Path -LiteralPath (Join-Path $researchPackages 'sklearn\__init__.py') -PathType Leaf) {
        $env:PYTHONPATH = $researchPackages + [IO.Path]::PathSeparator + $env:PYTHONPATH
    }
    if (-not $ModelPath) {
        $ModelPath = Join-Path (Split-Path -Parent $repoRoot) 'Dec01_Conclave_Sprint\local_model.joblib'
    }
    if (-not (Test-Path -LiteralPath $ModelPath -PathType Leaf)) {
        throw "Approved MEYPPORUL model was not found: $ModelPath"
    }
    $modelHash = (Get-FileHash -LiteralPath $ModelPath -Algorithm SHA256).Hash.ToLowerInvariant()
    $expectedModelHash = '263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b'
    if ($modelHash -ne $expectedModelHash) { throw 'Approved MEYPPORUL model checksum mismatch; refusing to start.' }
    if (-not $StorePath) { $StorePath = Join-Path $repoRoot '.runtime\meypporul\investigations.jsonl' }
    $storeParent = Split-Path -Parent $StorePath
    if ($storeParent) { New-Item -ItemType Directory -Force -Path $storeParent | Out-Null }
    $env:MEYPPORUL_MODEL_PATH = (Resolve-Path -LiteralPath $ModelPath).Path
    $env:MEYPPORUL_RESEARCH_STORE = [IO.Path]::GetFullPath($StorePath)
    Write-Host 'PredictIQ LOCAL CONNECTED mode: using DATABASE_URL from the repository root .env.'
    Write-Host "MEYPPORUL research model: $($env:MEYPPORUL_MODEL_PATH) (checksum verified)"
    Write-Host "MEYPPORUL investigation store: $($env:MEYPPORUL_RESEARCH_STORE)"
    Write-Host 'Database destination is taken from the effective process/.env configuration; no local-to-cloud substitution is performed by this launcher.'
    Write-Host "Health endpoint: http://127.0.0.1:$Port/api/health"
    & $Python -m uvicorn backend.app.main:app --host 127.0.0.1 --port $Port
    if ($LASTEXITCODE -ne 0) { throw "Backend exited with code $LASTEXITCODE" }
} finally { Pop-Location }
