r"""Step 8 (office PC, 1 Dec 2026): Big-N runs for slots S1-S5 of the revision plan.
Usage:
  python run_bign.py gen <N> <seed>                         -> data\uniform_N<N>_seed<seed>_xy.bin (float64 x,y uniform on [0,1000]^2, numpy default_rng(seed))
  python run_bign.py hsm <N> <C> <a-b> [pointseed]          -> paper 2D code, 2 Mar 2026 Cluster.cs unchanged (Step6 points-mode build copy), seeds a..b
  python run_bign.py km  <N> <C> <lloyd|kpp> <a-b> [pointseed] -> sklearn KMeans (init random | k-means++, n_init=1, lloyd, max_iter=300, tol=1e-4)
Per run: wall time, clustering time, peak working set (HSM: the C# process; k-means: this python process, cumulative peak),
sizes, size CV, size/(N/C) range, clusters outside +-5% of N/C, SSE to cluster means, points nearer another generator,
interior Voronoi metrics (A2 honeycomb_metrics.summarize, box [0,1000]^2). One CSV per call in results\; refuses to overwrite."""
import sys, os, time, csv, subprocess, ctypes, numpy as np
from ctypes import wintypes
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import honeycomb_metrics as hm
EXE = os.path.join(ROOT, 'MazCluster_2Mar_pointsmode', 'MazCluster.exe')
BOX = (0.0, 1000.0, 0.0, 1000.0)

class PMC(ctypes.Structure):
    _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD), ('PeakWorkingSetSize', ctypes.c_size_t),
                ('WorkingSetSize', ctypes.c_size_t), ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t),
                ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t), ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
                ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t)]
def peak_ws_gb(handle):
    c = PMC(); c.cb = ctypes.sizeof(PMC)
    ctypes.windll.psapi.GetProcessMemoryInfo(wintypes.HANDLE(handle), ctypes.byref(c), c.cb)
    return c.PeakWorkingSetSize / 2**30, c.PeakPagefileUsage / 2**30
def self_peak_gb():
    return peak_ws_gb(ctypes.windll.kernel32.GetCurrentProcess())

def pts_path(N, s): return os.path.join(ROOT, 'data', f'uniform_N{N}_seed{s}_xy.bin')

def gen(N, s):
    p = pts_path(N, s); os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p): print('EXISTS', p); return
    rg = np.random.default_rng(s); t0 = time.perf_counter()
    with open(p + '.part', 'wb') as f:
        left = N
        while left:
            k = min(left, 5_000_000); rg.uniform(0.0, 1000.0, (k, 2)).astype('<f8').tofile(f); left -= k
    os.replace(p + '.part', p); print(f'gen N={N} seed={s} {time.perf_counter()-t0:.1f}s -> {p}', flush=True)

def evaluate(X, lab, G, C):
    N = len(X); s = np.bincount(lab, minlength=C).astype(np.int64); t = N / C
    M = np.column_stack([np.bincount(lab, X[:, k], C) for k in range(2)]) / np.maximum(s, 1)[:, None]
    sse = 0.0
    for i in range(0, N, 5_000_000):
        d = X[i:i+5_000_000] - M[lab[i:i+5_000_000]]; sse += float((d * d).sum())
    from scipy.spatial import cKDTree
    tr = cKDTree(G); mm = 0
    for i in range(0, N, 5_000_000):
        _, nn = tr.query(X[i:i+5_000_000], k=1, workers=8); mm += int((nn != lab[i:i+5_000_000]).sum())
    r = dict(min_size=int(s.min()), max_size=int(s.max()), min_over_NC=s.min() / t, max_over_NC=s.max() / t,
             size_cv_all=float(s.std() / s.mean()), out_pm5pct=int(((s < np.floor(0.95 * t)) | (s > np.ceil(1.05 * t))).sum()),
             n_empty=int((s == 0).sum()), sse_to_mean=sse, voronoi_mismatch_points=mm)
    hc = hm.summarize(G, s.astype(float), BOX); r.update({k: v for k, v in hc.items()})
    return r

def write(out, rows):
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r))); w.writeheader(); w.writerows(rows)

def main():
    mode = sys.argv[1]
    if mode == 'gen': return gen(int(sys.argv[2]), int(sys.argv[3]))
    N, C = int(sys.argv[2]), int(sys.argv[3])
    if mode == 'hsm': method, seeds, ps = 'hsm2mar', sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 20261201
    else: method, seeds, ps = sys.argv[4], sys.argv[5], int(sys.argv[6]) if len(sys.argv) > 6 else 20261201
    a, b = (int(x) for x in seeds.split('-'))
    pf = pts_path(N, ps); rd = os.path.join(ROOT, 'runs', f'N{N}_C{C:04d}'); os.makedirs(rd, exist_ok=True)
    out = os.path.join(ROOT, 'results', f'N{N}_C{C:04d}_{method}_s{a}-{b}.csv'); os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out): sys.exit('EXISTS ' + out)
    t0 = time.perf_counter(); X = np.fromfile(pf, dtype='<f8').reshape(-1, 2); t_load = time.perf_counter() - t0
    rows = []
    for seed in range(a, b + 1):
        tag = f'N{N}_C{C:04d}_{method}_s{seed}'; r = dict(N=N, C=C, method=method, seed=seed, points_file=os.path.basename(pf))
        if method == 'hsm2mar':
            t0 = time.perf_counter()
            p = subprocess.Popen([EXE, '--points', pf, str(C), str(seed), rd, tag, 'deterministic'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            rc = p.wait(); wall = time.perf_counter() - t0
            pk, pkpf = peak_ws_gb(int(p._handle))
            if rc != 0: raise SystemExit(f'exe rc={rc} {tag}')
            meta = dict(l.strip().split('=', 1) for l in open(os.path.join(rd, tag + '_meta.txt')) if '=' in l)
            lab = np.fromfile(os.path.join(rd, tag + '_assign.bin'), dtype='<i4')
            H = np.genfromtxt(os.path.join(rd, tag + '_heads.csv'), delimiter=',', names=True)
            G = np.column_stack([H['head_x'], H['head_y']]).astype(float)
            r.update(t_wall_s=round(wall, 3), t_clustering_s=float(meta['t_clustering_s']), peak_ws_gb=round(pk, 3), peak_commit_gb=round(pkpf, 3), n_iter='')
        else:
            from sklearn.cluster import KMeans
            t0 = time.perf_counter()
            km = KMeans(n_clusters=C, init='random' if method == 'lloyd' else 'k-means++', n_init=1, max_iter=300, tol=1e-4, algorithm='lloyd', random_state=seed)
            km.fit(X); wall = time.perf_counter() - t0; lab = km.labels_.astype(np.int32); G = km.cluster_centers_
            np.save(os.path.join(rd, tag + '_labels.npy'), lab.astype(np.int16)); np.savetxt(os.path.join(rd, tag + '_centers.csv'), G, delimiter=',', header='x,y', comments='')
            pk, pkpf = self_peak_gb()
            r.update(t_wall_s=round(wall, 3), t_clustering_s=round(wall, 3), peak_ws_gb=round(pk, 3), peak_commit_gb=round(pkpf, 3), n_iter=int(km.n_iter_))
        r['t_load_points_s'] = round(t_load, 2)
        r.update(evaluate(X, lab, G, C)); rows.append(r)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
        write(out + '.partial', rows)
    os.replace(out + '.partial', out)

if __name__ == '__main__':
    main()
