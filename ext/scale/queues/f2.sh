#!/bin/sh
# follow-up step 1, optional part: brute force (naive_sub.c) on the Wizard upcard of D24 (card id 16), profile tmp/d24v_r4.avg.strat
cd "$(dirname "$0")/.."
WZ_ROOT=4 ./rt.py dump_d24v_r4 bin/d24 dump tmp/d24v_r4.avg.strat tmp/d24v_r4.csv
./rt.py naive_d24v_wizard bin/naive_d24 tmp/d24v_r4.csv --upcard 16 > out/d24v_naive_wizard.json
rm -f tmp/d24v_r4.csv
python3 naive_compare2.py d24v 4 suited jester wizard > out/d24v_naive_compare.txt
