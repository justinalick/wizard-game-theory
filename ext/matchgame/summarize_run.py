#!/usr/bin/env python3
"""summarize_run.py mg_output.txt -- digest of the STATE table of one mg run: iterations used, local best-response gains
(plain and weighted by the reach of the state under the profile), concentration of reach, the most likely states."""
import sys
rows = []
for line in open(sys.argv[1]):
    x = line.split()
    if not (line.startswith("STATE ") and len(x) > 8 and x[1].isdigit()):
        continue
    n = (len(x) - 6) // 5
    t = int(x[1]); sc = tuple(int(a) for a in x[2:2 + n]); reach = float(x[2 + n]); it = int(x[3 + n])
    v = [float(a) for a in x[4 + n:4 + 2 * n]]; lg = [float(a) for a in x[4 + 2 * n:4 + 3 * n]]
    cg = [float(a) for a in x[4 + 3 * n:4 + 4 * n]]; cat = [int(a) for a in x[4 + 4 * n:4 + 5 * n]]
    rows.append((t, sc, reach, it, v, lg, cg, cat))
T = max(r[0] for r in rows)
for t in range(1, T + 1):
    rr = [r for r in rows if r[0] == t]
    its = {}
    for r in rr:
        its[r[3]] = its.get(r[3], 0) + 1
    tot = sum(r[2] for r in rr)
    wl = [sum(r[2] * r[5][p] for r in rr) for p in range(len(rr[0][4]))]
    mx = max(max(r[5]) for r in rr)
    mxs = max(sum(r[5]) for r in rr)
    srt = sorted(rr, key=lambda r: -r[2])
    acc, k90 = 0.0, 0
    for r in srt:
        acc += r[2]; k90 += 1
        if acc >= 0.9 * tot: break
    npos = sum(1 for r in rr if r[2] > 1e-9)
    print("round %d: %d states (%d with positive reach, total reach %.6f); iterations used: %s" % (t, len(rr), npos, tot, ", ".join("%d x %d" % (its[k], k) for k in sorted(its))))
    print("  local best-response gain in pp: reach-weighted by seat %s (sum %.4f); largest of one seat %.4f; largest sum over seats %.4f" % (
        " / ".join("%.4f" % (100 * w) for w in wl), 100 * sum(wl), 100 * mx, 100 * mxs))
    print("  %d states carry 90%% of the reach; reach of states with local gain sum above 0.1 pp: %.4f" % (k90, sum(r[2] for r in rr if sum(r[5]) > 1e-3)))
    cats = {}
    for r in rr:
        for c in r[7]:
            cats[c] = cats.get(c, 0) + r[2] / len(r[7])
    names = ["sole leader", "tied for the lead", "trailer within reach", "out of contention", "already won"]
    print("  share of players by position before the round: " + "; ".join("%s %.4f" % (names[c], cats[c]) for c in sorted(cats)))
    for r in srt[:8]:
        print("    scores %-14s reach %.4f  win %s  local gain pp %s" % ("/".join(str(a) for a in r[1]), r[2], " ".join("%.4f" % a for a in r[4]), " ".join("%.3f" % (100 * a) for a in r[5])))
