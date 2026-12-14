#!/bin/sh
cd "$(dirname "$0")/.."
# wait until the timing loop of q8.sh has written its last file, then stop q8.sh (its remaining steps are run here with a
# finer evaluation schedule for W32)
while [ ! -f runs/time_w40_fast1.result.json ]; do sleep 2; done
pkill -f q8.sh; sleep 1; pkill -f "bin/w16 solve"; sleep 1
rm -f tmp/w16s_r0.log.csv tmp/w16s_r0.result.json
# the 0.01 protocol with fine evaluation logs on W16 and W20
TAG=w16s ./solve_root.sh w16 0 0.00075 600 20 20 stats
TAG=w16s ./solve_root.sh w16 4 0.006 400 20 10 stats --evalcur
TAG=w16s ./solve_root.sh w16 5 0.001 400 20 20 stats
TAG=w20p ./solve_root.sh w20 0 0.00075 600 20 20 nostats
TAG=w20p ./solve_root.sh w20 4 0.006 400 20 10 nostats --evalcur
TAG=w20p ./solve_root.sh w20 5 0.001 400 20 20 nostats
echo "q8a done" > logs/q8a.done
# W32 to total NashConv 0.01
./solve_root.sh w32 0 0.00043 500 40 20 nostats
./solve_root.sh w32 7 0.006 300 20 10 nostats
./solve_root.sh w32 8 0.001 400 20 20 nostats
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
# suited root of W28 again with evaluations from iteration 20 (its first run was only evaluated at iteration 150)
TAG=w28c ./solve_root.sh w28 0 0.0005 600 20 20 nostats
echo "q8 done" > logs/q8.done
