> Referee report returned as text by the round-1 referee on December 14, 2026; filed by the coordinator unchanged apart from this note. The coordinator asked the referee to stop after about 50 minutes; one check was left undone (Section 5).

# Referee report on ext/theory2, round 1 (REPORT.md Sections 2, 3, 5)

Referee: referee2/r1, December 14, 2026. All code, logs and outputs are in `ext/referee2/r1/`. I was stopped by the coordinator before one last check; it is listed as NOT CHECKED.

## 0. What is wrong (lead)

No error in any of the 12 profiles, in any exact seat value, or in the proofs of Lemma 1, Lemma 2 and Theorem 3. Four things do not hold as written:

1. **The dealer's maximum in the Section 3.3 range table is not the maximum of family F.** It is right on the report's two grids and wrong off them. I found and fully verified an exact, tie-free equilibrium of F with a larger dealer value.
2. **"There either bid is optimal" (40 tie profiles in twenty-fourths) is misleading.** Those 40 profiles are equilibria only if the tied bid is a pass. With bid 1, none of the 40 is an equilibrium.
3. **Corollary 4 (and headline 4) is stated without a hypothesis its proof needs.**
4. **One last digit in the Section 2.4 width table is wrong** (double rounding).

Details with numbers are in Section 2.

## 1. Verdict table

| Claim | Verdict | Evidence |
| --- | --- | --- |
| n=3 A: equilibrium, margin 1/7315, values 1819415/97527, 1896515/97527, 2396510/97527 | CONFIRMED | `step2_judge.log`, `step2_compare.log` |
| n=3 B: equilibrium, margin 4/1071, 3 values | CONFIRMED | same |
| n=3 C: equilibrium, margin 33/3059, 3 values | CONFIRMED | same |
| n=4 A: equilibrium, margin 1/7315, 4 values | CONFIRMED | same |
| n=4 B: equilibrium, margin 57/11942, 4 values | CONFIRMED | same |
| n=4 B': equilibrium, margin 1/623, 4 values | CONFIRMED | same |
| n=5 A: equilibrium, margin 1049/174405, 5 values | CONFIRMED | same |
| n=5 B: equilibrium, margin 1181/2806594, 5 values | CONFIRMED | same |
| n=5 B': equilibrium, margin 281/68684, 5 values | CONFIRMED | same |
| n=6 A: equilibrium, margin 743/213213, 6 values | CONFIRMED | same, plus `step2_sample.log` |
| n=6 B: equilibrium, margin 541/487179, 6 values | CONFIRMED | same |
| n=6 B': equilibrium, margin 1/1386, 6 values | CONFIRMED | same |
| Section 2.3 tables: 54 fractions, 123 six-digit decimals (values, difference rows, all-deal rows), margins table, information-set counts, 0 ties, dealer gain 0, 13/19/22 indifferent types | CONFIRMED, digit for digit | `step2_compare.log` |
| Section 2.2: dealer rules in the files match the words for A, B, B', C, including the non-monotone spade rule of B' (n=5: 9 and 10; n=6: 8 to Queen); thresholds; Wizard-holder values; Wizard rule strictly forced | CONFIRMED | `step2_compare.log` part (c) |
| Low suited dealer exactly indifferent among the three other suits, n >= 4 | CONFIRMED on all 9 profiles; the stated reason is right | `step3_indiff.log` |
| Section 2.4 scan: 24, 18, 21 equilibria; 16, 12, 15 value vectors; widths | CONFIRMED (63 of 63 exact value vectors reproduced), except one last digit | `scan24_n4/5/6.log`, `scan24_extremes.log` |
| 4(a) 113 of 225 subset conventions, 14 of 26 classes | CONFIRMED two ways | `step4_fam12.log`, `step4_fam_full.log` |
| 4(b) the 14 rows of Section 3.3 | CONFIRMED (values, thresholds, one per class) | `step4_fam12.log` |
| 4(c) minima and maxima on the grids of twelfths and twenty-fourths; three extreme profiles | CONFIRMED on both grids | `step4_fam12.log`, `step4_fam24.log`, `step4_fam_full.log` |
| 4(c) the same numbers read as the range of family F | **WRONG for the dealer's maximum** | `probe_argmax.log`, `exact_regions.log` |
| 4(d) 20,769 of 207,025 in twelfths; 972 classes; 163 value vectors; 0 ties | CONFIRMED | `step4_fam12.log` |
| Twenty-fourths: 364,235 of 8,555,625; 15,777 classes; 40 with a tie at (w, j) = (1, 7/8) | CONFIRMED only with the tied bid resolved to pass | `step4_fam24.log`, `step4_ties24.log` |
| "there either bid is optimal" for the 40 tie profiles | **WRONG as implied** | `step4_ties24.log` |
| Lemma A | CONFIRMED (proof read; 528 full profiles agree with the cell method) | `step4_fam_full.log` |
| Proposition B | CONFIRMED when there is no tie; silent on ties | same, `step4_ties24.log` |
| Ten bidding rules, rule map 13 x 13, Section 3.2 table | CONFIRMED; I also show the list is complete for F | `step4_fam12.log`, `exact_regions.log` |
| Own suit better by at least 5/29 over all pairs of cells | CONFIRMED (also on grids up to 1/96) | `step4_fam12.log`, `probe_grid.log` |
| All-deal columns of the range table | CONFIRMED on the grids; A's all-deal values recomputed by me | `step4_alldeal.log` |
| Outside F: best reply returns to the own-suit rule in one or two steps [observed] | CONFIRMED under my reading (12 starts) | `step4_outsideF.log` |
| Lemma 1 | No gap found | Section 2.5 below |
| Lemma 2 | No gap found; numerical test passes | `step5_convex.log` |
| Theorem 3 | No error found; four own tests pass | `step5_theorem.log` |
| Corollary 4 | Proof idea right; **statement lacks a hypothesis** | Section 2.3 below |
| Section 5 "verified instances": 12 points, values, identical bid tables, affine interpolation, slopes, e = 1/3 not an equilibrium | CONFIRMED, every exact value | `step5_segments.log` |
| My verifier rejects non-equilibria | 7 of 7 rejected for the right reason; 1 harmless change accepted | `step6_negative.log` |

