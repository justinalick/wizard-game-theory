#!/usr/bin/env python3
"""explore_base.py -- referee side check: the all-H2 and all-H1 baseline tables on the same deals, focal chair
and all four chairs, for the heuristic seeds (9201, 9202) and the search seeds (1001, 7103, 7104).
python3 -I explore_base.py"""
import csv, gzip, math
import os
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); T2 = ROOT + '/ext/ladder/t2'; COM = ROOT + '/full/search_pooled'
def rd(p):
    f = gzip.open(p, 'rt') if p.endswith('.gz') else open(p)
    rows = list(csv.reader(f)); f.close()
    return {int(r[0]): [float(v) for v in r[1:]] for r in rows[1:]}
def st(x):
    n = len(x); m = sum(x) / n; v = sum((t - m) ** 2 for t in x) / (n - 1)
    return '%+.3f +- %.3f (n=%d, sd %.2f)' % (m, 1.96 * math.sqrt(v / n), n, math.sqrt(v))
def cat(pat, n):
    d = {}
    for c in range(n): d.update(rd(pat % c))
    return d
# columns after 'deal': 0 ppr_focal, 6 base chair of focal, 7 base chairs of field, 8 ppr_base (all four chairs)
for s in (9201, 9202):
    a = rd('%s/g_h2_vs_3H1_s%d.csv.gz' % (T2, s))      # baseline = four H1
    b = rd('%s/g_H1_vs_3h2_s%d.csv.gz' % (T2, s))      # baseline = four H2
    print('seed %d: all-H1 table ppr %s; focal chair %s' % (s, st([a[d][8] for d in a]), st([a[d][6] for d in a])))
    print('           all-H2 table ppr %s; focal chair %s' % (st([b[d][8] for d in b]), st([b[d][6] for d in b])))
    print('           H2 minus H1: all chairs %s; focal chair %s' % (st([b[d][8] - a[d][8] for d in a]), st([b[d][6] - a[d][6] for d in a])))
runs = (('K=10 seed 1001', COM + '/seed1001/g_E2_MCI10_vs_3H1.csv', T2 + '/g_MCI10g2_vs_3H2_s1001_c%d.csv', 3),
        ('K=10 seed 7103', COM + '/fresh/g_MCI10.csv', T2 + '/g_MCI10g2_vs_3H2_s7103_c%d.csv', 3),
        ('K=20 seed 7104', COM + '/fresh/g_MCI20.csv', T2 + '/g_MCI20g2_vs_3H2_s7104_c%d.csv', 2))
for nm, f1, f2, nc in runs:
    a = rd(f1); b = cat(f2, nc); n = len(b)
    print('%s, %d games: all-H1 table ppr %s; focal chair %s' % (nm, n, st([a[d][8] for d in range(n)]), st([a[d][6] for d in range(n)])))
    print('           all-H2 table ppr %s; focal chair %s' % (st([b[d][8] for d in range(n)]), st([b[d][6] for d in range(n)])))
    print('           H2 minus H1: all chairs %s; focal chair %s' % (st([b[d][8] - a[d][8] for d in range(n)]), st([b[d][6] - a[d][6] for d in range(n)])))
