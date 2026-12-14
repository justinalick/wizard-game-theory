> Referee report returned as text by the tournament referee on December 14, 2026; filed by the coordinator unchanged apart from this note.

# Referee report: `ext/ladder` (ladder agent, December 14, 2026)

**Bottom line.** No headline number is wrong. All six claims recompute from the raw files to the last reported digit, and every stored file I regenerated from its stated seed is byte-identical. Four things in the report should change:

1. The ordering by position ("the first bidder gains least", at every K) is an artifact of one lucky baseline. It disappears when that luck is regressed out (3d).
2. The four cells against three MCI:10 share one baseline sample, and the "+0.86, lower limit 0.3" is the best of four exploiters tried. Neither is stated (3e).
3. "As K grows, MCI:K tends to one fixed policy" is false for the engine as compiled (3f).
4. Two cosmetic figures (Section 2).

## 1. Verdict

| # | Claim | Claimed | Recomputed | Verdict |
| --- | --- | --- | --- | --- |
| 1 | One MCI:K seat among three H1 | K=160: +7.22 ± 0.69 (500; seeds +7.34 ± 1.02, +7.10 ± 0.95). K=80: +6.21 ± 0.55 (800). K=40: +5.44 ± 0.57 (800) | +7.221 ± 0.695 (+7.339 ± 1.020, +7.104 ± 0.945). +6.208 ± 0.553. +5.441 ± 0.571 | CONFIRMED |
| 2 | Paired doublings | 40 to 80: +0.77 ± 0.48 (800). 80 to 160: +1.23 ± 0.57 (500). 40 to 160: +1.84 ± 0.58 (500) | +0.768 ± 0.484. +1.225 ± 0.572. +1.844 ± 0.577 | CONFIRMED |
| 3 | Heuristics, 20,000 games each | H2 among H1: -0.11 ± 0.09. H1 among H2: +0.13 ± 0.09 | -0.109 ± 0.088. +0.129 ± 0.089 | CONFIRMED |
| 4 | Search edge, generation 1, 2, difference | K=10 (3,000): +2.24 ± 0.30, +2.52 ± 0.29, +0.28 ± 0.40. K=20 (2,000): +4.06 ± 0.36, +4.26 ± 0.36, +0.20 ± 0.48 | +2.242 ± 0.305, +2.518 ± 0.293, +0.276 ± 0.402. +4.057 ± 0.357, +4.257 ± 0.361, +0.200 ± 0.484 | CONFIRMED |
| 5 | Against three MCI:10, 800 games each | H1 -0.70 ± 0.59. H2 -0.62 ± 0.63. MCI:10(H2) -0.79 ± 0.57. MCI:20(H2) +0.86 ± 0.60 | -0.704 ± 0.589. -0.620 ± 0.630. -0.794 ± 0.568. +0.857 ± 0.597 | CONFIRMED |
| 6 | K=160 by position; by hand size | +6.37, +8.08, +7.72, +6.72 (each about ± 1.4). +0.95, +3.82, +8.36, +13.28, +16.90 | +6.371 ± 1.376, +8.076 ± 1.423, +7.719 ± 1.368, +6.718 ± 1.381. +0.953 ± 0.595, +3.820 ± 1.033, +8.360 ± 1.489, +13.280 ± 2.027, +16.900 ± 3.557 | CONFIRMED |

In all I compared 123 figures of the report (per-seed rows, the committed part of the curve, controls C, H2e, Ce, Section 5.4, the cross table, the paired contrasts). 122 agree after rounding to two decimals; the exception is discrepancy 2 below.

**Unit of the standard errors.** Every interval is 1.96 × sd / sqrt(games) of the per-game difference, which is also what the simulator prints. Position and hand-size intervals are ratio estimates clustered by game; the report's figures match the clustered values, not the round-level ones (position 2 at K=160: ± 1.42 clustered, ± 1.47 unclustered). Rounds within a game are uncorrelated (variance of the per-game gain 62.8, against 62.1 from independent rounds), so the game is the correct unit, not a conservative one.

**Identical deals.**
- Task 1: on each seed the four baseline columns (all-H1 table) agree for every common game across K (0 of 400, 250, 250 differ). In the per-round files, trump and upcard agree in every round between K and between the two tables, and every bid, trick count and score of the all-H1 table agrees (0 of 24,000 and 15,000 seat-rounds differ). Focal and baseline player hold the same bidding position in every round. The baseline cancels exactly in the paired doublings.
- Claim 3: the all-H1 table is identical across the H2, C, H2e and Ce tournaments of a seed (0 of 10,000).
- Claim 4: the all-H1 table of "MCI:K(H2) among three H1" equals the committed generation-1 baseline in every game (0 of 1,500, 1,500, 1,000, 1,000). The generations have different baselines by design, so their link is the seed: games 0 to 39 of all four generation-2 files regenerate from the stated seeds, and trump and upcard of 150 rounds agree between a generation-1 and a generation-2 run.
- Claim 5: single-table runs, so identity rests on the seed alone (segments of both kinds of run regenerated; 75 rounds agree in trump and upcard). Pairing buys little there (correlation 0.2).

