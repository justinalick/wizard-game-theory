> Written by the small-games agent of the second round on December 14, 2026 and handed back as text; the coordinator saved it here unchanged apart from this note.

# Small Wizards round by round, and what hand size three adds

Three players, round objective. All numbers are points per round unless stated. NashConv is the sum over the three seats of the exact best-response gain. Seat 1 bids first and leads. Seat 3 is the dealer.

Labels used below:
- **exact**: full enumeration, no numerical search (round 1, exploitability of fixed strategies).
- **certified**: a profile found numerically, with its exact best-response gain from a full traversal.
- **sampled**: none. Nothing here is sampled.

All arithmetic is double precision, not rational.

## 1. Results in brief

1. M9 has a certified profile in every round. NashConv: 0 (round 1), 0.00020 (round 2), 0.00101 (round 3). The sum over the game is 0.0012 points.
2. M12 has certified profiles in rounds 1 and 2 only (0 and 0.000014). Rounds 3 and 4 are not solved.
3. Regret minimization did not converge on M9 round 3 (Section 5.2).
4. Different runs reach different near-equilibria in every round with card play (Section 5.3).
5. Plain open-hand search does not become more exploitable from hand size 2 to 3 on these decks. The bid-weighted version does (Section 7).

## 2. Games and sizes

| name | deck | cards | status |
|---|---|---|---|
| M9 | 3 suits x 2 ranks, 2 Wizards, 1 Jester | 9 | rounds 1 to 3 certified |
| M12 | 3 suits x 3 ranks, 2 Wizards, 1 Jester | 12 | rounds 1 and 2 certified; 3 and 4 not solved |
| M15 | 3 suits x 4 ranks, 2 Wizards, 1 Jester | 15 | not attempted |
| W11 | 3 suits x 3 ranks, 1 Wizard, 1 Jester | 11 | round 2, validation only |
| D10 | 2 suits x 4 ranks, 1 Wizard, 1 Jester | 10 | added here; simple strategies at hand sizes 1 to 3 |

The last round of M9 (round 3) and of M12 (round 4) deals every card and has no trump. The two Wizards are indistinguishable.

| game, round | hand size | deals x trump branches | public nodes | information-set rows |
|---|---|---|---|---|
| M9 round 1 | 1 | 2,016 | 43 | 344 |
| M9 round 2 | 2 | 15,120 | 9,475 | 152,548 |
| M9 round 3 (last) | 3 | 1,680 | 676,821 | 4,899,172 |
| M12 round 1 | 1 | 6,930 | 50 | 550 |
| M12 round 2 | 2 | 291,060 | 20,990 | 778,718 |
| M12 round 3 | 3 | 646,800 | not built | at most 464 million (formula) |
| M12 round 4 (last) | 4 | 34,650 | not built | at most 21.7 billion (formula) |
| W11 round 2 | 2 | 132,300 | 19,181 | 556,965 |
| D10 round 2 | 2 | 52,920 | 15,590 | 343,512 |
| D10 round 3 | 3 | 11,760 | 6,655,508 | 47,990,160 |

- Measured rows are in `out/sizes.jsonl`. Deals are physical deals for one suit of suited turn-ups, with each named suit after a Wizard turn-up counted separately.
- Rows include some hands that the follow-suit record already excludes.
- The two M12 bounds are counting formulas: card sequences times hands, without legality or Wizard merging. They were not measured.
- Terminal histories of the full physical game, counted by the brute force: 6,040,008 (M9 round 2), 14,312,448 (M9 round 3), 115,514,424 (M12 round 2).

## 3. Method

