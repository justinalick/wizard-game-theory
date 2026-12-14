> Written by the ladder agent of the second round on December 14, 2026 and handed back as text; the coordinator saved it here unchanged apart from this note.

# Ladder: how far the full-game players are from equilibrium

Work package `ext/ladder`. Four players, full games of 15 rounds, round objective. Produced by an AI agent on December 14, 2026. Not peer reviewed.

ppr = points per round. Intervals are 95%: 1.96 standard errors over games. Unless stated, a figure is the focal player minus the field's own player in the same chair on the same deals, with the same three opponents in both tables.

**Nothing here is an equilibrium statement.** A tournament shows that a population can be exploited by at least some amount. It cannot show that the population cannot be exploited by more. This report contains no upper bound.

## 1. Summary

1. **H1 can be exploited by at least 7.2 ± 0.7 ppr.** One search seat with K = 160 among three H1 players, 500 games on two fresh seeds (+7.34 ± 1.02 and +7.10 ± 0.95). The lower 95% limit is 6.5.
2. **Returns to search have bent but not flattened.** A doubling of K added 1.6 to 1.7 ppr up to K = 20. It added +0.77 ± 0.48 from 40 to 80 and +1.23 ± 0.57 from 80 to 160, paired on common deals.
3. **By bidding position** at K = 160: +6.4, +8.1, +7.7 and +6.7 ppr from first bidder to dealer, each ± 1.4. The differences between positions are not significant.
4. **Generation 2 did not close the gap.** H2 is H1's code with tables fitted to search play. It is not stronger than H1. The search edge over its own model population is not smaller in generation 2 at K = 10 or K = 20.
5. **Search players are harder to exploit with these tools.** Against three MCI:10 players, only a K = 20 search gained anything: +0.86 ± 0.60.
6. **No upper bound.** Section 7 says what one would need.

## 2. Players and design

| Name | Meaning |
| --- | --- |
| H1 | The calibrated heuristic of `full/`. |
| MCI:K, or MCI:K(H1) | Bid-informed search of `full/`: K sampled deals per card decision, 4K per bid. Rollouts and the model of the opponents' bids use H1. |
| H2 | The H1 code with tables fitted to MCI:10 self-play (`gen2/h2_n4.tbl`). |
| MCI:K(H2) | The same search code with H2 for rollouts and for the opponent model. Spec `MCI:K@2 --t2 gen2/h2_n4.tbl`. |
| C, H2e, Ce | Control tables (Section 5.2). |

- Every headline number uses two independent seeds, reported separately and pooled.
- "Lower limit" means the mean minus its 95% half-width.
- All CPU jobs ran one at a time under `nice -n 10` through `bin/cpu.py`, which books CPU seconds in `cpu_ledger.csv`.

## 3. Validation

| Check | Result | File |
| --- | --- | --- |
| `./wizsim test` in the unmodified copy `src/` | ALL TESTS PASSED | `logs/test_pristine.log` |
| First 40 games of the brief's command (MCI:10, seed 7103) against `full/search_pooled/fresh/g_MCI10.csv` | identical (`cmp`) | `validation/g.csv` |
| First 40 games of five committed per-game files (MCI:10 seeds 1001, 7103; MCI:20 seeds 1001, 7104; MCI:40 seed 7105) | all identical | `validation/refcheck.txt` |
| First 20 games of the committed all-MCI:10 run, seed 1003 | identical | `validation/spcheck.txt` |
| Extended engine `srcx/wizsimx`: self-tests (X1) | ALL TESTS PASSED | `logs/test_x.log` |
| Extended engine: the same 40 games (X2) | identical to the committed file | `validation/xval.txt` |
| `--g0`: two chunks of 20 games against one run of 40 (X3) | identical | `validation/xval.txt` |
| H1 tables loaded as "set 2", search and heuristic paths (X4, X4b) | identical games | `validation/xval.txt` |
| One calibration update: unmodified `calib` against `poplog` + `fit` on H1 self-play (X5) | byte-identical table files | `validation/xval.txt` |
| Per-round files against per-game files, Task 1 | agree for every game | assert in `analyze_t1.py` |
| All-H1 baseline tables of my runs against the committed files, 5,000 games | identical for every game | assert in `analyze_t2.py` |
| H1 self-play by position, seed 8101, 20,000 games | 20.68, 21.28, 21.87, 23.35, as in the paper | `validation/poscheck_pos.csv` |

