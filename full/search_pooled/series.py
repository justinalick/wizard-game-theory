#!/usr/bin/env python3
"""Skill and luck: one bid-informed search player (K = 10) among three heuristic players, pooled over two deal sets.
Probability of holding the highest cumulative total after m games, by resampling the simulated games
(same method as full/analyze.py; interval from a 10-block jackknife)."""
import numpy as np, csv, math
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "seed1001")
FRESH = os.path.join(HERE, "fresh")
def load(path):
    rows = []
    with open(path) as f:
        r = csv.reader(f); h = next(r)
        for x in r:
            if x[1] == "0": rows.append([float(v) for v in x[2:6]])
    return np.array(rows)
A = load(os.path.join(ORIG, "games_MCI10_vs_3H1.csv")); B = load(os.path.join(FRESH, "games_MCI10_s7103.csv"))
for name, sc in (("seed 1001", A), ("seed 7103", B), ("pooled", np.vstack([A, B]))):
    G = len(sc); mx = sc.max(axis=1); win = (sc[:, 0] == mx) / (sc == mx[:, None]).sum(axis=1)
    others = sc[:, 1:]; d = sc[:, [0]] - others
    print(f"== {name}: games {G}")
    print(f"   focal wins a single game: {100*win.mean():.1f}% +- {100*1.96*win.std(ddof=1)/math.sqrt(G):.1f}")
    print(f"   focal total {sc[:,0].mean():.1f}, mean opponent total {others.mean():.1f}; focal minus mean opponent {d.mean():+.1f} +- {1.96*d.mean(axis=1).std(ddof=1)/math.sqrt(G):.1f} points per game; SD of focal minus one opponent {d.std(ddof=1):.0f}")
    rng = np.random.default_rng(7); R = 20000
    for m in (10, 20, 50, 100):
        idx = rng.integers(0, G, (R, m)); tot = sc[idx].sum(axis=1); mxm = tot.max(axis=1)
        w = ((tot[:, 0] == mxm) / (tot == mxm[:, None]).sum(axis=1)).mean()
        blocks = np.array_split(rng.permutation(G), 10); ws = []
        for bl in blocks:
            keep = np.setdiff1d(np.arange(G), bl); idx2 = keep[rng.integers(0, len(keep), (4000, m))]; t2 = sc[idx2].sum(axis=1); m2 = t2.max(axis=1)
            ws.append(((t2[:, 0] == m2) / (t2 == m2[:, None]).sum(axis=1)).mean())
        ws = np.array(ws); se = math.sqrt(9 / 10 * ((ws - ws.mean()) ** 2).sum())
        print(f"   highest cumulative total after {m:3d} games: {100*w:.1f}% +- {100*1.96*se:.1f}")

# Tighter intervals for the pooled set: many more resamples per jackknife block, so that the interval reflects
# the 6,000 simulated games and not the resampling noise.
sc = np.vstack([A, B]); G = len(sc); rng = np.random.default_rng(11)
def p_top(pool_idx, m, R, rng):
    acc = 0.0; done = 0
    while done < R:
        n = min(20000, R - done)
        idx = pool_idx[rng.integers(0, len(pool_idx), (n, m))]; t = sc[idx].sum(axis=1); mx = t.max(axis=1)
        acc += ((t[:, 0] == mx) / (t == mx[:, None]).sum(axis=1)).sum(); done += n
    return acc / R
print("== pooled, 200,000 resamples; jackknife over 10 blocks with 100,000 resamples each")
perm = rng.permutation(G); blocks = np.array_split(perm, 10)
for m in (10, 20, 50, 100):
    w = p_top(np.arange(G), m, 200000, rng)
    ws = np.array([p_top(np.setdiff1d(np.arange(G), bl), m, 100000, rng) for bl in blocks])
    se = math.sqrt(9 / 10 * ((ws - ws.mean()) ** 2).sum())
    print(f"   highest cumulative total after {m:3d} games: {100*w:.1f}% +- {100*1.96*se:.1f}")
