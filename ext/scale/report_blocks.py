"""report_blocks.py -- the text blocks of REPORT.md that quote numbers.  Numbers are read from the result files, so the
text cannot drift from the data; the wording was written by the agent after looking at the tables."""
import json, os, csv
def J(fn): return json.load(open(fn)) if os.path.exists(fn) else None
S = J('out/summary.json') or {}; SC = J('out/scaling.json') or {}; PM = J('out/pimc.json') or {}
def logrow(fn, it):
    for r in csv.DictReader(open(fn)):
        if int(r['iter']) == it: return r
    return None
def f3(v): return ' / '.join('%.4f' % x for x in v)
B = {}

# ---------------------------------------------------------------- 3.1 regression
r = S['w16_nosnap']
s400 = 4 * J('runs/first_w16/w16_r0.result.json')['nashconv'] + float(logrow('runs/nosnap/w16_r4.log.csv', 400)['nc_avg']) + J('runs/first_w16/w16_r5.result.json')['nashconv']
s600 = 4 * J('runs/nosnap/w16_r0.result.json')['nashconv'] + float(logrow('runs/nosnap/w16_r4.log.csv', 600)['nc_avg']) + J('runs/nosnap/w16_r5.result.json')['nashconv']
B['REGRESSION'] = f"""
Setting: my copy of the solver with the original arithmetic (no snapping, mask-based evaluation), one root at a time.
Suited root 600 iterations, Wizard root 700, Jester root 600.

| quantity | this run | `small/REPORT.md` (1283 iterations) |
|---|---|---|
| NashConv, final profile | {r['nashconv']:.6f} | 0.000485 |
| NashConv with all roots at 400 iterations | {s400:.6f} | 0.0025 |
| NashConv with all roots at 600 iterations | {s600:.6f} | 0.0014 |
| gain by seat 1 / 2 / 3 | {r['br_gain'][0]:.5f} / {r['br_gain'][1]:.5f} / {r['br_gain'][2]:.5f} | 0.00017 / 0.00027 / 0.00005 |
| values, seat 1 / 2 / 3 | {f3(r['value'])} | 17.2063 / 19.9736 / 23.3895 |
| all three make their bid | {r['stats']['all_hit']:.4f} | 0.589 |
| makes his bid, seat 1 / 2 / 3 | {' / '.join('%.3f' % x for x in r['stats']['hit'])} | 0.754 / 0.838 / 0.912 |
| CPU | {r['cpu_total']:.0f} s | 409 s |

The target of 0.002 is met. The trajectory matches the paper's at 400 and 600 iterations to the digits the paper prints.
The seat values differ from the paper's by at most {max(abs(a - b) for a, b in zip(r['value'], (17.2063, 19.9736, 23.3895))):.4f} points;
the paper's run is longer. This row is a regression check only. The trend tables below use the snapped run of W16.
"""

# ---------------------------------------------------------------- 3.2 W20
w = S.get('w20'); n0 = J('runs/nosnap/w20_r0.result.json'); n4 = J('runs/nosnap/w20_r4.result.json')
a600 = float(logrow('runs/tie_noise_experiments/w20_r4_lcfr_avg.log.csv', 600)['nc_avg']); j600 = float(logrow('runs/nosnap/w20_r5_killed.log.csv', 600)['nc_avg'])
nv = open('out/w20_naive_compare.txt').read().strip() if os.path.exists('out/w20_naive_compare.txt') else '(the brute-force check did not finish; see Section 4)'
_n = [J('out/w20_naive_%s.json' % t) for t in ('suited_rank0', 'wizard', 'jester')]
nvtot = ('%.6f' % (0.8 * _n[0]['nashconv'] + 0.1 * _n[1]['nashconv'] + 0.1 * _n[2]['nashconv'])) if all(_n) else 'n/a'
B['W20'] = f"""
The paper's W20 profile had NashConv 0.005876 after 142 iterations and no independent check.

**First attempt, original arithmetic (certified, target missed).** Suited root after 1000 iterations: {4 * n0['nashconv']:.6f} for the
four suited roots together. Wizard root after 600 iterations: {a600:.6f} for the average strategy and {n4['nashconv']:.6f} for the
current strategy. Jester root after 600 iterations: {j600:.6f} (run stopped by hand). Total about
{4 * n0['nashconv'] + n4['nashconv'] + j600:.4f} after 225 CPU-s (68 + 116 + 41). The Wizard root's average strategy was improving by 8 to 10% per 100 iterations.

**With snapping (certified, target met).** Total NashConv **{w['nashconv']:.6f}** points per round:
{w['roots']['suited']['nashconv_contribution']:.6f} from the four suited roots, {w['roots']['wizard']['nashconv_contribution']:.6f} from the Wizard root,
{w['roots']['jester']['nashconv_contribution']:.6f} from the Jester root. Gain by seat: {w['br_gain'][0]:.5f} / {w['br_gain'][1]:.5f} / {w['br_gain'][2]:.5f}.
Iterations: {w['roots']['suited']['iters']} / {w['roots']['wizard']['iters']} / {w['roots']['jester']['iters']} (S / W / J). CPU: {w['cpu_total']:.0f} s. Peak memory: {w['maxrss_MB']:.0f} MB.
Seat values: {f3(w['value'])}. The paper's profile had 15.829 / 19.416 / 22.160. The differences, up to
{max(abs(a - b) for a, b in zip(w['value'], (15.829, 19.416, 22.160))):.2f} points, are far above either certificate. They are two different
near-equilibria, as in the paper's Section 6.3.

**Independent check (exact).** `naive_sub.c` is the project's brute-force evaluator `small/naive.c` with one added option
that restricts the enumeration to one upcard. It shares no code with the solver apart from `wizard.h`. It walks every
deal of the chosen upcard, looks strategies up in a CSV dump, and computes values and best-response values by backward
induction over the information sets. It was run on the final W20 profile for four upcards: the solved suited upcard;
an upcard of another suit and rank with the relabelled strategy (this tests the isomorphism of Section 2.1); a Wizard;
a Jester. These four upcards cover all three distinct roots. The other 16 upcards are images of these under suit and
rank relabelling and were not enumerated.

```
{nv}
```

Weighted by the upcard probabilities (0.8, 0.1, 0.1) the brute-force NashConv is {nvtot}, the same as the certificate.
The brute-force evaluator knows nothing of snapping or of the fast evaluation, so this also checks both.
"""

# ---------------------------------------------------------------- 3.3 decks
def deckline(k, name):
    d = S.get(k)
    if not d: return f"- {name}: not finished."
    r = d['roots']
    return (f"- **{name}**: {d['cards']} cards, {d['deals']:.3g} deals, {d['infosets']:.3g} information sets. Total NashConv **{d['nashconv']:.6f}** "
            f"(S {r['suited']['nashconv_contribution']:.6f}, W {r['wizard']['nashconv_contribution']:.6f}, J {r['jester']['nashconv_contribution']:.6f}); "
            f"largest single-seat gain {max(d['br_gain']):.5f}. Iterations {r['suited']['iters']} / {r['wizard']['iters']} / {r['jester']['iters']}. "
            f"CPU {d['cpu_total']:.0f} s for the solves. Peak memory {d['maxrss_MB']:.0f} MB.")
B['DECKS'] = "\n".join([
    "Certified totals. Each run stops a root at the first evaluation at or below its target: 0.003 for all suited roots together, 0.006 for the Wizard root, 0.001 for the Jester root (0.0004, 0.0004 and 0.00015 for W20).",
    "", "Things to know when reading the tables.",
    "",
    "- The rows marked `cur` with 20 or 40 iterations stopped at their first evaluation, on the current strategy. Such a profile is almost pure. It meets the target, but it is a rougher object than an average strategy run for hundreds of iterations, and its conditional NashConv (0.008 to 0.02 on Wizard roots) is far above that of the W20 roots (0.0004 to 0.004).",
    "- The two W16 rows with snapping and the two W20 rows are separate runs to different targets. The tight ones are used for the trends of Section 3.5, the loose ones for the iteration counts of Section 3.4.",
    "- The suited root of W24 was slow. The NashConv of its average strategy rose from iteration 40 to 80 before it fell (`runs/tie_noise_experiments/w24_r0_fast1_snap1e-9_killed.log.csv`; the same with the mask-based evaluation). W28 needed fewer iterations than W24. Iteration counts are therefore not a smooth function of deck size.",
    "- Nothing tighter than the 0.01 target was attempted on W24 and above. The totals landed at 0.003 to 0.004 because most roots were already below their target at the first evaluation.",
])

