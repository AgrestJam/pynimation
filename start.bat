@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1

if exist "venv\Scripts\python.exe" goto :havevenv

echo Creating virtual environment...
set "PYEXE=python"
py -3.14 -c "import sys" >nul 2>&1
if not errorlevel 1 set "PYEXE=py -3.14"
%PYEXE% -m venv venv
if errorlevel 1 goto :error

:havevenv
call "venv\Scripts\activate.bat"
python -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto :error

python main.py

:error
cmd /k
