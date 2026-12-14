#!/usr/bin/env python3
"""bf_check.py -- independent brute-force check of the match-game solver mg.c.

Nothing here is shared with mg.c or wizard.h: the rules below are written from shared/RULES.md, deals are enumerated
by card id with no symmetry reduction, the profile is read from the solver's strategy dump, and values and exact best
responses are recomputed with a different algorithm (belief lists over the deviator's information sets).

  python3 bf_check.py rules NS NR NW NJ < trickdump-output
        trick winner, led state, legal cards and scoring against shared/wizard.h (exhaustive list from trickdump.c)
  python3 bf_check.py match NS NR NW NJ NP dump.txt mg_output.txt [tieloss]
        whole match by backward induction over rounds and score states; compares with the STATEX lines of mg
  python3 bf_check.py state NS NR NW NJ NP dump.txt mg_output.txt ROUND sc0 sc1 ... [tieloss]
        one last-round score state (scores in units of 10 by seat, seat 1 = 0)
"""
import sys, itertools
from collections import defaultdict

sys.setrecursionlimit(10000)


class Rules:
    def __init__(self, NS, NR, NW, NJ):
        self.NS, self.NR, self.NW, self.NJ = NS, NR, NW, NJ
        self.NSU = NS * NR
        self.NC = self.NSU + NW + NJ
        self.TW, self.TJ = self.NSU, self.NSU + 1

    def is_w(self, c): return self.NSU <= c < self.NSU + self.NW
    def is_j(self, c): return c >= self.NSU + self.NW
    def suit(self, c): return c // self.NR
    def rank(self, c): return c % self.NR
    def typ(self, c): return c if c < self.NSU else (self.TW if self.is_w(c) else self.TJ)

    def led_state(self, cards):
        """None: no card that is not a Jester yet; 'F': the first such card was a Wizard; else the led suit."""
        for c in cards:
            if self.is_j(c):
                continue
            return 'F' if self.is_w(c) else self.suit(c)
        return None

    def legal(self, hand, led):
        if isinstance(led, int):
            follow = [c for c in hand if c < self.NSU and self.suit(c) == led]
            if follow:
                return follow + [c for c in hand if c >= self.NSU]
        return list(hand)

    def winner(self, cards, trump):
        for i, c in enumerate(cards):
            if self.is_w(c):
                return i
        nj = [i for i, c in enumerate(cards) if not self.is_j(c)]
        if not nj:
            return 0
        led = self.suit(cards[nj[0]])
        best = None
        for i in nj:
            s = self.suit(cards[i])
            key = (2 if s == trump else 1 if s == led else 0, self.rank(cards[i]))
            if best is None or key > best[0]:
                best = (key, i)
        return best[1]

    @staticmethod
    def score(b, x):
        return 20 + 10 * b if b == x else -10 * abs(b - x)


def check_rules(R):
    nt = nl = ns = bad = 0
    for line in sys.stdin:
        f = line.split()
        if f[0] == 'L':
            h, led, mask = int(f[1]), int(f[2]), int(f[3])
            hand = [c for c in range(R.NC) if h >> c & 1]
            ls = None if led == -1 else ('F' if led == -2 else led)
            mine = sum(1 << c for c in R.legal(hand, ls))
            nl += 1
            bad += (mine != mask)
        elif f[0] == 'S':
            ns += 1
            bad += (R.score(int(f[1]), int(f[2])) != int(f[3]))
        else:
            v = list(map(int, f))
            n, trump = v[0], v[1]
            cards = v[2:2 + n]
            led, w = v[2 + n], v[3 + n]
            ls = R.led_state(cards)
            mine_led = -1 if ls is None else (-2 if ls == 'F' else ls)
            nt += 1
            bad += (R.winner(cards, trump) != w) or (mine_led != led)
    print(f"tricks checked {nt}, legality cases {nl}, score cases {ns}, mismatches {bad}")
    return bad


