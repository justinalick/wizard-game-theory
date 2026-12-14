#!/bin/sh
# pimc_root.sh NAME ROOT : open-hand search baselines on one upcard root: PIMC (uniform worlds) and PIMC-B (worlds weighted
# by the PIMC probability of the other players' bids), each used by all three seats, with exact values and best responses.
cd "$(dirname "$0")"; NAME=$1; root=$2
WZ_ROOT=$root ./rt.py pimcgen_${NAME}_r$root bin/$NAME base pimcb tmp/${NAME}_r${root}_pimcb.strat --pimc tmp/${NAME}_r${root}_pimc.strat 2>> logs/pimc_$NAME.log
for b in pimc pimcb; do
  WZ_ROOT=$root ./rt.py pimceval_${NAME}_r${root}_$b bin/$NAME eval tmp/${NAME}_r${root}_$b.strat --decomp > out/${NAME}_r${root}_${b}_eval.json 2>> logs/pimc_$NAME.log
done
rm -f tmp/${NAME}_r${root}_pimc.strat tmp/${NAME}_r${root}_pimcb.strat
