HSM_Cluster_Step8_BigN_Office_2026-12-01  --  README (FINAL, 01 Dec 2026 11:25 IST; from the draft)
==========================================================================================================
Purpose: revision-plan slots S1-S5 (HSM_Cluster_Revision_Plan_2026-12-01\Response_Plan): Big-N scaling with repeats (S1),
peak RAM (S2), timing (S3, see caveats), 5M/7M baselines Lloyd and k-means++ (S4), 35M hexagon/area/size metrics (S5).
All numbers come only from the result CSVs; this draft quotes none as final.

METHOD VERSION
- HSM = the paper's 2D code, 2 Mar 2026 MazCluster (Cluster.cs SHA256 0C08BAD6870E2A6DA7EB4F469D9A76D638244F319C462EA4EDDBF4304892716D,
  unchanged). Built in Step6 as a headless points-mode WinExe (HeadlessPoints2Mar.cs; source copy in
  MazCluster_2Mar_pointsmode\HeadlessPoints2Mar.cs.source.txt). MazCluster.exe SHA256
  E52D0E24EAC1020240B724E0C1AB2BC8AEC8A3CF2E0C8715B6F491B4728ADF7F (copied, not rebuilt: office PC has no modern MSBuild).
  Call: MazCluster.exe --points <xy float64> <C> <seed> <outDir> <tag> deterministic. Method label in CSVs: hsm2mar.
- Baselines: scikit-learn 1.9.1 KMeans, algorithm=lloyd, n_init=1, max_iter=300, tol=1e-4; init=random ("lloyd") or k-means++ ("kpp").
  BBD not run at 5M/7M: an earlier step measured about 773 s per start at N=100k, so it is not feasible at these N.
- Scripts: scripts\run_bign.py (SHA256 FE7965EADD4ED40F5CF92CCFE01FDFC499DAAF9861E9208B045FCA6A4540CD18),
  scripts\honeycomb_metrics.py (A2 version, SHA256 0E91F3BD70F46E733758BDF4C1F5D8FDF95D1121775EC280E2745F37BCF5D6E8),
  scripts\jobS8_local.ps1 (the job actually run), scripts\jobS8.ps1 (first launch, aborted - see below).

DATA / SEEDS
- Points: uniform on [0,1000]^2, float64, numpy default_rng(20261201), generated in 5M chunks; one file per N
  (1M, 5M, 7M, 10M, 20M, 30M, 35M): data\uniform_N<N>_seed20261201_xy.bin. Same point set for all methods and repeats at a given N.
- Repeat r uses algorithm seed r (HSM seed argument / KMeans random_state = r).
- Plan: 1M HSM r0-2; 5M and 7M HSM r0-4, Lloyd r0-4, kpp r0-4; 10M/20M/30M/35M HSM r0-2 (C=100); 35M HSM C=50 r0 (Fig. 2 setting).

