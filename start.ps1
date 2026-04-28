$ErrorActionPreference = "Stop"

$BaseDir = Split-Path -Parent $MyInvocation.MyCommand.Path

if (-not (Test-Path "$BaseDir\venv")) {
    Write-Host "No venv found. Running setup first..."
    & "$BaseDir\setup.ps1"
}

. "$BaseDir\venv\Scripts\Activate.ps1"

if (-not (Test-Path "$BaseDir\.env")) {
    Copy-Item "$BaseDir\.env.example" "$BaseDir\.env"
    Write-Host "Created .env from .env.example. Change MINERVA_PASSWORD when you can."
}

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Error "Ollama is not installed or not on PATH. Install Ollama on the server PC first, then run .\start.ps1 again."
}

New-Item -ItemType Directory -Force -Path "$BaseDir\data" | Out-Null
New-Item -ItemType Directory -Force -Path "$BaseDir\files_storage" | Out-Null

Write-Host "==============================="
Write-Host "   STARTING TARA SYSTEM"
Write-Host "==============================="

Write-Host "[1/3] Starting Ollama..."
Start-Process -FilePath "ollama" -ArgumentList "serve" -WorkingDirectory $BaseDir -RedirectStandardOutput "$BaseDir\ollama.log" -RedirectStandardError "$BaseDir\ollama-error.log" -WindowStyle Hidden

Start-Sleep -Seconds 5

$models = ollama list
if ($models -notmatch "llama3\.2:1b") {
    Write-Host "[1.5/3] Pulling llama3.2:1b model..."
    ollama pull llama3.2:1b
}

Write-Host "[2/3] Starting TARA Core..."
Start-Process -FilePath "python" -ArgumentList "core/server.py" -WorkingDirectory $BaseDir -RedirectStandardOutput "$BaseDir\tara.log" -RedirectStandardError "$BaseDir\tara-error.log" -WindowStyle Hidden

Start-Sleep -Seconds 3

Write-Host "[3/3] Starting Minerva UI..."
Start-Process -FilePath "python" -ArgumentList "app.py" -WorkingDirectory "$BaseDir\subordinates\minerva" -RedirectStandardOutput "$BaseDir\minerva.log" -RedirectStandardError "$BaseDir\minerva-error.log" -WindowStyle Hidden

Write-Host "==============================="
Write-Host " SYSTEM ONLINE"
Write-Host "==============================="
Write-Host ""
Write-Host " Minerva UI  ->  http://localhost:5000"
Write-Host " TARA Core   ->  http://localhost:5001"
Write-Host ""
