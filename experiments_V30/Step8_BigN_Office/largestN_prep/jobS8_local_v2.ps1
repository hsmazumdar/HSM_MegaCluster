# v2 runner (10:26 IST): replaces jobS8_local.ps1 (PID 13380 stopped; its running child step hsm 20M continues). Sync target is now D: (user change 10:25); nothing touches I:.
$w='C:\Users\hsmaz\HSMClusterStep8_work'
$s8='D:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step8_BigN_Office_2026-12-01'
$py='C:\Users\hsmaz\HSMClusterBigN_venv\Scripts\python.exe'
$log="$w\logs\jobS8.log"
function Sync(){
  New-Item -ItemType Directory "$s8\results","$s8\logs" -ErrorAction SilentlyContinue | Out-Null
  Get-ChildItem "$w\results" -File | ?{ $_.Extension -ne '.partial' } | %{ if(-not (Test-Path "$s8\results\$($_.Name)")){ Copy-Item $_.FullName "$s8\results\" } }
}
function Step($argsLine, $name){
  Add-Content $log ("[{0}] START {1}" -f (Get-Date -f HH:mm:ss),$name) -Encoding ASCII
  cmd /c "`"$py`" `"$w\scripts\run_bign.py`" $argsLine >> `"$w\logs\S8_$name.log`" 2>&1"
  Add-Content $log ("[{0}] END {1} rc={2}" -f (Get-Date -f HH:mm:ss),$name,$LASTEXITCODE) -Encoding ASCII
  Sync
}
Add-Content $log ("[{0}] v2 runner started; waiting for running step hsm_N20000000_C100 (cmd PID 30472)" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
while(Get-Process -Id 30472 -ErrorAction SilentlyContinue){ Start-Sleep 15 }
$ok = Test-Path "$w\results\N20000000_C0100_hsm2mar_s0-2.csv"
Add-Content $log ("[{0}] END hsm_N20000000_C100 (observed by v2) csv_complete={1}" -f (Get-Date -f HH:mm:ss),$ok) -Encoding ASCII
Sync
Step "hsm 30000000 100 0-2" "hsm_N30000000_C100"
Step "hsm 35000000 100 0-2" "hsm_N35000000_C100"
Step "hsm 35000000 50 0-0" "hsm_N35000000_C50"
Add-Content $log ("[{0}] ALLDONE" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
$ld="$s8\logs\fromC_final_$(Get-Date -f yyyyMMdd_HHmm)"; New-Item -ItemType Directory $ld | Out-Null; Copy-Item "$w\logs\*" $ld
