#!/bin/sh
# W11 r=2: main solution (LCFR, uniform start) and the multiplicity experiment (different algorithms / random initial regrets)
cd "$(dirname "$0")"
bin/w11r2 solve --iters 1500 --evalevery 100 --algo lcfr --out runs/w11r2_main > runs/w11r2_main.out 2>&1
for s in 1 2 3 4; do
  bin/w11r2 solve --iters 600 --evalevery 100 --algo lcfr --seed $s --initk 20 --out runs/w11r2_m_lcfr_s$s > runs/w11r2_m_lcfr_s$s.out 2>&1
done
bin/w11r2 solve --iters 600 --evalevery 100 --algo lcfr --seed 5 --initk 20 --order 210 --out runs/w11r2_m_lcfr_s5_o210 > runs/w11r2_m_lcfr_s5_o210.out 2>&1
bin/w11r2 solve --iters 600 --evalevery 100 --algo dcfr --out runs/w11r2_m_dcfr > runs/w11r2_m_dcfr.out 2>&1
bin/w11r2 solve --iters 600 --evalevery 100 --algo cfr+ --out runs/w11r2_m_cfrp > runs/w11r2_m_cfrp.out 2>&1
echo done > runs/w11_batch.done