**Solver (`mz.c`).** A new program. It handles any hand size and the last round.
- It walks the public tree: turned-up class, optional trump naming, three bids, then cards in play order. Each player's possible hands are a list with reach probabilities. The recursion returns, for every hand of one player, the sum over the others' hands of deal probability times their reach times his payoff.
- The last trick is forced and is evaluated at the node before it.
- A suited turn-up is represented by suit 0 with weight (suits)/(deck size). The profile is extended to the other suits by relabelling.
- Hands with zero reach are dropped and unreachable branches skipped. This makes best responses against nearly pure strategies cheap. It is what allowed exact results for the heuristic at hand sizes 3 and 4 on 12 cards.
- Search: counterfactual regret minimization, alternating updates, regret matching. Variants: linear CFR (regrets and average weighted by iteration t), the same with the average weighted by t squared ("quadratic averaging"), and with t to the fourth power.
- The average strategy is updated in a separate pass that follows only the player's own reach, so pruning does not bias it.
- Starts: all regrets zero, or regrets drawn uniformly from [0, 0.02] with a fixed seed.
- The reported profile is the average strategy after purification: probabilities below a threshold (0.001, 0.01 or 0.05) are set to zero and the rest renormalized. The threshold with the lowest NashConv is kept.
- Later runs also save the average at every checkpoint and report the best one. The first eight runs report the last one; `MZ_LAST=1` reproduces them.
- Every NashConv is the exact best-response gain of exactly the profile described.

**Simple strategies.**
- *Uniform random*: every legal action equally likely.
- *Static heuristic*: each card has a fixed value, its chance of winning a trick with two other random cards. The bid maximizes expected score as if cards won independently. Play is target-seeking: lead the strongest card when tricks are needed, else the weakest; follow with the cheapest winning card when tricks are needed, else the strongest losing card. At hand size 2 this is MYOPIC-H of `small/wz.c`.
- *Open-hand search* ('pimc'): every deal consistent with the hand and the legality of past plays is solved as an open-hand game in which each player maximizes his own score. The action with the highest total is played. Deals have equal weight. Same definition as `small/wz.c`.
- *Bid-weighted open-hand search* ('pimcb'): each deal is weighted by the probability of the others' bids under plain open-hand search.

**Brute force (`naive.c`).** Written separately with its own trick, legality and score rules. No suit symmetry, no hand lists, no tables. It enumerates every physical turned-up card, deal and history. Its best response recurses over the best responder's information sets.

## 4. Validation

| check | result |
|---|---|
| (a) values against brute force, M9 round 2 | 20 random profiles plus 6 sparse ones, largest difference 1.0e-12 |
| (a) values, M9 round 3 | 20 random profiles plus 4 sparse ones, largest difference 2.0e-12 |
| (b) best-response values, M9 round 2 | 5 random plus 6 sparse profiles, 3 seats each, no difference at 12 decimals |
| (b) best-response values, M9 round 3 | 2 random plus 4 sparse profiles, no difference at 12 decimals |
| (a), (b) on M12 round 2 | 1 profile, values equal at 12 decimals, best responses within 1.0e-12 |
| (c) round 1 against the closed form, M9 | 12 class-and-seat values, largest difference 4.3e-11; 261 information sets, nearest posterior 0.026 from 3/7 |
| (c) round 1, M12 | 15 values, largest difference 4.3e-11; 431 information sets, nearest posterior 0.0089 from 3/7 |
| (d) W11 hand size 2 | **not met**: NashConv 0.0037 (quadratic averaging) and 0.0044 (linear), not below 0.001 |
| (e) trick rule against `shared/wizard.h` | 1,000,000 random tricks on each of M9 and M12, 9.5 million legality checks, 0 mismatches |

Notes.
- Random profiles are defined by a hash of the information set, implemented separately in both programs. Sparse profiles set about half of the actions to probability zero. They exercise the pruning.
- (c): after a Wizard turn-up the closed form takes the dealer's naming rule from the solver and derives the bids from the posteriors. Script `r1_closed.py`, with its own trick rule.
- (d): my seat values are 18.15 / 20.71 / 23.83 against 18.20 / 20.57 / 23.75. This is a plausibility check only. The reference project's own eight runs range from 0.0004 to 0.0089 in NashConv and over 18.03 to 18.29, 20.49 to 20.70, 23.75 to 23.86 in value.
- Extra check: the exact NashConv of all four simple strategies on W11 round 2 equals `small/REPORT.md`: 54.2010, 18.6590, 5.3502, 1.3896 against 54.20, 18.66, 5.35, 1.39.
- Extra check: 3 random profiles on D10 round 2 agree with the brute force in value.
- Reproducibility: `out/m9r2_B.json` was regenerated with the final binary and matched exactly.
- Not checked by brute force: the solved profiles themselves, D10 round 3, M12 rounds 3 and 4.

