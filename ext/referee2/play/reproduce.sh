#!/bin/sh
# reproduce.sh -- every check of ext/referee2/play in the order it was made. Run from ext/referee2/play.
# One compute process at a time, niced. "CPU" = user seconds measured on the shared two-core machine.
# Usage: ./reproduce.sh [step ...]   (no argument: all steps). Steps: rules verify pyverify compare complete
#        random completions controls kingmaker offpath repair misc clean
set -e
T2=../../theory2
SH=../../../shared
STEPS=${*:-rules verify pyverify compare complete random completions controls kingmaker offpath repair misc}
has() { case " $STEPS " in *" $1 "*) return 0;; *) return 1;; esac; }

if has rules; then          # CPU 3 s -> validate_rules.log, validate_rules_python.log
  for d in "2 2 2 1" "3 2 1 1" "3 3 1 1" "4 13 4 4"; do set -- $d
    gcc -O2 -DWIZ_NS=$1 -DWIZ_NR=$2 -DWIZ_NW=$3 -DWIZ_NJ=$4 -I$SH -o validate_rules_$1$2$3$4 validate_rules.c; done
  gcc -O2 -I$SH -o test_engine_ref $SH/test_engine.c
  { for d in 2221 3211 3311; do nice -n 5 ./validate_rules_$d exhaustive; nice -n 5 ./validate_rules_$d random 300000; done
    nice -n 5 ./validate_rules_41344 random 300000
    nice -n 5 ./test_engine_ref tricks 300000 | nice -n 5 ./validate_rules_41344 stdin
    nice -n 5 ./test_engine_ref tricks 300000 | nice -n 5 python3 -I $SH/crosscheck.py | tail -1; } > validate_rules.log
  { for d in 2221 3211 3311; do ./validate_rules_$d dump | nice -n 5 python3 -I pyref.py rules-vectors; done
    ./test_engine_ref tricks 100000 | nice -n 5 python3 -I pyref.py rules-tricks; } > validate_rules_python.log
fi
if has verify; then         # CPU 3 s -> verify_all.log (RESULT, BRUTE, CLS, T1CARD lines), onpath/*.k
  ./run_verify.sh
fi
if has pyverify; then       # CPU 45 s (43 s for W11) -> pyverify_ne7.log pyverify_ne8.log pyverify_ne11.log
  nice -n 5 python3 -I pyref.py verify $T2/ne7/p_u*.txt > pyverify_ne7.log
  nice -n 5 python3 -I pyref.py verify $T2/ne8/p_u*.txt > pyverify_ne8.log
  nice -n 5 python3 -I pyref.py verify $T2/ne11/p_u*.txt.gz > pyverify_ne11.log
fi
if has compare; then        # -> compare_summary.log (must end with TOTAL DISCREPANCIES: 0)
  python3 -I compare_summary.py > compare_summary.log
fi
if has complete; then       # CPU 2 s -> completeness.log, pyclassify.log, pyclassify_check.log
  python3 -I agg_logs.py completeness > completeness.log
  nice -n 5 python3 -I pyref.py classify $T2/ne7/p_u*.txt $T2/ne8/p_ua1_m0_0.txt $T2/ne8/p_uW1_m0_1.txt $T2/ne8/p_uJ1_m0_0.txt > pyclassify.log
  python3 -I agg_logs.py classify > pyclassify_check.log
fi
if has random; then         # CPU 12 s -> random_profiles.log (C, with brute force), random_profiles_py.log, random_profiles_check.log
  mkdir -p tmp_random
  for i in 1 2 3; do for u in a1 W1 J1 b2; do python3 -I mkrandom.py 2 2 2 1 $u $i tmp_random/r7_${u}_$i.txt; done; done
  for i in 1 2; do for u in a1 W1 J1 c2; do python3 -I mkrandom.py 3 2 1 1 $u $i tmp_random/r8_${u}_$i.txt; done; done
  for u in b2 W1 J1; do python3 -I mkrandom.py 3 3 1 1 $u 1 tmp_random/r11_${u}_1.txt; done
  : > random_profiles.log
  for f in tmp_random/r7_*.txt tmp_random/r8_*.txt; do nice -n 5 ./nashcheck -b -c $f >> random_profiles.log; done
  for f in tmp_random/r11_*.txt; do nice -n 5 ./nashcheck -B -c $f >> random_profiles.log; done
  nice -n 5 python3 -I pyref.py verify tmp_random/r7_*.txt tmp_random/r8_*.txt tmp_random/r11_*.txt > random_profiles_py.log
  python3 -I agg_logs.py random > random_profiles_check.log
