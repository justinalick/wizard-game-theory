#!/bin/sh
# Verify all 48 profile files of ext/theory2 (referee2). Run from ext/referee2/play.
# Output: verify_all.log (RESULT, BRUTE, CLS lines), onpath/*.k (on-path information sets).
T2=../../theory2
gcc -O2 -Wall -Wextra -o nashcheck nashcheck.c || exit 1
mkdir -p onpath
: > verify_all.log
for f in $T2/ne7/p_u*.txt; do
  b=$(basename $f .txt)
  nice -n 5 ./nashcheck -b -c -k onpath/ne7_$b.k $f | sed 's/^\([A-Z0-9]*\) /\1 ne7 /' >> verify_all.log
done
for f in $T2/ne8/p_u*.txt; do
  b=$(basename $f .txt)
  nice -n 5 ./nashcheck -b -c -k onpath/ne8_$b.k $f | sed 's/^\([A-Z0-9]*\) /\1 ne8 /' >> verify_all.log
done
for f in $T2/ne11/p_u*.txt.gz; do
  b=$(basename $f .txt.gz)
  nice -n 5 ./nashcheck -B -c -k onpath/ne11_$b.k $f | sed 's/^\([A-Z0-9]*\) /\1 ne11 /' >> verify_all.log
done
grep -c '^RESULT' verify_all.log
