#!/usr/bin/env python3
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
# Referee 3: how do other tie-breaking rules of the Jester-holding dealer behave (three players, Wizard turned up)?
# Reuses the independent checker's functions; the Wizard holder randomizes evenly unless stated.
import io, contextlib
src = open(_os.path.join(_HERE, "r1_wiz_n3_independent.py")).read().split("a = check(")[0]
ns = {}; exec(src, ns)
check = ns["check"]; N = 59
def prof(jes, wiz):
    return [[12 if t == c // 13 else 0 for t in range(4)] if c < 52 else (wiz if c < 55 else jes) for c in range(N)]
for label, jes, wiz in (("Jester 4/3/3/2 twelfths, Wizard even", [4, 3, 3, 2], [3, 3, 3, 3]),
                        ("Jester 6/2/2/2 twelfths, Wizard even", [6, 2, 2, 2], [3, 3, 3, 3]),
                        ("Jester 9/1/1/1 twelfths, Wizard even", [9, 1, 1, 1], [3, 3, 3, 3]),
                        ("Jester 6/6/0/0 twelfths, Wizard even", [6, 6, 0, 0], [3, 3, 3, 3]),
                        ("Jester 6/6/0/0 twelfths, Wizard on suits 2-3", [6, 6, 0, 0], [0, 0, 6, 6])):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sv = check(label, prof(jes, wiz))
    out = buf.getvalue().split("\n")
    keep = [l for l in out if "seat values" in l or "seat 1 bids 1 on trump" in l or "not optimal" in l or "Wizard, value" in l]
    print("== " + label); print("\n".join(l.split("   exact")[0] for l in keep))
