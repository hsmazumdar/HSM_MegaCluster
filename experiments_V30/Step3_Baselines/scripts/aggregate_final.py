"""Step 3: aggregate per-start result CSVs (results/<ds>_C<C>_<method>_s<a>-<b>.csv) into
results/metrics_all_baselines.csv (mean, std, min, max, best-SSE start, worst-SSE start per dataset/C/method)
and results/all_starts_combined.csv. Refuses to overwrite: if a target exists, a timestamped name is used."""
import os, glob, csv, time, re, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'results')
files = [f for f in sorted(glob.glob(os.path.join(R, '*.csv'))) if re.match(r'^(1M|100k|10k)_C\d{4}_\w+_s\d+-\d+\.csv$', os.path.basename(f))]
rows = [dict(r, source_file=os.path.basename(f)) for f in files for r in csv.DictReader(open(f))]
keys = ['frac6_interior', 'frac6_deep', 'area_cv_interior', 'psi6_interior', 'size_cv_interior', 'size_cv_all',
        'min_over_NC', 'max_over_NC', 'sse_to_mean', 'voronoi_mismatch_points', 't_fit_s']
groups = {}
for r in rows: groups.setdefault((r['dataset'], int(r['C']), r['method']), []).append(r)
od = {'1M': 0, '100k': 1, '10k': 2}; om = {'hsmA2': 0, 'hsm': 1, 'kpp': 2, 'lloyd': 3, 'bbd': 4}
out = []
for k in sorted(groups, key=lambda k: (od[k[0]], k[1], om[k[2]])):
    g = groups[k]; sse = np.array([float(r['sse_to_mean']) for r in g]); ib, iw = int(sse.argmin()), int(sse.argmax())
    o = dict(dataset=k[0], N=g[0]['N'], C=k[1], method=k[2], n_starts=len(g), seeds=' '.join(r['seed'] for r in g),
             n_interior_mean=float(np.mean([int(r['n_interior']) for r in g])), n_boundary_mean=float(np.mean([int(r['n_boundary']) for r in g])),
             best_sse_seed=g[ib]['seed'], worst_sse_seed=g[iw]['seed'])
    for key in keys:
        v = np.array([float(r[key]) for r in g])
        o[key + '_mean'] = float(np.nanmean(v)); o[key + '_std'] = float(np.nanstd(v)); o[key + '_min'] = float(np.nanmin(v))
        o[key + '_max'] = float(np.nanmax(v)); o[key + '_bestSSE'] = float(v[ib]); o[key + '_worstSSE'] = float(v[iw])
    out.append(o)
def write(name, data):
    p = os.path.join(R, name)
    if os.path.exists(p): p = p[:-4] + time.strftime('_%H%M%S') + '.csv'
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for d in data for k in d))); w.writeheader(); w.writerows(data)
    print('wrote', p)
write('metrics_all_baselines.csv', out); write('all_starts_combined.csv', rows)
for o in out:
    print(f"{o['dataset']}|{o['C']}|{o['method']}|{o['n_starts']}|{o['n_interior_mean']:.0f}|"
          f"{o['frac6_interior_mean']:.3f}±{o['frac6_interior_std']:.3f} ({o['frac6_interior_min']:.3f}-{o['frac6_interior_max']:.3f}; best {o['frac6_interior_bestSSE']:.3f})|"
          f"{o['area_cv_interior_mean']:.4f}|{o['psi6_interior_mean']:.3f}|{o['size_cv_all_mean']:.4f}±{o['size_cv_all_std']:.4f}|"
          f"{o['min_over_NC_min']:.3f}-{o['max_over_NC_max']:.3f}|{o['sse_to_mean_mean']:.5g} (best {o['sse_to_mean_min']:.5g})|{o['voronoi_mismatch_points_max']:.0f}|{o['t_fit_s_mean']:.1f}")