## 5. M9: every round

### 5.1 Certificates

| round | run | iterations | threshold | NashConv | gain seat 1 / 2 / 3 | value seat 1 / 2 / 3 |
|---|---|---|---|---|---|---|
| 1 (exact) | A, B, C | 20,000 | 0.001 | 0 | 0 / 0 / 0 | 18.0093 / 19.7354 / 21.0317 |
| 2 | A | 800 | 0.01 | 0.000197 | 0.000056 / 0.000032 / 0.000109 | 19.5802 / 22.4238 / 26.7826 |
| 2 | B | 800 | 0.001 | 0.000334 | 0.000091 / 0.000066 / 0.000177 | 19.5808 / 22.4243 / 26.7829 |
| 2 | C | 800 | 0.05 | 0.000583 | 0.000133 / 0.000071 / 0.000379 | 19.9148 / 22.5702 / 26.7117 |
| 3 (last) | A | 100 of 154 | 0.05 | 0.001012 | 0.000344 / 0.000374 / 0.000295 | 29.8922 / 29.1403 / 28.3835 |
| 3 (last) | B | 161 | 0.05 | 0.006208 | 0.000715 / 0.001818 / 0.003675 | 29.3590 / 28.4793 / 28.3181 |
| 3 (last) | C | 125 of 156 | 0.001 | 0.005473 | 0.001524 / 0.001577 / 0.002371 | 29.1768 / 28.5983 / 28.4248 |
| 3 (last) | X1 | 659 | 0.05 | 0.034111 | 0.0115 / 0.0172 / 0.0055 | 29.7735 / 29.0689 / 28.2458 |
| 3 (last) | X2 | 217 | 0.01 | 0.008321 | 0.0016 / 0.0066 / 0.0001 | 29.7887 / 29.1626 / 28.3523 |
| 3 (last) | X3 | 145 | 0.05 | 0.031736 | 0.0058 / 0.0088 / 0.0171 | 29.3460 / 28.4700 / 28.3048 |

- Rounds 1 and 2: A = linear CFR, uniform start; B = quadratic averaging, uniform start; C = linear CFR, random start (seed 2).
- Round 3: A = quadratic averaging, uniform start, best of checkpoints every 20 iterations (`out/m9r3_F.json`). B = the same from a random start, seed 2 (`m9r3_D`). C = weight t to the fourth, random start, seed 3 (`m9r3_E`).
- X1, X2, X3 are earlier runs: linear uniform, quadratic uniform, linear random (`m9r3_A`, `_B`, `_C`).
- Round 3 run A without purification has NashConv 0.00383.

### 5.2 Regret minimization does not converge in round 3

Linear CFR from the uniform start gave NashConv 0.023, 0.018, 0.0094, 0.0046, 0.023, 0.033 and 0.035 at iterations 100, 200, 300, 400, 500, 600 and 659. Quadratic averaging gave 0.0038 at iteration 100, 0.0115 at 120, 0.0158 at 140 and 0.011 at 200. The seat values moved at the same time, from 29.89 to 29.78 for seat 1. The iterates leave one near-equilibrium for another, and the average then mixes the two. The 0.00101 certificate is the checkpoint at iteration 100, purified at 0.05. It is a certificate of that profile, not evidence of convergence.

### 5.3 Structure and multiplicity

| round | all three make bid | bids sum below / equal / above tricks | made bid, seat 1 / 2 / 3 | bid distribution seat 1 | seat 2 | seat 3 |
|---|---|---|---|---|---|---|
| 1 | 67.7% | 15.2% / 67.7% / 17.1% | 83.5% / 90.9% / 93.3% | .633 / .367 | .701 / .299 | .647 / .353 |
| 2 | 72.9% | 12.6% / 74.8% / 12.6% | 82.1% / 91.2% / 97.6% | .401 / .544 / .055 | .485 / .448 / .067 | .350 / .533 / .117 |
| 3 | 94.5% | 1.0% / 95.9% / 3.1% | 96.7% / 97.3% / 99.1% | .381 / .179 / .369 / .071 | .376 / .298 / .259 / .067 | .390 / .405 / .149 / .056 |

