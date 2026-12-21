# Sampler: the named trump after a Wizard turn-up, known voids, and two broken reproduction paths

Work package `ext/sampler`. Written by an AI agent (worker SIM of a coordinated swarm) on December 21, 2026. Not
peer reviewed. ppr = points per round. Intervals are 95% normal intervals (1.96 standard errors).

## 1. Summary

1. **The published player is unchanged.** The fix is opt-in (new player specs `MCIC`, `MCIT`, `MCIV`, `MCC`). With
   the modified `full/`, the published `MCI:10` reproduces all 3,000 games of `full/search_pooled/fresh/g_MCI10.csv`
   byte for byte. Its log also matches line for line apart from the CPU time.
2. **The fix samples correctly.** In the four-player round-1 fixture of the brief, the published sampler draws an
   impossible dealer hand 65.6% of the time (exact 38/58 = 65.5%). The fixed sampler draws none, and draws a
   dealer holding only a Wizard or Jester at 0.11864 (exact 7/59 = 0.11864). Its exact deal for known voids never
   ignored a void. The published fallback ignored voids 1,431 times in the 3,000 games (33 million sampled deals).
3. **It matters only in rounds with a Wizard turned up, and there it matters.** On 42,000 such rounds, all on
   the same deals, the published search gains +1.20 ± 0.31 ppr over H1 in the same seat. With deals conditioned on
   the named trump it gains +2.80 ± 0.30 (paired difference +1.60 ± 0.25). With the exact deal for voids added it
   gains +2.43 ± 0.30 (paired difference +1.23 ± 0.27). When the search player is not the dealer, the published
   player's edge in these rounds is +0.53 ± 0.34, against +2.3 to +2.8 ppr in other rounds.
4. **The effect on the published full-game margin is small.** Wizard turn-ups make up 14/15 × 4/60 = 6.2% of the
   rounds of a four-player game. The fix would therefore raise MCI:10's margin over H1 by about +0.08 to +0.10 ppr
   (+0.077 ± 0.017 with both fixes, +0.100 ± 0.015 with the trump fix alone). The published margin is
   +2.66 ± 0.31 on these deals. The direct full-game ablation (3,000 games per arm on the same deals) agrees
   (+0.009 ± 0.284 overall; +1.21 ± 1.13 in its 2,860 Wizard turn-up rounds) but cannot resolve so small an effect.
5. **The exact deal for voids is not an improvement in play.** Added to the trump fix, it costs −0.37 ± 0.19 ppr in
   Wizard turn-up rounds. On its own, on a second set of 24,000 such rounds (seed 8201), it changes nothing
   measurable (−0.07 ± 0.26), and on 24,000 ordinary rounds the same (−0.05 ± 0.26). It is the more correct sampler,
   but the published approximate fallback plays no worse; the cause of the −0.37 is not established.
6. **Two reproduction paths are repaired and smoke-tested from `git archive HEAD`.** `ext/ladder/reproduce.sh task1`
   exited 1 because it read uncompressed rounds files that are committed only as `.csv.gz`; it now exits 0 and
   regenerates the six committed focal files byte for byte. `ext/referee2/ladder/run_all.sh task1` called binaries
   that no stage of it builds (exit 127); it now uses the binaries its own build stage makes. All nine task-1
   reruns then match the committed files, and once `ext/ladder` is built too the compare stage reproduces
   `rerun_checks.txt` unchanged.

## 2. The sampler and the fix

`full/mc.h`, `sample_world`, deals the cards a search player cannot see uniformly at random to the other seats.
It respects the public hand sizes and the suits a seat has shown it lacks (voids). The bid-informed player (`MCI`,
pool > 0) then reweights 8K such deals by a Gaussian likelihood of the bids. Two things are missing:

