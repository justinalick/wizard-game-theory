#!/usr/bin/env python3
"""step4_outsideF.py -- REPORT.md Section 3.2, last paragraph ([observed]): for three
players the dealer's best-reply iteration, started from rules in which the lowest
1, 2, 4, 6, 9 or all 13 ranks of every suit name the other suits (1/3 each), returns
to the own-suit rule in one or two steps, under A and under B.
My reading: Jester rule fixed (A: even; B: always spades); Wizard holder starts on A's
or B's rule and then goes to his best suits; a suited card names its own suit when that
is weakly best and otherwise mixes evenly over its best suits."""
import os, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import *
D = 12
def even_over(s): return [D // len(s) if t in s else 0 for t in range(4)]
bad = 0
for conv, J, W in (("A", [3, 3, 3, 3], [3, 3, 3, 3]), ("B", [12, 0, 0, 0], [0, 4, 4, 4])):
    for k in (1, 2, 4, 6, 9, 13):
        X = []
        for d in range(59):
            if d >= 55: X.append(list(J))
            elif d >= 52: X.append(list(W))
            else:
                s = d // 13
                X.append(even_over([t for t in range(4) if t != s]) if d % 13 < k else even_over([s]))
        trace = []
        for step in range(1, 7):
            prof, ties = build("outF", 3, D, X)
            res, vals, P = verify("outF", prof, ["m2"])
            U = [[Fr(x) for x in row] for row in res["U"]]
            X2 = []
            for d in range(59):
                best = [t for t in range(4) if U[d][t] == max(U[d])]
                if d >= 55: X2.append(list(J))
                elif d >= 52: X2.append(even_over(best))
                else: X2.append(even_over([d // 13]) if d // 13 in best else even_over(best))
            own = all(X2[d][d // 13] == D for d in range(52))
            # smallest advantage of the own suit over the best other suit, over the 52 suited cards
            adv = min(U[d][d // 13] - max(U[d][t] for t in range(4) if t != d // 13) for d in range(52))
            trace.append((own, adv))
            if X2 == X: break
            X = X2
        first_own = next((i + 1 for i, (o, a) in enumerate(trace) if o), None)
        ok = first_own in (1, 2)
        bad += (not ok)
        print("under %s, lowest %2d ranks start on other suits: best reply is the own-suit rule from step %s on (fixed point after %d steps; equilibrium at the end: %s); smallest own-suit advantage against the starting bids: %s = %.4f points"
              % (conv, k, first_own, len(trace), res["equilibrium"], trace[0][1], float(trace[0][1])))
print("starts that did not return to the own-suit rule within two steps: %d" % bad)
