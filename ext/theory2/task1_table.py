#!/usr/bin/env python3
"""task1_table.py -- exact seat values of the verified round-1 equilibria (read from task1_verify.log, i.e. from the
brute-force verifier), differences from the symmetric convention A, and a comparison of A with the repository's own
exact solver (r1exact/seat_values.csv, read only)."""
import re, csv, os
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
res = {}; cur = None
for line in open(os.path.join(here, "task1_verify.log")):
    m = re.match(r"profile prof_n(\d)_(\S+)\.txt", line)
    if m: cur = (int(m.group(1)), m.group(2)); res[cur] = {}
    elif line.strip().startswith("exact:") and cur: res[cur]["v"] = [F(x) for x in line.split()[1:]]
    elif "VERDICT" in line and cur: res[cur]["verdict"] = line.split("VERDICT:")[1].strip()
    elif "smallest |posterior" in line and cur: res[cur]["gap"] = line.split(":")[1].split("(")[0].strip()
    elif "largest gain" in line and cur: res[cur]["gain"] = line.split(":")[1].split("points")[0].strip()
    elif "exact ties" in line and cur: res[cur]["ties"] = line.split("exact ties at 3/7:")[1].split(";")[0].strip()
repo = {}
p = os.path.join(here, "..", "..", "r1exact", "seat_values.csv")
if os.path.exists(p):
    for row in csv.DictReader(open(p)):
        if row["policy"] == "equilibrium" and row["turnups"] in ("wizard", "ALL"): repo[(int(row["n"]), row["turnups"], int(row["seat"]))] = F(row["ev_exact"])
def fl(x, d=6): return ("%+." + str(d) + "f") % float(x)
for n in (3, 4, 5, 6):
    A = res[(n, "A")]["v"]
    print("=" * 100); print("n = %d players, Wizard turned up" % n)
    for key in sorted(k for k in res if k[0] == n):
        r = res[key]; v = r["v"]
        print("  convention %-7s %s | smallest |posterior - 3/7| = %s | exact ties: %s | dealer's largest gain: %s" % (key[1], r["verdict"], r["gap"], r["ties"], r["gain"]))
        print("     seat values (exact):   " + "  ".join(str(x) for x in v))
        print("     seat values (decimal): " + "  ".join("%.6f" % float(x) for x in v))
        if key[1] != "A":
            d = [x - a for x, a in zip(v, A)]
            print("     minus convention A, Wizard turned up (exact):   " + "  ".join(str(x) for x in d))
            print("     minus convention A, Wizard turned up (decimal): " + "  ".join(fl(x) for x in d))
            print("     minus convention A, over all deals (x 4/60):    " + "  ".join(fl(x * F(4, 60)) for x in d))
    if repo:
        same = all(repo[(n, "wizard", i + 1)] == A[i] for i in range(n))
        print("  convention A equals r1exact/seat_values.csv (Wizard turn-up rows) exactly: %s" % same)
        print("  seat values over all deals under A (from r1exact/seat_values.csv, not recomputed here): " + "  ".join("%.6f" % float(repo[(n, "ALL", i + 1)]) for i in range(n)))
