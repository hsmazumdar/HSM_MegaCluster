"""Voronoi panels (A2 colour convention: yellow=6, red=5, teal=7, blue=other, grey=boundary).
Usage: python plot_voronoi.py <dataset> <C> <out.png> label=method:seed ...   (method hsmA2|hsm|kpp|lloyd|bbd)"""
import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.spatial import Voronoi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import honeycomb_metrics as hm
A2 = r'G:\PaperSubmissions2026\Cluster35M_InformationScience\HSM_Cluster_Step2_Honeycomb_2026-11-30'
BOX = (7.5, 1769.5, 7.5, 1003.5)
def gens(ds, C, m, s):
    rd = os.path.join(ROOT, 'runs', f'{ds}_C{C:04d}')
    if m == 'hsmA2':
        H = np.genfromtxt(os.path.join(A2, 'runs', f'N1000000_C{C:04d}_seed20260217_clusters.csv'), delimiter=',', names=True)
        return np.column_stack([H['head_x'], H['head_y']])
    if m == 'hsm':
        H = np.genfromtxt(os.path.join(rd, f'{ds}_C{C:04d}_hsm_s{s}_heads.csv'), delimiter=',', names=True)
        return np.column_stack([H['head_x'], H['head_y']])
    return np.loadtxt(os.path.join(rd, f'{ds}_C{C:04d}_{m}_s{s}_centers.csv'), delimiter=',', skiprows=1)
ds, C, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
specs = [a.split('=') for a in sys.argv[4:]]
if os.path.exists(out): sys.exit('EXISTS ' + out)
fig, axes = plt.subplots(len(specs), 1, figsize=(12, 7.2 * len(specs)), dpi=70)
col = {5: '#e76f51', 6: '#e9c46a', 7: '#2a9d8f'}
for ax, (label, ms) in zip(np.atleast_1d(axes), specs):
    m, s = ms.split(':'); G = gens(ds, C, m, s)
    nn, interior, deep, area, nb = hm.cell_metrics(G, BOX)
    Gx = np.vstack([G, [[-1e6, -1e6], [1e6, -1e6], [1e6, 1e6], [-1e6, 1e6]]]); vor = Voronoi(Gx)
    for i in range(len(G)):
        V = vor.vertices[vor.regions[vor.point_region[i]]]; a = np.arctan2(V[:, 1] - G[i, 1], V[:, 0] - G[i, 0]); V = V[np.argsort(a)]
        Pc = hm.clip_rect(V, *BOX)
        if Pc is None: continue
        ax.fill(Pc[:, 0], Pc[:, 1], facecolor=col.get(nn[i], '#8888ff') if interior[i] else '#dddddd', edgecolor='k', lw=0.8)
        if C <= 250: ax.text(G[i, 0], G[i, 1], str(nn[i]), ha='center', va='center', fontsize=7)
    f6 = (nn[interior] == 6).mean()
    ax.set_xlim(0, 1777); ax.set_ylim(1011, 0); ax.set_aspect('equal')
    ax.set_title(f'{label}  ({ds}, C={C}): interior {interior.sum()}, 6-neighbour share {f6:.3f}, interior area CV {area[interior].std()/area[interior].mean():.4f}', fontsize=10)
fig.suptitle('Voronoi of generators (HSM: final heads; k-means/BBD: final means). yellow=6, red=5, teal=7, blue=other, grey=boundary (excluded)', fontsize=10)
plt.tight_layout(rect=[0, 0, 1, 0.985]); plt.savefig(out, bbox_inches='tight'); print('wrote', out)
