r"""Step 6 (A6), 30 Nov 2026: non-uniform 2D data. Usage: python run_a6.py <dataset> <C> <method> <a-b>
datasets: gmm15k, gmm100k, gmm1M  = repo make_gmm(n, 2, 50, seed=42) (E5 / E1 Gaussian mixture: 50 centres ~N(0,3^2), sd 0.7)
          calif = California Housing longitude/latitude (sklearn fetch_california_housing; Pace & Barry 1997), N=20640, raw degrees
methods:  hsm2mar = paper 2D C# (2 Mar 2026 Cluster.cs unchanged) via --points (seed -> _rnd, init_mode deterministic as in repo E1)
          lloyd / kpp = sklearn KMeans(init='random'|'k-means++', n_init=1, algorithm='lloyd', max_iter=300, tol=1e-4, random_state=seed)
          hsmpy = repo python/run_experiments.py hsm_python(X, C, K=40, w=400, rho=0.05, seed) (the GitHub E5/E6 'HSM-Python';
                  it has Nmin/Nmax capacity bounds and is NOT the C# algorithm)
metrics: repo cluster_metrics (SSE, size CV, BalanceError=max|size-N/C|/(N/C), CapacityViolationCount at (1+-0.05)N/C) + time."""
import sys, os, time, csv, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'repo_copy', 'python'))
import run_experiments as rx
EXE = os.path.join(ROOT, 'MegaClusterHsm_2Mar_copy', 'MazCluster', 'bin', 'Release', 'MazCluster.exe')

def dataset(name):
    d = os.path.join(ROOT, 'data'); os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f'{name}_xy.bin')
    if not os.path.exists(f):
        if name.startswith('gmm'):
            n = {'gmm15k': 15000, 'gmm100k': 100000, 'gmm1M': 1000000}[name]; X = rx.make_gmm(n, 2, 50, 42)
        elif name == 'calif':
            from sklearn.datasets import fetch_california_housing
            data = fetch_california_housing(data_home=os.path.join(d, 'sklearn_data'))
            cols = list(data.feature_names); X = data.data[:, [cols.index('Longitude'), cols.index('Latitude')]].astype(float)
        X.astype('<f8').tofile(f)
    return f, np.fromfile(f, dtype='<f8').reshape(-1, 2)

def main():
    ds, C, method, seeds = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    a, b = (int(x) for x in seeds.split('-'))
    pf, X = dataset(ds); N = len(X); target = N / C
    nmin, nmax = int(np.floor(0.95 * target)), int(np.ceil(1.05 * target))
    rd = os.path.join(ROOT, 'runs', f'{ds}_C{C:04d}'); os.makedirs(rd, exist_ok=True)
    out = os.path.join(ROOT, 'results', f'{ds}_C{C:04d}_{method}_s{a}-{b}.csv'); os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out): sys.exit('EXISTS ' + out)
    rows = []
    for seed in range(a, b + 1):
        tag = f'{ds}_C{C:04d}_{method}_s{seed}'; t0 = time.perf_counter(); note = ''
        if method == 'hsm2mar':
            subprocess.run([EXE, '--points', pf, str(C), str(seed), rd, tag, 'deterministic'], check=True, stdout=subprocess.DEVNULL)
            lab = np.fromfile(os.path.join(rd, tag + '_assign.bin'), dtype='<i4')
            meta = dict(l.strip().split('=', 1) for l in open(os.path.join(rd, tag + '_meta.txt')) if '=' in l); t = float(meta['t_clustering_s'])
        elif method in ('lloyd', 'kpp'):
            from sklearn.cluster import KMeans
            km = KMeans(n_clusters=C, init='random' if method == 'lloyd' else 'k-means++', n_init=1, max_iter=300, tol=1e-4, algorithm='lloyd', random_state=seed)
            lab = km.fit_predict(X).astype(np.int32); t = time.perf_counter() - t0; note = f'n_iter={km.n_iter_}'
        elif method == 'hsmpy':
            lab, t, _, _, _ = rx.hsm_python(X, C, K=40, w=400, rho=0.05, seed=seed); lab = np.asarray(lab, np.int32)
        np.save(os.path.join(rd, tag + '_labels.npy'), lab.astype(np.int16 if C < 32000 else np.int32))
        m = rx.cluster_metrics(X, lab, C, nmin, nmax)
        r = dict(dataset=ds, N=N, C=C, method=method, seed=seed, t_fit_s=round(t, 3), n_empty=int((np.bincount(lab, minlength=C) == 0).sum()), note=note)
        r.update(m); r['min_over_NC'] = m['MinClusterSize'] / target; r['max_over_NC'] = m['MaxClusterSize'] / target
        rows.append(r); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

if __name__ == '__main__':
    main()
