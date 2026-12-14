#!/bin/sh
# Equivalence of the modified solver (wz2.c) with the original (wz_orig.c = small/wz.c) on W11, hand size 2.
# Usage: sh test_equiv.sh   (about 40 CPU-s)   -> out/equiv_w11.txt
cd "$(dirname "$0")"; O=out/equiv_w11.txt; : > $O
echo "== selftest of the modified solver, all roots (vectorised EV vs per-deal EV; best response three ways)" >> $O
nice -n 10 bin/w11 selftest | tail -1 >> $O
echo "== original solver, LCFR, 60 iterations (iter,cpu,nc_avg,v0,v1,v2,gain0,gain1,gain2)" >> $O
nice -n 10 bin/orig_w11 solve --iters 60 --evalevery 20 --algo lcfr --nocur --out tmp/eq_orig > /dev/null; cut -d, -f1,3-9 tmp/eq_orig.log.csv >> $O
echo "== modified solver, --algo lcfr (default: DCFR(1,1,1), discount merged into the regret-matching pass), all roots" >> $O
nice -n 10 bin/w11 solve --iters 60 --evalevery 20 --algo lcfr --out tmp/eq_m1 > /dev/null; cut -d, -f1,6,8-13 tmp/eq_m1.log.csv >> $O
echo "== modified solver, --algo lcfr-w (iteration-weighted regret sums: equal in exact arithmetic, differs by rounding at tied decisions), all roots" >> $O
nice -n 10 bin/w11 solve --iters 60 --evalevery 20 --algo lcfr-w --out tmp/eq_m2 > /dev/null; cut -d, -f1,6,8-13 tmp/eq_m2.log.csv >> $O
echo "== modified solver, --algo lcfr (default), one root at a time (rows: root; iteration-60 line), then the sum over roots" >> $O
for r in 0 1 2 3 4; do WZ_ROOT=$r nice -n 10 bin/w11 solve --iters 60 --evalevery 20 --algo lcfr --out tmp/eq_r$r > /dev/null; echo "root $r: $(tail -1 tmp/eq_r$r.log.csv | cut -d, -f1,6,8-13)" >> $O; done
python3 - >> $O <<'PY'
import csv
tot=[0.0]*7
for r in range(5):
    row=list(csv.reader(open('tmp/eq_r%d.log.csv'%r)))[-1]
    vals=[float(row[5])]+[float(x) for x in row[7:13]]
    tot=[a+b for a,b in zip(tot,vals)]
allr=list(csv.reader(open('tmp/eq_m1.log.csv')))[-1]; ref=[float(allr[5])]+[float(x) for x in allr[7:13]]
orig=list(csv.reader(open('tmp/eq_orig.log.csv')))[-1]; oref=[float(orig[2])]+[float(x) for x in orig[3:9]]
print("sum over roots     :", ",".join("%.8f"%x for x in tot))
print("all-roots run      :", ",".join("%.8f"%x for x in ref))
print("max |sum - all|    : %.2e" % max(abs(a-b) for a,b in zip(tot,ref)))
print("max |all - original|: %.2e (original log has 6 decimals for NashConv, 5 for values)" % max(abs(a-b) for a,b in zip(ref,oref)))
PY
rm -f tmp/eq_*
