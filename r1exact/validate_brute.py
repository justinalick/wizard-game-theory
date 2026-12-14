"""Compare the fast exact method (r1lib) with the brute-force ground truth (brute.c output), exactly."""
import sys
from r1lib import *

def load(fn):
    cfgs = {}; agg = {'TOTAL': {}, 'STATS': {}, 'SUM': {}, 'ALLHIT': {}, 'JOINT': {}}; cur = None; hdr = None
    for line in open(fn):
        f = line.split()
        if f[0] == 'N': hdr = (int(f[1]), int(f[3]))
        elif f[0] == 'CFG': cur = cfgs.setdefault((int(f[1]), int(f[2])), {'T': {}, 'P': {}})
        elif f[0] == 'T': cur['T'][(int(f[1]), int(f[2]), int(f[3]))] = (int(f[4]), int(f[5]))
        elif f[0] == 'P': cur['P'][(int(f[1]), int(f[2]))] = (int(f[3]), int(f[4]))
        else: agg[f[0]].setdefault(int(f[1]), []).append([int(x) for x in f[2:]])
    return hdr, cfgs, agg

def canon(U, trump):
    """card relabelling of a real configuration onto its canonical case."""
    m = list(range(60))
    if U < 52:
        case = ('S', U % 13); t = U // 13
    elif U < 56:
        case = ('W',); t = trump; m[U], m[55] = 55, U
    else:
        case = ('J',); t = None; m[U], m[59] = 59, U
    if t is not None:
        order = [t] + [s for s in range(4) if s != t]          # real suit order[k] -> canonical suit k
        for k, s in enumerate(order):
            for r in range(13): m[13 * s + r] = 13 * k + r
    return case, m

def compare(n, fn, p):
    (bn, D), cfgs, agg = load(fn)
    assert bn == n
    sol = solve_all(n, p)
    nT = nP = 0
    for (U, trump), d in cfgs.items():
        case, m = canon(U, trump); cs = sol['cases'][case]
        # every table entry of the brute force must equal the fast one ...
        seen = set()
        for (i, hb, c), (cn, wn) in d['T'].items():
            h = tuple((hb >> j) & 1 for j in range(i))
            fc, fw = cs['tabs'][(i, h)]
            assert (fc[m[c]], fw[m[c]]) == (cn, wn), (U, trump, i, h, c, cn, wn, fc[m[c]], fw[m[c]])
            seen.add((i, h, m[c])); nT += 1
        # ... and the fast method must have no further non-zero entries
        for (i, h), (fc, fw) in cs['tabs'].items():
            for c in range(60):
                if fc[c]: assert (i, h, c) in seen, (U, trump, i, h, c)
        for (i, c), (cn, wn) in d['P'].items():
            fc, fw = cs['pri'][i]
            assert (fc[m[c]], fw[m[c]]) == (cn, wn), ('prior', U, trump, i, c)
            nP += 1
    print(f"n={n}: {len(cfgs)} real configurations, {nT} (seat,history,card) table entries and {nP} prior entries: ALL EQUAL")
    if len(cfgs) == 72:
        # aggregate statistics
        for pol, name in ((0, 'eq'), (1, 'ni')):
            P, PW, per = joint_all(sol, name)
            st = stats_from_joint(n, P, PW)
            tot = agg['TOTAL'][pol][0][0]
            assert tot == 12 * D * 60 * perm(59, n)
            for (j, sc, b1, hit, w) in agg['STATS'][pol]:
                assert (F(sc, tot), F(b1, tot), F(hit, tot), F(w, tot)) == (st['ev'][j], st['bid1'][j], st['hit'][j], st['win'][j]), (pol, j)
            for (k, x) in agg['SUM'][pol]: assert F(x, tot) == st['dist'][k]
            assert F(agg['ALLHIT'][pol][0][0], tot) == st['allhit']
            for row in agg['JOINT'][pol]:
                hb = row[0]; h = tuple((hb >> j) & 1 for j in range(n))
                assert F(row[1], tot) == P[h] and all(F(row[2 + i], tot) == PW[h][i] for i in range(n)), (pol, h)
            if pol == 0: assert st['ev'] == seat_values_forward(sol)
            print(f"   policy {name}: seat EVs, P(bid 1), P(hit), P(win), bid-sum distribution, P(all hit), full joint (history, winner): ALL EQUAL")
            print("      seat EV:", [f"{float(x):.6f}" for x in st['ev']])
    # the dealer's trump rule verified from brute-force numbers only (every Wizard configuration present in the file):
    # with named suit t, a dealer card of suit t is "own suit", a card of another suit is "another suit".
    ok = True; mingap = None; nw = 0
    for (U, t), d in cfgs.items():
        if not 52 <= U < 56: continue
        nw += 1; T = d['T']; V = {}
        for c in range(60):
            if c == U: continue
            num = den = 0
            for hb in range(1 << (n - 1)):
                if (n - 1, hb, c) in T:
                    c_, w_ = T[(n - 1, hb, c)]; den += c_; num += max(20 * c_ - 30 * w_, 40 * w_ - 10 * c_)
            V[c] = F(num, den)
        for r in range(13):
            own = V[13 * t + r]; oth = [V[13 * s_ + r] for s_ in range(4) if s_ != t]
            ok &= (oth[0] == oth[1] == oth[2])
            ok &= (own > oth[0]) if p[r] == 1 else (own < oth[0]) if p[r] == 0 else (own == oth[0])
            g = abs(own - oth[0]); mingap = g if mingap is None else min(mingap, g)
        ok &= len({V[c] for c in range(52, 56) if c != U}) == 1 and len({V[c] for c in range(56, 60)}) == 1
    if nw:
        print(f"   dealer's trump rule is a strict best reply for every rank, checked on the brute-force tables of {nw} Wizard configuration(s): {ok}; "
              f"smallest |V_own - V_other| = {float(mingap):.4f} points")
        assert ok
    return sol

if __name__ == '__main__':
    n = int(sys.argv[1]); fn = sys.argv[2]
    p, _, conv, _ = fixed_point(n)
    assert conv
    compare(n, fn, p)
