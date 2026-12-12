# HSM-Cluster / MazCluster

**Paper:** *HSM-Cluster: Equal-Size Farthest-Point Seeding with Nearest-Head Refinement for Size-Even Partitioning of Very Large Spatial Point Sets*  
**Author:** Himanshu S. Mazumdar  
**Repo:** https://github.com/hsmazumdar/HSM_MegaCluster

> **Update, December 2026 (V30).** The current manuscript presents HSM-Cluster as a fast, memory-light computational procedure for dividing very large spatial point sets into compact regions of near-equal size. It describes the C# code as
> implemented (equal-size farthest-point seeding, then nearest-head refinement with no
> size check) and is supported by the experiments in
> [`experiments_V30/`](experiments_V30/README.md) (scaling to 4 × 10^8 points, baselines
> on identical data, exact balanced k-means, 3D and clustered data). The description
> below refers to the earlier submission and its HSM-Python candidate-neighbour port.


This package is arranged for **reviewer reproduction**: precomputed result CSVs for manuscript Tables 2–8, one-click `.bat` runners, Python experiment scripts, and the C# `MazCluster` source + binary.

## Quick start (reviewers)

1. Install Python 3.10+ and packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Double-click **`CHECK_ENV.bat`** (or `bats\00_check_env.bat`).
3. Double-click **`SMOKE_TEST.bat`** — runs `MazCluster.exe` on N=2000 (seconds).
4. Browse **`results/`** — manuscript numbers live here (no need to re-run large-N jobs).
5. Optional: **`RUN_QUALITY_PACK.bat`** regenerates Figure 3 + Tables 6–7 style E5/E6 runs.

See **[PAPER_TO_CODE.md](PAPER_TO_CODE.md)** for a table→file map.

## Layout

```
HSM_MegaCluster/
├── README.md
├── PAPER_TO_CODE.md
├── RESULTS_MANIFEST.md
├── requirements.txt
├── MazCluster.exe              # prebuilt C# engine (Windows)
├── CHECK_ENV.bat / SMOKE_TEST.bat / RUN_QUALITY_PACK.bat
├── bats/                       # numbered reviewer scripts
├── python/                     # same scripts (organized copy)
├── *.py                        # scripts also at repo root (legacy / GUI)
├── csharp/                     # C# source (Visual Studio / .NET Framework 4.8)
│   ├── ClusterHsmCs.sln
│   └── MazCluster/             # Program.cs, Cluster.cs, SparseDistanceMatrix.cs, ...
├── results/                    # manuscript experiment outputs
│   ├── performance_log.txt     # N-scaling (Table 2 / Figure 3)
│   ├── E1_baselines/           # Table 4
│   ├── E2_dimension/           # Table 5 (part)
│   ├── E3_neighbor_recall/
│   ├── E4_sensitivity/         # Table 5 (part)
│   ├── E5_ablation/            # Table 7
│   ├── E6_real_data/           # Table 6
│   ├── E8_init_stability/      # Table 8
│   └── figures/                # Figure 3 (SVG/PDF/600 dpi PNG)
├── figures/Figure1_pipeline.png
└── Cluster35M_0050.png         # Figure 2 source visualization
```

## What each Python script does

| Script | Role |
|--------|------|
| `run_experiments.py` | E1–E4: baselines, dimension, recall, sensitivity (C# + HSM-Python port) |
| `run_experiments_pilot.py` | Smaller pilot / smoke for E1 |
| `run_quality_pack.py` | Figure 3 regen + E5 ablation + E6 California Housing |
| `data_gen.py` / `data_gen_k.py` | Classic N-effect / K-effect via `MazCluster.exe` |
| `plot_*.py` | Plot helpers from log files |
| `MegaClusterHero.py` | Optional Tkinter GUI dashboard |
| `_summarize_results.py` | Compact CSV summaries |

## C# engine (`MazCluster.exe`)

Headless example:

```bat
MazCluster.exe --nodes 100000 --clusters 50 --k 100 --output results\out.csv --logfile results\performance_log.txt
```

Useful arguments: `--nodes`, `--clusters`, `--k`, `--output`, `--logfile`, `--init_mode`, `--energy_log`.

To rebuild from source: open `csharp\ClusterHsmCs.sln` in Visual Studio (**.NET Framework 4.8**), build **Release**, copy `MazCluster.exe` to the repo root.

## Implementation note (matches the paper)

- **Tables 2–4 / large-N Uniform2D:** `MazCluster.exe` (parallel C#).
- **Tables 5–7 (d>2, sensitivity, housing, ablation):** HSM-Python candidate-neighbour port in `run_experiments.py` / `run_quality_pack.py`.

## License / citation

If you use this code or results, please cite the HSM-Cluster manuscript and this repository.
