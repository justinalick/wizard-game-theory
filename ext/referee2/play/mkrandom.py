#!/usr/bin/env python3
"""mkrandom.py -- write a uniformly random COMPLETE pure profile in theory2's file format.
Usage: mkrandom.py NS NR NW NJ TURNUP SEED OUT
Every information set of the extensive form gets an entry (enumerated combinatorially here, not by
walking deals, so this is also a third listing of the information sets). Used to test the two verifiers
against each other on profiles that are far from equilibrium."""
import sys, os, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyref import Game, legal_cards
ns, nr, nw, nj = (int(x) for x in sys.argv[1:5])
turnup, seed, out = sys.argv[5], int(sys.argv[6]), sys.argv[7]
g = Game(ns, nr, nw, nj, turnup)
rng = random.Random(seed)
rem = [c for c in g.cards if c != turnup]
L = ['deck %d %d %d %d' % (ns, nr, nw, nj), 'turnup %s' % turnup, 'values 0 0 0 / %d' % len(g.deals)]
if g.kind == 'W':
    for h in g.hands:
        L.append('T %s.%s %s' % (h[0], h[1], rng.choice(g.trumps)))
for s in range(3):
    for h in g.hands:
        for t in g.trumps:
            for hist in itertools.product('012', repeat=s):
                L.append('B %d %s.%s %s %s %d' % (s, h[0], h[1], t, ''.join(hist) or '-', rng.randrange(3)))
for s in range(3):
    for h in g.hands:
        others = [c for c in rem if c not in h]
        for t in g.trumps:
            for bids in itertools.product('012', repeat=3):
                for prev in itertools.permutations(others, s):
                    if len(legal_cards(h, prev)) == 2:
                        L.append('P %d %s.%s %s %s %s %s' % (s, h[0], h[1], t, ''.join(bids), ','.join(prev) or '-', rng.choice(h)))
open(out, 'w').write('\n'.join(L) + '\n')
