@echo off
python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean --windowed --onefile --name "PythonChess" --add-data "assets;assets" --hidden-import actions --hidden-import audio --hidden-import constants --hidden-import rules --hidden-import state --hidden-import ui --hidden-import ai main.py
echo.
echo Built: dist\PythonChess.exe
pause
