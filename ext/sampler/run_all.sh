#!/bin/sh
# run_all.sh -- every command behind ext/sampler, in order.  Run ONE stage at a time:  sh run_all.sh <stage>
# Stages (CPU seconds measured on the shared machine, December 21, 2026):
#   build      the binaries (wizsim of full/, test_sampler, wtu_rounds)                                    ~20
#   identity   the published player with the modified code reproduces committed per-game files            ~20
#   unittest   unit tests of the opt-in sampler -> test_sampler.txt                                         ~510
#   games      full-game paired ablation, MCI:10 and MCIC:10 on the deals of seed 7103 (3000 games each)    ~690
#   wtu        single rounds after a Wizard turn-up, seed 8101, MCI:10 / MCIT:10 / MCIC:10 (2 x 21000)     ~975
#   wtuv       the same kind of rounds, seed 8201, MCI:10 / MCIV:10 (2 x 12000)                              ~333
#   uni        ordinary single rounds, seed 8201, MCI:10 / MCIV:10 (24000)                                   ~352
#   analyze    results.txt (pure Python)                                                                       ~5
# Outputs that already exist are overwritten; the committed ones are listed in REPORT.md.
# Every stage stops with exit status 1 at the first failed build, simulator run, reduction or comparison.
cd "$(dirname "$0")" || exit 1
F=../../full
T=$F/tables
fail(){ echo "FAILED: $*" >&2; exit 1; }
build(){
  ( cd $F && make wizsim ) || fail "make wizsim"
  gcc -O3 -march=native -std=gnu11 -o test_sampler test_sampler.c -lm || fail "gcc test_sampler"
  gcc -O3 -march=native -std=gnu11 -o wtu_rounds wtu_rounds.c $F/hook_default.c -lm || fail "gcc wtu_rounds"
}
identity(){   # the default players are unchanged: first 200 or 100 games of three committed files
  $F/wizsim play --n 4 --games 200 --seed 7103 --players MCI:10,H1,H1,H1 --baseline H1 --tables $T --tag x --gcsv id1.tmp.csv > /dev/null || fail "wizsim MCI:10 seed 7103"
  head -201 $F/search_pooled/fresh/g_MCI10.csv | cmp - id1.tmp.csv || fail "MCI:10 seed 7103 differs"
  echo "OK  MCI:10 seed 7103, games 0-199"
  $F/wizsim play --n 4 --games 100 --seed 7101 --players MC:10,H1,H1,H1 --baseline H1 --tables $T --tag x --gcsv id2.tmp.csv > /dev/null || fail "wizsim MC:10 seed 7101"
  head -101 $F/search_pooled/fresh/g_MCU10.csv | cmp - id2.tmp.csv || fail "MC:10 seed 7101 differs"
  echo "OK  MC:10 seed 7101, games 0-99"
  $F/wizsim play --n 4 --games 100 --seed 1001 --players MCI:10,H1,H1,H1 --baseline H1 --tables $T --tag x --gcsv id3.tmp.csv > /dev/null || fail "wizsim MCI:10 seed 1001"
  head -101 $F/search_pooled/seed1001/g_E2_MCI10_vs_3H1.csv | cmp - id3.tmp.csv || fail "MCI:10 seed 1001 differs"
  echo "OK  MCI:10 seed 1001, games 0-99"
  rm -f id1.tmp.csv id2.tmp.csv id3.tmp.csv
}
unittest(){ ./test_sampler $T/h1_n4.tbl > test_sampler.txt 2>&1; s=$?; tail -1 test_sampler.txt; [ $s -eq 0 ] || fail "test_sampler (exit $s)"; }
games(){      # the published arm writes a per-game file identical to full/search_pooled/fresh/g_MCI10.csv (not kept here)
  mkdir -p games || fail "mkdir games"
  for a in MCI MCIC; do
    $F/wizsim play --n 4 --games 3000 --seed 7103 --players $a:10,H1,H1,H1 --baseline H1 --tables $T --tag abl_${a}10 \
      --out games/summary_${a}10.csv --gcsv games/g_${a}10.csv --rounds-csv games/rounds_${a}10.csv > games/${a}10.log 2>&1 || fail "wizsim $a:10 (games/${a}10.log)"
    python3 reduce.py games/rounds_${a}10.csv games/focal_${a}10.csv.gz || fail "reduce.py $a:10"
    rm games/rounds_${a}10.csv
  done
  cmp games/g_MCI10.csv $F/search_pooled/fresh/g_MCI10.csv || fail "published arm differs from the committed file"
  echo "OK  published arm = committed file"
  rm games/g_MCI10.csv
}
wtu(){
  mkdir -p wtu || fail "mkdir wtu"
  ./wtu_rounds --seed 8101 --first 0     --items 21000 --arms MCI:10,MCIT:10,MCIC:10 --tables $T --out wtu/wtu_a.csv > wtu/wtu_a.log || fail "wtu_rounds wtu_a"
  ./wtu_rounds --seed 8101 --first 21000 --items 21000 --arms MCI:10,MCIT:10,MCIC:10 --tables $T --out wtu/wtu_b.csv > wtu/wtu_b.log || fail "wtu_rounds wtu_b"
}
wtuv(){
  mkdir -p wtu_v || fail "mkdir wtu_v"
  ./wtu_rounds --seed 8201 --first 0     --items 12000 --arms MCI:10,MCIV:10 --tables $T --out wtu_v/wtuv_a.csv > wtu_v/wtuv_a.log || fail "wtu_rounds wtuv_a"
  ./wtu_rounds --seed 8201 --first 12000 --items 12000 --arms MCI:10,MCIV:10 --tables $T --out wtu_v/wtuv_b.csv > wtu_v/wtuv_b.log || fail "wtu_rounds wtuv_b"
}
uni(){
  mkdir -p uni || fail "mkdir uni"
  ./wtu_rounds --uniform 1 --seed 8201 --first 0 --items 24000 --arms MCI:10,MCIV:10 --tables $T --out uni/uni_a.csv > uni/uni_a.log || fail "wtu_rounds uni_a"
}
analyze(){ python3 analyze.py > results.txt || fail "analyze.py"; }
case "$1" in
  build|identity|unittest|games|wtu|wtuv|uni|analyze) "$1" ;;
  *) echo "usage: sh run_all.sh build|identity|unittest|games|wtu|wtuv|uni|analyze" >&2; exit 2 ;;
esac
