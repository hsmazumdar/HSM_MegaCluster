r"""Step 6: aggregate results\<ds>_C<C>_<method>_s<a>-<b>.csv into results\A6_summary[_HHMMSS].csv (never overwrites)."""
import os, glob, csv, time, re, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = os.path.join(ROOT, 'results')
fs = [f for f in sorted(glob.glob(os.path.join(R, '*.csv'))) if re.match(r'^(gmm15k|gmm100k|gmm1M|calif)_C\d{4}_\w+_s\d+-\d+\.csv$', os.path.basename(f))]
rows = [r for f in fs for r in csv.DictReader(open(f))]
keys = ['SSE', 'ClusterSizeCV', 'BalanceError', 'CapacityViolationCount', 'min_over_NC', 'max_over_NC', 't_fit_s', 'n_empty']
g = {}
for r in rows: g.setdefault((r['dataset'], int(r['C']), r['method']), []).append(r)
od = {'gmm15k': 0, 'gmm100k': 1, 'gmm1M': 2, 'calif': 3}; om = {'hsm2mar': 0, 'hsmpy': 1, 'kpp': 2, 'lloyd': 3}
out = []
for k in sorted(g, key=lambda k: (od[k[0]], k[1], om.get(k[2], 9))):
    v = g[k]; o = dict(dataset=k[0], N=v[0]['N'], C=k[1], method=k[2], n_starts=len(v), seeds=' '.join(r['seed'] for r in v))
    for key in keys:
        a = np.array([float(r[key]) for r in v]); o[key + '_mean'] = a.mean(); o[key + '_std'] = a.std(); o[key + '_min'] = a.min(); o[key + '_max'] = a.max()
    out.append(o)
p = os.path.join(R, 'A6_summary.csv')
if os.path.exists(p): p = p[:-4] + time.strftime('_%H%M%S') + '.csv'
with open(p, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print('wrote', p)
for o in out:
    print(f"{o['dataset']}|{o['C']}|{o['method']}|{o['n_starts']}|SSE {o['SSE_mean']:.5g} (min {o['SSE_min']:.5g})|sizeCV {o['ClusterSizeCV_mean']:.3f}±{o['ClusterSizeCV_std']:.3f}|"
          f"bal {o['BalanceError_mean']:.3f}|viol5 {o['CapacityViolationCount_mean']:.1f} ({o['CapacityViolationCount_min']:.0f}-{o['CapacityViolationCount_max']:.0f})|"
          f"size {o['min_over_NC_min']:.3f}-{o['max_over_NC_max']:.3f}|empty {o['n_empty_max']:.0f}|t {o['t_fit_s_mean']:.2f}")
