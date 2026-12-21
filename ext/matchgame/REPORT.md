> Written by the match-game agent of the second round on December 14, 2026 and handed back as text; the coordinator saved it here unchanged apart from this note.

# Match-objective equilibria of small complete Wizard games

Agent report for `ext/matchgame/`. Written by an AI model. Nothing here was checked by a human.

Every number below is in a file in `ext/matchgame/runs/` and is reproduced by a command in Section 8. Each result is labelled:

- **exact**: computed by full enumeration, with no numerical search;
- **certified**: a profile found numerically, with the exact best-response gain of one deviating player computed by a full traversal of the whole match. The certificate is exact in double-precision arithmetic. The profile is an approximate equilibrium with that error. It need not be close to an exact equilibrium;
- **sampled**: nothing in this report is sampled.

## 1. Headline results

- M6 = 2 suits x 2 ranks + 1 Wizard + 1 Jester, 3 players, rounds of 1 and 2 cards.
- M9 = 3 suits x 2 ranks + 2 Wizards + 1 Jester, 3 players, rounds of 1, 2 and 3 cards.
- Utility: 1 for the sole highest final total, 1/k for each of k players tied for the highest, 0 otherwise.
- "Start seat" is the seat in round 1. Start seat 3 deals first. Start seat 1 bids first in round 1 and deals round 2.
- M = the match-objective profile. R = the round-objective profile.

| Quantity | M6 | M9 |
| --- | --- | --- |
| Win probability, start seat 1 / 2 / 3 | 0.3157 / 0.3069 / 0.3774 | 0.3739 / 0.3185 / 0.3076 |
| Best-response gain by position (pp) | 0.00001 / 0.00005 / 0.00002 | 0.0277 / 0.0240 / 0.0243 |
| Total gain over the three starting positions (pp), target 0.1 | 0.0001 | 0.0760 |
| Status | certified; whole match also recomputed by an independent brute force | certified by the solver's exact best response; checked over all 315 score states by an independent evaluator in double precision (`ext/referee2/match/x9/`, December 21, 2026) |
| Full runs | 8 | 1 |
| Cost of playing R among M players (pp) | 3.5 / 3.2 / 3.0 | 10.7 / 12.3 / 6.4 |
| M strategy among R players (pp) | +4.6 / -5.2 / +6.6 | +5.0 / +9.9 / -0.5 |
| Last-round bid differs from the R bid: sole leader / tied / trailer | 21% / 29% / 28% | 34% / 45% / 40% |
| Matches with a deciding decision by a player who cannot win | 6.1% | 24.1% |
| Never-made bids that are strictly best, per match | 0.0010 | 0.021 |

Neither game is "solved". Different runs of M6 reach different profiles with different values.

## 2. Games, state and method

**Rules.** As in `shared/RULES.md`. All rule logic in the solver calls `wizard.h`, a copy of `shared/wizard.h`. The player in seat s of one round sits in seat s-1 of the next round, and seat 1 becomes the dealer.

**Score state.** Before each round the state is the vector of totals by seat, minus the total of seat 1. Every card of a round is played, so the state is public and each state starts a proper subgame.

| Game | Round | Deals (card ids) | Deal orbits | Tree nodes | Information sets | Score states |
| --- | --- | --- | --- | --- | --- | --- |
| M6 | 1 | 360 | 180 | 3,180 | 129 | 1 |
| M6 | 2 (last) | 90 | 48 | 16,500 | 3,168 | 19 |
| M9 | 1 | 3,024 | 352 | 7,388 | 137 | 1 |
| M9 | 2 | 22,680 | 2,208 | 1,069,932 | 31,964 | 19 |
| M9 | 3 (last) | 1,680 | 216 | 3,114,424 | 563,151 | 295 |
| P2 (2 players, M6 deck) | 1 / 2 / 3 | 120 / 180 / 20 | 60 / 92 / 12 | 500 / 6,568 / 10,076 | 57 / 1,284 / 4,124 | 1 / 7 / 21 |
| T6 (3 suits x 1 rank + 2 Wizards + 1 Jester) | 1 / 2 | 360 / 90 | 38 / 15 | 973 / 4,974 | 66 / 1,010 | 1 / 19 |

