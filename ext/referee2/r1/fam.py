#!/usr/bin/env python3
"""fam.py -- referee2/r1: three players, family F (REPORT.md Section 3), from the
cells written by fam.c. Exact integers / fractions throughout.

  python3 -I fam.py 12     everything for the grid of twelfths (+ writes famcheck_list.txt)
  python3 -I fam.py 24     counts and ranges for the grid of twenty-fourths

A profile of F on the grid: Jester weights a = (a_0..a_3), Wizard weights b = (b_0..b_3),
each summing to D. Suit t uses cell (w, j) = (b_t, a_t).  [Lemma A]
Equilibrium test [Proposition B]:
  (W) every suit with b_t > 0 has the largest Wizard-holder value U_W(cell_t);
  (S) for every suit t, rank r and other suit s:  U_own(cell_t, r) >= U_oth(cell_s, r);
  (J) the Jester holder's value is the same in every cell (it is 20).
Lemma A and Proposition B are NOT taken on trust: fam_full.py rebuilds a list of
these profiles as full 59-card profiles and runs the general verifier on them.
"""
import sys, os, re, itertools, random
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
T2 = os.path.join(HERE, "..", "..", "theory2")
D = int(sys.argv[1]) if len(sys.argv) > 1 else 12
RK = "23456789TJQKA"
DEN = 58 * 57            # denominator of dealer values
DEALS = 59 * 58 * 57
WIZ = 7 << 52
bad = 0


