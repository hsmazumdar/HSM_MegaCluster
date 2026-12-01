$s6='G:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step6_NonUniform_2026-11-30'
$env:SCIKIT_LEARN_DATA="$s6\data\sklearn_data"
Add-Content "$s6\logs\chainA6.log" ("[{0}] chain started, waiting for A5 PID 8932" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
while(Get-Process -Id 8932 -ErrorAction SilentlyContinue){ Start-Sleep 30 }
Add-Content "$s6\logs\chainA6.log" ("[{0}] A5 ended; starting jobA6.ps1" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
& powershell -NoProfile -ExecutionPolicy Bypass -File "$s6\scripts\jobA6.ps1"
Add-Content "$s6\logs\chainA6.log" ("[{0}] jobA6.ps1 finished (it runs aggregate_a6.py last)" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
