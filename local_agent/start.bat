@echo off
rem Windows: set up everything and open the clinic agent chat. Run: start.bat
chcp 65001 >nul
cd /d "%~dp0"
set "PATH=%USERPROFILE%\.local\bin;%PATH%"
where uv >nul 2>nul
if errorlevel 1 (
  echo uv is not installed - it installs Python and packages, made by Astral: https://docs.astral.sh/uv/
  set /p ANS="Install uv with the official Astral command? [Y/n] "
)
where uv >nul 2>nul
if errorlevel 1 (
  if /i "%ANS%"=="n" (echo uv is needed to run. Exiting. & exit /b 1)
  powershell -NoProfile -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
)
uv run --no-project --python 3.12 run.py %*
if errorlevel 1 pause
