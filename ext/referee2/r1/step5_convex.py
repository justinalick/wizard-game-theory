#!/usr/bin/env python3
"""step5_convex.py -- numerical test of Lemma 2 inside family F (n = 3): the set of
(w, j) on which forward induction gives one bidding rule without a tie must be convex.
For every pair of grid cells with the same rule (and no tie), every grid cell that lies
on the segment between them must have the same rule (cells with a tie are exempt)."""
import os, sys
from math import gcd
HERE = os.path.dirname(os.path.abspath(__file__))
for D in (12, 24):
    cells = {}
    for line in open(os.path.join(HERE, "cells_%d.txt" % D)):
        p = line.split()
        cells[(int(p[1]), int(p[2]))] = ((p[3], p[4], p[5]), int(p[10]) + int(p[11]))
    byrule = {}
    for k, (r, t) in cells.items():
        if t == 0: byrule.setdefault(r, []).append(k)
    pairs = pts = viol = 0
    for r, cs in byrule.items():
        for a in range(len(cs)):
            for b in range(a + 1, len(cs)):
                (w0, j0), (w1, j1) = cs[a], cs[b]
                g = gcd(abs(w1 - w0), abs(j1 - j0))
                pairs += 1
                for s in range(1, g):
                    q = (w0 + (w1 - w0) // g * s, j0 + (j1 - j0) // g * s)
                    pts += 1
                    if cells[q][1] == 0 and cells[q][0] != r: viol += 1
    print("D=%d: %d rules, %d pairs of same-rule cells, %d interior grid points checked, violations of convexity: %d" % (D, len(byrule), pairs, pts, viol))
