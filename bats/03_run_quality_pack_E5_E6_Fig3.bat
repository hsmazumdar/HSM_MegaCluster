@echo off
setlocal
cd /d "%~dp0\.."
echo Regenerating Figure 3 + E5 ablation + E6 California Housing...
python run_quality_pack.py
echo Done. See results\E5_ablation results\E6_real_data results\figures
