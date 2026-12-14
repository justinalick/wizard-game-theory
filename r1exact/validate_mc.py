"""Monte Carlo validation: simulate the exact policies end to end with the shared engine (mc.c) and compare
every statistic with its exact value.   usage: python3 validate_mc.py Nsims [n ...]
Statistics that deviate by more than 3 standard errors are re-simulated with two independent seeds."""
import sys, json, subprocess, math
from fractions import Fraction as F
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20_000_000
ns = [int(a) for a in sys.argv[2:]] or [3, 4, 5, 6]
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

def run(n, pol, seed, res):
    """-> rows {name: (mc, exact, se, z)}, number of categories with exact probability 0 or 1 (checked exactly)."""
    txt = subprocess.run(['nice', './mc', f"out/policy_n{n}_{pol}.txt", str(N), str(seed)], capture_output=True, text=True).stdout.split('\n')
    ex = res['scenarios'][pol]; rows = {}; exact01 = 0; undef = None
    def cmp(name, mc, exact, se=None):
        exact = float(F(exact))
        if se is None: se = math.sqrt(max(exact * (1 - exact), 0) / N)
        if se == 0: assert mc == exact, (name, mc, exact); return
        rows[name] = (mc, exact, se, (mc - exact) / se)
    for line in txt:
        f = line.split()
        if not f: continue
        if f[0] == 'N': undef = int(f[5])
        elif f[0] == 'EV': cmp(f"EV seat {int(f[1])+1}", float(f[2]), ex['ev'][int(f[1])], float(f[3]))
        elif f[0] == 'BID1': cmp(f"P(bid 1) seat {int(f[1])+1}", float(f[2]), ex['bid1'][int(f[1])])
        elif f[0] == 'HIT': cmp(f"P(hit) seat {int(f[1])+1}", float(f[2]), ex['hit'][int(f[1])])
        elif f[0] == 'WIN': cmp(f"P(win) seat {int(f[1])+1}", float(f[2]), ex['win'][int(f[1])])
        elif f[0] == 'SUM': cmp(f"P(sum of bids = {f[1]})", float(f[2]), ex['dist'][int(f[1])])
        elif f[0] == 'ALLHIT': cmp("P(all hit)", float(f[1]), ex['allhit'])
        elif f[0] == 'CAT':
            seat, cat, c, w = int(f[1]), int(f[2]), int(f[3]), int(f[4])
            lab = 'W' if cat == 0 else 'J' if cat == 1 else ('T' + RANKS[cat - 2] if cat < 15 else 'O' + RANKS[cat - 15] if cat < 28 else 'N' + RANKS[cat - 28])
            k = f"{seat+1}|{lab}|ALL"
            if k not in res['prior_agg']: assert c == 0, k; continue
            q = float(F(res['prior_agg'][k][2]))
            cmp(f"P(category {lab}) seat {seat+1}", c / N, res['prior_agg'][k][0])
            if q in (0.0, 1.0): assert w == (c if q == 1.0 else 0), (k, c, w); exact01 += 1
            else:
                se = math.sqrt(q * (1 - q) / c); rows[f"P(win | {lab}) seat {seat+1}"] = (w / c, q, se, (w / c - q) / se)
    assert undef == 0                    # the policy never meets a (history, card) pair it does not define
    return rows, exact01

out = {}; tot = 0; tot3 = 0
for n in ns:
    res = json.load(open(f"out/results_n{n}.json"))
    for pol in ('eq', 'ni'):
        seed = 1000 * n + (7 if pol == 'eq' else 13)
        rows, exact01 = run(n, pol, seed, res)
        zs = [r[3] for r in rows.values()]; chi2 = sum(z * z for z in zs)
        tot += len(zs); tot3 += sum(abs(z) > 3 for z in zs)
        print(f"n={n} policy={pol}: {len(zs)} statistics, max|z| = {max(abs(z) for z in zs):.2f}, share with |z|<2: {sum(abs(z) < 2 for z in zs)/len(zs):.3f}, "
              f"|z|>3: {sum(abs(z) > 3 for z in zs)}, sum z^2 = {chi2:.1f}; {exact01} categories with exact probability 0 or 1 reproduced exactly")
        for name, r in rows.items():
            if name.startswith('EV'): print(f"      {name}: MC {r[0]:.4f} +- {r[2]:.4f}   exact {r[1]:.4f}   z = {r[3]:+.2f}")
        sus = [name for name, r in rows.items() if abs(r[3]) > 3]
        if sus:
            again = [run(n, pol, seed + 500000 * k, res)[0] for k in (1, 2)]
            for name in sus:
                print(f"      outlier {name}: MC {rows[name][0]:.6f}, exact {rows[name][1]:.6f}, z = {rows[name][3]:+.2f}; "
                      f"two independent re-runs: z = {again[0][name][3]:+.2f}, {again[1][name][3]:+.2f}")
        out[f"{n}_{pol}"] = dict(n=n, policy=pol, N=N, nstats=len(zs), max_abs_z=max(abs(z) for z in zs), n_above_3=sum(abs(z) > 3 for z in zs), chi2=chi2)
print(f"total: {tot} statistics, {tot3} with |z| > 3 (expected by chance: {tot * 0.0027:.1f})")
json.dump(out, open('out/mc_validation.json', 'w'))
