"""r1lib.py -- exact solution of round 1 of Wizard (forward induction + dealer's trump fixed point).

Seats are 0-indexed internally (seat 0 leads, seat n-1 = dealer); all printed output is 1-indexed.
Canonical turn-up cases (the three/four non-trump suits, the Wizards and the Jesters are exchangeable):
   ('S', u)  turned-up card = rank u of suit 0, trump = suit 0            (stands for 4 real cards)
   ('J',)    turned-up card = a Jester (id 59), no trump                  (stands for 4 real cards)
   ('W',)    turned-up card = a Wizard (id 55), the dealer named suit 0   (stands for 4 cards x 4 named suits)
In case ('W',) a deal carries the weight sigma(suit 0 | dealer's card), where sigma is the dealer's rule:
   suited dealer card of rank r: names his own suit with probability p[r], each other suit with (1-p[r])/3;
   Wizard / Jester: each suit with probability 1/4.
"""
import itertools
from fractions import Fraction as F
from math import lcm, perm
from wizcore import *

CASES = [('S', u) for u in range(13)] + [('J',), ('W',)]

def case_name(case):
    return 'S' + RANKS[case[1]] if case[0] == 'S' else case[0]

def rule_weights(p):
    """integer weights proportional to sigma(suit 0 | card) and their common scale `den` (weight den <=> prob. 1)."""
    den = 12 * lcm(*[F(x).denominator for x in p])
    W = [0] * 60
    for c in range(52):
        r = c % 13
        v = (F(p[r]) if c < 13 else (1 - F(p[r])) / 3) * den
        assert v.denominator == 1
        W[c] = int(v)
    for c in range(52, 60): W[c] = den // 4
    return W, den

DECK = ALL          # validation only: a reduced deck (bitmask) can be substituted to brute-force n = 5, 6

def case_setup(case, p=None):
    """-> (trump, avail, w, den, mult): mult = number of real (turn-up, named trump) configurations represented."""
    if case[0] == 'S': return 0, DECK & ~(1 << case[1]), None, 1, 4
    if case[0] == 'J': return -1, DECK & ~(1 << 59), None, 1, 4
    W, den = rule_weights(p)
    return 0, DECK & ~(1 << 55), W, den, 16

def histories(k):
    return list(itertools.product((0, 1), repeat=k))

def forward(n, trump, avail, w):
    """Forward induction. tabs[(i,h)] = (cnt, win) per own card; sets[(i,h)] = (bid-0 mask, bid-1 mask);
    ties = list of (i, h, card) with q exactly 3/7 (convention: bid 0)."""
    tabs, sets, ties = {}, {}, []
    for i in range(n):
        for h in histories(i):
            T = [sets[(j, h[:j])][h[j]] for j in range(i)] + [avail] * (n - i)
            if any(t == 0 for t in T[:i]):
                cnt = win = [0] * 60                     # history has probability zero
            else:
                cnt, win = seat_tables(n, trump, T, w, i)
            S0 = S1 = 0
            for c in range(60):
                if cnt[c] > 0:
                    d = 7 * win[c] - 3 * cnt[c]
                    if d > 0: S1 |= 1 << c
                    else:
                        S0 |= 1 << c
                        if d == 0: ties.append((i, h, c))
            tabs[(i, h)] = (cnt, win); sets[(i, h)] = (S0, S1)
    return tabs, sets, ties

def prior_tables(n, trump, avail, w):
    """prior (no bid information) cnt/win per seat and own card."""
    return [seat_tables(n, trump, [avail] * n, w, i) for i in range(n)]

def prior_policy(n, pri):
    """history-independent policy: bid 1 iff prior q > 3/7."""
    sets = {}
    for i in range(n):
        cnt, win = pri[i]
        S0 = S1 = 0
        for c in range(60):
            if cnt[c] > 0:
                if 7 * win[c] > 3 * cnt[c]: S1 |= 1 << c
                else: S0 |= 1 << c
        for h in histories(i): sets[(i, h)] = (S0, S1)
    return sets

def best(cnt, win):
    """score numerator of the better bid: max(20 cnt - 30 win, 40 win - 10 cnt)."""
    return max(20 * cnt - 30 * win, 40 * win - 10 * cnt)

def dealer_values(n, tabs, pm1=False):
    """V[d] = dealer's expected score holding card d (canonical frame: trump = suit 0), listening to the bids.
    pm1=True: the dealer may not make the bids sum to 1 (plus/minus-one variant)."""
    V = {}
    for d in range(60):
        num = den = 0
        for h in histories(n - 1):
            cnt, win = tabs[(n - 1, h)]
            c, w_ = cnt[d], win[d]
            if c == 0: continue
            den += c
            if pm1 and sum(h) == 0: num += 20 * c - 30 * w_
            elif pm1 and sum(h) == 1: num += 40 * w_ - 10 * c
            else: num += best(c, w_)
        if den: V[d] = F(num, den)
    return V

