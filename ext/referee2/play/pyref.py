#!/usr/bin/env python3
"""pyref.py -- referee2's second, independent implementation (Python, exact integers).

Shares nothing with nashcheck.c except the author and the rule text: own rules code on card
NAMES (strings), own parser keyed by the literal strings of the profile file, and a different
best-response program (top-down: the deals consistent with what the deviator has seen are split
again each time he sees something new; he maximizes when he moves).

Commands
  verify FILE...        value and best-response payoff sums per seat, verdict
  classify FILE...      every information set of the extensive form by who must deviate to reach it
  offpath FILE...       tests T1 and T2 at information sets off the path of play
  dominated FILE...     test T3: strictly dominated card entries off the path, and the repair test
  rules-vectors         read test vectors written by validate_rules (dump mode) on stdin and check them
  rules-tricks          read lines of shared/test_engine 'tricks' (60-card deck) on stdin and check them
"""
import sys, os, gzip, itertools
from collections import defaultdict

# ----------------------------------------------------------------------------- rules (RULES.md)
def led_suit(played):
    """Suit of the first card that is not a Jester, if that card is suited; else None."""
    for c in played:
        if c[0] == 'J':
            continue
        return None if c[0] == 'W' else c[0]
    return None

def legal_cards(hand, played):
    s = led_suit(played)
    if s is None or all(c[0] != s for c in hand):
        return list(hand)
    return [c for c in hand if c[0] == s or c[0] in 'WJ']

def rank(c):
    return int(c[1:])

def trick_winner(played, trump):
    """Position of the winner. First Wizard; else highest trump; else highest of led suit; else first Jester."""
    for k, c in enumerate(played):
        if c[0] == 'W':
            return k
    trumps = [k for k, c in enumerate(played) if c[0] == trump]
    if trumps:
        return max(trumps, key=lambda k: rank(played[k]))
    s = led_suit(played)
    if s is None:
        return 0
    return max((k for k, c in enumerate(played) if c[0] == s), key=lambda k: rank(played[k]))

def score(bid, tricks):
    return 20 + 10 * tricks if bid == tricks else -10 * abs(tricks - bid)

# ----------------------------------------------------------------------------- game and profile
class Game:
    def __init__(self, ns, nr, nw, nj, turnup):
        self.suits = 'abcdefgh'[:ns]
        self.cards = ([s + str(r) for s in self.suits for r in range(1, nr + 1)]
                      + ['W%d' % k for k in range(1, nw + 1)] + ['J%d' % k for k in range(1, nj + 1)])
        assert turnup in self.cards
        self.turnup = turnup
        rem = [c for c in self.cards if c != turnup]
        self.hands = list(itertools.combinations(rem, 2))
        self.deals = [(a, b, c) for a in self.hands for b in self.hands if not set(a) & set(b)
                      for c in self.hands if not (set(a) | set(b)) & set(c)]
        if turnup[0] == 'W':
            self.kind, self.trumps = 'W', list(self.suits)
        elif turnup[0] == 'J':
            self.kind, self.trumps = 'J', ['none']
        else:
            self.kind, self.trumps = 'S', [turnup[0]]

class Profile:
    def __init__(self, path):
        op = gzip.open if path.endswith('.gz') else open
        self.T, self.B, self.P = {}, {}, {}
        self.dup = 0
        with op(path, 'rt') as f:
            for line in f:
                w = line.split()
                if not w:
                    continue
                if w[0] == 'deck':
                    self.deck = tuple(int(x) for x in w[1:5])
                elif w[0] == 'turnup':
                    self.turnup = w[1]
                elif w[0] == 'values':
                    self.header = (int(w[1]), int(w[2]), int(w[3]))
                    self.header_deals = int(w[5])
                elif w[0] == 'T':
                    self._put(self.T, w[1], w[2])
                elif w[0] == 'B':
                    self._put(self.B, (int(w[1]), w[2], w[3], w[4]), int(w[5]))
                elif w[0] == 'P':
                    self._put(self.P, (int(w[1]), w[2], w[3], w[4], w[5]), w[6])
                else:
                    raise ValueError('unknown line: ' + line)
        self.game = Game(*self.deck, self.turnup)
        self.deckname = 'ne%d' % len(self.game.cards)

    def _put(self, table, key, val):
        if key in table:
            if table[key] != val:
                raise ValueError('conflicting entries for %r' % (key,))
            self.dup += 1
        table[key] = val

