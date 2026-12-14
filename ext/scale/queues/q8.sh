#!/bin/sh
cd "$(dirname "$0")/.."
# W24, W28, W32 to total NashConv 0.01: contribution targets 0.003 (all suited roots together), 0.006 (Wizard), 0.001 (Jester)
./solve_root.sh w24 0 0.0006 600 100 20 stats
./solve_root.sh w24 5 0.006 300 20 10 stats --evalcur
./solve_root.sh w24 6 0.001 400 20 20 stats
echo "w24 done" >> logs/solve_w24.log
./solve_root.sh w28 0 0.0005 600 150 25 nostats
./solve_root.sh w28 6 0.006 300 20 10 nostats --evalcur
./solve_root.sh w28 7 0.001 400 40 20 nostats
echo "w28 done" >> logs/solve_w28.log
# timing-only runs of the suited root: 6 iterations, no evaluation, mask-based and fast terminal evaluation
for g in w20 w24 w28 w32 w36 w40; do for f in 0 1; do
  WZ_ROOT=0 WZ_FAST=$f WZ_SNAP=1e-9 ./rt.py time_${g}_fast$f bin/$g solve --iters 6 --noeval --out tmp/time_${g}_fast$f > /dev/null 2>&1
  mv tmp/time_${g}_fast$f.result.json runs/; rm -f tmp/time_${g}_fast$f.log.csv
done; done
# the same 0.01 protocol with fine evaluation logs on W16 and W20
TAG=w16s ./solve_root.sh w16 0 0.00075 600 20 20 stats
TAG=w16s ./solve_root.sh w16 4 0.006 400 20 10 stats --evalcur
TAG=w16s ./solve_root.sh w16 5 0.001 400 20 20 stats
TAG=w20p ./solve_root.sh w20 0 0.00075 600 20 20 nostats
TAG=w20p ./solve_root.sh w20 4 0.006 400 20 10 nostats --evalcur
TAG=w20p ./solve_root.sh w20 5 0.001 400 20 20 nostats
echo "q8a done" > logs/q8a.done
./solve_root.sh w32 0 0.00043 500 200 50 nostats
./solve_root.sh w32 7 0.006 300 30 15 nostats --evalcur
./solve_root.sh w32 8 0.001 400 40 20 nostats
echo "w32 done" >> logs/solve_w32.log
# brute-force check of the W20 profile
sh naive_check.sh w20 4 4 2 2 > logs/naive_w20.log 2>&1
echo "q8b done" > logs/q8b.done
# denser special cards: 4x4 + 4 Wizards + 4 Jesters (24 cards), same protocol
./solve_root.sh d24 0 0.00075 600 20 20 stats
./solve_root.sh d24 4 0.006 400 20 10 stats --evalcur
./solve_root.sh d24 5 0.001 400 20 20 stats
# open-hand search on W24: suited and Jester roots
./pimc_root.sh w24 0
./pimc_root.sh w24 6
sh test_equiv.sh
echo "q8 done" > logs/q8.done
