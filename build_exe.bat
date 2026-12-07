@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 goto fail
python -m PyInstaller --noconfirm --clean --version-file version_info.txt --onefile --noconsole --name ImageResizer --icon=pics/icon.ico --add-data "pics/icon.ico;pics" --add-data "pics/image_resizer.png;pics" --add-data "pics/resizer_banner.png;pics" --add-data "USER_GUIDE.md;." --add-data "LICENSE;." src/image_resizer.py
if errorlevel 1 goto fail
echo Build successful: dist\ImageResizer.exe
pause
exit /b 0
:fail
echo Build failed.
pause
exit /b 1
