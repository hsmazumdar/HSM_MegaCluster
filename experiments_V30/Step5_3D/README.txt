HSM-Cluster Step 5 (todo A5): a real 3D run of ClusterHsmCs3Df (in a COPY) vs 3D Lloyd and k-means++
Written 1 Dec 2026, 02:30 IST, on i9Win10 (i9-10900K, 20 threads, 32 GB). Everything in this folder is NEW.
A2, A3, the code archive and D:\ were not modified.

0. STATUS: FINISHED. Background job scripts\jobA5.ps1 (PowerShell PID 8932) ran 23:52:31 (30 Nov) - 02:23:50 IST (1 Dec); log logs\jobA5.log,
   per-step logs logs\jobA5_<step>.log. FINAL summary: results\A5_summary_3D_022444.csv (02:24:44, all 60 starts).
   results\A5_summary_3D.csv (00:45:42) is an INTERIM file written while the job was running: it holds only C=100 (all methods)
   and C=1000 HSM. Do not use it; use A5_summary_3D_022444.csv.

1. CODE (copy only; original byte-identical)
   ClusterHsmCs3Df_copy\MazCluster\  copy of the archive ClusterHsmCs3Df project (16 Feb 2026 3D code).
   Cluster.cs SHA256 389625E03A3270C81BB32A9663FC9EE5112E850ABAFA5EDE666CB7680ED06426 = the archive file (unchanged).
   Added: HeadlessRun3D.cs (548FB8E7...DF92) and a new Program.cs (742C2FD1...C1A2) with two command-line modes; the original
   Program.cs and MazCluster.csproj are kept as Program.cs.original.txt and MazCluster.csproj.original.txt. OutputType changed to Exe.
   Build (VS2022 MSBuild, Release x64): bin\Release\Menu.exe SHA256 56EA702A706285DC8CA368B643D1FE09767F052C4658CDC3D5A8E77BA8B000B8.
     Menu.exe gen <N> <C> <seed> <W> <H> <nodeSize> <outDir> <tag>   original GenerateNodes (3D) + Pass 2 + Pass 3
     Menu.exe points <xyz.bin> <C> <seed> <outDir> <tag>             original Pass 2 + Pass 3 on a points file
   The seed feeds the original Random; it only changes the random reference point that picks the first head, so 10 seeds gave
   6 distinct HSM results at each C.

2. POINTS: runs\N1000000_gen_seed20261201_points_xyz.bin (1,000,000 points, float64 x,y,z), made by 'gen' with the original 3D
   GenerateNodes: seed 20261201, canvas 1000 x 1000, node size 5 (x,y in [8.5, 991.5], z in [6, 994]). The gen run itself
   (C=100) took 0.20 s to generate, 13.05 s Pass 2, 1.26 s Pass 3 (runs\N1000000_gen_seed20261201_meta.txt).
   Smoke tests first: runs_smoketest\ (N=10,000 C=8: 0.069 s; N=100,000 C=100: 1.23 s).

3. RUNS: N = 1,000,000, C = 100 and C = 1000, seeds 0-9, three methods:
   hsm   = Menu.exe points (Pass 2 + Pass 3 of the 3D code, unchanged).
           C=100 is the 3D GUI limit. C=1000 is ABOVE the GUI cap of 100 (headless call only); label it as such.
   kpp   = sklearn 1.9.1 KMeans(init='k-means++', n_init=1, algorithm='lloyd', max_iter=300, tol=1e-4, random_state=seed)
   lloyd = the same with init='random'
   Command: <venv python> scripts\run_3d.py <C> <hsm|kpp|lloyd> 0-9   (outputs runs\C0100, runs\C1000, results\3D_N1000000_C*_s0-9.csv)

4. 3D METRIC (scripts\honeycomb3d.py, 5DA8EC69...3DE7)
   3D Voronoi diagram of the generators (HSM final heads; k-means final means), box [8.5,991.5]^2 x [6,994].
   Interior cell = bounded cell with every vertex inside the box. faces = number of Voronoi neighbours (cell faces).
   A regular 3D honeycomb of equal cells (body-centred cubic -> truncated octahedra) has 14 faces on every cell.
   LATTICE CHECK (BCC lattice through the same code): 14-face share 0.919, faces 13.91 +- 0.30, volume CV 0.006
     (not exactly 1.0 / 0 because qhull splits some degenerate vertices; treat ~0.92 as the "perfect" value).
   RANDOM-CENTRE REFERENCE (uniform random generators, 10 draws, same box):
     C=100:  14-face share 0.133, faces 14.25 +- 2.96, volume CV 0.379 (about 24 interior cells)
     C=1000: 14-face share 0.122, faces 15.08 +- 3.30, volume CV 0.432 (about 543 interior cells)
   size CV = std/mean of point counts (all clusters); outside +-5% = clusters with size outside [floor(0.95 N/C), ceil(1.05 N/C)].

