@echo off
cd /d "%~dp0web"
where python >nul 2>nul
if errorlevel 1 (
  start "" py serve.py
) else (
  start "" python serve.py
)
