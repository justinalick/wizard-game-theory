#!/usr/bin/env python3
"""judge.py -- referee2/r1: exact equilibrium test from count tables.

  python3 -I judge.py profile.txt tables.txt [out.json] [--quiet]

Reads a profile (dealer rule + bid masks) and the count tables written by
`rv m1|m2|m3`, and decides in exact integer / rational arithmetic:

 (i)  at every information set of positive probability the bid is optimal:
      bid 1 needs 7*W >= 3*N, bid 0 needs 7*W <= 3*N (W, N weighted deal counts);
 (ii) for every dealer card every suit named with positive probability attains
      max over the four suits of  U(d,t) = sum_h max(40*WD - 10*ND, 20*ND - 30*WD),
      the dealer's expected score (times 58!/(59-n)!) when he names t and then bids
      optimally after hearing the others' bids for t. Suits outside his rule are
      included in the max.
Also: smallest |posterior - 3/7|, exact ties, reachability mismatches (information
sets of seats 1..n-1 that have probability zero but would be reached after a dealer
deviation), exact seat values, the dealer's value of every suit for every card.
No floating point is used in any comparison; decimals are printed for reading only.
"""
import sys, json
from fractions import Fraction as Fr

NC = 59
RANKS = "23456789TJQKA"
SUITS = ["spades", "hearts", "diamonds", "clubs"]


