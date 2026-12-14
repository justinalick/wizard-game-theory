#!/bin/sh
# compare_reruns.sh -- compares every file the referee regenerated (rerun/, written by run_all.sh) with the stored
# file of ext/ladder or the committed file of full/.  File comparison only (cmp), no simulation.
#   sh compare_reruns.sh > rerun_checks.txt
R="$(cd "$(dirname "$0")" && pwd)"; L="$(cd "$R/../../ladder" && pwd)"; F="$(cd "$R/../../../full" && pwd)"
ok(){ if cmp -s "$1" "$2"; then echo "IDENTICAL  $3"; else echo "DIFFERENT  $3"; fi; }
seg(){ { head -1 "$1"; sed -n "$(($2+2)),$(($2+$3+1))p" "$1"; } > $R/tmp/seg.$$; ok $R/tmp/seg.$$ "$4" "$5"; rm -f $R/tmp/seg.$$; }   # stored file, first game (0-based, relative to the file), games, mine, label
mkdir -p $R/tmp
echo "== engines rebuilt from the stored sources (gcc flags of the Makefiles)"
ok $R/build/wizsim_ref $L/src/wizsim "src/wizsim (unmodified engine) is byte-identical to a rebuild from src/"
ok $R/build/wizsimx_ref $L/srcx/wizsimx "srcx/wizsimx (extended engine) is byte-identical to a rebuild from srcx/"
if diff -rq $L/src $F 2>/dev/null | grep -v "^Only in $F" | grep -v "Only in $L/src: wizsim" | grep -q .; then echo "DIFFERENT  src/ against full/"; else echo "IDENTICAL  every file of src/ equals its counterpart in full/ (sources and tables)"; fi
echo "== Task 1 (claims 1, 2, 6)"
seg $L/t1/g_MCI160_s8101.csv 0 30 $R/rerun/g_MCI160_s8101_first30.csv "K=160 seed 8101, games 0-29, per-game file (the brief's rerun; command of REPORT.md Section 8)"
zcat $L/t1/rounds_MCI160_s8101.csv.gz | head -3601 > $R/tmp/r.$$; ok $R/tmp/r.$$ $R/rerun/rounds_MCI160_s8101_first30.csv "K=160 seed 8101, games 0-29, per-round file (3,600 seat-rounds)"; rm -f $R/tmp/r.$$
seg $L/t1/g_MCI160_s8101.csv 245 5 $R/rerun/g_MCI160_s8101_g245_n5.csv "K=160 seed 8101, games 245-249"
seg $L/t1/g_MCI160_s8102.csv 0 5 $R/rerun/g_MCI160_s8102_g0_n5.csv "K=160 seed 8102, games 0-4"
seg $L/t1/g_MCI160_s8102.csv 245 5 $R/rerun/g_MCI160_s8102_g245_n5.csv "K=160 seed 8102, games 245-249"
seg $L/t1/g_MCI80_s8101.csv 0 10 $R/rerun/g_MCI80_s8101_g0_n10.csv "K=80 seed 8101, games 0-9"
seg $L/t1/g_MCI80_s8102.csv 390 10 $R/rerun/g_MCI80_s8102_g390_n10.csv "K=80 seed 8102, games 390-399"
seg $L/t1/g_MCI40_s8101.csv 390 10 $R/rerun/g_MCI40_s8101_g390_n10.csv "K=40 seed 8101, games 390-399"
seg $L/t1/g_MCI40_s8102.csv 0 10 $R/rerun/g_MCI40_s8102_g0_n10.csv "K=40 seed 8102, games 0-9"
echo "== heuristic tournaments (claim 3), complete"
for s in 9201 9202; do
  zcat $L/t2/g_h2_vs_3H1_s$s.csv.gz > $R/tmp/h.$$; ok $R/tmp/h.$$ $R/rerun/g_h2_vs_3H1_s$s.csv "H2 among three H1, seed $s, all 10,000 games"
  zcat $L/t2/g_H1_vs_3h2_s$s.csv.gz > $R/tmp/h.$$; ok $R/tmp/h.$$ $R/rerun/g_H1_vs_3h2_s$s.csv "H1 among three H2, seed $s, all 10,000 games"; rm -f $R/tmp/h.$$
