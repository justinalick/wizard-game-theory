#!/usr/bin/env python3
"""reduce_rounds.py IN.csv OUT.csv
Reduces a `--rounds-csv` file of a run `--players FOCAL,X,X,X --baseline X` to the rows of the focal chair
(physical player 0): one line per game and round with the focal player's result (table 0) and the result of the
baseline player in the same chair on the same deal (table 1).  seat = bidding position, 1 = first bidder, 4 = dealer."""
import csv, gzip, sys
def main(inp, out):
    foc, base = {}, {}
    with (gzip.open(inp, "rt") if inp.endswith(".gz") else open(inp)) as f:
        for x in csv.DictReader(f):
            if x["phys"] != "0": continue
            key = (int(x["deal"]), int(x["r"]))
            val = (int(x["seat"]), int(x["bid"]), int(x["tricks"]), int(x["score"]))
            (foc if x["table"] == "0" else base)[key] = val
    assert set(foc) == set(base), "focal and baseline rows do not match"
    with open(out, "w") as f:
        f.write("deal,r,seat,focal_bid,focal_tricks,focal_score,base_bid,base_tricks,base_score\n")
        for key in sorted(foc):
            a, b = foc[key], base[key]
            assert a[0] == b[0], "seat mismatch"
            f.write("%d,%d,%d,%d,%d,%d,%d,%d,%d\n" % (key[0], key[1], a[0], a[1], a[2], a[3], b[1], b[2], b[3]))
    print("%s: %d focal rounds -> %s" % (inp, len(foc), out))
if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
