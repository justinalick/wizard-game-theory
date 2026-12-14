#!/bin/sh
# Validation of the extended engine srcx/wizsimx against the unmodified src/wizsim and the committed results.
# Usage: python3 bin/cpu.py xval -- sh run_xval.sh        (about 15 CPU-seconds; writes validation/xval.txt)
cd "$(dirname "$0")" || exit 1
V=validation; R="$(pwd)/$V/xval.txt"; mkdir -p $V; : > "$R"
REF=../../full/search_pooled/fresh/g_MCI10.csv
say(){ echo "$@"; echo "$@" >> "$R"; }
( cd srcx && make wizsimx 2>&1 | tail -3 )
cd srcx
# X1 self-tests of the extended binary
./wizsimx test > ../logs/test_x.log 2>&1; say "X1 wizsimx test: exit=$? ; $(grep -c 'ALL TESTS PASSED' ../logs/test_x.log) x 'ALL TESTS PASSED'"
# X2 the 40-game check of the brief, with the extended binary
./wizsimx play --n 4 --games 40 --seed 7103 --players MCI:10,H1,H1,H1 --baseline H1 --tag t --out ../$V/x2_s.csv --gcsv ../$V/x2_g.csv > ../$V/x2.log 2>&1
head -41 ../$REF | cmp - ../$V/x2_g.csv && say "X2 wizsimx: first 40 games of seed 7103 identical to the committed file: OK" || say "X2 FAILED"
# X3 --g0: two chunks of 20 games equal one run of 40
./wizsimx play --n 4 --games 20 --seed 7103 --players MCI:10,H1,H1,H1 --baseline H1 --tag t --gcsv ../$V/x3_a.csv > /dev/null 2>&1
./wizsimx play --n 4 --games 20 --g0 20 --seed 7103 --players MCI:10,H1,H1,H1 --baseline H1 --tag t --gcsv ../$V/x3_b.csv > /dev/null 2>&1
( cat ../$V/x3_a.csv; tail -n +2 ../$V/x3_b.csv ) > ../$V/x3_ab.csv
head -41 ../$REF | cmp - ../$V/x3_ab.csv && say "X3 --g0 chunks (0-19, 20-39) identical to the committed file: OK" || say "X3 FAILED"
# X4 table-set plumbing: the H1 tables loaded as set 2 must give the same games as set 1 (search and heuristic paths)
./wizsimx play --n 4 --games 40 --seed 7103 --players MCI:10@2,H1@2,H1@2,H1@2 --baseline H1@2 --t2 tables/h1_n4.tbl --tag t --gcsv ../$V/x4_g.csv > /dev/null 2>&1
head -41 ../$REF | tail -n +2 > ../$V/x4_ref_rows.csv; tail -n +2 ../$V/x4_g.csv | cmp - ../$V/x4_ref_rows.csv && say "X4 set 2 = H1 tables: data rows identical to the committed file: OK" || say "X4 FAILED"
./wizsimx play --n 4 --games 40 --seed 7103 --players MCI:10@2,H1,H1@2,H1 --baseline H1 --t2 tables/h1_n4.tbl --tag t --gcsv ../$V/x4b_g.csv > /dev/null 2>&1
cut -d, -f1-4 ../$V/x4b_g.csv | tail -n +2 > ../$V/x4b_focal.csv; head -41 ../$REF | tail -n +2 | cut -d, -f1-4 | cmp - ../$V/x4b_focal.csv && say "X4b mixed sets 1 and 2 (same tables): focal columns identical: OK" || say "X4b FAILED"
# X5 replay recorder = live recorder: one calibration iteration from the H1 tables, H1 self-play.
#    A: the unmodified engine's `calib`.  B: poplog (H1 players) + fit (one update).  The table files must be identical.
( cd ../src && ./wizsim calib --n 4 --iters 1 --rounds 500 --resume 1 --seed 4711 --out ../$V/x5_calib_A.tbl > ../$V/x5_calib_A.log 2>&1 )
./wizsimx poplog --n 4 --players H1 --rounds 500 --seed 4711 --it 1 --out ../$V/x5_pop_H1.bin > ../$V/x5_poplog.log 2>&1
./wizsimx fit --n 4 --log ../$V/x5_pop_H1.bin --init tables/h1_n4.tbl --iters 1 --out ../$V/x5_calib_B.tbl > ../$V/x5_fit.log 2>&1
cmp ../$V/x5_calib_A.tbl ../$V/x5_calib_B.tbl && say "X5 calib (unmodified engine) and poplog+fit give byte-identical tables: OK" || say "X5 FAILED"
say "X5 calib log:  $(tail -1 ../$V/x5_calib_A.log)"
say "X5 fit log:    $(tail -1 ../$V/x5_fit.log)"
rm -f ../$V/x5_pop_H1.bin ../$V/x4_ref_rows.csv
say "xval done"
