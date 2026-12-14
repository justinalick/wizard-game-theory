#!/bin/sh
cd "$(dirname "$0")/.."
# W20 to total NashConv 0.001 (contribution targets: 4 suited roots 0.0004, Wizard 0.0004, Jester 0.00015)
./solve_root.sh w20 0 0.0001  1200 200 100 stats
./solve_root.sh w20 4 0.0004  600 100 50 stats --evalcur
./solve_root.sh w20 5 0.00015 800 100 50 stats
echo "w20 done" >> logs/solve_w20.log
# W24 and W28 to total 0.003 (suited 0.0009 together, Wizard 0.0018, Jester 0.0003); evaluations every 10 or 20 iterations
./solve_root.sh w24 0 0.00018 600 20 20 stats
./solve_root.sh w24 5 0.0018 400 20 10 stats --evalcur
./solve_root.sh w24 6 0.0003 400 20 20 stats
echo "w24 done" >> logs/solve_w24.log
./solve_root.sh w28 0 0.00015 600 20 20 stats
./solve_root.sh w28 6 0.0018 400 20 10 stats --evalcur
./solve_root.sh w28 7 0.0003 400 20 20 stats
echo "w28 done" >> logs/solve_w28.log
# W32 to total 0.01 (suited 0.003 together, Wizard 0.006, Jester 0.001)
./solve_root.sh w32 0 0.00043 400 20 20 nostats
./solve_root.sh w32 7 0.006 300 20 10 nostats --evalcur
./solve_root.sh w32 8 0.001 300 20 20 nostats
echo "w32 done" >> logs/solve_w32.log
# brute-force check of the W20 profile
sh naive_check.sh w20 4 4 2 2 > logs/naive_w20.log 2>&1
echo "q6 done" > logs/q6.done
