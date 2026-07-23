@echo off
setlocal
cd /d "%~dp0\.."
echo === HSM_MegaCluster environment check ===
python --version || (echo Python not found on PATH & exit /b 1)
python -c "import numpy,sklearn,matplotlib,pandas; print('Python packages OK')" || (
  echo Missing packages. Run: pip install -r requirements.txt
  exit /b 1
)
if exist MazCluster.exe (echo MazCluster.exe: FOUND) else (echo MazCluster.exe: MISSING)
echo Done.
