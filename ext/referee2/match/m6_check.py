#!/usr/bin/env python3
"""m6_check.py DUMP SOLVER_OUT [NS NR NW NJ]  -- referee recomputation of a whole miniature match (default M6).

Recomputes from the strategy dump, with the referee's own rules and exact integer arithmetic:
  1. the win probability of every seat in every (round, score state) under the stored profile,
  2. the exact best-response value of one deviating player over the whole match (backward induction
     over score states) and the 'local' best response inside each state,
  3. mixed tables in which one starting seat plays the round-objective profile R (dump label 99,99,99),
  4. the round-objective values and best-response gains of R itself,
  5. negative controls (perturbed profile),
and compares with the STATEX / RESULT / MIXED / COST lines of the solver's output file.
"""
import sys, time, re
from fractions import Fraction as Fr
import refmatch as R
from refmatch import NP, ONE, Fr as _F

def main():
    dump, out = sys.argv[1], sys.argv[2]
    deck = tuple(map(int, sys.argv[3:7])) if len(sys.argv) >= 7 else (2, 2, 1, 1)
    R.setup(*deck)
    t0 = time.process_time()
    print("# referee recomputation: deck %dx%d+%dW+%dJ, %d cards, %d players, %d rounds" % (R.NS, R.NR, R.NW, R.NJ, R.NC, NP, R.NROUNDS))
    print("# dump %s ; solver output %s" % (dump, out))
    tabs = R.parse_dump(dump)
    D = R.DUMPSTAT
    print("# dump: %d information-set lines; exact zeros %d; negative %d; smallest positive probability %.3e; largest normalisation adjustment %.3e"
          % (D['lines'], D['exact_zero'], D['neg'], D['minpos'], D['maxadj'] / ONE))

    # ---- solver numbers
    statex = {}; result = {}; mixed = {}; cost = {}; staterow = {}
    for line in open(out):
        f = line.split()
        if not f: continue
        if f[0] == 'STATEX':
            t = int(f[1]); S = tuple(int(x) // 10 for x in f[2:2 + NP])
            statex[(t, S)] = ([float(x) for x in f[2 + NP:2 + 2 * NP]], [float(x) for x in f[2 + 2 * NP:2 + 3 * NP]])
        elif f[0] == 'STATE' and f[1].isdigit():
            t = int(f[1]); S = tuple(int(x) // 10 for x in f[2:2 + NP])
            staterow[(t, S)] = dict(reach=float(f[2 + NP]), lgain=[float(x) for x in f[4 + 2 * NP:4 + 3 * NP]], cgain=[float(x) for x in f[4 + 3 * NP:4 + 4 * NP]])
        elif f[0] == 'RESULT' and f[1] == 'start':
            result[int(f[3].rstrip(':')) - 1] = (float(f[5]), float(f[8]), float(f[10]))
        elif f[0] == 'MIXED' and len(f) == 2 + NP and set(f[1]) <= set('MR'):
            mixed[f[1]] = [float(x) for x in f[2:]]
        elif f[0] == 'COST':
            m = re.search(r'start seat (\d+) among M players: ([-0-9.]+) pp', line)
            cost[int(m.group(1)) - 1] = float(m.group(2))

    # ---- states
    states = R.enum_states()
    print("\n== score states (referee enumeration: every (bids, tricks) outcome of the earlier rounds, any play) ==")
    ok_states = True
    for t in range(1, R.NROUNDS + 1):
        in_dump = sorted(S for (tt, S) in tabs if tt == t and S != (99,) * NP)
        same = in_dump == states[t]
        ok_states &= same
        print("round %d: referee %d states, dump %d states, identical sets: %s; round-objective table (99,99,99) present: %s"
              % (t, len(states[t]), len(in_dump), same, (t, (99,) * NP) in tabs))
    if not ok_states:
        print("STATE SETS DIFFER");
        for t in range(1, R.NROUNDS + 1):
            in_dump = set(S for (tt, S) in tabs if tt == t and S != (99,) * NP)
            print(" round", t, "missing in dump:", sorted(set(states[t]) - in_dump), "extra in dump:", sorted(in_dump - set(states[t])))

    M = R.Match(tabs, states)
    keep = {}
    v = M.values(keep=keep)
    t1 = time.process_time()
    brv, loc = M.best_responses(v)
    t2 = time.process_time()

    # ---- per-state table
    print("\n== every (round, state): win probability by seat and whole-match best-response value by seat ==")
    print("   (scores by seat of that round, x10 points, relative to seat 1; 'solver' = STATEX line)")
    mdv = mdb = 0.0; ncmp = 0
    for t in range(R.NROUNDS, 0, -1):
        for S in states[t]:
            mine_v = [float(x) for x in v[t][S]]; mine_b = [float(x) for x in brv[t][S]]
            s = "r%d %-12s v %s | br %s" % (t, ','.join(str(10 * x) for x in S), ' '.join('%.12f' % x for x in mine_v), ' '.join('%.12f' % x for x in mine_b))
            if (t, S) in statex:
                sv, sb = statex[(t, S)]
                dv = max(abs(a - b) for a, b in zip(mine_v, sv)); db = max(abs(a - b) for a, b in zip(mine_b, sb))
                mdv = max(mdv, dv); mdb = max(mdb, db); ncmp += 1
                s += " | max|dv| %.1e max|dbr| %.1e" % (dv, db)
            else:
                s += " | (no STATEX line)"
            print(s)
            assert all(b >= a for a, b in zip(v[t][S], brv[t][S])), 'best response below profile value'
            assert sum(v[t][S]) == 1, 'win probabilities do not sum to 1 exactly'
    print("COMPARE states with a STATEX line: %d of %d; max |value - solver| = %.3e; max |best-response value - solver| = %.3e  (solver prints 12 decimals)"
          % (ncmp, sum(len(states[t]) for t in states), mdv, mdb))

    # ---- headline
    S0 = (0,) * NP
    print("\n== CLAIM 1: start-seat win probability and best-response gain of one deviator over the whole match ==")
    for k in range(NP):
        g = brv[1][S0][k] - v[1][S0][k]
        lg = loc[1][S0][k] - v[1][S0][k]
        sres = result.get(k)
        print("start seat %d: win %.12f  best-response win %.12f  gain %.6e = %.7f pp   (round-1 local gain %.3e)   solver: win %s br %s gain %s pp"
              % (k + 1, float(v[1][S0][k]), float(brv[1][S0][k]), float(g), 100 * float(g), float(lg),
                 sres[0] if sres else '-', sres[1] if sres else '-', sres[2] if sres else '-'))
    tg = sum(brv[1][S0][k] - v[1][S0][k] for k in range(NP))
    print("total gain over the three starting seats: %.7f pp" % (100 * float(tg)))
    print("exact rationals (start seat 1 win probability): numerator has %d bits, denominator %d bits" % (v[1][S0][0].numerator.bit_length(), v[1][S0][0].denominator.bit_length()))
    if staterow:
        print("solver STATE row for round 1: local gains %s cumulative gains %s" % (staterow[(1, S0)]['lgain'], staterow[(1, S0)]['cgain']))

    # ---- local gains, reach
    reach = {1: {S0: Fr(1)}}
    for t in range(1, R.NROUNDS):
        reach[t + 1] = {S: Fr(0) for S in states[t + 1]}
        for S in states[t]:
            dist, nd = keep[(t, S)]
            den = nd * ONE ** R.levels_eval(t)
            for (b, tr), p in dist.items():
                reach[t + 1][R.next_state(S, b, tr)] += reach[t][S] * Fr(p, den)
    print("\n== local best-response gain inside each state (deviation in that round only), with reach under the profile ==")
    worst = 0.0; mdl = 0.0; mdr = 0.0
    for t in range(R.NROUNDS, 0, -1):
        for S in states[t]:
            lg = [float(loc[t][S][s] - v[t][S][s]) for s in range(NP)]
            cg = [float(brv[t][S][s] - v[t][S][s]) for s in range(NP)]
            worst = max(worst, max(lg))
            s = "r%d %-12s reach %.6f local %s cumulative %s" % (t, ','.join(str(10 * x) for x in S), float(reach[t][S]), ' '.join('%.2e' % x for x in lg), ' '.join('%.2e' % x for x in cg))
            if (t, S) in staterow:
                sr = staterow[(t, S)]
                # solver prints 3 significant digits; compare on that grid
                dl = max(abs(a - b) for a, b in zip(lg, sr['lgain'])); mdl = max(mdl, dl); mdr = max(mdr, abs(float(reach[t][S]) - sr['reach']))
                s += " | solver local %s" % ' '.join('%.2e' % x for x in sr['lgain'])
            print(s)
    print("largest local gain of one seat in any state: %.3e ; max |local gain - solver STATE row| %.2e ; max |reach - solver| %.2e" % (worst, mdl, mdr))

    # ---- claim 4: R among M
    print("\n== CLAIM 4: one starting seat plays the round-objective profile R (dump label 99,99,99) in every round ==")
    haveR = all((t, (99,) * NP) in tabs for t in range(1, R.NROUNDS + 1))
    if not haveR:
        print("NOT CHECKED: the dump has no R tables")
    else:
        allv = {}
        for m in range(1 << NP):
            vm = M.values(rmask=m)
            allv[m] = vm[1][S0]
            name = ''.join('R' if (m >> k) & 1 else 'M' for k in range(NP))
            sm = mixed.get(name)
            d = max(abs(float(a) - b) for a, b in zip(vm[1][S0], sm)) if sm else float('nan')
            print("MIXED %s %s   solver %s   max|diff| %.1e" % (name, ' '.join('%.9f' % float(x) for x in vm[1][S0]), ' '.join('%.6f' % x for x in sm) if sm else '-', d))
        for k in range(NP):
            c = allv[0][k] - allv[1 << k][k]
            print("COST of playing R at start seat %d among M players: %.6f pp (%.9f -> %.9f)   solver %s pp"
                  % (k + 1, 100 * float(c), float(allv[0][k]), float(allv[1 << k][k]), cost.get(k, '-')))
        full = (1 << NP) - 1
        for k in range(NP):
            c = allv[full ^ (1 << k)][k] - allv[full][k]
            print("GAIN of playing M at start seat %d among R players: %.6f pp (%.9f -> %.9f)" % (k + 1, 100 * float(c), float(allv[full][k]), float(allv[full ^ (1 << k)][k])))
        # R under the round objective: is it what the label says?
        print("-- R under the round objective (expected round score in points; best-response gain of one seat within the round)")
        for t in range(R.NROUNDS, 0, -1):
            tR = M.tab(t, (99,) * NP)
            dist, nd = R.outcome_dist(t, [tR] * NP)
            den = nd * ONE ** R.levels_eval(t)
            vals = [Fr(sum(p * R.score(b[s], tr[s]) for (b, tr), p in dist.items()), den) for s in range(NP)]
            gains = []
            for dev in range(NP):
                tot, nd2 = R.best_response(t, [tR] * NP, dev, lambda b, tr, dev=dev: R.score(b[dev], tr[dev]))
                gains.append(Fr(tot, nd2 * ONE ** R.levels_br(t, dev)) - vals[dev])
            print("round %d: values by seat %s points; best-response gains %s points" % (t, ' '.join('%.6f' % float(x) for x in vals), ' '.join('%.2e' % float(x) for x in gains)))

    # ---- lookup statistics (before the controls)
    L = R.LSTAT
    total_lines = sum(len(tb) for tb in tabs.values())
    print("\n== strategy lookups ==")
    print("distinct identity-level information sets looked up: %d (forced, no dump line: %d); stored lines used: %d of %d in the dump"
          % (L['distinct'], L['forced'], len(L['used']), total_lines))
    print("information sets fixed by a non-trivial suit permutation (two or more permutations reach the same stored line): %d; of these with a strategy that is NOT invariant: %d (largest probability difference %.3e)"
          % (L['multi'], L['stab_mismatch'], L['stab_maxdiff'] / ONE))
    t3 = time.process_time()

    # ---- negative controls
    print("\n== NEGATIVE CONTROLS: perturb the stored profile at one reachable information set, recompute the certificate ==")
    base = [float(brv[1][S0][k] - v[1][S0][k]) for k in range(NP)]
    def control(label, t, S, key, newprobs):
        tb = dict(tabs)
        new = dict(tabs[(t, S)]); old = new[key]
        assert set(newprobs) == set(old) and sum(newprobs.values()) == ONE
        new[key] = newprobs; tb[(t, S)] = new
        M2 = R.Match(tb, states)
        v2 = M2.values(); b2, l2 = M2.best_responses(v2)
        g = [float(b2[1][S0][k] - v2[1][S0][k]) for k in range(NP)]
        lg = [float(l2[t][S][s] - v2[t][S][s]) for s in range(NP)]
        print("%s\n   stored  %s\n   changed %s" % (label, {a: '%.6f' % (p / ONE) for a, p in sorted(old.items())}, {a: '%.6f' % (p / ONE) for a, p in sorted(newprobs.items())}))
        print("   gain by start seat (pp): before %s  after %s ; local gain by seat in that state: before %s after %s"
              % (' '.join('%.6f' % (100 * x) for x in base), ' '.join('%.6f' % (100 * x) for x in g),
                 ' '.join('%.2e' % float(loc[t][S][s] - v[t][S][s]) for s in range(NP)), ' '.join('%.2e' % x for x in lg)))
        return g
    last = R.NROUNDS
    # control A: last round, the most likely state, seat 1's opening bid with the strongest pure preference
    Sbest = max((S for S in states[last]), key=lambda S: reach[last][S])
    cand = [(max(p.values()), k) for k, p in tabs[(last, Sbest)].items() if k[0] == 1 and k[1] == 0]
    key = max(cand)[1]
    old = tabs[(last, Sbest)][key]
    hi = max(old, key=old.get); lo = min(old, key=old.get)
    newp = dict(old); newp[hi] = old[hi] - ONE // 2; newp[lo] = old[lo] + ONE // 2
    gA = control("A. round %d, scores %s (reach %.4f), seat 1 opening bid, hand types %s: move probability 1/2 from bid %d to bid %d"
                 % (last, ','.join(str(10 * x) for x in Sbest), float(reach[last][Sbest]), key[7], hi, lo), last, Sbest, key, newp)
    # control B: round 1, seat 2's bid after a bid by seat 1
    cand = [(max(p.values()), k) for k, p in tabs[(1, S0)].items() if k[0] == 1 and k[1] == 1]
    key = max(cand)[1]
    old = tabs[(1, S0)][key]
    hi = max(old, key=old.get); lo = min(old, key=old.get)
    newp = dict(old); newp[hi] = old[hi] - ONE // 2; newp[lo] = old[lo] + ONE // 2
    gB = control("B. round 1, seat 2 bid, stored key %s: move probability 1/2 from bid %d to bid %d" % (key, hi, lo), 1, S0, key, newp)
    okc = max(gA) > 10 * max(base) + 1e-9 and max(gB) > 10 * max(base) + 1e-9
    print("controls detected (largest gain rises well above the unperturbed certificate): %s" % okc)
    t4 = time.process_time()
    print("\n# CPU seconds: parse+values %.1f, best responses %.1f, mixed tables and R %.1f, controls %.1f, total %.1f" % (t1 - t0, t2 - t1, t3 - t2, t4 - t3, t4 - t0))

if __name__ == '__main__':
    main()
