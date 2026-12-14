#!/usr/bin/env python3
"""Compare mz.c (values, best-response values) with naive.c on the hash-defined random profiles.  Reads logs/valid_*.log."""
import sys, re, glob
for fn in sorted(glob.glob('logs/valid_m*.log')) + sorted(glob.glob('logs/valid_sparse_m*.log')):
    mz = {}; ne = {}; nb = {}; tab = 0.0; term = None
    for line in open(fn):
        p = line.split()
        if not p: continue
        seed = int(p[2])
        if p[0] == 'mz':
            mz[seed] = ([float(x) for x in p[4:7]], [float(x) for x in p[8:11]]); tab = max(tab, float(p[12]))
        elif p[3] == 'v': ne[seed] = [float(x) for x in p[4:7]]; term = p[10]
        elif p[3] == 'br': nb[seed] = [float(x) for x in p[4:7]]
    dv = max(abs(a - b) for s in ne for a, b in zip(mz[s][0], ne[s]))
    db = max(abs(a - b) for s in nb for a, b in zip(mz[s][1], nb[s])) if nb else float('nan')
    print('%s: %d profiles, terminal histories per profile %s' % (fn, len(ne), term))
    print('  (a) values, mz vs brute force: %d profiles x 3 seats, largest difference %.3e' % (len(ne), dv))
    print('  (b) best-response values, mz vs brute force: %d profiles x 3 seats, largest difference %.3e' % (len(nb), db))
    print('  mz table lookup vs mz functional profile (values and best responses), largest difference %.3e' % tab)
print(open('logs/valid_tricks.log').read().strip())
