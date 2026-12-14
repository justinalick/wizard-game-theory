#!/usr/bin/env python3
"""misc_checks.py -- REPORT 4.2: after a suited turn-up of the 7-card deck, does everybody make his bid?"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyref import Profile, play
T2 = '../../theory2/'
for u in ('a1', 'a2', 'b1', 'b2'):
    for k in (0, 1):
        prof = Profile(T2 + 'ne7/p_u%s_m0_%d.txt' % (u, k)); g = prof.game
        made = [0, 0, 0]; allmade = 0
        for d in g.deals:
            sc = play(g, prof, d)[3]
            for s in range(3): made[s] += sc[s] > 0
            allmade += all(x > 0 for x in sc)
        print('7 cards, turn-up %s, file _%d: deals in which seat 1/2/3 makes his bid: %s of %d; all three make it: %d' % (u, k, made, len(g.deals), allmade))