The extension changes 59 lines of `h1.h`, `players.h` and `main.c` (`srcx.diff`) and adds `srcx/ladder.h` (202 lines). It adds:
- table sets (`@k`, `--t2 FILE`);
- `--g0`, to run a seed in chunks;
- `poplog`, which logs every bid and card among any players;
- `fit`, which replays a log through H1's own recorder.

## 4. Task 1: returns to search

One MCI:K seat among three H1, minus H1 in the same chair. Unmodified engine. File: `t1/results_t1.txt`.

### 4.1 H1 can be exploited by at least this much

| K | Deal sets | Games | Gain over H1, ppr | Lower limit | Games won |
| --- | --- | --- | --- | --- | --- |
| 5 | committed, 3 sets | 6,000 | +0.72 ± 0.22 | +0.50 | |
| 10 | committed, 2 sets | 6,000 | +2.38 ± 0.22 | +2.16 | |
| 20 | committed, 2 sets | 3,000 | +4.02 ± 0.29 | +3.73 | |
| 40 | committed, 2 sets | 1,300 | +5.33 ± 0.44 | +4.89 | |
| 40 | seed 8101 | 400 | +5.65 ± 0.81 | | 49.1% |
| 40 | seed 8102 | 400 | +5.23 ± 0.81 | | 50.5% |
| 40 | 8101 + 8102 | 800 | +5.44 ± 0.57 | +4.87 | 49.8% ± 3.4 |
| 80 | seed 8101 | 400 | +5.96 ± 0.77 | | 54.6% |
| 80 | seed 8102 | 400 | +6.46 ± 0.80 | | 57.2% |
| 80 | 8101 + 8102 | 800 | **+6.21 ± 0.55** | +5.65 | 55.9% ± 3.4 |
| 160 | seed 8101 | 250 | +7.34 ± 1.02 | | 60.2% |
| 160 | seed 8102 | 250 | +7.10 ± 0.95 | | 63.6% |
| 160 | 8101 + 8102 | 500 | **+7.22 ± 0.69** | +6.53 | 61.9% ± 4.2 |

"Committed" rows are recomputed from `full/search_pooled/`. I did not rerun them beyond the 40-game checks.

### 4.2 Is the curve flattening?

Paired on common deals:

| Doubling | Seed 8101 | Seed 8102 | Pooled | Source |
| --- | --- | --- | --- | --- |
| 5 → 10 | | | +1.70 ± 0.25 (4,500 games) | committed |
| 10 → 20 | | | +1.58 ± 0.49 (1,000) | committed |
| 20 → 40 | | | +1.11 ± 0.91 (300) | committed |
| 40 → 80 | +0.31 ± 0.68 (400) | +1.23 ± 0.68 (400) | +0.77 ± 0.48 (800) | this work |
| 80 → 160 | +1.53 ± 0.80 (250) | +0.93 ± 0.82 (250) | +1.23 ± 0.57 (500) | this work |
| 40 → 160 | +2.05 ± 0.75 (250) | +1.64 ± 0.88 (250) | +1.84 ± 0.58 (500) | this work |

- The curve has bent. From K = 40 to 160, two doublings added 1.84 ± 0.58, about 0.9 each, against 1.6 to 1.7 below K = 20.
- It has not flattened. The last doubling adds +1.23 ± 0.57.
- There is no measurable decline between the last two doublings. On the 500 games all three K played, (K160 − K80) − (K80 − K40) is +0.61 ± 1.02.
- Returns to search were not exhausted at K = 160. A K = 160 seat costs 0.73 CPU-seconds per game here.
- As K grows, MCI:K tends to one fixed policy: a one-step rollout improvement of H1. Its limit is still only a lower bound.

### 4.3 By bidding position and hand size

Position 1 bids and leads first; position 4 is the dealer. Per-round differences, errors clustered by game.

| K | Games | Position 1 | Position 2 | Position 3 | Dealer |
| --- | --- | --- | --- | --- | --- |
| 40 | 800 | +4.51 ± 1.12 | +5.87 ± 1.14 | +5.77 ± 1.09 | +5.61 ± 1.14 |
| 80 | 800 | +5.22 ± 1.12 | +6.75 ± 1.15 | +6.62 ± 1.10 | +6.24 ± 1.08 |
| 160 | 500 | **+6.37 ± 1.38** | **+8.08 ± 1.42** | **+7.72 ± 1.37** | **+6.72 ± 1.38** |

