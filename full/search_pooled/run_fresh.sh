#!/bin/sh
# Second and third sets of deals for the search-against-heuristic tournaments.
# The original runs (../run_all.sh, stage mc1) all used seed 1001; these use fresh seeds.
# Usage: sh run_fresh.sh A   (and B, C, D, E; A and B can run side by side on two cores). About 23 CPU-minutes in all.
cd "$(dirname "$0")/.." || exit 1          # the full/ directory, where ./wizsim and tables/ live
O=search_pooled/fresh
run(){ ./wizsim play --n 4 --games $3 --seed $2 --players $1,H1,H1,H1 --baseline H1 --tag fresh_$4 --out $O/summary_$4.csv --gcsv $O/g_$4.csv > $O/$4.log 2>&1; }
case $1 in
 A) run MCI:10 7103 3000 MCI10; run MCI:40 7105 1000 MCI40;;
 B) run MCI:20 7104 2000 MCI20; run MC:10 7101 1500 MCU10; run MCI:5 7102 1500 MCI5; run MCIplay:10 7106 2000 MCIplay10; run MCIbid:40 7107 2000 MCIbid40;;
 # paired runs on the deal set of the K = 10 bid-informed run (seed 7103)
 C) run MC:10 7103 3000 MCU10_on7103;;
 D) run MCI:5 7103 3000 MCI5_on7103;;
 # the K = 10 run again, also writing every player's game total (for series.py); identical games to stage A
 E) ./wizsim play --n 4 --games 3000 --seed 7103 --players MCI:10,H1,H1,H1 --baseline H1 --tag fresh_MCI10_games --out $O/summary_MCI10_games.csv --gcsv $O/g_MCI10_check.csv --games-csv $O/games_MCI10_s7103.csv > $O/MCI10_games.log 2>&1;;
 *) echo "usage: sh run_fresh.sh A|B|C|D|E";;
esac
