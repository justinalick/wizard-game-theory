# Where each number in the paper comes from

The paper is `paper/paper.md` (main tab of the document) and `paper/appendix.md`. Paths are relative to the bundle root.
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
| 7.1, 7.3 to 7.5, 7.7 (full game) | `full/REPORT.md` and the CSVs beside it; build with `make` in `full/` | agent "full game" |
| 7.2 (search against the heuristic), Appendix C per-seed table | `full/search_pooled/pool.py` -> `pooled_search_vs_heuristic.txt`; per-game files in `seed1001/` (original runs) and `fresh/` (seeds 7101 to 7107) | pooled over two or three independent sets of deals |
| 7.2 and Appendix C (paired differences on common deals) | `full/search_pooled/paired.py` -> `paired_common_deals.txt` | |
| 7.6 (skill and luck) | `full/search_pooled/series.py` -> `series.txt` (6,000 games); equal-player figures from `full/skill_luck.csv` | |
| 8 (match level) | `match/lead_stats.py` (lead table), `match/hook_match.c` (the bidder), `match/analyze_match.py` on `L1_s*` (last round only, 20,000 games) and `L3_s*` (last three rounds, 8,000 games), `match/analyze_all.py` on `ALL_s*` (all four players, 3,000 games) | run by the coordinator with the full-game engine |
| 9 (practical strategy) | restates sections 5 to 8; the card-value table is section E7 of `full/REPORT.md` | |
| Appendix A | `r1exact/REPORT.md` section D, `dealer_trump_rule.csv`, `seat_values.csv` | |
| Appendix B | `small/out/*multiplicity*`, `*_cross.json`, `*_infer.json`, `summary.json` | |
| Appendix C | `full/REPORT.md` (E1 by length, "Other table sizes", E5 by hand size); `full/search_pooled/` | |

Referee checks: `referees/numbers/` holds the numerical referee's own recomputations (round 1 by brute force, small-game
certificates, fresh-seed tournaments, match-level scripts) and `referees/theory/` the theory referee's scripts. Their
large intermediate files (strategy dumps) are not included.

Small-game headline numbers (all in `small/out/summary.json`):
NashConv W11 0.00037, W16 0.00048, W20 0.0059 (hand size two); W16 seat values 17.2063 / 19.9736 / 23.3895;
W16 bids sum to the tricks in 65.8% of deals (under 15.9%, over 18.2%), all three hit 58.9%, hit rates 75.4 / 83.8 / 91.2%;
NashConv of baselines on W16: random 51.73, static heuristic 15.76, open-hand search 7.27, bid-weighted search 2.50;
open-hand search on W11 5.35 and on W20 7.57; its best-response gain by seat on W16 1.55 / 1.76 / 3.96, of which
bid-only 0.79 / 1.16 / 3.33; a bid-blind best responder loses 0.205 / 1.636 / 4.032 (W16).
