#!/usr/bin/env python3
"""Multiplicity experiment summary.
usage: multiplicity.py <game binary> <out prefix> [--pairwise] name=file.strat ...
For every profile: exact values and NashConv (`wz eval`); reach-weighted L1 distances (`wz dist`) to the first profile
(and all pairs with --pairwise).  Writes <prefix>.json and <prefix>.csv, prints a markdown table."""
import sys, json, subprocess, itertools, csv
binp, prefix = sys.argv[1], sys.argv[2]
args = sys.argv[3:]; pairwise = '--pairwise' in args; args = [a for a in args if a != '--pairwise']
runs = [a.split('=', 1) for a in args]
def run(*cmd): return json.loads(subprocess.run(list(cmd), capture_output=True, text=True, check=True).stdout)
res = {}
for name, f in runs:
    res[name] = run(binp, 'eval', f)
pairs = list(itertools.combinations(range(len(runs)), 2)) if pairwise else [(0, i) for i in range(1, len(runs))]
dist = {}
for i, j in pairs:
    dist[(runs[i][0], runs[j][0])] = run(binp, 'dist', runs[i][1], runs[j][1])
json.dump({'profiles': res, 'distances': {a + '|' + b: d for (a, b), d in dist.items()}}, open(prefix + '.json', 'w'), indent=1)
with open(prefix + '.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['run', 'nashconv', 'v_seat1', 'v_seat2', 'v_seat3', 'gain1', 'gain2', 'gain3'])
    for name, _ in runs:
        r = res[name]; w.writerow([name, r['nashconv']] + r['value'] + r['br_gain'])
    w.writerow([]); w.writerow(['runA', 'runB', 'l1_all', 'l1_bidding', 'l1_play', 'l1_play_relevant_onpath', 'l1_play_other'])
    for (a, b), d in dist.items(): w.writerow([a, b, d['l1_all'], d['l1_bidding'], d['l1_play'], d['l1_play_relevant_onpath'], d['l1_play_other']])
print('| run | NashConv | value seat 1 | seat 2 | seat 3 |'); print('|---|---|---|---|---|')
for name, _ in runs:
    r = res[name]; print('| %s | %.5f | %.4f | %.4f | %.4f |' % (name, r['nashconv'], *r['value']))
vals = [[res[n]['value'][p] for n, _ in runs] for p in range(3)]
print('\nvalue range across runs: ' + ', '.join('seat %d: %.4f' % (p + 1, max(vals[p]) - min(vals[p])) for p in range(3)))
print('\n| run A | run B | L1 all | L1 bidding (incl. trump naming) | L1 play | L1 play, payoff-relevant on path | L1 play, other |'); print('|---|---|---|---|---|---|---|')
for (a, b), d in dist.items():
    print('| %s | %s | %.4f | %.4f | %.4f | %.4f | %.4f |' % (a, b, d['l1_all'], d['l1_bidding'], d['l1_play'], d['l1_play_relevant_onpath'], d['l1_play_other']))
