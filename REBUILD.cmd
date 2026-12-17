@echo off
rem Rebuilds the game after a code change (keeps the translated code).
cd /d "%~dp0"
for /d %%D in ("local\tools\cmake-*") do set "PATH=%%~fD\bin;%PATH%"
for /d %%D in ("local\tools\ninja-*") do set "PATH=%%~fD;%PATH%"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\wiicompiled-build.ps1"
if errorlevel 1 (echo BUILD FAILED) else (echo BUILD OK)
pause
