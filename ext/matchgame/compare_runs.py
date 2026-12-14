#!/usr/bin/env python3
"""compare_runs.py A.txt B.txt -- largest difference in state values (win probability by seat) between two mg outputs,
overall and weighted by the reach of the state in run A. Reads the STATEX lines (full precision) and STATE lines (reach)."""
import sys
def load(p):
    v, reach = {}, {}
    for line in open(p):
        x = line.split()
        if line.startswith("STATEX"):
            n = (len(x) - 2) // 3
            v[(x[1],) + tuple(x[2:2 + n])] = [float(a) for a in x[2 + n:2 + 2 * n]]
        elif line.startswith("STATE ") and len(x) > 8 and x[1].isdigit():
            n = (len(x) - 6) // 5
            reach[(x[1],) + tuple(x[2:2 + n])] = float(x[2 + n])
    return v, reach
a, ra = load(sys.argv[1]); b, rb = load(sys.argv[2])
worst = (0, None); wsum = 0.0; wtot = 0.0
for k in a:
    d = max(abs(x - y) for x, y in zip(a[k], b[k]))
    if d > worst[0]: worst = (d, k)
    if k[0] == max(kk[0] for kk in a):
        wsum += ra.get(k, 0) * d; wtot += ra.get(k, 0)
root = [k for k in a if k[0] == '1'][0]
print("%s vs %s: root values %s | %s ; largest state-value difference %.4f at round %s scores %s ; reach-weighted mean of the largest per-state difference in the last round %.4f" % (
    sys.argv[1], sys.argv[2], " ".join("%.4f" % x for x in a[root]), " ".join("%.4f" % x for x in b[root]), worst[0], worst[1][0], ",".join(worst[1][1:]), wsum / max(wtot, 1e-300)))
