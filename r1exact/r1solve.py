"""r1solve.py -- exact solution of round 1 of Wizard for n = 3..6; writes out/results_n{n}.json,
equilibrium_n{n}.json and the Monte Carlo policy files.   usage: python3 r1solve.py [n ...]"""
import sys, json, time, os
from r1lib import *

def fs(x):
    x = F(x); return f"{x.numerator}/{x.denominator}" if x.denominator != 1 else str(x.numerator)

def classes(case):
    """(label, representative card, all cards of the class)"""
    U = {'S': case[1] if case[0] == 'S' else None, 'J': 59, 'W': 55}[case[0]]
    out = [('W', [c for c in range(52, 56) if c != U]), ('J', [c for c in range(56, 60) if c != U])]
    if case[0] == 'J':
        out += [('N' + RANKS[r], [r, 13 + r, 26 + r, 39 + r]) for r in range(12, -1, -1)]
    else:
        out += [('T' + RANKS[r], [r]) for r in range(12, -1, -1) if r != U]
        out += [('O' + RANKS[r], [13 + r, 26 + r, 39 + r]) for r in range(12, -1, -1)]
    return out

def class_tab(case, cnt, win):
    """collapse a 60-card table to classes, asserting exchangeability inside each class."""
    out = {}
    for lab, cards in classes(case):
        assert all((cnt[c], win[c]) == (cnt[cards[0]], win[cards[0]]) for c in cards), (case, lab)
        out[lab] = (cnt[cards[0]], win[cards[0]], len(cards))
    return out

def thr_desc(ct, prefix):
    """threshold description of the bid-1 ranks of one suit class group ('T', 'O' or 'N')."""
    R = [r for r in range(13) if prefix + RANKS[r] in ct and ct[prefix + RANKS[r]][0] > 0]
    B = [r for r in R if 7 * ct[prefix + RANKS[r]][1] > 3 * ct[prefix + RANKS[r]][0]]
    if not R: return 'n/a', B, R
    if not B: return 'never', B, R
    if B == R: return 'any', B, R
    if B == [r for r in R if r >= B[0]]: return '>=' + RANKS[B[0]], B, R
    return '{' + ','.join(RANKS[r] for r in B) + '}', B, R

def scenario_stats(sol, policy, pm1_forced=False):
    n = sol['n']
    P, PW, per = joint_all(sol, policy, pm1_forced)
    st = stats_from_joint(n, P, PW)
    out = {k: [fs(x) for x in v] if isinstance(v, list) else fs(v) for k, v in st.items()}
    # conditional on the type of the turned-up card
    grp = {}
    for g, cases in (('suited', [c for c in CASES if c[0] == 'S']), ('jester', [('J',)]), ('wizard', [('W',)])):
        Pg = {h: F(0) for h in P}; PWg = {h: [F(0)] * n for h in P}
        for case in cases:
            tot, winc = per[case]; u = unit(sol, case)
            for h in tot:
                Pg[h] += u * tot[h]; PWg[h] = [PWg[h][i] + u * winc[h][i] for i in range(n)]
        mass = sum(Pg.values())
        sg = stats_from_joint(n, {h: v / mass for h, v in Pg.items()}, {h: [x / mass for x in v] for h, v in PWg.items()})
        grp[g] = {k: [fs(x) for x in v] if isinstance(v, list) else fs(v) for k, v in sg.items()}
        grp[g]['mass'] = fs(mass)
    out['by_turnup'] = grp
    out['joint'] = {''.join(map(str, h)): [fs(P[h])] + [fs(x) for x in PW[h]] for h in P}
    return out, st

