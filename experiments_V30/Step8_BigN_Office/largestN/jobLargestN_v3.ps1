# v3 (10:30 IST, user change): waits for Step8 v2 runner (PID 30264); re-validates the chunked exe on 1M; runs 130M then 400M (peak < 55 GB);
# mirrors to D:\...\HSM_Cluster_Step8_BigN_Office_2026-12-01\largestN (new files only). Nothing touches I:.
$w='C:\Users\hsmaz\HSMClusterStep8_work'; $L="$w\largestN"
$s8='D:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step8_BigN_Office_2026-12-01'
$py='C:\Users\hsmaz\HSMClusterBigN_venv\Scripts\python.exe'; $jl="$L\logs\largestN_job.log"
while(Get-Process -Id 30264 -ErrorAction SilentlyContinue){ Start-Sleep 60 }
Add-Content $jl ("[{0}] Step8 finished; re-validating chunked exe on 1M" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
$v="$L\validate_1M_postStep8"; New-Item -ItemType Directory $v -ErrorAction SilentlyContinue | Out-Null
$p=Start-Process "$L\exe_chunked\MazCluster.exe" -ArgumentList "--points","$w\data\uniform_N1000000_seed20261201_xy.bin","100","0",$v,"chunked_N1000000_s0","deterministic" -PassThru -Wait
$o="$w\runs\N1000000_C0100\N1000000_C0100_hsm2mar_s0"
$same = ((Get-FileHash "${o}_assign.bin").Hash -eq (Get-FileHash "$v\chunked_N1000000_s0_assign.bin").Hash) -and ((Get-FileHash "${o}_heads.csv").Hash -eq (Get-FileHash "$v\chunked_N1000000_s0_heads.csv").Hash)
Add-Content $jl ("[{0}] validation rc={1} identical={2}" -f (Get-Date -f HH:mm:ss),$p.ExitCode,$same) -Encoding ASCII
if($same){
  $env:START_GB_PER_M='0.13'
  cmd /c "`"$py`" `"$L\largestN.py`" 130000000 400000000 >> `"$L\logs\largestN.log`" 2>&1"
  Add-Content $jl ("[{0}] largestN finished rc={1}" -f (Get-Date -f HH:mm:ss),$LASTEXITCODE) -Encoding ASCII
} else { Add-Content $jl "VALIDATION FAILED - largestN not run" -Encoding ASCII }
$d="$s8\largestN"; New-Item -ItemType Directory $d,"$d\results","$d\logs","$d\heads_meta","$d\exe_chunked","$d\validate_1M" -ErrorAction SilentlyContinue | Out-Null
function CopyNew($src,$dst){ foreach($f in Get-ChildItem $src -File -ErrorAction SilentlyContinue){ if(-not (Test-Path "$dst\$($f.Name)")){ Copy-Item $f.FullName "$dst\" } } }
CopyNew "$L\results" "$d\results"; CopyNew "$L\logs" "$d\logs"; CopyNew "$L\exe_chunked" "$d\exe_chunked"
foreach($f in Get-ChildItem "$L\runs" -Recurse -File -Include *_heads.csv,*_meta.txt){ if(-not (Test-Path "$d\heads_meta\$($f.Name)")){ Copy-Item $f.FullName "$d\heads_meta\" } }
foreach($f in Get-ChildItem "$L\validate_1M","$L\validate_1M_postStep8" -File -Include *_meta.txt,*_heads.csv,validation.txt -Recurse){ $t="$d\validate_1M\$($f.Directory.Name)_$($f.Name)"; if(-not (Test-Path $t)){ Copy-Item $f.FullName $t } }
foreach($f in 'largestN.py','jobLargestN_v3.ps1'){ if(-not (Test-Path "$d\$f")){ Copy-Item "$L\$f" "$d\" } }
if(-not (Test-Path "$d\exe_chunked\HeadlessPoints2Mar_CHUNKED.cs.txt")){ Copy-Item "$w\wrapper_chunked_src\MazCluster\HeadlessPoints2Mar.cs" "$d\exe_chunked\HeadlessPoints2Mar_CHUNKED.cs.txt" }
Add-Content $jl ("[{0}] mirrored to D:" -f (Get-Date -f HH:mm:ss)) -Encoding ASCII
