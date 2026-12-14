#!/usr/bin/env python3
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
# Independent recomputation of Section 7.2 / Appendix C from the per-game files (referee 3).
import csv, math, os, sys
B = _os.path.join(_HERE, "..", "..", "full", "search_pooled")
def rd(path):
    with open(path) as f:
        rows = list(csv.reader(f))
    h = rows[0]; body = [r for r in rows[1:] if len(r) == len(h)]
    return h, body
def stats(v):
    n = len(v); m = sum(v)/n; var = sum((x-m)**2 for x in v)/(n-1)
    return n, m, 1.96*math.sqrt(var/n), var
sets = {
 "MC:10":      [("1001","seed1001/g_E2_MCU10_vs_3H1.csv"),("7101","fresh/g_MCU10.csv"),("7103","fresh/g_MCU10_on7103.csv")],
 "MCI:5":      [("1001","seed1001/g_E2_MCI5_vs_3H1.csv"),("7102","fresh/g_MCI5.csv"),("7103","fresh/g_MCI5_on7103.csv")],
 "MCI:10":     [("1001","seed1001/g_E2_MCI10_vs_3H1.csv"),("7103","fresh/g_MCI10.csv")],
 "MCI:20":     [("1001","seed1001/g_E2_MCI20_vs_3H1.csv"),("7104","fresh/g_MCI20.csv")],
 "MCI:40":     [("1001","seed1001/g_E2_MCI40_vs_3H1.csv"),("7105","fresh/g_MCI40.csv")],
 "MCIplay:10": [("1001","seed1001/g_E2_MCIplay10_vs_3H1.csv"),("7106","fresh/g_MCIplay10.csv")],
 "MCIbid:40":  [("1001","seed1001/g_E2_MCIbid40_vs_3H1.csv"),("7107","fresh/g_MCIbid40.csv")],
}
data = {}   # (player, seed) -> dict game -> (focal ppr, base ppr same chair, win)
base_by_seed = {}
for p, lst in sets.items():
    for seed, fn in lst:
        h, body = rd(os.path.join(B, fn))
        # explicit column names, not positional guesses
        cf = "ppr_"+p; cb = "base_ppr_seats_of_"+p; cw = "win_"+p
        assert cf in h and cb in h and cw in h, (fn, h)
        i_f, i_b, i_w = h.index(cf), h.index(cb), h.index(cw)
        d = {}
        for r in body:
            g = int(r[0]); assert g not in d
            d[g] = (float(r[i_f]), float(r[i_b]), float(r[i_w]))
        assert sorted(d) == list(range(len(d))), fn   # games 0..N-1, no gaps
        data[(p, seed)] = d
        # same seed => same deals => identical all-heuristic baseline in the focal chair
        bb = base_by_seed.setdefault(seed, {})
        for g, (_, b, _) in d.items():
            if g in bb: assert abs(bb[g]-b) < 1e-9, ("baseline differs", seed, g, fn)
            else: bb[g] = b
print("baseline in the focal chair is identical across files of the same seed: OK")
print()
print("%-11s %-6s %6s %8s %6s %7s %6s %9s" % ("player","seed","games","diff","ci95","win%","ci","base ppr"))
for p, lst in sets.items():
    allD=[]; allW=[]
    for seed, fn in lst:
        d = data[(p,seed)]
        D=[d[g][0]-d[g][1] for g in sorted(d)]; W=[d[g][2] for g in sorted(d)]; Bv=[d[g][1] for g in sorted(d)]
        n,m,ci,_ = stats(D); _,mw,ciw,_ = stats(W); _,mb,cib,_=stats(Bv)
        print("%-11s %-6s %6d %+8.3f %6.3f %7.2f %6.2f %9.3f" % (p,seed,n,m,ci,100*mw,100*ciw,mb))
        allD+=D; allW+=W
    n,m,ci,_ = stats(allD); _,mw,ciw,_ = stats(allW)
    # stratified alternative: weight each seed by its games, variance = sum n_s * var_s / N^2 (removes between-seed mean differences)
    N=len(allD); v=0.0
    for seed, fn in lst:
        d = data[(p,seed)]; D=[d[g][0]-d[g][1] for g in d]; ns,_,_,var = stats(D); v += ns*var/(N*N)
    print("%-11s %-6s %6d %+8.3f %6.3f %7.2f %6.2f   (stratified ci %.3f)" % (p,"POOLED",n,m,ci,100*mw,100*ciw,1.96*math.sqrt(v)))
    # homogeneity: seed 1001 against the rest
    d1=[data[(p,"1001")][g][0]-data[(p,"1001")][g][1] for g in data[(p,"1001")]]
    rest=[]
    for seed, fn in lst:
        if seed!="1001": rest += [data[(p,seed)][g][0]-data[(p,seed)][g][1] for g in data[(p,seed)]]
    n1,m1,_,v1=stats(d1); n2,m2,_,v2=stats(rest); se=math.sqrt(v1/n1+v2/n2)
    print("            seed 1001 minus other seeds: %+.2f, z = %.2f" % (m1-m2,(m1-m2)/se))
print()
def paired(a, b, seeds):
    allv=[]
    for s in seeds:
        A=data[(a,s)]; Bd=data[(b,s)]; keys=sorted(set(A)&set(Bd)); v=[A[k][0]-Bd[k][0] for k in keys]; allv+=v
        n,m,ci,_=stats(v); print("  %-11s minus %-11s seed %s games %5d diff %+.3f +- %.3f" % (a,b,s,n,m,ci))
    n,m,ci,_=stats(allv); print("  %-11s minus %-11s POOLED    games %5d diff %+.3f +- %.3f" % (a,b,n,m,ci))
paired("MCI:10","MC:10",["1001","7103"]); paired("MCI:10","MCI:5",["1001","7103"])
paired("MCI:20","MCI:10",["1001"]); paired("MCI:40","MCI:20",["1001"]); paired("MCIplay:10","MCIbid:40",["1001"])
print()
# unpaired increments between pooled rows, with a conservative interval that ignores the positive correlation on shared deals
def pooled(p):
    D=[]
    for seed,_ in sets[p]:
        d=data[(p,seed)]; D+=[d[g][0]-d[g][1] for g in d]
    return stats(D)
for a,b in (("MCI:10","MCI:5"),("MCI:20","MCI:10"),("MCI:40","MCI:20")):
    na,ma,cia,_=pooled(a); nb,mb,cib,_=pooled(b)
    print("  pooled %s minus pooled %s: %+.2f (independent-sets bound +- %.2f)" % (a,b,ma-mb,math.sqrt(cia**2+cib**2)))
