$ErrorActionPreference = "Stop"

$BaseDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "==============================="
Write-Host "   TARA SETUP"
Write-Host "==============================="

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    $python = Get-Command python3 -ErrorAction SilentlyContinue
}

if (-not $python) {
    Write-Error "Python 3 was not found. Install Python first."
}

Write-Host "[1/4] Creating virtual environment..."
& $python.Source -m venv "$BaseDir\venv"

Write-Host "[2/4] Activating virtual environment..."
. "$BaseDir\venv\Scripts\Activate.ps1"

Write-Host "[3/4] Installing dependencies..."
python -m pip install --upgrade pip
python -m pip install -r "$BaseDir\requirements.txt"

Write-Host "[4/4] Preparing local folders..."
New-Item -ItemType Directory -Force -Path "$BaseDir\data" | Out-Null
New-Item -ItemType Directory -Force -Path "$BaseDir\files_storage" | Out-Null

if (-not (Test-Path "$BaseDir\.env")) {
    Copy-Item "$BaseDir\.env.example" "$BaseDir\.env"
    Write-Host "Created .env from .env.example. Change MINERVA_PASSWORD before relying on the server."
}

Write-Host "==============================="
Write-Host " SETUP COMPLETE - run .\start.ps1"
Write-Host "==============================="
