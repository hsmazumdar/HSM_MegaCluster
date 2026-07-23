# Paper → code / results map

| Manuscript item | Primary file(s) |
|-----------------|-----------------|
| Figure 1 (pipeline) | `figures/Figure1_pipeline.png` |
| Figure 2 (N=35M) | `Cluster35M_0050.png` |
| Figure 3 (log–log scaling) | `results/figures/Figure3_runtime_scaling.*`, `Figure3_fit.json` |
| Table 2 (runtime vs N) | `results/performance_log.txt` (+ Figure 3 JSON) |
| Table 3 (radius vs C) | `c_effect_log.txt` (root) |
| Table 4 (baselines) | `results/E1_baselines/summary_all_N.csv`, `raw_runs_*.csv` |
| Table 5 (sensitivity) | `results/E2_dimension/raw_runs.csv`, `results/E4_sensitivity/raw_runs.csv` |
| Table 6 (California Housing) | `results/E6_real_data/raw_runs.csv` |
| Table 7 (ablation) | `results/E5_ablation/raw_runs.csv` |
| Table 8 (init stability) | `results/E8_init_stability/summary.csv` (+ `logs/`) |
| Algorithm source | `csharp/MazCluster/*.cs` |
| Re-run E5/E6/Fig3 | `bats/03_run_quality_pack_E5_E6_Fig3.bat` |
| Re-run E1–E4 | `bats/04_run_full_E1_E4.bat` |

Hardware metadata for each experiment folder is in `hardware.json`.
