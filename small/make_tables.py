#!/usr/bin/env python3
"""Print the result tables (markdown, to stdout) from the JSON outputs in out/.  usage: make_tables.py tag [tag ...]"""
import json, sys, os
def L(f): return json.load(open(f))
for tag in sys.argv[1:]:
    print('\n### %s\n' % tag)
    eq = L('out/%s_eq_eval.json' % tag)
    print('equilibrium profile: NashConv %.6f, values %s, BR gains %s' % (eq['nashconv'], ' / '.join('%.4f' % v for v in eq['value']), ' / '.join('%.5f' % v for v in eq['br_gain'])))
    print('\n| strategy (all three seats) | NashConv | BR gain seat 1 / 2 / 3 | own value seat 1 / 2 / 3 | bid-only BR gain 1 / 2 / 3 | play-only BR gain 1 / 2 / 3 |'); print('|---|---|---|---|---|---|')
    for b in ('random', 'myopic', 'pimc', 'pimcb', 'eq'):
        f = 'out/%s_%s_eval.json' % (tag, b)
        if not os.path.exists(f): continue
        d = L(f); fm = lambda k, n=2: ' / '.join(('%%.%df' % n) % v for v in d[k])
        name = {'random': 'RANDOM', 'myopic': 'MYOPIC-H', 'pimc': 'PIMC', 'pimcb': 'PIMC-B (bid-weighted)', 'eq': 'CFR profile'}[b]
        n = 5 if b == 'eq' else 2
        print('| %s | %.*f | %s | %s | %s | %s |' % (name, 5 if b == 'eq' else 2, d['nashconv'], fm('br_gain', n), fm('value'), fm('br_gain_bidonly', n), fm('br_gain_playonly', n)))
    print('\n| baseline B | seat s | B at seat s among 2 equilibrium players: score of B (equilibrium player in that seat) | change for the two equilibrium players | equilibrium player at seat s among 2 B players (B in that seat; best response) |'); print('|---|---|---|---|---|')
    for b in ('random', 'myopic', 'pimc', 'pimcb'):
        f = 'out/%s_%s_cross.json' % (tag, b)
        if not os.path.exists(f): continue
        c = L(f); ev = L('out/%s_%s_eval.json' % (tag, b))
        for s in range(3):
            v = c['oneB_amongA'][s]['values']; others = [v[p] - c['allA'][p] for p in range(3) if p != s]
            w = c['oneA_amongB'][s]['values']
            print('| %s | %d | %.2f (%.2f) | %s | %.2f (%.2f; %.2f) |' % ({'random': 'RANDOM', 'myopic': 'MYOPIC-H', 'pimc': 'PIMC', 'pimcb': 'PIMC-B'}[b], s + 1, v[s], c['allA'][s], ' / '.join('%+.2f' % x for x in others), w[s], c['allB'][s], ev['br_value'][s]))
    inf = L('out/%s_infer.json' % tag)
    print('\n| seat | equilibrium value | BR ignoring other bids everywhere (loss) | ignoring them only when bidding (loss) | ignoring them only when playing (loss) |'); print('|---|---|---|---|---|')
    for r in inf['rows']:
        print('| %d | %.3f | %.3f (%.3f) | %.3f (%.3f) | %.3f (%.3f) |' % (r['seat'] + 1, r['value'], r['br_ignore_bids_all'], r['value'] - r['br_ignore_bids_all'],
              r['br_ignore_bids_when_bidding'], r['value'] - r['br_ignore_bids_when_bidding'], r['br_ignore_bids_when_playing'], r['value'] - r['br_ignore_bids_when_playing']))
    print('\n| profile | E[score] seat 1 / 2 / 3 | bid dist seat 1 (0/1/2) | seat 2 | seat 3 | P(sum bids < r / = r / > r) | P(all three hit) | hit rate seat 1 / 2 / 3 |'); print('|---|---|---|---|---|---|---|---|')
    for b in ('eq', 'pimcb', 'pimc', 'myopic', 'random'):
        f = 'out/%s_%s_stats.json' % (tag, b)
        if not os.path.exists(f): continue
        d = L(f); bd = d['bid_dist']
        print('| %s | %s | %s | %s | %s | %.3f / %.3f / %.3f | %.3f | %s |' % ({'random': 'RANDOM', 'myopic': 'MYOPIC-H', 'pimc': 'PIMC', 'pimcb': 'PIMC-B', 'eq': 'CFR profile'}[b], ' / '.join('%.2f' % v for v in d['ev']),
              ' / '.join('%.3f' % v for v in bd[0]), ' / '.join('%.3f' % v for v in bd[1]), ' / '.join('%.3f' % v for v in bd[2]), d['underbid'], d['evenbid'], d['overbid'], d['all_hit'], ' / '.join('%.3f' % v for v in d['hit'])))
    d = L('out/%s_eq_stats.json' % tag)
    print('\nCFR profile: sum-of-bids distribution (0..%d): %s; number of players hitting (0..3): %s; mean bids %s' % (len(d['sum_bids_dist']) - 1, ' '.join('%.4f' % v for v in d['sum_bids_dist']), ' '.join('%.4f' % v for v in d['nhit_dist']), ' / '.join('%.3f' % v for v in d['mean_bid'])))
    print('by upcard: ' + '; '.join('u=%d p=%.3f ev=%s' % (r['u'], r['prob'], '/'.join('%.2f' % v for v in r['ev'])) for r in d['by_upcard']))
    for b in ('myopic', 'pimc', 'pimcb'):
        f = 'out/%s_%s_agree.json' % (tag, b)
        if os.path.exists(f):
            a = L(f); print('agreement of the CFR profile with %s (reach-weighted prob. of the same action, decisions with >=2 legal actions; level 0 naming, 1 bid, 2 play; in brackets: play decisions payoff-relevant on path): ' % b.upper()
                            + '; '.join('seat %d L%d %.3f (%.3f)' % (r['seat'] + 1, r['level'], r['agreement'], r['agreement_relevant_onpath']) for r in a['rows']))
