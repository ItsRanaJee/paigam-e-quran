@echo off
chcp 65001 >nul
title Paigam-e-Quran
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo.
echo   Paigam-e-Quran is starting...
echo.
rem get the latest articles first (harmless if offline)
git pull --rebase --autostash>nul 2>&1
where py >nul 2>nul
if %errorlevel%==0 (set PY=py -3) else (set PY=python)
rem the Claude API library, for the API-key option (installed once)
%PY% -c "import anthropic" >nul 2>&1 || %PY% -m pip install -q --disable-pip-version-check anthropic >nul 2>&1
%PY% app\server.py
echo.
echo   The app has stopped. Press any key to close.
pause >nul