def check(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("  DISCREPANCY: " + msg)
    return cond


def dec(v, k=6):
    q = (abs(v).numerator * 10 ** k * 2 + v.denominator) // (2 * v.denominator)
    return ("-" if v < 0 and q else "") + "%d.%0*d" % (q // 10 ** k, k, q % 10 ** k)


# ---------------------------------------------------------------- cells
cells = {}
for line in open(os.path.join(HERE, "cells_%d.txt" % D)):
    p = line.split()
    assert p[0] == "C" and len(p) == 14 + 59
    w, j = int(p[1]), int(p[2])
    cells[(w, j)] = dict(M0=int(p[3], 16), M1=(int(p[4], 16), int(p[5], 16)), MD=tuple(int(x, 16) for x in p[6:10]),
                         ties_o=int(p[10]), ties_d=int(p[11]), G0=int(p[12]), G1=int(p[13]),
                         U=[int(x) for x in p[14:]])
assert len(cells) == (D + 1) ** 2


def thr(mask):
    """lowest spade rank in a bid mask; checks the mask is {spades >= thr} + Wizards"""
    rk = [r for r in range(13) if (mask >> r) & 1]
    ok = bool(rk) and rk == list(range(rk[0], 13)) and mask == (sum(1 << r for r in rk) | WIZ)
    return (RK[rk[0]] if rk else "-"), ok


print("== n = 3, family F, grid denominator D = %d: %d cells ==" % (D, len(cells)))
# sanity of every cell
for (w, j), c in cells.items():
    U = c["U"]
    check(all(U[d] == 20 * DEN for d in range(55, 59)), "cell %s: Jester holder's value is not exactly 20" % ((w, j),))
    check(U[52] == U[53] == U[54], "cell %s: Wizards differ" % ((w, j),))
    check(all(U[13 + r] == U[26 + r] == U[39 + r] for r in range(13)), "cell %s: other suits not symmetric" % ((w, j),))
    c["UW"] = U[52]
    c["own"] = U[0:13]
    c["oth"] = U[13:26]
    c["ties"] = c["ties_o"] + c["ties_d"]
    t0, ok0 = thr(c["M0"]); t1, ok1 = thr(c["M1"][0]); t2, ok2 = thr(c["M1"][1])
    check(ok0 and ok1 and ok2, "cell %s: a non-dealer mask is not 'trumps from a threshold, plus Wizards'" % ((w, j),))
    c["rule"] = (c["M0"], c["M1"][0], c["M1"][1])
    c["desc"] = (t0, t1, t2)

# ---------------------------------------------------------------- bidding rules (Section 3.2)
rules = {}
order = []
for w in range(D + 1):
    for j in range(D + 1):
        k = cells[(w, j)]["rule"]
        if k not in rules:
            rules[k] = []
            order.append(k)
        rules[k].append((w, j))
print("distinct bidding rules of seats 1 and 2: %d" % len(rules))
print("  id | seat 1 from | seat 2 after pass / after bid | Wizard-holder value(s) | first cell (w,j)/D | cells | cells with a tie")
for i, k in enumerate(order):
    cs = rules[k]
    d = cells[cs[0]]["desc"]
    vals = sorted({cells[c]["UW"] for c in cs})
    print("  %2d | %s | %s / %s | %s | %s | %d | %d" % (i, d[0], d[1], d[2],
          ", ".join("%s = %s" % (Fr(v, DEN), dec(Fr(v, DEN))) for v in vals), cs[0], len(cs), sum(1 for c in cs if cells[c]["ties"])))
    check(len(vals) == 1, "rule %d: Wizard-holder value not constant on the rule" % i)

if D == 12:
    g = open(os.path.join(T2, "grid_n3_D12.txt")).read()
    # their rule table
    theirs = {}
    for m in re.finditer(r"^\s+(\d+) \| (\S) \| (\S) / (\S) \| (\S+) = (\S+) \| \((\d+),(\d+)\) \| (\d+) \| (\d+)$", g, re.M):
        theirs[int(m.group(1))] = dict(d=(m.group(2), m.group(3), m.group(4)), dec=m.group(5), val=Fr(m.group(6)),
                                       ex=(int(m.group(7)), int(m.group(8))), n=int(m.group(9)), ties=int(m.group(10)))
    their_map = {}
    for m in re.finditer(r"^\s+w=\s*(\d+):((?:\s+\d+){13})$", g, re.M):
        for j, x in enumerate(m.group(2).split()):
            their_map[(int(m.group(1)), j)] = int(x)
    check(len(theirs) == 10 and len(their_map) == 169, "could not parse grid_n3_D12.txt (rules %d, map %d)" % (len(theirs), len(their_map)))
    check(len(rules) == 10, "number of rules: theirs 10, mine %d" % len(rules))
    nmap = 0
    for i, k in enumerate(order):
        ids = {their_map[c] for c in rules[k]}
        check(len(ids) == 1, "my rule %d is split over their ids %s" % (i, ids))
        tid = ids.pop()
        t = theirs[tid]
        mined = cells[rules[k][0]]
        check(t["d"] == mined["desc"], "rule %d thresholds: theirs %s mine %s" % (tid, t["d"], mined["desc"]))
        check(t["val"] == Fr(mined["UW"], DEN), "rule %d Wizard value: theirs %s mine %s" % (tid, t["val"], Fr(mined["UW"], DEN)))
        check(t["dec"] == dec(Fr(mined["UW"], DEN)), "rule %d Wizard value decimal" % tid)
        check(t["n"] == len(rules[k]), "rule %d cell count: theirs %d mine %d" % (tid, t["n"], len(rules[k])))
        check(t["ties"] == sum(1 for c in rules[k] if cells[c]["ties"]), "rule %d tie cells" % tid)
        check(cells[t["ex"]]["rule"] == k, "rule %d: their example cell %s has another rule in my computation" % (tid, t["ex"]))
        nmap += len(rules[k])
    print("grid_n3_D12.txt: rule table (10 rules: thresholds, Wizard-holder value as fraction and decimal, cell counts, tie counts) and the 13 x 13 rule map (%d cells) compared: %s"
          % (nmap, "IDENTICAL" if bad == 0 else "SEE DISCREPANCIES"))
    # REPORT.md Section 3.2 table (transcribed): seat 1, seat 2 pass/bid, value, example (w, j) as fractions
    T32 = [("9", "8", "K", "45140/1653", (0, 0)), ("8", "8", "K", "45130/1653", (0, Fr(1, 12))), ("8", "7", "K", "45130/1653", (Fr(1, 4), Fr(1, 4))),
           ("8", "6", "K", "45130/1653", (Fr(1, 12), Fr(2, 3))), ("7", "6", "K", "15040/551", (0, 1)), ("9", "8", "A", "15070/551", (Fr(1, 3), 0)),
           ("9", "7", "A", "15070/551", (Fr(7, 12), Fr(1, 2))), ("9", "9", "A", "15070/551", (Fr(2, 3), 0)), ("T", "9", "A", "45200/1653", (1, 0)),
           ("8", "7", "A", "2380/87", (1, Fr(5, 6)))]
    DEC32 = ["27.307925", "27.301875", "27.301875", "27.301875", "27.295826", "27.350272", "27.350272", "27.350272", "27.344223", "27.356322"]
    seen = set()
    for (s1, s2a, s2b, val, (w, j)), dd in zip(T32, DEC32):
        c = cells[(int(w * 12), int(j * 12))]
        check(c["desc"] == (s1, s2a, s2b), "Section 3.2 row with example (%s,%s): thresholds report %s, mine %s" % (w, j, (s1, s2a, s2b), c["desc"]))
        check(Fr(val) == Fr(c["UW"], DEN) and dd == dec(Fr(c["UW"], DEN)), "Section 3.2 row (%s,%s): Wizard value report %s, mine %s" % (w, j, val, Fr(c["UW"], DEN)))
        seen.add(c["rule"])
    check(len(seen) == 10, "Section 3.2: the ten example cells do not have ten different rules")
    print("REPORT.md Section 3.2 table: 10 rows (thresholds, Wizard-holder value, example cell) compared")

# ---------------------------------------------------------------- condition (S)
best = None
for r in range(13):
    a = min(cells, key=lambda c: (cells[c]["own"][r], c))
    b = max(cells, key=lambda c: (cells[c]["oth"][r], (-c[0], -c[1])))
    gap = cells[a]["own"][r] - cells[b]["oth"][r]
    if best is None or gap < best[0]:
        best = (gap, r, a, b)
gmin = Fr(best[0], DEN)
print("smallest (own suit) - (other suit) value of a suited dealer over all pairs of cells: %s = %s points (rank %s; own suit's cell (w,j) = %s, other suit's cell %s)"
      % (gmin, dec(gmin), RK[best[1]], best[2], best[3]))
argmins = [(RK[r], a, b) for r in range(13) for a in cells for b in cells if cells[a]["own"][r] - cells[b]["oth"][r] == best[0]] if D == 12 else []
if D == 12:
    print("  attained at %d (rank, own cell, other cell) triples: %s%s" % (len(argmins), argmins[:6], " ..." if len(argmins) > 6 else ""))
    check(gmin == Fr(5, 29), "smallest own - other gap: report 5/29, mine %s" % gmin)
    check(("2", (9, 0), (0, 0)) in argmins, "report's location (rank 2, own cell (9,0), other cell (0,0)) is not an argmin")
S_always = best[0] > 0
print("condition (S) holds strictly for every pair of cells: %s" % S_always)

# ---------------------------------------------------------------- profiles on the grid
comps = [c for c in itertools.product(range(D + 1), repeat=4) if sum(c) == D]
PERMS = list(itertools.permutations(range(4)))


def canon(a, b):
    return min(tuple((b[p[t]], a[p[t]]) for t in range(4)) for p in PERMS)


def is_eq(a, b):
    uw = [cells[(b[t], a[t])]["UW"] for t in range(4)]
    m = max(uw)
    if any(b[t] > 0 and uw[t] != m for t in range(4)):
        return False
    if not S_always:
        for t in range(4):
            for s in range(4):
                if s != t and any(cells[(b[t], a[t])]["own"][r] < cells[(b[s], a[s])]["oth"][r] for r in range(13)):
                    return False
    return True


def values(a, b):
    cs = [cells[(b[t], a[t])] for t in range(4)]
    v1 = Fr(sum(c["G0"] for c in cs), D * DEALS)
    v2 = Fr(sum(c["G1"] for c in cs), D * DEALS)
    v3 = Fr(sum(D * sum(c["own"]) + 3 * b[t] * c["UW"] + 4 * a[t] * 20 * DEN for t, c in enumerate(cs)), D * 59 * DEN)
    return (v1, v2, v3)


UW = {k: c["UW"] for k, c in cells.items()}
eqs = []
neq_tie = 0
for b in comps:
    for a in comps:
        u0, u1, u2, u3 = UW[(b[0], a[0])], UW[(b[1], a[1])], UW[(b[2], a[2])], UW[(b[3], a[3])]
        m = max(u0, u1, u2, u3)
        if (b[0] and u0 != m) or (b[1] and u1 != m) or (b[2] and u2 != m) or (b[3] and u3 != m):
            continue
        if not S_always and not is_eq(a, b):
            continue
        eqs.append((a, b))
print("profiles on the grid: %d;  exact equilibria: %d" % (len(comps) ** 2, len(eqs)))
classes = {canon(a, b) for a, b in eqs}
tie_eqs = [(a, b) for a, b in eqs if any(cells[(b[t], a[t])]["ties"] for t in range(4))]
print("  up to renaming suits: %d;  with an exact 3/7 tie at some information set of positive probability: %d" % (len(classes), len(tie_eqs)))
if tie_eqs:
    tc = sorted({(b[t], a[t]) for a, b in tie_eqs for t in range(4) if cells[(b[t], a[t])]["ties"]})
    print("  cells (w,j)/D with a tie that occur in equilibria: %s" % tc)
    alltie = sorted(k for k, c in cells.items() if c["ties"])
    print("  all cells with a tie: %s" % alltie)
vals = {}
for a, b in eqs:
    vals.setdefault(values(a, b), []).append((a, b))
print("  distinct seat-value vectors among the equilibria: %d" % len(vals))
A = ((D // 4,) * 4, (D // 4,) * 4)
vA = values(*A)
rng_rows = []
for i in range(3):
    lo = min(v[i] for v in vals); hi = max(v[i] for v in vals)
    nlo = sum(len(p) for v, p in vals.items() if v[i] == lo); nhi = sum(len(p) for v, p in vals.items() if v[i] == hi)
    exlo = min(p for v, ps in vals.items() if v[i] == lo for p in ps); exhi = min(p for v, ps in vals.items() if v[i] == hi for p in ps)
    ndist = len({v[i] for v in vals})
    rng_rows.append((lo, hi, nlo, nhi, exlo, exhi, ndist))
    print("  seat %d: min %s = %s (attained by %d equilibria, e.g. J=%s W=%s);  max %s = %s (%d equilibria, e.g. J=%s W=%s);  width %s = %s; distinct values %d"
          % (i + 1, lo, dec(lo), nlo, exlo[0], exlo[1], hi, dec(hi), nhi, exhi[0], exhi[1], hi - lo, dec(hi - lo), ndist))

# claimed ranges (REPORT.md Section 3.3 / task2_ranges.txt), Wizard turned up
CL = [("1819415/97527", "608155/32509"), ("1896515/97527", "1903090/97527"), ("2391190/97527", "799020/32509")]
for i in range(3):
    check(rng_rows[i][0] == Fr(CL[i][0]), "seat %d minimum: report %s, mine %s" % (i + 1, CL[i][0], rng_rows[i][0]))
    check(rng_rows[i][1] == Fr(CL[i][1]), "seat %d maximum: report %s, mine %s" % (i + 1, CL[i][1], rng_rows[i][1]))
print("  claimed minima and maxima (REPORT.md Section 3.3): %s" % ("IDENTICAL" if all(rng_rows[i][0] == Fr(CL[i][0]) and rng_rows[i][1] == Fr(CL[i][1]) for i in range(3)) else "DIFFERENT"))

if D == 12:
    check(len(eqs) == 20769, "equilibria in twelfths: report 20,769, mine %d" % len(eqs))
    check(len(classes) == 972, "classes in twelfths: report 972, mine %d" % len(classes))
    check(len(vals) == 163, "distinct value vectors: report 163, mine %d" % len(vals))
    check(len(tie_eqs) == 0, "ties: report 0, mine %d" % len(tie_eqs))
    check(vA == (Fr("1819415/97527"), Fr("1896515/97527"), Fr("2396510/97527")), "convention A from cells: %s" % (vA,))
    # task2_ranges.txt: counts at min / max, distinct values, all-deal numbers
    tr = open(os.path.join(T2, "task2_ranges.txt")).read()
    m = re.findall(r"distinct values of this seat on the grid: (\d+);\s+equilibria at the minimum: (\d+), at the maximum: (\d+)", tr)
    for i in range(3):
        check((int(m[i][0]), int(m[i][1]), int(m[i][2])) == (rng_rows[i][6], rng_rows[i][2], rng_rows[i][3]),
              "task2_ranges.txt seat %d (distinct, at min, at max): theirs %s, mine %s" % (i + 1, m[i], (rng_rows[i][6], rng_rows[i][2], rng_rows[i][3])))
    # all-deal figures: A's all-deal value (repository file, not recomputed by theory2) + 4/60 of the difference
    Aall = [Fr("4127099/292581"), Fr("5315521/292581"), Fr("5664632/292581")]
    CLALL = [("4127099/292581", "4128109/292581"), ("5315521/292581", "5316836/292581"), ("1887856/97527", "5664742/292581")]
    for i in range(3):
        lo = Aall[i] + Fr(4, 60) * (rng_rows[i][0] - vA[i]); hi = Aall[i] + Fr(4, 60) * (rng_rows[i][1] - vA[i])
        check((lo, hi) == (Fr(CLALL[i][0]), Fr(CLALL[i][1])), "all-deal range seat %d: report %s, arithmetic gives %s, %s" % (i + 1, CLALL[i], lo, hi))
    print("  all-deal columns of the range table: arithmetic (A's all-deal value from r1exact/seat_values.csv + 4/60 of the difference) reproduced")
    # sentences below the range table
    for i in (0, 1):
        check(rng_rows[i][2] == 1 and vals and [p for v, ps in vals.items() if v[i] == rng_rows[i][0] for p in ps] == [A],
              "seat %d: A is not the unique minimizer" % (i + 1))
    mx = sorted(p for v, ps in vals.items() if v[0] == rng_rows[0][1] for p in ps)
    one_one = sorted(((tuple(D if t == s else 0 for t in range(4)), tuple(D if t == u else 0 for t in range(4))) for s in range(4) for u in range(4) if u != s))
    check(mx == one_one, "maximizers of seat 1 are not exactly 'Jester holder one suit, Wizard holder one other suit'")
    mx2 = sorted(p for v, ps in vals.items() if v[1] == rng_rows[1][1] for p in ps)
    check(mx2 == one_one, "maximizers of seat 2 differ from those of seat 1")
    mn3 = sorted(p for v, ps in vals.items() if v[2] == rng_rows[2][0] for p in ps)
    print("  dealer's minimum is attained by %d equilibria; %d of them are 'Jester holder one suit, Wizard holder one other suit'; examples of the others: %s"
          % (len(mn3), sum(1 for p in mn3 if p in one_one), [p for p in mn3 if p not in one_one][:3]))
    mx3 = sorted(p for v, ps in vals.items() if v[2] == rng_rows[2][1] for p in ps)
    print("  dealer's maximum is attained by: %s;  exceeds A by %s = %s" % (mx3, rng_rows[2][1] - vA[2], dec(rng_rows[2][1] - vA[2])))
    check(((1, 1, 1, 9), (0, 0, 0, 12)) in mx3, "dealer's maximum is not at J=(1,1,1,9) W=(0,0,0,12)")
    check(dec(rng_rows[2][1] - vA[2]) == "0.005639", "dealer max exceeds A by: report 0.005639, mine %s" % dec(rng_rows[2][1] - vA[2]))

    # ------------------------------------------------------------ subset conventions
    subsets = [s for k in range(1, 5) for s in itertools.combinations(range(4), k)]
    def even(s): return tuple(D // len(s) if t in s else 0 for t in range(4))
    sub = [(even(sa), even(sb)) for sa in subsets for sb in subsets]
    sub_eq = [p for p in sub if is_eq(*p)]
    sub_classes = {canon(*p) for p in sub}
    sub_eq_classes = {canon(*p) for p in sub_eq}
    print("subset conventions (Jester rule and Wizard rule each even on a subset of suits): %d, %d up to renaming suits; exact equilibria: %d, %d up to renaming suits"
          % (len(sub), len(sub_classes), len(sub_eq), len(sub_eq_classes)))
    check((len(sub), len(sub_classes), len(sub_eq), len(sub_eq_classes)) == (225, 26, 113, 14), "subset conventions: report 225 / 26 / 113 / 14")
    # the 14 rows of REPORT.md Section 3.3 (suits: 0 spades, 1 hearts, 2 diamonds, 3 clubs)
    ROWS = [((0, 1, 2, 3), (0, 1, 2, 3), "18.655501", "19.446051", "24.572785", "8888"),
            ((0, 1, 2, 3), (1, 2, 3), "18.661960", "19.463892", "24.564941", "8999"),
            ((0, 1, 2, 3), (2, 3), "18.668574", "19.465789", "24.568376", "8899"),
            ((0, 1, 2, 3), (3,), "18.675187", "19.467686", "24.571811", "8889"),
            ((1, 2, 3), (0,), "18.692055", "19.489065", "24.542588", "T888"),
            ((1, 2, 3), (0, 3), "18.674213", "19.471804", "24.568376", "9889"),
            ((1, 2, 3), (2, 3), "18.664780", "19.467259", "24.564582", "9899"),
            ((1, 2, 3), (3,), "18.674213", "19.472163", "24.568017", "9889"),
            ((2, 3), (0, 1), "18.685492", "19.483835", "24.568376", "9988"),
            ((2, 3), (1,), "18.693900", "19.496550", "24.538794", "9T88"),
            ((2, 3), (3,), "18.670419", "19.473633", "24.564223", "9989"),
            ((3,), (0, 1, 2), "18.698873", "19.500395", "24.548176", "9997"),
            ((3,), (1, 2), "18.698873", "19.500754", "24.547818", "9997"),
            ((3,), (2,), "18.707281", "19.513468", "24.518236", "99T7")]
    row_classes = set()
    print("the 14 rows of REPORT.md Section 3.3:")
    for sa, sb, d1, d2, d3, th in ROWS:
        a, b = even(sa), even(sb)
        v = values(a, b)
        myth = "".join(cells[(b[t], a[t])]["desc"][0] for t in range(4))
        ok = is_eq(a, b) and (dec(v[0]), dec(v[1]), dec(v[2])) == (d1, d2, d3) and myth == th
        check(ok, "row J=%s W=%s: equilibrium %s, values mine %s report %s, thresholds mine %s report %s"
              % (sa, sb, is_eq(a, b), (dec(v[0]), dec(v[1]), dec(v[2])), (d1, d2, d3), myth, th))
        row_classes.add(canon(a, b))
        print("  J on %-12s W on %-12s equilibrium %s  values %s %s %s = %s %s %s  seat-1 thresholds %s : %s"
              % (sa, sb, is_eq(a, b), v[0], v[1], v[2], dec(v[0]), dec(v[1]), dec(v[2]), myth, "AS REPORTED" if ok else "DIFFERENT"))
    check(row_classes == sub_eq_classes, "the 14 rows are not one representative of each of my %d equilibrium classes" % len(sub_eq_classes))
    # grid_n3_D12.txt "subset pair" lines: exact fractions
    nsp = 0
    for m in re.finditer(r"subset pair J=\((\d+),(\d+),(\d+),(\d+)\)/12 W=\((\d+),(\d+),(\d+),(\d+)\)/12: seat values \S+ \S+ \S+\s+exact (\S+) (\S+) (\S+)\s+seat-1 thresholds (\S+)", g):
        q = m.groups()
        a = tuple(int(x) for x in q[0:4]); b = tuple(int(x) for x in q[4:8])
        v = values(a, b)
        myth = "".join(cells[(b[t], a[t])]["desc"][0] for t in range(4))
        check(is_eq(a, b) and v == (Fr(q[8]), Fr(q[9]), Fr(q[10])) and myth == q[11],
              "grid file subset pair J=%s W=%s: theirs %s, mine %s (equilibrium %s)" % (a, b, q[8:11], v, is_eq(a, b)))
        nsp += 1
    check(nsp == 14, "expected 14 'subset pair' lines in grid_n3_D12.txt, found %d" % nsp)
    print("  grid_n3_D12.txt: %d 'subset pair' lines compared as exact fractions" % nsp)

    # ------------------------------------------------------------ list for the full-profile check
    rnd = random.Random(31415926)
    lst = [("subset", p) for p in sub]
    lst += [("extreme", A), ("extreme", ((0, 0, 0, 12), (0, 0, 12, 0))), ("extreme", ((1, 1, 1, 9), (0, 0, 0, 12)))]
    allp = [(a, b) for a in comps for b in comps]
    lst += [("random", p) for p in rnd.sample(allp, 150)]
    lst += [("random equilibrium", p) for p in rnd.sample(eqs, 150)]
    with open(os.path.join(HERE, "famcheck_list.txt"), "w") as f:
        for kind, (a, b) in lst:
            v = values(a, b)
            f.write("%s|%s|%s|%d|%s|%s|%s|%d\n" % (kind, " ".join(map(str, a)), " ".join(map(str, b)), int(is_eq(a, b)), v[0], v[1], v[2],
                                                 sum(cells[(b[t], a[t])]["ties"] for t in range(4))))
    print("famcheck_list.txt written: %d profiles for the full-profile check (fam_full.py)" % len(lst))

print("\nTOTAL DISCREPANCIES: %d" % bad)
sys.exit(1 if bad else 0)
