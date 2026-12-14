#!/usr/bin/env python3
"""probe_argmax.py D seat -- finds one equilibrium of family F on the grid of 1/D that
maximizes the value of the given seat (1, 2 or 3), prints it, rebuilds it as a full
59-card profile (rv build), tabulates it by plain enumeration (rv m2) and judges it
with the general verifier. Cells with a tie are left out."""
import sys, os, itertools
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import *
D = int(sys.argv[1]); seat = int(sys.argv[2]) - 1
DEN = 58 * 57; DEALS = 59 * 58 * 57
cells = {}
for line in open(os.path.join(HERE, "cells_%d.txt" % D)):
    p = line.split(); U = [int(x) for x in p[14:]]
    if int(p[10]) + int(p[11]): continue
    w, j = int(p[1]), int(p[2])
    cells[(w, j)] = (U[52], (int(p[12]), int(p[13]), D * sum(U[0:13]) + 3 * w * U[52] + 4 * j * 20 * DEN)[seat], (p[3], p[4], p[5]))
best = None
for u in sorted({c[0] for c in cells.values()}):
    ok = [k for k, c in cells.items() if (k[0] > 0 and c[0] == u) or (k[0] == 0 and c[0] <= u)]
    pair = {}
    for a in ok:
        ga = cells[a][1]
        for b in ok:
            key = (a[0] + b[0], a[1] + b[1])
            if key[0] > D or key[1] > D: continue
            g = ga + cells[b][1]
            if key not in pair or g > pair[key][0]: pair[key] = (g, a, b)
    for key, (g, a, b) in pair.items():
        k2 = (D - key[0], D - key[1])
        if k2 in pair:
            tot = g + pair[k2][0]
            if best is None or tot > best[0]: best = (tot, (a, b, pair[k2][1], pair[k2][2]), u)
tot, cs, u = best
den = [D * DEALS, D * DEALS, D * 59 * DEN][seat]
Wr = [c[0] for c in cs]; Jr = [c[1] for c in cs]
print("D=%d seat %d: maximum over the grid equilibria of F: %s = %.6f at Wizard rule %s/%d, Jester rule %s/%d (cells (w,j): %s)"
      % (D, seat + 1, Fr(tot, den), float(Fr(tot, den)), Wr, D, Jr, D, list(cs)))
RK = "23456789TJQKA"
def thr(m):
    m = int(m, 16); r = [k for k in range(13) if (m >> k) & 1]; return RK[r[0]] if r else "-"
print("   bidding rule per suit (seat 1 from | seat 2 after pass / after bid) and Wizard-holder value: "
      + "; ".join("%s | %s / %s, %s" % (thr(cells[c][2][0]), thr(cells[c][2][1]), thr(cells[c][2][2]), Fr(cells[c][0], DEN)) for c in cs))
X = [[D if t == c // 13 else 0 for t in range(4)] if c < 52 else (Wr if c < 55 else Jr) for c in range(59)]
prof, ties = build("probe_D%d_s%d" % (D, seat + 1), 3, D, X)
res, vals, P = verify("probe_D%d_s%d" % (D, seat + 1), prof, ["m1", "m2", "m3"])
print("   full profile, forward-induction bids (ties: %d), engines m1 = m2 = m3: %s" % (ties, short(res)))
print("   seat values: %s = %s" % ("  ".join(map(str, vals)), "  ".join("%.6f" % float(v) for v in vals)))
print("   value of seat %d from the full verifier equals the cell value: %s" % (seat + 1, vals[seat] == Fr(tot, den)))
