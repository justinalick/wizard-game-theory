"""Monte Carlo check (shared engine) of the dealer's trump-naming values with a Wizard turned up: for every rank,
the simulated expected score of naming his own suit / another suit against the exact V_own / V_other.
usage: python3 validate_dealer.py Nsims_per_rank_and_choice"""
import sys, json, subprocess
from fractions import Fraction as F
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2_000_000
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
for n in (3, 4, 5, 6):
    dr = json.load(open(f"out/results_n{n}.json"))['dealer_rule']
    txt = subprocess.run(['nice', './mc', f"out/policy_n{n}_eq.txt", str(N), str(77 + n), 'dealer'], capture_output=True, text=True).stdout
    mc = {}; zs = []
    for line in txt.strip().split('\n'):
        f = line.split(); assert f[0] == 'DEALER' and int(f[5]) == 0
        mc[(int(f[1]), int(f[2]))] = (float(f[3]), float(f[4]))
    signs = 0; minsig = None; rows = []
    for r in range(13):
        vo, vx = float(F(dr['V_own'][RANKS[r]])), float(F(dr['V_other'][RANKS[r]]))
        (mo, so), (mx, sx) = mc[(r, 0)], mc[(r, 1)]
        for m_, s_, v_ in ((mo, so, vo), (mx, sx, vx)):
            if s_ == 0: assert abs(m_ - v_) < 1e-9          # deterministic outcome (e.g. a 2 that can never win)
            else: zs.append((m_ - v_) / s_)
        d = mo - mx; sd = (so * so + sx * sx) ** 0.5
        signs += (d > 0) == (vo > vx); sig = abs(d) / sd if sd > 0 else float('inf'); minsig = sig if minsig is None else min(minsig, sig)
        rows.append((RANKS[r], mo, vo, mx, vx))
    print(f"n={n}: {len(zs)} non-degenerate dealer values (13 ranks x own/other suit), {N} deals each: max |z| = {max(abs(z) for z in zs):.2f}; "
          f"sign of V_own - V_other reproduced for {signs}/13 ranks, weakest at {minsig:.1f} standard errors")
    lo = [x for x in rows if x[0] in dr['own_suit_ranks']][0]; hi = [x for x in rows if x[0] not in dr['own_suit_ranks']][-1:] 
    for x in ([lo] + hi):
        print(f"      rank {x[0]:>2}: own suit MC {x[1]:.3f} (exact {x[2]:.3f})   another suit MC {x[3]:.3f} (exact {x[4]:.3f})")
