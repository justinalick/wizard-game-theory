#!/bin/sh
# M9 (3 suits x 2 ranks + 2 Wizards + 1 Jester, 3 players, 3 rounds).
#   sh run_m9.sh          main run: 295 last-round score states, 19 states in round 2, 1 in round 1 (about 1,400 CPU-seconds)
#   sh run_m9.sh checks   one last-round state (all totals level) alone and from other starting points (about 30 CPU-seconds)
#   sh run_m9.sh bfstate  the independent Python brute force on that state. NOT COMPLETED in the original session:
#                         it was stopped after 3 min 44 s of CPU without a result. Needs about 1 GB of RAM.
set -e
CF="-O3 -march=native -std=gnu11 -Wall -Wno-misleading-indentation -Wno-maybe-uninitialized"
D9="-DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1"
gcc $CF $D9 -DNP=3 -o mg_m9 mg.c -lm
mkdir -p runs
A="--plus 1 --ga 2 --iters 150 --check 50 --tol 6e-4 --iters-early 400 --tol-early 5e-5 --riters 200"
case "$1" in
checks)
  # the level state solved alone with the options of the main run: reproduces the first state line of runs/m9_main.txt
  nice -n 10 ./mg_m9 $A --verb 2 --only 0 --precise --out runs/m9_state000.txt > /dev/null
  for s in 1 2; do nice -n 10 ./mg_m9 --plus 1 --ga 2 --iters 200 --check 100 --riters 200 --verb 2 --only 0 --precise --seed $s --out runs/m9_state000_seed$s.txt > /dev/null; done
  nice -n 10 ./mg_m9 --ra 1 --ga 1 --thr 0.003 --iters 300 --check 150 --riters 200 --verb 2 --only 0 --precise --out runs/m9_state000_lcfr.txt > /dev/null
  grep -H -E "^STATEX|  r3 s0 " runs/m9_state000*.txt > runs/m9_state000_summary.txt ;;
bfstate)
  D=${TMPDIR:-/tmp}/m9_dump_r3_000.txt
  nice -n 10 ./mg_m9 $A --verb 2 --only 0 --precise --dump $D --dumpstate 3 0 0 0 --out runs/m9_state000.txt > /dev/null
  nice -n 10 python3 bf_check.py state 3 2 2 1 3 $D runs/m9_state000.txt 3 0 0 0 > runs/m9_state000_bfcheck.txt
  rm -f $D ;;
*)
  nice -n 10 ./mg_m9 $A --verb 2 --out runs/m9_main.txt > /dev/null ;;
esac
