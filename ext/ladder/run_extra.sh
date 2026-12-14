#!/bin/sh
# Extras after the main generation-2 runs (cross-table cells).  Usage: sh run_extra.sh <stage>   stages: crossA sp control sph1
# Calls the job functions of run_gen2.sh; every job goes through bin/cpu.py.
cd "$(dirname "$0")" || exit 1
H2T="--t2 ../gen2/h2_n4.tbl"
crossA(){ sh run_gen2.sh crossA; }
control(){ sh run_gen2.sh control; }
sp(){     # field = three MCI:10(H1).  Seeds 1003 (committed all-MCI:10 run: full/mc_selfplay_games.csv) and 7203 (fresh).
  # check that this copy reproduces the committed all-MCI:10 run of seed 1003 (first 20 games)
  python3 bin/cpu.py spcheck1003 -- sh -c "cd srcx && ./wizsimx play --n 4 --games 20 --seed 1003 --players MCI:10 --tag t --games-csv ../validation/sp1003_first20.csv > /dev/null 2>&1; head -21 ../../../full/mc_selfplay_games.csv | cmp - ../validation/sp1003_first20.csv && echo 'OK   all-MCI:10 run, seed 1003: first 20 games identical to full/mc_selfplay_games.csv' > ../validation/spcheck.txt || echo 'FAIL seed 1003 all-MCI:10 run' > ../validation/spcheck.txt"
  sleep 3
  for c in 0 1; do sh run_gen2.sh spself 7203 $c; done
  for c in 0 1; do for s in 1003 7203; do sh run_gen2.sh spfocal MCI20g2_vs_3MCI10g1 MCI:20@2 "$H2T" $s $c; done; done
  for c in 0 1; do for s in 1003 7203; do sh run_gen2.sh spfocal MCI10g2_vs_3MCI10g1 MCI:10@2 "$H2T" $s $c; done; done
  for c in 0 1; do for s in 1003 7203; do sh run_gen2.sh spfocal H2_vs_3MCI10g1 H1@2 "$H2T" $s $c; done; done
}
sph1(){   # H1 among three MCI:10(H1) on the same games (the committed figure -0.94 +- 0.61 is seed 1003, 800 games)
  for c in 0 1; do for s in 1003 7203; do sh run_gen2.sh spfocal H1_vs_3MCI10g1 H1 "" $s $c; done; done
}
"$@"
