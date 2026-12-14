#!/bin/sh
cd "$(dirname "$0")/.."
while ! grep -q "w24 done" logs/solve_w24.log 2>/dev/null; do sleep 3; done
# 1. brute-force check of the W16 regression profile (pipeline test), then W28
sh naive_check.sh w16 3 4 2 2 > logs/naive_w16.log 2>&1
./solve_root.sh w28 0 0.000667 500 80 20 stats
./solve_root.sh w28 6 0.0045 400 60 20 stats
./solve_root.sh w28 7 0.0015 400 40 20 stats
echo "w28 done" >> logs/solve_w28.log
# 2. brute-force check of the W20 profile
sh naive_check.sh w20 4 4 2 2 > logs/naive_w20.log 2>&1
# 3. W32
./solve_root.sh w32 0 0.000571 500 80 20
./solve_root.sh w32 7 0.0045 400 60 20
./solve_root.sh w32 8 0.0015 400 40 20
echo "w32 done" >> logs/solve_w32.log
# 4. the same 0.01 protocol on W16 and W20 (for the iteration-count series)
./solve_root.sh w16t 0 0.001 500 40 20
./solve_root.sh w16t 4 0.0045 400 40 20
./solve_root.sh w16t 5 0.0015 400 20 20
./solve_root.sh w20t 0 0.001 500 60 20
./solve_root.sh w20t 4 0.0045 400 60 20
./solve_root.sh w20t 5 0.0015 400 40 20
echo "protocol done" >> logs/solve_w20t.log
# 5. different density of special cards: 4x4 + 4 Wizards + 4 Jesters (24 cards)
./solve_root.sh d24 0 0.001 500 80 20 stats
./solve_root.sh d24 4 0.0045 400 60 20 stats
./solve_root.sh d24 5 0.0015 400 40 20 stats
echo "d24 done" >> logs/solve_d24.log
