#!/usr/bin/env python3
"""relabel_csv.py in.csv out.csv NS NR Q
Rewrites a strategy dump of the suited-upcard root with upcard rank 0 (suit 0) as the strategy of the root with upcard
rank Q, by the order-preserving relabelling of the remaining trump ranks {1..NR-1} -> {0..NR-1} minus {Q}.
Used to test, with the independent brute-force evaluator, that suited-upcard roots are isomorphic."""
import sys
fin, fout, NS, NR, Q = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
NSU = NS * NR
def f(t):
    t = int(t)
    if t < 0 or t >= NR: return t          # no card, or not a suit-0 card
    r = t - 1                               # ranks 1..NR-1 -> 0..NR-2
    return r if r < Q else r + 1
with open(fin) as a, open(fout, 'w') as b:
    b.write(a.readline())
    for line in a:
        c = line.rstrip('\n').split(',')
        assert int(c[2]) == 0 and int(c[3]) == 0, "not the rank-0 suited root"
        c[2] = str(Q)
        for i in (4, 5, 9, 10): c[i] = str(f(c[i]))
        b.write(','.join(c) + '\n')
