#!/bin/sh
# validate_realdeck_method.sh : checks the read-outs used on the real deck (realdeck.py: bid statistics and rules from sums over
# pairs of hands; hitprob: hit probabilities by traversal; bidvalues: the value of every bid) against deal enumeration (stats) and the certificate, on W20.  About 40 CPU-s.
# The W20 profile is regenerated with the commands of Section 3.2 (tag w20v; the run is deterministic).
# -> out/realdeck_method_check_w20.txt, out/w20v_*
cd "$(dirname "$0")"
if [ ! -f tmp/w20v_r0.avg.strat ]; then TAG=w20v ./solve_root.sh w20 0 0.0001 1200 200 100 stats; fi
if [ ! -f tmp/w20v_r5.avg.strat ]; then TAG=w20v ./solve_root.sh w20 5 0.00015 800 100 50 stats; fi
for root in 0 5; do
  WZ_ROOT=$root ./rt.py hit_w20v_r$root bin/w20 hitprob tmp/w20v_r$root.avg.strat > out/w20v_r${root}_hit.json
  WZ_ROOT=$root ./rt.py bids_w20v_r$root bin/w20 biddump tmp/w20v_r$root.avg.strat out/w20v_r${root}_bids.csv; gzip -9 -f out/w20v_r${root}_bids.csv
  WZ_ROOT=$root ./rt.py reach0_w20v_r$root bin/w20 stats tmp/w20v_r$root.avg.strat --csv tmp/w20v_r${root}_reach0.csv --minreach 0 > /dev/null
  WZ_ROOT=$root WZ_FAST=0 ./rt.py bidvalues_w20v_r$root bin/w20 bidvalues tmp/w20v_r$root.avg.strat out/w20v_r${root}_bidvalues.csv --check 40 > out/w20v_r${root}_bidvalues.json; gzip -9 -f out/w20v_r${root}_bidvalues.csv
done
./rt.py realdeck_w20v python3 realdeck.py w20v 4 4 2 2 > /tmp/wizscale/realdeck_w20v.txt
python3 realdeck_check.py > /dev/null; cat out/realdeck_method_check_w20.txt
rm -f tmp/w20v_r*_reach0.csv
