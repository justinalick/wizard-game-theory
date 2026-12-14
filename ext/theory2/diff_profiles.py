#!/usr/bin/env python3
"""diff_profiles.py A B -- where do two verified equilibria of the same subgame differ ON THE PATH OF PLAY?
Plays every deal under both profiles (rules and reader from verify_ne.py) and reports the deals in which the
trump named, a bid, a card of trick 1 or a payoff differs.  Descriptive only; proves nothing."""
import sys
from fractions import Fraction as F
from verify_ne import Game, legal, trick_winner, score

def line(g, deal):
    names = [g.hname(h) for h in deal]
    trump = g.T[names[2]] if g.wiz_up else g.fixed_trump
    bids = []
    for i in range(3):
        bids.append(g.B[(i, names[i], trump, "".join(map(str, bids)) or "-")])
    bs = "".join(map(str, bids)); trick = []
    for i in range(3):
        L = legal(deal[i], trick)
        trick.append(g.P[(i, names[i], trump, bs, ",".join(trick) or "-")] if len(L) == 2 else L[0])
    r = g.play(deal)
    return trump, tuple(bids), tuple(trick), tuple(r[1])

def main():
    a, b = Game(sys.argv[1]), Game(sys.argv[2]); n = len(a.deals)
    assert a.deals == b.deals
    dt = db = dp = dv = 0; ex = []; dseat = [0, 0, 0]
    for d in a.deals:
        x, y = line(a, d), line(b, d)
        if x[0] != y[0]: dt += 1
        if x[1] != y[1]: db += 1
        if x[1] == y[1] and x[0] == y[0] and x[2] != y[2]: dp += 1
        if x[3] != y[3]:
            dv += 1
            for i in range(3): dseat[i] += x[3][i] != y[3][i]
            if x[0] == y[0] and x[1] == y[1] and len(ex) < 3: ex.append((d, x, y))
    print("%s vs %s: %d deals" % (sys.argv[1], sys.argv[2], n))
    print("   deals with a different trump named: %d; with different bids: %d; same trump and bids but a different card in trick 1: %d" % (dt, db, dp))
    print("   deals with different payoffs: %d (seat 1: %d, seat 2: %d, seat 3: %d)" % (dv, dseat[0], dseat[1], dseat[2]))
    for d, x, y in ex:
        print("   example, same bids, different play: hands %s | %s | %s, trump %s, bids %s" % (a.hname(d[0]), a.hname(d[1]), a.hname(d[2]), x[0], x[1]))
        print("        A: trick 1 = %s, payoffs %s      B: trick 1 = %s, payoffs %s" % (" ".join(x[2]), x[3], " ".join(y[2]), y[3]))

if __name__ == "__main__":
    main()
