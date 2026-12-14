#!/usr/bin/env python3
"""Human-readable structure of a round-2 profile.

usage: analyze.py NS NR NW NJ infosets.csv out.txt

infosets.csv is written by `wz stats <strat> --csv f --minreach x` (one row per reached type-level information set,
with its total reach probability under the profile).  Everything printed is a reach-weighted aggregate of the
behaviour strategy stored in that file.

Card classes (relative to the trump of the deal and to the cards that remain once the upcard is removed):
  W Wizard, J Jester, Ttop highest remaining trump, T other trump, A highest remaining card of a non-trump suit,
  x other non-trump card.  With a Jester upcard there is no trump (classes A, x only).
"""
import sys, json
import numpy as np, pandas as pd
NS, NR, NW, NJ = map(int, sys.argv[1:5])
NSU = NS * NR; TW = NSU; TJ = NSU + 1
df = pd.read_csv(sys.argv[5]); out = open(sys.argv[6], 'w')
def P(*a): print(*a, file=out)
def cname(ty):
    if ty == TW: return 'W'
    if ty == TJ: return 'J'
    return 'abcd'[ty // NR] + str(ty % NR + 1)
def uname(u): return cname(u)
def tname(t): return 'none' if t < 0 else 'abcd'[t]
def eff(ty, u, t):
    if ty == TW: return 'W'
    if ty == TJ: return 'J'
    s, r = ty // NR, ty % NR
    ranks = [x for x in range(NR) if not (u < NSU and u // NR == s and u % NR == x)]
    top = (r == max(ranks))
    if s == t: return 'Ttop' if top else 'T'
    return 'A' if top else 'x'
ORDER = {'W': 0, 'Ttop': 1, 'T': 2, 'A': 3, 'x': 4, 'J': 5}
def hclass(h0, h1, u, t):
    a, b = eff(h0, u, t), eff(h1, u, t)
    if ORDER[a] > ORDER[b]: a, b = b, a
    s = a + '+' + b
    if h0 < NSU and h1 < NSU and h0 // NR == h1 // NR and h0 // NR != t: s += ' (same suit)'
    elif a in ('A', 'x') and b in ('A', 'x'): s += ' (two suits)'
    return s
def ckey(c):
    parts = c.split(' ')[0].split('+'); return (ORDER[parts[0]], ORDER[parts[1]], c)
def strength(ty, t):
    if ty == TJ: return 0
    if ty == TW: return 1000
    return (100 if ty // NR == t else 1) + ty % NR

bids = df[df.phase == 'B'].copy(); play = df[df.phase == 'P'].copy(); name = df[df.phase == 'N'].copy()
bids['cls'] = [hclass(a, b, u, t) for a, b, u, t in zip(bids.h0, bids.h1, bids.u, bids.t)]
bids['mean'] = bids.p1 + 2 * bids.p2
P('## Bidding by hand class and seat (reach-weighted; deals with a trump suit)\n')
P('`freq` = probability that a seat holds a hand of that class. Entries: P(bid 0) / P(bid 1) / P(bid 2), then the mean bid.\n')
P('| hand class | freq | seat 1 (first bidder) | seat 2 | seat 3 (dealer) |')
P('|---|---|---|---|---|')
bt = bids[bids.t >= 0]
rows = {}
for (c, s), g in bt.groupby(['cls', 'seat']):
    w = g.reach.sum(); rows.setdefault(c, {})[s] = (w, (g.p0 * g.reach).sum() / w, (g.p1 * g.reach).sum() / w, (g.p2 * g.reach).sum() / w)
tot = bt[bt.seat == 0].reach.sum()
for c in sorted(rows, key=ckey):
    r = rows[c]; f = r[0][0] / tot if 0 in r else 0
    cells = []
    for s in range(3):
        if s in r: w, a, b, d = r[s]; cells.append('%.2f / %.2f / %.2f  (%.2f)' % (a, b, d, b + 2 * d))
        else: cells.append('-')
    P('| %s | %.4f | %s | %s | %s |' % (c, f, cells[0], cells[1], cells[2]))
P('\n## Bidding with a Jester upcard (no trump)\n')
P('| hand class | freq | seat 1 | seat 2 | seat 3 |'); P('|---|---|---|---|---|')
bn = bids[bids.t < 0]; rows = {}
for (c, s), g in bn.groupby(['cls', 'seat']):
    w = g.reach.sum(); rows.setdefault(c, {})[s] = (w, (g.p0 * g.reach).sum() / w, (g.p1 * g.reach).sum() / w, (g.p2 * g.reach).sum() / w)
tot = bn[bn.seat == 0].reach.sum()
for c in sorted(rows, key=ckey):
    r = rows[c]; f = r[0][0] / tot if 0 in r else 0; cells = []
    for s in range(3):
        if s in r: w, a, b, d = r[s]; cells.append('%.2f / %.2f / %.2f  (%.2f)' % (a, b, d, b + 2 * d))
        else: cells.append('-')
    P('| %s | %.4f | %s | %s | %s |' % (c, f, cells[0], cells[1], cells[2]))

P('\n## How the dealer (last bidder) reacts to the earlier bids\n')
P('Mean bid of seat 3 by hand class and by the sum of the two earlier bids (deals with a trump suit; `-` = never reached).\n')
d3 = bt[bt.seat == 2].copy(); d3['sb'] = d3.b0 + d3.b1
P('| hand class | earlier sum 0 | 1 | 2 | 3 | 4 |'); P('|---|---|---|---|---|---|')
for c in sorted(d3.cls.unique(), key=ckey):
    cells = []
    for sb in range(5):
        g = d3[(d3.cls == c) & (d3.sb == sb)]; w = g.reach.sum()
        cells.append('%.2f' % ((g['mean'] * g.reach).sum() / w) if w > 1e-9 else '-')
    P('| %s | %s |' % (c, ' | '.join(cells)))
P('\n## First bidder versus last bidder with the same hand\n')
g0 = bids[bids.seat == 0].groupby(['u', 't', 'h0', 'h1']).apply(lambda g: pd.Series({'w': g.reach.sum(), 'm': (g['mean'] * g.reach).sum() / g.reach.sum(),
        'p0': (g.p0 * g.reach).sum() / g.reach.sum(), 'p1': (g.p1 * g.reach).sum() / g.reach.sum(), 'p2': (g.p2 * g.reach).sum() / g.reach.sum()}), include_groups=False)
g2 = bids[bids.seat == 2].groupby(['u', 't', 'h0', 'h1']).apply(lambda g: pd.Series({'w': g.reach.sum(), 'm': (g['mean'] * g.reach).sum() / g.reach.sum(),
        'p0': (g.p0 * g.reach).sum() / g.reach.sum(), 'p1': (g.p1 * g.reach).sum() / g.reach.sum(), 'p2': (g.p2 * g.reach).sum() / g.reach.sum()}), include_groups=False)
j = g0.join(g2, lsuffix='_first', rsuffix='_last', how='inner'); j['w'] = j.w_first
j['tv'] = 0.5 * (abs(j.p0_first - j.p0_last) + abs(j.p1_first - j.p1_last) + abs(j.p2_first - j.p2_last))
tw = j.w.sum()
P('Over all (upcard, trump, hand) combinations, weighted by the probability of the hand: mean bid of the first bidder %.4f, of the last bidder %.4f; '
  'mean total-variation distance between their bid distributions %.4f; the last bidder bids strictly lower on average in %.1f%% of hands (weight), strictly higher in %.1f%%, the same (|diff|<0.005) in %.1f%%.\n'
  % ((j.m_first * j.w).sum() / tw, (j.m_last * j.w).sum() / tw, (j.tv * j.w).sum() / tw,
     100 * j.w[j.m_last < j.m_first - 0.005].sum() / tw, 100 * j.w[j.m_last > j.m_first + 0.005].sum() / tw, 100 * j.w[abs(j.m_last - j.m_first) <= 0.005].sum() / tw))
P('Largest differences (by weight x total-variation distance):\n')
P('| upcard | trump | hand | first bidder P(0/1/2) | last bidder P(0/1/2), averaged over earlier bids |'); P('|---|---|---|---|---|')
j['score'] = j.w * j.tv
for (u, t, h0, h1), r in j.sort_values('score', ascending=False).head(10).iterrows():
    P('| %s | %s | %s %s | %.2f / %.2f / %.2f | %.2f / %.2f / %.2f |' % (uname(u), tname(t), cname(h0), cname(h1), r.p0_first, r.p1_first, r.p2_first, r.p0_last, r.p1_last, r.p2_last))

# ---------------- play ----------------
play['own'] = np.where(play.seat == 0, play.b0, np.where(play.seat == 1, play.b1, play.b2))
P('\n## Leader holding one Wizard: probability of leading the Wizard (trick 1 of 2)\n')
P('Rows: own bid; columns: class of the other card. Entries: P(lead W) and, in brackets, the probability mass of the situation.\n')
ld = play[(play.seat == 0) & (((play.h0 == TW) & (play.h1 != TW)) | ((play.h1 == TW) & (play.h0 != TW)))].copy()
ld['other'] = np.where(ld.h0 == TW, ld.h1, ld.h0); ld['pW'] = np.where(ld.h0 == TW, ld.p0, ld.p1)
ld['ocls'] = [eff(o, u, t) for o, u, t in zip(ld.other, ld.u, ld.t)]
cols = ['Ttop', 'T', 'A', 'x', 'J']
P('| own bid | ' + ' | '.join(cols) + ' |'); P('|---|' + '---|' * len(cols))
for b in range(3):
    cells = []
    for c in cols:
        g = ld[(ld.own == b) & (ld.ocls == c)]; w = g.reach.sum()
        cells.append('%.2f (%.4f)' % ((g.pW * g.reach).sum() / w, w) if w > 1e-7 else '-')
    P('| %d | %s |' % (b, ' | '.join(cells)))

P('\n## Followers holding one Wizard and another card, both legal: probability of playing the Wizard\n')
fl = play[(play.seat > 0) & (play.legal == 3) & (((play.h0 == TW) & (play.h1 != TW)) | ((play.h1 == TW) & (play.h0 != TW)))].copy()
fl['pW'] = np.where(fl.h0 == TW, fl.p0, fl.p1)
fl['wiz_out'] = (fl.c0 == TW) | (fl.c1 == TW)
P('| seat | own bid | a Wizard is already in the trick | P(play W) | mass |'); P('|---|---|---|---|---|')
for (s, b, wo), g in fl.groupby(['seat', 'own', 'wiz_out']):
    w = g.reach.sum()
    if w > 1e-7: P('| %d | %d | %s | %.3f | %.5f |' % (s + 1, b, 'yes' if wo else 'no', (g.pW * g.reach).sum() / w, w))

P('\n## Zero bidders: do they shed their stronger card when the trick is already lost?\n')
P('Followers with own bid 0 and two legal cards of different strength (Wizard > trump by rank > other suits by rank > Jester). '
  '"relevant" restricts to information sets where the player\'s own trick count can still depend on the cards of trick 1 in a deal that is reached with positive probability.\n')
z = play[(play.seat > 0) & (play.legal == 3) & (play.own == 0)].copy()
z['s0'] = [strength(a, t) for a, t in zip(z.h0, z.t)]; z['s1'] = [strength(a, t) for a, t in zip(z.h1, z.t)]
z = z[z.s0 != z.s1]; z['pstrong'] = np.where(z.s0 > z.s1, z.p0, z.p1)
z['wiz_out'] = (z.c0 == TW) | (z.c1 == TW)
P('| seat | a Wizard is already in the trick | P(play the stronger card) | mass | same, relevant only | mass |'); P('|---|---|---|---|---|---|')
for (s, wo), g in z.groupby(['seat', 'wiz_out']):
    w = g.reach.sum(); gr = g[g.relp == 1]; wr = gr.reach.sum()
    P('| %d | %s | %.3f | %.5f | %s | %.5f |' % (s + 1, 'yes' if wo else 'no', (g.pstrong * g.reach).sum() / w, w, ('%.3f' % ((gr.pstrong * gr.reach).sum() / wr)) if wr > 0 else '-', wr))

P('\n## Share of properly mixed decisions (reach-weighted)\n')
P('A decision is counted as mixed if its second most likely action has probability >= 0.05. "relevant" = play information sets flagged payoff-relevant on the path (see above); '
  '"not uniform" excludes information sets whose two actions have exactly equal probability (|p0-p1| < 1e-6: the regrets never moved, i.e. the two cards were equivalent along the whole CFR run).\n')
P('| seat | phase | P(decision has >= 2 legal actions) | mixed / all decisions | mixed & relevant | mixed & relevant & not uniform |'); P('|---|---|---|---|---|---|')
pr = np.sort(df[['p0', 'p1', 'p2', 'p3']].values, axis=1); df['second'] = pr[:, -2]; df['top'] = pr[:, -1]
df['nleg'] = [bin(int(x)).count('1') for x in df.legal]
for s in range(3):
    for ph, nm_ in (('N', 'trump naming'), ('B', 'bid'), ('P', 'play')):
        g = df[(df.seat == s) & (df.phase == ph)]
        if not len(g): continue
        tot = g.reach.sum(); ch = g[g.nleg >= 2]; mixd = ch[ch.second >= 0.05]; mr = mixd[mixd.relp == 1]; mru = mr[abs(mr.top - mr.second) > 1e-6]
        P('| %d | %s | %.4f | %.4f | %.4f | %.4f |' % (s + 1, nm_, ch.reach.sum() / tot, mixd.reach.sum() / tot, mr.reach.sum() / tot, mru.reach.sum() / tot))

P('\n## Sure winner while needing no trick\n')
sw = play[(play.own == 0) & ((play.h0 == TW) | (play.h1 == TW))]
P('Probability that a player has bid 0 while holding a Wizard: %.6f (mass of such play information sets).' % sw.reach.sum())
bw = bids[((bids.h0 == TW) | (bids.h1 == TW))]
P('Probability of bidding 0 with a Wizard in hand, by seat: ' + ', '.join('seat %d: %.5f' % (s + 1, (g.p0 * g.reach).sum() / g.reach.sum()) for s, g in bw.groupby('seat')) + '.\n')
if len(sw):
    sw = sw[sw.legal == 3].copy(); sw['pW'] = np.where(sw.h0 == TW, sw.p0, sw.p1); sw['wiz_out'] = (sw.c0 == TW) | (sw.c1 == TW)
    P('| seat | a Wizard is already in the trick | P(play own Wizard) | mass |'); P('|---|---|---|---|')
    for (s, wo), g in sw.groupby(['seat', 'wiz_out']):
        w = g.reach.sum()
        if w > 0: P('| %d | %s | %.3f | %.6f |' % (s + 1, 'yes' if wo else 'no', (g.pW * g.reach).sum() / w, w))

if len(name):
    P('\n## Dealer naming trump after a Wizard upcard\n')
    nm = name.copy(); pr = nm[['p0', 'p1', 'p2', 'p3']].values[:, :NS]
    own = []; frac_own = 0; tot = 0; n2 = 0; f2 = 0
    for (h0, h1, r), p in zip(zip(nm.h0, nm.h1, nm.reach), pr):
        suits = [h // NR for h in (h0, h1) if h < NSU]
        if not suits: continue
        tot += r; frac_own += r * sum(p[s] for s in set(suits))
    P('Probability that the named suit is the suit of one of the dealer\'s own suited cards (hands with at least one suited card): %.4f.\n' % (frac_own / tot))
    two = nm[(nm.h0 < NSU) & (nm.h1 < NSU) & (nm.h0 // NR != nm.h1 // NR)]
    if len(two):
        lo = hi = 0; w = 0
        for h0, h1, r, p in zip(two.h0, two.h1, two.reach, two[['p0', 'p1', 'p2', 'p3']].values):
            a, b = (h0, h1) if h0 % NR <= h1 % NR else (h1, h0)   # a lower rank, b higher rank
            if a % NR == b % NR: continue
            lo += r * p[a // NR]; hi += r * p[b // NR]; w += r
        if w > 0: P('Two suited cards of different suits and ranks: names the suit of the higher-ranked card with probability %.3f, of the lower-ranked card %.3f.\n' % (hi / w, lo / w))
    P('| dealer hand | P(name a) | P(name b) | P(name c) |' + (' P(name d) |' if NS > 3 else '')); P('|---|---|---|---|' + ('---|' if NS > 3 else ''))
    for h0, h1, p in list(zip(nm.h0, nm.h1, pr))[:: max(1, len(nm) // 14)]:
        P('| %s %s | ' % (cname(h0), cname(h1)) + ' | '.join('%.2f' % x for x in p) + ' |')

# ---------------- illustrative information sets ----------------
P('\n## Most frequent properly mixed information sets (two actions >= 5%; play sets only if the choice is payoff-relevant on the equilibrium path)\n')
P('| phase | seat | upcard | trump | hand | earlier bids / all bids | cards already in trick | action probabilities | reach |'); P('|---|---|---|---|---|---|---|---|---|')
def fmt_row(r):
    if r.phase == 'B':
        acts = 'bid0 %.3f, bid1 %.3f, bid2 %.3f' % (r.p0, r.p1, r.p2)
        bb = ','.join(str(int(x)) for x in (r.b0, r.b1) if x >= 0) or '-'
        cc = '-'
    elif r.phase == 'P':
        acts = '%s %.3f, %s %.3f' % (cname(int(r.h0)), r.p0, cname(int(r.h1)), r.p1)
        bb = ','.join(str(int(x)) for x in (r.b0, r.b1, r.b2)); cc = ','.join(cname(int(x)) for x in (r.c0, r.c1) if x >= 0) or '-'
    else:
        acts = ', '.join('%s %.3f' % ('abcd'[s], [r.p0, r.p1, r.p2, r.p3][s]) for s in range(NS)); bb = '-'; cc = '-'
    return '| %s | %d | %s | %s | %s %s | %s | %s | %s | %.5f |' % ({'B': 'bid', 'P': 'play', 'N': 'name'}[r.phase], r.seat + 1, uname(int(r.u)), tname(int(r.t)) if r.phase != 'N' else '?',
            cname(int(r.h0)), cname(int(r.h1)), bb, cc, acts, r.reach)
mx = df[['p0', 'p1', 'p2', 'p3']].max(axis=1)
second = np.sort(df[['p0', 'p1', 'p2', 'p3']].values, axis=1)[:, -2]
mixed = df[(second >= 0.05) & ((df.phase != 'P') | (df.relp == 1))].copy()
for ph in ('B', 'P'):
    for _, r in mixed[mixed.phase == ph].sort_values('reach', ascending=False).head(8).iterrows(): P(fmt_row(r))
out.close()
