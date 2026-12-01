HSM-Cluster Step 2 (todo A2) - Is the February 2026 2D clustering a measured regular honeycomb?
Created 30 Nov 2026, 19:55-20:31 IST, on i9Win10 (i9-10900K, 20 threads, 32 GB). Everything here is NEW. Nothing in the archive or
in the originals was changed, moved or deleted.

1. ORIGINAL FEBRUARY ASSIGNMENTS: NONE FOUND
   On the Vivobook I searched D:\, E:\ (this SSD) and C:\Users\hsmazumdar for csv/txt/log/bin/dat/json/npy/npz/tsv/exe files
   dated 15-18 Feb 2026. None of them hold cluster assignments, centroids or a run log. The PNGs Cluster5M_*, Cluster7M_* and
   Cluster1M.png are full-desktop screenshots (the Windows taskbar is visible). The 2D source has no code that saves PNGs or data.
   Points came from an unseeded new Random(), so the February point sets cannot be recreated. Every number below comes from a RERUN.
   Cluster7M_0500.png and Cluster7M_1000.png are byte-identical (SHA256 31BAC601BE72B7C36D354C5749638FFB299D943C58EE2C5F9BD7290DE4CF08CC),
   so there is no real 7M C=1000 plot.
   From the settings panel in the screenshots: Cluster1M.png = 1,000,000 nodes and 100 clusters (not 50), node size 3,
   "DM: 23.67 s K: 500, Clustering: 11.62 s". Cluster5M_0250.png = 5,000,000 nodes and 250 clusters, "Clustering: 218.35 s".

2. WHICH CODE MADE THE PLOTS
   Source: HSM_Cluster_Code_Archive_2026-11-30\February2026_MegaCluster\MegaCluster\ClusterHsmCs2D\MazCluster\Cluster.cs
           (48,711 B, 17 Feb 2026 09:02:51 IST, SHA256 B8D38C327C4C6E2B9D50B6D52008E8560D7C9EC58694459B1F5641126C22A2D1).
   Original exe: D:\_AllWorkHsm\2026\_February2026\MegaCluster\ClusterHsmCs2D\MazCluster\bin\Release\Menu.exe
           (34,304 B, 17 Feb 2026 09:08:52 IST, SHA256 E923D8DA53B185C66FCB01AB9FF46CD849E702A8271DC06AB63CA935B0C27521).
           A copy is in original_exe_Feb2026\Release_Menu_17Feb2026_0908.exe. It was NOT run; it is a GUI app with no way to save data.
   The first 17 Feb plot was taken at 09:37, right after this build. Cluster1M.png (16 Feb 11:44) is older than every surviving
   version of the 2D source, so its exact source is not preserved. The 17 Feb code was used for that rerun too.

3. WHAT WAS RUN
   ClusterHsmCs2D_copy\  = a copy of the archive's ClusterHsmCs2D. Cluster.cs is UNCHANGED (same SHA256 as above).
   Added or changed in the COPY only:
     MazCluster\HeadlessRun.cs  (new, SHA256 0FA41FC6AF7DF5B4845724FFE1F7398F54E8C4D3E6DBF4A1C63681D08C306CB5): a headless
        constructor (fixed seed, canvas, N, node size) that calls the ORIGINAL private GenerateNodes, BuildPositions,
        ClusterPass2 and OptimizePass3 in the same order as ClusterOptimize, then saves the outputs and diagnostics.
     MazCluster\Program.cs (SHA256 48FE34B3A2B5FA48F6DC2683136D2C9DA6E93DBB265E77B328FBC9ACF434F3E1): runs headless if given 7+ args.
     MazCluster.csproj (SHA256 B06E6EEB2AF9BBD6716FD3052734535E90C5FF68389FC27E7EA0112ED3CD1A23): OutputType Exe, adds HeadlessRun.cs and System.Core.
     The originals are kept beside them as *.Feb2026_original.txt.
   Build: "C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\amd64\MSBuild.exe" MazCluster.csproj /p:Configuration=Release /p:Platform=x64
          (the old Framework MSBuild cannot compile Cluster.cs because it uses C# 7 local functions).
   Exe:   ClusterHsmCs2D_copy\MazCluster\bin\Release\MazCluster.exe  SHA256 92DC0B3AFF264E3225155A896A3C94D4305BC231CFB6E56EBDF0C4871787B615
   Command: MazCluster.exe <N> <C> 20260217 1777 1011 3 <outDir>
   Seed 20260217 for every run. The canvas is 1777 x 1011 px: the pbxCanvas client size measured from the maximised Feb 1920x1080
   screenshots. The white canvas runs from x=3..1779 and y=26..1036, and the points sit 6 px inside it, matching CanvasPadding=6.
   Node size 3, grid 3x3 (GridRows=GridCols=3), padding 6.
   The sparse distance matrix (BuildSparseDistanceMatrix, K=500) was SKIPPED. It is not used by ClusterPass2 or OptimizePass3.
   The C# GenerateNodes gives 4,999,996 points for N=5e6 and 6,999,994 for N=7e6 (the remainder handling uses a cumulative
   count). The February app did the same. 1e6 gives exactly 1,000,000.

   Pass 3 as coded: assign every point to the nearest of all C heads, set each head to the MEMBER NODE nearest the cluster mean,
   and stop when the sum of point-to-head distances stops improving (at most 50 rounds). When it stops, the assignment belongs to
   the previous head set, so a few points (column kdtree_nearest_head_mismatch, at most 0.3%) are not with their nearest FINAL head.
   Up to that small mismatch, the clusters ARE the Voronoi cells of the heads.