fi
if has completions; then    # CPU 10 s -> completions_made.log, completions_verify.log, completions_check.log (tmp_complete/: 70 MB)
  mkdir -p tmp_complete
  for seed in 1 2; do for d in ne7 ne8 ne11; do for f in $T2/$d/p_u*; do b=$(basename $f .gz); b=$(basename $b .txt)
    nice -n 5 python3 -I complete.py $f $seed tmp_complete/${d}_${b}_s$seed.txt; done; done; done > completions_made.log
  for f in tmp_complete/*.txt; do nice -n 5 ./nashcheck -c $f; done > completions_verify.log
  python3 -I agg_logs.py completions > completions_check.log
fi
if has controls; then       # CPU 16 s + 32 s -> negative_controls.log, negative_controls_mass.log (needs steps verify, completions)
  for x in "ne7 p_ua1_m0_0" "ne7 p_uW1_m0_1" "ne8 p_ua1_m0_1" "ne8 p_uJ1_m0_0" "ne11 p_ua1_m0_1" "ne11 p_ub2_m0_0"; do set -- $x
    python3 -I negcontrol.py pick $1 $2; done > negative_controls.log
  { python3 -I negcontrol.py mass ne7 p_ua1_m0_0 py; python3 -I negcontrol.py mass ne7 p_uW1_m0_1 py
    python3 -I negcontrol.py mass ne7 p_uJ1_m0_0 py; python3 -I negcontrol.py mass ne8 p_ua1_m0_1; } > negative_controls_mass.log
fi
if has kingmaker; then      # CPU 3 s -> kingmaker.log (needs step verify)
  nice -n 5 python3 -I kingmaker.py > kingmaker.log
fi
if has offpath; then        # CPU 3 s -> offpath_ne7.log (T1, T2), dominated_ne7.log (T3 in Python, 7 cards), t1_card_all.log
  nice -n 5 python3 -I pyref.py offpath $T2/ne7/p_u*.txt > offpath_ne7.log
  mkdir -p tmp_repaired      # pyref.py dominated writes its own repaired 7-card profiles here; nashcheck checks them too
  nice -n 5 python3 -I pyref.py dominated $T2/ne7/p_u*.txt > dominated_ne7.log
  for f in tmp_repaired/ne7_*.txt; do nice -n 5 ./nashcheck -b $f; done > dominated_ne7_ccheck.log
  python3 -I agg_logs.py t1 > t1_card_all.log
fi
if has repair; then         # CPU 3 s + 144 s + 32 s + 2 s -> repair_all.log, repaired/, diag_repair_all.log, robust_bound.log, repair_summary.log, offpath_ne7_repaired.log, offpath_summary.log
  mkdir -p repaired
  for d in ne7 ne8 ne11; do for f in $T2/$d/p_u*; do b=$(basename $f .gz); b=$(basename $b .txt)
    nice -n 5 ./nashcheck -d repaired/${d}_$b.txt $f | grep -E '^(DOMFLIP|REPAIRED)' | sed "s/^\([A-Z]*\) /\1 $d /"; done; done > repair_all.log
  gzip -f repaired/ne11_*.txt
  # Python cross-check of every flip and of the gains after the flip (most of the CPU is the scan for dominated
  # entries left in the W11 files; add "noscan" to skip it)
  for f in $(grep '^REPAIRED' repair_all.log | awk '{print $2 ":" $3}' | sed 's/\.txt\.gz//; s/\.txt//'); do
    nice -n 5 python3 -I diag_repair.py ${f%%:*} ${f##*:} quiet; done > diag_repair_all.log
  # guaranteed-gain bound for the files that are not Nash after the flip
  for f in $(grep '^REPAIRED' repair_all.log | grep NOT_NASH | awk '{print $2 ":" $3}' | sed 's/\.txt\.gz//; s/\.txt//'); do
    nice -n 5 python3 -I diag_repair.py ${f%%:*} ${f##*:} quiet noscan robust | grep ROBUSTBOUND; done > robust_bound.log
  python3 -I agg_logs.py repair > repair_summary.log
  nice -n 5 python3 -I pyref.py offpath repaired/ne7_p_u*.txt > offpath_ne7_repaired.log
  python3 -I agg_logs.py offpath > offpath_summary.log
  # the deviation behind the 7-card file a1 _1, deal by deal:
  nice -n 5 python3 -I diag_repair.py ne7 p_ua1_m0_1 > diag_repair_ne7_a1_1.log
fi
if has misc; then           # -> misc_checks.log (7 cards, suited turn-ups: who makes his bid)
  python3 -I misc_checks.py > misc_checks.log
fi
if has clean; then          # removes regenerable intermediates and binaries, keeps sources, logs, onpath/, repaired/
  rm -rf tmp_random tmp_complete tmp_mutants tmp_repaired
  rm -f nashcheck test_engine_ref validate_rules_2221 validate_rules_3211 validate_rules_3311 validate_rules_41344
fi
