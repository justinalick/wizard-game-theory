#!/usr/bin/env python3
"""probe_grid.py D -- beyond the report's two grids: exact minimum and maximum of each
seat's value over the equilibria of family F with weights in multiples of 1/D, found
by an exact search (pairs of cells, then pairs of pairs) instead of listing all
profiles. Cells with an exact 3/7 tie are left out (there the bids are not determined).
Uses cells_D.txt from fam.c. Integer arithmetic (numpy int64, all values < 2^40)."""
import sys, os
import numpy as np
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
D = int(sys.argv[1]); DEN = 58 * 57; DEALS = 59 * 58 * 57
W = []; J = []; UW = []; G = []; ties = 0; own_min = [None] * 13; oth_max = [None] * 13
for line in open(os.path.join(HERE, "cells_%d.txt" % D)):
    p = line.split(); w, j = int(p[1]), int(p[2]); U = [int(x) for x in p[14:]]
    for r in range(13):
        own_min[r] = U[r] if own_min[r] is None else min(own_min[r], U[r])
        oth_max[r] = U[13 + r] if oth_max[r] is None else max(oth_max[r], U[13 + r])
    if int(p[10]) + int(p[11]):
        ties += 1; continue
    W.append(w); J.append(j); UW.append(U[52])
    G.append((int(p[12]), int(p[13]), D * sum(U[0:13]) + 3 * w * U[52] + 4 * j * 20 * DEN))
gap = min(own_min[r] - oth_max[r] for r in range(13))
print("D=%d: %d cells, %d with an exact tie (left out); smallest own-suit advantage over all pairs of cells: %s (condition (S) %s)"
      % (D, (D + 1) ** 2, ties, Fr(gap, DEN), "always holds" if gap > 0 else "CAN FAIL"))
assert gap > 0
W = np.array(W); J = np.array(J); UW = np.array(UW); G = np.array(G, dtype=np.int64)
den = [D * DEALS, D * DEALS, D * 59 * DEN]
A = [Fr("1819415/97527"), Fr("1896515/97527"), Fr("2396510/97527")]
CL = [("1819415/97527", "608155/32509"), ("1896515/97527", "1903090/97527"), ("2391190/97527", "799020/32509")]
S = 2 * D + 1
BIG = np.int64(1) << 60
res = {}
for u in sorted(set(UW.tolist())):
    ok = ((W > 0) & (UW == u)) | ((W == 0) & (UW <= u))
    idx = np.nonzero(ok)[0]
    if not (W[idx] > 0).any(): continue
    w = W[idx]; j = J[idx]
    key = (w[:, None] + w[None, :]) * S + (j[:, None] + j[None, :])
    key = key.ravel()
    for i in range(3):
        g = G[idx, i]
        s = (g[:, None] + g[None, :]).ravel()
        mx = np.full(S * S, -BIG, dtype=np.int64); mn = np.full(S * S, BIG, dtype=np.int64)
        np.maximum.at(mx, key, s); np.minimum.at(mn, key, s)
        mx = mx.reshape(S, S)[:D + 1, :D + 1]; mn = mn.reshape(S, S)[:D + 1, :D + 1]
        tmax = mx + mx[::-1, ::-1]; tmin = mn + mn[::-1, ::-1]
        tmax[(mx < 0) | (mx[::-1, ::-1] < 0)] = -BIG; tmin[(mn >= BIG) | (mn[::-1, ::-1] >= BIG)] = BIG
        hi, lo = int(tmax.max()), int(tmin.min())
        if hi > 0: res.setdefault(i, []).append((Fr(hi, den[i]), Fr(lo, den[i]), u))
for i in range(3):
    hi = max(r[0] for r in res[i]); lo = min(r[1] for r in res[i])
    print("  seat %d: min %s = %.6f, max %s = %.6f | report's grids: min %s, max %s -> min %s, max %s"
          % (i + 1, lo, float(lo), hi, float(hi), CL[i][0], CL[i][1],
             "SAME" if lo == Fr(CL[i][0]) else ("LOWER by %.6f" % float(Fr(CL[i][0]) - lo) if lo < Fr(CL[i][0]) else "higher"),
             "SAME" if hi == Fr(CL[i][1]) else ("HIGHER by %.6f" % float(hi - Fr(CL[i][1])) if hi > Fr(CL[i][1]) else "lower")))
