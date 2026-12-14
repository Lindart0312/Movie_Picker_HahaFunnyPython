@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set PYTHONUTF8=1
if not exist "data\movies.csv" goto unpack
if not exist "output" mkdir "output"
if exist ".venv\Scripts\python.exe" goto check
py -3.12 -m venv .venv 2>nul
if exist ".venv\Scripts\python.exe" goto check
py -3 -m venv .venv 2>nul
if exist ".venv\Scripts\python.exe" goto check
python -m venv .venv
if not exist ".venv\Scripts\python.exe" goto failed
:check
".venv\Scripts\python.exe" -c "import pandas, matplotlib.pyplot, tkinter" >nul 2>&1
if not errorlevel 1 goto run
echo Preparing pandas and matplotlib. Internet required for the first setup.
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:run
set MPLBACKEND=TkAgg
".venv\Scripts\python.exe" start.py
if errorlevel 1 goto failed
pause
exit /b 0
:unpack
echo Extract the entire ZIP before running.
pause
exit /b 1
:failed
echo Check Python 3.12 with Tcl/Tk, Internet and the setup guide.
pause
exit /b 1
