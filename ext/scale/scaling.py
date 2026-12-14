#!/usr/bin/env python3
"""scaling.py -- scaling law of the hand-size-two solver with deck size, and the extrapolation to the 60-card deck.
Inputs: out/summary.json (agg.py), runs/<tag>_r<root>.log.csv (evaluation logs), runs/time_*.result.json (timing-only runs),
sizes.py.  Output: out/scaling.json, out/scaling.md.
Protocol for "iterations to NashConv 0.01": contribution targets 0.003 (all suited-upcard roots together), 0.006 (Wizard-upcard
root), 0.001 (Jester-upcard root); the count is the first logged evaluation at or below the target."""
import json, os, csv, math, glob
import numpy as np
from sizes import deals, infosets, table_entries
S = json.load(open('out/summary.json'))
FAM = [('w20', 'w20p', 4, 4), ('w24', 'w24', 4, 5), ('w28', 'w28', 4, 6), ('w32', 'w32', 4, 7), ('w36', 'w36', 4, 8)]   # (deck, tag with fine evaluation log, NS, NR), 2 Wizards + 2 Jesters
OTHER = [('w16', 'w16s', 3, 4, 2, 2), ('d24', 'd24', 4, 4, 4, 4)]
def first_below(tag, root, target, use_cur=True):
    fn = 'runs/%s_r%d.log.csv' % (tag, root)
    if not os.path.exists(fn): return None
    for row in csv.DictReader(open(fn)):
        nc = float(row['nc_avg']); cur = float(row.get('nc_cur', -1) or -1)
        if not use_cur and 0 <= cur <= target: return None      # the run stopped on the current strategy; the average was not evaluated there
        if nc <= target or (use_cur and 0 <= cur <= target): return int(row['iter'])
    return None
def best_tag(tag, root):   # runs tagged <deck>c repeat the suited and Jester roots with the current strategy evaluated as well
    c = {'w20p': 'w20c', 'w24': 'w24c', 'w16s': 'w16c', 'w28': 'w28c'}.get(tag)
    return c if c and os.path.exists('runs/%s_r%d.log.csv' % (c, root)) else tag
def fit(xs, ys):
    lx, ly = np.log(np.array(xs, float)), np.log(np.array(ys, float)); p, a = np.polyfit(lx, ly, 1)
    res = ly - (a + p * lx); n = len(xs); se = float(np.sqrt((res ** 2).sum() / max(1, n - 2) / ((lx - lx.mean()) ** 2).sum())) if n > 2 else float('nan')
    return dict(exponent=float(p), prefactor=float(math.exp(a)), exponent_se=se, max_rel_residual=float(np.abs(np.exp(res) - 1).max()), n=n)
out = dict(protocol='targets 0.003 / 0.006 / 0.001 (suited roots together / Wizard root / Jester root)', decks={})
rows = []
for deck, tag, NS, NR, NW, NJ in [(d, t, ns, nr, 2, 2) for d, t, ns, nr in FAM] + OTHER:
    if deck not in S and tag not in S: continue
    D = S.get(tag, S.get(deck)); NC = NS * NR + NW + NJ
    it = dict(suited=first_below(best_tag(tag, 0), 0, 0.003 / NR), wizard=first_below(tag, NR, 0.006), jester=first_below(best_tag(tag, NR + 1), NR + 1, 0.001))
    it_avg = dict(suited=first_below(tag, 0, 0.003 / NR, False), wizard=first_below(tag, NR, 0.006, False), jester=first_below(tag, NR + 1, 0.001, False))
    c = {k: D['roots'][k]['cpu_per_iter'] for k in ('suited', 'wizard', 'jester')}
    ev = {k: D['roots'][k]['cpu_per_eval'] for k in ('suited', 'wizard', 'jester')}
    cpu01 = sum(it[k] * c[k] for k in c) if all(it.values()) else None
    r = dict(deck=deck, tag=tag, cards=NC, deals=deals(NC, 3), infosets=infosets(NS, NR, NW, NJ)[0], iters_to_0p01=it, iters_to_0p01_average_strategy_only=it_avg, cpu_per_iter=c, cpu_per_eval=ev,
             cpu_to_0p01_without_evaluations=cpu01, table_entries={k: D['roots'][k]['table_entries'] for k in c}, maxrss_MB={k: D['roots'][k]['maxrss_MB'] for k in c})
    out['decks'][deck] = r; rows.append(r)
# timing-only runs of the suited root (10 iterations, no evaluation), both terminal evaluations
T = {}
for fn in sorted(glob.glob('runs/time_*.result.json')):
    j = json.load(open(fn)); key = (j['cards'], j['fast_leaf']); T[key] = dict(cpu_per_iter=(j['cpu_cfr'] + j['cpu_maint']) / j['iters'], cpu_cfr_per_iter=j['cpu_cfr'] / j['iters'], maxrss_MB=j['maxrss_MB'], entries=j['table_entries'], iters=j['iters'])
