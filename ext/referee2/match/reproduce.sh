#!/bin/sh
# reproduce.sh -- every check of the referee (ext/referee2/match), in the order it was run.
# Run from ext/referee2/match. One process at a time. About 3.7 CPU-minutes in total on the original machine.
# Nothing is written outside this directory. The solver is rebuilt from ../../matchgame/mg.c into THIS directory.
set -e
MG=../../matchgame

# 1. Rules: referee engine (rrules.h) against shared/wizard.h on random tricks; Python rules (refmatch.py) against the C engine.
for cfg in "2 2 1 1" "3 2 2 1" "4 5 4 4" "4 6 3 3"; do set -- $cfg
  gcc -O2 -Wall -DRS=$1 -DRR=$2 -DRW=$3 -DRJ=$4 -o validate_rules_$1$2$3$4 validate_rules.c; done
(for b in validate_rules_2211 validate_rules_3221 validate_rules_4544 validate_rules_4633; do nice -n 5 ./$b 500000; done) > validate_rules.log 2>&1
(./validate_rules_2211 emit 100000 2>/dev/null | nice -n 5 python3 validate_py_rules.py 2 2 1 1
 ./validate_rules_3221 emit 100000 2>/dev/null | nice -n 5 python3 validate_py_rules.py 3 2 2 1
 ./validate_rules_4633 emit 100000 2>/dev/null | nice -n 5 python3 validate_py_rules.py 4 6 3 3) > validate_py_rules.log 2>&1

# 2. Dumps. The solver is deterministic: the regenerated M6 dump is byte-identical to runs/m6_main_dump.txt.gz.
mkdir -p dumps
CF="-O3 -march=native -std=gnu11 -Wall -Wno-misleading-indentation -Wno-maybe-uninitialized"
gcc $CF -DWIZ_NS=2 -DWIZ_NR=2 -DWIZ_NW=1 -DWIZ_NJ=1 -DNP=3 -o solver_mg_m6 $MG/mg.c -lm
gcc $CF -DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1 -DNP=3 -o solver_mg_m9 $MG/mg.c -lm
zcat $MG/runs/m6_main_dump.txt.gz > dumps/m6_main_dump_shipped.txt
nice -n 5 ./solver_mg_m6 --plus 1 --ga 2 --iters 2000 --iters-early 2000 --riters 1000 --check 250 --precise --verb 0 \
     --dump dumps/m6_main_dump_regenerated.txt --out m6_main_regenerated.txt > /dev/null
cmp dumps/m6_main_dump_regenerated.txt dumps/m6_main_dump_shipped.txt
nice -n 5 ./solver_mg_m9 --plus 1 --ga 2 --iters 150 --check 50 --tol 6e-4 --iters-early 400 --tol-early 5e-5 --riters 200 \
     --verb 2 --only 0 --precise --dump dumps/m9_r3_000_dump.txt --dumpstate 3 0 0 0 --out m9_state000_regenerated.txt > /dev/null
sha256sum dumps/*.txt > dumps.sha256

# 3. CLAIMS 1, 4 and 5 (M6, whole match, exact integer arithmetic, negative controls A and B): about 85 CPU-seconds.
nice -n 5 python3 m6_check.py $MG/runs/m6_main_dump.txt.gz $MG/runs/m6_main.txt > m6_check_shipped_dump.log 2>&1

# 4. CLAIMS 2 and 3 (M9, last round, level scores; doubles): about 26 CPU-seconds. Then the negative control and
#    the best-continuation table for seat 1 (15 CPU-seconds each).
gcc -O2 -Wall -Wno-misleading-indentation -DRS=3 -DRR=2 -DRW=2 -DRJ=1 -o laststate_m9 laststate.c -lm
gcc -O2 -Wall -Wno-misleading-indentation -DRS=2 -DRR=2 -DRW=1 -DRJ=1 -o laststate_m6 laststate.c -lm
nice -n 5 ./laststate_m9 dumps/m9_r3_000_dump.txt 0 0 0 --hands > m9_state000_referee.log 2>&1
nice -n 5 ./laststate_m9 dumps/m9_r3_000_dump.txt 0 0 0 --devs 1 --perturb 0,2,7 1 0 0.5 > m9_state000_negative_control.log 2>&1
nice -n 5 ./laststate_m9 dumps/m9_r3_000_dump.txt 0 0 0 --devs 1 > m9_state000_seat1_bestcontinuation.log 2>&1

# 5. The C program (used for M9) against the exact Python results on all 19 last-round states of M6.
nice -n 5 python3 crosscheck_c_vs_python_m6.py > crosscheck_c_vs_python_m6.log 2>&1

# 6. Claim 4, robustness to what R does where all-R play never goes (doubles): about 52 CPU-seconds.
nice -n 5 python3 claim4_robustness.py dumps/m6_main_dump_shipped.txt 1e-6 > claim4_robustness.log 2>&1

# 7. Score-state counts by the referee's own enumeration (any play): M6 1/19, M9 1/19/295.
python3 -c "
import refmatch as R
for d in ((2,2,1,1),(3,2,2,1)):
    R.setup(*d); print(d, {t: len(s) for t, s in R.enum_states().items()}, {t: len(R.deals(t)) for t in range(1, R.NROUNDS+1)})" > state_counts.log

# 8. A "decided" M9 last-round state (scores 0/0/90): the solver sets its best-response gains to zero without computing
#    them (mg.c line 439, 444, 454). The referee computes them: about 5 + 27 CPU-seconds.
nice -n 5 ./solver_mg_m9 --plus 1 --ga 2 --iters 150 --check 50 --tol 6e-4 --iters-early 400 --tol-early 5e-5 --riters 200 \
     --verb 2 --only 9 --precise --dump dumps/m9_r3_0_0_9_dump.txt --dumpstate 3 0 0 9 --out m9_state_0_0_90_decided_regenerated.txt > /dev/null
nice -n 5 ./laststate_m9 dumps/m9_r3_0_0_9_dump.txt 0 0 9 > m9_state_0_0_90_decided_referee.log 2>&1

# The dumps (46 MB) and the binaries were deleted after the session; this script rebuilds them. Checksums: dumps.sha256.
