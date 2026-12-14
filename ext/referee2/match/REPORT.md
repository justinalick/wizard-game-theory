> Referee report returned as text by the match-game referee on December 14, 2026; filed by the coordinator unchanged apart from this note.

# Referee report: match-objective equilibria of M6 and M9 (`ext/matchgame`)

Independent recomputation in `ext/referee2/match/`. Written by an AI model; nothing here was checked by a human.

**Bottom line.** No claimed number failed. All five claims hold as arithmetic, and the certificate of the M9 state that the authors could not brute-force is now confirmed by an enumeration with no symmetry. Two numbers are correct but say less than the report's wording suggests:

- **Claim 4.** The cost of 3.55 / 3.21 / 3.05 pp belongs to the particular stored R table, not to round-objective play. In 35% / 41% / 38% of matches the R player makes a real decision at an information set that all-R play never reaches, where the round objective does not determine R. Over all completions of R at those sets the cost ranges from 1.70 to 10.89 / 2.57 to 4.16 / 2.29 to 9.75 pp.
- **Claim 3.** The 0.067 for the honest bid of 0 uses the stored card play after that bid, which is poor there. With seat 1's best card play it is 0.097, so the false bid gains 0.060, not 0.090. The ordering of the bids is unchanged.

## 1. Verdicts

| # | Quantity | Claimed | Referee | Verdict |
| --- | --- | --- | --- | --- |
| 1 | M6 win probability, start seat 1 / 2 / 3 | 0.315679 / 0.306871 / 0.377450 | 0.315678820993 / 0.306871370612 / 0.377449808395 | CONFIRMED |
| 1 | M6 best-response gain by position (pp) | 0.00001 / 0.00005 / 0.00002 | 0.0000139 / 0.0000488 / 0.0000244 (total 0.0000871) | CONFIRMED |
| 2 | M9 level state, value of seat 1 / 2 / 3 | 0.28544 / 0.33998 / 0.37457 | 0.285442960860 / 0.339983133924 / 0.374573905217 | CONFIRMED |
| 2 | M9 level state, local gain (pp) | 0.016 / 0.027 / 0.013 | 0.0158 / 0.0270 / 0.0129 | CONFIRMED |
| 3 | Two low cards of different suits + Jester: probability of bid 1 | 0.999 | 0.999149 | CONFIRMED |
| 3 | Never takes exactly one trick | yes | probability exactly 0; he takes 0 tricks with probability 1 after every bid | CONFIRMED, stronger (D2) |
| 3 | Win probability after bid 0 / 1 / 2 / 3 | 0.067 / 0.157 / 0.007 / 0.000 | 0.066849 / 0.157051 / 0.007244 / 0.000000 | CONFIRMED, see D2 |
| 4 | M6 cost of playing R among M players (pp) | 3.55 / 3.21 / 3.05 | 3.549337 / 3.213051 / 3.048155 | CONFIRMED for the stored R, see D1 |
| 5 | Certificate argument | as in report Section 2 | premise holds for the stored profile, argument correct | CONFIRMED, remarks below |
| - | Seat rotation | seat s to s-1, seat 1 deals | this is "the deal passes to the left" | CONFIRMED |

**Claim 1.** Exact integer arithmetic. For all 20 (round, state) pairs my value and whole-match best-response value agree with the solver's STATEX lines within 4.9e-13 and 4.8e-13, which is the 12-decimal printing grid. The gains in probability units are 1.387484e-7 / 4.884546e-7 / 2.436787e-7. The largest local gain in any state is 5.4e-6.

**Claim 2.** Double precision. Values and best-response values (0.285601223020 / 0.340253171528 / 0.374702675924) equal the solver's 12-decimal line digit for digit. I enumerated 1,680 deals and 16,312,320 terminal paths.

**Claim 4.** Exact. The R player wins 0.280185447 / 0.274740860 / 0.346968261. All eight MIXED lines agree to their six printed decimals. The table labelled 99,99,99 is a round-objective equilibrium:

| Round | Value by seat (points) | Largest best-response gain (points) |
| --- | --- | --- |
| 2 | 22.166666 / 23.999998 / 24.444445 | 4.2e-7 |
| 1 | 18.666667 / 20.333333 / 23.333333 | 5.4e-8 |

