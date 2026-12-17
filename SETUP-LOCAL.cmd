@echo off
rem Sets up and builds the game in this folder (tools\setup-local.ps1).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\setup-local.ps1" %*
pause
