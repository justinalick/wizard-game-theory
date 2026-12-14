#!/bin/bash
# run_all.sh -- reproduces every number in REPORT.md.
#   ./run_all.sh <stage>     stages, in this order: build calib tests h1 mc1 mc2 mc3 mc4 diag human other analyze
# Run ONE stage at a time and never edit this file while a stage is running (bash reads it incrementally).
# CPU times on the shared 2-core box are given per stage (single thread).
set -e
cd "$(dirname "$0")"
W=./wizsim; O=out; T=$O/tournaments_raw.csv; BYR=$O/tournaments_byr_raw.csv
mkdir -p $O logs tables

build(){ make wizsim wizsim_hookdemo; }

calib(){   # ~3.6 CPU-min.  n=3 needs a damped update to converge (see REPORT.md, limitations)
  $W calib --n 4 --iters 6 --rounds 20000 --final-mult 4 --seed 2026 --out tables/h1_n4.tbl | tee logs/calib_n4.log
  $W calib --n 6 --iters 6 --rounds 10000 --final-mult 3 --seed 2026 --out tables/h1_n6.tbl | tee logs/calib_n6.log
  $W calib --n 5 --iters 6 --rounds 10000 --final-mult 3 --seed 2026 --out tables/h1_n5.tbl | tee logs/calib_n5.log
  $W calib --n 3 --iters 6 --rounds 10000 --final-mult 3 --seed 2026 --out tables/h1_n3.tbl | tee logs/calib_n3.log
  $W calib --n 3 --iters 3 --rounds 10000 --final-mult 3 --resume 1 --seed 2027 --out tables/h1_n3.tbl | tee logs/calib_n3b.log
  $W calib --n 3 --iters 6 --rounds 10000 --resume 1 --seed 2028 --out tables/h1_n3.tbl | tee logs/calib_n3c.log
  $W calib --n 3 --iters 10 --rounds 10000 --resume 1 --damp 0.4 --seed 2029 --out tables/h1_n3.tbl | tee logs/calib_n3d.log
  for n in 3 4 5 6; do $W dump --n $n --out $O/h1_tables; done
}

tests(){   # ~35 CPU-s
  $W test --rounds 2000000 | tee logs/test_full.log
  ../shared/test_engine 2000000 > logs/test_engine_ref.log
  python3 analyze.py round1check | tee logs/round1check.log
  $W play --n 4 --games 40 --seed 5 --players MCI:5,H1,H0,RAND --tag det --rounds-csv /tmp/det1.csv > /dev/null
  $W play --n 4 --games 40 --seed 5 --players MCI:5,H1,H0,RAND --tag det --rounds-csv /tmp/det2.csv > /dev/null
  cmp /tmp/det1.csv /tmp/det2.csv && echo "determinism ok" | tee logs/determinism.log
  for sd in 1 2 3 4 5 6; do $W test --seed $sd --rounds 2000 2>/dev/null | grep -E "\(a\)|\(c\)|\(c!\)"; done > logs/sampler_uniformity_seeds.log
}

