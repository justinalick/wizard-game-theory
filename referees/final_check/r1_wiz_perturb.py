#!/usr/bin/env python3
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
# Referee 3: a very small change in the Jester-holding dealer's mixing (three players, Wizard turned up).
import io, contextlib
D = 1200
src = open(_os.path.join(_HERE, "r1_wiz_n3_independent.py")).read().split("a = check(")[0]
src = src.replace("sum(sigma12[c]) == 12", "sum(sigma12[c]) == %d" % D).replace("mass == 12 * 59 * 58 * 57", "mass == %d * 59 * 58 * 57" % D)
ns = {}; exec(src, ns); check = ns["check"]; N = 59
def prof(jes, wiz):
    return [[D if t == c // 13 else 0 for t in range(4)] if c < 52 else (wiz if c < 55 else jes) for c in range(N)]
res = {}
for label, jes in (("even (A)", [300, 300, 300, 300]), ("301/300/300/299", [301, 300, 300, 299]), ("310/300/300/290", [310, 300, 300, 290]), ("330/300/300/270", [330, 300, 300, 270])):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sv = check(label, prof(jes, [300, 300, 300, 300]))
    out = buf.getvalue().split("\n"); res[label] = sv
    th = [l.split("seat 1 bids 1 on trump ")[1].split(";")[0] for l in out if "seat 1 bids 1 on trump" in l]
    bad = [l.strip() for l in out if "not optimal" in l][0]
    print("%-18s seat values %s | seat-1 thresholds by suit: %s | %s" % (label, ", ".join("%.6f" % float(x) for x in sv), " / ".join(th), bad[:70]))
print("identical seat values to A for 301/300/300/299:", res["even (A)"] == res["301/300/300/299"])