5. RESULTS (results\A5_summary_3D_022444.csv; means over 10 starts; faces = mean and mean within-run sd)
   C     method  interior  faces mean +- sd  14-face share   volume CV  size CV          size/(N/C)    outside +-5%     SSE mean (best)        fit s mean (min-max)
   100   hsm     17        14.82 +- 1.58     0.172 +- 0.095  0.066      0.0781+-0.0031   0.776-1.215   55% (46-62)      1.1310e10 (1.1288e10)   14.2 (13.8-15.0)
   100   kpp     21        14.31 +- 1.08     0.364 +- 0.125  0.050      0.0723+-0.0022   0.786-1.264   48% (42-53)      1.1130e10 (1.1107e10)   25.8 (19.5-34.5)
   100   lloyd   21        14.11 +- 1.19     0.272 +- 0.047  0.052      0.0734+-0.0058   0.726-1.251   49% (36-58)      1.1125e10 (1.1088e10)   24.7 (16.8-31.2)
   1000  hsm     527       14.80 +- 1.47     0.241 +- 0.018  0.059      0.0629+-0.0011   0.699-1.230   42.5% (403-454)  2.3909e9 (2.3884e9)    133.0 (130.8-134.6)
   1000  kpp     536       14.17 +- 1.22     0.321 +- 0.019  0.057      0.0690+-0.0018   0.682-1.259   45.4% (432-467)  2.3330e9 (2.3310e9)    386.7 (292.0-454.0)
   1000  lloyd   538       14.20 +- 1.22     0.331 +- 0.019  0.061      0.0729+-0.0040   0.719-1.342   48.0% (443-519)  2.3350e9 (2.3319e9)    313.1 (259.2-382.1)
   All HSM runs: 0 points nearer another head than their own (voronoi_mismatch_points = 0). Fit times: one start at a time,
   sklearn multithreaded, C# multithreaded; indicative only. C=100 has only 17-21 interior cells, so its face statistics are noisy;
   C=1000 (about 530 interior cells) is the meaningful 3D test.

6. VERDICT
   NOT a honeycomb. HSM 3D cells have near-equal volumes (volume CV 0.06, against 0.43 for random centres), but they are not regular:
   only 17-24% of interior cells have 14 faces (lattice ~0.92, random 0.12-0.13), face counts spread +-1.5, and the HSM
   14-face share is LOWER than k-means++ and Lloyd (0.24 vs 0.32 / 0.33 at C=1000). Sizes are slightly more even than k-means
   (size CV 0.063 vs 0.069 / 0.073 at C=1000) but not equal (0.70-1.23 x N/C; 42% of clusters outside +-5%).
   SSE is 2.5% (C=1000) and 1.6% (C=100) above k-means++. HSM is faster: 133 s vs 387 s (kpp) and 313 s (Lloyd) at C=1000.

7. FIGURES (figures\; 60,000-point random subsample, colours = clusters, black = generators; seed 0 of each method)
   3D_N1M_C100_{hsm,kpp,lloyd}_s0_projections.png   XY / XZ / YZ projections (clusters at different depths overlap in projection)
   3D_N1M_C100_{hsm,kpp,lloyd}_s0_3d.png            3D view
   3D_N1M_C1000_{hsm,kpp,lloyd}_s0_projections.png
   3D_N1M_C1000_{hsm,kpp,lloyd}_s0_3d.png

8. SCRIPTS (SHA256): run_3d.py F9DE5A15...CFF4, honeycomb3d.py 5DA8EC69...3DE7, plot3d.py E3AF5756...9B07,
   aggregate_3d.py 60834662...78BC, jobA5.ps1 0AFD72BF...5423. Python: C:\Users\Admin\HSMClusterStep3_venv (not on the SSD).

9. SKIPPED: N > 1M in 3D; C between 100 and 1000; balanced (BBD) k-means in 3D; figures for seeds other than 0.