4. FILES
   runs\      N=1e6 runs, C = 2, 5, 10, 25, 50, 100, 250, 500, 1000 (84 MB)
   runs_5M\   N=5e6 runs, C = 100, 250, 1000 (191 MB)
   runs_7M\   N=7e6 run, C = 100 (160 MB)
   runs_smoketest\  N=1e4 C=10 build check (not used in the results)
   Per run: <tag>_meta.txt (seed, canvas, times, SSE, checks), <tag>_clusters.csv (head id/x/y, centroid, Pass-3 size, Pass-2 size,
   Pass-2 target), <tag>_assign.bin (int32 Pass-2 cluster, int32 Pass-3 cluster per point, little-endian, in node-id order).
   points_N<N>_seed<seed>_W1777_H1011_ns3.bin = float64 x,y per point in node-id order. It is the same for every C at a given N and seed.
   metrics\honeycomb_metrics.py (SHA256 0E91F3BD70F46E733758BDF4C1F5D8FDF95D1121775EC280E2745F37BCF5D6E8), python 3.12 + numpy 2.0 + scipy 1.13
   metrics\metrics_all_runs.csv (all 13 runs), plus metrics_1M_rerun.csv, metrics_5M_rerun.csv, metrics_7M_rerun.csv and console logs
   metrics\rerun_1M_C100_voronoi.png = Voronoi of the 1M/100 rerun heads, coloured by neighbour count (drawn from the data, not traced)

5. HOW THE METRICS ARE DEFINED
   Generators = the final Pass-3 heads. Voronoi/Delaunay from scipy.spatial.Voronoi, with 4 far points added so every region is finite.
   Point domain box = [7.5, 1769.5] x [7.5, 1003.5] (pad 6 + node radius 1.5), the GenerateNodes sampling limits.
   INTERIOR cell = every Voronoi vertex lies strictly inside the box (the cell is not cut by the boundary). All other cells are boundary
   cells and are excluded. DEEP interior = interior, and none of its neighbours is a boundary cell.
   frac6 = share of interior cells with exactly 6 Voronoi neighbours. area_cv = std/mean of the interior Voronoi cell areas.
   size_cv = std/mean of the Pass-3 point counts. psi6 = mean |hexatic bond order| over interior cells (1 = perfect hexagon).
   Random reference = the same metrics for C uniform-random generators in the same box, mean of 20 draws.
   Validation: a perfect hex lattice gives frac6 = 1.000, area_cv = 0.000 and psi6 = 1.000. 500 random generators give
   frac6 = 0.29, area_cv = 0.55 and psi6 = 0.36.

6. RESULT IN ONE LINE
   The Pass-3 cells are nearly equal in area (interior area CV 0.04-0.06 for C >= 50, against 0.48-0.54 for random generators).
   But they are NOT a regular hexagonal lattice: only 63-79% of interior cells have 6 neighbours, and the rest are 5/7 pairs
   (dislocations and grain boundaries). psi6 is 0.51-0.73. Pass-2 equal sizes are NOT preserved after Pass 3: sizes end at
   0.81-1.19 x N/C, and 17-26% of points change cluster (8% at C=2). Best described as a polycrystalline, honeycomb-LIKE tessellation with
   defects, not a measured regular honeycomb.
