# Hand size two, three players, larger decks: certificates, scaling and the distance to the 60-card deck

Report of the scaling agent (`ext/scale/`). Everything here was produced by an AI agent on December 14, 2026. No human
has checked it. Every number is in a file in this directory, and Section 6 lists the commands that produce it.

Three words are used with a fixed meaning.

- **exact**: computed by full enumeration or by a closed formula. No sampling and no solver.
- **certified**: a strategy profile found numerically, together with its exact best-response gain from a full
  traversal in double precision. NashConv is the sum of the three seats' gains, in points per round.
- **extrapolation**: a fitted curve evaluated outside the range that was run.

Decks: `Wn` is 4 suits x R ranks + 2 Wizards + 2 Jesters with n = 4R + 4 cards. W16 is the paper's 3 x 4 + 2 + 2.
`D24` is 4 x 4 + 4 Wizards + 4 Jesters. Seat 3 is the dealer. Hand size is two and there are three players throughout.
The real deck is 4 x 13 + 4 Wizards + 4 Jesters (60 cards). Memory: 1 GB is 10^9 bytes; figures in MB come from the
operating system and count units of 2^20 bytes.

The report was written in two steps. Sections 2 to 3.7 are the first study: small decks, the scaling law and an
extrapolation to the real deck. Section 3.8 is a follow-up that ran two of the three subgames of the real deck itself.

## 1. Summary

1. **Regression (certified).** With the original arithmetic my copy of the solver reaches NashConv 0.001277 on W16 in
   70 CPU-s (target 0.002). Its NashConv at 400 and 600 iterations equals the paper's printed trajectory. Seat values
   agree with the paper's within 0.003 points.
2. **Finding: rounding noise at exactly tied decisions was holding the solver back.** Leaving the regrets of a decision
   untouched when all of them are rounding noise ("snapping") lowers NashConv at equal iterations by a factor of 1.7 to 4 on
   W11 and of 10 on the Jester-upcard root of W20. Without it W20 stalled near 0.004. Snapping also changes which
   near-equilibrium is found.
3. **W20 (certified, independently checked).** Total NashConv **0.000856** against the paper's 0.005876, in 56 CPU-s.
   The project's brute-force evaluator, restricted to one upcard at a time, reproduces values and best-response values to
   5e-8 on 9,767,520 deals that cover all three distinct upcard classes.
4. **Larger decks (certified).** W24 0.0042; W28 0.0029; W32 0.0030; W36 0.0043. All are below the 0.01 target. W36 has 5.3e+09 deals and
   5.2e+08 information sets; its solve took 72 CPU-s and 2.6 GB. Every certificate was recomputed by the original
   solver's evaluation code. None of these decks has a check by independent code.
5. **Why it became cheap (exact).** The round splits by upcard. All suited upcards are the same game after relabelling
   ranks, so a deck has three distinct subgames, not R + 2. A new terminal evaluation lowers the growth of the cost per
   iteration from cards^5.08 to cards^4.04.
6. **Distance to the real deck.** **56 of the 60 turn-ups are certified; the Wizard turn-up was not run** (follow-up run, Section 3.8). Suited upcard (52 of 60 turn-ups): conditional NashConv **0.002832** at iteration 40, 202 CPU-s for the solve, 4.0 GB. Jester upcard (4 of 60 turn-ups): conditional NashConv **0.003868** at iteration 60, 291 CPU-s for the solve, 4.0 GB. Both profiles are current strategies; both certificates were recomputed with the original evaluation code. The Wizard-upcard root needs 16.6 GB even with two tables, so **the round as a whole has no certificate**. Nothing at 60 cards is checked by independent code. After a suited turn-up the first bidder's bid is the best bid against the other two seats of the profile at 1378 of his 1380 hands, and no hand loses more than 0.07 points. The cost per iteration was 5.6 CPU-s at the start and 4.2 on average, against 5.8 extrapolated.
   *The extrapolation made before that run.* Memory is exact: 24 GB to solve the Wizard-upcard root of the
   60-card deck with three tables and 6 GB for each of the other two. CPU to a certified total NashConv of 0.01, all three roots: about
   **0.2 core-hours**, with a range of 0.1 to 2 core-hours (0.004 to 0.07 core-days), and about 12 core-hours
   (0.5 core-days) in a pessimistic case with three times the worst iteration counts seen anywhere. With the iteration
   counts that took W20 to 0.001 it would be about 1.6 core-hours. For that figure the cost per iteration was measured up to 44 cards and convergence up to 36.
   The obstacle is memory, not time: the machine had 7 GB, shared.
7. **Four players (back of the envelope).** The largest root needs 3.9 TB as a table, 162 times the three-player figure,
   and an iteration costs 224 to 12320 times more. A tabular four-player solution is out of reach.
8. **Trends from W16 to W36.** The dealer's edge over seat 1 looks converged near 6 points (6.23, 6.37, 6.06, 6.03, 6.05, 5.98). Seat values and the
   probability that all three make their bid (0.588, 0.523, 0.512, 0.498) are still falling. Bids are almost pure on every deck. The Wizard-and-trump
   bidding rules, "nobody bids zero with a Wizard" and "zero-bidders unload under a Wizard" persist. "Two trumps bid 2 only
   when they are the top two" and "the dealer bids the residual" are three-suit rules and do not persist. On the real deck, after a suited turn-up, the first three hold and the last two fail as well (Section 3.8).
9. **Open-hand search (exact).** Its exploitability neither grows nor shrinks from 16 to 24 cards: total 7.27 and 7.57 on
   W16 and W20, and 7.11, 7.54, 7.08 on the suited-upcard part of W16, W20, W24. With bid-weighted deals: 2.50 and 2.66.
10. **Denser special cards.** On D24 (a third of the deck special) values are higher, and two rules change: "Wizard plus
    another trump bids 2" falls to 0.56 and the dealer sometimes bids zero with a Wizard. Neither change appears on the real deck after a suited turn-up. D24 is now checked by brute force on all three upcard classes.
11. **Main limits.** The real deck has no certificate for the whole round: its Wizard turn-up (4 of 60) was not run. Nothing at 60 cards is checked by independent code, and the real-deck profiles are current strategies of iteration 40 and 60. W32 and W36 have no bid statistics. Iteration counts are
    irregular from deck to deck, which is the weak point of the extrapolation. Section 4 has the full list.

## 2. What was changed in the solver, and why

The solver is `wz2.c`. The script `mkwz2.py` generates it from `wz_orig.c`, a byte-identical copy of `small/wz.c`, by
exact text replacements, so every change can be audited. The traversal, the best-response code and the baselines are
the original code. With no environment variable set, `wz2.c` reproduces the original solver's trajectory digit for
digit (Section 5).

### 2.1 The game splits by upcard, and all suited upcards are the same game (exact)

Every information set contains the upcard. The round is therefore a disjoint union of subgames, one per upcard. The
original solver keeps one table for all of them. `WZ_ROOT=r` solves one upcard class alone.

A suited upcard of rank q removes one trump from play. Ranks are only ever compared inside one suit. Relabelling the
remaining trump ranks in order therefore maps the subgame with upcard rank q onto the subgame with upcard rank 0. The
original solver solved R copies of the same subgame. Here one copy is solved and counted R times. A deck has three
distinct roots: **S** (suited upcard), **W** (Wizard upcard, the dealer names one of the suits) and **J** (Jester
upcard, no trump). A deck total is R x S + W + J, where each term already carries the probability of its upcard class.

Three checks of this claim. (i) Linear-CFR runs for upcard ranks 0, 1, 2 on W11 and ranks 0 and 3 on W16 agree in
every printed decimal (eight in `out/equiv_w11.txt`, ten in `runs/iso_w16_q*.result.json`). (ii) The open-hand-search tables that the
original solver built over all upcards give identical values and gains for every suited rank on W16 and W20
(`out/orig_*_roots.json`, asserted in `pimc_table.py`). (iii) The independent brute-force evaluator, run on an upcard
of another suit and rank with the relabelled strategy, returns the same values (Section 3.2).

Effect: 6 branch passes per iteration instead of R + 5, and the tables of one root in memory instead of all.

### 2.2 Memory

`solve` keeps three tables (regrets, current strategy, average) instead of four tables, an information-set list and
checkpoint files. For an evaluation the normalised average is written into the current-strategy table, and the current
strategy is then recomputed from the regrets, which is exact. Best-response bookkeeping takes 2 bytes per entry. The
cost is 26 bytes per table entry while one root is solved (18 with `--noavg`, which keeps no average strategy).
Card sets are 64-bit, so decks above 32 cards compile.

### 2.3 Rounding noise at exactly tied decisions slows convergence (new finding)

The first attempt on W20, with the original arithmetic, stalled. After 600 to 700 iterations the Wizard-upcard root
still contributed 0.0034 to 0.0038 to NashConv and the Jester-upcard root 0.0008, while the four suited roots together
were at 0.0004 (`runs/nosnap/`, `runs/tie_noise_experiments/`). The two special-upcard roots carry 20% of the deals.

The cause is numerical. At many decisions all actions have exactly the same value: the card cannot change the mover's
own result, or two suits are interchangeable. In exact arithmetic the regrets stay at zero and the player mixes evenly.
In floating point the values come out of different sums and differ in the last bit. Regret matching turns that noise
into a pure choice, and the choice flips when the noise changes. The other players then chase a moving target.

`WZ_SNAP=tol` leaves the regrets of a decision untouched in an iteration when every instantaneous regret there is
below tol times the largest action value at that decision. It changes nothing else. The results with tol = 1e-9 and
tol = 1e-12 are identical on W11.

| root | iterations | NashConv contribution, original arithmetic | with snapping |
|---|---|---|---|
| W20, Jester upcard | 300 | 0.001442 | 0.000142 |
| W20, Wizard upcard (average strategy) | as stated | 0.004115 at 500, 0.003801 at 600, 0.003415 at 700 | 0.001147 at 100, 0.000643 at 150 |
| W11, suited / Wizard / Jester upcard | 80 | 0.000638 / 0.003490 / 0.000799 | 0.000375 / 0.001152 / 0.000202 |

Sources: `runs/nosnap/w20_r5_killed.log.csv`, `runs/tie_noise_experiments/` (these snapped runs used the mask-based
evaluation and tol = 1e-12), and `out/tie_noise_w11.txt` for W11.
Forcing the dealer to name interchangeable suits with equal probability (`WZ_SYMNAME=1`) did not help: on the W20
Wizard root the average strategy was at 0.0064 after 150 iterations and the current strategy at 0.0055 after 200.
The fast evaluation of Section 2.4 without snapping is worse than the original arithmetic on the suited and Wizard
roots of W11 (0.002554 and 0.005513 against 0.000638 and 0.003490) and no worse on the Jester root (last rows of
`out/tie_noise_w11.txt`): it perturbs more last bits.

A snapped run follows a different trajectory and ends at a different near-equilibrium than an unsnapped one. That fits
the paper's Section 6.3: the equilibrium a run reaches depends on how ties are broken. Every production run below
uses snapping with tol = 1e-9. The W16 regression run of Section 3.1 does not.

### 2.4 Faster terminal evaluation

The original evaluates the last trick with bit masks: for each own card x and each card y of one opponent, a masked
sum over the cards z of the other opponent. `WZ_FAST=1` groups the y that share the same set of winning z. In the card
order Jesters, side suits, trump suit, Wizards these sets are a few intervals, so every sum is a difference of prefix
sums. The groups are derived at start-up from `wiz_trick_winner` itself, with no hand-written case analysis. On
average there are 1.0 to 1.2 groups and 4 to 5 intervals per card, depending on the deck. `leaftest` compares the two evaluations on random inputs.

The fast evaluation changes the last bits, so it is only used together with snapping. **It is used for the CFR
iterations and for the evaluations inside a run. Every certificate in this report was recomputed afterwards from the
saved profile by `eval` with the original mask-based evaluation** (`out/*_cert.json`). `agg.py` stops if the two
disagree by more than 1e-6.

### 2.5 Which profile is certified

A certificate does not depend on how the profile was found. The column "profile" in Section 3.3 says what was
certified for each root: `avg` is the average strategy, `cur` is the current strategy of the stopping iteration. The W
roots of all decks, the J root of W28 and every root of W32 and W36 were allowed to stop on whichever of the two met
the target first. The S and J roots of W16, W20, W24 and D24 and the S root of W28 were evaluated on the average
strategy only. The
Wizard root of W36 was run with two tables instead of three (`--noavg`: no average is kept, 18 bytes per entry) to
stay under 3 GB, so only its current strategy exists.

### 2.6 Additions for the real-deck run (follow-up)

Four additions, all outside the iteration code, made for Section 3.8. `--savebest` writes the best current strategy
evaluated so far to disk, so that a two-table run can be certified afterwards. `hitprob` gets the probability that each
seat makes his bid from the evaluation traversal with indicator payoffs. `biddump` writes the bidding strategy of every
seat, the leader's first-trick choice and seat 2's choice after a Wizard lead. `bidvalues` records, during the
best-response traversal, the value of every bid at every bid decision. None of them enumerates deals. Each was checked on
W20 against a route that does (Section 5, items 12 and 13), and the final source still reproduces the original solver
digit for digit when no option is set (item 15).

## 3. Results

### 3.1 Regression: W16 with the original arithmetic (certified)

Setting: my copy of the solver with the original arithmetic (no snapping, mask-based evaluation), one root at a time.
Suited root 600 iterations, Wizard root 700, Jester root 600.

| quantity | this run | `small/REPORT.md` (1283 iterations) |
|---|---|---|
| NashConv, final profile | 0.001277 | 0.000485 |
| NashConv with all roots at 400 iterations | 0.002454 | 0.0025 |
| NashConv with all roots at 600 iterations | 0.001405 | 0.0014 |
| gain by seat 1 / 2 / 3 | 0.00033 / 0.00088 / 0.00006 | 0.00017 / 0.00027 / 0.00005 |
| values, seat 1 / 2 / 3 | 17.2033 / 19.9725 / 23.3896 | 17.2063 / 19.9736 / 23.3895 |
| all three make their bid | 0.5893 | 0.589 |
| makes his bid, seat 1 / 2 / 3 | 0.754 / 0.838 / 0.912 | 0.754 / 0.838 / 0.912 |
| CPU | 70 s | 409 s |

The target of 0.002 is met. The trajectory matches the paper's at 400 and 600 iterations to the digits the paper prints.
The seat values differ from the paper's by at most 0.0030 points;
the paper's run is longer. This row is a regression check only. The trend tables below use the snapped run of W16.

### 3.2 W20 (certified, independently checked)

The paper's W20 profile had NashConv 0.005876 after 142 iterations and no independent check.

**First attempt, original arithmetic (certified, target missed).** Suited root after 1000 iterations: 0.000373 for the
four suited roots together. Wizard root after 600 iterations: 0.003801 for the average strategy and 0.002919 for the
current strategy. Jester root after 600 iterations: 0.000786 (run stopped by hand). Total about
0.0041 after 225 CPU-s (68 + 116 + 41). The Wizard root's average strategy was improving by 8 to 10% per 100 iterations.

**With snapping (certified, target met).** Total NashConv **0.000856** points per round:
0.000338 from the four suited roots, 0.000390 from the Wizard root,
0.000127 from the Jester root. Gain by seat: 0.00042 / 0.00030 / 0.00014.
Iterations: 200 / 150 / 250 (S / W / J). CPU: 56 s. Peak memory: 286 MB.
Seat values: 15.7398 / 19.3438 / 22.1136. The paper's profile had 15.829 / 19.416 / 22.160. The differences, up to
0.09 points, are far above either certificate. They are two different
near-equilibria, as in the paper's Section 6.3.

**Independent check (exact).** `naive_sub.c` is the project's brute-force evaluator `small/naive.c` with one added option
that restricts the enumeration to one upcard. It shares no code with the solver apart from `wizard.h`. It walks every
deal of the chosen upcard, looks strategies up in a CSV dump, and computes values and best-response values by backward
induction over the information sets. It was run on the final W20 profile for four upcards: the solved suited upcard;
an upcard of another suit and rank with the relabelled strategy (this tests the isomorphism of Section 2.1); a Wizard;
a Jester. These four upcards cover all three distinct roots. The other 16 upcards are images of these under suit and
rank relabelling and were not enumerated.

```
suited upcard, suit 0 rank 0: 2441880 deals, brute force 27.6 CPU-s
   solver      value 15.58080795 19.55722630 21.74569235  BR value 15.58097100 19.55741270 21.74576610  conditional NashConv 0.00042320
   brute force value 15.58080797 19.55722632 21.74569236  BR value 15.58097101 19.55741268 21.74576608  conditional NashConv 0.00042312
   max |difference|: values 2.00e-08, BR values 2.00e-08
suited upcard, suit 1 top rank (relabelled strategy): 2441880 deals, brute force 28.6 CPU-s
   solver      value 15.58080795 19.55722630 21.74569235  BR value 15.58097100 19.55741270 21.74576610  conditional NashConv 0.00042320
   brute force value 15.58080797 19.55722632 21.74569236  BR value 15.58097101 19.55741268 21.74576608  conditional NashConv 0.00042312
   max |difference|: values 2.00e-08, BR values 2.00e-08
Wizard upcard: 2441880 deals, brute force 32.8 CPU-s
   solver      value 17.72084400 19.59608380 28.36240040  BR value 17.72349410 19.59714360 28.36259270  conditional NashConv 0.00390220
   brute force value 17.72084397 19.59608384 28.36240043  BR value 17.72349413 19.59714362 28.36259266  conditional NashConv 0.00390217
   max |difference|: values 4.00e-08, BR values 4.00e-08
Jester upcard: 2441880 deals, brute force 28.8 CPU-s
   solver      value 15.03046630 17.38398330 18.80773530  BR value 15.03072730 17.38441800 18.80831130  conditional NashConv 0.00127170
   brute force value 15.03046635 17.38398334 18.80773528  BR value 15.03072730 17.38441795 18.80831132  conditional NashConv 0.00127161
   max |difference|: values 5.00e-08, BR values 5.00e-08
deals enumerated by brute force: 9767520; largest difference anywhere: 5.00e-08 (both programs print 8 decimals; the solver prints the value times the upcard probability, so its rounding is up to 5e-8 here)
```

Weighted by the upcard probabilities (0.8, 0.1, 0.1) the brute-force NashConv is 0.000856, the same as the certificate.
The brute-force evaluator knows nothing of snapping or of the fast evaluation, so this also checks both.

### 3.3 All solved decks (certified)

