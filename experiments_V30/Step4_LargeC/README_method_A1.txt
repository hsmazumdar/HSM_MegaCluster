A1 - Which code version is which (recorded 30 Nov 2026, IST). This is a RECORD only. Nothing was rebuilt.

1) The paper's 2D method (Fig 2 / Tables, PRL submission):
   G:\PaperSubmissions2026\Cluster35M_InformationScience\Cluster23072026\MegaClusterTest-Ok\
     MazCluster.exe  41,472 B, 2 Mar 2026 23:00:48, SHA256 8512B33D11F57265923D2CCC1B63D6F592F40B4F41506A1CDA1A8815F8C78740
       (byte-identical to MegaClusterHsm\MazCluster\bin\Release\MazCluster.exe)
     MegaClusterHsm\MazCluster\Cluster.cs  66,497 B, 2 Mar 2026 23:00:48, SHA256 0C08BAD6870E2A6DA7EB4F469D9A76D638244F319C462EA4EDDBF4304892716D
     Has a built-in headless mode (Program.cs: --nodes --clusters --output --logfile --init_mode --energy_log).
     That mode generates uniform points in [0,1000]^2 (float32), not the 17 Feb grid generator.
     results\results_n*_c*.csv / results_n1000000_k*.csv (3 Mar 2026) = that code's NodeID,X,Y,ClusterID outputs.

2) The honeycomb measurements (A2 and A3), and A4:
   17 Feb 2026 ClusterHsmCs2D\MazCluster\Cluster.cs (SHA256 B8D38C327C4C6E2B9D50B6D52008E8560D7C9EC58694459B1F5641126C22A2D1),
   the build that made the Cluster5M_*/Cluster7M_* screenshots (original exe: D:\_AllWorkHsm\2026\_February2026\MegaCluster\
   ClusterHsmCs2D\MazCluster\bin\Release\Menu.exe, 17 Feb 09:08:52). It was run through new headless entry points added only in copies
   (A2: HeadlessRun.cs; A3/A4: HeadlessPoints.cs). Its Pass 2 / Pass 3 are double precision. The 2 Mar version is float32 and adds
   init_mode and an energy log, so A2-A4 numbers are 17 Feb numbers, not 2 Mar numbers.

3) The 3D method: ClusterHsmCs3Df under HSM_Cluster_Code_Archive_2026-11-30\February2026_MegaCluster\MegaCluster\ClusterHsmCs3Df\
   (Cluster.cs 16 Feb 2026 20:48:14, SHA256 389625E03A3270C81BB32A9663FC9EE5112E850ABAFA5EDE666CB7680ED06426). Used in A5 (copy only).

4) The GitHub Python experiments E5 (ablation) and E6 (California Housing) in hsmazumdar/HSM_MegaCluster use "HSM-Python"
   (python/run_experiments.py: hsm_python with K-NN candidate graph, capacity_assign with Nmin/Nmax = (1 +/- 0.05) N/C, local_refine).
   That is a DIFFERENT algorithm from both C# versions above, which have no Nmin/Nmax. See Step 6.

Rule: no results table mixes these versions. Every Step 4-7 table names the version in each row.
