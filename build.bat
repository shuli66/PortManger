@echo off
chcp 65001 >nul
echo ========================================
echo Port Manager - Build Script
echo ========================================
echo.

echo Checking Python...
python --version
if errorlevel 1 (
    echo Error: Python not found
    pause
    exit /b 1
)

echo.
echo Checking dependencies...
pip show psutil >nul 2>&1
if errorlevel 1 (
    echo Installing psutil...
    pip install psutil
)

pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing pyinstaller...
    pip install pyinstaller
)

echo.
echo Building application...
echo This may take a few minutes...
echo.

pyinstaller --clean --onefile --noconsole --name "PortManager" PortManager.py

if errorlevel 1 (
    echo.
    echo Build failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build completed!
echo ========================================
echo.
echo Executable: dist\PortManager.exe
echo.
pause
