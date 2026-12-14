#!/usr/bin/env python3
"""refmatch.py -- referee's own engine for complete miniature Wizard matches (3 players).

Written from shared/RULES.md. Nothing here is taken from ext/matchgame/mg.c or bf_check.py except
(a) the text format of the strategy dump and (b) the state conventions (scores by seat relative to
seat 1 in units of 10; seat s of one round is seat s-1 of the next), both of which are re-derived
and checked below rather than assumed.

Deals are enumerated by card identity. There is no symmetry reduction anywhere in this file: the
dump stores one representative per suit-permutation orbit of information sets, and lookup() finds
the stored line by trying every suit permutation of the actual information set.

EXACT ARITHMETIC. Every dumped probability is a double printed with 17 significant digits. It is
read as the exact dyadic rational it denotes and scaled to the integer x*2^SC. At each information
set the largest entry is then adjusted (by at most a few times 1e-16, reported) so that the entries
sum to exactly 2^SC. That defines a genuine behaviour-strategy profile with dyadic probabilities;
all values and best-response values below are exact rationals for that profile (integer arithmetic,
one division at the end).
"""
import sys, gzip, itertools
from fractions import Fraction as Fr
from collections import defaultdict, Counter
from math import lcm

NP = 3
SC = 100
ONE = 1 << SC

# ---------------------------------------------------------------- deck (set by setup())
NS = NR = NW = NJ = NC = NROUNDS = 0
PERMS = []

def setup(ns, nr, nw, nj):
    global NS, NR, NW, NJ, NC, NROUNDS, PERMS
    NS, NR, NW, NJ = ns, nr, nw, nj
    NC = NS * NR + NW + NJ
    assert NC % NP == 0
    NROUNDS = NC // NP
    PERMS = list(itertools.permutations(range(NS)))
    LOOK.clear()

# cards, referee layout (same as rrules.h): Jesters, then Wizards, then suited cards rank-major
def kind(c):   # 0 Jester, 1 Wizard, 2 suited
    return 0 if c < NJ else (1 if c < NJ + NW else 2)
def suit(c): return (c - NJ - NW) % NS
def rank(c): return (c - NJ - NW) // NS
def cname(c):
    k = kind(c)
    if k == 0: return 'J' + (str(c) if NJ > 1 else '')
    if k == 1: return 'W' + (str(c - NJ) if NW > 1 else '')
    return 'abcdefgh'[suit(c)] + str(rank(c))

# ---------------------------------------------------------------- rules (RULES.md)
LED_OPEN, LED_VOID = -1, -2          # no non-Jester card yet / first non-Jester card was a Wizard

def led_after(led, c):
    if led != LED_OPEN: return led
    k = kind(c)
    if k == 0: return LED_OPEN
    if k == 1: return LED_VOID
    return suit(c)

def led_of(trick):
    led = LED_OPEN
    for c in trick: led = led_after(led, c)
    return led

def legal(hand, led):
    """cards of hand that may be played: follow the led suit if held, Wizards and Jesters always."""
    if led < 0: return list(hand)
    if not any(kind(c) == 2 and suit(c) == led for c in hand): return list(hand)
    return [c for c in hand if kind(c) != 2 or suit(c) == led]

def winner(cards, trump):
    """position (0 = leader) of the winner of a complete trick."""
    for i, c in enumerate(cards):
        if kind(c) == 1: return i                       # the first Wizard
    if trump >= 0:
        tr = [(rank(c), i) for i, c in enumerate(cards) if kind(c) == 2 and suit(c) == trump]
        if tr: return max(tr)[1]                        # highest trump
    led = led_of(cards)
    if led >= 0:                                        # highest card of the led suit
        return max((rank(c), i) for i, c in enumerate(cards) if kind(c) == 2 and suit(c) == led)[1]
    return 0                                            # only Jesters: the first one

def score(bid, tricks):
    return 20 + 10 * tricks if bid == tricks else -10 * abs(bid - tricks)

