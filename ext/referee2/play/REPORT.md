> Referee report returned as text by the card-play referee on December 14, 2026; filed by the coordinator unchanged apart from this note.

# Referee report (referee2, card play): theory2 REPORT.md Section 4 and headline item 5

Directory: `ext/referee2/play/`. Every command below is run from there; `./reproduce.sh` with no argument runs all of them in order.

## Summary

No number in Section 4 or headline item 5 is wrong. All 48 files are Nash equilibria of their turn-up subgames, with exactly the claimed values. Two things about how the result is described do not hold up.

1. **The files are not complete strategy profiles.** They have an entry at every information set that can be reached with at most one seat deviating, and at no other. 853,246 of the 1,479,330 information sets (57.7%; 53.0% to 79.6% per file) have no entry. This is harmless for the Nash claim: nothing the check needs is missing, and every completion is an equilibrium with the same values.
2. **The equilibria are not credible as written, and the 7-card headline pair depends on that.**
   - Every one of the 48 files makes seat 3 (the dealer, last to play in trick 1) play a strictly dominated card at 72 to 260 information sets reached after one other seat deviates. His other card is strictly better at every node, whatever he believes. So no file, and no completion of one, is a weak perfect Bayesian equilibrium.
   - In the 7-card file a1 `_1`, the only source of E2 - E1, seat 2's whole shortfall (76/3 against 80/3) exists only because of such a card.
   - For 15 files (8 of 14 on 7 cards, 7 of 16 on 8 cards, 0 of 18 on W11) I show that the play on the path cannot occur in any Nash equilibrium in which seat 3 avoids strictly dominated cards. Every whole-round profile E1, E2, E3 of both small decks contains such a file.

"Nash equilibria with different seat values" stands. Any wording that suggests reasonable or refined play does not, for the 7- and 8-card whole-round profiles.

## 1. Verdict table

| Claim | Verdict | Evidence |
| --- | --- | --- |
| 7-card deck: 14 files are pure Nash equilibria with the stated values | CONFIRMED | `verify_all.log`, `pyverify_ne7.log`, `compare_summary.log` |
| 8-card deck: 16 files, same | CONFIRMED | `verify_all.log`, `pyverify_ne8.log`, `compare_summary.log` |
| W11: 18 files, same | CONFIRMED | `verify_all.log`, `pyverify_ne11.log`, `compare_summary.log` |
| 144 seat values against `task3_summary.txt`, fraction for fraction | CONFIRMED, 48 of 48 vectors identical | `compare_summary.log` |
| Each file is a complete strategy profile | WRONG, harmless for the Nash claim | `completeness.log`, `completions_check.log` |
| 7 cards, whole round: E1, E2, E3 and E2 - E1 = (0, -4/21, 0) | CONFIRMED | `compare_summary.log` |
| 8 cards, whole round: E1, E2, E3 and E2 - E1 = (1/21, -11/252, -1/168) | CONFIRMED | `compare_summary.log` |
| W11 averages over the nine suited turn-ups; the 18 rows of the Section 4.4 table | CONFIRMED | `compare_summary.log` |
| Corollary D difference (-127/4158, -1/189, -19/10395) | CONFIRMED | `compare_summary.log` |
| Proposition C | CONFIRMED, two wording gaps (Section 2) | reasoning |
| Corollary D | CONFIRMED, needs two unstated steps (Section 2) | reasoning |
| Kingmaker example, 7 cards | CONFIRMED (sums are within file `_0` only) | `kingmaker.log` |
| Kingmaker example, 8 cards | CONFIRMED (same remark) | `kingmaker.log` |
| Kingmaker example, W11 turn-up b2 | CONFIRMED (same remark) | `kingmaker.log` |
| Section 4.5 table, all four rows; the counts 179/180, 110/114 and so on | CONFIRMED | `kingmaker.log` |
| "Differ in bids in 3, 36, 1849 and 650 deals"; all counts of `task3_differences.txt` | CONFIRMED | `kingmaker.log` |
| "After each suited turn-up [7 cards, file `_0`] everybody always makes his bid" | CONFIRMED | `misc_checks.log` |
| Off-path test, 7 cards (description, not a criterion) | T1: 8 of 14 pass. T2: 0 of 14. T3: 0 of 14 free of strictly dominated cards; 6 of 14 stay Nash after those cards are corrected | `offpath_summary.log`, `repair_summary.log` |
| W11 Jester and Wizard turn-ups: "no pure equilibrium found" | NOT CHECKED | |
| The [observed] remarks of 4.3 and 4.4; "kingmaker position of the paper's Proposition 5" | NOT CHECKED | |

