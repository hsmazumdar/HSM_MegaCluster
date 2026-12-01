HSM-Cluster Step 4 (todo A4): 1M points at C=200 and C=500 on the i9 (office 64 GB PC not used)
Written 30 Nov 2026, 23:55 IST, on i9Win10 (i9-10900K, 20 threads, 32 GB). Everything in this folder is NEW.
A2, the A3 folder (except reading its exe), the code archive and D:\ were not modified.

1. POINTS: the SAME 1,000,000 points as A2/A3, read-only:
   ..\HSM_Cluster_Step2_Honeycomb_2026-11-30\runs\points_N1000000_seed20260217_W1777_H1011_ns3.bin
   (17 Feb GenerateNodes, seed 20260217, canvas 1777 x 1011, 3x3 grid, node size 3). No N larger than 1M was run.
   C=1000 was NOT redone; it is in the A3 tables (HSM_Cluster_Step3_Baselines_2026-11-30\results\metrics_all_baselines_225918.csv).

2. METHODS (10 starts each, seeds 0-9)
   hsm   = 17 Feb 2026 2D Cluster.cs, unchanged, headless points mode built in A3:
           ..\HSM_Cluster_Step3_Baselines_2026-11-30\ClusterHsmCs2D_step3\MazCluster\bin\Release\MazCluster.exe
           SHA256 CCB0C9301654EC55BFB02D6F77B31A3660FAE2F8862E09D8CEDDDF30486CCF68 (used read-only). The seed only
           changes the random reference point for the first head. This is NOT the 2 Mar 2026 paper build (see README_method_A1.txt).
   kpp   = sklearn 1.9.1 KMeans(init='k-means++', n_init=1, algorithm='lloyd', max_iter=300, tol=1e-4, random_state=seed)
   lloyd = the same with init='random'
   Generators for the Voronoi metrics: HSM final heads; k-means final means.

3. METRICS: A2 honeycomb_metrics.py unchanged (SHA256 0E91F3BD70F46E733758BDF4C1F5D8FDF95D1121775EC280E2745F37BCF5D6E8).
   Box [7.5,1769.5] x [7.5,1003.5]; interior cell = every Voronoi vertex inside the box. frac6 = share of interior cells
   with 6 neighbours (perfect hexagonal lattice 1.0; random centres about 0.28-0.30 from A2). area CV = std/mean of the
   interior Voronoi cell areas. size CV = std/mean of the point counts over all clusters. SSE = sum of squared distances to the cluster mean.
   mismatch = points whose nearest generator is not their own cluster (HSM keeps the assignment made with the previous heads).

4. RESULTS (results\metrics_all_baselines.csv and results\all_starts_combined.csv, written 23:50 IST; per-start CSVs results\1M_C0*_*.csv)
   C    method n   interior  frac6 mean±sd (min-max)   area CV  psi6   size CV mean±sd  size/(N/C) range  SSE mean (best)       mismatch max  fit s mean (min-max)
   200  hsm    10  148       0.664±0.040 (0.628-0.736)  0.0519  0.603  0.0501±0.0012     0.843-1.146      1.4437e9 (1.4419e9)   0             31.3 (30.6-32.3)
   200  kpp    10  147       0.702±0.039 (0.655-0.770)  0.0642  0.662  0.0679±0.0050     0.748-1.234      1.4424e9 (1.4380e9)   0             31.1 (27.8-36.0)
   200  lloyd  10  148       0.726±0.047 (0.671-0.834)  0.0765  0.687  0.0834±0.0127     0.715-1.323      1.4460e9 (1.4406e9)   0             25.0 (18.9-30.1)
   500  hsm    10  414       0.726±0.031 (0.689-0.773)  0.0428  0.606  0.0451±0.0014     0.811-1.149      5.7642e8 (5.7459e8)   120 (mean 48) 76.8 (74.7-79.2)
   500  kpp    10  414       0.717±0.020 (0.681-0.739)  0.0648  0.673  0.0706±0.0042     0.714-1.312      5.7377e8 (5.7268e8)   0             80.1 (74.7-86.3)
   500  lloyd  10  416       0.716±0.019 (0.683-0.743)  0.0867  0.671  0.0943±0.0101     0.645-1.480      5.7658e8 (5.7365e8)   0             56.9 (46.3-69.6)
   Fit times are wall-clock for one start, run one at a time (sklearn multithreaded, HSM multithreaded C#). Indicative only.

5. FINDING
   Same pattern as A3 at C=100/250/1000: HSM gives more even sizes and cell areas than k-means++ and Lloyd
   (size CV 0.050 / 0.045 against 0.068 / 0.071 and 0.083 / 0.094; area CV 0.052 / 0.043 against 0.064 / 0.065 and 0.077 / 0.087),
   but NOT equal counts (0.81-1.15 x N/C) and NOT a clearer honeycomb: frac6 is lower at C=200 (0.664 vs 0.702 / 0.726)
   and equal within one sd at C=500 (0.726 vs 0.717 / 0.716). Mean psi6 is lower for HSM at both C.
   SSE: HSM is +0.09% (C=200) and +0.46% (C=500) above k-means++ means. Time per start is similar to k-means++.

6. FILES
   scripts\run_baselines_A4.py (A3 runner copy; only EXE and ROOT differ), honeycomb_metrics.py, aggregate_final.py,
   plot_voronoi.py (copied from A3, not used yet), jobA4.ps1 (the background job). logs\jobA4.log (22:59:12 - 23:50:12 IST;
   PowerShell mixed text encodings in this log; the result CSVs are authoritative).
   runs\1M_C0200\, runs\1M_C0500\: per-start assignments (HSM *_assign.bin int32 Pass2+Pass3, *_heads.csv, *_meta.txt;
   k-means *_labels.npy, *_centers.csv). 140 files.
   SHA256: run_baselines_A4.py 5FF11C216E0D9C58485568F24E7996665DD6D2408B9B9345A367E6500B70984B
           aggregate_final.py  2C0BDE1F8E71B487F2D5AD14C499D7430EC4420E6553455EBD2D1559B4FA4DFC
           jobA4.ps1           89D4D79E97B439F3B1731453A32B5A1CC134C821B507E8B2EB514F4C001DF994

7. SKIPPED: C=1000 (done in A3), N > 1M, BBD at 1M (does not scale; 100k already takes ~13 min per start), Voronoi figures for C=200/500.
