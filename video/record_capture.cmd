@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0record_capture.ps1" %*
