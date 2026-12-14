#!/bin/sh
cd "$(dirname "$0")/.."
while [ ! -f logs/q9.done ]; do sleep 3; done
./rt.py validate_misc sh validate_misc.sh
echo "q10 done" > logs/q10.done