class Missing(Exception):
    pass

def hstr(hand):
    return hand[0] + '.' + hand[1]

def do_bids(g, prof, deal, ft=None, fb=(None, None, None)):
    """Trump and the three bids. ft: suit forced on the dealer (Wizard turn-up). fb[s]: bid forced on seat s."""
    hs = [hstr(h) for h in deal]
    if g.kind == 'W':
        trump = ft if ft is not None else prof.T.get(hs[2])
        if trump is None:
            raise Missing(('T', hs[2]))
    else:
        trump = g.trumps[0]
    bids = ''
    for s in range(3):
        if fb[s] is not None:
            b = fb[s]
        else:
            b = prof.B.get((s, hs[s], trump, bids or '-'))
            if b is None:
                raise Missing(('B', s, hs[s], trump, bids or '-'))
        bids += str(b)
    return trump, bids

def do_trick1(g, prof, deal, trump, bids, fc=(None, None, None), upto=3):
    """Cards of seats 0..upto-1 in trick 1. fc[s]: card forced on seat s (must be legal)."""
    hs = [hstr(h) for h in deal]
    played = []
    for s in range(upto):
        L = legal_cards(deal[s], played)
        if len(L) == 1:
            c = L[0]
            if fc[s] is not None and fc[s] != c:
                raise ValueError('forced card is not legal')
        elif fc[s] is not None:
            c = fc[s]
        else:
            key = (s, hs[s], trump, bids, ','.join(played) or '-')
            c = prof.P.get(key)
            if c is None:
                raise Missing(('P',) + key)
        played.append(c)
    return tuple(played)

def settle(deal, trump, bids, played):
    """Trick 1 as played (seat 0 led), then the forced trick 2 led by the winner; scores."""
    w1 = trick_winner(played, trump)
    order = [(w1 + k) % 3 for k in range(3)]
    second = [deal[s][1] if deal[s][0] == played[s] else deal[s][0] for s in order]
    w2 = order[trick_winner(second, trump)]
    tricks = [0, 0, 0]
    tricks[w1] += 1
    tricks[w2] += 1
    return tuple(score(int(bids[s]), tricks[s]) for s in range(3))

def play(g, prof, deal, ft=None, fb=(None, None, None), fc=(None, None, None)):
    """Play one deal; everything not forced follows the profile. Raises Missing if the profile has no
    entry where one is needed. Returns (trump, bids string, trick-1 cards, scores)."""
    trump, bids = do_bids(g, prof, deal, ft, fb)
    played = do_trick1(g, prof, deal, trump, bids, fc)
    return trump, bids, played, settle(deal, trump, bids, played)

def profile_value(g, prof):
    v = [0, 0, 0]
    for d in g.deals:
        sc = play(g, prof, d)[3]
        for s in range(3):
            v[s] += sc[s]
    return v

# ----------------------------------------------------------------------------- best response, top-down
def force(i, x):
    t = [None, None, None]
    t[i] = x
    return tuple(t)

def after_bid(g, prof, i, D, t, b):
    """Seat i has bid b (deals D all look alike to him so far). Split D by what he sees at his card
    decision (all bids, cards on the table) and let him choose there. No entry of seat i is used."""
    ft = t if (g.kind == 'W' and i == 2) else None
    part = defaultdict(list)
    for d in D:
        trump, bids = do_bids(g, prof, d, ft, force(i, b))
        part[(bids, do_trick1(g, prof, d, trump, bids, upto=i))].append(d)
    total = 0
    for (bids, prev), Dp in part.items():
        hand = Dp[0][i]
        total += max(sum(play(g, prof, d, ft, force(i, b), force(i, c))[3][i] for d in Dp)
                     for c in legal_cards(hand, prev))
    return total

def after_trump(g, prof, i, D, t):
    """Deals D look alike to seat i (same hand, trump t). Split by the bids he hears before his own."""
    ft = t if (g.kind == 'W' and i == 2) else None
    part = defaultdict(list)
    for d in D:
        part[do_bids(g, prof, d, ft, force(i, 0))[1][:i]].append(d)
    return sum(max(after_bid(g, prof, i, Dp, t, b) for b in range(3)) for Dp in part.values())

