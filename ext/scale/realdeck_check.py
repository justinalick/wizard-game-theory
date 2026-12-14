#!/usr/bin/env python3
"""realdeck_check.py -> out/realdeck_method_check_w20.txt
Checks realdeck.py (bid statistics without deal enumeration) and `hitprob` (hit probabilities by traversal) against the
solver's `stats` pass, which enumerates every deal, on a regenerated W20 profile (tag w20v: suited root 0 and Jester root 5).
Needs out/w20v_bids.json (realdeck.py w20v 4 4 2 2), out/w20v_r*_stats.json, out/w20v_r*_hit.json, tmp/w20v_r0_reach.csv,
tmp/w20v_r*_reach0.csv.  All of it is produced by validate_realdeck_method.sh."""
import json
import numpy as np, pandas as pd
R = json.load(open('out/w20v_bids.json')); lines = []; worst = 0.0
for kind, root, w in (('suited', 0, 0.2), ('jester', 5, 0.1)):
    st = json.load(open('out/w20v_r%d_stats.json' % root)); r = R[kind]
    a = np.array(st['bid_dist']) / w; b = np.array([r['bid_distribution'][str(k)] for k in (1, 2, 3)])
    sa = np.array([st['underbid'], st['evenbid'], st['overbid']]) / w; sb = np.array(r['bids_sum_below_equal_above'])
    d1 = float(abs(a - b).max()); d2 = float(abs(sa - sb).max()); worst = max(worst, d1, d2)
    lines.append('%s upcard: bid distribution by seat, inclusion-exclusion against deal enumeration (stats): max |difference| %.2e; sum of bids below/equal/above: %.2e' % (kind, d1, d2))
NS, NR, NW, NJ = 4, 4, 2, 2; NSU = 16; TW, TJ = 16, 17
df = pd.read_csv('tmp/w20v_r0_reach.csv')
def eff(ty):
    if ty == TW: return 'W'
    if ty == TJ: return 'J'
    s, r = ty // NR, ty % NR
    if s == 0: return 'Ttop' if r == NR - 1 else 'T'
    return 'A' if r == NR - 1 else 'x'
df['e0'] = [eff(t) for t in df.h0]; df['e1'] = [eff(t) for t in df.h1]
cls = lambda a, b: ((df.e0 == a) & (df.e1 == b)) | ((df.e0 == b) & (df.e1 == a))
def pr(mask, col):
    g = df[mask]; w = g.reach.sum(); return float((g[col] * g.reach).sum() / w) if w > 0 else None
B = df.phase == 'B'; P = df.phase == 'P'; s0 = B & (df.seat == 0)
chk = {'first_W_T_bid2': pr(s0 & cls('W', 'T'), 'p2'), 'first_J_T_bid1': pr(s0 & cls('J', 'T'), 'p1'),
       'first_W_side_or_J_bid1': pr(s0 & (cls('W', 'A') | cls('W', 'x') | cls('W', 'J')), 'p1')}
df['mean'] = df.p1 + 2 * df.p2; d2 = B & (df.seat == 2) & cls('T', 'T'); sb = df.b0 + df.b1
for k in range(3): chk['dealer_two_trumps_below_top_meanbid_after_sum%d' % k] = pr(d2 & (sb == k), 'mean')
hasW = (df.h0 == TW) | (df.h1 == TW)
for s in range(3): chk['seat%d_bid0_with_wizard' % (s + 1)] = pr(B & (df.seat == s) & hasW, 'p0')
oneW = (df.h0 == TW) ^ (df.h1 == TW); df['pW'] = np.where(df.h0 == TW, df.p0, df.p1); df['oc'] = np.where(df.h0 == TW, df.e1, df.e0)
ld = P & (df.seat == 0) & oneW & (df.b0 == 1)
for c in ('A', 'x', 'J'): chk['leader_W_plus_%s_bid1_leadW' % c] = pr(ld & (df.oc == c), 'pW')
for b2 in (0, 1): chk['leader_W_plus_x_bid1_leadW_dealer_bid%d' % b2] = pr(ld & (df.oc == 'x') & (df.b2 == b2), 'pW')
rules = R['suited']['rules']
for k, v in chk.items():
    if v is None: lines.append('rule %-48s realdeck.py %.6f   deal enumeration: no such situation with reach >= 1e-7 in the dump' % (k, rules[k])); continue
    d = abs(v - rules[k]); worst = max(worst, d); lines.append('rule %-48s realdeck.py %.6f   deal enumeration %.6f   |difference| %.1e' % (k, rules[k], v, d))
