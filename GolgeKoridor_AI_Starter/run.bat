@echo off
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File ".\scripts\launch_demo.ps1"
if errorlevel 1 pause
