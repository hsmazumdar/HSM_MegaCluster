# HSM-Cluster V30 experiments (December 2026)

This folder holds the code, per-run results, logs and derived summaries behind the
V30 manuscript *"HSM-Cluster: Equal-Size Farthest-Point Seeding with Nearest-Head
Refinement for Size-Even Partitioning of Very Large Spatial Point Sets"*.
The manuscript itself is not in this repository.

## Code versions

| Build | Where | Used for |
|---|---|---|
| 2 March 2026 C# `MazCluster` (`Cluster.cs` SHA-256 `0C08BAD6870E2A6DA7EB4F469D9A76D638244F319C462EA4EDDBF4304892716D`) | `../csharp/MazCluster/` (identical file), copies in `Step6_NonUniform/MegaClusterHsm_2Mar_copy/` | Scaling 1e6–4e8, 5M/7M baselines, clustered data (Steps 6–8) |
| Headless points-file entry point for the 2 March build, plus a chunked loader for files > 2 GB | `Step8_BigN_Office/MazCluster_2Mar_pointsmode/`, `Step8_BigN_Office/largestN_prep/`, `Step8_BigN_Office/largestN/exe_chunked/` | Steps 6–8 |
| 17 February 2026 build (double precision) | `Step2_Honeycomb/ClusterHsmCs2D_copy/`, `Step3_Baselines/ClusterHsmCs2D_step3/` | Steps 2–4 |
| 16 February 2026 3D variant | `Step5_3D/ClusterHsmCs3Df_copy/` | Step 5 |

As implemented: Pass 2 = farthest-point head + equal-size fill (floor/ceil(N/C) nearest
unassigned points); Pass 3 = up to 50 rounds of nearest-head reassignment **with no size
check**, head = member nearest the cluster mean. Final sizes are near, not equal to, N/C.

## Folders

| Folder | Content | V30 section / table |
|---|---|---|
| `Step2_Honeycomb/` | 1M/5M/7M reruns of the 17 Feb build, Pass-2/Pass-3 timing split, honeycomb metrics | 3.5, Table 2 |
| `Step3_Baselines/` | HSM vs k-means++ vs Lloyd vs exact balanced k-means (BBD, k-means-constrained 0.9.1) at 1e4–1e6, 10 starts | 5.4, Table 5 |
| `Step4_LargeC/` | C = 200, 500 at 1e6 | 5.4, Table 5 |
| `Step5_3D/` | 3D uniform, C = 100/1000, 10 starts | 5.6, Table 6 |
| `Step6_NonUniform/` | Gaussian mixture (1.5e4–1e6) and California Housing coordinates | 5.6, Table 7 |
| `Step7_Capacity/` | capacity / size-bound summary | 6 |
| `Step8_BigN_Office/` | 1e6–3.5e7 scaling (3–5 reps), 5M/7M baselines, 1.3e8 and 4e8 single runs (`largestN/`), 1M chunked-loader validation | 5.1–5.3, Tables 3–4, Figs 2–5 |
| `V30_analysis/` | `analysis.py`, `figures.py`, `tables.py`, derived CSV/JSON and Figs 1–5 | all |

## Not included

Point files and label arrays (`.bin`, `.npy`; up to several GB each) are not stored.
They are regenerated from the seeds recorded in each run's `*_meta.txt` and the
generator scripts. Build outputs (`.exe`, `.pdb`, `obj/`) of the step copies are not
included; the repository root keeps the prebuilt `MazCluster.exe`.

## Honest caveats

- 1.3e8 and 4e8 are single runs (seed 0); at 4e8 the size CV rose to 0.129 and the cause has not been tested.
- Times from Steps 3–7 were measured while other jobs ran and are indicative only.
- Peak RAM is the whole-process working set.
