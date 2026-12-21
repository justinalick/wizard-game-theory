# Where each number in the paper comes from

The paper is `paper/paper.md` (main tab of the document) and `paper/appendix.md`. Paths are relative to the repository
root. The first table covers the first version (December 13, 2026); the second covers the sections added on December 14.
Rules used everywhere: `shared/RULES.md`; reference engine `shared/wizard.h`.

| Paper section | Source of the numbers | Notes |
|---|---|---|
| 2 (deal counts) | `theory/theory_checks.py` (part 5) | 60!/((r!)^n (60-nr-1)!) while a card is turned up; 60!/(r!)^n in the last round |
| 3 (comparison with Neustifter, 2016) | `theory/neustifter_check.py`, output `theory/neustifter_check.txt` | exact enumeration against the thesis's printed values and against `r1exact/chart_all_n.csv`; the thesis was read through a web-fetch rendering of its PDF |
| 3, 11 (related work, references) | `lit/REPORT.md` | sections 1 (rules), 2 (prior work), 4 (novelty), 5 (reference list with VERIFIED tags) |
| 4.1 (optimal bid, thresholds, exchange rates, counterexamples) | `theory/theory_checks.py`, `theory/pb_rules.py` | derived by the coordinator |
| 4.5 (kingmaker position) | `theory/theory_checks.py` (part 4) | exhaustive search of the position |
| 5 (round 1, exact) | `r1exact/REPORT.md` and the CSV/JSON beside it (`seat_values.csv`, `dealer_trump_rule.csv`, `equilibrium_thresholds.csv`, `chart_n4.csv`, `variant_pm1.csv`) | agent "round 1" |
| 5 (independent replication, n = 3, 4, suited and Jester turn-ups) | `theory/r1_pbe_check.c`, `theory/r1_prior_exact.c`, `theory/dealer_trump_check.py` | written by the coordinator, independent of the agent's code |
| 5.3 and Appendix A (three equilibria after a Wizard turn-up, n = 3) | `theory/r1_wizard_turnup_conventions.py`, output `theory/r1_wizard_turnup_conventions.txt` | exact (Fractions); written by the coordinator after the theory referee's objection; the referee's own version is `referees/theory/r1_wizturn_n3*.py` |
| 6 (small games) | `small/out/summary.json` and the other JSON/CSV/txt files in `small/out/`; code `small/wz.c`, independent validator `small/naive.c`, `small/reproduce.sh` | agent "small games" |
| 7.1, 7.3 to 7.5, 7.7 (full game) | `full/REPORT.md` and the CSVs beside it; build with `make` in `full/`; sampler `full/mc.h`, its fallback counter in `full/logs/stage_mc1.log` (`mc_voids_ignored`) | agent "full game" |
| 7.2 (search against the heuristic), Appendix C per-seed table | `full/search_pooled/pool.py` -> `pooled_search_vs_heuristic.txt`; per-game files in `seed1001/` (original runs) and `fresh/` (seeds 7101 to 7107) | pooled over two or three independent sets of deals |
| 7.2 and Appendix C (paired differences on common deals) | `full/search_pooled/paired.py` -> `paired_common_deals.txt` | |
| 7.2 item 4 (sampler gaps: named trump after a Wizard turn-up, known voids) | `ext/sampler/REPORT.md`, `results.txt`; code `full/mc.h` (opt-in players `MCIT`, `MCIV`, `MCIC`), tests `ext/sampler/test_sampler.c` | added December 21, 2026; the published players are unchanged |
| 7.6 (skill and luck) | `full/search_pooled/series.py` -> `series.txt` (6,000 games); equal-player figures from `full/skill_luck.csv` | |
| 8 (match level) | `match/lead_stats.py` (lead table), `match/hook_match.c` (the bidder), `match/analyze_match.py` on `L1_s*` (last round only, 20,000 games) and `L3_s*` (last three rounds, 8,000 games), `match/analyze_all.py` on `ALL_s*` (all four players, 3,000 games) | run by the coordinator with the full-game engine; ties split the win evenly (`full/search_pooled/series.py`, `match/hook_match.c`) |
| 9 (practical strategy) | restates sections 5 to 8; the card-value table is section E7 of `full/REPORT.md` | |
| Appendix A | `r1exact/REPORT.md` section D, `dealer_trump_rule.csv`, `seat_values.csv` | |
| Appendix B | `small/out/*multiplicity*`, `*_cross.json`, `*_infer.json`, `summary.json` | |
| Appendix C | `full/REPORT.md` (E1 by length, "Other table sizes", E5 by hand size); `full/search_pooled/` | |

Referee checks: `referees/numbers/` holds the numerical referee's own recomputations (round 1 by brute force, small-game
certificates, fresh-seed tournaments, match-level scripts) and `referees/theory/` the theory referee's scripts. Their
large intermediate files (strategy dumps) are not included.

## Second round (December 14, 2026)

Each package has a `REPORT.md`; the referee's report on it is under `ext/referee2/`.

