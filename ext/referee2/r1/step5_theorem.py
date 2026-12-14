#!/usr/bin/env python3
"""step5_theorem.py -- numerical tests of Theorem 3 and Corollary 4 with profiles
built here (not taken from theory2's segment files), and mixtures the theorem does
not cover.

Covered cases (the theorem predicts: equilibrium, same bids, affine values):
  B1  n=3  P = convention B, Q = Jester rule (3/4,1/12,1/12,1/12) AND Wizard rule
           (0,1/6,5/12,5/12); M = (2P+Q)/3
  B2  n=4  P = B, Q = Jester rule (39/40,1/120,1/120,1/120) and tilted low-card rule
           (43/120, 1/3, 37/120 over the three other suits); M = (P+Q)/2
  B3  n=5  P = B', Q = low hearts/diamonds/clubs leave spades with probability 1/600,
           low spades tilted, Jester rule (1199/1200,0,1/1200,0); M = (P+Q)/2
  B3x n=5  the same directions 20 times larger: the bids change, so the theorem does
           not apply; reported to show that the same-bids hypothesis matters
  B4  n=6  P = B, Q = Jester rule (59/60,0,1/120,1/120); M = (P+Q)/2
Not covered (different bid rules at the two ends):
  C1  n=3 (A+B)/2      C2  n=4 (A+B)/2     C3  n=4 (B+B')/2
  C4  n=5 (A+B)/2      C5  n=6 (A+B)/2
"""
import os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import *

bad = 0
def check(c, msg):
    global bad
    if not c:
        bad += 1
        print("  FAILED: " + msg)
    return c

def load(name):
    return judge.load_profile(os.path.join(T2, name))

