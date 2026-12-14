#!/usr/bin/env python3
"""Build out/tables.txt and out/summary.json from the result files in out/.  No computation beyond sums and ranges."""
import json, os, glob
O = 'out'
def load(fn):
    p = os.path.join(O, fn)
    return json.load(open(p)) if os.path.exists(p) else None
def f(x, d=4): return ('%.' + str(d) + 'f') % x
def tri(v, d=4): return ' / '.join(f(x, d) for x in v)
def pct(x): return '%.1f%%' % (100 * x)
L = []; S = {}
GAMES = [('M9', 'm9', [1, 2, 3]), ('M12', 'm12', [1, 2, 3, 4]), ('W11', 'w11', [2]), ('D10', 'd10', [2, 3])]
RUNS = ['A', 'B', 'C']
STD = [('A', 'A', 'linear CFR, uniform start'), ('B', 'B', 'linear CFR with quadratic averaging, uniform start'), ('C', 'C', 'linear CFR, random start (seed 2)')]
# (label, file suffix, description) of the three profiles used per game and round; EXTRA = further certified runs listed only
SEL = {('m9', 3): [('A', 'F', 'quadratic averaging, uniform start, best of checkpoints every 20 iterations'), ('B', 'D', 'quadratic averaging, random start (seed 2), best of checkpoints every 25'), ('C', 'E', 'averaging weight t^4, random start (seed 3), best of checkpoints every 25')]}
EXTRA = {('m9', 3): [('X1', 'A', 'linear CFR, uniform start, last iterate average'), ('X2', 'B', 'quadratic averaging, uniform start, last iterate average'), ('X3', 'C', 'linear CFR, random start (seed 2)')]}
def sel(g, r): return SEL.get((g, r), STD)
_load = load
def load(fn):
    # map 'm9r3_A.json' (label) to the file of that label
    import re
    m = re.match(r'([a-z0-9]+)r(\d)_([A-Z])\.json$', fn)
    if m:
        g, r, lab = m.group(1), int(m.group(2)), m.group(3)
        for l, suf, _ in sel(g, r):
            if l == lab: return _load('%sr%d_%s.json' % (g, r, suf))
        return None
    return _load(fn)

L.append('## Certificates\n')
L.append('| game | round | run | iterations | threshold | NashConv | gain seat 1 / 2 / 3 | value seat 1 / 2 / 3 | NashConv of raw average | solve CPU-s |')
L.append('|---|---|---|---|---|---|---|---|---|---|')
for G, g, rounds in GAMES:
    for r in rounds:
        for run in RUNS:
            d = load('%sr%d_%s.json' % (g, r, run))
            if not d: continue
            S['%sr%d_%s' % (g, r, run)] = d
            L.append('| %s | %d%s | %s | %d | %g | %.6f | %s | %s | %.6f | %.0f |' % (G, r, ' (last, no trump)' if d['last'] else '', run, d['iters'], d['threshold'], d['nashconv'],
                     ' / '.join('%.6f' % x for x in d['gain']), tri(d['value']), d['raw_average']['nashconv'], d['solve_cpu_s']))
for (g, r), ex in EXTRA.items():
    for lab, suf, desc in ex:
        d = _load('%sr%d_%s.json' % (g, r, suf))
        if not d: continue
        S['%sr%d_%s' % (g, r, lab)] = d
        L.append('| %s | %d%s | %s | %d of %d | %g | %.6f | %s | %s | %.6f | %.0f |' % (g.upper(), r, ' (last, no trump)' if d['last'] else '', lab, d['iters'], d.get('iters_run', d['iters']), d['threshold'], d['nashconv'],
                 ' / '.join('%.6f' % x for x in d['gain']), tri(d['value']), d['raw_average']['nashconv'], d['solve_cpu_s']))
L.append('')
for G, g, rounds in GAMES:
    for r in rounds:
        if _load('%sr%d_%s.json' % (g, r, sel(g, r)[0][1])):
            L.append('Runs for %s round %d: ' % (G, r) + '; '.join('%s = %s (file out/%sr%d_%s.json)' % (l, dsc, g, r, suf) for l, suf, dsc in sel(g, r)) + '.')
L.append('')

