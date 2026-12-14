#!/bin/sh
# reproduce.sh -- every check of the referee (ext/referee2/small), in the order it was run.  One process at a time,
# every compute step through ./rt.py (nice -n 5; CPU, wall, peak memory appended to cpu_ledger.csv).
# CPU seconds measured on Dec 14 2026 are in the comments.  Peak memory 648 MB (the referee's evaluator on W24).
# Nothing outside this directory is written.  Inputs read: ext/mini/mz.c, shared/wizard.h, and the snapshot of
# ext/scale sources kept in scale/src/ (taken 05:26 UTC, md5 in scale/src/MD5SUMS.txt).
set -e
cd "$(dirname "$0")"
SH=../../../../shared

# =========================== Part A: ext/mini (M9 = 3 suits x 2 ranks + 2 Wizards + 1 Jester) ===========================
cd mini; mkdir -p bin out logs
CF="-O3 -march=native -std=gnu11 -Wall -Wextra -Wno-misleading-indentation -Wno-unused-parameter"
M9="-DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1"
# (0) the agent's source, unmodified, rebuilds to the agent's binaries: md5 of orig/m9r3, orig/m9r2 = ext/mini/bin/m9r3, m9r2
( cd orig && gcc $CF $M9 -DR=3 mz.c -o m9r3 -lm && gcc $CF $M9 -DR=2 mz.c -o m9r2 -lm ) 2>/dev/null
md5sum orig/m9r3 orig/m9r2 ../../../mini/bin/m9r3 ../../../mini/bin/m9r2
# (1) copy of mz.c with a dump of the certified profile (83 lines added, none changed), same compiler flags
python3 mk_mz_dump.py
for r in 2 3; do gcc $CF -I$SH $M9 -DR=$r mz_dump.c -o bin/m9r${r}d -lm 2>/dev/null; done
MZ_DUMP=out/m9r3_F.dump python3 ../rt.py mini_m9r3_F_solve_dump ./bin/m9r3d solve 154 lin2 1 0 out/m9r3_F.json 20 > logs/m9r3_F.log 2>&1          # 80 s; the agent's `sh run_extra.sh m9f`
MZ_LAST=1 MZ_DUMP=out/m9r2_A.dump python3 ../rt.py mini_m9r2_A_solve_dump ./bin/m9r2d solve 800 lin 1 0 out/m9r2_A.json 100 > logs/m9r2_A.log 2>&1  # 13 s; the agent's run_all.sh stage s9
# (2) own rules against shared/wizard.h, exhaustive per deck
for d in "m9 3 2 2 1 3" "t11 3 2 2 3 3" "w20 4 4 2 2 2" "w24 4 5 2 2 2" "d24 4 4 4 4 2" "r60 4 13 4 4 2"; do set -- $d
  gcc -O2 -Wall -Wextra -I$SH -DWIZ_NS=$2 -DWIZ_NR=$3 -DWIZ_NW=$4 -DWIZ_NJ=$5 -DHMAX=$6 rules_test.c -o bin/rules_test_$1; done
for d in m9 t11 w20 w24 d24 r60; do ./bin/rules_test_$d; done > out/rules_test.txt                                                                 # 1 s
# (3) own evaluator and exact best response, reading only the dumps
RF="-O3 -march=native -std=gnu11 -Wall -Wextra -Wno-misleading-indentation"
for g in "m9r2 3 2 2 1 2" "m9r3 3 2 2 1 3" "w11r2 3 3 1 1 2" "t11r2 3 2 2 3 2" "w24r2 4 5 2 2 2"; do set -- $g
  gcc $RF -DRW_NS=$2 -DRW_NR=$3 -DRW_NW=$4 -DRW_NJ=$5 -DR=$6 refeval.c -o bin/refeval_$1 -lm 2>/dev/null; done
python3 ../rt.py mini_refeval_m9r3_F ./bin/refeval_m9r3 out/m9r3_F.dump --count --reach out/m9r3_F.reach --qout out/m9r3_F.q1 1 > out/m9r3_F.refeval.json 2> logs/refeval_m9r3_F.log   # 3 s
python3 ../rt.py mini_refeval_m9r2_A ./bin/refeval_m9r2 out/m9r2_A.dump --count --reach out/m9r2_A.reach > out/m9r2_A.refeval.json 2> logs/refeval_m9r2_A.log                        # 1 s
python3 compare_mini.py > out/compare_mini.txt
# (4) negative controls on the round-3 dump (one line changed each time)
python3 perturb.py out/m9r3_F.dump out/m9r3_F.reach out/m9r3_F.flip.dump 1 2 flip > out/negctl_flip.txt          # largest-reach pure decision: payoff-IRRELEVANT, nothing may change
python3 ../rt.py mini_refeval_negctl_flip ./bin/refeval_m9r3 out/m9r3_F.flip.dump > out/m9r3_F.flip.refeval.json 2>> logs/negctl.log
python3 perturb_q.py out/m9r3_F.dump out/m9r3_F.q1 out/m9r3_F.flipq.dump 3 flip > out/negctl_flipq.txt           # payoff-relevant decision chosen from the Q-values
python3 ../rt.py mini_refeval_negctl_flipq ./bin/refeval_m9r3 out/m9r3_F.flipq.dump > out/m9r3_F.flipq.refeval.json 2>> logs/negctl.log
python3 perturb_q.py out/m9r3_F.dump out/m9r3_F.q1 out/m9r3_F.epsq.dump 3 eps 0.001 > out/negctl_epsq.txt        # the same decision, probability 0.001 moved
python3 ../rt.py mini_refeval_negctl_epsq ./bin/refeval_m9r3 out/m9r3_F.epsq.dump > out/m9r3_F.epsq.refeval.json 2>> logs/negctl.log
cd ..

