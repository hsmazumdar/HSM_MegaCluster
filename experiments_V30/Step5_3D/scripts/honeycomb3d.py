"""3D cell-regularity metrics for Step 5 (A5), 30 Nov 2026. Analogue of A2 honeycomb_metrics.py in 3D.
Generators G (C x 3). Voronoi via scipy.spatial.Voronoi with 8 far corner points so all regions are finite.
INTERIOR cell = every Voronoi vertex strictly inside the point box. Faces = number of Voronoi neighbours.
A regular 3D 'honeycomb' for equal-volume optimal quantisation is the BCC lattice (truncated octahedra, 14 faces each);
FCC gives rhombic dodecahedra (12 faces). Poisson-random generators give mean ~15.5 faces with a broad spread.
Reported: n_interior, frac12, frac14, mean/std faces, volume CV (ConvexHull of the cell), size CV, and a random reference."""
import numpy as np
from scipy.spatial import Voronoi, ConvexHull

def cells3d(G, box):
    x0, x1, y0, y1, z0, z1 = box; C = len(G); far = 1e6
    corners = np.array([[sx, sy, sz] for sx in (-far, far) for sy in (-far, far) for sz in (-far, far)])
    vor = Voronoi(np.vstack([G, corners]))
    nb = np.zeros(C, int)
    for a, b in vor.ridge_points:
        if a < C: nb[a] += 1
        if b < C: nb[b] += 1
    interior = np.zeros(C, bool); vol = np.full(C, np.nan); eps = 1e-9
    for i in range(C):
        reg = vor.regions[vor.point_region[i]]
        if -1 in reg or len(reg) < 4: continue
        V = vor.vertices[reg]
        if ((V[:, 0] > x0 + eps) & (V[:, 0] < x1 - eps) & (V[:, 1] > y0 + eps) & (V[:, 1] < y1 - eps) & (V[:, 2] > z0 + eps) & (V[:, 2] < z1 - eps)).all():
            interior[i] = True; vol[i] = ConvexHull(V).volume
    return nb, interior, vol

def cv(a):
    a = np.asarray(a, float); a = a[~np.isnan(a)]
    return float(a.std() / a.mean()) if len(a) and a.mean() else float('nan')

def summarize3d(G, sizes, box):
    nb, interior, vol = cells3d(G, box); m = interior
    r = dict(n_interior=int(m.sum()), n_boundary=int((~m).sum()))
    if m.any():
        f = nb[m]
        r.update(frac12_interior=float((f == 12).mean()), frac14_interior=float((f == 14).mean()),
                 mean_faces_interior=float(f.mean()), std_faces_interior=float(f.std()), volume_cv_interior=cv(vol[m]))
        if sizes is not None: r['size_cv_interior'] = cv(np.asarray(sizes, float)[m])
    else:
        r.update(frac12_interior=np.nan, frac14_interior=np.nan, mean_faces_interior=np.nan, std_faces_interior=np.nan, volume_cv_interior=np.nan)
    if sizes is not None: r['size_cv_all'] = cv(sizes)
    return r

def random_ref(C, box, draws=10):
    out = []
    for k in range(draws):
        rg = np.random.default_rng(12345 + k)
        G = np.column_stack([rg.uniform(box[0], box[1], C), rg.uniform(box[2], box[3], C), rg.uniform(box[4], box[5], C)])
        out.append(summarize3d(G, None, box))
    return {('ref_random_' + k): float(np.nanmean([o[k] for o in out])) for k in ('frac14_interior', 'mean_faces_interior', 'std_faces_interior', 'volume_cv_interior', 'n_interior')}

if __name__ == '__main__':
    # self-test: BCC lattice -> all interior cells 14 faces, volume CV 0
    a = 50.0; pts = []
    for i in range(20):
        for j in range(20):
            for k in range(20):
                pts.append((i * a, j * a, k * a)); pts.append((i * a + a / 2, j * a + a / 2, k * a + a / 2))
    G = np.array(pts) + 3 + np.random.default_rng(0).normal(0, 1e-6, (len(pts), 3))
    print('BCC', summarize3d(G, None, (0, 1000, 0, 1000, 0, 1000)))
    print('random', random_ref(1000, (0, 1000, 0, 1000, 0, 1000), 3))
