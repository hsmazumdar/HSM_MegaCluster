$s5='G:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step5_3D_2026-11-30'
$py='C:\Users\Admin\HSMClusterStep3_venv\Scripts\python.exe'
$log="$s5\logs\jobA5.log"
function Step($argsLine, $name){
  Add-Content $log ("[{0}] START {1}" -f (Get-Date -f HH:mm:ss),$name) -Encoding ASCII
  cmd /c "`"$py`" $argsLine >> `"$s5\logs\jobA5_$name.log`" 2>&1"
  Add-Content $log ("[{0}] END {1} rc={2}" -f (Get-Date -f HH:mm:ss),$name,$LASTEXITCODE) -Encoding ASCII
}
foreach($C in 100,1000){
  foreach($m in 'hsm','kpp','lloyd'){ Step "`"$s5\scripts\run_3d.py`" $C $m 0-9" ("C{0}_{1}" -f $C,$m) }
  foreach($m in 'hsm','kpp','lloyd'){ Step "`"$s5\scripts\plot3d.py`" $C $m 0 `"$s5\figures\3D_N1M_C$C`_$m`_s0`"" ("plot_C{0}_{1}" -f $C,$m) }
}
Add-Content $log ("[{0}] ALLDONE" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
