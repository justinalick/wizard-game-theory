#!/usr/bin/env python3
"""analyze_t1.py -- Task 1, returns to search: one MCI:K seat among three H1 players, minus H1 in the same chair.
Reads t1/g_MCI<K>_s<seed>.csv and t1/focal_rounds_MCI<K>_s<seed>.csv (this directory) and, for K <= 40, the committed
per-game files of full/search_pooled (read only).  Writes t1/results_t1.txt and t1/results_t1.csv."""
import csv, math, os
from lib import HERE, REPO, load_g, ms, Out
T1 = os.path.join(HERE, "t1"); SP = os.path.join(REPO, "full", "search_pooled")
O = Out()
SEEDS = [8101, 8102]; KS = [40, 80, 160]
def gfile(K, s): return os.path.join(T1, "g_MCI%d_s%d.csv" % (K, s))
def have(K, s): return os.path.exists(gfile(K, s))
runs = {(K, s): load_g(gfile(K, s)) for K in KS for s in SEEDS if have(K, s)}

O.p("TASK 1.  One bid-informed search seat (MCI:K, rollouts and opponent model H1) among three H1 players.")
O.p("Gain = search player minus an H1 player in the same chair on the same deals (three H1 opponents in both), points per round.")
O.p("")
O.p("A. Fresh seeds 8101 and 8102 (this work)")
O.p("%-8s %-7s %6s %8s %6s %8s %6s %s" % ("K", "seed", "games", "gain", "+-", "won %", "+-", "H1 in the same chair, ppr"))
pooled = {}
for K in KS:
    D = []; W = []
    for s in SEEDS:
        if (K, s) not in runs: continue
        R = runs[(K, s)]; d = [R[g]["f"] - R[g]["b"] for g in sorted(R)]; w = [R[g]["w"] for g in sorted(R)]; b = [R[g]["b"] for g in sorted(R)]
        n, m, ci = O.stat("t1_level", "MCI:%d minus H1 same chair, vs 3 H1" % K, s, d)
        _, mw, ciw = O.stat("t1_level", "MCI:%d games won, vs 3 H1" % K, s, w, unit="share")
        _, mb, cib = ms(b)
        O.p("%-8d %-7d %6d %+8.2f %6.2f %8.1f %6.1f %8.2f +- %.2f" % (K, s, n, m, ci, 100 * mw, 100 * ciw, mb, cib))
        D += d; W += w
    if D:
        n, m, ci = O.stat("t1_level", "MCI:%d minus H1 same chair, vs 3 H1" % K, "pooled_8101_8102", D)
        _, mw, ciw = O.stat("t1_level", "MCI:%d games won, vs 3 H1" % K, "pooled_8101_8102", W, unit="share")
        O.p("%-8d %-7s %6d %+8.2f %6.2f %8.1f %6.1f" % (K, "POOLED", n, m, ci, 100 * mw, 100 * ciw))
        pooled[K] = (n, m, ci, D)

O.p("")
O.p("B. The whole curve.  K <= 40: committed per-game files of full/search_pooled (seeds 1001, 7102-7105), recomputed here;")
O.p("   K = 40 also with the two fresh seeds added; K >= 80: fresh seeds only.  'lower limit' = gain minus its 95% half-width.")
committed = {
 5:  ["seed1001/g_E2_MCI5_vs_3H1.csv", "fresh/g_MCI5.csv", "fresh/g_MCI5_on7103.csv"],
 10: ["seed1001/g_E2_MCI10_vs_3H1.csv", "fresh/g_MCI10.csv"],
 20: ["seed1001/g_E2_MCI20_vs_3H1.csv", "fresh/g_MCI20.csv"],
 40: ["seed1001/g_E2_MCI40_vs_3H1.csv", "fresh/g_MCI40.csv"],
}
O.p("%-6s %-34s %6s %8s %6s %12s" % ("K", "deal sets", "games", "gain", "+-", "lower limit"))
curve = {}
for K in (5, 10, 20, 40):
    D = []
    for f in committed[K]:
        R = load_g(os.path.join(SP, f)); D += [R[g]["f"] - R[g]["b"] for g in sorted(R)]
    n, m, ci = O.stat("t1_curve", "MCI:%d gain over H1, committed seeds" % K, "committed", D)
    O.p("%-6d %-34s %6d %+8.2f %6.2f %+12.2f" % (K, "committed (%d sets)" % len(committed[K]), n, m, ci, m - ci))
    curve[K] = (n, m, ci, D)
