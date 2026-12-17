@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto failed
python -m PyInstaller --noconfirm --clean --onefile --windowed --name EyeRest main.py
if errorlevel 1 goto failed
echo.
echo Build complete: dist\EyeRest.exe
pause
exit /b 0
:failed
echo.
echo Build failed. Read the error above.
pause
exit /b 1
