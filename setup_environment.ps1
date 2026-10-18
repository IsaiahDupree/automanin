# PowerShell script to set up Manim development environment
Write-Host "Setting up Manim development environment..." -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = python --version 2>$null
    Write-Host "Found Python: $pythonVersion" -ForegroundColor Yellow
} catch {
    Write-Host "Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.10 from https://python.org" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Create virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
python -m venv manim-venv

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\manim-venv\Scripts\Activate.ps1"

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install wheel and setuptools first
Write-Host "Installing build tools..." -ForegroundColor Yellow
pip install wheel setuptools

# Install manim in development mode
Write-Host "Installing manim in development mode..." -ForegroundColor Yellow
Set-Location manim
pip install -e .
Set-Location ..

# Install additional development dependencies
Write-Host "Installing development dependencies..." -ForegroundColor Yellow
pip install -r requirements-dev.txt

Write-Host ""
Write-Host "Environment setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To activate the environment in the future, run:" -ForegroundColor Cyan
Write-Host "  .\manim-venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host ""
Write-Host "To test the installation, run:" -ForegroundColor Cyan
Write-Host "  cd manim" -ForegroundColor White
Write-Host "  manimgl example_scenes.py OpeningManimExample" -ForegroundColor White
Write-Host ""
Read-Host "Press Enter to continue"
