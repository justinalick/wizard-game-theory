"""make_outputs.py -- turn out/results_n*.json (+ validation logs) into the CSV files and REPORT.md.
Every number printed in REPORT.md is computed here from the solver's exact output."""
import json, csv, os, sys
from fractions import Fraction as F
from math import comb, perm

RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
RI = {r: i for i, r in enumerate(RANKS)}
NS = [3, 4, 5, 6]
R = {n: json.load(open(f"out/results_n{n}.json")) for n in NS}
T37 = F(3, 7)

def d4(x): return f"{float(F(x)):.4f}"
def d2(x): return f"{float(F(x)):.2f}"
def d3(x): return f"{float(F(x)):.3f}"
def fx(x):
    x = F(x); return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"
def ff(a, m):                       # falling factorial a (a-1) ... (a-m+1)
    out = 1
    for k in range(m): out *= (a - k)
    return out
def table(header, rows, align=None):
    out = ['| ' + ' | '.join(header) + ' |', '|' + '|'.join((' ---: ' if (align and align[i] == 'r') else ' --- ') for i in range(len(header))) + '|']
    for r in rows: out.append('| ' + ' | '.join(str(x) for x in r) + ' |')
    return out
def block(lines): return ['```'] + lines + ['```']

SUITED = ['S' + r for r in RANKS]

# ============================================================================================ closed forms (verified)
def closed_wizard(i, others):       # i = seat (1-based); others = unseen other Wizards (3, or 2 if a Wizard is turned up)
    return F(comb(58 - others, i - 1), comb(58, i - 1))
def closed_trump(n, H):             # suited turn-up: H unseen higher trumps, 4 unseen Wizards
    return F(comb(54 - H, n - 1), comb(58, n - 1))
def closed_plain(n, i, L, jes, third):
    """own plain card with L lower cards of its suit unseen; jes = unseen Jesters; third = harmless cards of other
    non-trump suits (26 if a trump exists, 39 if not).  Sum over k = number of leading Jesters."""
    G = jes + L + third
    num = sum(ff(jes, k) * L * ff(G - k - 1, n - 2 - k) for k in range(0, i - 1)) + ff(jes, i - 1) * ff(G - (i - 1), n - i)
    return F(num, ff(58, n - 1))
def closed_jester(n, i, jes):
    return F(ff(jes, n - 1), ff(58, n - 1)) if i == 1 else F(0)

nver = 0
for n in NS:
    pri = R[n]['prior']
    for i in range(1, n + 1):
        for u in range(13):
            d = pri['S' + RANKS[u]][str(i)]
            assert F(d['W']) == closed_wizard(i, 3) and F(d['J']) == closed_jester(n, i, 3); nver += 2
            for r in range(13):
                if r != u:
                    H = (12 - r) - (1 if u > r else 0)
                    assert F(d['T' + RANKS[r]]) == closed_trump(n, H); nver += 1
                assert F(d['O' + RANKS[r]]) == closed_plain(n, i, r, 4, 26); nver += 1
        d = pri['J'][str(i)]
        assert F(d['W']) == closed_wizard(i, 3) and F(d['J']) == closed_jester(n, i, 2); nver += 2
        for r in range(13):
            assert F(d['N' + RANKS[r]]) == closed_plain(n, i, r, 3, 39); nver += 1
        assert F(pri['W'][str(i)]['W']) == closed_wizard(i, 2); nver += 1
    for r in range(13):             # dealer's own priors with a Wizard turned up (3 unseen Wizards, 4 Jesters)
        assert F(pri['W'][str(n)]['T' + RANKS[r]]) == F(comb(55 - (12 - r), n - 1), comb(58, n - 1)); nver += 1
        assert F(pri['W'][str(n)]['O' + RANKS[r]]) == closed_plain(n, n, r, 4, 26); nver += 1
CLOSED_VERIFIED = nver

# consistency of the 13 suited turn-up cases: after relabelling the 12 unseen trumps they are one and the same game
def hmax(n, cn, seat, h):
    e = R[n]['equilibrium'][cn][str(seat)][h]; u = RI[cn[1:]]
    yes = set(); no = set()
    for lab in e['q']:
        if lab[0] != 'T': continue
        r = RI[lab[1:]]; H = (12 - r) - (1 if u > r else 0)
        (yes if lab in e['bid1'] else no).add(H)
    if not yes: return None
    assert all(x > max(yes) for x in no)
    return max(yes)
for n in NS:
    eq = R[n]['equilibrium']
    for seat in range(1, n + 1):
        for h, e0 in eq['S2'][str(seat)].items():
            for cn in SUITED:
                e = eq[cn][str(seat)][h]
                assert e['reachable'] == e0['reachable'] and e['prob_history'] == e0['prob_history']
                if e['reachable']:
                    assert (e['prob_bid1'], e['wizard'], e['jester'], e['off'], e['q']['W']) == (e0['prob_bid1'], e0['wizard'], e0['jester'], e0['off'], e0['q']['W'])
                    assert hmax(n, cn, seat, h) == hmax(n, 'S2', seat, h)

def hrule(m):
    if m is None: return 'never'
    if m >= 11: return 'any trump'
    return f"H<={m}"
def hranks(m):
    """rank form of 'H <= m': (if the turned-up trump is lower than your card, if it is higher)"""
    if m is None: return '-'
    if m >= 11: return 'any'
    return f">={RANKS[12 - m]} (>={RANKS[11 - m]})"