def low_cards(X, D):
    return [c for c in range(52) if X[c][c // 13] < D]

ONLY = [a for a in sys.argv[1:] if not a.startswith("-")]

def covered(tag, n, P_X, P_D, Q_X, Q_D, lam, engP, engQ, engM, what, expect_hyp=True):
    if ONLY and tag not in ONLY:
        return
    print("---- %s (n=%d): %s" % (tag, n, what))
    # P and Q by forward induction
    profP, tP = build(tag + "_P", n, P_D, P_X)
    resP, vP, PP = verify(tag + "_P", profP, engP)
    profQ, tQ = build(tag + "_Q", n, Q_D, Q_X)
    resQ, vQ, PQ = verify(tag + "_Q", profQ, engQ)
    print("  P: %s; cards naming each suit %s" % (short(resP), resP["cards_naming_suit"]))
    print("  Q: %s; cards naming each suit %s" % (short(resQ), resQ["cards_naming_suit"]))
    hyp = (resP["equilibrium"] and resQ["equilibrium"] and tP == 0 and tQ == 0 and not resP["ties"] and not resQ["ties"]
           and PP[3] == PQ[3] and min(resP["cards_naming_suit"]) >= n and min(resQ["cards_naming_suit"]) >= n)
    print("  hypotheses of Theorem 3 (both equilibria, no ties, identical bid tables, at least n cards name each suit): %s   [bid tables identical: %s]" % (hyp, PP[3] == PQ[3]))
    if expect_hyp:
        check(hyp, "%s: the two end points do not satisfy the hypotheses; test not valid" % tag)
    else:
        check(not hyp, "%s: expected the hypotheses to fail here" % tag)
        print("  (this case is OUTSIDE the theorem: the perturbation is large enough to change the bids)")
    # the mixture with the bids R
    MX, MD = mix(P_X, P_D, Q_X, Q_D, lam)
    profM = os.path.join(WORK, tag + "_M.prof")
    write_profile(profM, n, MD, MX, PP[3])
    resM, vM, PM = verify(tag + "_M", profM, engM)
    # forward induction at the mixture gives R again
    profM2, tM = build(tag + "_M_fi", n, MD, MX)
    sameR = judge.load_profile(profM2)[3] == PP[3]
    aff = all(vM[i] == (1 - Fr(lam)) * vP[i] + Fr(lam) * vQ[i] for i in range(n))
    print("  M = (1-%s) P + %s Q (D=%d) with the bids R: %s" % (lam, lam, MD, short(resM)))
    print("  forward induction at M reproduces R: %s; seat values of M equal the affine interpolation exactly: %s; dealer's value P, Q, M: %s, %s, %s"
          % (sameR, aff, vP[n - 1], vQ[n - 1], vM[n - 1]))
    print("  seat values P: %s" % "  ".join(str(v) for v in vP))
    print("  seat values Q: %s" % "  ".join(str(v) for v in vQ))
    print("  seat values M: %s" % "  ".join(str(v) for v in vM))
    print("  seats whose value differs between P and Q: %s" % [i + 1 for i in range(n) if vP[i] != vQ[i]])
    if expect_hyp:
        check(resM["equilibrium"] and sameR and aff and tM == 0, "%s: Theorem 3 prediction fails" % tag)
    else:
        print("  => outside the hypotheses: Q is an equilibrium with its own bids: %s; the mixture with the bids R of P is an equilibrium: %s" % (resQ["equilibrium"], resM["equilibrium"]))

def uncovered(tag, n, X0, D0, X1, D1, eng, what, M0=None, M1=None):
    print("---- %s (n=%d): %s" % (tag, n, what))
    MX, MD = mix(X0, D0, X1, D1, Fr(1, 2))
    prof, ties = build(tag, n, MD, MX)
    res, v, P = verify(tag, prof, eng)
    print("  bid tables of the two ends identical: %s" % (M0 == M1))
    print("  mixture 1/2 + 1/2 (D=%d) with its own forward-induction bids: %s" % (MD, short(res)))
    print("     forward-induction bids equal to end 0's: %s, to end 1's: %s; ties in the forward induction: %d" % (P[3] == M0, P[3] == M1, ties))
    cards = sorted({judge.cardname(d) for d, t, g in res["dealer_gain_pairs"]})
    if cards:
        print("     dealer cards with a strictly better suit than one they name: %s" % " ".join(cards))
    out = [res["equilibrium"]]
    for k, Mk in ((0, M0), (1, M1)):
        pk = os.path.join(WORK, "%s_bids%d.prof" % (tag, k))
        write_profile(pk, n, MD, MX, Mk)
        rk, vk, _ = verify("%s_bids%d" % (tag, k), pk, [eng[-1]])
        print("  the same mixture with the bids of end %d: %s" % (k, short(rk)))
        out.append(rk["equilibrium"])
    print("  => equilibrium with forward-induction bids / end-0 bids / end-1 bids: %s / %s / %s" % tuple(out))
    return out

# ------------------------------------------------------------------ B1
n, D, X, M = load("prof_n3_B.txt")
P_X = scale(X, D, 36)
Q_X = [list(r) for r in P_X]
for c in range(52, 55): Q_X[c] = [0, 6, 15, 15]
for c in range(55, 59): Q_X[c] = [27, 3, 3, 3]
covered("B1", 3, P_X, 36, Q_X, 36, Fr(1, 3), engines_for(3), engines_for(3), engines_for(3),
        "P = B; Q = Jester (3/4,1/12,1/12,1/12), Wizard (0,1/6,5/12,5/12); M = (2P+Q)/3")

# ------------------------------------------------------------------ B2
n, D, X, M = load("prof_n4_B_even.txt")
P_X = scale(X, D, 2400)
Q_X = [list(r) for r in P_X]
for c in range(55, 59): Q_X[c] = [2340, 20, 20, 20]
for c in low_cards(P_X, 2400):
    oth = [t for t in range(4) if t != c // 13]
    row = [0, 0, 0, 0]
    for t, wgt in zip(oth, (860, 800, 740)): row[t] = wgt
    Q_X[c] = row
covered("B2", 4, P_X, 2400, Q_X, 2400, Fr(1, 2), engines_for(4), engines_for(4), engines_for(4),
        "P = B; Q = Jester (39/40,1/120,1/120,1/120), low cards (43/120,1/3,37/120) over the other suits; M = (P+Q)/2")

# ------------------------------------------------------------------ B3 and B3x
n, D, X, M = load("prof_n5_B_to0.txt")
P_X = scale(X, D, 1200)
def b3_rule(jes, lowsp, sp, oth_w):
    Q = [list(r) for r in P_X]
    for c in range(55, 59): Q[c] = list(jes)
    for c in low_cards(P_X, 1200):
        s = c // 13
        oth = [t for t in range(4) if t != s]
        row = [0, 0, 0, 0]
        if s == 0:
            for t, wgt in zip(oth, lowsp): row[t] = wgt
        else:
            row[0] = sp
            for t in oth:
                if t != 0: row[t] = oth_w
        Q[c] = row
    return Q
covered("B3", 5, P_X, 1200, b3_rule((1199, 0, 1, 0), (401, 400, 399), 1198, 1), 1200, Fr(1, 2), engines_for(5), engines_for(5), engines_for(5),
        "P = B'; Q = low hearts/diamonds/clubs name spades 599/600 and the two others 1/1200 each, low spades (401,400,399)/1200, Jester (1199/1200,0,1/1200,0); M = (P+Q)/2")
covered("B3x", 5, P_X, 1200, b3_rule((1188, 0, 12, 0), (420, 400, 380), 1160, 20), 1200, Fr(1, 2), engines_for(5), engines_for(5), engines_for(5),
        "P = B'; Q = the same directions, 20 times larger (low cards leave spades with probability 1/30)", expect_hyp=False)

# ------------------------------------------------------------------ B4
n, D, X, M = load("prof_n6_B_even.txt")
P_X = scale(X, D, 1200)
Q_X = [list(r) for r in P_X]
for c in range(55, 59): Q_X[c] = [1180, 0, 10, 10]
covered("B4", 6, P_X, 1200, Q_X, 1200, Fr(1, 2), ["m3"], ["m1", "m3"], ["m1", "m3"],
        "P = B; Q = Jester (59/60,0,1/120,1/120); M = (P+Q)/2   [P by m3 only: m1 was run on the same profile in step 2]")

# ------------------------------------------------------------------ not covered
print()
print("==== mixtures that Theorem 3 does NOT cover (the two ends have different bid rules) ====")
summary = []
for tag, n, f0, f1, what in (("C1", 3, "prof_n3_A.txt", "prof_n3_B.txt", "(A + B)/2"),
                             ("C2", 4, "prof_n4_A.txt", "prof_n4_B_even.txt", "(A + B)/2"),
                             ("C3", 4, "prof_n4_B_even.txt", "prof_n4_B_to0.txt", "(B + B')/2"),
                             ("C4", 5, "prof_n5_A.txt", "prof_n5_B_even.txt", "(A + B)/2"),
                             ("C5", 6, "prof_n6_A.txt", "prof_n6_B_even.txt", "(A + B)/2")):
    if ONLY and tag not in ONLY:
        continue
    n0, D0, X0, M0 = load(f0); n1, D1, X1, M1 = load(f1)
    eng = engines_for(n)
    out = uncovered(tag, n, X0, D0, X1, D1, eng, what, M0, M1)
    summary.append((tag, n, what, out))
print()
for tag, n, what, out in summary:
    print("%s n=%d %-11s equilibrium with forward-induction bids: %s; with end-0 bids: %s; with end-1 bids: %s" % (tag, n, what, out[0], out[1], out[2]))
print("\nFAILED CHECKS: %d" % bad)
sys.exit(1 if bad else 0)