def best_response(g, prof, i):
    byhand = defaultdict(list)
    for d in g.deals:
        byhand[d[i]].append(d)
    total = 0
    for hand, D in byhand.items():
        if g.kind == 'W' and i == 2:
            total += max(after_trump(g, prof, i, D, t) for t in g.trumps)      # the dealer chooses
        else:
            part = defaultdict(list)
            for d in D:
                part[prof.T[hstr(d[2])] if g.kind == 'W' else g.trumps[0]].append(d)   # the others see the suit
            total += sum(after_trump(g, prof, i, Dt, t) for t, Dt in part.items())
    return total

def cmd_verify(paths):
    """A best-response value is certain only if no entry of another seat was missing while it was computed
    (then it is printed as ?). NOT_NASH needs one seat with a certain, strictly larger best-response value;
    NASH needs all three certain and equal to the profile values."""
    for p in paths:
        prof = Profile(p)
        g = prof.game
        base = p.split('/')[-1]
        try:
            v = profile_value(g, prof)
        except Missing as e:
            print('PYRESULT %s UNDETERMINED_ENTRY_MISSING_ON_PATH %r' % (base, e.args[0]))
            continue
        br = []
        for i in range(3):
            try:
                br.append(best_response(g, prof, i))
            except Missing:
                br.append(None)
        if any(x is not None and x > y for x, y in zip(br, v)):
            verdict = 'NOT_NASH'
        elif br == v:
            verdict = 'NASH'
        else:
            verdict = 'UNDETERMINED_ENTRIES_MISSING'
        hdr = 'header_matches' if (tuple(v) == prof.header and len(g.deals) == prof.header_deals) else 'HEADER_DIFFERS'
        print('PYRESULT %s deals %d %s | value %d %d %d | best_response %s %s %s | %s' %
              (base, len(g.deals), hdr, v[0], v[1], v[2], *('?' if x is None else str(x) for x in br), verdict))

# ----------------------------------------------------------------------------- the whole extensive form
def walk(g, prof):
    """All decision nodes. Returns {(kind, key): [(deal, deviators, trump, bids, played), ...]} where
    deviators = frozenset of seats whose earlier actions at that node differ from the profile
    (an action at an information set without an entry counts as conforming)."""
    nodes = defaultdict(list)

    def rec_play(deal, hs, t, bids, played, mask):
        s = len(played)
        if s == 3:
            return
        L = legal_cards(deal[s], played)
        if len(L) == 1:
            rec_play(deal, hs, t, bids, played + (L[0],), mask)
            return
        key = (s, hs[s], t, bids, ','.join(played) or '-')
        nodes[('P', key)].append((deal, mask, t, bids, played))
        e = prof.P.get(key)
        for c in L:
            rec_play(deal, hs, t, bids, played + (c,), mask | {s} if (e is not None and e != c) else mask)

    def rec_bid(deal, hs, t, bids, mask):
        s = len(bids)
        if s == 3:
            rec_play(deal, hs, t, bids, (), mask)
            return
        key = (s, hs[s], t, bids or '-')
        nodes[('B', key)].append((deal, mask, t, bids, ()))
        e = prof.B.get(key)
        for b in range(3):
            rec_bid(deal, hs, t, bids + str(b), mask | {s} if (e is not None and e != b) else mask)

    for deal in g.deals:
        hs = [hstr(h) for h in deal]
        if g.kind == 'W':
            nodes[('T', hs[2])].append((deal, frozenset(), None, '', ()))
        for t in g.trumps:
            m0 = frozenset()
            if g.kind == 'W' and prof.T.get(hs[2]) not in (None, t):
                m0 = frozenset({2})
            rec_bid(deal, hs, t, '', m0)
    return nodes

def seat_of(kind, key):
    return 2 if kind == 'T' else key[0]

def klass(masks, s):
    if frozenset() in masks:
        return 'on_path'
    if any(len(m) == 1 and s not in m for m in masks):
        return 'one_other_deviates'
    if frozenset({s}) in masks:
        return 'own_deviation_only'
    return 'two_or_more_deviate'

def has_entry(prof, kind, key):
    return key in (prof.T if kind == 'T' else prof.B if kind == 'B' else prof.P)

