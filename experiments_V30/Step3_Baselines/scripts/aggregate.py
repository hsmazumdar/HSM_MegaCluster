"""Aggregate Step 3 results/*.csv -> summary_by_method.csv and all_starts.csv (refuses to overwrite)."""
import os, glob, csv, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, 'results', '*.csv'))):
    rows += list(csv.DictReader(open(f)))
keys = ['frac6_interior', 'frac6_deep', 'area_cv_interior', 'psi6_interior', 'size_cv_interior', 'size_cv_all', 'min_over_NC', 'max_over_NC', 'sse_to_mean', 't_fit_s']
out = []
groups = {}
for r in rows: groups.setdefault((r['dataset'], int(r['C']), r['method']), []).append(r)
order = {'1M': 0, '100k': 1, '10k': 2}; morder = {'hsmA2': 0, 'hsm': 1, 'kpp': 2, 'lloyd': 3, 'bbd': 4}
for (ds, C, m) in sorted(groups, key=lambda k: (order[k[0]], k[1], morder[k[2]])):
    g = groups[(ds, C, m)]
    sse = np.array([float(r['sse_to_mean']) for r in g]); ib, iw = int(sse.argmin()), int(sse.argmax())
    o = dict(dataset=ds, N=g[0]['N'], C=C, method=m, n_starts=len(g), n_interior_mean=np.mean([int(r['n_interior']) for r in g]))
    for k in keys:
        v = np.array([float(r[k]) for r in g])
        o[k + '_mean'] = float(np.nanmean(v)); o[k + '_std'] = float(np.nanstd(v)) if len(v) > 1 else ''
        o[k + '_best_sse'] = float(v[ib]); o[k + '_worst_sse'] = float(v[iw])
    o['best_sse_seed'] = g[ib]['seed']; o['worst_sse_seed'] = g[iw]['seed']
    o['voronoi_mismatch_points_max'] = max(int(r['voronoi_mismatch_points']) for r in g)
    out.append(o)
for name, data in [('summary_by_method.csv', out), ('all_starts.csv', rows)]:
    p = os.path.join(ROOT, name)
    if os.path.exists(p): p = p[:-4] + '_' + __import__('time').strftime('%H%M%S') + '.csv'
    allk = list(dict.fromkeys(k for d in data for k in d.keys()))
    with open(p, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=allk); w.writeheader(); w.writerows(data)
    print('wrote', p)
for o in out:
    print(f"{o['dataset']:>4} C={o['C']:<4} {o['method']:<5} n={o['n_starts']:<2} int={o['n_interior_mean']:.0f} "
          f"f6={o['frac6_interior_mean']:.3f}±{o['frac6_interior_std'] if o['frac6_interior_std']=='' else round(o['frac6_interior_std'],3)} "
          f"[best {o['frac6_interior_best_sse']:.3f} worst {o['frac6_interior_worst_sse']:.3f}] "
          f"areaCV={o['area_cv_interior_mean']:.4f} psi6={o['psi6_interior_mean']:.3f} sizeCV={o['size_cv_all_mean']:.4f} "
          f"min/max={o['min_over_NC_mean']:.3f}/{o['max_over_NC_mean']:.3f} SSE={o['sse_to_mean_mean']:.6g} (best {o['sse_to_mean_best_sse']:.6g}) t={o['t_fit_s_mean']:.1f}s")
