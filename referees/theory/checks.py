#!/usr/bin/env python3
"""Referee 2 scratch checks: Prop 1 consequences, Prop 5 position, Prop 6, section 5.1 thresholds."""
from fractions import Fraction as F
from math import comb
from itertools import product

def s(b, x):
    return 20 + 10 * b if x == b else -10 * abs(x - b)

def EV(p, b):
    return sum(pk * s(b, k) for k, pk in enumerate(p))

def Delta(p, b):
    Fb = sum(p[: b + 1])
    pb1 = p[b + 1] if b + 1 < len(p) else 0
    return (30 + 10 * b) * pb1 - (20 + 10 * b) * p[b] + 10 * (1 - 2 * Fb)

print("== Prop 1: Delta formula vs direct EV difference on random distributions")
import random
random.seed(1)
bad = 0
for _ in range(20000):
    n = random.randint(2, 8)
    w = [random.random() ** 3 for _ in range(n)]
    t = sum(w); p = [x / t for x in w]
    for b in range(n - 1):
        if abs(Delta(p, b) - (EV(p, b + 1) - EV(p, b))) > 1e-9:
            bad += 1
print("   mismatches:", bad)

print("== EV(b) need not be unimodal: local rule 'raise while Delta>0' is not the optimal bid")
p = [F(4, 10), F(1, 10), F(5, 10)]
print("   p =", [float(x) for x in p], "EV:", [float(EV(p, b)) for b in range(3)], "Delta(0) =", float(Delta(p, 0)))

print("== 'Ties go up' without the median condition")
p = [F(2, 10), F(2, 10), F(3, 10), F(3, 10)]
print("   p =", [float(x) for x in p], "EV:", [float(EV(p, b)) for b in range(4)],
      "-> two modal counts 2 and 3 equally likely, lower bid 2 is better; F(2) =", float(sum(p[:3])))
# 'b is not above the median' is not the same as F(b) <= 1/2
p = [F(3, 10), F(3, 10), F(4, 10)]
print("   p =", [float(x) for x in p], "median = 1, b = 1 is 'not above the median' but F(1) =", float(sum(p[:2])),
      "Delta(1) =", float(Delta(p, 1)), "(p2 >= p1 holds)")
p = [F(45, 100), F(10, 100), F(10, 100), F(35, 100)]
print("   p =", [float(x) for x in p], "b=1: p2>=p1, b=median? F(0)=.45,F(1)=.55 so median=1; Delta(1) =", float(Delta(p, 1)),
      "EV:", [float(EV(p, b)) for b in range(4)])

print("== bonus term alone is not maximised by the mode")
p = [F(40, 100), F(35, 100), F(25, 100)]
print("   p =", [float(x) for x in p], "(20+10b)p_b =", [float((20 + 10 * b) * p[b]) for b in range(3)], "mode = 0")

print("== 3/7 extension thresholds (3+k)/(7+2k), brute check")
for k in range(5):
    thr = F(3 + k, 7 + 2 * k)
    ok = True
    for num in range(0, 1001):
        q = F(num, 1000)
        p = [0] * k + [1 - q, q]
        best = max(range(k + 2), key=lambda b: (EV(p, b), -b))  # ties -> lower
        want = k + 1 if q > thr else k
        if best != want:
            ok = False
    print("   k =", k, "threshold", thr, "= %.4f" % float(thr), "brute agrees:", ok)

print("== hit-rate exchange rate ignores misses by more than one trick")
# two bid-targeted distributions; misses can be by 2
p0 = [F(60, 100), F(15, 100), F(25, 100)]   # when targeting 0: hit .60, miss by 1 .15, by 2 .25
p1 = [F(25, 100), F(44, 100), F(31, 100)]   # when targeting 1: hit .44 (ratio .733 < .75), misses by one
print("   h1/h0 = %.3f (< 0.75) yet EV(0) = %.2f < EV(1) = %.2f" % (float(p1[1] / p0[0]), float(EV(p0, 0)), float(EV(p1, 1))))

print("== Section 5.1 inequality: largest H with C(54-H,n-1)/C(58,n-1) > 3/7")
for n in (3, 4, 5, 6):
    Hs = [H for H in range(0, 13) if F(comb(54 - H, n - 1), comb(58, n - 1)) > F(3, 7)]
    print("   n =", n, "max H =", max(Hs), " value at max H = %.5f" % float(F(comb(54 - max(Hs), n - 1), comb(58, n - 1))),
          " at max H+1 = %.5f" % float(F(comb(54 - max(Hs) - 1, n - 1), comb(58, n - 1))) if max(Hs) < 12 else "")
print("   side Ace on lead, n=4: q = %.4f, cost of bidding 1 = %.2f" % (comb(42, 3) / comb(58, 3), 30 - 70 * comb(42, 3) / comb(58, 3)))
print("   side J/10 on lead, n=3: %.4f %.4f" % (comb(39, 2) / comb(58, 2), comb(38, 2) / comb(58, 2)))
print("   forum formula n=5: x=48 -> %.4f, x=47 -> %.4f" % (48 * 47 * 46 * 45 / (58 * 57 * 56 * 55), 47 * 46 * 45 * 44 / (58 * 57 * 56 * 55)))

print("== V(q) minimum")
print("   V(3/7) =", max(20 - 30 * F(3, 7), 40 * F(3, 7) - 10))

print("== deal counts")
from math import factorial as f
for n in (3, 4, 5, 6):
    row = []
    for r in (1, 2, 3):
        row.append(f(60) // (f(r) ** n * f(60 - n * r - 1)))
    R = 60 // n
    row.append(f(60) // (f(R) ** n))
    print("   n =", n, ["%.2e" % x for x in row])

print("== Prop 6 with uncertain g: 'highest hit probability among bids above the threshold' is not the best bid")
h = {0: 0.60, 1: 0.50, 2: 0.40, 3: 0.10}
gdist = {10: 0.5, 40: 0.5}
for b in h:
    pw = sum(pg * (h[b] if 20 + 10 * b > g else 0) for g, pg in gdist.items())
    print("   bid", b, "P(win) = %.3f" % pw)
print("   rule at mean g=25 -> b>0.5 -> bid 1 (0.25); rule at g=40 -> b>2 -> bid 3 (0.10); true optimum bid 0 (0.30)")