def cmd_classify(paths):
    for p in paths:
        prof = Profile(p)
        g = prof.game
        nodes = walk(g, prof)
        cnt = defaultdict(lambda: [0, 0])
        for (kind, key), lst in nodes.items():
            s = seat_of(kind, key)
            k = klass({m for _, m, _, _, _ in lst}, s)
            cnt[(kind, s, k)][0 if has_entry(prof, kind, key) else 1] += 1
        extra = sum(1 for key in prof.T if ('T', key) not in nodes) + sum(1 for key in prof.B if ('B', key) not in nodes) \
            + sum(1 for key in prof.P if ('P', key) not in nodes)
        base = p.split('/')[-1]
        for (kind, s, k), (pres, miss) in sorted(cnt.items()):
            print('PYCLS %s %s seat%d %-20s infosets %6d present %6d missing %6d' % (base, kind, s, k, pres + miss, pres, miss))
        print('PYCLSEXTRA %s %d' % (base, extra))

# ----------------------------------------------------------------------------- off-path tests
def node_play(g, prof, node, seat, kind, action):
    """Payoffs when the game continues from a decision node of `seat`: the public history of the node is
    forced, `seat` takes `action` (None = what the profile says), afterwards everybody follows the profile."""
    deal, mask, t, bids, played = node
    ft = t if g.kind == 'W' else None
    fb = [int(x) for x in bids] + [None] * (3 - len(bids))
    fc = list(played) + [None] * (3 - len(played))
    if action is not None:
        if kind == 'B':
            fb[seat] = action
        else:
            fc[seat] = action
    return play(g, prof, deal, ft, tuple(fb), tuple(fc))[3]

def optimal_continuation(g, prof, kind, key, nodes_in):
    """Best payoff sum seat i can get from the information set over the nodes given, the others following the
    profile. All nodes must have the others conforming (so that the entries needed exist)."""
    i = seat_of(kind, key)
    D = [n[0] for n in nodes_in]
    t = nodes_in[0][2]
    if kind == 'B':
        return max(after_bid(g, prof, i, D, t, b) for b in range(3))
    bids = nodes_in[0][3]
    prev = nodes_in[0][4]
    hand = D[0][i]
    ft = t if (g.kind == 'W' and i == 2) else None
    return max(sum(play(g, prof, d, ft, force(i, int(bids[i])), force(i, c))[3][i] for d in D)
               for c in legal_cards(hand, prev))

