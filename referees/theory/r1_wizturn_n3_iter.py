#!/usr/bin/env python3
"""Best-reply iteration for the dealer's trump rule (n = 3, Wizard turned up) from asymmetric conventions.
Jester-holding dealers are always indifferent (value exactly 20), so their convention is kept fixed.
For every other dealer card the rule is replaced by a uniform choice among its exact best replies; repeat."""
import sys
from fractions import Fraction as F
import r1_wizturn_n3 as R
CARDS = R.CARDS

def iterate(sig, label, keepJ=True, iters=12):
    print("##### start:", label)
    seen = []
    for it in range(iters):
        b1, b2, V, ev, mintie, q1s = R.solve(sig)
        new = {}
        changed = 0
        for d in CARDS:
            if R.isJ(d) and keepJ:
                new[d] = sig[d]; continue
            vals = [V[(d, t)] for t in range(4)]
            m = max(vals); arg = [t for t in range(4) if vals[t] == m]
            # keep current rule if its support is inside the argmax (no forced change)
            if all((sig[d][t] == 0) or (t in arg) for t in range(4)):
                new[d] = sig[d]
            else:
                w = [0, 0, 0, 0]
                for t in arg: w[t] = 12 // len(arg)
                new[d] = tuple(w); changed += 1
        print("  iter %d: seat EVs %s  changed rules: %d  closest to 3/7: %.5f" % (it, ", ".join("%.4f" % float(e) for e in ev), changed, float(mintie)))
        if changed == 0:
            print("  FIXED POINT (dealer rule is a best reply; all bids posterior-threshold).")
            nonown = [(d // 13, d % 13 + 2, sig[d]) for d in CARDS if d < 52 and sig[d][d // 13] != 12]
            print("  suited dealer cards NOT naming their own suit:", nonown)
            print("  Wizard holders:", sig[52], " Jester holders:", sig[56])
            for t in range(4):
                tr = [c % 13 + 2 for c in CARDS if c < 52 and c // 13 == t and b1[t][c] == 1]
                print("   named suit %d: seat 1 bids 1 with named-suit ranks %s" % (t, (min(tr) if tr else None)))
            return sig
        if new in seen:
            print("  cycle detected, stop"); return None
        seen.append(new); sig = new
    print("  no convergence"); return None

def conv(Wrule, Jrule):
    s = R.base()
    for d in CARDS:
        if R.isW(d): s[d] = Wrule
        if R.isJ(d): s[d] = Jrule
    return s

iterate(conv((12,0,0,0), (0,12,0,0)), "W holders -> suit 0, J holders -> suit 1")
iterate(conv((12,0,0,0), (12,0,0,0)), "W and J holders -> suit 0")
iterate(conv((0,4,4,4), (12,0,0,0)), "J holders -> suit 0, W holders -> suits 1-3 (convention B)")
iterate(conv((6,6,0,0), (0,0,6,6)), "W holders -> suits 0,1; J holders -> suits 2,3")
iterate(conv((3,3,3,3), (6,6,0,0)), "W uniform; J holders -> suits 0,1")
