#!/bin/sh
# final_check.sh : the final wz2.c (with the follow-up additions: result writer, --savebest, hitprob, biddump) against the
# original solver on W11, and its self-test.  About 30 CPU-s.  -> out/final_source_check.txt (and out/equiv_w11.txt again)
cd "$(dirname "$0")"; O=out/final_source_check.txt; mkdir -p tmp bin
[ -x bin/orig_w11 ] || gcc -O3 -march=native -I. -DWIZ_NS=3 -DWIZ_NR=3 -DWIZ_NW=1 -DWIZ_NJ=1 -DNP=3 -DR=2 wz_orig.c -o bin/orig_w11 -lm
./build.sh w11 3 3 1 1
cp out/equiv_w11.txt tmp/equiv_w11.before
./rt.py final_equiv sh test_equiv.sh
if cmp -s tmp/equiv_w11.before out/equiv_w11.txt; then echo "test_equiv.sh rerun with the final wz2.c: out/equiv_w11.txt is byte-identical to the file made before the follow-up changes" > $O
else echo "test_equiv.sh rerun with the final wz2.c: out/equiv_w11.txt DIFFERS from the file made before the follow-up changes" > $O; fi
for f in 0 1; do echo -n "self-test, W11, all roots, WZ_FAST=$f: " >> $O; WZ_FAST=$f ./rt.py final_selftest bin/w11 selftest | tail -1 >> $O; done
rm -f tmp/equiv_w11.before; cat $O
