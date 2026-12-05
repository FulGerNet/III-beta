@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -STA -File "%~dp0setup\Setup.ps1"
if errorlevel 1 (
 echo.
 echo Beta III was not started. Read the error above / Leggi l'errore precedente.
 pause
)
