#!/usr/bin/env python3
"""scan_ranges.py -- ranges of the exact seat values (Wizard turned up) over the equilibria in scan_conventions.log."""
from fractions import Fraction as F
import os
here = os.path.dirname(os.path.abspath(__file__))
rows = [l.strip() for l in open(os.path.join(here, "scan_conventions.log")) if l.startswith("n=")]
print("Ranges of the exact seat values (Wizard turned up) over the equilibria found by scan_conventions.sh")
for n in (4, 5, 6):
    r = [x for x in rows if x.startswith("n=%d " % n) and "fixed point reached: 1" in x and "optimal: YES" in x]
    vs = [[F(y) for y in x.split("|")[-1].split()] for x in r]
    print("n=%d (%d equilibria, %d distinct value vectors):" % (n, len(vs), len(set(tuple(v) for v in vs))))
    for i in range(n):
        col = [v[i] for v in vs]
        print("   seat %d: min %.6f  max %.6f  width %.6f  (over all deals: %.6f)" % (i + 1, float(min(col)), float(max(col)), float(max(col) - min(col)), float((max(col) - min(col)) * F(4, 60))))
