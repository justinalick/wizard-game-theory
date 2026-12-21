#!/bin/sh
# real_root.sh ROOT CTARGET MAXITER [EVALEVERY]
# One upcard root of the REAL deck (4 x 13 + 4 Wizards + 4 Jesters, binary bin/r60): root 0 = suited upcard, 14 = Jester upcard.
# Two-table mode (regrets and current strategy, 16 bytes per entry + 2 for best responses = 4.1 GB), fast terminal
# evaluation and snapping for the iterations, the current strategy evaluated every EVALEVERY (default 10) iterations and
# the best one seen written to $WIZ_TMP/r60_r<ROOT>.best.strat. Stops at conditional NashConv <= CTARGET or MAXITER.
# WIZ_TMP defaults to $HOME/wizard-scratch/real60. Relative paths are relative to ext/scale.
# Hard cap on address space (ulimit -v 5.8 GB), and no start with less than 5.5 GB of memory available.
set -e
cd "$(dirname "$0")"; root=$1; CT=$2; IT=$3; EE=${4:-10}
W=${WIZ_TMP:-"$HOME/wizard-scratch/real60"}
mkdir -p -- "$W" logs runs
ulimit -v 5800000
avail=$(free -m | awk '/^Mem:/{print $7}')
if [ "$avail" -lt 5500 ]; then echo "root $root: only $avail MB available, not started" | tee -a logs/real60.log; exit 3; fi
echo "root $root: start with $avail MB available" >> logs/real60.log
WZ_ROOT=$root WZ_FAST=1 WZ_SNAP=1e-9 RT_NICE=5 ./rt.py "solve_r60_r$root" bin/r60 solve --algo lcfr --iters "$IT" --ctarget "$CT" --evalfrom "$EE" --evalevery "$EE" --noavg --savebest --out "$W/r60_r$root" >> logs/real60.log 2>&1
cp -- "$W/r60_r$root.log.csv" "$W/r60_r$root.result.json" runs/