def cmd_offpath(paths):
    tot_pass = 0
    for p in paths:
        prof = Profile(p)
        g = prof.game
        nodes = walk(g, prof)
        base = p.split('/')[-1]
        # ---- T1: off the path, reachable when only the mover himself has deviated. Belief by Bayes' rule from
        #      the others' strategies = uniform over the nodes where the others conformed.
        t1 = defaultdict(int)
        t1_fail = []
        # ---- T2: not reachable unless another seat deviates; reachable when exactly one other seat deviates and the
        #      mover has conformed. Belief: uniform over the nodes with exactly one deviator.
        t2 = defaultdict(int)
        t2_fail = []
        for (kind, key), lst in nodes.items():
            if kind == 'T':
                continue                                   # always on the path
            i = seat_of(kind, key)
            masks = {m for _, m, _, _, _ in lst}
            if frozenset() in masks:
                continue                                   # on the path: covered by the Nash check
            actions = list(range(3)) if kind == 'B' else legal_cards(lst[0][0][i], lst[0][4])
            entry = (prof.B if kind == 'B' else prof.P).get(key)
            own = [n for n in lst if n[1] == frozenset({i})]
            if own:
                t1[(kind, i, 'sets')] += 1
                if entry is None:
                    t1[(kind, i, 'no_entry')] += 1
                    continue
                try:
                    vsig = sum(node_play(g, prof, n, i, kind, None)[i] for n in own)
                    vopt = optimal_continuation(g, prof, kind, key, own)
                    q = {a: sum(node_play(g, prof, n, i, kind, a)[i] for n in own) for a in actions}
                except Missing:
                    t1[(kind, i, 'not_evaluable')] += 1
                    continue
                if vsig == vopt:
                    t1[(kind, i, 'pass')] += 1
                else:
                    t1[(kind, i, 'FAIL')] += 1
                    t1_fail.append((kind, key, len(own), vsig, vopt))
                if q[entry] < max(q.values()):
                    t1[(kind, i, 'one_shot_FAIL')] += 1
                continue
            single = [n for n in lst if len(n[1]) == 1]    # exactly one deviator, and it is not the mover
            if not single:
                continue
            t2[(kind, i, 'sets')] += 1
            if entry is None:
                t2[(kind, i, 'no_entry')] += 1
                continue
            q, unev = {}, 0
            for a in actions:
                try:
                    q[a] = sum(node_play(g, prof, n, i, kind, a)[i] for n in single)
                except Missing:
                    unev += 1
            if entry not in q:
                t2[(kind, i, 'not_evaluable')] += 1
                continue
            if unev:
                t2[(kind, i, 'some_alternative_not_evaluable')] += 1
            if q[entry] == max(q.values()):
                t2[(kind, i, 'pass' if not unev else 'pass_among_evaluable')] += 1
            else:
                t2[(kind, i, 'FAIL')] += 1
                t2_fail.append((kind, key, len(single), q[entry], max(q.values())))
            # belief-free variant: is the entry a best action at some single node?
            best_somewhere = False
            for n in single:
                try:
                    qq = {a: node_play(g, prof, n, i, kind, a)[i] for a in q}
                except Missing:
                    continue
                if qq[entry] == max(qq.values()):
                    best_somewhere = True
                    break
            if not best_somewhere:
                t2[(kind, i, 'worse_at_every_node')] += 1
        def tot(tab, what):
            return sum(v for (k, s, w), v in tab.items() if w == what)
        print('OFFPATH %s T1 sets %d pass %d FAIL %d one_shot_FAIL %d no_entry %d not_evaluable %d | T2 sets %d pass %d pass_among_evaluable %d FAIL %d worse_at_every_node %d no_entry %d not_evaluable %d' % (
            base, tot(t1, 'sets'), tot(t1, 'pass'), tot(t1, 'FAIL'), tot(t1, 'one_shot_FAIL'), tot(t1, 'no_entry'), tot(t1, 'not_evaluable'),
            tot(t2, 'sets'), tot(t2, 'pass'), tot(t2, 'pass_among_evaluable'), tot(t2, 'FAIL'), tot(t2, 'worse_at_every_node'), tot(t2, 'no_entry'), tot(t2, 'not_evaluable')))
        for tab, name in ((t1, 'T1'), (t2, 'T2')):
            for (kind, s, w), v in sorted(tab.items()):
                print('   %s %s seat%d %-32s %d' % (name, kind, s, w, v))
        for name, fl in (('T1', t1_fail), ('T2', t2_fail)):
            for kind, key, n, a, b in sorted(fl, key=lambda x: x[3] - x[4])[:6]:
                print('   %s FAIL example: %s %s  deals %d  profile action gives %d, best gives %d' % (name, kind, ' '.join(str(x) for x in key), n, a, b))

