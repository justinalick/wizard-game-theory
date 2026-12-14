#!/bin/bash
# cpu.sh LABEL command [args...]
# Runs ONE command under `nice -n 5` (never in the background) and appends its CPU seconds (user, system)
# and wall-clock seconds to cpu_ledger.txt in this directory.  Exit code = the command's.
HERE="$(cd "$(dirname "$0")" && pwd)"
label="$1"; shift
TIMEFORMAT="%U %S %R"
{ time nice -n 5 "$@" 2>"$HERE/.stderr_$label" ; } 2>"$HERE/.time_$label"
rc=$?
cat "$HERE/.stderr_$label" >&2
printf '%s user_sys_wall= %s rc=%d cmd= %s\n' "$label" "$(tail -1 "$HERE/.time_$label")" "$rc" "$*" >> "$HERE/cpu_ledger.txt"
rm -f "$HERE/.stderr_$label" "$HERE/.time_$label"
exit $rc
