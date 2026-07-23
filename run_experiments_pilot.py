"""
HSM-Cluster experiment harness (E1-E4 pilot) for PRL resubmission.
Baselines via scikit-learn; HSM via optional MazCluster.exe when available.
Never fabricates missing HSM rows — marks them PENDING.
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from sklearn.cluster import KMeans, MiniBatchKMeans

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


@dataclass
class RunRow:
    experiment: str
    dataset: str
    N: int
    d: int
    C: int
    method: str
    Runtime_s: float
    PeakMemory_GB: float | None
    SSE: float
    Normalized_SSE: float
    MinClusterSize: int
    MaxClusterSize: int
    MeanClusterSize: float
    ClusterSizeCV: float
    BalanceError: float
    CapacityViolationCount: int | None
    Seed: int
    status: str


def hardware_json() -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "machine_name": platform.node(),
        "operating_system": platform.platform(),
        "processor": platform.processor(),
        "python": platform.python_version(),
    }


def cluster_metrics(X: np.ndarray, labels: np.ndarray, C: int) -> dict:
    centers = np.vstack([X[labels == c].mean(axis=0) if np.any(labels == c) else np.zeros(X.shape[1]) for c in range(C)])
    sse = float(((X - centers[labels]) ** 2).sum())
    sizes = np.bincount(labels, minlength=C).astype(float)
    mean = float(sizes.mean())
    std = float(sizes.std(ddof=0))
    cv = std / mean if mean > 0 else float("nan")
    target = len(X) / C
    balance = float(np.max(np.abs(sizes - target)) / target) if target > 0 else float("nan")
    return {
        "SSE": sse,
        "Normalized_SSE": sse / len(X),
        "MinClusterSize": int(sizes.min()),
        "MaxClusterSize": int(sizes.max()),
        "MeanClusterSize": mean,
        "ClusterSizeCV": cv,
        "BalanceError": balance,
    }


def make_uniform(n: int, d: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.random((n, d), dtype=np.float64)


def make_gmm(n: int, d: int, C: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    centers = rng.normal(0, 3.0, size=(C, d))
    # equal sizes
    base, rem = divmod(n, C)
    sizes = [base + (1 if i < rem else 0) for i in range(C)]
    parts = []
    for c, sz in enumerate(sizes):
        parts.append(centers[c] + rng.normal(0, 0.7, size=(sz, d)))
    X = np.vstack(parts)
    rng.shuffle(X)
    return X


def run_sklearn(method: str, X: np.ndarray, C: int, seed: int) -> tuple[np.ndarray, float]:
    t0 = time.perf_counter()
    if method == "lloyd":
        model = KMeans(n_clusters=C, init="random", n_init=10, algorithm="lloyd", random_state=seed)
    elif method == "kmeans++":
        model = KMeans(n_clusters=C, init="k-means++", n_init=10, algorithm="lloyd", random_state=seed)
    elif method == "minibatch":
        model = MiniBatchKMeans(n_clusters=C, init="k-means++", n_init=10, batch_size=min(1024, len(X)), random_state=seed)
    else:
        raise ValueError(method)
    labels = model.fit_predict(X)
    return labels, time.perf_counter() - t0


def write_csv(path: Path, rows: list[RunRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(asdict(rows[0]).keys()))
        w.writeheader()
        for r in rows:
            w.writerow(asdict(r))


def e1_pilot(n: int = 10000, d: int = 2, C: int = 50, seed: int = 42) -> list[RunRow]:
    rows: list[RunRow] = []
    for dataset, maker in [("Uniform2D", make_uniform), ("GaussianMixture2D", lambda n, d, seed: make_gmm(n, d, C, seed))]:
        X = maker(n, d, seed) if dataset == "Uniform2D" else maker(n, d, seed)
        for method in ["lloyd", "kmeans++", "minibatch"]:
            labels, rt = run_sklearn(method, X, C, seed)
            m = cluster_metrics(X, labels, C)
            rows.append(
                RunRow(
                    experiment="E1",
                    dataset=dataset,
                    N=n,
                    d=d,
                    C=C,
                    method=method,
                    Runtime_s=rt,
                    PeakMemory_GB=None,
                    SSE=m["SSE"],
                    Normalized_SSE=m["Normalized_SSE"],
                    MinClusterSize=m["MinClusterSize"],
                    MaxClusterSize=m["MaxClusterSize"],
                    MeanClusterSize=m["MeanClusterSize"],
                    ClusterSizeCV=m["ClusterSizeCV"],
                    BalanceError=m["BalanceError"],
                    CapacityViolationCount=None,
                    Seed=seed,
                    status="OK",
                )
            )
        # HSM placeholder
        rows.append(
            RunRow(
                experiment="E1",
                dataset=dataset,
                N=n,
                d=d,
                C=C,
                method="HSM-Cluster",
                Runtime_s=float("nan"),
                PeakMemory_GB=None,
                SSE=float("nan"),
                Normalized_SSE=float("nan"),
                MinClusterSize=-1,
                MaxClusterSize=-1,
                MeanClusterSize=float("nan"),
                ClusterSizeCV=float("nan"),
                BalanceError=float("nan"),
                CapacityViolationCount=None,
                Seed=seed,
                status="PENDING_HSM_EXE",
            )
        )
    return rows


def e2_dimension_pilot(n: int = 20000, C: int = 50, seed: int = 42) -> list[RunRow]:
    """Sklearn kmeans++ only as a dimension-runtime reference until HSM d-sweep is wired."""
    rows = []
    for d in [2, 8, 16, 32]:
        X = make_gmm(n, d, C, seed)
        labels, rt = run_sklearn("kmeans++", X, C, seed)
        m = cluster_metrics(X, labels, C)
        rows.append(
            RunRow(
                experiment="E2_ref_kmeanspp",
                dataset="GaussianMixture",
                N=n,
                d=d,
                C=C,
                method="kmeans++",
                Runtime_s=rt,
                PeakMemory_GB=None,
                SSE=m["SSE"],
                Normalized_SSE=m["Normalized_SSE"],
                MinClusterSize=m["MinClusterSize"],
                MaxClusterSize=m["MaxClusterSize"],
                MeanClusterSize=m["MeanClusterSize"],
                ClusterSizeCV=m["ClusterSizeCV"],
                BalanceError=m["BalanceError"],
                CapacityViolationCount=None,
                Seed=seed,
                status="OK_REFERENCE_ONLY",
            )
        )
        rows.append(
            RunRow(
                experiment="E2",
                dataset="GaussianMixture",
                N=n,
                d=d,
                C=C,
                method="HSM-Cluster",
                Runtime_s=float("nan"),
                PeakMemory_GB=None,
                SSE=float("nan"),
                Normalized_SSE=float("nan"),
                MinClusterSize=-1,
                MaxClusterSize=-1,
                MeanClusterSize=float("nan"),
                ClusterSizeCV=float("nan"),
                BalanceError=float("nan"),
                CapacityViolationCount=None,
                Seed=seed,
                status="PENDING_HSM_D_SWEEP",
            )
        )
    return rows


def candidate_neighbour_recall(X: np.ndarray, K: int, w: int) -> dict:
    """Spatial sort on first coordinate; windowed exact top-K vs brute-force exact KNN."""
    n, d = X.shape
    order = np.argsort(X[:, 0])
    Xs = X[order]
    # brute exact KNN (exclude self)
    # for pilot keep n modest
    exact = []
    for i in range(n):
        dist = ((X - X[i]) ** 2).sum(axis=1)
        dist[i] = np.inf
        exact.append(set(np.argpartition(dist, K)[:K].tolist()))
    # candidate via sorted window on coord 0 of original indices
    # map sorted position -> original index
    inv = np.empty(n, dtype=int)
    inv[order] = np.arange(n)
    recalls = []
    t0 = time.perf_counter()
    for i in range(n):
        pos = inv[i]
        lo = max(0, pos - w)
        hi = min(n, pos + w + 1)
        cand_idx = order[lo:hi]
        cand_idx = cand_idx[cand_idx != i]
        if len(cand_idx) == 0:
            recalls.append(0.0)
            continue
        dist = ((X[cand_idx] - X[i]) ** 2).sum(axis=1)
        take = min(K, len(cand_idx))
        local = set(cand_idx[np.argpartition(dist, take - 1)[:take]].tolist())
        recalls.append(len(local & exact[i]) / K)
    graph_s = time.perf_counter() - t0
    arr = np.asarray(recalls, dtype=float)
    return {
        "MeanRecall": float(arr.mean()),
        "MedianRecall": float(np.median(arr)),
        "MinimumRecall": float(arr.min()),
        "P05Recall": float(np.percentile(arr, 5)),
        "GraphBuild_s": graph_s,
    }


def e3_pilot(n: int = 3000, seed: int = 42) -> list[dict]:
    rows = []
    for d in [2, 8, 16]:
        X = make_gmm(n, d, 50, seed)
        for K in [10, 20]:
            for mult in [2, 5, 10]:
                w = mult * K
                stats = candidate_neighbour_recall(X, K, w)
                rows.append({"experiment": "E3", "N": n, "d": d, "K": K, "w": w, "seed": seed, **stats, "status": "OK"})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true", help="Run small E1/E2/E3 pilots")
    args = ap.parse_args()
    if not args.pilot:
        ap.print_help()
        return

    hw = hardware_json()
    e1_dir = RESULTS / "E1_baselines"
    e2_dir = RESULTS / "E2_dimension"
    e3_dir = RESULTS / "E3_neighbor_recall"
    for d in (e1_dir, e2_dir, e3_dir):
        d.mkdir(parents=True, exist_ok=True)
        (d / "hardware.json").write_text(json.dumps(hw, indent=2), encoding="utf-8")

    e1 = e1_pilot()
    write_csv(e1_dir / "raw_runs.csv", e1)
    e2 = e2_dimension_pilot()
    write_csv(e2_dir / "raw_runs.csv", e2)
    e3 = e3_pilot()
    with (e3_dir / "raw_runs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(e3[0].keys()))
        w.writeheader()
        w.writerows(e3)

    report = {
        "generated": hw["timestamp"],
        "e1_rows": len(e1),
        "e1_hsm_pending": sum(1 for r in e1 if r.status.startswith("PENDING")),
        "e2_rows": len(e2),
        "e3_rows": len(e3),
        "e3_mean_recall_range": [min(r["MeanRecall"] for r in e3), max(r["MeanRecall"] for r in e3)],
        "note": "HSM rows pending wiring to MazCluster.exe; baseline/recall values are measured.",
    }
    (RESULTS / "pilot_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
