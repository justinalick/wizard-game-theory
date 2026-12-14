#!/bin/sh
cd "$(dirname "$0")/.."
while [ ! -f logs/q6.done ]; do sleep 3; done
# 1. timing-only runs of the suited root: 10 iterations, no evaluation, mask-based and fast terminal evaluation
for g in w20 w24 w28 w32 w36 w40; do for f in 0 1; do
  WZ_ROOT=0 WZ_FAST=$f WZ_SNAP=1e-9 ./rt.py time_${g}_fast$f bin/$g solve --iters 10 --noeval --out tmp/time_${g}_fast$f > /dev/null 2>&1
  mv tmp/time_${g}_fast$f.result.json runs/; rm -f tmp/time_${g}_fast$f.log.csv
done; done
# 2. the 0.003 protocol with fine evaluation logs on W16 and W20 (suited 0.0009 together, Wizard 0.0018, Jester 0.0003)
TAG=w16s ./solve_root.sh w16 0 0.000225 600 20 20 stats
TAG=w16s ./solve_root.sh w16 4 0.0018 400 20 10 stats --evalcur
TAG=w16s ./solve_root.sh w16 5 0.0003 400 20 20 stats
TAG=w20p ./solve_root.sh w20 0 0.000225 600 20 20 nostats
TAG=w20p ./solve_root.sh w20 4 0.0018 400 20 10 nostats --evalcur
TAG=w20p ./solve_root.sh w20 5 0.0003 400 20 20 nostats
# 3. denser special cards: 4x4 + 4 Wizards + 4 Jesters (24 cards), same protocol
./solve_root.sh d24 0 0.000225 600 20 20 stats
./solve_root.sh d24 4 0.0018 400 20 10 stats --evalcur
./solve_root.sh d24 5 0.0003 400 20 20 stats
echo "q7a done" > logs/q7a.done
# 4. open-hand search on W24: suited and Jester roots, then the Wizard root
./pimc_root.sh w24 0
./pimc_root.sh w24 6
sh test_equiv.sh
./pimc_root.sh w24 5
echo "q7 done" > logs/q7.done