def best_response(V):
    """dealer's best reply: p[r] = 1 (own suit) / 0 (another suit) / 1/4 (exact tie -> uniform over 4 suits)."""
    p = []
    for r in range(13):
        own, oth = V[r], V[13 + r]
        assert V[13 + r] == V[26 + r] == V[39 + r]       # the three other suits are exchangeable
        p.append(F(1) if own > oth else F(0) if own < oth else F(1, 4))
    return p

def solve_W(n, p, pm1=False):
    trump, avail, w, den, mult = case_setup(('W',), p)
    tabs, sets, ties = forward(n, trump, avail, w)
    V = dealer_values(n, tabs, pm1)
    return dict(tabs=tabs, sets=sets, ties=ties, V=V, br=best_response(V), w=w, den=den, mult=mult, trump=trump, avail=avail)

def prior_only_rule(n):
    """dealer's optimal rule if he could NOT listen to the bids (a pure decision problem): start of the iteration."""
    trump, avail, w, den, mult = case_setup(('W',), [F(1)] * 13)
    cnt, win = seat_tables(n, trump, [avail] * n, None, n - 1)
    p = []
    for r in range(13):
        own = F(best(cnt[r], win[r]), cnt[r]); oth = F(best(cnt[13 + r], win[13 + r]), cnt[13 + r])
        p.append(F(1) if own > oth else F(0) if own < oth else F(1, 4))
    return p

def fixed_point(n, p0=None, pm1=False, verbose=False, maxit=50):
    """iterate dealer best replies from p0; returns (p, solution, converged, trajectory)."""
    p = p0 if p0 is not None else prior_only_rule(n)
    seen = [p]
    for it in range(maxit):
        sol = solve_W(n, p, pm1)
        if verbose: print('  iter', it, rule_str(p), '-> BR', rule_str(sol['br']))
        if sol['br'] == p: return p, sol, True, seen
        p = sol['br']
        if p in seen: return p, solve_W(n, p, pm1), False, seen + [p]
        seen.append(p)
    return p, sol, False, seen

def rule_str(p):
    own = [RANKS[r] for r in range(13) if p[r] == 1]
    mix = [f"{RANKS[r]}:{p[r]}" for r in range(13) if p[r] not in (0, 1)]
    return 'own suit iff rank in {' + ','.join(own) + '}' + (' mixed ' + ','.join(mix) if mix else '')

def policy_joint(n, trump, avail, w, sets):
    """exact joint table of (full bid history, winner seat) under a policy.
    returns tot[h], winc[h][i]  (weighted deal counts; in case W the dealer weight is included)."""
    tot, winc = {}, {}
    for h in histories(n):
        T = [sets[(j, h[:j])][h[j]] for j in range(n)]
        if any(t == 0 for t in T):
            tot[h] = 0; winc[h] = [0] * n; continue
        ws, ts = [], []
        for i in range(n):
            cnt, win = seat_tables(n, trump, T, w, i)
            if w is not None and i == n - 1:
                ts.append(sum(cnt[c] * w[c] for c in range(60))); ws.append(sum(win[c] * w[c] for c in range(60)))
            else:
                ts.append(sum(cnt)); ws.append(sum(win))
        assert all(t == ts[0] for t in ts), (h, ts)
        assert sum(ws) == ts[0], (h, ws, ts)                # exactly one player wins the trick
        tot[h] = ts[0]; winc[h] = ws
    return tot, winc

# ------------------------------------------------------------------------------------------------ full solution
def solve_all(n, p=None, pm1=False):
    """Solve every canonical turn-up case. p = dealer rule (default: the fixed point found by best-reply iteration).
    Returns dict: p, converged, cases[case] = dict(trump, avail, w, den, mult, tabs, sets, ties, pri, ni_sets)."""
    conv = True; traj = None
    if p is None: p, _, conv, traj = fixed_point(n, pm1=pm1)
    out = dict(n=n, p=p, converged=conv, traj=traj, cases={}, pm1=pm1)
    for case in CASES:
        trump, avail, w, den, mult = case_setup(case, p)
        tabs, sets, ties = forward(n, trump, avail, w)
        pri = prior_tables(n, trump, avail, w)
        out['cases'][case] = dict(trump=trump, avail=avail, w=w, den=den, mult=mult, tabs=tabs, sets=sets, ties=ties,
                                  pri=pri, ni_sets=prior_policy(n, pri))
    return out

