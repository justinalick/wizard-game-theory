#!/bin/sh
# reproduce.sh -- every run behind REPORT.md, in the order of the report.  Run from ext/scale/ after the build lines of
# REPORT.md Section 6.  One process at a time.  CPU seconds measured here are in the comments (two shared cores, nice 10).
# Peak memory 2.6 GB (Wizard root of W36, two-table mode); 4.0 GB for the two real-deck roots of the follow-up (Section 3.8).  Results go to runs/ and out/; strategies (temporary, large) to tmp/.
# The queue scripts q*.sh are the record of how the runs were actually launched; this file is the clean equivalent.
set -e
mkdir -p bin tmp runs out logs runs/nosnap out/nosnap runs/first_w16 runs/tie_noise_experiments
E=runs/tie_noise_experiments
# ---- validation -------------------------------------------------------------------------------------------------
sh test_equiv.sh                                              # 16 s  -> out/equiv_w11.txt
sh validate_misc.sh                                           # 40 s  -> out/leaftest.txt, out/selftest_w11.txt, out/tie_noise_w11.txt
for q in 0 3; do WZ_ROOT=$q bin/w16 solve --iters 60 --evalfrom 60 --evalevery 60 --out tmp/iso_w16_q$q; mv tmp/iso_w16_q$q.result.json runs/; done   # 3 s
# ---- 3.1 W16 regression, original arithmetic (no snapping, mask-based evaluation) -------------------------------
FAST=0 SNAP=0 TAG=w16 ./solve_root.sh w16 0 0 400 400 400 nostats; cp runs/w16_r0.result.json runs/first_w16/   # 8 s  (suited root at 400 iterations)
FAST=0 SNAP=0 TAG=w16 ./solve_root.sh w16 5 0 400 400 400 nostats; cp runs/w16_r5.result.json runs/first_w16/   # 10 s (Jester root at 400)
FAST=0 SNAP=0 TAG=w16 ./solve_root.sh w16 0 0 600 600 600 stats                                                # 12 s
FAST=0 SNAP=0 TAG=w16 ./solve_root.sh w16 4 0 700 400 100 stats                                                # 43 s
FAST=0 SNAP=0 TAG=w16 ./solve_root.sh w16 5 0 600 600 600 stats                                                # 15 s
mv runs/w16_r*.log.csv runs/w16_r*.result.json runs/nosnap/; mv out/w16_r*_stats.json out/w16_r*_cert.json out/nosnap/
# ---- 2.3 / 3.2 W20 with the original arithmetic (stalls), and the tie-noise experiments -------------------------
FAST=0 SNAP=0 ./solve_root.sh w20 0 0.0001 2400 800 100 nostats                                                # 68 s  (reaches the target at 1000)
FAST=0 SNAP=0 ./solve_root.sh w20 4 0 600 600 600 nostats --evalcur                                            # 116 s
mv runs/w20_r0.* runs/w20_r4.* runs/nosnap/; rm -f out/w20_r0_cert.json out/w20_r4_cert.json
WZ_ROOT=4 bin/w20 solve --iters 700 --evalfrom 500 --evalevery 100 --out $E/w20_r4_lcfr_avg                    # 136 s (average strategy at 500, 600, 700)
WZ_ROOT=5 bin/w20 solve --iters 600 --evalfrom 300 --evalevery 100 --out runs/nosnap/w20_r5_killed             # 41 s
WZ_ROOT=5 WZ_SNAP=1e-12 bin/w20 solve --iters 300 --evalfrom 100 --evalevery 100 --out $E/w20_r5_snap          # 23 s
WZ_ROOT=4 WZ_SNAP=1e-12 bin/w20 solve --iters 200 --evalfrom 50 --evalevery 50 --evalcur --out $E/w20_r4_snap  # 48 s
WZ_ROOT=4 WZ_SYMNAME=1 bin/w20 solve --iters 200 --evalfrom 50 --evalevery 50 --evalcur --out $E/w20_r4_symname > $E/w20_r4_symname_200.log   # 45 s
WZ_ROOT=0 WZ_FAST=0 WZ_SNAP=1e-9 bin/w24 solve --iters 120 --evalfrom 40 --evalevery 20 --out $E/w24_r0_fast0 > $E/test_w24_r0_fast0_snap1e-9.log   # 20 s
WZ_ROOT=0 WZ_FAST=1 WZ_SNAP=1e-9 bin/w24 solve --iters 220 --evalfrom 40 --evalevery 20 --out $E/w24_r0_fast1_snap1e-9_killed                       # 29 s
# ---- 3.2 W20, production setting (fast evaluation for the iterations, snapping 1e-9, certificate by mask-based eval)
./solve_root.sh w20 0 0.0001  1200 200 100 stats                                                              # 11 s
./solve_root.sh w20 4 0.0004  600 100 50 stats --evalcur                                                      # 30 s
./solve_root.sh w20 5 0.00015 800 100 50 stats                                                                # 15 s
sh naive_check.sh w20 4 4 2 2                                                                                  # brute force, see out/w20_naive_compare.txt for its CPU
# ---- 3.3 larger decks: contribution targets 0.003 (suited roots together), 0.006 (Wizard), 0.001 (Jester) -------
./solve_root.sh w24 0 0.0006 600 100 20 stats                                                                 # 32 s
./solve_root.sh w24 5 0.006 300 20 10 stats --evalcur                                                         # 10 s
./solve_root.sh w24 6 0.001 400 20 20 stats                                                                   # 6 s
NOCUR=1 ./solve_root.sh w28 0 0.0005 600 150 25 stats                                                         # 35 s (average strategy only)
./solve_root.sh w28 6 0.006 300 20 10 stats                                                                   # 19 s (tags w28 and w32 add --evalcur)
./solve_root.sh w28 7 0.001 400 40 20 stats                                                                   # 9 s
./solve_root.sh w32 0 0.00043 500 40 20 nostats                                                               # 17 s
./solve_root.sh w32 7 0.006 300 20 10 nostats                                                                 # 31 s, 2.1 GB
./solve_root.sh w32 8 0.001 400 20 20 nostats                                                                 # 9 s
./solve_root.sh w36 0 0.000375 400 20 20 nostats --evalcur
./solve_root.sh w36 8 0.006 200 20 10 nostats --noavg                                                         # two tables, 2.6 GB
./solve_root.sh w36 9 0.001 400 20 20 nostats --evalcur
# ---- 3.4 timing-only runs (suited root, 6 iterations, no evaluation) and the iteration-count protocol -----------
for g in w20 w24 w28 w32 w36 w40; do for f in 0 1; do
  WZ_ROOT=0 WZ_FAST=$f WZ_SNAP=1e-9 bin/$g solve --iters 6 --noeval --out tmp/time_${g}_fast$f; mv tmp/time_${g}_fast$f.result.json runs/; done; done   # 46 s in all
