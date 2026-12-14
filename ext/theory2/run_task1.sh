#!/bin/sh
# Task 1: finder (r1eq) and brute-force verifier (r1verify) for n = 3..6. About 50 CPU-seconds, 45 of them for n = 6.
cd "$(dirname "$0")"
gcc -O3 -march=native -o r1eq r1eq.c && gcc -O3 -march=native -o r1verify r1verify.c || exit 1
: > task1_finder.log; : > task1_verify.log
# n = 3: conventions A, B, C of the paper's appendix
nice -n 10 ./r1eq 3 J=3,3,3,3  W=3,3,3,3 low=even out=prof_n3_A.txt >> task1_finder.log
nice -n 10 ./r1eq 3 J=12,0,0,0 W=0,4,4,4 low=even out=prof_n3_B.txt >> task1_finder.log
nice -n 10 ./r1eq 3 J=6,6,0,0  W=0,0,6,6 low=even out=prof_n3_C.txt >> task1_finder.log
# n = 4, 5, 6: A = everybody indifferent mixes evenly; B = Jester holder names suit 0, low cards mix evenly;
#              B' = Jester holder names suit 0, a low card names suit 0 whenever that is among its best suits
for n in 4 5 6; do
  nice -n 10 ./r1eq $n J=3,3,3,3  W=auto low=even out=prof_n${n}_A.txt      >> task1_finder.log
  nice -n 10 ./r1eq $n J=12,0,0,0 W=auto low=even out=prof_n${n}_B_even.txt >> task1_finder.log
  nice -n 10 ./r1eq $n J=12,0,0,0 W=auto low=to0  out=prof_n${n}_B_to0.txt  >> task1_finder.log
done
for f in prof_n3_A prof_n3_B prof_n3_C prof_n4_A prof_n4_B_even prof_n4_B_to0 prof_n5_A prof_n5_B_even prof_n5_B_to0 prof_n6_A prof_n6_B_even prof_n6_B_to0; do
  nice -n 10 ./r1verify $f.txt >> task1_verify.log
done
# the two verifier modes against each other (n = 3 and 4): identical count tables
for f in prof_n3_A prof_n3_B prof_n3_C prof_n4_A prof_n4_B_even prof_n4_B_to0; do
  nice -n 10 ./r1verify $f.txt x /tmp/t2_agg.txt > /dev/null; nice -n 10 ./r1verify $f.txt naive /tmp/t2_naive.txt > /dev/null
  cmp /tmp/t2_agg.txt /tmp/t2_naive.txt && echo "$f: aggregated and naive count tables identical" >> task1_verify.log
done
rm -f /tmp/t2_agg.txt /tmp/t2_naive.txt
python3 task1_table.py > task1_summary.txt