**Reproducibility.** The two reruns asked for are byte-identical: K=160, seed 8101, games 0 to 29 (per-game file and 3,600 per-round rows) and MCI:10(H2) among three H2, seed 7103, games 0 to 39. Also identical: both binaries against a rebuild from the stored sources; `src/` against `full/`, file for file; segments of all six Task 1 files, all four generation-2 files (one across a chunk boundary), the search-field files, both all-MCI:10 runs and four committed generation-1 files; all 40,000 games of the four H2 heuristic tournaments; `gen2/h2_n4.tbl` refitted from the logged sample; 230 rounds of that sample from seed 51001. 35 file comparisons, no difference.

## 2. Discrepancies

1. Section 5.3 gives the K=10 lower limit as -0.12. It is -0.13 (0.2756 - 0.4018 = -0.126); the report subtracted rounded figures.
2. Section 4.3 says H1 "scored 22.1 ± 1.0 in position 1". I get 22.10 ± 0.93 clustered by game, ± 0.96 with rounds independent. `t1/results_t1.txt` prints the mean only; the ± 1.0 has no stored source.
3. Section 4.2, last bullet, on K growing without limit: see 3f.

Nothing else differs.

## 3. Judgment

**(a) "H1 can be exploited by at least 7.2 ± 0.7": supported.** The figure that carries confidence is the lower limit, 6.5 (6.6 one-sided at 95%); 7.2 is the estimate for this one exploiter.
- The baseline is the exact counterfactual: H1 takes no random numbers, same chair, same decks.
- The sampler uses only public information and the player's own hand. The engine's leak test, rerun, gives overlap with the true hands of 1.001 times chance.
- A bootstrap over games gives the same limit (6.53; skewness 0.06).
- Deal luck did not inflate it. Regressing out the baseline's deviation from its long-run mean gives +7.30 ± 0.51 (long-run table from 100,000 committed games) or +7.46 ± 0.56 (focal chair minus table mean).
- If K=160 is regarded as picked from three K after the fact, the limit is 6.4.

**(b) "Returns to search have bent but not flattened": supported; the bend rests on a cross-sample contrast.**
- Not flattened: the last doubling is +1.23 ± 0.57 (z = 4.2), positive on both seeds.
- Bent: the two new doublings average 0.92 ± 0.29, against +1.70 ± 0.25 for 5 to 10 (difference 0.78 ± 0.38, z = 4.0) and +1.58 ± 0.49 for 10 to 20 (0.65 ± 0.57, z = 2.3). Those are other deal sets; the shared point K=40 agrees (5.33 ± 0.44 against 5.44 ± 0.57).
- Inside the new data there is no information on curvature (+0.61 ± 1.02), and the last doubling alone is not significantly below the early ones (0.48 ± 0.62).
- Not stated: the two new increments share the K=80 runs and correlate at -0.52 game by game. "+0.77 then +1.23" is not two independent readings; only the sum, +1.84 ± 0.58, is robust. Where the bend sits cannot be said.

**(c) "Generation 2 did not close the gap": supported.** Closing would need -2.2 (K=10) or -4.1 (K=20); any reduction beyond about 0.3 is excluded.
- The raw differences (+0.28 ± 0.40, +0.20 ± 0.48) are pushed up by one fluctuation. On seed 1001, H1 in the focal chair of the all-H1 table scored 22.33 against a long-run 21.80 (z = 3.0), which depresses the generation-1 edge.
- With the baseline luck of both generations regressed out, the differences are +0.04 ± 0.30 and +0.11 ± 0.35 (lower limits -0.26 and -0.24), and the seeds agree (-0.01 and +0.10; +0.35 and -0.13). Read "not smaller" as "equal within about 0.3", not as "larger".
- The two K share 1,000 deals of seed 1001 (stated); the pooled estimates correlate at 0.21.
- H2 is the second fit; the first had been scored before it was replaced. Its results are the same (H2u -0.10 ± 0.09; the one 500-game search chunk +2.39 ± 0.77, against +2.17 ± 0.73 with the final tables). I see no selection.
- K up to 20, one calibration population, 46,000 rounds (all stated).

