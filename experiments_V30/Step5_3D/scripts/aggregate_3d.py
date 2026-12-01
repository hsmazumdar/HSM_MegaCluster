r"""Step 5: summarise results\3D_N1000000_C####_<method>_s0-9.csv -> results\A5_summary_3D[_HHMMSS].csv (never overwrites)."""
import os, glob, csv, time, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = os.path.join(ROOT, 'results')
rows = [r for f in sorted(glob.glob(os.path.join(R, '3D_N1000000_C*_s*-*.csv'))) for r in csv.DictReader(open(f))]
g = {}
for r in rows: g.setdefault((int(r['C']), r['method']), []).append(r)
num = lambda r, k: float(r[k]) if r.get(k, '') not in ('', None) else np.nan
keys = ['n_interior', 'mean_faces_interior', 'std_faces_interior', 'frac14_interior', 'frac12_interior', 'volume_cv_interior', 'size_cv_all',
        'min_over_NC', 'max_over_NC', 'viol_pm5pct', 'balance_error', 'sse_to_mean', 'voronoi_mismatch_points', 't_fit_s']
out = []
for k in sorted(g, key=lambda k: (k[0], {'hsm': 0, 'kpp': 1, 'lloyd': 2}.get(k[1], 9))):
    v = g[k]; o = dict(C=k[0], method=k[1], n_starts=len(v))
    for key in keys:
        a = np.array([num(r, key) for r in v]); o[key + '_mean'] = np.nanmean(a); o[key + '_std'] = np.nanstd(a); o[key + '_min'] = np.nanmin(a); o[key + '_max'] = np.nanmax(a)
    o['n_distinct_results'] = len({r['sse_to_mean'] for r in v})
    for key in v[0]:
        if key.startswith('ref_'): o[key] = v[0][key]
    out.append(o)
p = os.path.join(R, 'A5_summary_3D.csv')
if os.path.exists(p): p = p[:-4] + time.strftime('_%H%M%S') + '.csv'
with open(p, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(x for o in out for x in o))); w.writeheader(); w.writerows(out)
print('wrote', p)
for o in out:
    print(f"C{o['C']}|{o['method']}|n{o['n_starts']}|distinct {o['n_distinct_results']}|int {o['n_interior_mean']:.0f}|faces {o['mean_faces_interior_mean']:.2f}±{o['std_faces_interior_mean']:.2f} "
          f"(mean range {o['mean_faces_interior_min']:.2f}-{o['mean_faces_interior_max']:.2f})|f14 {o['frac14_interior_mean']:.3f}±{o['frac14_interior_std']:.3f}|volCV {o['volume_cv_interior_mean']:.4f}|"
          f"sizeCV {o['size_cv_all_mean']:.4f}±{o['size_cv_all_std']:.4f}|size {o['min_over_NC_min']:.3f}-{o['max_over_NC_max']:.3f}|out5 {o['viol_pm5pct_mean']:.1f} ({o['viol_pm5pct_min']:.0f}-{o['viol_pm5pct_max']:.0f})|"
          f"SSE {o['sse_to_mean_mean']:.5g} (min {o['sse_to_mean_min']:.5g})|mm max {o['voronoi_mismatch_points_max']:.0f}|t {o['t_fit_s_mean']:.1f} ({o['t_fit_s_min']:.1f}-{o['t_fit_s_max']:.1f})")
print({k: v for k, v in out[0].items() if k.startswith('ref_')})
print({k: v for k, v in out[-1].items() if k.startswith('ref_')})
