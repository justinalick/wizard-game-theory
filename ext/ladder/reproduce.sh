#!/bin/sh
# reproduce.sh -- every command behind the numbers of ext/ladder, in order, with the CPU seconds measured on the
# shared 2-core machine (cpu_ledger.csv has one line per job).  Run ONE stage at a time:  sh reproduce.sh <stage>
# Stages: build validate task1 pop fit heur search10 search20 extra analyze
# The run scripts skip a job whose output file exists; to rerun from scratch use a fresh copy of this directory
# without t1/, t2/ and gen2/ (keep src/, srcx/, shared/, bin/ and the scripts).
# Seeds: 8101, 8102 (Task 1); 51001 (calibration sample); 9201, 9202 (heuristic tournaments);
#        1001, 7103, 7104 (search tournaments, the deals of the committed generation-1 runs);
#        1003, 7203 (three MCI:10 as the field); 4711 (validation X5).
# Every stage stops with exit status 1 at the first command that fails (build, simulator, reduction, comparison).
# The helper scripts run_task1.sh, run_gen2.sh and run_extra.sh do not pass on the exit status of each job they
# start; task1 therefore also checks that every per-game file it needs exists and holds the full number of games.
cd "$(dirname "$0")" || exit 1
fail(){ echo "FAILED: $*" >&2; exit 1; }
build(){      # 6 CPU-s
  python3 make_srcx.py || fail "make_srcx.py"           # srcx/ = src/ + the extension (srcx/ladder.h is kept as is)
  python3 bin/cpu.py build -- sh -c "cd src && make wizsim && cd ../srcx && make wizsimx" || fail "make"
}
validate(){   # 35 CPU-s
  python3 bin/cpu.py test -- sh -c "cd src && ./wizsim test > ../logs/test_pristine.log 2>&1" || fail "wizsim test (logs/test_pristine.log)"
  python3 bin/cpu.py validate40 -- sh -c "cd src && ./wizsim play --n 4 --games 40 --seed 7103 --players MCI:10,H1,H1,H1 --baseline H1 --tag t --out ../validation/s.csv --gcsv ../validation/g.csv > ../validation/validate40.log 2>&1" || fail "wizsim validate40"
  head -41 ../../full/search_pooled/fresh/g_MCI10.csv | cmp - validation/g.csv || fail "first 40 games differ"
  echo "first 40 games identical"
  python3 bin/cpu.py xval -- sh run_xval.sh || fail "run_xval.sh"             # extended engine, checks X1-X5 -> validation/xval.txt
  python3 bin/cpu.py refcheck -- sh run_refcheck.sh || fail "run_refcheck.sh" # five committed per-game files -> validation/refcheck.txt
}
task1(){      # 796 CPU-s: K=80 2 x 145, K=40 2 x 71, K=160 2 x 182
  sh run_task1.sh || fail "run_task1.sh"
  for fn in MCI40_s8101:400 MCI40_s8102:400 MCI80_s8101:400 MCI80_s8102:400 MCI160_s8101:250 MCI160_s8102:250; do
    f=${fn%:*}; n=${fn#*:}
    [ -s t1/g_$f.csv ] || fail "t1/g_$f.csv missing or empty (see t1/$f.log)"
    got=$(($(wc -l < t1/g_$f.csv) - 1))      # header line + one line per game
    [ "$got" -eq "$n" ] || fail "t1/g_$f.csv has $got games, expected $n (partial run? see t1/$f.log)"
    if [ -s t1/rounds_$f.csv ]; then     # a fresh run: reduce the rounds file, then compress it
      python3 reduce_rounds.py t1/rounds_$f.csv t1/focal_rounds_$f.csv || fail "reduce_rounds.py $f"
      gzip -9f t1/rounds_$f.csv || fail "gzip $f"
    else                                 # a checkout of the repository: the committed rounds files are compressed
      python3 reduce_rounds.py t1/rounds_$f.csv.gz t1/focal_rounds_$f.csv || fail "reduce_rounds.py $f (t1/rounds_$f.csv.gz)"
    fi
  done
}
pop(){ sh run_gen2.sh pop || fail "run_gen2.sh pop"; }             # 343 CPU-s: 46,000 rounds of MCI:10 self-play, logged
fit(){ sh run_gen2.sh fit || fail "run_gen2.sh fit"; }             # 27 CPU-s: H1 self-play on the same deals, four table fits
heur(){ sh run_gen2.sh heur || fail "run_gen2.sh heur"; for f in t2/g_*_vs_3H1_s92*.csv t2/g_H1_vs_3*_s92*.csv; do [ ! -f "$f" ] || gzip -6 "$f" || fail "gzip $f"; done; }   # 59 CPU-s
search10(){ sh run_gen2.sh search10 || fail "run_gen2.sh search10"; }   # 12 chunks x 23 CPU-s
search20(){ sh run_gen2.sh search20 || fail "run_gen2.sh search20"; }   # 8 chunks x 47 CPU-s
extra(){ for s in crossA sp sph1 control; do sh run_extra.sh $s || fail "run_extra.sh $s"; done; }   # see cpu_ledger.csv
analyze(){    # seconds
  python3 analyze_t1.py > /dev/null || fail "analyze_t1.py"
  python3 analyze_t2.py > /dev/null || fail "analyze_t2.py"
  python3 compare_tables.py src/tables/h1_n4.tbl gen2/h2_n4.tbl gen2/c_n4.tbl > gen2/table_differences.tmp \
    && mv gen2/table_differences.tmp gen2/table_differences.txt || { rm -f gen2/table_differences.tmp; fail "compare_tables.py (needs numpy)"; }
  echo "tables: t1/results_t1.txt t2/results_t2.txt gen2/table_differences.txt"
}
case "$1" in
  build|validate|task1|pop|fit|heur|search10|search20|extra|analyze) "$1" ;;
  *) echo "usage: sh reproduce.sh build|validate|task1|pop|fit|heur|search10|search20|extra|analyze" >&2; exit 2 ;;
esac
