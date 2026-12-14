#!/bin/sh
# batch 2: kingmaker tie-break experiment (W11), multiplicity runs (W16), baseline/structure analysis, independent validation
cd "$(dirname "$0")"
while [ ! -f runs/w11_batch.done ]; do sleep 2; done
make all > runs/make.out 2>&1
WZ_TIEBREAK=1 bin/w11r2 solve --iters 600 --evalevery 100 --algo lcfr --out runs/w11r2_tb1 > runs/w11r2_tb1.out 2>&1
WZ_TIEBREAK=2 bin/w11r2 solve --iters 600 --evalevery 100 --algo lcfr --out runs/w11r2_tb2 > runs/w11r2_tb2.out 2>&1
./run_analysis.sh w11r2 runs/w11r2_main.avg.strat w11r2 3 3 1 1 > runs/analysis_w11r2.out 2>&1
./run_analysis.sh w16r2 runs/w16r2_lcfr.avg.strat w16r2 3 4 2 2 > runs/analysis_w16r2.out 2>&1
bin/w16r2 solve --iters 300 --evalevery 100 --algo lcfr --seed 1 --initk 5 --out runs/w16r2_m_s1 > runs/w16r2_m_s1.out 2>&1
bin/w16r2 solve --iters 300 --evalevery 100 --algo lcfr --seed 2 --initk 5 --out runs/w16r2_m_s2 > runs/w16r2_m_s2.out 2>&1
bin/w16r2 solve --iters 300 --evalevery 100 --algo dcfr --out runs/w16r2_m_dcfr > runs/w16r2_m_dcfr.out 2>&1
bin/w16r2 dump runs/w16r2_lcfr.avg.strat val/w16r2_lcfr.avg.csv
bin/naive_w16r2 val/w16r2_lcfr.avg.csv > out/w16r2_naive_validation.json 2> runs/naive_w16r2.err
echo done > runs/batch2.done
