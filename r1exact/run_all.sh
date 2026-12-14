#!/bin/bash
# Reproduce everything in this directory:   bash run_all.sh   (from any directory; it changes to its own)
#   QUICK=1  skip the slow steps (exhaustive rule enumeration, brute force for n >= 4, reduced decks); their logs,
#            if present from an earlier full run, are reused by the report.
#   MCN=...  number of Monte Carlo deals per (n, policy)   (default 50,000,000)
# Every step runs under `nice`; any failed assertion aborts the script.
set -eo pipefail
cd "$(dirname "$0")"
mkdir -p out
[ -z "$QUICK" ] && : > out/timing.log
MCN=${MCN:-50000000}
stage(){ local name=$1 t0=$SECONDS; shift; echo "== $name"; "$@"; [ -z "$QUICK" ] && echo "$name $((SECONDS-t0))" >> out/timing.log; return 0; }

build(){
  gcc -O3 -march=native -shared -fPIC -o libwizcount.so wizcount.c
  gcc -O3 -march=native -o brute brute.c
  gcc -O3 -march=native -o mc mc.c -lm
  [ -x ../shared/test_engine ] || gcc -O2 -o ../shared/test_engine ../shared/test_engine.c
}
primitive_test(){ nice python3 test_primitive.py | tee out/test_primitive.log; }
enumerate_rules(){   # all 8192 pure dealer rules, base game and +/-1 variant
  for n in 3 4 5 6; do
    nice python3 enum_rules.py $n | tee out/enum_rules_n$n.log
    nice python3 enum_rules.py $n pm1 | tee out/enum_rules_n${n}_pm1.log
  done
}
solve(){ nice python3 r1solve.py 3 4 5 6; }
# the equilibrium trump rules (own suit iff rank >= 2 / 4 / 5 for n = 3 / 4 / 5) are passed to the brute force as a_2..a_A
brute_n3(){ nice ./brute 3 1  1 1 1 1 1 1 1 1 1 1 1 1 1 > brute_n3.txt; nice python3 validate_brute.py 3 brute_n3.txt | tee out/validate_brute_n3.log; }
brute_n4(){ nice ./brute 4 1  0 0 1 1 1 1 1 1 1 1 1 1 1 > brute_n4.txt; nice python3 validate_brute.py 4 brute_n4.txt | tee out/validate_brute_n4.log; }
brute_n5(){
  for cfg in "52 2" "57 0" "18 0" "12 0"; do set -- $cfg; nice ./brute 5 1  0 0 0 1 1 1 1 1 1 1 1 1 1 $1 $2 > brute_n5_U$1_t$2.txt; done
  nice python3 validate_brute5.py | tee out/validate_brute_n5.log
}
reduced_decks(){ (nice python3 validate_reduced.py A; nice python3 validate_reduced.py B) | tee out/validate_reduced.log; }
monte_carlo(){ nice python3 validate_mc.py $MCN | tee out/validate_mc.log; }
dealer_values_mc(){ nice python3 validate_dealer.py 2000000 | tee out/validate_dealer.log; }
shared_test_engine(){ nice python3 validate_engine.py 20000000 | tee out/validate_engine.log; }
report(){ nice python3 make_outputs.py; }

stage build build
stage primitive_test primitive_test
[ -z "$QUICK" ] && stage enumerate_rules enumerate_rules
stage solve solve
stage brute_n3 brute_n3
if [ -z "$QUICK" ]; then
  stage brute_n4 brute_n4
  stage brute_n5 brute_n5
  stage reduced_decks reduced_decks
fi
stage monte_carlo monte_carlo
stage dealer_values_mc dealer_values_mc
stage shared_test_engine shared_test_engine
stage report report
echo "all done"; [ -f out/timing.log ] && { echo "stage timings of the last full run (s):"; cat out/timing.log; }
