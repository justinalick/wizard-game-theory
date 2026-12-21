#!/usr/bin/env python3
"""reduce.py IN_rounds.csv OUT.csv.gz -- the focal chair (physical player 0) of a run
`--players FOCAL,H1,H1,H1 --baseline H1 --rounds-csv IN`: one line per game and round with the turned-up card,
the focal player's result (table 0) and the baseline H1 result in the same chair on the same deal (table 1).
seat = bidding position (4 = dealer)."""
import csv, gzip, sys
foc, base = {}, {}
with open(sys.argv[1]) as f:
    for x in csv.DictReader(f):
        if x["phys"] != "0": continue
        k = (int(x["deal"]), int(x["r"]))
        (foc if x["table"] == "0" else base)[k] = x
assert set(foc) == set(base)
with gzip.open(sys.argv[2], "wt") as f:
    f.write("deal,r,seat,trump,upcard,focal_bid,focal_tricks,focal_score,base_score\n")
    for k in sorted(foc):
        a, b = foc[k], base[k]
        assert a["seat"] == b["seat"] and a["upcard"] == b["upcard"] and a["trump"] == b["trump"]
        f.write("%d,%d,%s,%s,%s,%s,%s,%s,%s\n" % (k[0], k[1], a["seat"], a["trump"], a["upcard"], a["bid"], a["tricks"], a["score"], b["score"]))
print("%s: %d focal rounds -> %s" % (sys.argv[1], len(foc), sys.argv[2]))