| Paper section | Source of the numbers | Referee check | Notes |
|---|---|---|---|
| 3, 4.1, 4.5, 10, 11 (who knew the 3/7 rule, non-uniqueness in games with three or more players, what "solved" means, new references) | `ext/lit2/REPORT.md`, `search_log.tsv`, `api_queries.tsv` | spot checks of seven sources by the coordinator | a negative finding ("none found") is not proof of absence |
| 5.3, Appendix A (other equilibria after a Wizard turn-up for 4, 5 and 6 players) | `ext/theory2/task1_summary.txt`, `prof_n*.txt`, `scan_ranges.txt` | `ext/referee2/r1/REPORT.md`: all twelve profiles, three engines | |
| 5.3, Appendix A (three-player family: 113 of 225 and 20,769 of 207,025 grid points, ranges of seat values) | `ext/theory2/grid_n3_D12.txt`, `grid_n3_D24.txt`, `task2_ranges.txt` | `ext/referee2/r1/` (`fam.c`, `fam.py`, `probe_grid.log`) | the dealer's maximum 799220/32509 = 24.5846 is the referee's (`ext/referee2/r1/REPORT.md` Section 2.1, `probe_argmax.log`, `exact_regions.log`); `task2_ranges.txt` and `ext/theory2/REPORT.md` still list the grid maximum 799020/32509 = 24.5784 (erratum added); all six ends exact, with witness profiles, in `ext/referee2/r1/x1/REPORT.md` (`x1_extremes.log`, `x1_verify.log`; December 21, 2026) |
| 5.3, Appendix A (Proposition 7 and its proof) | `ext/theory2/REPORT.md` Section 5, `task4_segments.log` | `ext/referee2/r1/REPORT.md` (`step5_*`): added the condition on the dealer's rule | proof written out by the coordinator in Appendix A; the exact segments with identical bids and changing seat values (n = 3 to 6) are in `ext/referee2/r1/step5_segments.log` |
| 6.6, Appendix B (exact Nash equilibria at hand size two) | `ext/theory2/ne7/`, `ne8/`, `ne11/`, `task3_summary.txt`, `task3_kingmaker.txt`; verifier `verify_ne.py` | `ext/referee2/play/REPORT.md`; corrected profiles in `repaired/` | the last step of 6.6 (restricted game) is the coordinator's and was not refereed |
| 6.7, Appendix B (decks of 20 to 36 cards, cost law) | `ext/scale/REPORT.md` Section 3, `ext/scale/out/*_cert.json`, `cpu_ledger.csv` | `ext/referee2/small/REPORT.md` Part B: W24 suited game, cost law; `ext/scale/out/d24v_naive_compare.txt` (brute force on the 24-card deck with four Wizards and four Jesters, all three turn-up classes) | W24 after a Wizard or Jester turn-up and W28 after a suited card or a Jester: `ext/referee2/small/x2/REPORT.md` (December 21, 2026); the W28 Wizard turn-up, W32 and W36 have no separate check |
| 6.7, 9.7, Appendix B (real deck, hand size two, three players) | `ext/scale/REPORT.md` Section 3.8, `ext/scale/out/r60_*` (certificates `r60_r0_cert.json` suited, `r60_r14_cert.json` Jester, conditional NashConv = `nashconv` / `root_weight`; bids `r60_bids.md`, `r60_seat1_bids_suited.csv`, `r60_seat1_by_rank_suited.csv`) | none at this size; two evaluation routines of the solver agree to eight decimals | the table of Section 9.7 was written by the coordinator from the bid files and, in the December 21 audit, checked row by row against `r60_seat1_bids_suited.csv`; the near-ties at which the profile is not symmetric across side suits are listed in `ext/scale/REPORT.md` ("Where the suits matter") |
| 6.8, Appendix B (hand size three; nine-, twelve- and ten-card games) | `ext/mini/REPORT.md`, `ext/mini/out/summary.json`, `tables.txt` | `ext/referee2/small/REPORT.md` Part A: rounds 2 and 3 of the nine-card game | |
| 7.8, Appendix C (search with 40 to 160 deals, second-generation heuristic) | `ext/ladder/REPORT.md` (the paired generation-2 minus generation-1 differences are in its Section 5.3), `t1/results_t1.txt`, `t2/results_t2.txt`, per-game files beside them | `ext/referee2/ladder/REPORT.md`, `referee.py` -> `results_referee.txt` | |
| 8.6, Appendix D (match game on six and nine cards) | `ext/matchgame/REPORT.md`, `runs/m6_summary.txt`, `runs/m9_main.txt` (per starting seat 0.0277 + 0.0240 + 0.0243 = 0.0760 pp, lines 332 to 335), `runs/m9_main_digest.txt`, `runs/m6_tieloss.txt` (tie counted as a loss); M6 per starting seat in `runs/m6_main_brr.txt` and `ext/referee2/match/m6_check_shipped_dump.log` (at most 0.0000488 pp, sum 0.0000871) | `ext/referee2/match/REPORT.md`: all of the six-card match in exact arithmetic, one score position of the nine-card match; all 315 score states of M9 by an independent evaluator in `ext/referee2/match/x9/REPORT.md` (`m9_backward.log`, December 21, 2026) | the range of the cost of playing for points is the referee's (`claim4_robustness.log`) |
| Appendix E (compute used) | the CPU totals stated in each report | | |

Small-game headline numbers (all in `small/out/summary.json`):
NashConv W11 0.00037, W16 0.00048, W20 0.0059 (hand size two); W16 seat values 17.2063 / 19.9736 / 23.3895;
W16 bids sum to the tricks in 65.8% of deals (under 15.9%, over 18.2%), all three hit 58.9%, hit rates 75.4 / 83.8 / 91.2%;
NashConv of baselines on W16: random 51.73, static heuristic 15.76, open-hand search 7.27, bid-weighted search 2.50;
open-hand search on W11 5.35 and on W20 7.57; its best-response gain by seat on W16 1.55 / 1.76 / 3.96, of which
bid-only 0.79 / 1.16 / 3.33; a bid-blind best responder loses 0.205 / 1.636 / 4.032 (W16).