Mixed play, run A. A decision is mixed when no action has probability 0.999 or more. Shares are weighted by the probability that the decision arises, among decisions with at least two legal actions.

| round | mixed bids and namings, seat 1 / 2 / 3 | mixed plays | mixed plays where the cards differ in value | plays where all legal cards have the same value |
|---|---|---|---|---|
| 1 | 0 / 0 / 4.55% | none | none | none |
| 2 | 0.20 / 0.04 / 2.80% | 16.4 / 30.9 / 47.5% | 0.1 / 0.0 / 0.0% | 42.1 / 56.2 / 53.5% |
| 3 | 0 / 1.07 / 0.63% | 34.3 / 45.9 / 54.5% | 10.2 / 12.7 / 8.2% | 34.7 / 43.4 / 54.0% |

"Differ in value" means the mover's expected score differs by more than 1e-9 between legal cards. Most mixing at hand size 2 is at decisions that do not change the mover's own expected score.

Multiplicity (ranges across the three runs A, B, C):

| game, round | NashConv A / B / C | value range seat 1 / 2 / 3 | all three make bid A / B / C |
|---|---|---|---|
| M9 round 1 | 0 / 0 / 0 | 0 / 0 / 0 | 67.7% in all |
| M9 round 2 | 0.000197 / 0.000334 / 0.000583 | 0.335 / 0.146 / 0.071 | 72.9 / 72.9 / 74.1% |
| M9 round 3 | 0.001012 / 0.006208 / 0.005473 | 0.715 / 0.661 / 0.107 | 94.5 / 90.1 / 90.1% |
| M12 round 1 | 0 / 0 / 0 | 0.016 / 0.022 / 0.005 | 64.9 / 64.9 / 65.0% |
| M12 round 2 | 0.000014 / 0.000026 / 0.001719 | 0.241 / 0.020 / 0.064 | 65.7 / 65.7 / 66.3% |

- The value range is about 570 times the largest certificate error in M9 round 2, 140 times in M12 round 2 and 115 times in M9 round 3.
- This is numerical evidence, not proof: an approximate equilibrium need not lie near an exact one.
- M12 round 1 is exact: run C differs from A and B only after a Wizard turn-up (seat 1 gets 19.3535 there instead of 19.2559), with NashConv 0 in both. This matches paper Section 5.3.

### 5.4 The complete game by starting position

Expected total over rounds 1 to 3. Profile A uses run A of each round, and so on.

| starting position | seats in rounds 1, 2, 3 | profile A | profile B | profile C | range | largest spread over all 27 combinations |
|---|---|---|---|---|---|---|
| deals round 1 | 3, 2, 1 | 73.3477 | 72.8150 | 72.7787 | 0.569 | 0.862 |
| left of the first dealer | 1, 3, 2 | 73.9321 | 73.2715 | 73.3192 | 0.661 | 0.732 |
| right of the first dealer | 2, 1, 3 | 67.6992 | 67.6344 | 68.0750 | 0.441 | 0.441 |

Sum of NashConv over the three rounds: 0.00121 (A), 0.00654 (B), 0.00606 (C). The player to the right of the first dealer scores about 6 points less. He is first bidder in round 2 and dealer in the last round, the two weakest seats of those rounds.

## 6. M12

| round | run | iterations | NashConv | gain seat 1 / 2 / 3 | value seat 1 / 2 / 3 |
|---|---|---|---|---|---|
| 1 (exact) | A, B | 20,000 | 0 | 0 / 0 / 0 | 16.8507 / 19.3269 / 20.5960 |
| 1 (exact) | C | 20,000 | 0 | 0 / 0 / 0 | 16.8670 / 19.3493 / 20.6010 |
| 2 | A | 1,295 | 0.000014 | 0.000001 / 0.000003 / 0.000009 | 18.6454 / 21.2535 / 24.7703 |
| 2 | B | 584 | 0.000026 | 0.000005 / 0.000003 / 0.000018 | 18.6454 / 21.2535 / 24.7702 |
| 2 | C | 483 | 0.001719 | 0.000292 / 0.000763 / 0.000664 | 18.4040 / 21.2736 / 24.8338 |

