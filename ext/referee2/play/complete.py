#!/usr/bin/env python3
"""complete.py -- complete a profile file of theory2: give every information set of the extensive form that
has no entry a uniformly random action. Usage: complete.py FILE SEED OUT
The information sets are listed combinatorially (as in mkrandom.py), not by walking deals."""
import sys, os, gzip, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyref import Game, legal_cards
src, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
lines = (gzip.open(src, 'rt') if src.endswith('.gz') else open(src)).read().split('\n')
lines = [l for l in lines if l]
ns, nr, nw, nj = (int(x) for x in lines[0].split()[1:5])
g = Game(ns, nr, nw, nj, lines[1].split()[1])
have = set(l.rsplit(' ', 1)[0] for l in lines[3:])
rng = random.Random(seed)
rem = [c for c in g.cards if c != g.turnup]
add = []
def need(key, choices):
    if key not in have:
        add.append(key + ' ' + str(rng.choice(choices)))
if g.kind == 'W':
    for h in g.hands:
        need('T %s.%s' % h, g.trumps)
for s in range(3):
    for h in g.hands:
        for t in g.trumps:
            for hist in itertools.product('012', repeat=s):
                need('B %d %s.%s %s %s' % (s, h[0], h[1], t, ''.join(hist) or '-'), [0, 1, 2])
for s in range(3):
    for h in g.hands:
        others = [c for c in rem if c not in h]
        for t in g.trumps:
            for bids in itertools.product('012', repeat=3):
                for prev in itertools.permutations(others, s):
                    if len(legal_cards(h, prev)) == 2:
                        need('P %d %s.%s %s %s %s' % (s, h[0], h[1], t, ''.join(bids), ','.join(prev) or '-'), list(h))
open(out, 'w').write('\n'.join(lines + add) + '\n')
print('%s: %d entries in the file, %d added' % (os.path.basename(src), len(lines) - 3, len(add)))
