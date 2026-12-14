#!/usr/bin/env python3
"""CPU seconds recorded in the result files and logs of this directory (the validation runs of mz.c in hash mode are not timed)."""
import json, glob, re
tot = 0.0; rows = []
for fn in sorted(glob.glob('out/*.json')):
    if fn.endswith('summary.json'): continue
    try: d = json.load(open(fn))
    except Exception: continue
    if 'cpu_s' in d: rows.append((fn, d['cpu_s'])); tot += d['cpu_s']
nv = 0.0
for fn in glob.glob('logs/valid*.log') + glob.glob('logs/d10.log'):
    for m in re.finditer(r'cpu ([0-9.]+)s', open(fn).read()): nv += float(m.group(1))
for fn, c in rows: print('%-34s %8.1f' % (fn, c))
print('solver and baseline runs: %.0f CPU-s; brute-force validator: %.0f CPU-s; total recorded %.0f CPU-s = %.1f CPU-min' % (tot, nv, tot + nv, (tot + nv) / 60))
