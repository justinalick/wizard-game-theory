#!/usr/bin/env python3
"""kingmaker.py -- referee2's recount of REPORT.md Section 4.5 from the on-path tables written by
nashcheck -k (onpath/*.k), and a per-deal comparison of the two profiles of a pair with pyref.py.
A KP line: seat hand trump bids previous deals chosen cardA sumA(3 seats) cardB sumB(3 seats); the sums are
over the deals that reach the information set under the profile, for each of the mover's two cards, everybody
else (and the forced trick 2) as in the profile."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyref import Profile, play
T2 = '../../theory2/'
def load(deck, name):
    d = {}
    for l in open('onpath/%s_%s.k' % (deck, name)):
        w = l.split()
        if w[0] != 'KP': continue
        key = tuple(w[1:6])
        d[key] = dict(n=int(w[6]), chosen=w[7], cards=(w[8], w[12]), sums={w[8]: tuple(int(x) for x in w[9:12]), w[12]: tuple(int(x) for x in w[13:16])})
    return d
def indiff(e, seat): return e['sums'][e['cards'][0]][seat] == e['sums'][e['cards'][1]][seat]
def opp_changes(e, seat): return any(e['sums'][e['cards'][0]][j] != e['sums'][e['cards'][1]][j] for j in range(3) if j != seat)
claimed = {('ne7', 'a1'): (179, 180, 110, 114, 109, 51, 40, 4), ('ne8', 'a1'): (644, 606, 419, 417, 404, 151, 122, 11),
           ('ne11', 'a1'): (5627, 5819, 3589, 3665, 4295, 1372, 1197, 174), ('ne11', 'b2'): (5686, 5442, 3601, 3393, 4324, 1406, 1258, 173)}
claimed_diff = {('ne7', 'a1'): (0, 3, 67, 3, (0, 3, 0)), ('ne8', 'a1'): (0, 36, 407, 57, (29, 38, 25)),
                ('ne11', 'a1'): (0, 1849, 9204, 2644, (1961, 1114, 1137)), ('ne11', 'b2'): (0, 650, 9948, 1616, (1245, 768, 843))}
examples = {('ne7', 'a1'): ('0', 'b1.J1', 'a', '011', '-'), ('ne8', 'a1'): ('0', 'W1.J1', 'a', '101', '-'), ('ne11', 'b2'): ('0', 'W1.J1', 'b', '101', '-')}
stated = {('ne7', 'a1'): {'b1': (80, 120, 120), 'J1': (80, 40, 40)}, ('ne8', 'a1'): {'W1': (390, 260, 390), 'J1': (390, 20, 70)},
          ('ne11', 'b2'): {'W1': (4170, 2510, 3810), 'J1': (4170, 2120, 3290)}}
bad = 0
for (deck, u), cl in claimed.items():
    A, B = load(deck, 'p_u%s_m0_0' % u), load(deck, 'p_u%s_m0_1' % u)
    both = [k for k in A if k in B]
    differ = [k for k in both if A[k]['chosen'] != B[k]['chosen']]
    ind = [k for k in differ if indiff(A[k], int(k[0])) and indiff(B[k], int(k[0]))]
    kmA = [k for k in ind if opp_changes(A[k], int(k[0]))]
    kmB = [k for k in ind if opp_changes(B[k], int(k[0]))]
    kmAB = [k for k in ind if opp_changes(A[k], int(k[0])) and opp_changes(B[k], int(k[0]))]
    mine = (len(A), len(B), sum(indiff(e, int(k[0])) for k, e in A.items()), sum(indiff(e, int(k[0])) for k, e in B.items()),
            len(both), len(differ), len(ind), len(kmA))
    ok = mine == cl
    bad += not ok
    print('%s turn-up %s: on path with a choice A %d B %d; mover indifferent A %d B %d; on path in both %d; A and B differ %d; mover indifferent in both %d; opponent payoff changes (within A) %d   -> %s' %
          ((deck, u) + mine + ('equal to task3_kingmaker.txt / REPORT table' if ok else 'DIFFERS from claimed %s' % (cl,),)))
    print('      same last count measured within B: %d; within A and within B: %d; by seat of the mover (within A): %s' %
          (len(kmB), len(kmAB), [sum(1 for k in kmA if k[0] == str(s)) for s in range(3)]))
    # mover indifferent at every on-path set where the profiles differ? (if not, the difference is not a pure tie-break)
    notind = [k for k in differ if not (indiff(A[k], int(k[0])) and indiff(B[k], int(k[0])))]
    strictA = sum(1 for k in notind if not indiff(A[k], int(k[0]))); strictB = sum(1 for k in notind if not indiff(B[k], int(k[0])))
    print('      of the %d sets where A and B differ, the mover is NOT indifferent in A at %d and NOT indifferent in B at %d (the others play differently in A and B there)' % (len(differ), strictA, strictB))
    if (deck, u) in examples:
        k = examples[(deck, u)]
        seat = int(k[0])
        for nm, P in (('A', A), ('B', B)):
            e = P.get(k)
            if e is None:
                bad += 1; print('      EXAMPLE seat 1 holding %s, trump %s, bids %s: NOT on the path in %s' % (k[1], k[2], k[3], nm)); continue
            c0, c1 = e['cards']
            print('      EXAMPLE seat 1 holding %s, trump %s, bids %s, within %s: reached in %d deals; %s gives %s, %s gives %s; %s plays %s; mover indifferent: %s; opponents differ: %s' %
                  (k[1], k[2], k[3], nm, e['n'], c0, e['sums'][c0], c1, e['sums'][c1], nm, e['chosen'], indiff(e, seat), opp_changes(e, seat)))
        st = stated[(deck, u)]
        okx = all(A[k]['sums'][c] == v for c, v in st.items())
        bad += not okx
        print('      REPORT states %s  -> %s the sums within A' % (st, 'equal to' if okx else 'DIFFERS from'))
    # per-deal comparison of the two profiles
    ext = '.txt.gz' if deck == 'ne11' else '.txt'
    pa, pb = Profile(T2 + deck + '/p_u%s_m0_0%s' % (u, ext)), Profile(T2 + deck + '/p_u%s_m0_1%s' % (u, ext))
    g = pa.game
    dt = db = dc = dp = 0; ds = [0, 0, 0]
    split = {'bids differ': [0, [0, 0, 0]], 'same bids, trick-1 cards differ': [0, [0, 0, 0]]}   # deals with different payoffs, B - A sums
    for d in g.deals:
        ra, rb = play(g, pa, d), play(g, pb, d)
        if ra[0] != rb[0]: dt += 1
        elif ra[1] != rb[1]: db += 1
        elif ra[2] != rb[2]: dc += 1
        if ra[3] != rb[3]:
            dp += 1
            for s in range(3): ds[s] += ra[3][s] != rb[3][s]
            e = split['bids differ' if (ra[0], ra[1]) != (rb[0], rb[1]) else 'same bids, trick-1 cards differ']
            e[0] += 1
            for s in range(3): e[1][s] += rb[3][s] - ra[3][s]
    mine2 = (dt, db, dc, dp, tuple(ds)); ok2 = mine2 == claimed_diff[(deck, u)]
    bad += not ok2
    print('      per deal (%d deals): different trump %d; different bids %d; same trump and bids, different trick-1 card %d; different payoffs %d (by seat %s)  -> %s' %
          ((len(g.deals),) + mine2 + ('equal to task3_differences.txt' if ok2 else 'DIFFERS from claimed %s' % (claimed_diff[(deck, u)],),)))
    print('      where the value difference B - A arises (payoff sums, seats 1, 2, 3): ' + '; '.join('%s: %d deals, %s' % (k, v[0], v[1]) for k, v in split.items())
          + '; total %s' % [split['bids differ'][1][s] + split['same bids, trick-1 cards differ'][1][s] for s in range(3)])
print('TOTAL DISCREPANCIES: %d' % bad)
