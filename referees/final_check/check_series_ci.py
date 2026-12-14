#!/usr/bin/env python3
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
# Referee 3: interval check for Section 7.6 by an outer bootstrap of the 6,000 games (noise-corrected).
import numpy as np, csv, math, time
B = _os.path.join(_HERE, "..", "..", "full", "search_pooled")
def load(path):
    rows = []
    with open(path) as f:
        for x in csv.DictReader(f):
            if x["table"] == "0": rows.append([float(x["score_phys%d" % i]) for i in range(4)])
    return np.array(rows)
sc = np.vstack([load(B + "/seed1001/games_MCI10_vs_3H1.csv"), load(B + "/fresh/games_MCI10_s7103.csv")]); G = len(sc)
rng = np.random.default_rng(99)
def p_top(pool, m, R, chunk=100000):
    acc = 0.0; done = 0
    while done < R:
        n = min(chunk, R - done)
        idx = rng.integers(0, len(pool), (n, m)); t = pool[idx].sum(axis=1); mxm = t.max(axis=1)
        acc += ((t[:, 0] == mxm) / (t == mxm[:, None]).sum(axis=1)).sum(); done += n
    return acc / R
t0 = time.time()
for m, R, NB in ((10, 200000, 60), (20, 150000, 60), (50, 80000, 60), (100, 50000, 60)):
    est = []
    for b in range(NB):
        boot = sc[rng.integers(0, G, G)]
        est.append(p_top(boot, m, R))
    est = np.array(est); v = est.var(ddof=1); pbar = est.mean(); noise = pbar * (1 - pbar) / R
    se = math.sqrt(max(v - noise, 0))
    print("m=%3d bootstrap mean %.2f%%  95%% half-width %.2f pp (raw %.2f, noise-corrected; %d outer replicates) [%.0fs]" % (m, 100 * pbar, 196 * se, 196 * math.sqrt(v), NB, time.time() - t0))
