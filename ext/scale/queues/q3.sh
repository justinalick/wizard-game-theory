#!/bin/sh
cd "$(dirname "$0")/.."
# wait for the first W16 chain
while ! grep -q "w16 done" logs/solve_w16.log 2>/dev/null; do sleep 2; done
mkdir -p runs/first_w16 && cp runs/w16_r*.log.csv runs/w16_r*.result.json runs/first_w16/ 2>/dev/null
# isomorphism of suited roots: upcard rank 0 and rank 3 of W16, 60 iterations each
for q in 0 3; do WZ_ROOT=$q ./rt.py iso_w16_q$q bin/w16 solve --iters 60 --evalfrom 60 --evalevery 60 --out tmp/iso_w16_q$q > /dev/null 2>&1; mv tmp/iso_w16_q$q.result.json runs/; rm -f tmp/iso_w16_q$q.log.csv; done
# W16 regression: suited and Jester roots at a fixed 600 iterations (the Wizard root ran 700 in the first chain, with a log line at 600)
./solve_root.sh w16 0 0 600 600 600 stats
./solve_root.sh w16 5 0 600 600 600 stats
echo "w16 regression done" >> logs/solve_w16.log
# W20 to total NashConv 0.001: contribution targets 0.4 (4 suited roots together), 0.45 (Wizard), 0.15 (Jester) of the total
./solve_root.sh w20 0 0.0001  2400 800 100 stats
./solve_root.sh w20 4 0.00045 1200 500 100 stats
./solve_root.sh w20 5 0.00015 1000 300 100 stats
echo "w20 done" >> logs/solve_w20.log
# W24 to total NashConv 0.01: suited 0.4*0.01/5 per root, Wizard 0.0045, Jester 0.0015
./solve_root.sh w24 0 0.0008 500 80 20 stats
./solve_root.sh w24 5 0.0045 400 60 20 stats
./solve_root.sh w24 6 0.0015 400 40 20 stats
echo "w24 done" >> logs/solve_w24.log
