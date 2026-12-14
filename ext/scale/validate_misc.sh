#!/bin/sh
# validate_misc.sh : small validation runs (about 40 CPU-s).  Outputs: out/leaftest.txt, out/selftest_w11.txt, out/tie_noise_w11.txt
cd "$(dirname "$0")"
: > out/leaftest.txt
for g in w11 w16 w20 w24 w28 w32 d24; do echo -n "$g: " >> out/leaftest.txt; nice -n 10 bin/$g leaftest 100000 >> out/leaftest.txt; done
: > out/selftest_w11.txt
for f in 0 1; do echo -n "W11, all roots, WZ_FAST=$f: " >> out/selftest_w11.txt; WZ_FAST=$f nice -n 10 bin/w11 selftest | tail -1 >> out/selftest_w11.txt; done
# effect of rounding noise at tied decisions on W11: NashConv contribution after 80 iterations, per root
O=out/tie_noise_w11.txt; echo "W11, 80 iterations of linear CFR per root (0 suited upcard, 3 Wizard upcard, 4 Jester upcard): NashConv contribution, conditional NashConv, conditional values" > $O
for cfg in "0 0" "0 1e-12" "0 1e-9" "1 1e-9" "1 1e-12" "1 0"; do set -- $cfg; for r in 0 3 4; do
  echo -n "WZ_FAST=$1 WZ_SNAP=$2 root $r: " >> $O
  WZ_ROOT=$r WZ_FAST=$1 WZ_SNAP=$2 nice -n 10 bin/w11 solve --iters 80 --evalfrom 80 --evalevery 80 --out tmp/tn | grep "it    80" | sed 's/.*nc /nc /' >> $O
done; done
rm -f tmp/tn.*
