#!/usr/bin/env python3
"""claim4_robustness.py DUMP [THETA]  -- how much of "the cost of playing R among M players" (M6) rests on
what the stored round-objective table R does at information sets that all-R play does not reach?

R is a regret-minimisation average. At an information set that is (essentially) never reached when all three
players use R, the round objective does not pin R down. A player who uses R among match-objective (M) players
is led to such sets by bids and plays that R-opponents would not make.

For each starting seat k this script computes, in double precision,
  W_R    the win probability of the player who follows the stored R everywhere (re-derived here as a check),
  W_max  the largest win probability of a player who follows the stored R at every information set that all-R
         play reaches (conditional probability of the public sequence given his own cards >= THETA) and is free
         elsewhere (free per score state),
  W_min  the smallest such win probability,
  P_off  the probability that he makes at least one real decision (two or more legal card types / bids)
         at a set that all-R play does not reach.
The other two players use the stored match profile M of the score state throughout.
Uses the referee engine refmatch.py (rules, lookup, deals); the recursion below is the belief-weight search of
refmatch.best_response in floats, with a policy at the player's own nodes.
"""
import sys, itertools, time
from collections import defaultdict
from math import comb
import refmatch as R
from refmatch import NP, ONE

def fl(P): return P / ONE

def reach_table(r, tabs3):
    """{(K, seat, up, trump, named, bids, seq, hand): probability of reaching that information set}
    when seat s plays tabs3[s] (chance included)."""
    reach = defaultdict(float)
    D = R.deals(r); w0 = 1.0 / len(D); DEALER = NP - 1; BIDS = list(range(r + 1))
    def play(hands, up, trump, named, bids, leader, trick, seq, tricks, p):
        if len(seq) == NP * r: return
        seat = (leader + len(trick)) % NP
        acts = R.legal(hands[seat], R.led_of(trick))
        if len(set(R.dtype(c) for c in acts)) > 1:                 # real decisions only
            reach[(2, seat, up, trump, named, bids, seq, hands[seat])] += p
        sig = R.lookup(tabs3[seat], 2, seat, up, trump, named, bids, seq, hands[seat], acts)
        for c in acts:
            if not sig[c]: continue
            nh = hands[:seat] + (tuple(x for x in hands[seat] if x != c),) + hands[seat + 1:]
            nt = trick + (c,)
            if len(nt) == NP:
                w = (leader + R.winner(nt, trump)) % NP
                play(nh, up, trump, named, bids, w, (), seq + (c,), tricks[:w] + (tricks[w] + 1,) + tricks[w + 1:], p * fl(sig[c]))
            else:
                play(nh, up, trump, named, bids, leader, nt, seq + (c,), tricks, p * fl(sig[c]))
    def bid(hands, up, trump, named, bids, p):
        seat = len(bids)
        if seat == NP: play(hands, up, trump, named, bids, 0, (), (), (0,) * NP, p); return
        reach[(1, seat, up, trump, named, bids, (), hands[seat])] += p
        sig = R.lookup(tabs3[seat], 1, seat, up, trump, named, bids, (), hands[seat], BIDS)
        for b in BIDS:
            if sig[b]: bid(hands, up, trump, named, bids + (b,), p * fl(sig[b]))
    for hands, up in D:
        if up is not None and R.kind(up) == 1:
            reach[(0, DEALER, up, -1, 0, (), (), hands[DEALER])] += w0
            sig = R.lookup(tabs3[DEALER], 0, DEALER, up, -1, 0, (), (), hands[DEALER], list(range(R.NS)))
            for s in range(R.NS):
                if sig[s]: bid(hands, up, s, 1, (), w0 * fl(sig[s]))
        else:
            trump = R.suit(up) if (up is not None and R.kind(up) == 2) else -1
            bid(hands, up, trump, 0, (), w0)
    return reach

def chance_const(r):
    """probability of one particular own hand (and up-card) -- the same for every hand by symmetry of the deck"""
    c = 1.0 / comb(R.NC, r)
    return c if NP * r == R.NC else c / (R.NC - r)

