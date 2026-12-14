#!/bin/sh
# usage: run_analysis.sh <game> <equilibrium strategy file> <tag> NS NR NW NJ
# Baselines, exploitability, cross-play, inference and structure for one solved instance (all exact traversals).
G=$1; EQ=$2; T=$3
cd "$(dirname "$0")"
B=bin/$G
$B eval $EQ --decomp --roots > out/${T}_eq_eval.json
$B stats $EQ --json out/${T}_eq_stats.json --csv out/${T}_eq_infosets.csv --minreach 1e-9
python3 analyze.py $4 $5 $6 $7 out/${T}_eq_infosets.csv out/${T}_structure.txt
for b in random myopic pimc pimcb; do
  $B base $b out/${T}_$b.strat
  $B eval out/${T}_$b.strat --decomp > out/${T}_${b}_eval.json
  $B cross $EQ out/${T}_$b.strat > out/${T}_${b}_cross.json
  $B stats out/${T}_$b.strat --json out/${T}_${b}_stats.json
  $B agree $EQ out/${T}_$b.strat > out/${T}_${b}_agree.json
done
$B infer $EQ > out/${T}_infer.json
echo done > out/${T}_analysis.done