| deck | cards | deals | information sets | iterations S / W / J | NashConv total | of which S / W / J | gain seat 1 / 2 / 3 | values seat 1 / 2 / 3 | CPU-s | peak RSS MB |
|---|---|---|---|---|---|---|---|---|---|---|
| W16 regression (original arithmetic) | 16 | 7.207e+06 | 4.904e+06 | 600 / 700 / 600 | 0.001277 | 0.000672 / 0.000541 / 0.000064 | 0.00033 / 0.00088 / 0.00006 | 17.2033 / 19.9725 / 23.3896 | 70 | 81 |
| W16 | 16 | 7.207e+06 | 4.904e+06 | 200 / 100 / 200 | 0.000633 | 0.000245 / 0.000243 / 0.000145 | 0.00028 / 0.00016 / 0.00020 | 17.1431 / 19.9387 / 23.3764 | 16 | 81 |
| W16 (0.01 protocol) | 16 | 7.207e+06 | 4.904e+06 | 60 / 20 / 60 | 0.005407 | 0.002573 / 0.002209 / 0.000625 | 0.00180 / 0.00122 / 0.00239 | 17.1447 / 19.9210 / 23.3720 | 5 | 81 |
| W20 | 20 | 4.884e+07 | 1.951e+07 | 200 / 150 / 250 | 0.000856 | 0.000338 / 0.000390 / 0.000127 | 0.00042 / 0.00030 / 0.00014 | 15.7398 / 19.3438 / 22.1136 | 56 | 286 |
| W20 (0.01 protocol) | 20 | 4.884e+07 | 1.951e+07 | 80 / 20 / 80 | 0.004802 | 0.002054 / 0.001917 / 0.000831 | 0.00239 / 0.00156 / 0.00085 | 15.7410 / 19.3453 / 22.1152 | 15 | 285 |
| W24 | 24 | 2.18e+08 | 5.531e+07 | 260 / 20 / 40 | 0.004222 | 0.002995 / 0.000682 / 0.000545 | 0.00162 / 0.00110 / 0.00151 | 15.5538 / 18.9960 / 21.6187 | 48 | 629 |
| W28 | 28 | 7.459e+08 | 1.313e+08 | 150 / 20 / 40 | 0.002899 | 0.001387 / 0.001095 / 0.000417 | 0.00081 / 0.00111 / 0.00097 | 15.2278 / 18.7518 / 21.2603 | 63 | 1208 |
| W32 | 32 | 2.12e+09 | 2.748e+08 | 40 / 20 / 20 | 0.002989 | 0.001658 / 0.000649 / 0.000682 | 0.00094 / 0.00136 / 0.00069 | 14.9935 / 18.6506 / 21.0425 | 56 | 2110 |
| W36 | 36 | 5.259e+09 | 5.234e+08 | 20 / 20 / 20 | 0.004318 | 0.002977 / 0.000439 / 0.000903 | 0.00157 / 0.00117 / 0.00157 | 14.8479 / 18.5851 / 20.8324 | 72 | 2435 |
| D24 (4x4+4W+4J) | 24 | 2.18e+08 | 1.971e+07 | 80 / 20 / 400 | 0.006071 | 0.002127 / 0.002769 / 0.001174 | 0.00243 / 0.00177 / 0.00188 | 17.1109 / 20.0988 / 22.5337 | 52 | 283 |

Per root. "Conditional" means given that upcard class. CPU per iteration is with the fast terminal evaluation and
snapping, except in the regression row.

| deck | root | probability | iterations | conditional NashConv | conditional values seat 1 / 2 / 3 | CPU-s per iteration | CPU-s per evaluation | table entries | peak RSS MB | profile |
|---|---|---|---|---|---|---|---|---|---|---|
| W16 regression (original arithmetic) | suited | 0.7500 | 600 | 0.00090 | 17.260 / 20.312 / 23.206 | 0.0203 | 0.06 | 1063269 | 29 | avg |
| W16 regression (original arithmetic) | wizard | 0.1250 | 700 | 0.00433 | 18.299 / 19.786 / 28.289 | 0.0606 | 0.17 | 3190086 | 81 | avg |
| W16 regression (original arithmetic) | jester | 0.1250 | 600 | 0.00051 | 15.768 / 18.119 / 19.589 | 0.0246 | 0.07 | 1063269 | 29 | avg |
| W16 | suited | 0.7500 | 200 | 0.00033 | 17.189 / 20.274 / 23.213 | 0.0210 | 0.06 | 1063269 | 29 | avg |
| W16 | wizard | 0.1250 | 100 | 0.00195 | 18.266 / 19.712 / 28.178 | 0.0633 | 0.11 | 3190086 | 81 | cur |
| W16 | jester | 0.1250 | 200 | 0.00116 | 15.748 / 18.155 / 19.556 | 0.0238 | 0.06 | 1063269 | 29 | avg |
| W16 (0.01 protocol) | suited | 0.7500 | 60 | 0.00343 | 17.190 / 20.272 / 23.210 | 0.0225 | 0.06 | 1063269 | 28 | avg |
| W16 (0.01 protocol) | wizard | 0.1250 | 20 | 0.01767 | 18.265 / 19.595 / 28.166 | 0.0695 | 0.11 | 3190086 | 81 | cur |
| W16 (0.01 protocol) | jester | 0.1250 | 60 | 0.00500 | 15.753 / 18.141 / 19.549 | 0.0247 | 0.06 | 1063269 | 29 | avg |
| W20 | suited | 0.8000 | 200 | 0.00042 | 15.581 / 19.557 / 21.746 | 0.0551 | 0.14 | 2876955 | 73 | avg |
| W20 | wizard | 0.1000 | 150 | 0.00390 | 17.721 / 19.596 / 28.362 | 0.1907 | 0.55 | 11508440 | 286 | cur |
| W20 | jester | 0.1000 | 250 | 0.00127 | 15.030 / 17.384 / 18.808 | 0.0591 | 0.15 | 2876955 | 74 | avg |
| W20 (0.01 protocol) | suited | 0.8000 | 80 | 0.00257 | 15.581 / 19.566 / 21.747 | 0.0563 | 0.14 | 2876955 | 73 | avg |
| W20 (0.01 protocol) | wizard | 0.1000 | 20 | 0.01917 | 17.735 / 19.538 / 28.375 | 0.2080 | 0.32 | 11508440 | 285 | cur |
| W20 (0.01 protocol) | jester | 0.1000 | 80 | 0.00831 | 15.030 / 17.385 / 18.804 | 0.0595 | 0.15 | 2876955 | 73 | avg |
| W24 | suited | 0.8333 | 260 | 0.00359 | 15.392 / 19.166 / 21.322 | 0.1172 | 0.27 | 6388161 | 159 | avg |
| W24 | wizard | 0.0833 | 20 | 0.00819 | 17.607 / 19.532 / 28.311 | 0.4390 | 0.69 | 25553576 | 629 | cur |
| W24 | jester | 0.0833 | 40 | 0.00654 | 15.122 / 16.757 / 17.896 | 0.1220 | 0.33 | 6388161 | 160 | avg |
| W28 | suited | 0.8571 | 150 | 0.00162 | 15.008 / 18.896 / 21.011 | 0.2311 | 0.57 | 12426327 | 307 | avg |
| W28 | wizard | 0.0714 | 20 | 0.01533 | 17.754 / 19.592 / 28.281 | 0.8860 | 1.34 | 49706616 | 1208 | cur |
| W28 | jester | 0.0714 | 40 | 0.00584 | 15.345 / 16.187 / 17.235 | 0.2172 | 0.37 | 12426327 | 304 | cur |
| W32 | suited | 0.8750 | 40 | 0.00189 | 14.771 / 18.781 / 20.835 | 0.3965 | 0.71 | 21986781 | 538 | cur |
| W32 | wizard | 0.0625 | 20 | 0.01038 | 17.706 / 19.632 / 28.220 | 1.4155 | 2.21 | 87948872 | 2110 | cur |
| W32 | jester | 0.0625 | 20 | 0.01092 | 15.401 / 15.843 / 16.774 | 0.4375 | 0.64 | 21986781 | 531 | cur |
| W36 | suited | 0.8889 | 20 | 0.00335 | 14.628 / 18.719 / 20.653 | 0.6500 | 1.08 | 36230739 | 876 | cur |
| W36 | wizard | 0.0556 | 20 | 0.00789 | 17.699 / 19.506 / 28.130 | 2.0380 | 3.61 | 144925208 | 2435 | cur |
| W36 | jester | 0.0556 | 20 | 0.01625 | 15.512 / 15.525 / 16.406 | 0.6415 | 1.00 | 36230739 | 866 | cur |
| D24 (4x4+4W+4J) | suited | 0.6667 | 80 | 0.00319 | 16.972 / 19.854 / 21.811 | 0.0873 | 0.23 | 2876955 | 73 | avg |
| D24 (4x4+4W+4J) | wizard | 0.1667 | 20 | 0.01662 | 20.024 / 22.182 / 27.941 | 0.3320 | 0.53 | 11508440 | 283 | cur |
| D24 (4x4+4W+4J) | jester | 0.1667 | 400 | 0.00705 | 14.751 / 18.995 / 20.018 | 0.0796 | 0.24 | 2876955 | 71 | avg |

Certified totals. Each run stops a root at the first evaluation at or below its target: 0.003 for all suited roots together, 0.006 for the Wizard root, 0.001 for the Jester root (0.0004, 0.0004 and 0.00015 for W20).

Things to know when reading the tables.

- The rows marked `cur` with 20 or 40 iterations stopped at their first evaluation, on the current strategy. Such a profile is almost pure. It meets the target, but it is a rougher object than an average strategy run for hundreds of iterations, and its conditional NashConv (0.008 to 0.02 on Wizard roots) is far above that of the W20 roots (0.0004 to 0.004).
- The two W16 rows with snapping and the two W20 rows are separate runs to different targets. The tight ones are used for the trends of Section 3.5, the loose ones for the iteration counts of Section 3.4.
- The suited root of W24 was slow. The NashConv of its average strategy rose from iteration 40 to 80 before it fell (`runs/tie_noise_experiments/w24_r0_fast1_snap1e-9_killed.log.csv`; the same with the mask-based evaluation). W28 needed fewer iterations than W24. Iteration counts are therefore not a smooth function of deck size.
- Nothing tighter than the 0.01 target was attempted on W24 and above. The totals landed at 0.003 to 0.004 because most roots were already below their target at the first evaluation.

### 3.4 Scaling law and the distance to the 60-card deck

| deck | cards | deals | information sets | iterations to 0.01 (better of average and current strategy): S / W / J | CPU-s per iteration: S / W / J | sum | CPU-s per evaluation: S / W / J | CPU-s to 0.01 (iterations only) | table entries, Wizard root | peak RSS MB, Wizard root |
|---|---|---|---|---|---|---|---|---|---|---|
| W16 | 16 | 7.207e+06 | 4.904e+06 | 20 / 20 / 20 | 0.0225 / 0.0695 / 0.0247 | 0.1167 | 0.06 / 0.11 / 0.06 | 2 | 3190086 | 81 |
| W20 | 20 | 4.884e+07 | 1.951e+07 | 20 / 20 / 60 | 0.0563 / 0.2080 / 0.0595 | 0.3238 | 0.14 / 0.32 / 0.15 | 9 | 11508440 | 285 |
| D24 | 24 | 2.18e+08 | 1.971e+07 | 80 / 20 / not reached | 0.0873 / 0.3320 / 0.0796 | 0.4988 | 0.23 / 0.53 / 0.24 | - | 11508440 | 283 |
| W24 | 24 | 2.18e+08 | 5.531e+07 | 40 / 20 / 20 | 0.1172 / 0.4390 / 0.1220 | 0.6782 | 0.27 / 0.69 / 0.33 | 16 | 25553576 | 629 |
| W28 | 28 | 7.459e+08 | 1.313e+08 | 40 / 20 / 40 | 0.2311 / 0.8860 / 0.2172 | 1.3343 | 0.57 / 1.34 / 0.37 | 36 | 49706616 | 1208 |
| W32 | 32 | 2.12e+09 | 2.748e+08 | 40 / 20 / 20 | 0.3965 / 1.4155 / 0.4375 | 2.2495 | 0.71 / 2.21 / 0.64 | 53 | 87948872 | 2110 |
| W36 | 36 | 5.259e+09 | 5.234e+08 | 20 / 20 / 20 | 0.6500 / 2.0380 / 0.6415 | 3.3295 | 1.08 / 3.61 / 1.00 | 67 | 144925208 | 2435 |

| fit (power law y = a x^p, least squares in logs) | p | s.e. of p | a | largest relative residual | points |
|---|---|---|---|---|---|
| cpu_per_iter_suited_vs_cards | 4.18 | 0.03 | 2.05e-07 | 2% | 5 |
| cpu_per_iter_wizard_vs_cards | 3.94 | 0.15 | 1.62e-06 | 9% | 5 |
| cpu_per_iter_jester_vs_cards | 4.12 | 0.14 | 2.55e-07 | 8% | 5 |
| cpu_per_iter_3roots_vs_cards | 4.02 | 0.10 | 1.96e-06 | 5% | 5 |
| cpu_per_iter_3roots_vs_deals | 0.50 | 0.01 | 4.28e-05 | 4% | 5 |
| cpu_per_iter_3roots_vs_infosets | 0.72 | 0.01 | 1.91e-06 | 4% | 5 |
| cpu_per_eval_3roots_vs_cards | 3.77 | 0.08 | 7.78e-06 | 4% | 5 |
| iters_to_0p01_suited_vs_cards | 0.14 | 0.94 | 19.2 | 36% | 5 |
| iters_to_0p01_wizard_vs_cards | -0.00 | 0.00 | 20 | 0% | 5 |
| iters_to_0p01_jester_vs_cards | -1.54 | 0.91 | 4.66e+03 | 44% | 5 |
| cpu_to_0p01_vs_cards | 3.61 | 0.29 | 0.000184 | 17% | 5 |
| timing_suited_root_fast0_vs_cards | 5.08 | 0.07 | 2.07e-08 | 4% | 6 |
| timing_suited_root_fast0_traversal_only_vs_cards | 5.20 | 0.07 | 1.26e-08 | 5% | 6 |
| timing_suited_root_fast1_vs_cards | 4.04 | 0.01 | 3.84e-07 | 2% | 7 |
| timing_suited_root_fast1_traversal_only_vs_cards | 3.96 | 0.01 | 4e-07 | 1% | 7 |

| timing-only run, suited root | cards | terminal evaluation | CPU-s per iteration | of which traversal | peak RSS MB |
|---|---|---|---|---|---|
| 6 iterations | 20 | mask-based | 0.0883 | 0.0750 | 68 |
| 6 iterations | 20 | fast | 0.0683 | 0.0567 | 68 |
| 6 iterations | 24 | mask-based | 0.2133 | 0.1850 | 149 |
| 6 iterations | 24 | fast | 0.1450 | 0.1183 | 149 |
| 6 iterations | 28 | mask-based | 0.4517 | 0.3983 | 287 |
| 6 iterations | 28 | fast | 0.2733 | 0.2183 | 287 |
| 6 iterations | 32 | mask-based | 0.8867 | 0.7900 | 504 |
| 6 iterations | 32 | fast | 0.4583 | 0.3650 | 504 |
| 6 iterations | 36 | mask-based | 1.7367 | 1.5783 | 821 |
| 6 iterations | 36 | fast | 0.7350 | 0.5767 | 821 |
| 6 iterations | 40 | mask-based | 2.9717 | 2.7267 | 1274 |
| 6 iterations | 40 | fast | 1.1350 | 0.8867 | 1274 |
| 6 iterations | 44 | fast | 1.6683 | 1.3067 | 1886 |

**Measured scaling (4-suit family).**

- CPU per iteration of one single-branch root, fast evaluation, timing-only runs from 20 to 44 cards: proportional to
  cards^4.04 (standard error 0.01). With the original mask-based evaluation the exponent is 5.08.
  The fast evaluation is 1.9 times faster at 32 cards.
- The Wizard root costs 3.1 times a suited root per iteration and the Jester root 0.99 times (W36).
- Against the other size measures, the cost of one iteration of all three roots in the production runs grows as deals^0.50
  and information sets^0.72 (exponent in cards: 4.02; 5 decks).
  The solver never enumerates deals, which is why the exponent in deals is far below one.
- Iterations to the 0.01 targets do not follow a law that can be fitted. The first table lists them for the better of the
  average and the current strategy; with the average strategy alone the suited root needed 60 on W16, 80 on W20, 260 on W24, 80 on D24, 150 on W28.
  Most roots met their target at their first evaluation (iteration 20 or 40), so those counts are upper bounds.
  The fitted exponents in the table (suited 0.14, Wizard -0.00, Jester -1.54) have standard errors as large as themselves.
  What the data support: no growth with deck size is visible, and the scatter between neighbouring decks is a factor of 3.
- Memory is exact: 26 bytes per table entry while solving (three tables of doubles and 2 bytes of best-response
  bookkeeping). Measured peak memory agrees: W20 26.0, W24 25.8, W28 25.5, W32 25.2, W16 26.6, D24 25.8 bytes per entry on the Wizard root.
  The Wizard root of W36 ran in two-table mode: 17.6 bytes per entry measured, 18 by formula.

**Extrapolation to the real deck: 4 x 13 + 4 Wizards + 4 Jesters, three players, hand size two.**

| quantity | value | status |
|---|---|---|
| table entries, suited / Wizard / Jester root | 2.3e+08 / 9.2e+08 / 2.3e+08 | exact |
| memory to solve one root, suited / Wizard / Jester | 6.0 / 23.9 / 6.0 GB | exact formula, 26 bytes per entry |
| memory for the Wizard root in two-table mode (no average strategy, as run for W36) | 16.6 GB | exact formula, 18 bytes per entry |
| memory for the Wizard root with single-precision tables | 12.9 GB | not implemented |
| CPU per iteration, suited / Wizard / Jester root | 5.8 / 18.3 / 5.8 s | extrapolation |
| CPU to total NashConv 0.01, central | 0.18 core-hours (0.007 core-days) | extrapolation |
| range | 0.09 to 1.7 core-hours (0.004 to 0.07 core-days) | extrapolation |
| pessimistic case: 780 / 450 / 1200 iterations and the factor 2 | 12 core-hours (0.5 core-days) | extrapolation |
| CPU with the iteration counts that took W20 to 0.001 (200 / 150 / 250) | 1.6 core-hours | extrapolation |

Assumptions behind the CPU figures, in order of how much they could be wrong:

