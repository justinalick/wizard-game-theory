#!/usr/bin/env python3
"""x1_extremes.py -- X1: exact minimum and maximum of every seat's value over family F
(three players, round 1, Wizard turned up), without a grid.

Steps (all exact):
 1. candidate bidding rules of seats 1, 2 from a tie-free grid scan (1/D, default D = 96);
 2. the closed polygon of each rule in the (w, j) square; the areas must add up to exactly 1,
    which shows no other rule occurs anywhere in F (off tie lines);
 3. cross-check against the referee's committed cells_24.txt (masks, G0, G1, dealer values);
 4. dealer tables per rule; condition (S) (suited dealer prefers his own suit) checked over
    all ordered pairs of rules, so for every profile of F;
 5. for every multiset of four rules: the Wizard condition (W) (suits with w_t > 0 have the
    largest Wizard-holder value u*; the others get w_t = 0) and an exact LP per seat and sense
    over the closed polygons with sum w = sum j = 1;
 6. for every optimal multiset: an exact LP that maximizes the smallest slack eps of all
    posterior tests whose zero line touches the polygon. eps > 0 at the optimum means a
    TIE-FREE profile attains the extreme (attained); eps = 0 means the extreme is only reached
    on a tie line (supremum / infimum over the tie-free region);
 7. writes witnesses (x1_witnesses.txt) as exact (w_t, j_t), for x1_verify.py.

  python3 -I x1_extremes.py [D]
"""
import os, sys, time, itertools
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction as Fr
from math import lcm
import x1_lib as L

t0 = time.process_time()
D = int(sys.argv[1]) if len(sys.argv) > 1 else 96
print("X1, family F, three players. Grid for candidate rules: 1/%d" % D)

# ---------------------------------------------------------------- 1. candidate rules
# integer forms scaled by D: f(w/D, j/D) * D = f0 D + f1 w + f2 j
F1 = [L.form(L.W0[a], L.N0[a]) for a in range(L.NC)]
rules = {}
tiepts = 0
for w in range(D + 1):
    for j in range(D + 1):
        M0 = 0; tie = False
        for a in range(L.NC):
            f = F1[a]; v = f[0] * D + f[1] * w + f[2] * j
            if v > 0: M0 |= 1 << a
            elif v == 0: tie = True
        N1, W1 = L.seat2_counts(M0)
        M1 = [0, 0]
        for h in range(2):
            for b in range(L.NC):
                n = N1[h][b]
                if n[0] * D + n[1] * w + n[2] * j == 0: continue
                f = L.form(W1[h][b], n); v = f[0] * D + f[1] * w + f[2] * j
                if v > 0: M1[h] |= 1 << b
                elif v == 0: tie = True
        if tie:
            tiepts += 1; continue
        rules.setdefault((M0, M1[0], M1[1]), []).append((w, j))
print("grid points: %d, with a tie: %d, distinct rules at tie-free points: %d" % ((D + 1) ** 2, tiepts, len(rules)))

# probability of every information set is positive on the whole square (constant part > 0)
minconst = min(min(Nf[0] for (_, _, _, _, Nf) in L.infosets(k[0])) for k in rules)
print("smallest constant part of an information set's deal count (weight-1 dealer cards): %d (> 0: every set has positive probability everywhere in F)" % minconst)
assert minconst > 0

# ---------------------------------------------------------------- 2. polygons
R = {}
for key in rules:
    P = L.polygon(key)
    U, MD, dties = L.dealer_table(key)
    g1, g2 = L.seat_forms(key)
    R[key] = dict(P=P, A=L.area(P), U=U, MD=MD, dties=dties, g=(g1, g2), UW=U[52], S=sum(U[0:13]), name=L.rname(key))
order = sorted(R, key=lambda k: (R[k]["UW"], R[k]["S"]))
tot = Fr(0)
for k in order:
    r = R[k]
    tot += r["A"]
    print("  rule %-7s area %s = %.6f, %d vertices: %s" % (r["name"], r["A"], float(r["A"]), len(r["P"]),
          "  ".join("(%s, %s)" % p for p in r["P"])))
print("sum of the %d polygon areas: %s -> %s" % (len(R), tot, "they tile the unit square; no other rule occurs in F off the tie lines"
      if tot == 1 else "NOT 1"))
assert tot == 1
for key, pts in rules.items():
    P = R[key]["P"]
    for (w, j) in pts:
        p = (Fr(w, D), Fr(j, D))
        assert all(a * p[0] + b * p[1] <= c for (a, b, c) in L.halfplanes(P)), "grid point outside its polygon"
print("every tie-free grid point lies in the closed polygon of its rule: True")

