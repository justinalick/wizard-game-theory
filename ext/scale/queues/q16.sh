#!/bin/sh
cd "$(dirname "$0")/.."
while [ ! -f logs/q14.done ]; do sleep 3; done
# W16 with snapping to a tight target (suited 0.0001 per root, Wizard 0.0004, Jester 0.00015), with statistics: the W16 row of the trend tables
TAG=w16x ./solve_root.sh w16 0 0.0001 1200 100 50 stats
TAG=w16x ./solve_root.sh w16 4 0.0004 800 100 50 stats --evalcur
TAG=w16x ./solve_root.sh w16 5 0.00015 800 100 50 stats
echo "q16 done" > logs/q16.done
