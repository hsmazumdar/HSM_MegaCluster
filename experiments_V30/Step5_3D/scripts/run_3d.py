r"""Step 5 (A5) 3D runs, 30 Nov 2026. Usage: python run_3d.py <C> <method hsm|lloyd|kpp> <a-b>
Points: runs\N1000000_gen_seed20261201_points_xyz.bin, made by the ClusterHsmCs3Df copy 'gen' mode (original 16 Feb 3D GenerateNodes,
seed 20261201, canvas 1000x1000, node size 5). hsm = the copy's 'points' mode (seed feeds only rnd.Next(N) in Pass 2).
lloyd/kpp = sklearn KMeans(init='random'|'k-means++', n_init=1, algorithm='lloyd', max_iter=300, tol=1e-4, random_state=seed)."""
import sys, os, time, csv, subprocess, numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import honeycomb3d as h3
EXE = os.path.join(ROOT, 'ClusterHsmCs3Df_copy', 'MazCluster', 'bin', 'Release', 'Menu.exe')
PTS = os.path.join(ROOT, 'runs', 'N1000000_gen_seed20261201_points_xyz.bin')
BOX = (8.5, 991.5, 8.5, 991.5, 6.0, 994.0)   # x,y: pad 6 + r 2.5 ; z: [pad, H-pad] as in GenerateNodes

def evaluate(P, labels, G, C):
    N = len(P); sizes = np.bincount(labels, minlength=C)
    M = np.column_stack([np.bincount(labels, P[:, k], C) for k in range(3)]) / np.maximum(sizes, 1)[:, None]
    sse = float(((P - M[labels]) ** 2).sum()); _, near = cKDTree(G).query(P, k=1)
    target = N / C; r = h3.summarize3d(G, sizes.astype(float), BOX)
    r.update(min_size=int(sizes.min()), max_size=int(sizes.max()), min_over_NC=float(sizes.min() / target), max_over_NC=float(sizes.max() / target),
             balance_error=float(np.abs(sizes - target).max() / target), viol_pm5pct=int(((sizes < np.floor(0.95 * target)) | (sizes > np.ceil(1.05 * target))).sum()),
             sse_to_mean=sse, voronoi_mismatch_points=int((near != labels).sum()))
    return r

def main():
    C, method, seeds = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    a, b = (int(x) for x in seeds.split('-'))
    P = np.fromfile(PTS, dtype='<f8').reshape(-1, 3)
    rd = os.path.join(ROOT, 'runs', f'C{C:04d}'); os.makedirs(rd, exist_ok=True)
    out = os.path.join(ROOT, 'results', f'3D_N1000000_C{C:04d}_{method}_s{a}-{b}.csv'); os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out): sys.exit('EXISTS ' + out)
    rows = []
    for seed in range(a, b + 1):
        tag = f'C{C:04d}_{method}_s{seed}'; t0 = time.perf_counter(); n_iter = ''
        if method == 'hsm':
            subprocess.run([EXE, 'points', PTS, str(C), str(seed), rd, tag], check=True, stdout=subprocess.DEVNULL)
            labels = np.fromfile(os.path.join(rd, tag + '_assign.bin'), dtype='<i4').reshape(-1, 2)[:, 1]
            H = np.genfromtxt(os.path.join(rd, tag + '_heads.csv'), delimiter=',', names=True)
            G = np.column_stack([H['head_x'], H['head_y'], H['head_z']])
            meta = dict(l.strip().split('=', 1) for l in open(os.path.join(rd, tag + '_meta.txt')) if '=' in l); t = float(meta['t_clustering_s'])
        else:
            from sklearn.cluster import KMeans
            km = KMeans(n_clusters=C, init='random' if method == 'lloyd' else 'k-means++', n_init=1, max_iter=300, tol=1e-4, algorithm='lloyd', random_state=seed)
            km.fit(P); t = time.perf_counter() - t0; labels = km.labels_.astype(np.int32); G = km.cluster_centers_; n_iter = km.n_iter_
            np.save(os.path.join(rd, tag + '_labels.npy'), labels.astype(np.int16))
            np.savetxt(os.path.join(rd, tag + '_centers.csv'), G, delimiter=',', header='x,y,z', comments='')
        r = dict(N=len(P), C=C, method=method, seed=seed, t_fit_s=round(t, 3), n_iter=n_iter); r.update(evaluate(P, labels, G, C)); rows.append(r)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    r0 = h3.random_ref(C, BOX)
    for r in rows: r.update(r0)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

if __name__ == '__main__':
    main()
