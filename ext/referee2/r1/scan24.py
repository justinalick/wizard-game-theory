#!/usr/bin/env python3
"""scan24.py -- REPORT.md Section 2.4, redone from its one-sentence description only
(theory2's finder source was not read):

  "5 Jester rules (even; spades only; spades and hearts; three suits; the other three)
   times 5 low-card rules (even; to spades; lowest-numbered best suit; next suit;
   highest-numbered), with the Wizard holder on his best suits."

MY READING (an assumption, stated in the referee report):
  start       every suited card names its own suit, Wizard holder even, Jester rule as given
  iteration   forward-induction bids (rv build) -> dealer values U(d,t) (rv m3 + judge)
              -> new dealer rule; stop when the rule repeats (at most 60 steps)
  Wizard      evenly over the suits with the largest U
  suited card own suit if it is (weakly) best; otherwise a "low" card:
     even   evenly over its best suits        to0    spades if spades is a best suit, else evenly
     first  lowest-numbered best suit         last   highest-numbered best suit
     cyc    the first best suit after its own, going round cyclically
Every fixed point is then judged by my verifier (engine m3; for n = 4, 5 also m1) and its
exact seat values are compared with the line of scan_conventions.log that has the same label.
"""
import os, sys, re
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import *

D = 12
JRULES = [(3, 3, 3, 3), (12, 0, 0, 0), (6, 6, 0, 0), (4, 4, 4, 0), (0, 4, 4, 4)]
LOWS = ["even", "to0", "first", "cyc", "last"]


def even_over(suits):
    assert D % len(suits) == 0
    return [D // len(suits) if t in suits else 0 for t in range(4)]


def best_reply(U, J, low):
    X = []
    for d in range(59):
        u = U[d]
        if d >= 55:
            X.append(list(J)); continue
        best = [t for t in range(4) if u[t] == max(u)]
        if d >= 52:
            X.append(even_over(best)); continue
        s = d // 13
        if s in best:
            X.append(even_over([s])); continue
        if low == "even": X.append(even_over(best))
        elif low == "to0": X.append(even_over([0]) if 0 in best else even_over(best))
        elif low == "first": X.append(even_over([min(best)]))
        elif low == "last": X.append(even_over([max(best)]))
        elif low == "cyc":
            nxt = [(s + k) % 4 for k in (1, 2, 3) if (s + k) % 4 in best][0]
            X.append(even_over([nxt]))
    return X


theirs = {}
for line in open(os.path.join(T2, "scan_conventions.log")):
    m = re.match(r"n=(\d) J=(\S+) low=(\S+) \| fixed point reached: (\d) \| finder: dealer rule optimal: (\S+) \| brute-force verifier: (.*?) \| (.*)$", line.strip())
    if m:
        theirs[(int(m.group(1)), tuple(int(x) for x in m.group(2).split(",")), m.group(3))] = (
            m.group(4) == "1" and m.group(5) == "YES", m.group(6), [Fr(x) for x in m.group(7).split()])
assert len(theirs) == 75

only_n = [int(a) for a in sys.argv[1:]] or [4, 5, 6]
tot = {}
for n in only_n:
    stats = dict(tried=0, mine_eq=0, theirs_eq=0, both=0, same=0, diff=0, only_mine=0, only_theirs=0)
    myvecs = set(); theirvecs = set(); matched_unverified = 0
    for J in JRULES:
        for low in LOWS:
            stats["tried"] += 1
            X = [even_over([d // 13]) if d < 52 else (even_over([0, 1, 2, 3]) if d < 55 else list(J)) for d in range(59)]
            seen = [tuple(map(tuple, X))]
            conv = False; cyc = False
            for step in range(60):
                prof, ties = build("scan", n, D, X)
                res, vals, P = verify("scan", prof, ["m3"])
                U = [[Fr(x) for x in row] for row in res["U"]]
                X2 = best_reply(U, J, low)
                if X2 == X:
                    conv = True
                    break
                key = tuple(map(tuple, X2))
                if key in seen:      # the deterministic iteration has entered a cycle: it can never reach a fixed point
                    cyc = True
                    break
                seen.append(key)
                X = X2
            t_eq, t_ver, t_vals = theirs[(n, J, low)]
            mine_eq = False
            if conv:
                eng = ["m1", "m3"] if n <= 5 else ["m3"]
                res, vals, P = verify("scan_final", prof, eng)
                import shutil
                shutil.copy(prof, os.path.join(WORK, "scan_n%d_J%s_%s.prof" % (n, "-".join(map(str, J)), low)))
                mine_eq = res["equilibrium"] and not res["ties"] and res["reachability_mismatches"] == 0
            stats["mine_eq"] += mine_eq; stats["theirs_eq"] += t_eq
            if mine_eq: myvecs.add(tuple(vals))
            if t_eq: theirvecs.add(tuple(t_vals))
            if mine_eq and t_eq:
                stats["both"] += 1
                if vals == t_vals:
                    stats["same"] += 1
                    if t_ver.strip() == "-": matched_unverified += 1
                    verdict = "SAME exact seat values as theory2"
                else:
                    stats["diff"] += 1; verdict = "DIFFERENT fixed point (mine %s; theirs %s)" % (" ".join(map(str, vals)), " ".join(map(str, t_vals)))
            elif mine_eq:
                stats["only_mine"] += 1; verdict = "mine converged to an equilibrium (%s); theirs did not" % " ".join("%.6f" % float(v) for v in vals)
            elif t_eq:
                stats["only_theirs"] += 1; verdict = "theirs reports an equilibrium; my iteration %s" % ("stopped at a rule that is not an equilibrium" if conv else ("entered a cycle" if cyc else "did not reach a fixed point in 60 steps"))
            else:
                verdict = "neither reached an equilibrium (my iteration %s)" % ("entered a cycle after %d steps" % (step + 1) if cyc else "ran 60 steps")
            print("n=%d J=%-9s low=%-5s steps %2d | %s" % (n, ",".join(map(str, J)), low, step + 1, verdict), flush=True)
    print("n=%d: tried %d; equilibria: mine %d, theory2 %d; same label and identical exact values: %d; same label, different values: %d; only mine: %d; only theirs: %d"
          % (n, stats["tried"], stats["mine_eq"], stats["theirs_eq"], stats["same"], stats["diff"], stats["only_mine"], stats["only_theirs"]))
    print("n=%d: distinct value vectors: mine %d, theory2 %d; theirs that I also found (under any label): %d; of theory2's equilibria not brute-forced by theory2, reproduced and verified here: %d"
          % (n, len(myvecs), len(theirvecs), len(myvecs & theirvecs), matched_unverified))
    if theirvecs <= myvecs or myvecs:
        for i in range(n):
            lo = min(v[i] for v in theirvecs); hi = max(v[i] for v in theirvecs)
            mlo = min(v[i] for v in myvecs); mhi = max(v[i] for v in myvecs)
            print("     seat %d: theory2's vectors span %.6f .. %.6f (width %.4f); the vectors verified here span %.6f .. %.6f (width %.4f)"
                  % (i + 1, float(lo), float(hi), float(hi - lo), float(mlo), float(mhi), float(mhi - mlo)))
