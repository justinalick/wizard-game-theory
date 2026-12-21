#!/bin/sh
# Smoke-test the pending scale changes against the tracked inputs in HEAD.
set -eu
cd "$(dirname "$0")/../../../.."
repo=$PWD
scratch=${WIZ_X2_SCRATCH:-"$HOME/wizard-scratch/scale"}
mkdir -p -- "$scratch"
scratch=$(cd "$scratch" && pwd)
D=$(mktemp -d -- "$scratch/smoke.XXXXXX")
trap 'rm -rf -- "$D"' 0
trap 'exit 1' HUP INT TERM
git archive HEAD ext/scale ext/referee2/small/scale/out/w11_all_cert.json > "$D/source.tar"
tar -xf "$D/source.tar" -C "$D"
for file in real_root.sh real_time.sh real_cert.sh reproduce.sh validate_realdeck_method.sh mkwz2.py wz2.c; do
    cp "$repo/ext/scale/$file" "$D/ext/scale/"
done
cd "$D/ext/scale"
cp wz2.c "$D/expected.c"
python3 mkwz2.py
cmp wz2.c "$D/expected.c"
echo 'Generated wz2.c matches the working tree'
for file in real_root.sh real_time.sh real_cert.sh reproduce.sh validate_realdeck_method.sh; do
    sh -n "$file"
done

sh build.sh r60 3 3 1 1
WZ_FAST=1 WZ_SNAP=1e-9 bin/r60 solve --algo lcfr --iters 40 --evalfrom 40 --evalevery 40 --out "$D/w11" --save
WZ_FAST=0 bin/r60 eval "$D/w11.avg.strat" > "$D/w11.cert.json"
cmp "$D/w11.cert.json" ../referee2/small/scale/out/w11_all_cert.json
echo 'W11 all-roots certificate is byte-identical'

ln -s /dev/full "$D/full.best.strat"
rc=0
WZ_ROOT=0 bin/r60 solve --iters 1 --evalfrom 1 --evalevery 1 --out "$D/full" --noavg --savebest || rc=$?
test "$rc" -eq 1
test ! -e "$D/full.result.json"
test "$(readlink "$D/full.best.strat")" = /dev/full
echo '/dev/full destination: exit 1, device link intact, no result JSON'

printf 'previous snapshot\n' > "$D/short.best.strat"
rc=0
(
    trap '' XFSZ
    ulimit -f 64
    WZ_ROOT=0 bin/r60 solve --iters 1 --evalfrom 1 --evalevery 1 --out "$D/short" --noavg --savebest
) || rc=$?
test "$rc" -eq 1
test "$(cat "$D/short.best.strat")" = 'previous snapshot'
test ! -e "$D/short.result.json"
set -- "$D/.wz2-strategy."*
test ! -e "$1"
echo 'Short write: exit 1, previous file intact, no temporary file or result JSON'

prefix=$D/$(python3 -c 'print("x" * 241)')
WZ_ROOT=0 bin/r60 solve --iters 1 --evalfrom 1 --evalevery 1 --out "$prefix" --noavg --savebest
test -s "$prefix.best.strat"
echo 'Snapshot save with a 241-character output basename succeeded'

export WIZ_TMP="$D/user scratch"
mkdir -p "$WIZ_TMP"
printf 'keep\n' > "$WIZ_TMP/existing"
./real_time.sh 0 1
./real_root.sh 0 0 1 1
./real_cert.sh 0 cert cert_fast hit bids values recheck
test "$(cat "$WIZ_TMP/existing")" = keep
test -f "$WIZ_TMP/r60_r0.best.strat"
test "$(find "$WIZ_TMP" -mindepth 1 -maxdepth 1 | wc -l)" -eq 4
cmp out/r60_r0_cert.json out/r60_r0_cert_fast.json
echo 'Real-deck entry points on W11: scratch path with spaces and pre-existing file preserved'

# Run the cleanup block from reproduce.sh with W11-scale timing and solve parameters.
sed -n '/^($/,/^)/p' reproduce.sh |
    sed -e 's/real_time.sh 0 3/real_time.sh 0 1/' \
        -e 's/real_root.sh 0 0.003 100 10/real_root.sh 0 0 1 1/' \
        -e 's/real_root.sh 14 0.005 100 10/real_root.sh 4 0 1 1/' \
        -e 's/real_cert.sh 14/real_cert.sh 4/' \
        -e 's/for root in 0 14/for root in 0 4/' > "$D/real-block.sh"
test -s "$D/real-block.sh"
sh -e "$D/real-block.sh"
test "$(cat "$WIZ_TMP/existing")" = keep
test "$(find "$WIZ_TMP" -mindepth 1 -maxdepth 1 | wc -l)" -eq 4
echo 'Reproduce cleanup removes only its private run directory'
