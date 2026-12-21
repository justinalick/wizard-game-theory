# X9: independent whole-match check of the nine-card match game M9

Worker EXACT, 2026-12-21. Everything in this directory is new; no existing file was changed.

## Question

The referee (`../REPORT.md`) checked M9 only in the last round at level scores (state 0,0,0). The
paper's whole-match numbers for M9 (`ext/matchgame/runs/m9_main.txt`) are: start seat 1 wins
0.373911 (best response 0.374188, gain 0.0277 pp), seat 2 0.318522 (0.318762, 0.0240 pp), seat 3
0.307567 (0.307810, 0.0243 pp). X9 checks every score state of M9 independently (1 + 19 + 295) and recomputes the whole-match
gains by backward induction, using only its own best-response values.

## Method

- **Profile.** The solver's strategy is needed for every state, but only state 0,0,0 of round 3
  was shipped. `ext/matchgame/mg.c` was rerun with the options of `run_m9.sh` plus `--precise`
  (12-decimal STATEX lines) and `--dump`. The dump went through a FIFO to `mawk` and was split
  into one gzip file per (round, state): 318 blocks, 985 MB. Determinism checks:
  - an `--only 0 --dumpstate 3 0 0 0` run reproduced the referee's dump byte for byte (sha256
    360efef3…, as in `../dumps.sha256`);
  - the full run's output is identical to `m9_main.txt` on every line except the added STATEX
    lines (316 STATE lines and all RESULT lines, compared with `diff`).
- **Engine: `mround.c`.** It computes, for one score state of one round, the profile value, the
  whole-match best response of each seat, and the local best response, from the dump.
  - The rules come from the referee's `../rrules.h`. The dump lookup (one stored line per
    suit-permutation orbit) follows `../laststate.c`. Only the dump's text format is taken from
    `mg.c`.
  - It adds what `laststate.c` lacks: the up-card (trump from a suited up-card; the dealer names
    trump after a Wizard; no trump after a Jester) and earlier rounds. In earlier rounds the
    terminal payoff is read from a continuation file holding the next round's values V and
    best-response values B.
  - With seat s of this round being seat s−1 of the next round, the payoffs are:

    | Output | Payoff |
    | --- | --- |
    | VALUE | seat s gets V[next][(s−1) mod 3] |
    | BRVAL | deviator d gets B[next][(d−1) mod 3], his own whole-match best response from the next state on |
    | LOCVAL | deviator d gets V[next][(d−1) mod 3] |

  - Deals that differ only by a suit permutation are evaluated once. This is exact when no
    information set has two disagreeing stored lines; such sets are counted ("NOT invariant"),
    and `--nosym` turns the reduction off.
- **Driver: `x9_match.py`.**
  - Round-3 states are checked by mround in decreasing order of reach until the CPU budget is
    spent. An unchecked state would use the solver's STATEX value and best-response value; in the
    final run every state is checked, and the log confirms that 0 continuation rows come from
    the solver. `x9_r3batch.py` runs the round-3 checks in parallel, as soon as each state's dump
    is complete.
  - Every round-2 state and round 1 is then recomputed by mround from those continuation values.
    Reach is recomputed from mround's NEXT lines.
  - If any state is unchecked, a second pass sets its best-response value to 1, which gives a
    bound that uses no solver best-response value (used in the first, partial run only).

## Validation on M6 (`m6_validation.log`)

The whole match of M6 (1 + 19 states, shipped dump `ext/matchgame/runs/m6_main_dump.txt.gz`) was
run through the same driver.
- All 20 states agree with the solver's STATEX within 4.9e-13 (values) and 4.8e-13
  (best-response values).
- The whole-match gains 1.387484e-07 / 4.884546e-07 / 2.436787e-07 equal the referee's exact
  rational results in `../m6_check_shipped_dump.log` to all printed digits. The round-1 local
  gains are 4.634e-11 / 7.903e-11 / 1.449e-10 (referee: 4.635e-11 / 7.903e-11 / 1.449e-10).
