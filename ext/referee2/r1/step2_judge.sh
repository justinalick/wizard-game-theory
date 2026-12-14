#!/bin/bash
# step2_judge.sh -- (a) engines agree table for table (cmp), (b) exact judge on the 12 profiles.
cd "$(dirname "$0")"; T=../../theory2
{
echo "== agreement of the count tables between engines (cmp, byte for byte) =="
for p in n3_A n3_B n3_C n4_A n4_B_even n4_B_to0 n5_A n5_B_even n5_B_to0 n6_A n6_B_even n6_B_to0; do
  n=${p:1:1}; lines=$(wc -l < tab/$p.m1)
  if [ "$n" -le 5 ]; then
    cmp -s tab/$p.m1 tab/$p.m2 && cmp -s tab/$p.m1 tab/$p.m3 && echo "$p: m1 = m2 = m3   ($lines table lines)" || echo "$p: ENGINES DISAGREE"
  else
    cmp -s tab/$p.m1 tab/$p.m3 && echo "$p: m1 = m3        ($lines table lines; m2 only on a sample, see step2_sample.log)" || echo "$p: ENGINES DISAGREE"
  fi
done
echo
echo "== exact judge (tables of engine m1) =="
for p in n3_A n3_B n3_C n4_A n4_B_even n4_B_to0 n5_A n5_B_even n5_B_to0 n6_A n6_B_even n6_B_to0; do
  python3 -I judge.py $T/prof_$p.txt tab/$p.m1 out/$p.json
done
} > step2_judge.log 2>&1
cat step2_judge.log
