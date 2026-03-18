param(
    [string]$Note = "",
    [switch]$NoCommit
)

$ErrorActionPreference = "Stop"

$repoRoot = (git rev-parse --show-toplevel).Trim()
if (-not $repoRoot) {
    throw "No se pudo detectar el repositorio git actual."
}

Set-Location $repoRoot

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$commitTimestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$branch = (git branch --show-current).Trim()
$statusLines = @(git status --short)
$recentCommits = @(git log --oneline -5)

if (-not $branch) {
    $branch = "detached-head"
}

if (-not $statusLines -or ($statusLines.Count -eq 1 -and [string]::IsNullOrWhiteSpace($statusLines[0]))) {
    $statusBlock = "- Working tree limpia antes del checkpoint"
} else {
    $statusBlock = ($statusLines | ForEach-Object { "- $_" }) -join "`r`n"
}

if (-not $recentCommits) {
    $recentBlock = "- Sin commits previos"
} else {
    $recentBlock = ($recentCommits | ForEach-Object { "- $_" }) -join "`r`n"
}

if ([string]::IsNullOrWhiteSpace($Note)) {
    $noteBlock = "- Sin nota manual"
} else {
    $noteBlock = "- $Note"
}

$checkpointPath = Join-Path $repoRoot "SESSION_CHECKPOINT.md"
$checkpointContent = @"
# Session Checkpoint

- Timestamp: $timestamp
- Branch: $branch
- Regla: todo se trabaja y se guarda con git

## Nota
$noteBlock

## Git Status
$statusBlock

## Últimos Commits
$recentBlock
"@

Set-Content -Path $checkpointPath -Value $checkpointContent -Encoding UTF8

if ($NoCommit) {
    Write-Host "Checkpoint actualizado en SESSION_CHECKPOINT.md sin commit."
    exit 0
}

git add -A

$hasChanges = $LASTEXITCODE -eq 0
if (-not $hasChanges) {
    throw "git add -A falló."
}

git diff --cached --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "No hay cambios para commitear."
    exit 0
}

$commitMessage = "checkpoint: pre-close save $commitTimestamp"
git commit -m $commitMessage

if ($LASTEXITCODE -ne 0) {
    throw "No se pudo crear el commit de checkpoint."
}

Write-Host "Checkpoint guardado y commiteado: $commitMessage"