Commands: `./reproduce.sh verify pyverify compare complete kingmaker misc offpath repair`.

## 2. Discrepancies and gaps

There is no numerical discrepancy. `compare_summary.log` ends with `TOTAL DISCREPANCIES: 0`, `kingmaker.log` likewise. The items below are about completeness, wording and reasoning.

### 2.1 Completeness of the files

| Deck | Information sets with a choice | With an entry | Without |
| --- | --- | --- | --- |
| 7 cards, 14 files | 114,972 | 28,952 | 86,020 (74.8%) |
| 8 cards, 16 files | 247,206 | 80,889 | 166,317 (67.3%) |
| W11, 18 files | 1,117,152 | 516,243 | 600,909 (53.8%) |

- **Where the entries are.** Each information set is classed by who must deviate from the file to reach it. All three reachable classes are fully present: on the path (129,225), one other seat deviates with the mover conforming (246,180), only the mover deviated (250,679). The fourth class, two or more deviators, has no entry in any file.
- **Format.** No duplicate, conflicting, unparsable or forced-card entry in 626,084 lines.
- **What a verifier must assume: nothing.** A best response of seat i against the other two only visits nodes where the others conform. My verifier counts missing entries met there: 0 for every seat and file.
- **Test of that.** Two random completions of each file (96 profiles, 853,246 entries added per seed) are all Nash with identical value and best-response sums (`completions_check.log`).
- **Consequence for perturbation tests.** Change one entry and the file is no longer closed: my first control met 28 and 24 missing entries for the other two seats. Only the mover's own gain is then defined, so my negative controls run on completed files.

### 2.2 Section 4.5 wording

- **The example sums are computed within file `_0` (A) only.** The data file says so; the REPORT text does not. Within file `_1` (B) the same information sets give different sums (seats 1, 2, 3):

| Example | Within A | Within B |
| --- | --- | --- |
| 7 cards, b1.J1, bids 011 | 4 deals; b1 (80, 120, 120), J1 (80, 40, 40); A leads b1 | 3 deals; b1 (60, 50, 50), J1 (60, 90, 90); B leads J1 |
| 8 cards, W1.J1, bids 101 | 13 deals; W1 (390, 260, 390), J1 (390, 20, 70); A leads W1 | 15 deals; W1 (450, 300, 450), J1 (450, 270, 410); B leads J1 |
| W11 b2, W1.J1, bids 101 | 139 deals; W1 (4170, 2510, 3810), J1 (4170, 2120, 3290); A leads W1 | 139 deals; W1 (4170, 1130, 1970), J1 (4170, 2510, 3810); B leads J1 |

  In all three the set is reached in both files, the mover is exactly indifferent in both, and the opponents' sums differ in both. In examples 1 and 3 each file leads the card that is better for both opponents given its own continuation. "The Jester gives (80, 40, 40)" is not what happens in the file that leads the Jester.
- **Kingmaker decisions are not shown to cause the value differences, and for the 7-card pair they do not.** Splitting B - A by deal (payoff sums, seats 1, 2, 3):

| Pair | Deals where the bids differ | Same bids, different trick-1 card |
| --- | --- | --- |
| 7 cards a1 | 3 deals: (0, -120, 0) | 0 deals: (0, 0, 0) |
| 8 cards a1 | 36 deals: (100, -60, -20) | 21 deals: (140, -160, -10) |
| W11 a1 | 1,841 deals: (-5830, -210, 770) | 803 deals: (-520, -890, -1150) |
| W11 b2 | 647 deals: (740, 1700, 370) | 969 deals: (-940, -1920, -1110) |

  The headline sentence "the equilibria differ at kingmaker decisions on the path of play" is true as a count. It does not explain the 7-card difference, which is a bid (Section 2.4).
