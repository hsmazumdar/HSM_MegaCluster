r"""Step 5 figures: XY/XZ/YZ projections and a 3D view, coloured by cluster (60,000-point random subsample, seed 0).
Usage: python plot3d.py <C> <method> <seed> <out_prefix>"""
import sys, os, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
C, m, s, outp = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
P = np.fromfile(os.path.join(ROOT, 'runs', 'N1000000_gen_seed20261201_points_xyz.bin'), dtype='<f8').reshape(-1, 3)
rd = os.path.join(ROOT, 'runs', f'C{C:04d}'); tag = f'C{C:04d}_{m}_s{s}'
if m == 'hsm':
    lab = np.fromfile(os.path.join(rd, tag + '_assign.bin'), dtype='<i4').reshape(-1, 2)[:, 1]
    H = np.genfromtxt(os.path.join(rd, tag + '_heads.csv'), delimiter=',', names=True); G = np.column_stack([H['head_x'], H['head_y'], H['head_z']])
else:
    lab = np.load(os.path.join(rd, tag + '_labels.npy')).astype(int); G = np.loadtxt(os.path.join(rd, tag + '_centers.csv'), delimiter=',', skiprows=1)
idx = np.random.default_rng(0).choice(len(P), 60000, replace=False)
cmap = plt.get_cmap('tab20'); col = cmap((lab[idx] * 7919 % 20) / 20)
for f in [outp + '_projections.png', outp + '_3d.png']:
    if os.path.exists(f): sys.exit('EXISTS ' + f)
fig, ax = plt.subplots(1, 3, figsize=(18, 6), dpi=80)
for a, (i, j, nm) in zip(ax, [(0, 1, 'XY'), (0, 2, 'XZ'), (1, 2, 'YZ')]):
    a.scatter(P[idx, i], P[idx, j], c=col, s=1, linewidths=0); a.scatter(G[:, i], G[:, j], c='k', s=6)
    a.set_title(f'{nm} projection'); a.set_aspect('equal')
fig.suptitle(f'3D {m} seed {s}, N=1,000,000, C={C} (60k-point subsample; black = generators). Projections overlap clusters at different depths.')
plt.tight_layout(); plt.savefig(outp + '_projections.png', bbox_inches='tight'); plt.close()
fig = plt.figure(figsize=(9, 9), dpi=80); a = fig.add_subplot(111, projection='3d')
a.scatter(P[idx, 0], P[idx, 1], P[idx, 2], c=col, s=0.5, linewidths=0); a.scatter(G[:, 0], G[:, 1], G[:, 2], c='k', s=8)
a.view_init(elev=25, azim=35); a.set_title(f'3D view: {m} seed {s}, C={C}')
plt.savefig(outp + '_3d.png', bbox_inches='tight'); print('wrote', outp)
