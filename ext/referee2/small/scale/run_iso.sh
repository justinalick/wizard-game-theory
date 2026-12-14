#!/bin/sh
# run_iso.sh -- Part B item 8, numerical side: the suited-root profile solved for turned-up card (suit 0, rank 0) is
# relabelled to turned-up rank 2 (referee's relabel_rank.awk) and evaluated by the brute force on the PHYSICAL turned-up
# card suit 2, rank 2 (id 12) of W24.  naive_sub.c plays the deal with the true cards and true trump suit 2 and swaps
# suits 0 and 2 only for the lookup.  The values and best-response values must equal those of turned-up card 0.
cd "$(dirname "$0")"
python3 ../rt.py scale_w24_relabel awk -F, -v OFS=, -v NRK=5 -v Q=2 -f relabel_rank.awk tmp/w24_r0.csv > tmp/w24_r0_q2.csv
python3 ../rt.py scale_w24_naive_u12 bin/naive_w24 tmp/w24_r0_q2.csv --upcard 12 > out/w24_naive_suit2_rank2.json 2> logs/w24_naive_u12.log
echo done > logs/run_iso.done