**(d) "The first bidder gains least, but the differences are not significant": second half supported, first half an artifact.**
- Test of equal gains across positions (game-clustered Wald, 3 df): p = 0.29 at K=160, 0.19 at K=80, 0.30 at K=40.
- The ordering comes from the baseline, not from the search. In the focal chair's first-bidder rounds H1 scored 22.3 ± 1.2 (500 games; 22.1 ± 0.9 on the 800) against a long-run 20.74. First bidders in all four chairs of the same tables scored at the long-run level (+0.01 ± 0.62 and -0.02 ± 0.65 by seed).
- All three K subtract that same baseline, which is why the pattern repeats "at every K".
- With that luck regressed out, gains by position are +7.60, +7.62, +7.41, +6.56 at K=160 (each ± about 1.0), +6.28, +6.86, +6.48, +5.63 at K=80 and +5.59, +5.97, +5.63, +4.99 at K=40. The first bidder is lowest at no K, and nothing is significant (p = 0.44, 0.23, 0.48).
- The report should say "no position effect detected" and drop the ordering. The hand-size gradient is unaffected.

**(e) Shared deals and multiple comparisons the report does not state.**
- Claim 5: all four cells subtract the same seat-0 scores of the all-MCI:10 runs and correlate at 0.44 to 0.56 game by game. Three negative cells are not three findings.
- In those 800 games seat 0 scored 0.32 ± 0.41 above its table mean, which lowers all four cells together. Regressed out: H1 -0.44 ± 0.48, H2 -0.33 ± 0.51, MCI:10(H2) -0.57 ± 0.49, MCI:20(H2) +1.10 ± 0.51. "H1 loses to search players" is weaker than -0.70 ± 0.59 suggests (z = -1.8); the one positive cell is stronger.
- The +0.86 is the best of four exploiters tried. With a four-way adjustment the Section 7 lower limit is +0.10, not 0.3 (+0.45 on the adjusted estimate). "Only K=20 gained" stands.
- Plus the correlated increments in (b) and the baseline luck in (c) and (d).

**(f) The cap of 4,096 on the K=160 bid pool.**
- For claim 1 as a lower bound it can bias nothing upward. The cap changes which policy was run, not how it was scored, and the gain of any legitimate player bounds exploitability from below.
- For the K curve the only plausible direction is downward (a coarser bid sample than the family rule intends), which would understate the last doubling. This is not provable from the code, because the weights are a heuristic likelihood.
- Measured with an instrumented copy that reproduces the stored games: the cap touches the 11.3 bids per game made after another player's bid. Effective pool size averages 1,854 of 4,096 with the cap and 2,316 of 5,120 without; the 640 kept deals contain 597 and 613 distinct ones.
- Rebuilt without the cap, games 0 to 139 of seed 8101: +7.48 ± 1.36 against the stored +7.42 ± 1.29, paired difference +0.05 ± 1.00. The first 40 games alone showed +2.23 ± 1.63, so I ran 100 more: -0.82 ± 1.21. No effect detected; beyond about 1 ppr either way is excluded.
- What the report gets wrong: by the code, the pool holds 8 candidates per kept deal only up to K=128. It holds 6.4 at 160, 3.2 at 320, 1.6 at 640, and from K=1,024 the bid weighting switches off for bids altogether (`P<=K` in `sample_worlds`). MCI:K does not tend to one fixed policy, and the curve cannot be continued like for like. Raise `MAXKB` before adding any K above 128.

## 4. Not checked, and cost

- The search tournaments in full. Regenerated: 85 of 2,100 Task 1 games, 180 of 5,000 generation-2 games against H2, 60 of 3,200 search-field games, 30 all-MCI:10 games, 80 committed generation-1 games.
- "MCI:K(H2) among three H1", "MCI:10(H1) among three H2" and the C control: recomputed, not regenerated.
- The calibration sample beyond 230 of 46,000 rounds; the C, H2e, Ce and first-fit tables (not refitted).
- The engine beyond its self-test, the score rule on all 252,000 stored seat-rounds, and my reading of the sampling code. Wizard rules, H1 internals and the `fit` and `poplog` logic were not audited.
- Section 5.1 (table changes), the agent's CPU accounting, anything about an upper bound.
- Any effect of the cap below about 1 ppr.
- I did not open `analyze_t2.py`, `lib.py` or `reduce_rounds.py`. I opened `analyze_t1.py` (lines 96 to 140) after my numbers were final, to trace the ± 1.0 of discrepancy 2.

**Cost.** 240.7 CPU-seconds in 53 jobs, one process at a time under `nice -n 5`: reruns and checks 100, cap check 113, builds 15, analysis 13. Peak memory 190 MB. No git, no network, nothing written outside my directory.

**Files** in `ext/referee2/ladder/`:
- `referee.py`, output `results_referee.txt` (`python3 -I referee.py > results_referee.txt`): every figure above.
- `run_all.sh`: every command, by stage; `cpu.sh` and `cpu_ledger.txt`: the verbatim record with CPU seconds.
- `compare_reruns.sh`, output `rerun_checks.txt`; regenerated files in `rerun/`, rebuilt binaries in `build/`.
- `capcheck/`: instrumented engine copy (`capcheck.diff`), `analyze_capcheck.py`, `capcheck_results.txt`.
- `explore_pos.py`, `explore_base.py`, `check_poplog.py`, `peakmem.py` and the `.txt` outputs.