def share6(totals):
    """6 x match utility: 6 for a sole highest total, 6/k for each of k tied highest, 0 otherwise."""
    m = max(totals); k = sum(1 for x in totals if x == m)
    return [6 // k if x == m else 0 for x in totals]

def next_state(S, bids, tricks):
    """S: totals by seat in units of 10 (relative). The deal passes to the left: the player in seat s
    (1-based) of this round sits in seat s-1 of the next one, seat 1 becomes the dealer (last seat).
    Returned relative to the new seat 1."""
    tot = [S[s] + score(bids[s], tricks[s]) // 10 for s in range(NP)]
    ns = [tot[(j + 1) % NP] for j in range(NP)]
    return tuple(x - ns[0] for x in ns)

# ---------------------------------------------------------------- dump
def dtype(c):
    """card type id used in the dump: suited = suit*NR + rank, every Wizard NS*NR, every Jester NS*NR+1"""
    k = kind(c)
    if k == 2: return suit(c) * NR + rank(c)
    return NS * NR + (0 if k == 1 else 1)

def mtype(g, t):
    return g[t // NR] * NR + t % NR if t < NS * NR else t

DUMPSTAT = dict(lines=0, maxadj=0, exact_zero=0, minpos=1.0, neg=0)

def parse_dump(path, only=None):
    """-> {(round, S): {key: {label: int prob}}}, key = (K, P, U, T, N, B, Q, H)."""
    tabs = defaultdict(dict)
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as f:
        for line in f:
            left, right = line.rstrip('\n').split(' : ')
            t = left.split()
            assert len(t) == 10 and t[0][0] == 'R' and t[1][0] == 'S' and t[7][0] == 'B' and t[8][0] == 'Q' and t[9][0] == 'H', line
            rnd = int(t[0][1:]); S = tuple(int(x) for x in t[1][1:].split(','))
            if only is not None and (rnd, S) not in only: continue
            K = int(t[2][1:]); P = int(t[3][1:]); U = int(t[4][1:]); T = int(t[5][1:]); N = int(t[6][1:])
            B = tuple(int(x) for x in t[7][1:].split(',')) if len(t[7]) > 1 else ()
            Q = tuple(int(x) for x in t[8][1:].split(',')) if len(t[8]) > 1 else ()
            H = tuple(int(x) for x in t[9][1:].split(','))
            probs = {}
            for tok in right.split():
                lab, val = tok.split('=')
                x = float(val)
                if x < 0: DUMPSTAT['neg'] += 1
                if x == 0: DUMPSTAT['exact_zero'] += 1
                elif x < DUMPSTAT['minpos']: DUMPSTAT['minpos'] = x
                xi = Fr(x) * ONE
                assert xi.denominator == 1, ('probability too fine for SC', val)
                lab = int(lab)
                assert lab not in probs
                probs[lab] = int(xi)
            d = ONE - sum(probs.values())
            if d:
                m = max(probs, key=probs.get); probs[m] += d
                if abs(d) > DUMPSTAT['maxadj']: DUMPSTAT['maxadj'] = abs(d)
            key = (K, P, U, T, N, B, Q, H)
            assert key not in tabs[(rnd, S)], ('duplicate information set', line)
            tabs[(rnd, S)][key] = probs
            DUMPSTAT['lines'] += 1
    return tabs

# ---------------------------------------------------------------- strategy lookup (all suit permutations)
LOOK = {}
LSTAT = dict(distinct=0, forced=0, multi=0, stab_mismatch=0, stab_maxdiff=0, used=set())

def lookup(tab, K, seat, up, trump, named, bids, seq, hand, acts):
    """Probabilities (ints, sum ONE) of the identity-level actions `acts` at the information set
    (seat; own hand; up-card, trump, whether named; bids so far; every card played so far in the round).
    tab = (id, dict). K: 0 name trump (acts = suits), 1 bid (acts = bids), 2 play (acts = cards)."""
    ck = (tab[0], K, seat, up, trump, named, bids, seq, hand)
    r = LOOK.get(ck)
    if r is not None: return r
    LSTAT['distinct'] += 1
    table = tab[1]
    upt = -1 if up is None else dtype(up)
    seqt = [dtype(c) for c in seq]; handt = [dtype(c) for c in hand]
    hits = []
    for g in PERMS:
        key = (K, seat, mtype(g, upt) if upt >= 0 else -1, g[trump] if trump >= 0 else -1, named, bids,
               tuple(mtype(g, t) for t in seqt), tuple(sorted(mtype(g, t) for t in handt)))
        line = table.get(key)
        if line is None: continue
        if K == 1: labs = {a: a for a in acts}
        elif K == 0: labs = {a: g[a] for a in acts}
        else: labs = {a: mtype(g, dtype(a)) for a in acts}
        if set(labs.values()) != set(line.keys()):
            raise RuntimeError('LEGAL-SET MISMATCH between referee rules and dump: K=%d seat=%d hand=%s seq=%s acts=%s dump labels=%s key=%s'
                               % (K, seat, hand, seq, acts, sorted(line), key))
        cnt = Counter(labs.values())
        dist = {}
        for a in acts:
            q, rem = divmod(line[labs[a]], cnt[labs[a]])
            assert rem == 0
            dist[a] = q
        hits.append((key, dist))
        LSTAT['used'].add((tab[0], key))
    if not hits:
        types = set(dtype(a) for a in acts) if K == 2 else set(acts)
        if K == 2 and len(types) == 1:           # forced: one legal card type, no line in the dump
            dist = {a: ONE // len(acts) for a in acts}
            assert sum(dist.values()) == ONE
            LSTAT['forced'] += 1
        else:
            raise RuntimeError('MISSING information set in dump: K=%d seat=%d up=%s trump=%d named=%d bids=%s seq=%s hand=%s'
                               % (K, seat, up, trump, named, bids, seq, hand))
    else:
        dist = hits[0][1]
        if len(hits) > 1:
            LSTAT['multi'] += 1
            assert all(h[0] == hits[0][0] for h in hits), 'two different stored lines for one information set'
            for h in hits[1:]:
                if h[1] != dist:
                    LSTAT['stab_mismatch'] += 1
                    dd = max(abs(h[1][a] - dist[a]) for a in acts)
                    if dd > LSTAT['stab_maxdiff']: LSTAT['stab_maxdiff'] = dd
        assert sum(dist.values()) == ONE
    LOOK[ck] = dist
    return dist

# ---------------------------------------------------------------- one round
def deals(r):
    """every deal by card identity: (hands by seat, up-card or None); all equally likely."""
    cards = list(range(NC)); out = []
    for h0 in itertools.combinations(cards, r):
        r0 = [c for c in cards if c not in h0]
        for h1 in itertools.combinations(r0, r):
            r1 = [c for c in r0 if c not in h1]
            for h2 in itertools.combinations(r1, r):
                if NP * r == NC: out.append(((h0, h1, h2), None))
                else:
                    for up in r1:
                        if up not in h2: out.append(((h0, h1, h2), up))
    return out

def levels_eval(r): return 1 + NP + NP * r         # naming level + bids + plays (forced ones count, factor ONE)

def outcome_dist(r, tabs3, want=None):
    """Exact distribution of (bids, tricks) when seat s plays tabs3[s].
    -> ({outcome: int}, ndeals); probability = int / (ndeals * ONE**levels_eval(r)).
    want: optional callback(hands, up, trump, named, bids, tricks, p) on every terminal path."""
    dist = defaultdict(int)
    D = deals(r)
    DEALER = NP - 1

    def play(hands, up, trump, named, bids, leader, trick, seq, tricks, p):
        if len(seq) == NP * r:
            dist[(bids, tricks)] += p
            return
        seat = (leader + len(trick)) % NP
        acts = legal(hands[seat], led_of(trick))
        sig = lookup(tabs3[seat], 2, seat, up, trump, named, bids, seq, hands[seat], acts)
        for c in acts:
            pc = sig[c]
            if not pc: continue
            nh = hands[:seat] + (tuple(x for x in hands[seat] if x != c),) + hands[seat + 1:]
            nt = trick + (c,)
            if len(nt) == NP:
                w = (leader + winner(nt, trump)) % NP
                play(nh, up, trump, named, bids, w, (), seq + (c,), tricks[:w] + (tricks[w] + 1,) + tricks[w + 1:], p * pc)
            else:
                play(nh, up, trump, named, bids, leader, nt, seq + (c,), tricks, p * pc)

    def bid(hands, up, trump, named, bids, p):
        seat = len(bids)
        if seat == NP:
            play(hands, up, trump, named, bids, 0, (), (), (0,) * NP, p); return
        sig = lookup(tabs3[seat], 1, seat, up, trump, named, bids, (), hands[seat], BIDS)
        for b in BIDS:
            if sig[b]: bid(hands, up, trump, named, bids + (b,), p * sig[b])

    BIDS = list(range(r + 1))
    for hands, up in D:
        if up is not None and kind(up) == 1:          # Wizard turned up: the dealer names a suit
            sig = lookup(tabs3[DEALER], 0, DEALER, up, -1, 0, (), (), hands[DEALER], list(range(NS)))
            for s in range(NS):
                if sig[s]: bid(hands, up, s, 1, (), sig[s])
        else:
            trump = suit(up) if (up is not None and kind(up) == 2) else -1
            bid(hands, up, trump, 0, (), ONE)
    tot = sum(dist.values())
    assert tot == len(D) * ONE ** levels_eval(r), 'probabilities do not sum to one'
    return dist, len(D)

def levels_br(r, dev): return (1 if dev != NP - 1 else 0) + (NP - 1) * (1 + r)

def best_response(r, tabs3, dev, Unum):
    """Exact best response of the player in seat `dev` against tabs3 (the other two seats), for the
    integer terminal utility Unum(bids, tricks). His information sets: own hand, up-card, named trump,
    all bids, all cards played (identity level) -- i.e. the public history plus his own hand. Belief
    over the hidden deal is carried as explicit weights.
    -> (int total, ndeals); value = total / (ndeals * ONE**levels_br(r, dev))."""
    cards = list(range(NC)); others = [s for s in range(NP) if s != dev]
    DEALER = NP - 1
    BIDS = list(range(r + 1))

    def play(up, trump, named, bids, leader, trick, seq, tricks, hd, alive):
        if len(seq) == NP * r:
            return Unum(bids, tricks) * sum(w for w, _, _ in alive)
        seat = (leader + len(trick)) % NP
        led = led_of(trick)

        def go(c, nhd, lst):
            nt = trick + (c,)
            if len(nt) == NP:
                w = (leader + winner(nt, trump)) % NP
                return play(up, trump, named, bids, w, (), seq + (c,), tricks[:w] + (tricks[w] + 1,) + tricks[w + 1:], nhd, lst)
            return play(up, trump, named, bids, leader, nt, seq + (c,), tricks, nhd, lst)

        if seat == dev:
            best = None
            for c in legal(hd, led):
                v = go(c, tuple(x for x in hd if x != c), alive)
                if best is None or v > best: best = v
            return best
        oi = others.index(seat)
        groups = defaultdict(list)
        for w, ha, hb in alive:
            ho = hb if oi else ha
            acts = legal(ho, led)
            sig = lookup(tabs3[seat], 2, seat, up, trump, named, bids, seq, ho, acts)
            for c in acts:
                pc = sig[c]
                if pc:
                    nho = tuple(x for x in ho if x != c)
                    groups[c].append((w * pc, ha, nho) if oi else (w * pc, nho, hb))
        return sum(go(c, hd, lst) for c, lst in groups.items())

    def bid(up, trump, named, bids, hd, alive):
        seat = len(bids)
        if seat == NP: return play(up, trump, named, bids, 0, (), (), (0,) * NP, hd, alive)
        if seat == dev: return max(bid(up, trump, named, bids + (b,), hd, alive) for b in BIDS)
        oi = others.index(seat)
        groups = defaultdict(list)
        for w, ha, hb in alive:
            sig = lookup(tabs3[seat], 1, seat, up, trump, named, bids, (), hb if oi else ha, BIDS)
            for b in BIDS:
                if sig[b]: groups[b].append((w * sig[b], ha, hb))
        return sum(bid(up, trump, named, bids + (b,), hd, lst) for b, lst in groups.items())

    total = 0; nd = 0
    for hd in itertools.combinations(cards, r):
        rest = [c for c in cards if c not in hd]
        for up in ([None] if NP * r == NC else rest):
            rest2 = [c for c in rest if c != up]
            alive = []
            for ha in itertools.combinations(rest2, r):
                rest3 = [c for c in rest2 if c not in ha]
                for hb in itertools.combinations(rest3, r):
                    alive.append((1, ha, hb))
            nd += len(alive)
            if up is not None and kind(up) == 1:
                if dev == DEALER:                      # the deviator names the trump suit himself
                    total += max(bid(up, s, 1, (), hd, alive) for s in range(NS))
                else:
                    oi = others.index(DEALER)
                    groups = defaultdict(list)
                    for w, ha, hb in alive:
                        sig = lookup(tabs3[DEALER], 0, DEALER, up, -1, 0, (), (), hb if oi else ha, list(range(NS)))
                        for s in range(NS):
                            if sig[s]: groups[s].append((w * sig[s], ha, hb))
                    total += sum(bid(up, s, 1, (), hd, lst) for s, lst in groups.items())
            else:
                trump = suit(up) if (up is not None and kind(up) == 2) else -1
                if dev != DEALER: alive = [(w * ONE, ha, hb) for w, ha, hb in alive]   # keep the scale uniform
                total += bid(up, trump, 0, (), hd, alive)
    return total, nd

# ---------------------------------------------------------------- whole match by backward induction
def all_outcomes(r):
    B = list(itertools.product(range(r + 1), repeat=NP))
    T = [t for t in B if sum(t) == r]
    return B, T

def enum_states():
    """score states reachable by ANY play (not only under the profile), by round."""
    st = {1: [(0,) * NP]}
    for t in range(1, NROUNDS):
        B, T = all_outcomes(t)
        st[t + 1] = sorted({next_state(S, b, tr) for S in st[t] for b in B for tr in T})
    return st

def frac_to_int_table(vals):
    """vals: {key: Fraction} -> ({key: int}, common denominator)"""
    den = 1
    for v in vals.values(): den = lcm(den, v.denominator)
    return {k: int(v * den) for k, v in vals.items()}, den

class Match:
    """Values and whole-match best responses of a profile given as one table per (round, state)."""
    def __init__(self, tabs, states):
        self.tabs = tabs; self.states = states
        self._id = {}
    def tab(self, t, S):
        k = (t, S)
        if k not in self._id: self._id[k] = (id(self.tabs[k]), self.tabs[k])   # id() of a live dict: unique cache tag
        return self._id[k]
    def tabs3(self, t, S, rmask=0):
        """rmask bit k set: the player who STARTS in seat k (0-based, round 1) plays R (round-objective
        profile, state label 99,99,99) in every round. In round t he sits in seat (k-(t-1)) mod 3."""
        out = []
        for seat in range(NP):
            k = (seat + (t - 1)) % NP
            out.append(self.tab(t, (99,) * NP) if (rmask >> k) & 1 else self.tab(t, S))
        return out
    def values(self, rmask=0, keep=None):
        """-> v[t][S] = [Fraction win probability by seat of round t]"""
        v = {}
        for t in range(NROUNDS, 0, -1):
            v[t] = {}
            for S in self.states[t]:
                dist, nd = outcome_dist(t, self.tabs3(t, S, rmask))
                den = nd * ONE ** levels_eval(t)
                acc = [0] * NP
                if t == NROUNDS:
                    for (b, tr), p in dist.items():
                        u = share6([S[s] + score(b[s], tr[s]) // 10 for s in range(NP)])
                        for s in range(NP): acc[s] += p * u[s]
                    v[t][S] = [Fr(a, den * 6) for a in acc]
                else:
                    accf = [Fr(0)] * NP
                    for (b, tr), p in dist.items():
                        nv = v[t + 1][next_state(S, b, tr)]
                        for s in range(NP): accf[s] += p * nv[(s - 1) % NP]
                    v[t][S] = [a / den for a in accf]
                if keep is not None: keep[(t, S)] = (dist, nd)
        return v
    def best_responses(self, v, local_only_round=None):
        """Whole-match best response by backward induction over score states.
        brv[t][S][seat] = best value the player in that seat can reach from (t, S) on, the other two
        keeping the profile; loc[t][S][seat] = his best value when only his play in round t changes
        (continuation = profile value) -- the 'local' gain is loc - v."""
        brv = {}; loc = {}
        for t in range(NROUNDS, 0, -1):
            brv[t] = {}; loc[t] = {}
            for S in self.states[t]:
                t3 = self.tabs3(t, S)
                brv[t][S] = []; loc[t][S] = []
                for dev in range(NP):
                    den = ONE ** levels_br(t, dev)
                    if t == NROUNDS:
                        def U(b, tr, S=S, dev=dev):
                            return share6([S[s] + score(b[s], tr[s]) // 10 for s in range(NP)])[dev]
                        tot, nd = best_response(t, t3, dev, U)
                        x = Fr(tot, nd * den * 6)
                        brv[t][S].append(x); loc[t][S].append(x)
                    else:
                        q = (dev - 1) % NP
                        tb, dn = frac_to_int_table({S2: brv[t + 1][S2][q] for S2 in self.states[t + 1]})
                        tot, nd = best_response(t, t3, dev, lambda b, tr: tb[next_state(S, b, tr)])
                        brv[t][S].append(Fr(tot, nd * den * dn))
                        tb2, dn2 = frac_to_int_table({S2: v[t + 1][S2][q] for S2 in self.states[t + 1]})
                        tot, nd = best_response(t, t3, dev, lambda b, tr: tb2[next_state(S, b, tr)])
                        loc[t][S].append(Fr(tot, nd * den * dn2))
        return brv, loc

def fmt(x, d=12): return ('%.' + str(d) + 'f') % float(x)
