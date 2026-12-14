#!/usr/bin/env python3
"""perturb.py DUMP REACH OUT SEAT HANDSIZE MODE [EPS]
Negative control.  Among the PLAY information sets of seat SEAT (1..3) whose hand has HANDSIZE cards (HANDSIZE = 2 in a
three-card round is the last real decision of the round, so no later decision of the same seat is needed), with exactly
one action of probability 1, take the one with the largest reach probability under the profile (REACH is written by
refeval --reach: "line-number reach").  Write OUT = DUMP with that single line changed:
  MODE flip : all probability moved to the first other legal action;
  MODE eps  : probability EPS moved to the first other legal action.
Prints the line before and after."""
import sys
dump, reachf, out, seat, hs, mode = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
eps = float(sys.argv[7]) if len(sys.argv) > 7 else 1e-3
reach = {}
for l in open(reachf):
    a, b = l.split(); reach[int(a)] = float(b)
best = None
with open(dump) as f:
    for n, l in enumerate(f, 1):
        if not l.startswith(seat + ' P '): continue
        t = l.split()
        if len(t[4].split(',')) != hs: continue
        probs = [float(x.split('=')[1]) for x in t[7:]]
        if max(probs) != 1.0: continue
        r = reach.get(n, 0.0)
        if best is None or r > best[0]: best = (r, n, l)
r, n, l = best
t = l.split(); acts = [x.split('=') for x in t[7:]]
i = [float(p) for _, p in acts].index(1.0); j = 0 if i != 0 else 1
if mode == 'flip': acts[i][1] = '0'; acts[j][1] = '1'
else: acts[i][1] = repr(1.0 - eps); acts[j][1] = repr(eps)
new = ' '.join(t[:7] + ['%s=%s' % (a, p) for a, p in acts]) + '\n'
with open(dump) as f, open(out, 'w') as g:
    for k, x in enumerate(f, 1): g.write(new if k == n else x)
print("line %d, reach probability %.6f" % (n, r)); print("before:", l.strip()); print("after :", new.strip())
