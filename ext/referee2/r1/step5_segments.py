#!/usr/bin/env python3
"""step5_segments.py -- REPORT.md Section 5, "Verified instances" and task4_segments.log.
The twelve points (n = 3..6, three values of e each) are rebuilt here from the dealer
rule alone: my forward induction (rv build) gives the bids, my engines give the count
tables, my judge decides. Compared with task4_segments.log: verdict, smallest margin,
every exact seat value. Then: bid tables identical along each segment, interior value
= affine interpolation of the end values, dealer's value constant, and the n = 3
statements (slopes per twelfth; e = 1/3 is not an equilibrium)."""
import os, re, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import *

bad = 0
def check(c, msg):
    global bad
    if not c:
        bad += 1
        print("  DISCREPANCY: " + msg)
    return c

log = open(os.path.join(T2, "task4_segments.log")).read()
blocks = re.findall(r"### n=(\d)  Jester holder names suits with weights \(([\d,]+)\)/(\d+), Wizard holder \(([\d,]+)\)/(\d+)\n(.*?)(?=###|\n\nn=3:|\Z)", log, re.S)
assert len(blocks) == 12, len(blocks)
base = {3: "prof_n3_B.txt", 4: "prof_n4_B_even.txt", 5: "prof_n5_B_even.txt", 6: "prof_n6_B_even.txt"}
pts = {}
for (n, jw, jd, ww, wd, body) in blocks:
    n = int(n); D = int(jd); J = [int(x) for x in jw.split(",")]; W = [int(x) for x in ww.split(",")]
    assert int(wd) == D
    bn, bD, bX, bM = judge.load_profile(os.path.join(T2, base[n]))
    X = scale(bX, bD, D)
    check(X[52] == W, "n=%d: Wizard rule of the log %s differs from the base profile %s" % (n, W, X[52]))
    for c in range(55, 59):
        X[c] = list(J)
    e = Fr(J[1], D)
    name = "seg_n%d_e%d_%d" % (n, e.numerator, e.denominator)
    prof, ties = build(name, n, D, X)
    eng = engines_for(n)
    if n == 6 and e == 0:
        eng = ["m3"]          # same profile as prof_n6_B_even in other units; m1 was run on that file in step 2
    res, vals, P = verify(name, prof, eng)
    their_vals = [Fr(x) for x in re.search(r"exact: (.*)", body).group(1).split()]
    their_margin = Fr(re.search(r"smallest \|posterior - 3/7\|: (\S+) =", body).group(1))
    their_eq = "VERDICT: EQUILIBRIUM (exact)" in body
    ok = check(res["equilibrium"] == their_eq, "n=%d e=%s verdict: theirs %s mine %s" % (n, e, their_eq, res["equilibrium"]))
    ok &= check(vals == their_vals, "n=%d e=%s values: theirs %s mine %s" % (n, e, their_vals, vals))
    ok &= check(Fr(res["min_margin"]) == their_margin, "n=%d e=%s margin: theirs %s mine %s" % (n, e, their_margin, res["min_margin"]))
    ok &= check(ties == 0 and res["reachability_mismatches"] == 0, "n=%d e=%s ties or reachability mismatches" % (n, e))
    pts.setdefault(n, []).append((e, vals, P[3], res))
    print("n=%d e=%-6s engines %-10s %s | %d exact seat values and margin vs task4_segments.log: %s"
          % (n, e, "+".join(eng), short(res), len(vals), "IDENTICAL" if ok else "DIFFERENT"))

print()
# REPORT.md Section 5 table (transcribed): seat 1 at the two ends, dealer throughout
TAB = {3: ("1823645/97527", "1822030/97527", "2394110/97527"), 4: ("8259575/455126", "8258665/455126", "354905/15428"),
       5: ("44809960/2503193", "672138074/37547895", "63165759/2860792"), 6: ("2461949621/135172422", "7385749729/405517266", "7720524397/360459792")}
ELIST = {3: [Fr(0), Fr(1, 12), Fr(1, 4)], 4: [Fr(0), Fr(1, 48), Fr(1, 24)], 5: [Fr(0), Fr(1, 240), Fr(1, 120)], 6: [Fr(0), Fr(1, 240), Fr(1, 120)]}
for n in (3, 4, 5, 6):
    p = sorted(pts[n], key=lambda q: q[0])
    es = [q[0] for q in p]
    check(es == ELIST[n], "n=%d: e values %s, report says %s" % (n, es, ELIST[n]))
    (e0, v0, M0, _), (e1, v1, M1, _), (e2, v2, M2, _) = p
    same = (M0 == M1 == M2)
    check(same, "n=%d: bid tables differ along the segment" % n)
    lam = (e1 - e0) / (e2 - e0)
    aff = all(v1[i] == v0[i] + lam * (v2[i] - v0[i]) for i in range(n))
    check(aff, "n=%d: interior value is not the affine interpolation" % n)
    changes = [i + 1 for i in range(n) if v0[i] != v2[i]]
    check(changes == list(range(1, n)), "n=%d: seats whose value changes: %s" % (n, changes))
    check((v0[0], v2[0], v0[n - 1]) == tuple(Fr(x) for x in TAB[n]), "n=%d: report table (seat 1 at the ends, dealer): %s, mine %s" % (n, TAB[n], (v0[0], v2[0], v0[n - 1])))
    check(v0[n - 1] == v1[n - 1] == v2[n - 1], "n=%d: dealer's value not constant" % n)
    print("n=%d: e = %s: all three equilibria: %s; bid tables identical: %s; interior = affine interpolation (exact): %s; seats whose value changes: %s; seat 1 at the ends %s and %s; dealer %s throughout"
          % (n, ", ".join(str(e) for e in es), all(q[3]["equilibrium"] for q in p), same, aff, changes, v0[0], v2[0], v0[n - 1]))
    if n == 3:
        s1 = (v0[0] - v2[0]) / 3; s2 = (v0[1] - v2[1]) / 3
        check((s1, s2) == (Fr(1615, 292581), Fr(1700, 292581)), "n=3 slopes per twelfth: mine %s %s, report 1615/292581 and 1700/292581" % (s1, s2))
        print("     n=3: seat 1 falls by %s and seat 2 by %s per twelfth" % (s1, s2))

# n = 3, e = 1/3: "is not an equilibrium"
bn, bD, bX, bM = judge.load_profile(os.path.join(T2, base[3]))
X = [list(r) for r in bX]
for c in range(55, 59):
    X[c] = [8, 4, 0, 0]
prof, ties = build("seg_n3_e1_3", 3, 12, X)
res, vals, P = verify("seg_n3_e1_3", prof, engines_for(3))
print("n=3 e=1/3 (Jester holder spades 2/3, hearts 1/3; forward-induction bids): %s; bid tables equal to those at e = 0: %s"
      % (short(res), P[3] == sorted(pts[3], key=lambda q: q[0])[0][2]))
check(not res["equilibrium"], "n=3 e=1/3: report says not an equilibrium, mine says equilibrium")
for d, t, g in res["dealer_gain_pairs"][:3]:
    print("     card %d (%s) names suit %d but another suit is better by %s points" % (d, judge.cardname(d), t, g))
print("\nTOTAL DISCREPANCIES: %d" % bad)
sys.exit(1 if bad else 0)
