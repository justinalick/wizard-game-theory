#!/usr/bin/env python3
"""step2_sample.py -- n = 6: plain enumeration (all six cards, stand-alone winner
function, no aggregation) of a sample of information sets, compared with the
corresponding lines of the m1 tables (which equal the m3 tables).
Per profile: the information set closest to 3/7, one random information set of a
non-dealer seat, one random dealer information set, and one of each with a posterior
strictly between 0 and 1 (fixed seed 20261214)."""
import json, os, random, subprocess, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); T2 = os.path.join(HERE, "..", "..", "theory2")
sys.path.insert(0, HERE)
import judge
rng = random.Random(20261214)
bad = 0; tot = 0
for conv in ("A", "B_even", "B_to0"):
    p = "n6_" + conv
    prof = os.path.join(T2, "prof_%s.txt" % p)
    n, D, X, M = judge.load_profile(prof)
    lines = {}
    for line in open(os.path.join(HERE, "tab", p + ".m1")):
        q = line.split()
        key = (q[0], int(q[1]), int(q[2]), int(q[3])) if q[0] == "D" else (q[0], int(q[1]), int(q[2]), int(q[3]), int(q[4]))
        lines[key] = line.strip()
    res = json.load(open(os.path.join(HERE, "out", p + ".json")))
    m = re.match(r"suit (\d) named, (seat (\d)|dealer), history bits (\d+), card (\d+)", res["min_margin_at"])
    t, h, c = int(m.group(1)), int(m.group(4)), int(m.group(5))
    i = n - 1 if m.group(2) == "dealer" else int(m.group(3)) - 1
    picks = [("closest to 3/7", t, i, h, c)]
    onS = [k for k, v in lines.items() if k[0] == "S" and int(v.split()[6]) > 0]
    onD = [k for k, v in lines.items() if k[0] == "D" and int(v.split()[4]) > 0 and X[k[3]][k[1]] > 0]
    k = rng.choice(onS); picks.append(("random non-dealer", k[1], k[2], k[3], k[4]))
    k = rng.choice(onD); picks.append(("random dealer", k[1], n - 1, k[2], k[3]))
    # two more with a posterior strictly between 0 and 1 (and at most 2e8 deals, to bound the cost)
    midS = [k for k in onS if k[2] >= 2 and 0 < int(lines[k].split()[7]) < int(lines[k].split()[6]) and int(lines[k].split()[5]) <= 2 * 10**8]
    midD = [k for k in onD if 0 < int(lines[k].split()[5]) < int(lines[k].split()[4]) <= 2 * 10**8]
    k = rng.choice(midS); picks.append(("random, 0<W<N", k[1], k[2], k[3], k[4]))
    k = rng.choice(midD); picks.append(("random dealer, 0<W<N", k[1], n - 1, k[2], k[3]))
    for (why, t, i, h, c) in picks:
        out = subprocess.run([os.path.join(HERE, "run.sh"), "%s.sample" % p, os.path.join(HERE, "tab", "sample.tmp"),
                              os.path.join(HERE, "rv"), "sample", prof, str(t), str(i), str(h), str(c)])
        got = open(os.path.join(HERE, "tab", "sample.tmp")).read().strip()
        ndeals = open(os.path.join(HERE, "tab", "sample.tmp.err")).read().strip()
        want = lines[("D", t, h, c)] if i == n - 1 else lines[("S", t, i, h, c)]
        tot += 1
        ok = (got == want)
        bad += (not ok)
        q = want.split()
        post = "%s/%s" % ((q[5], q[4]) if q[0] == "D" else (q[7], q[6]))
        print("%-10s %-21s suit %d seat %d history %2d card %2d (%s): plain '%s' vs table '%s' -> %s   [%s; posterior W/N = %s]"
              % (p, why, t, i + 1, h, c, judge.cardname(c), got, want, "IDENTICAL" if ok else "DIFFERENT", ndeals, post))
print("sampled information sets: %d, differing: %d" % (tot, bad))
sys.exit(1 if bad else 0)
