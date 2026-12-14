#!/usr/bin/env python3
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
# Referee 3: how strictly does each dealer type prefer his rule under conventions A and B? (reuses the independent checker)
import importlib.util, io, contextlib, sys
from fractions import Fraction as F
spec = importlib.util.spec_from_file_location("chk", _os.path.join(_HERE, "r1_wiz_n3_independent.py"))
src = open(_os.path.join(_HERE, "r1_wiz_n3_independent.py")).read().split("a = check(")[0]
ns = {}; exec(src, ns)
N = 59; kind = ns["kind"]; trick_winner = ns["trick_winner"]; score = ns["score"]
import itertools
def values(sigma12):
    W = {t: {p: trick_winner(p, t) for p in itertools.permutations(range(N), 3)} for t in range(4)}
    def ev_tot(t, weightf, seat, cond):
        pass
    bid1 = {}
    for t in range(4):
        for a in range(N):
            e0 = e1 = 0
            for b in range(N):
                if b == a: continue
                for c in range(N):
                    if c in (a, b) or not sigma12[c][t]: continue
                    x = W[t][(a, b, c)] == 0; e0 += sigma12[c][t] * score(0, x); e1 += sigma12[c][t] * score(1, x)
            bid1[(t, a)] = int(e1 > e0)
    bid2 = {}
    for t in range(4):
        for b in range(N):
            for b1 in (0, 1):
                e0 = e1 = 0
                for a in range(N):
                    if a == b or bid1[(t, a)] != b1: continue
                    for c in range(N):
                        if c in (a, b) or not sigma12[c][t]: continue
                        x = W[t][(a, b, c)] == 1; e0 += sigma12[c][t] * score(0, x); e1 += sigma12[c][t] * score(1, x)
                bid2[(t, b, b1)] = int(e1 > e0)
    val = {}
    for c in range(N):
        for t in range(4):
            sets = {}
            for a in range(N):
                if a == c: continue
                for b in range(N):
                    if b in (a, c): continue
                    h = (bid1[(t, a)], bid2[(t, b, bid1[(t, a)])]); x = W[t][(a, b, c)] == 2
                    e = sets.setdefault(h, [0, 0]); e[0] += score(0, x); e[1] += score(1, x)
            val[(c, t)] = F(sum(max(e) for e in sets.values()), 58 * 57)
    return val
for name, jes, wiz in (("A", [3, 3, 3, 3], [3, 3, 3, 3]), ("B", [12, 0, 0, 0], [0, 4, 4, 4])):
    sig = [[12 if t == c // 13 else 0 for t in range(4)] if c < 52 else (wiz if c < 55 else jes) for c in range(N)]
    val = values(sig)
    print("convention", name)
    for s in range(4):
        row = []
        for r in range(13):
            c = s * 13 + r; own = val[(c, s)]; oth = max(val[(c, t)] for t in range(4) if t != s)
            row.append("%.2f" % float(own - oth))
        print("   dealer holds suit %d, ranks 2..A: own suit minus best other suit = %s" % (s, " ".join(row)))
    print("   Wizard holder:", ["%.4f" % float(val[(52, t)]) for t in range(4)], " Jester holder:", ["%.4f" % float(val[(55, t)]) for t in range(4)])
    # which other suit is the best alternative for a suited dealer under B?
    if name == "B":
        c = 13 + 0  # the 2 of suit 1
        print("   dealer with the 2 of suit 1: value by named suit", ["%.4f" % float(val[(c, t)]) for t in range(4)])
        c = 0
        print("   dealer with the 2 of suit 0: value by named suit", ["%.4f" % float(val[(c, t)]) for t in range(4)])
