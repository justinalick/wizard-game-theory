#!/usr/bin/env python3
"""task3_summary.py -- exact value vectors of the verified equilibria of task 3, per turn-up subgame and assembled
over turn-ups.  Reads the value sums from the profile headers and uses a file only if verify_ne.py's log says
'NASH EQUILIBRIUM (exact)' for it (the verifier recomputes the sums and compares them with the header)."""
import gzip, glob, os, re
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
def verified(d):
    ok = set(); cur = None
    p = os.path.join(here, d, "verify.log")
    if not os.path.exists(p): return ok
    for line in open(p):
        m = re.match(r"(\S+): deck", line)
        if m: cur = os.path.basename(m.group(1))
        if "VERDICT: NASH EQUILIBRIUM (exact)" in line and cur: ok.add(cur)
    return ok
def header(fn):
    op = gzip.open if fn.endswith(".gz") else open
    with op(fn, "rt") as f:
        deck = f.readline().split()[1:]; up = f.readline().split()[1]; w = f.readline().split()
    return deck, up, [int(x) for x in w[1:4]], int(w[5])
def show(v, n): return "  ".join("%s = %.5f" % (F(x, n), x / n) for x in v)
for d, name, order in (("ne7", "7-card deck: 2 suits x 2 ranks, 2 Wizards, 1 Jester", ["a1", "a2", "b1", "b2", "W1", "W2", "J1"]),
                       ("ne8", "8-card deck: 3 suits x 2 ranks, 1 Wizard, 1 Jester", ["a1", "a2", "b1", "b2", "c1", "c2", "W1", "J1"]),
                       ("ne11", "W11: 3 suits x 3 ranks, 1 Wizard, 1 Jester", ["a1", "a2", "a3", "b1", "b2", "b3", "c1", "c2", "c3", "W1", "J1"])):
    ok = verified(d); sub = {}
    for fn in sorted(glob.glob(os.path.join(here, d, "p_u*"))):
        base = os.path.basename(fn)
        if base not in ok: print("   (not verified, ignored: %s)" % base); continue
        deck, up, v, n = header(fn); sub.setdefault(up, []).append((base, v, n))
    print("=" * 110); print(name + ", three players, hand size two, round objective"); print("verified pure Nash equilibria by turn-up subgame (seat 1, seat 2, seat 3 = dealer):")
    for up in order:
        for base, v, n in sub.get(up, []): print("   turn-up %-3s %-22s %s" % (up, base, show(v, n)))
        if up not in sub: print("   turn-up %-3s NO verified equilibrium (see REPORT.md)" % up)
    suited = [u for u in order if u[0] in "abc"]
    def assemble(label, choice, ups):
        tot = [0, 0, 0]; N = 0
        for up in ups:
            base, v, n = sub[up][choice.get(up, choice["*"])]; N += n
            for i in range(3): tot[i] += v[i]
        print("   %-58s %s" % (label, show(tot, N))); return [F(x, N) for x in tot]
    print("assembled over the SUITED turn-ups (%d of %d turn-ups; each turn-up is equally likely):" % (len(suited), len(order)))
    a = assemble("S1: file _0 after every suited turn-up", {"*": 0}, suited)
    b = assemble("S2: as S1, but file _1 after turn-up a1", {"*": 0, "a1": 1}, suited)
    c = assemble("S3: file _1 after every suited turn-up", {"*": 1}, suited)
    print("   S2 - S1: " + "  ".join(str(y - x) for x, y in zip(a, b)) + "     S3 - S1: " + "  ".join(str(y - x) for x, y in zip(a, c)))
    if all(u in sub for u in order):
        print("assembled over ALL turn-ups = the whole round:")
        a = assemble("E1: file _0 after every turn-up", {"*": 0}, order)
        b = assemble("E2: as E1, but file _1 after turn-up a1", {"*": 0, "a1": 1}, order)
        c = assemble("E3: file _1 after every turn-up", {"*": 1}, order)
        print("   E2 - E1: " + "  ".join(str(y - x) for x, y in zip(a, b)) + "     E3 - E1: " + "  ".join(str(y - x) for x, y in zip(a, c)))
    else:
        print("whole round: not assembled, because no pure equilibrium was found after turn-up(s) " + ", ".join(u for u in order if u not in sub))
