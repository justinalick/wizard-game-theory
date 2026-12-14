#!/usr/bin/env python3
"""agg_logs.py WHAT -- small aggregations of referee2's logs (no game computation here).
  completeness   verify_all.log -> totals of information sets with and without an entry, by class
  classify       pyclassify.log against verify_all.log (17 files)
  random         random_profiles.log (C) against random_profiles_py.log (Python)
  completions    completions_made.log, completions_verify.log against verify_all.log
  repair         repair_all.log (C) against diag_repair_all.log (Python); robust_bound.log; totals
  t1             T1CARD lines of verify_all.log
  offpath        offpath_ne7.log and offpath_ne7_repaired.log"""
import re, sys
from collections import defaultdict
what = sys.argv[1]
def base(x): return x.replace('.txt.gz', '').replace('.txt', '')
VAL = r'\| value (-?\d+) (-?\d+) (-?\d+) \| best_response (-?\d+) (-?\d+) (-?\d+) '

if what == 'completeness':
    tot = defaultdict(lambda: [0, 0, 0]); per = {}; extra = defaultdict(int); res = {}
    for l in open('verify_all.log'):
        w = l.split()
        if w[0] == 'CLSTOT':
            n, p, m = int(w[5]), int(w[7]), int(w[9])
            t = tot[(w[1], w[3])]; t[0] += n; t[1] += p; t[2] += m
            per.setdefault((w[1], w[2]), {})[w[3]] = (n, p, m)
        elif w[0] == 'CLSEXTRA': extra[w[1]] += int(w[-1])
        elif w[0] == 'RESULT':
            m = re.search(r'lines (\d+) dup (\d+) conflict (\d+) bad (\d+) forced_entries (\d+) .*missing_on_path (\d+) missing_in_br (\d+) (\d+) (\d+)', l)
            res[(w[1], w[2])] = [int(x) for x in m.groups()]
    order = ['on_path', 'one_other_deviates', 'own_deviation_only', 'two_or_more_deviate']
    print('Information sets with a real choice in the extensive form of each turn-up subgame, by who must deviate from the')
    print('profile to reach them, and whether the profile file has an entry. Summed over the files of each deck (nashcheck -c).')
    print('%-5s %-22s %10s %10s %10s' % ('deck', 'class', 'infosets', 'present', 'missing'))
    gn = gp = 0
    for deck in ('ne7', 'ne8', 'ne11'):
        for k in order:
            n, p, m = tot[(deck, k)]
            print('%-5s %-22s %10d %10d %10d' % (deck, k, n, p, m))
        n = sum(tot[(deck, k)][0] for k in order); p = sum(tot[(deck, k)][1] for k in order); gn += n; gp += p
        print('%-5s %-22s %10d %10d %10d   = %.1f%% of all information sets have no entry' % (deck, 'all', n, p, n - p, 100.0 * (n - p) / n))
        print('%-5s entries at something that is not an information set with a choice: %d' % (deck, extra[deck]))
    print('all three decks: information sets %d, with an entry %d, without %d (%.1f%%)' % (gn, gp, gn - gp, 100.0 * (gn - gp) / gn))
    agg = defaultdict(lambda: [0] * 9); nf = defaultdict(int)
    for (deck, f), v in res.items():
        nf[deck] += 1
        for i, x in enumerate(v): agg[deck][i] += x
    for deck in ('ne7', 'ne8', 'ne11'):
        print('%-5s files %2d  entry lines %7d  duplicates %d  conflicts %d  bad lines %d  forced-card entries %d  missing on path %d  missing in best-response computation (by deviating seat) %d %d %d' % ((deck, nf[deck]) + tuple(agg[deck])))
    print('files with a missing entry at an information set reachable with at most one deviating seat: %d' %
          len([1 for x in per.values() for k, v in x.items() if k != 'two_or_more_deviate' and v[2]]))
    print('files with ANY entry at an information set that needs two or more deviators: %d' % len([1 for x in per.values() if x['two_or_more_deviate'][1]]))
    sh = [100.0 * x['two_or_more_deviate'][2] / sum(v[0] for v in x.values()) for x in per.values()]
    print('share of information sets without an entry, per file: min %.1f%%, max %.1f%%' % (min(sh), max(sh)))

