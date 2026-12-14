#!/usr/bin/env python3
"""rules.py NAME NS NR NW NJ [NAME NS NR NW NJ ...] -> out/rules_<NAME>.json, out/rules.md
The regularities of paper Section 6.2, recomputed for each deck from the reach-weighted information-set dumps
tmp/<NAME>_r<root>_reach.csv (written by `stats --csv`, information sets with reach >= 1e-7; suited root counted NR times).
Card classes relative to the trump of the deal (as in small/analyze.py): W Wizard, J Jester, Ttop highest remaining trump,
T other trump, A highest remaining card of a side suit, x other side card.  All figures are for deals with a trump suit."""
import sys, json, os
import numpy as np, pandas as pd
def run(name, NS, NR, NW, NJ):
    NSU = NS * NR; TW = NSU; TJ = NSU + 1
    fr = []
    for rid, mult in ((0, NR), (NR, 1), (NR + 1, 1)):
        fn = 'tmp/%s_r%d_reach.csv' % (name, rid)
        if not os.path.exists(fn): return None
        d = pd.read_csv(fn); d['w'] = d.reach * mult; fr.append(d)
    df = pd.concat(fr, ignore_index=True)
    def eff(ty, u, t):
        if ty == TW: return 'W'
        if ty == TJ: return 'J'
        s, r = ty // NR, ty % NR
        top = max(x for x in range(NR) if not (u < NSU and u // NR == s and u % NR == x))
        if s == t: return 'Ttop' if r == top else 'T'
        return 'A' if r == top else 'x'
    def second_trump(ty, u, t):   # is ty the second-highest remaining trump
        if ty >= NSU or ty // NR != t: return False
        ranks = sorted(x for x in range(NR) if not (u < NSU and u // NR == t and u % NR == x))
        return len(ranks) >= 2 and ty % NR == ranks[-2]
    def strength(ty, t):
        if ty == TJ: return 0
        if ty == TW: return 1000
        return (100 if ty // NR == t else 1) + ty % NR
    df = df[df.t >= 0].copy()
    df['c0cls'] = [eff(a, u, t) for a, u, t in zip(df.h0, df.u, df.t)]; df['c1cls'] = [eff(b, u, t) for b, u, t in zip(df.h1, df.u, df.t)]
    cls = lambda a, b: (df.c0cls == a) & (df.c1cls == b) | (df.c0cls == b) & (df.c1cls == a)
    B = df.phase == 'B'; P = df.phase == 'P'
    def pr(mask, col):
        g = df[mask]; w = g.w.sum()
        return (float((g[col] * g.w).sum() / w), float(w)) if w > 0 else (None, 0.0)
    out = {'deck': name}
    s0 = B & (df.seat == 0)
    out['first_W_Ttop_bid2'] = pr(s0 & cls('W', 'Ttop'), 'p2'); out['first_W_T_bid2'] = pr(s0 & cls('W', 'T'), 'p2')
    out['first_W_side_or_J_bid1'] = pr(s0 & (cls('W', 'A') | cls('W', 'x') | cls('W', 'J')), 'p1')
    out['first_J_Ttop_bid1'] = pr(s0 & cls('J', 'Ttop'), 'p1'); out['first_J_T_bid1'] = pr(s0 & cls('J', 'T'), 'p1')
    df['sec0'] = [second_trump(a, u, t) for a, u, t in zip(df.h0, df.u, df.t)]; df['sec1'] = [second_trump(b, u, t) for b, u, t in zip(df.h1, df.u, df.t)]
    toptwo = cls('Ttop', 'T') & (df.sec0 | df.sec1); twotr = (cls('Ttop', 'T') | cls('T', 'T')) & ~toptwo
    out['first_top_two_trumps_bid2'] = pr(s0 & toptwo, 'p2'); out['first_other_two_trumps_bid2'] = pr(s0 & twotr, 'p2')
    hasW = (df.h0 == TW) | (df.h1 == TW)
    for s in range(3): out['seat%d_bid0_with_wizard' % (s + 1)] = pr(B & (df.seat == s) & hasW, 'p0')
    df['mean'] = df.p1 + 2 * df.p2; d2 = B & (df.seat == 2) & cls('T', 'T'); sb = df.b0 + df.b1
    for k in range(4): out['dealer_two_trumps_below_top_meanbid_after_sum%d' % k] = pr(d2 & (sb == k), 'mean')
    # leader with exactly one Wizard and own bid 1: probability of leading the Wizard
    oneW = (df.h0 == TW) ^ (df.h1 == TW); df['pW'] = np.where(df.h0 == TW, df.p0, df.p1); df['ocls'] = np.where(df.h0 == TW, df.c1cls, df.c0cls)
    ld = P & (df.seat == 0) & oneW & (df.b0 == 1)
    for c in ('Ttop', 'T', 'A', 'x', 'J'): out['leader_W_plus_%s_bid1_leadW' % c] = pr(ld & (df.ocls == c), 'pW')
    out['leader_W_plus_x_bid1_leadW_dealer_bid0'] = pr(ld & (df.ocls == 'x') & (df.b2 == 0), 'pW')
    out['leader_W_plus_x_bid1_leadW_dealer_bid1'] = pr(ld & (df.ocls == 'x') & (df.b2 == 1), 'pW')
    # zero-bidders under a Wizard already in the trick: probability of throwing the stronger card (choice payoff-relevant on the path)
    s0v = np.array([strength(a, t) for a, t in zip(df.h0, df.t)]); s1v = np.array([strength(b, t) for b, t in zip(df.h1, df.t)])
    df['pstrong'] = np.where(s1v > s0v, df.p1, df.p0); own = np.where(df.seat == 0, df.b0, np.where(df.seat == 1, df.b1, df.b2))
    wout = (df.c0 == TW) | (df.c1 == TW)
    for s in (1, 2): out['seat%d_bid0_under_wizard_throws_stronger' % (s + 1)] = pr(P & (df.seat == s) & (own == 0) & (df.legal == 3) & wout & (df.relp == 1) & (s0v != s1v), 'pstrong')
    json.dump(out, open('out/rules_%s.json' % name, 'w'), indent=1); return out
if __name__ == '__main__':
    a = sys.argv[1:]; res = []
    for i in range(0, len(a), 5):
        r = run(a[i], *map(int, a[i + 1:i + 5]))
        if r: res.append(r)
    keys = [k for k in res[0] if k != 'deck']
    L = ['| rule (probability; in brackets the probability mass of the situation) | ' + ' | '.join({'w16x': 'W16', 'w16s': 'W16'}.get(r['deck'], r['deck'].upper()) for r in res) + ' |', '|---|' + '---|' * len(res)]
    for k in keys:
        L.append('| %s | ' % k + ' | '.join(('%.3f (%.4f)' % tuple(r[k])) if r[k][0] is not None else '-' for r in res) + ' |')
    open('out/rules.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
