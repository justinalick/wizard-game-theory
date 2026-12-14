#!/bin/sh
# Extra stages (run after run_all.sh).  Runs that were stopped by a CPU cap are written with the iteration count they reached.  Usage: sh run_extra.sh [stage ...]   Stages: valid2 (runs w11b too) m9f d10 sizes m9more w11b
cd "$(dirname "$0")"; mkdir -p logs out
N="nice -n 10"
stage_d10(){   # 10-card deck (2 suits x 4 ranks + 1 Wizard + 1 Jester): hand size 3 with a turned-up card
  : > logs/d10.log
  for g in d10r1 d10r2; do for b in uni heu pimc pimcb; do $N ./bin/$g base $b out/${g}_base_$b.json >> logs/d10.log 2>&1; done; done
  for s in 1 2 3; do echo "mz    $($N ./bin/d10r2 hash $s)" >> logs/d10.log; echo "naive $($N ./bin/naive_d10r2 eval $s)" >> logs/d10.log; done
  $N ./bin/d10r3 base heu out/d10r3_base_heu.json >> logs/d10.log 2>&1
  MZ_NOSTATS=1 MZ_NOBIDONLY=1 $N ./bin/d10r3 base uni out/d10r3_base_uni.json >> logs/d10.log 2>&1; touch out/d10r3_base_uni.nobid
  for b in pimc pimcb; do MZ_CAP=130e6 $N ./bin/d10r3 base $b out/d10r3_base_$b.json >> logs/d10.log 2>&1; done
}
stage_valid2(){   # sparse random profiles (many zero probabilities): exercises pruning in mz.c
  : > logs/valid_sparse_m9r2.log; : > logs/valid_sparse_m9r3.log
  for s in 1 2 3 4 5 6; do
    echo "mz    $($N ./bin/m9r2 hash $s sparse)" >> logs/valid_sparse_m9r2.log
    echo "naive $($N ./bin/naive_m9r2 eval $s sparse)" >> logs/valid_sparse_m9r2.log
    echo "naive $($N ./bin/naive_m9r2 br $s sparse)" >> logs/valid_sparse_m9r2.log
  done
  for s in 1 2 3 4; do
    echo "mz    $($N ./bin/m9r3 hash $s sparse)" >> logs/valid_sparse_m9r3.log
    echo "naive $($N ./bin/naive_m9r3 eval $s sparse)" >> logs/valid_sparse_m9r3.log
    echo "naive $($N ./bin/naive_m9r3 br $s sparse)" >> logs/valid_sparse_m9r3.log
  done
  stage_w11b
}
stage_w11b(){     # validation (d) again with quadratic averaging (linear CFR stopped at 0.0044 in run_all.sh)
  $N ./bin/w11r2 solve 1185 lin2 1 0 out/w11r2_B.json 100 > logs/w11r2_B.log   # was MZ_MAXCPU=60
}
stage_m9f(){      # M9 round 3: quadratic averaging from the uniform start, keeping the best of checkpoints every 20 iterations
  $N ./bin/m9r3 solve 154 lin2 1 0    out/m9r3_F.json 20 > logs/m9r3_F.log   # was MZ_MAXCPU=65
}
stage_m9more(){   # M9 round 3: two more runs with quadratic averaging from random starting points
  :
  $N ./bin/m9r3 solve 161 lin2 2 0.02 out/m9r3_D.json 25 > logs/m9r3_D.log   # was MZ_MAXCPU=100
  $N ./bin/m9r3 solve 156 lin4 3 0.02 out/m9r3_E.json 25 > logs/m9r3_E.log   # was MZ_MAXCPU=100
}
stage_sizes(){
  : > out/sizes.jsonl
  for g in m9r1 m9r2 m9r3 m12r1 m12r2 w11r2 d10r2; do $N ./bin/$g size >> out/sizes.jsonl; done
  MZ_CAP=130e6 $N ./bin/d10r3 size >> out/sizes.jsonl
}
[ $# -eq 0 ] && set -- valid2 m9f d10 sizes m9more
for st in "$@"; do echo "$(date +%T) start $st" >> logs/pipeline.log; stage_$st; echo "$(date +%T) done $st" >> logs/pipeline.log; done