**Claim 5.**
- **Premise.** The dump holds one table per (round, score state). My evaluator reads a strategy only through round, state label, seat, own hand, up-card, trump, named flag, bids and cards played, and it reproduces every value and best-response value. So the stored profile has no other history dependence.
- **Coverage.** The stored states are exactly those reachable by any play, not only under the profile: 1 + 19 in M6 and 1 + 19 + 295 in M9 by my own enumeration. All 63,618 M6 lines were used and no lookup failed.
- **Argument.** At a round boundary nothing is private: every dealt card has been played and the up-card is public. The next deal is independent, and the others' strategies and the utility depend on the past only through score differences and the round number. Two histories with the same state therefore give the deviator the same continuation problem, and backward induction over states is optimal over all history-dependent strategies.
- **Code.** `mg.c` line 431 passes the deviator's own best-response value at the next state. `best_response` (lines 303 to 331) maximizes at every one of his information sets and does not use the indifference flags.
- **Rotation.** RULES.md makes the old seat 1 the new dealer and the old seat 2 the new seat 1. `mg.c` line 391 (`ns[j]=tot[(j+1)%NP]`) and line 431 (`q=(p-1+NP)%NP`) do exactly that.

Remarks on claim 5, none of which changes a number:
1. The certificate is ex ante Nash for one deviator. It does not certify play inside states of small reach. In M6 this is harmless (largest local gain 0.00054 pp).
2. For 12 decided M9 last-round states the solver sets the gains to zero without computing them (lines 439, 444, 454). I tested one (scores 0 / 0 / 90): my best response gains 0 / 0 / 6e-14.
3. The M9 whole-match certificate (0.0277 / 0.0240 / 0.0243 pp) is not covered by this review.

## 2. Discrepancies

**D1. Claim 4 depends on what R does where R players never go.** Call an information set reached by all-R play if its public sequence has probability at least 1e-6 given the player's own cards when all three use R. No set lies between 9.1e-7 and 1.1e-2, so the threshold does not matter. In round 2 only 65 of 420, 129 of 1,449 and 217 of 4,131 real decision sets of seats 1, 2 and 3 are reached.

| Start seat | Matches with a real decision at an unreached set | Win probability, stored R | Range over all completions of R there | Cost range (pp) |
| --- | --- | --- | --- | --- |
| 1 | 35.0% | 0.2802 | 0.2068 to 0.2986 | 1.70 to 10.89 |
| 2 | 40.9% | 0.2747 | 0.2652 to 0.2811 | 2.57 to 4.16 |
| 3 | 37.6% | 0.3470 | 0.2800 to 0.3546 | 2.29 to 9.75 |

- These are extremes over all completions, chosen per score state, not estimates for sensible ones.
- The robust statement is: any strategy that agrees with R wherever all-R play goes loses at least 1.70 / 2.57 / 2.29 pp.
- Report Section 6 admits this arbitrariness for "bid differs" but not for the cost row.
- The same issue applies in mirror image to "M strategy among R players" and in principle to the M9 costs (10.7 / 12.3 / 6.4). I did not quantify either.
- This analysis is in double precision. Following R everywhere reproduces the exact figures to nine decimals.

**D2. Claim 3.**
- The hand cannot win a trick under any legal play. The stored profile gives every legal action positive probability (smallest 1.6e-8), and the hand takes zero tricks with probability 1 after each bid. The bid of 1 is a certain -10 in place of a certain +20.
- "Win probability by bid" uses the stored continuation. If seat 1 instead plays his cards as well as possible after each bid, the values are 0.096882 / 0.157192 / 0.019187 / 0.000000.
- The EXAMPLE line's gain of 0.0902 is therefore 0.060 against the best honest alternative.
- The certificate does not see this, because the hand bids 0 with probability 0.00085.

**D3. Provenance of the M9 state.** The main M9 run kept no dump and no 12-digit lines. I checked the dump of the single-state rerun from the report's own command. My regenerated output is identical to `runs/m9_state000.txt`, and the main run matches it to its 5 to 6 printed digits. That it is the same profile is inferred from determinism, not observed.

**D4. No numeric discrepancy** was found in any of the five claims at the printed precision.

## 3. Independence

- **Rules.** I wrote my own C engine (`rrules.h`) and Python engine (`refmatch.py`) from RULES.md before opening `mg.c`.
  - C against `shared/wizard.h`: 2,000,000 random tricks on four deck sizes, 7,500,989 legal-set comparisons, 0 mismatches.
  - Python against my C: 300,000 tricks, 0 mismatches.
