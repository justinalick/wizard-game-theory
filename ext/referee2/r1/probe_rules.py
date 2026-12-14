#!/usr/bin/env python3
"""probe_rules.py -- family F: the dealer's value depends on a profile only through
the bidding rule of each suit's cell and the common Wizard-holder value u* of the named
suits:  value = ( sum_t S(rule_t) + 3 u* + 80 ) / 59,  S(rule) = sum over the 13 ranks
of the own-suit dealer value. Lists, for every grid available, the distinct rules, S and
the Wizard-holder value, and then every multiset of four rules with a dealer value above
the report's maximum, with the grids on which it is realized by an equilibrium."""
import os, sys, glob, itertools
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
DEN = 58 * 57
RK = "23456789TJQKA"
def thr(m):
    m = int(m, 16); r = [k for k in range(13) if (m >> k) & 1]; return RK[r[0]] if r else "-"
grids = {}
rules = {}
for path in sorted(glob.glob(os.path.join(HERE, "cells_*.txt")), key=lambda p: int(p.split("_")[-1][:-4])):
    D = int(path.split("_")[-1][:-4])
    cells = {}
    for line in open(path):
        p = line.split(); U = [int(x) for x in p[14:]]
        if int(p[10]) + int(p[11]): continue
        key = (thr(p[3]), thr(p[4]), thr(p[5]), p[3], p[4], p[5])
        S = sum(U[0:13]); uw = U[52]
        if key in rules: assert rules[key] == (S, uw), "S or the Wizard value is not constant on a rule"
        rules[key] = (S, uw)
        cells[(int(p[1]), int(p[2]))] = key
    grids[D] = cells
    print("grid 1/%d: %d cells without a tie, %d distinct rules (masks of seats 1 and 2)" % (D, len(cells), len(set(cells.values()))))
names = sorted(rules, key=lambda k: (rules[k][1], rules[k][0]))
print("\nrules found on any grid: %d" % len(names))
for k in names:
    print("  seat 1 from %s | seat 2 %s / %s : S = %s = %.6f, Wizard-holder value %s = %.6f" % (k[0], k[1], k[2], Fr(rules[k][0], DEN), rules[k][0] / DEN, Fr(rules[k][1], DEN), rules[k][1] / DEN))
REP = Fr("799020/32509")
def feasible(D, combo, ustar):
    """is there an equilibrium on grid D whose four cells have these rules, with level ustar?"""
    cells = grids[D]
    by = {}
    for (w, j), k in cells.items(): by.setdefault(k, []).append((w, j))
    def opts(k):
        return [(w, j) for (w, j) in by.get(k, []) if (rules[k][1] == ustar) or (w == 0 and rules[k][1] < ustar)]
    o = [opts(k) for k in combo]
    if any(not x for x in o): return None
    s01 = {}
    for a in o[0]:
        for b in o[1]:
            s01.setdefault((a[0] + b[0], a[1] + b[1]), (a, b))
    for c in o[2]:
        for d in o[3]:
            key = (D - c[0] - d[0], D - c[1] - d[1])
            if key in s01:
                a, b = s01[key]
                if any(x[0] > 0 for x in (a, b, c, d)): return (a, b, c, d)
    return None
cands = []
for combo in itertools.combinations_with_replacement(names, 4):
    for ustar in sorted({rules[k][1] for k in combo}):
        if any(rules[k][1] > ustar for k in combo): continue      # a suit better than the named ones: (W) fails
        val = Fr(sum(rules[k][0] for k in combo) + 3 * ustar + 80 * DEN, 59 * DEN)
        if val > REP: cands.append((val, combo, ustar))
cands.sort(reverse=True)
print("\nmultisets of four rules whose dealer value exceeds the report's maximum 799020/32509 = 24.578424: %d" % len(cands))
for val, combo, ustar in cands:
    found = [D for D in grids if feasible(D, combo, ustar)]
    print("  dealer %s = %.6f  rules %s  realized by a grid equilibrium on 1/D for D in %s" % (val, float(val), " + ".join("%s|%s/%s" % k[:3] for k in combo), found if found else "none of the grids"))