# ---------------------------------------------------------------- 3. cross-check with the referee's cells_24.txt
cf = os.path.join(HERE, "..", "cells_24.txt")
nchk = nbad = 0
for line in open(cf):
    p = line.split()
    if int(p[10]) + int(p[11]): continue
    w, j = int(p[1]), int(p[2]); key = (int(p[3], 16), int(p[4], 16), int(p[5], 16))
    myk, ties = L.rule_at((Fr(w, 24), Fr(j, 24)))
    r = R.get(myk)
    G0 = sum(x * y for x, y in zip(r["g"][0], (24, w, j))); G1 = sum(x * y for x, y in zip(r["g"][1], (24, w, j)))
    MD = tuple(int(x, 16) for x in p[6:10]); U = [int(x) for x in p[14:]]
    ok = myk == key and ties == 0 and G0 == int(p[12]) and G1 == int(p[13]) and U == r["U"] and MD == tuple(r["MD"])
    nchk += 1; nbad += not ok
print("cross-check with ../cells_24.txt (referee's fam.c, plain enumeration): %d tie-free cells, %d disagree (masks, G0, G1, dealer values and masks)" % (nchk, nbad))
assert nbad == 0

# ---------------------------------------------------------------- 4. dealer conditions
for k in order:
    U = R[k]["U"]
    assert all(U[d] == 20 * L.DEN for d in range(55, 59)), "Jester holder not 20"
    assert U[52] == U[53] == U[54]
    assert all(U[13 + r] == U[26 + r] == U[39 + r] for r in range(13))
print("dealer: Jester holder scores exactly 20 under every rule; Wizards alike; the three other suits alike: True")
print("dealer exact ties (dealer's own bid, any card), per rule: %s" % ", ".join("%s %d" % (R[k]["name"], len(R[k]["dties"])) for k in order))
minS = None
for ka in order:
    for kb in order:
        for rk in range(13):
            m = Fr(R[ka]["U"][rk] - R[kb]["U"][13 + rk], L.DEN)
            if minS is None or m < minS: minS = m
print("condition (S): suited dealer, own suit minus any other suit, smallest over all ordered pairs of rules and ranks: %s = %.6f points (> 0: (S) holds strictly everywhere in F)" % (minS, float(minS)))
assert minS > 0
print("Wizard-holder value per rule (points): %s" % ", ".join("%s %s" % (R[k]["name"], Fr(R[k]["UW"], L.DEN)) for k in order))

# ---------------------------------------------------------------- 5. LPs
def setup(combo):
    """constraints for the multiset combo (tuple of 4 rule keys) under condition (W)"""
    ustar = max(R[k]["UW"] for k in combo)
    A_ub, b_ub = [], []
    for t, k in enumerate(combo):
        for (a, b, c) in L.halfplanes(R[k]["P"]):
            row = [0] * 8; row[t] = a; row[4 + t] = b
            A_ub.append(row); b_ub.append(c)
        if R[k]["UW"] < ustar:
            row = [0] * 8; row[t] = 1
            A_ub.append(row); b_ub.append(0)
    A_eq = [[1, 1, 1, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 1, 1, 1]]
    return ustar, A_ub, b_ub, A_eq, [1, 1]


def seat_obj(combo, s):
    """seat s (0, 1): value = (const + c.x) / DEALS"""
    const = sum(R[k]["g"][s][0] for k in combo)
    c = [R[k]["g"][s][1] for k in combo] + [R[k]["g"][s][2] for k in combo]
    return const, c


def dealer_value(combo, ustar):
    return Fr(sum(R[k]["S"] for k in combo) + 3 * ustar + 80 * L.DEN, 59 * L.DEN)


def touching(combo):
    """posterior tests (suit t, sign*form) whose zero line meets the closed polygon of rule combo[t]"""
    out = []
    for t, k in enumerate(combo):
        P = R[k]["P"]
        for (s, h, c, f, Nf) in L.infosets(k[0]):
            M = k[0] if s == 1 else k[1 + h]
            sg = 1 if (M >> c) & 1 else -1
            vals = [sg * L.ev(f, p) for p in P]
            assert min(vals) >= 0
            if min(vals) == 0:
                out.append((t, tuple(sg * x for x in f), (s, h, c)))
    return out


def eps_lp(combo, objrow=None, objval=None):
    """max eps s.t. feasibility, every touching test >= eps, eps <= 1 (and objective row . x >= objval)"""
    ustar, A_ub, b_ub, A_eq, b_eq = setup(combo)
    A = [r + [0] for r in A_ub]; b = list(b_ub)
    for (t, f, _) in touching(combo):
        row = [0] * 9; row[t] = -f[1]; row[4 + t] = -f[2]; row[8] = 1
        A.append(row); b.append(f[0])
    row = [0] * 9; row[8] = 1; A.append(row); b.append(1)
    if objrow is not None:
        A.append([-x for x in objrow] + [0]); b.append(-objval)
    st, v, x = L.lp_max([0] * 8 + [1], A, b, [r + [0] for r in A_eq], b_eq)
    return st, v, x


