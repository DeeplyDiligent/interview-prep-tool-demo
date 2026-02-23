# Production Server Startup Script
# Starts the backend server which serves the built frontend

Write-Host "Starting Interview Prep Tool (Production Mode)..." -ForegroundColor Cyan
Write-Host ""

# Refresh PATH to include ffmpeg
$env:Path = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")

# Get the script directory
$rootDir = $PSScriptRoot
$backendPath = Join-Path $rootDir "backend"
$frontendDistPath = Join-Path $rootDir "frontend\dist"

# Check if frontend is built
if (-not (Test-Path $frontendDistPath)) {
    Write-Host "ERROR: Frontend not built!" -ForegroundColor Red
    Write-Host "Please run .\build.ps1 first to build the frontend." -ForegroundColor Yellow
    exit 1
}

Write-Host "Frontend build found: frontend\dist" -ForegroundColor Green
Write-Host ""

# Start Backend Server
Write-Host "Starting Production Server..." -ForegroundColor Yellow
cd $backendPath

# Check for virtual environment
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Gray
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Gray
.\venv\Scripts\Activate.ps1

# Install dependencies if needed
if (-not (Test-Path "venv\Lib\site-packages\fastapi")) {
    Write-Host "Installing backend dependencies..." -ForegroundColor Gray
    pip install -r requirements.txt
}

Write-Host ""
Write-Host "=== SERVER STARTING ===" -ForegroundColor Green
Write-Host ""
Write-Host "Application running at: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

# Start the server
python main.py
