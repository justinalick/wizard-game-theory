#!/usr/bin/env python3
"""compare_summary.py -- compare referee2's recomputed values (verify_all.log, pyverify_*.log) with
ext/theory2/task3_summary.txt and with the numbers printed in ext/theory2/REPORT.md, fraction for fraction.
Run from ext/referee2/play after run_verify.sh. Exact rational arithmetic."""
import re, sys
from fractions import Fraction as F
T2 = '../../theory2/'
bad = 0
def check(label, mine, theirs):
    global bad
    ok = (mine == theirs)
    if not ok:
        bad += 1
    print('%-7s %-62s mine %-34s theirs %s' % ('ok' if ok else 'DIFFERS', label, fmt(mine), fmt(theirs)))
def fmt(v):
    return '(' + ', '.join(str(x) for x in v) + ')' if isinstance(v, tuple) else str(v)

# ---- my values: C verifier, cross-checked against the Python verifier
mine, verdict, nd = {}, {}, {}
for l in open('verify_all.log'):
    if l.startswith('RESULT'):
        w = l.split()
        m = re.search(r'deals (\d+) .*\| value (-?\d+) (-?\d+) (-?\d+) \| best_response (-?\d+) (-?\d+) (-?\d+) ', l)
        n = int(m.group(1))
        key = (w[1], w[2].replace('.txt.gz', '.txt'))
        mine[key] = tuple(F(int(m.group(k)), n) for k in (2, 3, 4))
        verdict[key] = w[-1]
        nd[key] = (n, tuple(int(m.group(k)) for k in range(2, 8)))
py = {}
for deck in ('ne7', 'ne8', 'ne11'):
    for l in open('pyverify_%s.log' % deck):
        if l.startswith('PYRESULT'):
            w = l.split()
            m = re.search(r'value (-?\d+) (-?\d+) (-?\d+) \| best_response (-?\d+) (-?\d+) (-?\d+) ', l)
            py[(deck, w[1].replace('.txt.gz', '.txt'))] = (tuple(int(x) for x in m.groups()), w[-1])
agree = sum(1 for k in mine if k in py and py[k][0] == nd[k][1] and py[k][1] == verdict[k])
print('C verifier and Python verifier: %d profiles, identical value sums, best-response sums and verdict in %d' % (len(mine), agree))
print('verdicts (C):', {v: sum(1 for x in verdict.values() if x == v) for v in set(verdict.values())})
if agree != len(mine) or len(mine) != 48:
    bad += 1

# ---- theory2's summary file
sect, theirs, asm = None, {}, {}
for l in open(T2 + 'task3_summary.txt'):
    if l.startswith('7-card'): sect = 'ne7'
    elif l.startswith('8-card'): sect = 'ne8'
    elif l.startswith('W11'): sect = 'ne11'
    m = re.match(r'\s+turn-up (\S+)\s+(p_\S+?)(?:\.gz)?\s+(.*)$', l)
    if m:
        fr = re.findall(r'(-?\d+(?:/\d+)?) = (-?\d+\.\d+)', m.group(3))
        assert len(fr) == 3, l
        theirs[(sect, m.group(2))] = tuple(F(a) for a, _ in fr)
        for a, d in fr:
            if abs(F(a) - F(d)) > F(1, 100000):      # printed decimal must be the fraction to 5 places
                bad += 1; print('DECIMAL DIFFERS', l)
    m = re.match(r'\s+([SE]\d): .*?((?:\s+-?\d+(?:/\d+)? = -?\d+\.\d+){3})\s*$', l)
    if m:
        asm[(sect, m.group(1))] = tuple(F(a) for a, _ in re.findall(r'(-?\d+(?:/\d+)?) = (-?\d+\.\d+)', m.group(2)))
    m = re.match(r'\s+([SE]\d) - ([SE]\d): (\S+)\s+(\S+)\s+(\S+)\s+([SE]\d) - ([SE]\d): (\S+)\s+(\S+)\s+(\S+)', l)
    if m:
        asm[(sect, m.group(1) + '-' + m.group(2))] = tuple(F(x) for x in m.group(3, 4, 5))
        asm[(sect, m.group(6) + '-' + m.group(7))] = tuple(F(x) for x in m.group(8, 9, 10))
print('\n== 48 subgame value vectors against task3_summary.txt ==')
same = 0
for k in sorted(mine):
    if k not in theirs:
        bad += 1; print('NOT IN SUMMARY', k); continue
    if mine[k] == theirs[k]: same += 1
    else: check('%s %s' % k, mine[k], theirs[k])
print('files in summary: %d, in my log: %d, value vectors identical as fractions (3 seats each): %d' % (len(theirs), len(mine), same))
if same != 48 or len(theirs) != 48: bad += 1

# ---- assembled values
def avg(deck, ups, pick):
    v = [F(0)] * 3
    for u in ups:
        x = mine[(deck, 'p_u%s_m0_%d.txt' % (u, pick(u)))]
        v = [a + b for a, b in zip(v, x)]
    return tuple(a / len(ups) for a in v)
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
decks = {'ne7': (['a1', 'a2', 'b1', 'b2'], ['W1', 'W2', 'J1']),
         'ne8': (['a1', 'a2', 'b1', 'b2', 'c1', 'c2'], ['W1', 'J1']),
         'ne11': (['a1', 'a2', 'a3', 'b1', 'b2', 'b3', 'c1', 'c2', 'c3'], [])}
