@echo off
setlocal
pushd "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install.ps1" %*
set "ret=%ERRORLEVEL%"
if "%~1"=="" pause
popd
exit /b %ret%
