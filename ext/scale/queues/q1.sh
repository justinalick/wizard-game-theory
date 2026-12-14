#!/bin/sh
# queue 1: baselines with the ORIGINAL solver binary (regression of W16 PIMC / PIMC-B, W20 PIMC, new W20 PIMC-B)
cd "$(dirname "$0")/.."
for g in w16 w20; do
  for b in pimc pimcb; do
    ./rt.py orig_${g}_${b}_gen bin/orig_$g base $b tmp/${g}_$b.strat 2> logs/orig_${g}_${b}_gen.log
    ./rt.py orig_${g}_${b}_eval bin/orig_$g eval tmp/${g}_$b.strat --decomp > out/orig_${g}_${b}_eval.json 2> logs/orig_${g}_${b}_eval.log
  done
done
echo done > logs/q1.done
