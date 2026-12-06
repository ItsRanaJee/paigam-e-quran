@echo off
chcp 65001 >nul
title Paigam-e-Quran
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
echo.
echo   Paigam-e-Quran is starting...
echo.
rem get the latest articles first (harmless if offline)
git pull --rebase --autostash -q 2>nul
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 app\server.py
) else (
  python app\server.py
)
echo.
echo   The app has stopped. Press any key to close.
pause >nul
