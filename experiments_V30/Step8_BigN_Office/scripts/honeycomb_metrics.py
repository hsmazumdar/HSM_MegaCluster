"""HSM-Cluster Step 2 honeycomb metrics (30 Nov 2026).
Reads the saved run files written by the headless MazCluster copy and measures, for the
Pass-3 cluster heads (generators):
  * Voronoi/Delaunay neighbour counts, interior cells only
  * cell-area CV (Voronoi cells clipped to the point domain), cluster-size CV
  * independent check that each point's saved Pass-3 cluster == nearest final head (cKDTree)
Interior rule: a cell is INTERIOR if its Voronoi region is finite and every vertex lies strictly
inside the point domain box [x0,x1]x[y0,y1] (so the cell is not cut by the boundary).
'deep interior' = interior and none of its Voronoi neighbours is a boundary cell.
Point domain box: x in [pad+r, W-pad-r], y in [pad+r, H-pad-r] with pad=6, r=node_size/2
(the GenerateNodes sampling limits).
Reference (computed, not from literature): same metrics for C uniform-random generators in the same box,
averaged over 20 draws (seed 12345+k). Usage: python honeycomb_metrics.py <runs_dir> <out_csv>
"""
import sys, os, glob, csv, numpy as np
from scipy.spatial import Voronoi, cKDTree

def read_meta(p):
    d = {}
    for line in open(p):
        if '=' in line:
            k, v = line.rstrip('\n').split('=', 1); d[k] = v
    return d

def poly_area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))

def clip_rect(P, x0, x1, y0, y1):
    def clip(P, inside, inter):
        out = []
        n = len(P)
        for i in range(n):
            a, b = P[i - 1], P[i]
            ia, ib = inside(a), inside(b)
            if ib:
                if not ia: out.append(inter(a, b))
                out.append(b)
            elif ia:
                out.append(inter(a, b))
        return out
    def ix(a, b, X):
        t = (X - a[0]) / (b[0] - a[0]); return (X, a[1] + t * (b[1] - a[1]))
    def iy(a, b, Y):
        t = (Y - a[1]) / (b[1] - a[1]); return (a[0] + t * (b[0] - a[0]), Y)
    P = [tuple(p) for p in P]
    for inside, inter in [(lambda p: p[0] >= x0, lambda a, b: ix(a, b, x0)), (lambda p: p[0] <= x1, lambda a, b: ix(a, b, x1)),
                          (lambda p: p[1] >= y0, lambda a, b: iy(a, b, y0)), (lambda p: p[1] <= y1, lambda a, b: iy(a, b, y1))]:
        if not P: break
        P = clip(P, inside, inter)
    return np.array(P) if len(P) >= 3 else None

def cell_metrics(G, box):
    x0, x1, y0, y1 = box
    C = len(G)
    # mirror-free approach: add 4 far points so every original region is finite
    far = 1e6
    Gx = np.vstack([G, [[-far, -far], [far, -far], [far, far], [-far, far]]])
    vor = Voronoi(Gx)
    nb = [set() for _ in range(C)]
    for (a, b) in vor.ridge_points:
        if a < C and b < C: nb[a].add(b); nb[b].add(a)
    interior = np.zeros(C, bool); area = np.zeros(C)
    eps = 1e-9
    for i in range(C):
        reg = vor.regions[vor.point_region[i]]
        V = vor.vertices[reg]
        ins = (V[:, 0] > x0 + eps) & (V[:, 0] < x1 - eps) & (V[:, 1] > y0 + eps) & (V[:, 1] < y1 - eps)
        # order vertices by angle around generator
        ang = np.arctan2(V[:, 1] - G[i, 1], V[:, 0] - G[i, 0]); V = V[np.argsort(ang)]
        if -1 not in reg and ins.all():
            interior[i] = True; area[i] = poly_area(V)
        else:
            Pc = clip_rect(V, x0, x1, y0, y1); area[i] = poly_area(Pc) if Pc is not None else 0.0
    nn = np.array([len(s) for s in nb])
    deep = np.array([interior[i] and all(interior[j] for j in nb[i]) for i in range(C)])
    return nn, interior, deep, area, nb

def cv(a):
    a = np.asarray(a, float); return float(a.std() / a.mean()) if len(a) and a.mean() else float('nan')

def psi6(G, nb, mask):
    vals = []
    for i in np.where(mask)[0]:
        d = G[list(nb[i])] - G[i]; th = np.arctan2(d[:, 1], d[:, 0])
        vals.append(abs(np.exp(6j * th).mean()))
    return float(np.mean(vals)) if vals else float('nan')

