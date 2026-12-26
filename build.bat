@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt || exit /b 1
.venv\Scripts\python -m PyInstaller --noconfirm --onefile --windowed --name Ember --icon assets\ember.ico --add-data "assets;assets" ember.py || exit /b 1
start /wait "" dist\Ember.exe --smoke-test
exit /b %errorlevel%
