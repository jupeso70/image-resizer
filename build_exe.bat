@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto fail
python -m PyInstaller --onefile --noconsole --name ImageResizer --icon=pics/icon.ico --add-data "pics/icon.ico;pics" src/image_resizer.py
if errorlevel 1 goto fail
echo Build successful: dist\ImageResizer.exe
pause
exit /b 0
:fail
echo Build failed.
pause
exit /b 1