WZ_ROOT=0 WZ_FAST=1 WZ_SNAP=1e-9 bin/w44 solve --iters 6 --noeval --out tmp/time_w44_fast1; mv tmp/time_w44_fast1.result.json runs/                  # 2 GB
TAG=w16s ./solve_root.sh w16 0 0.00075 600 20 20 stats;   TAG=w16s ./solve_root.sh w16 4 0.006 400 20 10 stats --evalcur;   TAG=w16s ./solve_root.sh w16 5 0.001 400 20 20 stats    # 5 s
TAG=w20p ./solve_root.sh w20 0 0.00075 600 20 20 nostats; TAG=w20p ./solve_root.sh w20 4 0.006 400 20 10 nostats --evalcur; TAG=w20p ./solve_root.sh w20 5 0.001 400 20 20 nostats  # 15 s
TAG=w24c ./solve_root.sh w24 0 0.0006 600 20 20 nostats;  TAG=w24c ./solve_root.sh w24 6 0.001 400 20 20 nostats   # tags ending in c add --evalcur
TAG=w20c ./solve_root.sh w20 0 0.00075 600 20 20 nostats; TAG=w20c ./solve_root.sh w20 5 0.001 400 20 20 nostats
TAG=w16c ./solve_root.sh w16 0 0.00075 600 20 20 nostats; TAG=w16c ./solve_root.sh w16 5 0.001 400 20 20 nostats
TAG=w28c ./solve_root.sh w28 0 0.0005 600 20 20 nostats
# ---- 3.5 W16 with snapping, tight (the W16 row of the trend tables) ----------------------------------------------
TAG=w16x ./solve_root.sh w16 0 0.0001 1200 100 50 stats; TAG=w16x ./solve_root.sh w16 4 0.0004 800 100 50 stats --evalcur; TAG=w16x ./solve_root.sh w16 5 0.00015 800 100 50 stats
# ---- 3.6 open-hand search ---------------------------------------------------------------------------------------
for g in w16 w20; do for b in pimc pimcb; do bin/orig_$g base $b tmp/${g}_$b.strat; bin/orig_$g eval tmp/${g}_$b.strat --decomp > out/orig_${g}_${b}_eval.json
  bin/orig_$g eval tmp/${g}_$b.strat --roots > out/orig_${g}_${b}_roots.json; done; done                        # W16 8 + 19 s, W20 56 + 133 s, evaluations 2 s each
