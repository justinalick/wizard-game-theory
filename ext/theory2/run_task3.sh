#!/bin/sh
# Task 3: search for pure Nash equilibria (finder wz2.c), one turn-up subgame at a time.
# CPU: 7-card deck 2 s, 8-card deck 25 s, W11 suited turn-ups about 75 s.  Everything is seeded and deterministic.
cd "$(dirname "$0")"
gcc -O3 -march=native -DWIZ_NS=2 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1 -o wz2_2221 wz2.c
gcc -O3 -march=native -DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=1 -DWIZ_NJ=1 -o wz2_3211 wz2.c
gcc -O3 -march=native -DWIZ_NS=3 -DWIZ_NR=3 -DWIZ_NW=1 -DWIZ_NJ=1 -o wz2_3311 wz2.c
mkdir -p ne7 ne8 ne11
# 7-card deck (2 suits x 2 ranks, 2 Wizards, 1 Jester): 200 random starts per turn-up, keep 2 equilibria with different values
: > ne7/search.log
for u in 0 1 2 3 4 5 6; do nice -n 10 ./wz2_2221 $u 200 0 ne7/p 2 >> ne7/search.log; done
# 8-card deck (3 suits x 2 ranks, 1 Wizard, 1 Jester): 40 random starts per turn-up
: > ne8/search.log
for u in 0 1 2 3 4 5 6 7; do nice -n 10 ./wz2_3211 $u 40 0 ne8/p 2 >> ne8/search.log; done
# W11 (3 suits x 3 ranks, 1 Wizard, 1 Jester), the nine SUITED turn-ups: up to 12 random starts, stop after 2 equilibria
if [ "$SKIP_W11" != "1" ]; then
  : > ne11/search.log
  for u in 0 1 2 3 4 5 6 7 8; do nice -n 10 ./wz2_3311 $u 12 0 ne11/p 2 1 1 >> ne11/search.log; done
  gzip -f -9 ne11/p_*.txt
fi
# W11, Jester (10) and Wizard (9) turn-ups: NO pure equilibrium was found. Attempts made (not repeated by default):
#   ./wz2_3311 9 12 0 ne11/p 2 1 1         stopped by hand after 93 CPU-seconds without an equilibrium
#   ./wz2_3311 10 12 0 ne11/p 2 1 1        stopped by hand after 38 CPU-seconds without an equilibrium
#   ./wz2_3311 10 8 0 ne11/p 2 101 1 100   0 of 8 starts within 100 rounds   (log: ne11/search_WJ_attempt2.log)
#   ./wz2_3311 9 4 0 ne11/p 2 101 1 100    0 of 4 starts within 100 rounds