out['timing_suited_root'] = {'%d_fast%d' % k: v for k, v in sorted(T.items())}
fam = [r for r in rows if r['deck'] in ('w20', 'w24', 'w28', 'w32', 'w36')]
fits = {}
if len(fam) >= 3:
    xs = [r['cards'] for r in fam]
    for k in ('suited', 'wizard', 'jester'):
        fits['cpu_per_iter_%s_vs_cards' % k] = fit(xs, [r['cpu_per_iter'][k] for r in fam])
    tot = [sum(r['cpu_per_iter'].values()) for r in fam]
    fits['cpu_per_iter_3roots_vs_cards'] = fit(xs, tot)
    fits['cpu_per_iter_3roots_vs_deals'] = fit([r['deals'] for r in fam], tot)
    fits['cpu_per_iter_3roots_vs_infosets'] = fit([r['infosets'] for r in fam], tot)
    fits['cpu_per_eval_3roots_vs_cards'] = fit(xs, [sum(r['cpu_per_eval'].values()) for r in fam])
    if all(all(r['iters_to_0p01'].values()) for r in fam):
        for k in ('suited', 'wizard', 'jester'):
            fits['iters_to_0p01_%s_vs_cards' % k] = fit(xs, [r['iters_to_0p01'][k] for r in fam])
        fits['cpu_to_0p01_vs_cards'] = fit(xs, [r['cpu_to_0p01_without_evaluations'] for r in fam])
for f in (0, 1):
    pts = sorted((c, v['cpu_per_iter']) for (c, fl), v in T.items() if fl == f and c >= 20)
    if len(pts) >= 3: fits['timing_suited_root_fast%d_vs_cards' % f] = fit([p[0] for p in pts], [p[1] for p in pts])
    pts2 = sorted((c, v['cpu_cfr_per_iter']) for (c, fl), v in T.items() if fl == f and c >= 20)
    if len(pts2) >= 3: fits['timing_suited_root_fast%d_traversal_only_vs_cards' % f] = fit([p[0] for p in pts2], [p[1] for p in pts2])
out['fits'] = fits
# measured memory per table entry (peak RSS / entries of the largest root solved)
mem = []
for r in rows:
    for k in ('wizard',):
        mem.append((r['deck'], r['table_entries'][k], r['maxrss_MB'][k], r['maxrss_MB'][k] * 1048576.0 / r['table_entries'][k]))