def run(n):
    t0 = time.time()
    res = {'n': n}
    # ------------------------------------------------------------ dealer's trump rule (fixed point)
    p0 = prior_only_rule(n)
    p, solW, conv, traj = fixed_point(n)
    assert conv and solW['br'] == p
    V = solW['V']
    trump, avail, w, den, mult = case_setup(('W',), p)
    pc, pw = seat_tables(n, trump, [avail] * n, None, n - 1)
    assert all(V[52] == V[c] for c in (53, 54)) and all(V[56] == V[c] for c in (57, 58, 59))
    res['dealer_rule'] = {
        'own_suit_ranks': [RANKS[r] for r in range(13) if p[r] == 1],
        'p_own': {RANKS[r]: fs(p[r]) for r in range(13)},
        'prior_only_rule_own_ranks': [RANKS[r] for r in range(13) if p0[r] == 1],
        'iteration': [[RANKS[r] for r in range(13) if q[r] == 1] for q in traj] ,
        'V_own': {RANKS[r]: fs(V[r]) for r in range(13)}, 'V_other': {RANKS[r]: fs(V[13 + r]) for r in range(13)},
        'V_wizard': fs(V[52]), 'V_jester': fs(V[56]),
        'q_own': {RANKS[r]: fs(F(pw[r], pc[r])) for r in range(13)}, 'q_other': {RANKS[r]: fs(F(pw[13 + r], pc[13 + r])) for r in range(13)},
        'V_own_no_listening': {RANKS[r]: fs(F(best(pc[r], pw[r]), pc[r])) for r in range(13)},
        'V_other_no_listening': {RANKS[r]: fs(F(best(pc[13 + r], pw[13 + r]), pc[13 + r])) for r in range(13)},
        'min_gap': fs(min(abs(V[r] - V[13 + r]) for r in range(13))),
    }
    # ------------------------------------------------------------ all cases
    sol = solve_all(n, p)
    res['ties'] = []; res['prior_ties'] = []
    eq = {}; pri_out = {}; pol_lines = {'eq': [], 'ni': []}; nonmono = []
    total_mass = F(0); pwin_seat = [F(0)] * n
    agg = {}        # (seat, category) -> [cnt, win] in probability units (aggregated over turn-ups); also suited-only
    for ci, case in enumerate(CASES):
        cs = sol['cases'][case]; cn = case_name(case); u = unit(sol, case)
        for (i, h, c) in cs['ties']: res['ties'].append([cn, i + 1, ''.join(map(str, h)), c])
        # priors
        pri_out[cn] = {}
        for i in range(n):
            cnt, win = cs['pri'][i]
            ct = class_tab(case, cnt, win)
            pri_out[cn][str(i + 1)] = {lab: fs(F(wn, ct_)) for lab, (ct_, wn, m) in ct.items() if ct_ > 0}
            for c in range(60):
                if not cnt[c]: continue
                wf = cs['w'][c] if (cs['w'] is not None and i == n - 1) else 1
                if wf == 0: continue                      # off-path (dealer card, named suit) pair
                cat = 'W' if c >= 52 and c < 56 else 'J' if c >= 56 else ('N' if case[0] == 'J' else 'T' if c < 13 else 'O') + RANKS[c % 13]
                for key in ((i, cat, 'ALL'), (i, cat, {'S': 'SUITED', 'J': 'JESTER', 'W': 'WIZARD'}[case[0]])):
                    a = agg.setdefault(key, [F(0), F(0)]); a[0] += u * wf * cnt[c]; a[1] += u * wf * win[c]
                pwin_seat[i] += u * wf * win[c]
            total_mass += u * sum(cnt[c] * (cs['w'][c] if (cs['w'] is not None and i == n - 1) else 1) for c in range(60)) / n
        for i in range(n):
            cnt, win = cs['pri'][i]
            for c in range(60):
                if cnt[c] and 7 * win[c] == 3 * cnt[c]: res.setdefault('prior_ties', []).append([cn, i + 1, c])
        # equilibrium tables
        eq[cn] = {}
        for i in range(n):
            eq[cn][str(i + 1)] = {}
            casetot = sum(sum(cs['tabs'][(i, h)][0][c] * (cs['w'][c] if (cs['w'] is not None and i == n - 1) else 1) for c in range(60)) for h in histories(i))
            for h in histories(i):
                cnt, win = cs['tabs'][(i, h)]
                hs = ''.join(map(str, h)) or '-'
                tot = sum(cnt[c] * (cs['w'][c] if (cs['w'] is not None and i == n - 1) else 1) for c in range(60))
                ct = class_tab(case, cnt, win)
                e = {'prob_history': fs(F(tot, casetot)), 'reachable': tot > 0}
                if tot > 0:
                    b1 = sum(cnt[c] * (cs['w'][c] if (cs['w'] is not None and i == n - 1) else 1) for c in range(60) if 7 * win[c] > 3 * cnt[c])
                    e['prob_bid1'] = fs(F(b1, tot))
                    e['q'] = {lab: fs(F(wn, c_)) for lab, (c_, wn, m) in ct.items() if c_ > 0}
                    e['bid1'] = [lab for lab, (c_, wn, m) in ct.items() if c_ > 0 and 7 * wn > 3 * c_]
                    e['impossible'] = [lab for lab, (c_, wn, m) in ct.items() if c_ == 0]
                    e['wizard'] = None if ct['W'][0] == 0 else bool(7 * ct['W'][1] > 3 * ct['W'][0])
                    e['jester'] = None if ct['J'][0] == 0 else bool(7 * ct['J'][1] > 3 * ct['J'][0])
                    for pre, nm in (('T', 'trump'), ('O', 'off'), ('N', 'notrump')):
                        if any(l[0] == pre for l in ct):
                            d, B, R = thr_desc(ct, pre)
                            e[nm] = d
                            if d.startswith('{'): nonmono.append([cn, i + 1, hs, nm, d])
                eq[cn][str(i + 1)][hs] = e
                # policy lines for the Monte Carlo program
                for pol in ('eq', 'ni'):
                    S0, S1 = (cs['sets'] if pol == 'eq' else cs['ni_sets'])[(i, h)]
                    m1 = md = 0
                    for c in range(60):
                        if c == (case[1] if case[0] == 'S' else 59 if case[0] == 'J' else 55): continue
                        k = 0 if 52 <= c < 56 else 1 if c >= 56 else (2 + c % 13 if (c < 13 or case[0] == 'J') else 15 + c % 13)
                        if (S1 >> c) & 1: m1 |= 1 << k
                        if ((S0 | S1) >> c) & 1: md |= 1 << k
                    hb = sum(b << j for j, b in enumerate(h))
                    pol_lines[pol].append(f"{ci} {i} {hb} {m1} {md}")
    assert total_mass == 1 and sum(pwin_seat) == 1
    res['prior'] = pri_out
    res['prior_agg'] = {f"{i+1}|{cat}|{g}": [fs(a[0]), fs(a[1]), fs(a[1] / a[0])] for (i, cat, g), a in agg.items()}
    res['pwin_seat'] = [fs(x) for x in pwin_seat]
    res['nonmonotone'] = nonmono
    res['equilibrium'] = eq
    for pol in ('eq', 'ni'):
        with open(f"out/policy_n{n}_{pol}.txt", 'w') as f:
            f.write(f"{n} 1 " + ' '.join(str(int(x)) for x in p) + "\n" + "\n".join(pol_lines[pol]) + "\n")
    # ------------------------------------------------------------ statistics of the scenarios
    sc = {}
    sc['eq'], st_eq = scenario_stats(sol, 'eq')
    assert st_eq['ev'] == seat_values_forward(sol)            # two independent routes to the seat values
    assert st_eq['win'] == pwin_seat
    sc['ni'], st_ni = scenario_stats(sol, 'ni')
    # dealer always names his own suit (common knowledge), Bayesian bidding / prior-threshold bidding
    sol_own = solve_all(n, [F(1)] * 13)
    sc['own_eq'], _ = scenario_stats(sol_own, 'eq'); sc['own_ni'], _ = scenario_stats(sol_own, 'ni')
    # nobody listens AND the dealer uses the rule that is optimal for a non-listener
    sol_po = solve_all(n, p0)
    sc['po_ni'], _ = scenario_stats(sol_po, 'ni'); sc['po_eq'], _ = scenario_stats(sol_po, 'eq')
    # plus/minus-one variant: (i) base strategies, dealer's bid forced; (ii) re-solved fixed point
    sc['pm1_forced'], st_f = scenario_stats(sol, 'eq', pm1_forced=True)
    assert st_f['ev'] == seat_values_forward(sol, pm1=True)
    p1, solW1, conv1, traj1 = fixed_point(n, pm1=True)
    cyc = [p1] if conv1 else traj1[traj1.index(p1):-1]         # the fixed point, or the best-reply limit cycle
    fn = f"enum_rules_n{n}_pm1.json"
    pure_fps = json.load(open(fn))['fixed_points'] if os.path.exists(fn) else None
    closest = None
    if pure_fps is not None:
        for m in pure_fps:
            q = [F(m >> r & 1) for r in range(13)]
            if q not in cyc: cyc.append(q)
        m = json.load(open(fn))['min_regret'][0][0]         # pure rule with the smallest expected dealer regret
        closest = [F(m >> r & 1) for r in range(13)]
        if closest not in cyc: cyc.append(closest)
    pm = {'iteration_converged': conv1, 'pure_fixed_points_among_8192': None if pure_fps is None else
          [[RANKS[r] for r in range(13) if m >> r & 1] for m in pure_fps], 'rules': []}
    def wcase_dealer_ev(V, q):                      # dealer's EV given a Wizard turn-up when he follows rule q
        tot = F(0)
        for d in range(60):
            if d == 55: continue
            if d >= 52: tot += V[d]
            else: tot += q[d % 13] * V[d % 13] + (1 - q[d % 13]) * V[13 + d % 13]
        return tot / 59
    for q in cyc:
        solq = solve_all(n, q, pm1=True)
        scq, stq = scenario_stats(solq, 'eq', pm1_forced=True)
        assert stq['ev'] == seat_values_forward(solq, pm1=True)
        Vq = solve_W(n, q, pm1=True)['V']
        assert fs(wcase_dealer_ev(Vq, q)) == scq['by_turnup']['wizard']['ev'][n - 1]
        gains = [max(Vq[r], Vq[13 + r]) - (q[r] * Vq[r] + (1 - q[r]) * Vq[13 + r]) for r in range(13)]
        pm['rules'].append({'own_suit_ranks': [RANKS[r] for r in range(13) if q[r] == 1], 'is_fixed_point': solve_W(n, q, pm1=True)['br'] == q,
                            'is_min_regret_pure_rule': q == closest, 'on_best_reply_cycle_from_prior_only_rule': (not conv1) and q in traj1[traj1.index(p1):-1],
                            'stats': scq, 'max_gain_from_deviation': fs(max(gains)), 'mean_gain_from_deviation': fs(sum(4 * g for g in gains) / 59),
                            'V_own': {RANKS[r]: fs(Vq[r]) for r in range(13)}, 'V_other': {RANKS[r]: fs(Vq[13 + r]) for r in range(13)}})
    # dealer's best trump reply in the variant when the others keep their base-equilibrium strategies
    Vb = dealer_values(n, solW['tabs'], pm1=True)
    pm['dealer_ev_wizard_base_rule_forced'] = fs(wcase_dealer_ev(Vb, p))
    pm['dealer_ev_wizard_bestreply_to_base'] = fs(wcase_dealer_ev(Vb, [F(1) if Vb[r] > Vb[13 + r] else F(0) for r in range(13)]))
    pm['bestreply_to_base_own_ranks'] = [RANKS[r] for r in range(13) if Vb[r] > Vb[13 + r]]
    pm['dealer_ev_wizard_base_game'] = fs(wcase_dealer_ev(V, p))
    res['pm1'] = pm
    res['scenarios'] = sc
    res['seconds'] = round(time.time() - t0, 2)
    json.dump(res, open(f"out/results_n{n}.json", 'w'))
    # ------------------------------------------------------------ public equilibrium file
    pub = {'n': n,
           'conventions': {'seats': 'seat 1 = left of dealer (bids first, leads), seat n = dealer',
                           'history': 'string of the bids of seats 1..i-1 ("-" = none yet)',
                           'classes': 'W Wizard, J Jester, T<r> trump of rank r, O<r> non-trump of rank r (a trump exists), N<r> suited card when there is no trump',
                           'turnups': 'S<r> = suited card of rank r turned up (its suit is trump); J = Jester (no trump); W = Wizard (dealer names trump; classes are relative to the named suit; for the dealer T<r> means "named my own suit", O<r> "named another suit")',
                           'bid': 'bid 1 iff q > 3/7 (q = exact conditional win probability, given as a fraction); exact ties would bid 0',
                           'thresholds': "'any' = every card of that kind, 'never', '>=x' = rank x or higher, 'n/a' = no such card can occur"},
           'dealer_trump_rule_when_wizard_turned_up': res['dealer_rule'],
           'ties_q_equal_3_7': res['ties'],
           'turnups': eq}
    json.dump(pub, open(f"equilibrium_n{n}.json", 'w'), indent=1)
    print(f"n={n}: done in {time.time()-t0:.1f}s; rule: {rule_str(p)}; ties: {len(res['ties'])}; non-threshold sets: {len(nonmono)}")
    print("   EV eq:", [f"{float(F(x)):.4f}" for x in sc['eq']['ev']], " EV ni:", [f"{float(F(x)):.4f}" for x in sc['ni']['ev']])
    return res

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    for n in ([int(a) for a in sys.argv[1:]] or [3, 4, 5, 6]): run(n)
