#!/bin/sh
cd "$(dirname "$0")/.."
# W20: Wizard root, fixed 600 iterations (average and current strategy evaluated); Jester root to 0.00015
./solve_root.sh w20 4 0 600 600 600 stats --evalcur
./solve_root.sh w20 5 0.00015 1000 300 100 stats
echo "w20 done" >> logs/solve_w20.log
# brute-force check of the W16 regression profile (tests the checking pipeline)
sh naive_check.sh w16 3 4 2 2 > logs/naive_w16.log 2>&1
# W24 to total 0.01: contribution targets 0.003 (five suited roots together), 0.006 (Wizard), 0.001 (Jester)
./solve_root.sh w24 0 0.0006 500 100 25 stats
./solve_root.sh w24 5 0.006 300 60 20 stats --evalcur
./solve_root.sh w24 6 0.001 300 40 20 stats
echo "w24 done" >> logs/solve_w24.log
# W28
./solve_root.sh w28 0 0.0005 500 100 25 stats
./solve_root.sh w28 6 0.006 250 40 20 stats --evalcur
./solve_root.sh w28 7 0.001 300 40 20 stats
echo "w28 done" >> logs/solve_w28.log
# W32
./solve_root.sh w32 0 0.00043 500 100 25 nostats
./solve_root.sh w32 7 0.006 200 40 20 nostats --evalcur
./solve_root.sh w32 8 0.001 300 40 20 nostats
echo "w32 done" >> logs/solve_w32.log
# brute-force check of the W20 profile
sh naive_check.sh w20 4 4 2 2 > logs/naive_w20.log 2>&1
echo "q5 done" >> logs/q5.done
