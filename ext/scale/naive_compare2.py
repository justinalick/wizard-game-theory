#!/usr/bin/env python3
"""naive_compare2.py TAG NR CLASS... : certificate of the solver (out/TAG_r<root>_cert.json, `eval` with the mask-based
evaluation, values times the upcard-class probability) against the brute-force evaluator (out/TAG_naive_<class>.json),
both conditional on the upcard class."""
import sys, json, os
tag, NR = sys.argv[1], int(sys.argv[2]); worst = 0.0; total = 0
for cls in sys.argv[3:]:
    root = {'suited': 0, 'wizard': NR, 'jester': NR + 1}[cls]
    fn = "out/%s_naive_%s.json" % (tag, cls)
    if not os.path.exists(fn) or os.path.getsize(fn) == 0: print("%s upcard: brute force not finished" % cls); continue
    ev = json.load(open("out/%s_r%d_cert.json" % (tag, root))); nv = json.load(open(fn))
    w = ev["root_weight"]; v = [x / w for x in ev["value"]]; br = [x / w for x in ev["br_value"]]
    dv = max(abs(a - b) for a, b in zip(v, nv["value"])); db = max(abs(a - b) for a, b in zip(br, nv["br_value"]))
    worst = max(worst, dv, db); total += nv["deals"]
    print("%s upcard (id %d): %d deals, brute force %.1f CPU-s" % (cls, nv["upcard"], nv["deals"], nv["cpu_sec"]))
    print("   solver      value %s  BR value %s  conditional NashConv %.8f" % (" ".join("%.8f" % x for x in v), " ".join("%.8f" % x for x in br), sum(b - a for a, b in zip(v, br))))
    print("   brute force value %s  BR value %s  conditional NashConv %.8f" % (" ".join("%.8f" % x for x in nv["value"]), " ".join("%.8f" % x for x in nv["br_value"]), nv["nashconv"]))
    print("   max |difference|: values %.2e, BR values %.2e" % (dv, db))
print("deals enumerated by brute force: %d; largest difference anywhere: %.2e (the solver prints the value times the upcard-class probability with 8 decimals, so its rounding is up to %.0e here)" % (total, worst, 5e-9 / min(json.load(open("out/%s_r%d_cert.json" % (tag, {'suited': 0, 'wizard': NR, 'jester': NR + 1}[c])))["root_weight"] for c in sys.argv[3:])))
