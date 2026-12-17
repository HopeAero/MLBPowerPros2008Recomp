@echo off
rem Re-runs the translator and rebuilds the game. Needed when a native hook is added or removed
rem (a new REGISTER_NATIVE_FUNCTION_AS); REBUILD.cmd is enough for any other code change.
rem Keeps the working copy (no -Fresh). Output: local\analysis\retranslate.log
cd /d "%~dp0"
for /d %%D in ("local\tools\cmake-*") do set "PATH=%%~fD\bin;%PATH%"
for /d %%D in ("local\tools\ninja-*") do set "PATH=%%~fD;%PATH%"
for /d %%D in ("local\tools\dotnet*") do set "PATH=%%~fD;%PATH%"
echo Translating and building (this can take several minutes)...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\wiicompiled-translate.ps1" > "%~dp0local\analysis\retranslate.log" 2>&1
if errorlevel 1 goto failed
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\wiicompiled-build.ps1" >> "%~dp0local\analysis\retranslate.log" 2>&1
if errorlevel 1 goto failed
echo RETRANSLATE OK
echo ok> "%~dp0local\analysis\retranslate.done"
pause
exit /b 0
:failed
echo RETRANSLATE FAILED - see local\analysis\retranslate.log
echo failed> "%~dp0local\analysis\retranslate.done"
pause
exit /b 1
