"""HSM-Cluster Step 4 (todo A4, copy of the A3 runner; only EXE path differs; outputs go to the Step4 folder) baselines on the SAME points as A2. Written 30 Nov 2026.
Methods (each start saved: labels .npy int16/int32, generators .csv, one metrics row):
  hsm    : original 17-Feb-2026 Cluster.cs Pass2+Pass3 via ClusterHsmCs2D_step3 MazCluster.exe --points (seed feeds only rnd.Next(N)
           for the Pass-2 random reference point). Generators = final heads.
  hsmA2  : the A2 saved run on the 1M points (read-only from the A2 folder), measured with the same code here.
  lloyd  : sklearn.cluster.KMeans(init='random', n_init=1, algorithm='lloyd', max_iter=300, tol=1e-4, random_state=seed)
  kpp    : sklearn.cluster.KMeans(init='k-means++', n_init=1, algorithm='lloyd', max_iter=300, tol=1e-4, random_state=seed)
  bbd    : k_means_constrained.KMeansConstrained(size_min=floor(N/C), size_max=ceil(N/C), init='k-means++', n_init=1,
           max_iter=300, tol=1e-4, random_state=seed) = Bradley, Bennett & Demiriz (2000) constrained k-means
           (min-cost-flow assignment), implementation by J. Levy-Kramer, PyPI k-means-constrained.
Generators for lloyd/kpp/bbd = final cluster means. Honeycomb metrics = honeycomb_metrics.summarize() (A2 code, unchanged).
Usage: python run_baselines.py <dataset 1M|100k|10k> <C> <method> <seeds e.g. 0-9> 
"""
import sys, os, time, csv, subprocess, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import honeycomb_metrics as hm
A2 = r'G:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step2_Honeycomb_2026-11-30'
PTS1M = os.path.join(A2, 'runs', 'points_N1000000_seed20260217_W1777_H1011_ns3.bin')
EXE = r'G:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step3_Baselines_2026-11-30\ClusterHsmCs2D_step3\MazCluster\bin\Release\MazCluster.exe'  # A3 exe (17 Feb Cluster.cs unchanged), used read-only
BOX = (7.5, 1769.5, 7.5, 1003.5)
SUBSET_SEED = 20261130

def dataset(name):
    d = os.path.join(ROOT, 'data'); os.makedirs(d, exist_ok=True)
    if name == '1M':
        return PTS1M, np.fromfile(PTS1M, dtype='<f8').reshape(-1, 2)
    n = {'100k': 100000, '10k': 10000}[name]
    f = os.path.join(d, f'points_subset{name}_of_N1000000_seed20260217_subsetseed{SUBSET_SEED}.bin')
    if not os.path.exists(f):
        P = np.fromfile(PTS1M, dtype='<f8').reshape(-1, 2)
        perm = np.random.default_rng(SUBSET_SEED).permutation(len(P))
        idx = np.sort(perm[:n]); np.save(f[:-4] + '_indices.npy', idx)
        P[idx].astype('<f8').tofile(f)
    return f, np.fromfile(f, dtype='<f8').reshape(-1, 2)

def evaluate(P, labels, G, C):
    N = len(P)
    sizes = np.bincount(labels, minlength=C)
    mx = np.bincount(labels, P[:, 0], C) / np.maximum(sizes, 1); my = np.bincount(labels, P[:, 1], C) / np.maximum(sizes, 1)
    sse = float(((P[:, 0] - mx[labels]) ** 2 + (P[:, 1] - my[labels]) ** 2).sum())
    _, near = cKDTree(G).query(P, k=1)
    r = hm.summarize(G, sizes.astype(float), BOX)
    r.update(min_size=int(sizes.min()), max_size=int(sizes.max()), N_over_C=N / C,
             min_over_NC=float(sizes.min() / (N / C)), max_over_NC=float(sizes.max() / (N / C)),
             n_empty=int((sizes == 0).sum()), sse_to_mean=sse, voronoi_mismatch_points=int((near != labels).sum()))
    return r