def constrained(r, tabs3, dev, U, ftab, on, mode):
    """Value for seat dev who follows ftab at his information sets in `on` (all of them if on is None) and
    otherwise plays mode: 'max', 'min' or 'zero' (the path is dropped: with U == 1 this gives the probability
    of never making a real decision off the set). Float arithmetic."""
    cards = list(range(R.NC)); others = [s for s in range(NP) if s != dev]; DEALER = NP - 1; BIDS = list(range(r + 1))
    def own(key, vals, K, up, trump, named, bids, seq, hd, acts):
        """vals: {action: value}. Combine according to the policy at this own information set."""
        if on is None or key in on:
            sig = R.lookup(ftab, K, dev, up, trump, named, bids, seq, hd, acts)
            return sum(fl(sig[a]) * vals[a]() for a in acts if sig[a])
        if mode == 'zero': return 0.0
        xs = [vals[a]() for a in acts]
        return max(xs) if mode == 'max' else min(xs)
    def play(up, trump, named, bids, leader, trick, seq, tricks, hd, alive):
        if len(seq) == NP * r:
            return U(bids, tricks) * sum(w for w, _, _ in alive)
        seat = (leader + len(trick)) % NP
        led = R.led_of(trick)
        def go(c, nhd, lst):
            nt = trick + (c,)
            if len(nt) == NP:
                w = (leader + R.winner(nt, trump)) % NP
                return play(up, trump, named, bids, w, (), seq + (c,), tricks[:w] + (tricks[w] + 1,) + tricks[w + 1:], nhd, lst)
            return play(up, trump, named, bids, leader, nt, seq + (c,), tricks, nhd, lst)
        if seat == dev:
            acts = R.legal(hd, led)
            if len(set(R.dtype(c) for c in acts)) == 1:
                return sum(go(c, tuple(x for x in hd if x != c), alive) for c in acts) / len(acts)
            key = (2, dev, up, trump, named, bids, seq, hd)
            return own(key, {c: (lambda c=c: go(c, tuple(x for x in hd if x != c), alive)) for c in acts}, 2, up, trump, named, bids, seq, hd, acts)
        oi = others.index(seat)
        groups = defaultdict(list)
        for w, ha, hb in alive:
            ho = hb if oi else ha
            acts = R.legal(ho, led)
            sig = R.lookup(tabs3[seat], 2, seat, up, trump, named, bids, seq, ho, acts)
            for c in acts:
                if sig[c]:
                    nho = tuple(x for x in ho if x != c)
                    groups[c].append((w * fl(sig[c]), ha, nho) if oi else (w * fl(sig[c]), nho, hb))
        return sum(go(c, hd, lst) for c, lst in groups.items())
    def bid(up, trump, named, bids, hd, alive):
        seat = len(bids)
        if seat == NP: return play(up, trump, named, bids, 0, (), (), (0,) * NP, hd, alive)
        if seat == dev:
            key = (1, dev, up, trump, named, bids, (), hd)
            return own(key, {b: (lambda b=b: bid(up, trump, named, bids + (b,), hd, alive)) for b in BIDS}, 1, up, trump, named, bids, (), hd, BIDS)
        oi = others.index(seat)
        groups = defaultdict(list)
        for w, ha, hb in alive:
            sig = R.lookup(tabs3[seat], 1, seat, up, trump, named, bids, (), hb if oi else ha, BIDS)
            for b in BIDS:
                if sig[b]: groups[b].append((w * fl(sig[b]), ha, hb))
        return sum(bid(up, trump, named, bids + (b,), hd, lst) for b, lst in groups.items())
    total = 0.0; nd = 0
    for hd in itertools.combinations(cards, r):
        rest = [c for c in cards if c not in hd]
        for up in ([None] if NP * r == R.NC else rest):
            rest2 = [c for c in rest if c != up]
            alive = []
            for ha in itertools.combinations(rest2, r):
                rest3 = [c for c in rest2 if c not in ha]
                for hb in itertools.combinations(rest3, r): alive.append((1.0, ha, hb))
            nd += len(alive)
            if up is not None and R.kind(up) == 1:
                suits = list(range(R.NS))
                if dev == DEALER:
                    key = (0, dev, up, -1, 0, (), (), hd)
                    total += own(key, {s: (lambda s=s: bid(up, s, 1, (), hd, alive)) for s in suits}, 0, up, -1, 0, (), (), hd, suits)
                else:
                    oi = others.index(DEALER); groups = defaultdict(list)
                    for w, ha, hb in alive:
                        sig = R.lookup(tabs3[DEALER], 0, DEALER, up, -1, 0, (), (), hb if oi else ha, suits)
                        for s in suits:
                            if sig[s]: groups[s].append((w * fl(sig[s]), ha, hb))
                    total += sum(bid(up, s, 1, (), hd, lst) for s, lst in groups.items())
            else:
                trump = R.suit(up) if (up is not None and R.kind(up) == 2) else -1
                total += bid(up, trump, 0, (), hd, alive)
    return total / nd

