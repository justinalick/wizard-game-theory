#!/usr/bin/env python3
# NOT RUN: written at the end of the session, never executed; its output is not part of the referee report.
"""exact_ranges.py -- three players, family F, WITHOUT a grid: exact minimum and
maximum of every seat's value over F.

Setting as in exact_regions.py: each suit t has a cell (w_t, j_t) in the unit square,
sum_t w_t = sum_t j_t = 1; the cell lies in the closed polygon P_r of its bidding rule r;
condition (W): all suits with w_t > 0 have the same, largest Wizard-holder value u*.
Within one rule a seat's value contribution is an affine function of (w, j) (Lemma 1):
   seat 1, seat 2:  f_r(w,j) = (g0 + g1 w + g2 j) / (59*58*57)
   dealer:          f_r(w,j) = (S_r + 3 w UW_r + 80 j * 58*57) / (59 * 58*57)
So for every multiset of four rules and every level u* the extreme value is a linear
programme in 8 variables. It is solved EXACTLY through its Lagrangian dual
   max  =  min over lam in Q^2 of  lam.(1,1) + sum_t max_{v vertex of Q_t} ( f_t(v) - lam.v ),
a convex piecewise-linear function of lam whose minimum sits at an intersection of two
of the lines "two vertices of one polygon tie"; all such intersections are evaluated
with fractions. (Q_t = P_t, or P_t cut down to w = 0 when the suit's Wizard-holder value
is below u*.) Feasibility is decided first, exactly, by a Minkowski sum.
The optimum over CLOSED polygons is reported; points on tie lines are included there.
"""
import os, sys, itertools
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
DEN = 58 * 57; DEALS = 59 * DEN
RK = "23456789TJQKA"

def is_wiz(c): return 52 <= c <= 54
def is_jes(c): return c >= 55
def winner(a, b, d):
    cards = (a, b, d)
    for i, c in enumerate(cards):
        if is_wiz(c): return i
    best, br = -1, -1
    for i, c in enumerate(cards):
        if c < 13 and c > br: br, best = c, i
    if best >= 0: return best
    led = -1
    for c in cards:
        if c < 52: led = c // 13; break
    if led < 0: return 0
    for i, c in enumerate(cards):
        if c < 52 and c // 13 == led and c % 13 > br: br, best = c % 13, i
    return best
def cls(d): return 0 if d < 13 else (1 if is_wiz(d) else (2 if is_jes(d) else None))

N0 = [[0, 0, 0] for _ in range(59)]; W0 = [[0, 0, 0] for _ in range(59)]
WIN = {}
for a in range(59):
    for d in range(59):
        k = cls(d)
        if d == a or k is None: continue
        for b in range(59):
            if b == a or b == d: continue
            w = winner(a, b, d); WIN[(a, b, d)] = w
            N0[a][k] += 1
            if w == 0: W0[a][k] += 1
def form(Wc, Nc): return tuple(7 * Wc[k] - 3 * Nc[k] for k in range(3))
def score(bid, Wc, Nc): return tuple((40 * Wc[k] - 10 * Nc[k]) if bid else (20 * Nc[k] - 30 * Wc[k]) for k in range(3))
def seat2(M0):
    N1 = [[[0, 0, 0] for _ in range(59)] for _ in range(2)]; W1 = [[[0, 0, 0] for _ in range(59)] for _ in range(2)]
    for (a, b, d), w in WIN.items():
        h = (M0 >> a) & 1; k = cls(d)
        N1[h][b][k] += 1
        if w == 1: W1[h][b][k] += 1
    return N1, W1
def clip(poly, f, sign):
    def val(p): return sign * (f[0] + f[1] * p[0] + f[2] * p[1])
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        vp, vq = val(p), val(q)
        if vp >= 0: out.append(p)
        if (vp > 0 and vq < 0) or (vp < 0 and vq > 0):
            t = vp / (vp - vq); out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    res = []
    for p in out:
        if p not in res: res.append(p)
    return res
def thr(m):
    r = [k for k in range(13) if (m >> k) & 1]; return RK[r[0]] if r else "-"
def hull(pts):
    pts = sorted(set(pts))
    if len(pts) <= 2: return pts
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]
def in_hull(H, p):
    if len(H) == 0: return False
    if len(H) == 1: return H[0] == p
    if len(H) == 2:
        a, b = H
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        return cr == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
    s = None
    for i in range(len(H)):
        a, b = H[i], H[(i + 1) % len(H)]
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if cr == 0: continue
        if s is None: s = cr > 0
        elif (cr > 0) != s: return False
    return True

# ---- rules (masks and constants) from the finest grid, polygons and value functions exactly
rules = {}; grid = {}
for line in open(os.path.join(HERE, "cells_96.txt")):
    p = line.split()
    if int(p[10]) + int(p[11]): continue
    key = (int(p[3], 16), int(p[4], 16), int(p[5], 16)); U = [int(x) for x in p[14:]]
    rules[key] = (sum(U[0:13]), U[52])
    grid[(int(p[1]), int(p[2]))] = (key, int(p[12]), int(p[13]))
