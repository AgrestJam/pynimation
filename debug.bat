@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1

if not exist "venv\Scripts\python.exe" (
    python -m venv venv
)

call "venv\Scripts\activate.bat"
cmd /k