L.append('## Structure of the certified profiles (run A)\n')
L.append('| game | round | all three make bid | bids sum below / equal / above tricks | made bid, seat 1 / 2 / 3 | mixed decisions (all) | mixed bids, seat 1 / 2 / 3 | mixed plays, seat 1 / 2 / 3 | mixed plays where the cards differ in value | plays where all legal cards have equal value |')
L.append('|---|---|---|---|---|---|---|---|---|---|')
for G, g, rounds in GAMES:
    for r in rounds:
        d = load('%sr%d_A.json' % (g, r))
        if not d: continue
        mp = tri([100 * x for x in d['mixed_play']], 1) + ' %' if 'mixed_play' in d else 'none'
        mg = tri([100 * x for x in d['mixed_play_gap']], 1) + ' %' if 'mixed_play_gap' in d else 'none'
        ind = tri([100 * x for x in d['indiff_play']], 1) + ' %' if 'indiff_play' in d else 'none'
        L.append('| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (G, r, pct(d['all_hit']), ' / '.join(pct(d[k]) for k in ('sum_lt', 'sum_eq', 'sum_gt')),
                 ' / '.join(pct(x) for x in d['hit']), pct(d['mixed_all']), tri([100 * x for x in d['mixed_bid']], 2) + ' %', mp, mg, ind))
L.append('')
L.append('| game | round | bid distribution seat 1 (0, 1, 2, ...) | seat 2 | seat 3 (dealer) |')
L.append('|---|---|---|---|---|')
for G, g, rounds in GAMES:
    for r in rounds:
        d = load('%sr%d_A.json' % (g, r))
        if not d: continue
        L.append('| %s | %d | %s |' % (G, r, ' | '.join(' / '.join('%.3f' % x for x in bd) for bd in d['bid_dist'])))
L.append('')

L.append('## Multiplicity: three runs per round\n')
L.append('| game | round | NashConv A / B / C | value seat 1, A / B / C | value seat 2 | value seat 3 | range seat 1 / 2 / 3 | largest NashConv | all three make bid, A / B / C |')
L.append('|---|---|---|---|---|---|---|---|---|')
ranges = {}
for G, g, rounds in GAMES:
    for r in rounds:
        ds = [load('%sr%d_%s.json' % (g, r, run)) for run in RUNS]
        if not all(ds): continue
        rg = [max(d['value'][s] for d in ds) - min(d['value'][s] for d in ds) for s in range(3)]
        ranges[(g, r)] = rg
        L.append('| %s | %d | %s | %s | %s | %s | %s | %.6f | %s |' % (G, r, ' / '.join('%.6f' % d['nashconv'] for d in ds),
                 *[' / '.join('%.4f' % d['value'][s] for d in ds) for s in range(3)], tri(rg), max(d['nashconv'] for d in ds), ' / '.join(pct(d['all_hit']) for d in ds)))
L.append('')

L.append('## Complete game: expected total score by starting position\n')
SEATS = {3: [[2, 1, 0], [0, 2, 1], [1, 0, 2]], 4: [[2, 1, 0, 2], [0, 2, 1, 0], [1, 0, 2, 1]], 2: [[2, 1], [0, 2], [1, 0]]}
POS = ['deals round 1', 'left of the first dealer (bids first in round 1)', 'right of the first dealer']
for G, g, rounds in GAMES[:2]:
    have = [r for r in rounds if all(load('%sr%d_%s.json' % (g, r, run)) for run in RUNS)]
    if not have: continue
    nr = len(have); seats = SEATS[nr]
    L.append('**%s, rounds %s%s.**\n' % (G, ', '.join(map(str, have)), '' if nr == len(rounds) else ' ONLY (rounds %s have no certified profile; this is not the complete game)' % ', '.join(str(r) for r in rounds if r not in have)))
    L.append('| starting position | seats in rounds %s | total, runs A | runs B | runs C | range over A, B, C | largest spread over all 27 combinations of runs |' % ', '.join(map(str, have)))
    L.append('|---|---|---|---|---|---|---|')
    tot = {}
    for p in range(3):
        t = []
        for run in RUNS:
            t.append(sum(load('%sr%d_%s.json' % (g, r, run))['value'][seats[p][k]] for k, r in enumerate(have)))
        tot[p] = t
        sp = sum(ranges[(g, r)][seats[p][k]] for k, r in enumerate(have))
        L.append('| %s | %s | %.4f | %.4f | %.4f | %.4f | %.4f |' % (POS[p], ', '.join(str(seats[p][k] + 1) for k in range(nr)), t[0], t[1], t[2], max(t) - min(t), sp))
    S['%s_totals' % g] = tot
    L.append('')
    L.append('Sum of the three totals (points per game, all players): A %.4f, B %.4f, C %.4f. Sum of NashConv over rounds: A %.6f, B %.6f, C %.6f.\n' % (
        *[sum(tot[p][i] for p in range(3)) for i in range(3)], *[sum(load('%sr%d_%s.json' % (g, r, run))['nashconv'] for r in have) for run in RUNS]))