# ---------------------------------------------------------------- 3.4 scaling
F = SC.get('fits', {}); EX = SC.get('extrapolation_60_cards_3_players', {})
def fx(k, what='exponent'): return ('%.2f' % F[k][what]) if k in F else 'n/a'
if 'core_hours_to_nashconv_0p01' in EX:
    ch = EX['core_hours_to_nashconv_0p01']; cs = EX['cpu_seconds_per_iteration_60_cards']; m = EX['model']; mem = EX['memory_GB_by_root_26_bytes_per_entry']; fp = EX['four_players_back_of_envelope']
    mk = EX.get('with_the_original_mask_based_evaluation', {})
    PESS = (780 * cs['suited_root'] + 450 * cs['wizard_root'] + 1200 * cs['jester_root']) * EX['evaluation_overhead_factor_measured'] * 2 / 3600
    ITAVG = ', '.join('%s on %s' % (v['iters_to_0p01_average_strategy_only']['suited'], k.upper()) for k, v in sorted(SC['decks'].items(), key=lambda kv: kv[1]['cards']) if v['iters_to_0p01_average_strategy_only']['suited'])
    B['SCALING'] = f"""
**Measured scaling (4-suit family).**

- CPU per iteration of one single-branch root, fast evaluation, timing-only runs from 20 to {m['largest_deck_timed']} cards: proportional to
  cards^{m['p']:.2f} (standard error {m['p_se']:.2f}). With the original mask-based evaluation the exponent is {fx('timing_suited_root_fast0_vs_cards')}.
  The fast evaluation is {SC['timing_suited_root']['32_fast0']['cpu_per_iter'] / SC['timing_suited_root']['32_fast1']['cpu_per_iter']:.1f} times faster at 32 cards.
- The Wizard root costs {m['wizard_over_suited']:.1f} times a suited root per iteration and the Jester root {m['jester_over_suited']:.2f} times ({m['ratios_from'].upper()}).
- Against the other size measures, the cost of one iteration of all three roots in the production runs grows as deals^{fx('cpu_per_iter_3roots_vs_deals')}
  and information sets^{fx('cpu_per_iter_3roots_vs_infosets')} (exponent in cards: {fx('cpu_per_iter_3roots_vs_cards')}; {F.get('cpu_per_iter_3roots_vs_cards', dict(n=0))['n']} decks).
  The solver never enumerates deals, which is why the exponent in deals is far below one.
- Iterations to the 0.01 targets do not follow a law that can be fitted. The first table lists them for the better of the
  average and the current strategy; with the average strategy alone the suited root needed {ITAVG}.
  Most roots met their target at their first evaluation (iteration 20 or 40), so those counts are upper bounds.
  The fitted exponents in the table (suited {fx('iters_to_0p01_suited_vs_cards')}, Wizard {fx('iters_to_0p01_wizard_vs_cards')}, Jester {fx('iters_to_0p01_jester_vs_cards')}) have standard errors as large as themselves.
  What the data support: no growth with deck size is visible, and the scatter between neighbouring decks is a factor of 3.
- Memory is exact: 26 bytes per table entry while solving (three tables of doubles and 2 bytes of best-response
  bookkeeping). Measured peak memory agrees: {', '.join('%s %.1f' % (k.upper(), v) for k, v in SC['memory_bytes_per_entry_wizard_root'].items() if k != 'w36')} bytes per entry on the Wizard root.
  The Wizard root of W36 ran in two-table mode: {SC['memory_bytes_per_entry_wizard_root'].get('w36', float('nan')):.1f} bytes per entry measured, 18 by formula.

**Extrapolation to the real deck: 4 x 13 + 4 Wizards + 4 Jesters, three players, hand size two.**

| quantity | value | status |
|---|---|---|
| table entries, suited / Wizard / Jester root | {EX['table_entries']['suited']:.3g} / {EX['table_entries']['wizard']:.3g} / {EX['table_entries']['jester']:.3g} | exact |
| memory to solve one root, suited / Wizard / Jester | {mem['suited']:.1f} / {mem['wizard']:.1f} / {mem['jester']:.1f} GB | exact formula, 26 bytes per entry |
| memory for the Wizard root in two-table mode (no average strategy, as run for W36) | {EX['table_entries']['wizard'] * 18.0 / 1e9:.1f} GB | exact formula, 18 bytes per entry |
| memory for the Wizard root with single-precision tables | {EX['memory_GB_wizard_root_if_single_precision_14_bytes']:.1f} GB | not implemented |
| CPU per iteration, suited / Wizard / Jester root | {cs['suited_root']:.1f} / {cs['wizard_root']:.1f} / {cs['jester_root']:.1f} s | extrapolation |
| CPU to total NashConv 0.01, central | {ch['central']:.2f} core-hours ({ch['central'] / 24:.3f} core-days) | extrapolation |
| range | {ch['low']:.2f} to {ch['high']:.1f} core-hours ({ch['low'] / 24:.3f} to {ch['high'] / 24:.2f} core-days) | extrapolation |
| pessimistic case: 780 / 450 / 1200 iterations and the factor 2 | {PESS:.0f} core-hours ({PESS / 24:.1f} core-days) | extrapolation |
| CPU with the iteration counts that took W20 to 0.001 ({S['w20']['roots']['suited']['iters']} / {S['w20']['roots']['wizard']['iters']} / {S['w20']['roots']['jester']['iters']}) | {(S['w20']['roots']['suited']['iters'] * cs['suited_root'] + S['w20']['roots']['wizard']['iters'] * cs['wizard_root'] + S['w20']['roots']['jester']['iters'] * cs['jester_root']) * EX['evaluation_overhead_factor_measured'] / 3600:.1f} core-hours | extrapolation |

Assumptions behind the CPU figures, in order of how much they could be wrong:

1. *Iterations.* Central: the iteration counts of the largest solved deck ({EX['iterations_central']['suited']} / {EX['iterations_central']['wizard']} / {EX['iterations_central']['jester']} for S / W / J).
   Low: half of that. High: three times the largest count seen on any solved deck ({EX['iterations_largest_seen']['suited']} / {EX['iterations_largest_seen']['wizard']} / {EX['iterations_largest_seen']['jester']}).
   Pessimistic case: three times the worst count seen on any deck under any protocol, that is 260 for a suited root judged on its average strategy (W24),
   150 for a Wizard root (W20, to the tighter target) and 400 for a Jester root (D24, target not met).
   Regret minimization has no convergence guarantee with three players. A root that stalls, as W20 did before snapping, would break even that.
2. *Special cards.* The real deck has four Wizards and four Jesters, the family here has two of each. The high end carries a factor 2 for this and for sizes never run.
   Section 3.7 has the one measurement: on D24 the Jester root had not met its target after 400 iterations. If the Jester root of the real deck needed 400 iterations, that alone would add {400 * cs['jester_root'] / 3600:.1f} core-hours.
3. *Cost per iteration.* The power law is extrapolated from {m['largest_deck_timed']} to 60 cards, a factor {60.0 / m['largest_deck_timed']:.2f} in cards. Low and high move the exponent by two standard errors.
4. *Evaluations.* A factor {EX['evaluation_overhead_factor_measured']:.2f} on top of the iterations, as measured on the solved decks. A final certificate with the mask-based evaluation costs more than this at 60 cards (its exponent is higher) and is not included.

With the original mask-based evaluation instead of the fast one, one iteration of all three roots would cost about
{mk.get('cpu_seconds_per_iteration_three_roots_60_cards', float('nan')):.0f} s instead of {cs['three_roots']:.0f} s.

So the measured distance is this. The 60-card round of hand size two for three players does not need the 2.4 x 10^11
deals to be enumerated. With the method of this report it needs about **{mem['wizard']:.0f} GB of memory** for its largest
root and **CPU between {ch['low']:.1f} and {ch['high']:.0f} core-hours, or about {PESS:.0f} core-hours ({PESS / 24:.1f} core-days) in the pessimistic case**. The memory is exact. The CPU is an extrapolation and has not been
tested above {max(v['cards'] for v in SC['decks'].values())} cards for convergence or above {m['largest_deck_timed']} cards for speed. This machine had 7 GB shared, so the whole run was not possible here.
**Update.** The suited and the Jester root were run afterwards, in two-table mode. Section 3.8 has the certificates and compares cost and iteration counts with this extrapolation.

**Four players (back of the envelope, not measured).** The table of the Wizard root grows by a factor
{fp['memory_ratio_to_three_players']:.0f}, to {fp['table_entries_wizard_root']:.2g} entries or {fp['memory_TB_wizard_root']:.1f} TB at 26 bytes per entry. One iteration costs
{fp['cpu_ratio_per_iteration_low']:.0f} to {fp['cpu_ratio_per_iteration_high']:.0f} times more: three times the bid sequences, a fourth public card in the first trick (a factor 56),
four traversals instead of three, and a terminal evaluation over three opponents that costs between the same and 55 times
more. At {cs['three_roots']:.0f} s per three-player iteration that is {cs['three_roots'] * fp['cpu_ratio_per_iteration_low'] / 3600:.0f} to {cs['three_roots'] * fp['cpu_ratio_per_iteration_high'] / 3600:.0f} core-hours per iteration, and tens to hundreds of
iterations would be needed. A tabular four-player solution
of hand size two on the real deck is out of reach by memory alone. It would need an abstraction or a compressed
strategy representation, which this project has not built.
"""
else:
    B['SCALING'] = "(the scaling fit needs at least three solved decks and the timing runs; see out/scaling.json)"

# ---------------------------------------------------------------- 4 not done
has36 = 'w36' in S
B['NOTDONE'] = f"""
%%NOTDONE1%%
- **{'Nothing above 36 cards was solved. 40 and 44 cards were only timed' if has36 else 'Nothing above 32 cards was solved. 36, 40 and 44 cards were only timed'}**, on the suited root, for 6 iterations, with
  no evaluation. {'The Wizard root of W36 fits under 3 GB only in two-table mode, so its average strategy was never formed; the Wizard root of a 40-card deck would need 4.1 GB even so.' if has36 else 'The Wizard root of the 36-card deck needs 3.8 GB with three tables, above the 3 GB allowed here.'}
- **W24 and above were solved only to the 0.01 target.** Several of their roots are certified on the current strategy of
  iteration 20 or 40, a nearly pure profile. Tighter certificates were not attempted.
- **{'W32 and W36 have' if has36 else 'W32 has'} no bid or hit statistics.** The exact statistics pass enumerates every deal and was left out for CPU.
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
"""

# ---------------------------------------------------------------- 5 validation
def rd(fn): return open(fn).read().strip() if os.path.exists(fn) else '(missing: %s)' % fn
B['VALIDATION'] = f"""
1. **The modified solver equals the original when no option is set.** `test_equiv.sh` runs 60 iterations of linear CFR
   on W11 with `wz_orig.c` and with `wz2.c`: NashConv and seat values agree to the last digit the original prints. The
   same file shows that the sum over the five upcard roots equals the all-roots run, and that the three suited roots are
   identical. It also shows the run with iteration-weighted regret sums, which is equal in exact arithmetic and
   differs in floating point: the first sign of the tie-noise effect.

```
{rd('out/equiv_w11.txt')}
```

2. **W16 regression** against `small/REPORT.md`: Section 3.1. The script path that `reproduce.sh` uses for it gives the same
   result as a direct run of the solver:

```
{rd('out/regression_script_check.txt')}
```

3. **Self-test** of the solver (vectorised expected values against per-deal enumeration; best response computed three
   ways) with both terminal evaluations:

```
{rd('out/selftest_w11.txt')}
```

4. **Fast against mask-based terminal evaluation**, 100,000 random inputs per deck (`leaftest`):

```
{rd('out/leaftest.txt')}
```

5. **Certificates.** Every NashConv, gain and value in Sections 3.2 and 3.3 comes from `eval` with the mask-based
   evaluation on the saved profile. Agreement with the solver's own last evaluation (fast evaluation):

```
{rd('out/cert_vs_solver.txt')}
```

6. **Independent brute force on W20**: Section 3.2. For D24 see item 11. No other deck has it.
7. **Isomorphism of suited upcards**: Section 2.1, three checks.
8. **Open-hand search**: the W16 figures reproduce `small/REPORT.md` (7.27275502 and 2.49815809) with the original
   solver built in this directory; the W20 PIMC figure reproduces 7.57348068 (`out/orig_*_eval.json`).
9. **Tie-noise experiment on W11** (`out/tie_noise_w11.txt`):

```
{rd('out/tie_noise_w11.txt')}
```

10. **Sizes.** `sizes.py` asserts its deal and information-set counts against the paper's for W11, W16 and W20, and its
    table sizes equal the solver's `info` output for every deck built.

Checks added with the follow-up run (Section 3.8):

11. **Independent brute force on D24, the small deck with four Wizards and four Jesters, all three upcard classes.** The D24
    profile was regenerated first; the rerun is deterministic:

```
{rd('out/determinism_d24.txt')}
```

    Brute force (`naive_sub.c`, one upcard at a time) against the solver's certificate:

```
{rd('out/d24v_naive_compare.txt')}
```

12. **The options added for the real deck** (two tables, best current strategy written to disk), on W20, against the
    three-table run and against `eval` of the saved profile:

```
{rd('out/savebest_check_w20.txt')}
```

13. **The read-outs that avoid deal enumeration** (`realdeck.py`, `hitprob`, `bidvalues`), on W20, against the solver's `stats` pass,
    which enumerates every deal, and against the certificate. The W20 profile was regenerated for this (suited and Jester
    root); that rerun is deterministic too:

```
{rd('out/determinism_w20.txt')}
```

```
{rd('out/realdeck_method_check_w20.txt')}
```

14. **At 60 cards.** Terminal evaluations, 50,000 random inputs (`leaftest`): `{rd('out/leaftest_r60.txt')}`.
    Certificates with the mask-based and with the fast evaluation: identical to the 8 printed decimals for both roots
    (`out/r60_r*_cert.json`, `out/r60_r*_cert_fast.json`). After the certificates were made the solver gained the F rows of
    `biddump` and the command `bidvalues`, and the binary was rebuilt each time. The final binary was checked against the stored
    certificates. `bidvalues` also repeats the mask-based values and best-response values: `out/r60_r*_bidvalues.json` equals the
    certificates to the 8 printed decimals, and its per-decision values add up to them.

```
{rd('out/r60_rebuild_check.txt')}
```

15. **The final source still equals the original solver when no option is set**, and passes the self-test:

```
{rd('out/final_source_check.txt')}
```
"""

# ---------------------------------------------------------------- 6 reproduction
B['REPRO'] = f"""
```
# build (seconds)
python3 mkwz2.py                       # wz2.c from wz_orig.c
for d in "w11 3 3 1 1" "w16 3 4 2 2" "w20 4 4 2 2" "w24 4 5 2 2" "w28 4 6 2 2" "w32 4 7 2 2" \\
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

{rd('out/cpu_by_step.md')}

The ledger total is below the true total by about 40 CPU-s of early timing and profiling runs made before the ledger
existed. It includes the abandoned and exploratory runs. The whole project used about 29 CPU-minutes of its 50.
"""

# ---------------------------------------------------------------- 7 files
B['FILES'] = """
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
"""

