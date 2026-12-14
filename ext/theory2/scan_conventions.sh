#!/bin/sh
# A wider scan of tie-breaking conventions for n = 4, 5, 6 (Wizard turned up): 5 Jester rules x 5 low-card rules,
# Wizard holder on his best suits (iterated).  Finder for all; brute-force verifier for n = 4 and 5 (n = 6 would
# cost 15 CPU-seconds per profile and is verified only for A, B, B').  About 15 CPU-seconds.
cd "$(dirname "$0")"
gcc -O3 -march=native -o r1eq r1eq.c && gcc -O3 -march=native -o r1verify r1verify.c || exit 1
: > scan_conventions.log
for n in 4 5 6; do for J in 3,3,3,3 12,0,0,0 6,6,0,0 4,4,4,0 0,4,4,4; do for low in even to0 first cyc last; do
  out=$(nice -n 10 ./r1eq $n J=$J W=auto low=$low out=/tmp/t2_scan.txt quiet)
  conv=$(echo "$out" | sed -n '1p' | sed 's/.*converged=//'); ok=$(echo "$out" | sed -n '2p' | sed 's/.*best reply: \([A-Z]*\).*/\1/')
  vals=$(echo "$out" | grep 'exact:' | sed 's/ *exact: //')
  ver="-"
  if [ "$conv" = "1" ] && [ "$n" != "6" ]; then ver=$(nice -n 10 ./r1verify /tmp/t2_scan.txt | grep VERDICT | sed 's/.*VERDICT: //'); fi
  echo "n=$n J=$J low=$low | fixed point reached: $conv | finder: dealer rule optimal: $ok | brute-force verifier: $ver | $vals" >> scan_conventions.log
done; done; done
rm -f /tmp/t2_scan.txt
python3 scan_ranges.py > scan_ranges.txt
python3 - <<'PY' >> scan_conventions.log
import re
rows = [l.strip() for l in open("scan_conventions.log") if l.startswith("n=")]
print()
for n in (4, 5, 6):
    r = [x for x in rows if x.startswith("n=%d " % n)]
    conv = [x for x in r if "fixed point reached: 1" in x and "optimal: YES" in x]
    vecs = set(x.split("|")[-1].strip() for x in conv)
    ver = [x for x in conv if "EQUILIBRIUM (exact)" in x and "NOT" not in x]
    print("n=%d: %d conventions tried; %d reached a fixed point that is an equilibrium (finder); distinct seat-value vectors among them: %d; brute-force verified: %s" % (n, len(r), len(conv), len(vecs), (str(len(ver)) + " (all)" if len(ver) == len(conv) else str(len(ver))) if n != 6 else "only A, B, B' (task1_verify.log)"))
PY
