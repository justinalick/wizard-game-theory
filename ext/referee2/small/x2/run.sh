#!/bin/sh
# Run from any directory. Set WIZ_X2_SCRATCH and WIZ_X2_OUT to override the paths below.
set -eu
cd "$(dirname "$0")"
here=$PWD
ref=$(cd .. && pwd)
scale=$(cd ../../../scale && pwd)
scratch=${WIZ_X2_SCRATCH:-"$HOME/wizard-scratch/scale"}
out=${WIZ_X2_OUT:-"$here"}
mkdir -p -- "$scratch" "$out"
scratch=$(cd "$scratch" && pwd)
out=$(cd "$out" && pwd)
work=$(mktemp -d -- "$scratch/x2.XXXXXX")
trap 'rm -f -- "$work/"*; rmdir -- "$work"' 0
trap 'exit 1' HUP INT TERM
cd "$work"

timed() {
    printf '\n' >&2
    printf ' %s' "$@" >&2
    printf '\n' >&2
    /usr/bin/time -f 'user_s=%U sys_s=%S wall_s=%e peak_KiB=%M exit=%x' nice -n 10 "$@"
}

build() {
    timed gcc -O3 -march=native -DWIZ_NS="$2" -DWIZ_NR="$3" -DWIZ_NW="$4" -DWIZ_NJ="$5" -DNP=3 -DR=2 "$scale/wz2.c" -o "$1" -lm
    timed gcc -O3 -march=native -DRW_NS="$2" -DRW_NR="$3" -DRW_NW="$4" -DRW_NJ="$5" -DR=2 "$ref/mini/refeval.c" -o "ref_$1" -lm
}

profile() (
    deck=$1 root=$2 tag=$3
    shift 3
    timed env WZ_ROOT="$root" WZ_FAST=1 WZ_SNAP=1e-9 "./$deck" solve --algo lcfr --out profile --save "$@"
    timed env WZ_ROOT="$root" WZ_FAST=0 "./$deck" eval profile.avg.strat > "$out/$tag.solver.json"
    timed env WZ_ROOT="$root" "./$deck" dump profile.avg.strat profile.csv
    rm -- profile.avg.strat profile.log.csv profile.result.json
)

check() (
    deck=$1 tag=$2
    shift 2
    free -g
    # Cap address space below 5 GB and per-process CPU time below 30 minutes.
    (ulimit -v 4882812; ulimit -t 1740; timed "./ref_$deck" profile.csv --csv "$@") > "$out/$tag.refeval.json"
)

preflight() (
    checktag=$1
    profile w11 -1 "$checktag" --iters 40 --evalfrom 40 --evalevery 40
    check w11 "$checktag" --reach reach.txt
    python3 "$here/check.py" compare "$ref/scale/out/w11_all_cert.json" "$out/$checktag.solver.json" "$out/$checktag.refeval.json" "$ref/scale/out/w11_all_refeval.json"
)

rootcheck() {
    deck=$1 root=$2 upcard=$3 target=$4 iters=$5 evalfrom=$6 evalevery=$7
    shift 7
    tag=${deck}_r${root}
    preflight "before_$tag"
    profile "$deck" "$root" "$tag" --target "$target" --iters "$iters" --evalfrom "$evalfrom" --evalevery "$evalevery" "$@"
    free -g
    awk -F, 'NR>1 && ($1!="P" || ($12==3 && $5!=$6)) {n[$2]++} END {print NR,n[0],n[1],n[2]}' profile.csv |
        python3 "$here/check.py" memory "$deck" "$root"
    check "$deck" "$tag" --upcard "$upcard"
    python3 "$here/check.py" compare "$scale/out/${tag}_cert.json" "$out/$tag.solver.json" "$out/$tag.refeval.json"
}

build w11 3 3 1 1 > "$out/build.log" 2>&1
build w24 4 5 2 2 >> "$out/build.log" 2>&1
build w28 4 6 2 2 >> "$out/build.log" 2>&1
for case_name in "$@"; do
    case "$case_name" in
        w24_r6) rootcheck w24 6 22 0.001 400 20 20 ;;
        w24_r5) rootcheck w24 5 20 0.006 300 20 10 --evalcur ;;
        w28_r0) rootcheck w28 0 0 0.0005 600 150 25 ;;
        w28_r7) rootcheck w28 7 26 0.001 400 40 20 --evalcur ;;
        negative)
            preflight before_negative
            python3 "$here/check.py" perturb profile.csv reach.txt "$out/negative.entry.json"
            check w11 negative
            python3 "$here/check.py" difference "$out/before_negative.refeval.json" "$out/negative.refeval.json"
            ;;
        *) echo "unknown case $case_name" >&2; exit 2 ;;
    esac
done
