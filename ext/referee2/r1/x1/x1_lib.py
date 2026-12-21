#!/usr/bin/env python3
"""x1_lib.py -- shared exact machinery for X1 (three players, family F, Wizard turned up).

Family F (ext/theory2/REPORT.md Section 3, ext/referee2/r1/REPORT.md): a suited dealer names
his own suit; a dealer holding a Wizard names suit t with probability w_t, one holding a
Jester with probability j_t; sum_t w_t = sum_t j_t = 1. After suit t is named, the dealer
holds one of its 13 cards (weight 1 each), one of 3 Wizards (weight w_t) or one of 4
Jesters (weight j_t). Seats 1 and 2 bid by forward induction.

Everything here is exact (integers and fractions). Written for X1 from shared/RULES.md and
the referee's exact_regions.py; the trick rule is re-typed, not imported.
Cards (trump frame, trump = suit 0): 0..51 suited (suit id//13, rank id%13), 52..54 Wizards,
55..58 Jesters.
"""
import itertools
from fractions import Fraction as Fr

NC = 59
DEN = 58 * 57            # ordered deals of the two other seats, given the dealer's card
DEALS = 59 * DEN
RK = "23456789TJQKA"


def is_wiz(c): return 52 <= c <= 54
def is_jes(c): return c >= 55


def winner(a, b, d):
    """seat index (0, 1, 2 = dealer) that wins the trick a, b, d; trump = suit 0"""
    cards = (a, b, d)
    for i, c in enumerate(cards):
        if is_wiz(c):
            return i
    best, br = -1, -1
    for i, c in enumerate(cards):
        if c < 13 and c > br:
            br, best = c, i
    if best >= 0:
        return best
    led = -1
    for c in cards:
        if c < 52:
            led = c // 13
            break
    if led < 0:
        return 0
    for i, c in enumerate(cards):
        if c < 52 and c // 13 == led and c % 13 > br:
            br, best = c % 13, i
    return best


def cls(d):
    """weight class of a dealer card once suit 0 is named: 0 own-suit card (weight 1),
    1 Wizard (weight w), 2 Jester (weight j), None: a card of another suit (never names suit 0)"""
    if d < 13: return 0
    if is_wiz(d): return 1
    if is_jes(d): return 2
    return None


WIN = {}
for a in range(NC):
    for b in range(NC):
        if b == a: continue
        for d in range(NC):
            if d == a or d == b: continue
            WIN[(a, b, d)] = winner(a, b, d)

# seat 1: counts by weight class (const, w, j); they do not depend on any rule
N0 = [[0, 0, 0] for _ in range(NC)]
W0 = [[0, 0, 0] for _ in range(NC)]
for (a, b, d), w in WIN.items():
    k = cls(d)
    if k is None: continue
    N0[a][k] += 1
    if w == 0: W0[a][k] += 1


def form(Wc, Nc):
    """7 W - 3 N as an affine form (const, w, j): > 0 means bid 1 is strictly better"""
    return tuple(7 * Wc[k] - 3 * Nc[k] for k in range(3))


def score(bid, Wc, Nc):
    """sum over the deals of an information set of the score of the bid, as (const, w, j)"""
    return tuple((40 * Wc[k] - 10 * Nc[k]) if bid else (20 * Nc[k] - 30 * Wc[k]) for k in range(3))


def ev(f, p):
    return f[0] + f[1] * p[0] + f[2] * p[1]


_S2 = {}
def seat2_counts(M0):
    """N1[h][b], W1[h][b] as (const, w, j) for seat 2 holding b after seat 1's bid h"""
    if M0 in _S2: return _S2[M0]
    N1 = [[[0, 0, 0] for _ in range(NC)] for _ in range(2)]
    W1 = [[[0, 0, 0] for _ in range(NC)] for _ in range(2)]
    for (a, b, d), w in WIN.items():
        k = cls(d)
        if k is None: continue
        h = (M0 >> a) & 1
        N1[h][b][k] += 1
        if w == 1: W1[h][b][k] += 1
    _S2[M0] = (N1, W1)
    return N1, W1


def infosets(M0):
    """list of (seat, h, card, form, Ncount) for all information sets of seats 1 and 2 that
    have at least one consistent deal; seat-1 sets do not depend on M0"""
    out = [(1, 0, a, form(W0[a], N0[a]), tuple(N0[a])) for a in range(NC)]
    N1, W1 = seat2_counts(M0)
    for h in range(2):
        for b in range(NC):
            if sum(N1[h][b]) == 0: continue
            out.append((2, h, b, form(W1[h][b], N1[h][b]), tuple(N1[h][b])))
    return out


