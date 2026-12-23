@echo off
cd /d "%~dp0"
python -m pip install --upgrade pip
python -m pip install pillow pystray pyinstaller
python -c "from PIL import Image; img = Image.open('assets/icon.png'); img.save('assets/icon.ico', format='ICO', sizes=[(256,256),(64,64),(32,32),(16,16)])"
python -m PyInstaller --noconfirm --onefile --windowed --name "NewYearMagic_v2.5_Windows" --icon "assets/icon.ico" --add-data "assets;assets" newyear_magic_win.py
echo.
echo GOTOVO! Fail lezhit v papke dist\NewYearMagic_v2.5_Windows.exe
pause
