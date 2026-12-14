#!/usr/bin/env python3
"""Round 1, n = 3, Wizard turned up: test whether the paper's equilibrium is the only PBE outcome.
Exact integer/Fraction arithmetic, full enumeration of the 59*58*57 ordered deals for each named suit.
Cards 0..51 suited (suit = c//13, rank = c%13), 52..54 the three unseen Wizards, 56..59 Jesters (55 = turned-up Wizard).
sigma[d] = tuple of 4 integer weights (common denominator 12) for the suit the dealer names holding card d."""
import sys
from fractions import Fraction as F

CARDS = [c for c in range(60) if c != 55]
isW = lambda c: 52 <= c <= 55
isJ = lambda c: c >= 56
def winner(cs, t):
    for i, c in enumerate(cs):
        if isW(c): return i
    led = None
    for c in cs:
        if not isJ(c): led = c // 13; break
    if led is None: return 0
    best = -1; key = -1
    for i, c in enumerate(cs):
        if isJ(c): continue
        s = c // 13
        k = (2 if s == t else (1 if s == led else 0)) * 64 + c % 13
        if k > key: key = k; best = i
    return best

# winner table per named suit
WIN = {}
for t in range(4):
    tab = {}
    for c1 in CARDS:
        for c2 in CARDS:
            if c2 == c1: continue
            for d in CARDS:
                if d == c1 or d == c2: continue
                tab[(c1, c2, d)] = winner((c1, c2, d), t)
    WIN[t] = tab

def solve(sigma):
    """returns bids b1[t][c1], b2[t][(c2,h1)], dealer values V[(d,t)], seat EVs (weighted by sigma), near-tie info"""
    b1 = {}; b2 = {}; V = {}; q1s = {}
    ev = [F(0), F(0), F(0)]; tot = 0
    mintie = F(1)
    for t in range(4):
        tab = WIN[t]
        num = {c: 0 for c in CARDS}; den = {c: 0 for c in CARDS}
        for (c1, c2, d), w in tab.items():
            s = sigma[d][t]
            if s:
                den[c1] += s
                if w == 0: num[c1] += s
        b1[t] = {}
        for c in CARDS:
            if den[c] == 0: b1[t][c] = None; continue
            b1[t][c] = 1 if 7 * num[c] > 3 * den[c] else 0
            q1s[(t, c)] = F(num[c], den[c])
            mintie = min(mintie, abs(F(num[c], den[c]) - F(3, 7)))
        num2 = {}; den2 = {}
        for (c1, c2, d), w in tab.items():
            s = sigma[d][t]
            if s:
                k = (c2, b1[t][c1])
                den2[k] = den2.get(k, 0) + s
                if w == 1: num2[k] = num2.get(k, 0) + s
        b2[t] = {}
        for k in den2:
            b2[t][k] = 1 if 7 * num2.get(k, 0) > 3 * den2[k] else 0
            mintie = min(mintie, abs(F(num2.get(k, 0), den2[k]) - F(3, 7)))
        # dealer: posterior after hearing (h1,h2); unweighted (he knows his card)
        cnt = {}; win = {}
        for (c1, c2, d), w in tab.items():
            h1 = b1[t][c1]
            if h1 is None: continue
            h2 = b2[t].get((c2, h1))
            if h2 is None: continue      # history unreachable under sigma (would need off-path beliefs)
            k = (d, h1, h2)
            cnt[k] = cnt.get(k, 0) + 1
            if w == 2: win[k] = win.get(k, 0) + 1
        bd = {}
        for d in CARDS:
            v = F(0); n = 0
            for h1 in (0, 1):
                for h2 in (0, 1):
                    k = (d, h1, h2)
                    if k not in cnt: continue
                    q = F(win.get(k, 0), cnt[k])
                    mintie = min(mintie, abs(q - F(3, 7))) if sigma[d][t] else mintie
                    bd[k] = 1 if q > F(3, 7) else 0
                    v += cnt[k] * max(20 - 30 * q, 40 * q - 10); n += cnt[k]
            V[(d, t)] = v / n
            assert n == 58 * 57, (d, t, n)
        # seat EVs weighted by sigma
        for (c1, c2, d), w in tab.items():
            s = sigma[d][t]
            if not s: continue
            h1 = b1[t][c1]; h2 = b2[t][(c2, h1)]; h3 = bd[(d, h1, h2)]
            for seat, b in enumerate((h1, h2, h3)):
                x = 1 if w == seat else 0
                ev[seat] += s * (20 + 10 * b if x == b else -10)
            tot += s
    ev = [e / tot for e in ev]
    return b1, b2, V, ev, mintie, q1s