# ---------------------------------------------------------------- 3.5 trends
TR = [k for k in ('w16x', 'w20', 'w24', 'w28', 'w32', 'w36') if k in S]          # snapped profiles, tightest available per deck
def ser(f, keys=None, fmt='%.2f'): return ', '.join(fmt % f(S[k]) for k in (keys or TR))
ST = [k for k in TR if 'stats' in S[k]]
RU = {k: J('out/rules_%s.json' % k) for k in ('w16x', 'w20', 'w24', 'w28', 'd24')}; RK = [k for k in ('w16x', 'w20', 'w24', 'w28') if RU.get(k)]
def ru(key, fmt='%.2f'): return ', '.join((fmt % RU[k][key][0]) if RU[k][key][0] is not None else 'n/a' for k in RK)
lab = lambda ks: ', '.join(S[k]['label'] for k in ks)
B['TRENDS'] = f"""
How to read this. Every row except the regression row comes from a snapped run, so the rows are comparable with each
other but not with the paper's W16 profile. W16 has three suits and the other decks four, so the step from W16 to W20
mixes a change of family with a change of size. Statistics exist for {lab(ST)}; values exist for {lab(TR)}.
Certificates are 0.001 to 0.005 points, far below every difference discussed here. The spread between different
near-equilibria of one deck is larger: the paper measured up to 0.2 points for seat values on W16.

**Seat values and the dealer's edge** ({lab(TR)}):

- Seat 1: {ser(lambda d: d['value'][0])}. Seat 2: {ser(lambda d: d['value'][1])}. Seat 3: {ser(lambda d: d['value'][2])}.
  All three fall with deck size and are **still moving**: the last step is {S[TR[-1]]['value'][0] - S[TR[-2]]['value'][0]:+.2f}, {S[TR[-1]]['value'][1] - S[TR[-2]]['value'][1]:+.2f} and {S[TR[-1]]['value'][2] - S[TR[-2]]['value'][2]:+.2f} points.
- Dealer's edge over seat 1: {ser(lambda d: d['dealer_edge'])}. **Looks converged** at about 6 points; the wiggles are within the spread between equilibria.
- Given a Wizard upcard the values are flat. Seat 1 / seat 3: {ser(lambda d: d['roots']['wizard']['value_conditional'][0], fmt='%.1f')} / {ser(lambda d: d['roots']['wizard']['value_conditional'][2], fmt='%.1f')}.
  The dealer who names trump scores about 28 on every deck.
- Given a Jester upcard (no trump) seat 3 still falls: {ser(lambda d: d['roots']['jester']['value_conditional'][2], fmt='%.1f')}; so does seat 2: {ser(lambda d: d['roots']['jester']['value_conditional'][1], fmt='%.1f')}. Seat 1 rises slowly inside the four-suit family: {ser(lambda d: d['roots']['jester']['value_conditional'][0], fmt='%.1f')}.
  A plausible reading, not tested: with no trump and more ranks the lead is worth more.

**Bids and hits** ({lab(ST)}):

- All three make their bid: {ser(lambda d: d['stats']['all_hit'], ST, '%.3f')}. Falls at every step, by about 0.01 per four cards inside the four-suit family; **not converged**.
- Seat 1 makes his bid: {ser(lambda d: d['stats']['hit'][0], ST, '%.3f')}. Seat 2: {ser(lambda d: d['stats']['hit'][1], ST, '%.3f')}. Seat 3: {ser(lambda d: d['stats']['hit'][2], ST, '%.3f')}.
- Seat 1 bids zero: {ser(lambda d: d['stats']['bid_dist'][0][0], ST, '%.3f')}; bids two: {ser(lambda d: d['stats']['bid_dist'][0][2], ST, '%.3f')}. The jump is between three and four suits. Inside the four-suit family
  the first bidder's zero-bids **look converged**; his two-bids creep up.
- Seat 3 bids zero: {ser(lambda d: d['stats']['bid_dist'][2][0], ST, '%.3f')}; seat 2: {ser(lambda d: d['stats']['bid_dist'][1][0], ST, '%.3f')}. The later seats bid zero more often on four-suit decks, and the rise is flattening.
- Bids sum to exactly two tricks: {ser(lambda d: d['stats']['evenbid'], ST, '%.3f')}. Below two: {ser(lambda d: d['stats']['underbid'], ST, '%.3f')}.

**Mixing.** Bids are close to pure on every deck: at most {max(100 * S[k]['stats']['mixed']['bid_seat%d' % i]['mixed_share'] for k in ST + ['d24'] for i in (1, 2, 3) if k in S and 'stats' in S[k]):.1f}% of bid decisions are mixed, for any seat and deck. Mixed plays at decisions
that can matter are {ser(lambda d: 100 * d['stats']['mixed']['play_seat1']['mixed_and_payoff_relevant_share'], ST, '%.1f%%')} for the leader. Two warnings. First, some root
profiles are current strategies (column "profile" in Section 3.3), which are nearly pure by construction; this lowers the
figures of W24 and W28 by an unknown amount. Second, the regression row shows that the figure depends on tie handling:
{100 * S['w16_nosnap']['stats']['mixed']['play_seat1']['mixed_and_payoff_relevant_share']:.1f}% without snapping against {100 * S['w16x']['stats']['mixed']['play_seat1']['mixed_and_payoff_relevant_share']:.1f}% with it on the same deck, because snapping keeps exact ties mixed. I do not read
a trend into this column.

**Rules of Section 6.2** ({', '.join(S[k]['label'] for k in RK)}; first bidder unless stated):

- *Persist.* Wizard plus the top trump bids 2: {ru('first_W_Ttop_bid2')}. Wizard plus another trump bids 2: {ru('first_W_T_bid2')}.
  Jester plus the top trump bids 1: {ru('first_J_Ttop_bid1')}. Jester plus another trump bids 1: {ru('first_J_T_bid1')}. The top two trumps bid 2: {ru('first_top_two_trumps_bid2')}.
  Nobody bids zero with a Wizard: {ru('seat1_bid0_with_wizard', '%.3f')} for seat 1 and the same for the others.
  The leader with a Wizard, a side Ace and a bid of 1 leads the Wizard: {ru('leader_W_plus_A_bid1_leadW')}.
  A zero-bidder throws his stronger card under a Wizard: seat 2 {ru('seat2_bid0_under_wizard_throws_stronger')}, seat 3 {ru('seat3_bid0_under_wizard_throws_stronger')}.
- *Do not persist.* "Two trumps bid 2 only when they are the top two" is a three-suit rule. Other trump pairs bid 2 with
  probability {ru('first_other_two_trumps_bid2')}. "Wizard plus a side card or a Jester bids 1" weakens: {ru('first_W_side_or_J_bid1')}; the rest bids 2, never 0.
  "The dealer bids the residual" weakens: with two trumps below the top one his mean bid after one claimed trick is {ru('dealer_two_trumps_below_top_meanbid_after_sum1')},
  and after two claimed tricks {ru('dealer_two_trumps_below_top_meanbid_after_sum2')}. On larger decks his own hand counts for more than the bids before him.
- *Shifts but keeps its direction.* The leader with a Wizard and a low side card who bid 1 leads the Wizard with
  probability {ru('leader_W_plus_x_bid1_leadW_dealer_bid0')} when the dealer bid 0 and {ru('leader_W_plus_x_bid1_leadW_dealer_bid1')} when the dealer bid 1.

What this does and does not support. The Wizard-and-trump bidding rules, the taboo on bidding zero with a Wizard and
the unloading rule held on every deck tried, from 16 to {S[RK[-1]]['cards']} cards, and each is supported by a simple card-strength
argument that does not depend on deck size. I would expect them at 60 cards. The dealer's residual bidding, the value
of side cards and all numerical levels (values, hit rates, bid frequencies of the later seats) moved between every pair of decks.
Nothing here supports a numerical statement about the 60-card deck. That deck also differs in kind: it has four copies
of each special card, and Section 3.7 shows that the number of special cards changes some of these rules.
"""

# ---------------------------------------------------------------- 3.6 open-hand search
def pm(deck, b, cls, what='nashconv'):
    try: return PM[deck][b][cls][what]
    except Exception: return None
def g3(v): return ' / '.join('%.2f' % x for x in v) if v else 'not run'
def nn(v, fmt='%.2f'): return (fmt % v) if v is not None else 'not run'
B['PIMC'] = f"""
Whole game (W11 from `small/REPORT.md`):

| deck | PIMC NashConv | PIMC gain, seat 1 / 2 / 3 | PIMC-B NashConv | PIMC-B gain, seat 1 / 2 / 3 |
|---|---|---|---|---|
| W11 | 5.35 | not listed | 1.39 | not listed |
| W16 | {nn(pm('w16', 'pimc', 'total'))} | {g3(pm('w16', 'pimc', 'total', 'gain'))} | {nn(pm('w16', 'pimcb', 'total'))} | {g3(pm('w16', 'pimcb', 'total', 'gain'))} |
| W20 | {nn(pm('w20', 'pimc', 'total'))} | {g3(pm('w20', 'pimc', 'total', 'gain'))} | {nn(pm('w20', 'pimcb', 'total'))} | {g3(pm('w20', 'pimcb', 'total', 'gain'))} |

Conditional on the upcard class, where W24 is available:

| upcard | strategy | W16 | W20 | W24 |
|---|---|---|---|---|
| suited | PIMC NashConv; gains | {nn(pm('w16', 'pimc', 'suited'))}; {g3(pm('w16', 'pimc', 'suited', 'gain'))} | {nn(pm('w20', 'pimc', 'suited'))}; {g3(pm('w20', 'pimc', 'suited', 'gain'))} | {nn(pm('w24', 'pimc', 'suited'))}; {g3(pm('w24', 'pimc', 'suited', 'gain'))} |
| suited | PIMC-B NashConv; gains | {nn(pm('w16', 'pimcb', 'suited'))}; {g3(pm('w16', 'pimcb', 'suited', 'gain'))} | {nn(pm('w20', 'pimcb', 'suited'))}; {g3(pm('w20', 'pimcb', 'suited', 'gain'))} | {nn(pm('w24', 'pimcb', 'suited'))}; {g3(pm('w24', 'pimcb', 'suited', 'gain'))} |
| Jester | PIMC NashConv; gains | {nn(pm('w16', 'pimc', 'jester'))}; {g3(pm('w16', 'pimc', 'jester', 'gain'))} | {nn(pm('w20', 'pimc', 'jester'))}; {g3(pm('w20', 'pimc', 'jester', 'gain'))} | {nn(pm('w24', 'pimc', 'jester'))}; {g3(pm('w24', 'pimc', 'jester', 'gain'))} |
| Jester | PIMC-B NashConv; gains | {nn(pm('w16', 'pimcb', 'jester'))}; {g3(pm('w16', 'pimcb', 'jester', 'gain'))} | {nn(pm('w20', 'pimcb', 'jester'))}; {g3(pm('w20', 'pimcb', 'jester', 'gain'))} | {nn(pm('w24', 'pimcb', 'jester'))}; {g3(pm('w24', 'pimcb', 'jester', 'gain'))} |
| Wizard | PIMC NashConv; gains | {nn(pm('w16', 'pimc', 'wizard'))}; {g3(pm('w16', 'pimc', 'wizard', 'gain'))} | {nn(pm('w20', 'pimc', 'wizard'))}; {g3(pm('w20', 'pimc', 'wizard', 'gain'))} | {nn(pm('w24', 'pimc', 'wizard'))}; {g3(pm('w24', 'pimc', 'wizard', 'gain'))} |
| Wizard | PIMC-B NashConv; gains | {nn(pm('w16', 'pimcb', 'wizard'))}; {g3(pm('w16', 'pimcb', 'wizard', 'gain'))} | {nn(pm('w20', 'pimcb', 'wizard'))}; {g3(pm('w20', 'pimcb', 'wizard', 'gain'))} | {nn(pm('w24', 'pimcb', 'wizard'))}; {g3(pm('w24', 'pimcb', 'wizard', 'gain'))} |

@@PIMCTEXT@@
"""

