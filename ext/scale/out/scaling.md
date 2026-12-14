| deck | cards | deals | information sets | iterations to 0.01 (better of average and current strategy): S / W / J | CPU-s per iteration: S / W / J | sum | CPU-s per evaluation: S / W / J | CPU-s to 0.01 (iterations only) | table entries, Wizard root | peak RSS MB, Wizard root |
|---|---|---|---|---|---|---|---|---|---|---|
| W16 | 16 | 7.207e+06 | 4.904e+06 | 20 / 20 / 20 | 0.0225 / 0.0695 / 0.0247 | 0.1167 | 0.06 / 0.11 / 0.06 | 2 | 3190086 | 81 |
| W20 | 20 | 4.884e+07 | 1.951e+07 | 20 / 20 / 60 | 0.0563 / 0.2080 / 0.0595 | 0.3238 | 0.14 / 0.32 / 0.15 | 9 | 11508440 | 285 |
| D24 | 24 | 2.18e+08 | 1.971e+07 | 80 / 20 / not reached | 0.0873 / 0.3320 / 0.0796 | 0.4988 | 0.23 / 0.53 / 0.24 | - | 11508440 | 283 |
| W24 | 24 | 2.18e+08 | 5.531e+07 | 40 / 20 / 20 | 0.1172 / 0.4390 / 0.1220 | 0.6782 | 0.27 / 0.69 / 0.33 | 16 | 25553576 | 629 |
| W28 | 28 | 7.459e+08 | 1.313e+08 | 40 / 20 / 40 | 0.2311 / 0.8860 / 0.2172 | 1.3343 | 0.57 / 1.34 / 0.37 | 36 | 49706616 | 1208 |
| W32 | 32 | 2.12e+09 | 2.748e+08 | 40 / 20 / 20 | 0.3965 / 1.4155 / 0.4375 | 2.2495 | 0.71 / 2.21 / 0.64 | 53 | 87948872 | 2110 |
| W36 | 36 | 5.259e+09 | 5.234e+08 | 20 / 20 / 20 | 0.6500 / 2.0380 / 0.6415 | 3.3295 | 1.08 / 3.61 / 1.00 | 67 | 144925208 | 2435 |

| fit (power law y = a x^p, least squares in logs) | p | s.e. of p | a | largest relative residual | points |
|---|---|---|---|---|---|
| cpu_per_iter_suited_vs_cards | 4.18 | 0.03 | 2.05e-07 | 2% | 5 |
| cpu_per_iter_wizard_vs_cards | 3.94 | 0.15 | 1.62e-06 | 9% | 5 |
| cpu_per_iter_jester_vs_cards | 4.12 | 0.14 | 2.55e-07 | 8% | 5 |
| cpu_per_iter_3roots_vs_cards | 4.02 | 0.10 | 1.96e-06 | 5% | 5 |
| cpu_per_iter_3roots_vs_deals | 0.50 | 0.01 | 4.28e-05 | 4% | 5 |
| cpu_per_iter_3roots_vs_infosets | 0.72 | 0.01 | 1.91e-06 | 4% | 5 |
| cpu_per_eval_3roots_vs_cards | 3.77 | 0.08 | 7.78e-06 | 4% | 5 |
| iters_to_0p01_suited_vs_cards | 0.14 | 0.94 | 19.2 | 36% | 5 |
| iters_to_0p01_wizard_vs_cards | -0.00 | 0.00 | 20 | 0% | 5 |
| iters_to_0p01_jester_vs_cards | -1.54 | 0.91 | 4.66e+03 | 44% | 5 |
| cpu_to_0p01_vs_cards | 3.61 | 0.29 | 0.000184 | 17% | 5 |
| timing_suited_root_fast0_vs_cards | 5.08 | 0.07 | 2.07e-08 | 4% | 6 |
| timing_suited_root_fast0_traversal_only_vs_cards | 5.20 | 0.07 | 1.26e-08 | 5% | 6 |
| timing_suited_root_fast1_vs_cards | 4.04 | 0.01 | 3.84e-07 | 2% | 7 |
| timing_suited_root_fast1_traversal_only_vs_cards | 3.96 | 0.01 | 4e-07 | 1% | 7 |

| timing-only run, suited root | cards | terminal evaluation | CPU-s per iteration | of which traversal | peak RSS MB |
|---|---|---|---|---|---|
| 6 iterations | 20 | mask-based | 0.0883 | 0.0750 | 68 |
| 6 iterations | 20 | fast | 0.0683 | 0.0567 | 68 |
| 6 iterations | 24 | mask-based | 0.2133 | 0.1850 | 149 |
| 6 iterations | 24 | fast | 0.1450 | 0.1183 | 149 |
| 6 iterations | 28 | mask-based | 0.4517 | 0.3983 | 287 |
| 6 iterations | 28 | fast | 0.2733 | 0.2183 | 287 |
| 6 iterations | 32 | mask-based | 0.8867 | 0.7900 | 504 |
| 6 iterations | 32 | fast | 0.4583 | 0.3650 | 504 |
| 6 iterations | 36 | mask-based | 1.7367 | 1.5783 | 821 |
| 6 iterations | 36 | fast | 0.7350 | 0.5767 | 821 |
| 6 iterations | 40 | mask-based | 2.9717 | 2.7267 | 1274 |
| 6 iterations | 40 | fast | 1.1350 | 0.8867 | 1274 |
| 6 iterations | 44 | fast | 1.6683 | 1.3067 | 1886 |
