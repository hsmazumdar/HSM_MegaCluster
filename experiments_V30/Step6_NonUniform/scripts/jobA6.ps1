$s6='G:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step6_NonUniform_2026-11-30'
$py='C:\Users\Admin\HSMClusterStep3_venv\Scripts\python.exe'
$log="$s6\logs\jobA6.log"
function Step($argsLine, $name, $wd){
  Add-Content $log ("[{0}] START {1}" -f (Get-Date -f HH:mm:ss),$name) -Encoding ASCII
  if($wd){ Push-Location $wd }
  cmd /c "`"$py`" $argsLine >> `"$s6\logs\jobA6_$name.log`" 2>&1"
  $rc=$LASTEXITCODE
  if($wd){ Pop-Location }
  Add-Content $log ("[{0}] END {1} rc={2}" -f (Get-Date -f HH:mm:ss),$name,$rc) -Encoding ASCII
}
$runs=@(@('gmm15k',50),@('calif',20),@('calif',100),@('gmm100k',50),@('gmm1M',50))
foreach($r in $runs){ foreach($m in 'hsm2mar','kpp','lloyd'){ Step "`"$s6\scripts\run_a6.py`" $($r[0]) $($r[1]) $m 0-9" ("{0}_C{1}_{2}" -f $r[0],$r[1],$m) $null } }
Step "`"$s6\scripts\run_a6.py`" gmm15k 50 hsmpy 0-9" "gmm15k_C50_hsmpy" $null
Step "`"$s6\scripts\run_a6.py`" calif 20 hsmpy 0-9" "calif_C20_hsmpy" $null
Step "`"$s6\scripts\run_a6.py`" calif 100 hsmpy 0-9" "calif_C100_hsmpy" $null
Step "`"$s6\scripts\run_a6.py`" gmm100k 50 hsmpy 0-2" "gmm100k_C50_hsmpy" $null
Step "-c `"import sys; sys.path.insert(0, r'$s6\repo_copy\python'); import run_quality_pack as q; q.run_e5_ablation(); q.run_e6_california()`"" "repo_E5_E6_rerun" $null
Step "`"$s6\scripts\aggregate_a6.py`"" "aggregate" $null
Add-Content $log ("[{0}] ALLDONE" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
