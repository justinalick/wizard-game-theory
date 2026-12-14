#!/usr/bin/env python3
"""Referee 3: independent exact check of the two round-1 equilibria after a Wizard turn-up, three players.

Written from the rule text, not from the coordinator's script.  Integer arithmetic only: the dealer's
suit probabilities are multiples of 1/12, so every probability is an integer count over 12.
The check is a direct deviation test in the extensive form:
  * for every information set of every player, the expected score of EACH action is computed by summing over
    the deals (and dealer suit choices) consistent with that information set, weighted by the profile;
  * the profile's action must be a maximizer (for a mixed dealer, every suit in the support must be a maximizer);
  * the dealer's suit choice is compared with all four suits, with his best bid after each.
Cards: 0..51 suited (suit = i // 13, rank = i % 13, rank 0 is the 2), 52..54 the three unseen Wizards, 55..58 Jesters.
"""
from fractions import Fraction as F
import itertools, sys
N = 59
def kind(c): return "S" if c < 52 else ("W" if c < 55 else "J")
def trick_winner(cards, trump):
    # first Wizard played wins
    for i, c in enumerate(cards):
        if kind(c) == "W": return i
    suited = [(i, c) for i, c in enumerate(cards) if kind(c) == "S"]
    if not suited: return 0                      # only Jesters: the first Jester
    trumps = [(c % 13, i) for i, c in suited if c // 13 == trump]
    if trumps: return max(trumps)[1]             # highest trump
    led = suited[0][1] // 13                     # suit of the first non-Jester card
    return max((c % 13, i) for i, c in suited if c // 13 == led)[1]
def score(bid, tricks): return 20 + 10 * bid if bid == tricks else -10 * abs(bid - tricks)

def check(name, sigma12):
    """sigma12[c][t] = 12 x probability that a dealer holding c names suit t."""
    assert all(sum(sigma12[c]) == 12 for c in range(N))
    on_path_suits = [t for t in range(4) if any(sigma12[c][t] for c in range(N))]
    assert on_path_suits == [0, 1, 2, 3], "a suit is never named: beliefs after it would be free"
    W = {t: {} for t in range(4)}
    for t in range(4):
        for a, b, c in itertools.permutations(range(N), 3):
            W[t][(a, b, c)] = trick_winner((a, b, c), t)
    problems = []
    # ---------- seat 1: information set (card a, named suit t)
    bid1 = {}
    for t in range(4):
        for a in range(N):
            ev = [0, 0]; tot = 0
            for b in range(N):
                if b == a: continue
                for c in range(N):
                    if c == a or c == b: continue
                    w = sigma12[c][t]
                    if not w: continue
                    x = 1 if W[t][(a, b, c)] == 0 else 0
                    tot += w; ev[0] += w * score(0, x); ev[1] += w * score(1, x)
            assert tot > 0, ("seat-1 set unreachable", t, a)
            assert ev[0] != ev[1], ("tie at seat 1", t, a)
            bid1[(t, a)] = 0 if ev[0] > ev[1] else 1
    # ---------- seat 2: information set (card b, named suit t, seat 1's bid)
    bid2 = {}; unreachable2 = 0
    for t in range(4):
        for b in range(N):
            for b1 in (0, 1):
                ev = [0, 0]; tot = 0
                for a in range(N):
                    if a == b or bid1[(t, a)] != b1: continue
                    for c in range(N):
                        if c == a or c == b: continue
                        w = sigma12[c][t]
                        if not w: continue
                        x = 1 if W[t][(a, b, c)] == 1 else 0
                        tot += w; ev[0] += w * score(0, x); ev[1] += w * score(1, x)
                if tot == 0: unreachable2 += 1; bid2[(t, b, b1)] = None; continue
                assert ev[0] != ev[1], ("tie at seat 2", t, b, b1)
                bid2[(t, b, b1)] = 0 if ev[0] > ev[1] else 1
    # ---------- dealer: bid at (card c, suit t he named, b1, b2) for EVERY suit (also suits his rule never names),
    #            then the suit choice by backward induction
    bid3 = {}; value = {}; unreachable3 = []
    for c in range(N):
        for t in range(4):
            sets = {}
            for a in range(N):
                if a == c: continue
                for b in range(N):
                    if b == a or b == c: continue
                    h = (bid1[(t, a)], bid2[(t, b, bid1[(t, a)])])
                    x = 1 if W[t][(a, b, c)] == 2 else 0
                    e = sets.setdefault(h, [0, 0, 0]); e[0] += 1; e[1] += score(0, x); e[2] += score(1, x)
            v = 0
            for h in ((0, 0), (0, 1), (1, 0), (1, 1)):
                if h not in sets: unreachable3.append((c, t, h)); continue
                n_, e0, e1 = sets[h]
                assert e0 != e1, ("tie at the dealer's bid", c, t, h)
                bid3[(c, t) + h] = 0 if e0 > e1 else 1
                v += max(e0, e1)
            value[(c, t)] = F(v, 58 * 57)          # expected score of naming t and then bidding optimally
        best = max(value[(c, t)] for t in range(4))
        for t in range(4):
            if sigma12[c][t] and value[(c, t)] != best:
                problems.append((c, t, float(best - value[(c, t)])))
    # ---------- seat values, all-make-bid frequency, by direct enumeration of the profile
    tot = [0, 0, 0]; allhit = 0; mass = 0
    for t in range(4):
        for (a, b, c), wn in W[t].items():
            w = sigma12[c][t]
            if not w: continue
            b1 = bid1[(t, a)]; b2 = bid2[(t, b, b1)]; b3 = bid3[(c, t, b1, b2)]
            ok = True
            for s, bb in enumerate((b1, b2, b3)):
                x = 1 if wn == s else 0; tot[s] += w * score(bb, x); ok = ok and (x == bb)
            allhit += w * ok; mass += w
    assert mass == 12 * 59 * 58 * 57
    sv = [F(x, mass) for x in tot]
    print("== " + name)
    print("   seat values, Wizard turned up: " + ", ".join("%.4f" % float(x) for x in sv) + "   exact: " + ", ".join(str(x) for x in sv))
    print("   all three make their bid: %.4f" % (allhit / mass))
    for t in range(4):
        tr = [r for r in range(13) if bid1[(t, t * 13 + r)] == 1]
        upper = tr == list(range(min(tr), 13)) if tr else True
        side = [c for c in range(52) if c // 13 != t and bid1[(t, c)] == 1]
        print("   suit %d named: seat 1 bids 1 on trump %s%s; side-suit cards that bid 1: %d; Wizard bids %d; Jester bids %d"
              % (t, ("from the %d up" % (min(tr) + 2)) if tr else "never", "" if upper else " (NOT an upper set)", len(side), bid1[(t, 52)], bid1[(t, 55)]))
    print("   dealer holding a Wizard, value by named suit: " + ", ".join("%.4f" % float(value[(52, t)]) for t in range(4)))
    print("   dealer holding a Jester, value by named suit: " + ", ".join("%.4f" % float(value[(55, t)]) for t in range(4)))
    print("   seat-2 information sets never reached: %d of %d" % (unreachable2, 4 * N * 2))
    print("   dealer bid sets (card, suit, b1, b2) never reached given the others' rules: %d of %d" % (len(unreachable3), 4 * N * 4))
    if unreachable3:
        byh = {}
        for c, t, h in unreachable3: byh.setdefault(h, []).append((c, t))
        for h, l in sorted(byh.items()): print("      bids %s: %d sets, e.g. dealer card kinds %s" % (h, len(l), sorted(set(kind(c) for c, t in l))))
    print("   suit choices in the dealer's support that are not optimal: %d %s" % (len(problems), problems[:5]))
    # strictness: by how much does each dealer type prefer his rule to the best suit outside its support?
    margins = []
    for c in range(N):
        outside = [value[(c, t)] for t in range(4) if not sigma12[c][t]]
        if outside: margins.append((float(max(value[(c, t)] for t in range(4) if sigma12[c][t]) - max(outside)), c))
    if margins:
        m = min(margins); print("   smallest margin of the dealer's rule over a suit outside its support: %.4f points (card %d, %s rank %d)" % (m[0], m[1], kind(m[1]), m[1] % 13 + 2 if m[1] < 52 else 0))
    return sv

def profile(jester, wizard):
    s = []
    for c in range(N):
        if c < 52: row = [12 if t == c // 13 else 0 for t in range(4)]
        elif c < 55: row = {"even": [3, 3, 3, 3], "not0": [0, 4, 4, 4]}[wizard]
        else: row = {"even": [3, 3, 3, 3], "suit0": [12, 0, 0, 0]}[jester]
        s.append(row)
    return s
a = check("Convention A: Jester and Wizard holders randomize evenly", profile("even", "even"))
b0 = check("B0 (for contrast): Jester holder names suit 0, Wizard holder randomizes evenly", profile("suit0", "even"))
b = check("Convention B: Jester holder names suit 0, Wizard holder names suits 1-3 at random", profile("suit0", "not0"))
print()
print("B minus A, Wizard turned up: " + ", ".join("%+.5f" % float(y - x) for x, y in zip(a, b)))
print("B minus A over all deals (x 4/60): " + ", ".join("%+.5f" % float((y - x) * F(4, 60)) for x, y in zip(a, b)))
