r"""Step8 largestN (1 Dec 2026): largest N the 2 Mar HSM code can do on this 64 GB office PC (C=100, 1 rep, seed 0).
Exe = CHUNKED-LOADER wrapper copy (exe_chunked\): 2 Mar Cluster.cs byte-identical (0C08BAD6...); only HeadlessPoints2Mar.cs's loader changed
(File.ReadAllBytes -> 1M-point chunked FileStream reads, same float32 cast). Validated on 1M seed 0: assign.bin and heads.csv SHA256-identical
to the original Step8 exe. app.config adds <gcAllowVeryLargeObjects enabled="true"/> (.NET runtime setting).
Points: uniform [0,1000]^2 float64, numpy default_rng(20261201), written in 5M chunks (the first rows match the Step8 point files).
Steps: N list given on the command line. Before each step the peak RAM is predicted from the GB per million points of the previous step
(start: Step8 20M value); skipped if prediction > LIMIT_GB. While the exe runs, a watchdog stops OUR exe only if system free RAM < 4 GB.
Metrics (cheap only): sizes from assign.bin (size CV, outside +-5%, min/max over N/C) + A2 honeycomb summarize on heads.
SSE and Voronoi mismatch are skipped (they need the full point array in Python).
The original Step6 loader (File.ReadAllBytes) capped N at 134,217,727; the chunked copy removes that cap.
Rule v4 (t118u, 11:05 IST): prediction = measured GB per million of the previous step x 1.05; a step runs if predicted peak <= min(55 GB, free RAM - 4 GB),
otherwise the largest N that fits (rounded down to 10M) is tried once. Before the biggest step, close_apps.ps1 closes the user's non-essential apps (logged)."""
import sys, os, time, csv, subprocess, numpy as np, psutil
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(W, 'scripts')); import honeycomb_metrics as hm
EXE = os.path.join(HERE, 'exe_chunked', 'MazCluster.exe'); BOX = (0.0, 1000.0, 0.0, 1000.0); C = 100; LIMIT_GB = 55.0; FREE_STOP_GB = 4.0
def log(*a):
    print(time.strftime('[%H:%M:%S]'), *a, flush=True)
def gen(N):
    p = os.path.join(HERE, 'data', f'uniform_N{N}_seed20261201_xy.bin'); os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p): return p
    rg = np.random.default_rng(20261201); t0 = time.perf_counter()
    with open(p + '.part', 'wb') as f:
        left = N
        while left:
            k = min(left, 5_000_000); rg.uniform(0.0, 1000.0, (k, 2)).astype('<f8').tofile(f); left -= k
    os.replace(p + '.part', p); log(f'gen N={N} {time.perf_counter()-t0:.1f}s'); return p
def run(N):
    pf = gen(N); rd = os.path.join(HERE, 'runs', f'N{N}'); os.makedirs(rd, exist_ok=True); tag = f'N{N}_C0100_hsm2mar_s0'
    t0 = time.perf_counter()
    p = subprocess.Popen([EXE, '--points', pf, str(C), '0', rd, tag, 'deterministic'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pp = psutil.Process(p.pid); peak = 0.0; minfree = 1e9; status = 'ok'
    while p.poll() is None:
        try:
            mi = pp.memory_info(); peak = max(peak, getattr(mi, 'peak_wset', mi.rss) / 2**30)
        except psutil.Error: pass
        free = psutil.virtual_memory().available / 2**30; minfree = min(minfree, free)
        if free < FREE_STOP_GB:
            status = f'stopped_by_watchdog_free<{FREE_STOP_GB}GB'; log('WATCHDOG: stopping our exe', p.pid); p.kill(); p.wait(); break
        time.sleep(5)
    wall = time.perf_counter() - t0; rc = p.returncode
    r = dict(N=N, C=C, seed=0, rc=rc, status=status if rc == 0 or status != 'ok' else f'exe_rc_{rc}', t_wall_s=round(wall, 1),
             peak_ws_gb=round(peak, 3), min_free_ram_gb=round(minfree, 2), gb_per_million=round(peak / (N / 1e6), 4))
    mp = os.path.join(rd, tag + '_meta.txt')
    if rc == 0 and os.path.exists(mp):
        meta = dict(l.strip().split('=', 1) for l in open(mp) if '=' in l); r['t_clustering_s'] = float(meta.get('t_clustering_s', 'nan'))
        lab = np.fromfile(os.path.join(rd, tag + '_assign.bin'), dtype='<i4'); s = np.bincount(lab, minlength=C).astype(np.int64); del lab; t = N / C
        H = np.genfromtxt(os.path.join(rd, tag + '_heads.csv'), delimiter=',', names=True); G = np.column_stack([H['head_x'], H['head_y']]).astype(float)
        r.update(min_over_NC=round(s.min() / t, 4), max_over_NC=round(s.max() / t, 4), size_cv_all=round(float(s.std() / s.mean()), 4),
                 out_pm5pct=int(((s < np.floor(0.95 * t)) | (s > np.ceil(1.05 * t))).sum()), n_empty=int((s == 0).sum()))
        r.update({k: v for k, v in hm.summarize(G, s.astype(float), BOX).items()})
    else:
        r['status'] = r['status'] if r['status'] != 'ok' else 'no_meta'
    return r
def main():
    Ns = [int(x) for x in sys.argv[1:]]; out = os.path.join(HERE, 'results', 'largestN_hsm2mar_C100.csv'); os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out): sys.exit('EXISTS ' + out)
    gbpm = float(os.environ.get('START_GB_PER_M', '0.13')); rows = []
    for i, N in enumerate(Ns):
        if i > 0:  # before the biggest run: close the user's non-essential apps (t118u) and log what was closed
            subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(HERE, 'close_apps.ps1')]); time.sleep(10)
        pred = gbpm * N / 1e6; cap = min(LIMIT_GB, psutil.virtual_memory().available / 2**30 - 4.0)
        if pred > cap:
            log(f'SKIP N={N}: predicted peak {pred:.1f} GB > cap {cap:.1f} GB'); rows.append(dict(N=N, status=f'skipped_predicted_{pred:.1f}GB_cap_{cap:.1f}GB'))
            last = max([x['N'] for x in rows if x.get('status') == 'ok'] or [0]); N2 = int(cap / gbpm * 1e6) // 10_000_000 * 10_000_000
            if N2 > last:
                log(f'FINAL TRY N={N2} predicted {gbpm*N2/1e6:.1f} GB'); r = run(N2); log(r); rows.append(r)
            break
        log(f'START N={N} predicted peak {pred:.1f} GB'); r = run(N); log(r); rows.append(r)
        with open(out + '.partial', 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for x in rows for k in x))); w.writeheader(); w.writerows(rows)
        if r.get('status') != 'ok' or r.get('rc') != 0: log('STOP on failure'); break
        gbpm = r['gb_per_million'] * 1.05  # rule v4: predict from the measured previous step (+5% margin)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for x in rows for k in x))); w.writeheader(); w.writerows(rows)
    log('DONE')
if __name__ == '__main__': main()