## 2. Discrepancies, numbers side by side

### 2.1 Dealer's maximum over family F (Section 3.3, headline 3)

| | Report | Referee |
| --- | --- | --- |
| Dealer's maximum | 799020/32509 = 24.578424 | 799220/32509 = 24.584577 |
| Where | Wizard holder always clubs; Jester holder clubs 3/4, others 1/12 each | Wizard holder always clubs; Jester holder clubs 5/6, others 1/18 each |
| Width of dealer's range | 5870/97527 = 0.060188 | 6470/97527 = 0.066341 |
| All-deal maximum (hand arithmetic from the two fractions) | 5664742/292581 = 19.361278 | 5664862/292581 = 19.361688 |

- The new profile was rebuilt as a full 59-card profile and passed the general verifier with all three engines, plain enumeration included: equilibrium, no tie, smallest margin 1/7315, seat values 1819415/97527, 632305/32509, 799220/32509 (`probe_argmax.log`).
- It is on the grid of 36ths and 72nds, not on 12ths or 24ths. That is why "both grids give the same minima and maxima" held.
- The report hedged this ("a maximum could sit at a cell corner off the grid"). The hedge is now a fact.
- 799220/32509 is the exact dealer maximum over F: the dealer's value depends only on the four suits' bidding rules and the common Wizard-holder value; the ten rule regions are exact polygons that tile the unit square (areas sum to exactly 1); the only rule combination with a larger value (24.585704) is infeasible (`exact_regions.log`).
- Side effect: at this profile seat 1 has exactly A's value 1819415/97527. "A is the only grid point attaining it" is true on the two grids, not in F, for seat 1.
- Seats 1 and 2 (both ends) and the dealer's minimum: unchanged on grids of 36ths, 48ths and 60ths (`probe_grid.log`). Not proved off-grid.

### 2.2 The 40 tie profiles in twenty-fourths

The tie is seat 2 holding the King of the named suit after seat 1 bid 1.

| Tied bid | Wizard holder's value of that suit | Equilibria among the 40 |
| --- | --- | --- |
| pass | 2380/87 = 27.356322 | 40 |
| bid 1 | 45130/1653 = 27.301875, below 45140/1653 of another suit | 0 (dealer gains 10/1653) |

So 364,235 holds for one tie-break and becomes 364,195 for the other. Proposition B needs a tie-breaking convention to be well defined at such points.

### 2.3 Corollary 4 and headline 4: missing hypothesis

The proof says "the strict inequalities of Lemma 1 survive, the bids stay R". That needs that no information set goes from probability zero to positive. It holds if the Jester rule is perturbed inside its support, or if the suit receiving new weight is already named by at least n cards (the hypothesis of Theorem 3). The corollary and the headline state neither. All twelve profiles satisfy it (13 to 30 cards name each suit), so the conclusion drawn for them stands. I did not construct a counterexample.

### 2.4 Section 2.4 width table, n=6, seat 5

Report 0.2697. Exact width 1312171699/4866207192 = 0.26964978, which rounds to 0.2696 (`scan24_width_n6_seat5.log`).

### 2.5 Smaller points

