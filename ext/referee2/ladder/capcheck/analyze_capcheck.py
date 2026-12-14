#!/usr/bin/env python3
"""analyze_capcheck.py -- referee: does the cap of 4,096 deals on the K = 160 bid pool (MAXKB) change the gain?
Stored run (cap 4,096, t1/g_MCI160_s8101.csv) against a rebuilt engine with MAXKB = 8192 (pool 5,120 as the 8-per-kept
rule intends), same seed 8101, same deals, games 0-139.  The focal player's random numbers differ between the two
runs after its first capped bid of a game, so the paired difference carries the full search noise.
    python3 -I analyze_capcheck.py > capcheck_results.txt"""
import csv, math, os
H = os.path.dirname(os.path.abspath(__file__)) + '/'
L = os.path.normpath(H + '../../../ladder/t1') + '/'
rd = lambda p: {int(x[0]): x for x in list(csv.reader(open(p)))[1:]}
st = rd(L + 'g_MCI160_s8101.csv'); u1 = rd(H + 'g_cap8192_s8101_first40.csv'); u2 = rd(H + 'g_cap8192_s8101_g38_139.csv')
assert sorted(u1) == list(range(40)) and sorted(u2) == list(range(38, 140))
assert u1[38] == u2[38] and u1[39] == u2[39]            # the two uncapped runs agree where they overlap
un = dict(u1); un.update({g: u2[g] for g in range(40, 140)})
assert all(un[g][7:] == st[g][7:] for g in un)          # identical all-H1 baseline: same deals
def ms(d):
    m = sum(d) / len(d); s = math.sqrt(sum((t - m) ** 2 for t in d) / (len(d) - 1))
    return m, 1.96 * s / math.sqrt(len(d)), s, len(d)
e = lambda t, g: float(t[g][1]) - float(t[g][7])
print('pool statistics printed by the instrumented builds (bid decisions made after at least one other bid):')
for f in ('cap4096.err', 'cap8192_g38.err'):
    print('  %-16s %s' % (f, open(H + f).readline().strip()))
print('gain over H1 in the same chair, seed 8101 (1.96 SE over games):')
for lab, gs in (('games 0-39 (looked at first)', range(0, 40)), ('games 40-139 (run afterwards, confirmatory)', range(40, 140)),
                ('games 0-139', range(0, 140))):
    d = [e(un, g) - e(st, g) for g in gs]
    a, b, c = ms([e(st, g) for g in gs]), ms([e(un, g) for g in gs]), ms(d)
    print('  %-44s cap 4,096 (stored) %+.2f +- %.2f; no cap %+.2f +- %.2f; no cap minus cap %+.2f +- %.2f (sd %.2f, n=%d, z=%.2f)'
          % (lab, a[0], a[1], b[0], b[1], c[0], c[1], c[2], c[3], c[0] / (c[1] / 1.96)))