1. *Iterations.* Central: the iteration counts of the largest solved deck (20 / 20 / 20 for S / W / J).
   Low: half of that. High: three times the largest count seen on any solved deck (40 / 20 / 60).
   Pessimistic case: three times the worst count seen on any deck under any protocol, that is 260 for a suited root judged on its average strategy (W24),
   150 for a Wizard root (W20, to the tighter target) and 400 for a Jester root (D24, target not met).
   Regret minimization has no convergence guarantee with three players. A root that stalls, as W20 did before snapping, would break even that.
2. *Special cards.* The real deck has four Wizards and four Jesters, the family here has two of each. The high end carries a factor 2 for this and for sizes never run.
   Section 3.7 has the one measurement: on D24 the Jester root had not met its target after 400 iterations. If the Jester root of the real deck needed 400 iterations, that alone would add 0.6 core-hours.
3. *Cost per iteration.* The power law is extrapolated from 44 to 60 cards, a factor 1.36 in cards. Low and high move the exponent by two standard errors.
4. *Evaluations.* A factor 1.08 on top of the iterations, as measured on the solved decks. A final certificate with the mask-based evaluation costs more than this at 60 cards (its exponent is higher) and is not included.

With the original mask-based evaluation instead of the fast one, one iteration of all three roots would cost about
116 s instead of 30 s.

So the measured distance is this. The 60-card round of hand size two for three players does not need the 2.4 x 10^11
deals to be enumerated. With the method of this report it needs about **24 GB of memory** for its largest
root and **CPU between 0.1 and 2 core-hours, or about 12 core-hours (0.5 core-days) in the pessimistic case**. The memory is exact. The CPU is an extrapolation and has not been
tested above 36 cards for convergence or above 44 cards for speed. This machine had 7 GB shared, so the whole run was not possible here.
**Update.** The suited and the Jester root were run afterwards, in two-table mode. Section 3.8 has the certificates and compares cost and iteration counts with this extrapolation.

**Four players (back of the envelope, not measured).** The table of the Wizard root grows by a factor
162, to 1.5e+11 entries or 3.9 TB at 26 bytes per entry. One iteration costs
224 to 12320 times more: three times the bid sequences, a fourth public card in the first trick (a factor 56),
four traversals instead of three, and a terminal evaluation over three opponents that costs between the same and 55 times
more. At 30 s per three-player iteration that is 2 to 102 core-hours per iteration, and tens to hundreds of
iterations would be needed. A tabular four-player solution
of hand size two on the real deck is out of reach by memory alone. It would need an abstraction or a compressed
strategy representation, which this project has not built.

### 3.5 Trends with deck size

| deck | all three hit | hit seat 1 / 2 / 3 | bids 0/1/2 seat 1 | seat 2 | seat 3 | sum of bids below / equal / above 2 | dealer edge | mixed bids seat 1 / 2 / 3 | mixed payoff-relevant plays seat 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|
| W16 regression (original arithmetic) | 0.5893 | 0.754 / 0.838 / 0.912 | 0.417 / 0.483 / 0.099 | 0.454 / 0.451 / 0.095 | 0.430 / 0.451 / 0.119 | 0.159 / 0.658 / 0.182 | 6.186 | 0.00% / 0.16% / 0.09% | 2.42% / 2.79% / 0.17% |
| W16 | 0.5878 | 0.752 / 0.837 / 0.911 | 0.416 / 0.484 / 0.099 | 0.454 / 0.452 / 0.094 | 0.429 / 0.452 / 0.119 | 0.159 / 0.658 / 0.182 | 6.233 | 0.24% / 0.06% / 0.03% | 8.46% / 6.50% / 0.40% |
| W16 (0.01 protocol) | 0.5870 | 0.752 / 0.837 / 0.911 | 0.416 / 0.485 / 0.098 | 0.454 / 0.452 / 0.094 | 0.430 / 0.451 / 0.120 | 0.159 / 0.658 / 0.183 | 6.227 | 0.24% / 0.10% / 0.03% | 8.82% / 6.57% / 0.41% |
| W20 | 0.5226 | 0.693 / 0.838 / 0.896 | 0.336 / 0.485 / 0.179 | 0.526 / 0.381 / 0.093 | 0.490 / 0.397 / 0.113 | 0.183 / 0.594 / 0.222 | 6.374 | 0.09% / 0.08% / 0.13% | 8.34% / 6.03% / 1.33% |
| W24 | 0.5119 | 0.687 / 0.832 / 0.887 | 0.335 / 0.482 / 0.183 | 0.536 / 0.376 / 0.088 | 0.514 / 0.368 / 0.118 | 0.199 / 0.589 / 0.211 | 6.065 | 0.01% / 0.07% / 0.39% | 8.02% / 5.21% / 1.37% |
| W28 | 0.4984 | 0.676 / 0.825 / 0.881 | 0.332 / 0.474 / 0.194 | 0.538 / 0.370 / 0.092 | 0.518 / 0.373 / 0.109 | 0.202 / 0.583 / 0.215 | 6.032 | 0.76% / 0.16% / 0.58% | 7.30% / 5.11% / 1.19% |
| D24 (4x4+4W+4J) | 0.5658 | 0.745 / 0.849 / 0.902 | 0.368 / 0.555 / 0.077 | 0.482 / 0.428 / 0.090 | 0.470 / 0.414 / 0.117 | 0.202 / 0.621 / 0.177 | 5.423 | 1.05% / 0.25% / 1.07% | 6.78% / 4.82% / 1.19% |

Rules of paper Section 6.2, for deals with a trump suit. Each cell is a probability, with the probability mass of the
situation in brackets.

| rule (probability; in brackets the probability mass of the situation) | W16 | W20 | W24 | W28 | D24 |
|---|---|---|---|---|---|
| first_W_Ttop_bid2 | 1.000 (0.0153) | 1.000 (0.0098) | 1.000 (0.0069) | 1.000 (0.0051) | 1.000 (0.0124) |
| first_W_T_bid2 | 0.938 (0.0315) | 0.953 (0.0201) | 0.973 (0.0209) | 0.978 (0.0204) | 0.560 (0.0259) |
| first_W_side_or_J_bid1 | 1.000 (0.1556) | 0.799 (0.1396) | 0.776 (0.1178) | 0.712 (0.1019) | 1.000 (0.2015) |
| first_J_Ttop_bid1 | 1.000 (0.0162) | 1.000 (0.0103) | 1.000 (0.0072) | 1.000 (0.0053) | 1.000 (0.0131) |
| first_J_T_bid1 | 0.886 (0.0344) | 0.913 (0.0215) | 0.949 (0.0220) | 0.966 (0.0213) | 0.925 (0.0276) |
| first_top_two_trumps_bid2 | 1.000 (0.0079) | 1.000 (0.0050) | 1.000 (0.0035) | 1.000 (0.0026) | 0.999 (0.0032) |
| first_other_two_trumps_bid2 | 0.000 (0.0179) | 0.858 (0.0111) | 0.916 (0.0184) | 0.837 (0.0240) | 0.000 (0.0075) |
| seat1_bid0_with_wizard | 0.000 (0.2095) | 0.000 (0.1743) | 0.000 (0.1489) | 0.000 (0.1298) | 0.000 (0.2576) |
| seat2_bid0_with_wizard | 0.000 (0.2095) | 0.000 (0.1743) | 0.000 (0.1489) | 0.000 (0.1298) | 0.001 (0.2576) |
| seat3_bid0_with_wizard | 0.000 (0.2095) | 0.000 (0.1743) | 0.000 (0.1489) | 0.000 (0.1298) | 0.029 (0.2576) |
| dealer_two_trumps_below_top_meanbid_after_sum0 | 2.000 (0.0048) | 2.000 (0.0031) | 2.000 (0.0043) | 2.000 (0.0050) | 2.000 (0.0028) |
| dealer_two_trumps_below_top_meanbid_after_sum1 | 1.000 (0.0091) | 1.533 (0.0059) | 1.729 (0.0088) | 1.739 (0.0112) | 1.000 (0.0053) |
| dealer_two_trumps_below_top_meanbid_after_sum2 | 0.352 (0.0037) | 1.000 (0.0024) | 0.992 (0.0042) | 0.991 (0.0059) | 0.082 (0.0022) |
| dealer_two_trumps_below_top_meanbid_after_sum3 | 0.000 (0.0002) | 0.067 (0.0002) | 0.035 (0.0004) | 0.127 (0.0007) | 0.000 (0.0002) |
| leader_W_plus_Ttop_bid1_leadW | - | - | - | - | - |
| leader_W_plus_T_bid1_leadW | 0.000 (0.0020) | 0.289 (0.0009) | 0.000 (0.0006) | 0.112 (0.0004) | 0.238 (0.0114) |
| leader_W_plus_A_bid1_leadW | 1.000 (0.0312) | 1.000 (0.0019) | 1.000 (0.0010) | 1.000 (0.0006) | 1.000 (0.0376) |
| leader_W_plus_x_bid1_leadW | 0.841 (0.0935) | 0.574 (0.0898) | 0.577 (0.0766) | 0.551 (0.0618) | 0.822 (0.1138) |
| leader_W_plus_J_bid1_leadW | 0.962 (0.0310) | 0.971 (0.0199) | 0.976 (0.0138) | 0.980 (0.0102) | 1.000 (0.0501) |
| leader_W_plus_x_bid1_leadW_dealer_bid0 | 0.731 (0.0480) | 0.412 (0.0475) | 0.436 (0.0425) | 0.440 (0.0337) | 0.663 (0.0599) |
| leader_W_plus_x_bid1_leadW_dealer_bid1 | 0.954 (0.0441) | 0.748 (0.0389) | 0.738 (0.0311) | 0.662 (0.0256) | 1.000 (0.0507) |
| seat2_bid0_under_wizard_throws_stronger | 0.896 (0.0632) | 0.924 (0.0459) | 0.939 (0.0412) | 0.960 (0.0394) | 0.953 (0.0945) |
| seat3_bid0_under_wizard_throws_stronger | 0.992 (0.0575) | 0.979 (0.0419) | 0.967 (0.0433) | 0.978 (0.0429) | 0.998 (0.0935) |

How to read this. Every row except the regression row comes from a snapped run, so the rows are comparable with each
other but not with the paper's W16 profile. W16 has three suits and the other decks four, so the step from W16 to W20
mixes a change of family with a change of size. Statistics exist for W16, W20, W24, W28; values exist for W16, W20, W24, W28, W32, W36.
Certificates are 0.001 to 0.005 points, far below every difference discussed here. The spread between different
near-equilibria of one deck is larger: the paper measured up to 0.2 points for seat values on W16.

**Seat values and the dealer's edge** (W16, W20, W24, W28, W32, W36):

- Seat 1: 17.14, 15.74, 15.55, 15.23, 14.99, 14.85. Seat 2: 19.94, 19.34, 19.00, 18.75, 18.65, 18.59. Seat 3: 23.38, 22.11, 21.62, 21.26, 21.04, 20.83.
  All three fall with deck size and are **still moving**: the last step is -0.15, -0.07 and -0.21 points.
- Dealer's edge over seat 1: 6.23, 6.37, 6.06, 6.03, 6.05, 5.98. **Looks converged** at about 6 points; the wiggles are within the spread between equilibria.
- Given a Wizard upcard the values are flat. Seat 1 / seat 3: 18.3, 17.7, 17.6, 17.8, 17.7, 17.7 / 28.2, 28.4, 28.3, 28.3, 28.2, 28.1.
  The dealer who names trump scores about 28 on every deck.
- Given a Jester upcard (no trump) seat 3 still falls: 19.6, 18.8, 17.9, 17.2, 16.8, 16.4; so does seat 2: 18.2, 17.4, 16.8, 16.2, 15.8, 15.5. Seat 1 rises slowly inside the four-suit family: 15.7, 15.0, 15.1, 15.3, 15.4, 15.5.
  A plausible reading, not tested: with no trump and more ranks the lead is worth more.

**Bids and hits** (W16, W20, W24, W28):

- All three make their bid: 0.588, 0.523, 0.512, 0.498. Falls at every step, by about 0.01 per four cards inside the four-suit family; **not converged**.
- Seat 1 makes his bid: 0.752, 0.693, 0.687, 0.676. Seat 2: 0.837, 0.838, 0.832, 0.825. Seat 3: 0.911, 0.896, 0.887, 0.881.
- Seat 1 bids zero: 0.416, 0.336, 0.335, 0.332; bids two: 0.099, 0.179, 0.183, 0.194. The jump is between three and four suits. Inside the four-suit family
  the first bidder's zero-bids **look converged**; his two-bids creep up.
- Seat 3 bids zero: 0.429, 0.490, 0.514, 0.518; seat 2: 0.454, 0.526, 0.536, 0.538. The later seats bid zero more often on four-suit decks, and the rise is flattening.
- Bids sum to exactly two tricks: 0.658, 0.594, 0.589, 0.583. Below two: 0.159, 0.183, 0.199, 0.202.

**Mixing.** Bids are close to pure on every deck: at most 1.1% of bid decisions are mixed, for any seat and deck. Mixed plays at decisions
that can matter are 8.5%, 8.3%, 8.0%, 7.3% for the leader. Two warnings. First, some root
profiles are current strategies (column "profile" in Section 3.3), which are nearly pure by construction; this lowers the
figures of W24 and W28 by an unknown amount. Second, the regression row shows that the figure depends on tie handling:
2.4% without snapping against 8.5% with it on the same deck, because snapping keeps exact ties mixed. I do not read
a trend into this column.

**Rules of Section 6.2** (W16, W20, W24, W28; first bidder unless stated):

- *Persist.* Wizard plus the top trump bids 2: 1.00, 1.00, 1.00, 1.00. Wizard plus another trump bids 2: 0.94, 0.95, 0.97, 0.98.
  Jester plus the top trump bids 1: 1.00, 1.00, 1.00, 1.00. Jester plus another trump bids 1: 0.89, 0.91, 0.95, 0.97. The top two trumps bid 2: 1.00, 1.00, 1.00, 1.00.
  Nobody bids zero with a Wizard: 0.000, 0.000, 0.000, 0.000 for seat 1 and the same for the others.
  The leader with a Wizard, a side Ace and a bid of 1 leads the Wizard: 1.00, 1.00, 1.00, 1.00.
  A zero-bidder throws his stronger card under a Wizard: seat 2 0.90, 0.92, 0.94, 0.96, seat 3 0.99, 0.98, 0.97, 0.98.
- *Do not persist.* "Two trumps bid 2 only when they are the top two" is a three-suit rule. Other trump pairs bid 2 with
  probability 0.00, 0.86, 0.92, 0.84. "Wizard plus a side card or a Jester bids 1" weakens: 1.00, 0.80, 0.78, 0.71; the rest bids 2, never 0.
  "The dealer bids the residual" weakens: with two trumps below the top one his mean bid after one claimed trick is 1.00, 1.53, 1.73, 1.74,
  and after two claimed tricks 0.35, 1.00, 0.99, 0.99. On larger decks his own hand counts for more than the bids before him.
- *Shifts but keeps its direction.* The leader with a Wizard and a low side card who bid 1 leads the Wizard with
  probability 0.73, 0.41, 0.44, 0.44 when the dealer bid 0 and 0.95, 0.75, 0.74, 0.66 when the dealer bid 1.

What this does and does not support. The Wizard-and-trump bidding rules, the taboo on bidding zero with a Wizard and
the unloading rule held on every deck tried, from 16 to 28 cards, and each is supported by a simple card-strength
argument that does not depend on deck size. I would expect them at 60 cards. The dealer's residual bidding, the value
of side cards and all numerical levels (values, hit rates, bid frequencies of the later seats) moved between every pair of decks.
Nothing here supports a numerical statement about the 60-card deck. That deck also differs in kind: it has four copies
of each special card, and Section 3.7 shows that the number of special cards changes some of these rules.

### 3.6 Exact exploitability of open-hand search

All three seats use the search strategy. Gains are exact best-response gains (exact: no solver is involved).
PIMC weighs all consistent deals equally. PIMC-B weighs them by the PIMC probability of the other players' bids.

| deck | strategy | scope | probability | NashConv | best-response gain seat 1 / 2 / 3 | own value seat 1 / 2 / 3 |
|---|---|---|---|---|---|---|
| W16 | PIMC | whole game | 1.0000 | 7.2728 | 1.548 / 1.761 / 3.964 | 15.267 / 17.335 / 19.186 |
| W16 | PIMC | suited upcard (conditional) | 0.7500 | 7.1095 | 1.291 / 1.664 / 4.155 | 15.571 / 17.814 / 18.931 |
| W16 | PIMC | wizard upcard (conditional) | 0.1250 | 8.8597 | 1.328 / 3.017 / 4.514 | 15.321 / 15.529 / 22.635 |
| W16 | PIMC | jester upcard (conditional) | 0.1250 | 6.6654 | 3.311 / 1.090 / 2.264 | 13.388 / 16.267 / 17.267 |
| W16 | PIMC-B | whole game | 1.0000 | 2.4982 | 1.350 / 0.706 / 0.442 | 16.182 / 19.080 / 22.493 |
| W16 | PIMC-B | suited upcard (conditional) | 0.7500 | 2.1284 | 1.299 / 0.499 / 0.330 | 16.352 / 19.736 / 22.525 |
| W16 | PIMC-B | wizard upcard (conditional) | 0.1250 | 3.9192 | 0.922 / 2.330 / 0.668 | 16.845 / 16.750 / 26.452 |
| W16 | PIMC-B | jester upcard (conditional) | 0.1250 | 3.2955 | 2.085 / 0.327 / 0.883 | 14.502 / 17.473 / 18.344 |
| W20 | PIMC | whole game | 1.0000 | 7.5735 | 2.196 / 1.842 / 3.536 | 12.722 / 16.293 / 18.406 |
| W20 | PIMC | suited upcard (conditional) | 0.8000 | 7.5376 | 2.064 / 1.893 / 3.580 | 12.760 / 16.437 / 18.020 |
| W20 | PIMC | wizard upcard (conditional) | 0.1000 | 9.6058 | 1.776 / 2.424 / 5.406 | 13.507 / 15.493 / 22.705 |
| W20 | PIMC | jester upcard (conditional) | 0.1000 | 5.8284 | 3.677 / 0.846 / 1.306 | 11.638 / 15.943 / 17.189 |
| W20 | PIMC-B | whole game | 1.0000 | 2.6631 | 1.316 / 0.749 / 0.598 | 14.585 / 18.158 / 21.219 |
| W20 | PIMC-B | suited upcard (conditional) | 0.8000 | 2.2015 | 1.110 / 0.521 / 0.570 | 14.631 / 18.591 / 20.929 |
| W20 | PIMC-B | wizard upcard (conditional) | 0.1000 | 4.5123 | 1.038 / 2.832 / 0.642 | 15.645 / 16.227 / 27.102 |
| W20 | PIMC-B | jester upcard (conditional) | 0.1000 | 4.5066 | 3.244 / 0.490 / 0.773 | 13.161 / 16.628 / 17.654 |
| W24 | PIMC | suited upcard (conditional) | 0.8333 | 7.0769 | 1.742 / 1.845 / 3.489 | 12.525 / 16.241 / 17.654 |
| W24 | PIMC | jester upcard (conditional) | 0.0833 | 4.1535 | 2.744 / 0.501 / 0.908 | 12.921 / 15.994 / 16.824 |
| W24 | PIMC-B | suited upcard (conditional) | 0.8333 | 1.9364 | 0.985 / 0.480 / 0.471 | 14.322 / 18.343 / 20.740 |
| W24 | PIMC-B | jester upcard (conditional) | 0.0833 | 3.5832 | 2.363 / 0.509 / 0.711 | 13.460 / 16.097 / 16.892 |

