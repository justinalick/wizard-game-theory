#!/bin/sh
# run_w24.sh -- Part B item 6: regenerate the suited-upcard root profile of W24 with the scale agent's settings
# (solve_root.sh: WZ_ROOT=0 WZ_FAST=1 WZ_SNAP=1e-9, `solve --algo lcfr --iters 600 --target 0.0006 --evalfrom 100
#  --evalevery 20 --save`, which stops at iteration 260), certify it with the solver's mask-based `eval`, dump it, and run
# the brute force naive_sub.c on ONE suited upcard (id 0 = suit 0 rank 0).  One process at a time, nice -n 5 (../rt.py).
# Sources: src/ (snapshot of ext/scale taken at 05:26 UTC, md5 in src/MD5SUMS.txt).  Binaries: bin/w24, bin/naive_w24.
cd "$(dirname "$0")"; mkdir -p tmp out logs
WZ_ROOT=0 WZ_FAST=1 WZ_SNAP=1e-9 python3 ../rt.py scale_w24_r0_solve bin/w24 solve --algo lcfr --iters 600 --target 0.0006 --evalfrom 100 --evalevery 20 --out tmp/w24_r0 --save > logs/w24_r0_solve.log 2>&1
WZ_ROOT=0 WZ_FAST=0 python3 ../rt.py scale_w24_r0_cert bin/w24 eval tmp/w24_r0.avg.strat > out/w24_r0_cert.json 2> logs/w24_r0_cert.log
WZ_ROOT=0 WZ_FAST=1 python3 ../rt.py scale_w24_r0_cert_fast bin/w24 eval tmp/w24_r0.avg.strat > out/w24_r0_cert_fast.json 2>> logs/w24_r0_cert.log
WZ_ROOT=0 python3 ../rt.py scale_w24_r0_dump bin/w24 dump tmp/w24_r0.avg.strat tmp/w24_r0.csv > logs/w24_r0_dump.log 2>&1
python3 ../rt.py scale_w24_naive_u0 bin/naive_w24 tmp/w24_r0.csv --upcard 0 > out/w24_naive_suited_rank0.json 2> logs/w24_naive_u0.log
echo done > logs/run_w24.done
