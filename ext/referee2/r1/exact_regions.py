#!/usr/bin/env python3
"""exact_regions.py -- three players, family F, WITHOUT a grid.
After a suit is named the dealer holds one of its 13 cards (weight 1), a Wizard
(weight w) or a Jester (weight j), 0 <= w, j <= 1. For a fixed bidding rule of seats
1 and 2 every posterior test "7 W - 3 N > 0" is a linear inequality in (w, j)
(Lemma 1). So the set of (w, j) on which forward induction gives one rule is a convex
polygon, computed here exactly (fractions) by clipping the unit square.

 1. the polygon of each of the ten rules seen on the grids; if the ten areas add up to
    exactly 1, no other rule occurs anywhere in F (outside the tie lines);
 2. each grid cell of cells_96.txt lies in the polygon of its rule;
 3. the dealer's value depends only on the four rules and the level u*; for every
    multiset of four rules with a dealer value above the report's maximum: is there
    (w_t, j_t) in the four polygons with sum (1,1)? Decided exactly by Minkowski sums.
"""
import os, sys, itertools
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
DEN = 58 * 57
RK = "23456789TJQKA"

def is_wiz(c): return 52 <= c <= 54
def is_jes(c): return c >= 55
def winner(a, b, d):
    cards = (a, b, d)
    for i, c in enumerate(cards):
        if is_wiz(c): return i
    best, br = -1, -1
    for i, c in enumerate(cards):
        if c < 13 and c > br: br, best = c, i        # trump = suit 0: ranks are the ids 0..12
    if best >= 0: return best
    led = -1
    for c in cards:
        if c < 52: led = c // 13; break
    if led < 0: return 0
    for i, c in enumerate(cards):
        if c < 52 and c // 13 == led and c % 13 > br: br, best = c % 13, i
    return best

def cls(d): return 0 if d < 13 else (1 if is_wiz(d) else (2 if is_jes(d) else None))

print("enumerating the 59*58*57 ordered deals once ...", flush=True)
# seat 1: forms do not depend on any rule
N0 = [[0, 0, 0] for _ in range(59)]; W0 = [[0, 0, 0] for _ in range(59)]
WIN = {}
for a in range(59):
    for d in range(59):
        k = cls(d)
        if d == a or k is None: continue
        for b in range(59):
            if b == a or b == d: continue
            w = winner(a, b, d)
            WIN[(a, b, d)] = w
            N0[a][k] += 1
            if w == 0: W0[a][k] += 1
def form(Wc, Nc): return tuple(7 * Wc[k] - 3 * Nc[k] for k in range(3))     # const, w, j
L0 = [form(W0[a], N0[a]) for a in range(59)]

def seat2_forms(M0):
    N1 = [[[0, 0, 0] for _ in range(59)] for _ in range(2)]; W1 = [[[0, 0, 0] for _ in range(59)] for _ in range(2)]
    for (a, b, d), w in WIN.items():
        h = (M0 >> a) & 1; k = cls(d)
        N1[h][b][k] += 1
        if w == 1: W1[h][b][k] += 1
    return [[(form(W1[h][b], N1[h][b]), sum(N1[h][b])) for b in range(59)] for h in range(2)]

def clip(poly, f, sign):
    """keep the part of the convex polygon where sign * (f0 + f1 w + f2 j) >= 0"""
    def val(p): return sign * (f[0] + f[1] * p[0] + f[2] * p[1])
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        vp, vq = val(p), val(q)
        if vp >= 0: out.append(p)
        if (vp > 0 and vq < 0) or (vp < 0 and vq > 0):
            t = vp / (vp - vq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    res = []
    for p in out:
        if not res or p != res[-1]: res.append(p)
    if len(res) > 1 and res[0] == res[-1]: res.pop()
    return res

def area(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))) / 2 if len(poly) >= 3 else Fr(0)

def thr(m):
    r = [k for k in range(13) if (m >> k) & 1]; return RK[r[0]] if r else "-"

# rules and their constants from the finest grid
rules = {}; grid = {}
for line in open(os.path.join(HERE, "cells_96.txt")):
    p = line.split()
    if int(p[10]) + int(p[11]): continue
    key = (int(p[3], 16), int(p[4], 16), int(p[5], 16)); U = [int(x) for x in p[14:]]
    rules[key] = (sum(U[0:13]), U[52])
    grid[(int(p[1]), int(p[2]))] = key
