#!/bin/sh
# Reproduce commands, one line per result.  Run from this directory (small/).
# Every evaluation command is an exact full traversal (no sampling); CFR runs are deterministic given their flags.
set -e
make all; mkdir -p runs out val
# --- game sizes (deals, terminal histories, information sets) ------------------------------------------
for g in w11r1 w11r2 w16r1 w16r2; do bin/$g count > out/${g}_sizes.json; done; bin/w20r2 count x > out/w20r2_sizes.json
# --- self tests: vectorised EV vs per-deal EV; single-pass BR vs multi-pass BR vs re-evaluated BR strategy ---
for g in t5r1 w11r1 w11r2 w10r2 w11r1_zs w11r2_zs; do bin/$g selftest | tail -1; done
# --- independent brute-force validator (naive.c) on mixed random profiles ------------------------------
for g in t5r1 w11r1 w11r2 w10r2; do for s in 1 2 3; do bin/$g base rand val/$g.rand$s.strat --seed $s; bin/$g dump val/$g.rand$s.strat val/$g.rand$s.csv; done; bin/$g eval val/$g.rand1.strat val/$g.rand2.strat val/$g.rand3.strat; bin/naive_$g val/$g.rand1.csv val/$g.rand2.csv val/$g.rand3.csv; done
# --- sanity (a): two-player zero-sum W11 ----------------------------------------------------------------
bin/w11r1_zs solve --iters 2000 --evalevery 250 --algo cfr+ --out runs/w11r1_zs
bin/w11r2_zs solve --iters 2000 --evalevery 250 --algo cfr+ --out runs/w11r2_zs
# --- sanity (b): round 1 against the analytic solution --------------------------------------------------
bin/w11r1 solve --iters 2000 --evalevery 250 --algo cfr+ --out runs/w11r1; bin/w11r1 dump runs/w11r1.best.strat runs/w11r1.best.csv; python3 r1_analytic.py 3 3 1 1 runs/w11r1.best.csv out/w11r1_analytic_cur.json
bin/w16r1 solve --iters 2000 --evalevery 250 --algo cfr+ --out runs/w16r1; bin/w16r1 dump runs/w16r1.best.strat runs/w16r1.best.csv; python3 r1_analytic.py 3 4 2 2 runs/w16r1.best.csv out/w16r1_analytic_cur.json
# --- algorithm comparison (W11 r=2, 400 iterations each; NashConv trajectories in runs/*.log.csv) -----
for a in cfr dcfr lcfr; do bin/w11r2 solve --iters 400 --evalevery 50 --algo $a --out runs/w11r2_$a; done; bin/w11r2 solve --iters 400 --evalevery 50 --algo cfr+ --gamma 2 --out runs/w11r2_cfrp_g2
# --- main solutions (LCFR = DCFR(1,1,1), uniform start) -------------------------------------------------
bin/w11r2 solve --iters 1500 --evalevery 100 --algo lcfr --out runs/w11r2_main
bin/w16r2 solve --iters 1283 --evalevery 50 --algo lcfr --out runs/w16r2_lcfr     # original: --iters 1500 --timelimit 450, stopped by the wall clock at iteration 1283
bin/w20r2 solve --iters 142 --evalevery 40 --algo lcfr --nocur --out runs/w20r2_lcfr   # original: --iters 400 --timelimit 240, stopped at iteration 142
# --- independent certificates of the main solutions -----------------------------------------------------
bin/w11r2 dump runs/w11r2_main.avg.strat val/w11r2_main.avg.csv; bin/naive_w11r2 val/w11r2_main.avg.csv
bin/w16r2 dump runs/w16r2_lcfr.avg.strat val/w16r2_lcfr.avg.csv; bin/naive_w16r2 val/w16r2_lcfr.avg.csv > out/w16r2_naive_validation.json
# --- multiplicity ------------------------------------------------------------------------------------------
./run_w11.sh      # W11 r=2: LCFR with random initial regrets (seeds 1-5, --initk 20), DCFR, CFR+ (600 iterations each)
python3 multiplicity.py bin/w11r2 out/w11r2_multiplicity --pairwise lcfr_uniform_1500=runs/w11r2_main.best.strat lcfr_seed1=runs/w11r2_m_lcfr_s1.best.strat lcfr_seed2=runs/w11r2_m_lcfr_s2.best.strat lcfr_seed3=runs/w11r2_m_lcfr_s3.best.strat lcfr_seed4=runs/w11r2_m_lcfr_s4.best.strat lcfr_seed5_order210=runs/w11r2_m_lcfr_s5_o210.best.strat dcfr_uniform=runs/w11r2_m_dcfr.best.strat cfrplus_uniform=runs/w11r2_m_cfrp.best.strat
./run_batch2.sh   # W11 kingmaker tie-break runs (WZ_TIEBREAK=1|2), analysis of W11 and W16 (run_analysis.sh), W16 multiplicity runs, W16 independent validation
python3 multiplicity.py bin/w11r2 out/w11r2_tiebreak --pairwise uniform_ties=runs/w11r2_main.best.strat weaker_card_first=runs/w11r2_tb1.best.strat stronger_card_first=runs/w11r2_tb2.best.strat
python3 multiplicity.py bin/w16r2 out/w16r2_multiplicity --pairwise lcfr_uniform_1283=runs/w16r2_lcfr.avg.strat lcfr_seed1=runs/w16r2_m_s1.best.strat lcfr_seed2=runs/w16r2_m_s2.best.strat dcfr_uniform=runs/w16r2_m_dcfr.best.strat
# --- baselines, cross-play, inference, structure (per instance; see run_analysis.sh for the individual commands) ---
./run_analysis.sh w11r2 runs/w11r2_main.avg.strat w11r2 3 3 1 1
./run_analysis.sh w16r2 runs/w16r2_lcfr.avg.strat w16r2 3 4 2 2
#   single results:  bin/w16r2 base pimc|pimcb|myopic|random X.strat ; bin/w16r2 eval X.strat --decomp ; bin/w16r2 cross EQ.strat X.strat
#                    bin/w16r2 infer EQ.strat ; bin/w16r2 stats X.strat --json f --csv g ; python3 analyze.py 3 4 2 2 g out.txt ; bin/w16r2 agree EQ.strat X.strat
# --- independent re-computation of PIMC from its definition (Python) --------------------------------
bin/w11r2 dump out/w11r2_pimc.strat val/w11r2_pimc.csv; python3 pimc_check.py 3 3 1 1 val/w11r2_pimc.csv 15 2 B; python3 pimc_check.py 3 3 1 1 val/w11r2_pimc.csv 400 3 P
# --- 20-card stretch: baselines and cross-play ----------------------------------------------------------
bin/w20r2 eval runs/w20r2_lcfr.avg.strat --decomp > out/w20r2_eq_eval.json
for b in pimc myopic random; do bin/w20r2 base $b out/w20r2_$b.strat; bin/w20r2 eval out/w20r2_$b.strat > out/w20r2_${b}_eval.json; done; bin/w20r2 cross runs/w20r2_lcfr.avg.strat out/w20r2_pimc.strat > out/w20r2_pimc_cross.json
# --- tables and machine-readable summary -----------------------------------------------------------------
python3 make_tables.py w11r2 w16r2; python3 collect_summary.py
