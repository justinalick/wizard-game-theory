#!/usr/bin/env python3
"""step6_negative.py -- negative controls: profiles that are NOT equilibria must be
rejected by my verifier, for the right reason; one control that must still pass.

  N0  n=4 A, a dealer bid flipped at an information set of probability zero        -> must PASS
  N1a n=4 A, the bid at the information set closest to 3/7 flipped (margin 1/7315) -> reject (bid)
  N1b n=5 B, a non-dealer bid flipped deep in the tree (seat 4)                    -> reject (bid)
  N1c n=4 B, a dealer bid flipped on the path                                      -> reject (bid)
  N2a n=3 "B0": Jester holder always spades, Wizard holder all four suits 1/4,
      bids by forward induction (so every bid is optimal)                          -> reject (suit)
  N2b n=5 A, the 2 of spades names spades with probability 1/2, bids by forward
      induction                                                                    -> reject (suit)
  N3a n=3 dealer rule of B with the bids of A                                      -> reject (bids)
  N3b n=3 family F, J = W = (1/2,1/2,0,0): the Wizard holder names two suits worth
      45130/1653 while the other two are worth 45140/1653 (gap 10/1653)            -> reject (suit)
"""
import os, sys, re
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import *

bad = 0
def report(tag, what, res, expect_eq, expect_reason=None):
    global bad
    reason = []
    if res["bid_violations_others"] or res["bid_violations_dealer"]: reason.append("bid")
    if Fr(res["dealer_largest_gain"]) > 0: reason.append("suit")
    ok = (res["equilibrium"] == expect_eq) and (expect_reason is None or expect_reason in reason)
    bad += (not ok)
    print("%-4s %s\n     -> %s; rejected for: %s   [%s]" % (tag, what, short(res), ",".join(reason) or "-", "AS EXPECTED" if ok else "UNEXPECTED"))
    for v in (res["bid_violations_others"] + res["bid_violations_dealer"])[:2]:
        print("        not optimal: %s: bid %d, posterior %s, loss %s points" % v)
    for d, t, g in res["dealer_gain_pairs"][:2]:
        print("        card %d (%s) names suit %d, another suit is better by %s points" % (d, judge.cardname(d), t, g))

def load(name): return judge.load_profile(os.path.join(T2, name))

# ---- N0: flip at a probability-zero dealer information set
n, D, X, M = load("prof_n4_A.txt")
M0 = dict(M)
# dealer holding the 2 of spades, spades named (he never names spades under A), history 0
assert X[0][0] == 0
M0[(0, 3, 0)] ^= 1 << 0
p = os.path.join(WORK, "N0.prof"); write_profile(p, n, D, X, M0)
res, v, _ = verify("N0", p, engines_for(4))
report("N0", "n=4 A, dealer's bid flipped for the 2 of spades after naming spades (he never names spades): must still be an equilibrium", res, True)

# ---- N1a: flip at the minimum-margin information set
r0 = __import__("json").load(open(os.path.join(HERE, "out", "n4_A.json")))
m = re.match(r"suit (\d) named, seat (\d), history bits (\d+), card (\d+)", r0["min_margin_at"])
t, i, h, c = int(m.group(1)), int(m.group(2)) - 1, int(m.group(3)), int(m.group(4))
M1 = dict(M); M1[(t, i, h)] ^= 1 << c
p = os.path.join(WORK, "N1a.prof"); write_profile(p, n, D, X, M1)
res, v, _ = verify("N1a", p, engines_for(4))
report("N1a", "n=4 A, bid flipped at the information set closest to 3/7 (%s)" % r0["min_margin_at"], res, False, "bid")

# ---- N1b: n=5 B, flip deep in the tree
n, D, X, M = load("prof_n5_B_even.txt")
M1 = dict(M); M1[(2, 3, 0)] ^= 1 << (26 + 9)      # diamonds named, seat 4 after three passes, Jack of diamonds
p = os.path.join(WORK, "N1b.prof"); write_profile(p, n, D, X, M1)
res, v, _ = verify("N1b", p, engines_for(5))
report("N1b", "n=5 B, bid of seat 4 flipped for the Jack of diamonds after three passes, diamonds named", res, False, "bid")

# ---- N1c: dealer bid flipped on the path
n, D, X, M = load("prof_n4_B_even.txt")
assert X[12][0] == D
M1 = dict(M); M1[(0, 3, 0)] ^= 1 << 12            # dealer, Ace of spades, spades named, three passes
p = os.path.join(WORK, "N1c.prof"); write_profile(p, n, D, X, M1)
res, v, _ = verify("N1c", p, engines_for(4))
report("N1c", "n=4 B, dealer's bid flipped for the Ace of spades after naming spades and three passes", res, False, "bid")

# ---- N2a: B0
n, D, X, M = load("prof_n3_B.txt")
X2 = [list(r) for r in X]
for c in range(52, 55): X2[c] = [3, 3, 3, 3]
prof, ties = build("N2a", 3, 12, X2)
res, v, _ = verify("N2a", prof, engines_for(3))
report("N2a", "n=3 'B0': Jester holder always spades, Wizard holder each suit 1/4, forward-induction bids (theory2 reports a dealer gain of 30/551)", res, False, "suit")
if Fr(res["dealer_largest_gain"]) != Fr(30, 551) or res["bid_violations_others"] or res["bid_violations_dealer"]:
    bad += 1; print("     UNEXPECTED: gain %s, expected 30/551 and no bid violation" % res["dealer_largest_gain"])

# ---- N2b: a low card names its own suit
n, D, X, M = load("prof_n5_A.txt")
X2 = [list(r) for r in X]
X2[0] = [6, 2, 2, 2]
prof, ties = build("N2b", 5, 12, X2)
res, v, _ = verify("N2b", prof, engines_for(5))
report("N2b", "n=5 A, the 2 of spades names spades with probability 1/2 (others 1/6 each), forward-induction bids", res, False, "suit")

# ---- N3a: bids of another equilibrium
n, D, XB, MB = load("prof_n3_B.txt"); _, _, XA, MA = load("prof_n3_A.txt")
p = os.path.join(WORK, "N3a.prof"); write_profile(p, 3, 12, XB, MA)
res, v, _ = verify("N3a", p, engines_for(3))
report("N3a", "n=3 dealer rule of B with the bids of A", res, False, "bid")

# ---- N3b: smallest possible Wizard-holder gap in family F
X2 = [[12 if t == c // 13 else 0 for t in range(4)] if c < 52 else [6, 6, 0, 0] for c in range(59)]
prof, ties = build("N3b", 3, 12, X2)
res, v, _ = verify("N3b", prof, engines_for(3))
report("N3b", "n=3 family F, Jester rule = Wizard rule = (1/2,1/2,0,0), forward-induction bids: Wizard holder names suits worth 45130/1653, the others are worth 45140/1653", res, False, "suit")
if Fr(res["dealer_largest_gain"]) != Fr(10, 1653) or res["bid_violations_others"] or res["bid_violations_dealer"]:
    bad += 1; print("     UNEXPECTED: gain %s, expected 10/1653 and no bid violation" % res["dealer_largest_gain"])

print("\ncontrols with an unexpected outcome: %d" % bad)
sys.exit(1 if bad else 0)
