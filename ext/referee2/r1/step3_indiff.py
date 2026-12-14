#!/usr/bin/env python3
"""step3_indiff.py -- the claim of REPORT.md Section 2.2: "a low suited dealer who
prefers another suit is exactly indifferent among the three other suits", and its
stated reason ("he almost never wins, he bids 0, and his chance does not depend on
which other suit is trump"). Uses out/*.json (dealer values U(d,t) from my tables).
For every suited dealer card d and every suit t other than its own:
  U(d,t)       expected score of naming t and then bidding optimally (exact)
  always0      True iff bid 0 is STRICTLY optimal after every history the others can produce
  winprob      his unconditional chance of winning the trick when t is trump
"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__)); T2 = os.path.join(HERE, "..", "..", "theory2")
sys.path.insert(0, HERE)
import judge
bad = 0
for n, convs in ((3, ["A", "B", "C"]), (4, ["A", "B_even", "B_to0"]), (5, ["A", "B_even", "B_to0"]), (6, ["A", "B_even", "B_to0"])):
    for conv in convs:
        r = json.load(open(os.path.join(HERE, "out", "n%d_%s.json" % (n, conv))))
        _, D, X, M = judge.load_profile(os.path.join(T2, "prof_n%d_%s.txt" % (n, conv)))
        U = [[Fr(x) for x in row] for row in r["U"]]
        P = [[Fr(x) for x in row] for row in r["winprob"]]
        A0 = r["always_bid0"]
        low = [d for d in range(52) if X[d][d // 13] < D]
        n_ind = n_strict = n_always0 = n_formula = n_samep = 0
        maxp = Fr(0); maxp_card = None
        for d in low:
            s = d // 13
            oth = [t for t in range(4) if t != s]
            if len({U[d][t] for t in oth}) == 1: n_ind += 1
            if U[d][s] < U[d][oth[0]]: n_strict += 1
            if all(A0[d][t] for t in oth): n_always0 += 1
            if all(U[d][t] == 20 - 30 * P[d][t] for t in oth): n_formula += 1
            if len({P[d][t] for t in oth}) == 1: n_samep += 1
            for t in oth:
                if P[d][t] > maxp: maxp, maxp_card = P[d][t], d
        # the same questions for ALL suited cards (also those that name their own suit)
        all_ind = sum(1 for d in range(52) if len({U[d][t] for t in range(4) if t != d // 13}) == 1)
        all_a0 = sum(1 for d in range(52) if all(A0[d][t] for t in range(4) if t != d // 13))
        ok = (n_ind == len(low) == n_strict == n_always0 == n_formula == n_samep)
        if n >= 4 and not ok: bad += 1
        print("n=%d %-7s low cards (own suit not named with probability 1): %2d | indifferent among the 3 other suits: %2d | own suit strictly worse: %2d | bid 0 strictly optimal after every history, each other suit: %2d | U = 20 - 30*P(win): %2d | P(win) equal for the 3 suits: %2d | largest P(win) of a low card: %s = %.4f (%s) || all 52 suited cards: indifferent among the 3 other suits %d, always bid 0 there %d"
              % (n, conv, len(low), n_ind, n_strict, n_always0, n_formula, n_samep,
                 maxp, float(maxp), judge.cardname(maxp_card) if maxp_card is not None else "-", all_ind, all_a0))
        if n >= 4:
            # margin by which the own suit is worse, for the low cards
            gaps = sorted((U[d][[t for t in range(4) if t != d // 13][0]] - U[d][d // 13], d) for d in low)
            print("        own suit worse than another suit by between %s = %.6f (%s) and %s = %.6f (%s) points"
                  % (gaps[0][0], float(gaps[0][0]), judge.cardname(gaps[0][1]), gaps[-1][0], float(gaps[-1][0]), judge.cardname(gaps[-1][1])))
print("profiles with n >= 4 where the claim or its reason fails: %d" % bad)
sys.exit(1 if bad else 0)
