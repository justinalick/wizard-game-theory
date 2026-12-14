#!/usr/bin/env python3
"""Exhaustive search of the Proposition 5 position under RULES.md (own implementation of legality / winner).
No trump, two tricks left, C leads. A: SA, D3 needs 1. B: HA, D4 needs 2. C: S2, H2 needs 0.
Computes (i) every legal line of play, (ii) the set of subgame-perfect outcomes after each lead,
for both possible orders of play after C (C,A,B and C,B,A) and for a range of total bids."""
from itertools import product

TRUMP = None
def suit(c): return c[0]
def rank(c): return c[1]

def legal(hand, led):
    if led is not None:
        f = [c for c in hand if suit(c) == led]
        if f:
            return f + [c for c in hand if suit(c) in ('W', 'J')]
    return list(hand)

def winner(cards):  # list of (player, card) in play order
    for pl, c in cards:
        if suit(c) == 'W':
            return pl
    led = None
    for pl, c in cards:
        if suit(c) != 'J':
            led = suit(c); break
    if led is None:
        return cards[0][0]
    best = None; key = -1
    for pl, c in cards:
        if suit(c) == 'J': continue
        cls = 2 if suit(c) == TRUMP else (1 if suit(c) == led else 0)
        k = cls * 64 + rank(c)
        if k > key: key = k; best = pl
    return best

def score(bid, tricks): return 20 + 10 * bid if bid == tricks else -10 * abs(bid - tricks)

def run(order_after_C, bids_total):
    hands = {'A': [('S', 14), ('D', 3)], 'B': [('H', 14), ('D', 4)], 'C': [('S', 2), ('H', 2)]}
    need = {'A': 1, 'B': 2, 'C': 0}
    bid = bids_total
    won0 = {p: bid[p] - need[p] for p in 'ABC'}
    ring = ['C'] + order_after_C          # clockwise order starting at C

    lines = []
    def spe(hands, leader, trick, won, hist):
        """returns set of SPE payoff vectors (A,B,C) from this node; also records all lines"""
        if all(len(h) == 0 for h in hands.values()) and not trick:
            v = tuple(score(bid[p], won[p]) for p in 'ABC')
            lines.append((tuple(hist), tuple(won[p] - won0[p] for p in 'ABC'), v))
            return {v}
        i = ring.index(leader)
        mover = ring[(i + len(trick)) % 3]
        led = None; free = False
        for pl, c in trick:
            if suit(c) == 'J': continue
            if suit(c) == 'W': free = True
            else: led = suit(c)
            break
        acts = legal(hands[mover], None if free else led)
        child = {}
        for c in acts:
            h2 = {p: list(v) for p, v in hands.items()}; h2[mover].remove(c)
            t2 = trick + [(mover, c)]
            if len(t2) == 3:
                w = winner(t2); won2 = dict(won); won2[w] += 1
                child[c] = spe(h2, w, [], won2, hist + [(mover, c)])
            else:
                child[c] = spe(h2, leader, t2, won, hist + [(mover, c)])
        k = 'ABC'.index(mover)
        out = set()
        for c in acts:
            bar = max((min(v[k] for v in child[c2]) for c2 in acts if c2 != c), default=-10**9)
            for v in child[c]:
                if v[k] >= bar: out.add(v)
        return out

    # root: C leads either card; report SPE sets per lead
    res = {}
    for lead in hands['C']:
        h2 = {p: list(v) for p, v in hands.items()}; h2['C'].remove(lead)
        r = spe(h2, 'C', [('C', lead)], dict(won0), [('C', lead)])
        res[lead] = r
    return res, lines

def fix(x):
    return x if isinstance(x, set) else x[0]

if __name__ == '__main__':
    for order in (['A', 'B'], ['B', 'A']):
        for bids in ({'A': 1, 'B': 2, 'C': 0}, {'A': 3, 'B': 4, 'C': 2}, {'A': 5, 'B': 2, 'C': 7}):
            res, lines = run(order, bids)
            print("order C,%s  bids %s" % (','.join(order), bids))
            for lead, S in res.items():
                print("   lead", lead, "-> SPE payoff vectors (A,B,C):", sorted(fix(S)))
            ctricks = set(l[1][2] for l in lines)
            print("   all %d legal lines: C's extra tricks in any line: %s" % (len(lines), sorted(ctricks)))
            if bids == {'A': 1, 'B': 2, 'C': 0} and order == ['A', 'B']:
                for l in lines:
                    print("     ", ' '.join("%s:%s%d" % (p, c[0], c[1]) for p, c in l[0]), " extra tricks A,B,C =", l[1], " payoffs", l[2])
