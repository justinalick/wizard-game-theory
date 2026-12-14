#!/bin/sh
# solve_root.sh NAME ROOT TARGET ITERS EVALFROM EVALEVERY [stats|nostats] [extra solver flags, e.g. --evalcur]
# One upcard root of deck NAME (binary bin/NAME), linear CFR with the fast terminal evaluation and exact-tie snapping
# (WZ_FAST=1 WZ_SNAP=1e-9), until its NashConv contribution (root probability x conditional NashConv) is <= TARGET at an
# evaluation, or ITERS iterations.  The certificate is then recomputed from the saved profile by `eval` with the
# ORIGINAL mask-based terminal evaluation (WZ_FAST=0): out/TAG_r<ROOT>_cert.json.
# Results: runs/TAG_r<ROOT>.{log.csv,result.json}; with "stats": out/TAG_r<ROOT>_stats.json and tmp/TAG_r<ROOT>_reach.csv.
# TAG = NAME, or $TAG if set (several runs of one deck).  The strategy stays in tmp/TAG_r<ROOT>.avg.strat (temporary, large).
cd "$(dirname "$0")"; NAME=$1; root=$2; TG=$3; IT=$4; EF=$5; EE=$6; ST=$7; T=${TAG:-$NAME}
[ $# -ge 7 ] && shift 7 || shift $#
# W28 and W32: every root also evaluates the current strategy and certifies whichever of the two profiles is better (saves iterations)
case "$T" in w28|w32|*c) [ -z "$NOCUR" ] && set -- "$@" --evalcur ;; esac   # NOCUR=1 switches this off
WZ_ROOT=$root WZ_FAST=${FAST:-1} WZ_SNAP=${SNAP:-1e-9} ./rt.py solve_${T}_r$root bin/$NAME solve --algo lcfr --iters $IT --target $TG --evalfrom $EF --evalevery $EE --out tmp/${T}_r$root --save "$@" >> logs/solve_$T.log 2>&1
mv tmp/${T}_r$root.log.csv tmp/${T}_r$root.result.json runs/
WZ_ROOT=$root WZ_FAST=0 ./rt.py cert_${T}_r$root bin/$NAME eval tmp/${T}_r$root.avg.strat > out/${T}_r${root}_cert.json 2>> logs/solve_$T.log
if [ "$ST" = "stats" ]; then
  WZ_ROOT=$root ./rt.py stats_${T}_r$root bin/$NAME stats tmp/${T}_r$root.avg.strat --json out/${T}_r${root}_stats.json --csv tmp/${T}_r${root}_reach.csv --minreach 1e-7 >> logs/solve_$T.log 2>&1
fi
