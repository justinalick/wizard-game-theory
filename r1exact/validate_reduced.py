"""Exact check of the fast method for n = 5 and n = 6 against brute force on REDUCED decks (24 cards), where
enumerating every ordered deal is feasible. The dealer uses an arbitrary MIXED trump rule so that non-trivial
rational weights are exercised; all seats, all bid histories, all cards are compared."""
import sys, subprocess, os, time
import r1lib
from r1lib import *
import validate_brute
from validate_brute import load, canon

def deckmask(ranks, wiz, jes):
    m = 0
    for s in range(4):
        for r in ranks: m |= 1 << (13 * s + r)
    for c in wiz + jes: m |= 1 << c
    return m

DECKS = {'A (4 suits x ranks 2,5,9,Q,A; 2 Wizards; 2 Jesters)': deckmask([0, 3, 7, 10, 12], [54, 55], [58, 59]),
         'B (4 suits x ranks 2,6,10,A; 4 Wizards; 4 Jesters)': deckmask([0, 4, 8, 12], [52, 53, 54, 55], [56, 57, 58, 59])}
D = 4; a = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 1, 3, 4]            # p_r = a_r / 4 : a deliberately irregular mixed rule
p = [F(x, D) for x in a]
os.makedirs('out', exist_ok=True)
only = sys.argv[1] if len(sys.argv) > 1 else None          # optional: 'A' or 'B' to run a single deck
for name, deck in DECKS.items():
    if only and not name.startswith(only): continue
    r1lib.DECK = deck
    cards = [c for c in range(60) if deck >> c & 1]
    for n in (5, 6):
        t0 = time.time()
        # n = 5: every turned-up card of the deck and every named suit; n = 6: a representative subset
        if n == 5: cfgs = [(-1, 0)]
        else: cfgs = [(c, 0) for c in cards if c < 13] + [(59, 0), (55, 0), (54, 3), (13 * 2 + 12, 0)]
        nT = nP = ncfg = 0
        sol = None
        for (U, t) in cfgs:
            fn = f"out/brute_reduced_n{n}.txt"
            with open(fn, 'w') as f:
                subprocess.run(['nice', './brute', str(n), str(D)] + [str(x) for x in a] + [str(U), str(t), f"{deck:x}"], stdout=f, check=True)
            (bn, bD), bc, agg = load(fn)
            if sol is None: sol = solve_all(n, p)
            for (U_, trump), d in bc.items():
                case, m = canon(U_, trump); cs = sol['cases'][case]; seen = set(); ncfg += 1
                for (i, hb, c), (cn, wn) in d['T'].items():
                    h = tuple((hb >> j) & 1 for j in range(i))
                    fc, fw = cs['tabs'][(i, h)]
                    assert (fc[m[c]], fw[m[c]]) == (cn, wn), (name, n, U_, trump, i, h, c)
                    seen.add((i, h, m[c])); nT += 1
                for (i, h), (fc, fw) in cs['tabs'].items():
                    for c in range(60):
                        if fc[c]: assert (i, h, c) in seen
                for (i, c), (cn, wn) in d['P'].items():
                    fc, fw = cs['pri'][i]
                    assert (fc[m[c]], fw[m[c]]) == (cn, wn); nP += 1
        print(f"deck {name}, n={n}: {ncfg} real configurations, {nT} (seat,history,card) entries, {nP} prior entries: ALL EQUAL  ({time.time()-t0:.0f}s)")
r1lib.DECK = ALL