def main():
    dump = sys.argv[1]; theta = float(sys.argv[2]) if len(sys.argv) > 2 else 1e-6
    R.setup(2, 2, 1, 1); t0 = time.process_time()
    tabs = R.parse_dump(dump); states = R.enum_states(); M = R.Match(tabs, states)
    last = R.NROUNDS; S0 = (0,) * NP; LAB = (99,) * NP
    vM = M.values()[1][S0]
    print("# claim 4 robustness, deck M6, THETA = %g (an information set counts as reached by all-R play when the probability of its public sequence given the player's own cards is >= THETA)" % theta)
    # reach under all-R, per round
    on = {}
    for t in range(1, last + 1):
        tR = M.tab(t, LAB)
        rt = reach_table(t, [tR] * NP); cc = chance_const(t)
        for seat in range(NP):
            conds = [(k, p / cc) for k, p in rt.items() if k[1] == seat]
            on[(t, seat)] = set(k for k, c in conds if c >= theta)
            gray = sum(1 for k, c in conds if theta * 1e-2 <= c < theta * 1e3)
            print("round %d seat %d: information sets %d, reached by all-R play %d, not reached %d (largest conditional probability among the unreached %.2e, smallest among the reached %.2e; within a factor 100 below / 1000 above THETA: %d)"
                  % (t, seat + 1, len(conds), len(on[(t, seat)]), len(conds) - len(on[(t, seat)]),
                     max([c for k, c in conds if c < theta], default=0.0), min([c for k, c in conds if c >= theta], default=0.0), gray))
    print()
    for k in range(NP):
        res = {}
        for mode in ['follow', 'max', 'min', 'zero']:
            cont = {}
            s2 = (k - (last - 1)) % NP
            for S in states[last]:
                t3 = M.tabs3(last, S); ftab = M.tab(last, LAB)
                if mode == 'zero': U = lambda b, tr: 1.0
                else:
                    U = lambda b, tr, S=S, s2=s2: R.share6([S[s] + R.score(b[s], tr[s]) // 10 for s in range(NP)])[s2] / 6.0
                cont[S] = constrained(last, t3, s2, U, ftab, None if mode == 'follow' else on[(last, s2)], mode)
            # (two-round game: round 1 is the only earlier round)
            assert last == 2
            t3 = M.tabs3(1, S0); ftab = M.tab(1, LAB)
            res[mode] = constrained(1, t3, k, lambda b, tr: cont[R.next_state(S0, b, tr)], ftab, None if mode == 'follow' else on[(1, k)], mode)
        v = float(vM[k])
        print("start seat %d: all-M win %.9f | follows stored R everywhere: W_R %.9f (cost %.4f pp) | free where all-R play does not go: W_max %.9f, W_min %.9f -> cost between %.4f and %.4f pp | P_off = %.6f"
              % (k + 1, v, res['follow'], 100 * (v - res['follow']), res['max'], res['min'], 100 * (v - res['max']), 100 * (v - res['min']), 1 - res['zero']))
    print("\n# CPU seconds %.1f" % (time.process_time() - t0))

if __name__ == '__main__':
    main()