# =========================== Part B: ext/scale ===========================
cd scale; mkdir -p bin tmp out logs
F="-O3 -march=native -Wall -Wextra -Wno-misleading-indentation -Wno-unused-function -Wno-maybe-uninitialized -Isrc"   # flags of ext/scale/build.sh
W24="-DWIZ_NS=4 -DWIZ_NR=5 -DWIZ_NW=2 -DWIZ_NJ=2"
gcc $F $W24 -DNP=3 -DR=2 src/wz2.c -o bin/w24 -lm
gcc -O3 -march=native -Isrc $W24 -DR=2 src/naive_sub.c -o bin/naive_w24 -lm                                         # flags of ext/scale/naive_check.sh
# (6) W24 suited root with the agent's settings, certificate, dump, brute force on turned-up card 0
sh run_w24.sh                                                                                                       # 33 + 1 + 1 + 98 s
# (7) card-set width: 32-bit build, high-bit 64-bit build, and a truncation control
python3 mk_width_variants.py
for v in w32 hi hi_trunc; do gcc $F $W24 -DNP=3 -DR=2 src/wz2_$v.c -o bin/w24_$v -lm; done
sh run_width.sh; python3 compare_width.py > out/compare_width.txt                                                    # 32 + 32 s
for v in w24 w24_hi w24_hi_trunc; do WZ_ROOT=0 WZ_FAST=0 WZ_SNAP=1e-9 python3 ../rt.py scale_${v}_short bin/$v solve --algo lcfr --iters 10 --evalfrom 10 --evalevery 10 --out tmp/short_$v > logs/short_$v.log 2>&1; done   # 2 + 2 + 1 s
# (8) isomorphism of suited turn-ups, numerically: relabelled strategy on the physical turned-up card suit 2 rank 2
sh run_iso.sh                                                                                                       # 3 + 98 s
# (9) cost law
python3 refit.py > out/refit.txt
# three-way tests of the referee's evaluator on the scale agent's CSV format (solver `eval`, naive_sub.c, refeval.c), all roots
for g in "w11 3 3 1 1" "t11 3 2 2 3"; do set -- $g; D="-DWIZ_NS=$2 -DWIZ_NR=$3 -DWIZ_NW=$4 -DWIZ_NJ=$5"
  gcc $F $D -DNP=3 -DR=2 src/wz2.c -o bin/$1 -lm; gcc -O3 -march=native -Isrc $D -DR=2 src/naive_sub.c -o bin/naive_$1 -lm
  WZ_FAST=1 WZ_SNAP=1e-9 python3 ../rt.py scale_$1_all_solve bin/$1 solve --algo lcfr --iters 40 --evalfrom 40 --evalevery 40 --out tmp/$1_all --save > logs/$1_all_solve.log 2>&1
  WZ_FAST=0 python3 ../rt.py scale_$1_all_cert bin/$1 eval tmp/$1_all.avg.strat > out/$1_all_cert.json
  python3 ../rt.py scale_$1_all_dump bin/$1 dump tmp/$1_all.avg.strat tmp/$1_all.csv
  python3 ../rt.py scale_$1_naive bin/naive_$1 tmp/$1_all.csv > out/$1_all_naive.json
  python3 ../rt.py scale_$1_refeval ../mini/bin/refeval_$1r2 tmp/$1_all.csv --csv > out/$1_all_refeval.json 2> logs/$1_refeval.log; done   # 15 s in all
# the referee's own evaluator on the W24 suited root, turned-up card 0 (9,085,230 deals)
python3 ../rt.py scale_w24_refeval_u0 ../mini/bin/refeval_w24r2 tmp/w24_r0.csv --csv --upcard 0 --bcap 2900000 > out/w24_refeval_suited_rank0.json 2> logs/w24_refeval_u0.log
python3 compare_w24.py > out/compare_w24.txt
cd ..
awk -F, '{s+=$2} END {printf "referee CPU in the ledger: %.0f s\n", s}' cpu_ledger.csv
