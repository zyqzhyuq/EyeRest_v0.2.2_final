@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo   EyeRest v0.2.2 Final - Windows Builder
echo ==========================================
echo.

where py >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python Launcher ^(py^) was not found.
    echo Install Python 3.12 x64 and enable the Python Launcher.
    pause
    exit /b 1
)

py -3.12 --version
if errorlevel 1 (
    echo [ERROR] Python 3.12 was not found.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Creating virtual environment...
    py -3.12 -m venv .venv
    if errorlevel 1 goto :failed
) else (
    echo [1/4] Using existing virtual environment...
)

echo.
echo [2/4] Updating pip...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto :failed

echo.
echo [3/4] Installing requirements...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :failed

echo.
echo [4/4] Building executable...
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean EyeRest.spec
if errorlevel 1 goto :failed

echo.
echo ==========================================
echo Build completed.
echo Output: dist\EyeRest_v0.2.2_final.exe
echo ==========================================
pause
exit /b 0

:failed
echo.
echo [ERROR] Build failed. Read the error messages above.
pause
exit /b 1