Whole game (W11 from `small/REPORT.md`):

| deck | PIMC NashConv | PIMC gain, seat 1 / 2 / 3 | PIMC-B NashConv | PIMC-B gain, seat 1 / 2 / 3 |
|---|---|---|---|---|
| W11 | 5.35 | not listed | 1.39 | not listed |
| W16 | 7.27 | 1.55 / 1.76 / 3.96 | 2.50 | 1.35 / 0.71 / 0.44 |
| W20 | 7.57 | 2.20 / 1.84 / 3.54 | 2.66 | 1.32 / 0.75 / 0.60 |

Conditional on the upcard class, where W24 is available:

| upcard | strategy | W16 | W20 | W24 |
|---|---|---|---|---|
| suited | PIMC NashConv; gains | 7.11; 1.29 / 1.66 / 4.16 | 7.54; 2.06 / 1.89 / 3.58 | 7.08; 1.74 / 1.85 / 3.49 |
| suited | PIMC-B NashConv; gains | 2.13; 1.30 / 0.50 / 0.33 | 2.20; 1.11 / 0.52 / 0.57 | 1.94; 0.99 / 0.48 / 0.47 |
| Jester | PIMC NashConv; gains | 6.67; 3.31 / 1.09 / 2.26 | 5.83; 3.68 / 0.85 / 1.31 | 4.15; 2.74 / 0.50 / 0.91 |
| Jester | PIMC-B NashConv; gains | 3.30; 2.09 / 0.33 / 0.88 | 4.51; 3.24 / 0.49 / 0.77 | 3.58; 2.36 / 0.51 / 0.71 |
| Wizard | PIMC NashConv; gains | 8.86; 1.33 / 3.02 / 4.51 | 9.61; 1.78 / 2.42 / 5.41 | not run; not run |
| Wizard | PIMC-B NashConv; gains | 3.92; 0.92 / 2.33 / 0.67 | 4.51; 1.04 / 2.83 / 0.64 | not run; not run |

Does the exploitability of open-hand search grow or shrink with deck size? Within 16 to 24 cards, **neither**.

- Whole game: PIMC 5.35, 7.27, 7.57 on W11, W16, W20. PIMC-B 1.39, 2.50, 2.66.
  The W20 figure for PIMC-B is new. The step from W16 to W20 is +4% and +7%.
- Suited upcard, available for W16, W20 and W24 (75%, 80% and 83% of the deals): PIMC 7.11, 7.54, 7.08; PIMC-B 2.13, 2.20, 1.94. Flat.
- Jester upcard: PIMC 6.67, 5.83, 4.15, which shrinks; PIMC-B 3.30, 4.51, 3.58, with no trend.
- By seat, suited upcard, against PIMC: seat 1 gains 1.29, 2.06, 1.74; seat 2 1.66, 1.89, 1.85; the dealer 4.16, 3.58, 3.49.
  The dealer's gain shrinks a little and seat 1's grows. One seat alone still gains 1.3 to 4.2 points per round on every deck.
- Against PIMC-B the largest single-seat gain on a suited upcard is 1.30, 1.11, 0.99 (seat 1).

The paper's statement for W16, that one seat gains 1.5 to 4.0 points per round against open-hand search, holds in the
same range on W20 (1.8 to 3.5) and, for the suited-upcard part, on W24. Weighting the deals by the bids keeps removing
about two thirds of the exploitability. This is three decks of one family. It says nothing about hand sizes above two,
where sampling replaces the exhaustive search used here.

### 3.7 A deck with denser special cards

D24 is 4 x 4 + 4 Wizards + 4 Jesters: 24 cards like W24, the 16 suited cards of W20, and a third of the deck special
(W24: a sixth; the real deck: 8 of 60). Same protocol and targets as W24. Certified total NashConv 0.006071.

| quantity | W20 (16 suited + 4) | W24 (20 suited + 4) | D24 (16 suited + 8) |
|---|---|---|---|
| certified NashConv | 0.000856 | 0.004222 | 0.006071 |
| iterations S / W / J | 200 / 150 / 250 | 260 / 20 / 40 | 80 / 20 / 400 |
| CPU-s per iteration, S / W / J | 0.055 / 0.191 / 0.059 | 0.117 / 0.439 / 0.122 | 0.087 / 0.332 / 0.080 |
| table entries, Wizard root | 11,508,440 | 25,553,576 | 11,508,440 |
| values, seat 1 / 2 / 3 | 15.7398 / 19.3438 / 22.1136 | 15.5538 / 18.9960 / 21.6187 | 17.1109 / 20.0988 / 22.5337 |
| dealer's edge | 6.37 | 6.06 | 5.42 |
| all three make their bid | 0.523 | 0.512 | 0.566 |
| seat 1 bids 0 / 1 / 2 | 0.336 / 0.485 / 0.179 | 0.335 / 0.482 / 0.183 | 0.368 / 0.555 / 0.077 |
| seat 3 bids 0 / 1 / 2 | 0.490 / 0.397 / 0.113 | 0.514 / 0.368 / 0.118 | 0.470 / 0.414 / 0.117 |
| probability of a Wizard or Jester upcard | 0.200 | 0.167 | 0.333 |
| Wizard plus another trump bids 2 (first bidder) | see Section 3.5 | see Section 3.5 | 0.56 |
| other two trumps than the top two bid 2 | see Section 3.5 | see Section 3.5 | 0.00 |
| nobody bids 0 with a Wizard (seat 1) | 0.000 | 0.000 | 0.00 |

What the denser deck shows:

- **Cost.** D24 has the table size of W20 (same card types) and costs 0.74 of W24 per iteration of the three roots.
  Its Jester root converged slowly: 400 iterations left it at 0.0012 against a target of 0.001
  (W24 needed 40). The Jester upcard is twice as likely here, so the same conditional accuracy costs twice the contribution.
- **Values.** Higher on every seat: 17.1109 / 20.0988 / 22.5337 against 15.5538 / 18.9960 / 21.6187 on W24. All three make their bid in
  56.6% of deals against 51.2%. The dealer's edge is smaller: 5.42 against 6.06.
- **Rules.** "Wizard plus the top trump bids 2" holds (1.00). "Wizard plus another trump bids 2" drops to 0.56
  (W20 0.95, W24 0.97). Trump pairs other than the top two bid 2 with probability 0.00
  (W20 0.86, W24 0.92). The dealer bids zero with a Wizard in 2.9% of such hands
  (0.0% on every W deck): the first Wizard played wins, so with four Wizards in the deck a Wizard is no longer a sure trick.

So the density of special cards changes behaviour at least as much as deck size does within this range. Two cautions.
D24 is a stress test, not a model of the real deck: a third of its cards are special, against 8 of 60 (13%) in the real
deck, which is the share of W28 (14%) and W32 (12.5%). What the real deck has and this family lacks is four copies of
each special card instead of two. And this is one deck, solved once.

### 3.8 The real deck: suited and Jester upcards (certified; follow-up run)

This section was added after the first version of this report. Section 3.4 said that the two single-branch roots of the
60-card deck need 4.1 GB each in two-table mode. The machine had 7.9 GB available when they were started (7546 MB or more, `logs/real60.log`), so they were run.
Deck: 4 x 13 + 4 Wizards + 4 Jesters, three players, hand size two: 2.43 x 10^11 deals and 5.6 x 10^9 information sets in
all (`out/sizes.txt`). Root 0 is the suited upcard and root 14 the Jester upcard; each has 229,957,809 table entries.
Every real-deck process ran alone, under `nice -n 5` and `ulimit -v 5800000`, and was started only with at least 5500 MB of
memory available by `free -m` (3500 MB for the certificate steps). The solver ran in two-table mode: regrets and current strategy. Every
10 iterations it evaluated the current strategy with the fast evaluation and wrote the best one seen to disk.

| root | turn-ups covered | probability | iteration of the certified profile / iterations run | conditional NashConv | gain by seat 1 / 2 / 3 (conditional) | values seat 1 / 2 / 3 (conditional) | CPU-s: iterations / evaluations in the run | CPU-s: certificate | peak RSS: solve / certificate | profile |
|---|---|---|---|---|---|---|---|---|---|---|
| Suited upcard | 52 of 60 | 0.8667 | 40 / 40 | **0.002832** | 0.00062 / 0.00115 / 0.00107 | 14.3524 / 18.5482 / 20.5506 | 169 / 32 | 34 | 4.0 GB / 2.2 GB | current strategy, best of 4 evaluations |
| Jester upcard | 4 of 60 | 0.0667 | 60 / 60 | **0.003868** | 0.00155 / 0.00135 / 0.00096 | 15.2297 / 15.6036 / 16.4423 | 245 / 45 | 35 | 4.0 GB / 2.2 GB | current strategy, best of 6 evaluations |

**What is certified.** The profile of each root is a current strategy of linear CFR, the best of the ones evaluated during the run. The table's NashConv, gains and values come from `eval` with the original mask-based evaluation on the saved profile (`out/r60_r*_cert.json`). Conditional NashConv of the current strategy at the evaluations of the suited root (every 10 iterations): 0.0099, 0.0063, 0.0047, 0.0028. Conditional NashConv of the current strategy at the evaluations of the Jester root (every 10 iterations): 0.0252, 0.0156, 0.0113, 0.0141, 0.0081, 0.0039.

**The two evaluation codes at 60 cards.** The certificate was computed twice from each saved profile, with the original mask-based terminal evaluation and with the fast one. Suited root: NashConv, values and best-response values are identical to the 8 printed decimals (34 CPU-s mask-based, 8 CPU-s fast). Jester root: NashConv, values and best-response values are identical to the 8 printed decimals (35 CPU-s mask-based, 8 CPU-s fast). The mask-based certificate was not too slow at this size, so the table above is the mask-based one. On 50,000 random inputs of the terminal evaluation at 60 cards the two codes differ by at most 6e-15 relative (`out/leaftest_r60.txt`).

**Coverage.** 56 of the 60 turn-ups are covered: 52 suited and 4 Jester. Weighted by their probabilities these roots contribute 0.002713 to the NashConv of the whole round (52/60 x 0.002832 + 4/60 x 0.003868). The Wizard turn-up (4 of 60) was not run, so there is **no certificate for the whole round**; its contribution is unknown. For orientation only: on the decks from 24 cards up the Wizard root was certified at a conditional NashConv of 0.0079 to 0.0166 (W24 0.0082, W28 0.0153, W32 0.0104, W36 0.0079, D24 (4x4+4W+4J) 0.0166). A figure in that range would add 0.0005 to 0.0011 here.

| quantity | Suited upcard | Jester upcard |
|---|---|---|
| expected score, seat 1 / 2 / 3 | 14.35 / 18.55 / 20.55 | 15.23 / 15.60 / 16.44 |
| dealer's edge over seat 1 | 6.20 | 1.21 |
| makes his bid, seat 1 / 2 / 3 | 0.661 / 0.812 / 0.865 | 0.608 / 0.794 / 0.834 |
| all three make their bid | 0.457 | 0.504 |
| seat 1 bids 0 / 1 / 2 | 0.339 / 0.507 / 0.154 | 0.211 / 0.121 / 0.668 |
| seat 2 bids 0 / 1 / 2 | 0.505 / 0.399 / 0.096 | 0.722 / 0.157 / 0.121 |
| seat 3 bids 0 / 1 / 2 | 0.525 / 0.369 / 0.106 | 0.813 / 0.090 / 0.097 |
| bids sum to less than / exactly / more than two | 0.234 / 0.535 / 0.232 | 0.083 / 0.714 / 0.203 |
| share of pure bid decisions (one bid at 0.99 or more), seat 1 / 2 / 3 | 0.999 / 1.000 / 1.000 | 1.000 / 1.000 / 0.998 |

**The extrapolation of Section 3.4, checked out of sample.** It was fitted on 6-iteration timing runs of decks with 20 to 44 cards. CPU-s per iteration: the 3-iteration timing run of the suited root measured 5.58. Suited root: 5.84 extrapolated; measured 4.65 over the first 10 iterations and 4.22 over all 40. Jester root: 5.76 extrapolated; measured 4.58 over the first 10 iterations and 4.09 over all 60. The cost per iteration falls during a run, so the fit, made on first iterations, is a little high for a whole solve. Iterations to the protocol targets of Section 3.3 (0.003 for the suited roots together, 0.001 for the Jester root, as contributions to total NashConv): 40 for the suited root (extrapolation assumed 20); 30 for the Jester root (extrapolation assumed 20). CPU to those targets, evaluations included: 348 CPU-s measured for the two roots against 250 extrapolated in the central case. Memory: 18 bytes per entry by formula, which is 4.14 GB; measured peak 4.02 GB in the solve and 3.69 GB in the timing run without evaluation (16 bytes per entry: 3.68 GB).

**What is left: the Wizard-upcard root.** 9.2e+08 table entries: 16.6 GB with two tables, 23.9 GB with three (exact). Extrapolated cost 18 CPU-s per iteration. At the 20 iterations of the central case that is 0.1 core-hours, at the 450 iterations of the pessimistic case 2.5 core-hours. It was not run: the machine has 8 GB.

**What the profile says.** Everything below is read from the certified profiles without enumerating deals: values and best responses by the solver's traversal, hit probabilities by the same traversal with indicator payoffs (`hitprob`), bid statistics by exact sums over pairs of hands (`realdeck.py`). Both read-outs agree with deal enumeration on W20 (Section 5, item 13). The first table of this section has the seat values; the second has the hit probabilities and the bid frequencies.

Seat 1's bid for every two-card hand is in `out/r60_seat1_bids_suited.csv` (1380 type-level hands, which are 1711 card-level hands) and `out/r60_seat1_bids_jester.csv` (1433 and 1711); the bids of seats 2 and 3 for every hand and every history of earlier bids, with the expected score of each bid, are in `out/r60_seat2_bids_*.csv.gz` and `out/r60_seat3_bids_*.csv.gz`; the raw bidding strategy of all seats is in `out/r60_r0_bids.csv.gz` and `out/r60_r14_bids.csv.gz`. Trumps are written T1 (lowest remaining) to T12 (highest). The solved game has the 2 of trumps turned up, so T1 is the 3 and T12 the Ace; for any other turn-up renumber the twelve remaining trumps in order. Side suits are a, b, c.

**Suited upcard: bids by hand class.** Each cell: P(bid 0) / P(bid 1) / P(bid 2); "pure" is the share of the class (by probability) where one bid has probability 0.99 or more.

| hand class | share of hands | seat 1 | pure | seat 2 (over the first bids) | seat 3 (over the earlier bids) |
|---|---|---|---|---|---|
| W + W | 0.0035 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 |
| W + Ttop | 0.0023 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.02 / 0.98 |
| W + T | 0.0257 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.09 / 0.91 | 0.00 / 0.21 / 0.79 |
| W + A | 0.0070 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.64 / 0.36 | 0.00 / 0.86 / 0.14 |
| W + x | 0.0842 | 0.00 / 0.92 / 0.08 | 1.00 | 0.00 / 0.98 / 0.02 | 0.00 / 0.91 / 0.09 |
| W + J | 0.0094 | 0.00 / 1.00 / 0.00 | 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| Ttop + T (lower trump) | 0.0058 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.10 / 0.90 | 0.00 / 0.24 / 0.76 |
| Ttop + T (second trump) | 0.0006 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.05 / 0.95 |
| Ttop + A | 0.0018 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.64 / 0.36 | 0.00 / 0.86 / 0.14 |
| Ttop + x | 0.0210 | 0.00 / 0.50 / 0.50 | 1.00 | 0.00 / 0.88 / 0.12 | 0.00 / 0.91 / 0.09 |
| Ttop + J | 0.0023 | 0.00 / 1.00 / 0.00 | 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| T + T | 0.0321 | 0.00 / 0.17 / 0.83 | 0.98 | 0.00 / 0.32 / 0.68 | 0.04 / 0.37 / 0.59 |
| T + A | 0.0193 | 0.00 / 0.27 / 0.73 | 1.00 | 0.10 / 0.54 / 0.36 | 0.16 / 0.70 / 0.14 |
| T + x | 0.2314 | 0.00 / 0.79 / 0.21 | 1.00 | 0.12 / 0.79 / 0.09 | 0.23 / 0.68 / 0.09 |
| T + J | 0.0257 | 0.00 / 1.00 / 0.00 | 1.00 | 0.08 / 0.92 / 0.00 | 0.17 / 0.83 / 0.00 |
| A + A (two suits) | 0.0018 | 0.00 / 1.00 / 0.00 | 1.00 | 0.15 / 0.61 / 0.24 | 0.45 / 0.42 / 0.13 |
| A + x (same suit) | 0.0210 | 0.25 / 0.75 / 0.00 | 1.00 | 0.99 / 0.01 / 0.00 | 0.96 / 0.00 / 0.04 |
| A + x (two suits) | 0.0421 | 0.00 / 1.00 / 0.00 | 1.00 | 0.61 / 0.36 / 0.03 | 0.56 / 0.33 / 0.10 |
| A + J | 0.0070 | 0.00 / 1.00 / 0.00 | 1.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + x (same suit) | 0.1157 | 0.82 / 0.18 / 0.00 | 1.00 | 1.00 / 0.00 / 0.00 | 0.99 / 0.00 / 0.01 |
| x + x (two suits) | 0.2525 | 0.63 / 0.37 / 0.00 | 1.00 | 0.86 / 0.14 / 0.00 | 0.82 / 0.11 / 0.07 |
| x + J | 0.0842 | 0.92 / 0.08 / 0.00 | 1.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| J + J | 0.0035 | 1.00 / 0.00 / 0.00 | 1.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |

