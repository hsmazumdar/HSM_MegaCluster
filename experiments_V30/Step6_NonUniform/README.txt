HSM-Cluster Step 6 (todo A6): non-uniform 2D data (Gaussian mixture + real spatial points)
Written 1 Dec 2026, 02:45 IST, on i9Win10. Everything in this folder is NEW. A2, A3, the archive, D:\ and the GitHub repo were not
modified; nothing was pushed. All runs rc=0 (logs\jobA6.log, 02:24:07 - 02:35:24 IST, started by logs\chainA6.log after A5 ended).

1. CODE
   hsm2mar = the 2 Mar 2026 paper 2D code. MegaClusterHsm_2Mar_copy\ is a copy of Cluster23072026\MegaClusterTest-Ok\MegaClusterHsm\.
     Cluster.cs SHA256 0C08BAD6870E2A6DA7EB4F469D9A76D638244F319C462EA4EDDBF4304892716D = original (unchanged).
     Added HeadlessPoints2Mar.cs (3539E002...CF55) and 2 lines in Program.cs (original kept as Program.cs.original.txt, 7148E1A1...C075C84;
     MazCluster.csproj.original.txt kept). New mode: MazCluster.exe --points <xy float64 file> <C> <seed> <outDir> <tag> deterministic.
     It loads the points as float32 (as the original headless mode), sets _rnd = new Random(seed), and calls the ORIGINAL
     ClusterOptimize(init_mode, "", posX, posY) (Pass 2 + Pass 3). init_mode = deterministic, as in the repo E1 C# rows.
     Build: bin\Release\MazCluster.exe SHA256 E52D0E24EAC1020240B724E0C1AB2BC8AEC8A3CF2E0C8715B6F491B4728ADF7F. The code is scale-free
     (no grid / canvas constant in Pass 2-3), so raw coordinates were used.
   hsmpy   = the GitHub repo's HSM-Python (hsmazumdar/HSM_MegaCluster, commit 9333401, python/run_experiments.py, copied to repo_copy\python\):
     KNN candidate graph + farthest-point seeds + capacity assignment with Nmin/Nmax = (1 -+ 0.05) N/C + local refinement
     (K=40, w=400, rho=0.05). This is a DIFFERENT algorithm from the C# code; it is the one behind the repo's E5/E6.
   kpp / lloyd = sklearn 1.9.1 KMeans(init='k-means++' | 'random', n_init=1, algorithm='lloyd', max_iter=300, tol=1e-4, random_state=seed).
   Seeds 0-9 (HSM-Python on gmm100k: seeds 0-2 only, 36 s per start). Metrics = repo cluster_metrics (SSE to cluster means,
   size CV, BalanceError = max|size - N/C|/(N/C), outside +-5% = sizes outside [floor(0.95 N/C), ceil(1.05 N/C)]).
   Driver scripts\run_a6.py (67BD38CB...5555), scripts\aggregate_a6.py, scripts\jobA6.ps1, scripts\chainA6.ps1.

2. DATA (data\)
   gmm15k / gmm100k / gmm1M = repo make_gmm(n, 2, 50, seed=42): 50 Gaussian centres ~ N(0, 3^2) in 2D, sd 0.7 (E5 / E1 generator).
   calif = California Housing block groups, longitude/latitude only (N = 20,640, raw degrees), from sklearn fetch_california_housing.
     Source: R. Kelley Pace and Ronald Barry, "Sparse spatial autoregressions", Statistics & Probability Letters 33 (1997) 291-297.