elif what == 'classify':
    cc = {}
    for l in open('verify_all.log'):
        w = l.split()
        if w[0] == 'CLS': cc[(w[1], w[2], w[3], w[4], w[5])] = (int(w[7]), int(w[9]), int(w[11]))
    cur = 0; rows = []; extra = 0
    for l in open('pyclassify.log'):
        w = l.split()
        if w[0] == 'PYCLS': rows.append((cur, w[1], w[2], w[3], w[4], (int(w[6]), int(w[8]), int(w[10]))))
        elif w[0] == 'PYCLSEXTRA': cur += 1; extra += int(w[2])
    ok = sum(1 for idx, f, kind, seat, k, v in rows if cc.get(('ne7' if idx < 14 else 'ne8', f, kind, seat, k)) == v)
    n_c = sum(1 for (deck, f, kind, seat, k) in cc if deck == 'ne7' or (deck == 'ne8' and f in ('p_ua1_m0_0.txt', 'p_uW1_m0_1.txt', 'p_uJ1_m0_0.txt')))
    print('classification rows (file x kind x seat x class): Python %d, C %d for the same 17 files, identical %d; extra entries (Python): %d' % (len(rows), n_c, ok, extra))

elif what == 'random':
    c, p = {}, {}
    for l in open('random_profiles.log'):
        if l.startswith('RESULT'): c[l.split()[1]] = tuple(int(x) for x in re.search(VAL, l).groups())
    for l in open('random_profiles_py.log'):
        m = re.search(r'\| value (-?\d+) (-?\d+) (-?\d+) \| best_response (-?\d+) (-?\d+) (-?\d+) ', l)
        if l.startswith('PYRESULT') and m: p[l.split()[1]] = tuple(int(x) for x in m.groups())
    print('random complete profiles: C results %d, Python results %d, identical value and best-response sums: %d' % (len(c), len(p), sum(1 for k in c if p.get(k) == c[k])))
    br = [l.split() for l in open('random_profiles.log') if l.startswith('BRUTE')]
    print('brute force lines %d, agree %d, contexts not enumerated %d' % (len(br), sum(1 for w in br if w[7] == 'agree'), sum(int(w[-1]) for w in br)))
    print('verdicts:', sorted(set(l.split()[-1] for l in open('random_profiles.log') if l.startswith('RESULT'))))
    for k in sorted(c): print('  %-16s value sums %s best-response sums %s' % (k, c[k][:3], c[k][3:]))

