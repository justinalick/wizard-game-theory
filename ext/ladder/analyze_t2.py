#!/usr/bin/env python3
"""analyze_t2.py -- Task 2 (generation 2) and the cross table.  Reads t2/*.csv (this directory) and the committed
generation-1 per-game files of full/search_pooled (read only).  Writes t2/results_t2.txt and t2/results_t2.csv.
Names: H1 = the calibrated heuristic of full/.  H2 = the same code with tables fitted to MCI:10 self-play
(gen2/h2_n4.tbl).  h2e, c, ce = table variants (see REPORT.md).  MCI:K(H1) / MCI:K(H2) = bid-informed search whose
rollouts and opponent model use H1 / H2."""
import csv, glob, os
from lib import HERE, REPO, load_g, ms, Out
T2 = os.path.join(HERE, "t2"); SP = os.path.join(REPO, "full", "search_pooled")
O = Out()
def run(tag, seed):
    """per-game dict of a run: a single file g_<tag>_s<seed>.csv or its chunks g_<tag>_s<seed>_c*.csv"""
    one = os.path.join(T2, "g_%s_s%d.csv" % (tag, seed))
    if os.path.exists(one): return load_g(one)
    if os.path.exists(one + ".gz"): return load_g(one + ".gz")
    fs = sorted(glob.glob(os.path.join(T2, "g_%s_s%d_c*.csv" % (tag, seed))))
    if fs: return load_g(fs)
    # field = three MCI:10(H1): the focal run has no baseline table; the field's player in the same chair (physical
    # seat 0) comes from the all-MCI:10 run on the same seed (seed 1003: the committed full/mc_selfplay_games.csv)
    fs = sorted(glob.glob(os.path.join(T2, "gsp_%s_s%d_c*.csv" % (tag, seed))))
    if not fs: return None
    R = load_g(fs); base = {}
    bf = [os.path.join(REPO, "full", "mc_selfplay_games.csv")] if seed == 1003 else sorted(glob.glob(os.path.join(T2, "games_MCI10g1_self_s%d_c*.csv" % seed)))
    for f in bf:
        with open(f) as fh:
            rd = csv.DictReader(fh)
            for x in rd:
                assert x["table"] == "0" and x["player_phys0"] == "MCI:10"
                base[int(x["deal"])] = int(x["score_phys0"]) / 15.0
    out = {}
    for g in R:
        if g in base: out[g] = dict(R[g], b=base[g])
    return out or None
def table(section, title, tag, seeds, what="focal minus field player in the same chair"):
    """per seed and pooled: focal minus baseline in the same chair"""
    D = []; W = []; rows = []
    for s in seeds:
        R = run(tag, s)
        if R is None: continue
        ks = sorted(R); d = [R[g]["f"] - R[g]["b"] for g in ks]; w = [R[g]["w"] for g in ks]
        n, m, ci = O.stat(section, title, s, d); _, mw, ciw = O.stat(section, title + " (games won)", s, w, unit="share")
        rows.append("    %-10s %6d %+8.2f %6.2f %8.1f %5.1f" % (s, n, m, ci, 100 * mw, 100 * ciw)); D += d; W += w
    if not D: return None
    n, m, ci = O.stat(section, title, "pooled", D); _, mw, ciw = O.stat(section, title + " (games won)", "pooled", W, unit="share")
    O.p("  %s" % title)
    for r in rows: O.p(r)
    O.p("    %-10s %6d %+8.2f %6.2f %8.1f %5.1f" % ("POOLED", n, m, ci, 100 * mw, 100 * ciw))
    return n, m, ci
HDR = "    %-10s %6s %8s %6s %8s %5s" % ("seed", "games", "diff", "+-", "won %", "+-")

O.p("TASK 2.  All differences are in points per round, focal player minus the field's own player in the same chair on the")
O.p("same deals (the three opponents are the same in both tables).  Intervals: 1.96 standard errors over games.")
O.p("")
O.p("A. Heuristic against heuristic (10,000 games per seed, seeds 9201 and 9202)")
O.p(HDR)
names = {"h2": "H2", "h2e": "H2e (engine rule)", "c": "C (control: H1 self-play, H2's rule)", "ce": "Ce (control: H1 self-play, engine rule)"}
for v in ("h2", "h2e", "c", "ce"):
    table("t2_heur", "%s among three H1, minus H1" % names[v], "%s_vs_3H1" % v, (9201, 9202))
    table("t2_heur", "H1 among three %s, minus %s" % (names[v], names[v].split()[0]), "H1_vs_3%s" % v, (9201, 9202))
O.p("")
O.p("  Sensitivity: the same four table sets fitted WITHOUT damping (12th iterate of an oscillating play table; gen2/undamped/)")
names.update({"h2u": "H2u", "h2eu": "H2eu", "cu": "Cu", "ceu": "Ceu"})
for v in ("h2u", "h2eu", "cu", "ceu"):
    table("t2_heur_undamped", "%s among three H1, minus H1" % names[v], "%s_vs_3H1" % v, (9201, 9202))
    table("t2_heur_undamped", "H1 among three %s, minus %s" % (names[v], names[v]), "H1_vs_3%s" % v, (9201, 9202))