h1(){      # heuristic-only experiments, ~3 CPU-min
  rm -f $T $BYR
  # E1/E4/E5/E6 (H1 self-play, n=4) and E8 (same deals, dealer may not make the bids sum to r)
  $W play --n 4 --games 100000 --seed 101 --players H1 --tag selfplay_H1_n4 --agg $O/agg_H1_n4 --games-csv $O/games_H1_n4.csv --out $T
  $W play --n 4 --games 100000 --seed 101 --players H1 --variant 1 --tag selfplay_H1_n4_variant --agg $O/agg_H1_n4_variant --out $T
  # hands for the human-rule regression (E7)
  $W play --n 4 --games 5000 --seed 102 --players H1 --tag hands_H1_n4 --hands-csv $O/hands_H1_n4.csv > /dev/null
  # E2: heuristic tournaments, 1 focal player vs 3, paired with an all-field table on the same deals
  for sp in "H1:H0" "H0:H1" "RAND:H0" "RAND:H1" "H0bid:H1" "H0play:H1"; do
    f=${sp%%:*}; b=${sp##*:}
    $W play --n 4 --games 20000 --seed 201 --players $f,$b,$b,$b --baseline $b --tag E2_${f}_vs_3${b} --out $T --byr $BYR --gcsv $O/g_E2_${f}_vs_3${b}.csv
  done
  # E3: bid-rule ablation inside H1 (single deviator against three EV bidders; and all four using the rule)
  for rule in H1mean H1median H1mode; do
    $W play --n 4 --games 40000 --seed 301 --players $rule,H1,H1,H1 --baseline H1 --tag E3_${rule}_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E3_${rule}.csv
    $W play --n 4 --games 20000 --seed 302 --players $rule --tag E3_selfplay_${rule} --out $T
  done
  $W play --n 4 --games 20000 --seed 302 --players H1 --tag E3_selfplay_H1 --out $T
}

mc1(){     # Monte Carlo against three H1 on the same 3000 deals (seed 1001), paired with an all-H1 table. ~7 CPU-min
  $W play --n 4 --games 3000 --seed 1001 --players MCI:10,H1,H1,H1 --baseline H1 --tag E2_MCI10_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_MCI10_vs_3H1.csv --games-csv $O/games_MCI10_vs_3H1.csv
  $W play --n 4 --games 1500 --seed 1001 --players MC:10,H1,H1,H1 --baseline H1 --tag E2_MCU10_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_MCU10_vs_3H1.csv
  $W play --n 4 --games 2000 --seed 1001 --players MCIbid:40,H1,H1,H1 --baseline H1 --tag E2_MCIbid40_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_MCIbid40_vs_3H1.csv
  $W play --n 4 --games 2000 --seed 1001 --players MCIplay:10,H1,H1,H1 --baseline H1 --tag E2_MCIplay10_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_MCIplay10_vs_3H1.csv
}
mc2(){     # strength versus K (same deals as mc1) and MC against three H0. ~5 CPU-min
  $W play --n 4 --games 1500 --seed 1001 --players MCI:5,H1,H1,H1 --baseline H1 --tag E2_MCI5_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_MCI5_vs_3H1.csv
  $W play --n 4 --games 1000 --seed 1001 --players MCI:20,H1,H1,H1 --baseline H1 --tag E2_MCI20_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_MCI20_vs_3H1.csv
  $W play --n 4 --games 300 --seed 1001 --players MCI:40,H1,H1,H1 --baseline H1 --tag E2_MCI40_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_MCI40_vs_3H1.csv
  $W play --n 4 --games 800 --seed 1002 --players MCI:10,H0,H0,H0 --baseline H0 --tag E2_MCI10_vs_3H0 --out $T --byr $BYR --gcsv $O/g_E2_MCI10_vs_3H0.csv
}
mc3(){     # MCI self-play (E1, E4, E5, E6, E9) and one H1 among three MCI on the same deals (seed 1003). ~6 CPU-min
  $W play --n 4 --games 800 --seed 1003 --players MCI:10 --tag selfplay_MCI10_n4 --agg $O/agg_MCI10_n4 --games-csv $O/games_MCI10_n4.csv --rounds-csv $O/rounds_MCI10_n4.csv --hands-csv $O/hands_MCI10_n4.csv --out $T
  $W play --n 4 --games 800 --seed 1003 --players H1,MCI:10,MCI:10,MCI:10 --tag E2_H1_vs_3MCI10 --out $T --byr $BYR --gcsv $O/g_E2_H1_vs_3MCI10.csv --rounds-csv $O/rounds_H1_vs_3MCI10.csv --games-csv $O/games_H1_vs_3MCI10.csv
}
mc4(){     # returns to search head to head, and other table sizes. ~3 CPU-min
  $W play --n 4 --games 400 --seed 1004 --players MCI:20,MCI:5,MCI:5,MCI:5 --tag E2_MCI20_vs_3MCI5 --out $T --byr $BYR --gcsv $O/g_E2_MCI20_vs_3MCI5.csv
  $W play --n 3 --games 400 --seed 1005 --players MCI:10,H1,H1 --baseline H1 --tag E2_n3_MCI10_vs_2H1 --out $T --gcsv $O/g_E2_n3_MCI10_vs_2H1.csv
  $W play --n 6 --games 600 --seed 1006 --players MCI:10,H1,H1,H1,H1,H1 --baseline H1 --tag E2_n6_MCI10_vs_5H1 --out $T --gcsv $O/g_E2_n6_MCI10_vs_5H1.csv
}

human(){   # E7: human rule fitted by `python3 analyze.py humanfit` (writes human_rule.txt). ~1.5 CPU-min
  python3 analyze.py humanfit
  $W play --n 4 --games 20000 --seed 1001 --players HUM,H1,H1,H1 --baseline H1 --hum human_rule.txt --tag E2_HUM_vs_3H1 --out $T --byr $BYR --gcsv $O/g_E2_HUM_vs_3H1.csv
  $W play --n 4 --games 20000 --seed 1001 --players H0bid,H1,H1,H1 --baseline H1 --tag E2_H0bid_vs_3H1_seed1001 --out $T --gcsv $O/g_E2_H0bid_vs_3H1b.csv
  $W bidcmp --n 4 --hands 2400 --K 160 --pool 8 --seed 501 --hum human_rule.txt --out $O/bidcmp.csv
}

other(){   # other table sizes: H1 self-play and H1 against H0 (n = 3 and n = 6). ~1 CPU-min
  $W play --n 3 --games 30000 --seed 111 --players H1 --tag selfplay_H1_n3 --agg $O/agg_H1_n3 --games-csv $O/games_H1_n3.csv --out $T
  $W play --n 6 --games 30000 --seed 111 --players H1 --tag selfplay_H1_n6 --agg $O/agg_H1_n6 --games-csv $O/games_H1_n6.csv --out $T
  $W play --n 3 --games 10000 --seed 211 --players H1,H0,H0 --baseline H0 --tag E2_n3_H1_vs_2H0 --out $T
  $W play --n 3 --games 10000 --seed 211 --players H0,H1,H1 --baseline H1 --tag E2_n3_H0_vs_2H1 --out $T
  $W play --n 6 --games 10000 --seed 211 --players H1,H0,H0,H0,H0,H0 --baseline H0 --tag E2_n6_H1_vs_5H0 --out $T
  $W play --n 6 --games 10000 --seed 211 --players H0,H1,H1,H1,H1,H1 --baseline H1 --tag E2_n6_H0_vs_5H1 --out $T
}
analyze(){ python3 analyze.py all humaneval othern publish > logs/analysis.log; python3 make_report.py; }

diag(){    # why Monte Carlo is weaker against H0: the same deals as E2_MCI10_vs_3H0 with uniform worlds (no bid inference). ~0.5 CPU-min
  $W play --n 4 --games 500 --seed 1002 --players MC:10,H0,H0,H0 --baseline H0 --tag E2_MCU10_vs_3H0 --out $T --gcsv $O/g_E2_MCU10_vs_3H0.csv
}
"$@"
