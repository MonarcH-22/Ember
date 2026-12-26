@echo off
cd /d "%~dp0"
if exist dist\Ember.exe (
 start "" "dist\Ember.exe"
) else (
 if not exist .venv\Scripts\python.exe python -m venv .venv
 .venv\Scripts\python -m pip install -r requirements.txt || exit /b 1
 .venv\Scripts\python ember.py
)
