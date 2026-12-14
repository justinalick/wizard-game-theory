#!/bin/sh
# run_width.sh -- Part B item 7: the same W24 suited root, same settings, same iterations as run_w24.sh, with
#   bin/w24_w32  (src/wz2_w32.c: 32-bit card sets, the original solver's mask arithmetic)
#   bin/w24_hi   (src/wz2_hi.c : 64-bit card sets with every card moved to bits 40..63)
# and the mask-based certificate of each saved profile.  Compared with bin/w24 (64-bit, as shipped) by compare_width.py.
cd "$(dirname "$0")"
for v in w32 hi; do
  WZ_ROOT=0 WZ_FAST=1 WZ_SNAP=1e-9 python3 ../rt.py scale_w24_${v}_solve bin/w24_$v solve --algo lcfr --iters 600 --target 0.0006 --evalfrom 100 --evalevery 20 --out tmp/w24_${v}_r0 --save > logs/w24_${v}_r0_solve.log 2>&1
  WZ_ROOT=0 WZ_FAST=0 python3 ../rt.py scale_w24_${v}_cert bin/w24_$v eval tmp/w24_${v}_r0.avg.strat > out/w24_${v}_r0_cert.json 2> logs/w24_${v}_r0_cert.log
  WZ_ROOT=0 WZ_FAST=1 python3 ../rt.py scale_w24_${v}_cert_fast bin/w24_$v eval tmp/w24_${v}_r0.avg.strat > out/w24_${v}_r0_cert_fast.json 2>> logs/w24_${v}_r0_cert.log
done
echo done > logs/run_width.done
