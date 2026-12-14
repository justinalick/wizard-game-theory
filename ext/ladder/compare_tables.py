#!/usr/bin/env python3
"""compare_tables.py A.tbl B.tbl [B2.tbl ...]  -- differences between H1-form table files (n = 4 cells only).
File layout (h1.h, struct Tables after the 8-byte magic): int n; float bidp[21][6][41][5]; float dshift[21][6][7];
float sig[2][6][512]; float omega[2][2][4]."""
import sys, numpy as np
def load(fn):
    b = open(fn, "rb").read(); assert b[:8] == b"WIZTBL04" and len(b) == 131500, fn
    n = int(np.frombuffer(b, dtype="<i4", count=1, offset=8)[0]); a = np.frombuffer(b, dtype="<f4", offset=12)
    o = 0; bid = a[o:o + 21 * 6 * 41 * 5].reshape(21, 6, 41, 5); o += bid.size
    ds = a[o:o + 21 * 6 * 7].reshape(21, 6, 7); o += ds.size
    sg = a[o:o + 2 * 6 * 512].reshape(2, 6, 512); o += sg.size
    om = a[o:o + 16].reshape(2, 2, 4)
    return n, bid, ds, sg, om
def main(fa, fbs):
    n, bid, ds, sg, om = load(fa); assert n == 4
    for fb in fbs:
        n2, bid2, ds2, sg2, om2 = load(fb); assert n2 == 4
        print("== %s  minus  %s" % (fb, fa))
        d = (bid2 - bid)[1:16, :4]
        print("bid table (hand sizes 1-15, 4 seats, 41 classes, 5 length buckets): mean |diff| %.4f, max |diff| %.3f, cells changed by more than 0.05: %d of %d"
              % (np.abs(d).mean(), np.abs(d).max(), int((np.abs(d) > 0.05).sum()), d.size))
        grp = [("Wizard", [0]), ("trump J-A", [11, 12, 13, 14]), ("trump 2-10", list(range(2, 11))), ("side Ace", [27]), ("side King", [26]),
               ("side 2-Q", list(range(15, 26))), ("no-trump Ace", [40]), ("no-trump K-Q", [38, 39])]
        print("  mean win probability by class (average over seats and length buckets), first table -> second table:")
        for band, rs in (("hand sizes 2-5", range(2, 6)), ("hand sizes 6-10", range(6, 11)), ("hand sizes 11-15", range(11, 16))):
            parts = []
            for name, cls in grp:
                a1 = bid[list(rs)][:, :4][:, :, cls].mean(); a2 = bid2[list(rs)][:, :4][:, :, cls].mean()
                parts.append("%s %.3f -> %.3f" % (name, a1, a2))
            print("   %-16s %s" % (band, "; ".join(parts)))
        dd = (ds2 - ds)[1:16, 1:4]
        print("bid shift (hand sizes 1-15, seats 2-4, 7 buckets): mean |diff| %.3f, max |diff| %.3f; mean shift by bucket (earlier bids minus par = -3..+3):" % (np.abs(dd).mean(), np.abs(dd).max()))
        print("   first : " + " ".join("%+.3f" % x for x in ds[1:16, 1:4].mean(axis=(0, 1))))
        print("   second: " + " ".join("%+.3f" % x for x in ds2[1:16, 1:4].mean(axis=(0, 1))))
        dsg = sg2 - sg
        print("play table (2 roles, 6 hand-size buckets, 512 contexts): mean |diff| %.4f, max |diff| %.3f; mean value needed cards %.3f -> %.3f, spare cards %.3f -> %.3f"
              % (np.abs(dsg).mean(), np.abs(dsg).max(), sg[1].mean(), sg2[1].mean(), sg[0].mean(), sg2[0].mean()))
        print("omega = P(a later player who can beat the current winner does so), cards in hand 1 / 2 / 3-4 / 5+:")
        for a, an in ((1, "needs tricks"), (0, "bid reached or passed")):
            for b, bn in ((0, "not last to play"), (1, "last to play")):
                print("   %-22s %-17s first %s   second %s" % (an, bn, " ".join("%.3f" % x for x in om[a][b]), " ".join("%.3f" % x for x in om2[a][b])))
if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