res = {}
for deck, (suited, special) in decks.items():
    print('\n== %s: assembled values against task3_summary.txt ==' % deck)
    S = {'S1': avg(deck, suited, lambda u: 0), 'S2': avg(deck, suited, lambda u: 1 if u == 'a1' else 0), 'S3': avg(deck, suited, lambda u: 1)}
    S['S2-S1'] = sub(S['S2'], S['S1']); S['S3-S1'] = sub(S['S3'], S['S1'])
    for k, v in S.items(): check(deck + ' ' + k, v, asm.get((deck, k)))
    res[deck] = dict(S)
    if special:
        al = suited + special
        E = {'E1': avg(deck, al, lambda u: 0), 'E2': avg(deck, al, lambda u: 1 if u == 'a1' else 0), 'E3': avg(deck, al, lambda u: 1)}
        E['E2-E1'] = sub(E['E2'], E['E1']); E['E3-E1'] = sub(E['E3'], E['E1'])
        for k, v in E.items(): check(deck + ' ' + k, v, asm.get((deck, k)))
        res[deck].update(E)

# ---- the numbers printed in REPORT.md
print('\n== numbers printed in REPORT.md (Sections 1 item 5, 4.2, 4.3, 4.4, Corollary D) ==')
R = lambda *a: tuple(F(x) for x in a)
check('REPORT 4.2 / headline: 7 cards E1', res['ne7']['E1'], R('1594/63', '1616/63', '1730/63'))
check('REPORT 4.2 / headline: 7 cards E2', res['ne7']['E2'], R('1594/63', '1604/63', '1730/63'))
check('REPORT 4.2: 7 cards E3', res['ne7']['E3'], R('229/9', '1577/63', '1751/63'))
check('REPORT 4.2: 7 cards E2 - E1', res['ne7']['E2-E1'], R('0', '-4/21', '0'))
check('REPORT 4.3 / headline: 8 cards E1', res['ne8']['E1'], R('10393/504', '11395/504', '6535/252'))
check('REPORT 4.3 / headline: 8 cards E2', res['ne8']['E2'], R('10417/504', '3791/168', '13067/504'))
check('REPORT 4.3: 8 cards E3', res['ne8']['E3'], R('3449/168', '5659/252', '13061/504'))
check('REPORT 4.3: 8 cards E2 - E1', res['ne8']['E2-E1'], R('1/21', '-11/252', '-1/168'))
check('REPORT 4.4: W11 a1 file _0', mine[('ne11', 'p_ua1_m0_0.txt')], R('34771/1890', '7885/378', '14993/630'))
check('REPORT 4.4: W11 a1 file _1', mine[('ne11', 'p_ua1_m0_1.txt')], R('17068/945', '2621/126', '44941/1890'))
check('REPORT 4.4: W11 average of the nine _0 files', res['ne11']['S1'], R('155608/8505', '177803/8505', '2497/105'))
check('REPORT 4.4: W11 average of the nine _1 files', res['ne11']['S3'], R('31009/1701', '355307/17010', '201478/8505'))
D = tuple(x / 11 for x in sub(mine[('ne11', 'p_ua1_m0_1.txt')], mine[('ne11', 'p_ua1_m0_0.txt')]))
check('REPORT Corollary D: (a1 file _1 - a1 file _0) / 11', D, R('-127/4158', '-1/189', '-19/10395'))
print('        Corollary D difference in decimals: ' + ', '.join('%.6f' % float(x) for x in D) + '   (REPORT: -0.030544, -0.005291, -0.001828)')
# decimals in the tables of REPORT.md
rep = open(T2 + 'REPORT.md').read()
def decs(s): return [x for x in re.findall(r'(?<![\d/])(-?\d+\.\d{5})(?!\d)', s)]
rows = re.findall(r'^\| ([abc][123]) \| (.*?) \| (.*?) \|$', rep, re.M)
okrows = 0
for u, c0, c1 in rows:
    for k, cell in ((0, c0), (1, c1)):
        d = decs(cell)
        m = mine[('ne11', 'p_u%s_m0_%d.txt' % (u, k))]
        if len(d) == 3 and all('%.5f' % float(x) == y for x, y in zip(m, d)): okrows += 1
        else: bad += 1; print('DIFFERS REPORT 4.4 table row', u, 'file', k, d, ['%.5f' % float(x) for x in m])
print('%-7s REPORT 4.4 table: %d of %d cells (turn-up x file) equal my values to five decimals' % ('ok' if okrows == 18 else 'DIFFERS', okrows, 2 * len(rows)))
for name, key, text in (('4.2', 'ne7', r'\| E1: file `_0` after every turn-up \| 1594/63 = (\S+) \| 1616/63 = (\S+) \| 1730/63 = (\S+) \|'),
                        ('4.3', 'ne8', r'\| E1: file `_0` after every turn-up \| 10393/504 = (\S+) \| 11395/504 = (\S+) \| 6535/252 = (\S+) \|')):
    m = re.search(text, rep)
    okd = m is not None and all('%.5f' % float(x) == y for x, y in zip(res[key]['E1'], m.groups()))
    if not okd: bad += 1
    print('%-7s REPORT %s table: decimals of E1' % ('ok' if okd else 'DIFFERS', name))
print('\nTOTAL DISCREPANCIES: %d' % bad)
