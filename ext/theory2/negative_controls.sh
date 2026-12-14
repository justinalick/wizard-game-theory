#!/bin/sh
# Negative controls: both verifiers must REJECT profiles that are not equilibria. A few CPU-seconds.
cd "$(dirname "$0")"
gcc -O3 -march=native -o r1eq r1eq.c && gcc -O3 -march=native -o r1verify r1verify.c || exit 1
{
echo "### control 1 (round 1, n=3): Jester holder names suit 0, Wizard holder mixes evenly (the paper's B0): the dealer should gain"
nice -n 10 ./r1eq 3 J=12,0,0,0 W=3,3,3,3 low=own out=/tmp/t2_neg.txt quiet > /dev/null; nice -n 10 ./r1verify /tmp/t2_neg.txt | sed -n '3,5p;9p'
echo "### control 2 (round 1, n=4): convention A with ONE bid flipped (seat 1, suit 0 named, holding the 9 of suit 0)"
python3 - <<'PY'
import os
L = open("prof_n4_A.txt").read().split("\n")
i = 60                      # line 0: n D; lines 1..59: dealer rule; line 60: bids of seat 1 after suit 0
t, s, h, m = L[i].split(); assert (t, s, h) == ("0", "0", "0"); L[i] = "%s %s %s %x" % (t, s, h, int(m, 16) ^ (1 << 7))
open("/tmp/t2_neg.txt", "w").write("\n".join(L))
PY
nice -n 10 ./r1verify /tmp/t2_neg.txt | sed -n '3,5p;9p'
echo "### control 3 (hand size two, 8-card deck, turn-up a1): one bid of an equilibrium file changed on the path of play"
python3 - <<'PY'
from fractions import Fraction as F
from verify_ne import Game
src = "ne8/p_ua1_m0_0.txt"; L = open(src).read().split("\n")
g = Game(src)
d = g.deals[0]; key = "B 0 %s %s - " % (g.hname(d[0]), g.fixed_trump)       # seat 1's opening bid with the hand of the first deal
i = next(k for k, l in enumerate(L) if l.startswith(key)); old = int(L[i].split()[-1]); L[i] = key + str((old + 1) % 3)
open("/tmp/t2_neg_ne.txt", "w").write("\n".join(L))
h = Game("/tmp/t2_neg_ne.txt"); v = h.values(); br = h.best_response(0); n = len(h.deals)
print("   changed line: '%s%d' -> '%s'" % (key, old, L[i]))
print("   seat 1: profile value %s, best-response value %s, gain %s  => %s" % (F(v[0], n), F(br, n), F(br - v[0], n), "REJECTED (not a Nash equilibrium)" if br > v[0] else "NOT DETECTED"))
PY
} > negative_controls.log 2>&1
rm -f /tmp/t2_neg.txt /tmp/t2_neg_ne.txt
