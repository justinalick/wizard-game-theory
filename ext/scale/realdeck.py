#!/usr/bin/env python3
"""realdeck.py TAG NS NR NW NJ -> out/TAG_bids.json, out/TAG_seat1_bids_<suited|jester>.csv, out/TAG_seat1_by_rank_<...>.csv, out/TAG_bids.md, out/TAG_bids_conditional.md, out/TAG_bid_values.md,
out/TAG_seat<2|3>_bids_<suited|jester>.csv.gz (with the `bidvalues` file)
Reads the bidding strategies written by `biddump` (out/TAG_r<root>_bids.csv.gz; root 0 = suited upcard, NR+1 = Jester upcard)
and turns them into tables for human use, WITHOUT enumerating deals:
  - seat 1's bid for every two-card hand;
  - bids by hand class for every seat.  For seats 2 and 3 a hand's bid depends on the earlier bids; the probability of each
    earlier bid sequence given the hand is computed exactly from the earlier seats' strategies by inclusion-exclusion over the
    cards they cannot hold (a sum over pairs of hands, not over deals);
  - the bid distribution of every seat, and the leader's first-trick choice with a Wizard.
Card names.  Suited upcard: the trump suit has NR-1 cards left, written T1 (lowest) ... T<NR-1> (highest); the solved game has
the lowest trump turned up, and any other turn-up is the same game after renumbering the remaining trumps in order.
Side suits are a, b, c with ranks 2..A (for 13 ranks; r1..r<NR> otherwise).  W Wizard, J Jester."""
import sys, json, gzip, csv, os, itertools
import numpy as np
tag = sys.argv[1]; NS, NR, NW, NJ = map(int, sys.argv[2:6]); NSU = NS * NR; NC = NSU + NW + NJ; TW, TJ = NSU, NSU + 1
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A'] if NR == 13 else ['r%d' % (i + 1) for i in range(NR)]
def ctype(c): return c if c < NSU else (TW if c < NSU + NW else TJ)
def load(root):
    fn = 'out/%s_r%d_bids.csv.gz' % (tag, root)
    if not os.path.exists(fn): return None
    B = {0: {}, 1: {}, 2: {}}; L = {}; F = {}
    with gzip.open(fn, 'rt') as f:
        r = csv.reader(f); next(r)
        for row in r:
            ph, seat, u, t, h0, h1, b0, b1, b2 = row[0], int(row[1]), int(row[2]), int(row[3]), int(row[4]), int(row[5]), int(row[6]), int(row[7]), int(row[8])
            p = [float(x) for x in row[9:12]]
            if ph == 'B': B[seat][(h0, h1, b0, b1)] = p
            elif ph == 'L': L[(h0, h1, b0, b1, b2)] = p
            else: F[(h0, h1, b0, b1, b2)] = p          # second player after a Wizard lead
    return B, L, F, u, t
def load_values(root):
    """out/TAG_r<root>_bidvalues.csv.gz (written by `bidvalues`): seat -> (h0, h1, b0, b1) -> (p[3], qs[3], qb[3])"""
    fn = 'out/%s_r%d_bidvalues.csv.gz' % (tag, root)
    if not os.path.exists(fn): return None
    V = {0: {}, 1: {}, 2: {}}
    with gzip.open(fn, 'rt') as f:
        r = csv.reader(f); next(r)
        for row in r:
            x = [float(v) for v in row[7:16]]; V[int(row[0])][(int(row[3]), int(row[4]), int(row[5]), int(row[6]))] = (x[0:3], x[3:6], x[6:9])
    return V
