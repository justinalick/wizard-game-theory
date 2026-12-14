#!/usr/bin/env python3
"""Paired differences between two focal players on common deals (same seed, same chair, same three heuristic opponents)."""
import csv, math
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "seed1001")
FRESH = os.path.join(HERE, "fresh")
def load(path):
    d = {}
    with open(path) as f:
        r = csv.reader(f); h = next(r)
        ip = [i for i, c in enumerate(h) if c.startswith("ppr_") and c not in ("ppr_H1", "ppr_base")][0]
        for x in r:
            if len(x) < len(h): continue
            d[int(x[0])] = float(x[ip])
    return d
def ms(v):
    n = len(v); m = sum(v) / n; s = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1))
    return n, m, 1.96 * s / math.sqrt(n)
def cmp(label, pairs):
    allv = []
    for name, a, b in pairs:
        if not (os.path.exists(a) and os.path.exists(b)): print(f"  {label:34s} {name:10s} (missing)"); continue
        A = load(a); B = load(b); keys = sorted(set(A) & set(B))
        v = [A[k] - B[k] for k in keys]; allv += v
        n, m, ci = ms(v); print(f"  {label:34s} {name:10s} games {n:5d}  diff {m:+.2f} +- {ci:.2f}")
    if allv:
        n, m, ci = ms(allv); print(f"  {label:34s} {'POOLED':10s} games {n:5d}  diff {m:+.2f} +- {ci:.2f}")
cmp("bid-informed K=10 minus uniform K=10", [("seed 1001", f"{ORIG}/g_E2_MCI10_vs_3H1.csv", f"{ORIG}/g_E2_MCU10_vs_3H1.csv"),
                                               ("seed 7103", f"{FRESH}/g_MCI10.csv", f"{FRESH}/g_MCU10_on7103.csv")])
cmp("bid-informed K=10 minus K=5",          [("seed 1001", f"{ORIG}/g_E2_MCI10_vs_3H1.csv", f"{ORIG}/g_E2_MCI5_vs_3H1.csv"),
                                               ("seed 7103", f"{FRESH}/g_MCI10.csv", f"{FRESH}/g_MCI5_on7103.csv")])
cmp("bid-informed K=20 minus K=10",         [("seed 1001", f"{ORIG}/g_E2_MCI20_vs_3H1.csv", f"{ORIG}/g_E2_MCI10_vs_3H1.csv")])
cmp("bid-informed K=40 minus K=20",         [("seed 1001", f"{ORIG}/g_E2_MCI40_vs_3H1.csv", f"{ORIG}/g_E2_MCI20_vs_3H1.csv")])
cmp("search play minus search bids",        [("seed 1001", f"{ORIG}/g_E2_MCIplay10_vs_3H1.csv", f"{ORIG}/g_E2_MCIbid40_vs_3H1.csv")])