- **The "opponent's payoff changes" column is measured within A.** Within B it is 6, 10, 155 and 175 instead of 4, 11, 174 and 173.

### 2.3 Proposition C and Corollary D

**Proposition C.**
- **Proper subgame?** Only if chance is drawn in two stages, turn-up first and then the deal. With one shuffle at the root, the nodes sharing a turn-up do not hang below a single node. The proposition does not need the word: no decision precedes the turn-up and every seat sees it, so every information set lies inside one turn-up, a strategy is one sub-strategy per turn-up, and the payoff is the sum over turn-ups of 1/N times the subgame payoff. The "if and only if" follows because each turn-up has probability 1/N > 0.
- **Plain average?** Yes: each of the N cards is equally likely to be turned up, and the two Wizards of the 7-card deck are separate turn-ups with separate files, as the report treats them.
- **Gaps.** The statement is for "a profile"; Corollary D uses it for mixed profiles. The same argument covers them, but this is not said.

**Corollary D.** Beyond Nash's theorem it needs:
- Proposition C for mixed profiles (above);
- that each file can be completed to a full strategy, where any completion works (Section 2.1);
- that the same Jester and Wizard subgame equilibria are used in both profiles, so their unknown values cancel.

With these the difference is exact: (file `_1` - file `_0` after a1) / 11, recomputed as (-127/4158, -1/189, -19/10395). I found no further gap. Two limits the report states but the headline blurs: the two W11 whole-round equilibria are not known to be pure, and no explicit whole-round W11 profile exists.

### 2.4 The off-path question

All tests hold the other seats' strategies fixed.

**T1 (7 cards).** Information sets off the path that are reached when only the mover himself has deviated. Belief by Bayes' rule from the others' strategies. Criterion: the file's continuation earns the optimum.
- 8 of 14 files pass. Six fail at 1 to 6 sets: J1 `_1` 4, W1 `_1` 2, a1 `_1` 6, a2 `_0` 1, a2 `_1` 3, b1 `_1` 2 (7,156 sets tested).
- These failures affect nobody else's incentives and can be corrected freely.
- Card level only, all decks (`t1_card_all.log`): files without a failure are 8 of 14, 9 of 16 and 8 of 18.

**T2 (7 cards).** Sets that are not reached unless another seat deviates, and are reached when exactly one other seat deviates and the mover has followed the file. Belief: uniform over the nodes with exactly one deviator. Criterion: the file's action is at least as good as each alternative, everybody following the file afterwards.
- 0 of 14 files pass. 139 to 190 failing sets per file, out of 1,100 to 1,436.
- Almost all failures are seat 3's trick-1 card: 2,096 of 8,980 such sets over the 14 files.
- Limits: for bids (1,492 sets) the alternatives cannot be evaluated, because the files have no entry after a second deviation. For the cards of seats 1 and 2 only 1,236 of 7,347 sets have every alternative evaluable.

**T3 (all decks, belief-free).** Seat 3's trick-1 card, after which nothing is left to decide. An entry is strictly dominated if the other card gives him strictly more at every node of the information set, whoever deviated before.

| Deck | Strictly dominated entries per file | Still Nash after flipping them (same values) | Not Nash, and a deviation is guaranteed to gain | Not Nash, no guaranteed gain found |
| --- | --- | --- | --- | --- |
| 7 cards | 121 to 149 | 6: J1 `_0`, J1 `_1`, a1 `_0`, a2 `_0`, b1 `_0`, b2 `_0` | 8: a1 `_1`, a2 `_1`, b1 `_1`, b2 `_1`, W1 `_0`, W1 `_1`, W2 `_0`, W2 `_1` | 0 |
| 8 cards | 72 to 129 | 5: J1 `_0`, J1 `_1`, a2 `_1`, b1 `_0`, c2 `_1` | 7: W1 `_0`, a2 `_0`, b1 `_1`, b2 `_1`, c1 `_0`, c1 `_1`, c2 `_0` | 4: W1 `_1`, a1 `_0`, a1 `_1`, b2 `_0` |
| W11 | 222 to 260 | 14 | 0 | 4: a1 `_0`, b1 `_0`, c1 `_0`, c3 `_1` |

