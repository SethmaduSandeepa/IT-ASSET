# IT Asset Manager - Build Installer (PowerShell)
# Run with: powershell -ExecutionPolicy Bypass -File build_setup.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "IT Asset Manager - Installer Builder" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
$pythonCheck = python --version 2>&1
if (-not $pythonCheck) {
    Write-Host "ERROR: Python not found" -ForegroundColor Red
    Write-Host "Please install Python 3.10 or higher"
    exit 1
}
Write-Host "✓ Python found: $pythonCheck" -ForegroundColor Green

# Check PyInstaller
$pyinstaller = pip show pyinstaller 2>&1
if (-not $pyinstaller) {
    Write-Host "Installing PyInstaller..." -ForegroundColor Yellow
    pip install pyinstaller --quiet
}
Write-Host "✓ PyInstaller ready" -ForegroundColor Green

# Build executable
Write-Host ""
Write-Host "Building standalone executable..." -ForegroundColor Yellow
Write-Host "(This takes 2-5 minutes, please wait)" -ForegroundColor Yellow
Write-Host ""

python -m PyInstaller --onefile --windowed --name IT_Asset_Manager app.py

if (-not (Test-Path "dist\IT_Asset_Manager.exe")) {
    Write-Host "ERROR: Failed to create executable" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "✓ Executable created successfully" -ForegroundColor Green
Write-Host ""

# Check Inno Setup
$innoPath64 = "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
$innoPath32 = "C:\Program Files\Inno Setup 6\ISCC.exe"

if (-not ((Test-Path $innoPath64) -or (Test-Path $innoPath32))) {
    Write-Host "Inno Setup not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Download Inno Setup from: https://jrsoftware.org/isdl.php" -ForegroundColor White
    Write-Host "2. Install it" -ForegroundColor White
    Write-Host "3. Run this script again" -ForegroundColor White
    Write-Host ""
    exit 1
}

$innoPath = if (Test-Path $innoPath64) { $innoPath64 } else { $innoPath32 }
Write-Host "✓ Inno Setup found at: $innoPath" -ForegroundColor Green

# Create output directory
if (-not (Test-Path "setup_output")) {
    New-Item -ItemType Directory -Path "setup_output" -Force | Out-Null
}

# Build installer
Write-Host ""
Write-Host "Building installer..." -ForegroundColor Yellow
Write-Host ""

& $innoPath /Q IT_Asset_Manager.iss

if (Test-Path "setup_output\IT_Asset_Manager_Setup_1.0.0.exe") {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "SUCCESS! Installer created!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Location: setup_output\IT_Asset_Manager_Setup_1.0.0.exe" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Next: Distribute this .exe file to computers" -ForegroundColor Yellow
    Write-Host "Users just need to double-click and install!" -ForegroundColor Yellow
    Write-Host ""
} else {
    Write-Host "ERROR: Installer creation failed" -ForegroundColor Red
}