done
echo "== generation 2 (claim 4)"
ok $L/gen2/h2_n4.tbl $R/rerun/h2_n4_refit.tbl "gen2/h2_n4.tbl refitted from gen2/pop_MCI10.bin with the command of run_gen2.sh"
seg $L/t2/g_MCI10g2_vs_3H2_s7103_c0.csv 0 40 $R/rerun/g_MCI10g2_vs_3H2_s7103_first40.csv "MCI:10(H2) among three H2, seed 7103, games 0-39 (the brief's rerun; command of REPORT.md Section 8)"
{ head -1 $L/t2/g_MCI10g2_vs_3H2_s7103_c0.csv; tail -10 $L/t2/g_MCI10g2_vs_3H2_s7103_c0.csv; sed -n 2,11p $L/t2/g_MCI10g2_vs_3H2_s7103_c1.csv; } > $R/tmp/b.$$
ok $R/tmp/b.$$ $R/rerun/g_MCI10g2_vs_3H2_s7103_g490_509.csv "MCI:10(H2) among three H2, seed 7103, games 490-509 in one run (across the chunk 0 / chunk 1 boundary)"; rm -f $R/tmp/b.$$
seg $L/t2/g_MCI10g2_vs_3H2_s1001_c0.csv 0 40 $R/rerun/g_MCI10g2_vs_3H2_s1001_first40.csv "MCI:10(H2) among three H2, seed 1001, games 0-39"
seg $L/t2/g_MCI20g2_vs_3H2_s1001_c0.csv 0 40 $R/rerun/g_MCI20g2_vs_3H2_s1001_first40.csv "MCI:20(H2) among three H2, seed 1001, games 0-39"
seg $L/t2/g_MCI20g2_vs_3H2_s7104_c0.csv 0 40 $R/rerun/g_MCI20g2_vs_3H2_s7104_first40.csv "MCI:20(H2) among three H2, seed 7104, games 0-39"
seg $F/search_pooled/seed1001/g_E2_MCI10_vs_3H1.csv 0 20 $R/rerun/g_gen1_MCI10_s1001_first20.csv "committed generation 1, MCI:10 seed 1001, games 0-19"
seg $F/search_pooled/fresh/g_MCI10.csv 0 20 $R/rerun/g_gen1_MCI10_s7103_first20.csv "committed generation 1, MCI:10 seed 7103, games 0-19"
seg $F/search_pooled/seed1001/g_E2_MCI20_vs_3H1.csv 0 20 $R/rerun/g_gen1_MCI20_s1001_first20.csv "committed generation 1, MCI:20 seed 1001, games 0-19"
seg $F/search_pooled/fresh/g_MCI20.csv 0 20 $R/rerun/g_gen1_MCI20_s7104_first20.csv "committed generation 1, MCI:20 seed 7104, games 0-19"
k(){ awk -F, 'NR>1{print $1","$3","$4","$5}' $1 | sort -u; }
k $R/rerun/rounds_gen1_s7103_first10.csv > $R/tmp/k1.$$; k $R/rerun/rounds_gen2_s7103_first10.csv > $R/tmp/k2.$$
ok $R/tmp/k1.$$ $R/tmp/k2.$$ "trump and upcard of all 150 rounds: generation-1 run against generation-2 run, seed 7103, games 0-9"
echo "== search field (claim 5)"
seg $F/mc_selfplay_games.csv 0 15 $R/rerun/games_self_s1003_first15.csv "committed all-MCI:10 run, seed 1003, games 0-14"
seg $L/t2/games_MCI10g1_self_s7203_c1.csv 0 15 $R/rerun/games_self_s7203_g200_n15.csv "all-MCI:10 run, seed 7203, games 200-214"
seg $L/t2/gsp_H1_vs_3MCI10g1_s1003_c0.csv 0 15 $R/rerun/gsp_H1_s1003_g0_n15.csv "H1 among three MCI:10, seed 1003, games 0-14"
seg $L/t2/gsp_MCI20g2_vs_3MCI10g1_s7203_c1.csv 0 15 $R/rerun/gsp_MCI20g2_s7203_g200_n15.csv "MCI:20(H2) among three MCI:10, seed 7203, games 200-214"
seg $L/t2/gsp_H2_vs_3MCI10g1_s7203_c0.csv 0 15 $R/rerun/gsp_H2_s7203_g0_n15.csv "H2 among three MCI:10, seed 7203, games 0-14"
seg $L/t2/gsp_MCI10g2_vs_3MCI10g1_s1003_c1.csv 0 15 $R/rerun/gsp_MCI10g2_s1003_g200_n15.csv "MCI:10(H2) among three MCI:10, seed 1003, games 200-214"
k $R/rerun/rounds_self_s1003_first5.csv > $R/tmp/k1.$$; k $R/rerun/rounds_H1_vs_3MCI10_s1003_first5.csv > $R/tmp/k2.$$
ok $R/tmp/k1.$$ $R/tmp/k2.$$ "trump and upcard of all 75 rounds: all-MCI:10 run against H1 among three MCI:10, seed 1003, games 0-4"
rm -f $R/tmp/k1.$$ $R/tmp/k2.$$
echo "== calibration sample (46,000 rounds of MCI:10 self-play, seed 51001), three short segments regenerated"
for spec in "0 3" "998 4" "1997 3"; do set -- $spec; python3 -I $R/check_poplog.py $L/gen2/pop_MCI10.bin $R/rerun/pop_MCI10_i0_$1.bin $1 $2; done
echo "== engine self-test rerun (stored binary)"; grep -h "leak statistic\|Overlap of sampled\|ALL TESTS" $R/rerun/wizsim_test.log | cut -c1-200
echo "== pool-cap check: the instrumented copy with the cap of 4,096 reproduces the stored games"
seg $L/t1/g_MCI160_s8101.csv 0 10 $R/capcheck/g_cap4096_s8101_first10.csv "K=160 seed 8101, games 0-9, instrumented build (passive instrumentation)"