class Game:
    """One match game: deck, players, a strategy dump, tie rule."""

    def __init__(self, R, NP, dumpfile, tieloss=0):
        self.R, self.NP, self.tieloss = R, NP, tieloss
        self.NROUNDS = R.NC // NP
        self.perms = list(itertools.permutations(range(R.NS)))
        self.D = {}
        import gzip
        with (gzip.open(dumpfile, 'rt') if dumpfile.endswith('.gz') else open(dumpfile)) as f:
            for line in f:
                k, _, rest = line.rstrip('\n').partition(' :')
                self.D[k] = {int(a): float(b) for a, b in (x.split('=') for x in rest.split())}
        self.cache = {}
        self.nlookup = 0

    # ---- score states ----
    def share(self, tot):
        m = max(tot)
        k = sum(1 for t in tot if t == m)
        if self.tieloss:
            return [1.0 if (t == m and k == 1) else 0.0 for t in tot]
        return [1.0 / k if t == m else 0.0 for t in tot]

    def next_state(self, sc, bids, tricks):
        tot = [sc[p] + self.R.score(bids[p], tricks[p]) // 10 for p in range(self.NP)]
        u = [tot[(j + 1) % self.NP] for j in range(self.NP)]
        return tuple(x - u[0] for x in u), tot

    def states(self):
        st = {1: {tuple([0] * self.NP)}}
        for t in range(1, self.NROUNDS):
            nxt = set()
            for s in st[t]:
                for bids in itertools.product(range(t + 1), repeat=self.NP):
                    for tr in itertools.product(range(t + 1), repeat=self.NP):
                        if sum(tr) == t:
                            nxt.add(self.next_state(s, bids, tr)[0])
            st[t + 1] = nxt
        return st

    # ---- one round: states are tuples (hands, up, trump, named, bids, seq, tricks, leader, trick) ----
    def deals(self, r):
        R, NP = self.R, self.NP
        out = []
        ups = [None] if NP * r == R.NC else list(range(R.NC))

        def rec(p, avail, hands):
            if p == NP:
                out.append(tuple(hands))
                return
            for h in itertools.combinations(avail, r):
                rec(p + 1, [c for c in avail if c not in h], hands + [h])
        res = []
        for up in ups:
            out = []
            rec(0, [c for c in range(R.NC) if c != up], [])
            for hands in out:
                trump = R.suit(up) if (up is not None and up < R.NSU) else -1
                res.append((hands, up, trump, 0, (), (), tuple([0] * NP), 0, ()))
        return res

    def mover(self, st):
        hands, up, trump, named, bids, seq, tricks, leader, trick = st
        if up is not None and self.R.is_w(up) and not named:
            return 0, self.NP - 1
        if len(bids) < self.NP:
            return 1, len(bids)
        if not any(hands):
            return 3, -1
        return 2, (leader + len(trick)) % self.NP

    def actions(self, st, kind, p, r):
        if kind == 0:
            return list(range(self.R.NS))
        if kind == 1:
            return list(range(r + 1))
        hands, trick = st[0], st[8]
        seen, acts = set(), []
        for c in sorted(self.R.legal(hands[p], self.R.led_state(trick))):
            t = self.R.typ(c)
            if t not in seen:
                seen.add(t)
                acts.append(c)
        return acts

    def apply(self, st, kind, p, a):
        hands, up, trump, named, bids, seq, tricks, leader, trick = st
        if kind == 0:
            return (hands, up, a, 1, bids, seq, tricks, leader, trick)
        if kind == 1:
            return (hands, up, trump, named, bids + (a,), seq, tricks, leader, trick)
        hands = tuple(tuple(c for c in h if c != a) if q == p else h for q, h in enumerate(hands))
        seq = seq + (self.R.typ(a),)
        trick = trick + (a,)
        if len(trick) == self.NP:
            ws = (leader + self.R.winner(trick, trump)) % self.NP
            tricks = tuple(x + (q == ws) for q, x in enumerate(tricks))
            leader, trick = ws, ()
        return (hands, up, trump, named, bids, seq, tricks, leader, trick)

    def gt(self, g, t):
        return g[t // self.R.NR] * self.R.NR + t % self.R.NR if t < self.R.NSU else t

    def key(self, rnd, scs, kind, p, st, g):
        hands, up, trump, named, bids, seq, tricks, leader, trick = st
        U = -1 if up is None else self.gt(g, self.R.typ(up))
        T = -1 if trump < 0 else g[trump]
        H = sorted(self.gt(g, self.R.typ(c)) for c in hands[p])
        return "R%d S%s K%d P%d U%d T%d N%d B%s Q%s H%s" % (
            rnd, scs, kind, p, U, T, named, ",".join(map(str, bids)),
            ",".join(str(self.gt(g, t)) for t in seq), ",".join(map(str, H)))

    def probs(self, rnd, scs, kind, p, st, acts):
        """Probability of every action in acts at the information set of seat p (looked up through suit relabelling)."""
        ident = self.key(rnd, scs, kind, p, st, self.perms[0])
        hit = self.cache.get(ident)
        if hit is None:
            self.nlookup += 1
            for g in self.perms:
                k = self.key(rnd, scs, kind, p, st, g)
                if k in self.D:
                    hit = (g, self.D[k])
                    break
            if hit is None:
                raise KeyError("information set missing from the dump: " + ident)
            self.cache[ident] = hit
        g, d = hit
        if kind == 0:
            return [d[g[a]] for a in acts]
        if kind == 1:
            return [d[a] for a in acts]
        return [d[self.gt(g, self.R.typ(a))] for a in acts]

    def solve_state(self, rnd, sc, Vnext, BRnext):
        """Value of the dumped profile and exact best-response value of every seat, at one score state."""
        NP, r = self.NP, rnd
        last = (rnd == self.NROUNDS)
        scs = ",".join(map(str, sc))
        deals = self.deals(r)
        w0 = 1.0 / len(deals)

        def util(st, table):
            ns, tot = self.next_state(sc, st[4], st[6])
            if last:
                return self.share(tot)
            v = table[ns]
            return [v[(p - 1) % NP] for p in range(NP)]

        def ev(st):
            kind, p = self.mover(st)
            if kind == 3:
                return util(st, Vnext)
            acts = self.actions(st, kind, p, r)
            if kind == 2 and len(acts) == 1:
                return ev(self.apply(st, kind, p, acts[0]))
            pr = self.probs(rnd, scs, kind, p, st, acts)
            out = [0.0] * NP
            for a, q in zip(acts, pr):
                if q > 0:
                    v = ev(self.apply(st, kind, p, a))
                    for i in range(NP):
                        out[i] += q * v[i]
            return out

        v = [0.0] * NP
        for st in deals:
            x = ev(st)
            for i in range(NP):
                v[i] += w0 * x[i]

        def best_response(dev):
            def uterm(st):
                ns, tot = self.next_state(sc, st[4], st[6])
                if last:
                    return self.share(tot)[dev]
                return BRnext[ns][(dev - 1) % NP]

            def advance(w, st, out):
                kind, p = self.mover(st)
                if kind == 3:
                    out.append((w, st, True))
                    return
                acts = self.actions(st, kind, p, r)
                if kind == 2 and len(acts) == 1:
                    advance(w, self.apply(st, kind, p, acts[0]), out)
                    return
                if p == dev:
                    out.append((w, st, False))
                    return
                pr = self.probs(rnd, scs, kind, p, st, acts)
                for a, q in zip(acts, pr):
                    if q > 0:
                        advance(w * q, self.apply(st, kind, p, a), out)

            def obs(st):
                return (None if st[1] is None else self.R.typ(st[1]), st[2], st[3], st[4], st[5],
                        tuple(sorted(self.R.typ(c) for c in st[0][dev])))

            def split(items):
                tot, groups = 0.0, defaultdict(list)
                for w, st, term in items:
                    if term:
                        tot += w * uterm(st)
                    else:
                        groups[obs(st)].append((w, st))
                for g in groups.values():
                    tot += V(g)
                return tot

            def V(items):
                kind, p = self.mover(items[0][1])
                acts = self.actions(items[0][1], kind, p, r)
                best = None
                for i, a in enumerate(acts):
                    nxt = []
                    for w, st in items:
                        a2 = a
                        if kind == 2:      # same card type in every state of the information set
                            a2 = self.actions(st, kind, p, r)[i]
                        advance(w, self.apply(st, kind, p, a2), nxt)
                    val = split(nxt)
                    if best is None or val > best:
                        best = val
                return best

            root = []
            for st in deals:
                advance(w0, st, root)
            return split(root)

        brv = [best_response(d) for d in range(NP)]
        return v, brv


def read_statex(path):
    out = {}
    with open(path) as f:
        for line in f:
            if line.startswith("STATEX"):
                x = line.split()
                n = (len(x) - 2) // 3
                t = int(x[1])
                sc = tuple(int(a) // 10 for a in x[2:2 + n])
                out[(t, sc)] = ([float(a) for a in x[2 + n:2 + 2 * n]], [float(a) for a in x[2 + 2 * n:2 + 3 * n]])
    return out


def main():
    mode = sys.argv[1]
    R = Rules(*map(int, sys.argv[2:6]))
    if mode == "rules":
        sys.exit(1 if check_rules(R) else 0)
    NP = int(sys.argv[6])
    dump, mgout = sys.argv[7], sys.argv[8]
    ref = read_statex(mgout)
    if mode == "match":
        tieloss = int(sys.argv[9]) if len(sys.argv) > 9 else 0
        G = Game(R, NP, dump, tieloss)
        states = G.states()
        V, BR = {}, {}
        dv = db = 0.0
        ncmp = 0
        for t in range(G.NROUNDS, 0, -1):
            Vt, BRt = {}, {}
            for sc in sorted(states[t]):
                v, brv = G.solve_state(t, sc, V.get(t + 1), BR.get(t + 1))
                Vt[sc] = v
                BRt[sc] = brv          # brv[q]: best-response value of a deviator who sits in seat q of this round
                if (t, sc) in ref:
                    rv, rb = ref[(t, sc)]
                    dv = max(dv, max(abs(a - b) for a, b in zip(v, rv)))
                    db = max(db, max(abs(a - b) for a, b in zip(brv, rb)))
                    ncmp += 1
                print("PYSTATE", t, " ".join(str(10 * x) for x in sc), " ".join("%.12f" % x for x in v),
                      " ".join("%.12f" % x for x in brv))
            V[t] = Vt
            BR[t] = BRt
        root = tuple([0] * NP)
        print("PYRESULT win probability by starting seat:", " ".join("%.9f" % x for x in V[1][root]))
        print("PYRESULT best-response win probability:  ", " ".join("%.9f" % BR[1][root][q] for q in range(NP)))
        print("PYRESULT gain in pp:", " ".join("%.5f" % (100 * (BR[1][root][q] - V[1][root][q])) for q in range(NP)))
        print(f"COMPARE states compared {ncmp} of {sum(len(s) for s in states.values())}; max |value diff| {dv:.3e}; "
              f"max |best-response value diff| {db:.3e}; information sets looked up {G.nlookup}")
        sys.exit(0 if (ncmp > 0 and dv < 1e-9 and db < 1e-9) else 1)
    if mode == "state":
        rnd = int(sys.argv[9])
        sc = tuple(int(x) for x in sys.argv[10:10 + NP])
        tieloss = int(sys.argv[10 + NP]) if len(sys.argv) > 10 + NP else 0
        G = Game(R, NP, dump, tieloss)
        if rnd != G.NROUNDS:
            sys.exit("state mode handles the last round only")
        v, brv = G.solve_state(rnd, sc, None, None)
        print("PYSTATE", rnd, " ".join(str(10 * x) for x in sc), " ".join("%.12f" % x for x in v),
              " ".join("%.12f" % x for x in brv))
        if (rnd, sc) in ref:
            rv, rb = ref[(rnd, sc)]
            dv = max(abs(a - b) for a, b in zip(v, rv))
            db = max(abs(a - b) for a, b in zip(brv, rb))
            print(f"COMPARE max |value diff| {dv:.3e}; max |best-response value diff| {db:.3e}; "
                  f"information sets looked up {G.nlookup}")
            sys.exit(0 if (dv < 1e-9 and db < 1e-9) else 1)
        print("COMPARE no STATEX line for this state in", mgout)
        sys.exit(1)


if __name__ == "__main__":
    main()
