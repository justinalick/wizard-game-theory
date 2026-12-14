#!/usr/bin/env python3
"""Round 1 by the closed form of paper Section 5, compared with the certified profile of mz.c.

usage: r1_closed.py NS NR NW NJ out/<game>r1_A.json out/<game>r1_A.name

Each seat bids 1 exactly when its posterior probability of winning the trick exceeds 3/7.  Seat 1 uses the prior,
seat 2 conditions on seat 1's bid, seat 3 (the dealer) on both.  After a Wizard turn-up the dealer names a suit;
his naming rule nu(suit | dealer card) is not unique in equilibrium, so it is read from the solver's profile and the
bids are then derived here from the posteriors.  The trick rule is written out again here, independently of wizard.h.
Output: per turn-up class and seat, closed-form value, solver value, difference; posteriors closest to 3/7.
"""
import sys, json
NS, NR, NW, NJ = map(int, sys.argv[1:5])
NSU = NS * NR; NC = NSU + NW + NJ
sol = json.load(open(sys.argv[5]))
nu = {}
for line in open(sys.argv[6]):
    p = line.split(); nu[int(p[0])] = [float(x) for x in p[1:]]
TH = 3.0 / 7.0

def kind(c): return 'S' if c < NSU else ('W' if c < NSU + NW else 'J')
def winner(cards, trump):
    for i, c in enumerate(cards):
        if kind(c) == 'W': return i
    suited = [(i, c) for i, c in enumerate(cards) if kind(c) == 'S']
    if not suited: return 0
    led = suited[0][1] // NR
    best = None
    for i, c in suited:
        s = c // NR
        if s == trump: key = (2, c % NR)
        elif s == led: key = (1, c % NR)
        else: continue
        if best is None or key > best[0]: best = (key, i)
    return best[1]
def score(b, x): return 20 + 10 * b if b == x else -10 * abs(b - x)
def ctype(c): return c if c < NSU else (NSU if c < NSU + NW else NSU + 1)

def solve_class(up, named):
    """up = physical turned-up card; named = False (trump fixed by the card) or True (Wizard: dealer names).
    Returns seat values and the list of posteriors met at reachable information sets."""
    cards = [c for c in range(NC) if c != up]
    worlds = []   # (c0, c1, c2, trump, weight)
    for c0 in cards:
        for c1 in cards:
            if c1 == c0: continue
            for c2 in cards:
                if c2 in (c0, c1): continue
                if named:
                    canon = NSU if kind(c2) == 'W' else c2
                    for s in range(NS):
                        w = nu[1 << canon][s]
                        if w > 0: worlds.append((c0, c1, c2, s, w))
                else:
                    trump = up // NR if kind(up) == 'S' else -1
                    worlds.append((c0, c1, c2, trump, 1.0))
    tot = sum(w[4] for w in worlds)
    win = [winner(w[:3], w[3]) for w in worlds]
    post = []
    def decide(group):
        den = sum(worlds[i][4] for i in group)
        return den
    # seat 1: information = own card type (and the named suit, which is public)
    bid0 = {}
    groups = {}
    for i, w in enumerate(worlds): groups.setdefault((ctype(w[0]), w[3]), []).append(i)
    for k, g in groups.items():
        den = sum(worlds[i][4] for i in g); q = sum(worlds[i][4] for i in g if win[i] == 0) / den
        bid0[k] = 1 if q > TH else 0; post.append(q)
    bid1 = {}
    groups = {}
    for i, w in enumerate(worlds): groups.setdefault((ctype(w[1]), w[3], bid0[(ctype(w[0]), w[3])]), []).append(i)
    for k, g in groups.items():
        den = sum(worlds[i][4] for i in g); q = sum(worlds[i][4] for i in g if win[i] == 1) / den
        bid1[k] = 1 if q > TH else 0; post.append(q)
    bid2 = {}
    groups = {}
    for i, w in enumerate(worlds):
        b0 = bid0[(ctype(w[0]), w[3])]; b1 = bid1[(ctype(w[1]), w[3], b0)]
        groups.setdefault((ctype(w[2]), w[3], b0, b1), []).append(i)
    for k, g in groups.items():
        den = sum(worlds[i][4] for i in g); q = sum(worlds[i][4] for i in g if win[i] == 2) / den
        bid2[k] = 1 if q > TH else 0; post.append(q)
    val = [0.0, 0.0, 0.0]; pb = [0.0, 0.0, 0.0]
    for i, w in enumerate(worlds):
        b0 = bid0[(ctype(w[0]), w[3])]; b1 = bid1[(ctype(w[1]), w[3], b0)]; b2 = bid2[(ctype(w[2]), w[3], b0, b1)]
        for seat, b in enumerate((b0, b1, b2)):
            val[seat] += w[4] / tot * score(b, 1 if win[i] == seat else 0); pb[seat] += w[4] / tot * b
    return val, pb, post

classes = [('suited rank %d' % (q + 1), q, False) for q in range(NR)]
if NW: classes.append(('Wizard', NSU + NW - 1, True))
if NJ: classes.append(('Jester', NSU + NW, False))
wts = [NS / NC] * NR + ([NW / NC] if NW else []) + ([NJ / NC] if NJ else [])
maxd = 0.0; allpost = []; tv = [0.0] * 3; tb = [0.0] * 3
print('turn-up class      seat  closed form      solver           difference')
for r, (name, up, named) in enumerate(classes):
    val, pb, post = solve_class(up, named); allpost += post
    for seat in range(3):
        sv = sol['root_value'][seat][r]; d = abs(sv - val[seat]); maxd = max(maxd, d)
        tv[seat] += wts[r] * val[seat]; tb[seat] += wts[r] * pb[seat]
        print('%-18s %d     %.10f   %.10f   %.2e' % (name, seat + 1, val[seat], sv, d))
print('closed-form seat values  %.8f %.8f %.8f' % tuple(tv))
print('solver seat values       %.8f %.8f %.8f' % tuple(sol['value']))
print('closed-form P(bid 1)     %.8f %.8f %.8f' % tuple(tb))
print('solver P(bid 1)          %.8f %.8f %.8f' % tuple(sol['bid_dist'][s][1] for s in range(3)))
print('information sets with a posterior: %d; smallest distance of a posterior from 3/7: %.6f' % (len(allpost), min(abs(q - TH) for q in allpost)))
print('largest difference between closed form and solver, over classes and seats: %.3e' % maxd)
print('solver NashConv of the round-1 profile: %.3e' % sol['nashconv'])
