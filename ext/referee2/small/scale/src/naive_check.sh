#!/bin/sh
# naive_check.sh NAME NS NR NW NJ : independent brute-force check (naive_sub.c) of the final per-root profiles in tmp/.
# Upcards checked: suit 0 rank 0 (the solved suited root); suit 1 rank NR-1 with the relabelled strategy (tests the
# isomorphism of suited roots and the suit relabelling); the first Wizard; the first Jester.
cd "$(dirname "$0")"; NAME=$1; NS=$2; NR=$3; NW=$4; NJ=$5; NSU=$((NS*NR))
gcc -O3 -march=native -I. -DWIZ_NS=$NS -DWIZ_NR=$NR -DWIZ_NW=$NW -DWIZ_NJ=$NJ -DR=2 naive_sub.c -o bin/naive_$NAME -lm
for root in 0 $NR $((NR+1)); do
  WZ_ROOT=$root ./rt.py dump_${NAME}_r$root bin/$NAME dump tmp/${NAME}_r$root.avg.strat tmp/${NAME}_r$root.csv
  WZ_ROOT=$root ./rt.py evalroots_${NAME}_r$root bin/$NAME eval tmp/${NAME}_r$root.avg.strat --roots > out/${NAME}_r${root}_eval.json
done
python3 relabel_csv.py tmp/${NAME}_r0.csv tmp/${NAME}_r0_q.csv $NS $NR $((NR-1))
./rt.py naive_${NAME}_u0 bin/naive_$NAME tmp/${NAME}_r0.csv --upcard 0 > out/${NAME}_naive_suited_rank0.json
./rt.py naive_${NAME}_uq bin/naive_$NAME tmp/${NAME}_r0_q.csv --upcard $((NR+NR-1)) > out/${NAME}_naive_suited_suit1_top.json
./rt.py naive_${NAME}_uW bin/naive_$NAME tmp/${NAME}_r$NR.csv --upcard $NSU > out/${NAME}_naive_wizard.json
./rt.py naive_${NAME}_uJ bin/naive_$NAME tmp/${NAME}_r$((NR+1)).csv --upcard $((NSU+NW)) > out/${NAME}_naive_jester.json
rm -f tmp/${NAME}_r*.csv.tmp tmp/${NAME}_r0.csv tmp/${NAME}_r0_q.csv tmp/${NAME}_r$NR.csv tmp/${NAME}_r$((NR+1)).csv
python3 naive_compare.py $NAME $NR > out/${NAME}_naive_compare.txt; cat out/${NAME}_naive_compare.txt
