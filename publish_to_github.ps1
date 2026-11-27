param(
    [Parameter(Mandatory=$true)]
    [string]$RemoteUrl
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path ".git")) {
    throw "Run this script from the root of the repository containing the .git folder."
}

Write-Host "Running schema and synthetic-data checks..." -ForegroundColor Cyan
python scripts/validate_schema.py
python scripts/generate_synthetic_data.py
python -m src.build_cohort

Write-Host "Checking repository status..." -ForegroundColor Cyan
git status --short

$currentRemote = git remote get-url origin 2>$null
if ($LASTEXITCODE -eq 0 -and $currentRemote) {
    Write-Host "Updating origin remote to $RemoteUrl" -ForegroundColor Yellow
    git remote set-url origin $RemoteUrl
} else {
    Write-Host "Adding origin remote $RemoteUrl" -ForegroundColor Yellow
    git remote add origin $RemoteUrl
}

git branch -M main

git add .
$changes = git status --porcelain
if ($changes) {
    git commit -m "Prepare multimodal respiratory-support research repository"
}

Write-Host "Pushing to GitHub..." -ForegroundColor Cyan
git push -u origin main

Write-Host "Repository uploaded successfully." -ForegroundColor Green
Write-Host "Remote: $RemoteUrl" -ForegroundColor Green
