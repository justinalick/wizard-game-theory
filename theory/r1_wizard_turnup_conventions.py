#!/usr/bin/env python3
"""Round 1, n = 3, Wizard turned up: is the equilibrium unique?

Independent exact check (integer counts, Fractions) written by the coordinator after the theory
referee's objection. A dealer holding a Jester can never win the trick, so he is indifferent
among the four suits. We compare two tie-breaking conventions for that dealer:
  A  randomize evenly among the four suits (the convention of the paper)
  B  always name suit 0
and verify for each that (i) every bid is a best response at its posterior, and (ii) the
dealer's trump rule is a best response given the bidding it induces.
"""
from fractions import Fraction as Fr
from itertools import permutations
import sys

NS, NR = 4, 13
CARDS = [("S", s, r) for s in range(NS) for r in range(NR)] + [("W", i, 0) for i in range(3)] + [("J", i, 0) for i in range(4)]
N = len(CARDS)  # 59 unseen cards after a Wizard is turned up
assert N == 59

def winner(c, t):
    """c = (c1, c2, c3) in play order (seat 1 leads). Returns index of the trick winner."""
    for i, x in enumerate(c):
        if x[0] == "W": return i
    led = None
    for x in c:
        if x[0] == "J": continue
        led = x[1]; break
    if led is None: return 0            # all Jesters: first Jester
    best, bi = None, None
    for i, x in enumerate(c):
        if x[0] != "S": continue
        if x[1] == t: key = (2, x[2])
        elif x[1] == led: key = (1, x[2])
        else: continue
        if best is None or key > best: best, bi = key, i
    return bi

def V(q):  # value of the optimal bid in round 1 with win probability q
    return max(20 - 30 * q, 40 * q - 10)

def solve(sigma):
    """sigma[c3] = dict suit -> probability. Returns bidding rules, seat values, dealer deviation table."""
    WIN = {}
    out = {}
    # precompute winners per trump
    idx = range(N)
    bid1 = {}; bid2 = {}; bid3 = {}
    q1 = {}; q2 = {}; q3 = {}
    for t in range(NS):
        w = [sigma[c].get(t, Fr(0)) for c in idx]
        if sum(w) == 0:
            continue
        win = {}
        for a in idx:
            for b in idx:
                if b == a: continue
                for c in idx:
                    if c == a or c == b: continue
                    win[(a, b, c)] = winner((CARDS[a], CARDS[b], CARDS[c]), t)
        WIN[t] = win
        # seat 1
        for a in idx:
            num = den = Fr(0)
            for b in idx:
                if b == a: continue
                for c in idx:
                    if c == a or c == b or w[c] == 0: continue
                    den += w[c]
                    if win[(a, b, c)] == 0: num += w[c]
            q = num / den
            q1[(t, a)] = q
            assert q != Fr(3, 7)
            bid1[(t, a)] = 1 if q > Fr(3, 7) else 0
        # seat 2
        for b in idx:
            for b1 in (0, 1):
                num = den = Fr(0)
                for a in idx:
                    if a == b or bid1[(t, a)] != b1: continue
                    for c in idx:
                        if c == a or c == b or w[c] == 0: continue
                        den += w[c]
                        if win[(a, b, c)] == 1: num += w[c]
                if den == 0:
                    q = None; bid2[(t, b, b1)] = None
                else:
                    q = num / den
                    assert q != Fr(3, 7)
                    bid2[(t, b, b1)] = 1 if q > Fr(3, 7) else 0
                q2[(t, b, b1)] = q
    return WIN, bid1, bid2, q1, q2

def dealer_values(WIN, bid1, bid2):
    """For every dealer card c and every trump t that is on path: the dealer's expected score
    when he names t, hears both bids and then bids optimally. Others bid by bid1/bid2 for that t."""
    val = {}
    idx = range(N)
    for t in WIN:
        win = WIN[t]
        for c in idx:
            cnt = {}   # (b1,b2) -> [count, wins]
            for a in idx:
                if a == c: continue
                for b in idx:
                    if b == a or b == c: continue
                    b1 = bid1[(t, a)]; b2 = bid2[(t, b, b1)]
                    k = (b1, b2)
                    e = cnt.setdefault(k, [0, 0])
                    e[0] += 1
                    if win[(a, b, c)] == 2: e[1] += 1
            tot = sum(e[0] for e in cnt.values())
            v = Fr(0)
            for k, (n_, w_) in cnt.items():
                q = Fr(w_, n_)
                v += Fr(n_, tot) * V(q)
            val[(c, t)] = v
    return val

