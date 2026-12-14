#!/bin/sh
# validate_followup.sh : checks of the code paths added for the real-deck runs, on W20 where everything can be cross-checked.
# (about 15 CPU-s)  -> out/savebest_check_w20.txt
cd "$(dirname "$0")"; O=out/savebest_check_w20.txt
echo "W20 Jester root, two-table mode with the best current strategy written to disk (--noavg --savebest), 100 iterations, evaluation every 10" > $O
WZ_ROOT=5 WZ_FAST=1 WZ_SNAP=1e-9 nice -n 10 bin/w20 solve --iters 100 --evalfrom 10 --evalevery 10 --ctarget 0.002 --noavg --savebest --out tmp/sb20 | sed 's/^/  /' >> $O
echo "result file of the run:" >> $O; sed 's/^/  /' tmp/sb20.result.json >> $O
echo "eval of the saved best profile, mask-based evaluation (must equal the result file):" >> $O; WZ_ROOT=5 WZ_FAST=0 nice -n 10 bin/w20 eval tmp/sb20.best.strat | sed 's/^/  /' >> $O
echo "the same run with three tables and --evalcur (current-strategy NashConv per evaluation must be the same sequence; column nc_cur):" >> $O
WZ_ROOT=5 WZ_FAST=1 WZ_SNAP=1e-9 nice -n 10 bin/w20 solve --iters 100 --evalfrom 10 --evalevery 10 --evalcur --out tmp/sb20b > /dev/null; cut -d, -f1,14 tmp/sb20b.log.csv | tr '\n' ' ' >> $O; echo >> $O
echo "two-table run, column nc_cur:" >> $O; cut -d, -f1,14 tmp/sb20.log.csv | tr '\n' ' ' >> $O; echo >> $O
rm -f tmp/sb20*
