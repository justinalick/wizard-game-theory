#!/usr/bin/env python3
"""validate_py_rules.py NS NR NW NJ < tricks   -- check the Python rules of refmatch.py against the tricks
emitted by validate_rules_<deck> emit N (referee C engine, itself checked against shared/wizard.h).
Line format: n k trump, then per player: hand-mask legal-mask card, then winner position."""
import sys
import refmatch as R
R.setup(*map(int, sys.argv[1:5]))
n_tr = bad_l = bad_w = n_l = 0
for line in sys.stdin:
    v = list(map(int, line.split()))
    n, k, trump = v[0], v[1], v[2]
    trick = []
    for p in range(n):
        hm, lm, c = v[3 + 3 * p: 6 + 3 * p]
        hand = tuple(x for x in range(R.NC) if hm >> x & 1)
        L = R.legal(hand, R.led_of(trick))
        n_l += 1
        if sum(1 << x for x in L) != lm: bad_l += 1
        trick.append(c)
    n_tr += 1
    if R.winner(trick, trump) != v[3 + 3 * n]: bad_w += 1
bad_s = sum(1 for b in range(8) for t in range(8) if R.score(b, t) != (20 + 10 * t if b == t else -10 * abs(b - t)))
print("deck %dx%d+%dW+%dJ python rules: tricks %d, legal sets %d, legal mismatches %d, winner mismatches %d" % (R.NS, R.NR, R.NW, R.NJ, n_tr, n_l, bad_l, bad_w))
sys.exit(1 if bad_l or bad_w or bad_s else 0)
