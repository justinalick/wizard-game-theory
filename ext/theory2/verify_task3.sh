#!/bin/sh
# Task 3: exact verification of every equilibrium file with the independent Python verifier (about 55 CPU-seconds,
# 51 of them for W11), then the summary of exact values, the on-path differences of some pairs and their
# kingmaker information sets (about 10 more CPU-seconds). SKIP_W11=1 skips the W11 verification only.
cd "$(dirname "$0")"
for d in ne7 ne8; do nice -n 10 python3 verify_ne.py $d/p_*.txt > $d/verify.log 2>&1; echo "$d exit code $?" >> $d/verify.log; done
if [ "$SKIP_W11" != "1" ]; then nice -n 10 python3 verify_ne.py ne11/p_*.txt.gz > ne11/verify.log 2>&1; echo "ne11 exit code $?" >> ne11/verify.log; fi
python3 task3_summary.py > task3_summary.txt
{ python3 diff_profiles.py ne7/p_ua1_m0_0.txt ne7/p_ua1_m0_1.txt; python3 diff_profiles.py ne8/p_ua1_m0_0.txt ne8/p_ua1_m0_1.txt;
  python3 diff_profiles.py ne11/p_ub2_m0_0.txt.gz ne11/p_ub2_m0_1.txt.gz; python3 diff_profiles.py ne11/p_ua1_m0_0.txt.gz ne11/p_ua1_m0_1.txt.gz; } > task3_differences.txt
{ python3 kingmaker_sets.py ne7/p_ua1_m0_0.txt ne7/p_ua1_m0_1.txt; python3 kingmaker_sets.py ne8/p_ua1_m0_0.txt ne8/p_ua1_m0_1.txt;
  python3 kingmaker_sets.py ne11/p_ua1_m0_0.txt.gz ne11/p_ua1_m0_1.txt.gz; python3 kingmaker_sets.py ne11/p_ub2_m0_0.txt.gz ne11/p_ub2_m0_1.txt.gz; } > task3_kingmaker.txt
