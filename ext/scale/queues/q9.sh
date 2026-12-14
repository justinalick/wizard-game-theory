#!/bin/sh
cd "$(dirname "$0")/.."
while [ ! -f logs/q8.done ]; do sleep 3; done
# timing of the suited root on 44 cards (fast terminal evaluation only; 2 GB)
WZ_ROOT=0 WZ_FAST=1 WZ_SNAP=1e-9 ./rt.py time_w44_fast1 bin/w44 solve --iters 6 --noeval --out tmp/time_w44_fast1 > /dev/null 2>&1
mv tmp/time_w44_fast1.result.json runs/; rm -f tmp/time_w44_fast1.log.csv
# suited and Jester roots of W16, W20, W24 again with the current strategy evaluated as well (tags ending in c), for a
# like-for-like count of iterations with W28 and W32
TAG=w24c ./solve_root.sh w24 0 0.0006 600 20 20 nostats
TAG=w24c ./solve_root.sh w24 6 0.001 400 20 20 nostats
TAG=w20c ./solve_root.sh w20 0 0.00075 600 20 20 nostats
TAG=w20c ./solve_root.sh w20 5 0.001 400 20 20 nostats
TAG=w16c ./solve_root.sh w16 0 0.00075 600 20 20 nostats
TAG=w16c ./solve_root.sh w16 5 0.001 400 20 20 nostats
echo "q9 done" > logs/q9.done
