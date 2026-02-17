# Interview Prep Tool - Startup Script
# Starts both backend and frontend servers in separate processes

Write-Host "Starting Interview Prep Tool..." -ForegroundColor Cyan
Write-Host ""

# Refresh PATH to include newly installed programs like ffmpeg
$env:Path = [System.Environment]::GetEnvironmentVariable("PATH","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("PATH","User")

# Get the script directory
$rootDir = $PSScriptRoot

# Initialize process tracking
$backend = $null
$frontend = $null

# Cleanup function
function Stop-Servers {
    Write-Host ""
    Write-Host "Shutting down servers..." -ForegroundColor Yellow
    
    # Kill processes using our ports (this kills the actual servers)
    try {
        Write-Host "Stopping backend server on port 8000..." -ForegroundColor Gray
        $backendProcs = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
        if ($backendProcs) {
            $backendProcs | ForEach-Object {
                Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
            }
        }
    } catch {
        # Port may not be in use
    }
    
    try {
        Write-Host "Stopping frontend server on ports 5173/5174..." -ForegroundColor Gray
        $frontendProcs = Get-NetTCPConnection -LocalPort 5173,5174 -ErrorAction SilentlyContinue
        if ($frontendProcs) {
            $frontendProcs | ForEach-Object {
                Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
            }
        }
    } catch {
        # Port may not be in use
    }
    
    # Kill the PowerShell windows
    if ($backend -and !$backend.HasExited) {
        Stop-Process -Id $backend.Id -Force -ErrorAction SilentlyContinue
    }
    
    if ($frontend -and !$frontend.HasExited) {
        Stop-Process -Id $frontend.Id -Force -ErrorAction SilentlyContinue
    }
    
    Write-Host "Servers stopped." -ForegroundColor Green
}

# Register cleanup on exit
try {
    # Start Backend Server
    Write-Host "Starting Backend (FastAPI)..." -ForegroundColor Yellow
    $backendPath = Join-Path $rootDir "backend"
    $backend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; Write-Host 'Backend Server' -ForegroundColor Green; if (Test-Path 'venv\Scripts\Activate.ps1') { .\venv\Scripts\Activate.ps1 } else { Write-Host 'Creating virtual environment...' -ForegroundColor Yellow; python -m venv venv; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt }; python main.py" -PassThru

    # Wait a moment for backend to initialize
    Start-Sleep -Seconds 2

    # Start Frontend Server
    Write-Host "Starting Frontend (React + Vite)..." -ForegroundColor Yellow
    $frontendPath = Join-Path $rootDir "frontend"
    $frontend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; Write-Host 'Frontend Server' -ForegroundColor Cyan; if (-not (Test-Path 'node_modules')) { Write-Host 'Installing dependencies...' -ForegroundColor Yellow; npm install }; npm run dev" -PassThru

    Write-Host ""
    Write-Host "Both servers are running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Backend:  http://localhost:8000" -ForegroundColor White
    Write-Host "Frontend: http://localhost:5173" -ForegroundColor White
    Write-Host ""
    Write-Host "Press Ctrl+C to stop both servers..." -ForegroundColor Cyan
    Write-Host ""

    # Keep script alive and monitor processes
    while ($true) {
        # Check if either process has exited
        if ($backend.HasExited -or $frontend.HasExited) {
            Write-Host "One of the servers stopped unexpectedly." -ForegroundColor Red
            break
        }
        Start-Sleep -Seconds 1
    }
}
finally {
    Stop-Servers
}
