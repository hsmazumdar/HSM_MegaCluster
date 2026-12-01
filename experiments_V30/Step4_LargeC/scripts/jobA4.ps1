$s4='G:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step4_LargeC_2026-11-30'
$py='C:\Users\Admin\HSMClusterStep3_venv\Scripts\python.exe'
$log="$s4\logs\jobA4.log"
foreach($C in 200,500){ foreach($m in 'hsm','kpp','lloyd'){
  Add-Content $log ("[{0}] START 1M {1} {2} 0-9" -f (Get-Date -f HH:mm:ss),$C,$m)
  & $py "$s4\scripts\run_baselines_A4.py" 1M $C $m 0-9 *>> $log
  Add-Content $log ("[{0}] END 1M {1} {2} 0-9 rc={3}" -f (Get-Date -f HH:mm:ss),$C,$m,$LASTEXITCODE)
}}
Add-Content $log ("[{0}] ALLDONE" -f (Get-Date -f HH:mm:ss))
