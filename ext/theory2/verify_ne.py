#!/usr/bin/env python3
"""verify_ne.py -- VERIFIER for task 3 (independent of wz2.c and of shared/wizard.h).

Checks in exact integer / rational arithmetic that a pure-strategy profile of three-player Wizard at hand size two
(round objective), in the subgame after one turned-up card, is a Nash equilibrium:
    for every player, (exact best-response value against the other two) == (his value under the profile).

Rules are re-implemented here from shared/RULES.md.  The best response is computed top-down by partition
refinement: the deals consistent with one of the player's information sets are carried down the tree, split by the
information set they reach next, and the player takes the action with the highest exact payoff sum.  (wz2.c works
bottom-up over fixed tables; the two share no code.)

usage: verify_ne.py PROFILE [PROFILE ...]        (files may be gzip-compressed)
Profile format (written by wz2.c):
    deck NS NR NW NJ / turnup CARD / values v0 v1 v2 / ndeals
    T hand suit                               dealer's suit after a Wizard turn-up
    B seat hand trump history bid             history = earlier bids, '-' if none
    P seat hand trump bids previous card      card played in trick 1 when both cards are legal
Cards: a1 = lowest card of suit a, ..., W1.. Wizards, J1.. Jesters.  Seat 0 leads and bids first, seat 2 deals.
"""
import sys, gzip, itertools
from fractions import Fraction as F

def kind(c): return c[0] if c[0] in "WJ" else "S"
def suit(c): return c[0]
def rank(c): return int(c[1:])

def legal(hand, trick):
    """cards of `hand` that may be played on the cards already in `trick`"""
    led = None
    for c in trick:
        if kind(c) == "J": continue
        led = suit(c) if kind(c) == "S" else None      # a Wizard first: nobody has to follow
        break
    if led is None: return list(hand)
    if not any(kind(c) == "S" and suit(c) == led for c in hand): return list(hand)
    return [c for c in hand if kind(c) != "S" or suit(c) == led]

def trick_winner(trick, trump):
    for i, c in enumerate(trick):
        if kind(c) == "W": return i
    suited = [(i, c) for i, c in enumerate(trick) if kind(c) == "S"]
    if not suited: return 0
    tr = [(rank(c), i) for i, c in suited if suit(c) == trump]
    if tr: return max(tr)[1]
    led = suit(suited[0][1])
    return max((rank(c), i) for i, c in suited if suit(c) == led)[1]

def score(bid, tricks): return 20 + 10 * tricks if bid == tricks else -10 * abs(bid - tricks)