if 40 in pooled:
    D = curve[40][3] + pooled[40][3]; n, m, ci = O.stat("t1_curve", "MCI:40 gain over H1, committed + fresh seeds", "all4", D)
    O.p("%-6d %-34s %6d %+8.2f %6.2f %+12.2f" % (40, "committed + 8101 + 8102", n, m, ci, m - ci))
for K in (80, 160):
    if K in pooled:
        n, m, ci, D = pooled[K]; O.row("t1_curve", "MCI:%d gain over H1, fresh seeds" % K, "pooled_8101_8102", n, m, ci)
        O.p("%-6d %-34s %6d %+8.2f %6.2f %+12.2f" % (K, "8101 + 8102", n, m, ci, m - ci))

O.p("")
O.p("C. Returns to doubling K, paired on common deals (same seed, same chair, same three H1 opponents).")
O.p("   Committed pairs (full/search_pooled/paired_common_deals.txt): K 5->10 +1.70 +- 0.25 (4,500 games), 10->20 +1.58 +- 0.49 (1,000), 20->40 +1.11 +- 0.91 (300).")
O.p("%-14s %-8s %6s %8s %6s" % ("comparison", "seed", "games", "diff", "+-"))
for (Ka, Kb) in ((80, 40), (160, 80), (160, 40)):
    V = []
    for s in SEEDS:
        if (Ka, s) not in runs or (Kb, s) not in runs: continue
        A, B = runs[(Ka, s)], runs[(Kb, s)]; keys = sorted(set(A) & set(B))
        v = [A[g]["f"] - B[g]["f"] for g in keys]; V += v
        n, m, ci = O.stat("t1_paired", "MCI:%d minus MCI:%d, vs 3 H1, common deals" % (Ka, Kb), s, v)
        O.p("%-14s %-8d %6d %+8.2f %6.2f" % ("K %d - K %d" % (Ka, Kb), s, n, m, ci))
    if V:
        n, m, ci = O.stat("t1_paired", "MCI:%d minus MCI:%d, vs 3 H1, common deals" % (Ka, Kb), "pooled_8101_8102", V)
        O.p("%-14s %-8s %6d %+8.2f %6.2f" % ("K %d - K %d" % (Ka, Kb), "POOLED", n, m, ci))

# curvature in log K on the games that K = 40, 80 and 160 all played: (K160 - K80) - (K80 - K40)
V = []
for s in SEEDS:
    if all((K, s) in runs for K in KS):
        ks = sorted(set(runs[(40, s)]) & set(runs[(80, s)]) & set(runs[(160, s)]))
        V += [runs[(160, s)][g]["f"] - 2 * runs[(80, s)][g]["f"] + runs[(40, s)][g]["f"] for g in ks]
if V:
    n, m, ci = O.stat("t1_paired", "(MCI:160 - MCI:80) - (MCI:80 - MCI:40), common deals", "pooled_8101_8102", V)
    O.p("%-34s %6d %+8.2f %6.2f   (negative = each doubling adds less)" % ("(K160-K80) - (K80-K40), POOLED", n, m, ci))
    V1 = []
    for s in SEEDS:
        ks = sorted(set(runs[(40, s)]) & set(runs[(80, s)]) & set(runs[(160, s)])); V1 += [runs[(80, s)][g]["f"] - runs[(40, s)][g]["f"] for g in ks]
    n, m, ci = O.stat("t1_paired", "MCI:80 minus MCI:40 on the games K=160 also played", "pooled_8101_8102", V1)
    O.p("%-34s %6d %+8.2f %6.2f" % ("K 80 - K 40 on those games", n, m, ci))

