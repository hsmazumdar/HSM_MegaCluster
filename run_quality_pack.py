"""
Quality pack for remaining PRL page budget (~1.5 pp):
- Regenerate Figure 3 (vector SVG + 600 dpi PNG) from measured scaling table
- E6: one real dataset (California Housing)
- E5: mini-ablation (4 variants)
Never fabricates values.
"""
from __future__ import annotations

import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.datasets import fetch_california_housing
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
from sklearn.preprocessing import StandardScaler

# Reuse HSM-Python helpers
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_experiments import (  # noqa: E402
    RESULTS,
    build_candidate_graph,
    capacity_assign,
    cluster_metrics,
    farthest_point_seeds,
    hardware,
    hsm_python,
    local_refine,
    make_gmm,
    make_row,
    mean_recall,
    write_csv,
)

OUT = RESULTS
FIG_DIR = OUT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Table 2 manuscript scaling (Uniform2D, C=100) — measured V14/V15 values
SCALE_N = np.array([1e3, 1e4, 1e5, 1e6, 1e7, 2e7, 3e7, 3.5e7])
SCALE_T = np.array([0.03, 0.12, 1.50, 23.77, 298.0, 503.1, 764.4, 884.7])


def regen_figure3():
    # Fit log-log slope on all points
    b, a = np.polyfit(np.log10(SCALE_N), np.log10(SCALE_T), 1)
    # also use performance_log if denser small-N available
    fig, ax = plt.subplots(figsize=(5.2, 3.6), dpi=150)
    ax.loglog(SCALE_N, SCALE_T, "o-", color="#1f4e79", lw=1.8, ms=6, label="HSM-Cluster (measured)")
    nn = np.logspace(3, np.log10(3.5e7), 100)
    ax.loglog(nn, 10 ** (a + b * np.log10(nn)), "--", color="#c45911", lw=1.4, label=rf"fit $T\propto N^{{{b:.2f}}}$")
    ax.set_xlabel("Dataset size $N$", fontsize=11)
    ax.set_ylabel("Runtime (s)", fontsize=11)
    ax.set_title("HSM-Cluster runtime scaling (Uniform2D, $C$=100, $K$=100)", fontsize=11)
    ax.grid(True, which="both", ls=":", alpha=0.5)
    ax.legend(fontsize=9, frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    svg = FIG_DIR / "Figure3_runtime_scaling.svg"
    png = FIG_DIR / "Figure3_runtime_scaling_600dpi.png"
    pdf = FIG_DIR / "Figure3_runtime_scaling.pdf"
    fig.savefig(svg)
    fig.savefig(pdf)
    fig.savefig(png, dpi=600)
    plt.close(fig)
    meta = {"slope_b": float(b), "intercept_a": float(a), "N": SCALE_N.tolist(), "T": SCALE_T.tolist()}
    (FIG_DIR / "Figure3_fit.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("Figure 3 written:", svg.name, png.name, f"slope_b={b:.3f}")
    return meta


def run_e6_california(C: int = 20, seed: int = 42):
    data = fetch_california_housing()
    X = StandardScaler().fit_transform(data.data.astype(float))
    # optional coarse geography labels via latitude/longitude bins — not true class labels;
    # use MedHouseVal quartile as weak external ref only if useful — skip ARI without true clusters.
    n, d = X.shape
    K, w, rho = 40, 400, 0.05
    rows = []
    print(f"E6 California Housing N={n} d={d} C={C}")

    lab, rt, nmin, nmax, graph = hsm_python(X, C, K=K, w=w, rho=rho, seed=seed, max_iter=15)
    m = cluster_metrics(X, lab, C, nmin, nmax)
    rows.append(
        make_row(
            "E6",
            "CaliforniaHousing",
            n,
            d,
            C,
            "HSM-Python",
            rt,
            m,
            seed,
            "OK",
            K=K,
            w=w,
            rho=rho,
            recall=mean_recall(X, graph, K),
            notes="sklearn fetch_california_housing; StandardScaler; no ground-truth clusters",
        )
    )
    for method in ["kmeans++", "minibatch"]:
        t0 = time.perf_counter()
        if method == "kmeans++":
            model = KMeans(n_clusters=C, init="k-means++", n_init=10, random_state=seed)
        else:
            model = MiniBatchKMeans(n_clusters=C, init="k-means++", n_init=10, batch_size=1024, random_state=seed)
        lab2 = model.fit_predict(X)
        rt2 = time.perf_counter() - t0
        m2 = cluster_metrics(X, lab2, C, nmin, nmax)
        rows.append(make_row("E6", "CaliforniaHousing", n, d, C, method, rt2, m2, seed, "OK", K=K, w=w, rho=rho))

    e6 = OUT / "E6_real_data"
    e6.mkdir(parents=True, exist_ok=True)
    write_csv(e6 / "raw_runs.csv", rows)
    (e6 / "hardware.json").write_text(json.dumps(hardware(), indent=2), encoding="utf-8")
    for r in rows:
        print(f"  {r.method:14} rt={r.Runtime_s:7.2f} nSSE={r.Normalized_SSE:8.4f} bal={r.BalanceError:6.3f}")
    return rows


def run_e5_ablation(n: int = 15000, C: int = 50, seed: int = 42):
    X = make_gmm(n, 2, C, seed)
    K, w, rho = 40, 400, 0.05
    target = n / C
    nmin = int(np.floor((1 - rho) * target))
    nmax = int(np.ceil((1 + rho) * target))
    rng = np.random.default_rng(seed)
    rows = []

    def pack(name, labels, rt, notes=""):
        m = cluster_metrics(X, labels, C, nmin, nmax)
        rows.append(
            make_row("E5", "GaussianMixture2D", n, 2, C, name, rt, m, seed, "OK", K=K, w=w, rho=rho, notes=notes)
        )

    # Full
    lab, rt, _, _, graph = hsm_python(X, C, K=K, w=w, rho=rho, seed=seed)
    pack("HSM-Full", lab, rt)

    # NoCapacity: ignore nmin/nmax in assign/refine (use 1..n)
    t0 = time.perf_counter()
    g = build_candidate_graph(X, K, w)
    seeds = farthest_point_seeds(X, C, rng)
    # assign nearest seed only
    dist = ((X[:, None, :] - X[seeds][None, :, :]) ** 2).sum(axis=2)
    lab = dist.argmin(axis=1).astype(int)
    lab = local_refine(X, lab, g, C, nmin=1, nmax=n, max_iter=15)
    pack("HSM-NoCapacity", lab, time.perf_counter() - t0, notes="no capacity bounds")

    # RandomSeeding
    t0 = time.perf_counter()
    g = build_candidate_graph(X, K, w)
    seeds = rng.choice(n, size=C, replace=False)
    lab = capacity_assign(X, seeds, nmin, nmax)
    lab = local_refine(X, lab, g, C, nmin, nmax, max_iter=15)
    pack("HSM-RandomSeeding", lab, time.perf_counter() - t0)

    # NoRefinement
    t0 = time.perf_counter()
    g = build_candidate_graph(X, K, w)
    seeds = farthest_point_seeds(X, C, rng)
    lab = capacity_assign(X, seeds, nmin, nmax)
    pack("HSM-NoRefinement", lab, time.perf_counter() - t0, notes="stop after capacity assignment")

    e5 = OUT / "E5_ablation"
    e5.mkdir(parents=True, exist_ok=True)
    write_csv(e5 / "raw_runs.csv", rows)
    (e5 / "hardware.json").write_text(json.dumps(hardware(), indent=2), encoding="utf-8")
    for r in rows:
        print(f"  {r.method:20} rt={r.Runtime_s:6.2f} nSSE={r.Normalized_SSE:8.4f} bal={r.BalanceError:6.3f}")
    return rows


def main():
    print("=== Figure 3 ===")
    fig_meta = regen_figure3()
    print("=== E5 ablation ===")
    e5 = run_e5_ablation()
    print("=== E6 real data ===")
    e6 = run_e6_california()
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "figure3": fig_meta,
        "e5_rows": len(e5),
        "e6_rows": len(e6),
    }
    (OUT / "quality_pack_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Wrote", OUT / "quality_pack_report.json")


if __name__ == "__main__":
    main()
