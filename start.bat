@echo off
set PORT=58337
cd /d %~dp0
if not exist .venv python -m venv .venv
call .venv\Scripts\activate.bat
python -m ensurepip --upgrade >nul 2>nul
python -m pip install -r requirements.txt -q
uvicorn app.main:app --host 0.0.0.0 --port 58337 --reload
