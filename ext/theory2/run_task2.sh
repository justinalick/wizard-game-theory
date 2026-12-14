#!/bin/sh
# Task 2: n = 3, Wizard turned up: the family "suited dealers name their own suit". About 3 CPU-seconds.
cd "$(dirname "$0")"
gcc -O3 -march=native -o r1grid r1grid.c && gcc -O3 -march=native -o r1eq r1eq.c && gcc -O3 -march=native -o r1verify r1verify.c || exit 1
nice -n 10 ./r1grid 12 list grid_n3_D12_equilibria.txt > grid_n3_D12.txt
nice -n 10 ./r1grid 24 nolist > grid_n3_D24.txt
gzip -f -9 grid_n3_D12_equilibria.txt
gunzip -c grid_n3_D12_equilibria.txt.gz > /tmp/t2_eq12.txt
nice -n 10 python3 check_grid_sample.py /tmp/t2_eq12.txt 97 > grid_n3_sample_check.txt
python3 task2_ranges.py > task2_ranges.txt
rm -f /tmp/t2_eq12.txt
# the extreme points of the grid and a segment of equilibria through convention B (task 4), finder + verifier
: > task2_extremes.log
for spec in "J=3,3,3,3 W=3,3,3,3" "J=0,0,0,12 W=0,0,12,0" "J=1,1,1,9 W=0,0,0,12" "J=12,0,0,0 W=0,4,4,4" "J=11,1,0,0 W=0,4,4,4" "J=10,2,0,0 W=0,4,4,4" "J=9,3,0,0 W=0,4,4,4" "J=8,4,0,0 W=0,4,4,4"; do
  echo "### n=3 $spec" >> task2_extremes.log
  nice -n 10 ./r1eq 3 $spec low=own out=/tmp/t2_p.txt quiet | sed -n '2p' >> task2_extremes.log
  nice -n 10 ./r1verify /tmp/t2_p.txt | sed -n '3,9p' >> task2_extremes.log
  tail -n +61 /tmp/t2_p.txt | md5sum | sed 's/ .*/   <- fingerprint of all bid tables/' >> task2_extremes.log
done
# one of the 40 equilibria of the grid of twenty-fourths that has an exact tie at 3/7 (either bid is optimal there)
echo "### n=3 D=24 J=21,3,0,0 W=24,0,0,0   (exact tie: the cell w = 1, j = 7/8)" >> task2_extremes.log
nice -n 10 ./r1eq 3 D=24 J=21,3,0,0 W=24,0,0,0 low=own out=/tmp/t2_p.txt quiet | sed -n '2p' >> task2_extremes.log
nice -n 10 ./r1verify /tmp/t2_p.txt | sed -n '3,9p' >> task2_extremes.log
rm -f /tmp/t2_p.txt
