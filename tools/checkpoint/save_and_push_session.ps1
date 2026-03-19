param(
    [string]$Note = ""
)

$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false

$repoRoot = (git rev-parse --show-toplevel).Trim()
if (-not $repoRoot) {
    throw "No se pudo detectar el repositorio git actual."
}

Set-Location $repoRoot

& (Join-Path $repoRoot "tools/checkpoint/save_session.ps1") -Note $Note
if ($LASTEXITCODE -ne 0) {
    throw "El checkpoint previo al push falló."
}

$branch = (git branch --show-current).Trim()
$remotes = @(git remote)
if (-not $remotes -or ($remotes.Count -eq 1 -and [string]::IsNullOrWhiteSpace($remotes[0]))) {
    Write-Host "Checkpoint commiteado, pero no hay remoto configurado. Agrega uno y vuelve a ejecutar la tarea de push."
    exit 0
}

$remoteName = $remotes[0].Trim()
$upstream = (git rev-parse --abbrev-ref --symbolic-full-name "@{u}" 2>$null)
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($upstream)) {
    git push -u $remoteName $branch
} else {
    git push
}

if ($LASTEXITCODE -ne 0) {
    throw "El push falló."
}

Write-Host "Checkpoint guardado y push realizado en $branch usando $remoteName."