L.append('## Exact exploitability of simple strategies (all three seats use the strategy)\n')
L.append('| game | round | hand size | strategy | NashConv | gain seat 1 / 2 / 3 | own value seat 1 / 2 / 3 | gain from bid-only deviations | all three make bid | bids sum below / equal / above |')
L.append('|---|---|---|---|---|---|---|---|---|---|')
NAMES = {'uni': 'uniform random', 'heu': 'static heuristic', 'pimc': 'open-hand search', 'pimcb': 'open-hand search, bid-weighted'}
for G, g, rounds in GAMES:
    for r in ([1] if g in ('w11', 'd10') else []) + rounds:
        for b in ['uni', 'heu', 'pimc', 'pimcb']:
            d = load('%sr%d_base_%s.json' % (g, r, b))
            if not d: continue
            S['%sr%d_base_%s' % (g, r, b)] = d
            bo = tri(d['gain_bid_only'], 2)
            if os.path.exists(os.path.join(O, '%sr%d_base_%s.nobid' % (g, r, b))): bo = 'not run'
            ah = pct(d['all_hit']) if 'all_hit' in d else 'not run'
            sm = ' / '.join(pct(d[k]) for k in ('sum_lt', 'sum_eq', 'sum_gt')) if 'sum_lt' in d else 'not run'
            L.append('| %s | %d%s | %d | %s | %.4f | %s | %s | %s | %s | %s |' % (G, r, ' (last)' if d['last'] else '', r, NAMES[b], d['nashconv'], tri(d['gain'], 2), tri(d['value'], 2), bo, ah, sm))
        d = load('%sr%d_A.json' % (g, r))
        if d: L.append('| %s | %d%s | %d | certified profile (run A) | %.6f | %s | %s | | %s | %s |' % (G, r, ' (last)' if d['last'] else '', r, d['nashconv'], ' / '.join('%.5f' % x for x in d['gain']), tri(d['value'], 2), pct(d['all_hit']),
                       ' / '.join(pct(d[k]) for k in ('sum_lt', 'sum_eq', 'sum_gt'))))
L.append('')

L.append('## Play patterns in the certified profiles (run A)\n')
L.append('Each cell: probability per round that the decision arises (summed over seats), then the frequency of the play.\n')
L.append('| game | round | trick | leader holds a Wizard and another card, needs tricks: leads the Wizard | not leading, holds a Wizard and another card, needs tricks: plays the Wizard | last to play, can win or lose the trick, needs no trick: wins | needs every remaining trick: wins | needs some but not all remaining tricks: wins |')
L.append('|---|---|---|---|---|---|---|---|')
def cell(x): return 'never arises' if x[0] <= 0 else '%.4f, %s' % (x[0], pct(x[1]))
for G, g, rounds in GAMES:
    for r in rounds:
        d = load('%sr%d_A.json' % (g, r))
        if not d or 'lead_wizard_need_pos' not in d: continue
        for t in range(r - 1):
            L.append('| %s | %d | %d | %s | %s | %s | %s | %s |' % (G, r, t + 1, cell(d['lead_wizard_need_pos'][t]), cell(d['follow_wizard_need_pos'][t]), cell(d['last_take_need0'][t]), cell(d['last_take_need_all'][t]), cell(d['last_take_need_some'][t])))
L.append('')
open(os.path.join(O, 'tables.txt'), 'w').write('\n'.join(L) + '\n')
json.dump(S, open(os.path.join(O, 'summary.json'), 'w'), indent=1)
print('\n'.join(L))
