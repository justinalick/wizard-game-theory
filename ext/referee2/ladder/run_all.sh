#!/bin/bash
# run_all.sh -- every command the referee ran for ext/ladder, in order.  Run ONE stage at a time:  bash run_all.sh <stage>
# Stages: analyze build task1 gen2 heur field deals selftest pop capcheck compare
# Every simulation goes through ./cpu.sh (one process at a time, nice -n 5, CPU seconds appended to cpu_ledger.txt).
# cpu_ledger.txt is the verbatim record of what was run on December 14, 2026 (240.7 CPU-seconds in 53 jobs,
# of which 113 for stage capcheck, about 100 for the reruns, 15 for builds and 13 for the analysis scripts).
# Nothing outside this directory is written: binaries and tables are read from ext/ladder, outputs go to rerun/,
# build/, capcheck/ and tmp/ (compiler temporaries).
R="$(cd "$(dirname "$0")" && pwd)"
L="$(cd "$R/../../ladder" && pwd)"
# The engines are the referee's own rebuilds from the stored sources (stage build).  Compiled programs are not
# tracked, so ext/ladder/src/wizsim and ext/ladder/srcx/wizsimx exist only after `sh ../../ladder/reproduce.sh build`;
# on December 14 they were byte-identical to these rebuilds (rerun_checks.txt).  Run stage build first.
W=$R/build/wizsim_ref      # unmodified engine
X=$R/build/wizsimx_ref     # extended engine
for b in $W $X; do [ -x $b ] || [ "$1" = build ] || [ "$1" = analyze ] || [ "$1" = compare ] || [ "$1" = capcheck ] || { echo "missing $b: run 'bash run_all.sh build' first" >&2; exit 1; }; done
TB="--tables $L/src/tables"
H2T="--t2 $L/gen2/h2_n4.tbl"
CF="-O3 -march=native -std=gnu11 -Wall -Wextra -Wno-unused-function -Wno-misleading-indentation -Wno-parentheses"
mkdir -p $R/rerun $R/build $R/tmp $R/capcheck

