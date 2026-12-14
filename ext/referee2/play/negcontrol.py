#!/usr/bin/env python3
"""negcontrol.py -- negative controls for referee2's verifiers.
  negcontrol.py pick DECK FILE          one bid and one card changed, each at the on-path information set with the
                                        most deals (and the next ones if the changed profile is still an equilibrium)
  negcontrol.py mass DECK FILE [py]     every single-entry change at an on-path information set, one at a time
DECK is ne7, ne8 or ne11; FILE is the base name without .txt. Needs onpath/DECK_FILE.k from run_verify.sh and
the completed profile tmp_complete/DECK_FILE_s1.txt from complete.py: a file of theory2 has entries only at the
information sets reachable with at most one deviating seat, so after one entry is changed other entries that the
check then needs would be missing. The completion has an entry everywhere.
Mutated profiles are written to tmp_mutants/ and checked with ./nashcheck (and pyref.py where stated)."""
import sys, os, re, gzip, subprocess
from fractions import Fraction as F
T2 = '../../theory2/'
def basepath(deck, name):
    return 'tmp_complete/%s_%s_s1.txt' % (deck, name)     # theory2's file completed at random by complete.py, seed 1
def load(deck, name):
    return open(basepath(deck, name)).read().split('\n')
def onpath(deck, name):
    T, B, P = [], [], []
    for l in open('onpath/%s_%s.k' % (deck, name)):
        w = l.split()
        if w[0] == 'KT': T.append((int(w[2]), 'T %s %s' % (w[1], w[3]), w))
        elif w[0] == 'KB': B.append((int(w[5]), 'B %s %s %s %s %s' % (w[1], w[2], w[3], w[4], w[6]), w))
        elif w[0] == 'KP': P.append((int(w[6]), 'P %s %s %s %s %s %s' % (w[1], w[2], w[3], w[4], w[5], w[7]), w))
    return T, B, P
def cresult(path):
    out = subprocess.run(['nice', '-n', '5', './nashcheck', path], capture_output=True, text=True).stdout
    m = re.search(r'deals (\d+) .*\| value (-?\d+) (-?\d+) (-?\d+) \| best_response (-?\d+) (-?\d+) (-?\d+) \| gain (-?\d+) (-?\d+) (-?\d+) .* (\S+)$', out.strip())
    g = [int(x) for x in m.groups()[:-1]]
    return g[0], g[1:4], g[4:7], g[7:10], m.groups()[-1]
def pyresult(paths):
    out = subprocess.run(['nice', '-n', '5', sys.executable, '-I', 'pyref.py', 'verify'] + paths, capture_output=True, text=True).stdout
    r = []
    for l in out.strip().split('\n'):
        m = re.search(r'value (-?\d+) (-?\d+) (-?\d+) \| best_response (-?\d+) (-?\d+) (-?\d+) \| (\S+)', l)
        g = [int(x) for x in m.groups()[:-1]]
        r.append((g[0:3], g[3:6], m.groups()[-1]))
    return r
def mutate(lines, old, new, out):
    assert lines.count(old) == 1, old
    open(out, 'w').write('\n'.join(new if l == old else l for l in lines))
def alternatives(kind, w, suits):
    if kind == 'T': return [s for s in suits if s != w[3]]
    if kind == 'B': return [str(b) for b in range(3) if str(b) != w[6]]
    return [c for c in (w[8], w[12]) if c != w[7]]
def fr(x, n): return str(F(x, n))

os.makedirs('tmp_mutants', exist_ok=True)
mode, deck, name = sys.argv[1], sys.argv[2], sys.argv[3]
lines = load(deck, name)
suits = 'abc'[:int(lines[0].split()[1])]
T, B, P = onpath(deck, name)
base = basepath(deck, name)
nd, v0, br0, g0, verdict0 = cresult(base)
print('BASE %s/%s (completed, seed 1) deals %d value sums %s verdict %s' % (deck, name, nd, v0, verdict0))
if mode == 'pick':
    for kind, lst in (('B', B), ('P', P)):
        tries = 0
        for cnt, old, w in sorted(lst, key=lambda x: -x[0]):
            alt = alternatives(kind, w, suits)[0]
            new = old.rsplit(' ', 1)[0] + ' ' + alt
            out = 'tmp_mutants/%s_%s_pick_%s.txt' % (deck, name, kind)
            mutate(lines, old, new, out)
            n, v, br, g, verdict = cresult(out)
            pv, pbr, pverdict = pyresult([out])[0]
            agree = (pv == v and pbr == br and pverdict == verdict)
            tries += 1
            print('CONTROL %s/%s  "%s" -> "%s"  (on the path in %d of %d deals)' % (deck, name, old, new, cnt, n))
            print('        value sums %s -> %s; best-response sums %s; gain per seat (points) %s; verdict %s; Python verifier %s'
                  % (v0, v, br, [fr(x, n) for x in g], verdict, 'agrees' if agree else 'DISAGREES'))
            if verdict == 'NOT_NASH': break
            print('        still an equilibrium, trying the next information set')
            if tries >= 10: break
else:
    usepy = len(sys.argv) > 4
    stats = {}
    paths, meta = [], []
    for kind, lst in (('T', T), ('B', B), ('P', P)):
        for cnt, old, w in lst:
            for alt in alternatives(kind, w, suits):
                new = old.rsplit(' ', 1)[0] + ' ' + alt
                out = 'tmp_mutants/m_%d.txt' % len(paths)
                mutate(lines, old, new, out)
                paths.append(out); meta.append((kind, int(w[1]) if kind != 'T' else 2, old, new))
    cres = [cresult(p) for p in paths]
    pres = pyresult(paths) if usepy else None
    dis = 0; idfail = 0; lowered = 0; lowered_caught = 0
    for k, (kind, seat, old, new) in enumerate(meta):
        n, v, br, g, verdict = cres[k]
        s = stats.setdefault(kind, {'mutants': 0, 'NOT_NASH': 0, 'NASH': 0, 'values_changed_but_NASH': 0})
        s['mutants'] += 1; s[verdict] = s.get(verdict, 0) + 1
        if verdict == 'NASH' and v != v0: s['values_changed_but_NASH'] += 1
        if br[seat] != v0[seat]: idfail += 1          # the others did not change, so his best response is what it was
        if v[seat] < v0[seat]:
            lowered += 1; lowered_caught += (g[seat] == v0[seat] - v[seat] and verdict == 'NOT_NASH')
        if usepy and (pres[k][0] != v or pres[k][1] != br or pres[k][2] != verdict): dis += 1
    for kind in stats: print('MASS %s/%s %s-entries on the path: %s' % (deck, name, kind, stats[kind]))
    print('MASS %s/%s mutants %d; mover\'s best-response value unchanged (must be): %d failures; mutants that lower the mover\'s own payoff: %d, of these reported NOT_NASH with exactly that gain: %d'
          % (deck, name, len(paths), idfail, lowered, lowered_caught))
    if usepy: print('MASS %s/%s Python verifier vs C verifier on all mutants (value sums, best-response sums, verdict): %d disagreements' % (deck, name, dis))
    for p in paths: os.remove(p)
