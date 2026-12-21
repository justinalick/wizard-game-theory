#!/bin/sh
# real_time.sh ROOT ITERS : timing run of one real-deck root (two tables, no evaluation), under the same memory cap as the solve
# WIZ_TMP defaults to $HOME/wizard-scratch/real60. Relative paths are relative to ext/scale.
set -e
cd "$(dirname "$0")"; root=$1; IT=$2; W=${WIZ_TMP:-"$HOME/wizard-scratch/real60"}
mkdir -p -- "$W" logs runs
ulimit -v 5800000
avail=$(free -m | awk '/^Mem:/{print $7}')
if [ "$avail" -lt 5500 ]; then echo "root $root timing: only $avail MB available, not started" | tee -a logs/real60.log; exit 3; fi
echo "root $root timing: start with $avail MB available" >> logs/real60.log
D=$(mktemp -d -- "$W/time.XXXXXX")
P=$D/time_r60_r$root
trap 'rm -f -- "$P.log.csv" "$P.result.json"; rmdir -- "$D"' 0
trap 'exit 1' HUP INT TERM
WZ_ROOT=$root WZ_FAST=1 WZ_SNAP=1e-9 RT_NICE=5 ./rt.py "time_r60_r$root" bin/r60 solve --algo lcfr --iters "$IT" --noavg --noeval --out "$P" >> logs/real60.log 2>&1
cp -- "$P.result.json" runs/
