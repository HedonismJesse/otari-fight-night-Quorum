@echo off
cd /d C:\Users\jesse\Documents\PythonDev\otari-fight-night
set PYTHONUTF8=1
set AI_HUB_GPU_DIRECT=1
echo Fight capture terminal — leave this window visible and maximized.
echo.
uv run fight.py
echo.
echo FIGHT FINISHED — you may close this window after the recorder stops.
pause