def main():
    ds, C, method, seeds = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    a, b = (int(x) for x in seeds.split('-')) if '-' in seeds else (int(seeds), int(seeds))
    pf, P = dataset(ds); N = len(P)
    rundir = os.path.join(ROOT, 'runs', f'{ds}_C{C:04d}'); os.makedirs(rundir, exist_ok=True)
    out_csv = os.path.join(ROOT, 'results', f'{ds}_C{C:04d}_{method}_s{a}-{b}.csv'); os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    if os.path.exists(out_csv): print('EXISTS, refusing', out_csv); return
    rows = []
    for seed in range(a, b + 1):
        tag = f'{ds}_C{C:04d}_{method}_s{seed}'
        t0 = time.perf_counter(); n_iter = ''
        if method == 'hsm':
            subprocess.run([EXE, '--points', pf, str(C), str(seed), rundir, tag], check=True, stdout=subprocess.DEVNULL)
            labels = np.fromfile(os.path.join(rundir, tag + '_assign.bin'), dtype='<i4').reshape(-1, 2)[:, 1]
            H = np.genfromtxt(os.path.join(rundir, tag + '_heads.csv'), delimiter=',', names=True)
            G = np.column_stack([H['head_x'], H['head_y']])
            meta = dict(l.strip().split('=', 1) for l in open(os.path.join(rundir, tag + '_meta.txt')) if '=' in l)
            t_fit = float(meta['t_clustering_s'])
        elif method == 'hsmA2':
            assert ds == '1M'
            t2 = f'N1000000_C{C:04d}_seed20260217'
            labels = np.fromfile(os.path.join(A2, 'runs', t2 + '_assign.bin'), dtype='<i4').reshape(-1, 2)[:, 1]
            H = np.genfromtxt(os.path.join(A2, 'runs', t2 + '_clusters.csv'), delimiter=',', names=True)
            G = np.column_stack([H['head_x'], H['head_y']])
            meta = dict(l.strip().split('=', 1) for l in open(os.path.join(A2, 'runs', t2 + '_meta.txt')) if '=' in l)
            t_fit = float(meta['t_clustering_s']); seed = 20260217
        else:
            if method in ('lloyd', 'kpp'):
                from sklearn.cluster import KMeans
                km = KMeans(n_clusters=C, init='random' if method == 'lloyd' else 'k-means++', n_init=1, max_iter=300, tol=1e-4,
                            algorithm='lloyd', random_state=seed)
            elif method == 'bbd':
                from k_means_constrained import KMeansConstrained
                km = KMeansConstrained(n_clusters=C, size_min=N // C, size_max=-(-N // C), init='k-means++', n_init=1,
                                       max_iter=300, tol=1e-4, random_state=seed, n_jobs=1)
            km.fit(P); t_fit = time.perf_counter() - t0
            labels = km.labels_.astype(np.int32); G = np.asarray(km.cluster_centers_, float); n_iter = getattr(km, 'n_iter_', '')
            np.save(os.path.join(rundir, tag + '_labels.npy'), labels.astype(np.int16 if C < 32000 else np.int32))
            np.savetxt(os.path.join(rundir, tag + '_centers.csv'), G, delimiter=',', header='x,y', comments='')
        r = dict(dataset=ds, N=N, C=C, method=method, seed=seed, t_fit_s=round(t_fit, 3), n_iter=n_iter)
        r.update(evaluate(P, labels, G, C))
        rows.append(r)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in
               ('method', 'seed', 't_fit_s', 'n_iter', 'n_interior', 'frac6_interior', 'area_cv_interior', 'size_cv_all', 'min_over_NC', 'max_over_NC', 'sse_to_mean', 'voronoi_mismatch_points')}, flush=True)
    with open(out_csv, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

if __name__ == '__main__':
    main()