def describe(sigma, label):
    b1, b2, V, ev, mintie, q1s = solve(sigma)
    print("=== %s" % label)
    print("   seat EVs given a Wizard turn-up: %s" % ", ".join("%.6f" % float(e) for e in ev))
    print("   closest posterior to 3/7 on path: %.6f" % float(mintie))
    # seat 1 threshold in the named suit, per suit
    for t in range(4):
        tr = [c % 13 + 2 for c in CARDS if c < 52 and c // 13 == t and b1[t][c] == 1]
        off = [c for c in CARDS if c < 52 and c // 13 != t and b1[t][c] == 1]
        print("   named suit %d: seat 1 bids 1 with trump ranks >= %s (q at that rank %.5f, one below %.5f); off-suit bidders: %d; W bids %s"
              % (t, min(tr) if tr else None,
                 float(q1s[(t, t * 13 + min(tr) - 2)]) if tr else -1,
                 float(q1s[(t, t * 13 + min(tr) - 3)]) if tr and min(tr) > 2 else -1,
                 len(off), b1[t][52]))
    # best-reply check for the dealer
    ok = True; worst = None
    for d in CARDS:
        vals = [V[(d, t)] for t in range(4)]
        m = max(vals)
        for t in range(4):
            if sigma[d][t] and vals[t] < m:
                ok = False
                if worst is None or m - vals[t] > worst[0]: worst = (m - vals[t], d, t, [float(v) for v in vals])
    print("   dealer's rule is a best reply to the bidding it induces:", ok, "" if ok else "worst violation %s" % (worst,))
    # margins
    lowest = min((V[(d, d // 13)] - max(V[(d, t)] for t in range(4) if t != d // 13), d) for d in CARDS if d < 52)
    print("   smallest own-suit advantage over the best other suit (suited dealer): %.4f with card suit %d rank %d"
          % (float(lowest[0]), lowest[1] // 13, lowest[1] % 13 + 2))
    print("   dealer with a Wizard, value by named suit:", ["%.6f" % float(V[(52, t)]) for t in range(4)])
    print("   dealer with a Jester, value by named suit:", ["%.6f" % float(V[(56, t)]) for t in range(4)])
    print("   dealer's EV:", "%.4f" % float(ev[2]))
    return b1, b2, V, ev

def base():
    sig = {}
    for d in CARDS:
        if d < 52:
            w = [0, 0, 0, 0]; w[d // 13] = 12; sig[d] = tuple(w)
        else:
            sig[d] = (3, 3, 3, 3)
    return sig

if __name__ == '__main__':
    s0 = base()
    describe(s0, "paper's rule: own suit always; Wizard/Jester holders name each suit with probability 1/4")
    # A: Jester-holding dealers always name suit 0; Wizard holders uniform
    sA = base()
    for d in CARDS:
        if isJ(d): sA[d] = (12, 0, 0, 0)
    describe(sA, "convention A: Jester holders always name suit 0; Wizard holders uniform")
    # B: Jester holders name suit 0; Wizard holders uniform over suits 1..3
    sB = dict(sA)
    for d in CARDS:
        if isW(d): sB[d] = (0, 4, 4, 4)
    describe(sB, "convention B: Jester holders name suit 0; Wizard holders uniform over suits 1,2,3")
    # C: Jester holders name suit 0; Wizard holders name suit 0
    sC = dict(sA)
    for d in CARDS:
        if isW(d): sC[d] = (12, 0, 0, 0)
    describe(sC, "convention C: Jester and Wizard holders always name suit 0")
    # D: Wizard holders name suit 0, Jester holders uniform over 1..3
    sD = base()
    for d in CARDS:
        if isW(d): sD[d] = (12, 0, 0, 0)
        if isJ(d): sD[d] = (0, 4, 4, 4)
    describe(sD, "convention D: Wizard holders name suit 0; Jester holders uniform over suits 1,2,3")
