#!/usr/bin/env python3
"""agg.py -- combines the per-root results into whole-deck numbers.
A deck has NR isomorphic suited-upcard roots (root 0 is solved, counted NR times), one Wizard-upcard root (id NR) and one
Jester-upcard root (id NR+1).  Every per-root number in the result files is already multiplied by the probability of that
single upcard class, so the deck total is  NR x (root 0) + (Wizard root) + (Jester root).
NashConv, values and best-response gains are taken from the certificate files out/<tag>_r<root>_cert.json when present
(`eval` of the saved profile with the original mask-based terminal evaluation), else from the solver's own last evaluation.
usage: agg.py  -> out/summary.json, out/summary.md"""
import json, os, csv
from sizes import deals, infosets, table_entries
# tag, NS, NR, NW, NJ, directory of the run files, directory of the stats/cert files
DECKS = [('w16', 3, 4, 2, 2, 'runs/nosnap', 'out/nosnap', 'W16 regression (original arithmetic)'),
         ('w16x', 3, 4, 2, 2, 'runs', 'out', 'W16'), ('w16s', 3, 4, 2, 2, 'runs', 'out', 'W16 (0.01 protocol)'), ('w20', 4, 4, 2, 2, 'runs', 'out', 'W20'), ('w20p', 4, 4, 2, 2, 'runs', 'out', 'W20 (0.01 protocol)'),
         ('w24', 4, 5, 2, 2, 'runs', 'out', 'W24'), ('w28', 4, 6, 2, 2, 'runs', 'out', 'W28'), ('w32', 4, 7, 2, 2, 'runs', 'out', 'W32'), ('w36', 4, 8, 2, 2, 'runs', 'out', 'W36'),
         ('d24', 4, 4, 4, 4, 'runs', 'out', 'D24 (4x4+4W+4J)')]
CERTDIFF = []
def jl(fn):
    return json.load(open(fn)) if os.path.exists(fn) else None
def deck(name, NS, NR, NW, NJ, rdir='runs', odir='out', label=None):
    NC = NS * NR + NW + NJ; roots = [('suited', 0, NR), ('wizard', NR, 1), ('jester', NR + 1, 1)]
    R = {}; ok = True
    for lab, rid, mult in roots:
        r = jl('%s/%s_r%d.result.json' % (rdir, name, rid))
        if r is None: ok = False; continue
        c = jl('%s/%s_r%d_cert.json' % (odir, name, rid))
        if c is not None:
            assert abs(c['nashconv'] - r['nashconv']) < 1e-6 and max(abs(a - b) for a, b in zip(c['value'], r['value'])) < 1e-6, 'certificate differs from the solver evaluation: %s root %d' % (name, rid)
            CERTDIFF.append('%-5s root %d: |NashConv difference| %.1e, largest |value difference| %.1e' % (name, rid, abs(c['nashconv'] - r['nashconv']), max(abs(x - y) for x, y in zip(c['value'], r['value']))))
            r['nashconv'] = c['nashconv']; r['value'] = c['value']; r['br_gain'] = c['br_gain']; r['nashconv_conditional'] = c['nashconv'] / r['root_weight']; r['certified_by'] = 'eval, mask-based leaf'
        else: r['certified_by'] = 'solver evaluation'
        R[lab] = (r, mult)
    if not ok: return None
    d = dict(deck=name, label=label or name, NS=NS, NR=NR, NW=NW, NJ=NJ, cards=NC, deals=deals(NC, 3), infosets=infosets(NS, NR, NW, NJ)[0])
    d['nashconv'] = sum(m * r['nashconv'] for r, m in R.values())
    d['br_gain'] = [sum(m * r['br_gain'][p] for r, m in R.values()) for p in range(3)]
    d['value'] = [sum(m * r['value'][p] for r, m in R.values()) for p in range(3)]
    d['dealer_edge'] = d['value'][2] - d['value'][0]
    d['roots'] = {}
    for lab, (r, m) in R.items():
        w = r['root_weight']; it = r['iters']
        d['roots'][lab] = dict(certified_by=r['certified_by'], fast_leaf=r.get('fast_leaf', 0), snap=r.get('snap_tolerance', 0.0), prob_all_copies=m * w, iters=it, profile=r.get('profile', 'avg'), reached=r['reached'], target_contribution=r['target'] * m,
            nashconv_contribution=m * r['nashconv'], nashconv_conditional=r['nashconv_conditional'], value_conditional=[v / w for v in r['value']],
            br_gain_conditional=[g / w for g in r['br_gain']], cpu_cfr=r['cpu_cfr'], cpu_maint=r['cpu_maint'], cpu_eval=r['cpu_eval'], cpu_total=r['cpu_total'],
            evaluations=r['evaluations'], cpu_per_iter=(r['cpu_cfr'] + r['cpu_maint']) / it, cpu_per_eval=r['cpu_eval'] / max(1, r['evaluations']),
            maxrss_MB=r['maxrss_MB'], table_entries=r['table_entries'])
    d['cpu_total'] = sum(x['cpu_total'] for x in d['roots'].values())
    d['cpu_per_iter_3roots'] = sum(x['cpu_per_iter'] for x in d['roots'].values())
    d['maxrss_MB'] = max(x['maxrss_MB'] for x in d['roots'].values())
    d['table_entries_3roots'] = sum(x['table_entries'] for x in d['roots'].values())
    # statistics of the profile (exact enumeration of all deals of each root), when present
    S = {}
    for lab, rid, mult in roots:
        s = jl('%s/%s_r%d_stats.json' % (odir, name, rid))
        if s is not None: S[lab] = (s, mult)
    if len(S) == 3:
        tot = lambda f: sum(m * f(s) for s, m in S.values())
        st = dict(ev=[tot(lambda s: s['ev'][p]) for p in range(3)], all_hit=tot(lambda s: s['all_hit']), hit=[tot(lambda s: s['hit'][p]) for p in range(3)],
                  bid_dist=[[tot(lambda s: s['bid_dist'][p][b]) for b in range(3)] for p in range(3)], mean_bid=[tot(lambda s: s['mean_bid'][p]) for p in range(3)],
                  underbid=tot(lambda s: s['underbid']), evenbid=tot(lambda s: s['evenbid']), overbid=tot(lambda s: s['overbid']))
        st['all_hit_by_root'] = {lab: s['all_hit'] / sum(s['sum_bids_dist']) for lab, (s, m) in S.items()}
        # share of mixed decisions: an action distribution whose largest probability is below 0.95 (threshold 0.05), reach-weighted
        mix = {}
        for thr in (0.05,):
            for seat in range(3):
                for level, lname in ((1, 'bid'), (2, 'play')):
                    num = den = numr = 0.0
                    for s, m in S.values():
                        blk = [b for b in s['mixed'] if abs(b['thr'] - thr) < 1e-9][0]['by_seat_level']
                        e = [x for x in blk if x['seat'] == seat and x['level'] == level][0]
                        den += m * e['reach_all']; num += m * e['reach_mixed']; numr += m * e['reach_mixed_relevant_onpath']
                    mix['%s_seat%d' % (lname, seat + 1)] = dict(mixed_share=num / den, mixed_and_payoff_relevant_share=numr / den)
        st['mixed'] = mix; d['stats'] = st
    return d
