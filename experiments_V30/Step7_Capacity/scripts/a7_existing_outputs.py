r"""Step 7 (A7) part 1, 30 Nov 2026. READ-ONLY measurement of the 2 Mar 2026 paper-code outputs
(Cluster23072026\MegaClusterTest-Ok\results\results_*.csv, columns NodeID,X,Y,ClusterID, written 3 Mar 2026).
For each file: N, C (distinct cluster ids), cluster-size min/max (/ N/C), size CV, count of clusters outside
[floor(0.95 N/C), ceil(1.05 N/C)] (same bounds as the GitHub repo cluster_metrics), and a radius check:
radius_g = max distance of a member to the cluster MEAN (the C# code uses the head node, which is not in
these files, so this is an approximation), share of clusters with radius > 1.2 x mean radius.
Usage: python a7_existing_outputs.py <results_dir> <out_csv>"""
import sys, os, glob, csv, numpy as np, pandas as pd
src, out = sys.argv[1], sys.argv[2]
if os.path.exists(out): sys.exit('EXISTS ' + out)
rows = []
for f in sorted(glob.glob(os.path.join(src, 'results_n*.csv'))):
    d = pd.read_csv(f, usecols=['X', 'Y', 'ClusterID'], dtype={'X': np.float64, 'Y': np.float64, 'ClusterID': np.int64})
    lab = d['ClusterID'].to_numpy(); X = d[['X', 'Y']].to_numpy()
    ids, lab2 = np.unique(lab, return_inverse=True); C = len(ids); N = len(lab); t = N / C
    s = np.bincount(lab2, minlength=C)
    lo, hi = int(np.floor(0.95 * t)), int(np.ceil(1.05 * t))
    cx = np.bincount(lab2, X[:, 0], C) / s; cy = np.bincount(lab2, X[:, 1], C) / s
    dist = np.hypot(X[:, 0] - cx[lab2], X[:, 1] - cy[lab2]); r = np.zeros(C); np.maximum.at(r, lab2, dist)
    rows.append(dict(file=os.path.basename(f), N=N, C=C, NC=round(t, 3), min_size=int(s.min()), max_size=int(s.max()),
        min_over_NC=round(s.min() / t, 4), max_over_NC=round(s.max() / t, 4), size_cv=round(s.std() / s.mean(), 4),
        n_viol_pm5pct=int(((s < lo) | (s > hi)).sum()), share_viol_pm5pct=round(((s < lo) | (s > hi)).mean(), 4),
        n_viol_pm10pct=int(((s < np.floor(0.9 * t)) | (s > np.ceil(1.1 * t))).sum()),
        radius_gt_1p2_mean_share=round((r > 1.2 * r.mean()).mean(), 4), cluster_id_min=int(ids.min()), cluster_id_max=int(ids.max())))
    print(rows[-1], flush=True)
with open(out, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
