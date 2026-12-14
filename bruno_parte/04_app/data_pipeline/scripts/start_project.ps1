param(
    [string]$DataDir = $env:RTR_PGDATA,
    [string]$PgCtl = $env:RTR_PG_CTL
)
$ErrorActionPreference = 'Stop'
$appDir = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if (-not $DataDir) { $DataDir = Join-Path $env:USERPROFILE 'OneDrive\Documents\ChatGPT\base datos 2 proyecto\dw_v2_test_cluster' }
if (-not $PgCtl) { $PgCtl = 'C:\Program Files\PostgreSQL\17\bin\pg_ctl.exe' }
$python = Join-Path $appDir '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath (Join-Path $appDir '.env'))) { throw 'Falta 04_app/.env con la conexión privada de la aplicación.' }
if (-not (Test-Path -LiteralPath $dataDir)) { throw 'No se encontró el directorio del PostgreSQL dedicado.' }
if (-not (Test-Path -LiteralPath $pgCtl) -or -not (Test-Path -LiteralPath $python)) { throw 'No se encontró PostgreSQL 17 o el entorno Python de la aplicación.' }
& $pgCtl -D $dataDir status *> $null
if ($LASTEXITCODE -ne 0) {
    $logPath = Join-Path (Split-Path -Parent $dataDir) 'rtr_postgres.log'
    & $pgCtl -D $dataDir -l $logPath -o '-h 127.0.0.1 -p 19547' -w start
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo iniciar PostgreSQL dedicado; comprueba el puerto 19547.' }
}
Set-Location -LiteralPath $appDir
Write-Host 'Aplicación: http://127.0.0.1:18801 . Para detener FastAPI pulsa Ctrl+C.'
& $python -m uvicorn app.main:app --host 127.0.0.1 --port 18801
if ($LASTEXITCODE -ne 0) { throw 'No se pudo iniciar FastAPI; comprueba el puerto 18801.' }