- The first bidder gains least at every K, but the differences are inside the intervals. I do not report them as real.
- The three K share deals, so they are not independent confirmations.
- H1 itself scored 22.1 ± 1.0 in position 1 in this 800-game sample, above its long-run 20.7.

| K = 160, hand size | 1 to 3 | 4 to 7 | 8 to 11 | 12 to 14 | 15 |
| --- | --- | --- | --- | --- | --- |
| Gain, ppr | +0.95 ± 0.59 | +3.82 ± 1.03 | +8.36 ± 1.49 | +13.28 ± 2.03 | +16.90 ± 3.56 |

## 5. Task 2: generation 2

File: `t2/results_t2.txt`.

### 5.1 How H2 was built

- **Sample.** 46,000 independent rounds of MCI:10 self-play, seed 51001: 2,000 per hand size from 4 to 15, and 12,000, 6,000 and 4,000 for hand sizes 1, 2 and 3, as `calib` weights them. 343 CPU-seconds.
- **Population.** MCI:10 self-play scored 21.72 ppr with 67.3% of bids made. H1 self-play on the same deals scored 21.93 with 67.2%.
- **Extension.** `calib` records inside H1's own play function, so it cannot calibrate on search players. `poplog` logs the play and `fit` replays it through the same recorder with the logged card forced.
- **Update rule.** Each cell becomes (count × frequency + m × H1's cell) / (count + m), with `calib`'s pseudo-counts m = 25, 50, 5, 5 for the four tables.
- **This is not `calib`'s rule unchanged.** `calib` shrinks a thin bid cell to the class average and a thin bid shift to zero. That is harmless with the 1.84 million rounds of H1's last pass and not with 46,000. Section 5.2 measures the choice.
- **Convergence.** The play table depends on itself through the ranking of the cards. Plain iteration oscillates (weighted mean change 0.004 per iteration). Thirty half-step iterations settle at 0.0005 (`gen2/fit_h2.log`).
- **What changed** (`gen2/table_differences.txt`). Among search players:
  - a side Ace wins less often: 0.59 → 0.54 for hand sizes 11 to 15;
  - a low trump wins more often: 0.31 → 0.33;
  - a player who has reached his bid overtakes less often when he could: last to play with two cards, 0.56 → 0.41.

  The control tables C move the last figure to 0.54.

### 5.2 H2 as a heuristic

10,000 games per seed. C uses H2's rule and sample size on H1 self-play of the same deals. H2e and Ce use `calib`'s unchanged rule.

| Focal among three of | Seed 9201 | Seed 9202 | Pooled, 20,000 games |
| --- | --- | --- | --- |
| H2 among H1 | −0.10 ± 0.13 | −0.12 ± 0.12 | **−0.11 ± 0.09** |
| H1 among H2 | +0.11 ± 0.13 | +0.15 ± 0.12 | **+0.13 ± 0.09** |
| C among H1 | −0.03 ± 0.08 | −0.09 ± 0.08 | −0.06 ± 0.06 |
| H1 among C | +0.01 ± 0.08 | +0.07 ± 0.08 | +0.04 ± 0.06 |
| H2e among H1 | −0.21 ± 0.13 | −0.24 ± 0.13 | −0.22 ± 0.09 |
| H1 among H2e | +0.31 ± 0.13 | +0.31 ± 0.13 | +0.31 ± 0.09 |
| Ce among H1 | −0.11 ± 0.09 | −0.17 ± 0.09 | −0.14 ± 0.06 |
| H1 among Ce | +0.10 ± 0.09 | +0.18 ± 0.09 | +0.14 ± 0.06 |

- H2 is not stronger than H1. It is about 0.1 ppr weaker in both directions.
- About half of that is the fitting procedure: the control C loses 0.06 ± 0.06.
- `calib`'s unchanged rule doubles the loss, in H2e and in its control.
- A table of four H2 scores 0.25 ± 0.06 ppr per player less than four H1 on the same deals. Four C score 0.03 ± 0.05 less.
- The undamped fits give the same values (H2u −0.10 ± 0.09).

### 5.3 The search edge over its own model population

Generation 1 is MCI:K(H1) among three H1, minus H1, from the committed per-game files. Generation 2 is MCI:K(H2) among three H2, minus H2. Same games.

| K | Seed | Games | Generation 1 | Generation 2 | Difference |
| --- | --- | --- | --- | --- | --- |
| 10 | 1001 | 1,500 | +1.97 ± 0.42 | +2.47 ± 0.41 | +0.50 ± 0.56 |
| 10 | 7103 | 1,500 | +2.51 ± 0.44 | +2.56 ± 0.42 | +0.05 ± 0.57 |
| 10 | pooled | 3,000 | +2.24 ± 0.30 | **+2.52 ± 0.29** | **+0.28 ± 0.40** |
| 20 | 1001 | 1,000 | +3.59 ± 0.50 | +4.48 ± 0.51 | +0.89 ± 0.69 |
| 20 | 7104 | 1,000 | +4.52 ± 0.50 | +4.03 ± 0.51 | −0.49 ± 0.68 |
| 20 | pooled | 2,000 | +4.06 ± 0.36 | **+4.26 ± 0.36** | **+0.20 ± 0.48** |

- **No.** The search edge over its own model population is not smaller in generation 2. Both pooled differences include zero.
- The pooled lower limits are −0.12 (K = 10) and −0.28 (K = 20). A larger reduction is excluded at the 95% level on these pooled deals.
- Seed 1001 pulls the differences up. Its generation-1 edges are low (the fluctuation the first draft ran into) and its generation-2 edges are not. That is one fluctuation appearing at both K.
- Without seed 1001 the differences are +0.05 ± 0.57 and −0.49 ± 0.68. Still no significant reduction, but a wider margin.
- Control, K = 10, 2,000 games: MCI:10(C) among three C gains +2.09 ± 0.38. That is −0.22 ± 0.47 against generation 1 on the same games. Generation 2 minus control is +0.46 ± 0.51.

### 5.4 The generation-2 search player against three H1

| Focal | Seed | Games | Gain over H1 | Minus MCI:K(H1), same deals and opponents |
| --- | --- | --- | --- | --- |
| MCI:10(H2) | 1001 | 1,500 | +1.56 ± 0.41 | −0.41 ± 0.41 |
| MCI:10(H2) | 7103 | 1,500 | +2.27 ± 0.43 | −0.25 ± 0.42 |
| MCI:10(H2) | pooled | 3,000 | **+1.91 ± 0.30** | −0.33 ± 0.29 |
| MCI:20(H2) | 1001 | 1,000 | +3.07 ± 0.52 | −0.52 ± 0.50 |
| MCI:20(H2) | 7104 | 1,000 | +4.46 ± 0.51 | −0.06 ± 0.47 |
| MCI:20(H2) | pooled | 2,000 | **+3.76 ± 0.36** | −0.29 ± 0.34 |

The H2 model costs about 0.3 ppr against H1 opponents. The interval excludes zero at K = 10 only.

## 6. Cross table (9 of 12 cells)

Row player among three column players, minus the column's own player in the same chair. Games in parentheses.

| Row \ three of | H1 | H2 | MCI:10(H1) | MCI:10(H2) |
| --- | --- | --- | --- | --- |
| H1 | 0 | +0.13 ± 0.09 (20,000) | −0.70 ± 0.59 (800) | not run |
| H2 | −0.11 ± 0.09 (20,000) | 0 | −0.62 ± 0.63 (800) | not run |
| MCI:10(H1) | +2.24 ± 0.30 (3,000) | +2.39 ± 0.37 (2,000) | 0 | not run |
| MCI:10(H2) | +1.91 ± 0.30 (3,000) | +2.52 ± 0.29 (3,000) | −0.79 ± 0.57 (800) | 0 |
| MCI:20(H2), extra row | +3.76 ± 0.36 (2,000) | +4.26 ± 0.36 (2,000) | +0.86 ± 0.60 (800) | not run |

Column MCI:10(H1) uses seeds 1003 and 7203, 400 games each. Per seed:

| Row | Seed 1003 | Seed 7203 |
| --- | --- | --- |
| H1 | −0.76 ± 0.84 | −0.64 ± 0.82 |
| H2 | −0.53 ± 0.92 | −0.71 ± 0.87 |
| MCI:10(H2) | −0.78 ± 0.82 | −0.81 ± 0.78 |
| MCI:20(H2) | +0.83 ± 0.87 | +0.88 ± 0.82 |

In that column, the field's own player comes from an all-MCI:10 run on the same seed. That is how the committed figure of −0.94 ± 0.61 was computed.

Paired on common deals against the same opponents:
- MCI:10(H2) minus MCI:10(H1) among three H2: +0.16 ± 0.35 (2,000 games). The matching model gains nothing measurable.
- H2 minus H1 among three MCI:10: +0.08 ± 0.57 (800). Fitting the tables to search players did not help against them.
- MCI:10(H2) minus H2 among three MCI:10: −0.17 ± 0.62 (800). Against search opponents this search player is no better than its own heuristic.
- MCI:20(H2) minus MCI:10(H2) among three MCI:10: +1.65 ± 0.60 (800). Doubling K still pays.

## 7. Lower bounds, and what an upper bound would need

| Population (three of) | Best exploiter tested | One seat gains at least | Lower limit |
| --- | --- | --- | --- |
| H1 | MCI:160(H1) | 7.2 ± 0.7 (500 games) | 6.5 |
| H2 | MCI:20(H2) | 4.3 ± 0.4 (2,000) | 3.9 |
| C | MCI:10(C) | 2.1 ± 0.4 (2,000) | 1.7 |
| MCI:10(H1) | MCI:20(H2) | 0.9 ± 0.6 (800) | 0.3 |

- H2 and C were attacked with K ≤ 20 only. Their bounds would rise with K, as H1's did.
- The small bound for the search population says my exploiters are weak against search players. It does not say those players are near equilibrium. Every exploiter here models its opponents as heuristics.
- The search players themselves gain +7.2 over H1, yet their own exploitability is known only to be at least 0.9 ± 0.6, and only for K = 10.

**An upper bound needs a bound on the best response, not another opponent.** Three routes, none taken here:
1. **Exact best response to the fixed opponents.** `small/` does this on decks of at most 20 cards at hand size two. On 60 cards, hand size two alone has 2.4 × 10^11 deals for three players.
2. **An information relaxation.** Let the deviator see all hands. Against deterministic opponents such as H1, his best line in each deal is a search over his own bid and card order. Its mean is a valid upper bound. It will be loose, because open hands are worth a lot under exact-bid scoring. Against search opponents it must also average over their random numbers.
3. **Round 1.** It is solved exactly in the paper, so each player's round-1 exploitability could be computed exactly, for one round of fifteen.

## 8. Reproduction

All seeds are fixed: 8101, 8102 (Task 1); 51001 (calibration sample); 9201, 9202 (heuristic tournaments); 1001, 7103, 7104 (search tournaments); 1003, 7203 (search field); 4711 (check X5).

```
cd ext/ladder
sh reproduce.sh build      #   6 CPU-s: make_srcx.py, make wizsim, make wizsimx
sh reproduce.sh validate   #  35 CPU-s: tests, 40-game check, run_xval.sh, run_refcheck.sh
sh reproduce.sh task1      # 796 CPU-s: K=80 290, K=40 142, K=160 364
sh reproduce.sh pop        # 343 CPU-s: 46,000 rounds of MCI:10 self-play
sh reproduce.sh fit        #  27 CPU-s: H1 sample and four table fits
sh reproduce.sh heur       #  59 CPU-s: 16 heuristic tournaments of 10,000 games
sh reproduce.sh search10   # 272 CPU-s: 12 chunks of 500 games
sh reproduce.sh search20   # 355 CPU-s: 8 chunks of 500 games
sh reproduce.sh extra      # 772 CPU-s: crossA 90, sp 487, sph1 104, control 94
sh reproduce.sh analyze    # seconds: t1/results_t1.txt, t2/results_t2.txt, gen2/table_differences.txt
python3 cpu_summary.py     # CPU by stage from cpu_ledger.csv
```

The run scripts skip a job whose output exists. To rerun from scratch, use a copy without `t1/`, `t2/` and `gen2/`.

Single-run equivalents:
- `cd src && ./wizsim play --n 4 --games 250 --seed 8101 --players MCI:160,H1,H1,H1 --baseline H1 --gcsv g.csv` (181 CPU-s) gives `t1/g_MCI160_s8101.csv`.
- `cd srcx && ./wizsimx play --n 4 --games 1500 --seed 7103 --players MCI:10@2,H1@2,H1@2,H1@2 --baseline H1@2 --t2 ../gen2/h2_n4.tbl --gcsv g.csv` (about 67 CPU-s) gives the three chunk files `t2/g_MCI10g2_vs_3H2_s7103_c*.csv`.

CPU used in total: 2,848 seconds, or 47.5 minutes, against a budget of 50 (`cpu_summary.txt`). Jobs took 82 minutes of wall-clock.

## 9. Not done or not verified

1. **No upper bound** on any exploitability.
2. **`REPORT.md` was not written by the agent.** Its file tool does not write report files. The text was returned to the coordinator, who saved it.
3. **No third generation.**
4. **Cross table.** The column "three MCI:10(H2)" was not run. The search-field column has 800 games per cell.
5. **H2 rests on 46,000 rounds**, against 1.84 million in H1's last calibration pass. Its shrinkage target differs from `calib`'s. The effect of that choice was measured for heuristics only (H2e), not for search.
6. **The fit still oscillates slightly** (0.0005 weighted mean change per iteration). A first, undamped fit was replaced. Its tables and results are kept in `gen2/undamped/` and `t2/undamped/`.
7. **Only MCI:10 served as calibration population.** A stronger search population, or a policy learned from search, could give a different generation 2. H1's form may be unable to hold what search does.
8. **K = 160 has 500 games.** Its bidding pool is capped at 4,096 sampled deals by the engine constant `MAXKB`: 6.4 per bid sample instead of 8.
9. **Committed inputs.** Curve points for K ≤ 20 and all generation-1 edges come from committed files. I checked their first 40 games, not the rest.
10. **Seeds for generation 1 against 2** are the committed 1001, 7103 and 7104, not fresh ones.
11. **Position effects are not resolved.**
12. **Shared deals.** Runs on one seed share deals. K = 40, 80, 160 are not independent of each other. Neither are K = 10 and K = 20 on seed 1001.
13. **Process.**
    - One job was killed by hand when the fit was redone. Its 25 CPU-seconds are an estimate.
    - `run_gen2.sh` was edited once while its `pop` stage ran. The four chunk logs are complete and the ledger shows exactly four jobs.
    - One early command that would have written a scratch file outside `ext/ladder/` was blocked and rerun inside it.
14. **Only four players and the round objective.**
15. **No existing file was modified.** `git status` shows only the new `ext/`.

## 10. Files

- **Commands:** `reproduce.sh`, `run_task1.sh`, `run_gen2.sh`, `run_extra.sh`, `run_xval.sh`, `run_refcheck.sh`, `run_fitdiag.sh`.
- **Engines:** `src/` (unmodified copy of `full/`, binary `wizsim`), `srcx/` (extended, binary `wizsimx`), `make_srcx.py`, `srcx.diff`, `srcx/ladder.h`.
- **Task 1:** `t1/g_MCI<K>_s<seed>.csv` (per game), `t1/focal_rounds_*.csv` (per round, focal chair), `t1/rounds_*.csv.gz` (raw), `t1/results_t1.txt` and `.csv`.
- **Generation 2:** `gen2/pop_MCI10.bin` and `gen2/pop_H1.bin` (logged samples), `gen2/h2_n4.tbl`, `c_n4.tbl`, `h2e_n4.tbl`, `ce_n4.tbl`, fit logs, `gen2/table_differences.txt`.
- **Tournaments:** `t2/g_<tag>_s<seed>_c<i>.csv` (per game, chunks), heuristic runs as `.csv.gz`, `t2/gsp_*` and `t2/games_MCI10g1_self_*` (search field), `t2/results_t2.txt` and `.csv`.
- **Validation:** `validation/xval.txt`, `refcheck.txt`, `spcheck.txt`, `g.csv`, `poscheck_pos.csv`.
- **Analysis:** `analyze_t1.py`, `analyze_t2.py`, `lib.py`, `reduce_rounds.py`, `compare_tables.py`, `cpu_summary.py`.
- **CPU:** `bin/cpu.py`, `cpu_ledger.csv`, `cpu_summary.txt`.
