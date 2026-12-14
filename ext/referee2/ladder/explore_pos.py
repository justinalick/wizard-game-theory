#!/usr/bin/env python3
"""explore_pos.py -- referee side check: all-H1 baseline tables of Task 1 by bidding position, every physical seat,
against the long-run H1 self-play means of full/position.csv (100,000 games).  python3 -I explore_pos.py"""
import csv, gzip, math
import os
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
mu = {}
for row in csv.reader(open(ROOT + '/full/position.csv')):
    if row[0] == 'H1' and row[1].isdigit():
        mu[int(row[1]), int(row[2])] = float(row[4])
def stats(x):
    n = len(x); m = sum(x) / n; v = sum((t - m) ** 2 for t in x) / (n - 1)
    return m, 1.96 * math.sqrt(v / n)
for seed, ng in ((8101, 400), (8102, 400)):
    # K=40 file: 400 games; the baseline table is the same for every K
    rows = list(csv.reader(gzip.open('%s/ext/ladder/t1/rounds_MCI40_s%d.csv.gz' % (ROOT, seed), 'rt')))[1:]
    # luck per (deal, seat-position, phys): score - mu[r, seat], baseline table only
    per = {}
    for row in rows:
        if row[1] != '1':
            continue
        d, r, seat, ph, sc = int(row[0]), int(row[2]), int(row[5]), int(row[6]), int(row[10])
        per.setdefault((seat, ph), {}).setdefault(d, []).append(sc - mu[r, seat])
        per.setdefault((seat, 'all'), {}).setdefault(d, []).append(sc - mu[r, seat])
    print('seed %d, %d games, all-H1 table: score minus long-run mean by bidding position (game-clustered 95%%)' % (seed, ng))
    for seat in (1, 2, 3, 4):
        out = []
        for ph in (0, 1, 2, 3, 'all'):
            g = per[seat, ph]
            S = [sum(v) for v in g.values()]; N = [len(v) for v in g.values()]
            m = sum(S) / sum(N); G = len(S)
            ci = 1.96 * math.sqrt(G / (G - 1.0) * sum((s - m * n) ** 2 for s, n in zip(S, N))) / sum(N)
            out.append('%s %+.2f+-%.2f' % ('phys %s' % ph if ph != 'all' else 'all seats', m, ci))
        print('   position %d: %s' % (seat, '; '.join(out)))