def summarize(G, sizes, box):
    nn, interior, deep, area, nb = cell_metrics(G, box)
    r = {}
    r['n_interior'] = int(interior.sum()); r['n_boundary'] = int((~interior).sum()); r['n_deep_interior'] = int(deep.sum())
    for tag, m in [('interior', interior), ('deep', deep)]:
        r[f'frac6_{tag}'] = float((nn[m] == 6).mean()) if m.any() else float('nan')
        r[f'frac5_{tag}'] = float((nn[m] == 5).mean()) if m.any() else float('nan')
        r[f'frac7_{tag}'] = float((nn[m] == 7).mean()) if m.any() else float('nan')
        r[f'mean_nb_{tag}'] = float(nn[m].mean()) if m.any() else float('nan')
        r[f'area_cv_{tag}'] = cv(area[m]) if m.any() else float('nan')
        r[f'psi6_{tag}'] = psi6(G, nb, m)
        if sizes is not None:
            r[f'size_cv_{tag}'] = cv(sizes[m]) if m.any() else float('nan')
    r['area_cv_all_clipped'] = cv(area)
    if sizes is not None: r['size_cv_all'] = cv(sizes)
    return r

def main(runs, out_csv):
    rows = []
    for mp in sorted(glob.glob(os.path.join(runs, 'N*_meta.txt'))):
        m = read_meta(mp); N = int(m['N']); C = int(m['C']); seed = int(m['seed'])
        W = float(m['canvas_w']); H = float(m['canvas_h']); ns = float(m['node_size']); pad = float(m['padding'])
        box = (pad + ns / 2, W - pad - ns / 2, pad + ns / 2, H - pad - ns / 2)
        tag = os.path.basename(mp)[:-9]
        cl = list(csv.DictReader(open(os.path.join(runs, tag + '_clusters.csv'))))
        G = np.array([[float(c['head_x']), float(c['head_y'])] for c in cl])
        s3 = np.array([int(c['size_pass3']) for c in cl]); s2 = np.array([int(c['size_pass2']) for c in cl])
        tgt = np.array([int(c['pass2_target']) for c in cl])
        pts = np.fromfile(os.path.join(runs, m['points_file']), dtype='<f8').reshape(-1, 2)
        asg = np.fromfile(os.path.join(runs, tag + '_assign.bin'), dtype='<i4').reshape(-1, 2)
        _, nearest = cKDTree(G).query(pts, k=1)
        mismatch = int((nearest != asg[:, 1]).sum())
        r = dict(N=N, C=C, seed=seed, canvas=f'{int(W)}x{int(H)}', source='ClusterHsmCs2D 17Feb2026 Cluster.cs (unchanged) + HeadlessRun.cs', kind='rerun (not original Feb assignment)')
        r.update(summarize(G, s3, box))
        r['min_size'] = int(s3.min()); r['max_size'] = int(s3.max()); r['N_over_C'] = N / C
        r['min_over_NC'] = s3.min() / (N / C); r['max_over_NC'] = s3.max() / (N / C)
        r['pass2_equal_sizes'] = bool((s2 == tgt).all()); r['pass2_size_range'] = f'{s2.min()}-{s2.max()}'
        r['pass2_equal_preserved_after_pass3'] = bool((s3 == tgt).all())
        r['n_clusters_size_changed_p2_to_p3'] = int((s3 != s2).sum())
        r['points_reassigned_p2_to_p3'] = int((asg[:, 0] != asg[:, 1]).sum())
        r['kdtree_nearest_head_mismatch'] = mismatch
        r['sse_to_centroid'] = float(m['sse_to_centroid']); r['sse_to_head'] = float(m['sse_to_head'])
        r['t_pass2_s'] = float(m['t_pass2_s']); r['t_pass3_s'] = float(m['t_pass3_s']); r['t_clustering_s'] = float(m['t_clustering_s'])
        r['sparse_dm_built'] = m['sparse_dm_built']
        # random-generator reference in same box
        refs = []
        for k in range(20):
            rg = np.random.default_rng(12345 + k)
            Gr = np.column_stack([rg.uniform(box[0], box[1], C), rg.uniform(box[2], box[3], C)])
            refs.append(summarize(Gr, None, box))
        r['ref_random_frac6_interior'] = float(np.nanmean([q['frac6_interior'] for q in refs]))
        r['ref_random_area_cv_interior'] = float(np.nanmean([q['area_cv_interior'] for q in refs]))
        r['ref_random_psi6_interior'] = float(np.nanmean([q['psi6_interior'] for q in refs]))
        rows.append(r); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    rows.sort(key=lambda r: (r['N'], r['C']))
    if os.path.exists(out_csv):
        print('EXISTS, not overwriting', out_csv); return
    with open(out_csv, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
