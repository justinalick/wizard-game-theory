#!/bin/sh
# naive_check2.sh NAME NS NR NW NJ TAG CLASS... : brute-force check (naive_sub.c) of saved per-root profiles tmp/TAG_r<root>.avg.strat
# for the listed upcard classes (suited | wizard | jester).  The solver side is the certificate out/TAG_r<root>_cert.json
# (`eval`, mask-based).  Output: out/TAG_naive_<class>.json and out/TAG_naive_compare.txt
cd "$(dirname "$0")"; NAME=$1; NS=$2; NR=$3; NW=$4; NJ=$5; TAG=$6; shift 6; NSU=$((NS*NR))
gcc -O3 -march=native -I. -DWIZ_NS=$NS -DWIZ_NR=$NR -DWIZ_NW=$NW -DWIZ_NJ=$NJ -DR=2 naive_sub.c -o bin/naive_$NAME -lm
for cls in "$@"; do
  case $cls in suited) root=0; up=0;; wizard) root=$NR; up=$NSU;; jester) root=$((NR+1)); up=$((NSU+NW));; esac
  WZ_ROOT=$root ./rt.py dump_${TAG}_r$root bin/$NAME dump tmp/${TAG}_r$root.avg.strat tmp/${TAG}_r$root.csv
  ./rt.py naive_${TAG}_$cls bin/naive_$NAME tmp/${TAG}_r$root.csv --upcard $up > out/${TAG}_naive_$cls.json
  rm -f tmp/${TAG}_r$root.csv
done
python3 naive_compare2.py $TAG $NR "$@" > out/${TAG}_naive_compare.txt; cat out/${TAG}_naive_compare.txt
