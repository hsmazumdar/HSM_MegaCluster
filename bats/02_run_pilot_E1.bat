@echo off
setlocal
cd /d "%~dp0\.."
echo Pilot baselines (may take several minutes)...
python run_experiments_pilot.py
echo Done. See results\
