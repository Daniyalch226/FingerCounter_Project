@echo off
title Finger Counter
cd /d %~dp0

py -3.10 --version >nul 2>&1
if errorlevel 1 (
    set PY=python
) else (
    set PY=py -3.10
)

%PY% main.py
pause