O.p("")
O.p("  Table means on the same deals (all four seats; a table of four X minus a table of four H1):")
for v in ("h2", "h2e", "c", "ce", "h2u", "h2eu", "cu", "ceu"):
    V = []
    for s in (9201, 9202):
        A = run("H1_vs_3%s" % v, s); B = run("%s_vs_3H1" % v, s)
        if A is None or B is None: continue
        V += [A[g]["pb"] - B[g]["pb"] for g in sorted(set(A) & set(B))]
    if V:
        n, m, ci = O.stat("t2_heur", "four %s minus four H1, table mean" % names[v].split()[0], "pooled", V)
        O.p("    four %-4s minus four H1: %+.2f +- %.2f  (%d games)" % (names[v].split()[0], m, ci, n))

O.p("")
O.p("B. Search edge over its own model population, generation 1 against generation 2, on common deals")
O.p("   generation 1: MCI:K(H1) among three H1, minus H1 (committed per-game files, the same games)")
O.p("   generation 2: MCI:K(H2) among three H2, minus H2 (this work)")
gen1 = {(10, 1001): "seed1001/g_E2_MCI10_vs_3H1.csv", (10, 7103): "fresh/g_MCI10.csv",
        (20, 1001): "seed1001/g_E2_MCI20_vs_3H1.csv", (20, 7104): "fresh/g_MCI20.csv"}
def edges(K, seeds, tag2, label2, section):
    O.p("  K = %d" % K)
    O.p("    %-8s %6s %10s %6s %10s %6s %12s %6s" % ("seed", "games", "gen 1", "+-", label2, "+-", "difference", "+-"))
    E1 = []; E2 = []; DD = []
    for s in seeds:
        R2 = run(tag2, s)
        if R2 is None: continue
        R1 = load_g(os.path.join(SP, gen1[(K, s)])); ks = sorted(set(R1) & set(R2))
        e1 = [R1[g]["f"] - R1[g]["b"] for g in ks]; e2 = [R2[g]["f"] - R2[g]["b"] for g in ks]; dd = [b - a for a, b in zip(e1, e2)]
        n, m1, c1 = O.stat(section, "K=%d generation 1 edge (MCI(H1) - H1 | 3 H1), common games" % K, s, e1)
        _, m2, c2 = O.stat(section, "K=%d %s edge" % (K, label2), s, e2); _, md, cd = O.stat(section, "K=%d %s edge minus generation 1 edge" % (K, label2), s, dd)
        O.p("    %-8d %6d %+10.2f %6.2f %+10.2f %6.2f %+12.2f %6.2f" % (s, n, m1, c1, m2, c2, md, cd)); E1 += e1; E2 += e2; DD += dd
    if DD:
        n, m1, c1 = O.stat(section, "K=%d generation 1 edge (MCI(H1) - H1 | 3 H1), common games" % K, "pooled", E1)
        _, m2, c2 = O.stat(section, "K=%d %s edge" % (K, label2), "pooled", E2); _, md, cd = O.stat(section, "K=%d %s edge minus generation 1 edge" % (K, label2), "pooled", DD)
        O.p("    %-8s %6d %+10.2f %6.2f %+10.2f %6.2f %+12.2f %6.2f" % ("POOLED", n, m1, c1, m2, c2, md, cd))
edges(10, (1001, 7103), "MCI10g2_vs_3H2", "gen 2", "t2_edge")
edges(20, (1001, 7104), "MCI20g2_vs_3H2", "gen 2", "t2_edge")
if run("MCI10gc_vs_3C", 1001) or run("MCI10gc_vs_3C", 7103):
    O.p("  Control: the same comparison with the control tables C in place of H2 (MCI:10(C) among three C, minus C)")
    edges(10, (1001, 7103), "MCI10gc_vs_3C", "control", "t2_edge_control")
    V = []
    for s in (1001, 7103):
        A = run("MCI10g2_vs_3H2", s); B = run("MCI10gc_vs_3C", s); ks = sorted(set(A) & set(B))
        V += [(A[g]["f"] - A[g]["b"]) - (B[g]["f"] - B[g]["b"]) for g in ks]
    n, m, ci = O.stat("t2_edge_control", "K=10 generation 2 edge minus control edge, common games", "pooled", V)
    O.p("    generation 2 edge minus control edge on the same %d games: %+.2f +- %.2f" % (n, m, ci))

