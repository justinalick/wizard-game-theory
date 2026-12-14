#!/bin/bash
# run.sh LABEL OUTFILE cmd args...   runs "nice -n 5 cmd args > OUTFILE", appends user+sys CPU seconds to cpu.log
label="$1"; out="$2"; shift 2
TIMEFORMAT="%U %S"
t=$( { time nice -n 5 "$@" > "$out" 2> "$out.err" ; } 2>&1 ); rc=$?
set -- $t
echo "$label $1 $2 rc=$rc" >> "$(dirname "$0")/cpu.log"
[ -s "$out.err" ] || rm -f "$out.err"
exit $rc