- 7,775 such entries in all. All but 6 are at sets reached when exactly one other seat deviates.
- "Guaranteed to gain" means: a deviation plan that gains even when every line touching any other off-path entry is scored at the worst possible -20. It uses only entries on the file's path and seat 3 cards forced by dominance. So no Nash equilibrium with that path play exists unless seat 3 plays a strictly dominated card.

**The 7-card headline pair.** In file a1 `_1`:
- Seat 2 holds a2 and W2 and hears seat 1 bid 0, which in this file means seat 1 has no Wizard. So W1 is with seat 3.
- The file has seat 2 bid 2. He scores -10 in all three such deals. That is the entire 120 points (4/3 per deal) by which the file differs from file `_0`.
- Bidding 1 would score 30 in each, unless seat 3 throws W1 under W2 in trick 1. That costs seat 3 his own bid: -10 instead of 30.
- The file has seat 3 do exactly that, at `P 2 W1.J1 a 011 b1,W2`, `P 2 b2.W1 a 011 J1,W2` and `P 2 b1.W1 a 011 b2,W2`.

**What this means for the named profiles.**
- 7 cards: E1, E2 and E3 each contain a W1 and a W2 file, and all four are in the "guaranteed gain" column. E2 and E3 also contain suited `_1` files from that column.
- 8 cards: E1 and E2 contain a2 `_0`, c1 `_0`, c2 `_0` and W1 `_0`; E3 contains b1 `_1`, b2 `_1` and c1 `_1`. The a1 pair itself fails the flip (seat 2 gains 4/63 and 8/63) without a proof either way.
- W11: Corollary D's a1 `_0` fails the flip (seat 1 gains 1/945), unproven. Both files survive, with different values, after a2, a3, b2, b3 and c2.
- Pairs with different values where both files survive: the Jester pair on 7 cards, the Jester pair on 8 cards, and the five W11 pairs above. The corrected files are in `repaired/`.

**Limits.** Surviving the flip is a low bar: the six 7-card survivors still fail T2 at 32 to 56 sets each (`offpath_ne7_repaired.log`). "No guaranteed gain found" is not a proof that the path play can be supported. I ran no search for sequentially rational equilibria.

Evidence: `offpath_ne7.log`, `dominated_ne7.log`, `repair_all.log`, `robust_bound.log`, `repair_summary.log`, `diag_repair_ne7_a1_1.log`. The C flips and post-flip gains were recomputed in Python from the definition for all 48 files: identical (`diag_repair_all.log`).

## 3. How independent the check is

**Shared with theory2:** `shared/RULES.md`, the file format as given in my brief, the profile files, `task3_summary.txt`, `task3_kingmaker.txt`, `task3_differences.txt`, and the REPORT text, from which I took the definitions of the Section 4.5 counts.

**Not opened:** `wz2.c`, `verify_ne.py`, any other theory2 script, any theory2 log. No file-format question arose.

**Not clean-room:** I read `shared/wizard.h` before writing my C rules engine, because it is the reference to validate against. The code is structured differently, but the trick rules were not written blind. The Python engine works on card names and was written separately.

**A shared misreading would not be caught** for anything `wizard.h` does not encode: play in seat order after the leader, the winner of trick 1 leading trick 2, the deal model (uniform, undealt cards hidden), the dealer choosing among suits only after a Wizard, bids 0 to 2 without constraint, and the scoring line.

**Rules validation** (`validate_rules.log`, `validate_rules_python.log`; `./reproduce.sh rules`), 0 mismatches throughout:
- C engine against `wizard.h`, exhaustively for the three decks: 6,821 ordered tricks of 1 to 3 cards with every trump, 13,954 legality checks.
- 300,000 random tricks and about a million legality checks for each deck and for the 60-card deck; 300,000 tricks from `shared/test_engine`.
- Python engine: 5,934 winner vectors from `wizard.h`, 6,092 legality vectors, 100,000 60-card tricks.

