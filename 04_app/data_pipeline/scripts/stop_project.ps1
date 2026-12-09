param(
    [string]$DataDir = $env:RTR_PGDATA,
    [string]$PgCtl = $env:RTR_PG_CTL
)
$ErrorActionPreference = 'Stop'
if (-not $DataDir) { $DataDir = Join-Path $env:USERPROFILE 'OneDrive\Documents\ChatGPT\base datos 2 proyecto\dw_v2_test_cluster' }
if (-not $PgCtl) { $PgCtl = 'C:\Program Files\PostgreSQL\17\bin\pg_ctl.exe' }
if (-not (Test-Path -LiteralPath $dataDir) -or -not (Test-Path -LiteralPath $pgCtl)) { throw 'No se encontró la instancia dedicada.' }
& $pgCtl -D $dataDir status *> $null
if ($LASTEXITCODE -ne 0) { Write-Host 'La instancia dedicada ya está detenida.'; exit 0 }
& $pgCtl -D $dataDir -m fast -w stop
if ($LASTEXITCODE -ne 0) { throw 'No se pudo detener la instancia dedicada.' }
Write-Host 'PostgreSQL dedicado detenido. FastAPI se detiene con Ctrl+C en su terminal.'