combos = list(itertools.combinations_with_replacement(order, 4))
print("\nmultisets of four rules: %d" % len(combos))
feas = []
for combo in combos:
    ustar, A_ub, b_ub, A_eq, b_eq = setup(combo)
    st, v, x = L.lp_max([0] * 8, A_ub, b_ub, A_eq, b_eq)
    if st == "opt": feas.append(combo)
print("feasible under (W) with closed polygons: %d" % len(feas))
tf = {}
for combo in feas:
    st, v, x = eps_lp(combo)
    tf[combo] = (st == "opt" and v > 0)
print("of these, containing a tie-free profile (eps-LP > 0): %d" % sum(tf.values()))

results = []
wit = open(os.path.join(HERE, "x1_witnesses.txt"), "w")
wit.write("# label seat sense value_rational attained | w0 w1 w2 w3 | j0 j1 j2 j3 (exact; a tie-free optimal profile of F)\n")
REF = {  # paper Section 5.3 / theory2 / referee figures
    (0, -1): ("18.656", Fr(1819415, 97527)), (0, 1): ("18.707", Fr(608155, 32509)),
    (1, -1): ("19.446", Fr(1896515, 97527)), (1, 1): ("19.513", Fr(1903090, 97527)),
    (2, -1): ("24.518", Fr(2391190, 97527)), (2, 1): ("24.585", Fr(799220, 32509)),
}
for seat in range(3):
    for sense in (-1, 1):
        label = "seat%d_%s" % (seat + 1, "max" if sense == 1 else "min")
        vals = []
        for combo in feas:
            if seat < 2:
                ustar, A_ub, b_ub, A_eq, b_eq = setup(combo)
                const, c = seat_obj(combo, seat)
                st, v, x = L.lp_max([sense * y for y in c], A_ub, b_ub, A_eq, b_eq)
                val = Fr(const + sense * v, L.DEALS)
            else:
                ustar = max(R[k]["UW"] for k in combo)
                val = dealer_value(combo, ustar)
            vals.append((val, combo))
        vals.sort(key=lambda t: sense * t[0], reverse=True)
        best_closed = vals[0][0]
        # tie-free supremum: best value among multisets that contain a tie-free profile
        best_tf = next(v for v, cmb in vals if tf[cmb])
        opt_combos = [cmb for v, cmb in vals if v == best_tf and tf[cmb]]
        attained = None
        for cmb in opt_combos:
            if seat < 2:
                const, c = seat_obj(cmb, seat)
                objrow = [sense * y for y in c]; objval = sense * (best_tf * L.DEALS - const)
            else:
                objrow = objval = None
            st, v, x = eps_lp(cmb, objrow, objval)
            if st == "opt" and v > 0:
                attained = (cmb, x, v); break
        kind = "attained by a tie-free profile" if attained else ("%s over the tie-free region, not attained without a tie" % ("supremum" if sense == 1 else "infimum"))
        ref = REF[(seat, sense)]
        print("\n%s: %s = %s  [%s]" % (label, best_tf, L.dec(best_tf), kind))
        print("   closed polygons (ties allowed, tied bid resolved as the rule says): %s = %s%s" % (best_closed, L.dec(best_closed),
              "" if best_closed == best_tf else "  (DIFFERS: only on a tie line)"))
        print("   paper/grid figure %s; grid rational %s = %s -> %s" % (ref[0], ref[1], L.dec(ref[1]),
              "SAME" if ref[1] == best_tf else "DIFFERENT by %s = %s" % (best_tf - ref[1], L.dec(best_tf - ref[1], 8))))
        print("   optimal multisets of rules (tie-free): %s" % "; ".join(" + ".join(R[k]["name"] for k in cmb) for cmb in opt_combos))
        if attained:
            cmb, x, e = attained
            print("   witness rules by suit: %s" % " | ".join(R[k]["name"] for k in cmb))
            print("   witness w = (%s), j = (%s); smallest slack of a touching test %s" % (", ".join(map(str, x[:4])), ", ".join(map(str, x[4:8])), e))
            wit.write("%s %d %d %s %s | %s | %s\n" % (label, seat + 1, sense, best_tf, "attained", " ".join(map(str, x[:4])), " ".join(map(str, x[4:8]))))
        results.append((label, best_tf, attained is not None))
wit.close()
print("\nCPU seconds: %.1f" % (time.process_time() - t0))
