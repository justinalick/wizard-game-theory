# X1: exact value ranges over the round-1 family F

Worker EXACT, 2026-12-21. Everything in this directory is new; no existing file was changed.

## Question

The paper (Section 5.3) gives the range of each seat's round-1 value over the family F of
three-player Wizard-turn-up equilibria from grids: seat 1 18.656–18.707, seat 2 19.446–19.513,
dealer 24.518–24.585. X1 computes the exact minimum and maximum over F (tie-free region) as
rationals, with a feasible witness for each endpoint verified by two existing exact verifiers.

F is the family the referee describes in `../REPORT.md`: a suited dealer names his own suit; a
Wizard holder names suit t with probability w_t and a Jester holder with probability j_t
(sum w = sum j = 1); seats 1 and 2 bid by forward induction (the 3/7 posterior test).

## Method (x1_extremes.py, x1_lib.py)

1. Per suit t the seats' bidding rule depends only on (w_t, j_t). A grid scan at step 1/96
   (9409 points, 4 of them on a tie) finds 10 distinct rules. For each rule the exact polygon in
   the unit square is the set where every 3/7 test has the rule's sign (exact half-planes in
   Fractions, clipped). The ten polygon areas sum to exactly 1, so no other rule occurs in F off
   the tie lines. Every tie-free point of the referee's `../cells_24.txt` (624 cells) agrees with
   the polygons on masks and values (0 disagreements).
2. Seat 1 and 2 values are, for a fixed rule per suit, affine in (w_t, j_t) and summed over the
   four suits (exact forms over 59·58·57). The dealer's value is
   (sum_r S_r + 3u* + 80·58·57)/(59·58·57), where u* is the Wizard holder's best suit value.
   The dealer has no exact tie in any rule; condition (S) (own suit best for a suited dealer)
   holds with margin at least 5/29; the Jester holder always scores 20.
3. Condition (W): suits with w_t > 0 must give the Wizard holder the maximal value u*. The
   Wizard-holder value depends only on the rule (listed in the log), so for each multiset of
   four rules (715) the feasible set is a product of polygons with w restricted to the suits of
   maximal value. Each seat's min and max is a linear program in exact rationals (two-phase
   simplex with Bland's rule, `lp_max`). 86 multisets are feasible.
4. Attained or only a limit: a second LP maximizes the smallest slack of the 3/7 tests that are
   tight at the optimum while holding the objective at its optimum. Positive slack means a
   tie-free profile attains the extreme. All six extremes are attained, and in every case the
   optimum over closed polygons (ties resolved as the rule says) equals the tie-free optimum.

## Results (x1_extremes.log, x1_witnesses.txt)

| Seat | Minimum | Maximum | Width |
| --- | --- | --- | --- |
| 1 | 1819415/97527 = 18.655501 | 608155/32509 = 18.707281 | 5050/97527 = 0.051781 |
| 2 | 1896515/97527 = 19.446051 | 1903090/97527 = 19.513468 | 6575/97527 = 0.067417 |
| Dealer | 2391190/97527 = 24.518236 | 799220/32509 = 24.584577 | 6470/97527 = 0.066341 |

All six equal the rationals behind the paper's grid figures (18.656, 18.707, 19.446, 19.513,
24.518, 24.585): the grids had already hit the exact extremes.

Witnesses (w and j by suit, suit 3 last):

| Extreme | w | j | Rules by suit |
| --- | --- | --- | --- |
| seat 1 min, seat 2 min | (1757, 657, 657, 657)/3728 | (6293, 2873, 2873, 2873)/14912 | 8\|7/K in every suit |
| seat 1 max, seat 2 max, dealer min | (0, 0, 0, 1) | (1, 0, 0, 0) | 7\|6/K, 9\|8/K, 9\|8/K, T\|9/A |
| dealer max | (0, 0, 0, 1) | (49, 49, 49, 733)/880 | 8\|8/K, 8\|8/K, 8\|8/K, 8\|7/A |

The minimum of seats 1 and 2 (both at the same profile) equals the value of the symmetric
convention A. So "no rule in F gives the two seats before the dealer less than the symmetric
convention" now holds exactly over F, not only on the grids. One profile maximizes both seats 1
and 2 and also minimizes the dealer.

## Verification (x1_verify.py, x1_verify.log)

Each witness is rebuilt as a full 59-card profile with the referee's `rv build` (forward
induction; 0 ties) and checked by:

- the referee's engines: `rv m1`, `rv m2` (plain enumeration of all ordered deals) and `rv m3`
  give byte-identical tables; `../judge.py` (exact) reports equilibrium: 0 non-optimal bids,
  0 ties, dealer's largest gain 0, 0 reachability mismatches;
- theory2's `r1verify.c`, default and `naive` modes: "EQUILIBRIUM (exact)", 0 ties, seat values
  equal to the judge's.

In every case the checked seat's value equals the LP extreme exactly. The smallest distance of
any posterior from 3/7 in the witnesses is 233/1871975 (min witness), 4/1071, 172/1094457 and
55/536389.

Negative controls, all rejected by the judge and by both r1verify modes:
- for each witness, the bid at the information set closest to 3/7 is flipped;
- the dealer-maximum profile with the bids kept and the Wizard holder naming suit 0 instead of
  suit 3: 7 non-optimal bids, dealer's largest gain 30/551.

Final line of the log: `ALL WITNESSES VERIFIED AND ALL CONTROLS REJECTED: True`.

## Commands

From this directory (python3 3.14, standard library only):

```
python3 -I x1_extremes.py 96 > x1_extremes.log         # writes x1_witnesses.txt
mkdir -p $BIN
gcc -O3 -I.. -o $BIN/rv ../rv.c
gcc -O3 -o $BIN/r1verify ../../../theory2/r1verify.c
BIN=$BIN WORK=<scratch dir> python3 -I x1_verify.py > x1_verify.log
```

`BIN` and `WORK` default to `/home/jhasole/wizard-scratch/exact/{bin,work}`. Profiles written to
WORK are about 10 KB each.

## CPU

`cpu.log` (user seconds): x1_extremes 32.8 s; x1_verify driver 1.7 s plus 137 child runs
totalling 2.6 s. Total under 40 CPU-seconds. A first run of x1_verify had a faulty second
negative control (it re-ran forward induction after moving the Wizard holder, so the profile
stayed an equilibrium); its driver and control lines (< 2 s) were removed from cpu.log when the
control was fixed.

## What this does and does not show

Shown: over F with all posteriors off 3/7, the exact min and max of each seat's value, each
attained by a profile that two independent exact verifiers accept as an equilibrium, and the
paper's grid figures are these exact values.

Not shown: profiles outside F. On the tie lines (measure zero in (w, j), for example the tie at
(w, j) = (1, 7/8) for seat 2's King after bid 1) a seat is indifferent and may mix its bid; such
mixed profiles are not in F, and their values are not covered here. The closed-polygon optimum
equals the tie-free one, so resolving a tie the way a neighbouring rule does never moves an
extreme. Outside the Wizard-turn-up round-1 game nothing is claimed.
