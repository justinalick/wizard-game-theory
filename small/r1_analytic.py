#!/usr/bin/env python3
"""Analytic solution of round 1 (one card each, no play decisions) and comparison with the CFR output.

usage: r1_analytic.py NS NR NW NJ strategy.csv [out.json]

Round 1 has no payoff interaction: seat i's score depends only on his own bid and on whether his card wins.
With posterior win probability q, bidding 1 is worth 40q-10 and bidding 0 is worth 20-30q, so the optimal bid is
1 iff q > 3/7.  Seat 1 uses the prior, seat 2 conditions on seat 1's bid, seat 3 on both.  When the upcard is a
Wizard the dealer (seat 3) names the suit s maximising E[max(20-30q, 40q-10)], the expectation being over the two
bids he will hear, q his posterior after hearing them.  Seats 1 and 2 update on the named suit (prior weight
nu(s | dealer card)).
The trick rule is re-implemented here independently of wizard.h.
Checks performed on the CFR strategy (CSV written by `wz dump`):
  A. suited/Jester upcards: sequential posterior thresholds vs CFR bids at every reachable information set;
  B. Wizard upcard: given CFR's naming strategy nu, posterior thresholds vs CFR bids, and nu's support must lie in
     argmax_s EV(s | card);
  C. fixed-point iteration nu <- BR(nu) from several starting points, to see whether the naming equilibrium is unique.
"""
import sys, csv, json, itertools
NS, NR, NW, NJ = map(int, sys.argv[1:5])
NSU = NS * NR; NC = NSU + NW + NJ; TW = NSU; TJ = NSU + 1
TH = 3.0 / 7.0; EPS = 1e-9
def ctype(c): return c if c < NSU else (TW if c < NSU + NW else TJ)
def suit(c): return c // NR if c < NSU else ('W' if c < NSU + NW else 'J')
def tname(t):
    if t == TW: return 'W'
    if t == TJ: return 'J'
    return 'abcd'[t // NR] + str(t % NR + 1)
def winner(cards, trump):
    for i, c in enumerate(cards):
        if suit(c) == 'W': return i
    nj = [i for i, c in enumerate(cards) if suit(c) != 'J']
    if not nj: return 0
    led = suit(cards[nj[0]]); best = None
    for i in nj:
        s = suit(cards[i]); key = (2 if s == trump else 1 if s == led else 0, cards[i] % NR)
        if best is None or key > best[0]: best = (key, i)
    return best[1]

cfr = {}
with open(sys.argv[5]) as f:
    for row in csv.DictReader(f):
        key = (row['phase'], int(row['seat']), int(row['u']), int(row['t']), int(row['h0']), int(row['b0']), int(row['b1']))
        cfr[key] = [float(row['p%d' % i]) for i in range(4)]

def deals_for(u):
    cards = [c for c in range(NC) if c != u]
    return [(a, b, c) for a in cards for b in cards if b != a for c in cards if c != a and c != b]

def solve_bids(u, t, omega, report, tag):
    """Sequential posterior-threshold bids for upcard id u, trump t, prior weight omega[type of dealer card].
    Returns (P1, P2, P3, value3) with P1[ty], P2[(ty,b1)], P3[(ty,b1,b2)] = prob of bidding 1 and
    value3[ty] = dealer's expected score given his card (only meaningful with omega as naming weights).
    Ties (q == 3/7) and unreachable information sets take the CFR probability."""
    ut = ctype(u); deals = deals_for(u); win = [winner(d, t) for d in deals]
    types = sorted(set(ctype(c) for c in range(NC) if c != u))
    def decide(q, den, key):
        c = cfr[key][1]
        if den <= 0: report['unreached'] += 1; return c, None
        if abs(q - TH) < EPS: report['ties'] += 1; return c, 'tie'
        a = 1.0 if q > TH else 0.0
        report['checked'] += 1
        if abs(a - c) > 0.5:          # CFR's (rounded) bid differs from the analytic bid
            report['mismatch'] += 1; report['mismatches'].append(dict(tag=tag, key=str(key), q=q, cfr_p1=c))
        report['max_dev_from_pure'] = max(report['max_dev_from_pure'], abs(a - c))   # residual probability on the other bid
        return a, None
    P1 = {}
    for ty in types:
        num = den = 0.0
        for d, w in zip(deals, win):
            if ctype(d[0]) == ty: wt = omega[ctype(d[2])]; den += wt; num += wt * (w == 0)
        P1[ty], _ = decide(num / den if den > 0 else 0, den, ('B', 0, ut, t, ty, -1, -1))
    P2 = {}
    for ty in types:
        for b1 in (0, 1):
            num = den = 0.0
            for d, w in zip(deals, win):
                if ctype(d[1]) == ty:
                    p1 = P1[ctype(d[0])]; wt = omega[ctype(d[2])] * (p1 if b1 else 1 - p1); den += wt; num += wt * (w == 1)
            P2[(ty, b1)], _ = decide(num / den if den > 0 else 0, den, ('B', 1, ut, t, ty, b1, -1))
    P3 = {}; val3 = {}
    for ty in types:
        tot = 0.0; ev = 0.0
        for b1 in (0, 1):
            for b2 in (0, 1):
                num = den = 0.0
                for d, w in zip(deals, win):
                    if ctype(d[2]) == ty:
                        p1 = P1[ctype(d[0])]; p2 = P2[(ctype(d[1]), b1)]
                        wt = (p1 if b1 else 1 - p1) * (p2 if b2 else 1 - p2); den += wt; num += wt * (w == 2)
                q = num / den if den > 0 else 0
                # the dealer's own reach (naming weight) also decides whether the information set is reachable
                P3[(ty, b1, b2)], _ = decide(q, den * omega[ty], ('B', 2, ut, t, ty, b1, b2))
                if den > 0: tot += den; ev += den * max(20 - 30 * q, 40 * q - 10)
        val3[ty] = ev / tot if tot > 0 else None
    return P1, P2, P3, val3

def new_report(): return dict(checked=0, mismatch=0, ties=0, unreached=0, max_dev_from_pure=0.0, mismatches=[])
out = {}
# ---- A. suited and Jester upcards
repA = new_report(); thr_table = []
ups = list(range(NR)) + ([NSU + NW] if NJ > 0 else [])
for u in ups:
    t = 0 if u < NSU else -1
    types = sorted(set(ctype(c) for c in range(NC) if c != u))
    P1, P2, P3, _ = solve_bids(u, t, {ty: 1.0 for ty in range(NSU + 2)}, repA, 'u=%s' % tname(ctype(u)))
    thr_table.append(dict(upcard=tname(ctype(u)), trump=('a' if t == 0 else 'none'),
                          seat1_bid1=[tname(ty) for ty in types if P1[ty] > 0.5],
                          seat2_bid1_after0=[tname(ty) for ty in types if P2[(ty, 0)] > 0.5],
                          seat2_bid1_after1=[tname(ty) for ty in types if P2[(ty, 1)] > 0.5],
                          seat3_bid1_after00=[tname(ty) for ty in types if P3[(ty, 0, 0)] > 0.5],
                          seat3_bid1_after10=[tname(ty) for ty in types if P3[(ty, 1, 0)] > 0.5],
                          seat3_bid1_after01=[tname(ty) for ty in types if P3[(ty, 0, 1)] > 0.5],
                          seat3_bid1_after11=[tname(ty) for ty in types if P3[(ty, 1, 1)] > 0.5]))
out['A_suited_and_jester_upcards'] = dict(report=repA, thresholds=thr_table)
print('A. suited/Jester upcards: %d reachable infosets checked, %d mismatches, %d exact ties, %d unreachable; max |CFR prob - analytic bid| %.2e'
      % (repA['checked'], repA['mismatch'], repA['ties'], repA['unreached'], repA['max_dev_from_pure']))
for r in thr_table: print('   ', json.dumps(r))

# ---- B. Wizard upcard
if NW > 0:
    u = NSU; types = sorted(set(ctype(c) for c in range(NC) if c != u))
    nu = {ty: cfr[('N', 2, TW, -1, ty, -1, -1)][:NS] for ty in types}
    def dealer_ev(nu_cur, rep):
        """EV(s | dealer card type) for every s, the other seats using posterior thresholds under nu_cur."""
        ev = {ty: [None] * NS for ty in types}; strat = {}
        for s in range(NS):
            omega = {ty: nu_cur[ty][s] for ty in types}
            if sum(omega.values()) <= 0: omega = {ty: 1.0 for ty in types}   # off-path suit: others keep the uniform prior
            P1, P2, P3, _ = solve_bids(u, s, omega, rep, 'u=W,trump=%s' % 'abcd'[s]); strat[s] = (P1, P2, P3)
            deals = deals_for(u); win = [winner(d, s) for d in deals]
            for ty in types:
                tot = 0.0; e = 0.0
                for b1 in (0, 1):
                    for b2 in (0, 1):
                        num = den = 0.0
                        for d, w in zip(deals, win):
                            if ctype(d[2]) == ty:
                                p1 = P1[ctype(d[0])]; p2 = P2[(ctype(d[1]), b1)]
                                wt = (p1 if b1 else 1 - p1) * (p2 if b2 else 1 - p2); den += wt; num += wt * (w == 2)
                        if den > 0:
                            q = num / den; tot += den; e += den * max(20 - 30 * q, 40 * q - 10)
                ev[ty][s] = e / tot
        return ev, strat
    repB = new_report(); ev, _ = dealer_ev(nu, repB)
    name_rows = []; bad = 0; notown = 0; nsuited = 0
    for ty in types:
        best = max(ev[ty]); supp = [s for s in range(NS) if nu[ty][s] > 1e-6]
        ok = all(ev[ty][s] >= best - 1e-6 for s in supp); bad += (not ok)
        own = ty // NR if ty < NSU else None
        if own is not None:
            nsuited += 1
            if ev[ty][own] < best - 1e-6: notown += 1
        name_rows.append(dict(card=tname(ty), nu=[round(x, 6) for x in nu[ty]], EV_by_suit=[round(x, 6) for x in ev[ty]],
                              own_suit=('abcd'[own] if own is not None else None), support_is_argmax=ok))
    out['B_wizard_upcard'] = dict(report=repB, naming=name_rows, naming_violations=bad,
                                  suited_cards_whose_own_suit_is_not_optimal=notown, suited_cards=nsuited)
    print('B. Wizard upcard: %d reachable bid infosets checked, %d mismatches, %d ties, %d unreachable; max |CFR prob - analytic bid| %.2e; naming-support violations %d'
          % (repB['checked'], repB['mismatch'], repB['ties'], repB['unreached'], repB['max_dev_from_pure'], bad))
    print('   dealer cards whose own suit is NOT an optimal trump: %d of %d suited cards' % (notown, nsuited))
    for r in name_rows: print('   ', json.dumps(r))
    # ---- C. fixed-point iteration on the naming strategy
    def own_suit_nu():
        return {ty: ([1.0 if s == ty // NR else 0.0 for s in range(NS)] if ty < NSU else [1.0 / NS] * NS) for ty in types}
    def next_suit_nu():
        return {ty: ([1.0 if s == (ty // NR + 1) % NS else 0.0 for s in range(NS)] if ty < NSU else [1.0 / NS] * NS) for ty in types}
    def uniform_nu(): return {ty: [1.0 / NS] * NS for ty in types}
    starts = {'own_suit': own_suit_nu(), 'uniform': uniform_nu(), 'next_suit': next_suit_nu(), 'cfr': {ty: list(nu[ty]) for ty in types}}
    fp = {}
    for name, cur in starts.items():
        hist = []
        for it in range(40):
            evc, _ = dealer_ev(cur, new_report())
            nxt = {}
            for ty in types:
                best = max(evc[ty]); arg = [s for s in range(NS) if evc[ty][s] >= best - 1e-9]
                nxt[ty] = [1.0 / len(arg) if s in arg else 0.0 for s in range(NS)]
            diff = max(abs(nxt[ty][s] - cur[ty][s]) for ty in types for s in range(NS)); hist.append(diff); cur = nxt
            if diff < 1e-12: break
        evc, _ = dealer_ev(cur, new_report())
        val = sum(max(evc[ty]) * tmul for ty, tmul in ((ty, (1 if ty < NSU else (NW - 1 if ty == TW else NJ))) for ty in types)) / (NC - 1)
        fp[name] = dict(converged=(hist[-1] < 1e-12), iterations=len(hist), dealer_value_given_W_up=val,
                        naming={tname(ty): [round(x, 4) for x in cur[ty]] for ty in types},
                        l1_distance_to_cfr_naming=sum(abs(cur[ty][s] - nu[ty][s]) for ty in types for s in range(NS)))
        print('C. fixed point from %-9s: converged=%s after %d iterations, dealer value | W up = %.5f, L1 distance to CFR naming = %.4f'
              % (name, fp[name]['converged'], len(hist), val, fp[name]['l1_distance_to_cfr_naming']))
    out['C_naming_fixed_points'] = fp
if len(sys.argv) > 6:
    json.dump(out, open(sys.argv[6], 'w'), indent=1)
