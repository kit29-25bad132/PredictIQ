param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$packageRoot = Join-Path (Split-Path -Parent $repoRoot) 'Dec01_Conclave_Sprint'
$model = Join-Path $packageRoot 'local_model.joblib'
if (-not (Test-Path -LiteralPath (Join-Path $packageRoot 'local_demo.py') -PathType Leaf)) { throw 'Offline research package is missing.' }
if (-not (Test-Path -LiteralPath $model -PathType Leaf)) { throw 'Trusted offline model is missing.' }
$expected = '263e74c3a7fbb59dc2a0de17cc883bff64bf8139cdf4815ed46f13d63767f43b'
if ((Get-FileHash -LiteralPath $model -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) { throw 'Offline model checksum mismatch.' }
$researchPackages = Join-Path $packageRoot '.runtime-py312'
if (Test-Path -LiteralPath (Join-Path $researchPackages 'sklearn\__init__.py') -PathType Leaf) {
    $env:PYTHONPATH = $researchPackages + [IO.Path]::PathSeparator + $env:PYTHONPATH
}
Write-Host 'PredictIQ OFFLINE RESEARCH mode: synthetic scenarios only; no Supabase, telemetry or production writes.'
Push-Location $packageRoot
try { & $Python local_demo.py --self-test } finally { Pop-Location }