def unit(sol, case):
    """probability carried by one unit of (weighted) deal count in a canonical case."""
    cs = sol['cases'][case]
    return F(cs['mult'], cs['den']) / (60 * perm(59, sol['n']))

def joint_all(sol, policy='eq', pm1_forced=False):
    """exact joint distribution of (full bid history, winner) aggregated over all turn-ups.
    policy: 'eq' (equilibrium sets) or 'ni' (prior thresholds).  pm1_forced: the dealer's bid is overridden so that
    the bids never sum to 1 (plus/minus-one variant; everything else unchanged).
    returns P[h] (Fraction), PW[h][i] (Fraction), and the same per case."""
    n = sol['n']; P = {h: F(0) for h in histories(n)}; PW = {h: [F(0)] * n for h in histories(n)}; per = {}
    for case, cs in sol['cases'].items():
        sets = cs['sets'] if policy == 'eq' else cs['ni_sets']
        if pm1_forced:
            sets = dict(sets)
            for h in histories(n - 1):
                S0, S1 = sets[(n - 1, h)]
                if sum(h) == 0: sets[(n - 1, h)] = (S0 | S1, 0)
                elif sum(h) == 1: sets[(n - 1, h)] = (0, S0 | S1)
        tot, winc = policy_joint(n, cs['trump'], cs['avail'], cs['w'], sets)
        u = unit(sol, case); per[case] = (tot, winc)
        for h in tot:
            P[h] += u * tot[h]
            PW[h] = [PW[h][i] + u * winc[h][i] for i in range(n)]
    assert sum(P.values()) == 1
    return P, PW, per

def stats_from_joint(n, P, PW):
    """seat EV, P(bid 1), P(hit), P(win), distribution of the sum of bids, P(all hit) from the joint table."""
    ev = [F(0)] * n; b1 = [F(0)] * n; hit = [F(0)] * n; pwin = [F(0)] * n; dist = [F(0)] * (n + 1); allhit = F(0)
    for h, ph in P.items():
        dist[sum(h)] += ph
        for i in range(n):
            w = PW[h][i]; l = ph - w
            pwin[i] += w
            if h[i]: ev[i] += 30 * w - 10 * l; b1[i] += ph; hit[i] += w
            else: ev[i] += 20 * l - 10 * w; hit[i] += l
            if sum(h) == 1 and h[i]: allhit += w
    return dict(ev=ev, bid1=b1, hit=hit, win=pwin, dist=dist, allhit=allhit)

def seat_values_forward(sol, pm1=False):
    """seat EVs straight from the forward-induction tables (independent of the joint table): sum of max(...)."""
    n = sol['n']; ev = [F(0)] * n
    for case, cs in sol['cases'].items():
        u = unit(sol, case)
        for i in range(n):
            tot = 0
            for h in histories(i):
                cnt, win = cs['tabs'][(i, h)]
                for c in range(60):
                    if not cnt[c]: continue
                    wc = cs['w'][c] if (cs['w'] is not None and i == n - 1) else 1
                    if pm1 and i == n - 1 and sum(h) == 0: v = 20 * cnt[c] - 30 * win[c]
                    elif pm1 and i == n - 1 and sum(h) == 1: v = 40 * win[c] - 10 * cnt[c]
                    else: v = best(cnt[c], win[c])
                    tot += wc * v
            ev[i] += u * tot
    return ev

def prior_aggregate(sol):
    """prior (no bid information) win probabilities aggregated over the turned-up card.
    returns agg[(seat, category, group)] = [probability mass, mass of wins]; category = 'W', 'J', 'T<r>' (trump),
    'O<r>' (non-trump, a trump exists), 'N<r>' (no trump); group = 'ALL' / 'SUITED' / 'JESTER' / 'WIZARD' (turn-up type)."""
    n = sol['n']; agg = {}
    for case, cs in sol['cases'].items():
        u = unit(sol, case); g = {'S': 'SUITED', 'J': 'JESTER', 'W': 'WIZARD'}[case[0]]
        for i in range(n):
            cnt, win = cs['pri'][i]
            for c in range(60):
                if not cnt[c]: continue
                wf = cs['w'][c] if (cs['w'] is not None and i == n - 1) else 1
                if wf == 0: continue                      # off-path (dealer card, named suit) pair
                cat = 'W' if 52 <= c < 56 else 'J' if c >= 56 else ('N' if case[0] == 'J' else 'T' if c < 13 else 'O') + RANKS[c % 13]
                for key in ((i, cat, 'ALL'), (i, cat, g)):
                    a = agg.setdefault(key, [F(0), F(0)]); a[0] += u * wf * cnt[c]; a[1] += u * wf * win[c]
    return agg