out['memory_bytes_per_entry_wizard_root'] = {m[0]: m[3] for m in mem}
# ---- extrapolation to the real deck (4 x 13 + 4 Wizards + 4 Jesters, 60 cards), three players
ex = {}
te, _ = table_entries(4, 13, 4, 4)
ex['table_entries'] = te
ex['memory_GB_by_root_26_bytes_per_entry'] = {k: v * 26.0 / 1e9 for k, v in te.items()}
ex['memory_GB_wizard_root_if_single_precision_14_bytes'] = te['wizard'] * 14.0 / 1e9
tf = fits.get('timing_suited_root_fast1_vs_cards'); solved = [r for r in fam if all(r['iters_to_0p01'].values())]
if tf and solved:
    big = solved[-1]; nmax = max(c for (c, fl) in T if fl == 1)
    rW = big['cpu_per_iter']['wizard'] / big['cpu_per_iter']['suited']; rJ = big['cpu_per_iter']['jester'] / big['cpu_per_iter']['suited']
    def c1(n, dp=0.0): return tf['prefactor'] * n ** tf['exponent'] * (n / float(nmax)) ** dp     # exponent changed by dp, pivot at the largest size timed
    ex['model'] = dict(cost_per_iteration_one_branch_root='a * cards^p fitted on the timing-only runs of the suited root with the fast terminal evaluation', a=tf['prefactor'], p=tf['exponent'], p_se=tf['exponent_se'],
                       largest_deck_timed=nmax, wizard_over_suited=rW, jester_over_suited=rJ, ratios_from=big['deck'])
    it = big['iters_to_0p01']; ex['iterations_central'] = dict(it, source=big['deck'])
    itmax = {k: max(r['iters_to_0p01'][k] for r in solved) for k in it}; ex['iterations_largest_seen'] = itmax
    ov = float(np.mean([S[r['tag']]['cpu_total'] / max(1e-9, sum(S[r['tag']]['roots'][k]['cpu_cfr'] + S[r['tag']]['roots'][k]['cpu_maint'] for k in it)) for r in solved]))
    ex['evaluation_overhead_factor_measured'] = ov
    def total(dp, its, extra=1.0): return c1(60.0, dp) * (its['suited'] + rW * its['wizard'] + rJ * its['jester']) * ov * extra
    cen = total(0.0, it); lo = total(-2 * tf['exponent_se'], {k: 0.5 * it[k] for k in it}); hi = total(2 * tf['exponent_se'], {k: 3.0 * itmax[k] for k in it}, 2.0)
    ex['cpu_seconds_per_iteration_60_cards'] = dict(suited_root=c1(60.0), wizard_root=rW * c1(60.0), jester_root=rJ * c1(60.0), three_roots=(1 + rW + rJ) * c1(60.0))
    ex['core_hours_to_nashconv_0p01'] = dict(central=cen / 3600, low=lo / 3600, high=hi / 3600)
    ex['core_days_to_nashconv_0p01'] = dict(central=cen / 86400, low=lo / 86400, high=hi / 86400)
    ex['core_hours_pessimistic_case'] = dict(value=total(0.0, dict(suited=780, wizard=450, jester=1200), 2.0) / 3600, iterations=dict(suited=780, wizard=450, jester=1200),
        note='three times the worst count seen on any deck under any protocol (260 suited root on the average strategy, W24; 150 Wizard root, W20 to 0.001; 400 Jester root, D24, target not met), times 2')
    w20r = S['w20']['roots']; ex['core_hours_with_the_iteration_counts_of_w20_to_0p001'] = total(0.0, {k: w20r[k]['iters'] for k in ('suited', 'wizard', 'jester')}) / 3600
    ex['range_definition'] = 'central: fitted cost, iteration counts of the largest solved deck, measured evaluation overhead. low: exponent minus 2 s.e. and half the iterations. high: exponent plus 2 s.e., three times the largest iteration count seen on any solved deck, and a further factor 2 for the denser special cards and for sizes never run.'
    tm = fits.get('timing_suited_root_fast0_vs_cards')
    if tm: ex['with_the_original_mask_based_evaluation'] = dict(exponent=tm['exponent'], cpu_seconds_per_iteration_three_roots_60_cards=(1 + rW + rJ) * tm['prefactor'] * 60.0 ** tm['exponent'], note='ratio W/S and J/S taken from the fast runs')
    # four players, back of the envelope
    te4, _ = table_entries(4, 13, 4, 4, 4)
    ex['four_players_back_of_envelope'] = dict(table_entries_wizard_root=te4['wizard'], memory_TB_wizard_root=te4['wizard'] * 26.0 / 1e12, memory_ratio_to_three_players=te4['wizard'] / float(te['wizard']),
        cpu_ratio_per_iteration_low=3 * 56 * 4 / 3.0, cpu_ratio_per_iteration_high=3 * 56 * 4 / 3.0 * 55,
        note='per iteration: 81 bid sequences instead of 27 (x3), one more public card in trick 1 (x56), four traversals instead of three (x4/3); the terminal evaluation over three opponents costs between the same and 55 times more per own card, depending on whether it factorises')
out['extrapolation_60_cards_3_players'] = ex
json.dump(out, open('out/scaling.json', 'w'), indent=1)
L = ['| deck | cards | deals | information sets | iterations to 0.01 (better of average and current strategy): S / W / J | CPU-s per iteration: S / W / J | sum | CPU-s per evaluation: S / W / J | CPU-s to 0.01 (iterations only) | table entries, Wizard root | peak RSS MB, Wizard root |', '|---|---|---|---|---|---|---|---|---|---|---|']
for r in sorted(rows, key=lambda r: (r['cards'], r['deck'])):
    it = {k: (v if v is not None else 'not reached') for k, v in r['iters_to_0p01'].items()}; c = r['cpu_per_iter']; e = r['cpu_per_eval']
    L.append('| %s | %d | %.4g | %.4g | %s / %s / %s | %.4f / %.4f / %.4f | %.4f | %.2f / %.2f / %.2f | %s | %d | %.0f |' % (r['deck'].upper(), r['cards'], r['deals'], r['infosets'], it['suited'], it['wizard'], it['jester'],
        c['suited'], c['wizard'], c['jester'], sum(c.values()), e['suited'], e['wizard'], e['jester'], ('%.0f' % r['cpu_to_0p01_without_evaluations']) if r['cpu_to_0p01_without_evaluations'] else '-', r['table_entries']['wizard'], r['maxrss_MB']['wizard']))
L += ['', '| fit (power law y = a x^p, least squares in logs) | p | s.e. of p | a | largest relative residual | points |', '|---|---|---|---|---|---|']
for k, f in fits.items(): L.append('| %s | %.2f | %.2f | %.3g | %.0f%% | %d |' % (k, f['exponent'], f['exponent_se'], f['prefactor'], 100 * f['max_rel_residual'], f['n']))
L += ['', '| timing-only run, suited root | cards | terminal evaluation | CPU-s per iteration | of which traversal | peak RSS MB |', '|---|---|---|---|---|---|']
for (c, fl), v in sorted(T.items()): L.append('| %d iterations | %d | %s | %.4f | %.4f | %.0f |' % (v['iters'], c, 'fast' if fl else 'mask-based', v['cpu_per_iter'], v['cpu_cfr_per_iter'], v['maxrss_MB']))
open('out/scaling.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L)); print(json.dumps(ex, indent=1))