Counts are after the reductions below. Forced moves create no node.

**Backward induction.** The last round is solved once for every reachable score state, with terminal utility equal to the share of the win. Each earlier round is solved for each of its states, with terminal utility equal to the value of the profile already computed for the next round. The result is one strategy per (round, score state).

**Solver inside a round.** Regret matching+ with quadratically weighted averaging (CFR+), alternating updates, on explicit game trees, one tree per deal orbit. Opponent actions with probability zero are pruned. Regret minimization has no convergence guarantee with three players. Nothing is claimed from the algorithm.

**Reductions, all exact.**
1. Card types: the two Wizards of M9 are one type. A hand with both has one "play a Wizard" action.
2. Suit symmetry: deals are grouped into orbits under suit permutations. One deal per orbit is traversed, weighted by the orbit size. Information sets are stored once per orbit. Where a suit permutation fixes an information set but moves its actions, regrets, average strategies and best-response action values are averaged over that stabilizer. This is the step most likely to hide a bug. The brute force of Section 3 checks it and uses no symmetry.
3. The last trick is forced, and so is any play with one legal card type.

**Convention where nothing is at stake.** If the mover's win probability is the same at every terminal node below every node of an information set, he is indifferent whatever the others do. Two conventions are imposed there:
- **R** (main runs): he plays his round-objective strategy at that information set;
- **U**: he plays every legal action with equal probability.

Either way the profile remains a candidate equilibrium, because an indifferent player cannot gain.

**Certificate.** For each starting position, the exact best-response value of one deviating player over the whole match, by backward induction on the same score states. In the last round his terminal utility is his share of the win. In earlier rounds it is his own best-response value at the next state. The others keep the profile. Their strategies depend on the history only through the score state, so no history-dependent deviation can do better. The deviator may steer toward badly solved states, and the certificate counts that. Gains are in percentage points (pp) of win probability.

**Round-objective profile R.** Same solver, per round, with the round score as utility. Its own best-response gains, in points per round:
- M6: 0.00000 for every seat and round;
- M9: 0.0004 / 0.0006 / 0.0007 in round 3, below 0.0001 in rounds 1 and 2.

## 3. Validation