# ---- by bidding position and by hand size, from the per-round files ----
def load_rounds(K, s):
    p = os.path.join(T1, "focal_rounds_MCI%d_s%d.csv" % (K, s))
    if not os.path.exists(p): return None
    with open(p) as f: return [dict((k, int(v)) for k, v in x.items()) for x in csv.DictReader(f)]
def cluster(rows, keyf):
    """mean of (focal - base) per round within each class, standard error clustered by game (ratio estimator)"""
    S = {}; N = {}
    for x in rows:
        c = keyf(x); g = x["_g"]
        S.setdefault(c, {}).setdefault(g, 0.0); N.setdefault(c, {}).setdefault(g, 0)
        S[c][g] += x["focal_score"] - x["base_score"]; N[c][g] += 1
    out = {}
    for c in S:
        G = len(S[c]); tot = sum(N[c].values()); m = sum(S[c].values()) / tot
        se = math.sqrt(sum((S[c][g] - m * N[c][g]) ** 2 for g in S[c]) * G / (G - 1)) / tot
        out[c] = (tot, G, m, 1.96 * se)
    return out
O.p("")
O.p("D. Gain by bidding position (1 = first to bid and lead, 4 = dealer).  Per-round differences, intervals clustered by game.")
O.p("   The chair rotates through the positions, so each position holds every hand size equally often over four games.")
O.p("%-6s %-8s %6s %10s %8s %6s %14s %14s" % ("K", "position", "games", "rounds", "gain", "+-", "search ppr", "H1 ppr"))
for K in KS:
    rows = []
    for s in SEEDS:
        R = load_rounds(K, s)
        if R is None: continue
        for x in R: x["_g"] = (s, x["deal"])
        rows += R
        # consistency with the per-game file
        if (K, s) in runs:
            G = runs[(K, s)]; byg = {}
            for x in R: byg.setdefault(x["deal"], []).append(x["focal_score"] - x["base_score"])
            for g in byg: assert abs(sum(byg[g]) / len(byg[g]) - (G[g]["f"] - G[g]["b"])) < 1e-3, "rounds file and per-game file disagree"
    if not rows: continue
    C = cluster(rows, lambda x: x["seat"])
    for seat in sorted(C):
        tot, G, m, ci = C[seat]
        fs = sum(x["focal_score"] for x in rows if x["seat"] == seat) / tot; bs = sum(x["base_score"] for x in rows if x["seat"] == seat) / tot
        O.row("t1_by_position", "MCI:%d gain over H1 in bidding position %d" % (K, seat), "pooled_8101_8102", G, m, ci)
        O.p("%-6d %-8d %6d %10d %+8.2f %6.2f %14.2f %14.2f" % (K, seat, G, tot, m, ci, fs, bs))
    tot, G, m, ci = cluster(rows, lambda x: 0)[0]
    O.p("%-6d %-8s %6d %10d %+8.2f %6.2f" % (K, "all", G, tot, m, ci))
    band = lambda x: "1-3" if x["r"] <= 3 else "4-7" if x["r"] <= 7 else "8-11" if x["r"] <= 11 else "12-14" if x["r"] <= 14 else "15"
    C = cluster(rows, band)
    O.p("       by hand size: " + "; ".join("%s cards %+.2f +- %.2f" % (b, C[b][2], C[b][3]) for b in ("1-3", "4-7", "8-11", "12-14", "15")))
    for b in C: O.row("t1_by_handsize", "MCI:%d gain over H1, hand sizes %s" % (K, b), "pooled_8101_8102", C[b][1], C[b][2], C[b][3])
O.save(os.path.join(T1, "results_t1.txt"), os.path.join(T1, "results_t1.csv"))
