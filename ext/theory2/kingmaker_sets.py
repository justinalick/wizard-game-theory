#!/usr/bin/env python3
"""kingmaker_sets.py A B -- exact evidence that two verified equilibria of the same subgame differ at KINGMAKER
decisions (paper, Proposition 5): information sets on the path of play where the mover's two cards give him exactly
the same payoff sum, and where the two profiles pick different cards.

For each profile X and each trick-1 information set I of a player that is reached with positive probability under X
and where he has two legal cards, Q_X(I, card) = sum over the deals in I of his payoff if he plays that card and
everybody (he included) otherwise follows X.  All sums are integers.  Uses the rules and reader of verify_ne.py."""
import sys
from verify_ne import Game

def own_action(g, key):
    if key[0] == "T": return g.T[key[1]]
    if key[0] == "B": return g.B[(key[4],) + key[1:4]]
    return g.P[(key[5],) + key[1:5]]

def qtable(g):
    """-> {(seat, P-key): {card: [own payoff sum, payoff sums of the three seats], 'n': deals}}"""
    Q = {}
    for d in g.deals:
        for i in range(3):
            ch = ()
            while True:
                r = g.play(d, i, ch)
                if r[0] == "end": break
                key = r[1]
                if key[0] == "P":
                    e = Q.setdefault((i, key), {"n": 0, "chosen": g.P[(i,) + key[1:]]})
                    e["n"] += 1
                    for c in r[2]:
                        pay = g.play(d, i, ch + (c,))[1]
                        t = e.setdefault(c, [0, 0, 0]);
                        for s in range(3): t[s] += pay[s]
                    break
                ch = ch + ((g.T[key[1]] if key[0] == "T" else g.B[(i, key[1], key[2], key[3])]),)
    return Q

def main():
    a, b = Game(sys.argv[1]), Game(sys.argv[2])
    qa, qb = qtable(a), qtable(b)
    def indiff(q, i): 
        cards = [c for c in q if c not in ("n", "chosen")]
        return q[cards[0]][i] == q[cards[1]][i]
    na = sum(1 for (i, k), q in qa.items() if indiff(q, i)); nb = sum(1 for (i, k), q in qb.items() if indiff(q, i))
    print("%s (A) vs %s (B)" % (sys.argv[1], sys.argv[2]))
    print("   trick-1 information sets on the path with a real choice: A %d, B %d; of these the mover is exactly indifferent: A %d, B %d" % (len(qa), len(qb), na, nb))
    common = [k for k in qa if k in qb]
    diff = [k for k in common if qa[k]["chosen"] != qb[k]["chosen"]]
    km = [k for k in diff if indiff(qa[k], k[0]) and indiff(qb[k], k[0])]
    moved = []
    for k in km:
        i = k[0]; q = qa[k]; cards = [c for c in q if c not in ("n", "chosen")]
        if any(q[cards[0]][s] != q[cards[1]][s] for s in range(3) if s != i): moved.append(k)
    print("   on the path in both: %d; the two profiles pick different cards at %d; mover exactly indifferent in both profiles at %d of those;" % (len(common), len(diff), len(km)))
    print("   and at %d of these the choice changes an opponent's payoff sum (within A): kingmaker decisions on the equilibrium path" % len(moved))
    moved.sort(key=lambda k: -qa[k]["n"])
    for k in moved[:3]:
        i, key = k; q = qa[k]; cards = [c for c in q if c not in ("n", "chosen")]
        print("   example: seat %d holding %s, trump %s, bids %s, cards played before him: %s  (%d deals in the set under A)" % (i + 1, key[1], key[2], key[3], key[4], q["n"]))
        for c in cards: print("        within A, playing %-3s gives payoff sums (seat 1, 2, 3) = %s%s" % (c, tuple(q[c]), "   <- A plays this" if q["chosen"] == c else "   <- B plays this" if qb[k]["chosen"] == c else ""))

if __name__ == "__main__":
    main()
