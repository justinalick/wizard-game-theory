#!/usr/bin/env python3
"""Collect the headline numbers into out/summary.json (machine-readable)."""
import json, os, csv
def L(f): return json.load(open(f)) if os.path.exists(f) else None
def traj(f):
    if not os.path.exists(f): return None
    rows = list(csv.DictReader(open(f)))
    return [{'iter': int(r['iter']), 'cpu_sec': float(r['cpu_sec']), 'nashconv_avg': float(r['nc_avg']), 'nashconv_current': float(r['nc_cur'])} for r in rows]
S = {'units': 'points per round; NashConv = sum over seats of (exact best-response value - own value)', 'instances': {}}
for tag, run in (('w11r2', 'runs/w11r2_main'), ('w16r2', 'runs/w16r2_lcfr'), ('w20r2', 'runs/w20r2_lcfr')):
    d = {'sizes': L('out/%s_sizes.json' % tag), 'cfr_profile': L('out/%s_eq_eval.json' % tag), 'trajectory': traj(run + '.log.csv'),
         'stats': L('out/%s_eq_stats.json' % tag), 'inference': L('out/%s_infer.json' % tag), 'baselines': {}, 'multiplicity': L('out/%s_multiplicity.json' % tag)}
    if d['cfr_profile']: d['cfr_profile'].pop('roots', None)
    if d['stats']: d['stats'].pop('mixed', None)
    for b in ('random', 'myopic', 'pimc', 'pimcb'):
        e = L('out/%s_%s_eval.json' % (tag, b))
        if e: d['baselines'][b] = {'exploitability': e, 'crossplay_with_cfr_profile': L('out/%s_%s_cross.json' % (tag, b)), 'agreement_with_cfr_profile': L('out/%s_%s_agree.json' % (tag, b))}
    S['instances'][tag] = d
S['instances']['w11r2']['kingmaker_tiebreak_experiment'] = L('out/w11r2_tiebreak.json')
S['instances']['w16r2']['independent_validation'] = L('out/w16r2_naive_validation.json')
for tag in ('w11r1', 'w16r1'):
    S['instances'][tag] = {'sizes': L('out/%s_sizes.json' % tag), 'analytic_check': {k: (v['report'] if isinstance(v, dict) and 'report' in v else None) for k, v in (L('out/%s_analytic_cur.json' % tag) or {}).items()},
                           'trajectory': traj('runs/%s.log.csv' % tag)}
S['sanity_two_player_zero_sum'] = {'w11r1': traj('runs/w11r1_zs.log.csv'), 'w11r2': traj('runs/w11r2_zs.log.csv')}
json.dump(S, open('out/summary.json', 'w'), indent=1)
print('wrote out/summary.json', os.path.getsize('out/summary.json'), 'bytes')
