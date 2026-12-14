#!/usr/bin/env python3
"""diag_repair.py DECK NAME [quiet] -- which deviations become profitable once the strictly dominated off-path
trick-1 cards of seat 3 in theory2's file (ORIGINAL) have been flipped (REPAIRED = repaired/DECK_NAME.txt,
written by nashcheck -d)? Options: quiet (summary line only), noscan (skip the scan for dominated entries
left after the flip), robust (guaranteed-gain bound, see the end of this file).

For every seat and every own hand with a gain, the best-response plan for that hand against REPAIRED is built
(suit, bid per bids heard, card per information set) and played on all deals of the hand. Every entry of
another seat that is used AFTER the first own deviation is classified:
   ON      the information set is on the path of ORIGINAL (so the entry belongs to the equilibrium's path play)
   FORCED  seat 3's trick-1 card where his other card is strictly worse at every node of the information set
           (this includes the flipped entries)
   FREE    any other off-path entry (a different choice there might deter the deviation)
A plan that gains and uses no FREE entry is a ROBUST deviation: it gains the same amount against every profile
that has the path play of ORIGINAL and in which seat 3 plays no strictly dominated card at those sets."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pyref import *
deck, name = sys.argv[1], sys.argv[2]
quiet = 'quiet' in sys.argv
orig = Profile('../../theory2/%s/%s%s' % (deck, name, '.txt.gz' if deck == 'ne11' else '.txt'))
rep = Profile('repaired/%s_%s.txt%s' % (deck, name, '.gz' if deck == 'ne11' else ''))       # written by nashcheck -d (gzipped for W11)
g = rep.game
# information sets on the path of ORIGINAL, from the table written by nashcheck -k
onpath = set()
for l in open('onpath/%s_%s.k' % (deck, name)):
    w = l.split()
    if w[0] == 'KB': onpath.add(('B', (int(w[1]), w[2], w[3], w[4])))
    elif w[0] == 'KP': onpath.add(('P', (int(w[1]), w[2], w[3], w[4], w[5])))
# forced cards of seat 3 (index 2), computed here from the definition (independent of nashcheck -d):
# all nodes of the information set = all ways to give seat 1 and seat 2 one more card each
_forced = {}
def forced_card(key):
    if key in _forced: return _forced[key]
    _, hstr2, trump, bids, prev = key
    hand = tuple(hstr2.split('.')); c0, c1 = prev.split(',')
    rest = [c for c in g.cards if c != g.turnup and c not in hand and c not in (c0, c1)]
    res = []
    for c in hand:
        o = hand[0] if hand[1] == c else hand[1]
        dom, n = True, 0
        for x in rest:
            for y in rest:
                if x == y or c1 not in legal_cards((c1, y), (c0,)): continue
                d = ((c0, x), (c1, y), hand); n += 1
                if not settle(d, trump, bids, (c0, c1, o))[2] < settle(d, trump, bids, (c0, c1, c))[2]: dom = False
        if dom and n: res.append(c)
    _forced[key] = res[0] if res else None
    return _forced[key]
# cross-check of the flips made by nashcheck -d against this definition
flips = [k for k in rep.P if orig.P.get(k) != rep.P[k]]
badflip = sum(1 for k in flips if k[0] != 2 or forced_card(k) != rep.P[k])
unflipped = -1 if 'noscan' in sys.argv else sum(1 for k in orig.P if k[0] == 2 and ('P', k) not in onpath and forced_card(k) not in (None, rep.P[k]))
class _F(dict):
    def get(self, k, default=None): return forced_card(k)
forced = _F()

def trump_of(d): return rep.T[hstr(d[2])] if g.kind == 'W' else g.trumps[0]

def plan_for(i, D, t):
    """best-response plan of seat i on the deals D (same hand, trump t): {heard: bid}, {(bids, prev): card}, value"""
    ft = t if (g.kind == 'W' and i == 2) else None
    heard = defaultdict(list)
    for d in D: heard[do_bids(g, rep, d, ft, force(i, 0))[1][:i]].append(d)
    bidplan, cardplan, total = {}, {}, 0
    for e, De in heard.items():
        best = None
        for b in range(3):
            part = defaultdict(list)
            for d in De:
                trump, bids = do_bids(g, rep, d, ft, force(i, b))
                part[(bids, do_trick1(g, rep, d, trump, bids, upto=i))].append(d)
            v, cp = 0, {}
            for (bids, prev), Dp in part.items():
                opts = [(sum(play(g, rep, d, ft, force(i, b), force(i, c))[3][i] for d in Dp), c) for c in legal_cards(Dp[0][i], prev)]
                # prefer the profile's own card among equally good ones, so that only real deviations show
                pc = rep.P.get((i, hstr(Dp[0][i]), t, bids, ','.join(prev) or '-'))
                m = max(x for x, _ in opts)
                cp[(bids, prev)] = pc if (pc is not None and (m, pc) in opts) else [c for x, c in opts if x == m][0]
                v += m
            pb = rep.B.get((i, hstr(De[0][i]), t, e or '-'))
            if best is None or v > best[0] or (v == best[0] and b == pb): best = (v, b, cp)
        bidplan[e] = best[1]; cardplan.update(best[2]); total += best[0]
    return bidplan, cardplan, total

robust_total = {0: 0, 1: 0, 2: 0}; gain_total = {0: 0, 1: 0, 2: 0}
for i in range(3):
    byhand = defaultdict(list)
    for d in g.deals: byhand[d[i]].append(d)
    for hand, D in sorted(byhand.items()):
        base = sum(play(g, rep, d)[3][i] for d in D)
        if g.kind == 'W' and i == 2:
            cands = []
            for t in g.trumps:
                bp, cp, v = plan_for(i, D, t)
                cands.append((v, t == rep.T[hstr(hand)], t, [(D, t, bp, cp)]))
            v, _, _, parts = max(cands, key=lambda x: (x[0], x[1]))
        else:
            parts, v = [], 0
            for t in sorted(set(trump_of(d) for d in D)):
                Dt = [d for d in D if trump_of(d) == t]
                bp, cp, vt = plan_for(i, Dt, t)
                parts.append((Dt, t, bp, cp)); v += vt
        if v == base: continue
        gain_total[i] += v - base
        free_used, lines, changed_gain = 0, [], 0
        for Dt, t, bp, cp in parts:
            ft = t if (g.kind == 'W' and i == 2) else None
            for d in Dt:
                r0 = play(g, rep, d)
                e = do_bids(g, rep, d, ft, force(i, 0))[1][:i]
                b = bp[e]
                trump, bids = do_bids(g, rep, d, ft, force(i, b))
                prev = do_trick1(g, rep, d, trump, bids, upto=i)
                L = legal_cards(d[i], prev)
                c = cp[(bids, prev)] if len(L) == 2 else L[0]
                r = play(g, rep, d, ft, force(i, b), force(i, c))
                if (r[0], r[1], r[2]) == (r0[0], r0[1], r0[2]): continue
                # entries of the other seats used after the first own deviation
                hs = [hstr(h) for h in d]
                dev_suit = (g.kind == 'W' and i == 2 and trump != r0[0])
                dev_bid = dev_suit or bids[i] != r0[1][i]
                used = []
                for s in range(3):
                    if s == i: continue
                    if dev_suit or (dev_bid and s > i):
                        k = ('B', (s, hs[s], trump, bids[:s] or '-'))
                        used.append(('bid of seat %d' % (s + 1), 'ON' if k in onpath else 'FREE'))
                    if len(legal_cards(d[s], r[2][:s])) == 2 and (dev_bid or s > i):
                        k = (s, hs[s], trump, bids, ','.join(r[2][:s]) or '-')
                        cls = 'ON' if ('P', k) in onpath else ('FORCED' if (s == 2 and forced.get(k) == r[2][s]) else 'FREE')
                        used.append(('card of seat %d' % (s + 1), cls))
                nfree = sum(1 for _, c2 in used if c2 == 'FREE')
                free_used += nfree
                changed_gain += r[3][i] - r0[3][i]
                lines.append('      deal %s | %s | %s: file line: trump %s bids %s cards %s scores %s; plan: trump %s bids %s cards %s scores %s; entries used after the deviation: %s' %
                             (hs[0], hs[1], hs[2], r0[0], r0[1], ' '.join(r0[2]), r0[3], r[0], r[1], ' '.join(r[2]), r[3], ', '.join('%s %s' % x for x in used) or 'none'))
        rob = (free_used == 0)
        if rob: robust_total[i] += v - base
        if not quiet:
            print('   seat %d holding %s: file %d, best response %d, gain %d over %d deals -> %s' % (i + 1, hstr(hand), base, v, v - base, len(D), 'ROBUST (no FREE entry used)' if rob else 'uses %d FREE entries' % free_used))
            for l in lines: print(l)
print('REPAIRDIAG %s %s: flips %d (not confirmed by the Python definition: %d; dominated entries left: %d); gain sums by seat %s; of which from plans that use only path entries and forced cards (robust): %s -> %s' %
      (deck, name, len(flips), badflip, unflipped, [gain_total[i] for i in range(3)], [robust_total[i] for i in range(3)],
       'PATH PLAY NOT SUPPORTABLE without a strictly dominated card' if any(robust_total.values()) else ('no gain' if not any(gain_total.values()) else 'gain depends on FREE off-path entries')))

# ---- robust bound: best response of seat i when every line that uses a FREE entry of another seat after his
#      first deviation is given the worst score there is (-20). A plan's value computed this way is a lower bound
#      on what it earns against EVERY profile with the path play of ORIGINAL in which seat 3 plays no strictly
#      dominated trick-1 card. If the maximum over plans exceeds the equilibrium value, the path play of ORIGINAL
#      cannot be part of any such equilibrium.
if 'robust' in sys.argv:
    base_line = {d: play(g, rep, d) for d in g.deals}
    def pess(i, d, ft, b, c):
        r0 = base_line[d]
        r = play(g, rep, d, ft, force(i, b), force(i, c))
        if (r[0], r[1], r[2]) == (r0[0], r0[1], r0[2]): return r[3][i]
        hs = [hstr(h) for h in d]
        trump, bids = r[0], r[1]
        dev_suit = (g.kind == 'W' and i == 2 and trump != r0[0])
        dev_bid = dev_suit or bids[i] != r0[1][i]
        for s2 in range(3):
            if s2 == i: continue
            if (dev_suit or (dev_bid and s2 > i)) and ('B', (s2, hs[s2], trump, bids[:s2] or '-')) not in onpath: return -20
            if len(legal_cards(d[s2], r[2][:s2])) == 2 and (dev_bid or s2 > i):
                k = (s2, hs[s2], trump, bids, ','.join(r[2][:s2]) or '-')
                if ('P', k) not in onpath and not (s2 == 2 and forced_card(k) == r[2][s2]): return -20
        return r[3][i]
    def pess_after_trump(i, D, t):
        ft = t if (g.kind == 'W' and i == 2) else None
        heard = defaultdict(list)
        for d in D: heard[do_bids(g, rep, d, ft, force(i, 0))[1][:i]].append(d)
        total = 0
        for e, De in heard.items():
            best = None
            for b in range(3):
                part = defaultdict(list)
                for d in De:
                    trump, bids = do_bids(g, rep, d, ft, force(i, b))
                    part[(bids, do_trick1(g, rep, d, trump, bids, upto=i))].append(d)
                v = sum(max(sum(pess(i, d, ft, b, c) for d in Dp) for c in legal_cards(Dp[0][i], prev)) for (bids, prev), Dp in part.items())
                best = v if best is None else max(best, v)
            total += best
        return total
    val = [sum(base_line[d][3][i] for d in g.deals) for i in range(3)]
    bound = []
    for i in range(3):
        byhand = defaultdict(list)
        for d in g.deals: byhand[d[i]].append(d)
        tot = 0
        for hand, D in byhand.items():
            if g.kind == 'W' and i == 2: tot += max(pess_after_trump(i, D, t) for t in g.trumps)
            else: tot += sum(pess_after_trump(i, [d for d in D if trump_of(d) == t], t) for t in set(trump_of(d) for d in D))
        bound.append(tot)
    gains = [b - v for b, v in zip(bound, val)]
    print('ROBUSTBOUND %s %s: equilibrium value sums %s; pessimistic best-response sums %s; guaranteed gain %s -> %s' %
          (deck, name, val, bound, [max(x, 0) for x in gains], 'PATH PLAY NOT SUPPORTABLE without a strictly dominated card' if any(x > 0 for x in gains) else 'no deviation is guaranteed to gain'))
