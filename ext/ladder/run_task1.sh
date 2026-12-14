#!/bin/sh
# Task 1: returns to search.  One MCI:K seat among three H1 players, paired with an all-H1 table on the same deals.
# Fresh seeds 8101 and 8102 (not used anywhere else in the repository).  Unmodified engine (src/wizsim).
# Usage: sh run_task1.sh            (about 15 CPU-minutes; every job goes through bin/cpu.py = one process at a time, nice 10)
cd "$(dirname "$0")/src" || exit 1
mkdir -p ../t1
run(){  # K seed games
  f=MCI$1_s$2
  [ -s ../t1/g_$f.csv ] && { echo "skip $f (exists)"; return; }
  python3 ../bin/cpu.py t1_$f -- sh -c "./wizsim play --n 4 --games $3 --seed $2 --players MCI:$1,H1,H1,H1 --baseline H1 --tag t1_$f --out ../t1/summary_$f.csv --gcsv ../t1/g_$f.csv --rounds-csv ../t1/rounds_$f.csv > ../t1/$f.log 2>&1"
  sleep 3
}
run 80 8101 400
run 40 8101 400
run 80 8102 400
run 40 8102 400
run 160 8101 250
run 160 8102 250
echo "task1 done"
