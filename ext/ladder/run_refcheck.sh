#!/bin/sh
# Spot check: the unmodified engine reproduces the first 40 games of each committed generation-1 per-game file
# that Task 2 is compared with.   Usage: python3 bin/cpu.py refcheck -- sh run_refcheck.sh   (about 10 CPU-seconds)
cd "$(dirname "$0")/src" || exit 1
V=../validation; R=$V/refcheck.txt; : > $R; SP=../../../full/search_pooled
chk(){  # spec seed committed-file
  ./wizsim play --n 4 --games 40 --seed $2 --players $1,H1,H1,H1 --baseline H1 --tag t --gcsv $V/ref_tmp.csv > /dev/null 2>&1
  if head -41 $SP/$3 | cmp -s - $V/ref_tmp.csv; then echo "OK   $1 seed $2: first 40 games identical to full/search_pooled/$3" >> $R
  else echo "FAIL $1 seed $2 vs $3" >> $R; fi
  rm -f $V/ref_tmp.csv
}
chk MCI:10 1001 seed1001/g_E2_MCI10_vs_3H1.csv
chk MCI:10 7103 fresh/g_MCI10.csv
chk MCI:20 1001 seed1001/g_E2_MCI20_vs_3H1.csv
chk MCI:20 7104 fresh/g_MCI20.csv
chk MCI:40 7105 fresh/g_MCI40.csv
cat $R
