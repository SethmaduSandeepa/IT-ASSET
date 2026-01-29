@echo off
REM IT Asset Manager - Distribution Package Creator
REM Creates a ready-to-distribute folder with the standalone executable

echo ========================================
echo IT Asset Manager - Distribution Package
echo ========================================
echo.

REM Check if dist folder exists
if not exist "dist\IT_Asset_Manager.exe" (
    echo ERROR: IT_Asset_Manager.exe not found in dist\ folder
    echo Please run PyInstaller first to build the executable
    echo.
    echo Command: python -m PyInstaller --onefile --windowed --icon=icon.ico --name IT_Asset_Manager app.py
    pause
    exit /b 1
)

REM Create distribution folder
set DIST_FOLDER=IT_Asset_Manager_Dist
if exist "%DIST_FOLDER%" (
    echo Removing existing distribution folder...
    rmdir /s /q "%DIST_FOLDER%"
)

echo.
echo Creating distribution package...
mkdir "%DIST_FOLDER%"

REM Copy main executable
echo Copying executable...
copy /Y "dist\IT_Asset_Manager.exe" "%DIST_FOLDER%\IT_Asset_Manager.exe" >nul

REM Copy documentation
echo Copying documentation...
copy /Y "README.md" "%DIST_FOLDER%\README.md" >nul
copy /Y "LICENSE.txt" "%DIST_FOLDER%\LICENSE.txt" >nul
copy /Y "INSTALLATION_GUIDE.md" "%DIST_FOLDER%\INSTALLATION_GUIDE.md" >nul
copy /Y "BARCODE_PRINTING_GUIDE.md" "%DIST_FOLDER%\BARCODE_PRINTING_GUIDE.md" >nul

REM Create barcodes folder
mkdir "%DIST_FOLDER%\barcodes" 2>nul

REM Create quick start batch file
(
    echo @echo off
    echo echo Starting IT Asset Manager...
    echo IT_Asset_Manager.exe
    echo pause
) > "%DIST_FOLDER%\START.bat"

echo.
echo ========================================
echo Package Created Successfully!
echo ========================================
echo.
echo Distribution folder: %DIST_FOLDER%
echo.
echo Contents:
echo   - IT_Asset_Manager.exe       ^(Main application^)
echo   - START.bat                  ^(Quick start script^)
echo   - README.md                  ^(User guide^)
echo   - INSTALLATION_GUIDE.md      ^(Setup instructions^)
echo   - BARCODE_PRINTING_GUIDE.md  ^(Printer guide^)
echo   - LICENSE.txt                ^(License information^)
echo   - barcodes\                  ^(Barcode storage folder^)
echo.
echo Distribution Options:
echo.
echo Option 1: USB Drive
echo   1. Copy the entire "%DIST_FOLDER%" folder to USB drive
echo   2. Give USB drive to users
echo   3. Users copy folder to their computer
echo   4. Users double-click START.bat or IT_Asset_Manager.exe
echo.
echo Option 2: Network Share
echo   1. Copy "%DIST_FOLDER%" folder to network share
echo   2. Users access via \\server\share\IT_Asset_Manager_Dist
echo   3. Users copy to their computer or run directly from share
echo.
echo Option 3: Email/Download
echo   1. Zip the "%DIST_FOLDER%" folder
echo   2. Share via email or download link
echo   3. Users extract and run
echo.
echo Next Steps:
echo   1. Test the application on another computer
echo   2. Create a network share if deploying to multiple users
echo   3. Keep a backup copy of this distribution folder
echo.
pause
