@echo off
title MDE.tv Cable Box
if exist "%~dp0runtime\python.exe" (
  "%~dp0runtime\python.exe" "%~dp0cablebox.py" %*
) else (
  py "%~dp0cablebox.py" %*
)
if errorlevel 1 pause
