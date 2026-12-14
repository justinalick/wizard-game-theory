| step of the follow-up | runs | CPU-s | wall-s | peak RSS, MB of 2^20 bytes |
|---|---|---|---|---|
| D24 again: solve, certificate and dump of its three roots | 9 | 57 | 64 | 283 |
| D24: brute force on a suited, a Jester and a Wizard upcard | 3 | 254 | 287 | 1234 |
| real deck, suited root: timing run, 3 iterations | 1 | 18 | 18 | 3516 |
| W20: checks of the two-table options, of realdeck.py, hitprob and bidvalues | 41 | 76 | 89 | 74 |
| real deck, suited root: solve (40 iterations, 4 evaluations) | 1 | 202 | 210 | 3832 |
| real deck, suited root: certificate, mask-based evaluation | 1 | 34 | 36 | 2076 |
| real deck, suited root: certificate with the fast evaluation (three times: once, and after each rebuild) | 3 | 25 | 25 | 2076 |
| real deck, suited root: hit probabilities | 1 | 33 | 34 | 1762 |
| real deck, suited root: bid dump (twice) | 2 | 2 | 2 | 1761 |
| real deck, Jester root: solve (60 iterations, 6 evaluations) | 1 | 291 | 333 | 3835 |
| real deck, Jester root: certificate, mask-based evaluation | 1 | 35 | 35 | 2073 |
| real deck, Jester root: certificate with the fast evaluation (three times) | 3 | 24 | 25 | 2073 |
| real deck, Jester root: hit probabilities | 1 | 35 | 35 | 1762 |
| real deck, Jester root: bid dump (twice) | 2 | 2 | 2 | 1761 |
| real deck: bid tables and rules (realdeck.py) | 4 | 14 | 15 | 90 |
| final source against the original solver on W11, and self-test (twice) | 6 | 46 | 47 | 119 |
| not measured, estimate: compiles, leaftest at 60 cards, small scripts | 1 | 100 | 100 | - |
| real deck, suited root: value of every bid at every bid decision | 1 | 35 | 36 | 2077 |
| real deck, Jester root: value of every bid at every bid decision | 1 | 36 | 37 | 2073 |
| **total of the follow-up** (of which real-deck processes: 772) | | **1319** (22.0 CPU-minutes) | | |