elif what == 'completions':
    orig, miss = {}, {}
    for l in open('verify_all.log'):
        w = l.split()
        if w[0] == 'RESULT': orig[(w[1], base(w[2]))] = tuple(int(x) for x in re.search(VAL, l).groups())
        elif w[0] == 'CLSTOT': miss[(w[1], base(w[2]))] = miss.get((w[1], base(w[2])), 0) + int(w[-1])
    names = []
    for l in open('completions_made.log'):
        m = re.match(r'(\S+): (\d+) entries in the file, (\d+) added', l)
        names.append((base(m.group(1)), int(m.group(3))))
    n = same = nash = extra = still = 0
    for l in open('completions_verify.log'):
        w = l.split()
        if w[0] == 'RESULT':
            m = re.match(r'(ne\d+)_(p_u\w+_m0_\d)_s(\d)\.txt', w[1])
            v = tuple(int(x) for x in re.search(VAL, l).groups())
            n += 1; same += (v == orig[(m.group(1), m.group(2))]); nash += (w[-1] == 'NASH')
        elif w[0] == 'CLSTOT': still += int(w[-1])
        elif w[0] == 'CLSEXTRA': extra += int(w[-1])
    print('random completions verified: %d (2 seeds x 48 files); value and best-response sums identical to the original file: %d; verdict NASH: %d' % (n, same, nash))
    print('after completion: information sets still without an entry: %d; entries at something that is not an information set: %d' % (still, extra))
    keys = [(d, f) for d in ('ne7', 'ne8', 'ne11') for f in sorted(k[1] for k in miss if k[0] == d)]
    okc = sum(1 for key, (nm, a) in zip(keys + keys, names) if miss[key] == a and key[1] == nm)
    print('entries added by complete.py equal the missing count of the C walker in %d of %d completions; total added per seed: %d' % (okc, len(names), sum(a for _, a in names[:len(names) // 2])))

elif what == 'repair':
    c, flips, verdict = {}, {}, {}
    for l in open('repair_all.log'):
        w = l.split()
        if w[0] == 'REPAIRED':
            c[(w[1], base(w[2]))] = [int(x) for x in re.search(r'\| gain (-?\d+) (-?\d+) (-?\d+) \|', l).groups()]; verdict[(w[1], base(w[2]))] = w[-1]
        elif w[0] == 'DOMFLIP':
            m = re.search(r'seat3_card_entries (\d+) strictly_dominated (\d+) \(on_path (\d+), one_other_deviates (\d+), own_deviation_only (\d+)\)', l)
            flips[(w[1], base(w[2]))] = [int(x) for x in m.groups()]
    p = {}
    for l in open('diag_repair_all.log'):
        m = re.match(r'REPAIRDIAG (\S+) (\S+): flips (\d+) \(not confirmed by the Python definition: (\d+); dominated entries left: (-?\d+)\); gain sums by seat \[(\d+), (\d+), (\d+)\]', l)
        if m: p[(m.group(1), m.group(2))] = ([int(m.group(k)) for k in (6, 7, 8)], int(m.group(3)), int(m.group(4)), int(m.group(5)))
    rb = {}
    for l in open('robust_bound.log'):
        m = re.match(r'ROBUSTBOUND (\S+) (\S+): .*guaranteed gain \[(\d+), (\d+), (\d+)\]', l)
        if m: rb[(m.group(1), m.group(2))] = [int(m.group(k)) for k in (3, 4, 5)]
    print('C (nashcheck -d) against Python (diag_repair.py), %d files: same number of flips %d; flips not confirmed by the Python definition %d; dominated entries left after the flip %d; same best-response gains after the flip %d' %
          (len(c), sum(1 for k in c if p[k][1] == flips[k][1]), sum(v[2] for v in p.values()), sum(max(v[3], 0) for v in p.values()), sum(1 for k in c if p[k][0] == c[k])))
    for deck, nd in (('ne7', 90), ('ne8', 630), ('ne11', 18900)):
        ks = sorted(k for k in c if k[0] == deck)
        f = [flips[k][1] for k in ks]
        print('%s: %d files; strictly dominated trick-1 cards of seat 3 per file: min %d, max %d, total %d (on path %d, reached when one other seat deviates %d, reached only after his own deviation %d)' %
              (deck, len(ks), min(f), max(f), sum(f), sum(flips[k][2] for k in ks), sum(flips[k][3] for k in ks), sum(flips[k][4] for k in ks)))
        surv = [k[1] for k in ks if verdict[k] == 'NASH']
        prov = [k[1] for k in ks if verdict[k] != 'NASH' and any(rb.get(k, [0, 0, 0]))]
        und = [k[1] for k in ks if verdict[k] != 'NASH' and not any(rb.get(k, [0, 0, 0]))]
        sh = lambda L: ' '.join(x.replace('p_u', '').replace('_m0', '') for x in L)
        print('   still Nash after the flip, same values (%d): %s' % (len(surv), sh(surv)))
        print('   not Nash after the flip and a deviation is guaranteed to gain (%d): %s' % (len(prov), ' '.join('%s[%s]' % (x.replace('p_u', '').replace('_m0', ''), '+'.join(str(g) for g in rb[(deck, x)] if g) + '/%d' % nd) for x in prov)))
        print('   not Nash after the flip, no guaranteed gain found (%d): %s' % (len(und), sh(und)))

elif what == 't1':
    t1 = {}
    for l in open('verify_all.log'):
        if l.startswith('T1CARD'):
            w = l.split()
            m = re.search(r"deviated: (\d+) (\d+) (\d+); file's card not a best one there: (\d+) (\d+) (\d+); no entry: (\d+) (\d+) (\d+)", l)
            t1[(w[1], w[2])] = [int(x) for x in m.groups()]
    for d in ('ne7', 'ne8', 'ne11'):
        fs = [v for k, v in t1.items() if k[0] == d]
        print('%s T1 (card level, C): files %d, information sets %d, failing %d, files with no failure %d, most failures in one file %d, sets without an entry %d' %
              (d, len(fs), sum(sum(v[0:3]) for v in fs), sum(sum(v[3:6]) for v in fs), sum(1 for v in fs if sum(v[3:6]) == 0), max(sum(v[3:6]) for v in fs), sum(sum(v[6:9]) for v in fs)))
    print('ne7 per file (failures by seat):', {base(k[1]).replace('p_u', '').replace('_m0', ''): v[3:6] for k, v in sorted(t1.items()) if k[0] == 'ne7' and sum(v[3:6])})

elif what == 'offpath':
    def summarize(path, label):
        files = []; cur = None
        for l in open(path):
            if l.startswith('OFFPATH'):
                cur = {'name': l.split()[1], 'tab': defaultdict(int)}
                m = re.search(r'T1 sets (\d+) pass (\d+) FAIL (\d+) one_shot_FAIL (\d+) no_entry (\d+) not_evaluable (\d+) \| T2 sets (\d+) pass (\d+) pass_among_evaluable (\d+) FAIL (\d+) worse_at_every_node (\d+) no_entry (\d+) not_evaluable (\d+)', l)
                cur['n'] = [int(x) for x in m.groups()]; files.append(cur)
            else:
                m = re.match(r'\s+(T[12]) ([BP]) seat(\d) (\S+)\s+(\d+)', l)
                if m: cur['tab'][(m.group(1), m.group(2), int(m.group(3)), m.group(4))] = int(m.group(5))
        print('== %s: %d files ==' % (label, len(files)))
        print('T1 (off path, reached when only the mover deviated; Bayes belief): files with no failure: %d of %d; failing sets per file: %s; sets tested in all: %d; no entry: %d; not evaluable: %d' %
              (sum(1 for f in files if f['n'][2] == 0), len(files), [f['n'][2] for f in files], sum(f['n'][0] for f in files), sum(f['n'][4] for f in files), sum(f['n'][5] for f in files)))
        print('T2 (reached only when one other seat deviates; uniform belief over the single-deviator nodes; one-shot): files with no failure: %d of %d' % (sum(1 for f in files if f['n'][9] == 0), len(files)))
        r = lambda i: (min(f['n'][i] for f in files), max(f['n'][i] for f in files))
        print('   per file: sets %d..%d; pass with every alternative evaluated %d..%d; pass among the evaluable alternatives %d..%d; FAIL %d..%d; file action worse at every single-deviator node %d..%d; no entry %d; file action itself not evaluable %d' %
              (r(6) + r(7) + r(8) + r(9) + r(10) + (sum(f['n'][11] for f in files), sum(f['n'][12] for f in files))))
        for kind, seat in (('B', 1), ('B', 2), ('P', 0), ('P', 1), ('P', 2)):
            g = lambda w: sum(f['tab'].get(('T2', kind, seat, w), 0) for f in files)
            print('   T2 %s seat %d (all files): sets %d, pass %d, pass among evaluable %d, FAIL %d, worse at every single-deviator node %d' % ('bid' if kind == 'B' else 'card', seat + 1, g('sets'), g('pass'), g('pass_among_evaluable'), g('FAIL'), g('worse_at_every_node')))
    summarize('offpath_ne7.log', '7-card deck, theory2 files as written')
    summarize('offpath_ne7_repaired.log', '7-card deck, after flipping the strictly dominated trick-1 cards of seat 3 (repaired/)')