SQ = [(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(1), Fr(1)), (Fr(0), Fr(1))]
R = {}
for key in sorted(rules, key=lambda k: (rules[k][1], rules[k][0])):
    M0, M10, M11 = key
    P = list(SQ)
    g1 = [0, 0, 0]; g2 = [0, 0, 0]
    for a in range(59):
        P = clip(P, form(W0[a], N0[a]), 1 if (M0 >> a) & 1 else -1)
        s = score((M0 >> a) & 1, W0[a], N0[a]); g1 = [g1[k] + s[k] for k in range(3)]
    N1, W1 = seat2(M0)
    for h, M in ((0, M10), (1, M11)):
        for b in range(59):
            if sum(N1[h][b]) == 0: continue
            P = clip(P, form(W1[h][b], N1[h][b]), 1 if (M >> b) & 1 else -1)
            s = score((M >> b) & 1, W1[h][b], N1[h][b]); g2 = [g2[k] + s[k] for k in range(3)]
    S, UW = rules[key]
    # value functions (const, w, j) of the three seats, as fractions
    f = [tuple(Fr(x, DEALS) for x in g1), tuple(Fr(x, DEALS) for x in g2), (Fr(S, 59 * DEN), Fr(3 * UW, 59 * DEN), Fr(80, 59))]
    R[key] = dict(P=hull(P), f=f, UW=UW, name="%s|%s/%s" % (thr(M0), thr(M10), thr(M11)), g=(g1, g2))
# consistency with the grid: G0 and G1 of every cell of cells_96.txt
bad = 0
for (w, j), (key, G0, G1) in grid.items():
    g1, g2 = R[key]["g"]
    if 96 * g1[0] + w * g1[1] + j * g1[2] != G0 or 96 * g2[0] + w * g2[1] + j * g2[2] != G1: bad += 1
print("affine value functions per rule reproduce G0, G1 of all %d tie-free cells of the 1/96 grid: %s" % (len(grid), bad == 0))
assert bad == 0

def lp_max(Q, F):
    """max of sum_t F_t(p_t) over p_t in conv(Q_t), sum p_t = (1,1); exact, via the dual. None if infeasible."""
    H = Q[0]
    for P in Q[1:]: H = hull([(p[0] + q[0], p[1] + q[1]) for p in H for q in P])
    if not in_hull(H, (Fr(1), Fr(1))): return None
    vals = [[(fn[0] + fn[1] * v[0] + fn[2] * v[1], v) for v in P] for P, fn in zip(Q, F)]
    def g(lam):
        return lam[0] + lam[1] + sum(max(c - lam[0] * v[0] - lam[1] * v[1] for c, v in vs) for vs in vals)
    # lines c_u - lam.u = c_v - lam.v  <=>  lam.(u - v) = c_u - c_v
    lines = set()
    for vs in vals:
        for (cu, u), (cv, v) in itertools.combinations(vs, 2):
            a, b, c = u[0] - v[0], u[1] - v[1], cu - cv
            if a == 0 and b == 0: continue
            # normalise
            if a != 0: lines.add((Fr(1), b / a, c / a))
            else: lines.add((Fr(0), Fr(1), c / b))
    lines = list(lines)
    best = None
    for (a1, b1, c1), (a2, b2, c2) in itertools.combinations(lines, 2):
        det = a1 * b2 - a2 * b1
        if det == 0: continue
        lam = ((c1 * b2 - c2 * b1) / det, (a1 * c2 - a2 * c1) / det)
        v = g(lam)
        if best is None or v < best: best = v
    return best

names = list(R)
GRID = [(Fr("1819415/97527"), Fr("608155/32509")), (Fr("1896515/97527"), Fr("1903090/97527")), (Fr("2391190/97527"), Fr("799020/32509"))]
print("\nexact extremes over family F (closed polygons); 'report' = REPORT.md Section 3.3, both of its grids")
for seat in range(3):
    for sense, label in ((1, "max"), (-1, "min")):
        best = None; nlp = 0; ncomb = 0
        ref = GRID[seat][1] if sense == 1 else GRID[seat][0]
        hits = []
        for combo in itertools.combinations_with_replacement(names, 4):
            for ustar in sorted({R[k]["UW"] for k in combo}):
                if any(R[k]["UW"] > ustar for k in combo): continue
                Q = []
                for k in combo:
                    P = R[k]["P"]
                    if R[k]["UW"] < ustar:
                        P = hull(clip(P, (Fr(0), Fr(-1), Fr(0)), 1))      # w = 0 only
                    Q.append(P)
                if any(len(P) == 0 for P in Q): continue
                ncomb += 1
                F = [tuple(sense * x for x in R[k]["f"][seat]) for k in combo]
                # cheap bound: every suit at its own best vertex
                bound = sum(max(fn[0] + fn[1] * v[0] + fn[2] * v[1] for v in P) for P, fn in zip(Q, F))
                if bound < sense * ref: continue                          # cannot reach the grid extreme
                v = lp_max(Q, F); nlp += 1
                if v is None: continue
                if best is None or v > best: best = v
                if v >= sense * ref: hits.append((sense * v, " + ".join(R[k]["name"] for k in combo)))
        val = sense * best
        cmpv = "SAME as the report" if val == ref else ("BEYOND the report by %s = %.6f" % (abs(val - ref), float(abs(val - ref))))
        print("  seat %d %s over F: %s = %.6f   (report: %s = %.6f)  -> %s   [%d rule combinations, %d exact LPs]"
              % (seat + 1, label, val, float(val), ref, float(ref), cmpv, ncomb, nlp))
        for hv, hn in sorted(set(hits), reverse=(sense == 1))[:4]:
            print("        attaining or passing the report's value: %s = %.6f with rules %s" % (hv, float(hv), hn))