for kind, root, w in (('suited', 0, 0.2), ('jester', 5, 0.1)):
    st = json.load(open('out/w20v_r%d_stats.json' % root)); h = json.load(open('out/w20v_r%d_hit.json' % root))
    d = max(max(abs(a - b) for a, b in zip(st['hit'], h['hit'])), abs(st['all_hit'] - h['all_hit'])); worst = max(worst, d)
    lines.append('%s upcard: hitprob (traversal with indicator payoffs) against stats (deal enumeration): max |difference| %.1e' % (kind, d))
lines.append('largest difference: %.1e (the stats files carry 6 decimals of numbers that are then divided by the upcard probability 0.2 or 0.1)' % worst)
# ---- the unloading rule of the second player (rows F of biddump), hand-level computation against deal enumeration with every
#      information set kept (stats --csv --minreach 0).  Also: what the payoff-relevance filter of rules.py changes.
import os
for kind, root, wr in (('suited', 0, 0.2), ('jester', 5, 0.1)):
    fn = 'tmp/w20v_r%d_reach0.csv' % root; key = 'seat2_bid0_under_led_wizard_throws_stronger_unfiltered'
    if not os.path.exists(fn) or key not in R[kind]['rules']: lines.append('%s upcard: unloading rule not checked (%s or the F rows are missing)' % (kind, fn)); continue
    d = pd.read_csv(fn); t = 0 if kind == 'suited' else -1
    def strength(ty):
        if ty == TJ: return 0
        if ty == TW: return 1000
        return (100 if (t >= 0 and ty // NR == t) else 1) + ty % NR
    sa = d.h0.map(strength).values; sb = d.h1.map(strength).values; ps = np.where(sb > sa, d.p1.values, d.p0.values)
    m = ((d.phase == 'P') & (d.seat == 1) & (d.b1 == 0) & (d.legal == 3) & (d.c0 == TW)).values & (sa != sb); mf = m & (d.relp == 1).values
    rw = d.reach.values; un = float((ps[m] * rw[m]).sum() / rw[m].sum()); fi = float((ps[mf] * rw[mf]).sum() / rw[mf].sum())
    v = R[kind]['rules'][key]; mass = R[kind]['rules'][key + '_mass']; dd = abs(v - un); dm = abs(mass - rw[m].sum() / wr)
    lines.append('%s upcard, second player with bid 0 after a Wizard lead throws the stronger card: realdeck.py %.6f (probability of the situation %.6f)   deal enumeration, all information sets %.6f (%.6f)   |difference| %.1e, of the probability %.1e' % (kind, v, mass, un, rw[m].sum() / wr, dd, dm))
    lines.append('   the same from deal enumeration with the payoff-relevance filter of rules.py: %.6f (probability %.6f); the filter moves the figure by %.4f' % (fi, rw[mf].sum() / wr, fi - un))
    worst2 = max(dd, dm); lines.append('   largest difference for this rule: %.1e' % worst2)
# ---- the values of the bids (`bidvalues`, and their normalisation in realdeck.py)
for kind, root, wr in (('suited', 0, 0.2), ('jester', 5, 0.1)):
    fn = 'out/w20v_r%d_bidvalues.json' % root
    if not os.path.exists(fn) or 'bid_values' not in R[kind]: lines.append('%s upcard: bid values not checked (%s missing)' % (kind, fn)); continue
    b = json.load(open(fn)); c = json.load(open('out/w20v_r%d_cert.json' % root))
    d1 = max(abs(x - y) for x, y in zip(b['sum_of_bid_values'], c['value'])); d2 = max(abs(x - y) for x, y in zip(b['sum_of_best_bid_values'], c['br_value']))
    d3 = max(abs(R[kind]['bid_values']['seat%d' % (i + 1)]['mean_loss'] - c['br_gain'][i] / wr) for i in range(3))
    lines.append('%s upcard, values of the bids: over a seat\'s bid decisions the profile\'s bid values sum to its value (max |difference| to the certificate %.1e) and the best bid values to its best-response value (%.1e); '
                 'forced-bid check at %d hands of seat 1: max |difference| %.1e; mean loss per decision in realdeck.py against the certificate\'s conditional gain: %.1e (the certificate has 8 decimals of a number divided by %.1f)' % (
                 kind, d1, d2, b.get('check_hands', 0), b.get('check_max_difference', float('nan')), d3, wr))
open('out/realdeck_method_check_w20.txt', 'w').write('Check of realdeck.py, hitprob and bidvalues on a regenerated W20 profile (tag w20v), where deal enumeration is available\n' + '\n'.join(lines) + '\n')
print('\n'.join(lines))
