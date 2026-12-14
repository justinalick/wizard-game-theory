#!/usr/bin/env python3
"""naive_compare.py NAME NR : solver (eval --roots, conditional on the upcard class) against the brute-force evaluator."""
import sys, json
name, NR = sys.argv[1], int(sys.argv[2])
pairs = [("suited upcard, suit 0 rank 0", 0, "suited_rank0"), ("suited upcard, suit 1 top rank (relabelled strategy)", 0, "suited_suit1_top"),
         ("Wizard upcard", NR, "wizard"), ("Jester upcard", NR + 1, "jester")]
worst = 0.0; total = 0
for label, root, tag in pairs:
    ev = json.load(open("out/%s_r%d_eval.json" % (name, root))); nv = json.load(open("out/%s_naive_%s.json" % (name, tag)))
    w = ev["root_weight"]; v = [x / w for x in ev["value"]]; br = [x / w for x in ev["br_value"]]     # conditional on the upcard class
    dv = max(abs(a - b) for a, b in zip(v, nv["value"])); db = max(abs(a - b) for a, b in zip(br, nv["br_value"]))
    nc_s = sum(b - a for a, b in zip(v, br)); worst = max(worst, dv, db); total += nv["deals"]
    print("%s: %d deals, brute force %.1f CPU-s" % (label, nv["deals"], nv["cpu_sec"]))
    print("   solver      value %s  BR value %s  conditional NashConv %.8f" % (" ".join("%.8f" % x for x in v), " ".join("%.8f" % x for x in br), nc_s))
    print("   brute force value %s  BR value %s  conditional NashConv %.8f" % (" ".join("%.8f" % x for x in nv["value"]), " ".join("%.8f" % x for x in nv["br_value"]), nv["nashconv"]))
    print("   max |difference|: values %.2e, BR values %.2e" % (dv, db))
print("deals enumerated by brute force: %d; largest difference anywhere: %.2e (both programs print 8 decimals; the solver prints the value times the upcard probability, so its rounding is up to 5e-8 here)" % (total, worst))
