#!/usr/bin/env python3
"""show_bids.py dump.txt[.gz] ROUND -- opening bids (seat 1, no earlier bid) by hand: round-objective profile and match profile
in every score state. Hands are shown up to a relabelling of the suits (canonical representative)."""
import sys, gzip
f = gzip.open(sys.argv[1], 'rt') if sys.argv[1].endswith('.gz') else open(sys.argv[1])
rnd = "R" + sys.argv[2]
NR, NSU = int(sys.argv[3]) if len(sys.argv) > 3 else 2, int(sys.argv[4]) if len(sys.argv) > 4 else 4
def tn(t):
    t = int(t)
    return "W" if t == NSU else "J" if t == NSU + 1 else "abc"[t // NR] + ("L" if t % NR == 0 else "H")
tab = {}
for line in f:
    k, _, rest = line.rstrip("\n").partition(" :")
    x = k.split()
    if x[0] != rnd or x[2] != "K1" or x[3] != "P0": continue
    hand = " ".join(tn(t) for t in x[9][1:].split(","))
    up = x[4][1:]
    if up != "-1": hand += " (turned up " + tn(up) + ")"
    probs = [float(a.split("=")[1]) for a in rest.split()]
    tab.setdefault(hand, {})[x[1][1:]] = probs
states = sorted({s for h in tab.values() for s in h}, key=lambda s: (s != "99,99,99", s))
want = sys.argv[5:] if len(sys.argv) > 5 else states
print("hand | " + " | ".join("round objective" if s == "99,99,99" else "scores " + s for s in states if s in want or s == "99,99,99"))
for h in sorted(tab):
    print(h + " | " + " | ".join("/".join("%.2f" % p for p in tab[h][s]) for s in states if s in want or s == "99,99,99"))