def rule_at(p):
    """forward-induction rule (M0, M1_0, M1_1) at the point p = (w, j) and the number of
    exact ties (posterior exactly 3/7 at an information set of positive probability)"""
    ties = 0
    M0 = 0
    for a in range(NC):
        f = ev(form(W0[a], N0[a]), p)
        if f > 0: M0 |= 1 << a
        elif f == 0: ties += 1
    N1, W1 = seat2_counts(M0)
    M1 = [0, 0]
    for h in range(2):
        for b in range(NC):
            if ev(N1[h][b], p) == 0: continue
            f = ev(form(W1[h][b], N1[h][b]), p)
            if f > 0: M1[h] |= 1 << b
            elif f == 0: ties += 1
    return (M0, M1[0], M1[1]), ties


def ties_at(key, p):
    """information sets of seats 1, 2 with posterior exactly 3/7 at p, for rule key (positive probability only)"""
    out = []
    for (s, h, c, f, Nf) in infosets(key[0]):
        if ev(Nf, p) > 0 and ev(f, p) == 0:
            out.append((s, h, c))
    return out


# ---------------------------------------------------------------- polygons
def clip(poly, f, sign):
    """part of the convex polygon where sign * f >= 0"""
    def val(q): return sign * ev(f, q)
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
        if p not in res: res.append(p)
    return res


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
    return lo[:-1] + up[:-1]          # counter-clockwise


def area(P):
    if len(P) < 3: return Fr(0)
    return abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2


SQ = [(Fr(0), Fr(0)), (Fr(1), Fr(0)), (Fr(1), Fr(1)), (Fr(0), Fr(1))]


def polygon(key):
    """closed polygon of (w, j) in the unit square on which rule key satisfies every bid
    condition weakly (sign * (7W - 3N) >= 0 at every information set of seats 1, 2)"""
    P = list(SQ)
    for (s, h, c, f, Nf) in infosets(key[0]):
        M = key[0] if s == 1 else key[1 + h]
        P = clip(P, f, 1 if (M >> c) & 1 else -1)
    return hull(P)


def halfplanes(P):
    """convex CCW polygon -> list of (a, b, c) with a w + b j <= c for its edges"""
    if len(P) < 3: raise ValueError("degenerate polygon")
    out = []
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        # inside: cross(q - p, x - p) >= 0  <=>  -(qy-py) x + (qx-px) y >= -(qy-py) px + (qx-px) py
        a, b = -(q[1] - p[1]), (q[0] - p[0])
        c = a * p[0] + b * p[1]
        out.append((-a, -b, -c))
    return out


# ---------------------------------------------------------------- dealer
def dealer_table(key):
    """for rule key: U[d] = dealer holding d (trump frame), names suit 0, hears the bids, bids
    optimally: expected score * DEN; also the dealer's mask per history and his exact ties"""
    M0, M10, M11 = key
    ND = [[0] * NC for _ in range(4)]; WD = [[0] * NC for _ in range(4)]
    for (a, b, d), w in WIN.items():
        h0 = (M0 >> a) & 1
        h1 = ((M10 if h0 == 0 else M11) >> b) & 1
        h = h0 | (h1 << 1)
        ND[h][d] += 1
        if w == 2: WD[h][d] += 1
    U = [0] * NC; MD = [0] * 4; ties = []
    for d in range(NC):
        for h in range(4):
            if not ND[h][d]: continue
            e1 = 40 * WD[h][d] - 10 * ND[h][d]; e0 = 20 * ND[h][d] - 30 * WD[h][d]
            U[d] += max(e1, e0)
            if e1 > e0: MD[h] |= 1 << d
            if e1 == e0: ties.append((h, d))
    return U, MD, ties


def seat_forms(key):
    """affine forms (const, w, j) of the score sums of seats 1 and 2 for this rule; a seat's
    expected score after a Wizard turn-up is sum over suits t of form(p_t) / DEALS"""
    g = [[0, 0, 0], [0, 0, 0]]
    for (s, h, c, f, Nf) in infosets(key[0]):
        M = key[0] if s == 1 else key[1 + h]
        bid = (M >> c) & 1
        if s == 1:
            sc = score(bid, W0[c], N0[c])
        else:
            N1, W1 = seat2_counts(key[0])
            sc = score(bid, W1[h][c], N1[h][c])
        g[s - 1] = [g[s - 1][k] + sc[k] for k in range(3)]
    return tuple(g[0]), tuple(g[1])


