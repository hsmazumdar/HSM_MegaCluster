import csv
import json
from pathlib import Path

R = Path(__file__).resolve().parent / "results"
print("=== files ===")
for p in sorted(R.rglob("raw_runs.csv")):
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    print(f"{p.parent.name}: {len(rows)} rows")

print("\n=== E1 ===")
for r in csv.DictReader((R / "E1_baselines" / "raw_runs.csv").open(encoding="utf-8")):
    print(
        f"{r['dataset']:18} {r['method']:18} rt={float(r['Runtime_s']):7.3f} "
        f"nSSE={float(r['Normalized_SSE']):10.4f} bal={float(r['BalanceError']):5.3f}"
    )

print("\n=== E2 HSM ===")
for r in csv.DictReader((R / "E2_dimension" / "raw_runs.csv").open(encoding="utf-8")):
    if "HSM" in r["method"]:
        print(
            f"d={r['d']:>3} rt={float(r['Runtime_s']):7.3f} "
            f"nSSE={float(r['Normalized_SSE']):10.4f} recall={r['MeanRecall']}"
        )

print("\n=== E3 K=20 ===")
for r in csv.DictReader((R / "E3_neighbor_recall" / "raw_runs.csv").open(encoding="utf-8")):
    if r["K"] == "20" and r["d"] in ("2", "16", "32"):
        print(f"d={r['d']} w={r['w']:>4} meanR={float(r['MeanRecall']):.3f} p05={float(r['P05Recall']):.3f}")

print("\n=== E4-A ===")
for r in csv.DictReader((R / "E4_sensitivity" / "raw_runs.csv").open(encoding="utf-8")):
    if r["experiment"] == "E4-A":
        print(
            f"K={r['K']:>3} rt={float(r['Runtime_s']):6.2f} nSSE={float(r['Normalized_SSE']):8.4f} "
            f"recall={r['MeanRecall']} bal={float(r['BalanceError']):.3f}"
        )

print("\nreport:", json.load(open(R / "experiment_report.json", encoding="utf-8")))