- **The named trump.** After a Wizard turn-up the dealer names a suit by `choose_trump` (`full/engine.h`): his
  longest suit, ties by the larger rank sum, then the lower suit index; with no suited card, a random suit. A
  sampled deal never conditions on this. In round 1 a sampled dealer holding a plain card of another suit is
  impossible, and the published sampler draws one in 38 of 58 deals.
- **Voids.** Rejection sampling is tried 16 times. A sequential deal with random swaps then follows, which is
  approximately uniform. If that fails 8 times, the last unconstrained deal is kept, and it breaks a known void
  (counter `g_mc_ignored`, printed as `mc_voids_ignored`).

The fix lives in `full/mc.h` as `MCParams.cond`, default 0, and is chosen through new player specs in
`full/players.h`:

| Spec | Meaning |
| --- | --- |
| `MCIT:K` | MCI with deals conditioned on the named trump (bit `MC_COND_TRUMP`) |
| `MCIV:K` | MCI with the exact constrained deal for voids (bit `MC_COND_EXACT`) |
| `MCIC:K` | MCI with both |
| `MCC:K` | MC (uniform search) with both |

- **Named trump** (`sample_world_c`). If a Wizard is turned up and the searcher is not the dealer, a sampled deal
  is accepted with probability P(dealer names the named suit | his original hand). His original hand is the cards
  he holds in the sample plus the cards he has already played. The probability is 1 if `choose_trump` gives the
  named suit, 0 if it gives another suit, and 1/4 if the hand has no suited card. Rejection with these
  probabilities draws exactly from the conditional distribution. The bid-informed pool is drawn from this sampler
  and then reweighted by the bids as before. After 20,000 rejected draws the last deal would be kept and counted
  (`mc_trumpcond_gave_up`). This never happened: 0 in every run.
- **Exact constrained deal** (`sample_exact`). This runs when rejection sampling for voids fails, in place of the
  sequential deal. The unseen cards go to the other seats and to the undealt stock. Cards whose suit no recipient
  is barred from are interchangeable, so they are grouped into classes by the set of recipients allowed to hold
  them. First the matrix of class counts per recipient is drawn with probability proportional to the number of
  deals that have it, prod_k m_k!/prod_i x_ki!, with a memoized count of the completions. Then the cards of each
  class are dealt uniformly. This gives a uniform draw among the consistent deals, and it always finds one when one
  exists.
- With `cond = 0` the code path, and the random numbers it consumes, are those of the published sampler.
  `full/main.c` prints four new counters only when some player has `cond` set.

## 3. Checks (S1 and the unit tests)

**The published player reproduces committed files** (`run_all.sh identity` and the `games` stage):

| Check | Result |
| --- | --- |
| Unmodified `full/` (git HEAD), MCI:10 seed 7103, games 0–199 vs `full/search_pooled/fresh/g_MCI10.csv` | identical |
| Modified `full/`, the same 200 games; per-game file, log (apart from CPU time) and summary | identical |
| Modified `full/`, all 3,000 games of that file (the published arm of Section 4) | identical; `MCI10.log` equal to the committed `fresh/MCI10.log` apart from tag and CPU time |
| Modified `full/`, MC:10 seed 7101 games 0–99 (`fresh/g_MCU10.csv`) and MCI:10 seed 1001 games 0–99 (`seed1001/g_E2_MCI10_vs_3H1.csv`) | identical |
| `wizsim test`, binary built from git HEAD against the modified binary | identical output |

**Unit tests** (`test_sampler.c`, output in `test_sampler.txt`, about 9 CPU-minutes):