- **Enumeration.** Deals by card identity, no symmetry, the two Wizards as two cards.
- **Reading the dump.** For each actual information set I try every suit permutation, without reimplementing the solver's canonical-form rule.
  - The stored action labels must equal my legal set. This never failed on 63,618 M6 lines and 563,151 M9 lines, all of which were used.
  - Where two or more permutations hit the same line, the implied strategies must agree: 6,736 sets in M6 and 162,414 in M9, 0 violations.
- **Best response.** Depth-first search over the deviator's own information tree (own hand, all bids, all cards played), carrying explicit weights over the hidden deals. The solver works level by level on orbit-reduced trees with stabilizer averaging.
- **Arithmetic.** M6 uses exact integers. Each dumped double is taken as the dyadic rational it denotes, and the largest entry of each information set is adjusted by at most 1.9e-16 so the set sums to exactly 1. M9 and D1 use doubles.
- **Cross-check of my own code.** The C program used for M9 agrees with the exact Python on all 19 M6 last-round states to all 12 printed decimals.
- **Negative controls.**

| Control | Gain before (pp) | Gain after (pp) |
| --- | --- | --- |
| M6, round 2, scores 0 / 0 / 10, seat 1 opening bid: half the mass moved | 0.000014 / 0.000049 / 0.000024 | 0.249 / 0.289 / 0.196 |
| M6, round 1, one bid of seat 2: half the mass moved | 0.000049 (start seat 2) | 0.515 |
| M9, the claim 3 bid: half the mass moved to bid 0 | 0.0158 (seat 1) | 0.1769 |

  In the M9 control the predicted gain from the bid values is 0.1769, and the best-response value is unchanged, as it must be.
- **What I took from `mg.c`.** Before writing my evaluator I read the header, the symmetry and key construction, the dump writer and the match driver, for the dump format, the state label and the rotation. I read the tree builder, CFR, evaluation and best-response code only after my numbers were final, for claim 5. I did not open `bf_check.py`.
- **Shared with the solver.** RULES.md, the dump format, and the fact that I generated the M9 dump with the solver itself.

## 4. Not checked, and CPU

Not checked:
- The M9 whole match: its values, its certificate and its mixed-profile numbers. I recomputed 2 of the 295 last-round states and nothing of rounds 1 and 2.
- The other M6 runs (other seeds, convention U, tie as loss), P2 and T6.
- The statistics tables (bid differs, kingmakers, never-made rates).
- The cost of R for a principled completion of R, for example a round-score best reply to the M players.
- The CFR algorithm itself, which no claim rests on.
- `run_m6.sh` and `run_m9.sh` as scripts, because they write into `ext/matchgame`. I ran three solver commands from them with output redirected to my directory. The regenerated M6 dump is byte-identical to the shipped one.

CPU used: about 4.2 minutes.

| Item | CPU-seconds |
| --- | --- |
| M6 whole match, exact | 85 |
| Claim 4 robustness | 52 |
| Four M9 evaluator runs | 83 |
| Three solver runs | 17 |
| Rule validation and small scripts | about 12 |

One compute process ran at a time under `nice -n 5`, except compilations and one short rule-validation pipeline. I used no git and no network, and wrote nothing outside my directory.

Files are in `ext/referee2/match/`. `reproduce.sh` lists every command in the order run. The dumps (46 MB) and binaries were deleted afterwards; the script rebuilds them, and `dumps.sha256` holds the checksums.

| Check | Code | Log |
| --- | --- | --- |
| Rules against `shared/wizard.h` | `rrules.h`, `validate_rules.c`, `validate_py_rules.py` | `validate_rules.log`, `validate_py_rules.log` |
| Claims 1, 4, 5 and M6 controls | `refmatch.py`, `m6_check.py` | `m6_check_shipped_dump.log` |
| Claims 2, 3 | `laststate.c` | `m9_state000_referee.log` |
| M9 control | `laststate.c` | `m9_state000_negative_control.log` |
| D2, best continuation | `laststate.c` | `m9_state000_seat1_bestcontinuation.log` |
| Decided M9 state | `laststate.c` | `m9_state_0_0_90_decided_referee.log` |
| C against exact Python | `crosscheck_c_vs_python_m6.py` | `crosscheck_c_vs_python_m6.log` |
| D1 | `claim4_robustness.py` | `claim4_robustness.log` |
| State counts | `refmatch.py` | `state_counts.log` |
| Solver reruns | (solver) | `m6_main_regenerated.txt`, `m9_state000_regenerated.txt`, `m9_state_0_0_90_decided_regenerated.txt` |