MEASURES (per run, one CSV row)
- t_wall_s, t_clustering_s (HSM: C# internal timer from _meta.txt; k-means: fit time), t_load_points_s.
- peak_ws_gb / peak_commit_gb: psapi GetProcessMemoryInfo. HSM: the C# child process (exact per run).
  k-means: the Python process itself, cumulative over the call (includes the point array and earlier repeats; an upper bound).
- Sizes: min/max, min/max over N/C, size CV, number of clusters outside +-5% of N/C, empty clusters.
- SSE to cluster means; points nearer another cluster's generator (Voronoi mismatch);
  interior Voronoi metrics via honeycomb_metrics.summarize (frac6/5/7, mean neighbours, area CV, psi6; interior and deep-interior).

MACHINE
- Office PC DESKTOP-2HSKBJF, Intel i9-14900K (24 cores / 32 logical), 63.7 GB RAM, Windows; Python 3.12.10 venv
  C:\Users\hsmaz\HSMClusterBigN_venv (numpy 2.5.5, scipy 1.18.1, scikit-learn 1.9.1, psutil 7.2.2).
- sklearn KMeans uses all logical cores (OpenMP); the thread use of the 2 Mar C# code was spot-checked during a 7M run at 09:5x IST: about 1.3 cores busy over 10 s (MazCluster.exe), while _meta.txt reports threads=32 (processor count); thread use may differ by pass - not verified. sklearn clearly uses all cores, so HSM vs k-means timings are not core-for-core.

IMPORTANT NOTES / CAVEATS
1. I: contention -> working I/O on local C:. First launch (09:26 IST, jobS8.ps1, all I/O on I:) stalled: the I: USB SSD
   (SanDisk Portable SSD) was saturated by an unrelated, pre-existing Robocopy (started 30 Nov 16:08, not ours, untouched);
   the 5M points write sat at 0 bytes for minutes. Our job tree was stopped and relaunched at 09:37:46 IST (jobS8_local.ps1, PID 13380)
   with working folder C:\Users\hsmaz\HSMClusterStep8_work (local NVMe; data, runs, results, logs).
   Result CSVs are copied after each step to results\fromC\ (new files only); logs copied at the end to logs\fromC_final_<time>\.
   Leftovers of the aborted launch on I:: data\uniform_N1000000_seed20261201_xy.bin, data\uniform_N5000000_seed20261201_xy.bin.part (0 bytes),
   logs\jobS8.log, logs\S8_gen_N*.log. Not used for any result.
   Large files (points, assign.bin) stay on C:; copy them to I: later only if needed.
2. Timing conditions (S3). An unrelated IMMI R1_3 training job (about 30 Python workers, about 33% CPU) was running when the task started (09:15 IST)
   and was found finished by 09:44 IST; it ended on its own (not stopped by us). The earliest runs (1M HSM r0-2 and probably 5M HSM r0, 09:38-09:41 IST)
   may overlap it; later runs ran with CPU load about 10% or less, but the Robocopy was still active on I: (not used by the runs after relaunch).
   These are therefore NOT the clean idle re-timings asked for in S3; an idle re-time of 1M C=100/250/1000 is still open.
3. Paper Table 2 (2 Mar build, C=100) for comparison: 1M 23.77 s, 10M 298.0, 20M 503.1, 30M 764.4, 35M 884.7 s.



LOCATION CHANGE (user instruction 1 Dec 10:25 IST)
- The SSD (I:) was released at ~10:28 IST after a final copy + flush. Since then all Step8 output goes to this D: folder (copied from I:, 52 files,
  176,301,273 bytes, identical count/size). The job runner was swapped at 10:26 IST (jobS8_local_v2.ps1, PID 30264; the running 20M step continued).
- Working data (points, assign.bin) remain in C:\Users\hsmaz\HSMClusterStep8_work. New result CSVs: results\ (here); the earlier ones: results\fromC\.
- Note: the 1M chunked-loader validation (10:22:40-10:22:54 IST) overlapped 20M HSM rep 1 or 2; that rep's time may be slightly inflated.

RESULTS (from the per-run CSVs; C# HSM = 2 Mar code; t_clust = internal clustering time; peakWS = max over reps;
 k-means peakWS = whole Python process, cumulative; frac6/area_cv/psi6 = interior Voronoi cells, box [0,1000]^2)
         N    C method   reps t_clust_s mean+-sd peakWS_GB   sizeCV mean+-sd out+-5% mean+-sd frac6_int mean+-sd area_cv_int psi6_int
   1000000  100 hsm2mar     3        17.3 +- 0.7      0.17  0.0613 +- 0.0048      42.7 +- 4.9     0.679 +- 0.029      0.0592    0.575
   5000000  100 hsm2mar     5       83.1 +- 12.0      0.69  0.0589 +- 0.0019      34.4 +- 3.7     0.728 +- 0.089      0.0549    0.660
   5000000  100 kpp         5        20.0 +- 0.4      1.04  0.0652 +- 0.0042      42.0 +- 7.0     0.696 +- 0.046      0.0642    0.658
   5000000  100 lloyd       5         4.9 +- 0.8      0.48  0.0719 +- 0.0065      44.0 +- 6.4     0.782 +- 0.036      0.0627    0.721
   7000000  100 hsm2mar     5       102.5 +- 0.1      0.87  0.0633 +- 0.0038      43.6 +- 8.4     0.684 +- 0.078      0.0586    0.626
   7000000  100 kpp         5        28.1 +- 1.0      1.40  0.0682 +- 0.0080     42.8 +- 10.4     0.714 +- 0.053      0.0646    0.663
   7000000  100 lloyd       5         6.5 +- 1.4      0.62  0.0793 +- 0.0080      52.8 +- 8.3     0.706 +- 0.070      0.0707    0.678
  10000000  100 hsm2mar     3      178.5 +- 30.6      1.31  0.0571 +- 0.0021      33.7 +- 1.2     0.658 +- 0.070      0.0533    0.618
  20000000  100 hsm2mar     3      351.4 +- 52.2      2.54  0.0588 +- 0.0044      36.3 +- 4.0     0.670 +- 0.021      0.0544    0.614
  30000000  100 hsm2mar     3      479.0 +- 29.7      3.51  0.0585 +- 0.0040      34.3 +- 1.5     0.606 +- 0.043      0.0551    0.572
  35000000   50 hsm2mar     1              342.5      3.92            0.0648             21.0              0.769      0.0536    0.676
  35000000  100 hsm2mar     3      553.1 +- 11.5      4.43  0.0539 +- 0.0008      30.7 +- 4.0     0.737 +- 0.025      0.0510    0.667

Paper Table 2 (2 Mar build, C=100, single runs, other machine/points): 1M 23.77 s, 10M 298.0, 20M 503.1, 30M 764.4, 35M 884.7 s.
Lloyd/kpp: all reps converged on tol (n_iter < 300; see CSV n_iter). sklearn uses all 32 threads; HSM is mostly single-threaded (spot check) -> not core-for-core.
Largest-N claim test: see largestN\ (separate job; chunked-loader wrapper copy, validated identical on 1M).
CSV files: N1000000_C0100_hsm2mar_s0-2.csv, N5000000_C0100_hsm2mar_s0-4.csv, N5000000_C0100_kpp_s0-4.csv, N5000000_C0100_lloyd_s0-4.csv, N7000000_C0100_hsm2mar_s0-4.csv, N7000000_C0100_kpp_s0-4.csv, N7000000_C0100_lloyd_s0-4.csv, N10000000_C0100_hsm2mar_s0-2.csv, N20000000_C0100_hsm2mar_s0-2.csv, N30000000_C0100_hsm2mar_s0-2.csv, N35000000_C0050_hsm2mar_s0-0.csv, N35000000_C0100_hsm2mar_s0-2.csv