- **T1** reproduces the fixture of the brief: round 1, four players, Wizard turned up, suit 0 named, searcher in
  the second seat holding a suit-1 card, 10^6 deals per sampler. The dealer's card is one of 58 unseen cards: 13
  of suit 0, 38 plain cards of other suits, and 3 Wizards plus 4 Jesters. The exact conditional law is P(suit 0) =
  13/(13 + 7/4) = 52/59, P(Wizard or Jester) = (7/4)/(13 + 7/4) = 7/59, P(other) = 0.

  | Sampler | Impossible dealer hands | Wizard or Jester only | Suit 0 |
  | --- | --- | --- | --- |
  | published (negative control) | 0.65560 (exact 38/58 = 0.65517) | 0.12051 (uniform 7/58) | |
  | `MCIT` sampler | 0 of 10^6 | 0.11859 (z = −0.17) | 0.88141 |
  | `MCIC` sampler | 0 of 10^6 | 0.11864 (z = −0.01) | 0.88136 |

- **T2** uses the same table after all bids, through the bid-informed pool (K = 10, 200,000 worlds). The
  published pool still has impossible dealer hands in 43.2% of worlds; the fixed pool has none.
- **T3** takes 60 random decision points after Wizard turn-ups (three to six players, any hand size, random play)
  and compares card-in-hand frequencies over 20,000 worlds with an independent reference. The reference shuffles,
  rejects deals that break a void, then accepts with the named-trump probability. Maximum absolute deviation
  0.0147 (noise level about 0.012); no world broke a void or contradicted the named trump.
- **T4** takes 993 states in which rejection sampling failed. There the published fallback ignored voids in 53 of
  198,600 worlds (negative control). The exact deal had 0 violations in 198,600 worlds, and its frequencies match
  the reference in 40 such states (maximum deviation 0.0177; the published sampler in the same states 0.0167).
  The marginal frequencies therefore do not separate the two samplers.
- **A bug caught on the way.** The first version of the exact deal left out the undealt stock and so found no
  deal in rounds where cards stay undealt. The counters showed it at once: every exact deal was also counted as
  ignored. It was fixed before any run reported here, and T4 was added to catch it.

## 4. Paired ablation (S3)

All arms play against three H1 players, four players in all. Each item is paired with an all-H1 table on the same
deal, and the arms of one comparison share deals and player random streams. Scripts: `run_all.sh`; tables:
`results.txt` (from `analyze.py`).

**Full games** (seed 7103, 3,000 games per arm, the deals of the committed `fresh/g_MCI10.csv`). Rounds are pooled
within a game, with the standard error clustered by game:

| | Published MCI:10 | MCIC:10 | MCIC − MCI |
| --- | --- | --- | --- |
| all rounds, margin over H1 | +2.659 ± 0.305 | +2.668 ± 0.301 | +0.009 ± 0.284 |
| 2,860 rounds with a Wizard turned up | +0.52 ± 1.22 | +1.73 ± 1.15 | +1.21 ± 1.13 |
| of which the search seat is not the dealer (2,188) | +0.02 ± 1.29 | +1.51 ± 1.24 | +1.49 ± 1.21 |
| 42,140 other rounds | +2.80 ± 0.31 | +2.73 ± 0.31 | −0.07 ± 0.29 |

The paired difference in other rounds is noise only. The fix does not act there except through the rare exact
deal, but once the random streams part they stay apart for the rest of the game.

| Counters, 3,000 games | Published MCI:10 | MCIC:10 |
| --- | --- | --- |
| sampled deals (`mc_worlds`; for MCIC including deals rejected for the named trump) | 33,240,560 | 37,522,440 |
| rejection sampling for voids gave up | 1,454,811 | 1,601,412 |
| **voids ignored (`g_mc_ignored`)** | **1,431** | **0** |
| exact constrained deals | — | 1,601,412 |
| worlds conditioned on the named trump / draws needed | — | 1,492,560 / 5,785,160 (3.9 per world) |
| conditioning gave up | — | 0 |
| CPU seconds | 334.9 | 355.0 |

**Single rounds after a Wizard turn-up** (`wtu_rounds.c`). Each round is dealt uniformly given that a Wizard is
turned up. Hand sizes 1 to 14 come up equally often, as do the four positions of the search seat. Seed 8101,
42,000 rounds, three arms on the same deals:

| | over H1, published MCI:10 | MCIT:10 | MCIC:10 | MCIT − MCI | MCIC − MCI | MCIC − MCIT |
| --- | --- | --- | --- | --- | --- | --- |
| all (42,000) | +1.20 ± 0.31 | +2.80 ± 0.30 | +2.43 ± 0.30 | **+1.60 ± 0.25** | **+1.23 ± 0.27** | −0.37 ± 0.19 |
| search seat not the dealer (31,500) | +0.53 ± 0.34 | +2.66 ± 0.32 | +2.34 ± 0.32 | +2.13 ± 0.33 | +1.81 ± 0.33 | −0.32 ± 0.20 |
| search seat is the dealer (10,500) | +3.20 ± 0.72 | +3.20 ± 0.72 | +2.70 ± 0.72 | 0 exactly | −0.50 ± 0.46 | −0.50 ± 0.46 |
| hand size 1, not the dealer | −0.34 ± 0.20 | +0.97 ± 0.38 | +0.97 ± 0.38 | +1.31 ± 0.40 | +1.31 ± 0.40 | 0 exactly |
| hand size 2–3, not the dealer | +0.13 ± 0.42 | +1.72 ± 0.41 | +1.72 ± 0.41 | +1.59 ± 0.43 | +1.59 ± 0.43 | 0.00 ± 0.02 |
| hand size 4–7, not the dealer | −0.26 ± 0.51 | +2.12 ± 0.48 | +2.05 ± 0.48 | +2.38 ± 0.50 | +2.30 ± 0.50 | −0.08 ± 0.20 |
| hand size 8–14, not the dealer | +1.22 ± 0.60 | +3.48 ± 0.56 | +2.88 ± 0.57 | +2.27 ± 0.57 | +1.66 ± 0.58 | −0.60 ± 0.37 |

When the search player is the dealer, the trump fix does not act, and MCIT equals MCI exactly in all 10,500
rounds. That confirms the pairing. The counters for 42,000 rounds: the published MCI:10 ignored no voids;
conditioning needed 3.9 draws per world and never gave up.

**A second set, seed 8201** (24,000 rounds after a Wizard turn-up, MCIV:10 = exact void deal only): MCIV − MCI
−0.07 ± 0.26 (not the dealer −0.12 ± 0.27; the dealer +0.07 ± 0.63). This run was launched as the ordinary-round
check below with an option the program then did not read (its parser skipped `argv[1]`), so it dealt Wizard
turn-ups. The parser is fixed. `run_all.sh wtuv` gives the command that reproduces it, and the search seat's
positions are slightly unequal (18,008 not the dealer, 5,992 the dealer).

**Ordinary rounds** (`--uniform 1`, seed 8201, 24,000 rounds, hand sizes 1–15 equally often): the published MCI:10
gains +2.33 ± 0.41 ppr over H1 in the same seat and MCIV:10 +2.29 ± 0.41; paired difference −0.05 ± 0.26 (hand
sizes 12–15: −0.17 ± 0.73). The published player ignored voids 736 times in these rounds, MCIV none.

**What this shows.** The missing condition on the named trump costs the published search player most of its edge
in rounds with a Wizard turned up when it is not the dealer: +0.53 ± 0.34 ppr against H1, where the trump fix
alone gives +2.66 ± 0.32. Spread over the whole game, it costs about 0.1 ppr (0.08 to 0.10). The published full-game figures are results for the published player;
a player with the fix would score about 0.1 ppr more against H1. The exact deal for voids gains nothing
measurable.

**What it does not show.** It does not show that the search plays well after a Wizard turn-up with the fix:
its rollouts and its model of the others are still H1. It does not show whether the trump effect grows with K.
Only K = 10 was run, and the bid pool caps at 4,096 deals. Nor does it say why the exact void deal does slightly
worse with the trump fix in place.

## 5. Reproduction paths (S4)