- Probability mass is 1 in every state, and there are 0 NOT-invariant sets.
- On M6 round 1, `--nosym` gives the same result.
- On M9 state 0,0,0 of round 3, mround agrees with the referee's `laststate` within about
  1e-12, and a `--nosym` value run agrees within 3e-12.

## Results on M9 (`m9_backward.log`, `m9_controls.log`)

The check was done in two stages: the 60 round-3 states of highest reach first (first report,
`m9_backward_partial60.log`), then, on the coordinator's request, the remaining 235. The final
run below uses no solver number anywhere in the backward induction.

Coverage:

| Round | States checked by mround | Reach mass under the profile |
| --- | --- | --- |
| 1 | 1 of 1 | 1 |
| 2 | 19 of 19 | 1 |
| 3 | 295 of 295 (183 with positive reach) | 1 |

The continuation files hold 295 of 295 round-3 rows and 19 of 19 round-2 rows from mround, and
0 rows from the solver.

- **Agreement with the solver.** Over all 315 states, the largest difference to the solver's
  12-decimal STATEX lines is 5.0e-13 for values (round 3, state 0,10,−50) and 5.0e-13 for
  best-response values (round 2, state 0,30,0).
  - Against the 6-decimal STATE lines of `m9_main.txt` the largest difference is 5.0e-7, which
    is rounding.
  - Every gain above 1e-12 differs from the 3-figure printed gains by at most 4.6e-3 relative,
    also rounding. The only larger relative differences are for gains of order 1e-14 (for
    example 1.2e-14 against a printed 1.21e-14), which is floating-point noise.
- **Engine checks.** All 315 runs used every stored line of their state: 166,736,998 of
  166,736,998 lines in total. Every state has probability mass 1 within 4e-15, and all 315 have
  0 NOT-invariant information sets.
- **Per-state gains.** The largest round-3 gain of any seat is 0.3928 pp (state 0,40,20,
  reach 0.0075, seat 3).

Whole match (round 1, all totals level), fully independent:

| Start seat | Win | Whole-match best response | Gain | Round-1 local gain |
| --- | --- | --- | --- | --- |
| 1 | 0.373910742453 | 0.374187912699 | 2.771702e-04 = 0.0277 pp | 2.469e-06 |
| 2 | 0.318522180059 | 0.318761705720 | 2.395257e-04 = 0.0240 pp | 1.402e-05 |
| 3 | 0.307567077488 | 0.307810466490 | 2.433890e-04 = 0.0243 pp | 1.053e-05 |

- These equal the solver's 12-decimal values to within their rounding (difference below 1e-12)
  and reproduce the paper's 0.0277 / 0.0240 / 0.0243 pp.
- Replacing the solver's best-response values at the 235 states checked last with mround's
  changed the round-1 values by at most 4e-15.
- The best response is a strategy over the whole match. In each state it is the deviator's exact
  best response given his own best-response values at the next states, so the whole-match
  best-response value is computed without any solver output except the profile itself.

Negative controls (`m9_controls.log`, rerun on the fully independent continuation; the numbers
are the same as in the partial run, `m9_controls_partial60.log`):

- **A (round 1).** Seat 1's opening bid (up-card 1, stored hand type 0, stored bid 1 with
  probability 0.99999) had half its mass moved to bid 0. Seat 1's whole-match gain rises from
  0.0277 to 0.1695 pp, and its best-response value is unchanged (difference 0).
- **B (round 2, state 0,0,10, the round-2 state of highest reach).** Seat 1's opening bid
  (up-card 6, hand types 0,1) had half its mass moved to bid 0, and the new values were
  propagated to round 1.
  - At that state seat 1's gain rises from 0.0169 to 0.0331 pp.
  - In the whole match, start seat 2's gain rises from 0.0240 to 0.0278 pp. Start seat 2 is
    seat 1 of that state.
  - Both best-response values are unchanged.
- **Thresholds.** The pass thresholds I set before the first run were "gain at least 10× the
  unperturbed gain" and "a whole-match rise of more than 0.01 pp". They were not met (6.1×;
  0.0039 pp) because the perturbed hands are rare (`m9_controls_first_thresholds.log`). The
  final test is the exact prediction: changing only the deviator's own strategy leaves his
  best-response value unchanged (< 1e-12) and lowers his value (> 1e-5). All three cases pass.

