param(
    [string]$Python = 'python',
    [string]$ModelPath = '',
    [string]$StorePath = '',
    [int]$Port = 8001
)
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
if (-not $ModelPath) { $ModelPath = Join-Path (Split-Path -Parent $repoRoot) 'Dec01_Conclave_Sprint\local_model.joblib' }
if (-not $StorePath) { $StorePath = Join-Path $repoRoot '.runtime\meypporul\investigations.jsonl' }
if (-not (Test-Path -LiteralPath $ModelPath -PathType Leaf)) { throw 'Trusted research model is missing.' }
$expectedHash = '263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b'
if ((Get-FileHash -LiteralPath $ModelPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expectedHash) {
    throw 'Research model checksum mismatch.'
}
$env:MEYPPORUL_MODEL_PATH = (Resolve-Path -LiteralPath $ModelPath).Path
$env:MEYPPORUL_RESEARCH_STORE = [IO.Path]::GetFullPath($StorePath)
$localPackages = Join-Path $repoRoot '.runtime\python'
if (Test-Path -LiteralPath $localPackages -PathType Container) {
    $env:PYTHONPATH = $localPackages + [IO.Path]::PathSeparator + $env:PYTHONPATH
}
$researchPackages = Join-Path (Split-Path -Parent $repoRoot) 'Dec01_Conclave_Sprint\.runtime-py312'
if (Test-Path -LiteralPath (Join-Path $researchPackages 'sklearn\__init__.py') -PathType Leaf) {
    $env:PYTHONPATH = $researchPackages + [IO.Path]::PathSeparator + $env:PYTHONPATH
}
Push-Location $repoRoot
try {
    & $Python -m uvicorn backend.app.main:app --host 127.0.0.1 --port $Port
    if ($LASTEXITCODE -ne 0) { throw "Backend exited with code $LASTEXITCODE" }
} finally { Pop-Location }
