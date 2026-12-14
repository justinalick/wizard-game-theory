#!/bin/sh
cd "$(dirname "$0")/.."
while [ ! -f logs/q8.done ]; do sleep 3; done
# exact statistics of the W28 profile (enumerates every deal of each root)
for r in 0 6 7; do
  WZ_ROOT=$r ./rt.py stats_w28_r$r bin/w28 stats tmp/w28_r$r.avg.strat --json out/w28_r${r}_stats.json --csv tmp/w28_r${r}_reach.csv --minreach 1e-7 >> logs/solve_w28.log 2>&1
done
echo "q14a done" > logs/q14a.done
# W36 to total NashConv 0.01 (suited 0.003 together = 0.000375 per root, Wizard 0.006, Jester 0.001).
# The Wizard root runs with two tables (--noavg: regrets and current strategy, 18 bytes per entry, 2.6 GB) and certifies the current strategy.
./solve_root.sh w36 0 0.000375 400 20 20 nostats --evalcur
./solve_root.sh w36 8 0.006 200 20 10 nostats --noavg
./solve_root.sh w36 9 0.001 400 20 20 nostats --evalcur
echo "w36 done" >> logs/solve_w36.log
# timing of the suited root on 44 cards (fast terminal evaluation only; 2 GB)
WZ_ROOT=0 WZ_FAST=1 WZ_SNAP=1e-9 ./rt.py time_w44_fast1 bin/w44 solve --iters 6 --noeval --out tmp/time_w44_fast1 > /dev/null 2>&1
mv tmp/time_w44_fast1.result.json runs/; rm -f tmp/time_w44_fast1.log.csv
./rt.py validate_misc sh validate_misc.sh
# the script path of the regression run reproduces the saved 60-iteration result of the suited root of W16
FAST=0 SNAP=0 TAG=chk ./solve_root.sh w16 0 0 60 60 60 nostats
echo "q14b done" > logs/q14b.done
# suited and Jester roots of W24, W20, W16 again with the current strategy evaluated as well (tags ending in c), for a
# like-for-like count of iterations with W28 and W32
TAG=w24c ./solve_root.sh w24 0 0.0006 600 20 20 nostats
TAG=w24c ./solve_root.sh w24 6 0.001 400 20 20 nostats
TAG=w20c ./solve_root.sh w20 0 0.00075 600 20 20 nostats
TAG=w20c ./solve_root.sh w20 5 0.001 400 20 20 nostats
TAG=w16c ./solve_root.sh w16 0 0.00075 600 20 20 nostats
TAG=w16c ./solve_root.sh w16 5 0.001 400 20 20 nostats
echo "q14 done" > logs/q14.done