- Round 2 structure (run A): all three make their bid in 65.7% of deals. Bids sum below, equal to or above the tricks in 14.0%, 70.7% and 15.2%. Hit rates 79.3%, 87.0%, 94.0%.
- Rounds 1 and 2 by starting position (not the complete game): 41.85, 41.62 and 37.97 for the first dealer, the player to his left and the player to his right. Range across runs up to 0.22.
- **Rounds 3 and 4 are not solved.** The storage needed exceeds the 7 GB machine. A solver that stores only reached information sets was not written.
- The only certified profile there is the static heuristic: NashConv 32.87 in round 3 and 77.84 in round 4.

## 7. Exact exploitability of simple strategies

All three seats use the strategy. Every number is exact. NashConv by hand size:

| deck | strategy | hand size 1 | hand size 2 | hand size 3 | hand size 4 |
|---|---|---|---|---|---|
| M9 | uniform random | 34.13 | 60.49 | 85.22 (last round) | |
| M9 | static heuristic | 3.72 | 15.43 | 59.32 (last round) | |
| M9 | open-hand search | 4.70 | 9.55 | 8.95 (last round) | |
| M9 | bid-weighted open-hand | 0.70 | 2.69 | 5.21 (last round) | |
| M12 | uniform random | 32.83 | 55.20 | not finished | not run |
| M12 | static heuristic | 3.38 | 16.67 | 32.87 | 77.84 (last round) |
| M12 | open-hand search | 4.07 | 9.04 | not run | not run |
| M12 | bid-weighted open-hand | 0.53 | 2.24 | not run | not run |
| D10 | uniform random | 33.42 | 57.41 | 89.95 | |
| D10 | static heuristic | 5.16 | 13.77 | 35.70 | |
| D10 | open-hand search | 5.09 | 6.81 | 5.56 | |
| D10 | bid-weighted open-hand | 0.27 | 1.41 | 3.06 | |

Hand sizes 3 and 4 by seat:

| game, round | strategy | NashConv | gain seat 1 / 2 / 3 | own value seat 1 / 2 / 3 | gain from bid-only deviations |
|---|---|---|---|---|---|
| M9 round 3 (last) | uniform random | 85.22 | 26.53 / 28.01 / 30.68 | -4.05 / -4.69 / -5.20 | 19.13 / 19.04 / 19.95 |
| M9 round 3 (last) | static heuristic | 59.32 | 11.57 / 22.60 / 25.16 | 16.23 / 7.07 / 4.49 | 7.18 / 15.98 / 22.90 |
| M9 round 3 (last) | open-hand search | 8.95 | 3.76 / 3.31 / 1.89 | 24.54 / 24.30 / 27.83 | 2.12 / 1.69 / 1.71 |
| M9 round 3 (last) | bid-weighted open-hand | 5.21 | 3.16 / 1.14 / 0.91 | 26.23 / 27.79 / 29.08 | 1.67 / 0.67 / 0.60 |
| M9 round 3 (last) | certified profile A | 0.0010 | 0.0003 / 0.0004 / 0.0003 | 29.89 / 29.14 / 28.38 | |
| D10 round 3 | uniform random | 89.95 | 29.46 / 29.63 / 30.86 | -4.33 / -4.31 / -4.32 | not run |
| D10 round 3 | static heuristic | 35.70 | 11.32 / 11.47 / 12.91 | 16.14 / 16.69 / 16.56 | 7.04 / 8.18 / 10.43 |
| D10 round 3 | open-hand search | 5.56 | 1.62 / 1.64 / 2.29 | 24.69 / 25.39 / 27.45 | 0.65 / 0.83 / 1.79 |
| D10 round 3 | bid-weighted open-hand | 3.06 | 1.32 / 0.96 / 0.78 | 25.95 / 26.97 / 28.75 | 0.53 / 0.65 / 0.57 |
| M12 round 3 | static heuristic | 32.87 | 11.33 / 9.30 / 12.24 | 13.28 / 15.14 / 15.93 | 4.42 / 4.62 / 8.20 |
| M12 round 4 (last) | static heuristic | 77.84 | 23.91 / 26.11 / 27.82 | 7.43 / 6.23 / 4.58 | 13.40 / 15.63 / 20.95 |