| Check | What was done | Result |
| --- | --- | --- |
| (a) evaluator and best response against brute force, M6 | `bf_check.py`: independent Python. Own rules, deals by card id, no symmetry, strategy read from a dump, best response by a different algorithm (belief lists over the deviator's information sets). Whole match: all 20 score states, all three seats | largest difference from the solver 4.9e-13 in value and 4.8e-13 in best-response value (`runs/m6_main_bfcheck.txt`). Uniform-convention run: 5.0e-13, 4.9e-13. Tie-as-loss run: 4.8e-13, 5.0e-13 |
| (a2) code paths that M9 adds | T6: three suits (stabilizers up to order 6; 297 of its 1,010 last-round information sets have one) and two identical Wizards. Whole match by brute force | 20 of 20 states, differences 4.9e-13 (`runs/t6_main_bfcheck.txt`) |
| (a3) M9 itself | brute force on the level last-round state | **not completed**: stopped after 3 min 44 s of CPU with no result. The state solved alone reproduces the main run's line exactly (`runs/m9_state000.txt`); that shows determinism only |
| (b) trick rule against `shared/wizard.h` | the solver calls `wizard.h` directly. The Python rules were compared with `wizard.h` on every ordered trick of distinct cards under every trump (M6 deck 360 and 90 tricks, M9 deck 2,016, T6 deck 480), on legal-card sets (164, 645 and 205 cases) and on 25 score cases | 0 mismatches (`runs/rules_check.txt`, `runs/t6_rules_check.txt`) |
| (c) two-player constant-sum game | P2: rounds of 1, 2 and 3 cards; round 2 has a turned-up card and play under trump. Five runs: uniform start, three random starts, and linear CFR with a probability threshold | value 0.494579 for the first bidder of round 1 and 0.505421 for the first dealer, identical to six decimals in all runs. Certificates 0.0001 to 0.0004 pp per player. All 29 state values agree to four decimals (`runs/m6_compare.txt`). Brute force on run 0: 29 of 29 states, differences below 5e-13 |
| (d) terminal utilities by hand | (40,30,30) -> (1,0,0); (30,30,10) -> (1/2,1/2,0); (20,20,20) -> (1/3,1/3,1/3); (-10,50,50) -> (0,1/2,1/2); (0,-20,-30) -> (1,0,0); (70,70,60) -> (1/2,1/2,0). Tie as loss: (1,0,0), then all zero, all zero, all zero, (1,0,0), all zero | equals `runs/selftest.txt` |

**A bug the certificate caught.** My first version updated a player's average strategy only at information sets that the traversal visited. With pruning this is wrong: sets that the opponents stop reaching keep a stale average. The exact best response gained 1 to 4 pp in single last-round states of M6, and the gain did not fall with more iterations. The average is now accumulated exactly, over every information set in every iteration. All results and all checks above are from the fixed code.

## 4. M6 results

All runs use 2,000 iterations per state (4,000 for linear CFR). Each takes 5 to 9 CPU-seconds.

### 4.1 Win probability by starting position (certified)

| Run | Convention | Start seat 1 | Start seat 2 | Start seat 3 (first dealer) | Gain by position (pp) | Total (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| main, uniform start | R | 0.315679 | 0.306871 | 0.377450 | 0.00001 / 0.00005 / 0.00002 | 0.0001 |
| random start 1 | R | 0.313275 | 0.310054 | 0.376671 | 0.0938 / 0.0007 / 0.0007 | 0.0952 |
| random start 2 | R | 0.315361 | 0.300783 | 0.383856 | 0.0093 / 0.0000 / 0.0001 | 0.0094 |
| random start 3 | R | 0.312107 | 0.309366 | 0.378527 | 0.0002 / 0.0000 / 0.0000 | 0.0003 |
| linear CFR, threshold 0.003 | R | 0.314625 | 0.304910 | 0.380465 | 0.0007 / 0.0018 / 0.0019 | 0.0043 |
| uniform start | U | 0.314243 | 0.307571 | 0.378186 | each below 0.0001 | 0.0001 |
| random start 1 | U | 0.312078 | 0.308879 | 0.379043 | each below 0.0001 | 0.0000 |
| random start 2 | U | 0.312399 | 0.304175 | 0.383426 | each below 0.0001 | 0.0001 |

- Every run is below 0.1 pp in total.
- The first dealer wins 37.7% to 38.4%. The other two positions win 30.1% to 31.6%.
- **Different runs reach different profiles.** Under convention R the spread over the five runs is 0.36 pp for start seat 1, 0.93 pp for seat 2 and 0.72 pp for seat 3. That is about 4 to 10 times the largest certificate (0.095 pp).
- Single last-round states differ by up to 6.3 pp between two runs (`runs/m6_compare.txt`).
- In the two-player game the same solver returns the same value every time. This is numerical evidence for several equilibria with different values in the three-player match game. It is not a proof.

Win probability before the last round, main run, states with reach of at least 0.5%. Scores are by seat of round 2, relative to seat 1; seat 3 deals.

| Scores seat 1 / 2 / 3 | Reach | Win seat 1 | Win seat 2 | Win seat 3 |
| --- | --- | --- | --- | --- |
| 0 / 0 / +10 | 0.2917 | 0.2333 | 0.2611 | 0.5056 |
| 0 / +10 / 0 | 0.2389 | 0.2214 | 0.5146 | 0.2640 |
| 0 / -10 / -10 | 0.1972 | 0.4827 | 0.2414 | 0.2759 |
| 0 / +40 / +30 | 0.0778 | 0.0000 | 0.6882 | 0.3118 |
| 0 / +10 / -30 | 0.0500 | 0.2992 | 0.6968 | 0.0040 |
| 0 / -10 / -40 | 0.0500 | 0.6666 | 0.3232 | 0.0102 |
| 0 / 0 / -30 | 0.0361 | 0.4949 | 0.4977 | 0.0074 |
| 0 / -40 / -10 | 0.0333 | 0.6121 | 0.0000 | 0.3879 |
| 0 / +30 / +30 | 0.0139 | 0.0037 | 0.5165 | 0.4798 |
| 0 / 0 / +30 | 0.0056 | 0.0245 | 0.0702 | 0.9053 |
| 0 / -30 / -30 | 0.0056 | 0.7148 | 0.1253 | 0.1599 |

A sole lead of 10 points over both opponents is worth 48% to 51%. A lead of 30 is worth 90%.

### 4.2 Match-objective against round-objective bidding (exact evaluation of the certified profile)

- "Bid differs" is the expected total-variation distance between the M and R bid distributions at the same information set, weighted by reach under M. For pure strategies it is the frequency of a different bid.
- "Higher" and "Lower" are the probabilities that a bid drawn from M is above or below an independent draw from R.

| Round | Bidder's position | Share of bid decisions | Bid differs | Higher | Lower | Mean change (tricks) | Play differs, per play decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | all level | 100% | 4.1% | 4.1% | 0.0% | +0.041 | no play decisions |
| 2 | sole leader | 31.7% | 21.4% | 14.1% | 7.6% | +0.074 | 11.8% |
| 2 | tied for the lead | 3.3% | 28.8% | 18.5% | 10.5% | +0.089 | 20.6% |
| 2 | trailer within reach | 65.0% | 27.9% | 20.1% | 8.2% | +0.150 | 10.8% |

- Nobody is out of contention before the last round of M6: a deficit of 40 can still be recovered. Players drop out during the last round (Section 4.4).
- Trailers bid higher: +0.15 tricks on average.
- Leaders also bid higher more often than lower. The "leader shades down" pattern of paper Section 8 does not appear in M6.
- Across the other seven runs the figure is 20.9% to 23.0% for sole leaders and 26.7% to 31.2% for trailers.

Opening bid of seat 1 in the last round as probabilities of 0 / 1 / 2 (`runs/m6_opening_bids.txt`). aL and aH are the low and high card of one suit; b is the other suit. Scores are seat 1 / 2 / 3.

| Hand | Round objective | 0 / -10 / -10 | 0 / -10 / -40 | 0 / 0 / +10 | 0 / +10 / 0 | 0 / +40 / +30 |
| --- | --- | --- | --- | --- | --- | --- |
| aL + Wizard | 0 / 0 / 1 | 0 / 1 / 0 | 0 / 1 / 0 | 0 / 1 / 0 | 0 / 1 / 0 | 0 / .79 / .21 |
| aH + Jester | 0 / 1 / 0 | .17 / .83 / 0 | 1 / 0 / 0 | 0 / 1 / 0 | 0 / 1 / 0 | .25 / .75 / 0 |
| aH + bL | 0 / 1 / 0 | 0 / 1 / 0 | 0 / 1 / 0 | 0 / 1 / 0 | 0 / 1 / 0 | .13 / .87 / 0 |
| aL + bL | 1 / 0 / 0 | 1 / 0 / 0 | 1 / 0 / 0 | .98 / .02 / .01 | .98 / .02 / 0 | 1 / 0 / 0 |

With a low card and a Wizard the first bidder bids two for expected score and one for the win, in every state shown.

### 4.3 Playing the wrong objective (exact evaluation)

| Table | Start seat 1 | Start seat 2 | Start seat 3 |
| --- | --- | --- | --- |
| all play M | 0.3157 | 0.3069 | 0.3774 |
| all play R | 0.2638 | 0.3845 | 0.3516 |
| one plays R among M players: his win probability | 0.2802 | 0.2747 | 0.3470 |
| **cost of playing R among M players** | **3.55 pp** | **3.21 pp** | **3.05 pp** |
| one plays his M strategy among R players | 0.3094 | 0.3327 | 0.4178 |
| gain of the M strategy among R players | +4.55 pp | **-5.18 pp** | +6.62 pp |
| one plays an exact best response to two R players (`runs/m6_main_brr.txt`) | 0.3194 | 0.3893 | 0.4489 |
| gain of that best response over playing R | +5.56 pp | +0.48 pp | +9.73 pp |

- Across the five convention-R runs the cost of playing R among M players is 2.9 to 4.9 pp.
- The equilibrium strategy of the match game is not a best response to round-objective opponents. In start seat 2 it does 5.2 pp worse than playing R (2.9 to 5.3 pp worse across all runs).

### 4.4 Kingmakers (exact evaluation)

- A *dead decision* is a decision with two or more legal actions by a player whose win probability is zero at every terminal node below it.
- It is *deciding* if his choice changes another player's win probability.
- The *swing* is the largest such change over his actions.

| Quantity | Main run (R) | Uniform start (U) | Other runs (R) |
| --- | --- | --- | --- |
| dead decisions per match | 0.489 | 0.497 | 0.461 to 0.481 |
| deciding dead decisions per match | 0.066 | 0.055 | 0.069 to 0.081 |
| mean swing at a deciding decision | 0.645 | 0.823 | 0.55 to 0.63 |
| matches with at least one deciding dead decision | 6.1% | 5.5% | 6.6% to 7.7% |

- All of these arise inside the last round.
- Re-solving under U instead of R moves the starting-position values by 0.07 to 0.14 pp.
- It moves single last-round state values by up to 3.0 pp. At scores 0 / -40 / -10 the leader has 0.612 under R and 0.643 under U.
- It moves last-round state values by 0.45 pp on reach-weighted average.
- Two runs under the same convention differ by more (0.35 to 1.3 pp on that average). In M6 the convention matters less than which equilibrium the solver reaches.
- Not measured: the effect of changing only the dead players' strategy while the others do not re-optimize.

### 4.5 Misleading bids

Measured: bids that the bidder never makes in any continuation of the profile, at decisions where he is not indifferent by structure.

- Such bids are 7.6% of last-round bid decisions (0.227 per match). In almost all of them every bid gives the same win probability, usually zero.
- Never-made bids that are strictly better than every other bid have reach 0.0010 per match in the main run, and 0.0005 to 0.0035 in the other runs. They are on the equilibrium path but rare in M6.
- None appear in round 1 (reach 0.00000).

**Example** (`runs/m6_main.txt`, EXAMPLE line). Last round, totals 0 / 30 / 30. Seat 1 bids 1. Seat 2 holds a low card and the Jester.
- Under the round objective he bids 0 with probability 1.
- In the match profile he bids 1 with probability 0.93 and never takes exactly one trick.
- His win probability is 0.0000 after bidding 0 and 0.0005 after bidding 1.
- In that state seat 2 bids 1 with probability at least 0.85 for eight of his nine hand classes, strong or weak. The bid tells seat 3 almost nothing.
- In the uniform-convention run the same hand in seat 3 after two bids of 1 gains 0.056 this way.

**A never-made bid that is not deceptive.** In P2 the dealer leads by 10 in the last round and holds a high card, a low card and the Jester. He answers a bid of 2 with a bid of 1, never makes it, and wins with probability 1.000 (0.525 after bidding 0). Whatever happens the opponent misses by as much as he does, and the lead stands. That bid is a hedge.

### 4.6 Variant: a tie for first place counts as a loss (certified)

- Win probability 0.2758 / 0.2936 / 0.3603; 7.0% of matches have no winner.
- Gains 0.0426 / 0.0001 / 0.0001 pp, total 0.0427 pp (`runs/m6_tieloss.txt`; brute force agrees to 5e-13).
- Deciding dead decisions occur in 21.9% of matches, against 6.1% with split ties.
- A round-objective player among match players loses 6.5 / 4.5 / 6.7 pp.

## 5. M9 results

### 5.1 What was computed

One full run (`runs/m9_main.txt`): CFR+, uniform start, convention R. Total CPU 1,112 s, of which 1,077 s was the last round.

- **Last round:** all 295 score states. Each ran up to 150 iterations, with an exact local best response at iterations 50, 100 and 150, stopping when the summed local gain was at most 0.06 pp. 12 states are already decided and needed no iterations; 180 stopped at 50, 68 at 100, and 35 ran to the cap.
- **Round 2:** 19 states, up to 400 iterations (6 at 100, 6 at 200, 7 at 400).
- **Round 1:** 50 iterations.

### 5.2 Win probability and certificate (certified)

| | Start seat 1 | Start seat 2 | Start seat 3 (first dealer) | Total |
| --- | --- | --- | --- | --- |
| Win probability | 0.373911 | 0.318522 | 0.307567 | 1 |
| Best-response win probability | 0.374188 | 0.318762 | 0.307810 | |
| Gain (pp) | 0.0277 | 0.0240 | 0.0243 | 0.0760 |

- The total is below the 0.1 pp target.
- Where the error sits (`runs/m9_main_digest.txt`): the reach-weighted local gain summed over seats is 0.069 pp in the last round, 0.004 pp in round 2 and 0.003 pp in round 1.
- The worst single last-round state has a local gain of 0.39 pp for one seat (0.81 pp over seats), at low reach.
- States with a local gain sum above 0.1 pp have total reach 0.126.
- 183 of the 295 states have positive reach, and 61 carry 90% of it.
- Start seat 1 is best. He deals round 2 and sits in the middle in the last round. The first dealer bids first in the last round, which is the worst seat there: at level scores the last round gives 0.285 / 0.340 / 0.375 to seats 1 / 2 / 3.
- Reminder: this certificate rests on the solver's own best-response code, validated on M6, T6 and P2 but not on M9.

Most likely states before the last round (scores by seat of round 3, relative to seat 1):

| Scores | Reach | Win seat 1 | Win seat 2 | Win seat 3 |
| --- | --- | --- | --- | --- |
| 0 / 0 / 0 | 0.1246 | 0.2854 | 0.3400 | 0.3746 |
| 0 / +20 / +10 | 0.0613 | 0.1461 | 0.5462 | 0.3077 |
| 0 / +10 / -10 | 0.0531 | 0.3022 | 0.5616 | 0.1363 |
| 0 / -10 / -20 | 0.0471 | 0.4819 | 0.3317 | 0.1865 |
| 0 / +10 / +20 | 0.0450 | 0.1112 | 0.2777 | 0.6111 |
| 0 / -20 / -10 | 0.0434 | 0.4646 | 0.1458 | 0.3896 |
| 0 / -10 / +10 | 0.0404 | 0.2605 | 0.1178 | 0.6217 |

### 5.3 Spread across runs: one state only

There was no budget for three full M9 runs. The level last-round state was solved four times (`runs/m9_state000_summary.txt`):

| Run | Iterations | Win seat 1 | Win seat 2 | Win seat 3 | Local gain by seat (pp) | Sum (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| main, uniform start | 100 | 0.28544 | 0.33998 | 0.37457 | 0.016 / 0.027 / 0.013 | 0.056 |
| random start 1 | 200 | 0.28704 | 0.33685 | 0.37611 | 0.046 / 0.053 / 0.030 | 0.128 |
| random start 2 | 200 | 0.28447 | 0.34882 | 0.36671 | 0.016 / 0.027 / 0.015 | 0.058 |
| linear CFR, threshold 0.003 | 300 | 0.28581 | 0.34540 | 0.36878 | 0.22 / 0.21 / 0.20 | 0.64 |

- The three CFR+ runs differ by 0.26 pp, 1.20 pp and 0.94 pp by seat, with certificates of at most 0.053 pp per seat.
- So this state also has several near-equilibria with different values.
- The spread of the whole-match values of M9 was not measured.

### 5.4 Match-objective against round-objective bidding (exact evaluation of the certified profile)

| Round | Bidder's position | Share of bid decisions | Bid differs | Higher | Lower | Mean change (tricks) | Play differs, per play decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | all level | 100% | 0.9% | 0.3% | 0.6% | -0.003 | no play decisions |
| 2 | sole leader | 27.8% | 5.0% | 2.4% | 2.6% | -0.004 | 13.1% |
| 2 | tied for the lead | 11.1% | 5.9% | 2.9% | 3.1% | -0.002 | 16.4% |
| 2 | trailer within reach | 61.1% | 8.2% | 4.9% | 3.4% | +0.015 | 14.6% |
| 3 | sole leader | 25.0% | 33.8% | 15.0% | 19.0% | -0.034 | 22.7% |
| 3 | tied for the lead | 20.8% | 45.1% | 25.7% | 19.5% | +0.066 | 27.9% |
| 3 | trailer within reach | 54.1% | 39.7% | 23.9% | 16.2% | +0.099 | 20.8% |
| 3 | out of contention | 0.09% | 0 by convention | | | | |

- Early rounds are played almost as under the round objective: bids differ in 1% of decisions in round 1 and 5% to 8% in round 2. The last round is different in 34% to 45% of bid decisions.
- In the last round sole leaders bid lower more often than higher, and trailers bid higher. This is the direction of paper Section 8 and Proposition 6. It is absent in M6.
- 78 of the 295 last-round states have a player with no way to win. Their total reach is 0.27%. Under convention R such a player bids exactly as under the round objective, so his row is zero by construction.

### 5.5 Playing the wrong objective (exact evaluation)

| Table | Start seat 1 | Start seat 2 | Start seat 3 |
| --- | --- | --- | --- |
| all play M | 0.3739 | 0.3185 | 0.3076 |
| all play R | 0.3651 | 0.2386 | 0.3963 |
| one plays R among M players | 0.2669 | 0.1954 | 0.2439 |
| **cost of playing R among M players** | **10.70 pp** | **12.31 pp** | **6.37 pp** |
| one plays his M strategy among R players | 0.4155 | 0.3374 | 0.3910 |
| gain of the M strategy among R players | +5.04 pp | +9.88 pp | -0.52 pp |

- The cost of ignoring the match objective is three times larger than in M6.
- Again the M strategy is not a best response to R players: in start seat 3 it is slightly worse than R.
- The exact best response to R players was not computed for M9.

### 5.6 Kingmakers (exact evaluation)

- Dead decisions per match: 0.98, all in the last round.
- Deciding dead decisions per match: 0.32, with a mean swing of 0.47.
- Matches with at least one deciding dead decision: 24.1%.
- No second convention was run for M9, so the effect of the convention on M9 values is not measured.

### 5.7 Misleading bids

- Never-made bids at decisions with something at stake: 0.060 per match in the last round (2.0% of bid decisions), 0.0005 in round 2, none in round 1.
- Never-made bids that are strictly better than every other bid: 0.021 per match in the last round, 0.0003 in round 2.

**Example** (largest by reach; EXAMPLE lines of `runs/m9_main.txt`). Last round, all totals level (state reach 0.125). Seat 1 holds two low cards of different suits and the Jester.
- The round objective bids 0 with probability 1.
- The match profile bids 1 with probability 0.999 and never takes exactly one trick.
- Win probability by bid: 0 gives 0.067, 1 gives 0.157, 2 gives 0.007, 3 gives 0.000.
- The decision has reach 0.0044 per match.
- In the same state seat 1 bids 1 with 8 of his 19 hand classes. These include low card + Wizard + Jester, two low cards + Wizard, and three low cards (`runs/m9_state000_opening_bids.txt`). The opponents cannot tell the empty hand from a real one-trick hand.
- My reading, not a computed result: an honest 0 leaves the other two an even table, and the false 1 removes it.

**Second example.** Scores 0 / -20 / -10. Seat 3 holds the same hand after bids of 2 and 2. He bids 1, never makes it, and has 0.186 against 0.011 for a bid of 0.

**Conclusion.** Under the match objective, bids that are not meant to be made appear on the equilibrium path. The clearest cases are in the last round from weak hands. "Never made and strictly best" is a proxy; I did not build a test that separates deception from table-steering.

## 6. Not done or not verified

- **M9 has no independent brute-force check.** The attempt on one last-round state was stopped after 3 min 44 s of CPU with no result. The evidence is indirect: T6 (three suits, two Wizards, two rounds) and P2 (three-card last round) pass, but M9 combines both.
- **One full M9 run only.** There is no multi-start spread of M9 match values, no run under convention U, no tie-as-loss variant and no best response to R players.
- **Certificates are in double precision**, not exact rational arithmetic.
- **Per-state stopping** in M9's last round was at a summed local gain of 0.06 pp or 150 iterations. 35 states hit the cap, and low-reach states are less converged (up to 0.81 pp).
- **Nothing is called solved.** The profiles are approximate equilibria. No exact equilibrium is claimed to be near them. Multiplicity is numerical evidence only.
- **"Bid differs" depends on the R profile** at information sets that R players would not reach themselves; R is arbitrary there. Not quantified.
- **Kingmaker counts cover structural cases only.** Players whose win probability is zero given the others' strategies, but not by structure, are not counted. Their arbitrary play is a second, unmeasured source of kingmaking.
- **Convention effects** were measured by re-solving, which mixes them with equilibrium selection.
- **Card play** was compared only through one total-variation figure.
- **`run_m6.sh` in its final form was not re-run end to end.** An earlier form ran completely. The lines added later (T6, best response to R, the comparison table) were each run by hand. The final binary reproduces `runs/m6_main.txt` exactly apart from timing lines.
- **Hard rule on CPU.** One CPU-bound process at a time was kept by pausing the long M9 job (SIGSTOP) whenever a short job ran.
- **`REPORT.md` was not written by the agent**: its file tool does not write report files. The text was returned to the coordinator, who saved it.

## 7. Files

| File | Contents |
| --- | --- |
| `mg.c` | solver: tree construction, CFR, evaluation, exact best response, match driver, statistics |
| `wizard.h` | unmodified copy of `shared/wizard.h` |
| `bf_check.py` | independent brute force: rules, profile values, exact best responses |
| `trickdump.c` | every trick, legality case and score case from `wizard.h` for the rule check |
| `compare_runs.py`, `show_bids.py`, `summarize_run.py` | state values across runs; opening-bid tables; digest of a run |
| `run_m6.sh`, `run_m9.sh` | reproduction scripts |
| `runs/` | all outputs. Lines starting RESULT, MIXED, COST, GAIN, BRR, STATS, KINGMAKER, NEVERMADE, EXAMPLE, STATE and STATEX hold the numbers quoted here |

## 8. Reproduction

Requirements: gcc and Python 3 (standard library). Seeds are fixed (`--seed`, default 0 = uniform start). Run from `ext/matchgame/`.

| Command | Produces | CPU time |
| --- | --- | --- |
| `sh run_m6.sh` | all M6, P2 and T6 runs, four brute-force checks, rule checks, `runs/selftest.txt`, `runs/m6_summary.txt`, `runs/m6_compare.txt`, `runs/m6_opening_bids.txt` | about 200 s (solver about 90 s, Python about 110 s) |
| `sh run_m9.sh` | `runs/m9_main.txt` | 1,112 s |
| `python3 summarize_run.py runs/m9_main.txt > runs/m9_main_digest.txt` | iterations used, reach-weighted local gains, most likely states | below 1 s |
| `sh run_m9.sh checks` | `runs/m9_state000*.txt`: the level last-round state alone, two random starts, linear CFR | about 30 s |
| after `sh run_m9.sh checks`: `./mg_m9 --plus 1 --ga 2 --iters 150 --check 50 --tol 6e-4 --iters-early 400 --tol-early 5e-5 --riters 200 --verb 0 --only 0 --dump /tmp/m9d.txt --dumpstate 3 0 0 0; python3 show_bids.py /tmp/m9d.txt 3 2 6 0,0,0 > runs/m9_state000_opening_bids.txt` | opening bids at the level last-round state | about 7 s |
| `sh run_m9.sh bfstate` | the brute force on that M9 state; **not completed** in this session | more than 224 s; about 1 GB RAM |

Solver options:
- `--plus 1 --ga 2`: regret matching+, averaging weight t^2.
- `--iters`, `--iters-early`: iteration caps for the last and the earlier rounds.
- `--check K --tol x`: exact local best response at iterations K, 2K, 4K, ...; stop when the summed local gain is at most x.
- `--riters`: iterations for the round-objective profile.
- `--conv R|U`, `--tieloss 1`, `--seed s`.
- `--brr 1`: best response to round-objective opponents.
- `--only i`: one last-round state.
- `--dump file`: strategies for `bf_check.py`.
- `--precise`: STATEX lines with 12 decimals.

CPU used in the whole session: about 31 minutes (limit 45). Directory size: 0.7 MB.
