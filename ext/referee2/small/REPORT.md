> Referee report returned as text by the small-games referee on December 14, 2026; filed by the coordinator unchanged apart from this note.

# Referee report: mini certificates (ext/mini) and the paths larger decks depend on (ext/scale)

Referee directory: `ext/referee2/small/`. Work done Dec 14, 2026, 05:10 to 05:46 UTC. Every command is in `reproduce.sh` there (the record of what was run; it was not re-executed as a whole).

**Bottom line.** No certificate I could test failed. One description is wrong: `wz2.c` has no 32/64-bit switch, it is 64-bit at every deck size. Both mini certificates hold to 1e-11 under an evaluator and best response that I wrote from RULES.md and that read only a text dump of the profile. The W24 suited root holds under the project's brute force and under my own evaluator. The W24 Wizard and Jester roots, W28 to W36 and the 60-card runs remain unchecked by independent code.

## 1. Verdict table

| # | Claim | Claimed | Referee | Verdict |
|---|---|---|---|---|
| A1 | A copy of `mz.c` with a dump reproduces `out/m9r3_F.json` | file | 39 of 39 non-timing fields identical, iteration log identical; unmodified rebuild has the md5 of the agent's binary | CONFIRMED |
| A2 | M9 round 3, run A: NashConv | 0.001012 | 0.001012290341 (solver, 17 digits: 0.001012290337) | CONFIRMED |
| A2 | gains seat 1 / 2 / 3 | 0.000344 / 0.000374 / 0.000295 | 0.000343988 / 0.000373544 / 0.000294758 | CONFIRMED |
| A2 | values | 29.8922 / 29.1403 / 28.3835 | 29.892185045589 / 29.140305284283 / 28.383523533853 | CONFIRMED |
| A2 | best-response values | 29.89252903 / 29.14067883 / 28.38381829 | 29.892529033289 / 29.140678828469 / 28.383818292307 | CONFIRMED |
| A3 | M9 round 2, run A: NashConv; values | 0.000197; 19.5802 / 22.4238 / 26.7826 | 0.000197270628; 19.580178497995 / 22.423783451849 / 26.782583808480 | CONFIRMED |
| A, extra | Run A statistics, both rounds (all three make bid, bid sums, made bid by seat, bid distributions) | 6-decimal fields of the JSON | identical in every digit | CONFIRMED |
| A4 | Negative control raises my NashConv | n/a | 0.001012 to 0.161727 after one line changed; own-value loss predicted from Q-values 0.089285714286, observed the same | control works |
| B6 | W24 suited root (260 iterations): conditional NashConv; values | 0.00359; 15.392 / 19.166 / 21.322 | regenerated certificate byte-identical to the agent's; brute force 0.00359344, 15.39175403 / 19.16627646 / 21.32176551; my evaluator 0.003593438, 15.391754028 / 19.166276461 / 21.321765506 | CONFIRMED |
| B6 | W24 deck total 0.004222 | 5 x 0.00059891 + 0.00068247 + 0.00054514 | suited part (0.002995) confirmed; arithmetic reproduced | Wizard and Jester roots NOT CHECKED |
| B7 | "Above 32 cards the solver switches to 64-bit card sets" | as stated | no switch exists; 32-bit build, 64-bit build and a high-bit 64-bit build agree exactly on W24 | description WRONG; arithmetic CONFIRMED on W24; decks above 32 cards NOT CHECKED |
| B8 | Round splits by upcard; suited upcards are one game up to relabelling ranks | Section 2.1 | argument is right, for strategies too; brute force on suit 2, rank 2 with relabelled strategy equals upcard 0 in all 8 decimals | CONFIRMED |
| B9 | Cost law, suited root, fast evaluation | exponent 4.04 (s.e. 0.01), 5.8 s at 60 cards | exponent 4.039 (s.e. 0.015), a = 3.83e-07, 5.84 CPU-s per iteration | CONFIRMED |
| n/a | W20 total 0.000856 | 4 brute-force upcards | arithmetic reproduced from the agent's files both ways; profile not regenerated | NOT CHECKED |
| n/a | W28, W32, W36 certificates; 60-card roots (added to the report at 05:26) | 0.003 to 0.004 | nothing run | NOT CHECKED |

Differences to the solver's 17-digit numbers: round 3 values 1.3e-12, best responses 8e-13; round 2 values 1.1e-11, best responses 2.5e-12. Differences to the agent's 8-decimal files are at most 4.4e-9, which is the rounding of those files.

## 2. Discrepancies

1. **No width switch.** `mkwz2.py` (lines 25 to 30) replaces every `uint32_t` by `cmask`, every `1u<<` by `MB1<<`, and adds `typedef uint64_t cmask;` unconditionally. The W16, W20 and D24 builds that the brute force checked already ran this code. Above 32 cards the only new thing is that bits 32 to 63 are populated. REPORT.md Section 2.2 says this correctly; the Section 4 sentence ("above 32 cards that code runs with 64-bit card sets, a path the original never exercised") still misleads in the 05:45 version.
2. **First negative control changed nothing.** The highest-reach pure trick-2 decision of seat 1 (reach 0.003012) is payoff-irrelevant: flipping it left every number unchanged to 12 decimals, as it must. I then chose the decision from Q-values. Flip: NashConv +0.1607. Moving probability 0.001 at the same line: NashConv +1.607e-04, exactly linear.
3. **ext/scale moved while I worked.** `wz2.c` and `mkwz2.py` changed at 05:06, 05:23 and 05:38; REPORT.md at 05:26 and 05:45. My checks use the 05:23 version (md5 93d6aa89..., kept in `scale/src/`). It reproduces the 04:24 W24 certificate byte for byte and adds one field (`iterations_run`) to `result.json`. `bin/w24` was no longer in `ext/scale/bin`.
4. **Stale sentence in REPORT.md Section 4 (05:45):** "Nothing above 36 cards was solved" stands beside the 60-card run. The other stale statements I saw at 05:26 were fixed by 05:45.
5. **`naive_sub.c` is not rule-independent of the solver:** both use `wizard.h`. It also cannot run above 32 cards (`uint32_t` hand masks, `1u<<c`) and its keys break from 30 suited cards up (5-bit fields).
6. **The 60-card prediction, compared with the agent's later runs.** Fit: 5.84 s per iteration. Their files give 5.58 (16.74 s over 3 iterations) and 4.22 (168.89 s over 40). Not like for like: two tables instead of three, 4 Wizards and 4 Jesters.
7. **Precision of the W24 comparison** is set by the 9-digit CSV: my evaluator is within 8.5e-10 (values) and 1.2e-9 (best responses) of the solver's 10-decimal figures; the brute force within 4.8e-9.

