# Build Script for Interview Prep Tool
# Builds the frontend for production

Write-Host "Building Interview Prep Tool for Production..." -ForegroundColor Cyan
Write-Host ""

$rootDir = $PSScriptRoot

# Build Frontend
Write-Host "=== BUILDING FRONTEND ===" -ForegroundColor Yellow
$frontendPath = Join-Path $rootDir "frontend"
cd $frontendPath

if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Gray
    npm install
}

Write-Host "Building frontend..." -ForegroundColor Gray
npm run build

if ($LASTEXITCODE -eq 0) {
    Write-Host "Frontend build complete!" -ForegroundColor Green
    
    # Check if dist folder was created
    if (Test-Path "dist") {
        Write-Host "Build output: frontend/dist" -ForegroundColor Cyan
    }
} else {
    Write-Host "Frontend build failed!" -ForegroundColor Red
    cd $rootDir
    exit 1
}

Write-Host ""
cd $rootDir
Write-Host "=== BUILD COMPLETE ===" -ForegroundColor Green
Write-Host ""
Write-Host "To start the production server, run: .\start-prod.ps1" -ForegroundColor Cyan