# ---------------------------------------------------------------- 3.7 density
d = S.get('d24'); w24 = S.get('w24'); w20 = S.get('w20')
if d and w24 and w20 and 'stats' in d:
    rd24 = RU.get('d24') or {}
    def rr(key): return ('%.2f' % rd24[key][0]) if rd24.get(key) and rd24[key][0] is not None else 'n/a'
    B['DENSITY'] = f"""
D24 is 4 x 4 + 4 Wizards + 4 Jesters: 24 cards like W24, the 16 suited cards of W20, and a third of the deck special
(W24: a sixth; the real deck: 8 of 60). Same protocol and targets as W24. Certified total NashConv {d['nashconv']:.6f}.

| quantity | W20 (16 suited + 4) | W24 (20 suited + 4) | D24 (16 suited + 8) |
|---|---|---|---|
| certified NashConv | {w20['nashconv']:.6f} | {w24['nashconv']:.6f} | {d['nashconv']:.6f} |
| iterations S / W / J | {w20['roots']['suited']['iters']} / {w20['roots']['wizard']['iters']} / {w20['roots']['jester']['iters']} | {w24['roots']['suited']['iters']} / {w24['roots']['wizard']['iters']} / {w24['roots']['jester']['iters']} | {d['roots']['suited']['iters']} / {d['roots']['wizard']['iters']} / {d['roots']['jester']['iters']} |
| CPU-s per iteration, S / W / J | {w20['roots']['suited']['cpu_per_iter']:.3f} / {w20['roots']['wizard']['cpu_per_iter']:.3f} / {w20['roots']['jester']['cpu_per_iter']:.3f} | {w24['roots']['suited']['cpu_per_iter']:.3f} / {w24['roots']['wizard']['cpu_per_iter']:.3f} / {w24['roots']['jester']['cpu_per_iter']:.3f} | {d['roots']['suited']['cpu_per_iter']:.3f} / {d['roots']['wizard']['cpu_per_iter']:.3f} / {d['roots']['jester']['cpu_per_iter']:.3f} |
| table entries, Wizard root | {w20['roots']['wizard']['table_entries']:,} | {w24['roots']['wizard']['table_entries']:,} | {d['roots']['wizard']['table_entries']:,} |
| values, seat 1 / 2 / 3 | {f3(w20['value'])} | {f3(w24['value'])} | {f3(d['value'])} |
| dealer's edge | {w20['dealer_edge']:.2f} | {w24['dealer_edge']:.2f} | {d['dealer_edge']:.2f} |
| all three make their bid | {w20['stats']['all_hit']:.3f} | {w24['stats']['all_hit']:.3f} | {d['stats']['all_hit']:.3f} |
| seat 1 bids 0 / 1 / 2 | {' / '.join('%.3f' % x for x in w20['stats']['bid_dist'][0])} | {' / '.join('%.3f' % x for x in w24['stats']['bid_dist'][0])} | {' / '.join('%.3f' % x for x in d['stats']['bid_dist'][0])} |
| seat 3 bids 0 / 1 / 2 | {' / '.join('%.3f' % x for x in w20['stats']['bid_dist'][2])} | {' / '.join('%.3f' % x for x in w24['stats']['bid_dist'][2])} | {' / '.join('%.3f' % x for x in d['stats']['bid_dist'][2])} |
| probability of a Wizard or Jester upcard | {w20['roots']['wizard']['prob_all_copies'] + w20['roots']['jester']['prob_all_copies']:.3f} | {w24['roots']['wizard']['prob_all_copies'] + w24['roots']['jester']['prob_all_copies']:.3f} | {d['roots']['wizard']['prob_all_copies'] + d['roots']['jester']['prob_all_copies']:.3f} |
| Wizard plus another trump bids 2 (first bidder) | see Section 3.5 | see Section 3.5 | {rr('first_W_T_bid2')} |
| other two trumps than the top two bid 2 | see Section 3.5 | see Section 3.5 | {rr('first_other_two_trumps_bid2')} |
| nobody bids 0 with a Wizard (seat 1) | 0.000 | 0.000 | {rr('seat1_bid0_with_wizard')} |

@@DENSITYTEXT@@
"""
else:
    B['DENSITY'] = "D24 (4 x 4 + 4 Wizards + 4 Jesters) was not finished in the time available."
def pser(b, cls, what='nashconv', idx=None):
    out = []
    for dk in ('w16', 'w20', 'w24'):
        v = pm(dk, b, cls, what)
        out.append('not run' if v is None else ('%.2f' % (v if idx is None else v[idx])))
    return ', '.join(out)
B['PIMCTEXT'] = f"""
Does the exploitability of open-hand search grow or shrink with deck size? Within 16 to 24 cards, **neither**.

- Whole game: PIMC 5.35, {nn(pm('w16', 'pimc', 'total'))}, {nn(pm('w20', 'pimc', 'total'))} on W11, W16, W20. PIMC-B 1.39, {nn(pm('w16', 'pimcb', 'total'))}, {nn(pm('w20', 'pimcb', 'total'))}.
  The W20 figure for PIMC-B is new. The step from W16 to W20 is +4% and +7%.
- Suited upcard, available for W16, W20 and W24 (75%, 80% and 83% of the deals): PIMC {pser('pimc', 'suited')}; PIMC-B {pser('pimcb', 'suited')}. Flat.
- Jester upcard: PIMC {pser('pimc', 'jester')}, which shrinks; PIMC-B {pser('pimcb', 'jester')}, with no trend.
- By seat, suited upcard, against PIMC: seat 1 gains {pser('pimc', 'suited', 'gain', 0)}; seat 2 {pser('pimc', 'suited', 'gain', 1)}; the dealer {pser('pimc', 'suited', 'gain', 2)}.
  The dealer's gain shrinks a little and seat 1's grows. One seat alone still gains 1.3 to 4.2 points per round on every deck.
- Against PIMC-B the largest single-seat gain on a suited upcard is {pser('pimcb', 'suited', 'gain', 0)} (seat 1).

The paper's statement for W16, that one seat gains 1.5 to 4.0 points per round against open-hand search, holds in the
same range on W20 (1.8 to 3.5) and, for the suited-upcard part, on W24. Weighting the deals by the bids keeps removing
about two thirds of the exploitability. This is three decks of one family. It says nothing about hand sizes above two,
where sampling replaces the exhaustive search used here.
"""
if d and w24 and w20 and 'stats' in d and RU.get('d24'):
    r24 = RU.get('w24') or {}; r20 = RU.get('w20') or {}; q = lambda R, k: R[k][0] if R.get(k) and R[k][0] is not None else float('nan')
    B['DENSITYTEXT'] = f"""
What the denser deck shows:

- **Cost.** D24 has the table size of W20 (same card types) and costs {d['cpu_per_iter_3roots'] / w24['cpu_per_iter_3roots']:.2f} of W24 per iteration of the three roots.
  Its Jester root converged slowly: {d['roots']['jester']['iters']} iterations left it at {d['roots']['jester']['nashconv_contribution']:.4f} against a target of 0.001
  (W24 needed {w24['roots']['jester']['iters']}). The Jester upcard is twice as likely here, so the same conditional accuracy costs twice the contribution.
- **Values.** Higher on every seat: {f3(d['value'])} against {f3(w24['value'])} on W24. All three make their bid in
  {100 * d['stats']['all_hit']:.1f}% of deals against {100 * w24['stats']['all_hit']:.1f}%. The dealer's edge is smaller: {d['dealer_edge']:.2f} against {w24['dealer_edge']:.2f}.
- **Rules.** "Wizard plus the top trump bids 2" holds ({q(rd24, 'first_W_Ttop_bid2'):.2f}). "Wizard plus another trump bids 2" drops to {q(rd24, 'first_W_T_bid2'):.2f}
  (W20 {q(r20, 'first_W_T_bid2'):.2f}, W24 {q(r24, 'first_W_T_bid2'):.2f}). Trump pairs other than the top two bid 2 with probability {q(rd24, 'first_other_two_trumps_bid2'):.2f}
  (W20 {q(r20, 'first_other_two_trumps_bid2'):.2f}, W24 {q(r24, 'first_other_two_trumps_bid2'):.2f}). The dealer bids zero with a Wizard in {100 * q(rd24, 'seat3_bid0_with_wizard'):.1f}% of such hands
  (0.0% on every W deck): the first Wizard played wins, so with four Wizards in the deck a Wizard is no longer a sure trick.

So the density of special cards changes behaviour at least as much as deck size does within this range. Two cautions.
D24 is a stress test, not a model of the real deck: a third of its cards are special, against 8 of 60 (13%) in the real
deck, which is the share of W28 (14%) and W32 (12.5%). What the real deck has and this family lacks is four copies of
each special card instead of two. And this is one deck, solved once.
"""
else:
    B['DENSITYTEXT'] = ''
def one(k):
    d = S.get(k)
    return ('%s %.4f' % (d['label'], d['nashconv'])) if d else None
solved = [x for x in (one('w24'), one('w28'), one('w32'), one('w36')) if x]
bigk = [k for k in ('w36', 'w32', 'w28') if k in S][0]; bg = S[bigk]
ext = ''
if 'core_hours_to_nashconv_0p01' in EX:
    ch = EX['core_hours_to_nashconv_0p01']; mem = EX['memory_GB_by_root_26_bytes_per_entry']; fp = EX['four_players_back_of_envelope']; m = EX['model']
    c60 = EX['cpu_seconds_per_iteration_60_cards']; w20i = S['w20']['roots']
    pess = (780 * c60['suited_root'] + 450 * c60['wizard_root'] + 1200 * c60['jester_root']) * EX['evaluation_overhead_factor_measured'] * 2 / 3600
    tight = (w20i['suited']['iters'] * c60['suited_root'] + w20i['wizard']['iters'] * c60['wizard_root'] + w20i['jester']['iters'] * c60['jester_root']) * EX['evaluation_overhead_factor_measured'] / 3600
    ext = f"""6. **Distance to the real deck.** %%REAL6%%
   *The extrapolation made before that run.* Memory is exact: {mem['wizard']:.0f} GB to solve the Wizard-upcard root of the
   60-card deck with three tables and {mem['suited']:.0f} GB for each of the other two. CPU to a certified total NashConv of 0.01, all three roots: about
   **{ch['central']:.1f} core-hours**, with a range of {ch['low']:.1f} to {ch['high']:.0f} core-hours ({ch['low'] / 24:.3f} to {ch['high'] / 24:.2f} core-days), and about {pess:.0f} core-hours
   ({pess / 24:.1f} core-days) in a pessimistic case with three times the worst iteration counts seen anywhere. With the iteration
   counts that took W20 to 0.001 it would be about {tight:.1f} core-hours. For that figure the cost per iteration was measured up to {m['largest_deck_timed']} cards and convergence up to {bg['cards']}.
   The obstacle is memory, not time: the machine had 7 GB, shared.
7. **Four players (back of the envelope).** The largest root needs {fp['memory_TB_wizard_root']:.1f} TB as a table, {fp['memory_ratio_to_three_players']:.0f} times the three-player figure,
   and an iteration costs {fp['cpu_ratio_per_iteration_low']:.0f} to {fp['cpu_ratio_per_iteration_high']:.0f} times more. A tabular four-player solution is out of reach."""
tr_edge = ', '.join('%.2f' % S[k]['dealer_edge'] for k in TR); tr_hit = ', '.join('%.3f' % S[k]['stats']['all_hit'] for k in ST)
B['SUMMARY'] = f"""
1. **Regression (certified).** With the original arithmetic my copy of the solver reaches NashConv {S['w16_nosnap']['nashconv']:.6f} on W16 in
   {S['w16_nosnap']['cpu_total']:.0f} CPU-s (target 0.002). Its NashConv at 400 and 600 iterations equals the paper's printed trajectory. Seat values
   agree with the paper's within 0.003 points.
2. **Finding: rounding noise at exactly tied decisions was holding the solver back.** Leaving the regrets of a decision
   untouched when all of them are rounding noise ("snapping") lowers NashConv at equal iterations by a factor of 1.7 to 4 on
   W11 and of 10 on the Jester-upcard root of W20. Without it W20 stalled near 0.004. Snapping also changes which
   near-equilibrium is found.
3. **W20 (certified, independently checked).** Total NashConv **{S['w20']['nashconv']:.6f}** against the paper's 0.005876, in {S['w20']['cpu_total']:.0f} CPU-s.
   The project's brute-force evaluator, restricted to one upcard at a time, reproduces values and best-response values to
   5e-8 on 9,767,520 deals that cover all three distinct upcard classes.
4. **Larger decks (certified).** {'; '.join(solved)}. All are below the 0.01 target. {bg['label']} has {bg['deals']:.2g} deals and
   {bg['infosets']:.2g} information sets; its solve took {bg['cpu_total']:.0f} CPU-s and {bg['maxrss_MB'] * 1.048576 / 1000:.1f} GB. Every certificate was recomputed by the original
   solver's evaluation code. None of these decks has a check by independent code.
5. **Why it became cheap (exact).** The round splits by upcard. All suited upcards are the same game after relabelling
   ranks, so a deck has three distinct subgames, not R + 2. A new terminal evaluation lowers the growth of the cost per
   iteration from cards^{fx('timing_suited_root_fast0_vs_cards')} to cards^{fx('timing_suited_root_fast1_vs_cards')}.
{ext}
8. **Trends from W16 to W36.** The dealer's edge over seat 1 looks converged near 6 points ({tr_edge}). Seat values and the
   probability that all three make their bid ({tr_hit}) are still falling. Bids are almost pure on every deck. The Wizard-and-trump
   bidding rules, "nobody bids zero with a Wizard" and "zero-bidders unload under a Wizard" persist. "Two trumps bid 2 only
   when they are the top two" and "the dealer bids the residual" are three-suit rules and do not persist.%%REAL8%%
9. **Open-hand search (exact).** Its exploitability neither grows nor shrinks from 16 to 24 cards: total {nn(pm('w16', 'pimc', 'total'))} and {nn(pm('w20', 'pimc', 'total'))} on
   W16 and W20, and {pser('pimc', 'suited')} on the suited-upcard part of W16, W20, W24. With bid-weighted deals: {nn(pm('w16', 'pimcb', 'total'))} and {nn(pm('w20', 'pimcb', 'total'))}.
10. **Denser special cards.** On D24 (a third of the deck special) values are higher, and two rules change: "Wizard plus
    another trump bids 2" falls to 0.56 and the dealer sometimes bids zero with a Wizard.%%REAL10%%
11. **Main limits.** %%REAL11%% W32 and W36 have no bid statistics. Iteration counts are
    irregular from deck to deck, which is the weak point of the extrapolation. Section 4 has the full list.
"""

