#!/usr/bin/env python3
"""Independent re-implementation of the PIMC baseline for a sample of information sets (pure Python, from the definition).
usage: pimc_check.py NS NR NW NJ pimc_strategy.csv nsamples seed
For each sampled information set: enumerate all worlds (assignments of unseen card ids to the other hands, consistent with
the legality of the public plays), solve each perfect-information continuation by max^n with uniform averaging over a
player's own-optimal moves, average the acting player's value per action, and compare the argmax set with the C table."""
import sys, csv, random, itertools
NS, NR, NW, NJ = map(int, sys.argv[1:5]); NSU = NS * NR; NC = NSU + NW + NJ; TW = NSU; TJ = NSU + 1; R = 2
def ctype(c): return c if c < NSU else (TW if c < NSU + NW else TJ)
def suit(c): return c // NR if c < NSU else ('W' if c < NSU + NW else 'J')
def score(b, k): return 20 + 10 * k if b == k else -10 * abs(b - k)
def winner(cards, trump):
    for i, c in enumerate(cards):
        if suit(c) == 'W': return i
    nj = [i for i, c in enumerate(cards) if suit(c) != 'J']
    if not nj: return 0
    led = suit(cards[nj[0]]); best = None
    for i in nj:
        s = suit(cards[i]); key = (2 if s == trump else 1 if s == led else 0, cards[i] % NR)
        if best is None or key > best[0]: best = (key, i)
    return best[1]
def legal(hand, played):
    led = None
    for c in played:
        if suit(c) == 'J': continue
        led = suit(c) if suit(c) != 'W' else None
        break
    if led is not None and any(suit(c) == led for c in hand):
        return [c for c in hand if suit(c) == led or suit(c) in ('W', 'J')]
    return list(hand)
def avg(vs):
    return tuple(sum(v[i] for v in vs) / len(vs) for i in range(3))
def pick(cands, who):
    best = max(v[who] for v in cands); return avg([v for v in cands if v[who] >= best - 1e-9])
def play_value(hands, trump, bids, played):
    """max^n value vector from the point where `played` (cards of trick 1 so far) have been played"""
    k = len(played)
    if k == 3:
        w1 = winner(played, trump); rest = [[c for c in hands[p] if c != played[p]][0] for p in range(3)]
        w2 = (w1 + winner([rest[(w1 + j) % 3] for j in range(3)], trump)) % 3
        return tuple(score(bids[p], (p == w1) + (p == w2)) for p in range(3))
    moves = {}
    for c in legal(hands[k], played): moves.setdefault(ctype(c), c)
    return pick([play_value(hands, trump, bids, played + [c]) for c in moves.values()], k)
def bid_value(hands, trump, bids):
    k = len(bids)
    if k == 3: return play_value(hands, trump, bids, [])
    return pick([bid_value(hands, trump, bids + [b]) for b in range(R + 1)], k)
def ids_of(ty, avoid):
    if ty < NSU: return [ty]
    rng = range(NSU, NSU + NW) if ty == TW else range(NSU + NW, NC)
    return [c for c in rng if c not in avoid]
phases = sys.argv[8] if len(sys.argv) > 8 else 'BP'
rows = [r for r in csv.DictReader(open(sys.argv[5])) if r['phase'] in phases]
random.seed(int(sys.argv[7])); sample = random.sample(rows, int(sys.argv[6])); bad = 0; checked = 0
for r in sample:
    seat = int(r['seat']); ut = int(r['u']); t = int(r['t']); u = ids_of(ut, [])[0]
    used = [u]; hand = []
    for ty in (int(r['h0']), int(r['h1'])):
        c = ids_of(ty, used)[0]; hand.append(c); used.append(c)
    bids = [int(r[x]) for x in ('b0', 'b1', 'b2') if int(r[x]) >= 0]; prev = []
    for ty in [int(r[x]) for x in ('c0', 'c1') if int(r[x]) >= 0]:
        c = ids_of(ty, used)[0]; prev.append(c); used.append(c)
    unseen = [c for c in range(NC) if c not in used]
    others = [p for p in range(3) if p != seat]
    acts = {}   # action label -> accumulated value
    nworld = 0
    need = {p: (1 if (r['phase'] == 'P' and p < seat) else 2) for p in others}
    for h_a in itertools.combinations(unseen, need[others[0]]):
        rest = [c for c in unseen if c not in h_a]
        for h_b in itertools.combinations(rest, need[others[1]]):
            hands = [None] * 3; hands[seat] = hand
            hands[others[0]] = list(h_a); hands[others[1]] = list(h_b)
            if r['phase'] == 'P':
                for p in range(seat): hands[p] = hands[p] + [prev[p]]
                if any(prev[p] not in legal(hands[p], prev[:p]) for p in range(seat)): continue   # public play must have been legal
                nworld += 1
                moves = {}
                for c in legal(hand, prev): moves.setdefault(ctype(c), c)
                for ty, c in moves.items(): acts[ty] = acts.get(ty, 0.0) + play_value(hands, t, bids, prev + [c])[seat]
            else:
                nworld += 1
                for b in range(R + 1): acts[b] = acts.get(b, 0.0) + bid_value(hands, t, bids + [b])[seat]
    if nworld == 0: continue
    best = max(acts.values()); tol = 1e-9 * (1 + abs(best)); arg = sorted(a for a, v in acts.items() if v >= best - tol)
    if r['phase'] == 'B': ctab = sorted(b for b in range(R + 1) if float(r['p%d' % b]) > 0)
    else: ctab = sorted(ty for i, ty in enumerate((int(r['h0']), int(r['h1']))) if float(r['p%d' % i]) > 0)
    checked += 1
    if arg != ctab:
        bad += 1; print('MISMATCH', r, 'python argmax', arg, {a: v / nworld for a, v in acts.items()})
print('PIMC check: %d information sets re-computed from the definition, %d mismatches' % (checked, bad))
