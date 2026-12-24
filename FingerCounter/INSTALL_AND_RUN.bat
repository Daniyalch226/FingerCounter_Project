@echo off
title Finger Counter
cd /d %~dp0

py -3.10 --version >nul 2>&1
if errorlevel 1 (
    set PY=python
) else (
    set PY=py -3.10
)

echo Libraries install ho rahi hain, pehli dafa thora time lagega...
%PY% -m pip install -r requirements.txt
echo.
echo Project start ho raha hai. Camera ki permission aaye to Allow kar dein.
%PY% main.py
pause
