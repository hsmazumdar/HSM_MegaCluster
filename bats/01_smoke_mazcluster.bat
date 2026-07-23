@echo off
setlocal
cd /d "%~dp0\.."
if not exist MazCluster.exe (
  echo MazCluster.exe not found. Build csharp\ClusterHsmCs.sln first or copy Release exe here.
  exit /b 1
)
if not exist results mkdir results
echo Running tiny smoke test N=2000 C=10 K=50 ...
MazCluster.exe --nodes 2000 --clusters 10 --k 50 --output results\smoke_n2000_c10.csv --logfile results\smoke_performance_log.txt
echo Smoke finished. See results\smoke_n2000_c10.csv
