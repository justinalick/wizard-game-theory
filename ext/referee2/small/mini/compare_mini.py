#!/usr/bin/env python3
"""compare_mini.py -- Part A: the referee's evaluator (out/*.refeval.json, from the dump alone) against
 (i) the solver's own certificate printed with 17 significant digits by the dump build (out/*.dump.cert), and
 (ii) the agent's certificate files ext/mini/out/*.json (8 decimals).  Also: the regenerated JSON against the agent's."""
import json
import os
A = os.path.join(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')), 'mini') + '/'
def cert(fn):
    d = {}
    for l in open(fn):
        t = l.split()
        if t[0] in ('value', 'br'): d[t[0]] = [float(x) for x in t[1:4]]
        if t[0] == 'nashconv': d['nc'] = float(t[1])
        if t[0] == 'threshold': d['thr'] = t[1]; d['iters'] = t[3]
        if t[0] == 'dump_lines': d['lines'] = l.strip()
    return d
for tag, agent, name in (('m9r3_F', 'm9r3_F.json', 'M9 round 3 (last round), run A'), ('m9r2_A', 'm9r2_A.json', 'M9 round 2, run A')):
    r = json.load(open('out/%s.refeval.json' % tag)); a = json.load(open(A + 'out/' + agent)); mine = json.load(open('out/%s.json' % tag)); c = cert('out/%s.dump.cert' % tag)
    diff = [k for k in a if a[k] != mine.get(k)]
    print("== %s" % name)
    print("  regenerated certificate file vs the agent's: %d fields, fields that differ: %s" % (len(a), diff))
    log_a = [l.split('solve_cpu')[0] for l in open(A + 'logs/%s.log' % tag)]; log_m = [l.split('solve_cpu')[0] for l in open('logs/%s.log' % tag)]
    print("  iteration log (NashConv, gains, values at every checkpoint) vs the agent's: %s" % ("identical" if log_a == log_m else "DIFFERENT"))
    print("  profile: threshold %s, iteration %s; %s" % (c['thr'], c['iters'], c['lines']))
    print("  referee: %d deals, %d terminal histories in the full tree, %d dump lines read, %d used, %d lookups (legal action set compared at each), %.1f CPU-s"
          % (r['deals'], r['terminal_histories_full_tree'], r['dump_information_sets'], r['dump_lines_used'], r['lookups'], r['cpu_s']))
    print("  value     referee  %s" % " ".join("%.12f" % x for x in r['value']))
    print("            solver   %s   max |difference| %.2e" % (" ".join("%.12f" % x for x in c['value']), max(abs(x - y) for x, y in zip(r['value'], c['value']))))
    print("            claimed  %s   max |difference| %.1e (8 decimals in the file)" % (" ".join("%.8f" % x for x in a['value']), max(abs(x - y) for x, y in zip(r['value'], a['value']))))
    print("  BR value  referee  %s" % " ".join("%.12f" % x for x in r['br_value']))
    print("            solver   %s   max |difference| %.2e" % (" ".join("%.12f" % x for x in c['br']), max(abs(x - y) for x, y in zip(r['br_value'], c['br']))))
    print("            claimed  %s   max |difference| %.1e" % (" ".join("%.8f" % x for x in a['br']), max(abs(x - y) for x, y in zip(r['br_value'], a['br']))))
    print("  gain      referee  %s   claimed %s" % (" ".join("%.9f" % x for x in r['gain']), " ".join("%.8f" % x for x in a['gain'])))
    print("  NashConv  referee  %.12f   solver %.12f   |difference| %.2e   claimed %.8f" % (r['nashconv'], c['nc'], abs(r['nashconv'] - c['nc']), a['nashconv']))
    st = max([abs(r[k] - a[k]) for k in ('all_hit', 'sum_lt', 'sum_eq', 'sum_gt')] + [abs(x - y) for x, y in zip(r['hit'], a['hit'])] + [abs(x - y) for p, q in zip(r['bid_dist'], a['bid_dist']) for x, y in zip(p, q)])
    print("  statistics (all three make bid, sum of bids below/equal/above, made bid by seat, bid distributions): max |difference| to the agent's file %.1e (6 decimals)" % st)
