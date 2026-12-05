@echo off
cd /d "%~dp0"
where python >nul 2>nul || (echo Python 3.10 or 3.11 is required.& pause & exit /b 1)
where ffmpeg >nul 2>nul || (echo FFmpeg was not found. Install FFmpeg and add it to PATH, then reopen this window.& pause & exit /b 1)
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000
pause
