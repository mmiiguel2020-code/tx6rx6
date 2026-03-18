param(
    [string]$Note = "subida TX"
)

$ErrorActionPreference = "Stop"

$repoRoot = (git rev-parse --show-toplevel).Trim()
if (-not $repoRoot) {
    throw "No se pudo detectar el repositorio git actual."
}

Set-Location $repoRoot
$currentBranch = (git branch --show-current).Trim()
if ($currentBranch -ne "feature/tx-espnow-upload") {
    throw "Ejecuta este flujo desde la rama feature/tx-espnow-upload para mantener el historial de git ordenado."
}

$txProjectPath = Join-Path $repoRoot "midi 2 placas 6mas6 inalambrico espnow"
$uploadSucceeded = $false

try {
    Set-Location $txProjectPath
    pio run -e esp32s3_tx -t upload
    if ($LASTEXITCODE -ne 0) {
        throw "La subida de TX falló."
    }
    $uploadSucceeded = $true
}
catch {
    Set-Location $repoRoot
    & (Join-Path $repoRoot "tools/checkpoint/save_session.ps1") -Note "TX upload FAILED: $Note"
    throw
}

Set-Location $repoRoot
if ($uploadSucceeded) {
    & (Join-Path $repoRoot "tools/checkpoint/save_session.ps1") -Note "TX upload OK: $Note"
    if ($LASTEXITCODE -ne 0) {
        throw "La subida de TX fue exitosa, pero el checkpoint git falló."
    }
    Write-Host "TX subida correctamente y checkpoint git registrado."
}