## What this does and does not show

Shown:
- The M9 profile is regenerated deterministically.
- An evaluator that shares only the rules engine and the dump format with the solver recomputes
  every one of the 315 score states. It reproduces the profile's values and the whole-match
  best-response values to 5e-13, and the whole-match gains 0.0277 / 0.0240 / 0.0243 pp. No
  solver value or best-response value enters the backward induction.

Not shown:
- **Arithmetic.** It is double precision with long-double accumulators, not exact rationals. The
  M6 validation agrees with the referee's exact rationals to 7 digits; the M9 numbers are
  reliable to about 1e-12, far below the gains.
- **Shared code.** The rules engine (`../rrules.h`) is shared with the referee. Independence from
  the solver (`mg.c`) is complete except for the dump format.
- **Profile, not equilibrium.** The check certifies the gains of the profile the solver produced
  (an approximate equilibrium with gains of about 0.02–0.03 pp), not that an exact equilibrium
  exists nearby.

## Commands

Scratch: `M=/home/jhasole/wizard-scratch/exact/m9`, `BIN=/home/jhasole/wizard-scratch/exact/bin`.

```
# engine
gcc -O3 -march=native -I.. -DRS=3 -DRR=2 -DRW=2 -DRJ=1 -o $BIN/mround_m9 mround.c -lm
gcc -O3 -march=native -I.. -DRS=2 -DRR=2 -DRW=1 -DRJ=1 -o $BIN/mround_m6 mround.c -lm
# M6 validation (dump.txt = zcat ext/matchgame/runs/m6_main_dump.txt.gz)
python3 -I x9_match.py m6 <m6 dump.txt> ../../../matchgame/runs/m6_main.txt <work> --jobs 1 --full > m6_validation.log
# M9 profile: mg.c built as in ../reproduce.sh (CF flags, -DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1 -DNP=3), run with
#   --plus 1 --ga 2 --iters 150 --check 50 --tol 6e-4 --iters-early 400 --tol-early 5e-5 --riters 200 --verb 2
#   --precise --dump <fifo> --out $M/m9_main_regen.txt      (= zcat m9_main_regen.txt.gz)
# the fifo is split per state by: { key=$1"_"$2; if(key!=last){ if(last!="") close(cmd); cmd="gzip -1 >> dumps/" key ".gz"; last=key } print | cmd }
# round 3: first the 60 states of highest reach (2 jobs), then all the rest (3 jobs); finished states are skipped
python3 -I x9_r3batch.py ../../../matchgame/runs/m9_main.txt $M/dumps $M/work 1500 2 60
python3 -I x9_r3batch.py ../../../matchgame/runs/m9_main.txt $M/dumps $M/work 7200 3
# rounds 2 and 1, comparison, whole match (--adopt-last accepts the round-3 outputs of x9_r3batch.py, see below)
python3 -I x9_match.py m9 $M/dumps $M/m9_main_regen.txt $M/work --budget 0 --jobs 3 --full --adopt-last > m9_backward.log
python3 -I x9_controls.py $M/dumps $M/work > m9_controls.log
```

**Resuming, and exit status (fixed after review, December 21, 2026).** The first version of
`x9_match.py` reused any finished per-state output. A resumed run could therefore combine new
round-3 results with round-1 and round-2 outputs computed from an older continuation (on M6,
with a continuation row shifted by 0.184, a resumed run reported 19 continuation rows from mround
but the old round-1 values), and it exited 0 even when it reported a difference of 0.184 to the
solver. (The final M9 run was not affected: the round-1/2 outputs of the partial run had been
moved away by hand.) Now:
- beside each output `r<t>_<a>_<b>_<c>.out` the driver writes `.out.key` with the sha256 of the
  engine binary, the state's dump and the continuation file; an output is reused only if its
  record matches, so a round is recomputed whenever its continuation changed;
