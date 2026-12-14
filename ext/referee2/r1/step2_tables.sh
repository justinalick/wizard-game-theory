#!/bin/bash
# step2_tables.sh -- count tables for the 12 profiles of ext/theory2 by all engines.
# m1 and m3 for every profile; m2 (plain enumeration of all ordered deals) for n = 3, 4, 5.
cd "$(dirname "$0")"; T=../../theory2; mkdir -p tab out
for p in n3_A n3_B n3_C n4_A n4_B_even n4_B_to0 n5_A n5_B_even n5_B_to0 n6_A n6_B_even n6_B_to0; do
  n=${p:1:1}
  engines="m1 m3"; [ "$n" -le 5 ] && engines="m1 m2 m3"
  for e in $engines; do
    [ -s tab/$p.$e ] || ./run.sh $p.$e tab/$p.$e ./rv $e $T/prof_$p.txt
  done
done
