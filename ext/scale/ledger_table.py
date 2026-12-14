#!/usr/bin/env python3
"""ledger_table.py -> out/cpu_by_step.md (first phase) and out/cpu_followup.md (the rows of cpu_ledger.csv after the
follow-up marker line): CPU seconds per kind of step, from cpu_ledger.csv (written by rt.py)."""
import csv, re, collections
rows1 = []; rows2 = []; on = False
for line in open('cpu_ledger.csv'):
    if line.startswith('# ---- follow-up'): on = True; continue
    row = next(csv.reader([line]), None)
    if not row or row[0] == 'label' or len(row) < 5 or row[0].startswith('#'): continue
    try: float(row[1])
    except ValueError: continue
    (rows2 if on else rows1).append(row)
g = collections.OrderedDict(); tot = 0.0
for row in rows1:
    lab, cpu, wall, rss = row[0], float(row[1]), float(row[2]), float(row[3])
    m = re.match(r'([a-z]+)_([a-z0-9]+)', lab); key = (m.group(1) + ' ' + m.group(2)) if m else lab
    if lab.startswith('orig_'): key = 'original solver: ' + lab.split('_')[1] + ' ' + lab.split('_')[2]
    if lab.startswith('test_') or lab.startswith('timing_probe') or 'killed' in lab or lab.startswith('iso_') or lab.startswith('validate'): key = 'tests, probes and abandoned runs'
    a = g.setdefault(key, [0.0, 0.0, 0.0, 0]); a[0] += cpu; a[1] += wall; a[2] = max(a[2], rss); a[3] += 1; tot += cpu
L = ['| step | runs | CPU-s | wall-s | peak RSS MB |', '|---|---|---|---|---|']
for k, a in g.items(): L.append('| %s | %d | %.0f | %.0f | %.0f |' % (k, a[3], a[0], a[1], a[2]))
L.append('| **total in the ledger** | | **%.0f** | | |' % tot)
open('out/cpu_by_step.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
# ---- follow-up
def step(lab):
    for pat, name in ((r'(solve|cert|dump)_d24v', 'D24 again: solve, certificate and dump of its three roots'), (r'naive_d24v', 'D24: brute force on a suited, a Jester and a Wizard upcard'),
                      (r'.*_w20v|realdeck_w20v|validate_followup', 'W20: checks of the two-table options, of realdeck.py, hitprob and bidvalues'),
                      (r'time_r60_r0', 'real deck, suited root: timing run, 3 iterations'), (r'solve_r60_r0', 'real deck, suited root: solve (40 iterations, 4 evaluations)'),
                      (r'cert_r60_r0', 'real deck, suited root: certificate, mask-based evaluation'), (r'certfast_r60_r0|recheck_r60_r0', 'real deck, suited root: certificate with the fast evaluation (three times: once, and after each rebuild)'),
                      (r'hit_r60_r0', 'real deck, suited root: hit probabilities'), (r'bids_r60_r0', 'real deck, suited root: bid dump (twice)'), (r'bidvalues_r60_r0', 'real deck, suited root: value of every bid at every bid decision'),
                      (r'solve_r60_r14', 'real deck, Jester root: solve (60 iterations, 6 evaluations)'), (r'cert_r60_r14', 'real deck, Jester root: certificate, mask-based evaluation'),
                      (r'certfast_r60_r14|recheck_r60_r14', 'real deck, Jester root: certificate with the fast evaluation (three times)'), (r'hit_r60_r14', 'real deck, Jester root: hit probabilities'),
                      (r'bids_r60_r14', 'real deck, Jester root: bid dump (twice)'), (r'bidvalues_r60_r14', 'real deck, Jester root: value of every bid at every bid decision'), (r'realdeck_r60', 'real deck: bid tables and rules (realdeck.py)'),
                      (r'final_', 'final source against the original solver on W11, and self-test (twice)'), (r'followup_unledgered', 'not measured, estimate: compiles, leaftest at 60 cards, small scripts')):
        if re.match(pat, lab): return name
    return lab
g = collections.OrderedDict(); tot = 0.0; real = 0.0
for row in rows2:
    lab, cpu, wall, rss = row[0], float(row[1]), float(row[2]), float(row[3])
    a = g.setdefault(step(lab), [0.0, 0.0, 0.0, 0]); a[0] += cpu; a[1] += wall; a[2] = max(a[2], rss); a[3] += 1; tot += cpu
    if '_r60_' in lab: real += cpu
L = ['| step of the follow-up | runs | CPU-s | wall-s | peak RSS, MB of 2^20 bytes |', '|---|---|---|---|---|']
for k, a in g.items(): L.append('| %s | %d | %.0f | %.0f | %s |' % (k, a[3], a[0], a[1], ('%.0f' % a[2]) if a[2] > 0 else '-'))
L.append('| **total of the follow-up** (of which real-deck processes: %.0f) | | **%.0f** (%.1f CPU-minutes) | | |' % (real, tot, tot / 60))
open('out/cpu_followup.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
