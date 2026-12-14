#!/usr/bin/env python3
"""step4_ties24.py -- the 40 grid profiles in twenty-fourths that have an exact tie
(a suit with w = 1, j = 7/8; REPORT.md Section 3.3 says "there either bid is optimal").
Each is rebuilt as a full profile twice, with the tied bid resolved to 0 and to 1
(rv build / build1), tabulated by plain enumeration (rv m2) and judged."""
import os, subprocess, sys, itertools
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import judge
D = 24; tmp = os.path.join(HERE, "tab")
res_count = {0: [0, 0], 1: [0, 0]}
shown = False
for s in range(4):
    for rest in itertools.product(range(4), repeat=3):
        if sum(rest) != 3: continue
        a = list(rest); a.insert(s, 21)
        b = [24 if t == s else 0 for t in range(4)]
        rule = os.path.join(tmp, "t24_rule.txt")
        with open(rule, "w") as f:
            f.write("3 %d\n" % D)
            for c in range(59):
                x = [D if t == c // 13 else 0 for t in range(4)] if c < 52 else (b if c < 55 else a)
                f.write("%d %d %d %d\n" % tuple(x))
        for tb, mode in ((0, "build"), (1, "build1")):
            prof = os.path.join(tmp, "t24_prof.txt"); tabf = os.path.join(tmp, "t24_tab.txt")
            with open(prof, "w") as f:
                r = subprocess.run([os.path.join(HERE, "rv"), mode, rule], stdout=f, stderr=subprocess.PIPE, text=True)
            assert "exact ties: 1" in r.stderr, r.stderr
            with open(tabf, "w") as f:
                subprocess.run([os.path.join(HERE, "rv"), "m2", prof], stdout=f, check=True)
            res, vals = judge.judge(judge.load_profile(prof), judge.load_tables(tabf, 3))
            res_count[tb][0 if res["equilibrium"] else 1] += 1
            if not shown and s == 3 and a == [1, 1, 1, 21]:
                print("example J=%s/24 W=%s/24, tied bid -> %d: equilibrium %s; bids not optimal %d+%d; dealer's largest gain %s; Wizard-holder value by suit %s; seat values %s"
                      % (a, b, tb, res["equilibrium"], len(res["bid_violations_others"]), len(res["bid_violations_dealer"]),
                         res["dealer_largest_gain"], res["U"][52], res["values"]))
for tb in (0, 1):
    print("tied bid resolved to %d: %d of 40 profiles are equilibria, %d are not" % (tb, res_count[tb][0], res_count[tb][1]))