O.p("")
O.p("C. The generation-2 search player against three H1 (its model is H2, its opponents are H1)")
O.p(HDR)
table("t2_cross", "MCI:10(H2) among three H1, minus H1", "MCI10g2_vs_3H1", (1001, 7103))
table("t2_cross", "MCI:20(H2) among three H1, minus H1", "MCI20g2_vs_3H1", (1001, 7104))
O.p("  Paired with the generation-1 search player on the same deals against the same three H1 (MCI:K(H2) minus MCI:K(H1)):")
for K, seeds, tag in ((10, (1001, 7103), "MCI10g2_vs_3H1"), (20, (1001, 7104), "MCI20g2_vs_3H1")):
    V = []
    for s in seeds:
        R2 = run(tag, s)
        if R2 is None: continue
        R1 = load_g(os.path.join(SP, gen1[(K, s)])); ks = sorted(set(R1) & set(R2))
        for g in ks: assert abs(R1[g]["b"] - R2[g]["b"]) < 1e-9, "the all-H1 baseline tables must be identical"
        v = [R2[g]["f"] - R1[g]["f"] for g in ks]; V += v
        n, m, ci = O.stat("t2_cross", "MCI:%d(H2) minus MCI:%d(H1), both among three H1" % (K, K), s, v)
        O.p("    K=%-3d %-8d %6d %+8.2f %6.2f" % (K, s, n, m, ci))
    if V:
        n, m, ci = O.stat("t2_cross", "MCI:%d(H2) minus MCI:%d(H1), both among three H1" % (K, K), "pooled", V)
        O.p("    K=%-3d %-8s %6d %+8.2f %6.2f" % (K, "POOLED", n, m, ci))

O.p("")
O.p("D. Other cells of the cross table (row player among three column players, minus the column player in the same chair)")
O.p(HDR)
table("t2_cross", "MCI:10(H1) among three H2, minus H2", "MCI10g1_vs_3H2", (1001, 7103))
table("t2_cross", "MCI:20(H1) among three H2, minus H2", "MCI20g1_vs_3H2", (1001, 7104))
table("t2_cross", "H2 among three MCI:10(H1), minus MCI:10(H1)", "H2_vs_3MCI10g1", (1003, 7203))
table("t2_cross", "H1 among three MCI:10(H1), minus MCI:10(H1)", "H1_vs_3MCI10g1", (1003, 7203))
table("t2_cross", "MCI:10(H2) among three MCI:10(H1), minus MCI:10(H1)", "MCI10g2_vs_3MCI10g1", (1003, 7203))
table("t2_cross", "MCI:20(H2) among three MCI:10(H1), minus MCI:10(H1)", "MCI20g2_vs_3MCI10g1", (1003, 7203))
table("t2_cross", "MCI:20(H1) among three MCI:10(H1), minus MCI:10(H1)", "MCI20g1_vs_3MCI10g1", (1003, 7203))
table("t2_cross", "MCI:40(H1) among three MCI:10(H1), minus MCI:10(H1)", "MCI40g1_vs_3MCI10g1", (1003, 7203))
def paired(section, title, tagA, tagB, seeds):
    V = []; rows = []
    for s in seeds:
        A = run(tagA, s); B = run(tagB, s)
        if A is None or B is None: continue
        ks = sorted(set(A) & set(B)); v = [A[g]["f"] - B[g]["f"] for g in ks]; V += v
        n, m, ci = O.stat(section, title, s, v); rows.append("    %-10s %6d %+8.2f %6.2f" % (s, n, m, ci))
    if V:
        n, m, ci = O.stat(section, title, "pooled", V); O.p("  %s" % title)
        for r in rows: O.p(r)
        O.p("    %-10s %6d %+8.2f %6.2f" % ("POOLED", n, m, ci))
O.p("")
O.p("E. Paired comparisons of two focal players on common deals against the same three opponents")
paired("t2_paired", "MCI:10(H2) minus MCI:10(H1), both among three H2", "MCI10g2_vs_3H2", "MCI10g1_vs_3H2", (1001, 7103))
paired("t2_paired", "H2 minus H1, both among three MCI:10(H1)", "H2_vs_3MCI10g1", "H1_vs_3MCI10g1", (1003, 7203))
paired("t2_paired", "MCI:10(H2) minus H2, both among three MCI:10(H1)", "MCI10g2_vs_3MCI10g1", "H2_vs_3MCI10g1", (1003, 7203))
paired("t2_paired", "MCI:20(H2) minus MCI:10(H2), both among three MCI:10(H1)", "MCI20g2_vs_3MCI10g1", "MCI10g2_vs_3MCI10g1", (1003, 7203))
table("t2_gen3", "H3 among three H2, minus H2", "h3_vs_3H2", (9201, 9202))
table("t2_gen3", "H3 among three H1, minus H1", "h3_vs_3H1", (9201, 9202))
table("t2_gen3", "MCI:10(H3) among three H3, minus H3", "MCI10g3_vs_3H3", (1001, 7103))
O.save(os.path.join(T2, "results_t2.txt"), os.path.join(T2, "results_t2.csv"))