# ----------------------------------------------------------------------------- dominated entries and repair
def cmd_dominated(paths):
    """T3, belief-free. For every trick-1 entry of the file at an information set OFF the path: compare the
    prescribed card with the other card at EVERY node of the information set (every deal consistent with what
    the mover has seen, whoever deviated before), the later seats following the file. 'strictly dominated' =
    the prescribed card gives the mover strictly less at every node. For seat 3 (last to play in trick 1) no
    later decision exists, so every node can be evaluated. For seats 1 and 2 a node is skipped if a later
    seat has no entry there, and dominance is claimed only if all nodes could be evaluated.
    Then the repair test: flip every strictly dominated entry to the other card and run the Nash check again."""
    for p in paths:
        prof = Profile(p)
        g = prof.game
        base = p.split('/')[-1]
        v0 = profile_value(g, prof)
        nodes = walk(g, prof)
        cnt = defaultdict(int)
        flips = {}
        ex = []
        for (kind, key), lst in nodes.items():
            if kind != 'P' or key not in prof.P:
                continue
            i = key[0]
            masks = {m for _, m, _, _, _ in lst}
            if frozenset() in masks:
                continue
            cls = klass(masks, i)
            entry = prof.P[key]
            hand = lst[0][0][i]
            other = hand[0] if hand[1] == entry else hand[1]
            cnt[(i, cls, 'entries_off_path')] += 1
            strict_all, weak_all, some_strict, complete = True, True, False, True
            for n in lst:
                try:
                    a = node_play(g, prof, n, i, 'P', entry)[i]
                    b = node_play(g, prof, n, i, 'P', other)[i]
                except Missing:
                    complete = False
                    continue
                if not a < b: strict_all = False
                if not a <= b: weak_all = False
                if a < b: some_strict = True
            if not complete:
                cnt[(i, cls, 'not_all_nodes_evaluable')] += 1
                continue
            if strict_all:
                cnt[(i, cls, 'STRICTLY_DOMINATED')] += 1
                flips[key] = other
                if len(ex) < 3: ex.append((key, len(lst), entry, other))
            elif weak_all and some_strict:
                cnt[(i, cls, 'weakly_dominated')] += 1
        tot = sum(v for (i, c, w), v in cnt.items() if w == 'STRICTLY_DOMINATED')
        tot1 = sum(v for (i, c, w), v in cnt.items() if w == 'STRICTLY_DOMINATED' and c == 'one_other_deviates')
        # repair
        for key, other in flips.items():
            prof.P[key] = other
        if os.path.isdir('tmp_repaired'):      # write the repaired profile so that nashcheck can check it too
            src = (gzip.open(p, 'rt') if p.endswith('.gz') else open(p)).read().split('\n')
            out = []
            for l in src:
                w = l.split()
                if w and w[0] == 'P' and (int(w[1]), w[2], w[3], w[4], w[5]) in flips:
                    l = ' '.join(w[:6] + [flips[(int(w[1]), w[2], w[3], w[4], w[5])]])
                out.append(l)
            open('tmp_repaired/' + prof.deckname + '_' + base.replace('.gz', ''), 'w').write('\n'.join(out))
        v1 = profile_value(g, prof)
        br = []
        for i in range(3):
            try:
                br.append(best_response(g, prof, i))
            except Missing:
                br.append(None)
        if any(x is not None and x > y for x, y in zip(br, v1)): verdict = 'NOT_NASH'
        elif br == v1: verdict = 'NASH'
        else: verdict = 'UNDETERMINED_ENTRIES_MISSING'
        gains = ['?' if x is None else str(x - y) for x, y in zip(br, v1)]
        print('DOMINATED %s strictly dominated off-path card entries %d (of these at sets reached when exactly one other seat deviates: %d) | after flipping them: value sums %s (before %s), best-response gains %s -> %s' %
              (base, tot, tot1, v1, v0, gains, verdict))
        for (i, c, w), v in sorted(cnt.items()):
            print('   seat%d %-20s %-26s %d' % (i, c, w, v))
        for key, n, entry, other in ex:
            print('   example: P %s  (%d nodes) file plays %s, %s is strictly better at every node' % (' '.join(str(x) for x in key), n, entry, other))

# ----------------------------------------------------------------------------- rule self-tests
def cmd_rules_vectors():
    nw = nl = bad = 0
    for line in sys.stdin:
        w = line.split()
        if w[0] == 'W':
            nw += 1
            if trick_winner(w[2:5], w[1]) != int(w[5]):
                bad += 1
        elif w[0] == 'L':
            nl += 1
            hand = (w[1], w[2])
            played = [c for c in w[3:5] if c != '-']
            L = legal_cards(hand, played)
            if (int(w[1] in L), int(w[2] in L)) != (int(w[5]), int(w[6])):
                bad += 1
    print('python rules: winner vectors %d, legality vectors %d, mismatches %d' % (nw, nl, bad))

def cmd_rules_tricks():
    def nm(c):
        return 'abcd'[c // 13] + str(c % 13 + 1) if c < 52 else ('W%d' % (c - 51) if c < 56 else 'J%d' % (c - 55))
    n = bad = 0
    for line in sys.stdin:
        v = [int(x) for x in line.split()]
        k, trump = v[0], v[1]
        cards = [nm(c) for c in v[2:2 + k]]
        ledref, wref = v[2 + k], v[3 + k]
        n += 1
        t = 'none' if trump < 0 else 'abcd'[trump]
        ls = led_suit(cards)
        if trick_winner(cards, t) != wref or (-1 if ls is None else 'abcd'.index(ls)) != (ledref if ledref >= 0 else -1):
            bad += 1
    print('python rules: 60-card tricks %d, mismatches %d' % (n, bad))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'verify':
        cmd_verify(sys.argv[2:])
    elif cmd == 'classify':
        cmd_classify(sys.argv[2:])
    elif cmd == 'offpath':
        cmd_offpath(sys.argv[2:])
    elif cmd == 'dominated':
        cmd_dominated(sys.argv[2:])
    elif cmd == 'rules-vectors':
        cmd_rules_vectors()
    elif cmd == 'rules-tricks':
        cmd_rules_tricks()
    else:
        sys.exit(__doc__)
