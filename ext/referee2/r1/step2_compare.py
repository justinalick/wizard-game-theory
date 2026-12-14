#!/usr/bin/env python3
"""step2_compare.py -- compares my exact results for the 12 profiles (out/*.json,
written by judge.py from my own count tables) with
  (a) ext/theory2/task1_summary.txt   verdict, margin, ties, gain, exact seat values
  (b) REPORT.md Section 2.3           every fraction and every 6-digit decimal, the
                                      difference rows, the "all deals" rows (x 4/60),
                                      the margins table
  (c) REPORT.md Section 2.2           the verbal conventions and the table of thresholds
                                      and Wizard-holder values (transcribed below)
Everything is compared as exact fractions; decimals are compared after exact rounding.
"""
import json, re, sys, os
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
T2 = os.path.join(HERE, "..", "..", "theory2")
sys.path.insert(0, HERE)
import judge

RANKN = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "Jack", "Queen", "King", "Ace"]
CONV = {3: ["A", "B", "C"], 4: ["A", "B_even", "B_to0"], 5: ["A", "B_even", "B_to0"], 6: ["A", "B_even", "B_to0"]}
REPNAME = {"A": "A", "B": "B", "C": "C", "B_even": "B", "B_to0": "B'"}
bad = 0


def dec(v, k=6):
    """exact rounding of a Fraction to k decimals, half away from zero, as a signed string"""
    s = -1 if v < 0 else 1
    a = abs(v)
    q = (a.numerator * 10 ** k * 2 + a.denominator) // (2 * a.denominator)
    return ("-" if s < 0 and q else "") + "%d.%0*d" % (q // 10 ** k, k, q % 10 ** k)


def check(cond, msg):
    global bad
    if not cond:
        bad += 1
        print("  DISCREPANCY: " + msg)
    return cond


mine = {}
for n in (3, 4, 5, 6):
    for c in CONV[n]:
        mine[(n, c)] = json.load(open(os.path.join(HERE, "out", "n%d_%s.json" % (n, c))))

# ------------------------------------------------------------------ (a)
print("== (a) task1_summary.txt ==")
txt = open(os.path.join(T2, "task1_summary.txt")).read()
blocks = re.split(r"=+\n", txt)
cnt = 0
for b in blocks:
    m = re.match(r"n = (\d) players", b)
    if not m:
        continue
    n = int(m.group(1))
    for cm in re.finditer(r"  convention (\S+)\s+(EQUILIBRIUM \(exact\)|NOT[^|]*?)\s*\| smallest \|posterior - 3/7\| = (\S+) = \S+ \| exact ties: (\d+) \| dealer's largest gain: (\S+)\n\s+seat values \(exact\):\s+(.*)\n", b):
        conv, verdict, margin, ties, gain, vals = cm.groups()
        r = mine[(n, conv)]
        theirs = [Fr(x) for x in vals.split()]
        ours = [Fr(x) for x in r["values"]]
        ok = check(r["equilibrium"] == verdict.startswith("EQUILIBRIUM"), "n=%d %s verdict: theirs %s, mine %s" % (n, conv, verdict, r["equilibrium"]))
        ok &= check(Fr(margin) == Fr(r["min_margin"]), "n=%d %s margin: theirs %s, mine %s" % (n, conv, margin, r["min_margin"]))
        ok &= check(int(ties) == len(r["ties"]), "n=%d %s ties: theirs %s, mine %d" % (n, conv, ties, len(r["ties"])))
        ok &= check(Fr(gain) == Fr(r["dealer_largest_gain"]), "n=%d %s gain: theirs %s, mine %s" % (n, conv, gain, r["dealer_largest_gain"]))
        ok &= check(theirs == ours, "n=%d %s seat values: theirs %s, mine %s" % (n, conv, vals.split(), r["values"]))
        cnt += 1
        print("  n=%d %-7s verdict, margin %s, ties %s, gain %s, %d exact seat values: %s" % (n, conv, margin, ties, gain, len(ours), "IDENTICAL" if ok else "DIFFERENT"))
    # difference lines
    for dm in re.finditer(r"  convention (\S+)\s+EQ.*\n.*\n.*\n\s+minus convention A, Wizard turned up \(exact\):\s+(.*)\n", b):
        conv, vals = dm.groups()
        theirs = [Fr(x) for x in vals.split()]
        ours = [Fr(x) - Fr(y) for x, y in zip(mine[(n, conv)]["values"], mine[(n, "A")]["values"])]
        check(theirs == ours, "n=%d %s minus A exact: theirs %s mine %s" % (n, conv, theirs, ours))
check(cnt == 12, "expected 12 convention blocks in task1_summary.txt, parsed %d" % cnt)
print("  profiles compared: %d" % cnt)

# ------------------------------------------------------------------ (b)
print("== (b) REPORT.md Section 2.3 ==")
rep = open(os.path.join(T2, "REPORT.md")).read()
sec23 = rep[rep.index("### 2.3 Seat values"):rep.index("### 2.4")]
names = {3: "Three", 4: "Four", 5: "Five", 6: "Six"}
nfrac = ndec = 0
for n in (3, 4, 5, 6):
    start = sec23.index("**%s players**" % names[n])
    nxt = [sec23.index("**%s players**" % names[k]) for k in (4, 5, 6) if k > n] + [sec23.index("Margins of the verification")]
    tab = sec23[start:min(nxt)]
    rows = {}
    for line in tab.splitlines():
        if line.startswith("|") and not line.startswith("| ---") and not line.startswith("| Conv."):
            cells = [x.strip() for x in line.strip().strip("|").split("|")]
            rows[cells[0]] = cells[1:]
    for conv in CONV[n]:
        rn = REPNAME[conv]
        cells = rows[rn]
        ours = [Fr(x) for x in mine[(n, conv)]["values"]]
        check(len(cells) == n, "n=%d %s: %d cells" % (n, rn, len(cells)))
        for i, cell in enumerate(cells):
            f, d = [x.strip() for x in cell.split("=")]
            nfrac += 1; ndec += 1
            check(Fr(f) == ours[i], "n=%d conv %s seat %d fraction: report %s, mine %s" % (n, rn, i + 1, f, ours[i]))
            check(d == dec(ours[i]), "n=%d conv %s seat %d decimal: report %s, mine %s" % (n, rn, i + 1, d, dec(ours[i])))
    for conv in CONV[n][1:]:
        rn = REPNAME[conv]
        diff = [Fr(x) - Fr(y) for x, y in zip(mine[(n, conv)]["values"], mine[(n, "A")]["values"])]
        for label, scale in (("%s - A" % rn, Fr(1)), ("%s - A, all deals" % rn, Fr(4, 60))):
            if label not in rows:
                # the report gives the all-deal row for C only in task1_summary
                print("  (no row '%s' in the report's table for n=%d)" % (label, n))
                continue
            for i, cell in enumerate(rows[label]):
                ndec += 1
                mined = dec(diff[i] * scale)
                mined = mined if mined.startswith("-") else "+" + mined
                check(cell == mined, "n=%d row '%s' seat %d: report %s, mine %s" % (n, label, i + 1, cell, mined))
print("  seat-value fractions compared: %d, decimals compared (values and difference rows): %d" % (nfrac, ndec))

# margins table
mt = sec23[sec23.index("Margins of the verification"):]
nm = 0
for line in mt.splitlines():
    m = re.match(r"\| (\d) \| (.*?) \| (.*?) \| (\d+) \| (\d+) \| (.*?) \|", line)
    if not m:
        continue
    n = int(m.group(1))
    convs = [x.strip() for x in m.group(2).split(" / ")]
    margins = [x.strip() for x in m.group(3).split(" / ")]
    sets = [x.strip() for x in m.group(6).split(" / ")]
    for k, conv in enumerate(CONV[n]):
        r = mine[(n, conv)]
        check(convs[k] == REPNAME[conv], "margins table: convention order")
        f, d = [x.strip() for x in margins[k].split("=")]
        check(Fr(f) == Fr(r["min_margin"]), "n=%d %s margin: report %s, mine %s" % (n, conv, f, r["min_margin"]))
        check(d == dec(Fr(r["min_margin"])), "n=%d %s margin decimal: report %s, mine %s" % (n, conv, d, dec(Fr(r["min_margin"]))))
        a, bb = [int(x) for x in sets[k].split("+")]
        check((a, bb) == (r["onpath_others"], r["onpath_dealer"]), "n=%d %s information sets: report %d + %d, mine %d + %d" % (n, conv, a, bb, r["onpath_others"], r["onpath_dealer"]))
        check(int(m.group(4)) == len(r["ties"]), "n=%d %s ties" % (n, conv))
        check(Fr(m.group(5)) == Fr(r["dealer_largest_gain"]), "n=%d %s dealer gain" % (n, conv))
        nm += 1
print("  margins table: %d entries compared (margin fraction and decimal, ties, dealer gain, information-set counts)" % nm)
# indifferent types sentence
ind = {(n, c): mine[(n, c)]["dealer_types_indifferent_to_outside_suit"] for (n, c) in mine}
print("  dealer cards indifferent to a suit outside their rule: " + ", ".join("n=%d %s: %d" % (n, REPNAME[c], ind[(n, c)]) for (n, c) in sorted(ind)))
check([ind[(n, "B_even")] for n in (4, 5, 6)] == [4, 4, 4] and ind[(3, "B")] == 4, "B: four Jester types indifferent")
check([ind[(n, "B_to0")] for n in (4, 5, 6)] == [13, 19, 22], "B': 13, 19, 22 indifferent types")

# ------------------------------------------------------------------ (c)
print("== (c) REPORT.md Section 2.2: conventions in words, thresholds, Wizard-holder values ==")
# transcription of the report's table: (own-suit ranks of spades, own-suit ranks of the other suits,
#  seat-1 threshold after spades, after the others, Wizard value spades, another suit)
ALL = list(range(13))
def ge(r): return [x for x in ALL if x >= RANKN.index(r)]
CLAIM = {
    (3, "A"): (ALL, ALL, "8", "8", "27.3019", "27.3019"),
    (3, "B"): (ALL, ALL, "7", "9", "27.2958", "27.3503"),
    (3, "C"): (ALL, ALL, None, None, None, None),  # handled separately
    (4, "A"): (ge("4"), ge("4"), "9", "9", "26.1814", "26.1814"),
    (4, "B_even"): (ALL, ge("4"), "8", "10", "26.0156", "26.1702"),
    (4, "B_to0"): (ALL, ge("5"), "6", "Jack", "25.9463", "26.1878"),
    (5, "A"): (ge("5"), ge("5"), "10", "10", "25.0816", "25.0816"),
    (5, "B_even"): (ge("4"), ge("6"), "9", "Jack", "24.9220", "25.0933"),
    (5, "B_to0"): ([x for x in ALL if RANKN[x] not in ("9", "10")], ge("7"), "7", "Queen", "24.7305", "25.0599"),
    (6, "A"): (ge("6"), ge("6"), "Jack", "Jack", "24.1056", "24.1056"),
    (6, "B_even"): (ge("5"), ge("7"), "10", "Queen", "23.9568", "24.0688"),
    (6, "B_to0"): ([RANKN.index(x) for x in ("2", "3", "4", "5", "6", "7", "King", "Ace")], ge("8"), "8", "Queen", "23.6046", "24.0381"),
}
for n in (3, 4, 5, 6):
    for conv in CONV[n]:
        nn, D, X, M = judge.load_profile(os.path.join(T2, "prof_n%d_%s.txt" % (n, conv)))
        r = mine[(n, conv)]
        U = [[Fr(x) for x in row] for row in r["U"]]
        # --- dealer rule in words
        J = [tuple(Fr(X[c][t], D) for t in range(4)) for c in range(55, 59)]
        W = [tuple(Fr(X[c][t], D) for t in range(4)) for c in range(52, 55)]
        check(len(set(J)) == 1 and len(set(W)) == 1, "n=%d %s: Jesters or Wizards do not all use the same rule" % (n, conv))
        own = []; lowrule = set()
        for s in range(4):
            ownr = []
            for rk in range(13):
                x = X[13 * s + rk]
                if x[s] == D:
                    ownr.append(rk)
                else:
                    check(x[s] == 0, "n=%d %s: card %d mixes between its own suit and others" % (n, conv, 13 * s + rk))
                    # rotate so that the description does not depend on the suit: own suit first
                    oth = tuple(Fr(x[t], D) for t in range(4) if t != s)
                    lowrule.add((s, oth))
            own.append(ownr)
        exp_J = {"A": (Fr(1, 4),) * 4, "B": (1, 0, 0, 0), "B_even": (1, 0, 0, 0), "B_to0": (1, 0, 0, 0), "C": (Fr(1, 2), Fr(1, 2), 0, 0)}[conv]
        exp_W = {"A": (Fr(1, 4),) * 4, "B": (0, Fr(1, 3), Fr(1, 3), Fr(1, 3)), "B_even": (0, Fr(1, 3), Fr(1, 3), Fr(1, 3)),
                 "B_to0": (0, Fr(1, 3), Fr(1, 3), Fr(1, 3)), "C": (0, 0, Fr(1, 2), Fr(1, 2))}[conv]
        check(J[0] == exp_J, "n=%d %s Jester rule: file %s, report %s" % (n, conv, J[0], exp_J))
        check(W[0] == exp_W, "n=%d %s Wizard rule: file %s, report %s" % (n, conv, W[0], exp_W))
        # low cards: A and B: each other suit 1/3; B': low heart/diamond/club -> spades always, low spade -> others 1/3
        for (s, oth) in lowrule:
            if conv == "B_to0" and s != 0:
                check(oth == (1, 0, 0), "n=%d B' low card of suit %d: other-suit weights %s, report says always spades" % (n, s, oth))
            else:
                check(oth == (Fr(1, 3),) * 3, "n=%d %s low card of suit %d: other-suit weights %s, report says 1/3 each" % (n, conv, s, oth))
        cl = CLAIM[(n, conv)]
        check(own[0] == cl[0], "n=%d %s spades naming own suit: file ranks %s, report %s" % (n, conv, [RANKN[x] for x in own[0]], [RANKN[x] for x in cl[0]]))
        for s in (1, 2, 3):
            check(own[s] == cl[1], "n=%d %s suit %d naming own suit: file ranks %s, report %s" % (n, conv, s, [RANKN[x] for x in own[s]], [RANKN[x] for x in cl[1]]))
        # --- seat 1 thresholds on the named suit
        thr = []
        for t in range(4):
            m = M[(t, 0, 0)]
            tr = [rk for rk in range(13) if (m >> (13 * t + rk)) & 1]
            check(tr == list(range(tr[0], 13)), "n=%d %s suit %d: seat 1's trump bids are not a threshold rule" % (n, conv, t))
            check(m == sum(1 << (13 * t + rk) for rk in tr) | (7 << 52), "n=%d %s suit %d: seat 1 bids 1 with something other than high trumps and Wizards" % (n, conv, t))
            thr.append(RANKN[tr[0]])
        wv = ["%.4f" % float(U[52][t]) for t in range(4)]
        check(U[52] == U[53] == U[54], "the three Wizards have different values")
        desc_own = "spades: %s | hearts: %s" % (",".join(RANKN[x] for x in own[0]), ",".join(RANKN[x] for x in own[1]))
        print("  n=%d %-3s Jester %s Wizard %s | own suit named by %s | seat-1 thresholds s,h,d,c: %s | Wizard-holder value by suit: %s"
              % (n, REPNAME[conv], "/".join(str(x) for x in J[0]), "/".join(str(x) for x in W[0]), desc_own, ",".join(thr), " ".join(wv)))
        if conv == "C":
            check(thr == ["8", "8", "9", "9"], "n=3 C thresholds: mine %s, report 8 after spades or hearts, 9 after diamonds or clubs" % thr)
            check(wv[0] == wv[1] == "27.3019" and wv[2] == wv[3] == "27.3503", "n=3 C Wizard values: mine %s, report 27.3019 / 27.3503 (diamonds, clubs)" % wv)
        else:
            check(thr[0] == cl[2] and thr[1] == thr[2] == thr[3] == cl[3], "n=%d %s seat-1 thresholds: mine %s, report %s if spades, %s otherwise" % (n, conv, thr, cl[2], cl[3]))
            check(wv[0] == cl[4] and wv[1] == wv[2] == wv[3] == cl[5], "n=%d %s Wizard-holder values: mine %s, report %s / %s" % (n, conv, wv, cl[4], cl[5]))
        # the Wizard holder's rule is "forced": suits outside his rule strictly worse
        best = max(U[52])
        for t in range(4):
            if X[52][t] == 0:
                check(U[52][t] < best, "n=%d %s: Wizard holder is indifferent to suit %d outside his rule" % (n, conv, t))
            else:
                check(U[52][t] == best, "n=%d %s: Wizard holder names a suboptimal suit %d" % (n, conv, t))
        # Jester holder scores exactly 20 for every suit
        for c in range(55, 59):
            check(all(u == 20 for u in U[c]), "n=%d %s: Jester holder's value is not 20: %s" % (n, conv, U[c]))

print("\nTOTAL DISCREPANCIES: %d" % bad)
sys.exit(1 if bad else 0)
