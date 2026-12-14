#!/usr/bin/env python3
"""task2_ranges.py -- n = 3: range of each seat's expected score over the equilibria found on the grid (r1grid.c),
given a Wizard turn-up and over all deals.  Over all deals only the Wizard turn-up (4 of 60 deals) differs, so
  value(all deals) = value_A(all deals) + (4/60) * (value(Wizard turn-up) - value_A(Wizard turn-up)),
with convention A's all-deal values taken from r1exact/seat_values.csv (the repository's solver; not recomputed)."""
import gzip, csv, os
from fractions import Fraction as F
here = os.path.dirname(os.path.abspath(__file__))
rows = [l.split() for l in gzip.open(os.path.join(here, "grid_n3_D12_equilibria.txt.gz"), "rt") if l.strip()]
vals = [[F(x) for x in r[2:5]] for r in rows]
allA = {}; wizA = {}
for row in csv.DictReader(open(os.path.join(here, "..", "..", "r1exact", "seat_values.csv"))):
    if row["n"] == "3" and row["policy"] == "equilibrium":
        if row["turnups"] == "ALL": allA[int(row["seat"])] = F(row["ev_exact"])
        if row["turnups"] == "wizard": wizA[int(row["seat"])] = F(row["ev_exact"])
print("n = 3, grid denominator 12: %d equilibria, %d distinct seat-value vectors" % (len(rows), len(set(tuple(v) for v in vals))))
for i in range(3):
    col = [v[i] for v in vals]; lo, hi = min(col), max(col)
    a = allA[i + 1]; w = wizA[i + 1]
    print("seat %d  Wizard turned up: [%s, %s] = [%.6f, %.6f], width %s = %.6f;  convention A: %.6f" % (i + 1, lo, hi, float(lo), float(hi), hi - lo, float(hi - lo), float(w)))
    alo, ahi = a + F(4, 60) * (lo - w), a + F(4, 60) * (hi - w)
    print("        over all deals:    [%s, %s] = [%.6f, %.6f], width %s = %.6f;  convention A: %.6f" % (alo, ahi, float(alo), float(ahi), ahi - alo, float(ahi - alo), float(a)))
    print("        distinct values of this seat on the grid: %d;  equilibria at the minimum: %d, at the maximum: %d" % (len(set(col)), col.count(lo), col.count(hi)))
