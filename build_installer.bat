@echo off
REM Build IT Asset Manager Inno Setup Installer
REM This script creates the standalone .exe and then builds the installer

echo ========================================
echo IT Asset Manager - Inno Setup Builder
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10 or higher
    pause
    exit /b 1
)

echo Step 1: Checking for PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo.
echo Step 2: Building standalone executable...
echo This may take a few minutes...
pyinstaller --onefile --windowed --name IT_Asset_Manager app.py
if errorlevel 1 (
    echo ERROR: Failed to create executable
    pause
    exit /b 1
)

echo.
echo Step 3: Checking for Inno Setup...
if not exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    if not exist "C:\Program Files\Inno Setup 6\ISCC.exe" (
        echo.
        echo ERROR: Inno Setup 6 is not installed
        echo Please download and install from: https://jrsoftware.org/isdl.php
        pause
        exit /b 1
    )
)

REM Find Inno Setup location
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" (
    set INNO_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe
) else (
    set INNO_PATH=C:\Program Files\Inno Setup 6\ISCC.exe
)

echo.
echo Step 4: Building installer...
"%INNO_PATH%" /Q IT_Asset_Manager.iss
if errorlevel 1 (
    echo ERROR: Failed to create installer
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Installer created: setup_output\IT_Asset_Manager_Setup_1.0.0.exe
echo.
echo Next steps:
echo 1. Test the installer on a clean Windows computer
echo 2. Distribute setup_output\IT_Asset_Manager_Setup_1.0.0.exe to users
echo 3. Users can run the installer to install the application
echo.
pause
