@echo off
setlocal
cd /d "%~dp0\.."
echo Full E1-E4 pack (longer runtime)...
python run_experiments.py
echo Done. See results\E1_baselines ... E4_sensitivity
