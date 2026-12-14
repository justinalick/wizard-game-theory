#!/usr/bin/env python3
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
# Referee 3: independent check of Section 7.6 from the per-game totals.
import numpy as np, csv, math, time
B = _os.path.join(_HERE, "..", "..", "full", "search_pooled")
def load(path):
    rows = []
    with open(path) as f:
        r = csv.DictReader(f)
        for x in r:
            if x["table"] == "0":
                assert x["player_phys0"] == "MCI:10" and x["player_phys1"] == x["player_phys2"] == x["player_phys3"] == "H1"
                rows.append([float(x["score_phys%d" % i]) for i in range(4)])
    return np.array(rows)
A = load(B + "/seed1001/games_MCI10_vs_3H1.csv"); Bq = load(B + "/fresh/games_MCI10_s7103.csv")
sc = np.vstack([A, Bq]); G = len(sc)
print("games", len(A), len(Bq), G)
mx = sc.max(axis=1); win = (sc[:, 0] == mx) / (sc == mx[:, None]).sum(axis=1)
print("single-game win share %.4f +- %.4f" % (win.mean(), 1.96 * win.std(ddof=1) / math.sqrt(G)))
dm = sc[:, 0] - sc[:, 1:].mean(axis=1)
print("focal total %.3f, mean opponent %.3f, focal minus mean opponent %.3f +- %.3f" % (sc[:, 0].mean(), sc[:, 1:].mean(), dm.mean(), 1.96 * dm.std(ddof=1) / math.sqrt(G)))
print("per seed: %.3f, %.3f" % ((A[:,0]-A[:,1:].mean(axis=1)).mean(), (Bq[:,0]-Bq[:,1:].mean(axis=1)).mean()))
# consistency with the per-game ppr files (focal ppr * 15 = focal total)
def ppr(path, col):
    with open(path) as f: return np.array([float(x[col]) for x in csv.DictReader(f)])
pa = ppr(B + "/seed1001/g_E2_MCI10_vs_3H1.csv", "ppr_MCI:10"); pb = ppr(B + "/fresh/g_MCI10.csv", "ppr_MCI:10")
print("focal totals agree with 15 x ppr in the per-game files:", np.allclose(pa * 15, A[:, 0], atol=1e-3), np.allclose(pb * 15, Bq[:, 0], atol=1e-3))
# probability of the highest cumulative total after m games, by resampling (ties split), large R
rng = np.random.default_rng(20261213)
def p_top(pool, m, R, chunk=200000):
    acc = 0.0; done = 0
    while done < R:
        n = min(chunk, R - done)
        idx = rng.integers(0, len(pool), (n, m)); t = pool[idx].sum(axis=1); mxm = t.max(axis=1)
        acc += ((t[:, 0] == mxm) / (t == mxm[:, None]).sum(axis=1)).sum(); done += n
    return acc / R
t0 = time.time()
for m, R in ((10, 6000000), (20, 3000000), (50, 1200000), (100, 600000)):
    w = p_top(sc, m, R); se = math.sqrt(w * (1 - w) / R)
    print("m=%3d  P(top) = %.3f%%  (Monte Carlo se %.3f pp, R=%d)  [%.0fs]" % (m, 100 * w, 100 * se, R, time.time() - t0))
