"""Exhaustive search over all 2^13 pure 'own suit / another suit' dealer rules (Wizard turned up).
For every rule: the others' Bayes-consistent bids, the dealer's values, his best reply and his regret.
usage: python3 enum_rules.py n [pm1]"""
import sys, time, json
from r1lib import *
n = int(sys.argv[1]); pm1 = len(sys.argv) > 2 and sys.argv[2] == 'pm1'
t0 = time.time(); fps = []; brmap = {}; reg = []
for m in range(1 << 13):
    p = [F(m >> r & 1) for r in range(13)]
    sol = solve_W(n, p, pm1)
    br = sol['br']; V = sol['V']
    brmap[m] = None if any(x not in (0, 1) for x in br) else sum(int(br[r]) << r for r in range(13))
    if br == p: fps.append(m)
    gains = [max(V[r], V[13 + r]) - (V[r] if p[r] == 1 else V[13 + r]) for r in range(13)]
    ev = (3 * V[52] + 4 * V[56] + sum(4 * (V[r] if p[r] == 1 else V[13 + r]) for r in range(13))) / 59
    reg.append((sum(4 * g for g in gains) / 59, max(gains), m, ev))
print(f"n={n} pm1={pm1}: {len(fps)} pure fixed point(s) among 8192 rules; time {time.time()-t0:.1f}s")
for m in fps: print("   ", rule_str([F(m >> r & 1) for r in range(13)]))
ends = {}
for m in range(1 << 13):
    x = m; seen = set()
    while x not in seen and x is not None:
        seen.add(x); x = brmap[x]
    key = x if (x is not None and brmap[x] == x) else ('cycle', x)
    ends[key] = ends.get(key, 0) + 1
for k, v in ends.items():
    lab = rule_str([F(k >> r & 1) for r in range(13)]) if isinstance(k, int) else "a best-reply cycle through '" + rule_str([F(k[1] >> r & 1) for r in range(13)]) + "'"
    print(f"    best-reply iteration from {v} starting rules ends at: {lab}")
reg.sort()
print("    rules with the smallest expected dealer regret (points per Wizard turn-up):")
for mean, mx, m, ev in reg[:5]:
    print(f"      mean {float(mean):.4f} max {float(mx):.4f} dealer EV|W {float(ev):.4f}  {rule_str([F(m >> r & 1) for r in range(13)])}")
json.dump({'n': n, 'pm1': pm1, 'fixed_points': fps, 'ends': {str(k): v for k, v in ends.items()},
           'min_regret': [[m, str(mean), str(mx), str(ev)] for mean, mx, m, ev in reg[:10]]},
          open(f"enum_rules_n{n}{'_pm1' if pm1 else ''}.json", 'w'))
