#!/usr/bin/env python3
"""perturb_q.py DUMP QFILE OUT LEVEL MODE [EPS]
Negative control at a PAYOFF-RELEVANT decision.  QFILE is written by `refeval --qout QFILE SEAT` (lines:
dump-line-number level reach counterfactual-reach action=Q ...).  Among that seat's information sets of best-response
level LEVEL (3 = play of trick 2 in a three-card round, the last real decision) at which the profile puts probability 1
on one action a*, pick the set and the other action b that maximise the predicted loss of the seat's own value,
    loss = (reach / counterfactual reach) * (Q[a*] - Q[b]),
and write OUT = DUMP with that single line changed (MODE flip: all probability to b; MODE eps: EPS to b)."""
import sys
dump, qf, out, level, mode = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
eps = float(sys.argv[6]) if len(sys.argv) > 6 else 1e-3
Q = {}
for l in open(qf):
    t = l.split()
    if int(t[1]) != level: continue
    Q[int(t[0])] = (float(t[2]), float(t[3]), dict((x.split('=')[0], float(x.split('=')[1])) for x in t[4:]))
best = None
with open(dump) as f:
    for n, l in enumerate(f, 1):
        if n not in Q: continue
        t = l.split(); acts = [x.split('=') for x in t[7:]]; probs = [float(p) for _, p in acts]
        if max(probs) != 1.0: continue
        reach, cfr, q = Q[n]
        if reach <= 0 or cfr <= 0: continue
        astar = acts[probs.index(1.0)][0]
        for b, _ in acts:
            if b == astar: continue
            loss = reach / cfr * (q[astar] - q[b])
            if best is None or loss > best[0]: best = (loss, n, l, astar, b, reach, cfr, q)
loss, n, l, astar, b, reach, cfr, q = best
t = l.split(); acts = [x.split('=') for x in t[7:]]
for a in acts:
    if mode == 'flip': a[1] = '1' if a[0] == b else '0'
    else: a[1] = repr(1.0 - eps) if a[0] == astar else (repr(eps) if a[0] == b else a[1])
new = ' '.join(t[:7] + ['%s=%s' % (a, p) for a, p in acts]) + '\n'
with open(dump) as f, open(out, 'w') as g:
    for k, x in enumerate(f, 1): g.write(new if k == n else x)
print("line %d: reach %.9f, counterfactual reach %.9f, Q %s" % (n, reach, cfr, ' '.join('%s=%.9f' % kv for kv in q.items())))
print("predicted loss of the seat's own value: %.12f%s" % (loss if mode == 'flip' else loss * eps, '' if mode == 'flip' else ' (= %g x flip loss)' % eps))
print("before:", l.strip()); print("after :", new.strip())