Hand size 2 for comparison: open-hand search gains by seat are 2.49 / 2.40 / 4.66 on M9, 2.56 / 2.00 / 4.49 on M12 and 1.15 / 1.36 / 4.30 on D10. Rows for every game, round and strategy are in `out/tables.txt`.

**Does the weakness of open-hand search grow with hand size?**
- From 1 to 2 it grows: 4.70 to 9.55 (M9), 4.07 to 9.04 (M12), 5.09 to 6.81 (D10).
- From 2 to 3 the plain version does not grow: 9.55 to 8.95 (M9) and 6.81 to 5.56 (D10). The largest single-seat gain falls from 4.66 to 3.76 and from 4.30 to 2.29.
- The bid-weighted version keeps growing: 0.70, 2.69, 5.21 on M9 and 0.27, 1.41, 3.06 on D10. Weighting by the bids removes 85%, 72% and 42% of the exploitability on M9, and 95%, 79% and 45% on D10.
- Card play matters more at hand size 3. Bid-only deviations recover 88% of the gain against plain open-hand search on D10 at hand size 2 and 59% at hand size 3. On M9 the figures are 67% and 62%.
- Caveat: at hand size 3 every card of M9 is dealt, and every card of D10 is dealt or turned up. Hidden information is at its minimum there. M12 round 3, with two unseen cards, could not be computed. These results do not settle the question for larger decks.

## 8. What is new at hand size three

All figures are for M9 round 3, the last round with no trump, profile A unless stated. No equilibrium was computed at hand size 3 with a turned-up card, and none at hand size 4.

1. **The round is close to a coordination game.** The bids sum to the three tricks in 95.9% of deals and all three players make their bid in 94.5%. In round 2 the figures are 74.8% and 72.9%.
2. **The seat order reverses.** The first bidder has the highest value (29.89) and the dealer the lowest (28.38). In rounds 1 and 2 the dealer is highest. This holds in all six round-3 runs.
3. **A Wizard is held back more often.** A leader who needs tricks and holds a Wizard beside another card leads the Wizard 73% of the time at hand size 2 (M9; 74% on M12). At hand size 3 he leads it 49% of the time at trick 1 and 67% at trick 2. Profile B gives 42% and 68%. A player who is not leading plays the Wizard 42% of the time at hand size 2, and 52% and 62% at tricks 1 and 2 of hand size 3.
4. **When to take a needed trick is a real choice, and it depends on the profile.** The decision: last to play, able to win or lose, needing some but not all remaining tricks. It arises with probability 0.31 per round at trick 1 and 0.07 at trick 2. In profile A he takes trick 1 71% of the time and trick 2 only 28%. In profile B the figures are 40% and 61%. A player who needs every remaining trick takes it (100% and 98.5%). One who needs none never does.
5. **Mixing appears in card play.** At hand size 2, mixed plays where the cards differ in value are 0.1% of play decisions or less. At hand size 3 they are 10.2%, 12.7% and 8.2% by seat. With a certificate of 0.001 and a method that did not converge, part of this may be numerical residue.
6. **Many plays do not matter to the mover.** All legal cards have the same expected score for the mover at 35% to 54% of play decisions at hand size 3 (42% to 56% at hand size 2). These are the decisions where a card can only help or hurt someone else.

Play patterns come from `out/*.json` fields `lead_wizard_need_pos`, `follow_wizard_need_pos`, `last_take_need_*`.

## 9. Reproduction

Run from `ext/mini/`. Everything is seeded. Results go to `out/`, logs to `logs/`.