**Jester upcard: bids by hand class.** Each cell: P(bid 0) / P(bid 1) / P(bid 2); "pure" is the share of the class (by probability) where one bid has probability 0.99 or more.

| hand class | share of hands | seat 1 | pure | seat 2 (over the first bids) | seat 3 (over the earlier bids) |
|---|---|---|---|---|---|
| W + W | 0.0035 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.05 / 0.95 |
| W + A | 0.0094 | 0.00 / 0.00 / 1.00 | 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.08 / 0.92 |
| W + x | 0.1122 | 0.00 / 0.08 / 0.92 | 1.00 | 0.00 / 0.69 / 0.31 | 0.00 / 0.65 / 0.35 |
| W + J | 0.0070 | 0.00 / 1.00 / 0.00 | 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| A + A (two suits) | 0.0035 | 0.00 / 0.00 / 1.00 | 1.00 | 0.65 / 0.12 / 0.23 | 0.06 / 0.06 / 0.88 |
| A + x (same suit) | 0.0281 | 0.00 / 0.00 / 1.00 | 1.00 | 0.79 / 0.11 / 0.10 | 1.00 / 0.00 / 0.00 |
| A + x (two suits) | 0.0842 | 0.00 / 0.08 / 0.92 | 1.00 | 0.69 / 0.14 / 0.17 | 0.84 / 0.03 / 0.13 |
| A + J | 0.0070 | 0.00 / 1.00 / 0.00 | 1.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + x (same suit) | 0.1543 | 0.14 / 0.00 / 0.86 | 1.00 | 0.93 / 0.05 / 0.02 | 1.00 / 0.00 / 0.00 |
| x + x (two suits) | 0.5050 | 0.27 / 0.11 / 0.62 | 1.00 | 0.80 / 0.10 / 0.10 | 0.93 / 0.01 / 0.06 |
| x + J | 0.0842 | 0.58 / 0.42 / 0.00 | 1.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| J + J | 0.0018 | 1.00 / 0.00 / 0.00 | 1.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |

Card classes: W Wizard, J Jester, Ttop the highest remaining trump, T another trump, A a side Ace, x another side card. With a Jester turned up there is no trump, so every suited card is A or x. "Pure" is given for seat 1; the share of pure decisions of seats 2 and 3 is in the table above and, by history, in the tables below.

**Seats 2 and 3 given the earlier bids** (suited upcard; the same two tables for the Jester upcard are in `out/r60_bids_conditional.md`).

**Suited upcard, seat 2: bids by hand class, by the first bid.** Each cell: P(bid 0) / P(bid 1) / P(bid 2) of the class given that history; "-" means the class never meets that history.

| hand class | first bid 0 | first bid 1 | first bid 2 |
|---|---|---|---|
| probability of this history | 0.3392 | 0.5073 | 0.1535 |
| W + W | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 |
| W + Ttop | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 |
| W + T | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.65 / 0.35 |
| W + A | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| W + x | 0.00 / 0.94 / 0.06 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| W + J | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| Ttop + T (lower trump) | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.81 / 0.19 |
| Ttop + T (second trump) | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 |
| Ttop + A | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| Ttop + x | 0.00 / 0.66 / 0.34 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| Ttop + J | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| T + T | 0.00 / 0.00 / 1.00 | 0.00 / 0.36 / 0.64 | 0.00 / 1.00 / 0.00 |
| T + A | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 0.68 / 0.32 / 0.00 |
| T + x | 0.00 / 0.73 / 0.27 | 0.00 / 1.00 / 0.00 | 0.80 / 0.20 / 0.00 |
| T + J | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.56 / 0.44 / 0.00 |
| A + A (two suits) | 0.00 / 0.33 / 0.67 | 0.00 / 1.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| A + x (same suit) | 0.97 / 0.03 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| A + x (two suits) | 0.00 / 0.91 / 0.09 | 0.92 / 0.08 / 0.00 | 1.00 / 0.00 / 0.00 |
| A + J | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + x (same suit) | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + x (two suits) | 0.56 / 0.42 / 0.01 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + J | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| J + J | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| all hands | 0.36 / 0.45 / 0.19 | 0.53 / 0.42 / 0.06 | 0.76 / 0.23 / 0.01 |
| share of pure decisions | 0.999 | 1.000 | 1.000 |

**Suited upcard, seat 3 (dealer): bids by hand class, by the sum of the two earlier bids.** Each cell: P(bid 0) / P(bid 1) / P(bid 2) of the class given that history; "-" means the class never meets that history.

| hand class | earlier bids sum to 0 | earlier bids sum to 1 | earlier bids sum to 2 | earlier bids sum to 3 | earlier bids sum to 4 |
|---|---|---|---|---|---|
| probability of this history | 0.1225 | 0.4185 | 0.3920 | 0.0647 | 0.0022 |
| W + W | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 |
| W + Ttop | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.52 / 0.48 | 0.00 / 1.00 / 0.00 |
| W + T | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.44 / 0.56 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| W + A | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| W + x | 0.00 / 0.32 / 0.68 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| W + J | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| Ttop + T (lower trump) | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.53 / 0.47 | 0.00 / 1.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| Ttop + T (second trump) | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 |
| Ttop + A | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| Ttop + x | 0.00 / 0.32 / 0.68 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| Ttop + J | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| T + T | 0.00 / 0.00 / 1.00 | 0.00 / 0.06 / 0.94 | 0.00 / 0.91 / 0.09 | 0.65 / 0.35 / 0.00 | 1.00 / 0.00 / 0.00 |
| T + A | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 0.29 / 0.71 / 0.00 | 0.92 / 0.08 / 0.00 | 1.00 / 0.00 / 0.00 |
| T + x | 0.00 / 0.32 / 0.68 | 0.00 / 1.00 / 0.00 | 0.45 / 0.55 / 0.00 | 0.92 / 0.08 / 0.00 | 1.00 / 0.00 / 0.00 |
| T + J | 0.00 / 1.00 / 0.00 | 0.00 / 1.00 / 0.00 | 0.29 / 0.71 / 0.00 | 0.88 / 0.12 / 0.00 | 1.00 / 0.00 / 0.00 |
| A + A (two suits) | 0.00 / 0.00 / 1.00 | 0.00 / 1.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| A + x (same suit) | 0.68 / 0.00 / 0.32 | 0.99 / 0.01 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| A + x (two suits) | 0.00 / 0.16 / 0.84 | 0.25 / 0.75 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| A + J | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + x (same suit) | 0.94 / 0.00 / 0.06 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + x (two suits) | 0.34 / 0.09 / 0.58 | 0.76 / 0.24 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| x + J | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| J + J | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 | 1.00 / 0.00 / 0.00 |
| all hands | 0.28 / 0.18 / 0.54 | 0.42 / 0.51 / 0.07 | 0.66 / 0.32 / 0.02 | 0.83 / 0.17 / 0.00 | 0.91 / 0.09 / 0.00 |
| share of pure decisions | 0.999 | 1.000 | 0.999 | 1.000 | 1.000 |

**Suited upcard, seat 1: mean bid by trump rank.** T1 is the lowest of the remaining trumps, T12 the highest. A mean of 1.00 or 2.00 means every such hand bids 1 or 2.

| hand | T1 | T2 | T3 | T4 | T5 | T6 | T7 | T8 | T9 | T10 | T11 | T12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wizard + trump (by trump rank) | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| Jester + trump (by trump rank) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| one trump + one side card below the Ace (by trump rank) | 1.00 | 1.00 | 1.00 | 1.00 | 1.17 | 1.25 | 1.25 | 1.33 | 1.42 | 1.42 | 1.47 | 1.50 |
| one trump + side Ace (by trump rank) | 1.00 | 1.00 | 1.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| two trumps (by the rank of the higher trump) |  | 1.00 | 1.00 | 1.00 | 1.50 | 1.74 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| two trumps (by the rank of the lower trump) | 1.55 | 1.67 | 1.89 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |  |

**Suited upcard, seat 1: mean bid by rank of a side card.**

| hand | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | J | Q | K | A |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wizard + side card (by rank of the side card) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 2.00 | 2.00 |
| Jester + side card (by rank of the side card) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| two side cards of one suit (by rank of the higher card) |  | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.19 | 0.40 | 0.55 | 0.75 |
| two side cards of two suits (by rank of the higher card) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.52 | 1.00 | 1.00 | 1.00 |
| two side cards of two suits (by rank of the lower card) | 0.24 | 0.26 | 0.29 | 0.32 | 0.41 | 0.53 | 0.62 | 0.73 | 0.89 | 1.00 | 1.00 | 1.00 | 1.00 |

**Jester upcard, seat 1: mean bid by rank of a suited card.**

| hand | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | J | Q | K | A |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Wizard + side card (by rank of the side card) | 1.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| Jester + side card (by rank of the side card) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| two side cards of one suit (by rank of the higher card) |  | 0.00 | 0.00 | 0.00 | 0.50 | 1.90 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| two side cards of two suits (by rank of the higher card) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.67 | 1.13 | 1.54 | 1.76 | 1.82 | 1.87 | 1.91 | 1.92 |
| two side cards of two suits (by rank of the lower card) | 0.43 | 0.76 | 1.17 | 1.49 | 1.88 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |


**The first bidder's complete bid table.**

```
Suited turn-up, first bidder: his bid for every hand.  More than one character (01, 12, 02, 01m): the bid depends on which suits are held.  m: the hand mixes.
two Wizards 2   Wizard and Jester 1   two Jesters 0

Wizard or Jester (rows) with one side card (columns)
        2   3   4   5   6   7   8   9  10   J   Q   K   A
W       1   1   1   1   1   1   1   1   1   1   1   2   2
J       0   0   0   0   0   0   0   0   0   0   0   1   1

Wizard or Jester (rows) with one trump (columns)
       T1  T2  T3  T4  T5  T6  T7  T8  T9 T10 T11 T12
W       2   2   2   2   2   2   2   2   2   2   2   2
J       1   1   1   1   1   1   1   1   1   1   1   1

one trump (rows) with one side card (columns)
        2   3   4   5   6   7   8   9  10   J   Q   K   A
T1      1   1   1   1   1   1   1   1   1   1   1   1   1
T2      1   1   1   1   1   1   1   1   1   1   1   1   1
T3      1   1   1   1   1   1   1   1   1   1   1   1   1
T4      1   1   1   1   1   1   1   1   1   1   1   1   2
T5      1   1   1   1   1   1   1   1   1   1   2   2   2
T6      1   1   1   1   1   1   1   1   1   2   2   2   2
T7      1   1   1   1   1   1   1   1   1   2   2   2   2
T8      1   1   1   1   1   1   1   1   2   2   2   2   2
T9      1   1   1   1   1   1   1   2   2   2   2   2   2
T10     1   1   1   1   1   1   1   2   2   2   2   2   2
T11     1   1   1   1   1   1  12   2   2   2   2   2   2
T12     1   1   1   1   1   1   2   2   2   2   2   2   2

two trumps: lower (rows), higher (columns)
       T1  T2  T3  T4  T5  T6  T7  T8  T9 T10 T11 T12
T1      .   1   1   1   1   1   2   2   2   2   2   2
T2      .   .   1   1   1   m   2   2   2   2   2   2
T3      .   .   .   1   2   2   2   2   2   2   2   2
T4      .   .   .   .   2   2   2   2   2   2   2   2
T5      .   .   .   .   .   2   2   2   2   2   2   2
T6      .   .   .   .   .   .   2   2   2   2   2   2
T7      .   .   .   .   .   .   .   2   2   2   2   2
T8      .   .   .   .   .   .   .   .   2   2   2   2
T9      .   .   .   .   .   .   .   .   .   2   2   2
T10     .   .   .   .   .   .   .   .   .   .   2   2
T11     .   .   .   .   .   .   .   .   .   .   .   2
T12     .   .   .   .   .   .   .   .   .   .   .   .

two side cards of one suit: lower (rows), higher (columns)
        2   3   4   5   6   7   8   9  10   J   Q   K   A
2       .   0   0   0   0   0   0   0   0   0   0   0   0
3       .   .   0   0   0   0   0   0   0   0   0   0   0
4       .   .   .   0   0   0   0   0   0   0   0   0   0
5       .   .   .   .   0   0   0   0   0   0   0   0   1
6       .   .   .   .   .   0   0   0   0   0   0   0   1
7       .   .   .   .   .   .   0   0   0   0   0   1   1
8       .   .   .   .   .   .   .   0   0   0   1   1   1
9       .   .   .   .   .   .   .   .   0  01   1   1   1
10      .   .   .   .   .   .   .   .   .   1   1   1   1
J       .   .   .   .   .   .   .   .   .   .   1   1   1
Q       .   .   .   .   .   .   .   .   .   .   .   1   1
K       .   .   .   .   .   .   .   .   .   .   .   .   1
A       .   .   .   .   .   .   .   .   .   .   .   .   .

two side cards of two suits: lower (rows), higher (columns)
        2   3   4   5   6   7   8   9  10   J   Q   K   A
2       0   0   0   0   0   0   0   0   0   0   1   1   1
3       .   0   0   0   0   0   0   0   0   0   1   1   1
4       .   .   0   0   0   0   0   0   0   0   1   1   1
5       .   .   .   0   0   0   0   0   0   0   1   1   1
6       .   .   .   .   0   0   0   0   0 01m   1   1   1
7       .   .   .   .   .   0   0   0   0   1   1   1   1
8       .   .   .   .   .   .   0   0   0   1   1   1   1
9       .   .   .   .   .   .   .   0   0   1   1   1   1
10      .   .   .   .   .   .   .   .   0   1   1   1   1
J       .   .   .   .   .   .   .   .   .   1   1   1   1
Q       .   .   .   .   .   .   .   .   .   .   1   1   1
K       .   .   .   .   .   .   .   .   .   .   .   1   1
A       .   .   .   .   .   .   .   .   .   .   .   .   1
```

```
Jester turn-up, first bidder: his bid for every hand.  More than one character (01, 12, 02, 01m): the bid depends on which suits are held.  m: the hand mixes.
two Wizards 2   Wizard and Jester 1   two Jesters 0

Wizard or Jester (rows) with one suited card (columns)
        2   3   4   5   6   7   8   9  10   J   Q   K   A
W       1   2   2   2   2   2   2   2   2   2   2   2   2
J       0   0   0   0   0   0   0   1   1   1   1   1   1

two suited cards of one suit: lower (rows), higher (columns)
        2   3   4   5   6   7   8   9  10   J   Q   K   A
2       .   0   0   0   0  02   2   2   2   2   2   2   2
3       .   .   0   0   0   2   2   2   2   2   2   2   2
4       .   .   .   0   0   2   2   2   2   2   2   2   2
5       .   .   .   .   2   2   2   2   2   2   2   2   2
6       .   .   .   .   .   2   2   2   2   2   2   2   2
7       .   .   .   .   .   .   2   2   2   2   2   2   2
8       .   .   .   .   .   .   .   2   2   2   2   2   2
9       .   .   .   .   .   .   .   .   2   2   2   2   2
10      .   .   .   .   .   .   .   .   .   2   2   2   2
J       .   .   .   .   .   .   .   .   .   .   2   2   2
Q       .   .   .   .   .   .   .   .   .   .   .   2   2
K       .   .   .   .   .   .   .   .   .   .   .   .   2
A       .   .   .   .   .   .   .   .   .   .   .   .   .

two suited cards of two suits: lower (rows), higher (columns)
        2   3   4   5   6   7   8   9  10   J   Q   K   A
2       0   0   0   0   0   0   0  01   1   1   1   1   1
3       .   0   0   0   0   0   0  01   1  12  12   2   2
4       .   .   0   0   0   0  02  12   2   2   2   2   2
5       .   .   .   0   0  02  12  12   2   2   2   2   2
6       .   .   .   .   0   2   2   2   2   2   2   2   2
7       .   .   .   .   .   2   2   2   2   2   2   2   2
8       .   .   .   .   .   .   2   2   2   2   2   2   2
9       .   .   .   .   .   .   .   2   2   2   2   2   2
10      .   .   .   .   .   .   .   .   2   2   2   2   2
J       .   .   .   .   .   .   .   .   .   2   2   2   2
Q       .   .   .   .   .   .   .   .   .   .   2   2   2
K       .   .   .   .   .   .   .   .   .   .   .   2   2
A       .   .   .   .   .   .   .   .   .   .   .   .   2
```

**The first bidder after a suited turn-up, in words.** Read from `out/r60_seat1_bids_suited.csv`; the matrices above are the complete table. 1378 of the 1380 hands have a pure bid in this profile; the exceptions are T2 T6 (0.0000 / 0.3057 / 0.6943), bJ c6 (0.2884 / 0.7116 / 0.0000).

- **Wizard.** Two Wizards bid 2. Wizard plus any trump bids 2. Wizard plus a side card bids 1 with the 2 to Q and 2 with the K to A. Wizard plus Jester bids 1.
- **Jester.** Jester plus any trump bids 1. Jester plus a side card bids 0 with the 2 to Q and 1 with the K to A. Two Jesters bid 0.
- **Two trumps** bid 2, except 9 low pairs that bid 1: T1 T2, T1 T3, T1 T4, T1 T5, T1 T6, T2 T3, T2 T4, T2 T5, T3 T4.
- **One trump and a side Ace** bid 2, except with T1, T2, T3, which bid 1.
- **One trump and a side card below the Ace** bid 1, or 2 when the side card is high enough: T1, T2, T3, T4: no side card below the Ace; T5: Q to K; T6, T7: J to K; T8: 10 to K; T9, T10, T11: 9 to K; T12: 8 to K.
- **Side Ace and another side card** bid 1, except Ace with the 2 to 4 of its own suit, which bids 0.
- **Two side cards below the Ace, two suits** bid 0, except: K with any card not above it; Q with any card not above it; J with the 7 or better, which bid 1.
- **Two side cards below the Ace, one suit** bid 0, except: K with the 7 or better; Q with the 8 or better; J with the 10, which bid 1.
- **Where the suits matter.** The side suits are interchangeable, yet at 3 kinds of hand the profile bids differently depending on which suits are held: T11 and 8 (side card) (bids 1 or 2, at most 0.38 points apart); 6 and J of two side suits (bids 0 or 1, at most 0.15 points apart); 9 and J of one side suit (bids 0 or 1, at most 0.18 points apart). These are near-ties, and the list above leaves them out.