Both were tested in a checkout made with `git archive HEAD | tar -x`, with the changed scripts copied in for
"after".

| Path | Before | After |
| --- | --- | --- |
| `ext/ladder/reproduce.sh task1` | exit 1: `reduce_rounds.py` reads `t1/rounds_*.csv`; only `.csv.gz` are committed (FileNotFoundError ×6, then gzip errors) | exit 0: the existing runs are skipped and the committed `.csv.gz` are reduced; all six `t1/focal_rounds_*.csv` identical to the committed ones. `reproduce.sh analyze` then reproduces `t1/results_t1.txt`, `t1/results_t1.csv`, `t2/results_t2.txt` and `t2/results_t2.csv` byte for byte |
| `ext/ladder/reproduce.sh heur` | `run_gen2.sh heur` reran all 16 tournaments whatever existed, then `gzip -6` refused to overwrite the committed `.csv.gz` (exit 2, checked with a dummy file; the tournaments were not rerun) | exit 0: tournaments whose `.csv.gz` exist are skipped |
| `ext/ladder/reproduce.sh pop` | reran the 343 CPU-s calibration sample, because only the joined `gen2/pop_MCI10.bin` is committed, not its chunks | skipped when `gen2/pop_MCI10.bin` exists |
| `ext/referee2/ladder/run_all.sh task1` | exit 127: it called `ext/ladder/src/wizsim` and `srcx/wizsimx`, which are not tracked and which its own `build` stage does not make (it writes `build/wizsim_ref`, `build/wizsimx_ref`) | uses `build/wizsim_ref` and `build/wizsimx_ref`, and stops with a message if they are missing. After `build`, task1 exits 0 (116 CPU-s); `compare` reports all nine task-1 reruns IDENTICAL |
| `ext/referee2/ladder/run_all.sh compare` | — | After `ext/ladder/reproduce.sh build` as well, the output equals the committed `rerun_checks.txt` (35 IDENTICAL lines). Without that build, its first two lines say DIFFERENT, because the stored binaries they compare with do not exist (`compare_reruns.sh` is not changed here) |

`reproduce.sh analyze` also runs `compare_tables.py`, which needs numpy and so failed on this machine. The README
lists numpy as a requirement.

**A consequence for the referee's comparison.** `ext/referee2/ladder/compare_reruns.sh` checks that every file
of `ext/ladder/src/` equals its counterpart in `full/`. After this change, `full/mc.h`, `full/players.h` and
`full/main.c` differ from that copy: the opt-in code has been added. Run on the working tree, that line will now
say DIFFERENT although the default player is unchanged. The checkout tests above used `full/` at git HEAD.

## 6. Files

| File | Contents |
| --- | --- |
| `../../full/mc.h`, `players.h`, `main.c` | the opt-in sampler (`MCParams.cond`), the player specs, four counters |
| `../../full/REPORT.md`, `make_report.py` | one paragraph on the new specs |
| `test_sampler.c`, `test_sampler.txt` | unit tests T1–T4 and their output |
| `wtu_rounds.c` | single-round driver (includes `full/main.c`; `--uniform 1` for ordinary deals) |
| `reduce.py` | focal chair of a `--rounds-csv` file, with the turned-up card |
| `games/` | full-game arms: `g_MCIC10.csv`, both focal-round files, logs and summaries. The published arm's per-game file is the committed `full/search_pooled/fresh/g_MCI10.csv` |
| `wtu/`, `wtu_v/`, `uni/` | single-round outputs and logs (counters, CPU) |
| `analyze.py`, `results.txt` | every number of Section 4 |
| `run_all.sh` | every command, by stage |

CPU: about 65 CPU-minutes in all: identity checks 1.5; unit tests 21, including two aborted runs and the final
run; full games 11.5; single rounds 16.2 + 5.6 + 5.9; reproduction tests 2.6. Every job stayed under 10 CPU-minutes.