def thr(m):
    r = [k for k in range(13) if (m >> k) & 1]
    return RK[r[0]] if r else "-"


def rname(key):
    return "%s|%s/%s" % (thr(key[0]), thr(key[1]), thr(key[2]))


def dec(v, k=6):
    q = (abs(v).numerator * 10 ** k * 2 + v.denominator) // (2 * v.denominator)
    return ("-" if v < 0 and q else "") + "%d.%0*d" % (q // 10 ** k, k, q % 10 ** k)


# ---------------------------------------------------------------- exact LP (dense two-phase simplex, Bland's rule)
def lp_max(c, A_ub, b_ub, A_eq, b_eq):
    """maximize c.x subject to A_ub x <= b_ub, A_eq x = b_eq, x >= 0, in exact fractions.
    Returns (status, value, x) with status 'opt' or 'infeasible' ('unbounded' raises)."""
    nv = len(c)
    rows = []
    rhs = []
    nub = len(A_ub)
    # each <= row gets a slack; rows with negative rhs are multiplied by -1 (slack coefficient -1)
    ncols = nv + nub
    basis = []
    art = []
    for i, (a, b) in enumerate(zip(A_ub, b_ub)):
        r = [Fr(x) for x in a] + [Fr(0)] * nub
        r[nv + i] = Fr(1)
        b = Fr(b)
        if b < 0:
            r = [-x for x in r]; b = -b
            art.append(len(rows)); basis.append(None)
        else:
            basis.append(nv + i)
        rows.append(r); rhs.append(b)
    for a, b in zip(A_eq, b_eq):
        r = [Fr(x) for x in a] + [Fr(0)] * nub
        b = Fr(b)
        if b < 0:
            r = [-x for x in r]; b = -b
        art.append(len(rows)); basis.append(None)
        rows.append(r); rhs.append(b)
    m = len(rows)
    # artificials
    na = len(art)
    for r in rows: r.extend([Fr(0)] * na)
    for k, i in enumerate(art):
        rows[i][ncols + k] = Fr(1)
        basis[i] = ncols + k
    N = ncols + na

    def pivot(pr, pc):
        piv = rows[pr][pc]
        rows[pr] = [x / piv for x in rows[pr]]; rhs[pr] = rhs[pr] / piv
        for i in range(m):
            if i != pr and rows[i][pc] != 0:
                f = rows[i][pc]
                ri = rows[i]; rp = rows[pr]
                rows[i] = [ri[k] - f * rp[k] for k in range(N)]
                rhs[i] -= f * rhs[pr]
        basis[pr] = pc

    def simplex(obj, allowed):
        # obj: list of N coefficients to maximize; reduced costs computed each iteration (small sizes)
        while True:
            # reduced cost: obj_j - sum_i obj_basis(i) * rows[i][j]
            cb = [obj[basis[i]] for i in range(m)]
            enter = None
            for j in range(N):
                if not allowed(j) or j in basis: continue
                rc = obj[j] - sum(cb[i] * rows[i][j] for i in range(m) if rows[i][j] != 0)
                if rc > 0:
                    enter = j; break
            if enter is None: return
            best = None
            for i in range(m):
                if rows[i][enter] > 0:
                    t = rhs[i] / rows[i][enter]
                    if best is None or t < best[0] or (t == best[0] and basis[i] < basis[best[1]]):
                        best = (t, i)
            if best is None: raise RuntimeError("unbounded LP")
            pivot(best[1], enter)

    if na:
        obj1 = [Fr(0)] * ncols + [Fr(-1)] * na
        simplex(obj1, lambda j: True)
        if sum(rhs[i] for i in range(m) if basis[i] >= ncols) != 0:
            return ("infeasible", None, None)
        # drive artificials out of the basis
        for i in range(m):
            if basis[i] >= ncols:
                for j in range(ncols):
                    if rows[i][j] != 0 and j not in basis:
                        pivot(i, j); break
    obj2 = [Fr(x) for x in c] + [Fr(0)] * (N - nv)
    simplex(obj2, lambda j: j < ncols)
    x = [Fr(0)] * N
    for i in range(m): x[basis[i]] = rhs[i]
    val = sum(Fr(c[k]) * x[k] for k in range(nv))
    return ("opt", val, x[:nv])