**The value of every bid (exact for these profiles).** For every bid decision the best-response traversal gives the expected score of each of the three bids, when the seat then plays a best response and the other two seats follow the profile (`bidvalues`, mask-based evaluation; `out/r60_r*_bidvalues.csv.gz`). So every bid of the tables above can be checked on its own. For seat 1 the three expected scores are in the seat-1 CSV files (columns `ev_bid0`, `ev_bid1`, `ev_bid2`, `best_bid`, `margin` between the best and the second-best bid, `loss_of_bid`, and `loss_total` for bid and play together), in points, given the hand.

| quantity | suited upcard, seat 1 | suited upcard, seat 2 | suited upcard, seat 3 | Jester upcard, seat 1 | Jester upcard, seat 2 | Jester upcard, seat 3 |
|---|---|---|---|---|---|---|
| bid decisions (hand type and earlier bids) with positive probability | 1380 | 4140 | 12420 | 1433 | 4299 | 12897 |
| share of the probability where the bid of the profile is the best bid | 0.9988 | 0.9967 | 0.9990 | 0.9965 | 0.9967 | 0.9962 |
| decisions where it is not | 2 | 11 | 13 | 6 | 31 | 70 |
| mean loss per decision, points (equals the seat's conditional gain in the certificate) | 0.00062 | 0.00115 | 0.00107 | 0.00155 | 0.00135 | 0.00096 |
| of which from the bid itself | 0.00004 | 0.00076 | 0.00007 | 0.00040 | 0.00042 | 0.00042 |
| largest loss at one decision of probability 1e-6 or more, points | 0.065 | 0.829 | 0.365 | 0.236 | 0.389 | 0.444 |
| share where the bid loses more than 0.5 points | 0.00000 | 0.00040 | 0.00000 | 0.00000 | 0.00000 | 0.00000 |
| share where the best bid leads the second best by less than 0.1 / 0.1 to 0.5 / 0.5 to 1 / 1 to 2 / more than 2 points | 0.009 / 0.022 / 0.043 / 0.071 / 0.856 | 0.003 / 0.011 / 0.014 / 0.031 / 0.940 | 0.003 / 0.009 / 0.009 / 0.028 / 0.952 | 0.005 / 0.030 / 0.033 / 0.084 / 0.848 | 0.003 / 0.020 / 0.019 / 0.037 / 0.921 | 0.005 / 0.010 / 0.012 / 0.015 / 0.959 |

After a suited turn-up (seat 1, 1380 hands): two Wizards score -20.0000 / -10.0000 / 40.0000 with a bid of 0 / 1 / 2; Wizard and Jester score -7.6446 / 29.8460 / -9.8023 with a bid of 0 / 1 / 2; two Jesters score 19.9380 / -9.9451 / -19.9937 with a bid of 0 / 1 / 2. The bid of the profile is the best bid at 1378 hands. At the other 2 the best bid is better by 0.02, 0.04 points (T2 T6: 1 instead of 2; aJ b6: 1 instead of 0). The largest loss at any hand, bid and play together, is 0.07 points. 15 hands are close calls, with less than 0.1 points between the two best bids: c9 cJ, T5 bJ, T2 T6, aJ b6, bJ c6, c6 cK, a9 aJ, b6 cJ, a6 aK, aJ c6, b6 bK, aQ b2, bQ c2, a6 cJ, a5 aA. 44 hands have less than 0.5 points and 105 less than 1 point.

After a Jester turn-up (seat 1, 1433 hands): two Wizards score -20.0000 / -10.0000 / 40.0000 with a bid of 0 / 1 / 2; Wizard and Jester score -8.2893 / 29.9105 / -9.8966 with a bid of 0 / 1 / 2; two Jesters score 20.0000 / -10.0000 / -20.0000 with a bid of 0 / 1 / 2. The bid of the profile is the best bid at 1427 hands. At the other 6 the best bid is better by 0.03, 0.07, 0.08, 0.13, 0.24, 0.15 points (a2 b9: 0 instead of 1; a9 c2: 0 instead of 1; a9 d3: 2 instead of 1; b3 c9: 2 instead of 1; b3 d9: 2 instead of 1; c3 d9: 2 instead of 1). The largest loss at any hand, bid and play together, is 0.24 points. 8 hands are close calls, with less than 0.1 points between the two best bids: c2 c7, d2 d7, a2 a7, a2 b9, b2 b7, a9 c2, a9 d3, a9 b3. 52 hands have less than 0.5 points and 109 less than 1 point.

Seats 2 and 3: the worst single decisions are seat 2 after a suited turn-up: 0.83 points with aJ bQ after the bids 0; seat 3 after a suited turn-up: 0.36 points with W T11 after the bids 2, 2; seat 2 after a Jester turn-up: 0.39 points with a3 c7 after the bids 1; seat 3 after a Jester turn-up: 0.44 points with aK bJ after the bids 1, 0. The lists are in `out/r60_bids.json` under `bid_values`.

What this does and does not certify. Each margin is exact against the other two seats of this profile. It shows that the bid tables are near-best replies hand by hand, and where two bids are almost equal. It does not show that every equilibrium bids the same: at the close calls another near-equilibrium may bid differently, and the side suits are not treated alike at some of them (the matrices mark them with two digits).

**Which of the earlier rules hold on the real deck.** Section 3.5 sorted the rules of the smaller decks into persisting and not persisting. This is how they come out for suited turn-ups of the real deck (52 of 60), first bidder unless stated. The table has the figures.

- *Persisting rules that hold.* Wizard plus the top trump bids 2 (1.00). Wizard plus another trump bids 2 (1.00). Jester plus the top trump bids 1 (1.00). Jester plus another trump bids 1 (1.00). The top two trumps bid 2 (1.00). Nobody bids zero with a Wizard: 0.000 / 0.000 / 0.000 for seats 1 / 2 / 3. After a Jester turn-up: 0.000 / 0.000 / 0.000. A zero-bidding seat 2 throws his stronger card under a led Wizard with probability 0.96 (0.98 after a Jester turn-up). That figure counts every such decision. The small decks counted only decisions that can change the result, which raised the W20 figure by 0.02 (`out/realdeck_method_check_w20.txt`). The dealer's unloading was not read out.
- *A persisting rule that cannot be tested.* "The leader with a Wizard, a side Ace and a bid of 1 leads the Wizard." In this profile the first bidder bids 2 with a Wizard and a side Ace, so the situation has probability zero.
- *Rules that did not persist, and fail here too.* "Two trumps bid 2 only when they are the top two": 0.86 of the other trump pairs bid 2, and only 9 low pairs bid 1. "The dealer bids the residual": with two trumps below the top his mean bid is 1.94 after one claimed trick and 1.09 after two. A residual bidder would bid 1 and 0.
- *A rule that was weakening and did not weaken further.* "Wizard plus a side card or a Jester bids 1" went 1.00, 0.80, 0.78, 0.71 from W16 to W28. On the real deck it is 0.86. The hands that bid 2 are exactly Wizard plus a side King or Ace.
- *The shifting rule keeps its direction.* The leader with a Wizard and a low side card who bid 1 leads the Wizard with probability 0.51 when the dealer bid 0 and 0.83 when the dealer bid 1.
- *The two changes seen on D24 (Section 3.7) do not appear after a suited turn-up.* "Wizard plus another trump bids 2" is 1.00 here (0.56 on D24), and the dealer never bids zero with a Wizard (0.03 on D24). A third of D24 is special cards; the real deck has 8 in 60.

| rule | real deck, suited upcard | real deck, Jester upcard | W28, deals with a trump suit |
|---|---|---|---|
| Wizard + top trump bids 2 (first bidder) | 1.00 | - | 1.00 |
| Wizard + another trump bids 2 | 1.00 | - | 0.98 |
| Wizard + side card or Jester bids 1 | 0.86 | - | 0.71 |
| Jester + top trump bids 1 | 1.00 | - | 1.00 |
| Jester + another trump bids 1 | 1.00 | - | 0.97 |
| top two trumps bid 2 | 1.00 | - | 1.00 |
| other pairs of trumps bid 2 | 0.86 | - | 0.84 |
| seat 1 bids 0 with a Wizard | 0.00 | 0.00 | 0.00 |
| seat 2 bids 0 with a Wizard | 0.00 | 0.00 | 0.00 |
| seat 3 bids 0 with a Wizard | 0.00 | 0.00 | 0.00 |
| dealer, two trumps below the top: mean bid after no claimed trick | 2.00 | - | 2.00 |
| the same after one claimed trick | 1.94 | - | 1.74 |
| the same after two claimed tricks | 1.09 | - | 0.99 |
| leader with Wizard + side Ace, bid 1, leads the Wizard | never arises | never arises | 1.00 |
| leader with Wizard + low side card, bid 1, leads the Wizard | 0.66 | 0.12 | 0.55 |
| the same when the dealer bid 0 | 0.51 | 0.03 | 0.44 |
| the same when the dealer bid 1 | 0.83 | 0.46 | 0.66 |
| seat 2 with bid 0, a Wizard led: throws his stronger card (real deck: all such decisions; W28: only decisions that can matter) | 0.96 | 0.98 | 0.96 |

**Levels beside the four-suit decks.** Conditional on the upcard class. The W decks have two Wizards and two Jesters, the real deck four of each, so this is not one family. Statistics exist up to W28.

| given a suited upcard | W20 | W24 | W28 | W32 | W36 | **real deck** |
|---|---|---|---|---|---|---|
| value, seat 1 | 15.58 | 15.39 | 15.01 | 14.77 | 14.63 | 14.35 |
| value, seat 2 | 19.56 | 19.17 | 18.90 | 18.78 | 18.72 | 18.55 |
| value, seat 3 | 21.75 | 21.32 | 21.01 | 20.83 | 20.65 | 20.55 |
| dealer's edge over seat 1 | 6.16 | 5.93 | 6.00 | 6.06 | 6.02 | 6.20 |
| makes his bid, seat 1 / 2 / 3 | 0.689 / 0.834 / 0.894 | 0.683 / 0.828 / 0.886 | 0.670 / 0.821 / 0.880 | no statistics | no statistics | 0.661 / 0.812 / 0.865 |
| all three make their bid | 0.508 | 0.499 | 0.483 | no statistics | no statistics | 0.457 |
| seat 1 bids 0 / 1 / 2 | 0.322 / 0.532 / 0.146 | 0.324 / 0.522 / 0.154 | 0.321 / 0.511 / 0.168 | no statistics | no statistics | 0.339 / 0.507 / 0.154 |
| bids sum to exactly two | 0.575 | 0.572 | 0.562 | no statistics | no statistics | 0.535 |

| given a jester upcard | W20 | W24 | W28 | W32 | W36 | **real deck** |
|---|---|---|---|---|---|---|
| value, seat 1 | 15.03 | 15.12 | 15.34 | 15.40 | 15.51 | 15.23 |
| value, seat 2 | 17.38 | 16.76 | 16.19 | 15.84 | 15.53 | 15.60 |
| value, seat 3 | 18.81 | 17.90 | 17.24 | 16.77 | 16.41 | 16.44 |
| dealer's edge over seat 1 | 3.78 | 2.77 | 1.89 | 1.37 | 0.89 | 1.21 |
| makes his bid, seat 1 / 2 / 3 | 0.622 / 0.826 / 0.877 | 0.615 / 0.823 / 0.862 | 0.616 / 0.814 / 0.853 | no statistics | no statistics | 0.608 / 0.794 / 0.834 |
| all three make their bid | 0.495 | 0.488 | 0.500 | no statistics | no statistics | 0.504 |
| seat 1 bids 0 / 1 / 2 | 0.282 / 0.128 / 0.591 | 0.253 / 0.134 / 0.613 | 0.239 / 0.097 / 0.664 | no statistics | no statistics | 0.211 / 0.121 / 0.668 |
| bids sum to exactly two | 0.617 | 0.627 | 0.669 | no statistics | no statistics | 0.714 |

Reading, with the caution of Section 3.5. After a suited turn-up the levels continue the direction seen from W20 to W36: seat values a little lower, the dealer's edge near 6 points (6.20), all three making their bid less often (0.457). After a Jester turn-up the real-deck values sit beside those of W36 and do not continue the fall of seats 2 and 3. No trend is claimed from one deck of a different family.

**Limits of this section.**

- **No certificate for the whole round.** The Wizard turn-up (4 of 60) was not run. Values, bids and NashConv after a Wizard turn-up are unknown.
- **No independent check at 60 cards.** The brute-force evaluator would enumerate 4.06 x 10^9 deals for one upcard. At the 9 to 10 microseconds per deal
  measured on D24 that is about 10 CPU-hours, and its information-set keys and card sets hold at most 32 card types; the real deck has 54. It was not attempted.
  What stands in for it: the mask-based and the fast evaluation give the same certificate to 8 decimals on both profiles; the two evaluations agree on 50,000 random
  inputs at 60 cards; and on D24, the small deck with four Wizards and four Jesters, the same solver agrees with the brute force on all three upcard classes
  (27,255,690 deals, largest difference 3e-8; Section 5, item 11).
- **The profiles are current strategies** of iteration 40 (suited) and 60 (Jester). The average strategy was never formed; it needs a third table (6.0 GB in all).
  The current strategy does not improve monotonically. The Jester root went 0.0252, 0.0156, 0.0113, 0.0141, 0.0081, 0.0039. The saved profile is the best one evaluated, not the last one of a converged run.
- **One profile per root.** The thresholds of the bid tables belong to this profile. The value table above bounds what each bid loses against this profile; it does not say what
  other equilibria bid at the close calls. Other near-equilibria were not sampled at this size.
- **Play was hardly read out.** Only the leader's choice with a Wizard and seat 2's choice after a Wizard lead. The dealer's unloading, and every statistic that needs deal enumeration
  (score distributions, tricks taken, mixed plays), do not exist for the real deck.
- **The strategy files are not kept.** Each is 1.84 GB. They were deleted after the read-outs; `real_root.sh` regenerates them. Reruns of W20 and D24 reproduced their certificates bit for bit; the real-deck runs were not repeated.
- **CPU.** The follow-up used 1319 CPU-s (22.0 CPU-minutes) of its 40 CPU-minutes, compiles and small scripts included as an estimate (Section 6).

## 4. Not done or not verified

- **The real deck has no certificate for the whole round.** Its suited and Jester turn-ups, 56 of 60, are certified
  (Section 3.8). The Wizard-upcard root was not run: 16.6 GB with two tables, 23.9 GB with three, on a machine with 8 GB.
- **Nothing at 60 cards is checked by independent code.** The brute force would take about 10 CPU-hours per upcard and its
  keys do not hold 54 card types. Section 3.8 lists what stands in for it.
- **The real-deck profiles are current strategies after 40 and 60 iterations**, nearly pure by construction, one per root.
  Their bid tables describe these profiles; the spread between near-equilibria at 60 cards was not measured.
- **On the real deck play was hardly read out**: the unloading rule for seat 2 only and without the payoff-relevance
  filter, nothing for the dealer, no statistic that needs deal enumeration.
- **The figures of Section 3.4 for the Wizard root remain extrapolations**, except its table size.
- **Nothing above 36 cards was solved. 40 and 44 cards were only timed**, on the suited root, for 6 iterations, with
  no evaluation. The Wizard root of W36 fits under 3 GB only in two-table mode, so its average strategy was never formed; the Wizard root of a 40-card deck would need 4.1 GB even so.
- **W24 and above were solved only to the 0.01 target.** Several of their roots are certified on the current strategy of
  iteration 20 or 40, a nearly pure profile. Tighter certificates were not attempted.
- **W32 and W36 have no bid or hit statistics.** The exact statistics pass enumerates every deal and was left out for CPU.
- **The independent brute-force check covers W20 and D24 only**: W20 on 4 of its 20 upcards and D24 on 3 of its 24, in
  both cases all three distinct roots. W24 and above have no check by independent code. Their certificates come from the original solver's evaluation code
  (`eval`, mask-based), which the brute-force evaluator confirms on W16 in `small/` and on W20 and D24 here. Above 32 cards
  that code runs with 64-bit card sets, a path the original never exercised; the only cross-check there is the
  agreement of the two terminal evaluations.
- **Why snapping helps is explained, not proved.** The evidence is the before-and-after table of Section 2.3. How often
  the snap rule fires, and at which decisions, was not measured. A second tolerance was tried only on W11.
- **Snapping changes which near-equilibrium is reached.** Seat values of the snapped and unsnapped W16 and W20 profiles
  differ by up to 0.1 point. The trends of Section 3.5 are trends of the snapped family. They were not repeated from
  other starting points, so the spread between equilibria on each deck is unknown beyond what the paper measured.
- **Iterations to a target are known only to the evaluation step** (10 or 20 iterations), and most roots met the target
  at their first evaluation. The iteration counts are the weakest input of the extrapolation.
- **Open-hand search was not evaluated beyond W24**, and on W24 the Wizard-upcard root was left out (it costs four
  times a suited root). The W24 figures are conditional on a suited or a Jester upcard, 92% of the deals.
- **One alternative deck only** (D24) for the density of special cards, and none with four copies of each special
  card among 13 ranks.
- **Four players**: no computation, only the size count and a cost ratio.
- **Two possible savings were seen and not built or tested.** The Wizard-upcard subgame stores four trump branches that
  are images of one another under suit relabelling; a solver restricted to suit-symmetric profiles could store one,
  for up to a factor four in memory and time. Single-precision tables would nearly halve memory again.
- The original solver's `WZ_TIEBREAK` conventions were removed from `wz2.c` and not studied.
- CPU times are from two cores shared with four other jobs. Wall-clock was two to three times CPU.

## 5. Validation

1. **The modified solver equals the original when no option is set.** `test_equiv.sh` runs 60 iterations of linear CFR
   on W11 with `wz_orig.c` and with `wz2.c`: NashConv and seat values agree to the last digit the original prints. The
   same file shows that the sum over the five upcard roots equals the all-roots run, and that the three suited roots are
   identical. It also shows the run with iteration-weighted regret sums, which is equal in exact arithmetic and
   differs in floating point: the first sign of the tie-noise effect.

```
== selftest of the modified solver, all roots (vectorised EV vs per-deal EV; best response three ways)
SELFTEST OK (0 failures)
== original solver, LCFR, 60 iterations (iter,cpu,nc_avg,v0,v1,v2,gain0,gain1,gain2)
iter,nc_avg,v0,v1,v2,gain0,gain1,gain2
1,2.980063,16.92319,19.52952,22.92169,1.475633,1.108611,0.395818
20,0.042995,18.22247,20.55374,23.72356,0.016358,0.015103,0.011535
40,0.014518,18.18751,20.55636,23.72733,0.005440,0.005293,0.003785
60,0.008462,18.18390,20.55693,23.73030,0.003258,0.003070,0.002134
== modified solver, --algo lcfr (default: DCFR(1,1,1), discount merged into the regret-matching pass), all roots
iter,nc_avg,v0,v1,v2,gain0,gain1,gain2
20,0.04299534,18.222467,20.553741,23.723561,0.01635775,0.01510262,0.01153498
40,0.01451790,18.187506,20.556359,23.727333,0.00544000,0.00529298,0.00378492
60,0.00846151,18.183903,20.556926,23.730304,0.00325824,0.00306952,0.00213375
== modified solver, --algo lcfr-w (iteration-weighted regret sums: equal in exact arithmetic, differs by rounding at tied decisions), all roots
iter,nc_avg,v0,v1,v2,gain0,gain1,gain2
20,0.04331507,18.126580,20.562822,23.753291,0.01538948,0.01616828,0.01175732
40,0.01640162,18.116603,20.561901,23.742391,0.00702852,0.00558862,0.00378448
60,0.01122559,18.113881,20.564894,23.741390,0.00615779,0.00304227,0.00202554
== modified solver, --algo lcfr (default), one root at a time (rows: root; iteration-60 line), then the sum over roots
root 0: 60,0.00111741,5.029844,5.708713,6.440169,0.00046424,0.00035204,0.00030112
root 1: 60,0.00111741,5.029844,5.708713,6.440169,0.00046424,0.00035204,0.00030112
root 2: 60,0.00111741,5.029844,5.708713,6.440169,0.00046424,0.00035204,0.00030112
root 3: 60,0.00384871,1.565650,1.687081,2.537837,0.00132805,0.00178945,0.00073120
root 4: 60,0.00126058,1.528721,1.743706,1.871959,0.00053747,0.00022394,0.00049917
sum over roots     : 0.00846152,18.18390300,20.55692600,23.73030300,0.00325824,0.00306951,0.00213373
all-roots run      : 0.00846151,18.18390300,20.55692600,23.73030400,0.00325824,0.00306952,0.00213375
max |sum - all|    : 1.00e-06
max |all - original|: 4.00e-06 (original log has 6 decimals for NashConv, 5 for values)
```

2. **W16 regression** against `small/REPORT.md`: Section 3.1. The script path that `reproduce.sh` uses for it gives the same
   result as a direct run of the solver:

```
Script path of the regression run (FAST=0 SNAP=0 ./solve_root.sh w16 0 0 60 60 60) against the direct 60-iteration run of the suited root of W16:
  script: NashConv 0.0024097838 values [3.2266866234, 3.8067739003, 4.350786074]
  direct: NashConv 0.0024097838 values [3.2266866234, 3.8067739003, 4.350786074]
  identical: True
```

3. **Self-test** of the solver (vectorised expected values against per-deal enumeration; best response computed three
   ways) with both terminal evaluations:

```
W11, all roots, WZ_FAST=0: SELFTEST OK (0 failures)
W11, all roots, WZ_FAST=1: SELFTEST OK (0 failures)
```

4. **Fast against mask-based terminal evaluation**, 100,000 random inputs per deck (`leaftest`):

```
w11: {"leaftest_trials":100000,"max_relative_difference":6.051e-15,"terms_per_card":1.045,"intervals_per_card":3.894,"result":"OK"}
w16: {"leaftest_trials":100000,"max_relative_difference":2.006e-14,"terms_per_card":1.057,"intervals_per_card":3.984,"result":"OK"}
w20: {"leaftest_trials":100000,"max_relative_difference":9.825e-15,"terms_per_card":1.093,"intervals_per_card":4.373,"result":"OK"}
w24: {"leaftest_trials":100000,"max_relative_difference":4.815e-15,"terms_per_card":1.122,"intervals_per_card":4.522,"result":"OK"}
w28: {"leaftest_trials":100000,"max_relative_difference":1.571e-15,"terms_per_card":1.143,"intervals_per_card":4.629,"result":"OK"}
w32: {"leaftest_trials":100000,"max_relative_difference":8.573e-15,"terms_per_card":1.158,"intervals_per_card":4.708,"result":"OK"}
d24: {"leaftest_trials":100000,"max_relative_difference":4.815e-15,"terms_per_card":1.022,"intervals_per_card":4.172,"result":"OK"}
```

5. **Certificates.** Every NashConv, gain and value in Sections 3.2 and 3.3 comes from `eval` with the mask-based
   evaluation on the saved profile. Agreement with the solver's own last evaluation (fast evaluation):

```
solver evaluation (fast terminal evaluation, 10 decimals) against `eval` (mask-based, 8 decimals) on the same saved profile
w16x  root 0: |NashConv difference| 2.8e-09, largest |value difference| 2.5e-09
w16x  root 4: |NashConv difference| 2.1e-09, largest |value difference| 3.1e-09
w16x  root 5: |NashConv difference| 1.5e-09, largest |value difference| 4.3e-09
w16s  root 0: |NashConv difference| 1.1e-09, largest |value difference| 3.8e-09
w16s  root 4: |NashConv difference| 3.0e-09, largest |value difference| 4.9e-09
w16s  root 5: |NashConv difference| 4.7e-09, largest |value difference| 4.1e-09
w20   root 0: |NashConv difference| 4.1e-09, largest |value difference| 4.7e-09
w20   root 4: |NashConv difference| 2.8e-09, largest |value difference| 3.9e-09
w20   root 5: |NashConv difference| 7.0e-10, largest |value difference| 4.9e-09
w20p  root 0: |NashConv difference| 3.0e-09, largest |value difference| 4.6e-09
w20p  root 4: |NashConv difference| 2.4e-09, largest |value difference| 5.0e-09
w20p  root 5: |NashConv difference| 3.5e-09, largest |value difference| 4.6e-09
w24   root 0: |NashConv difference| 3.8e-09, largest |value difference| 4.2e-09
w24   root 5: |NashConv difference| 3.7e-09, largest |value difference| 4.6e-09
w24   root 6: |NashConv difference| 1.1e-09, largest |value difference| 4.3e-09
w28   root 0: |NashConv difference| 1.9e-09, largest |value difference| 4.0e-09
w28   root 6: |NashConv difference| 2.6e-09, largest |value difference| 3.4e-09
w28   root 7: |NashConv difference| 4.2e-09, largest |value difference| 3.2e-09
w32   root 0: |NashConv difference| 4.8e-09, largest |value difference| 4.2e-09
w32   root 7: |NashConv difference| 1.5e-09, largest |value difference| 4.6e-09
w32   root 8: |NashConv difference| 4.2e-09, largest |value difference| 4.6e-09
w36   root 0: |NashConv difference| 3.5e-09, largest |value difference| 2.2e-09
w36   root 8: |NashConv difference| 2.9e-09, largest |value difference| 3.1e-09
w36   root 9: |NashConv difference| 1.7e-09, largest |value difference| 3.3e-09
d24   root 0: |NashConv difference| 9.0e-10, largest |value difference| 4.9e-09
d24   root 4: |NashConv difference| 1.9e-09, largest |value difference| 3.3e-09
d24   root 5: |NashConv difference| 3.7e-09, largest |value difference| 3.2e-09
largest: see lines above; every difference is below the 5e-9 rounding of the 8-decimal output
```

6. **Independent brute force on W20**: Section 3.2. For D24 see item 11. No other deck has it.
7. **Isomorphism of suited upcards**: Section 2.1, three checks.
8. **Open-hand search**: the W16 figures reproduce `small/REPORT.md` (7.27275502 and 2.49815809) with the original
   solver built in this directory; the W20 PIMC figure reproduces 7.57348068 (`out/orig_*_eval.json`).
9. **Tie-noise experiment on W11** (`out/tie_noise_w11.txt`):

```
W11, 80 iterations of linear CFR per root (0 suited upcard, 3 Wizard upcard, 4 Jester upcard): NashConv contribution, conditional NashConv, conditional values
WZ_FAST=0 WZ_SNAP=0 root 0: nc 0.000638  conditional 0.002338  nc_cur -1.000000  v=18.4466 20.9311 23.6098 
WZ_FAST=0 WZ_SNAP=0 root 3: nc 0.003490  conditional 0.038393  nc_cur -1.000000  v=17.2385 18.5751 27.9384 
WZ_FAST=0 WZ_SNAP=0 root 4: nc 0.000799  conditional 0.008788  nc_cur -1.000000  v=16.8112 19.1835 20.5943 
WZ_FAST=0 WZ_SNAP=1e-12 root 0: nc 0.000375  conditional 0.001377  nc_cur -1.000000  v=18.3394 20.9955 23.6595 
WZ_FAST=0 WZ_SNAP=1e-12 root 3: nc 0.001152  conditional 0.012673  nc_cur -1.000000  v=17.2018 18.6142 28.0091 
WZ_FAST=0 WZ_SNAP=1e-12 root 4: nc 0.000202  conditional 0.002217  nc_cur -1.000000  v=16.8495 19.1075 20.4588 
WZ_FAST=0 WZ_SNAP=1e-9 root 0: nc 0.000375  conditional 0.001377  nc_cur -1.000000  v=18.3394 20.9955 23.6595 
WZ_FAST=0 WZ_SNAP=1e-9 root 3: nc 0.001152  conditional 0.012673  nc_cur -1.000000  v=17.2018 18.6142 28.0091 
WZ_FAST=0 WZ_SNAP=1e-9 root 4: nc 0.000202  conditional 0.002217  nc_cur -1.000000  v=16.8495 19.1075 20.4588 
WZ_FAST=1 WZ_SNAP=1e-9 root 0: nc 0.000359  conditional 0.001315  nc_cur -1.000000  v=18.3328 21.0116 23.6357 
WZ_FAST=1 WZ_SNAP=1e-9 root 3: nc 0.000921  conditional 0.010130  nc_cur -1.000000  v=17.3408 18.6578 27.9901 
WZ_FAST=1 WZ_SNAP=1e-9 root 4: nc 0.000287  conditional 0.003162  nc_cur -1.000000  v=16.8482 19.1074 20.4580 
WZ_FAST=1 WZ_SNAP=1e-12 root 0: nc 0.000359  conditional 0.001315  nc_cur -1.000000  v=18.3328 21.0116 23.6357 
WZ_FAST=1 WZ_SNAP=1e-12 root 3: nc 0.000921  conditional 0.010130  nc_cur -1.000000  v=17.3408 18.6578 27.9901 
WZ_FAST=1 WZ_SNAP=1e-12 root 4: nc 0.000287  conditional 0.003162  nc_cur -1.000000  v=16.8482 19.1074 20.4580 
WZ_FAST=1 WZ_SNAP=0 root 0: nc 0.002554  conditional 0.009366  nc_cur -1.000000  v=18.4038 20.9836 23.6536 
WZ_FAST=1 WZ_SNAP=0 root 3: nc 0.005513  conditional 0.060640  nc_cur -1.000000  v=18.1851 19.4332 28.9011 
WZ_FAST=1 WZ_SNAP=0 root 4: nc 0.000577  conditional 0.006347  nc_cur -1.000000  v=16.7693 19.1383 20.5703
```

10. **Sizes.** `sizes.py` asserts its deal and information-set counts against the paper's for W11, W16 and W20, and its
    table sizes equal the solver's `info` output for every deck built.

Checks added with the follow-up run (Section 3.8):

11. **Independent brute force on D24, the small deck with four Wizards and four Jesters, all three upcard classes.** The D24
    profile was regenerated first; the rerun is deterministic:

```
D24 root 0: certificate of the rerun (tag d24v) is byte-identical to the first run (out/d24_r0_cert.json)
D24 root 4: certificate of the rerun (tag d24v) is byte-identical to the first run (out/d24_r4_cert.json)
D24 root 5: certificate of the rerun (tag d24v) is byte-identical to the first run (out/d24_r5_cert.json)
```

    Brute force (`naive_sub.c`, one upcard at a time) against the solver's certificate:

```
suited upcard (id 0): 9085230 deals, brute force 78.3 CPU-s
   solver      value 16.97245944 19.85407056 21.81091350  BR value 16.97415516 19.85468946 21.81179010  conditional NashConv 0.00319122
   brute force value 16.97245945 19.85407059 21.81091353  BR value 16.97415516 19.85468944 21.81179012  conditional NashConv 0.00319115
   max |difference|: values 3.00e-08, BR values 2.00e-08
jester upcard (id 20): 9085230 deals, brute force 84.6 CPU-s
   solver      value 14.75085612 18.99466194 20.01804072  BR value 14.75337132 18.99684996 20.02038378  conditional NashConv 0.00704628
   brute force value 14.75085613 18.99466192 20.01804071  BR value 14.75337131 18.99684998 20.02038378  conditional NashConv 0.00704630
   max |difference|: values 2.00e-08, BR values 2.00e-08
wizard upcard (id 16): 9085230 deals, brute force 85.0 CPU-s
   solver      value 20.02449756 22.18198458 27.94054092  BR value 20.02975152 22.18792302 27.94596378  conditional NashConv 0.01661526
   brute force value 20.02449755 22.18198459 27.94054094  BR value 20.02975155 22.18792301 27.94596379  conditional NashConv 0.01661527
   max |difference|: values 2.01e-08, BR values 3.00e-08
deals enumerated by brute force: 27255690; largest difference anywhere: 3.00e-08 (the solver prints the value times the upcard-class probability with 8 decimals, so its rounding is up to 3e-08 here)
```

12. **The options added for the real deck** (two tables, best current strategy written to disk), on W20, against the
    three-table run and against `eval` of the saved profile:

```
W20 Jester root, two-table mode with the best current strategy written to disk (--noavg --savebest), 100 iterations, evaluation every 10
  root 5 it    10 cpu     0.6s (cfr 0.5 maint 0.0 eval 0.1)  nc 0.001492  conditional 0.014922  nc_cur 0.001492  v=15.0179 17.3084 18.7772 
  root 5 it    20 cpu     1.2s (cfr 1.0 maint 0.1 eval 0.2)  nc 0.002782  conditional 0.027817  nc_cur 0.002782  v=15.0286 17.3808 18.7996 
  root 5 it    30 cpu     1.8s (cfr 1.4 maint 0.1 eval 0.3)  nc 0.001917  conditional 0.019169  nc_cur 0.001917  v=15.0431 17.3921 18.8080 
  root 5 it    40 cpu     2.4s (cfr 1.9 maint 0.2 eval 0.4)  nc 0.001606  conditional 0.016062  nc_cur 0.001606  v=15.0509 17.3942 18.8112 
  root 5 it    50 cpu     3.0s (cfr 2.3 maint 0.2 eval 0.5)  nc 0.001333  conditional 0.013332  nc_cur 0.001333  v=15.0326 17.3926 18.8097 
  root 5 it    60 cpu     3.6s (cfr 2.8 maint 0.3 eval 0.6)  nc 0.000983  conditional 0.009831  nc_cur 0.000983  v=15.0358 17.3930 18.8113 
  root 5 it    70 cpu     4.2s (cfr 3.2 maint 0.3 eval 0.6)  nc 0.000933  conditional 0.009334  nc_cur 0.000933  v=15.0154 17.3917 18.8132 
  root 5 it    80 cpu     4.8s (cfr 3.7 maint 0.4 eval 0.7)  nc 0.000876  conditional 0.008759  nc_cur 0.000876  v=15.0355 17.3920 18.8129 
  root 5 it    90 cpu     5.4s (cfr 4.2 maint 0.4 eval 0.8)  nc 0.001030  conditional 0.010305  nc_cur 0.001030  v=15.0241 17.3933 18.8099 
  root 5 it   100 cpu     6.0s (cfr 4.6 maint 0.5 eval 0.9)  nc 0.001516  conditional 0.015159  nc_cur 0.001516  v=15.0266 17.3654 18.8074 
  final: root 5 iterations 80 NashConv contribution 0.00087593 (conditional 0.00875932) target NOT reached
result file of the run:
  {"profile":"cur","fast_leaf":1,"symmetric_naming":0,"snap_tolerance":1.0e-09,"deck":[4,4,2,2],"cards":20,"root":5,"root_weight":0.100000000000,"algo":"lcfr","iters":80,"iterations_run":100,"evaluations":10,"target":0.00020000,"reached":0,"nashconv":0.0008759320,"nashconv_conditional":0.0087593203,"value":[1.5035463110,1.7391977529,1.8812850154],"br_gain":[0.0003153533,0.0002920088,0.0002685699],"cpu_cfr":4.63,"cpu_maint":0.48,"cpu_eval":0.92,"cpu_total":6.04,"maxrss_MB":51,"table_entries":2876955,"table_infosets":1437470}
eval of the saved best profile, mask-based evaluation (must equal the result file):
  {"root":5,"root_weight":0.100000000000,"nashconv":0.00087593,"value":[1.50354631,1.73919775,1.88128502],"br_value":[1.50386166,1.73948976,1.88155359],"br_gain":[0.00031535,0.00029201,0.00026857]}
the same run with three tables and --evalcur (current-strategy NashConv per evaluation must be the same sequence; column nc_cur):
iter,nc_cur 10,0.00149223 20,0.00278167 30,0.00191689 40,0.00160617 50,0.00133315 60,0.00098309 70,0.00093341 80,0.00087593 90,0.00103048 100,0.00151587 
two-table run, column nc_cur:
iter,nc_cur 10,0.00149223 20,0.00278167 30,0.00191689 40,0.00160617 50,0.00133315 60,0.00098309 70,0.00093341 80,0.00087593 90,0.00103048 100,0.00151587
```

13. **The read-outs that avoid deal enumeration** (`realdeck.py`, `hitprob`, `bidvalues`), on W20, against the solver's `stats` pass,
    which enumerates every deal, and against the certificate. The W20 profile was regenerated for this (suited and Jester
    root); that rerun is deterministic too:

```
W20 root 0: certificate of the rerun (tag w20v) is byte-identical to the first run (out/w20_r0_cert.json)
W20 root 5: certificate of the rerun (tag w20v) is byte-identical to the first run (out/w20_r5_cert.json)
```

```
Check of realdeck.py, hitprob and bidvalues on a regenerated W20 profile (tag w20v), where deal enumeration is available
suited upcard: bid distribution by seat, inclusion-exclusion against deal enumeration (stats): max |difference| 1.81e-06; sum of bids below/equal/above: 7.67e-07
jester upcard: bid distribution by seat, inclusion-exclusion against deal enumeration (stats): max |difference| 4.14e-06; sum of bids below/equal/above: 4.23e-06
rule first_W_T_bid2                                   realdeck.py 0.999997   deal enumeration 0.999997   |difference| 1.1e-16
rule first_J_T_bid1                                   realdeck.py 0.999991   deal enumeration 0.999991   |difference| 2.2e-16
rule first_W_side_or_J_bid1                           realdeck.py 0.785684   deal enumeration 0.785684   |difference| 6.5e-11
rule dealer_two_trumps_below_top_meanbid_after_sum0   realdeck.py 2.000000   deal enumeration 2.000000   |difference| 0.0e+00
rule dealer_two_trumps_below_top_meanbid_after_sum1   realdeck.py 1.999954   deal enumeration 1.999954   |difference| 1.1e-15
rule dealer_two_trumps_below_top_meanbid_after_sum2   realdeck.py 1.000000   deal enumeration 1.000000   |difference| 0.0e+00
rule seat1_bid0_with_wizard                           realdeck.py 0.000000   deal enumeration 0.000000   |difference| 0.0e+00
rule seat2_bid0_with_wizard                           realdeck.py 0.000000   deal enumeration 0.000000   |difference| 0.0e+00
rule seat3_bid0_with_wizard                           realdeck.py 0.000000   deal enumeration 0.000000   |difference| 1.0e-12
rule leader_W_plus_A_bid1_leadW                       realdeck.py 1.000000   deal enumeration: no such situation with reach >= 1e-7 in the dump
rule leader_W_plus_x_bid1_leadW                       realdeck.py 0.571846   deal enumeration 0.571846   |difference| 3.1e-11
rule leader_W_plus_J_bid1_leadW                       realdeck.py 1.000000   deal enumeration 1.000000   |difference| 0.0e+00
rule leader_W_plus_x_bid1_leadW_dealer_bid0           realdeck.py 0.409114   deal enumeration 0.409114   |difference| 1.7e-12
rule leader_W_plus_x_bid1_leadW_dealer_bid1           realdeck.py 0.756194   deal enumeration 0.756194   |difference| 1.0e-10
suited upcard: hitprob (traversal with indicator payoffs) against stats (deal enumeration): max |difference| 4.8e-07
jester upcard: hitprob (traversal with indicator payoffs) against stats (deal enumeration): max |difference| 2.2e-07
largest difference: 4.2e-06 (the stats files carry 6 decimals of numbers that are then divided by the upcard probability 0.2 or 0.1)
suited upcard, second player with bid 0 after a Wizard lead throws the stronger card: realdeck.py 0.903608 (probability of the situation 0.054487)   deal enumeration, all information sets 0.903608 (0.054487)   |difference| 4.5e-12, of the probability 1.4e-11
   the same from deal enumeration with the payoff-relevance filter of rules.py: 0.921343 (probability 0.052193); the filter moves the figure by 0.0177
   largest difference for this rule: 1.4e-11
jester upcard, second player with bid 0 after a Wizard lead throws the stronger card: realdeck.py 0.925762 (probability of the situation 0.121896)   deal enumeration, all information sets 0.925762 (0.121896)   |difference| 4.7e-11, of the probability 3.8e-11
   the same from deal enumeration with the payoff-relevance filter of rules.py: 0.974132 (probability 0.109460); the filter moves the figure by 0.0484
   largest difference for this rule: 4.7e-11
suited upcard, values of the bids: over a seat's bid decisions the profile's bid values sum to its value (max |difference| to the certificate 0.0e+00) and the best bid values to its best-response value (0.0e+00); forced-bid check at 40 hands of seat 1: max |difference| 1.1e-15; mean loss per decision in realdeck.py against the certificate's conditional gain: 2.1e-08 (the certificate has 8 decimals of a number divided by 0.2)
jester upcard, values of the bids: over a seat's bid decisions the profile's bid values sum to its value (max |difference| to the certificate 0.0e+00) and the best bid values to its best-response value (0.0e+00); forced-bid check at 40 hands of seat 1: max |difference| 4.6e-16; mean loss per decision in realdeck.py against the certificate's conditional gain: 4.4e-08 (the certificate has 8 decimals of a number divided by 0.1)
```

14. **At 60 cards.** Terminal evaluations, 50,000 random inputs (`leaftest`): `{"leaftest_trials":50000,"max_relative_difference":5.866e-15,"terms_per_card":1.169,"intervals_per_card":4.829,"result":"OK"}`.
    Certificates with the mask-based and with the fast evaluation: identical to the 8 printed decimals for both roots
    (`out/r60_r*_cert.json`, `out/r60_r*_cert_fast.json`). After the certificates were made the solver gained the F rows of
    `biddump` and the command `bidvalues`, and the binary was rebuilt each time. The final binary was checked against the stored
    certificates. `bidvalues` also repeats the mask-based values and best-response values: `out/r60_r*_bidvalues.json` equals the
    certificates to the 8 printed decimals, and its per-decision values add up to them.

```
root 0: rebuilt binary reproduces out/r60_r0_cert_fast.json byte for byte
root 14: rebuilt binary reproduces out/r60_r14_cert_fast.json byte for byte
```

15. **The final source still equals the original solver when no option is set**, and passes the self-test:

```
test_equiv.sh rerun with the final wz2.c: out/equiv_w11.txt is byte-identical to the file made before the follow-up changes
self-test, W11, all roots, WZ_FAST=0: SELFTEST OK (0 failures)
self-test, W11, all roots, WZ_FAST=1: SELFTEST OK (0 failures)
```

## 6. Reproduction

All commands run from `ext/scale/`. `rt.py` runs a command under `nice -n 10` and appends its CPU seconds, wall
seconds and peak memory to `cpu_ledger.csv`. That file is the record of what each step cost here, on two shared cores.
Strategy files are large and are not kept. Every step that needs one regenerates it under `tmp/` (for the real deck under
`$WIZ_TMP`, default `$HOME/wizard-scratch/real60`; before December 21, 2026 it was `/tmp/wizscale`).

```
# build (seconds)
python3 mkwz2.py                       # wz2.c from wz_orig.c
for d in "w11 3 3 1 1" "w16 3 4 2 2" "w20 4 4 2 2" "w24 4 5 2 2" "w28 4 6 2 2" "w32 4 7 2 2" \
         "w36 4 8 2 2" "w40 4 9 2 2" "w44 4 10 2 2" "d24 4 4 4 4"; do ./build.sh $d; done
CF="-O3 -march=native -I."             # the original solver, as in small/Makefile
gcc $CF -DWIZ_NS=3 -DWIZ_NR=3 -DWIZ_NW=1 -DWIZ_NJ=1 -DNP=3 -DR=2 wz_orig.c -o bin/orig_w11 -lm
gcc $CF -DWIZ_NS=3 -DWIZ_NR=4 -DWIZ_NW=2 -DWIZ_NJ=2 -DNP=3 -DR=2 wz_orig.c -o bin/orig_w16 -lm
gcc $CF -DWIZ_NS=4 -DWIZ_NR=4 -DWIZ_NW=2 -DWIZ_NJ=2 -DNP=3 -DR=2 wz_orig.c -o bin/orig_w20 -lm

sh reproduce.sh                        # every run of this report, in order; about 30 CPU-minutes and 2.6 GB, then the follow-up: 20 CPU-minutes, 4.0 GB
python3 sizes.py; python3 agg.py; python3 rules.py w16x 3 4 2 2 w20 4 4 2 2 w24 4 5 2 2 w28 4 6 2 2 d24 4 4 4 4
python3 pimc_table.py; python3 scaling.py; python3 ledger_table.py; python3 mkreport.py
```

`reproduce.sh` is the list of commands, one line per result, with the CPU seconds measured here in comments. A single
root is `./solve_root.sh NAME ROOT TARGET MAXITER EVALFROM EVALEVERY stats|nostats [--evalcur]`, for example
`./solve_root.sh w32 7 0.006 300 20 10 nostats` for the Wizard root of W32. Runs are deterministic: there is no random
number in any production run (`leaftest` uses a fixed seed).

CPU by step, from `cpu_ledger.csv`:

| step | runs | CPU-s | wall-s | peak RSS MB |
|---|---|---|---|---|
| original solver: w16 pimc | 2 | 9 | 9 | 197 |
| original solver: w16 pimcb | 2 | 20 | 20 | 327 |
| original solver: w20 pimc | 2 | 58 | 58 | 595 |
| original solver: w20 pimcb | 2 | 135 | 139 | 990 |
| tests, probes and abandoned runs | 14 | 416 | 730 | 504 |
| solve w16 | 5 | 88 | 95 | 81 |
| stats w16 | 5 | 1 | 1 | 46 |
| solve w20 | 5 | 240 | 538 | 286 |
| stats w20 | 7 | 4 | 10 | 140 |
| cert w20 | 3 | 1 | 2 | 109 |
| original solver: eval roots | 1 | 12 | 12 | 480 |
| cert w24 | 4 | 2 | 4 | 239 |
| stats w24 | 4 | 8 | 18 | 306 |
| solve w24 | 3 | 48 | 121 | 629 |
| solve w28 | 3 | 64 | 145 | 1208 |
| cert w28 | 3 | 3 | 6 | 461 |
| time w20 | 2 | 1 | 2 | 68 |
| time w24 | 2 | 2 | 5 | 149 |
| time w28 | 2 | 4 | 9 | 287 |
| time w32 | 2 | 8 | 18 | 504 |
| time w36 | 2 | 15 | 30 | 821 |
| time w40 | 2 | 25 | 51 | 1274 |
| cert w16s | 4 | 0 | 1 | 32 |
| stats w16s | 4 | 1 | 2 | 42 |
| solve w16s | 3 | 5 | 12 | 81 |
| solve w20p | 3 | 15 | 33 | 285 |
| cert w20p | 3 | 1 | 1 | 109 |
| solve w32 | 3 | 57 | 133 | 2110 |
| cert w32 | 3 | 5 | 11 | 810 |
| dump w20 | 3 | 4 | 7 | 90 |
| evalroots w20 | 3 | 1 | 3 | 109 |
| naive w20 | 4 | 124 | 270 | 1234 |
| solve d24 | 3 | 52 | 103 | 283 |
| cert d24 | 3 | 2 | 3 | 109 |
| stats d24 | 3 | 7 | 14 | 138 |
| pimcgen w24 | 2 | 72 | 148 | 197 |
| pimceval w24 | 4 | 2 | 4 | 62 |
| solve w28c | 1 | 11 | 21 | 307 |
| cert w28c | 1 | 1 | 1 | 117 |
| stats w28 | 3 | 18 | 37 | 579 |
| solve w36 | 3 | 74 | 148 | 2435 |
| cert w36 | 3 | 10 | 19 | 1329 |
| time w44 | 1 | 11 | 21 | 1886 |
| solve chk | 1 | 2 | 3 | 29 |
| cert chk | 1 | 0 | 0 | 13 |
| solve w24c | 2 | 8 | 17 | 159 |
| cert w24c | 2 | 1 | 1 | 62 |
| solve w20c | 2 | 5 | 10 | 74 |
| cert w20c | 2 | 0 | 1 | 29 |
| solve w16c | 2 | 1 | 2 | 28 |
| cert w16c | 2 | 0 | 0 | 13 |
| solve w16x | 3 | 16 | 31 | 81 |
| cert w16x | 3 | 0 | 0 | 32 |
| stats w16x | 3 | 1 | 1 | 42 |
| rules py | 1 | 9 | 19 | 802 |
| **total in the ledger** | | **1679** | | |

The ledger total is below the true total by about 40 CPU-s of early timing and profiling runs made before the ledger
existed. It includes the abandoned and exploratory runs. The first phase used about 29 CPU-minutes of its 50.

**Follow-up (Section 3.8).** One process at a time; the real-deck steps under `ulimit -v 5800000` and `nice -n 5`.

```
./build.sh r60 4 13 4 4                    # the real deck; ./build.sh d24 4 4 4 4 and ./build.sh w20 4 4 2 2 as above
sh queues/f1.sh; sh queues/f2.sh           # D24 again (deterministic) and brute force on its three upcard classes; 310 CPU-s
sh validate_followup.sh                    # two-table options on W20; 15 s
sh validate_realdeck_method.sh             # realdeck.py, hitprob and bidvalues against deal enumeration and the certificate on W20; 40 s
bin/r60 leaftest 50000 > out/leaftest_r60.txt
./real_time.sh 0 3                         # timing run, suited root; 18 CPU-s, 3.7 GB
./real_root.sh 0 0.003 100 10              # suited root: stops at conditional NashConv <= 0.003; 202 CPU-s, 4.0 GB
./real_cert.sh 0                           # mask-based certificate, fast certificate, hit probabilities, bid dump, bid values; 115 CPU-s, 2.2 GB
./real_root.sh 14 0.005 100 10             # Jester root; 291 CPU-s
./real_cert.sh 14                          # 115 CPU-s
python3 realdeck.py r60 4 13 4 4           # tables of Section 3.8; 4 s
sh final_check.sh                          # final source against the original solver on W11; 30 s
rm -f "${WIZ_TMP:-$HOME/wizard-scratch/real60}"/r60_r0.* "${WIZ_TMP:-$HOME/wizard-scratch/real60}"/r60_r14.*   # the two strategy files, 1.84 GB each
```

CPU of the follow-up, from the part of `cpu_ledger.csv` after its marker line:

| step of the follow-up | runs | CPU-s | wall-s | peak RSS, MB of 2^20 bytes |
|---|---|---|---|---|
| D24 again: solve, certificate and dump of its three roots | 9 | 57 | 64 | 283 |
| D24: brute force on a suited, a Jester and a Wizard upcard | 3 | 254 | 287 | 1234 |
| real deck, suited root: timing run, 3 iterations | 1 | 18 | 18 | 3516 |
| W20: checks of the two-table options, of realdeck.py, hitprob and bidvalues | 41 | 76 | 89 | 74 |
| real deck, suited root: solve (40 iterations, 4 evaluations) | 1 | 202 | 210 | 3832 |
| real deck, suited root: certificate, mask-based evaluation | 1 | 34 | 36 | 2076 |
| real deck, suited root: certificate with the fast evaluation (three times: once, and after each rebuild) | 3 | 25 | 25 | 2076 |
| real deck, suited root: hit probabilities | 1 | 33 | 34 | 1762 |
| real deck, suited root: bid dump (twice) | 2 | 2 | 2 | 1761 |
| real deck, Jester root: solve (60 iterations, 6 evaluations) | 1 | 291 | 333 | 3835 |
| real deck, Jester root: certificate, mask-based evaluation | 1 | 35 | 35 | 2073 |
| real deck, Jester root: certificate with the fast evaluation (three times) | 3 | 24 | 25 | 2073 |
| real deck, Jester root: hit probabilities | 1 | 35 | 35 | 1762 |
| real deck, Jester root: bid dump (twice) | 2 | 2 | 2 | 1761 |
| real deck: bid tables and rules (realdeck.py) | 4 | 14 | 15 | 90 |
| final source against the original solver on W11, and self-test (twice) | 6 | 46 | 47 | 119 |
| not measured, estimate: compiles, leaftest at 60 cards, small scripts | 1 | 100 | 100 | - |
| real deck, suited root: value of every bid at every bid decision | 1 | 35 | 36 | 2077 |
| real deck, Jester root: value of every bid at every bid decision | 1 | 36 | 37 | 2073 |
| **total of the follow-up** (of which real-deck processes: 772) | | **1319** (22.0 CPU-minutes) | | |

## 7. Files

| file | content |
|---|---|
| `wz_orig.c`, `wizard.h`, `naive.c` | byte-identical copies of `small/wz.c`, `shared/wizard.h`, `small/naive.c` |
| `mkwz2.py`, `wz2.c` | the patch script and the solver it generates |
| `naive_sub.c`, `relabel_csv.py`, `naive_check.sh`, `naive_compare.py` | independent brute-force check per upcard |
| `solve_root.sh`, `pimc_root.sh`, `rt.py`, `build.sh`, `reproduce.sh` | run scripts |
| `queues/q*.sh` | the job queues as they were actually launched, kept as a record (paths made relative). Several were stopped by hand and replaced; `cpu_ledger.csv` shows what ran |
| `test_equiv.sh`, `validate_misc.sh` | validation runs |
| `sizes.py`, `agg.py`, `rules.py`, `pimc_table.py`, `scaling.py`, `ledger_table.py` | analysis: sizes, deck totals, rules, open-hand search, scaling and extrapolation, CPU by step |
| `mkreport.py`, `report_blocks.py`, `report_template.txt` | assemble this report; the quoted numbers are read from the result files |
| `runs/` | per-root logs (`*.log.csv`: every evaluation) and results (`*.result.json`); `runs/nosnap/` original arithmetic; `runs/tie_noise_experiments/` the stalled and exploratory runs |
| `out/` | certificates (`*_cert.json`), statistics, tables, `summary.json`, `scaling.json`, `pimc.json`, validation outputs |
| `logs/`, `cpu_ledger.csv` | solver output and the CPU record |
| `real_time.sh`, `real_root.sh`, `real_cert.sh` | follow-up: timing run, solve and certificate of one real-deck root, each under `ulimit -v 5800000` |
| `realdeck.py`, `realdeck_check.py`, `validate_realdeck_method.sh` | follow-up: bid tables and rules from a `biddump` file without deal enumeration; their check on W20 |
| `naive_check2.sh`, `naive_compare2.py`, `queues/f1.sh`, `queues/f2.sh`, `validate_followup.sh` | follow-up: brute force on D24, check of the two-table options |
| `out/r60_r0_cert.json`, `out/r60_r14_cert.json` | real deck: certificates of the suited root (0) and the Jester root (14), mask-based evaluation; `*_cert_fast.json` the same with the fast evaluation; `*_hit.json` hit probabilities |
| `out/r60_r0_bids.csv.gz`, `out/r60_r14_bids.csv.gz` | real deck: the bidding strategy of every seat, the leader's first-trick choice, seat 2's choice after a Wizard lead |
| `out/r60_seat1_bids_suited.csv`, `out/r60_seat1_bids_jester.csv` | real deck: seat 1's bid for every two-card hand, with the expected score of each bid |
| `out/r60_seat2_bids_*.csv.gz`, `out/r60_seat3_bids_*.csv.gz` | real deck: the same for seats 2 and 3, one row per hand and history of earlier bids that occurs |
| `out/r60_r0_bidvalues.csv.gz`, `out/r60_r14_bidvalues.csv.gz`, `out/r60_bid_values.md` | real deck: value of every bid at every bid decision of every seat (counterfactual values; `realdeck.py` turns them into points), and their summary |
| `out/r60_bids.json`, `out/r60_bids.md`, `out/r60_bids_conditional.md`, `out/r60_seat1_by_rank_*.csv` | real deck: class summaries, conditional tables for seats 2 and 3, rules |
