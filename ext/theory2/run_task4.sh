#!/bin/sh
# Task 4: verified end points of segments of equilibria (see the theorem in REPORT.md), n = 3..6.
# Each pair has the SAME bid tables and the same suited and Wizard rows of the dealer rule; only the Jester holder's
# mixing differs: (1 - e, e, 0, 0) with e = 0 and e = k/D.  About 20 CPU-seconds (15 for the n = 6 verification).
cd "$(dirname "$0")"
gcc -O3 -march=native -o r1eq r1eq.c && gcc -O3 -march=native -o r1verify r1verify.c || exit 1
: > task4_segments.log
seg(){ # n D k W
  n=$1; D=$2; k=$3; W=$4; a=$((D-k))
  f=seg_n${n}_D${D}_k${k}.txt
  echo "### n=$n  Jester holder names suits with weights ($a,$k,0,0)/$D, Wizard holder ($W)/$D" >> task4_segments.log
  nice -n 10 ./r1eq $n D=$D J=$a,$k,0,0 W=$W low=even out=$f quiet | sed -n '2p' >> task4_segments.log
  nice -n 10 ./r1verify $f | sed -n '3,9p' >> task4_segments.log
  tail -n +61 $f > /tmp/t2_bids_$k.txt; sed -n '2,56p' $f > /tmp/t2_rows_$k.txt
  if [ "$k" != "0" ]; then
    cmp -s /tmp/t2_bids_0.txt /tmp/t2_bids_$k.txt && cmp -s /tmp/t2_rows_0.txt /tmp/t2_rows_$k.txt && echo "   n=$n: bid tables and the suited and Wizard rows of the dealer rule are IDENTICAL to those at e = 0 (cmp)" >> task4_segments.log
  fi
  rm -f $f
}
# end points first (k = 0 is the reference for the comparisons), then one interior point of each segment
seg 3 12 0 0,4,4,4;         seg 3 12 3 0,4,4,4;          seg 3 12 1 0,4,4,4
seg 4 1200 0 0,400,400,400; seg 4 1200 50 0,400,400,400; seg 4 1200 25 0,400,400,400
seg 5 1200 0 0,400,400,400; seg 5 1200 10 0,400,400,400; seg 5 1200 5 0,400,400,400
seg 6 1200 0 0,400,400,400; seg 6 1200 10 0,400,400,400; seg 6 1200 5 0,400,400,400
rm -f /tmp/t2_bids_*.txt /tmp/t2_rows_*.txt
# Theorem 3 predicts that the interior point is an equilibrium with the same bids and that every seat value is the
# affine interpolation of the end values. Check that prediction in exact arithmetic.
python3 - <<'PY' >> task4_segments.log
import re
from fractions import Fraction as F
pts = {}; cur = None
for line in open("task4_segments.log"):
    m = re.match(r"### n=(\d)  Jester holder names suits with weights \((\d+),(\d+),0,0\)/(\d+)", line)
    if m: cur = (int(m.group(1)), F(int(m.group(3)), int(m.group(4)))); pts[cur] = {}
    elif line.strip().startswith("exact:") and cur: pts[cur]["v"] = [F(x) for x in line.split()[1:]]
    elif "VERDICT" in line and cur: pts[cur]["ok"] = "VERDICT: EQUILIBRIUM (exact)" in line
print()
for n in (3, 4, 5, 6):
    es = sorted(e for (m, e) in pts if m == n); e0, emid, e1 = es[0], es[1], es[2]
    v0, vm, v1 = pts[(n, e0)]["v"], pts[(n, emid)]["v"], pts[(n, e1)]["v"]
    lam = (emid - e0) / (e1 - e0)
    affine = all(vm[i] == v0[i] + lam * (v1[i] - v0[i]) for i in range(n))
    print("n=%d: e = %s, %s, %s all verified equilibria: %s; interior values equal the affine interpolation exactly: %s; seats whose value changes along the segment: %s" % (
        n, e0, emid, e1, all(pts[(n, e)]["ok"] for e in es), affine, [i + 1 for i in range(n) if v0[i] != v1[i]]))
PY