| command | what it does | CPU |
|---|---|---|
| `sh build.sh` | builds 21 binaries into `bin/` | about 1 min |
| `sh run_all.sh valid` then `python3 check_valid.py` | validation (a), (b), (e) | about 3.5 min |
| `sh run_all.sh s9` | M9 rounds 1 to 3, runs A, B, C (round 3: X1, X2, X3) | 8.6 min |
| `sh run_all.sh s12` | M12 rounds 1 and 2 | 3.5 min |
| `sh run_all.sh w11` | W11 round 2, linear CFR | 1.0 min |
| `sh run_all.sh base` | four simple strategies on M9, M12 rounds 1 and 2, W11 round 2 | 0.7 min |
| `sh run_all.sh large` | static heuristic on M12 rounds 3 and 4 | 1.6 min |
| `sh run_extra.sh valid2` | sparse-profile validation, then W11 with quadratic averaging | about 2.5 min |
| `sh run_extra.sh m9f` | M9 round 3 main run | 1.3 min |
| `sh run_extra.sh d10` | D10 rounds 1 to 3, simple strategies, 3 brute-force checks | 1.5 min |
| `sh run_extra.sh sizes` | size table | 3 s |
| `sh run_extra.sh m9more` | M9 round 3 runs B and C | 3.9 min |
| `python3 r1_closed.py 3 2 2 1 out/m9r1_A.json out/m9r1_A.name` | check (c) on M9; use `3 3 2 1` and `m12r1_A` for M12 | seconds |
| `./bin/m12r2 hash 1; ./bin/naive_m12r2 eval 1; ./bin/naive_m12r2 br 1` | brute-force check on M12 round 2 | 1.7 min |
| `python3 make_tables.py; python3 cpu_total.py` | `out/tables.txt`, `out/summary.json`, CPU totals | seconds |

- Runs originally stopped by a CPU cap are written in the scripts with the iteration count they reached, so they are deterministic.
- Recorded CPU is 29.2 minutes (`out/cpu_total.txt`). About 5 more minutes were not recorded: validation runs of `mz.c`, tests, builds and one stopped job. The total is about 34 of the 50 allowed.
- Strategy tables are not saved. M9 round 3 alone is 80 MB. Each profile is regenerated by its command.

## 10. Not done or not verified

1. **M12 rounds 3 and 4 have no near-equilibrium.** M12 is therefore not solved as a complete game.
2. **M15 was not attempted.**
3. **Validation (d) was not met.** W11 hand size 2 reached 0.0037, not below 0.001.
4. **M9 round 3 reached 0.00101, not 0.001 or below.** The other two round-3 runs are at 0.0055 and 0.0062. The method does not converge there.
5. **No equilibrium at hand size 3 with a turned-up card, and none at hand size 4.** Section 8 describes one last round on nine cards.
6. **Open-hand search was not computed on M12 round 3 or at hand size 4.** Uniform random was not computed at hand size 4. On M12 round 3 it was started and stopped by hand after 68 CPU-seconds without a result.
7. **Signalling by card choice was not measured.** Item 6 of Section 8 only bounds where it could occur.
8. **The solved profiles were not re-evaluated by the brute force.** It checked random profiles through the same code. M12 round 2 has one such check. D10 round 3 and M12 rounds 3 and 4 have none.
9. **"Exact" means double precision.** Round 1 shows NashConv 0 and matches the closed form to 4e-11. No rational arithmetic was used.
10. **Play patterns are not robust across profiles.** Item 4 of Section 8 shows one that reverses. The mixing shares depend on the 0.999 and 1e-9 thresholds.
11. **Purification changes the profile.** Run A of M9 round 3 drops every action below 5%. The certificate is for the purified profile.
12. **Only one reproduction was re-run** with the final binary (`out/m9r2_B.json`, identical).
13. **D10 is not one of the requested games.** It was added so that hand size 3 with a turned-up card had at least exact exploitability figures.
14. **`REPORT.md` was not written by the agent.** Its file tool does not write report files. The text was returned to the coordinator, who saved it.

Files: `mz.c`, `naive.c`, `wizard.h` (copy of `shared/wizard.h`), `build.sh`, `run_all.sh`, `run_extra.sh`, `r1_closed.py`, `check_valid.py`, `make_tables.py`, `cpu_total.py`, `out/` (68 files), `logs/` (30 files), `bin/`. The directory is 2.2 MB. No file outside `ext/mini/` was touched and no git command that writes was run.
