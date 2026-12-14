"""Cross-check against the team's shared Monte Carlo (../shared/test_engine): that program lets the dealer ALWAYS
name his own suit when a Wizard is turned up, so the exact aggregated prior table is recomputed under that rule."""
import sys, subprocess, math, re, json
from r1lib import *
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000_000
txt = subprocess.run(['nice', '../shared/test_engine', str(N)], capture_output=True, text=True).stdout
lab = {'Wiz': 'W', 'Jes': 'J', 'trumpK': 'TK', 'trump2': 'T2', 'offA': 'OA', 'offQ': 'OQ', 'ntA': 'NA', 'nt2': 'N2'}
zs = []; n = None; aggs = {}; out = []
for line in txt.split('\n'):
    if line.startswith('n='):
        n = int(line[2:]); aggs[n] = prior_aggregate(solve_all(n, [F(1)] * 13)); continue
    m = re.match(r'\s+seat (\d+): (.*)', line)
    if not m: continue
    seat = int(m.group(1)) - 1
    for name, val in re.findall(r'(\w+) ([0-9.]+|-?nan)', m.group(2)):
        mass, wmass = aggs[n][(seat, lab[name], 'ALL')]
        q = float(wmass / mass); se = math.sqrt(q * (1 - q) / (N * float(mass)))
        if se == 0: assert float(val) == q; continue
        z = (float(val) - q) / max(se, 0.00005 / math.sqrt(3))       # printed with 4 decimals only
        zs.append(z); out.append((n, seat + 1, name, float(val), q, z))
print(f"shared test_engine ({N} deals per n) vs exact priors under its own dealer rule: {len(zs)} printed probabilities, "
      f"max |z| = {max(abs(z) for z in zs):.2f}, share |z|<2 = {sum(abs(z) < 2 for z in zs)/len(zs):.3f}, max abs diff = {max(abs(o[3]-o[4]) for o in out):.5f}")
json.dump({'N': N, 'nstats': len(zs), 'max_abs_z': max(abs(z) for z in zs), 'frac_below_2': sum(abs(z) < 2 for z in zs) / len(zs),
           'max_abs_diff': max(abs(o[3] - o[4]) for o in out), 'rows': out}, open('out/engine_validation.json', 'w'))
