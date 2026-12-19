@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv || goto end
.venv\Scripts\python -m pip install -r requirements.txt || goto end
.venv\Scripts\python prepare_data.py || goto end
.venv\Scripts\python monitor.py snapshot || goto end
start "" "out\snapshot\Market_Monitor.html"
:end
pause