def analyse(root, kind):
    d = load(root)
    if d is None: return None
    B, L, F, ut, trump = d
    upid = 0 if kind == 'suited' else (NSU + NW if kind == 'jester' else NSU)
    cards = [c for c in range(NC) if c != upid]; n = len(cards); pos = {c: i for i, c in enumerate(cards)}
    hands = [(a, b) for a in cards for b in cards if a < b]; H = len(hands)
    hi = np.array([pos[a] for a, b in hands]); hj = np.array([pos[b] for a, b in hands])
    tkey = [(min(ctype(a), ctype(b)), max(ctype(a), ctype(b))) for a, b in hands]
    def name(c):
        ty = ctype(c)
        if ty == TW: return 'W'
        if ty == TJ: return 'J'
        s, r = ty // NR, ty % NR
        if kind == 'suited' and s == 0: return 'T%d' % r            # rank index among the remaining trumps: 1 lowest ... NR-1 highest
        return 'abcd'[s - (1 if kind == 'suited' else 0)] + RANKS[r]
    def eff(c):
        ty = ctype(c)
        if ty == TW: return 'W'
        if ty == TJ: return 'J'
        s, r = ty // NR, ty % NR
        if kind == 'suited' and s == 0: return 'Ttop' if r == NR - 1 else 'T'
        return 'A' if r == NR - 1 else 'x'
    ORDER = {'W': 0, 'Ttop': 1, 'T': 2, 'A': 3, 'x': 4, 'J': 5}
    def hclass(a, b):
        ea, eb = eff(a), eff(b)
        if ORDER[ea] > ORDER[eb]: ea, eb = eb, ea
        s = ea + ' + ' + eb
        ta, tb = ctype(a), ctype(b)
        if ea == 'Ttop' and eb == 'T': s = 'Ttop + T (second trump)' if (min(ta, tb) % NR == NR - 2) else 'Ttop + T (lower trump)'
        if ea in ('A', 'x') and eb in ('A', 'x'): s += ' (same suit)' if ta // NR == tb // NR else ' (two suits)'
        return s
    cls = [hclass(a, b) for a, b in hands]
    # strategies as arrays over card-level hands
    s0 = np.array([B[0][(k[0], k[1], -1, -1)] for k in tkey])                                        # H x 3
    s1 = np.array([[B[1][(k[0], k[1], b0, -1)] for b0 in range(3)] for k in tkey])                   # H x 3 x 3
    s2 = np.array([[[B[2][(k[0], k[1], b0, b1)] for b1 in range(3)] for b0 in range(3)] for k in tkey])   # H x 3 x 3 x 3
    def incl_excl_one(f):           # F[h] = sum of f over hands disjoint from h          (f: array over hands)
        tot = f.sum(); s = np.zeros(n); np.add.at(s, hi, f); np.add.at(s, hj, f)
        return tot - s[hi] - s[hj] + f
    def pair_sum(f, g):             # R[h] = sum over (hf, hg) mutually disjoint and both disjoint from h of f(hf) g(hg)
        tot = f.sum(); s = np.zeros(n); np.add.at(s, hi, f); np.add.at(s, hj, f)
        M = np.zeros((n, n)); M[hi, hj] = f; M[hj, hi] = f                                            # f of the hand {c, c'}
        R = np.zeros(H)
        for x in range(H):          # x = the excluded hand h; vector over hg
            a, b = hi[x], hj[x]
            ok = (hi != a) & (hi != b) & (hj != a) & (hj != b)
            F = tot - s[a] - s[b] - s[hi] - s[hj] + f[x] + f + M[a, hi] + M[a, hj] + M[b, hi] + M[b, hj]
            R[x] = (g * F * ok).sum()
        return R
    n1 = (n - 2) * (n - 3) / 2.0; n2 = n1 * (n - 4) * (n - 5) / 2.0
    # seat 2 (second bidder): P(b0 | own hand)
    pb0 = np.stack([incl_excl_one(s0[:, b]) for b in range(3)], axis=1) / n1                          # H x 3
    # seat 3 (dealer): P(b0, b1 | own hand)
    pb01 = np.zeros((H, 3, 3))
    for b0 in range(3):
        for b1 in range(3): pb01[:, b0, b1] = pair_sum(s0[:, b0], s1[:, b0, b1]) / n2
    assert abs(pb0.sum(axis=1) - 1).max() < 1e-9 and abs(pb01.sum(axis=(1, 2)) - 1).max() < 1e-9, 'probabilities of the earlier bids do not sum to one'
    w = 1.0 / H
    dist = {1: s0.sum(axis=0) * w, 2: np.einsum('hb,hbc->c', pb0, s1) * w, 3: np.einsum('hab,habc->c', pb01, s2) * w}
    sumdist = np.zeros(7)
    # joint distribution of the three bids needs the dealer's hand jointly with the others: P(b0,b1,b2) = sum_h3 P(h3) P(b0,b1|h3) s2
    joint = np.einsum('hab,habc->abc', pb01, s2) * w
    for b0, b1, b2 in itertools.product(range(3), repeat=3): sumdist[b0 + b1 + b2] += joint[b0, b1, b2]
    # ---- seat 1 table by type-level hand
    rows = {}
    for x, (a, b) in enumerate(hands):
        k = tkey[x]
        if k not in rows:
            p = s0[x]; nm = sorted([name(a), name(b)], key=lambda s: (s[0] not in 'W', s[0] != 'T', s))
            rows[k] = dict(hand=' '.join(nm), type_low=k[0], type_high=k[1], card_level_hands=0, hand_class=cls[x], p_bid0=p[0], p_bid1=p[1], p_bid2=p[2],
                           bid=int(np.argmax(p)), pure=int(p.max() >= 0.99))
        rows[k]['card_level_hands'] += 1
    # expected score of each bid for every hand (seat 1), from the best-response traversal: ev_bid<b> = expected points given the hand
    # when he bids b and then plays a best response against the other two seats of the profile
    BV = load_values(root); rw = None
    if BV is not None:
        rw = json.load(open('out/%s_r%d_cert.json' % (tag, root)))['root_weight']
        for k, r in rows.items():
            p, qs, qb = BV[0][(k[0], k[1], -1, -1)]; wt = rw * r['card_level_hands'] / H
            e = [q / wt for q in qb]; es = [q / wt for q in qs]; order = sorted(range(3), key=lambda b: -e[b])
            r.update(ev_bid0=e[0], ev_bid1=e[1], ev_bid2=e[2], best_bid=order[0], margin=e[order[0]] - e[order[1]],
                     loss_of_bid=e[order[0]] - sum(p[b] * e[b] for b in range(3)), loss_total=e[order[0]] - sum(p[b] * es[b] for b in range(3)))
    with open('out/%s_seat1_bids_%s.csv' % (tag, kind), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(next(iter(rows.values())).keys())); wr.writeheader()
        for k in sorted(rows): wr.writerow({kk: (('%.4f' % v) if isinstance(v, float) else v) for kk, v in rows[k].items()})
    # ---- class summaries for the three seats
    def summarise(P, wts, purefrac=None):   # P: H x 3 bid probabilities, wts: weights over hands; purefrac: share of pure decisions per hand
        out = {}                            # (given when P is a mixture over several bid histories; otherwise purity is read from P itself)
        for c in sorted(set(cls), key=lambda c: (ORDER[c.split(' ')[0]], ORDER[c.split(' + ')[1].split(' ')[0]], c)):
            m = np.array([cc == c for cc in cls]); ww = wts[m]; tot = ww.sum()
            if tot <= 0: continue
            pp = (P[m] * ww[:, None]).sum(axis=0) / tot
            pf = (P[m].max(axis=1) >= 0.99) if purefrac is None else purefrac[m]
            out[c] = dict(mass=float(tot), p0=float(pp[0]), p1=float(pp[1]), p2=float(pp[2]), mean=float(pp[1] + 2 * pp[2]), pure=float((ww * pf).sum() / tot))
        return out
    wH = np.full(H, w)
    res = dict(kind=kind, hands_card_level=H, hands_type_level=len(rows), bid_distribution={str(k): [float(x) for x in v] for k, v in dist.items()},
               mean_bid={str(k): float(v[1] + 2 * v[2]) for k, v in dist.items()}, sum_of_bids_distribution=[float(x) for x in sumdist],
               bids_sum_below_equal_above=[float(sumdist[:2].sum()), float(sumdist[2]), float(sumdist[3:].sum())],
               seat1_pure_share=float((s0.max(axis=1) >= 0.99).mean()), classes={})
    res['classes']['seat1'] = summarise(s0, wH)
    pur1 = (s1.max(axis=2) >= 0.99); pur2 = (s2.max(axis=3) >= 0.99)                               # H x 3 and H x 3 x 3: is the decision pure
    res['classes']['seat2_all_earlier_bids'] = summarise(np.einsum('hb,hbc->hc', pb0, s1), wH, (pb0 * pur1).sum(axis=1))
    for b0 in range(3): res['classes']['seat2_after_bid_%d' % b0] = summarise(s1[:, b0, :], pb0[:, b0] * w)
    res['classes']['seat3_all_earlier_bids'] = summarise(np.einsum('hab,habc->hc', pb01, s2), wH, (pb01 * pur2).sum(axis=(1, 2)))
    for sb in range(5):
        P = np.zeros((H, 3)); ww = np.zeros(H); pf = np.zeros(H)
        for b0 in range(3):
            for b1 in range(3):
                if b0 + b1 == sb: P += pb01[:, b0, b1][:, None] * s2[:, b0, b1, :]; ww += pb01[:, b0, b1]; pf += pb01[:, b0, b1] * pur2[:, b0, b1]
        P = np.where(ww[:, None] > 0, P / np.maximum(ww, 1e-300)[:, None], 0); pf = np.where(ww > 0, pf / np.maximum(ww, 1e-300), 0)
        res['classes']['seat3_after_sum_%d' % sb] = summarise(P, ww * w, pf)
    res['pure_share_by_seat'] = dict(seat1=float((s0.max(axis=1) >= 0.99).mean()), seat2=float((pb0 * (s1.max(axis=2) >= 0.99)).sum() * w), seat3=float((pb01 * (s2.max(axis=3) >= 0.99)).sum() * w))
    # ---- by rank (seat 1): one row per (companion kind, rank of the suited card)
    byrank = []
    def add(label, sel, keyf):
        g = {}
        for x in range(H):
            if sel(x):
                k = keyf(x); a = g.setdefault(k, np.zeros(4)); a[:3] += s0[x]; a[3] += 1
        for k in sorted(g): a = g[k]; byrank.append(dict(table=label, key=k, hands=int(a[3]), p_bid0=a[0] / a[3], p_bid1=a[1] / a[3], p_bid2=a[2] / a[3], mean_bid=(a[1] + 2 * a[2]) / a[3]))
    E = [(eff(a), eff(b)) for a, b in hands]; T = [(ctype(a), ctype(b)) for a, b in hands]
    def other_rank(x, special):   # rank index (0..NR-1) of the suited card held beside a special card
        ta, tb = T[x]; return (tb if ta >= NSU else ta) % NR
    if kind == 'suited':
        for sp, lab in (('W', 'Wizard + trump, by trump rank (1 = lowest of the remaining trumps)'), ('J', 'Jester + trump, by trump rank')):
            add(lab, lambda x, sp=sp: sp in E[x] and ('T' in E[x] or 'Ttop' in E[x]), lambda x: other_rank(x, 0))
        add('one trump + one side card below the Ace, by trump rank', lambda x: (E[x][0] in ('T', 'Ttop')) != (E[x][1] in ('T', 'Ttop')) and 'x' in E[x], lambda x: min(T[x]) % NR)
        add('one trump + side Ace, by trump rank', lambda x: (E[x][0] in ('T', 'Ttop')) != (E[x][1] in ('T', 'Ttop')) and 'A' in E[x], lambda x: min(T[x]) % NR)
        add('two trumps, by the rank of the higher trump', lambda x: all(e in ('T', 'Ttop') for e in E[x]), lambda x: max(T[x]) % NR)
        add('two trumps, by the rank of the lower trump', lambda x: all(e in ('T', 'Ttop') for e in E[x]), lambda x: min(T[x]) % NR)
    side = lambda x: all(e in ('A', 'x') for e in E[x])
    for sp, lab in (('W', 'Wizard + side card, by rank of the side card (0 = 2 ... 12 = Ace)'), ('J', 'Jester + side card, by rank of the side card')):
        add(lab, lambda x, sp=sp: sp in E[x] and ('A' in E[x] or 'x' in E[x]), lambda x: other_rank(x, 0))
    add('two side cards of one suit, by rank of the higher card', lambda x: side(x) and T[x][0] // NR == T[x][1] // NR, lambda x: max(T[x][0] % NR, T[x][1] % NR))
    add('two side cards of two suits, by rank of the higher card', lambda x: side(x) and T[x][0] // NR != T[x][1] // NR, lambda x: max(T[x][0] % NR, T[x][1] % NR))
    add('two side cards of two suits, by rank of the lower card', lambda x: side(x) and T[x][0] // NR != T[x][1] // NR, lambda x: min(T[x][0] % NR, T[x][1] % NR))
    with open('out/%s_seat1_by_rank_%s.csv' % (tag, kind), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=['table', 'key', 'hands', 'p_bid0', 'p_bid1', 'p_bid2', 'mean_bid']); wr.writeheader()
        for r in byrank: wr.writerow({k: (('%.4f' % v) if isinstance(v, float) else v) for k, v in r.items()})
    res['by_rank'] = byrank
    # ---- rules of paper Section 6.2 that the bidding tables decide
    c1 = res['classes']['seat1']; g = lambda d, k, f: d[k][f] if k in d else None
    rules = {}
    if kind == 'suited':
        rules['first_W_Ttop_bid2'] = g(c1, 'W + Ttop', 'p2'); rules['first_W_T_bid2'] = g(c1, 'W + T', 'p2')
        m = np.array([c in ('W + A', 'W + x', 'W + J') for c in cls]); rules['first_W_side_or_J_bid1'] = float(s0[m, 1].mean())
        rules['first_J_Ttop_bid1'] = g(c1, 'Ttop + J', 'p1'); rules['first_J_T_bid1'] = g(c1, 'T + J', 'p1')
        rules['first_top_two_trumps_bid2'] = g(c1, 'Ttop + T (second trump)', 'p2')
        m = np.array([c in ('Ttop + T (lower trump)', 'T + T') for c in cls]); rules['first_other_two_trumps_bid2'] = float(s0[m, 2].mean())
        for sb in range(4): rules['dealer_two_trumps_below_top_meanbid_after_sum%d' % sb] = g(res['classes']['seat3_after_sum_%d' % sb], 'T + T', 'mean')
    hasW = np.array([TW in T[x] for x in range(H)])
    rules['seat1_bid0_with_wizard'] = float(s0[hasW, 0].mean()); rules['seat2_bid0_with_wizard'] = float((pb0[hasW] * s1[hasW][:, :, 0]).sum() / hasW.sum())
    rules['seat3_bid0_with_wizard'] = float((pb01[hasW] * s2[hasW][:, :, :, 0]).sum() / hasW.sum())
    # leader holding exactly one Wizard, own bid 1: probability of leading the Wizard, by the other card and by the dealer's bid
    oneW = np.array([(T[x][0] == TW) != (T[x][1] == TW) for x in range(H)])
    num = {}; den = {}
    for b1 in range(3):
        for b2 in range(3):
            pr = pair_sum(s2[:, 1, b1, b2], s1[:, 1, b1]) / n2                                       # P(b1, b2 | leader's hand, b0 = 1)
            for x in np.nonzero(oneW)[0]:
                k = tkey[x]; row = L[(k[0], k[1], 1, b1, b2)]; pW = row[0] if k[0] == TW else row[1]       # slot 0 = lower type
                wgt = w * s0[x, 1] * pr[x]; oc = [e for e in E[x] if e != 'W'][0]
                for key in ('leader_W_plus_%s_bid1_leadW' % oc, 'leader_W_plus_%s_bid1_leadW_dealer_bid%d' % (oc, b2)):
                    num[key] = num.get(key, 0.0) + wgt * pW; den[key] = den.get(key, 0.0) + wgt
    for k in sorted(num): rules[k] = (num[k] / den[k]) if den[k] > 1e-12 else None; rules[k + '_mass'] = den[k]
    # second player (seat 2) with own bid 0 after a Wizard lead: probability of throwing the stronger of two different cards.
    # Weighted by the probability of the situation.  No filter for payoff relevance (rules.py has one; it needs deal enumeration).
    if F:
        def strength(ty):
            if ty == TJ: return 0
            if ty == TW: return 1000
            return (100 if (kind == 'suited' and ty // NR == 0) else 1) + ty % NR
        nW = np.array([(T[x][0] == TW) + (T[x][1] == TW) for x in range(H)]); num2 = den2 = 0.0
        for b0 in range(3):
            for b2 in range(3):
                lw = np.zeros(H)                                                                      # P(the leader leads a Wizard | his hand, bids)
                for x in range(H):
                    if nW[x] == 2: lw[x] = 1.0
                    elif nW[x] == 1: k = tkey[x]; row = L[(k[0], k[1], b0, 0, b2)]; lw[x] = row[0] if k[0] == TW else row[1]
                reach = pair_sum(s0[:, b0] * lw, s2[:, b0, 0, b2]) / n2
                for x in range(H):
                    k = tkey[x]; row = F.get((k[0], k[1], b0, 0, b2))
                    if row is None or int(row[2]) != 3: continue
                    sa, sb = strength(k[0]), strength(k[1])
                    if sa == sb: continue
                    wgt = w * s1[x, b0, 0] * reach[x]; num2 += wgt * (row[1] if sb > sa else row[0]); den2 += wgt
        rules['seat2_bid0_under_led_wizard_throws_stronger_unfiltered'] = (num2 / den2) if den2 > 1e-12 else None
        rules['seat2_bid0_under_led_wizard_throws_stronger_unfiltered_mass'] = den2
    res['rules'] = rules
    # ---- how good is every bid: best-response values of the bids at every bid decision (needs the `bidvalues` file)
    if BV is not None:
        bv = {}
        W = [{}, {}, {}]                                              # probability of each bid decision (type-level hand, earlier bids), given the upcard class
        for x in range(H):
            k = tkey[x]; W[0][(k[0], k[1], -1, -1)] = W[0].get((k[0], k[1], -1, -1), 0.0) + w
            for b0 in range(3):
                W[1][(k[0], k[1], b0, -1)] = W[1].get((k[0], k[1], b0, -1), 0.0) + w * pb0[x, b0]
                for b1 in range(3): W[2][(k[0], k[1], b0, b1)] = W[2].get((k[0], k[1], b0, b1), 0.0) + w * pb01[x, b0, b1]
        nm = {k: r['hand'] for k, r in rows.items()}
        for seat in range(3):
            tot = ok = mean = meanbid = 0.0; worst = (0.0, None); nd = 0; nbad = 0; big = 0.0; hist = [0.0] * 5; bad = []; full = []
            for key, wt in sorted(W[seat].items()):
                if wt <= 1e-13 or key not in BV[seat]: continue
                p, qs, qb = BV[seat][key]; e = [q / (rw * wt) for q in qb]; es = [q / (rw * wt) for q in qs]; order = sorted(range(3), key=lambda b: -e[b])
                modal = int(np.argmax(p)); lt = e[order[0]] - sum(p[b] * es[b] for b in range(3)); lb = e[order[0]] - sum(p[b] * e[b] for b in range(3)); mg = e[order[0]] - e[order[1]]
                tot += wt; mean += wt * lt; meanbid += wt * lb; nd += 1
                full.append([nm[(key[0], key[1])], key[0], key[1]] + [b for b in key[2:2 + seat]] + ['%.3e' % wt] + ['%.4f' % x for x in p] + [modal] + ['%.4f' % x for x in e] + [order[0], '%.4f' % mg, '%.4f' % lb])
                if modal == order[0]: ok += wt
                else:
                    nbad += 1
                    if wt >= 1e-6: bad.append(dict(hand=nm[(key[0], key[1])], earlier_bids=[b for b in key[2:] if b >= 0], probability=wt, modal_bid=modal, best_bid=order[0], ev=[round(v, 4) for v in e], loss_of_bid=lb))
                if wt >= 1e-6 and lt > worst[0]: worst = (lt, dict(hand=nm[(key[0], key[1])], earlier_bids=[b for b in key[2:] if b >= 0], probability=wt, p=p, ev=[round(v, 4) for v in e]))
                if lb > 0.5: big += wt
                hist[0 if mg < 0.1 else 1 if mg < 0.5 else 2 if mg < 1 else 3 if mg < 2 else 4] += wt
            bad.sort(key=lambda d: -d['loss_of_bid'] * d['probability'])
            if seat > 0:      # the complete table of seats 2 and 3: one row per hand type and earlier bids that occur with positive probability
                with gzip.open('out/%s_seat%d_bids_%s.csv.gz' % (tag, seat + 1, kind), 'wt', newline='') as f:
                    wr = csv.writer(f); wr.writerow(['hand', 'type_low', 'type_high'] + ['bid_seat%d' % (j + 1) for j in range(seat)] + ['probability', 'p_bid0', 'p_bid1', 'p_bid2', 'bid', 'ev_bid0', 'ev_bid1', 'ev_bid2', 'best_bid', 'margin', 'loss_of_bid'])
                    wr.writerows(full)
            bv['seat%d' % (seat + 1)] = dict(decisions=nd, probability_covered=tot, share_modal_bid_is_best=ok / tot, decisions_modal_bid_not_best=nbad, mean_loss=mean / tot, mean_loss_from_bids=meanbid / tot,
                                             largest_loss_at_a_decision_with_probability_1e6_or_more=worst[0], largest_loss_where=worst[1], share_with_bid_loss_above_half_a_point=big / tot,
                                             share_by_margin_below_0p1_0p5_1_2_above=[h / tot for h in hist], modal_bid_not_best=bad[:40])
        res['bid_values'] = bv
    return res
out = {}
for root, kind in ((0, 'suited'), (NR + 1, 'jester')):
    r = analyse(root, kind)
    if r is not None: out[kind] = r
json.dump(out, open('out/%s_bids.json' % tag, 'w'), indent=1)
L = []
for kind, r in out.items():
    L.append('**%s upcard: bids by hand class.** Each cell: P(bid 0) / P(bid 1) / P(bid 2); "pure" is the share of the class (by probability) where one bid has probability 0.99 or more.' % kind.capitalize()); L.append('')
    L.append('| hand class | share of hands | seat 1 | pure | seat 2 (over the first bids) | seat 3 (over the earlier bids) |'); L.append('|---|---|---|---|---|---|')
    c1 = r['classes']['seat1']; c2 = r['classes']['seat2_all_earlier_bids']; c3 = r['classes']['seat3_all_earlier_bids']
    for c in c1:
        f = lambda d: '%.2f / %.2f / %.2f' % (d[c]['p0'], d[c]['p1'], d[c]['p2'])
        L.append('| %s | %.4f | %s | %.2f | %s | %s |' % (c, c1[c]['mass'], f(c1), c1[c]['pure'], f(c2), f(c3)))
    L.append('')
open('out/%s_bids.md' % tag, 'w').write('\n'.join(L) + '\n')
# ---- seats 2 and 3 conditional on the earlier bids
LC = []
for kind, r in out.items():
    C = r['classes']; order = list(C['seat1'].keys())
    for title, keys, heads in (('%s upcard, seat 2: bids by hand class, by the first bid.' % kind.capitalize(), ['seat2_after_bid_%d' % b for b in range(3)], ['first bid %d' % b for b in range(3)]),
                               ('%s upcard, seat 3 (dealer): bids by hand class, by the sum of the two earlier bids.' % kind.capitalize(), ['seat3_after_sum_%d' % b for b in range(5)], ['earlier bids sum to %d' % b for b in range(5)])):
        LC.append('**%s** Each cell: P(bid 0) / P(bid 1) / P(bid 2) of the class given that history; "-" means the class never meets that history.' % title); LC.append('')
        LC.append('| hand class | ' + ' | '.join(heads) + ' |'); LC.append('|---|' + '---|' * len(keys))
        tot = [sum(v['mass'] for v in C[k].values()) for k in keys]
        LC.append('| probability of this history | ' + ' | '.join('%.4f' % t for t in tot) + ' |')
        for c in order:
            LC.append('| %s | ' % c + ' | '.join(('%.2f / %.2f / %.2f' % (C[k][c]['p0'], C[k][c]['p1'], C[k][c]['p2'])) if c in C[k] and C[k][c]['mass'] > 1e-12 else '-' for k in keys) + ' |')
        LC.append('| all hands | ' + ' | '.join(('%.2f / %.2f / %.2f' % tuple(sum(v['mass'] * v[p] for v in C[k].values()) / t for p in ('p0', 'p1', 'p2'))) if t > 0 else '-' for k, t in zip(keys, tot)) + ' |')
        LC.append('| share of pure decisions | ' + ' | '.join(('%.3f' % (sum(v['mass'] * v['pure'] for v in C[k].values()) / t)) if t > 0 else '-' for k, t in zip(keys, tot)) + ' |')
        LC.append('')
open('out/%s_bids_conditional.md' % tag, 'w').write('\n'.join(LC) + '\n')
# ---- how good is every bid
LV = []
if any('bid_values' in r for r in out.values()):
    kinds = [k for k in out if 'bid_values' in out[k]]
    LV.append('| quantity | ' + ' | '.join('%s upcard, seat %d' % (k.capitalize() if k == 'jester' else k, s) for k in kinds for s in (1, 2, 3)) + ' |'); LV.append('|---|' + '---|' * (3 * len(kinds)))
    def row(label, f): LV.append('| %s | ' % label + ' | '.join(f(out[k]['bid_values']['seat%d' % s]) for k in kinds for s in (1, 2, 3)) + ' |')
    row('bid decisions (hand type and earlier bids) with positive probability', lambda d: '%d' % d['decisions'])
    row('share of the probability where the bid of the profile is the best bid', lambda d: '%.4f' % d['share_modal_bid_is_best'])
    row('decisions where it is not', lambda d: '%d' % d['decisions_modal_bid_not_best'])
    row('mean loss per decision, points (equals the seat\'s conditional gain in the certificate)', lambda d: '%.5f' % d['mean_loss'])
    row('of which from the bid itself', lambda d: '%.5f' % d['mean_loss_from_bids'])
    row('largest loss at one decision of probability 1e-6 or more, points', lambda d: '%.3f' % d['largest_loss_at_a_decision_with_probability_1e6_or_more'])
    row('share where the bid loses more than 0.5 points', lambda d: '%.5f' % d['share_with_bid_loss_above_half_a_point'])
    row('share where the best bid leads the second best by less than 0.1 / 0.1 to 0.5 / 0.5 to 1 / 1 to 2 / more than 2 points', lambda d: ' / '.join('%.3f' % x for x in d['share_by_margin_below_0p1_0p5_1_2_above']))
open('out/%s_bid_values.md' % tag, 'w').write('\n'.join(LV) + '\n')
print('\n'.join(L)); print(json.dumps({k: {kk: v[kk] for kk in ('bid_distribution', 'mean_bid', 'bids_sum_below_equal_above', 'pure_share_by_seat')} for k, v in out.items()}, indent=1))
