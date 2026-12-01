HSM-Cluster Step 7 (todo A7): is the capacity / balance claim measured? (short, measurement only)
Written 1 Dec 2026 on i9Win10. New folder. Nothing in Cluster23072026\, A2, A3, the archive or D:\ was modified (read only).
No Nmin/Nmax prototype was built (not attempted tonight). Nothing here is the paper method changed.

1. WHAT WAS MEASURED
   scripts\a7_existing_outputs.py read the 2 Mar 2026 paper-code outputs (written 3 Mar 2026):
   ..\Cluster23072026\MegaClusterTest-Ok\results\results_n*.csv (NodeID,X,Y,ClusterID; uniform points, 2 Mar MazCluster.exe).
   For each file: cluster sizes; clusters outside [floor(0.95 N/C), ceil(1.05 N/C)] (the same +-5% bounds as the
   GitHub repo cluster_metrics / E1 "CapacityViolationCount"); +-10% count; and a radius check (radius = farthest member
   from the cluster MEAN, share of clusters with radius > 1.2 x mean radius). The C# code measures radius from the head node,
   which is not stored in these files, so the radius column is an approximation of the C# check.
   Output: results\A7_2Mar_existing_outputs_capacity.csv ; log logs\a7_existing_outputs.log.

2. RESULTS (from that CSV)
   file                         N        C    size/(N/C)       size CV  outside +-5%   outside +-10%  radius>1.2*mean
   results_n1000_c100.csv       1000     100  0.300-1.500      0.246    57/100         57/100         0.15
   results_n2000_c100.csv       2000     100  0.500-1.400      0.180    70/100         55/100         0.07
   results_n5000_c100.csv       5000     100  0.680-1.380      0.152    64/100         45/100         0.01
   results_n10000_c100.csv      10000    100  0.770-1.190      0.089    52/100         20/100         0.04
   results_n20000_c100.csv      20000    100  0.800-1.205      0.077    51/100         17/100         0.02
   results_n50000_c100.csv      50000    100  0.854-1.210      0.068    47/100         15/100         0.00
   results_n100000_c100.csv     100000   100  0.819-1.142      0.058    34/100         10/100         0.00
   results_n200000_c100.csv     200000   100  0.862-1.153      0.064    46/100         14/100         0.00
   results_n500000_c100.csv     500000   100  0.875-1.147      0.054    34/100          5/100         0.00
   results_n1000000_c100.csv    1000000  100  0.833-1.131      0.060    46/100          6/100         0.00
   results_n2000000_c100.csv    2000000  100  0.842-1.157      0.058    28/100         14/100         0.00
   results_n1000000_k10..k500   1000000  50   0.842-1.129      0.058-0.064  19-23/50   4-7/50         0.00
   (the six k* files all contain C=50 clusters; "k" in their names is not the cluster count.)
   The 2 Mar logs (results\performance_log.txt, k_effect_log.txt) report "ViolationRate: 0.0%" for these same runs
   (2.0% at N=1000). That figure is the C# radius check (cluster radius above 1.2 x average radius), not a size check.

3. FINDING
   The C# "0.0% violation" figure is a radius check. On the same outputs, 28-70% of clusters are outside +-5% of N/C
   (28-46% at N >= 100k, C=100; 19-23 of 50 at 1M, C=50), and sizes span about 0.82-1.16 x N/C at N >= 100k.
   This agrees with the GitHub E1 numbers (C# HSM +-5% violations 27 / 22 / 19 of 50 at N = 10k / 100k / 1M, C=50,
   results\E1_baselines\raw_runs.csv). The paper code does not enforce Nmin/Nmax capacity; it should not be described
   as capacity-constrained. Only the separate HSM-Python (repo) has Nmin/Nmax (see Step 6).

4. SKIPPED: re-running the 2 Mar exe at 100k/1M C=50 several times (Step 6 already runs the 2 Mar code on new points),
   and an Nmin/Nmax Pass 3 prototype (not done; would need a separate copy and is not the paper method).
