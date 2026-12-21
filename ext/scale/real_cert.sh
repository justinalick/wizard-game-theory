#!/bin/sh
# real_cert.sh ROOT : certificate and read-outs of the saved real-deck profile $WIZ_TMP/r60_r<ROOT>.best.strat
# WIZ_TMP defaults to $HOME/wizard-scratch/real60. Relative paths are relative to ext/scale.
#   out/r60_r<ROOT>_cert.json       `eval` with the ORIGINAL mask-based terminal evaluation (values, exact best responses)
#   out/r60_r<ROOT>_cert_fast.json  the same with the fast terminal evaluation (cross-check of the two at 60 cards)
#   out/r60_r<ROOT>_hit.json        probability that each seat makes his bid, and that all three do (traversal, no deal enumeration)
#   out/r60_r<ROOT>_bids.csv.gz     bidding strategy of every seat, the leader's first-trick choice, seat 2's choice after a Wizard lead
#   out/r60_r<ROOT>_bidvalues.csv.gz, .json   value of every bid at every bid decision (mask-based evaluation), and its sums
# real_cert.sh ROOT STEP... runs only the named steps (cert cert_fast hit bids values recheck); "recheck" repeats the fast evaluation with
# the current binary and compares it with out/r60_r<ROOT>_cert_fast.json (used after the solver gained rows F in biddump and the command bidvalues).
set -e
cd "$(dirname "$0")"; root=$1; W=${WIZ_TMP:-"$HOME/wizard-scratch/real60"}; P=$W/r60_r$root.best.strat
if [ ! -r "$P" ]; then echo "cannot read strategy $P" >&2; exit 1; fi
mkdir -p logs out
shift; [ $# -eq 0 ] && set -- cert cert_fast hit bids values
ulimit -v 5800000
for step in "$@"; do
  avail=$(free -m | awk '/^Mem:/{print $7}')
  if [ "$avail" -lt 3500 ]; then echo "root $root $step: only $avail MB available, not started" | tee -a logs/real60.log; exit 3; fi
  case $step in
    cert)      WZ_ROOT=$root WZ_FAST=0 RT_NICE=5 ./rt.py cert_r60_r$root bin/r60 eval "$P" > out/r60_r${root}_cert.json 2>> logs/real60.log ;;
    cert_fast) WZ_ROOT=$root WZ_FAST=1 RT_NICE=5 ./rt.py certfast_r60_r$root bin/r60 eval "$P" > out/r60_r${root}_cert_fast.json 2>> logs/real60.log ;;
    hit)       WZ_ROOT=$root WZ_FAST=0 RT_NICE=5 ./rt.py hit_r60_r$root bin/r60 hitprob "$P" > out/r60_r${root}_hit.json 2>> logs/real60.log ;;
    bids)      WZ_ROOT=$root RT_NICE=5 ./rt.py bids_r60_r$root bin/r60 biddump "$P" out/r60_r${root}_bids.csv 2>> logs/real60.log; gzip -9 -f out/r60_r${root}_bids.csv ;;
    values)    WZ_ROOT=$root WZ_FAST=0 RT_NICE=5 ./rt.py bidvalues_r60_r$root bin/r60 bidvalues "$P" out/r60_r${root}_bidvalues.csv > out/r60_r${root}_bidvalues.json 2>> logs/real60.log; gzip -9 -f out/r60_r${root}_bidvalues.csv ;;
    recheck)   check=$(mktemp -- "$W/recheck_r$root.XXXXXX")
               trap 'rm -f -- "$check"' 0
               trap 'exit 1' HUP INT TERM
               WZ_ROOT=$root WZ_FAST=1 RT_NICE=5 ./rt.py recheck_r60_r$root bin/r60 eval "$P" > "$check" 2>> logs/real60.log
               if cmp -s "$check" out/r60_r${root}_cert_fast.json; then echo "root $root: rebuilt binary reproduces out/r60_r${root}_cert_fast.json byte for byte" | tee -a logs/real60.log out/r60_rebuild_check.txt; else echo "root $root: REBUILT BINARY DIFFERS from out/r60_r${root}_cert_fast.json" | tee -a logs/real60.log out/r60_rebuild_check.txt; fi
               rm -f -- "$check"
               trap - 0 HUP INT TERM ;;
  esac
done