def seat_values(sigma, WIN, bid1, bid2):
    idx = range(N)
    tot = [Fr(0)] * 3; W = Fr(0)
    # dealer's bid: optimal given (t, c, b1, b2): need posterior q per information set
    info = {}
    for t in WIN:
        win = WIN[t]
        for c in idx:
            for a in idx:
                if a == c: continue
                for b in idx:
                    if b == a or b == c: continue
                    b1 = bid1[(t, a)]; b2 = bid2[(t, b, b1)]
                    e = info.setdefault((t, c, b1, b2), [0, 0])
                    e[0] += 1
                    if win[(a, b, c)] == 2: e[1] += 1
    bid3 = {k: (1 if Fr(v[1], v[0]) > Fr(3, 7) else 0) for k, v in info.items()}
    for k, v in info.items(): assert Fr(v[1], v[0]) != Fr(3, 7)
    hits_all = Fr(0)
    for t in WIN:
        win = WIN[t]
        for a in idx:
            for b in idx:
                if b == a: continue
                for c in idx:
                    if c == a or c == b: continue
                    p = sigma[c].get(t, Fr(0))
                    if p == 0: continue
                    b1 = bid1[(t, a)]; b2 = bid2[(t, b, b1)]; b3 = bid3[(t, c, b1, b2)]
                    wn = win[(a, b, c)]
                    allhit = True
                    for s, bb in enumerate((b1, b2, b3)):
                        x = 1 if wn == s else 0
                        sc = (20 + 10 * bb) if x == bb else -10
                        if x != bb: allhit = False
                        tot[s] += p * sc
                    if allhit: hits_all += p
                    W += p
    return [x / W for x in tot], hits_all / W, bid3

def describe_seat1(bid1):
    out = {}
    for t in sorted(set(k[0] for k in bid1)):
        trumps = [r for r in range(NR) if bid1[(t, t * NR + r)] == 1]
        sides = {}
        for s in range(NS):
            if s == t: continue
            rs = [r for r in range(NR) if bid1[(t, s * NR + r)] == 1]
            sides[s] = (min(rs) + 2) if rs else None
        out[t] = ((min(trumps) + 2) if trumps else None, sides, bid1[(t, 52)], bid1[(t, 55)])
    return out

def run(name, jester_rule, wizard_rule="even", own_from_rank=0):
    sigma = {}
    even = {t: Fr(1, 4) for t in range(NS)}
    for i, c in enumerate(CARDS):
        if c[0] == "S":
            if c[2] >= own_from_rank: sigma[i] = {c[1]: Fr(1)}
            else: sigma[i] = {t: Fr(1, 3) for t in range(NS) if t != c[1]}
        elif c[0] == "J":
            if jester_rule == "even": sigma[i] = even
            elif jester_rule == "two": sigma[i] = {0: Fr(1, 2), 1: Fr(1, 2)}
            else: sigma[i] = {0: Fr(1)}
        else:
            if wizard_rule == "even": sigma[i] = even
            elif wizard_rule == "not0": sigma[i] = {t: Fr(1, 3) for t in (1, 2, 3)}
            elif wizard_rule == "other two": sigma[i] = {2: Fr(1, 2), 3: Fr(1, 2)}
            else: sigma[i] = {0: Fr(1)}
    WIN, bid1, bid2, q1, q2 = solve(sigma)
    val = dealer_values(WIN, bid1, bid2)
    # dealer best-response check
    worst = Fr(0); bad = []
    for i, c in enumerate(CARDS):
        best = max(val[(i, t)] for t in WIN)
        for t, p in sigma[i].items():
            if p > 0 and val[(i, t)] < best:
                gap = best - val[(i, t)]
                bad.append((c, t, float(gap)))
                worst = max(worst, gap)
    sv, allhit, bid3 = seat_values(sigma, WIN, bid1, bid2)
    print(f"== convention {name}")
    print("   seat values given a Wizard turn-up:", " / ".join(f"{float(x):.3f}" for x in sv), f"  all make bid: {float(allhit):.4f}")
    d = describe_seat1(bid1)
    for t in d:
        tr, sides, wz, js = d[t]
        print(f"   trump named = suit {t}: seat 1 bids 1 with trump rank >= {tr}; side suits from {sides}; Wizard bids {wz}; Jester bids {js}")
    print(f"   dealer trump rule is a best response: {'YES' if not bad else 'NO'}  (largest profitable deviation {float(worst):.5f} points; {len(bad)} card-suit pairs)")
    if bad: print("   examples:", bad[:6])
    # dealer's value by card class for reference
    wz = [float(val[(52, t)]) for t in sorted(WIN)]
    js = [float(val[(55, t)]) for t in sorted(WIN)]
    print("   dealer holding a Wizard, value by named suit:", [f"{x:.4f}" for x in wz])
    print("   dealer holding a Jester, value by named suit:", [f"{x:.4f}" for x in js])
    return sv

if __name__ == "__main__":
    a = run("A: indifferent dealer randomizes evenly", "even")
    run("B0: Jester-holding dealer always names suit 0, Wizard-holding dealer randomizes evenly (not an equilibrium)", "suit0")
    b = run("B: Jester-holding dealer always names suit 0, Wizard-holding dealer randomizes among suits 1 to 3", "suit0", "not0")
    c = run("C: Jester-holding dealer names suit 0 or 1 at random, Wizard-holding dealer names suit 2 or 3 at random", "two", "other two")
    print("difference B - A given a Wizard turn-up:", " / ".join(f"{float(y - x):+.4f}" for x, y in zip(a, b)))
    print("unconditional difference (a Wizard is turned up in 4 of 60 deals):", " / ".join(f"{float((y - x) * 4 / 60):+.5f}" for x, y in zip(a, b)))
