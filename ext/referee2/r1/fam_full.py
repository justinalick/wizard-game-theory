#!/usr/bin/env python3
"""fam_full.py -- checks Lemma A and Proposition B numerically instead of trusting
them: every profile of famcheck_list.txt (all 225 subset conventions, the three
extreme profiles, 150 random grid profiles, 150 random grid equilibria; D = 12)
is rebuilt as a full 59-card profile (forward induction by `rv build`, engine m3),
its count tables are recomputed by PLAIN enumeration (`rv m2`), and the general
judge decides conditions (i) and (ii). Verdict and exact seat values are compared
with what fam.py derived from the cells."""
import os, subprocess, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import judge
tmp = os.path.join(HERE, "tab"); os.makedirs(tmp, exist_ok=True)
D = 12
tot = bad = neq = 0
kinds = {}
for line in open(os.path.join(HERE, "famcheck_list.txt")):
    kind, a, b, eq, v1, v2, v3, ties = line.strip().split("|")
    a = [int(x) for x in a.split()]; b = [int(x) for x in b.split()]
    rule = os.path.join(tmp, "fam_rule.txt"); prof = os.path.join(tmp, "fam_prof.txt"); tabf = os.path.join(tmp, "fam_tab.txt")
    with open(rule, "w") as f:
        f.write("3 %d\n" % D)
        for c in range(59):
            if c < 52: x = [D if t == c // 13 else 0 for t in range(4)]
            elif c < 55: x = b
            else: x = a
            f.write("%d %d %d %d\n" % tuple(x))
    with open(prof, "w") as f:
        r = subprocess.run([os.path.join(HERE, "rv"), "build", rule], stdout=f, stderr=subprocess.PIPE, text=True)
    assert r.returncode == 0
    built_ties = "exact ties: 0" not in r.stderr
    with open(tabf, "w") as f:
        subprocess.run([os.path.join(HERE, "rv"), "m2", prof], stdout=f, check=True)
    p = judge.load_profile(prof)
    res, vals = judge.judge(p, judge.load_tables(tabf, 3))
    ok = (res["equilibrium"] == bool(int(eq))) and vals == [Fr(v1), Fr(v2), Fr(v3)] and not built_ties and res["reachability_mismatches"] == 0
    # a failing profile must fail only through the dealer's choice of suit, never through a bid
    if not res["equilibrium"]:
        neq += 1
        ok = ok and not res["bid_violations_others"] and not res["bid_violations_dealer"] and Fr(res["dealer_largest_gain"]) > 0
    tot += 1; bad += (not ok)
    k = kinds.setdefault(kind, [0, 0, 0]); k[0] += 1; k[1] += res["equilibrium"]; k[2] += (not ok)
    if not ok:
        print("DIFFERENT: %s J=%s W=%s: cells say equilibrium=%s values %s %s %s; full verifier says %s %s" % (kind, a, b, eq, v1, v2, v3, res["equilibrium"], res["values"]))
for kind, k in kinds.items():
    print("%-20s profiles %3d, equilibria by the full verifier %3d, disagreements with the cell method %d" % (kind, k[0], k[1], k[2]))
print("full-profile checks: %d, of which not equilibria: %d; disagreements (verdict or any exact seat value): %d" % (tot, neq, bad))
sys.exit(1 if bad else 0)
