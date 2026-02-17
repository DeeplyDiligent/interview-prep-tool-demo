# Complete Reset - Backend and Frontend
Write-Host "Resetting entire project..." -ForegroundColor Cyan
Write-Host ""

$rootDir = $PSScriptRoot

# Reset Backend
Write-Host "=== BACKEND ===" -ForegroundColor Yellow
$backendPath = Join-Path $rootDir "backend"
cd $backendPath

if (Test-Path "venv") {
    Write-Host "Removing virtual environment..." -ForegroundColor Gray
    Remove-Item -Recurse -Force venv
}

Write-Host "Creating virtual environment..." -ForegroundColor Gray
python -m venv venv

Write-Host "Activating virtual environment..." -ForegroundColor Gray
.\venv\Scripts\Activate.ps1

Write-Host "Upgrading pip..." -ForegroundColor Gray
python -m pip install --upgrade pip

Write-Host "Installing dependencies..." -ForegroundColor Gray
pip install -r requirements.txt

Write-Host "Backend setup complete!" -ForegroundColor Green
Write-Host ""

# Reset Frontend
Write-Host "=== FRONTEND ===" -ForegroundColor Yellow
$frontendPath = Join-Path $rootDir "frontend"
cd $frontendPath

if (Test-Path "node_modules") {
    Write-Host "Removing node_modules..." -ForegroundColor Gray
    Remove-Item -Recurse -Force node_modules
}

if (Test-Path "package-lock.json") {
    Write-Host "Removing package-lock.json..." -ForegroundColor Gray
    Remove-Item -Force package-lock.json
}

Write-Host "Installing dependencies..." -ForegroundColor Gray
npm install

Write-Host "Frontend setup complete!" -ForegroundColor Green
Write-Host ""

cd $rootDir
Write-Host "=== ALL DONE ===" -ForegroundColor Green
Write-Host "Run '.\start.ps1' to start both servers." -ForegroundColor Cyan