SQ = [(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(1), Fr(1)), (Fr(0), Fr(1))]
polys = {}
for key in sorted(rules, key=lambda k: (rules[k][1], rules[k][0])):
    M0, M10, M11 = key
    P = list(SQ)
    for a in range(59):
        P = clip(P, L0[a], 1 if (M0 >> a) & 1 else -1)
    f2 = seat2_forms(M0)
    for h, M in ((0, M10), (1, M11)):
        for b in range(59):
            f, n = f2[h][b]
            if n == 0: continue
            P = clip(P, f, 1 if (M >> b) & 1 else -1)
    polys[key] = P
    print("rule seat 1 from %s | seat 2 %s / %s: polygon with %d vertices, area %s = %.6f; vertices (w, j): %s"
          % (thr(M0), thr(M10), thr(M11), len(P), area(P), float(area(P)), "  ".join("(%s, %s)" % p for p in P)))
tot = sum(area(P) for P in polys.values())
print("sum of the %d areas: %s  -> %s" % (len(polys), tot, "the ten polygons tile the unit square: no other bidding rule occurs in F off the tie lines" if tot == 1 else "NOT 1: other rules exist"))

def inside(P, p, strict=False):
    n = len(P); s = None
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if cr == 0:
            if strict: return False
            continue
        if s is None: s = cr > 0
        elif (cr > 0) != s: return False
    return True
bad = sum(1 for (w, j), key in grid.items() if not inside(polys[key], (Fr(w, 96), Fr(j, 96))))
print("grid 1/96: %d cells without a tie; cells outside the polygon of their rule: %d" % (len(grid), bad))
A = (Fr(1, 4), Fr(1, 4))
print("convention A's cell (1/4, 1/4) lies in: %s" % ", ".join("%s|%s/%s%s" % (thr(k[0]), thr(k[1]), thr(k[2]), " (strictly inside)" if inside(P, A, True) else " (on the boundary)") for k, P in polys.items() if inside(P, A)))

# ---- Minkowski sums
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
def msum(P, Q): return hull([(p[0] + q[0], p[1] + q[1]) for p in P for q in Q])
def in_hull(H, p):
    """closed membership; returns (inside, strictly inside)"""
    if len(H) == 0: return (False, False)
    if len(H) == 1: return (H[0] == p, False)
    if len(H) == 2:
        a, b = H
        cr = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        on = cr == 0 and min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])
        return (on, False)
    return (inside(H, p), inside(H, p, True))

REP = Fr("799020/32509")
names = list(polys)
print("\nmultisets of four rules with a dealer value above the report's maximum %s = %.6f:" % (REP, float(REP)))
best_closed = best_strict = None
for combo in itertools.combinations_with_replacement(names, 4):
    for ustar in sorted({rules[k][1] for k in combo}):
        if any(rules[k][1] > ustar for k in combo): continue
        val = Fr(sum(rules[k][0] for k in combo) + 3 * ustar + 80 * DEN, 59 * DEN)
        if val <= REP: continue
        Q = []
        for k in combo:
            P = polys[k]
            if rules[k][1] < ustar:      # the Wizard holder must not name this suit: w = 0
                P = hull([p for p in clip(clip(P, (Fr(0), Fr(-1), Fr(0)), 1), (Fr(0), Fr(1), Fr(0)), 1)])
            Q.append(P)
        H = Q[0]
        for P in Q[1:]: H = msum(H, P)
        closed, strict = in_hull(H, (Fr(1), Fr(1)))
        print("  dealer %s = %.6f  rules %s : (1,1) in the sum of the four closed polygons: %s; strictly inside: %s"
              % (val, float(val), " + ".join("%s|%s/%s" % (thr(k[0]), thr(k[1]), thr(k[2])) for k in combo), closed, strict))
        if closed and (best_closed is None or val > best_closed): best_closed = val
        if strict and (best_strict is None or val > best_strict): best_strict = val
print("largest dealer value of a rule combination that is feasible: %s = %.6f (closed polygons), %s = %.6f (strictly inside, so without ties)"
      % (best_closed, float(best_closed), best_strict, float(best_strict)))