# ---------------------------------------------------------------- 3.8 the real deck (follow-up)
def ledger(label):
    cpu = wall = 0.0; rss = 0.0; n = 0
    for row in csv.reader(open('cpu_ledger.csv')):
        if len(row) >= 5 and row[0] == label: cpu += float(row[1]); wall += float(row[2]); rss = max(rss, float(row[3])); n += 1
    return dict(cpu=cpu, wall=wall, rss=rss, n=n)
def real_block(tag, NS, NR, NW, NJ, w16lab='W28'):
    NC = NS * NR + NW + NJ; RB = J('out/%s_bids.json' % tag) or {}
    rows = []; info = {}
    for kind, root, nup in (('suited', 0, NS * NR), ('jester', NR + 1, NJ)):
        res = J('runs/%s_r%d.result.json' % (tag, root)); cert = J('out/%s_r%d_cert.json' % (tag, root)); cf = J('out/%s_r%d_cert_fast.json' % (tag, root)); hit = J('out/%s_r%d_hit.json' % (tag, root))
        if not (res and cert): continue
        w = cert['root_weight']; mult = nup / (NC * w)                   # number of isomorphic copies of this root
        lg = list(csv.DictReader(open('runs/%s_r%d.log.csv' % (tag, root))))
        info[kind] = dict(res=res, cert=cert, cf=cf, hit=hit, w=w, mult=mult, nup=nup, log=lg, root=root,
                          cond=cert['nashconv'] / w, gain=[g / w for g in cert['br_gain']], val=[v / w for v in cert['value']],
                          l_solve=ledger('solve_%s_r%d' % (tag, root)), l_cert=ledger('cert_%s_r%d' % (tag, root)), l_fast=ledger('certfast_%s_r%d' % (tag, root)))
    if not info: return None
    T = ['| root | turn-ups covered | probability | iteration of the certified profile / iterations run | conditional NashConv | gain by seat 1 / 2 / 3 (conditional) | values seat 1 / 2 / 3 (conditional) | CPU-s: iterations / evaluations in the run | CPU-s: certificate | peak RSS: solve / certificate | profile |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for kind, x in info.items():
        r = x['res']
        T.append('| %s upcard | %d of %d | %.4f | %d / %d | **%.6f** | %.5f / %.5f / %.5f | %.4f / %.4f / %.4f | %.0f / %.0f | %.0f | %.1f GB / %.1f GB | current strategy, best of %d evaluations |' % (
            kind.capitalize(), x['nup'], NC, x['nup'] / NC, r['iters'], r['iterations_run'], x['cond'], *x['gain'], *x['val'], r['cpu_cfr'] + r['cpu_maint'], r['cpu_eval'], x['l_cert']['cpu'], r['maxrss_MB'] * 1.048576 / 1000, x['l_cert']['rss'] * 1.048576 / 1000, r['evaluations']))
    out = ['\n'.join(T), '']
    cov = sum(x['nup'] for x in info.values()); part = sum(x['mult'] * x['cert']['nashconv'] for x in info.values())
    traj = {k: ', '.join('%.4f' % (float(l['nc_cur']) / x['w']) for l in x['log']) for k, x in info.items()}
    out.append('**What is certified.** The profile of each root is a current strategy of linear CFR, the best of the ones evaluated during the run. '
               'The table\'s NashConv, gains and values come from `eval` with the original mask-based evaluation on the saved profile '
               '(`out/%s_r*_cert.json`). ' % tag + ' '.join('Conditional NashConv of the current strategy at the evaluations of the %s root (every 10 iterations): %s.' % (k if k == 'suited' else 'Jester', v) for k, v in traj.items()))
    out.append('')
    cx = []
    for kind, x in info.items():
        if x['cf']:
            dd = max([abs(x['cf']['nashconv'] - x['cert']['nashconv'])] + [abs(a - b) for a, b in zip(x['cf']['value'] + x['cf']['br_value'], x['cert']['value'] + x['cert']['br_value'])])
            cx.append('%s root: %s (%.0f CPU-s mask-based, %.0f CPU-s fast)' % (kind.capitalize(), 'NashConv, values and best-response values are identical to the 8 printed decimals' if dd == 0 else 'largest difference %.1e' % dd, x['l_cert']['cpu'], x['l_fast']['cpu']))
    if cx: out.append('**The two evaluation codes at 60 cards.** The certificate was computed twice from each saved profile, with the original mask-based terminal evaluation and with the fast one. ' + '. '.join(cx) + '. '
                      'The mask-based certificate was not too slow at this size, so the table above is the mask-based one. On 50,000 random inputs of the terminal evaluation at 60 cards the two codes differ by at most 6e-15 relative (`out/leaftest_r60.txt`).'); out.append('')
    wr = [(d['label'], d['roots']['wizard']['nashconv_conditional']) for k, d in S.items() if k in ('w24', 'w28', 'w32', 'w36', 'd24') and 'wizard' in d.get('roots', {})]
    lo = min(v for _, v in wr); hi = max(v for _, v in wr)
    out.append('**Coverage.** %d of the %d turn-ups are covered: %s. Weighted by their probabilities these roots contribute %.6f to the NashConv of the whole round (%s). '
               'The Wizard turn-up (%d of %d) was not run, so there is **no certificate for the whole round**; its contribution is unknown. '
               'For orientation only: on the decks from 24 cards up the Wizard root was certified at a conditional NashConv of %.4f to %.4f (%s). A figure in that range would add %.4f to %.4f here.' % (
               cov, NC, ' and '.join('%d %s' % (x['nup'], k if k == 'suited' else 'Jester') for k, x in info.items()), part, ' + '.join('%d/%d x %.6f' % (x['nup'], NC, x['cond']) for x in info.values()), NW, NC,
               lo, hi, ', '.join('%s %.4f' % t for t in wr), lo * NW / NC, hi * NW / NC))
    out.append('')
    # what the profile says
    L = ['| quantity | ' + ' | '.join('%s upcard' % k.capitalize() for k in info) + ' |', '|---|' + '---|' * len(info)]
    def row(label, f): L.append('| %s | ' % label + ' | '.join(f(k, x) for k, x in info.items()) + ' |')
    row('expected score, seat 1 / 2 / 3', lambda k, x: '%.2f / %.2f / %.2f' % tuple(x['val']))
    row("dealer's edge over seat 1", lambda k, x: '%.2f' % (x['val'][2] - x['val'][0]))
    if all(x['hit'] for x in info.values()):
        row('makes his bid, seat 1 / 2 / 3', lambda k, x: '%.3f / %.3f / %.3f' % tuple(x['hit']['hit_conditional']))
        row('all three make their bid', lambda k, x: '%.3f' % x['hit']['all_hit_conditional'])
    if RB:
        for seat in ('1', '2', '3'): row('seat %s bids 0 / 1 / 2' % seat, lambda k, x, seat=seat: ('%.3f / %.3f / %.3f' % tuple(RB[k]['bid_distribution'][seat])) if k in RB else '-')
        row('bids sum to less than / exactly / more than two', lambda k, x: ('%.3f / %.3f / %.3f' % tuple(RB[k]['bids_sum_below_equal_above'])) if k in RB else '-')
        row('share of pure bid decisions (one bid at 0.99 or more), seat 1 / 2 / 3', lambda k, x: ('%.3f / %.3f / %.3f' % tuple(RB[k]['pure_share_by_seat'][s] for s in ('seat1', 'seat2', 'seat3'))) if k in RB else '-')
    out.append('\n'.join(L)); out.append('')
    return dict(text='\n'.join(out), info=info, RB=RB)

def real_tables(tag, NR, RB):
    """by-rank tables of seat 1 and the rule table, from out/<tag>_bids.json"""
    out = []
    RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A'] if NR == 13 else ['r%d' % (i + 1) for i in range(NR)]
    for kind in ('suited', 'jester'):
        if kind not in RB: continue
        br = RB[kind]['by_rank']; tabs = []
        for r in br:
            if r['table'] not in tabs: tabs.append(r['table'])
        tr = [t for t in tabs if 'trump' in t]; sd = [t for t in tabs if 'trump' not in t]
        def cell(t, k):
            m = [r for r in br if r['table'] == t and r['key'] == k]
            return ('%.2f' % m[0]['mean_bid']) if m else ''
        short = lambda t: t.split(', by')[0] + ' (by ' + t.split(', by ')[1].split(' (')[0] + ')'
        if tr:
            out.append('**%s upcard, seat 1: mean bid by trump rank.** T1 is the lowest of the remaining trumps, T%d the highest. A mean of 1.00 or 2.00 means every such hand bids 1 or 2.' % (kind.capitalize(), NR - 1)); out.append('')
            out.append('| hand | ' + ' | '.join('T%d' % k for k in range(1, NR)) + ' |'); out.append('|---|' + '---|' * (NR - 1))
            for t in tr: out.append('| %s | ' % short(t).replace(' (1 = lowest of the remaining trumps)', '') + ' | '.join(cell(t, k) for k in range(1, NR)) + ' |')
            out.append('')
        out.append('**%s upcard, seat 1: mean bid by rank of a %s card.**' % (kind.capitalize(), 'side' if kind == 'suited' else 'suited')); out.append('')
        out.append('| hand | ' + ' | '.join(RANKS) + ' |'); out.append('|---|' + '---|' * NR)
        for t in sd: out.append('| %s | ' % short(t).replace(' (0 = 2 ... 12 = Ace)', '') + ' | '.join(cell(t, k) for k in range(NR)) + ' |')
        out.append('')
    return '\n'.join(out)
def real_rules(RB, ref):
    """rules of Section 3.5 on the real deck beside the reference deck (deals with a trump suit)"""
    if 'suited' not in RB: return ''
    R = RB['suited']['rules']; RJ = RB.get('jester', {}).get('rules', {})
    def g(D, k): return ('%.2f' % D[k]) if D.get(k) is not None else ('never arises' if k in D else '-')
    q = lambda k: ('%.2f' % ref[k][0]) if ref and ref.get(k) and ref[k][0] is not None else '-'
    rows = [('Wizard + top trump bids 2 (first bidder)', 'first_W_Ttop_bid2', None), ('Wizard + another trump bids 2', 'first_W_T_bid2', None), ('Wizard + side card or Jester bids 1', 'first_W_side_or_J_bid1', None),
            ('Jester + top trump bids 1', 'first_J_Ttop_bid1', None), ('Jester + another trump bids 1', 'first_J_T_bid1', None), ('top two trumps bid 2', 'first_top_two_trumps_bid2', None),
            ('other pairs of trumps bid 2', 'first_other_two_trumps_bid2', None), ('seat 1 bids 0 with a Wizard', 'seat1_bid0_with_wizard', None), ('seat 2 bids 0 with a Wizard', 'seat2_bid0_with_wizard', None),
            ('seat 3 bids 0 with a Wizard', 'seat3_bid0_with_wizard', None), ('dealer, two trumps below the top: mean bid after no claimed trick', 'dealer_two_trumps_below_top_meanbid_after_sum0', None),
            ('the same after one claimed trick', 'dealer_two_trumps_below_top_meanbid_after_sum1', None), ('the same after two claimed tricks', 'dealer_two_trumps_below_top_meanbid_after_sum2', None),
            ('leader with Wizard + side Ace, bid 1, leads the Wizard', 'leader_W_plus_A_bid1_leadW', None), ('leader with Wizard + low side card, bid 1, leads the Wizard', 'leader_W_plus_x_bid1_leadW', None),
            ('the same when the dealer bid 0', 'leader_W_plus_x_bid1_leadW_dealer_bid0', None), ('the same when the dealer bid 1', 'leader_W_plus_x_bid1_leadW_dealer_bid1', None),
            ('seat 2 with bid 0, a Wizard led: throws his stronger card (real deck: all such decisions; W28: only decisions that can matter)', 'seat2_bid0_under_led_wizard_throws_stronger_unfiltered', 'seat2_bid0_under_wizard_throws_stronger')]
    L = ['| rule | real deck, suited upcard | real deck, Jester upcard | W28, deals with a trump suit |', '|---|---|---|---|']
    for lab, k, rk in rows: L.append('| %s | %s | %s | %s |' % (lab, g(R, k), g(RJ, k) if RJ else '-', q(rk or k)))
    return '\n'.join(L)
def real_compare(RL):
    """levels on the real deck beside the four-suit decks, conditional on the upcard class"""
    out = []
    for kind in ('suited', 'jester'):
        if kind not in RL['info']: continue
        cols = []
        for k in ('w20', 'w24', 'w28', 'w32', 'w36'):
            d = S.get(k)
            if not d or kind not in d.get('roots', {}): continue
            root = 0 if kind == 'suited' else (d['cards'] - 4) // 4 + 1
            st = J('out/%s_r%d_stats.json' % (k, root)); c = J('out/%s_r%d_cert.json' % (k, root)); w = c['root_weight'] if c else None
            cols.append(dict(label=d['label'], val=d['roots'][kind]['value_conditional'], hit=[x / w for x in st['hit']] if st else None, allhit=st['all_hit'] / w if st else None,
                             b1=[x / w for x in st['bid_dist'][0]] if st else None, even=st['evenbid'] / w if st else None))
        x = RL['info'][kind]; rb = RL['RB'].get(kind)
        cols.append(dict(label='**real deck**', val=x['val'], hit=x['hit']['hit_conditional'] if x['hit'] else None, allhit=x['hit']['all_hit_conditional'] if x['hit'] else None,
                         b1=rb['bid_distribution']['1'] if rb else None, even=rb['bids_sum_below_equal_above'][1] if rb else None))
        L = ['| given a %s upcard | ' % kind + ' | '.join(c['label'] for c in cols) + ' |', '|---|' + '---|' * len(cols)]
        def row(label, f): L.append('| %s | ' % label + ' | '.join(f(c) for c in cols) + ' |')
        for i in range(3): row('value, seat %d' % (i + 1), lambda c, i=i: '%.2f' % c['val'][i])
        row("dealer's edge over seat 1", lambda c: '%.2f' % (c['val'][2] - c['val'][0]))
        row('makes his bid, seat 1 / 2 / 3', lambda c: ('%.3f / %.3f / %.3f' % tuple(c['hit'])) if c['hit'] else 'no statistics')
        row('all three make their bid', lambda c: ('%.3f' % c['allhit']) if c['allhit'] is not None else 'no statistics')
        row('seat 1 bids 0 / 1 / 2', lambda c: ('%.3f / %.3f / %.3f' % tuple(c['b1'])) if c['b1'] else 'no statistics')
        row('bids sum to exactly two', lambda c: ('%.3f' % c['even']) if c['even'] is not None else 'no statistics')
        out.append('\n'.join(L)); out.append('')
    return '\n'.join(out)
RL = real_block('r60', 4, 13, 4, 4)


def seat1_matrices(kind):
    """seat 1's bid for every hand as small matrices, from out/r60_seat1_bids_<kind>.csv.  Entry: the bid; two digits when the bid
    depends on which suits are held; m when the hand mixes."""
    fn = 'out/r60_seat1_bids_%s.csv' % kind
    if not os.path.exists(fn): return ''
    import collections
    rows = list(csv.DictReader(open(fn))); RK = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    sr = lambda nm: RK.index(nm[1:]); cards = lambda r: r['hand'].split(); ent = lambda r: r['bid'] if r['pure'] == '1' else 'm'
    def cell(v): return ''.join(sorted(set(v))) if v else '.'
    def matrix(title, rl, cl, M, rowhead='%-4s'):
        out = [title, '      ' + ' '.join('%3s' % c for c in cl)]
        for i, r in enumerate(rl): out.append((rowhead % r) + '  ' + ' '.join('%3s' % cell(M.get((i, j))) for j in range(len(cl))))
        return out
    T = [r for r in rows if any(h[0] == 'T' for h in cards(r))]; L = []
    sp = collections.defaultdict(list); tt = collections.defaultdict(list); ts = collections.defaultdict(list); s1 = collections.defaultdict(list); s2 = collections.defaultdict(list); spt = collections.defaultdict(list); two = {}
    for r in rows:
        c = cards(r); w = [h for h in c if h in ('W', 'J')]; t = [h for h in c if h[0] == 'T']; sd = [h for h in c if h not in ('W', 'J') and h[0] != 'T']
        if len(w) == 2: two[' '.join(sorted(c, reverse=True))] = ent(r)
        elif len(w) == 1 and sd: sp[(0 if w[0] == 'W' else 1, sr(sd[0]))].append(ent(r))
        elif len(w) == 1 and t: spt[(0 if w[0] == 'W' else 1, int(t[0][1:]) - 1)].append(ent(r))
        elif len(t) == 2: lo, hi = sorted(int(h[1:]) for h in t); tt[(lo - 1, hi - 1)].append(ent(r))
        elif len(t) == 1: ts[(int(t[0][1:]) - 1, sr(sd[0]))].append(ent(r))
        else:
            lo, hi = sorted([sr(sd[0]), sr(sd[1])]); (s1 if sd[0][0] == sd[1][0] else s2)[(lo, hi)].append(ent(r))
    word = 'side' if kind == 'suited' else 'suited'
    L.append('%s turn-up, first bidder: his bid for every hand.  More than one character (01, 12, 02, 01m): the bid depends on which suits are held.  m: the hand mixes.' % ('Suited' if kind == 'suited' else 'Jester'))
    L.append('two Wizards %s   Wizard and Jester %s   two Jesters %s' % (two.get('W W', '?'), two.get('W J', '?'), two.get('J J', '?'))); L.append('')
    L += matrix('Wizard or Jester (rows) with one %s card (columns)' % word, ['W', 'J'], RK, sp); L.append('')
    if kind == 'suited':
        TN = ['T%d' % i for i in range(1, 13)]
        L += matrix('Wizard or Jester (rows) with one trump (columns)', ['W', 'J'], TN, spt); L.append('')
        L += matrix('one trump (rows) with one side card (columns)', TN, RK, ts); L.append('')
        L += matrix('two trumps: lower (rows), higher (columns)', TN, TN, tt); L.append('')
    L += matrix('two %s cards of one suit: lower (rows), higher (columns)' % word, RK, RK, s1); L.append('')
    L += matrix('two %s cards of two suits: lower (rows), higher (columns)' % word, RK, RK, s2)
    return '```\n' + '\n'.join(L) + '\n```\n'
def seat1_sheet(fn='out/r60_seat1_bids_suited.csv'):
    """the first bidder's table after a suited turn-up in words, read from the hand-level CSV"""
    if not os.path.exists(fn): return ''
    import collections
    rows = list(csv.DictReader(open(fn))); RK = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
    sr = lambda nm: RK.index(nm[1:]); cards = lambda r: r['hand'].split()
    tr = lambda r: [int(h[1:]) for h in cards(r) if h[0] == 'T']; sd = lambda r: [h for h in cards(r) if h[0] in 'abc']
    def span(xs):
        xs = sorted(set(xs), key=RK.index); return ('%s to %s' % (xs[0], xs[-1])) if len(xs) > 1 else (xs[0] if xs else 'none')
    notpure = [r for r in rows if r['pure'] == '0']
    two1 = [r['hand'] for r in rows if len(tr(r)) == 2 and r['bid'] == '1']
    ta1 = sorted(set(tr(r)[0] for r in rows if r['hand_class'] in ('T + A', 'Ttop + A') and r['bid'] == '1'))
    front = collections.OrderedDict()
    for t in range(1, 13):
        allr = collections.defaultdict(list)
        for r in rows:
            if r['hand_class'] in ('T + x', 'Ttop + x') and tr(r) == [t]: allr[sr(sd(r)[0])].append(int(r['bid']))
        front[t] = [RK[k] for k, v in sorted(allr.items()) if min(v) == 2]
    grp = collections.OrderedDict()
    for t, v in front.items(): grp.setdefault(span(v) if v else 'no side card below the Ace', []).append('T%d' % t)
    wx2 = span([sd(r)[0][1:] for r in rows if r['hand_class'] in ('W + x', 'W + A') and r['bid'] == '2']); wx1 = span([sd(r)[0][1:] for r in rows if r['hand_class'] in ('W + x', 'W + A') and r['bid'] == '1'])
    jx1 = span([sd(r)[0][1:] for r in rows if r['hand_class'] in ('x + J', 'A + J') and r['bid'] == '1']); jx0 = span([sd(r)[0][1:] for r in rows if r['hand_class'] in ('x + J', 'A + J') and r['bid'] == '0'])
    as0 = span([[h for h in sd(r) if not h.endswith('A')][0][1:] for r in rows if r['hand_class'] == 'A + x (same suit)' and r['bid'] == '0'])
    def fr(same):
        d = collections.defaultdict(list)
        for r in rows:
            if r['hand_class'] == ('x + x (same suit)' if same else 'x + x (two suits)'):
                a, b = sd(r); d[(max(sr(a), sr(b)), min(sr(a), sr(b)))].append(int(r['bid']))
        out = []
        for hi in range(12, -1, -1):
            lows = [lo for (h, lo), v in d.items() if h == hi and min(v) >= 1]
            if lows: out.append('%s with %s' % (RK[hi], ('any card not above it' if min(lows) == 0 else 'the %s or better' % RK[min(lows)]) if len(lows) > 1 else 'the %s' % RK[lows[0]]))
        return '; '.join(out) if out else 'never'
    # cells where the bid depends on which side suits are held
    def canon(r):
        c = cards(r); ss = sd(r); return (tuple(sorted(h if h in ('W', 'J') or h[0] == 'T' else 's' + h[1:] for h in c)), len(ss) == 2 and ss[0][0] == ss[1][0])
    g = collections.defaultdict(list)
    for r in rows: g[canon(r)].append(r)
    dep = []
    for (key, same), v in g.items():
        if len(set(x['bid'] for x in v)) > 1:
            nm = ' and '.join(k[1:] if k[0] == 's' else k for k in key); nside = sum(1 for k in key if k[0] == 's')
            dep.append('%s%s (bids %s%s)' % (nm, ' of one side suit' if same else (' of two side suits' if nside == 2 else ' (side card)' if nside == 1 else ''), ' or '.join(sorted(set(x['bid'] for x in v))),
                                             (', at most %.2f points apart' % max(float(x['margin']) for x in v)) if 'margin' in v[0] else ''))
    L = ['**The first bidder after a suited turn-up, in words.** Read from `out/r60_seat1_bids_suited.csv`; the matrices above are the complete table. %d of the %d hands have a pure bid in this profile; the exceptions are %s.' % (
            len(rows) - len(notpure), len(rows), ', '.join('%s (%s / %s / %s)' % (r['hand'], r['p_bid0'], r['p_bid1'], r['p_bid2']) for r in notpure) or 'none'), '',
         '- **Wizard.** Two Wizards bid 2. Wizard plus any trump bids 2. Wizard plus a side card bids 1 with the %s and 2 with the %s. Wizard plus Jester bids 1.' % (wx1, wx2),
         '- **Jester.** Jester plus any trump bids 1. Jester plus a side card bids 0 with the %s and 1 with the %s. Two Jesters bid 0.' % (jx0, jx1),
         '- **Two trumps** bid 2, except %d low pairs that bid 1: %s.' % (len(two1), ', '.join(two1)),
         '- **One trump and a side Ace** bid 2, except with %s, which bid 1.' % ', '.join('T%d' % t for t in ta1),
         '- **One trump and a side card below the Ace** bid 1, or 2 when the side card is high enough: ' + '; '.join('%s: %s' % (', '.join(v), k) for k, v in grp.items()) + '.',
         '- **Side Ace and another side card** bid 1, except Ace with the %s of its own suit, which bids 0.' % as0,
         '- **Two side cards below the Ace, two suits** bid 0, except: %s, which bid 1.' % fr(False),
         '- **Two side cards below the Ace, one suit** bid 0, except: %s, which bid 1.' % fr(True),
         '- **Where the suits matter.** The side suits are interchangeable, yet at %d kinds of hand the profile bids differently depending on which suits are held: %s. These are near-ties, and the list above leaves them out.' % (len(dep), '; '.join(dep)) if dep else '', '']
    return '\n'.join(L)
def first_met(log, thr):
    """first evaluation (iteration, CPU-s) at which the NashConv contribution of the current strategy is <= thr"""
    for l in log:
        if float(l['nc_cur']) <= thr: return int(l['iter']), float(l['cpu_sec'])
    return None
def fu_ledger():
    """CPU of the follow-up: rows of cpu_ledger.csv after the marker line"""
    tot = 0.0; on = False
    for line in open('cpu_ledger.csv'):
        if line.startswith('# ---- follow-up'): on = True; continue
        p = line.rstrip('\n').split(',')
        if on and len(p) >= 5:
            try: tot += float(p[1])
            except ValueError: pass
    return tot
GBd = lambda mib: mib * 1.048576 / 1000
def real_verdict(RB):
    R = RB['suited']['rules']; RJ = RB.get('jester', {}).get('rules', {}); n1 = sum(1 for r in csv.DictReader(open('out/r60_seat1_bids_suited.csv')) if r['hand_class'] in ('T + T', 'Ttop + T (lower trump)', 'Ttop + T (second trump)') and r['bid'] == '1')
    mc = rd('out/realdeck_method_check_w20.txt'); import re
    m = re.search(r'suited upcard, second player.*?\n.*?the filter moves the figure by ([0-9.]+)', mc); filt = ('%.2f' % float(m.group(1))) if m else 'n/a'
    uj = (' (%.2f after a Jester turn-up)' % RJ['seat2_bid0_under_led_wizard_throws_stronger_unfiltered']) if RJ.get('seat2_bid0_under_led_wizard_throws_stronger_unfiltered') is not None else ''
    zj = (' After a Jester turn-up: %.3f / %.3f / %.3f.' % tuple(RJ['seat%d_bid0_with_wizard' % i] for i in (1, 2, 3))) if RJ else ''
    L = ['**Which of the earlier rules hold on the real deck.** Section 3.5 sorted the rules of the smaller decks into persisting and not persisting. '
         'This is how they come out for suited turn-ups of the real deck (52 of 60), first bidder unless stated. The table has the figures.', '',
         '- *Persisting rules that hold.* Wizard plus the top trump bids 2 (%.2f). Wizard plus another trump bids 2 (%.2f). Jester plus the top trump bids 1 (%.2f). Jester plus another trump bids 1 (%.2f). '
         'The top two trumps bid 2 (%.2f). Nobody bids zero with a Wizard: %.3f / %.3f / %.3f for seats 1 / 2 / 3.%s '
         'A zero-bidding seat 2 throws his stronger card under a led Wizard with probability %.2f%s. That figure counts every such decision. The small decks counted only decisions that can change the result, which raised the W20 figure by %s (`out/realdeck_method_check_w20.txt`). '
         'The dealer\'s unloading was not read out.' % (R['first_W_Ttop_bid2'], R['first_W_T_bid2'], R['first_J_Ttop_bid1'], R['first_J_T_bid1'], R['first_top_two_trumps_bid2'],
                                                       R['seat1_bid0_with_wizard'], R['seat2_bid0_with_wizard'], R['seat3_bid0_with_wizard'], zj, R['seat2_bid0_under_led_wizard_throws_stronger_unfiltered'], uj, filt),
         '- *A persisting rule that cannot be tested.* "The leader with a Wizard, a side Ace and a bid of 1 leads the Wizard." In this profile the first bidder bids 2 with a Wizard and a side Ace, so the situation has probability zero.',
         '- *Rules that did not persist, and fail here too.* "Two trumps bid 2 only when they are the top two": %.2f of the other trump pairs bid 2, and only %d low pairs bid 1. '
         '"The dealer bids the residual": with two trumps below the top his mean bid is %.2f after one claimed trick and %.2f after two. A residual bidder would bid 1 and 0.' % (
             R['first_other_two_trumps_bid2'], n1, R['dealer_two_trumps_below_top_meanbid_after_sum1'], R['dealer_two_trumps_below_top_meanbid_after_sum2']),
         '- *A rule that was weakening and did not weaken further.* "Wizard plus a side card or a Jester bids 1" went 1.00, 0.80, 0.78, 0.71 from W16 to W28. On the real deck it is %.2f. The hands that bid 2 are exactly Wizard plus a side King or Ace.' % R['first_W_side_or_J_bid1'],
         '- *The shifting rule keeps its direction.* The leader with a Wizard and a low side card who bid 1 leads the Wizard with probability %.2f when the dealer bid 0 and %.2f when the dealer bid 1.' % (
             R['leader_W_plus_x_bid1_leadW_dealer_bid0'], R['leader_W_plus_x_bid1_leadW_dealer_bid1']),
         '- *The two changes seen on D24 (Section 3.7) do not appear after a suited turn-up.* "Wizard plus another trump bids 2" is %.2f here (0.56 on D24), and the dealer never bids zero with a Wizard (0.03 on D24). '
         'A third of D24 is special cards; the real deck has 8 in 60.' % R['first_W_T_bid2'], '']
    return '\n'.join(L)
def real_values_text(RB, info):
    """the value of every bid at every bid decision (bidvalues): table and the first bidder's close calls"""
    if not all('bid_values' in RB.get(k, {}) for k in info): return ''
    L = ['**The value of every bid (exact for these profiles).** For every bid decision the best-response traversal gives the expected score of each of the three bids, '
         'when the seat then plays a best response and the other two seats follow the profile (`bidvalues`, mask-based evaluation; `out/r60_r*_bidvalues.csv.gz`). '
         'So every bid of the tables above can be checked on its own. For seat 1 the three expected scores are in the seat-1 CSV files (columns `ev_bid0`, `ev_bid1`, `ev_bid2`, `best_bid`, '
         '`margin` between the best and the second-best bid, `loss_of_bid`, and `loss_total` for bid and play together), in points, given the hand.', '']
    ex = []
    for fn, lab in (('out/r60_seat1_bids_suited.csv', 'After a suited turn-up'), ('out/r60_seat1_bids_jester.csv', 'After a Jester turn-up')):
        if not os.path.exists(fn): continue
        rows = list(csv.DictReader(open(fn)))
        if 'ev_bid0' not in rows[0]: continue
        g = {r['hand']: r for r in rows}; bits = []
        for h, nm in (('W W', 'two Wizards'), ('W J', 'Wizard and Jester'), ('J J', 'two Jesters')):
            if h in g: bits.append('%s score %s / %s / %s with a bid of 0 / 1 / 2' % (nm, g[h]['ev_bid0'], g[h]['ev_bid1'], g[h]['ev_bid2']))
        nb = [r for r in rows if r['bid'] != r['best_bid']]; close = sorted([r for r in rows if float(r['margin']) < 0.1], key=lambda r: float(r['margin']))
        ex.append('%s (seat 1, %d hands): %s. The bid of the profile is the best bid at %d hands. %s The largest loss at any hand, bid and play together, is %.2f points. '
                  '%d hands are close calls, with less than 0.1 points between the two best bids: %s. %d hands have less than 0.5 points and %d less than 1 point.' % (
                  lab, len(rows), '; '.join(bits), len(rows) - len(nb),
                  ('At the other %d the best bid is better by %s points (%s).' % (len(nb), ', '.join('%.2f' % float(r['loss_of_bid']) for r in nb), '; '.join('%s: %s instead of %s' % (r['hand'], r['best_bid'], r['bid']) for r in nb))) if nb else '',
                  max(float(r['loss_total']) for r in rows), len(close), ', '.join(r['hand'] for r in close), sum(1 for r in rows if float(r['margin']) < 0.5), sum(1 for r in rows if float(r['margin']) < 1.0)))
    L.append(rd('out/r60_bid_values.md')); L.append('')
    L += [e for x in ex for e in (x, '')]
    w = []
    for k in info:
        for sname in ('seat2', 'seat3'):
            b = RB[k]['bid_values'][sname]; d = b['largest_loss_where']
            w.append('%s after a %s turn-up: %.2f points with %s after the bids %s' % (sname.replace('seat', 'seat '), k if k == 'suited' else 'Jester', b['largest_loss_at_a_decision_with_probability_1e6_or_more'], d['hand'], ', '.join(str(x) for x in d['earlier_bids'])))
    L.append('Seats 2 and 3: the worst single decisions are ' + '; '.join(w) + '. The lists are in `out/r60_bids.json` under `bid_values`.')
    L.append('')
    L.append('What this does and does not certify. Each margin is exact against the other two seats of this profile. It shows that the bid tables are near-best replies hand by hand, and where two bids are almost equal. '
             'It does not show that every equilibrium bids the same: at the close calls another near-equilibrium may bid differently, and the side suits are not treated alike at some of them '
             '(the matrices mark them with two digits).')
    L.append('')
    return '\n'.join(L)
if RL:
    info = RL['info']; RB = RL['RB']; tm = J('runs/time_r60_r0.result.json'); EX60 = SC.get('extrapolation_60_cards_3_players', {}); pred = EX60.get('cpu_seconds_per_iteration_60_cards') or {}
    avail = [l.strip() for l in open('logs/real60.log') if 'start with' in l]
    lines = ["""This section was added after the first version of this report. Section 3.4 said that the two single-branch roots of the
60-card deck need 4.1 GB each in two-table mode. The machine had 7.9 GB available when they were started (7546 MB or more, `logs/real60.log`), so they were run.
Deck: 4 x 13 + 4 Wizards + 4 Jesters, three players, hand size two: 2.43 x 10^11 deals and 5.6 x 10^9 information sets in
all (`out/sizes.txt`). Root 0 is the suited upcard and root 14 the Jester upcard; each has 229,957,809 table entries.
Every real-deck process ran alone, under `nice -n 5` and `ulimit -v 5800000`, and was started only with at least 5500 MB of
memory available by `free -m` (3500 MB for the certificate steps). The solver ran in two-table mode: regrets and current strategy. Every
10 iterations it evaluated the current strategy with the fast evaluation and wrote the best one seen to disk.
""", RL['text']]
    if tm and pred:
        seg = []; tot_pred = 0.0; tot_act = 0.0; its = []
        for kind, x in info.items():
            r = x['res']; lg = x['log']; f10 = (float(lg[0]['cpu_cfr']) + float(lg[0]['cpu_maint'])) / int(lg[0]['iter'])
            seg.append('%s root: %.2f extrapolated; measured %.2f over the first %s iterations and %.2f over all %d' % (kind.capitalize(), pred[kind + '_root'], f10, lg[0]['iter'], (r['cpu_cfr'] + r['cpu_maint']) / r['iterations_run'], r['iterations_run']))
            thr = (0.003 / x['mult']) if kind == 'suited' else 0.001; fm = first_met(lg, thr)
            tot_pred += EX60['iterations_central'][kind] * pred[kind + '_root'] * EX60['evaluation_overhead_factor_measured']
            if fm: tot_act += fm[1]; its.append('%d for the %s root (extrapolation assumed %d)' % (fm[0], kind if kind == 'suited' else 'Jester', EX60['iterations_central'][kind]))
            else: its.append('not met for the %s root' % (kind if kind == 'suited' else 'Jester'))
        r0 = info['suited']['res'] if 'suited' in info else list(info.values())[0]['res']
        lines.append('**The extrapolation of Section 3.4, checked out of sample.** It was fitted on 6-iteration timing runs of decks with 20 to 44 cards. '
                     'CPU-s per iteration: the 3-iteration timing run of the suited root measured %.2f. %s. The cost per iteration falls during a run, so the fit, made on first iterations, is a little high for a whole solve. '
                     'Iterations to the protocol targets of Section 3.3 (0.003 for the suited roots together, 0.001 for the Jester root, as contributions to total NashConv): %s. '
                     'CPU to those targets, evaluations included: %.0f CPU-s measured for the two roots against %.0f extrapolated in the central case. '
                     'Memory: 18 bytes per entry by formula, which is %.2f GB; measured peak %.2f GB in the solve and %.2f GB in the timing run without evaluation (16 bytes per entry: %.2f GB).' % (
                     (tm['cpu_cfr'] + tm['cpu_maint']) / tm['iters'], '. '.join(seg), '; '.join(its), tot_act, tot_pred,
                     r0['table_entries'] * 18.0 / 1e9, GBd(r0['maxrss_MB']), GBd(tm['maxrss_MB']), r0['table_entries'] * 16.0 / 1e9))
        lines.append('')
        if 'wizard_root' in pred:
            wz = pred['wizard_root']; ef = EX60['evaluation_overhead_factor_measured']
            lines.append('**What is left: the Wizard-upcard root.** %.3g table entries: %.1f GB with two tables, %.1f GB with three (exact). Extrapolated cost %.0f CPU-s per iteration. '
                         'At the %d iterations of the central case that is %.1f core-hours, at the 450 iterations of the pessimistic case %.1f core-hours. It was not run: the machine has 8 GB.' % (
                         EX60['table_entries']['wizard'], EX60['table_entries']['wizard'] * 18.0 / 1e9, EX60['table_entries']['wizard'] * 26.0 / 1e9, wz,
                         EX60['iterations_central']['wizard'], EX60['iterations_central']['wizard'] * wz * ef / 3600, 450 * wz * ef / 3600))
            lines.append('')
    lines.append('**What the profile says.** Everything below is read from the certified profiles without enumerating deals: values and best responses by the solver\'s '
                 'traversal, hit probabilities by the same traversal with indicator payoffs (`hitprob`), bid statistics by exact sums over pairs of hands (`realdeck.py`). '
                 'Both read-outs agree with deal enumeration on W20 (Section 5, item 13). The first table of this section has the seat values; the second has the hit probabilities and the bid frequencies.')
    lines.append('')
    lines.append('Seat 1\'s bid for every two-card hand is in `out/r60_seat1_bids_suited.csv` (%s type-level hands, which are %s card-level hands) and `out/r60_seat1_bids_jester.csv` (%s and %s); '
                 'the bids of seats 2 and 3 for every hand and every history of earlier bids, with the expected score of each bid, are in `out/r60_seat2_bids_*.csv.gz` and `out/r60_seat3_bids_*.csv.gz`; '
                 'the raw bidding strategy of all seats is in `out/r60_r0_bids.csv.gz` and `out/r60_r14_bids.csv.gz`. Trumps are written T1 (lowest remaining) to T12 (highest). '
                 'The solved game has the 2 of trumps turned up, so T1 is the 3 and T12 the Ace; for any other turn-up renumber the twelve remaining trumps in order. Side suits are a, b, c.' % (
                 RB.get('suited', {}).get('hands_type_level', '?'), RB.get('suited', {}).get('hands_card_level', '?'), RB.get('jester', {}).get('hands_type_level', '?'), RB.get('jester', {}).get('hands_card_level', '?')))
    lines.append('')
    lines.append(rd('out/r60_bids.md')); lines.append('')
    lines.append('Card classes: W Wizard, J Jester, Ttop the highest remaining trump, T another trump, A a side Ace, x another side card. '
                 'With a Jester turned up there is no trump, so every suited card is A or x. "Pure" is given for seat 1; the share of pure decisions of seats 2 and 3 is in the table above and, by history, in the tables below.'); lines.append('')
    cond = rd('out/r60_bids_conditional.md'); cs = cond.split('**Jester upcard, seat 2')[0].strip()
    lines.append('**Seats 2 and 3 given the earlier bids** (suited upcard; the same two tables for the Jester upcard are in `out/r60_bids_conditional.md`).'); lines.append('')
    lines.append(cs); lines.append('')
    lines.append(real_tables('r60', 13, RB)); lines.append('')
    lines.append('**The first bidder\'s complete bid table.**'); lines.append('')
    lines.append(seat1_matrices('suited')); lines.append(seat1_matrices('jester'))
    lines.append(seat1_sheet())
    lines.append(real_values_text(RB, info))
    lines.append(real_verdict(RB))
    lines.append(real_rules(RB, J('out/rules_w28.json'))); lines.append('')
    lines.append('**Levels beside the four-suit decks.** Conditional on the upcard class. The W decks have two Wizards and two Jesters, the real deck four of each, so this is not one family. Statistics exist up to W28.'); lines.append('')
    lines.append(real_compare(RL))
    cS = info.get('suited'); cJ = info.get('jester')
    if cS and cJ:
        lines.append('Reading, with the caution of Section 3.5. After a suited turn-up the levels continue the direction seen from W20 to W36: seat values a little lower, the dealer\'s edge near 6 points (%.2f), '
                     'all three making their bid less often (%.3f). After a Jester turn-up the real-deck values sit beside those of W36 and do not continue the fall of seats 2 and 3. '
                     'No trend is claimed from one deck of a different family.' % (cS['val'][2] - cS['val'][0], cS['hit']['all_hit_conditional'] if cS['hit'] else float('nan')))
        lines.append('')
    trj = ', '.join('%.4f' % (float(l['nc_cur']) / cJ['w']) for l in cJ['log']) if cJ else 'n/a'
    futot = fu_ledger()
    lines.append("""**Limits of this section.**

- **No certificate for the whole round.** The Wizard turn-up (4 of 60) was not run. Values, bids and NashConv after a Wizard turn-up are unknown.
- **No independent check at 60 cards.** The brute-force evaluator would enumerate 4.06 x 10^9 deals for one upcard. At the 9 to 10 microseconds per deal
  measured on D24 that is about 10 CPU-hours, and its information-set keys and card sets hold at most 32 card types; the real deck has 54. It was not attempted.
  What stands in for it: the mask-based and the fast evaluation give the same certificate to 8 decimals on both profiles; the two evaluations agree on 50,000 random
  inputs at 60 cards; and on D24, the small deck with four Wizards and four Jesters, the same solver agrees with the brute force on all three upcard classes
  (27,255,690 deals, largest difference 3e-8; Section 5, item 11).
- **The profiles are current strategies** of iteration %d (suited) and %d (Jester). The average strategy was never formed; it needs a third table (6.0 GB in all).
  The current strategy does not improve monotonically. The Jester root went %s. The saved profile is the best one evaluated, not the last one of a converged run.
- **One profile per root.** The thresholds of the bid tables belong to this profile. The value table above bounds what each bid loses against this profile; it does not say what
  other equilibria bid at the close calls. Other near-equilibria were not sampled at this size.
- **Play was hardly read out.** Only the leader's choice with a Wizard and seat 2's choice after a Wizard lead. The dealer's unloading, and every statistic that needs deal enumeration
  (score distributions, tricks taken, mixed plays), do not exist for the real deck.
- **The strategy files are not kept.** Each is 1.84 GB. They were deleted after the read-outs; `real_root.sh` regenerates them. Reruns of W20 and D24 reproduced their certificates bit for bit; the real-deck runs were not repeated.
- **CPU.** The follow-up used %.0f CPU-s (%.1f CPU-minutes) of its 40 CPU-minutes, compiles and small scripts included as an estimate (Section 6).""" % (
        cS['res']['iters'] if cS else -1, cJ['res']['iters'] if cJ else -1, trj, futot, futot / 60))
    B['REAL'] = '\n'.join(lines)
    # ---- the summary, Section 4 and Section 6 now that the real-deck roots exist
    p6 = []
    for kind, x in info.items():
        p6.append('%s upcard (%d of %d turn-ups): conditional NashConv **%.6f** at iteration %d, %.0f CPU-s for the solve, %.1f GB' % (
            kind.capitalize(), x['nup'], 60, x['cond'], x['res']['iters'], x['l_solve']['cpu'], GBd(x['res']['maxrss_MB'])))
    r0 = info['suited']['res'] if 'suited' in info else None
    real6 = ('**%d of the 60 turn-ups are certified; the Wizard turn-up was not run** (follow-up run, Section 3.8). ' % sum(x['nup'] for x in info.values()) + '. '.join(p6) + '. '
             'Both profiles are current strategies; both certificates were recomputed with the original evaluation code. The Wizard-upcard root needs %.1f GB even with two tables, so '
             '**the round as a whole has no certificate**. Nothing at 60 cards is checked by independent code.' % (EX60['table_entries']['wizard'] * 18.0 / 1e9 if EX60 else float('nan')))
    bvS = RB.get('suited', {}).get('bid_values', {}).get('seat1')
    if bvS and os.path.exists('out/r60_seat1_bids_suited.csv'):
        rws = list(csv.DictReader(open('out/r60_seat1_bids_suited.csv')))
        if 'best_bid' in rws[0]: real6 += ' After a suited turn-up the first bidder\'s bid is the best bid against the other two seats of the profile at %d of his %d hands, and no hand loses more than %.2f points.' % (
            sum(1 for r in rws if r['bid'] == r['best_bid']), len(rws), max(float(r['loss_total']) for r in rws))
    if r0 and tm and pred: real6 += ' The cost per iteration was %.1f CPU-s at the start and %.1f on average, against %.1f extrapolated.' % ((tm['cpu_cfr'] + tm['cpu_maint']) / tm['iters'], (r0['cpu_cfr'] + r0['cpu_maint']) / r0['iterations_run'], pred['suited_root'])
    real8 = ' On the real deck, after a suited turn-up, the first three hold and the last two fail as well (Section 3.8).'
    real10 = ' Neither change appears on the real deck after a suited turn-up. D24 is now checked by brute force on all three upcard classes.'
    real11 = 'The real deck has no certificate for the whole round: its Wizard turn-up (4 of 60) was not run. Nothing at 60 cards is checked by independent code, and the real-deck profiles are current strategies of iteration 40 and 60.'
    notdone1 = """- **The real deck has no certificate for the whole round.** Its suited and Jester turn-ups, 56 of 60, are certified
  (Section 3.8). The Wizard-upcard root was not run: %.1f GB with two tables, %.1f GB with three, on a machine with 8 GB.
- **Nothing at 60 cards is checked by independent code.** The brute force would take about 10 CPU-hours per upcard and its
  keys do not hold 54 card types. Section 3.8 lists what stands in for it.
- **The real-deck profiles are current strategies after 40 and 60 iterations**, nearly pure by construction, one per root.
  Their bid tables describe these profiles; the spread between near-equilibria at 60 cards was not measured.
- **On the real deck play was hardly read out**: the unloading rule for seat 2 only and without the payoff-relevance
  filter, nothing for the dealer, no statistic that needs deal enumeration.
- **The figures of Section 3.4 for the Wizard root remain extrapolations**, except its table size.""" % (EX60['table_entries']['wizard'] * 18.0 / 1e9, EX60['table_entries']['wizard'] * 26.0 / 1e9)
else:
    B['REAL'] = 'The real-deck roots were not run.'
    real6 = 'The 60-card deck was not run.'; real8 = ''; real10 = ''; real11 = 'The 60-card deck was not run.'
    notdone1 = """- **The 60-card deck was not run.** Its Wizard-upcard root needs 24 GB with this solver; this machine had 7 GB, shared with
  other jobs. Every figure for it in Section 3.4 is an extrapolation, except the table sizes."""
B['SUMMARY'] = B['SUMMARY'].replace('%%REAL6%%', real6).replace('%%REAL8%%', real8).replace('%%REAL10%%', real10).replace('%%REAL11%%', real11)
B['NOTDONE'] = B['NOTDONE'].replace('%%NOTDONE1%%', notdone1)
B['REPRO'] = B['REPRO'].rstrip() + """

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

""" + rd('out/cpu_followup.md') + """
"""
B['REPRO'] = B['REPRO'].replace('It includes the abandoned and exploratory runs. The whole project used about 29 CPU-minutes of its 50.',
                                'It includes the abandoned and exploratory runs. The first phase used about 29 CPU-minutes of its 50.')
BLOCKS = B
