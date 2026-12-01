$s8='I:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step8_BigN_Office_2026-12-01'
$py='C:\Users\hsmaz\HSMClusterBigN_venv\Scripts\python.exe'
$log="$s8\logs\jobS8.log"
function Step($argsLine, $name){
  Add-Content $log ("[{0}] START {1}" -f (Get-Date -f HH:mm:ss),$name) -Encoding ASCII
  cmd /c "`"$py`" `"$s8\scripts\run_bign.py`" $argsLine >> `"$s8\logs\S8_$name.log`" 2>&1"
  Add-Content $log ("[{0}] END {1} rc={2}" -f (Get-Date -f HH:mm:ss),$name,$LASTEXITCODE) -Encoding ASCII
}
foreach($N in 1000000,5000000,7000000,10000000,20000000,30000000,35000000){ Step "gen $N 20261201" "gen_N$N" }
Step "hsm 1000000 100 0-2" "hsm_N1000000_C100"
Step "hsm 5000000 100 0-4" "hsm_N5000000_C100"
Step "km 5000000 100 lloyd 0-4" "lloyd_N5000000_C100"
Step "km 5000000 100 kpp 0-4" "kpp_N5000000_C100"
Step "hsm 7000000 100 0-4" "hsm_N7000000_C100"
Step "km 7000000 100 lloyd 0-4" "lloyd_N7000000_C100"
Step "km 7000000 100 kpp 0-4" "kpp_N7000000_C100"
Step "hsm 10000000 100 0-2" "hsm_N10000000_C100"
Step "hsm 20000000 100 0-2" "hsm_N20000000_C100"
Step "hsm 30000000 100 0-2" "hsm_N30000000_C100"
Step "hsm 35000000 100 0-2" "hsm_N35000000_C100"
Step "hsm 35000000 50 0-0" "hsm_N35000000_C50"
Add-Content $log ("[{0}] ALLDONE" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