analyze(){      # 2 CPU-s: every figure of the verdict table, and the referee's own analyses (sections [R])
  cd $R && ./cpu.sh analysis python3 -I referee.py > results_referee.txt
  python3 -I explore_pos.py > explore_pos.txt        # all-H1 baseline by position and physical seat against the long-run table
  python3 -I explore_base.py > explore_base.txt      # all-H1 and all-H2 baseline tables on common deals, by seed
  # (python3 -I peakmem.py runs referee.py once more and prints its peak memory: 190 MB)
}
build(){        # 6 CPU-s: rebuild both engines from the stored sources; compare_reruns.sh compares the binaries
  ( cd $L/src  && TMPDIR=$R/tmp $R/cpu.sh build_wizsim  gcc $CF -o $R/build/wizsim_ref  main.c hook_default.c -lm )
  ( cd $L/srcx && TMPDIR=$R/tmp $R/cpu.sh build_wizsimx gcc $CF -o $R/build/wizsimx_ref main.c hook_default.c -lm )
}
task1(){        # 42 CPU-s.  First: the rerun the brief asks for (REPORT.md Section 8, 30 games instead of 250)
  cd $R/rerun
  $R/cpu.sh rerun_MCI160_s8101_first30 $W play --n 4 --games 30 --seed 8101 --players MCI:160,H1,H1,H1 --baseline H1 $TB --tag ref_MCI160_s8101_first30 --out $R/rerun/summary_MCI160_s8101_first30.csv --gcsv $R/rerun/g_MCI160_s8101_first30.csv --rounds-csv $R/rerun/rounds_MCI160_s8101_first30.csv > $R/rerun/MCI160_s8101_first30.log 2>&1
  seg(){ # engine K seed g0 games   (W = unmodified engine from game 0;  X = extended engine with --g0, default tables)
    tag=MCI$2_s$3_g$4_n$5
    if [ $1 = W ]; then $R/cpu.sh rerun_$tag $W play --n 4 --games $5 --seed $3 --players MCI:$2,H1,H1,H1 --baseline H1 $TB --gcsv $R/rerun/g_$tag.csv > $R/rerun/$tag.log 2>&1
    else $R/cpu.sh rerun_$tag $X play --n 4 --games $5 --g0 $4 --seed $3 --players MCI:$2,H1,H1,H1 --baseline H1 $TB --gcsv $R/rerun/g_$tag.csv > $R/rerun/$tag.log 2>&1; fi; }
  seg X 160 8101 245 5; seg W 160 8102 0 5; seg X 160 8102 245 5
  seg W 80 8101 0 10;   seg X 80 8102 390 10; seg X 40 8101 390 10; seg W 40 8102 0 10
}
gen2(){         # 25 CPU-s.  First: the rerun the brief asks for (REPORT.md Section 8, 40 games instead of 1,500)
  cd $R/rerun
  $R/cpu.sh rerun_MCI10g2_vs_3H2_s7103_first40 $X play --n 4 --games 40 --seed 7103 --players MCI:10@2,H1@2,H1@2,H1@2 --baseline H1@2 $H2T $TB --tag ref_MCI10g2_vs_3H2_s7103_first40 --out $R/rerun/summary_MCI10g2_vs_3H2_s7103_first40.csv --gcsv $R/rerun/g_MCI10g2_vs_3H2_s7103_first40.csv > $R/rerun/MCI10g2_vs_3H2_s7103_first40.log 2>&1
  run(){ # tag K seed games g0
    $R/cpu.sh rerun_$1 $X play --n 4 --games $4 --g0 $5 --seed $3 --players MCI:$2@2,H1@2,H1@2,H1@2 --baseline H1@2 $H2T $TB --tag ref_$1 --out $R/rerun/summary_$1.csv --gcsv $R/rerun/g_$1.csv > $R/rerun/$1.log 2>&1; }
  run MCI10g2_vs_3H2_s7103_g490_509 10 7103 20 490      # across the boundary of chunks 0 and 1
  run MCI10g2_vs_3H2_s1001_first40 10 1001 40 0
  run MCI20g2_vs_3H2_s1001_first40 20 1001 40 0
  run MCI20g2_vs_3H2_s7104_first40 20 7104 40 0
  # the H2 table from the logged sample (command of ext/ladder/run_gen2.sh, stage fit)
  $R/cpu.sh refit_h2 $X fit --n 4 --log $L/gen2/pop_MCI10.bin --init $L/src/tables/h1_n4.tbl --prior $L/src/tables/h1_n4.tbl --iters 30 --damp 0.5 --out $R/rerun/h2_n4_refit.tbl > $R/rerun/fit_h2_refit.log 2>&1
  # committed generation-1 files, first 20 games
  c1(){ $R/cpu.sh rerun_gen1_MCI$1_s$2_first20 $W play --n 4 --games 20 --seed $2 --players MCI:$1,H1,H1,H1 --baseline H1 $TB --gcsv $R/rerun/g_gen1_MCI$1_s$2_first20.csv > $R/rerun/gen1_MCI$1_s$2_first20.log 2>&1; }
  c1 10 1001; c1 10 7103; c1 20 1001; c1 20 7104
}
heur(){         # 14 CPU-s: the four H2 heuristic tournaments of claim 3, complete (10,000 games each)
  cd $R/rerun
  for s in 9201 9202; do
    $R/cpu.sh rerun_h2_vs_3H1_s$s $X play --n 4 --games 10000 --seed $s --players H1@2,H1,H1,H1 --baseline H1 $H2T $TB --tag ref_h2_vs_3H1_s$s --out $R/rerun/summary_heur.csv --gcsv $R/rerun/g_h2_vs_3H1_s$s.csv > $R/rerun/h2_vs_3H1_s$s.log 2>&1
    $R/cpu.sh rerun_H1_vs_3h2_s$s $X play --n 4 --games 10000 --seed $s --players H1,H1@2,H1@2,H1@2 --baseline H1@2 $H2T $TB --tag ref_H1_vs_3h2_s$s --out $R/rerun/summary_heur.csv --gcsv $R/rerun/g_H1_vs_3h2_s$s.csv > $R/rerun/H1_vs_3h2_s$s.log 2>&1
  done
}
field(){        # 15 CPU-s: segments of the search-field runs of claim 5
  cd $R/rerun
  $R/cpu.sh rerun_self_s1003_first15 $W play --n 4 --games 15 --seed 1003 --players MCI:10 $TB --games-csv $R/rerun/games_self_s1003_first15.csv > $R/rerun/self_s1003_first15.log 2>&1
  $R/cpu.sh rerun_self_s7203_g200_n15 $X play --n 4 --games 15 --g0 200 --seed 7203 --players MCI:10 $TB --games-csv $R/rerun/games_self_s7203_g200_n15.csv > $R/rerun/self_s7203_g200_n15.log 2>&1
  sp(){ $R/cpu.sh rerun_gsp_$1_s$4_g$5_n$6 $X play --n 4 --games $6 --g0 $5 --seed $4 --players $2,MCI:10,MCI:10,MCI:10 $3 $TB --gcsv $R/rerun/gsp_$1_s$4_g$5_n$6.csv > $R/rerun/gsp_$1_s$4_g$5_n$6.log 2>&1; }
  sp H1 H1 "" 1003 0 15; sp MCI20g2 MCI:20@2 "$H2T" 7203 200 15; sp H2 H1@2 "$H2T" 7203 0 15; sp MCI10g2 MCI:10@2 "$H2T" 1003 200 15
}
deals(){        # 2 CPU-s: trump and upcard of every round, to compare the deals of runs that are paired with each other
  cd $R/rerun
  $R/cpu.sh deals_gen1_s7103 $W play --n 4 --games 10 --seed 7103 --players MCI:10,H1,H1,H1 --baseline H1 $TB --rounds-csv $R/rerun/rounds_gen1_s7103_first10.csv > /dev/null 2>&1
  $R/cpu.sh deals_gen2_s7103 $X play --n 4 --games 10 --seed 7103 --players MCI:10@2,H1@2,H1@2,H1@2 --baseline H1@2 $H2T $TB --rounds-csv $R/rerun/rounds_gen2_s7103_first10.csv > /dev/null 2>&1
  $R/cpu.sh deals_self_s1003 $W play --n 4 --games 5 --seed 1003 --players MCI:10 $TB --rounds-csv $R/rerun/rounds_self_s1003_first5.csv > /dev/null 2>&1
  $R/cpu.sh deals_H1sp_s1003 $W play --n 4 --games 5 --seed 1003 --players H1,MCI:10,MCI:10,MCI:10 $TB --rounds-csv $R/rerun/rounds_H1_vs_3MCI10_s1003_first5.csv > /dev/null 2>&1
}
selftest(){     # 2 CPU-s: the engine's own tests (T6 = sampled deals do not leak hidden cards)
  cd $R/rerun && $R/cpu.sh engine_selftest $W test $TB > $R/rerun/wizsim_test.log 2>&1
}
pop(){          # 2 CPU-s: three short segments of the calibration sample (seed 51001)
  cd $R
  for spec in "0 3" "998 4" "1997 3"; do set -- $spec
    $R/cpu.sh poplog_i0_$1 $X poplog --n 4 --players MCI:10 --rounds $2 --i0 $1 --seed 51001 $TB --out $R/rerun/pop_MCI10_i0_$1.bin > $R/rerun/pop_MCI10_i0_$1.log 2>&1
  done
}
capcheck(){     # 121 CPU-s: the cap of 4,096 deals on the K = 160 bid pool.
  # capcheck/src is a copy of ext/ladder/src with passive counters, an optional -DMAXKB and --g0 (capcheck/capcheck.diff).
  cd $R/capcheck/src
  # (wizsim_cap4096 was built before --g0 was added to the copy; it was only run from game 0)
  TMPDIR=$R/tmp $R/cpu.sh build_capcheck_4096 gcc $CF -o $R/capcheck/wizsim_cap4096 main.c hook_default.c -lm
  TMPDIR=$R/tmp $R/cpu.sh build_capcheck_8192 gcc $CF -DMAXKB=8192 -o $R/capcheck/wizsim_cap8192 main.c hook_default.c -lm
  cd $R/capcheck
  P="--seed 8101 --players MCI:160,H1,H1,H1 --baseline H1 $TB"
  $R/cpu.sh capcheck_4096_10games $R/capcheck/wizsim_cap4096 play --n 4 --games 10 $P --gcsv $R/capcheck/g_cap4096_s8101_first10.csv > cap4096.log 2> cap4096.err
  $R/cpu.sh capcheck_8192_10games $R/capcheck/wizsim_cap8192 play --n 4 --games 10 $P --gcsv $R/capcheck/g_cap8192_s8101_first10.csv > cap8192.log 2> cap8192.err
  $R/cpu.sh capcheck_8192_40games $R/capcheck/wizsim_cap8192 play --n 4 --games 40 $P --gcsv $R/capcheck/g_cap8192_s8101_first40.csv > cap8192_40.log 2> cap8192_40.err
  $R/cpu.sh capcheck_8192_g38_n102 $R/capcheck/wizsim_cap8192 play --n 4 --games 102 --g0 38 $P --gcsv $R/capcheck/g_cap8192_s8101_g38_139.csv > cap8192_g38.log 2> cap8192_g38.err
  python3 -I analyze_capcheck.py > capcheck_results.txt
}
compare(){      # file comparisons only
  cd $R && sh compare_reruns.sh > rerun_checks.txt
}
"$@"
