# Independent checks of W24 and W28

The referee evaluator in [../mini/refeval.c](../mini/refeval.c) enumerates physical
deals for a single upcard, walks legal histories using its own rules, and computes
one best response per seat. It reads the regenerated profile from the solver's
nine-significant-digit CSV dump. The production settings come from
[../../../scale/reproduce.sh](../../../scale/reproduce.sh).

The solver's certificates give each root's contribution to the whole round. The
evaluator conditions on the upcard. The comparison multiplies its results by the
root probability before comparing all three values, best-response values, gains,
and NashConv against the published eight-decimal certificate. The tolerance is
`1e-7` points. The log also reports differences on the conditional scale.

## Coverage

| Deck | Upcard root | Checker | Largest absolute difference, weighted | Source |
|---|---|---|---:|---|
| W11 | All roots, preflight | `refeval.c` | 4.59e-9 | [Before W24 Jester](before_w24_r6.refeval.json) |
| W24 | Suited, prior check | `refeval.c` | 4.90e-9 | [Original referee result](../scale/out/w24_refeval_suited_rank0.json) |
| W24 | Jester (6) | `refeval.c` | 4.94e-9 | [Checker output](w24_r6.refeval.json) |
| W24 | Wizard (5) | `refeval.c` | 5.16e-9 | [Checker output](w24_r5.refeval.json) |
| W28 | Suited (0) | `refeval.c` | 5.11e-9 | [Checker output](w28_r0.refeval.json) |
| W28 | Jester (7) | `refeval.c` | 4.72e-9 | [Checker output](w28_r7.refeval.json) |

The regenerated solver certificates matched their published files byte for byte.
The maximum difference among the four new comparisons was 5.16e-9 weighted
points. The maximum on the conditional scale was 6.61e-8. Coverage includes all three W24
upcard classes when combined with the prior suited check. The W28 Wizard root
and the larger decks still lack an independent check here. The comparisons apply
to the published profiles, with three seats and hand size two.

The W24 Jester and Wizard checks each enumerated 9,085,230 deals. The Jester
check took 500 CPU seconds and peaked at 790 MiB RSS. The Wizard estimate was
3.55 GiB for the main arrays. It took 525 CPU seconds and peaked at 2.48 GiB RSS.
Both W28 checks enumerated 26,640,900 deals. The suited and Jester checks took
1,453 and 635 CPU seconds and peaked at 1.10 and 1.39 GiB RSS, respectively.

Weighting the three W24 conditional NashConv results by `20/24`, `2/24`, and
`2/24` gives 0.004222137565 points per round. The total from the published
root certificates is 0.00422216. The absolute difference is 2.24e-8 points.
[Published deck total](../../../scale/out/summary.json)

## Negative control

In a separate W11 run, the checker measured a reach of 0.006060606061 for
one first-seat bid decision (CSV line 47). The perturbation changed the bid
distribution from `[0, 0.000490818677, 0.999509181]` to `[1, 0, 0]`.
The checker measured a loss of 0.181803308489 points for that seat.
NashConv increased from 0.008033929371 to 0.203200031636.
[Changed entry](negative.entry.json) · [Commands and output](negative.log)

## Reproduction

From the repo root, with GCC and Python 3:

```sh
nice -n 10 sh ext/referee2/small/x2/smoke.sh > ext/referee2/small/x2/smoke.log 2>&1
nice -n 10 sh ext/referee2/small/x2/run.sh w24_r6 w24_r5 w28_r0 w28_r7 negative > ext/referee2/small/x2/run.log 2>&1
```

[build.log](build.log) and [run.log](run.log) record the individual commands, CPU
and wall seconds, and peak RSS in KiB. Compilation and the timed commands used
58.2 CPU-minutes. Each larger check is preceded by a W11
all-roots run. It regenerates the committed W11 certificate byte for byte and
reproduces the saved independent values and gains at their recorded precision.

The recorded run completed all four comparisons and the negative control. It
then exited 2 because the runner was edited in place to resolve relative
scratch paths while the shell was still reading it. The edit affected the
runner's path setup. `sh -n ext/referee2/small/x2/run.sh` passed, and a fresh
`sh ext/referee2/small/x2/run.sh negative` run with a separate
`WIZ_X2_OUT` exited 0 and reproduced the negative-control JSON apart from CPU
timing. The final solver uses a shorter name for the temporary
strategy file than the one used when the four checks were compiled. The
strategy format and numerical code are the same.

Temporary files go under `$HOME/wizard-scratch/scale`, configurable with
`WIZ_X2_SCRATCH`. `WIZ_X2_OUT` sets the directory for build and result logs.
Runs are deterministic and the script discards the strategy tables and CSV dumps
after use. The checker runs one job at a time under a 5 GB address-space limit
and a 29-minute CPU limit, with a memory estimate from the size of each dump.

## Scratch and strategy-write smoke test

The smoke test extracted the tracked inputs with `git archive HEAD` and
overlaid the working-tree changes to the scale scripts and solver. The regenerated
`wz2.c` matched the working tree. The generated-source diff consists of the POSIX
includes and the strategy writer. The W11 certificate matched the committed
[W11 certificate](../scale/out/w11_all_cert.json) byte for byte.

A `--savebest` output path pointing to `/dev/full` exited 1 with no result JSON.
A 64-block file-size limit also forced a write failure. The solver exited 1,
preserved the previous snapshot, and removed its partial file. A save with a
241-character output basename succeeded. The timing, solve, and certificate
scripts worked with a scratch path containing spaces. The
`reproduce.sh` real-deck block, using two W11 roots and one iteration per root,
removed its private directory and preserved the existing items in the scratch
directory. See [smoke.log](smoke.log).

The real-deck scripts accept `WIZ_TMP`, with the default
`$HOME/wizard-scratch/real60`. A successful standalone solve retains its best
snapshot for the certificate script. Replacing a snapshot temporarily requires
space for both copies. The smoke test uses W11 for the script entry points.