- Section 3.3 bullet "the dealer's minimum: the Jester holder always names one suit and the Wizard holder one other suit": those 12 profiles attain it, and so do 24 other grid equilibria (36 in total in twelfths, as theory2's own `task2_ranges.txt` says).
- File format: the dealer's mask rows carry his optimal bid for every card, also for cards that never name the suit. The description I was given said probability-zero sets carry mask 0. No effect on any claim. With that convention my forward induction regenerates all 12 profile files byte for byte (`step5_rebuild.log`).
- Theorem 3, "with the bids R": R is defined for seats 1 to n-1 only; the dealer's own bids must be his optimal ones. Trivial to add.
- Proof reading, why I believe each step: Lemma 1 is the definition of a weighted count. Lemma 2: the forms of seat i depend only on earlier bids, a strict sign at two points holds on the segment, and with n positive weights the set of reachable information sets does not depend on the weights. Theorem 3: the dealer's value of a suit depends only on R, so every suit in the union of supports stays optimal; values are linear in the rule. On every tested segment the dealer's value is constant.

## 3. Tests of the theorem and controls

- Covered cases, all equilibria with identical bids and exact affine values: n=3 (Jester and Wizard rules both changed), n=4 (Jester rule and low-card rule), n=5 (low-card rule of B', Jester rule), n=6 (Jester rule toward diamonds and clubs).
- Hypothesis matters: the n=5 perturbation made 20 times larger changes the bids; the end point is still an equilibrium with its own bids, the mixture with bids R is not.
- Not covered: (A+B)/2 for n = 3, 4, 5, 6 and (B+B')/2 for n=4. None is an equilibrium, with forward-induction bids or with either end's bids. For n=3 the Wizard holder gains 80/1653.
- Negative controls: bid flipped at the closest information set (loss 5/130036 points, detected), bid flipped deep in the tree, dealer bid flipped, "B0" (gain 30/551, as theory2 reports), low card naming its own suit, B's rule with A's bids, a family-F profile with a gap of 10/1653.

## 4. How independent this check is

- Shared with theory2: `shared/RULES.md`, the equilibrium definition and file format from my brief, the 3/7 test, forward induction.
- Not opened: `r1core.h`, `r1eq.c`, `r1grid.c`, `r1verify.c`. Disclosed: I displayed `scan_conventions.sh` (shell driver, to read log labels) and the first lines of `check_grid_sample.py` (driver, after my own check was done). Neither holds rule logic. I had read `shared/wizard.h` before writing my winner function.
- Three engines of mine fill the same tables:
  - m1: enumerate prefixes, later seats in closed form. For the last seat and the dealer this is structurally the same as theory2's verifier.
  - m2: plain enumeration of all ordered deals.
  - m3: no deal enumeration; counts injective seat-to-card maps by a DP over cards. Different algorithm from theory2's finder, similar in spirit.
- Each uses its own encoding of the trick rule; all three match `shared/wizard.h` on 2,000,000 random tricks and all 780,216 three-card tricks, and the plain one matches `crosscheck.py` on 300,000.
- Agreement: m1 = m2 = m3 byte for byte for n = 3, 4, 5 (9 profiles). For n=6, m1 = m3 on all 14,868 table lines per profile, plus plain enumeration of 15 sampled information sets, all identical.
- The judge (Python, exact integers) is shared by all engines.
- A common misreading of the rules by both of us would not be caught.
- The Section 2.4 check rests on my reading of its one-sentence description.

## 5. Not checked

- **Exact extremes of seats 1 and 2 and the dealer's minimum over all of F.** `exact_ranges.py` is written and was never run (stopped by the coordinator). Only grids up to 1/60 were probed.
- n=6 by full plain enumeration: too slow; sample only.
- Whether an equilibrium exists with a suit named by fewer than n cards (relevance of the Corollary 4 gap).
- Equilibria outside F for three players, mixed bids at ties.
- Sections 4, 6, 7, 8 of the report; theory2's `task2_extremes.log`.
- All-deal levels for n >= 4 (the difference rows do not need them).

CPU used: 358 s logged in `cpu.log`, plus unlogged Python driver time that I estimate under 60 s. About 7 minutes in total.

## 6. Reproduction (run in `ext/referee2/r1/`)

| Check | Command |
| --- | --- |
| Build | `gcc -O3 -o rv rv.c; gcc -O2 -o testwin testwin.c; gcc -O3 -o fam fam.c; gcc -O2 -o alldeal3 alldeal3.c` |
| Trick rule | `./testwin 2000000; ./testwin exhaustive; ./testwin emit 300000 \| python3 -I ../../../shared/crosscheck.py` |
| 12 profiles | `./step2_tables.sh; ./step2_judge.sh; python3 -I step2_compare.py; python3 -I step2_sample.py` |
| Indifference | `python3 -I step3_indiff.py` |
| Family F | `./fam 12 > cells_12.txt; ./fam 24 > cells_24.txt; python3 -I fam.py 12; python3 -I fam_full.py; python3 -I fam.py 24; python3 -I step4_ties24.py; python3 -I step4_outsideF.py; ./alldeal3` |
| Off the grids | `./fam 36 > cells_36.txt` (also 48, 60, 72, 84, 96); `python3 -I probe_grid.py 36`; `python3 -I probe_argmax.py 36 3`; `python3 -I probe_rules.py; python3 -I exact_regions.py` |
| Section 5 | `./rv build ../../theory2/prof_n6_A.txt \| cmp - ../../theory2/prof_n6_A.txt` (each profile); `python3 -I step5_segments.py; python3 -I step5_theorem.py; python3 -I step5_convex.py` |
| Controls | `python3 -I step6_negative.py` |
| Section 2.4 | `python3 -I scan24.py 4` (also 5, 6); `python3 -I scan24_extremes.py` |

Single profile: `./rv m1 profile.txt > t; python3 -I judge.py profile.txt t`.