# ============================================================================================ CSV files
def write_csv(fn, header, rows):
    with open(fn, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

rows = []
for n in NS:
    dr = R[n]['dealer_rule']
    for cn, d in R[n]['prior'].items():
        for seat, dd in d.items():
            for lab, q in dd.items():
                onp = 1
                if cn == 'W' and int(seat) == n and lab[0] in 'TO':
                    own = dr['p_own'][lab[1:]] == '1'
                    onp = int(own if lab[0] == 'T' else not own)
                rows.append([n, seat, cn, lab, q, f"{float(F(q)):.6f}", onp])
write_csv('prior_winprob.csv', ['n', 'seat', 'turnup', 'own_card', 'p_win_exact', 'p_win', 'on_equilibrium_path'], rows)

rows = []
for n in NS:
    for k, (mass, wmass, q) in R[n]['prior_agg'].items():
        seat, cat, g = k.split('|')
        rows.append([n, seat, g, cat, f"{float(F(mass)):.6f}", q, f"{float(F(q)):.6f}"])
write_csv('prior_winprob_aggregated.csv', ['n', 'seat', 'turnups_aggregated', 'own_card', 'p_category', 'p_win_exact', 'p_win'], rows)

rows = []
for n in NS:
    for cn, d in R[n]['equilibrium'].items():
        for seat, dd in d.items():
            for h, e in dd.items():
                if not e['reachable']:
                    rows.append([n, cn, seat, h, 0, '', '', '', '', '', '', 'unreachable']); continue
                hm = hmax(n, cn, int(seat), h) if cn[0] == 'S' else ''
                rows.append([n, cn, seat, h, f"{float(F(e['prob_history'])):.6f}", f"{float(F(e['prob_bid1'])):.6f}",
                             {True: 'bid1', False: 'bid0', None: 'n/a'}[e['wizard']], {True: 'bid1', False: 'bid0', None: 'n/a'}[e['jester']],
                             e.get('trump', ''), e.get('off', ''), e.get('notrump', ''), ('' if hm == '' else ('never' if hm is None else hm))])
write_csv('equilibrium_thresholds.csv', ['n', 'turnup', 'seat', 'history', 'p_history', 'p_bid1_given_history', 'wizard', 'jester',
                                         'trump_bid1_ranks', 'offsuit_bid1_ranks', 'notrump_bid1_ranks', 'trump_bid1_iff_unseen_higher_trumps_at_most'], rows)

SCN = {'eq': 'equilibrium', 'ni': 'no_inference (prior thresholds, equilibrium trump rule)',
       'po_ni': 'no_inference + dealer trump rule optimal for a non-listener', 'own_eq': 'dealer always names own suit, Bayesian bids',
       'own_ni': 'dealer always names own suit, prior-threshold bids', 'po_eq': 'non-listener trump rule, Bayesian bids',
       'pm1_forced': 'plus/minus-one variant: equilibrium strategies, dealer bid forced'}
rows = []; rows2 = []; rows3 = []
for n in NS:
    for k, name in SCN.items():
        s = R[n]['scenarios'][k]
        for g, sg in [('ALL', s)] + [(g, s['by_turnup'][g]) for g in ('suited', 'jester', 'wizard')]:
            for i in range(n):
                rows.append([n, name, g, i + 1, sg['ev'][i], f"{float(F(sg['ev'][i])):.6f}", f"{float(F(sg['bid1'][i])):.6f}",
                             f"{float(F(sg['hit'][i])):.6f}", f"{float(F(sg['win'][i])):.6f}"])
            for kk, x in enumerate(sg['dist']): rows2.append([n, name, g, kk, x, f"{float(F(x)):.6f}"])
            rows2.append([n, name, g, 'all_players_hit', sg['allhit'], f"{float(F(sg['allhit'])):.6f}"])
        if k in ('eq', 'ni'):
            for h, v in s['joint'].items():
                rows3.append([n, name, h, sum(map(int, h)), v[0], f"{float(F(v[0])):.8f}"] + [f"{float(F(x)):.8f}" for x in v[1:]] + [''] * (6 - n))
write_csv('seat_values.csv', ['n', 'policy', 'turnups', 'seat', 'ev_exact', 'ev', 'p_bid1', 'p_hit', 'p_win'], rows)
write_csv('bid_sum_distribution.csv', ['n', 'policy', 'turnups', 'sum_of_bids', 'prob_exact', 'prob'], rows2)
write_csv('joint_history_winner.csv', ['n', 'policy', 'bids_seat1..n', 'sum', 'p_history_exact', 'p_history'] + [f"p_history_and_seat{i}_wins" for i in range(1, 7)], rows3)

rows = []
for n in NS:
    dr = R[n]['dealer_rule']
    for r in RANKS:
        rows.append([n, r, 'own suit' if dr['p_own'][r] == '1' else 'another suit', d4(dr['q_own'][r]), d4(dr['q_other'][r]),
                     d4(dr['V_own_no_listening'][r]), d4(dr['V_other_no_listening'][r]), d4(dr['V_own'][r]), d4(dr['V_other'][r]),
                     dr['V_own'][r], dr['V_other'][r]])
write_csv('dealer_trump_rule.csv', ['n', 'dealer_rank', 'equilibrium_choice', 'prior_q_if_own_suit', 'prior_q_if_other_suit', 'EV_own_without_listening',
                                    'EV_other_without_listening', 'EV_own_with_listening', 'EV_other_with_listening', 'EV_own_exact', 'EV_other_exact'], rows)

def chart_rows(n):
    agg = R[n]['prior_agg']; out = []
    for seat in range(1, n + 1):
        for r in RANKS:
            g = lambda cat, grp: (f"{float(F(agg[f'{seat}|{cat}{r}|{grp}'][2])):.6f}" if f'{seat}|{cat}{r}|{grp}' in agg else '')
            out.append([n, seat, r, g('T', 'SUITED'), g('O', 'SUITED'), g('N', 'JESTER'), g('T', 'WIZARD'), g('O', 'WIZARD'), g('T', 'ALL'), g('O', 'ALL')])
    return out
CH = ['n', 'seat', 'own_rank', 'p_win_trump_suited_turnup', 'p_win_offsuit_suited_turnup', 'p_win_notrump_jester_turnup',
      'p_win_trump_wizard_turnup', 'p_win_offsuit_wizard_turnup', 'p_win_trump_all_turnups', 'p_win_offsuit_all_turnups']
write_csv('chart_n4.csv', CH, chart_rows(4))
write_csv('chart_all_n.csv', CH, [r for n in NS for r in chart_rows(n)])

rows = []
for n in NS:
    pm = R[n]['pm1']; sc = R[n]['scenarios']
    base = sc['eq']; fo = sc['pm1_forced']
    rows.append([n, 'base game equilibrium', 'ALL', d4(base['ev'][n - 1]), '', ''])
    rows.append([n, 'variant, equilibrium strategies with dealer bid forced', 'ALL', d4(fo['ev'][n - 1]), d4(F(base['ev'][n - 1]) - F(fo['ev'][n - 1])), fo['ev'][n - 1]])
    for g in ('suited', 'jester', 'wizard'):
        rows.append([n, 'variant, equilibrium strategies with dealer bid forced', g, d4(fo['by_turnup'][g]['ev'][n - 1]),
                     d4(F(base['by_turnup'][g]['ev'][n - 1]) - F(fo['by_turnup'][g]['ev'][n - 1])), fo['by_turnup'][g]['ev'][n - 1]])
    for rl in pm['rules']:
        tag = 'pure variant equilibrium' if rl['is_fixed_point'] else ('closest pure rule (min dealer regret)' if rl['is_min_regret_pure_rule'] else 'rule on best-reply cycle')
        nm = f"variant, dealer names own suit iff rank in {{{','.join(rl['own_suit_ranks'])}}} [{tag}; max regret {d4(rl['max_gain_from_deviation'])}, mean {d4(rl['mean_gain_from_deviation'])}]"
        rows.append([n, nm, 'ALL', d4(rl['stats']['ev'][n - 1]), d4(F(base['ev'][n - 1]) - F(rl['stats']['ev'][n - 1])), rl['stats']['ev'][n - 1]])
        rows.append([n, nm, 'wizard', d4(rl['stats']['by_turnup']['wizard']['ev'][n - 1]),
                     d4(F(base['by_turnup']['wizard']['ev'][n - 1]) - F(rl['stats']['by_turnup']['wizard']['ev'][n - 1])), rl['stats']['by_turnup']['wizard']['ev'][n - 1]])
write_csv('variant_pm1.csv', ['n', 'scenario', 'turnups', 'dealer_ev', 'dealer_loss_vs_base', 'dealer_ev_exact'], rows)
print("CSV files written; closed forms verified on", CLOSED_VERIFIED, "prior entries")

# ============================================================================================ REPORT.md
L = []
def P(*lines): L.extend(lines)
def log(fn):
    return [l.rstrip() for l in open(fn).read().strip().split('\n')] if os.path.exists(fn) else [f"(missing: {fn})"]

EQ = {n: R[n]['scenarios']['eq'] for n in NS}
NI = {n: R[n]['scenarios']['ni'] for n in NS}
def evs(sc, n): return [F(x) for x in sc['ev']]
def first_bidder_m(n): return hmax(n, 'S2', 1, '-')
def nt_first(n): return R[n]['equilibrium']['J']['1']['-']['notrump']
def w_first(n): return R[n]['equilibrium']['W']['1']['-']['trump']
def rule_txt(n):
    own = R[n]['dealer_rule']['own_suit_ranks']
    return 'always names his own suit' if len(own) == 13 else f"names his own suit iff his card is a {own[0]} or higher"
def rule_you(n):
    own = R[n]['dealer_rule']['own_suit_ranks']
    return 'always name your own suit' if len(own) == 13 else f"name your own suit iff your card is a {own[0]} or higher"
for n in NS:                                    # no seat ever faces three earlier 1-bids when n >= 4
    for cn in ('S2', 'J', 'W'):
        for seat in range(4, n + 1):
            for h, e in R[n]['equilibrium'][cn][str(seat)].items():
                if sum(map(int, h)) >= 3: assert not e['reachable']
for n in NS:                                    # facts used in the text below
    own_ = R[n]['dealer_rule']['own_suit_ranks']
    assert (len(own_) == 13) if n == 3 else (own_[0] == str(n))               # "own suit iff rank >= n" (always for n = 3)
    for seat in range(3, n + 1):                    # two or more earlier 1-bids, suited turn-up: no trump bids 1 when n >= 4
        for h, e in R[n]['equilibrium']['S2'][str(seat)].items():
            if e['reachable'] and sum(map(int, h)) >= 2 and n >= 4: assert e['trump'] == 'never' and e['off'] == 'never'
        for h, e in R[n]['equilibrium']['S2'][str(seat)].items():
            if e['reachable'] and sum(map(int, h)) == 1: assert e['wizard']   # one earlier 1-bid: a Wizard always bids 1
    assert R[n]['ties'] == [] and R[n]['prior_ties'] == [] and R[n]['nonmonotone'] == []
    own = R[n]['dealer_rule']['own_suit_ranks']
    assert own == RANKS[13 - len(own):]                                       # the rule is a rank threshold
    for cn, d in R[n]['equilibrium'].items():
        for seat, dd in d.items():
            for h, e in dd.items():
                if e['reachable']: assert e['jester'] in (False, None)        # a Jester never bids 1

def closest_calls():
    best = {}
    for n in NS:
        for cn, d in R[n]['equilibrium'].items():
            for seat, dd in d.items():
                for h, e in dd.items():
                    if not e['reachable']: continue
                    for lab, q in e['q'].items():
                        g = abs(F(q) - T37)
                        if n not in best or g < best[n][0]: best[n] = (g, q, f"n = {n}, turn-up {cn}, seat {seat}, history {h}, card {lab}")
    return best
CC = closest_calls()
CLOSE = min(CC.values())
CLOSE = (CLOSE[0], CLOSE[1], '; '.join(v[2] for v in CC.values() if v[0] == CLOSE[0]))

for h, e in R[4]['equilibrium']['W']['4'].items():
    if e['reachable'] and h != '000': assert F(e['q']['T7']) == 0
# ---- wizard exceptions
def wizard_facts(n):
    """for each turn-up type: histories with >= 2 earlier 1-bids where a Wizard still bids 1; and histories with exactly
    one earlier 1-bid where a Wizard passes."""
    out = {}
    for typ, cn in (('suited', 'S2'), ('Jester', 'J'), ('Wizard', 'W')):
        yes2 = []; no1 = []; no2 = []; unreach = []
        for seat in range(2, n + 1):
            for h, e in R[n]['equilibrium'][cn][str(seat)].items():
                k = sum(map(int, h))
                if not e['reachable']: unreach.append(h); continue
                if e['wizard'] is None: continue
                if k >= 2 and e['wizard']: yes2.append((h, e['q']['W']))
                if k >= 2 and not e['wizard']: no2.append((h, e['q']['W']))
                if k == 1 and not e['wizard']: no1.append((h, e['q']['W']))
                if k == 0: assert e['wizard']
        out[typ] = (yes2, no1, no2, unreach)
    return out
WF = {n: wizard_facts(n) for n in NS}

P("# Round 1 of Wizard solved exactly (n = 3, 4, 5, 6 players)", "",
  "All numbers below are produced by `make_outputs.py` from the exact (integer / rational) output of the solver; decimals are rounded for display only.", "")
# ------------------------------------------------------------------ summary
P("## 0. Summary of the main findings", "")
s1 = EQ[4]; dr4 = R[4]['dealer_rule']
P(f"1. **Solved exactly.** Round 1 has a pure perfect Bayesian equilibrium for every n = 3..6: sequential bids by forward induction on exact posteriors plus a fixed point for the dealer's trump choice when a Wizard is turned up. "
  f"The fixed point is the *only* one among all 8192 pure own-suit/other-suit rules and best-reply iteration reaches it from every one of them. No exact tie q = 3/7 occurs at any information set (closest miss: q = {CLOSE[1]} = {float(F(CLOSE[1])):.5f} against 3/7 = 0.42857; {CLOSE[2]}), and every bid-1 set is a rank threshold.",
  f"2. **Any trump is a strong card.** First bidder, suited turn-up: bid 1 with a Wizard or with a trump that at most m unseen trumps can beat, m = {', '.join(str(first_bidder_m(n)) for n in NS)} for n = 3, 4, 5, 6 "
  f"(in ranks: {'; '.join(hranks(first_bidder_m(n)) for n in NS)}, the bracket applying when the turned-up trump outranks your card); an off-suit card is worth a bid only for n = 3 ({R[3]['equilibrium']['S2']['1']['-']['off']}). "
  f"Jester turn-up (no trump): any suited card {', '.join(nt_first(n).replace('any', '>=2') for n in NS)}. "
  f"Wizard turn-up: a card of the named suit {', '.join(w_first(n) for n in NS)}. A Jester never bids 1.",
  f"3. **Later seats (suited turn-up).** After no earlier 1-bid: bid 1 with a Wizard or (almost) any trump. After exactly one earlier 1-bid: only with a Wizard or one of the very top unseen trumps (the earlier the 1-bid, the higher the bar). "
  f"After two earlier 1-bids (n >= 4): pass with every trump, and pass even with a Wizard except in a few listed histories (section D); for n = 3 the dealer still bids 1 after two 1-bids with a Wizard or a trump with {hrule(hmax(3, 'S2', 3, '11'))}.",
  f"4. **Dealer's trump choice (Wizard turned up).** Equilibrium rule: " + "; ".join(f"n = {n}: {rule_you(n)}" for n in NS) + " (i.e. own suit iff rank >= n, for n >= 4). "
  f"This contradicts the rough check in the brief: with a 7 and n = 4, naming the own suit is worth {d2(dr4['V_own']['7'])} points against {d2(dr4['V_other']['7'])} for another suit, "
  f"because the dealer hears three bids before his own (without listening it would be {d2(dr4['V_own_no_listening']['7'])} against {d2(dr4['V_other_no_listening']['7'])}).",
  "5. **Seat values (expected round-1 score).** " + "; ".join(f"n = {n}: " + ", ".join(d2(x) for x in evs(EQ[n], n)) for n in NS) +
  f". The dealer is worth {', '.join(d2(evs(EQ[n], n)[-1] - evs(EQ[n], n)[0]) for n in NS)} points more than the first bidder (n = 3..6).",
  "6. **Value of listening to the bids** (equilibrium minus prior-threshold bidding): 0 for seat 1 and rising with the seat; for the dealer " +
  ", ".join(d2(evs(EQ[n], n)[-1] - evs(NI[n], n)[-1]) for n in NS) + " points (n = 3..6); for seat 2 " + ", ".join(d2(evs(EQ[n], n)[1] - evs(NI[n], n)[1]) for n in NS) + ".",
  "7. **Bids.** The sum of bids equals 1 with probability " + ", ".join(d3(EQ[n]['dist'][1]) for n in NS) + "; all players hit their bid with probability " +
  ", ".join(d3(EQ[n]['allhit']) for n in NS) + " (prior-threshold bidding: " + ", ".join(d3(NI[n]['allhit']) for n in NS) + ").",
  "8. **Plus/minus-one rule on the dealer** (sum of bids may not equal 1): with everybody else unchanged the dealer's value falls from " +
  ", ".join(d2(evs(EQ[n], n)[-1]) for n in NS) + " to " + ", ".join(d2(F(R[n]['scenarios']['pm1_forced']['ev'][n - 1])) for n in NS) +
  " points, a loss of " + ", ".join(d2(evs(EQ[n], n)[-1] - F(R[n]['scenarios']['pm1_forced']['ev'][n - 1])) for n in NS) +
  " points. With a Wizard turned up the dealer then re-optimises his trump rule; a pure equilibrium of that sub-case exists only for n = 4 (section E). The US rulebook version never binds in round 1.",
  "9. **Validation.** The fast exact method equals brute-force enumeration of every ordered deal for n = 3 and n = 4 (all 72 turn-up/trump configurations, all seats, histories and cards), for four configurations of n = 5, "
  "and for n = 5, 6 on two reduced 24-card decks; Monte Carlo with the shared engine reproduces every statistic for all n within sampling error (section 3).",
  "10. **Corrections to the brief.** (a) the brief's example for the trump choice has the wrong sign (item 4); (b) \"a player's payoff never depends on other players' actions\" is false for the dealer's trump choice, which changes everybody's win probability "
  "(it is true of the bids, which is all that forward induction needs); (c) with a Wizard turned up the dealer's card is not uniform given the named suit; (d) under the plus/minus-one variant the Wizard-turn-up sub-case has no pure equilibrium for n = 3, 5, 6 (the dealer's trump rule must be mixed there).", "")

# ------------------------------------------------------------------ conventions
P("## 1. Game and conventions", "",
  "* Deck of 60: 4 suits x 13 ranks (2 low .. A high), 4 Wizards (W), 4 Jesters (J). Each of n players gets one card, one more card U is turned up. "
  "Seat 1 = left of dealer (bids first, leads), seat n = dealer (bids last). Bids are 0 or 1, public, in seat order. No play decisions.",
  "* Turn-up: suited card (probability 52/60) -> its suit is trump; Jester (4/60) -> no trump; Wizard (4/60) -> the dealer names a suit after seeing his card, before the bidding.",
  "* Trick: first Wizard; else highest trump; else highest card of the suit of the first non-Jester card; all Jesters -> seat 1. Score: 20 + 10 x tricks if the bid is exact, else -10 x |tricks - bid|. Each player maximises his own expected round score.",
  "* With win probability q: EV(bid 0) = 20 - 30q, EV(bid 1) = 40q - 10; bid 1 iff q > 3/7 (verified; an exact tie would bid 0 by convention, but none occurs).",
  "* **History** = string of the bids of the earlier seats, e.g. `010` (seat 2 bid 1); `-` = no bid yet. Histories of probability zero are called unreachable; no bid is defined there (bids do not affect other players' payoffs, so off-path beliefs are irrelevant).",
  "* **Card classes**: W, J, `T x` = trump of rank x, `O x` = card of a non-trump suit when a trump exists (\"off-suit\"), `N x` = suited card when there is no trump. With a Wizard turned up classes are relative to the suit the dealer named; for the dealer himself `T x` means \"I named my own suit\" and `O x` \"I named another suit\".",
  "* **H** = number of *unseen* trumps that outrank your trump (the turned-up card is seen, so it does not count). Example: you hold the trump J and the turned-up card is the trump K: H = 2 (Q, A).",
  "* **Dealer's randomisation** (as prescribed in the brief): among payoff-equivalent suits he randomises uniformly, i.e. with a Wizard or Jester each suit has probability 1/4, and when he does not name his own suit each of the other three has probability 1/3. The other seats update on the named suit accordingly.",
  "* **No-inference policy (NI)**: every seat bids 1 iff his *prior* q > 3/7, where the prior conditions on his own card, the turned-up card and (Wizard turn-up) the named suit under the equilibrium trump rule, but not on any bid. The dealer keeps the equilibrium trump rule. "
  "(Variant NI*: the dealer instead uses the trump rule that is optimal for a dealer who will not listen.)", "")

# ------------------------------------------------------------------ method
P("## 2. Method", "",
  "**Bidding is non-strategic.** There are no play decisions, so once the trump is fixed a player's score depends only on his own bid and the deal. Nobody can gain by distorting a bid, hence the equilibrium bids are obtained by forward induction: "
  "seat i bids 1 iff q_i > 3/7, where q_i is his exact win probability given his card, the turn-up, the named suit and the bids of seats 1..i-1, each of which is a known deterministic function of that seat's card and the earlier bids.", "",
  "**Exact counting.** For a seat with own card c, \"I win\" is a disjoint union of product events \"seat j's card lies in G_j for every other j\": "
  "own Wizard: no Wizard in an earlier seat; own Jester: seat 1 and all others hold Jesters; own trump: nobody holds a Wizard or a higher trump; "
  "own plain card: for k = 0, 1, ..: the first k seats hold Jesters, seat k+1 (if before me) holds a lower card of my suit, everybody else holds a Jester, a lower card of my suit or a card of a third non-trump suit. "
  "A bid history restricts each earlier seat's card to a set S_j. The number of ways to give distinct cards c_j in S_j ∩ G_j to m <= 5 seats is computed by Moebius inversion over the set partitions of the seats "
  "(sum over partitions of prod over blocks of (-1)^(|B|-1) (|B|-1)! |∩_{j in B} set_j|), with 64-bit bitmasks for the sets; the dealer's card may carry a weight (below). "
  "All counts are exact integers (`wizcount.c`); all probabilities and expectations are Python `Fraction`s (`r1lib.py`). The whole solution for n = 3..6 takes about "
  f"{sum(R[n]['seconds'] for n in NS):.0f} seconds.", "",
  "**Symmetry.** Non-trump suits, the Wizards and the Jesters are exchangeable, so 15 canonical turn-up cases are solved: a suited card of each rank, a Jester, a Wizard (with the named suit). "
  "The 13 suited cases turn out to be one game up to relabelling the 12 unseen trumps (identical history probabilities and identical strategies in terms of H; asserted), so the suited strategy is reported once, in terms of H. "
  "The brute-force check uses no symmetry at all.", "",
  "**Dealer's trump choice.** With a Wizard turned up the dealer's rule is p(r) = probability of naming his own suit with a card of rank r. Given a rule, a deal in which the named suit is t has weight sigma(t | dealer's card), "
  "the bids of seats 1..n-1 are Bayes-consistent with these weights, and the dealer's value of naming t with card d is V(d,t) = E[max(20 - 30q, 40q - 10)] with q his posterior after hearing the n-1 bids "
  "(his own posterior is unweighted, so V is also defined for deviations). A rule is an equilibrium iff it is a best reply to the bidding it induces. "
  "Best-reply iteration is started from the rule that would be optimal without listening; in addition **all 2^13 pure rules were enumerated**.", "")
P("Result of the enumeration (base game):", "")
P(*block([l for n in NS for l in log(f"out/enum_rules_n{n}.log") if 'smallest' not in l and 'mean ' not in l]))
P("", "**Remarks on the brief's key facts.**", "",
  "1. Fact 1 (bid 1 iff q > 3/7) is correct.",
  "2. Fact 2 is correct for the bids but not literally: with a Wizard turned up every player's payoff depends on the dealer's trump choice, and conditional on the named suit the dealer's card is *not* uniform over the remaining cards (it is weighted by sigma). Forward induction is unaffected.",
  "3. Fact 3: the example is misleading. The value 12.4 for \"7 of clubs, clubs trump, n = 4\" is the value of bidding on the prior q = 0.56. The dealer, however, bids last: after three passes his 7 wins with probability "
  f"{d3(R[4]['equilibrium']['W']['4']['000']['q']['T7'])}, after any 1-bid with probability 0, so he is almost perfectly informed and the value is {d2(dr4['V_own']['7'])}. "
  "In equilibrium he names his own suit with every card except the very lowest ones.",
  "4. The indifference of the dealer among the three other suits (and among all four with W/J) holds because the other players' strategies are symmetric in the suits; asserted numerically.", "")

# ------------------------------------------------------------------ validation
P("## 3. Validation", "",
  "**3.1 Counting primitive** (`test_primitive.py`): the Moebius/SDR counts against direct enumeration on random card sets, trumps and dealer weights.", "")
P(*block(log('out/test_primitive.log')))
P("", "**3.2 Brute force = fast method, exactly** (`brute.c` enumerates every ordered deal with the shared engine `wizard.h`, without any symmetry reduction: 56 non-Wizard turn-ups + 4 Wizards x 4 named suits = 72 configurations; "
  "`validate_brute.py` compares every (seat, history, card) count, the prior counts, the seat values, P(bid 1), P(hit), P(win), the bid-sum distribution, P(all hit) and the full joint table (history, winner) for both policies, "
  "and re-verifies the dealer's rule from the brute-force tables alone).", "")
P(*block(log('out/validate_brute_n3.log') + log('out/validate_brute_n4.log')))
P("", f"n = 5, four real configurations ({perm(59, 5):,} ordered deals each; Wizard turned up with suit 2 named, a Jester, the 7 of suit 1, the Ace of suit 0):", "")
P(*block(log('out/validate_brute_n5.log')))
P("", "n = 5 and n = 6 on reduced decks (`validate_reduced.py`; full enumeration is feasible there; the dealer uses a deliberately irregular mixed trump rule so that rational weights are exercised):", "")
P(*block(log('out/validate_reduced.log')))
P("", "**3.3 Monte Carlo with the shared engine** (`mc.c` deals real cards, applies the dealer's trump rule and the exact bidding policy read from `out/policy_n*_*.txt`, plays the trick with `wiz_trick_winner`, scores with `wiz_score`; "
  "`validate_mc.py` compares seat EVs, P(bid 1), P(hit), P(win), the bid-sum distribution, P(all hit) and, for every seat and card category, the category frequency and the win probability with the exact values; z = (MC - exact)/s.e.).", "")
P(*block(log('out/validate_mc.log')))
P("", "**3.4 Dealer's trump-naming values by Monte Carlo** (`validate_dealer.py`, shared engine: a Wizard is turned up, the dealer holds a card of a given rank and names his own suit or a random other suit, "
  "all players follow the exact policy; simulated mean dealer score against the exact V_own / V_other; the two lines per n show the lowest rank that names its own suit and the highest that does not):", "")
P(*block(log('out/validate_dealer.log')))
P("", "**3.5 Shared `test_engine`** (its Monte Carlo lets the dealer always name his own suit, so the exact aggregated priors were recomputed under that rule):", "")
P(*block(log('out/validate_engine.log')))
P("", "**3.6 Sanity checks (all asserted in the code).**", "",
  "* A Wizard in seat 1 wins with probability 1; a Jester wins only in seat 1 and only if every other player holds a Jester (impossible for n >= 5, and for n = 4 when a Jester is turned up); in Monte Carlo the categories with exact probability 0 or 1 are reproduced with zero deviation.",
  "* The seats' win probabilities sum to exactly 1; the probabilities of the 15 canonical cases (with multiplicities 4, 4, 16 and the dealer's weights) sum to exactly 1.",
  "* For every full bid history the number of deals is the same whichever seat is used as the reference seat, and the winner counts add up to it.",
  "* Seat values computed from the forward-induction tables (sum of max(20 - 30q, 40q - 10)) equal those computed from the joint (history, winner) table.",
  f"* {CLOSED_VERIFIED} prior entries equal the closed forms of section A.",
  "* The three non-trump suits (four suits when there is no trump), the Wizards and the Jesters give identical tables; the dealer's values for the three other suits coincide.", "")

def star(q): return d4(q) + ('*' if F(q) > T37 else ' ')
def grid(head, rows, w0=9, w=8):
    out = [f"{head[0]:<{w0}}" + ''.join(f"{h:>{w}}" for h in head[1:])]
    for r in rows: out.append(f"{r[0]:<{w0}}" + ''.join(f"{x:>{w}}" for x in r[1:]))
    return out

# ------------------------------------------------------------------ A
P("## 4. Results", "", "### A. Prior win probabilities (no information from bids)", "",
  "Full detail for every (n, seat, turn-up, own card): `prior_winprob.csv` (exact fractions); aggregated over turn-ups: `prior_winprob_aggregated.csv`. A `*` marks q > 3/7 (bid 1 on the prior).", "",
  "**A.1 Closed forms** (58 cards are unseen by a player who sees his card and the turn-up; x^(m) = x(x-1)..(x-m+1); all verified against the solver):", "",
  "* Wizard in seat i: C(58 - w, i-1) / C(58, i-1), w = other unseen Wizards (3; 2 if a Wizard is turned up). Independent of n.",
  "* Trump with H unseen higher trumps, suited turn-up: C(54 - H, n-1) / C(58, n-1). Independent of the seat.",
  "* Plain card with L lower cards of its suit, seat i: [ sum_{k=0}^{i-2} j^(k) L (G-k-1)^(n-2-k) + j^(i-1) (G-i+1)^(n-i) ] / 58^(n-1), where j = unseen Jesters and G = j + L + t; "
  "suited turn-up (off-suit card): j = 4, t = 26; Jester turn-up (no trump): j = 3, t = 39. (k = number of leading Jesters; the second term is the case in which the card itself establishes the led suit.)",
  "* Jester: seat 1 only, j^(n-1) / 58^(n-1) with j = 3 (2 if a Jester is turned up).",
  "* Wizard turn-up: no simple closed form for seats 1..n-1, because the dealer's card is weighted by his trump rule; the dealer's own priors are the trump formula with 3 unseen Wizards, C(55 - H', n-1)/C(58, n-1) with H' = 12 - rank index, if he names his own suit, and the plain-card formula with trump otherwise.", "")
P("**A.2 Trump card, suited turn-up** (any seat):", "")
rows = []
for H in range(12):
    rows.append([H, f"{RANKS[12 - H]} ({RANKS[11 - H]})"] + [f"{star(closed_trump(n, H))} = {fx(closed_trump(n, H))}" for n in NS])
P(*table(['H', 'your rank if turn-up is lower (higher)'] + [f"n = {n}" for n in NS], rows))
P("", "**A.3 Wizard** (any n):", "")
P(*table(['seat'] + [str(i) for i in range(1, 7)],
         [['suited or Jester turn-up'] + [f"{d4(closed_wizard(i, 3))} = {fx(closed_wizard(i, 3))}" for i in range(1, 7)],
          ['Wizard turn-up'] + [f"{d4(closed_wizard(i, 2))} = {fx(closed_wizard(i, 2))}" for i in range(1, 7)]]))
P("", "**A.4 Plain cards by seat**: off-suit card with a suited turn-up (left) and suited card with a Jester turn-up, i.e. no trump (right).", "")
for n in NS:
    pri = R[n]['prior']
    head = [f"n={n}"] + [f"O s{i}" for i in range(1, n + 1)] + [f"N s{i}" for i in range(1, n + 1)]
    rows = [[r] + [star(pri['S2'][str(i)]['O' + r]) for i in range(1, n + 1)] + [star(pri['J'][str(i)]['N' + r]) for i in range(1, n + 1)] for r in reversed(RANKS)]
    rows.append(['Jester'] + [star(pri['S2'][str(i)]['J']) for i in range(1, n + 1)] + [star(pri['J'][str(i)]['J']) for i in range(1, n + 1)])
    P(*block(grid(head, rows)))
P("", "**A.5 Wizard turn-up** (equilibrium trump rule; classes relative to the named suit). Seats 1..n-1: posterior given the named suit. Dealer column: `T x` = he named his own suit, `O x` = he named another suit; `~` = off the equilibrium path.", "")
for n in NS:
    pri = R[n]['prior']['W']; own = set(R[n]['dealer_rule']['own_suit_ranks'])
    head = [f"n={n}"] + [f"seat {i}" for i in range(1, n)] + ['dealer']
    rows = [['W'] + [star(pri[str(i)]['W']) for i in range(1, n + 1)], ['J'] + [star(pri[str(i)]['J']) for i in range(1, n + 1)]]
    for pre in 'TO':
        for r in reversed(RANKS):
            onp = (r in own) if pre == 'T' else (r not in own)
            rows.append([f"{pre} {r}"] + [star(pri[str(i)][pre + r]) + ' ' for i in range(1, n)] + [star(pri[str(n)][pre + r]) + (' ' if onp else '~')])
    rows[0] = [rows[0][0]] + [x + ' ' for x in rows[0][1:]]; rows[1] = [rows[1][0]] + [x + ' ' for x in rows[1][1:]]
    P(*block(grid(head, rows, w=10)))
P("", "**A.6 Aggregated over the turned-up card** (probability-weighted over all 59 possible turn-ups and, for a Wizard, the dealer's equilibrium choice): what a player can memorise knowing only whether his card is a trump (`T`), a plain card while some suit is trump (`O`), or a suited card with no trump (`N`).", "")
for n in NS:
    agg = R[n]['prior_agg']
    head = [f"n={n}"] + [f"seat {i}" for i in range(1, n + 1)]
    rows = [['W'] + [star(agg[f"{i}|W|ALL"][2]) for i in range(1, n + 1)], ['J'] + [star(agg[f"{i}|J|ALL"][2]) for i in range(1, n + 1)]]
    for pre in 'TON':
        for r in reversed(RANKS): rows.append([f"{pre} {r}"] + [star(agg[f"{i}|{pre}{r}|ALL"][2]) for i in range(1, n + 1)])
    P(*block(grid(head, rows, w=9)))
P("")

# ------------------------------------------------------------------ B
P("### B. Equilibrium bidding strategy", "",
  "Complete machine-readable version: `equilibrium_n{3,4,5,6}.json` (every turn-up, seat, history, card class with its exact posterior q) and `equilibrium_thresholds.csv`. "
  "In every table: `P(hist)` = probability of the history given the turn-up type, `P(1|hist)` = probability that this seat then bids 1, `Wizard` = bid with a Wizard and its exact win probability q. A Jester never bids 1.", "",
  "**Dealer's trump rule when a Wizard is turned up** (V = dealer's expected score, listening to the bids; `no-listen` = value of bidding on the prior):", "")
for n in NS:
    dr = R[n]['dealer_rule']
    head = [f"n={n}", 'choice', 'V own', 'V other', 'gain', 'q own', 'q other', 'nl own', 'nl oth']
    rows = []
    for r in reversed(RANKS):
        rows.append([r, 'own' if dr['p_own'][r] == '1' else 'other', d4(dr['V_own'][r]), d4(dr['V_other'][r]), d4(abs(F(dr['V_own'][r]) - F(dr['V_other'][r]))),
                     d4(dr['q_own'][r]), d4(dr['q_other'][r]), d4(dr['V_own_no_listening'][r]), d4(dr['V_other_no_listening'][r])])
    P(*block(grid(head, rows, w0=6, w=9) + [f"Wizard: V = {d4(dr['V_wizard'])} (any suit);  Jester: V = {d4(dr['V_jester'])} (any suit).  "
                                             f"Rule: the dealer {rule_txt(n)}; smallest gain from following it: {d4(dr['min_gap'])} points.",
                                             f"Rule optimal WITHOUT listening: own suit iff rank in {{{','.join(dr['prior_only_rule_own_ranks'])}}};  best-reply iteration: "
                                             + ' -> '.join('{' + (q[0] + '..' + q[-1] if len(q) > 1 and q == RANKS[RI[q[0]]:RI[q[-1]] + 1] else ','.join(q)) + '}' for q in dr['iteration'] + [dr['own_suit_ranks']])]))
bestr = {n: max(RANKS, key=lambda r: F(R[n]['dealer_rule']['V_own'][r])) for n in NS}
for n in NS: assert F(R[n]['dealer_rule']['V_own'][bestr[n]]) > F(R[n]['dealer_rule']['V_own']['A'])
P("Note that V own is not monotone in the rank. The dealer's most valuable suited card is a middle card, the " + ', '.join(bestr[n] for n in NS) + " for n = 3, 4, 5, 6 (V = " +
  ', '.join(d2(R[n]['dealer_rule']['V_own'][bestr[n]]) for n in NS) + "), ahead of the Ace (" + ', '.join(d2(R[n]['dealer_rule']['V_own']['A']) for n in NS) +
  "). The bids settle the fate of such a card almost completely: its win probability is " +
  ', '.join(d3(R[n]['equilibrium']['W'][str(n)]['0' * (n - 1)]['q']['T' + bestr[n]]) for n in NS) + " after n-1 passes and at most " +
  ', '.join(d3(max(F(e['q']['T' + bestr[n]]) for h, e in R[n]['equilibrium']['W'][str(n)].items() if e['reachable'] and '1' in h)) for n in NS) +
  " after any 1-bid, whereas the Ace after a 1-bid still wins with probability between " +
  ', '.join(d3(min(F(e['q']['TA']) for h, e in R[n]['equilibrium']['W'][str(n)].items() if e['reachable'] and h.count('1') == 1)) + ' and ' +
            d3(max(F(e['q']['TA']) for h, e in R[n]['equilibrium']['W'][str(n)].items() if e['reachable'] and h.count('1') == 1)) for n in NS) +
  " (exactly one earlier 1-bid; the bidder may hold a lower trump or a Wizard).", "")

for n in NS:
    eq = R[n]['equilibrium']
    P(f"**n = {n}: suited turn-up** (identical for all 13 turn-up ranks in terms of H; `rank form` = lowest trump that bids 1 if the turned-up trump is lower than your card, in brackets if it is higher).", "")
    lines = [f"{'seat':<5}{'hist':<7}{'P(hist)':>8}{'P(1|hist)':>10}  {'Wizard (q)':<13}{'trump':<11}{'rank form':<13}{'off-suit':<8}"]
    unr = []
    for seat in range(1, n + 1):
        for h, e in eq['S2'][str(seat)].items():
            if not e['reachable']: unr.append(h); continue
            m = hmax(n, 'S2', seat, h)
            lines.append(f"{seat:<5}{h:<7}{d4(e['prob_history']):>8}{d4(e['prob_bid1']):>10}  {('yes' if e['wizard'] else 'NO') + ' (' + d3(e['q']['W']) + ')':<13}{hrule(m):<11}{hranks(m):<13}{e['off']:<8}")
    lines.append("unreachable (probability 0): " + (', '.join(unr) if unr else 'none'))
    P(*block(lines))
    P(f"**n = {n}: Jester turn-up** (no trump).", "")
    lines = [f"{'seat':<5}{'hist':<7}{'P(hist)':>8}{'P(1|hist)':>10}  {'Wizard (q)':<13}{'suited card':<12}"]
    unr = []
    for seat in range(1, n + 1):
        for h, e in eq['J'][str(seat)].items():
            if not e['reachable']: unr.append(h); continue
            lines.append(f"{seat:<5}{h:<7}{d4(e['prob_history']):>8}{d4(e['prob_bid1']):>10}  {('yes' if e['wizard'] else 'NO') + ' (' + d3(e['q']['W']) + ')':<13}{e['notrump']:<12}")
    lines.append("unreachable (probability 0): " + (', '.join(unr) if unr else 'none'))
    P(*block(lines))
    P(f"**n = {n}: Wizard turn-up** (trump = suit named by the dealer, who {rule_txt(n)}; the dealer's rows are those of seat {n}: `trump` = he named his own suit, `off-suit` = he named another suit; his thresholds are best replies also for ranks with which he would not have named that suit).", "")
    lines = [f"{'seat':<5}{'hist':<7}{'P(hist)':>8}{'P(1|hist)':>10}  {'Wizard (q)':<13}{'trump':<8}{'off-suit':<8}"]
    unr = []
    for seat in range(1, n + 1):
        for h, e in eq['W'][str(seat)].items():
            if not e['reachable']: unr.append(h); continue
            lines.append(f"{seat:<5}{h:<7}{d4(e['prob_history']):>8}{d4(e['prob_bid1']):>10}  {('yes' if e['wizard'] else 'NO') + ' (' + d3(e['q']['W']) + ')':<13}{e['trump']:<8}{e['off']:<8}")
    lines.append("unreachable (probability 0): " + (', '.join(unr) if unr else 'none'))
    P(*block(lines))
    P("")

# ------------------------------------------------------------------ C
P("### C. Seat values and bid statistics", "",
  "Exact values for every policy and turn-up type: `seat_values.csv`, `bid_sum_distribution.csv`, `joint_history_winner.csv` (joint law of the full bid history and the winner).", "",
  "`EV` = expected round-1 score; `listen` = EV(equilibrium) - EV(NI) = value of listening to the earlier bids; `NI*` = nobody listens and the dealer uses the trump rule that is optimal for a non-listener.", "")
for n in NS:
    e = EQ[n]; q = NI[n]; po = R[n]['scenarios']['po_ni']
    rows = []
    for i in range(n):
        rows.append([i + 1, e['ev'][i], d4(e['ev'][i]), d4(q['ev'][i]), d4(F(e['ev'][i]) - F(q['ev'][i])), d4(po['ev'][i]),
                     d4(e['bid1'][i]), d4(e['hit'][i]), d4(e['win'][i]), d4(q['bid1'][i]), d4(q['hit'][i])])
    P(f"**n = {n}** (mean over seats: equilibrium {d4(sum(evs(e, n)) / n)}, NI {d4(sum(evs(q, n)) / n)})", "")
    P(*table(['seat', 'EV equilibrium (exact)', 'EV eq.', 'EV NI', 'listen', 'EV NI*', 'P(bid 1) eq.', 'P(hit) eq.', 'P(win)', 'P(bid 1) NI', 'P(hit) NI'], rows))
    P("")
P("**Distribution of the sum of bids and probability that all players hit** (all hit <=> exactly one player bid 1 and he wins):", "")
rows = []
for n in NS:
    for name, sc in (('equilibrium', EQ[n]), ('NI', NI[n])):
        rows.append([n, name] + [d4(sc['dist'][k]) if k <= n else '' for k in range(7)] + [d4(sc['allhit']), fx(sc['allhit'])])
P(*table(['n', 'policy'] + [f"sum = {k}" for k in range(7)] + ['P(all hit)', 'exact'], rows))
P("", "**Seat values by type of turned-up card** (equilibrium / NI):", "")
for n in NS:
    rows = []
    for g, lab in (('suited', 'suited (52/60)'), ('jester', 'Jester (4/60)'), ('wizard', 'Wizard (4/60)')):
        rows.append([lab, 'eq.'] + [d4(x) for x in EQ[n]['by_turnup'][g]['ev']])
        rows.append([lab, 'NI'] + [d4(x) for x in NI[n]['by_turnup'][g]['ev']])
    P(*table([f"n = {n}", 'policy'] + [f"seat {i}" for i in range(1, n + 1)], rows))
    P("")

# ------------------------------------------------------------------ D
P("### D. Human-usable summary", "",
  "Notation: H = number of unseen trumps that beat yours (do not count the turned-up card). \"W\" = Wizard. All statements are exact consequences of section B.", "",
  "**(i) First bidder (seat 1).**", "")
rows = []
for n in NS:
    e = R[n]['equilibrium']
    m = first_bidder_m(n)
    rows.append([n, 'W; ' + ('any trump' if m >= 11 else f"trump with {hrule(m)}, i.e. {hranks(m)}") + f"; off-suit: {e['S2']['1']['-']['off']}", f"W; suited card {e['J']['1']['-']['notrump'].replace('any', 'any (>=2)')}",
                 f"W; named suit {e['W']['1']['-']['trump']}; other suits: {e['W']['1']['-']['off']}", d4(EQ[n]['bid1'][0])])
P(*table(['n', 'suited turn-up', 'Jester turn-up (no trump)', 'Wizard turn-up', 'P(bid 1)'], rows))
P("", "(Rank form: lowest trump that bids 1 when the turned-up trump is lower than your card; in brackets when it is higher.)", "",
  "The suited and Jester thresholds are the same number in disguise: seat 1 bids 1 iff C(54 - H, n-1)/C(58, n-1) > 3/7 (4 unseen Wizards plus H higher cards of his suit must all be absent), with H counted in the trump suit or, when there is no trump, in his own suit which he leads. "
  "With a Wizard turned up the bar is much higher because the dealer, who chose the suit, very likely holds a trump.", "",
  "**(ii) Later seats, suited turn-up: threshold as a function of the number of earlier 1-bids.** "
  "Entries give the trumps that bid 1 (`H<=m`: at most m unseen trumps beat yours; `W only`: no trump bids). In every cell a Wizard also bids 1 unless stated.", "")
for n in NS:
    eq = R[n]['equilibrium']['S2']; rows = []
    for seat in range(2, n + 1):
        h0 = '0' * (seat - 1); m0 = hmax(n, 'S2', seat, h0)
        ones = []
        for j in range(1, seat):
            h = '0' * (j - 1) + '1' + '0' * (seat - 1 - j); e = eq[str(seat)][h]
            m = hmax(n, 'S2', seat, h)
            ones.append(f"seat {j}: {'W only' if m is None else hrule(m)}" + ('' if e['wizard'] else ' (W passes)'))
        two = []; alln = True
        for h, e in eq[str(seat)].items():
            if sum(map(int, h)) >= 2 and e['reachable']:
                m = hmax(n, 'S2', seat, h)
                if m is not None: alln = False; two.append(f"{h}: H<={m}" + ('' if e['wizard'] else ', W passes'))
                elif e['wizard']: two.append(f"{h}: W only")
        nreach2 = sum(1 for h, e in eq[str(seat)].items() if sum(map(int, h)) >= 2 and e['reachable'])
        c2 = 'n/a' if seat < 3 else ('pass with everything' if not two else ('; '.join(two) + ('; otherwise pass with everything' if len(two) < nreach2 else '')))
        rows.append([seat, hrule(m0), '; '.join(ones), c2])
    P(f"n = {n}:", "")
    P(*table(['seat', 'no earlier 1-bid', 'exactly one earlier 1-bid, made by ...', 'two or more earlier 1-bids'], rows))
    P("")
P("Reading: with no earlier 1-bid a late seat bids on any trump (earlier passes exclude Wizards and good trumps). After one earlier 1-bid you need one of the top m + 1 unseen trumps; "
  "a 1-bid from an early seat is a stronger signal than one from a late seat, because early seats bid 1 only with strong cards while a late seat after passes bids 1 with any trump. Off-suit cards never bid 1 after seat 1.", "",
  "**(iii) Holding a Wizard: when to stop bidding 1.**", "")
rows = []
for n in NS:
    wf = WF[n]; cells = []
    for typ, cn in (('suited', 'S2'), ('Jester', 'J'), ('Wizard', 'W')):
        yes2, no1, no2, unr = wf[typ]
        # one earlier 1-bid
        if not no1: one = 'bid 1'
        else:
            late = {'0' * (j - 1) + '1' + '0' * (seat - 1 - j) for seat in range(3, n + 1) for j in range(2, seat)}
            if {h for h, q in no1} == late and all(F(q) == 0 for h, q in no1): one = "bid 1 if it was seat 1's bid; pass (q = 0) if it was a later seat's"
            else: one = 'pass after ' + ', '.join(h for h, q in no1) + '; else bid 1'
        # two or more
        if not yes2: two = 'pass'
        else: two = 'bid 1 after ' + ', '.join(f"{h} (q = {d3(q)})" for h, q in yes2) + ('; else pass' if no2 else '')
        if no2:
            lo, hi = min(F(q) for h, q in no2), max(F(q) for h, q in no2)
            two += f" [q = {d3(lo)}]" if lo == hi else f" [q between {d3(lo)} and {d3(hi)}]"
        cells += [one, two]
    rows.append([n] + cells)
P(*table(['n', 'suited turn-up: one earlier 1-bid', 'suited: two or more', 'Jester turn-up: one earlier 1-bid', 'Jester: two or more', 'Wizard turn-up: one earlier 1-bid', 'Wizard: two or more'], rows))
P("", "(With no earlier 1-bid a Wizard always bids 1. In square brackets: the Wizard's win probability in the histories where it passes. For n >= 4 no seat ever faces three earlier 1-bids.) "
  "Rule of thumb: a Wizard bids 1 after at most one earlier 1-bid and passes after two. Exceptions: with a suited turn-up and few players a Wizard still bids after two 1-bids in the histories listed; "
  "with a Jester turn-up and n >= 4 any 1-bid by seat 2 or later shows a Wizard for certain (only Wizards bid 1 there), so a later Wizard passes after it.", "",
  "**(iv) Dealer's trump choice when a Wizard is turned up.**", "")
rows = []
for n in NS:
    dr = R[n]['dealer_rule']; sc = R[n]['scenarios']
    w = lambda k: F(sc[k]['by_turnup']['wizard']['ev'][n - 1])
    rows.append([n, rule_you(n), 'rank >= ' + dr['prior_only_rule_own_ranks'][0], d4(w('eq')), d4(w('own_eq')), d4(w('po_eq')),
                 d4(w('eq') - w('own_eq')), d4(w('eq') - w('po_eq'))])
P(*table(['n', 'equilibrium rule', 'rule optimal without listening: own suit iff', 'dealer EV given W turn-up', 'same if he always names own suit', 'same with the non-listener rule', 'gain vs always-own', 'gain vs non-listener rule'], rows))
P("", "(The two comparison columns let the other players know the dealer's rule and bid Bayes-consistently against it. Per round the gains are 1/15 of these numbers, since a Wizard is turned up in 4 of 60 deals.) "
  "With a Wizard or a Jester in hand the choice is payoff-irrelevant for the dealer. Intuition: making your own card trump gives even the 2 a prior chance of " + ' / '.join(d2(R[n]['dealer_rule']['q_own']['2']) for n in NS) + " (n = 3..6) and a 9 a chance of " +
  ' / '.join(d2(R[n]['dealer_rule']['q_own']['9']) for n in NS) + ", and the bids of the other players then tell the dealer almost exactly whether it will win; "
  "only with the very lowest ranks is the near-certain 20 points of \"another suit, bid 0\" better.", "",
  "What the named suit tells the other players about the dealer's card (posterior given the named suit, before looking at one's own card):", "")
rows = []
for n in NS:
    k = 13 - len(R[n]['dealer_rule']['own_suit_ranks']); tot = F(59, 4)
    rows.append([n, d4(F(13 - k) / tot), d4(F(k) / tot), d4(F(3, 4) / tot), d4(F(1) / tot)])
P(*table(['n', 'a card of the named suit (rank at or above the rule threshold)', 'a low card of another suit', 'a Wizard', 'a Jester'], rows))
P("", "(Prior probability that a random card belongs to the named suit: " + d4(F(13, 59)) + ".)", "",
  "**(v) Size of the effects, in points of expected round-1 score.**", "")
rows = []
for n in NS:
    e = evs(EQ[n], n); q = evs(NI[n], n); sc = R[n]['scenarios']
    lis_s = [F(a) - F(b) for a, b in zip(EQ[n]['by_turnup']['suited']['ev'], NI[n]['by_turnup']['suited']['ev'])]
    rows.append([n, d2(e[-1] - e[0]), ' / '.join(d2(a - b) for a, b in zip(e, q)), ' / '.join(d2(x) for x in lis_s),
                 d3((F(sc['eq']['ev'][n - 1]) - F(sc['own_eq']['ev'][n - 1]))), d3((F(sc['eq']['ev'][n - 1]) - F(sc['po_eq']['ev'][n - 1]))),
                 d2(e[-1] - F(sc['pm1_forced']['ev'][n - 1]))])
P(*table(['n', 'dealer minus seat 1', 'value of listening, seats 1..n', 'same, suited turn-ups only', 'trump rule vs always-own (per round)', 'trump rule vs non-listener rule (per round)', 'cost of the +/-1 rule to the dealer'], rows))
P("", "**Price of an error in typical situations** (taking the wrong one of the two bids costs 70 |q - 3/7| points; suited turn-up with the trump 2 turned up, so that H = 12 - rank index):", "")
rows = []
def sit(q):
    q = F(q); return f"q = {d3(q)}, {'bid 1' if q > T37 else 'pass'}, {d2(70 * abs(q - T37))}"
for n in NS:
    eq = R[n]['equilibrium']; dr = R[n]['dealer_rule']
    hz = '0' * (n - 1)
    w2 = [(F(e['q']['W']), h) for seat in range(3, n + 1) for h, e in eq['S2'][str(seat)].items() if e['reachable'] and sum(map(int, h)) >= 2]
    qw, hw = min(w2)
    rows.append([n, sit(eq['S2']['1']['-']['q']['OA']), sit(eq['S2'][str(n)][hz]['q']['T3']), sit(eq['S2']['2']['0']['q']['T3']), sit(eq['S2']['2']['1']['q']['TJ']),
                 sit(qw) + f" (after {hw})", d2(F(dr['V_own']['9']) - F(dr['V_other']['9']))])
P(*table(['n', 'seat 1 holds an off-suit Ace', 'dealer holds the lowest unseen trump, everybody passed', 'seat 2 holds the lowest unseen trump, seat 1 passed',
          'seat 2 holds the 4th-highest unseen trump (H = 3), seat 1 bid 1', 'Wizard after two earlier 1-bids, least favourable history',
          'dealer holds a 9, Wizard turned up: loss from naming another suit'], rows))
P("", "(Cells: exact win probability, the correct bid, and the cost in points of the other bid.)", "")

# ------------------------------------------------------------------ E
P("### E. Variant: plus/minus-one rule on the dealer (the bids may not sum to 1)", "",
  "* The US rulebook's optional rule restricts the last bidder only if he has the strictly highest score; in round 1 all scores are 0, so it never binds and round 1 is unchanged.",
  "* \"Always\" version: if the earlier bids sum to 0 the dealer must bid 0, if they sum to 1 he must bid 1, otherwise he is free. Seats 1..n-1 are unaffected (their payoffs do not depend on the dealer's bid), "
  "so with a suited or Jester turn-up the equilibrium is the base equilibrium with the dealer's bid forced. The constraint binds whenever the unconstrained bids would sum to 1.", "")
rows = []
for n in NS:
    sc = R[n]['scenarios']; b = sc['eq']; f_ = sc['pm1_forced']
    loss = F(b['ev'][n - 1]) - F(f_['ev'][n - 1])
    rows.append([n, d4(b['ev'][n - 1]), f"{d4(f_['ev'][n - 1])} = {f_['ev'][n - 1]}", d4(loss), d4(b['dist'][1]), d2(loss / F(b['dist'][1]))] +
                [f"{d2(b['by_turnup'][g]['ev'][n - 1])} -> {d2(f_['by_turnup'][g]['ev'][n - 1])}" for g in ('suited', 'jester', 'wizard')])
P(*table(['n', 'dealer EV, base game', 'dealer EV, variant (all strategies as in the base equilibrium, bid forced)', 'expected loss', 'P(constraint binds)', 'loss per binding deal',
          'suited turn-up', 'Jester turn-up', 'Wizard turn-up (base trump rule)'], rows))
P("", "The suited and Jester columns (56 of 60 deals) are exact equilibrium values of the variant. In the forced scenario nobody else's value changes. "
  "The rule is this expensive in round 1 because the bids of an informed table add up to the one trick most of the time; the dealer is then *forced* to be the player who is wrong.", "",
  "**Wizard turn-up under the variant.** The dealer's trump choice now interacts with the constraint (he wants the other players to misjudge), and the base rule is no longer a best reply. "
  "Exhaustive enumeration of the 8192 pure rules:", "")
P(*block([l for n in NS for l in log(f"out/enum_rules_n{n}_pm1.log")]))
rows = []
for n in NS:
    pm = R[n]['pm1']; sc = R[n]['scenarios']
    for rl in pm['rules']:
        if not (rl['is_fixed_point'] or rl['is_min_regret_pure_rule']): continue
        st = rl['stats']
        rows.append([n, '{' + ','.join(rl['own_suit_ranks']) + '}', 'exact pure equilibrium' if rl['is_fixed_point'] else 'closest pure rule (not an equilibrium)',
                     f"{d4(rl['mean_gain_from_deviation'])} / {d4(rl['max_gain_from_deviation'])}", d4(st['by_turnup']['wizard']['ev'][n - 1]),
                     d4(st['ev'][n - 1]), d4(F(sc['eq']['ev'][n - 1]) - F(st['ev'][n - 1])), d4(pm['dealer_ev_wizard_bestreply_to_base'])])
P("", *table(['n', 'dealer names own suit iff rank in', 'status', 'dealer regret per W turn-up: mean / max over ranks', 'dealer EV given W turn-up', 'dealer EV overall (variant)',
              'loss vs base game', 'for comparison: dealer EV given W if he best-replies while the others keep base-equilibrium beliefs'], rows))
P("", "So for n = 4 the variant has a pure equilibrium (own suit iff " + [rl for rl in R[4]['pm1']['rules'] if rl['is_fixed_point']][0]['own_suit_ranks'][0] + " or better); for n = 3, 5, 6 it has none, and the table gives the pure rule with the smallest remaining incentive to deviate "
  "(the others bid Bayes-consistently against that rule; the dealer's remaining gain from deviating is the regret shown, at most "
  + d3(max(F(rl['mean_gain_from_deviation']) for n in NS for rl in R[n]['pm1']['rules'] if rl['is_min_regret_pure_rule'] or rl['is_fixed_point'])) +
  " points per Wizard turn-up on average, i.e. " + d4(max(F(rl['mean_gain_from_deviation']) for n in NS for rl in R[n]['pm1']['rules'] if rl['is_min_regret_pure_rule'] or rl['is_fixed_point']) / 15) +
  " points per round). A true equilibrium for n = 3, 5, 6 must be mixed (the dealer randomises at a boundary rank and some other player's marginal card is exactly indifferent and randomises too); it was not computed, "
  "so for n = 3, 5, 6 the Wizard-turn-up numbers of this table are approximations whose distance from an exact equilibrium value is not bounded rigorously. "
  "In these rows the other seats' values also change slightly, because the trump rule differs from the base game (`variant_pm1.csv`).", "",
  "**Bottom line:** the dealer's expected loss from the always-on plus/minus-one rule in round 1 is " +
  ", ".join(f"{d2(F(R[n]['scenarios']['eq']['ev'][n-1]) - F(R[n]['scenarios']['pm1_forced']['ev'][n-1]))}" for n in NS) + " points (n = 3..6) if he keeps the base trump rule, and " +
  ", ".join(f"{d2(F(R[n]['scenarios']['eq']['ev'][n-1]) - F([rl for rl in R[n]['pm1']['rules'] if rl['is_fixed_point'] or rl['is_min_regret_pure_rule']][0]['stats']['ev'][n-1]))}" for n in NS) +
  " points with the re-optimised trump rule of the table (an exact equilibrium value for n = 4; an approximation for n = 3, 5, 6, see above). "
  "Either way the rule costs the round-1 dealer between " +
  d2(min(F(R[n]['scenarios']['eq']['ev'][n-1]) - F([rl for rl in R[n]['pm1']['rules'] if rl['is_fixed_point'] or rl['is_min_regret_pure_rule']][0]['stats']['ev'][n-1]) for n in NS)) + " and " +
  d2(max(F(R[n]['scenarios']['eq']['ev'][n-1]) - F(R[n]['scenarios']['pm1_forced']['ev'][n-1]) for n in NS)) + " of his " +
  d2(min(F(R[n]['scenarios']['eq']['ev'][n-1]) for n in NS)) + " to " + d2(max(F(R[n]['scenarios']['eq']['ev'][n-1]) for n in NS)) + " points.", "")

# ------------------------------------------------------------------ F
P("### F. Chart data", "",
  "`chart_n4.csv` (n = 4) and `chart_all_n.csv` (n = 3..6): for every seat and own rank the prior win probability of a trump and of an off-suit card, aggregated over the suited turn-ups "
  "(columns `p_win_trump_suited_turnup`, `p_win_offsuit_suited_turnup`), plus the no-trump (Jester turn-up), Wizard turn-up and all-turn-up aggregates. "
  "With a suited turn-up the trump probability does not depend on the seat. n = 4:", "")
agg = R[4]['prior_agg']
rows = []
for r in RANKS:
    assert len({agg[f"{i}|T{r}|SUITED"][2] for i in range(1, 5)}) == 1
    rows.append([r, star(agg[f"1|T{r}|SUITED"][2])] + [star(agg[f"{i}|O{r}|SUITED"][2]) for i in range(1, 5)] + [star(agg[f"{i}|N{r}|JESTER"][2]) for i in range(1, 5)])
P(*table(['own rank', 'trump (any seat)'] + [f"off-suit, seat {i}" for i in range(1, 5)] + [f"no trump, seat {i}" for i in range(1, 5)], rows))
P("", "The horizontal reference line for the chart is 3/7 = 0.4286 (bid 1 above it). Aggregation over the 12 (trump) or 13 (off-suit) equally likely ranks of the turned-up card.", "")

# ------------------------------------------------------------------ files
P("## 5. Files and reproduction", "",
  "One-line command (`QUICK=1 bash run_all.sh` skips the exhaustive rule enumeration, the brute force for n >= 4 and the reduced decks, and takes about three minutes; the full run is dominated by the brute-force steps):", "",
  "    bash r1exact/run_all.sh", "",
  "Stage timings of the full run (seconds, one core shared with other jobs, from `out/timing.log`): " + (', '.join(l.strip().replace(' ', ' = ') for l in open('out/timing.log') if l.strip() and not l.startswith('report')) if os.path.exists('out/timing.log') else 'n/a') + ".", "",
  "| file | content |", "| --- | --- |",
  "| `REPORT.md` | this report (generated by `make_outputs.py`) |",
  "| `prior_winprob.csv`, `prior_winprob_aggregated.csv` | A: exact prior win probabilities, per turn-up and aggregated |",
  "| `equilibrium_n3.json` .. `equilibrium_n6.json`, `equilibrium_thresholds.csv` | B: complete equilibrium (every turn-up, seat, history, card class, exact q), dealer's trump rule and its values |",
  "| `dealer_trump_rule.csv` | dealer's values of naming his own / another suit, with and without listening |",
  "| `seat_values.csv`, `bid_sum_distribution.csv`, `joint_history_winner.csv` | C: seat EVs, P(bid 1), P(hit), P(win) per policy and turn-up type; bid-sum law; joint law of (bid history, winner) |",
  "| `variant_pm1.csv` | E: plus/minus-one variant |",
  "| `chart_n4.csv`, `chart_all_n.csv` | F: chart data |",
  "| `wizcount.c`, `wizcore.py`, `r1lib.py`, `r1solve.py`, `enum_rules.py`, `make_outputs.py` | exact solver and report generator |",
  "| `brute.c`, `validate_brute.py`, `validate_brute5.py`, `validate_reduced.py`, `mc.c`, `validate_mc.py`, `validate_engine.py`, `test_primitive.py` | validation |",
  "| `out/` | raw results (`results_n*.json`), Monte Carlo policy files, logs of every validation step |", "")

# ------------------------------------------------------------------ caveats
P("## 6. Caveats and open points", "",
  "1. **Equilibrium selection in the trump-naming stage.** The reported rule is the unique fixed point among pure rules *within the class prescribed by the brief* (other players' strategies symmetric in the suits, uniform randomisation among payoff-equivalent suits). "
  "Equilibria in which the dealer's choice among equivalent suits carries a conventional meaning, or mixed equilibria, were not searched for. With a suited or Jester turn-up (56/60 of the deals) the equilibrium is unique outright, because no tie occurs.",
  "2. **Plus/minus-one variant with a Wizard turned up**: no pure equilibrium for n = 3, 5, 6; the mixed equilibrium was not computed (section E gives the closest pure rule and the size of the gap). This affects 1/15 of the deals of that variant only.",
  "3. **Definition of the no-inference benchmark.** NI keeps the equilibrium trump rule, so with a Wizard turned up the NI dealer makes a mid-rank card trump and then bids on the prior, which is poor; NI* (rule optimal for a non-listener) is the fairer benchmark for the dealer's Wizard-turn-up deals. Both are in the tables; with a suited turn-up they coincide.",
  "4. **Objective.** Everything here maximises the expected round score. For the match objective (probability of the highest total) the dealer's indifference among suits and the players' indifference to others' scores would no longer hold.",
  f"5. **n = 6 on the full deck** cannot be brute-forced ({perm(59, 6):,} ordered deals per configuration); it is covered by the reduced-deck brute force, the identical code path as n = 3, 4, 5, and Monte Carlo.",
  "6. Probabilities of histories and all values with a Wizard turned up depend on the brief's uniform tie-breaking convention for the dealer holding a Wizard or Jester (1/4 per suit) and for the choice among the three other suits (1/3 each).", "")

open('REPORT.md', 'w').write('\n'.join(L) + '\n')
print("REPORT.md written:", len(L), "lines")