- `x9_r3batch.py` now writes the same record beside each round-3 output (the published run
  predates this, so its 295 outputs have none). `--adopt-last` accepts a round-3 output without a
  record if it is newer than its dump file and the engine. That is provenance by modification time
  only, not proof: it writes no record, so a run without `--adopt-last` recomputes those states,
  and the verdict line says how many were adopted. The published M9 figures rest on round-3
  outputs adopted this way from the batch run logged in `cpu.log`; one of them, state 0,0,0, was
  recomputed with the fixed batch script and is identical. Earlier rounds without a record are
  always recomputed;
- the exit status is 1 if any state differs from the solver's STATEX line by more than `--tol`
  (default 1e-11; a non-finite `--tol` is refused and a non-finite value or difference fails), if a state's probability mass differs from 1 by more than 1e-9, if an
  information set has two disagreeing stored lines, or (with `--full`) if any round-3 state was
  not checked by mround; the log ends with `VERDICT: PASS` or `VERDICT: FAIL`; `x9_r3batch.py`
  exits 1 if any state failed or a worker raised an exception;
- `x9_controls.py` stops unless the baselines `r1_0_0_0.out` and `r2_0_0_1.out` carry a record
  naming the current `cont_r2.txt` / `cont_r3.txt`, and exits 1 unless every control is detected.

Check of the fixed driver: from the kept round-3 outputs (all 295 adopted), rounds 2 and 1 were
recomputed (20 mround runs, 90 CPU-s, not in `cpu.log`). The output equals `m9_backward.log`
line for line apart from the CPU line and the added `adopted` and `VERDICT: PASS` lines, and
`x9_controls.py` on that work directory reproduces `m9_controls.log` exactly and exits 0.

## CPU and memory (`cpu.log`; user+sys seconds)

| Job | CPU | Peak RSS |
| --- | --- | --- |
| mg.c M9 full run (one job) | 4395 s = 73 min | 273 MB |
| mg.c `--only 0` determinism run | 15 s | 272 MB |
| mround, 295 round-3 states (one job each) | 6663 s = 111 min (largest single job 27.5 s) | 452 MB |
| mround, rounds 1–2 (partial run with bound pass, and final run; 60 runs) | 243 s | |
| controls (two runs) | 12 s | |
| M6 validation and test runs | about 60 s | |
| **Total** | **about 190 CPU-minutes** | |

The machine was shared, with load average 6–20 on 8 vCPUs. The solver took 84 minutes of wall
time, and a single-state test took 15 CPU-s here against 4.7 s in the original run. The solver
run is one job of 73 CPU-minutes, above the 30-minute guideline. It was not split because mg.c
computes round 2 from all round-3 states and round 1 from all round-2 states within one run, and
the round-1 and round-2 strategies exist only after a full run. Every mround job is under
30 CPU-seconds. The second round-3 batch (235 states, 3 jobs in parallel) took 88 CPU-minutes and
about 40 minutes of wall time.

## Files

- `mround.c`, `x9_match.py`, `x9_r3batch.py`, `x9_controls.py`: the engine and drivers.
- `m9_main_regen.txt.gz`: the regenerated solver output with STATEX lines (sha256 of the unzipped
  file 96221b0d…), the SOLVER_OUT argument of `x9_match.py` (unzip first).
- `m9_backward.log`, `m9_controls.log`: the final, fully independent run.
- `m9_backward_partial60.log`, `m9_controls_partial60.log`, `m9_controls_first_thresholds.log`:
  the first, partial run (60 round-3 states).
- `m6_validation.log`, `cpu.log`. The `*.err` files hold the driver's `/usr/bin/time` line.

## Scratch left behind

`/home/jhasole/wizard-scratch/exact/` (about 1 GB) is left in place for the coordinator to
decide on:
- `m9/dumps` (985 MB): the per-state M9 dump, which can be regenerated in about
  73 CPU-minutes.
- `m9/work` (about 2 MB): the mround outputs of all 315 states. `work/partial60` holds the
  partial run's round-1/2 outputs.
- `bin` (0.2 MB): the binaries.

The X1 profiles and the M6 work directories were deleted.