3. RESULTS (results\A6_summary.csv, per-start CSVs results\<data>_C<C>_<method>_s*.csv, labels in runs\)
   data     C    method   n   SSE mean        size CV       size/(N/C)    outside +-5% (of C)  BalanceError  fit s
   gmm15k   50   hsm2mar  10  4356.6          0.201+-0.011  0.593-1.397   40.1 (36-43)         0.398         0.15
   gmm15k   50   hsmpy    10  5169.0          0.109+-0.034  0.110-1.050    1.6 (1-2)           0.593         4.28
   gmm15k   50   kpp      10  4142.6          0.339+-0.016  0.400-1.863   44.6 (41-46)         0.709         0.09
   gmm15k   50   lloyd    10  4161.4          0.286+-0.018  0.353-1.663   43.9 (42-46)         0.602         0.12
   gmm100k  50   hsm2mar  10  28035           0.241+-0.006  0.528-1.494   42.8 (41-45)         0.470         1.03
   gmm100k  50   hsmpy     3  34976           0.136+-0.023  0.088-1.050    2.0                 0.754         35.8
   gmm100k  50   kpp      10  27441           0.336+-0.009  0.332-1.837   46.3 (44-49)         0.714         0.71
   gmm100k  50   lloyd    10  27637           0.295+-0.020  0.385-1.754   45.4 (43-47)         0.607         0.67
   gmm1M    50   hsm2mar  10  2.7658e5        0.283+-0.006  0.387-1.586   45.1 (42-47)         0.604         12.1
   gmm1M    50   kpp      10  2.7611e5        0.319+-0.023  0.322-1.839   45.8 (43-48)         0.679         8.4
   gmm1M    50   lloyd    10  2.7735e5        0.289+-0.015  0.437-1.680   44.8 (41-49)         0.602         8.7
   calif    20   hsm2mar  10  2556.0          0.623+-0.002  0.144-2.504   19.6 (19-20)         1.431         0.12
   calif    20   hsmpy    10  8863.5          0.064+-0.045  0.143-1.050    0.4 (0-1)           0.154         4.13
   calif    20   kpp      10  2116.4          1.034+-0.150  0.057-6.570   19.0 (18-20)         3.178         0.03
   calif    20   lloyd    10  2581.8          0.752+-0.058  0.129-4.012   18.6 (18-19)         1.972         0.03
   calif    100  hsm2mar  10  609.7           0.390+-0.003  0.141-2.359   86.8 (85-88)         1.328         0.31
   calif    100  hsmpy    10  2673.6          0.165+-0.018  0.034-1.051    4.3 (4-5)           0.906         6.96
   calif    100  kpp      10  290.0           0.998+-0.053  0.015-5.121   98.2 (97-100)        3.326         0.10
   calif    100  lloyd    10  522.9           0.617+-0.045  0.024-5.717   91.6 (87-94)         2.763         0.10
   (calif SSE in squared degrees.) HSM-Python at 1M was not run (the repo also has no 1M HSM-Python result).

4. REPO E5 / E6 RE-RUN (repo_copy\python\results\E5_ablation\, E6_real_data\; log logs\jobA6_repo_E5_E6_rerun.log)
   Re-ran run_quality_pack.run_e5_ablation() and run_e6_california() unchanged in the copy. Balance errors reproduce the published
   raw_runs.csv (published copies in published_github_results\): E5 HSM-Full 0.367, NoCapacity 1.120, RandomSeeding 0.687,
   NoRefinement 0.997; E6 (8-D standardised, C=20) HSM-Python 0.050, k-means++ 1.394. Runtimes differ (machine).
   E6 normalised SSE: HSM-Python 4.12 vs k-means++ 1.47 (HSM-Python SSE about 2.8x k-means++).

5. WHERE THE METHOD WEAKENS (paper C# code, 2 Mar)
   - Clustered data: it does not balance. On the Gaussian mixture 80-90% of clusters are outside +-5% (40-45 of 50), sizes span
     0.39-1.59 x N/C at 1M; on California C=100, 85-88 of 100 are outside +-5% and sizes span 0.14-2.36 x N/C.
   - Its advantage over k-means shrinks as data get denser: size CV 0.201 vs kpp 0.339 at 15k, but 0.283 vs 0.319 / Lloyd 0.289 at 1M.
   - SSE is worse than k-means++: +5.2% (gmm15k), +2.2% (gmm100k), +0.2% (gmm1M), +21% (calif C=20), 2.1x (calif C=100).
   - It is still more even than k-means++ and Lloyd on California (size CV 0.39-0.62 vs 0.62-1.03) and fast (0.1-12 s).
   HSM-Python (repo, with Nmin/Nmax): keeps most clusters inside +-5% (0.4-4.3 violations) but at a high SSE cost
   (+25% gmm15k, +27% gmm100k, 4.2x calif C=20, 9.2x calif C=100 vs k-means++) and leaves a few tiny clusters
   (min size 0.03-0.14 x N/C), so it does not enforce Nmin either. It is about 20-35x slower than the C# code.
   Conclusion: neither version produces equal-count clusters on non-uniform data; the C# paper code gives moderately more even
   sizes than k-means with somewhat higher SSE; balance claims must be limited to near-uniform data.

6. SKIPPED: HSM-Python at 1M; HSM-Python gmm100k seeds 3-9; BBD on these data; figures.