def cardname(c):
    if c < 52:
        return RANKS[c % 13] + "shdc"[c // 13]
    return "W%d" % (c - 52) if c < 55 else "J%d" % (c - 55)


def ff(a, m):
    r = 1
    for k in range(m):
        r *= (a - k)
    return r


def load_profile(path):
    with open(path) as f:
        tok = f.read().split()
    n, D = int(tok[0]), int(tok[1])
    X = [[int(tok[2 + 4 * c + t]) for t in range(4)] for c in range(NC)]
    rest = tok[2 + 4 * NC:]
    assert len(rest) % 4 == 0
    M = {}
    for k in range(0, len(rest), 4):
        t, i, h = int(rest[k]), int(rest[k + 1]), int(rest[k + 2])
        assert (t, i, h) not in M
        M[(t, i, h)] = int(rest[k + 3], 16)
    assert len(M) == 4 * ((1 << n) - 1), "wrong number of mask lines"
    for c in range(NC):
        assert sum(X[c]) == D and min(X[c]) >= 0
    return n, D, X, M


def load_tables(path, n):
    S, Dl = {}, {}
    with open(path) as f:
        for line in f:
            p = line.split()
            if p[0] == "S":
                S[(int(p[1]), int(p[2]), int(p[3]), int(p[4]))] = (int(p[5]), int(p[6]), int(p[7]))
            elif p[0] == "D":
                Dl[(int(p[1]), int(p[2]), int(p[3]))] = (int(p[4]), int(p[5]))
    assert len(S) == 4 * ((1 << (n - 1)) - 1) * NC, "seat table incomplete"
    assert len(Dl) == 4 * (1 << (n - 1)) * NC, "dealer table incomplete"
    return S, Dl


def judge(prof, tab):
    n, D, X, M = prof
    S, Dl = tab
    deals = ff(59, n)
    others = ff(58, n - 1)
    res = {"n": n, "D": D}
    viol_others, viol_dealer = [], []
    ties = []
    mism = 0
    nonzero_offpath = 0
    onpath_others = onpath_dealer = 0
    best_margin = None  # (Fraction, description)
    seatsum = [0] * n

    def upd_margin(W, N, desc):
        nonlocal best_margin
        m = Fr(abs(7 * W - 3 * N), 7 * N)
        if best_margin is None or m < best_margin[0]:
            best_margin = (m, desc)

    # ---- seats 1..n-1 (0-based 0..n-2)
    for i in range(n - 1):
        tot_w = 0
        for t in range(4):
            tot_u = 0
            for h in range(1 << i):
                mask = M[(t, i, h)]
                for c in range(NC):
                    NU, NW, WW = S[(t, i, h, c)]
                    assert 0 <= WW <= NW and NW <= D * NU
                    tot_u += NU
                    tot_w += NW
                    bid = (mask >> c) & 1
                    if NW == 0:
                        if bid:
                            nonzero_offpath += 1
                        if NU > 0:
                            mism += 1
                        continue
                    onpath_others += 1
                    s = 7 * WW - 3 * NW
                    desc = "suit %d named, seat %d, history bits %d, card %d (%s)" % (t, i + 1, h, c, cardname(c))
                    if s == 0:
                        ties.append(desc)
                    elif (s > 0) != (bid == 1):
                        loss = Fr(abs(70 * WW - 30 * NW), D * deals)
                        viol_others.append((desc, bid, str(Fr(WW, NW)), str(loss)))
                    upd_margin(WW, NW, desc)
                    seatsum[i] += (40 * WW - 10 * NW) if bid else (20 * NW - 30 * WW)
            assert tot_u == deals, "unweighted deal count wrong"
        assert tot_w == D * deals, "weighted deal count wrong"

    # ---- dealer
    U = [[0] * 4 for _ in range(NC)]      # optimal bidding after naming t
    V = [[0] * 4 for _ in range(NC)]      # the profile's bids after naming t
    always0 = [[True] * 4 for _ in range(NC)]   # optimal bid is 0 (strictly) at every history
    winsum = [[0] * 4 for _ in range(NC)]
    for t in range(4):
        for d in range(NC):
            tot = 0
            for h in range(1 << (n - 1)):
                ND, WD = Dl[(t, h, d)]
                assert 0 <= WD <= ND
                tot += ND
                winsum[d][t] += WD
                bid = (M[(t, n - 1, h)] >> d) & 1
                if ND == 0:
                    if bid:
                        nonzero_offpath += 1
                    continue
                e1, e0 = 40 * WD - 10 * ND, 20 * ND - 30 * WD
                U[d][t] += max(e1, e0)
                V[d][t] += e1 if bid else e0
                if e1 >= e0:
                    always0[d][t] = False
                if X[d][t] == 0:
                    if bid:
                        nonzero_offpath += 1
                    continue
                onpath_dealer += 1
                s = 7 * WD - 3 * ND
                desc = "suit %d named, dealer, history bits %d, card %d (%s)" % (t, h, d, cardname(d))
                if s == 0:
                    ties.append(desc)
                elif (s > 0) != (bid == 1):
                    loss = Fr(abs(70 * WD - 30 * ND) * X[d][t], D * deals)
                    viol_dealer.append((desc, bid, str(Fr(WD, ND)), str(loss)))
                upd_margin(WD, ND, desc)
            assert tot == others, "dealer deal count wrong"
    gain_max = 0
    gain_pairs = []
    indiff_types = 0
    min_outside_margin = None
    for d in range(NC):
        best = max(U[d])
        outside_equal = False
        for t in range(4):
            if X[d][t] > 0:
                g = best - U[d][t]
                if g > 0:
                    gain_pairs.append((d, t, str(Fr(g, others))))
                gain_max = max(gain_max, g)
                seatsum[n - 1] += X[d][t] * V[d][t]
            else:
                mo = best - U[d][t]
                if mo == 0:
                    outside_equal = True
                if min_outside_margin is None or mo < min_outside_margin:
                    min_outside_margin = mo
        indiff_types += outside_equal
    values = [Fr(seatsum[i], D * deals) for i in range(n - 1)] + [Fr(seatsum[n - 1], D * 59 * others)]

    res["equilibrium"] = (not viol_others) and (not viol_dealer) and gain_max == 0
    res["bid_violations_others"] = viol_others
    res["bid_violations_dealer"] = viol_dealer
    res["ties"] = ties
    res["reachability_mismatches"] = mism
    res["nonzero_mask_bits_at_probability_zero_sets"] = nonzero_offpath
    res["onpath_others"] = onpath_others
    res["onpath_dealer"] = onpath_dealer
    res["min_margin"] = str(best_margin[0])
    res["min_margin_at"] = best_margin[1]
    res["dealer_largest_gain"] = str(Fr(gain_max, others))
    res["dealer_gain_pairs"] = gain_pairs
    res["dealer_types_indifferent_to_outside_suit"] = indiff_types
    res["min_margin_over_outside_suit"] = None if min_outside_margin is None else str(Fr(min_outside_margin, others))
    res["values"] = [str(v) for v in values]
    res["U"] = [[str(Fr(U[d][t], others)) for t in range(4)] for d in range(NC)]
    res["always_bid0"] = always0
    res["winprob"] = [[str(Fr(winsum[d][t], others)) for t in range(4)] for d in range(NC)]
    res["cards_naming_suit"] = [sum(1 for c in range(NC) if X[c][t] > 0) for t in range(4)]
    return res, values


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    quiet = "--quiet" in sys.argv
    prof = load_profile(args[0])
    tab = load_tables(args[1], prof[0])
    res, values = judge(prof, tab)
    n = prof[0]
    if len(args) > 2:
        with open(args[2], "w") as f:
            json.dump(res, f)
    print("### %s  (n=%d, D=%d)  tables: %s" % (args[0], n, prof[1], args[1]))
    print("  VERDICT: %s" % ("EQUILIBRIUM (exact)" if res["equilibrium"] else "NOT AN EQUILIBRIUM"))
    print("  bids that are not optimal: others %d, dealer %d; exact ties at 3/7: %d; reachability mismatches: %d"
          % (len(res["bid_violations_others"]), len(res["bid_violations_dealer"]), len(res["ties"]),
             res["reachability_mismatches"]))
    print("  information sets of positive probability: others %d, dealer %d; mask bits set at probability-zero sets: %d"
          % (res["onpath_others"], res["onpath_dealer"], res["nonzero_mask_bits_at_probability_zero_sets"]))
    mm = Fr(res["min_margin"])
    print("  smallest |posterior - 3/7|: %s = %.6f  (%s)" % (mm, float(mm), res["min_margin_at"]))
    g = Fr(res["dealer_largest_gain"])
    print("  dealer's largest gain from another suit: %s = %.6f points (%d card-suit pairs in the support not optimal)"
          % (g, float(g), len(res["dealer_gain_pairs"])))
    print("  dealer cards indifferent between their rule and a suit outside it: %d; cards naming each suit with positive probability: %s"
          % (res["dealer_types_indifferent_to_outside_suit"], res["cards_naming_suit"]))
    print("  seat values (exact):   " + "  ".join(str(v) for v in values))
    print("  seat values (decimal): " + "  ".join("%.6f" % float(v) for v in values))
    if not quiet:
        for kind in ("bid_violations_others", "bid_violations_dealer"):
            for v in res[kind][:6]:
                print("    NOT OPTIMAL: %s: bid %d, posterior %s, loss %s points" % v)
        for d, t, gg in res["dealer_gain_pairs"][:6]:
            print("    DEALER GAIN: card %d (%s) names suit %d but another suit is better by %s points" % (d, cardname(d), t, gg))
        for tdesc in res["ties"][:6]:
            print("    TIE: " + tdesc)
    return 0 if res["equilibrium"] else 1


if __name__ == "__main__":
    sys.exit(main())
