#!/usr/bin/env python3
"""Pool per-game paired differences (focal minus the field player in the same chair, same deals)
over the original seed-1001 runs and the fresh-seed runs."""
import csv, math, sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "seed1001")
FRESH = os.path.join(HERE, "fresh")
# player, then (seed label, file) for every independent deal set it was run on
rows = [
 ("MC:10 uniform",  [("1001", ORIG+"/g_E2_MCU10_vs_3H1.csv"),     ("7101", FRESH+"/g_MCU10.csv"), ("7103", FRESH+"/g_MCU10_on7103.csv")]),
 ("MCI:5",          [("1001", ORIG+"/g_E2_MCI5_vs_3H1.csv"),      ("7102", FRESH+"/g_MCI5.csv"),  ("7103", FRESH+"/g_MCI5_on7103.csv")]),
 ("MCI:10",         [("1001", ORIG+"/g_E2_MCI10_vs_3H1.csv"),     ("7103", FRESH+"/g_MCI10.csv")]),
 ("MCI:20",         [("1001", ORIG+"/g_E2_MCI20_vs_3H1.csv"),     ("7104", FRESH+"/g_MCI20.csv")]),
 ("MCI:40",         [("1001", ORIG+"/g_E2_MCI40_vs_3H1.csv"),     ("7105", FRESH+"/g_MCI40.csv")]),
 ("MCIplay:10",     [("1001", ORIG+"/g_E2_MCIplay10_vs_3H1.csv"), ("7106", FRESH+"/g_MCIplay10.csv")]),
 ("MCIbid:40",      [("1001", ORIG+"/g_E2_MCIbid40_vs_3H1.csv"),  ("7107", FRESH+"/g_MCIbid40.csv")]),
]
def load(path):
    if not os.path.exists(path): return None
    with open(path) as f:
        r = csv.reader(f); h = next(r)
        ip = [i for i,c in enumerate(h) if c.startswith("ppr_") and c not in ("ppr_H1","ppr_base")][0]
        ib = [i for i,c in enumerate(h) if c.startswith("base_ppr_seats_of_") and not c.endswith("_H1")][0]
        iw = [i for i,c in enumerate(h) if c.startswith("win_") and c!="win_H1"][0]
        ih = [i for i,c in enumerate(h) if c.startswith("hit_") and c not in ("hit_H1","hit_base")][0]
        d=[];w=[];b=[];hh=[]
        for x in r:
            if len(x) < len(h): continue
            d.append(float(x[ip])-float(x[ib])); w.append(float(x[iw])); b.append(float(x[ib])); hh.append(float(x[ih]))
    return d,w,b,hh
def ms(v):
    n=len(v); m=sum(v)/n; s=math.sqrt(sum((x-m)**2 for x in v)/(n-1)) if n>1 else float('nan')
    return n,m,1.96*s/math.sqrt(n)
print(f"{'player':14s} {'seed':8s} {'games':>6s} {'diff':>7s} {'+-':>5s} {'win%':>6s} {'+-':>5s} {'hit':>6s} {'H1 in the same chair':>22s}")
out = []
for name, sets in rows:
    D=[];W=[];H=[]
    for lab, path in sets:
        S = load(path)
        if S is None: print(f"{name:14s} {lab:8s} (missing)"); continue
        n,m,ci = ms(S[0]); nw,mw,ciw = ms(S[1]); nb,mb,cib = ms(S[2]); nh,mh,cih = ms(S[3])
        print(f"{name:14s} {lab:8s} {n:6d} {m:+7.2f} {ci:5.2f} {100*mw:6.1f} {100*ciw:5.1f} {100*mh:6.1f} {mb:10.2f} +- {cib:4.2f}")
        out.append((name, lab, n, m, ci, 100*mw, 100*ciw))
        D+=S[0]; W+=S[1]; H+=S[3]
    n,m,ci = ms(D); nw,mw,ciw = ms(W); nh,mh,cih = ms(H)
    print(f"{name:14s} {'POOLED':8s} {n:6d} {m:+7.2f} {ci:5.2f} {100*mw:6.1f} {100*ciw:5.1f} {100*mh:6.1f}")
    out.append((name, "pooled", n, m, ci, 100*mw, 100*ciw))
with open(os.path.join(HERE, "pooled_search_vs_heuristic.csv"), "w") as f:
    f.write("player,deal_set_seed,games,focal_minus_heuristic_same_chair_ppr,ci95,games_won_pct,ci95_pct\n")
    for r in out: f.write("%s,%s,%d,%.3f,%.3f,%.2f,%.2f\n" % r)
