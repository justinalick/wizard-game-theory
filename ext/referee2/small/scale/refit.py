#!/usr/bin/env python3
"""refit.py -- Part B item 9: re-fit of the cost law from the timing table of ext/scale/REPORT.md Section 3.4
(timing-only runs, suited root, 6 iterations, FAST terminal evaluation, 20 to 44 cards).  Numbers typed from the table."""
import math
cards = [20, 24, 28, 32, 36, 40, 44]
cpu   = [0.0683, 0.1450, 0.2733, 0.4583, 0.7350, 1.1350, 1.6683]      # CPU-s per iteration
trav  = [0.0567, 0.1183, 0.2183, 0.3650, 0.5767, 0.8867, 1.3067]      # of which traversal
mask  = {20: 0.0883, 24: 0.2133, 28: 0.4517, 32: 0.8867, 36: 1.7367, 40: 2.9717}   # mask-based evaluation
def fit(xs, ys):
    X = [math.log(x) for x in xs]; Y = [math.log(y) for y in ys]; n = len(X)
    mx = sum(X) / n; my = sum(Y) / n; sxx = sum((x - mx) ** 2 for x in X); sxy = sum((x - mx) * (y - my) for x, y in zip(X, Y))
    p = sxy / sxx; la = my - p * mx; res = [y - (la + p * x) for x, y in zip(X, Y)]
    s2 = sum(r * r for r in res) / (n - 2); se = math.sqrt(s2 / sxx)
    # standard error of the prediction of the mean at x0 (log scale)
    def pred(x0):
        l0 = math.log(x0); m = la + p * l0; sem = math.sqrt(s2 * (1.0 / n + (l0 - mx) ** 2 / sxx)); return math.exp(m), sem
    return p, se, math.exp(la), max(abs(math.exp(r) - 1) for r in res), pred
for name, xs, ys in (("fast, CPU per iteration", cards, cpu), ("fast, traversal only", cards, trav), ("mask-based, CPU per iteration", list(mask), list(mask.values()))):
    p, se, a, worst, pred = fit(xs, ys); y60, sem = pred(60)
    print("%-30s exponent p = %.3f (s.e. %.3f), a = %.3e, largest relative residual %.1f%%, %d points" % (name, p, se, a, 100 * worst, len(xs)))
    print("%-30s predicted at 60 cards: %.2f CPU-s per iteration of the suited root; 1-s.e. band of the fitted line x%.3f; with p +- 2 s.e. from 44 cards: %.2f to %.2f"
          % ("", y60, math.exp(sem), y60 * (60 / 44.0) ** (-2 * se), y60 * (60 / 44.0) ** (2 * se)))
# sensitivity: leave one point out, and local slope of the last three points
p_all = fit(cards, cpu)[0]
loo = []
for i in range(len(cards)):
    xs = cards[:i] + cards[i + 1:]; ys = cpu[:i] + cpu[i + 1:]; f = fit(xs, ys); loo.append((cards[i], f[0], f[4](60)[0]))
print("leave-one-out (dropped deck, exponent, prediction at 60):", ", ".join("%d: %.3f, %.2f" % t for t in loo))
f3 = fit(cards[-3:], cpu[-3:]); print("last three points only (36, 40, 44): exponent %.3f, prediction at 60: %.2f" % (f3[0], f3[4](60)[0]))
f4 = fit(cards[:4], cpu[:4]); print("first four points only (20..32): exponent %.3f, prediction at 60: %.2f" % (f4[0], f4[4](60)[0]))
print("local log-log slopes between neighbours:", ", ".join("%d-%d: %.2f" % (cards[i], cards[i + 1], math.log(cpu[i + 1] / cpu[i]) / math.log(cards[i + 1] / cards[i])) for i in range(len(cards) - 1)))
