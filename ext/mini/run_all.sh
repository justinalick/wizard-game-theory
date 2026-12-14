#!/bin/sh
# Full pipeline, one process at a time, everything seeded.  Usage: sh run_all.sh [stage ...]
# Stages: valid s9 s12 w11 base large.   Logs in logs/, results in out/.   Further stages: run_extra.sh.
cd "$(dirname "$0")"; mkdir -p logs out
N="nice -n 10"
stage_valid(){
  $N ./bin/naive_m9r3 tricks 1000000 7  >  logs/valid_tricks.log
  $N ./bin/naive_m12r2 tricks 1000000 8 >> logs/valid_tricks.log
  : > logs/valid_m9r2.log; : > logs/valid_m9r3.log
  for s in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
    echo "mz    $($N ./bin/m9r2 hash $s)" >> logs/valid_m9r2.log
    echo "naive $($N ./bin/naive_m9r2 eval $s)" >> logs/valid_m9r2.log
    if [ $s -le 5 ]; then echo "naive $($N ./bin/naive_m9r2 br $s)" >> logs/valid_m9r2.log; fi
  done
  for s in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
    echo "mz    $($N ./bin/m9r3 hash $s)" >> logs/valid_m9r3.log
    echo "naive $($N ./bin/naive_m9r3 eval $s)" >> logs/valid_m9r3.log
    if [ $s -le 2 ]; then echo "naive $($N ./bin/naive_m9r3 br $s)" >> logs/valid_m9r3.log; fi
  done
}
stage_s9(){
  # The first eight runs were made before the solver kept the best checkpoint: MZ_LAST=1 reproduces them (average of the last iteration).
  # Runs that were stopped by a CPU cap (MZ_MAXCPU, given in the comments) are written here with the iteration count they reached.
  MZ_LAST=1 MZ_DUMPNAME=out/m9r1_A.name $N ./bin/m9r1 solve 20000 lin  1 0    out/m9r1_A.json 5000 > logs/m9r1_A.log
  MZ_LAST=1 $N ./bin/m9r1 solve 20000 lin2 1 0    out/m9r1_B.json 5000 > logs/m9r1_B.log
  MZ_LAST=1 $N ./bin/m9r1 solve 20000 lin  2 0.02 out/m9r1_C.json 5000 > logs/m9r1_C.log
  MZ_LAST=1 $N ./bin/m9r2 solve 800 lin  1 0    out/m9r2_A.json 100 > logs/m9r2_A.log
  MZ_LAST=1 $N ./bin/m9r2 solve 800 lin2 1 0    out/m9r2_B.json 100 > logs/m9r2_B.log
  MZ_LAST=1 $N ./bin/m9r2 solve 800 lin  2 0.02 out/m9r2_C.json 100 > logs/m9r2_C.log
  MZ_LAST=1 $N ./bin/m9r3 solve 659 lin  1 0    out/m9r3_A.json 100 > logs/m9r3_A.log   # was MZ_MAXCPU=270
  MZ_LAST=1 $N ./bin/m9r3 solve 217 lin2 1 0    out/m9r3_B.json 100 > logs/m9r3_B.log   # was MZ_MAXCPU=90
  $N ./bin/m9r3 solve 145 lin  2 0.02 out/m9r3_C.json 100 > logs/m9r3_C.log             # was MZ_MAXCPU=90
}
stage_s12(){
  MZ_DUMPNAME=out/m12r1_A.name $N ./bin/m12r1 solve 20000 lin  1 0    out/m12r1_A.json 5000 > logs/m12r1_A.log
  $N ./bin/m12r1 solve 20000 lin2 1 0    out/m12r1_B.json 5000 > logs/m12r1_B.log
  $N ./bin/m12r1 solve 20000 lin  2 0.02 out/m12r1_C.json 5000 > logs/m12r1_C.log
  $N ./bin/m12r2 solve 1295 lin  1 0    out/m12r2_A.json 200 > logs/m12r2_A.log   # was MZ_MAXCPU=100
  $N ./bin/m12r2 solve 584  lin2 1 0    out/m12r2_B.json 200 > logs/m12r2_B.log   # was MZ_MAXCPU=45
  $N ./bin/m12r2 solve 483  lin  2 0.02 out/m12r2_C.json 200 > logs/m12r2_C.log   # was MZ_MAXCPU=45
}
stage_w11(){
  $N ./bin/w11r2 solve 1211 lin 1 0 out/w11r2_A.json 200 > logs/w11r2_A.log   # was MZ_MAXCPU=60
}
stage_base(){
  : > logs/base.log
  for g in m9r1 m9r2 m9r3 m12r1 m12r2 w11r2; do for b in uni heu pimc pimcb; do
    $N ./bin/$g base $b out/${g}_base_$b.json >> logs/base.log 2>&1
  done; done
}
stage_large(){
  : > logs/large.log
  $N ./bin/m12r3 base heu out/m12r3_base_heu.json >> logs/large.log 2>&1
  $N ./bin/m12r4 base heu out/m12r4_base_heu.json >> logs/large.log 2>&1
  # NOT FINISHED in the reported run: stopped by hand after 68 CPU-seconds without a result (six full traversals of M12 round 3).
  # MZ_NOSTATS=1 MZ_NOBIDONLY=1 $N ./bin/m12r3 base uni out/m12r3_base_uni.json >> logs/large.log 2>&1
}
[ $# -eq 0 ] && set -- valid s9 s12 w11 base large
for st in "$@"; do echo "$(date +%T) start $st" >> logs/pipeline.log; stage_$st; echo "$(date +%T) done $st" >> logs/pipeline.log; done
