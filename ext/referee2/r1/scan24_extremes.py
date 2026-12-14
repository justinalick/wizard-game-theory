#!/usr/bin/env python3
"""scan24_extremes.py -- after scan24.py: (a) exact widths of the seat-value ranges over
the scan equilibria, rounded exactly to 4 decimals, against the table of REPORT.md
Section 2.4; (b) for n = 6, the fixed points that attain a minimum or maximum of some
seat (other than A, B, B', done in step 2) are re-verified with the enumeration
engine m1 in addition to m3."""
import os, sys, glob, re
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import *
def dec(v, k):
    q = (abs(v).numerator * 10 ** k * 2 + v.denominator) // (2 * v.denominator)
    return "%d.%0*d" % (q // 10 ** k, k, q % 10 ** k)
CLAIM = {4: ["0.4218", "0.2182", "0.2766", "0.2824"], 5: ["0.2580", "0.1425", "0.2381", "0.3162", "0.2098"],
         6: ["0.3634", "0.0922", "0.1161", "0.2078", "0.2697", "0.1109"]}
bad = 0
allw = []
for n in (4, 5, 6):
    profs = sorted(glob.glob(os.path.join(WORK, "scan_n%d_J*.prof" % n)))
    vals = {}
    for p in profs:
        res, v, P = verify("scanx", p, ["m3"])
        assert res["equilibrium"]
        vals[p] = v
    widths = [max(v[i] for v in vals.values()) - min(v[i] for v in vals.values()) for i in range(n)]
    allw += widths
    mine = [dec(w, 4) for w in widths]
    ok = mine == CLAIM[n]; bad += (not ok)
    print("n=%d: %d equilibria, %d distinct value vectors; widths (exact rounding): %s; report: %s -> %s"
          % (n, len(vals), len({tuple(v) for v in vals.values()}), " ".join(mine), " ".join(CLAIM[n]), "IDENTICAL" if ok else "DIFFERENT"))
    if n == 6:
        ext = set()
        for i in range(n):
            lo = min(v[i] for v in vals.values()); hi = max(v[i] for v in vals.values())
            ext.add(min(p for p, v in vals.items() if v[i] == lo)); ext.add(min(p for p, v in vals.items() if v[i] == hi))
        done = {"scan_n6_J3-3-3-3_even.prof", "scan_n6_J12-0-0-0_even.prof", "scan_n6_J12-0-0-0_to0.prof"}
        for p in sorted(ext):
            if os.path.basename(p) in done:
                print("  %s attains an extreme; it is A, B or B' (m1 in step 2)" % os.path.basename(p)); continue
            res, v, P = verify("scanx_m1", p, ["m1", "m3"])
            print("  %s attains an extreme of some seat: engines m1 and m3 agree on all tables; %s" % (os.path.basename(p), short(res)))
            bad += (not res["equilibrium"])
print("smallest and largest width over all deals (x 4/60): %s and %s (report: 0.006 to 0.028)" % (dec(min(allw) * Fr(4, 60), 3), dec(max(allw) * Fr(4, 60), 3)))
print("problems: %d" % bad)