## 3. How independent each check is

- **A2, A3 (strong).** `mini/refeval.c` shares no code with `mz.c` or `naive.c`. It enumerates physical deals, walks each deal history by history, and gets best responses by backward induction over the responder's decision levels. The solver uses a public tree with hand vectors.
  - Rules: `mini/rw_rules.h`, written from RULES.md, equals `wizard.h` exhaustively on M9 (2,016 tricks, 13,509 legality cases), T11, W20, W24, D24 and the 60-card deck (1,026,600 tricks, 12.1 million legality cases), 0 mismatches.
  - Its full-tree terminal counts equal the agent's: 14,312,448 and 6,040,008.
  - A missing dump line is fatal and never occurred (3.16 million lookups in round 3); the legal action set was compared with the dump line at every lookup.
  - Round 2 is played on all 9 physical turn-ups with true trumps; only the lookup key is suit-swapped, and the best responder's information sets keep the true turn-up.
- **Not independent in A:** the dump is written by the solver's own `get_strat` call (the point of the exercise), and I read `mz.c` for conventions. Two Wizards in one hand are one action; purification (0.05 in round 3, 0.01 in round 2) applies at every level; unvisited rows are uniform. The dump has 1,125,084 lines (round 3) and 36,916 (round 2).
- **A5, `naive.c` against `mz.c`.** No shared rule code, data structures or traversal. Shared by design: the hash that defines test profiles (`smix`, `hwgt`, key layout), the suit swap with suit 0, type-level information sets, deck macros from `wizard.h`.
  - Same author, same reading of RULES.md, but I found no common error. Jester lead: both take the first non-Jester card. Two Wizards: first wins in both. A Wizard after a suited lead keeps the obligation to follow in both.
  - Untested anywhere in ext/mini: the all-Jester trick (every mini deck has one Jester; `mz.c` refuses more).
  - What `naive.c` could not see: purification, uniform fallback rows and the best-checkpoint restore. My check exercises these for the two run A profiles.
- **B6.** The brute force shares `wizard.h` and the CSV conventions with the solver. My evaluator reading the same CSV is a third implementation: it agrees with `eval` and `naive_sub.c` on W11 and on T11 (3x2 + 2 Wizards + 3 Jesters, all-Jester tricks possible), all roots, to 4e-9, and on W24 turn-up 0 (9,085,230 deals). The agent's own D24 brute force (05:04) is the other 24-card check; mine is the first on W24.
- **B7.** Same source with 2 lines changed (32-bit) or 24 lines (cards on bits 40 to 63). Against the shipped build: 90 log numbers, 20 result fields, both certificates and the 6,388,161-entry strategy table (md5) identical. One deliberate 32-bit cast in the high-bit build sends all values to 0. Only `solve` and `eval` were exercised.
- **B8.** The map preserves suit, special type and within-suit order, so chance, legality, winners and payoffs correspond. Any profile maps to its image with the same values and best-response values. Caveat: rank statements hold for rank among trumps still in play; `rules.py` does it that way.

## 4. Not checked, and cost

- Not checked: W24 Wizard and Jester roots (brute force exceeds 1 GB); W20 regeneration; W28 to W36; any build above 32 cards; the 60-card roots; mini runs B, C, X1 to X3, M12, W11, D10; `stats`, `dump`, `hitprob`, `biddump` in the high-bit build.
- CPU: 593 s in `cpu_ledger.csv`, plus about 1.5 minutes of compilation and small scripts not recorded (estimate): about 12 CPU-minutes. Peak memory 662 MB. Compute jobs ran one at a time under `nice -n 5`; compilations overlapped a running job a few times.
- Two deviations from the brief:
  - I created and removed two scratch items under `/tmp` (a re-run of `mkwz2.py` on copies, a temporary md5 file).
  - My directory holds 658 MB, about 640 MB of it regenerable dumps and tables listed in `LARGE_FILES_MANIFEST.txt`. `rm` is blocked here, so I left them.
- No git, no network, nothing written under ext/mini or ext/scale.

Files are in `ext/referee2/small/`:
- `reproduce.sh`
- `cpu_ledger.csv`
- `LARGE_FILES_MANIFEST.txt`
- `mini/mz_dump.c`
- `mini/refeval.c`
- `mini/rw_rules.h`
- `mini/out/compare_mini.txt`
- `mini/out/m9r3_F.dump`
- `mini/out/negctl_flipq.txt`
- `scale/out/compare_w24.txt`
- `scale/out/compare_width.txt`
- `scale/out/refit.txt`
- `scale/src/` (snapshot and the width variants)