**Three best-response programs.** Each lets the deviator change suit, bid and card together.
1. `nashcheck.c`, `br_dp`: every (deal, own suit, own bid, own card) is played out once and filed under what the deviator has seen at his card decision; then the maximum per observation, summed and maximized per bid, then per suit. This is the same dynamic program any exact method must compute, organized as a flat aggregation rather than a level-by-level table pass.
2. `nashcheck.c`, `br_brute`: literal enumeration of complete reduced pure strategies. For each own hand, suit and bidding context, every pair (bid, complete card plan) is played against all deals. Run for all seats on the 7- and 8-card decks with no context skipped, and for seat 1 only on W11.
3. `pyref.py`: top-down recursion on card names, in Python.

**Agreement between them:**
- C and Python give identical value sums, best-response sums and verdicts on all 48 files, and on 23 random complete profiles including three W11 ones, where gains are large (`random_profiles_check.log`).
- C and Python agree on 1,146 single-entry mutants of three 7-card files.
- Brute force agrees with the dynamic program on 153 seat-by-file cases.

For W11 seats 2 and 3 the result rests on programs 1 and 3 only; literal enumeration is infeasible there.

**Negative controls** (`negative_controls.log`, `negative_controls_mass.log`; `./reproduce.sh completions controls`), run on completed files:
- One bid changed at the on-path set with the most deals, six files across the three decks: all rejected. Mover's gain from reverting: 10/9, 2, 64/63, 1/21, 2/3, 103/270 points.
- One card changed: the first choice left an equilibrium in 5 of 6 files (for example leading W1 instead of W2 from W1.W2), which I report as such; the next choices were rejected in all six.
- Every single on-path change in four files, 2,082 mutants:

| Changed entry | Mutants | Rejected | Still an equilibrium |
| --- | --- | --- | --- |
| Bid | 914 | 914 | 0 |
| Suit | 15 | 15 | 0 |
| Card | 1,153 | 481 | 672 (31 with different values) |

  In the 1,320 mutants that lower the mover's own payoff, the verifier reports exactly that loss as his gain.

## 4. Not checked, and CPU time

- theory2's finder and verifier code, the byte-for-byte rerun claim, its CPU figures, its own negative controls.
- W11 after the Jester and the Wizard turn-up: I ran no search. Whether pure equilibria exist there stays open.
- The [observed] remarks: 38 of 40 starts with different values on 8 cards, and the comparison with the paper's W11 near-equilibrium.
- "The kingmaker position of the paper's Proposition 5". Of the paper I read only the W11 deck line (3 suits x 3 ranks, 1 Wizard, 1 Jester: matches) and open problem (iv).
- Literal strategy enumeration for W11 seats 2 and 3.
- T1 at bid level and T2 outside the 7-card deck; T2 for bids anywhere; any refinement search.
- The exhaustive mutation test on W11 (too slow); W11 has four hand-picked controls.
- Sections 1 to 3 and 5 to 7 of the REPORT (other referee).

CPU used: about 6 minutes of user time, one niced process at a time. Of that, 2.4 minutes went to the Python recomputation of the dominated-card flips for all 48 files and 0.7 to the Python verification of the 18 W11 files. One of these runs outlasted the 120-second foreground limit and finished in the background.

## Files in `ext/referee2/play/`

- **Code:** `rules.h`, `validate_rules.c`, `nashcheck.c`, `pyref.py`, `compare_summary.py`, `kingmaker.py`, `mkrandom.py`, `complete.py`, `negcontrol.py`, `diag_repair.py`, `agg_logs.py`, `misc_checks.py`, `run_verify.sh`, `reproduce.sh`.
- **Data:** `onpath/` (on-path information sets with per-card payoff sums, 48 files), `repaired/` (the 48 files with seat 3's strictly dominated cards corrected; W11 ones gzipped).
- **Logs:** the `.log` files named above, plus `pyclassify.log`, `pyclassify_check.log`, `random_profiles.log`, `random_profiles_py.log`, `completions_made.log`, `completions_verify.log`, `dominated_ne7_ccheck.log`, `t1_card_all.log`.
- `./reproduce.sh clean` was run: intermediates and binaries are removed, and the other steps rebuild them.
