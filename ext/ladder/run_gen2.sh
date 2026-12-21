#!/bin/sh
# Generation 2.  Usage: sh run_gen2.sh <stage>      stages, in order: pop fit heur search10 search20 extra
# Every job goes through bin/cpu.py (one CPU-bound process at a time, nice 10, CPU seconds booked in cpu_ledger.csv).
# Search tournaments are run in chunks of 500 games with --g0; a chunked run equals a single run (validation X3).
cd "$(dirname "$0")/srcx" || exit 1
G=../gen2; T=../t2; mkdir -p $G $T
X=./wizsimx
cpu(){ lab=$1; shift; python3 ../bin/cpu.py "$lab" -- sh -c "$*"; sleep 3; }

pop(){   # calibration sample: MCI:10 self-play (rollouts and opponent model H1), 2000 rounds per hand size
         # (x6, x3, x2 for hand sizes 1, 2, 3 as in `calib`), seed 51001, four chunks of 500.
  [ -s $G/pop_MCI10.bin ] && { echo "skip pop (gen2/pop_MCI10.bin exists; it is the four chunks joined)"; return; }
  for c in 0 1 2 3; do
    [ -s $G/pop_MCI10_c$c.bin ] || cpu pop_MCI10_c$c "$X poplog --n 4 --players MCI:10 --rounds 500 --i0 $((c*500)) --seed 51001 --out $G/tmp_c$c.bin > $G/pop_MCI10_c$c.log 2>&1 && mv $G/tmp_c$c.bin $G/pop_MCI10_c$c.bin"
  done
}
fit(){   # tables from the logs (seconds).  h2: MCI:10 sample, cells shrunk towards the H1 cell (primary).
         # h2e: the same sample with the engine's own cal_update rule.  c, ce: the same two rules on H1 self-play
         # of the same deals (controls: what the procedure and the sample size alone do to the tables).
  # The play table depends on itself through the ordering of the cards, and the undamped update keeps oscillating
  # (weighted mean change 0.004 per iteration); with half steps (--damp 0.5) it settles to 0.0005 within 20 iterations.
  [ -s $G/pop_MCI10.bin ] || cat $G/pop_MCI10_c0.bin $G/pop_MCI10_c1.bin $G/pop_MCI10_c2.bin $G/pop_MCI10_c3.bin > $G/pop_MCI10.bin
  cpu fit_all "[ -s $G/pop_H1.bin ] || $X poplog --n 4 --players H1 --rounds 2000 --seed 51001 --out $G/pop_H1.bin > $G/pop_H1.log 2>&1; \
    $X fit --n 4 --log $G/pop_MCI10.bin --init tables/h1_n4.tbl --prior tables/h1_n4.tbl --iters 30 --damp 0.5 --out $G/h2_n4.tbl > $G/fit_h2.log 2>&1; \
    $X fit --n 4 --log $G/pop_MCI10.bin --init tables/h1_n4.tbl --iters 30 --damp 0.5 --out $G/h2e_n4.tbl > $G/fit_h2e.log 2>&1; \
    $X fit --n 4 --log $G/pop_H1.bin --init tables/h1_n4.tbl --prior tables/h1_n4.tbl --iters 30 --damp 0.5 --out $G/c_n4.tbl > $G/fit_c.log 2>&1; \
    $X fit --n 4 --log $G/pop_H1.bin --init tables/h1_n4.tbl --iters 30 --damp 0.5 --out $G/ce_n4.tbl > $G/fit_ce.log 2>&1"
}
heur(){  # heuristic against heuristic, 10,000 games per seed, seeds 9201 and 9202 (fresh)
  cmd=""
  for v in h2 h2e c ce; do for s in 9201 9202; do
    [ -s $T/g_${v}_vs_3H1_s$s.csv.gz ] && [ -s $T/g_H1_vs_3${v}_s$s.csv.gz ] && { echo "skip ${v} s$s (exists)"; continue; }
    cmd="$cmd $X play --n 4 --games 10000 --seed $s --players H1@2,H1,H1,H1 --baseline H1 --t2 $G/${v}_n4.tbl --tag ${v}_vs_3H1_s$s --out $T/summary_heur.csv --gcsv $T/g_${v}_vs_3H1_s$s.csv > $T/${v}_vs_3H1_s$s.log 2>&1;"
    cmd="$cmd $X play --n 4 --games 10000 --seed $s --players H1,H1@2,H1@2,H1@2 --baseline H1@2 --t2 $G/${v}_n4.tbl --tag H1_vs_3${v}_s$s --out $T/summary_heur.csv --gcsv $T/g_H1_vs_3${v}_s$s.csv > $T/H1_vs_3${v}_s$s.log 2>&1;"
  done; done
  [ -n "$cmd" ] && cpu heur "$cmd"
  true
}
# one chunk of a search tournament:  tag focal field tables seed chunk
chunk(){
  f=$T/g_$1_s$5_c$6.csv
  [ -s $f ] || cpu $1_s$5_c$6 "$X play --n 4 --games 500 --g0 $(($6*500)) --seed $5 --players $2,$3,$3,$3 --baseline $3 $4 --tag $1_s$5_c$6 --out $T/summary_$1.csv --gcsv $T/tmp_$1_s$5_c$6.csv > $T/$1_s$5_c$6.log 2>&1 && mv $T/tmp_$1_s$5_c$6.csv $f"
}
H2T="--t2 $G/h2_n4.tbl"
search10(){   # K = 10 with the H2 model: against three H2 and against three H1; seeds 1001 and 7103, 1500 games each
  for c in 0 1 2; do for s in 1001 7103; do
    chunk MCI10g2_vs_3H2 MCI:10@2 H1@2 "$H2T" $s $c
    chunk MCI10g2_vs_3H1 MCI:10@2 H1   "$H2T" $s $c
  done; done
}
search20(){   # K = 20 with the H2 model; seeds 1001 and 7104, 1000 games each
  for c in 0 1; do for s in 1001 7104; do
    chunk MCI20g2_vs_3H2 MCI:20@2 H1@2 "$H2T" $s $c
    chunk MCI20g2_vs_3H1 MCI:20@2 H1   "$H2T" $s $c
  done; done
}
crossA(){     # generation-1 search player (model H1) among three H2: seeds 1001 and 7103, 1000 games each
  for c in 0 1; do for s in 1001 7103; do chunk MCI10g1_vs_3H2 MCI:10 H1@2 "$H2T" $s $c; done; done
}
control(){    # the search edge with the control tables C in place of H2: seeds 1001 and 7103, 1000 games each
  for c in 0 1; do for s in 1001 7103; do chunk MCI10gc_vs_3C MCI:10@2 H1@2 "--t2 $G/c_n4.tbl" $s $c; done; done
}
# A search population as the field: three MCI:10(H1) opponents.  The field's own player in the same chair comes from an
# all-MCI:10 run on the same seed (the way full/analyze.py computed "H1 among three MCI:10"); the opponents' random
# numbers are the same in both runs.  Chunks of 200 games.   spself seed chunk ;  spfocal tag focal tables seed chunk
spself(){
  f=$T/games_MCI10g1_self_s$1_c$2.csv
  [ -s $f ] || cpu MCI10g1_self_s$1_c$2 "$X play --n 4 --games 200 --g0 $(($2*200)) --seed $1 --players MCI:10 --tag MCI10g1_self_s$1_c$2 --out $T/summary_sp.csv --games-csv $T/tmp_self_s$1_c$2.csv > $T/MCI10g1_self_s$1_c$2.log 2>&1 && mv $T/tmp_self_s$1_c$2.csv $f"
}
spfocal(){
  f=$T/gsp_$1_s$4_c$5.csv
  [ -s $f ] || cpu $1_s$4_c$5 "$X play --n 4 --games 200 --g0 $(($5*200)) --seed $4 --players $2,MCI:10,MCI:10,MCI:10 $3 --tag $1_s$4_c$5 --out $T/summary_sp.csv --gcsv $T/tmp_$1_s$4_c$5.csv > $T/$1_s$4_c$5.log 2>&1 && mv $T/tmp_$1_s$4_c$5.csv $f"
}
"$@"
