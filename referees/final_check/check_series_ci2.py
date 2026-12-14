#!/usr/bin/env python3
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
# Referee 3: refine the interval for m = 50 (and 20): larger outer bootstrap, 20-block jackknife, and a shift (delta) check.
import numpy as np, csv, math, time
B = _os.path.join(_HERE, "..", "..", "full", "search_pooled")
def load(path):
    rows = []
    with open(path) as f:
        for x in csv.DictReader(f):
            if x["table"] == "0": rows.append([float(x["score_phys%d" % i]) for i in range(4)])
    return np.array(rows)
sc = np.vstack([load(B + "/seed1001/games_MCI10_vs_3H1.csv"), load(B + "/fresh/games_MCI10_s7103.csv")]); G = len(sc)
rng = np.random.default_rng(424242)
def p_top(pool, m, R, chunk=100000):
    acc = 0.0; done = 0
    while done < R:
        n = min(chunk, R - done)
        idx = rng.integers(0, len(pool), (n, m)); t = pool[idx].sum(axis=1); mxm = t.max(axis=1)
        acc += ((t[:, 0] == mxm) / (t == mxm[:, None]).sum(axis=1)).sum(); done += n
    return acc / R
t0 = time.time()
for m, R, NB in ((50, 60000, 240), (20, 100000, 200)):
    est = np.array([p_top(sc[rng.integers(0, G, G)], m, R) for b in range(NB)])
    v = est.var(ddof=1); pbar = est.mean(); noise = pbar * (1 - pbar) / R; se = math.sqrt(max(v - noise, 0))
    lo, hi = np.percentile(est, [2.5, 97.5])
    print("m=%3d outer bootstrap (%d reps): half-width %.2f pp noise-corrected (raw %.2f); percentile interval %.1f%% to %.1f%% [%.0fs]" % (m, NB, 196 * se, 196 * math.sqrt(v), 100 * lo, 100 * hi, time.time() - t0))
# delete-one-block jackknife with 20 and 40 blocks, noise-corrected
for m, R, NBL in ((50, 150000, 20), (50, 100000, 40)):
    perm = rng.permutation(G); blocks = np.array_split(perm, NBL)
    ws = np.array([p_top(sc[np.setdiff1d(np.arange(G), bl)], m, R) for bl in blocks])
    raw = (NBL - 1) / NBL * ((ws - ws.mean()) ** 2).sum(); pbar = ws.mean(); noise = (NBL - 1) / NBL * (NBL - 1) * pbar * (1 - pbar) / R
    print("m=%3d jackknife %d blocks: half-width %.2f pp (raw %.2f) [%.0fs]" % (m, NBL, 196 * math.sqrt(max(raw - noise, 0)), 196 * math.sqrt(raw), time.time() - t0))
# shift check: move the focal player's total by the +-3.0-point interval on its mean margin
for m, R in ((10, 1000000), (20, 600000), (50, 400000), (100, 200000)):
    out = []
    for d in (-3.0, 0.0, 3.0):
        s2 = sc.copy(); s2[:, 0] += d; out.append(p_top(s2, m, R))
    print("m=%3d P(top) at margin -3 / 0 / +3 points per game: %.1f%% / %.1f%% / %.1f%%  -> half-width %.1f pp [%.0fs]" % (m, 100 * out[0], 100 * out[1], 100 * out[2], 50 * (out[2] - out[0]), time.time() - t0))