./pimc_root.sh w24 0; ./pimc_root.sh w24 6                                                                     # suited and Jester roots of W24
# ---- 3.7 denser special cards ------------------------------------------------------------------------------------
./solve_root.sh d24 0 0.00075 600 20 20 stats; ./solve_root.sh d24 4 0.006 400 20 10 stats --evalcur; ./solve_root.sh d24 5 0.001 400 20 20 stats
# ---- 3.8 follow-up: the real deck (suited root 0 and Jester root 14).  Needs bin/r60 (./build.sh r60 4 13 4 4). -------------
# One process at a time.  The real_*.sh scripts set ulimit -v 5800000 and nice -n 5 and refuse to start with too little free memory.
sh queues/f1.sh                                               # 57 s   D24 again (tag d24v, deterministic) + brute force on a suited and a Jester upcard (165 s)
sh queues/f2.sh                                               # 92 s   brute force on a Wizard upcard of D24 -> out/d24v_naive_compare.txt
for r in 0 4 5; do cmp out/d24_r${r}_cert.json out/d24v_r${r}_cert.json && echo "D24 root $r: certificate of the rerun (tag d24v) is byte-identical to the first run (out/d24_r${r}_cert.json)"; done > out/determinism_d24.txt
sh validate_followup.sh                                       # 15 s   -> out/savebest_check_w20.txt
sh validate_realdeck_method.sh                                # 40 s   -> out/realdeck_method_check_w20.txt
for r in 0 5; do cmp out/w20_r${r}_cert.json out/w20v_r${r}_cert.json && echo "W20 root $r: certificate of the rerun (tag w20v) is byte-identical to the first run (out/w20_r${r}_cert.json)"; done > out/determinism_w20.txt
bin/r60 leaftest 50000 > out/leaftest_r60.txt                 # a few seconds
(
  # Use a private subdirectory of WIZ_TMP (default $HOME/wizard-scratch/real60).
  W=${WIZ_TMP:-"$HOME/wizard-scratch/real60"}
  mkdir -p -- "$W"
  WIZ_TMP=$(mktemp -d -- "$W/reproduce.XXXXXX")
  export WIZ_TMP
  cleanup_real() {
    for root in 0 14; do
      P=$WIZ_TMP/r60_r$root
      rm -f -- "$P.best.strat" "$P.log.csv" "$P.result.json"
    done
    rm -f -- "$WIZ_TMP/.wz2-strategy."*
    rmdir -- "$WIZ_TMP"
  }
  trap cleanup_real 0
  trap 'exit 1' HUP INT TERM
  ./real_time.sh 0 3                                          # 18 s, 3.7 GB   timing run of the suited root
  ./real_root.sh 0 0.003 100 10                               # 202 s, 4.0 GB  suited root, stops at conditional NashConv <= 0.003 (iteration 40)
  ./real_cert.sh 0                                            # 115 s, 2.2 GB  out/r60_r0_{cert,cert_fast,hit,bidvalues}.json, out/r60_r0_{bids,bidvalues}.csv.gz
  ./real_root.sh 14 0.005 100 10                              # 291 s, 4.0 GB  Jester root, stops at <= 0.005 (iteration 60)
  ./real_cert.sh 14                                           # 115 s
)
python3 realdeck.py r60 4 13 4 4 > /dev/null                  # 4 s    -> out/r60_bids.json, out/r60_bids*.md, out/r60_bid_values.md, out/r60_seat1_*.csv
sh final_check.sh                                             # 30 s   -> out/final_source_check.txt
# ---- tables and report ------------------------------------------------------------------------------------------
python3 sizes.py; python3 agg.py; python3 rules.py w16x 3 4 2 2 w20 4 4 2 2 w24 4 5 2 2 w28 4 6 2 2 d24 4 4 4 4
python3 pimc_table.py; python3 scaling.py; python3 ledger_table.py; python3 mkreport.py