class Game:
    def __init__(self, fn):
        op = gzip.open if fn.endswith(".gz") else open
        self.T, self.B, self.P = {}, {}, {}
        with op(fn, "rt") as f:
            for line in f:
                w = line.split()
                if not w: continue
                if w[0] == "deck": ns, nr, nw, nj = map(int, w[1:5])
                elif w[0] == "turnup": self.up = w[1]
                elif w[0] == "values": self.claim = tuple(int(x) for x in w[1:4]); self.claim_n = int(w[5])
                elif w[0] == "T": self.T[w[1]] = w[2]
                elif w[0] == "B": self.B[(int(w[1]), w[2], w[3], w[4])] = int(w[5])
                elif w[0] == "P": self.P[(int(w[1]), w[2], w[3], w[4], w[5])] = w[6]
        self.suits = "abcd"[:ns]
        self.cards = [s + str(r) for s in self.suits for r in range(1, nr + 1)] + ["W%d" % i for i in range(1, nw + 1)] + ["J%d" % i for i in range(1, nj + 1)]
        self.order = {c: i for i, c in enumerate(self.cards)}
        rest = [c for c in self.cards if c != self.up]
        self.deals = []
        for h0 in itertools.combinations(rest, 2):
            r1 = [c for c in rest if c not in h0]
            for h1 in itertools.combinations(r1, 2):
                r2 = [c for c in r1 if c not in h1]
                for h2 in itertools.combinations(r2, 2):
                    self.deals.append((h0, h1, h2))
        self.wiz_up = kind(self.up) == "W"
        self.fixed_trump = suit(self.up) if kind(self.up) == "S" else "none"
        self.deck = (ns, nr, nw, nj)

    def hname(self, h): return ".".join(sorted(h, key=self.order.get))

    def play(self, deal, who=-1, choices=()):
        """Play one deal. Player `who` uses `choices` (his own actions in order: [suit], bid, [card]) as far as they
        go; when they run out, return ('need', information-set key, actions). Otherwise return ('end', payoffs)."""
        ci = 0
        names = [self.hname(h) for h in deal]
        if self.wiz_up:
            if who == 2:
                if ci >= len(choices): return ("need", ("T", names[2]), list(self.suits))
                trump = choices[ci]; ci += 1
            else: trump = self.T[names[2]]
        else: trump = self.fixed_trump
        bids = []
        for i in range(3):
            hist = "".join(map(str, bids)) or "-"
            if who == i:
                if ci >= len(choices): return ("need", ("B", names[i], trump, hist), [0, 1, 2])
                b = choices[ci]; ci += 1
            else: b = self.B[(i, names[i], trump, hist)]
            bids.append(b)
        bs = "".join(map(str, bids)); trick = []
        for i in range(3):
            L = legal(deal[i], trick)
            if len(L) == 2:
                prev = ",".join(trick) or "-"
                if who == i:
                    if ci >= len(choices): return ("need", ("P", names[i], trump, bs, prev), L)
                    c = choices[ci]; ci += 1
                else: c = self.P[(i, names[i], trump, bs, prev)]
                assert c in L
            else: c = L[0]
            trick.append(c)
        w1 = trick_winner(trick, trump)
        left = [[c for c in deal[i] if c != trick[i]][0] for i in range(3)]
        order2 = [(w1 + j) % 3 for j in range(3)]
        w2 = order2[trick_winner([left[s] for s in order2], trump)]
        tk = [0, 0, 0]; tk[w1] += 1; tk[w2] += 1
        return ("end", [score(bids[i], tk[i]) for i in range(3)])

    def values(self):
        v = [0, 0, 0]
        for d in self.deals:
            r = self.play(d)
            for i in range(3): v[i] += r[1][i]
        return v

    def best_response(self, who):
        self.nsets = 0
        def solve(deals, choices):
            total = 0; groups = {}
            for d in deals:
                r = self.play(d, who, choices)
                if r[0] == "end": total += r[1][who]
                else: groups.setdefault((r[1], tuple(r[2])), []).append(d)
            for (key, acts), ds in groups.items():
                self.nsets += 1
                total += max(solve(ds, choices + (a,)) for a in acts)
            return total
        return solve(self.deals, ())

def main():
    ok_all = True
    for fn in sys.argv[1:]:
        g = Game(fn); n = len(g.deals)
        v = g.values()
        print("%s: deck %dx%d+%dW+%dJ, turn-up %s, %d deals, %d+%d+%d table entries" % ((fn,) + g.deck + (g.up, n, len(g.T), len(g.B), len(g.P))))
        print("   profile values (exact): " + ", ".join("%s = %.5f" % (F(x, n), x / n) for x in v) + ("   [header agrees]" if tuple(v) == g.claim and n == g.claim_n else "   [HEADER DISAGREES]"))
        ok = tuple(v) == g.claim and n == g.claim_n
        for i in range(3):
            br = g.best_response(i)
            print("   seat %d: best-response value %s, profile value %s, gain %s  (%d information sets of his examined)" % (i + 1, F(br, n), F(v[i], n), F(br - v[i], n), g.nsets))
            if br != v[i]: ok = False
            assert br >= v[i]
        print("   VERDICT: " + ("NASH EQUILIBRIUM (exact)" if ok else "NOT a Nash equilibrium"))
        ok_all = ok_all and ok
    return 0 if ok_all else 1

if __name__ == "__main__":
    sys.exit(main())
