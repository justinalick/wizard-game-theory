#!/bin/sh
# follow-up, step 1: regenerate the D24 profile (deterministic rerun, tag d24v) and check it by brute force
cd "$(dirname "$0")/.."
TAG=d24v ./solve_root.sh d24 0 0.00075 600 20 20 nostats
TAG=d24v ./solve_root.sh d24 4 0.006 400 20 10 nostats --evalcur
TAG=d24v ./solve_root.sh d24 5 0.001 400 20 20 nostats
sh naive_check2.sh d24 4 4 4 4 d24v suited jester > logs/naive_d24v.log 2>&1
echo "f1 done" > logs/f1.done