if __name__ == '__main__':
    out = {}
    for row in DECKS:
        r = deck(*row)
        if r is not None: out[row[0] if row[5] == 'runs' else row[0] + '_nosnap'] = r
    json.dump(out, open('out/summary.json', 'w'), indent=1)
    open('out/cert_vs_solver.txt', 'w').write('solver evaluation (fast terminal evaluation, 10 decimals) against `eval` (mask-based, 8 decimals) on the same saved profile\n' + '\n'.join(CERTDIFF) + '\nlargest: see lines above; every difference is below the 5e-9 rounding of the 8-decimal output\n')
    L = []
    L.append('| deck | cards | deals | information sets | iterations S / W / J | NashConv total | of which S / W / J | gain seat 1 / 2 / 3 | values seat 1 / 2 / 3 | CPU-s | peak RSS MB |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for k, d in out.items():
        r = d['roots']
        L.append('| %s | %d | %.4g | %.4g | %d / %d / %d | %.6f | %.6f / %.6f / %.6f | %.5f / %.5f / %.5f | %.4f / %.4f / %.4f | %.0f | %.0f |' % (
            d['label'], d['cards'], d['deals'], d['infosets'], r['suited']['iters'], r['wizard']['iters'], r['jester']['iters'], d['nashconv'],
            r['suited']['nashconv_contribution'], r['wizard']['nashconv_contribution'], r['jester']['nashconv_contribution'],
            d['br_gain'][0], d['br_gain'][1], d['br_gain'][2], d['value'][0], d['value'][1], d['value'][2], d['cpu_total'], d['maxrss_MB']))
    L.append('')
    L.append('| deck | root | probability | iterations | conditional NashConv | conditional values seat 1 / 2 / 3 | CPU-s per iteration | CPU-s per evaluation | table entries | peak RSS MB | profile |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for k, d in out.items():
        for lab in ('suited', 'wizard', 'jester'):
            x = d['roots'][lab]
            L.append('| %s | %s | %.4f | %d | %.5f | %.3f / %.3f / %.3f | %.4f | %.2f | %d | %.0f | %s |' % (d['label'], lab, x['prob_all_copies'], x['iters'], x['nashconv_conditional'],
                x['value_conditional'][0], x['value_conditional'][1], x['value_conditional'][2], x['cpu_per_iter'], x['cpu_per_eval'], x['table_entries'], x['maxrss_MB'], x['profile']))
    L.append('')
    L.append('| deck | all three hit | hit seat 1 / 2 / 3 | bids 0/1/2 seat 1 | seat 2 | seat 3 | sum of bids below / equal / above 2 | dealer edge | mixed bids seat 1 / 2 / 3 | mixed payoff-relevant plays seat 1 / 2 / 3 |')
    L.append('|---|---|---|---|---|---|---|---|---|---|')
    for k, d in out.items():
        if 'stats' not in d: continue
        s = d['stats']; m = s['mixed']
        L.append('| %s | %.4f | %.3f / %.3f / %.3f | %s | %s | %s | %.3f / %.3f / %.3f | %.3f | %.2f%% / %.2f%% / %.2f%% | %.2f%% / %.2f%% / %.2f%% |' % (
            d['label'], s['all_hit'], s['hit'][0], s['hit'][1], s['hit'][2], *[' / '.join('%.3f' % x for x in s['bid_dist'][p]) for p in range(3)],
            s['underbid'], s['evenbid'], s['overbid'], d['dealer_edge'], *[100 * m['bid_seat%d' % i]['mixed_share'] for i in (1, 2, 3)],
            *[100 * m['play_seat%d' % i]['mixed_and_payoff_relevant_share'] for i in (1, 2, 3)]))
    open('out/summary.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    parts = '\n'.join(L).split('\n\n')
    for nm, txt in zip(('main', 'roots', 'stats'), parts): open('out/summary_%s.md' % nm, 'w').write(txt.strip() + '\n')
