@echo off
title Paigam-e-Quran setup
echo.
echo   Installing Paigam-e-Quran (Python, Git, Chrome and the app).
echo   Please keep this window open. It can take 10 to 20 minutes.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol='Tls12'; iex (irm 'https://raw.githubusercontent.com/ItsRanaJee/paigam-e-quran/main/setup-windows.ps1')"
echo.
echo   Press any key to close this window.
pause >nul
