# Round 1 of Wizard solved exactly (n = 3, 4, 5, 6 players)

All numbers below are produced by `make_outputs.py` from the exact (integer / rational) output of the solver; decimals are rounded for display only.

## 0. Summary of the main findings

1. **Solved exactly.** Round 1 has a pure perfect Bayesian equilibrium for every n = 3..6: sequential bids by forward induction on exact posteriors plus a fixed point for the dealer's trump choice when a Wizard is turned up. The fixed point is the *only* one among all 8192 pure own-suit/other-suit rules and best-reply iteration reaches it from every one of them. No exact tie q = 3/7 occurs at any information set (closest miss: q = 448/1045 = 0.42871 against 3/7 = 0.42857; n = 3, turn-up W, seat 1, history -, card T8; n = 4, turn-up W, seat 1, history -, card T9), and every bid-1 set is a rank threshold.
2. **Any trump is a strong card.** First bidder, suited turn-up: bid 1 with a Wizard or with a trump that at most m unseen trumps can beat, m = 11, 10, 6, 4 for n = 3, 4, 5, 6 (in ranks: any; >=4 (>=3); >=8 (>=7); >=10 (>=9), the bracket applying when the turned-up trump outranks your card); an off-suit card is worth a bid only for n = 3 (>=J). Jester turn-up (no trump): any suited card >=2, >=4, >=8, >=10. Wizard turn-up: a card of the named suit >=8, >=9, >=10, >=J. A Jester never bids 1.
3. **Later seats (suited turn-up).** After no earlier 1-bid: bid 1 with a Wizard or (almost) any trump. After exactly one earlier 1-bid: only with a Wizard or one of the very top unseen trumps (the earlier the 1-bid, the higher the bar). After two earlier 1-bids (n >= 4): pass with every trump, and pass even with a Wizard except in a few listed histories (section D); for n = 3 the dealer still bids 1 after two 1-bids with a Wizard or a trump with H<=1.
4. **Dealer's trump choice (Wizard turned up).** Equilibrium rule: n = 3: always name your own suit; n = 4: name your own suit iff your card is a 4 or higher; n = 5: name your own suit iff your card is a 5 or higher; n = 6: name your own suit iff your card is a 6 or higher (i.e. own suit iff rank >= n, for n >= 4). This contradicts the rough check in the brief: with a 7 and n = 4, naming the own suit is worth 24.87 points against 18.97 for another suit, because the dealer hears three bids before his own (without listening it would be 12.42 against 18.97).
5. **Seat values (expected round-1 score).** n = 3: 14.11, 18.17, 19.36; n = 4: 14.87, 18.50, 19.20, 19.67; n = 5: 16.06, 18.47, 19.06, 19.35, 19.71; n = 6: 16.99, 18.59, 18.93, 19.18, 19.42, 19.71. The dealer is worth 5.26, 4.81, 3.65, 2.72 points more than the first bidder (n = 3..6).
6. **Value of listening to the bids** (equilibrium minus prior-threshold bidding): 0 for seat 1 and rising with the seat; for the dealer 0.91, 1.72, 1.95, 1.92 points (n = 3..6); for seat 2 0.19, 0.60, 0.40, 0.26.
7. **Bids.** The sum of bids equals 1 with probability 0.556, 0.585, 0.595, 0.605; all players hit their bid with probability 0.524, 0.549, 0.556, 0.561 (prior-threshold bidding: 0.487, 0.450, 0.432, 0.424).
8. **Plus/minus-one rule on the dealer** (sum of bids may not equal 1): with everybody else unchanged the dealer's value falls from 19.36, 19.67, 19.71, 19.71 to 2.48, 1.94, 1.75, 1.66 points, a loss of 16.88, 17.73, 17.95, 18.05 points. With a Wizard turned up the dealer then re-optimises his trump rule; a pure equilibrium of that sub-case exists only for n = 4 (section E). The US rulebook version never binds in round 1.
9. **Validation.** The fast exact method equals brute-force enumeration of every ordered deal for n = 3 and n = 4 (all 72 turn-up/trump configurations, all seats, histories and cards), for four configurations of n = 5, and for n = 5, 6 on two reduced 24-card decks; Monte Carlo with the shared engine reproduces every statistic for all n within sampling error (section 3).
10. **Corrections to the brief.** (a) the brief's example for the trump choice has the wrong sign (item 4); (b) "a player's payoff never depends on other players' actions" is false for the dealer's trump choice, which changes everybody's win probability (it is true of the bids, which is all that forward induction needs); (c) with a Wizard turned up the dealer's card is not uniform given the named suit; (d) under the plus/minus-one variant the Wizard-turn-up sub-case has no pure equilibrium for n = 3, 5, 6 (the dealer's trump rule must be mixed there).

## 1. Game and conventions

* Deck of 60: 4 suits x 13 ranks (2 low .. A high), 4 Wizards (W), 4 Jesters (J). Each of n players gets one card, one more card U is turned up. Seat 1 = left of dealer (bids first, leads), seat n = dealer (bids last). Bids are 0 or 1, public, in seat order. No play decisions.
* Turn-up: suited card (probability 52/60) -> its suit is trump; Jester (4/60) -> no trump; Wizard (4/60) -> the dealer names a suit after seeing his card, before the bidding.
* Trick: first Wizard; else highest trump; else highest card of the suit of the first non-Jester card; all Jesters -> seat 1. Score: 20 + 10 x tricks if the bid is exact, else -10 x |tricks - bid|. Each player maximises his own expected round score.
* With win probability q: EV(bid 0) = 20 - 30q, EV(bid 1) = 40q - 10; bid 1 iff q > 3/7 (verified; an exact tie would bid 0 by convention, but none occurs).
* **History** = string of the bids of the earlier seats, e.g. `010` (seat 2 bid 1); `-` = no bid yet. Histories of probability zero are called unreachable; no bid is defined there (bids do not affect other players' payoffs, so off-path beliefs are irrelevant).
* **Card classes**: W, J, `T x` = trump of rank x, `O x` = card of a non-trump suit when a trump exists ("off-suit"), `N x` = suited card when there is no trump. With a Wizard turned up classes are relative to the suit the dealer named; for the dealer himself `T x` means "I named my own suit" and `O x` "I named another suit".
* **H** = number of *unseen* trumps that outrank your trump (the turned-up card is seen, so it does not count). Example: you hold the trump J and the turned-up card is the trump K: H = 2 (Q, A).
* **Dealer's randomisation** (as prescribed in the brief): among payoff-equivalent suits he randomises uniformly, i.e. with a Wizard or Jester each suit has probability 1/4, and when he does not name his own suit each of the other three has probability 1/3. The other seats update on the named suit accordingly.
* **No-inference policy (NI)**: every seat bids 1 iff his *prior* q > 3/7, where the prior conditions on his own card, the turned-up card and (Wizard turn-up) the named suit under the equilibrium trump rule, but not on any bid. The dealer keeps the equilibrium trump rule. (Variant NI*: the dealer instead uses the trump rule that is optimal for a dealer who will not listen.)

## 2. Method

**Bidding is non-strategic.** There are no play decisions, so once the trump is fixed a player's score depends only on his own bid and the deal. Nobody can gain by distorting a bid, hence the equilibrium bids are obtained by forward induction: seat i bids 1 iff q_i > 3/7, where q_i is his exact win probability given his card, the turn-up, the named suit and the bids of seats 1..i-1, each of which is a known deterministic function of that seat's card and the earlier bids.

**Exact counting.** For a seat with own card c, "I win" is a disjoint union of product events "seat j's card lies in G_j for every other j": own Wizard: no Wizard in an earlier seat; own Jester: seat 1 and all others hold Jesters; own trump: nobody holds a Wizard or a higher trump; own plain card: for k = 0, 1, ..: the first k seats hold Jesters, seat k+1 (if before me) holds a lower card of my suit, everybody else holds a Jester, a lower card of my suit or a card of a third non-trump suit. A bid history restricts each earlier seat's card to a set S_j. The number of ways to give distinct cards c_j in S_j ∩ G_j to m <= 5 seats is computed by Moebius inversion over the set partitions of the seats (sum over partitions of prod over blocks of (-1)^(|B|-1) (|B|-1)! |∩_{j in B} set_j|), with 64-bit bitmasks for the sets; the dealer's card may carry a weight (below). All counts are exact integers (`wizcount.c`); all probabilities and expectations are Python `Fraction`s (`r1lib.py`). The whole solution for n = 3..6 takes about 3 seconds.

**Symmetry.** Non-trump suits, the Wizards and the Jesters are exchangeable, so 15 canonical turn-up cases are solved: a suited card of each rank, a Jester, a Wizard (with the named suit). The 13 suited cases turn out to be one game up to relabelling the 12 unseen trumps (identical history probabilities and identical strategies in terms of H; asserted), so the suited strategy is reported once, in terms of H. The brute-force check uses no symmetry at all.

**Dealer's trump choice.** With a Wizard turned up the dealer's rule is p(r) = probability of naming his own suit with a card of rank r. Given a rule, a deal in which the named suit is t has weight sigma(t | dealer's card), the bids of seats 1..n-1 are Bayes-consistent with these weights, and the dealer's value of naming t with card d is V(d,t) = E[max(20 - 30q, 40q - 10)] with q his posterior after hearing the n-1 bids (his own posterior is unweighted, so V is also defined for deviations). A rule is an equilibrium iff it is a best reply to the bidding it induces. Best-reply iteration is started from the rule that would be optimal without listening; in addition **all 2^13 pure rules were enumerated**.

Result of the enumeration (base game):

```
n=3 pm1=False: 1 pure fixed point(s) among 8192 rules; time 5.4s
    own suit iff rank in {2,3,4,5,6,7,8,9,10,J,Q,K,A}
    best-reply iteration from 8192 starting rules ends at: own suit iff rank in {2,3,4,5,6,7,8,9,10,J,Q,K,A}
n=4 pm1=False: 1 pure fixed point(s) among 8192 rules; time 8.6s
    own suit iff rank in {4,5,6,7,8,9,10,J,Q,K,A}
    best-reply iteration from 8192 starting rules ends at: own suit iff rank in {4,5,6,7,8,9,10,J,Q,K,A}
n=5 pm1=False: 1 pure fixed point(s) among 8192 rules; time 15.4s
    own suit iff rank in {5,6,7,8,9,10,J,Q,K,A}
    best-reply iteration from 8192 starting rules ends at: own suit iff rank in {5,6,7,8,9,10,J,Q,K,A}
n=6 pm1=False: 1 pure fixed point(s) among 8192 rules; time 23.7s
    own suit iff rank in {6,7,8,9,10,J,Q,K,A}
    best-reply iteration from 8192 starting rules ends at: own suit iff rank in {6,7,8,9,10,J,Q,K,A}
```

**Remarks on the brief's key facts.**

1. Fact 1 (bid 1 iff q > 3/7) is correct.
2. Fact 2 is correct for the bids but not literally: with a Wizard turned up every player's payoff depends on the dealer's trump choice, and conditional on the named suit the dealer's card is *not* uniform over the remaining cards (it is weighted by sigma). Forward induction is unaffected.
3. Fact 3: the example is misleading. The value 12.4 for "7 of clubs, clubs trump, n = 4" is the value of bidding on the prior q = 0.56. The dealer, however, bids last: after three passes his 7 wins with probability 0.958, after any 1-bid with probability 0, so he is almost perfectly informed and the value is 24.87. In equilibrium he names his own suit with every card except the very lowest ones.
4. The indifference of the dealer among the three other suits (and among all four with W/J) holds because the other players' strategies are symmetric in the suits; asserted numerically.

## 3. Validation

**3.1 Counting primitive** (`test_primitive.py`): the Moebius/SDR counts against direct enumeration on random card sets, trumps and dealer weights.

```
primitive OK on 525 random instances (n = 2, 3, 4; random sets, trumps, weights)
primitive OK on n = 5, 6 small-set instances; instances with a non-zero win count: 63
```

**3.2 Brute force = fast method, exactly** (`brute.c` enumerates every ordered deal with the shared engine `wizard.h`, without any symmetry reduction: 56 non-Wizard turn-ups + 4 Wizards x 4 named suits = 72 configurations; `validate_brute.py` compares every (seat, history, card) count, the prior counts, the seat values, P(bid 1), P(hit), P(win), the bid-sum distribution, P(all hit) and the full joint table (history, winner) for both policies, and re-verifies the dealer's rule from the brute-force tables alone).

```
n=3: 72 real configurations, 29736 (seat,history,card) table entries and 12744 prior entries: ALL EQUAL
   policy eq: seat EVs, P(bid 1), P(hit), P(win), bid-sum distribution, P(all hit), full joint (history, winner): ALL EQUAL
      seat EV: ['14.105834', '18.167690', '19.360902']
   policy ni: seat EVs, P(bid 1), P(hit), P(win), bid-sum distribution, P(all hit), full joint (history, winner): ALL EQUAL
      seat EV: ['14.105834', '17.974684', '18.447808']
   dealer's trump rule is a strict best reply for every rank, checked on the brute-force tables of 16 Wizard configuration(s): True; smallest |V_own - V_other| = 1.9147 points
n=4: 72 real configurations, 59236 (seat,history,card) table entries and 16992 prior entries: ALL EQUAL
   policy eq: seat EVs, P(bid 1), P(hit), P(win), bid-sum distribution, P(all hit), full joint (history, winner): ALL EQUAL
      seat EV: ['14.867068', '18.501651', '19.196619', '19.674701']
   policy ni: seat EVs, P(bid 1), P(hit), P(win), bid-sum distribution, P(all hit), full joint (history, winner): ALL EQUAL
      seat EV: ['14.867068', '17.904800', '18.161166', '17.950793']
   dealer's trump rule is a strict best reply for every rank, checked on the brute-force tables of 16 Wizard configuration(s): True; smallest |V_own - V_other| = 0.2129 points
```

n = 5, four real configurations (600,766,320 ordered deals each; Wizard turned up with suit 2 named, a Jester, the 7 of suit 1, the Ace of suit 0):

```
brute_n5_U12_t0.txt: n=5: 1 real configurations, 1475 (seat,history,card) table entries and 295 prior entries: ALL EQUAL
brute_n5_U18_t0.txt: n=5: 1 real configurations, 1475 (seat,history,card) table entries and 295 prior entries: ALL EQUAL
brute_n5_U52_t2.txt: n=5: 1 real configurations, 1475 (seat,history,card) table entries and 295 prior entries: ALL EQUAL
   dealer's trump rule is a strict best reply for every rank, checked on the brute-force tables of 1 Wizard configuration(s): True; smallest |V_own - V_other| = 0.3704 points
brute_n5_U57_t0.txt: n=5: 1 real configurations, 1239 (seat,history,card) table entries and 295 prior entries: ALL EQUAL
```

n = 5 and n = 6 on reduced decks (`validate_reduced.py`; full enumeration is feasible there; the dealer uses a deliberately irregular mixed trump rule so that rational weights are exercised):

```
deck A (4 suits x ranks 2,5,9,Q,A; 2 Wizards; 2 Jesters), n=5: 30 real configurations, 17906 (seat,history,card) entries, 3450 prior entries: ALL EQUAL  (19s)
deck A (4 suits x ranks 2,5,9,Q,A; 2 Wizards; 2 Jesters), n=6: 9 real configurations, 8315 (seat,history,card) entries, 1242 prior entries: ALL EQUAL  (131s)
deck B (4 suits x ranks 2,6,10,A; 4 Wizards; 4 Jesters), n=5: 36 real configurations, 12788 (seat,history,card) entries, 4140 prior entries: ALL EQUAL  (24s)
deck B (4 suits x ranks 2,6,10,A; 4 Wizards; 4 Jesters), n=6: 8 real configurations, 3910 (seat,history,card) entries, 1104 prior entries: ALL EQUAL  (110s)
```

**3.3 Monte Carlo with the shared engine** (`mc.c` deals real cards, applies the dealer's trump rule and the exact bidding policy read from `out/policy_n*_*.txt`, plays the trick with `wiz_trick_winner`, scores with `wiz_score`; `validate_mc.py` compares seat EVs, P(bid 1), P(hit), P(win), the bid-sum distribution, P(all hit) and, for every seat and card category, the category frequency and the win probability with the exact values; z = (MC - exact)/s.e.).

```
n=3 policy=eq: 260 statistics, max|z| = 3.49, share with |z|<2: 0.954, |z|>3: 1, sum z^2 = 254.9; 3 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 14.1066 +- 0.0023   exact 14.1058   z = +0.31
      EV seat 2: MC 18.1672 +- 0.0016   exact 18.1677   z = -0.31
      EV seat 3: MC 19.3623 +- 0.0015   exact 19.3609   z = +0.94
      outlier P(win | O2) seat 3: MC 0.003771, exact 0.003630, z = +3.49; two independent re-runs: z = -1.21, +1.39
n=3 policy=ni: 260 statistics, max|z| = 3.11, share with |z|<2: 0.954, |z|>3: 1, sum z^2 = 263.1; 3 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 14.1078 +- 0.0023   exact 14.1058   z = +0.83
      EV seat 2: MC 17.9736 +- 0.0016   exact 17.9747   z = -0.64
      EV seat 3: MC 18.4442 +- 0.0016   exact 18.4478   z = -2.18
      outlier P(category T9) seat 1: MC 0.014578, exact 0.014631, z = -3.11; two independent re-runs: z = +0.92, +0.86
n=4 policy=eq: 345 statistics, max|z| = 3.63, share with |z|<2: 0.974, |z|>3: 1, sum z^2 = 321.8; 4 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 14.8697 +- 0.0020   exact 14.8671   z = +1.31
      EV seat 2: MC 18.5000 +- 0.0015   exact 18.5017   z = -1.14
      EV seat 3: MC 19.1973 +- 0.0013   exact 19.1966   z = +0.52
      EV seat 4: MC 19.6763 +- 0.0013   exact 19.6747   z = +1.24
      outlier P(win | OK) seat 1: MC 0.326512, exact 0.327618, z = -3.63; two independent re-runs: z = -0.17, +0.39
n=4 policy=ni: 346 statistics, max|z| = 2.84, share with |z|<2: 0.960, |z|>3: 0, sum z^2 = 344.0; 4 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 14.8681 +- 0.0020   exact 14.8671   z = +0.51
      EV seat 2: MC 17.9018 +- 0.0016   exact 17.9048   z = -1.89
      EV seat 3: MC 18.1646 +- 0.0015   exact 18.1612   z = +2.26
      EV seat 4: MC 17.9531 +- 0.0016   exact 17.9508   z = +1.44
n=5 policy=eq: 428 statistics, max|z| = 2.53, share with |z|<2: 0.984, |z|>3: 0, sum z^2 = 360.8; 7 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 16.0572 +- 0.0018   exact 16.0585   z = -0.69
      EV seat 2: MC 18.4691 +- 0.0014   exact 18.4668   z = +1.64
      EV seat 3: MC 19.0641 +- 0.0013   exact 19.0639   z = +0.12
      EV seat 4: MC 19.3531 +- 0.0012   exact 19.3532   z = -0.07
      EV seat 5: MC 19.7063 +- 0.0012   exact 19.7056   z = +0.55
n=5 policy=ni: 430 statistics, max|z| = 2.67, share with |z|<2: 0.963, |z|>3: 0, sum z^2 = 391.2; 7 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 16.0580 +- 0.0018   exact 16.0585   z = -0.25
      EV seat 2: MC 18.0701 +- 0.0015   exact 18.0692   z = +0.61
      EV seat 3: MC 18.1896 +- 0.0014   exact 18.1862   z = +2.40
      EV seat 4: MC 18.0804 +- 0.0014   exact 18.0796   z = +0.55
      EV seat 5: MC 17.7619 +- 0.0015   exact 17.7603   z = +0.99
n=6 policy=eq: 510 statistics, max|z| = 2.82, share with |z|<2: 0.955, |z|>3: 0, sum z^2 = 532.4; 10 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 16.9912 +- 0.0016   exact 16.9918   z = -0.39
      EV seat 2: MC 18.5880 +- 0.0013   exact 18.5866   z = +1.05
      EV seat 3: MC 18.9316 +- 0.0013   exact 18.9307   z = +0.74
      EV seat 4: MC 19.1784 +- 0.0012   exact 19.1772   z = +1.03
      EV seat 5: MC 19.4203 +- 0.0011   exact 19.4205   z = -0.17
      EV seat 6: MC 19.7146 +- 0.0011   exact 19.7135   z = +1.04
n=6 policy=ni: 514 statistics, max|z| = 2.96, share with |z|<2: 0.955, |z|>3: 0, sum z^2 = 492.1; 10 categories with exact probability 0 or 1 reproduced exactly
      EV seat 1: MC 16.9924 +- 0.0016   exact 16.9918   z = +0.34
      EV seat 2: MC 18.3290 +- 0.0013   exact 18.3291   z = -0.04
      EV seat 3: MC 18.3589 +- 0.0013   exact 18.3590   z = -0.11
      EV seat 4: MC 18.2454 +- 0.0013   exact 18.2450   z = +0.26
      EV seat 5: MC 18.1234 +- 0.0014   exact 18.1239   z = -0.37
      EV seat 6: MC 17.7892 +- 0.0014   exact 17.7892   z = -0.03
total: 3093 statistics, 3 with |z| > 3 (expected by chance: 8.4)
```

**3.4 Dealer's trump-naming values by Monte Carlo** (`validate_dealer.py`, shared engine: a Wizard is turned up, the dealer holds a card of a given rank and names his own suit or a random other suit, all players follow the exact policy; simulated mean dealer score against the exact V_own / V_other; the two lines per n show the lowest rank that names its own suit and the highest that does not):

```
n=3: 26 non-degenerate dealer values (13 ranks x own/other suit), 2000000 deals each: max |z| = 2.21; sign of V_own - V_other reproduced for 13/13 ranks, weakest at 212.8 standard errors
      rank  2: own suit MC 21.817 (exact 21.806)   another suit MC 19.890 (exact 19.891)
n=4: 26 non-degenerate dealer values (13 ranks x own/other suit), 2000000 deals each: max |z| = 2.86; sign of V_own - V_other reproduced for 13/13 ranks, weakest at 20.6 standard errors
      rank  4: own suit MC 20.853 (exact 20.848)   another suit MC 19.645 (exact 19.652)
      rank  3: own suit MC 19.635 (exact 19.621)   another suit MC 19.835 (exact 19.834)
n=5: 26 non-degenerate dealer values (13 ranks x own/other suit), 2000000 deals each: max |z| = 1.76; sign of V_own - V_other reproduced for 13/13 ranks, weakest at 41.4 standard errors
      rank  5: own suit MC 20.073 (exact 20.071)   another suit MC 19.702 (exact 19.701)
      rank  4: own suit MC 18.739 (exact 18.733)   another suit MC 19.820 (exact 19.818)
n=6: 25 non-degenerate dealer values (13 ranks x own/other suit), 2000000 deals each: max |z| = 1.64; sign of V_own - V_other reproduced for 13/13 ranks, weakest at 36.5 standard errors
      rank  6: own suit MC 20.062 (exact 20.062)   another suit MC 19.757 (exact 19.757)
      rank  5: own suit MC 18.628 (exact 18.637)   another suit MC 19.838 (exact 19.839)
```

**3.5 Shared `test_engine`** (its Monte Carlo lets the dealer always name his own suit, so the exact aggregated priors were recomputed under that rule):

```
shared test_engine (20000000 deals per n) vs exact priors under its own dealer rule: 121 printed probabilities, max |z| = 2.63, share |z|<2 = 0.967, max abs diff = 0.00225
```

**3.6 Sanity checks (all asserted in the code).**

* A Wizard in seat 1 wins with probability 1; a Jester wins only in seat 1 and only if every other player holds a Jester (impossible for n >= 5, and for n = 4 when a Jester is turned up); in Monte Carlo the categories with exact probability 0 or 1 are reproduced with zero deviation.
* The seats' win probabilities sum to exactly 1; the probabilities of the 15 canonical cases (with multiplicities 4, 4, 16 and the dealer's weights) sum to exactly 1.
* For every full bid history the number of deals is the same whichever seat is used as the reference seat, and the winner counts add up to it.
* Seat values computed from the forward-induction tables (sum of max(20 - 30q, 40q - 10)) equal those computed from the joint (history, winner) table.
* 6710 prior entries equal the closed forms of section A.
* The three non-trump suits (four suits when there is no trump), the Wizards and the Jesters give identical tables; the dealer's values for the three other suits coincide.

## 4. Results

### A. Prior win probabilities (no information from bids)

Full detail for every (n, seat, turn-up, own card): `prior_winprob.csv` (exact fractions); aggregated over turn-ups: `prior_winprob_aggregated.csv`. A `*` marks q > 3/7 (bid 1 on the prior).

**A.1 Closed forms** (58 cards are unseen by a player who sees his card and the turn-up; x^(m) = x(x-1)..(x-m+1); all verified against the solver):

* Wizard in seat i: C(58 - w, i-1) / C(58, i-1), w = other unseen Wizards (3; 2 if a Wizard is turned up). Independent of n.
* Trump with H unseen higher trumps, suited turn-up: C(54 - H, n-1) / C(58, n-1). Independent of the seat.
* Plain card with L lower cards of its suit, seat i: [ sum_{k=0}^{i-2} j^(k) L (G-k-1)^(n-2-k) + j^(i-1) (G-i+1)^(n-i) ] / 58^(n-1), where j = unseen Jesters and G = j + L + t; suited turn-up (off-suit card): j = 4, t = 26; Jester turn-up (no trump): j = 3, t = 39. (k = number of leading Jesters; the second term is the case in which the card itself establishes the led suit.)
* Jester: seat 1 only, j^(n-1) / 58^(n-1) with j = 3 (2 if a Jester is turned up).
* Wizard turn-up: no simple closed form for seats 1..n-1, because the dealer's card is weighted by his trump rule; the dealer's own priors are the trump formula with 3 unseen Wizards, C(55 - H', n-1)/C(58, n-1) with H' = 12 - rank index, if he names his own suit, and the plain-card formula with trump otherwise.

**A.2 Trump card, suited turn-up** (any seat):

| H | your rank if turn-up is lower (higher) | n = 3 | n = 4 | n = 5 | n = 6 |
| --- | --- | --- | --- | --- | --- |
| 0 | A (K) | 0.8657* = 477/551 | 0.8039* = 6201/7714 | 0.7454* = 316251/424270 | 0.6902* = 58565/84854 |
| 1 | K (Q) | 0.8336* = 1378/1653 | 0.7592* = 11713/15428 | 0.6902* = 58565/84854 | 0.6263* = 409955/654588 |
| 2 | Q (J) | 0.8022* = 442/551 | 0.7162* = 5525/7714 | 0.6381* = 7735/12122 | 0.5672* = 30940/54549 |
| 3 | J (10) | 0.7713* = 425/551 | 0.6749* = 2975/4408 | 0.5890* = 3570/6061 | 0.5127* = 27965/54549 |
| 4 | 10 (9) | 0.7411* = 1225/1653 | 0.6352* = 350/551 | 0.5428* = 3290/6061 | 0.4624* = 75670/163647 |
| 5 | 9 (8) | 0.7114* = 392/551 | 0.5971* = 329/551 | 0.4994* = 15134/30305 | 0.4162  = 7567/18183 |
| 6 | 8 (7) | 0.6824* = 376/551 | 0.5605* = 2162/3857 | 0.4586* = 19458/42427 | 0.3737  = 4324/11571 |
| 7 | 7 (6) | 0.6540* = 1081/1653 | 0.5255* = 16215/30856 | 0.4204  = 3243/7714 | 0.3348  = 46483/138852 |
| 8 | 6 (5) | 0.6261* = 345/551 | 0.4920* = 3795/7714 | 0.3846  = 2967/7714 | 0.2992  = 989/3306 |
| 9 | 5 (4) | 0.5989* = 330/551 | 0.4599* = 7095/15428 | 0.3512  = 387/1102 | 0.2666  = 1763/6612 |
| 10 | 4 (3) | 0.5723* = 946/1653 | 0.4292* = 473/1102 | 0.3200  = 1763/5510 | 0.2370  = 3526/14877 |
| 11 | 3 (2) | 0.5463* = 301/551 | 0.4000  = 1763/4408 | 0.2909  = 1763/6061 | 0.2101  = 22919/109098 |

**A.3 Wizard** (any n):

| seat | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| suited or Jester turn-up | 1.0000 = 1 | 0.9483 = 55/58 | 0.8984 = 495/551 | 0.8502 = 26235/30856 | 0.8039 = 6201/7714 | 0.7592 = 11713/15428 |
| Wizard turn-up | 1.0000 = 1 | 0.9655 = 28/29 | 0.9316 = 1540/1653 | 0.8984 = 495/551 | 0.8657 = 477/551 | 0.8336 = 1378/1653 |

**A.4 Plain cards by seat**: off-suit card with a suited turn-up (left) and suited card with a Jester turn-up, i.e. no trump (right).

```
n=3          O s1    O s2    O s3    N s1    N s2    N s3
A         0.5209* 0.1984  0.1670  0.8657* 0.2405  0.2051 
K         0.4961* 0.1815  0.1500  0.8336* 0.2202  0.1848 
Q         0.4719* 0.1652  0.1337  0.8022* 0.2005  0.1652 
J         0.4483* 0.1494  0.1180  0.7713* 0.1815  0.1461 
10        0.4253  0.1343  0.1028  0.7411* 0.1630  0.1276 
9         0.4029  0.1198  0.0883  0.7114* 0.1452  0.1098 
8         0.3811  0.1059  0.0744  0.6824* 0.1279  0.0926 
7         0.3600  0.0926  0.0611  0.6540* 0.1113  0.0759 
6         0.3394  0.0799  0.0484  0.6261* 0.0953  0.0599 
5         0.3194  0.0678  0.0363  0.5989* 0.0799  0.0445 
4         0.3001  0.0563  0.0248  0.5723* 0.0650  0.0296 
3         0.2813  0.0454  0.0139  0.5463* 0.0508  0.0154 
2         0.2632  0.0351  0.0036  0.5209* 0.0372  0.0018 
Jester    0.0018  0.0000  0.0000  0.0006  0.0000  0.0000 
```
```
n=4          O s1    O s2    O s3    O s4    N s1    N s2    N s3    N s4
A         0.3721  0.1417  0.1193  0.1176  0.8039* 0.2233  0.1904  0.1892 
K         0.3455  0.1264  0.1045  0.1028  0.7592* 0.2005  0.1683  0.1671 
Q         0.3202  0.1121  0.0907  0.0890  0.7162* 0.1791  0.1475  0.1462 
J         0.2962  0.0987  0.0779  0.0763  0.6749* 0.1588  0.1278  0.1266 
10        0.2734  0.0863  0.0661  0.0644  0.6352* 0.1397  0.1094  0.1081 
9         0.2518  0.0749  0.0552  0.0535  0.5971* 0.1219  0.0922  0.0909 
8         0.2314  0.0643  0.0452  0.0435  0.5605* 0.1051  0.0760  0.0748 
7         0.2121  0.0545  0.0360  0.0343  0.5255* 0.0894  0.0610  0.0597 
6         0.1939  0.0456  0.0277  0.0260  0.4920* 0.0749  0.0471  0.0458 
5         0.1768  0.0375  0.0201  0.0184  0.4599* 0.0613  0.0341  0.0329 
4         0.1607  0.0301  0.0133  0.0116  0.4292* 0.0488  0.0222  0.0210 
3         0.1457  0.0235  0.0072  0.0055  0.4000  0.0372  0.0113  0.0100 
2         0.1316  0.0175  0.0018  0.0001  0.3721  0.0266  0.0013  0.0000 
Jester    0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000 
```
```
n=5          O s1    O s2    O s3    O s4    O s5    N s1    N s2    N s3    N s4    N s5
A         0.2638  0.1005  0.0846  0.0834  0.0833  0.7454* 0.2071  0.1766  0.1754  0.1754 
K         0.2387  0.0873  0.0722  0.0710  0.0710  0.6902* 0.1823  0.1530  0.1519  0.1518 
Q         0.2154  0.0754  0.0610  0.0599  0.0598  0.6381* 0.1595  0.1314  0.1302  0.1302 
J         0.1939  0.0646  0.0510  0.0499  0.0499  0.5890* 0.1386  0.1116  0.1105  0.1104 
10        0.1740  0.0549  0.0421  0.0410  0.0409  0.5428* 0.1194  0.0935  0.0924  0.0924 
9         0.1557  0.0463  0.0341  0.0331  0.0330  0.4994* 0.1019  0.0771  0.0760  0.0760 
8         0.1388  0.0386  0.0271  0.0261  0.0260  0.4586* 0.0860  0.0622  0.0612  0.0611 
7         0.1234  0.0317  0.0209  0.0200  0.0199  0.4204  0.0716  0.0488  0.0478  0.0478 
6         0.1093  0.0257  0.0156  0.0146  0.0146  0.3846  0.0585  0.0368  0.0358  0.0358 
5         0.0964  0.0205  0.0110  0.0100  0.0100  0.3512  0.0468  0.0261  0.0251  0.0251 
4         0.0848  0.0159  0.0070  0.0061  0.0061  0.3200  0.0364  0.0166  0.0156  0.0156 
3         0.0742  0.0120  0.0037  0.0028  0.0027  0.2909  0.0271  0.0082  0.0073  0.0073 
2         0.0646  0.0086  0.0009  0.0001  0.0000  0.2638  0.0188  0.0009  0.0000  0.0000 
Jester    0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000 
```
```
n=6          O s1    O s2    O s3    O s4    O s5    O s6    N s1    N s2    N s3    N s4    N s5    N s6
A         0.1856  0.0707  0.0595  0.0587  0.0586  0.0586  0.6902* 0.1917  0.1635  0.1624  0.1624  0.1624 
K         0.1635  0.0598  0.0495  0.0487  0.0486  0.0486  0.6263* 0.1654  0.1388  0.1378  0.1378  0.1378 
Q         0.1436  0.0503  0.0407  0.0399  0.0399  0.0399  0.5672* 0.1418  0.1168  0.1158  0.1158  0.1158 
J         0.1257  0.0419  0.0331  0.0324  0.0323  0.0323  0.5127* 0.1206  0.0971  0.0961  0.0961  0.0961 
10        0.1095  0.0346  0.0265  0.0258  0.0258  0.0258  0.4624* 0.1017  0.0796  0.0787  0.0787  0.0787 
9         0.0951  0.0283  0.0209  0.0202  0.0202  0.0202  0.4162  0.0849  0.0642  0.0633  0.0633  0.0633 
8         0.0823  0.0229  0.0161  0.0155  0.0154  0.0154  0.3737  0.0701  0.0507  0.0498  0.0498  0.0498 
7         0.0708  0.0182  0.0120  0.0115  0.0114  0.0114  0.3348  0.0570  0.0389  0.0381  0.0380  0.0380 
6         0.0607  0.0143  0.0087  0.0081  0.0081  0.0081  0.2992  0.0455  0.0286  0.0278  0.0278  0.0278 
5         0.0518  0.0110  0.0059  0.0054  0.0054  0.0054  0.2666  0.0356  0.0198  0.0191  0.0190  0.0190 
4         0.0439  0.0082  0.0036  0.0032  0.0031  0.0031  0.2370  0.0269  0.0123  0.0116  0.0116  0.0116 
3         0.0371  0.0060  0.0018  0.0014  0.0014  0.0014  0.2101  0.0195  0.0059  0.0053  0.0053  0.0053 
2         0.0311  0.0041  0.0004  0.0000  0.0000  0.0000  0.1856  0.0133  0.0006  0.0000  0.0000  0.0000 
Jester    0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000  0.0000 
```

**A.5 Wizard turn-up** (equilibrium trump rule; classes relative to the named suit). Seats 1..n-1: posterior given the named suit. Dealer column: `T x` = he named his own suit, `O x` = he named another suit; `~` = off the equilibrium path.

```
n=3          seat 1    seat 2    dealer
W          1.0000*   0.9655*   0.9316* 
J          0.0018    0.0000    0.0000  
T A        0.8957*   0.8957*   0.8984* 
T K        0.8115*   0.8115*   0.8657* 
T Q        0.7298*   0.7298*   0.8336* 
T J        0.6507*   0.6507*   0.8022* 
T 10       0.5742*   0.5742*   0.7713* 
T 9        0.5002*   0.5002*   0.7411* 
T 8        0.4287*   0.4287*   0.7114* 
T 7        0.3598    0.3598    0.6824* 
T 6        0.2935    0.2935    0.6540* 
T 5        0.2297    0.2297    0.6261* 
T 4        0.1684    0.1684    0.5989* 
T 3        0.1097    0.1097    0.5723* 
T 2        0.0536    0.0536    0.5463* 
O A        0.0488    0.0178    0.1670 ~
O K        0.0476    0.0167    0.1500 ~
O Q        0.0464    0.0155    0.1337 ~
O J        0.0452    0.0143    0.1180 ~
O 10       0.0440    0.0131    0.1028 ~
O 9        0.0428    0.0119    0.0883 ~
O 8        0.0416    0.0107    0.0744 ~
O 7        0.0404    0.0095    0.0611 ~
O 6        0.0393    0.0083    0.0484 ~
O 5        0.0381    0.0071    0.0363 ~
O 4        0.0369    0.0059    0.0248 ~
O 3        0.0357    0.0048    0.0139 ~
O 2        0.0345    0.0036    0.0036 ~
```
```
n=4          seat 1    seat 2    seat 3    dealer
W          1.0000*   0.9655*   0.9316*   0.8984* 
J          0.0000    0.0000    0.0000    0.0000  
T A        0.8477*   0.8477*   0.8477*   0.8502* 
T K        0.7535*   0.7535*   0.7535*   0.8039* 
T Q        0.6647*   0.6647*   0.6647*   0.7592* 
T J        0.5810*   0.5810*   0.5810*   0.7162* 
T 10       0.5024*   0.5024*   0.5024*   0.6749* 
T 9        0.4287*   0.4287*   0.4287*   0.6352* 
T 8        0.3598    0.3598    0.3598    0.5971* 
T 7        0.2956    0.2956    0.2956    0.5605* 
T 6        0.2358    0.2358    0.2358    0.5255* 
T 5        0.1805    0.1805    0.1805    0.4920* 
T 4        0.1293    0.1293    0.1293    0.4599* 
T 3        0.1151    0.1151    0.1151    0.4292*~
T 2        0.1097    0.1097    0.1097    0.4000 ~
O A        0.1045    0.0394    0.0334    0.1176 ~
O K        0.0994    0.0359    0.0299    0.1028 ~
O Q        0.0944    0.0326    0.0266    0.0890 ~
O J        0.0896    0.0293    0.0234    0.0763 ~
O 10       0.0849    0.0263    0.0203    0.0644 ~
O 9        0.0803    0.0233    0.0173    0.0535 ~
O 8        0.0758    0.0205    0.0145    0.0435 ~
O 7        0.0715    0.0178    0.0118    0.0343 ~
O 6        0.0673    0.0152    0.0092    0.0260 ~
O 5        0.0632    0.0127    0.0068    0.0184 ~
O 4        0.0593    0.0104    0.0044    0.0116 ~
O 3        0.0504    0.0076    0.0022    0.0055  
O 2        0.0412    0.0051    0.0005    0.0001  
```
```
n=5          seat 1    seat 2    seat 3    seat 4    dealer
W          1.0000*   0.9655*   0.9316*   0.8984*   0.8657* 
J          0.0000    0.0000    0.0000    0.0000    0.0000  
T A        0.8015*   0.8015*   0.8015*   0.8015*   0.8039* 
T K        0.6987*   0.6987*   0.6987*   0.6987*   0.7454* 
T Q        0.6042*   0.6042*   0.6042*   0.6042*   0.6902* 
T J        0.5176*   0.5176*   0.5176*   0.5176*   0.6381* 
T 10       0.4385*   0.4385*   0.4385*   0.4385*   0.5890* 
T 9        0.3664    0.3664    0.3664    0.3664    0.5428* 
T 8        0.3009    0.3009    0.3009    0.3009    0.4994* 
T 7        0.2418    0.2418    0.2418    0.2418    0.4586* 
T 6        0.1887    0.1887    0.1887    0.1887    0.4204  
T 5        0.1411    0.1411    0.1411    0.1411    0.3846  
T 4        0.1227    0.1227    0.1227    0.1227    0.3512 ~
T 3        0.1144    0.1144    0.1144    0.1144    0.3200 ~
T 2        0.1064    0.1064    0.1064    0.1064    0.2909 ~
O A        0.0988    0.0374    0.0316    0.0312    0.0833 ~
O K        0.0916    0.0332    0.0276    0.0272    0.0710 ~
O Q        0.0847    0.0293    0.0239    0.0234    0.0598 ~
O J        0.0782    0.0257    0.0204    0.0200    0.0499 ~
O 10       0.0720    0.0224    0.0172    0.0168    0.0409 ~
O 9        0.0662    0.0193    0.0143    0.0139    0.0330 ~
O 8        0.0607    0.0165    0.0116    0.0112    0.0260 ~
O 7        0.0555    0.0139    0.0091    0.0087    0.0199 ~
O 6        0.0506    0.0115    0.0069    0.0065    0.0146 ~
O 5        0.0460    0.0093    0.0049    0.0045    0.0100 ~
O 4        0.0391    0.0070    0.0030    0.0026    0.0061  
O 3        0.0321    0.0049    0.0015    0.0011    0.0027  
O 2        0.0260    0.0033    0.0003    0.0000    0.0000  
```
```
n=6          seat 1    seat 2    seat 3    seat 4    seat 5    dealer
W          1.0000*   0.9655*   0.9316*   0.8984*   0.8657*   0.8336* 
J          0.0000    0.0000    0.0000    0.0000    0.0000    0.0000  
T A        0.7569*   0.7569*   0.7569*   0.7569*   0.7569*   0.7592* 
T K        0.6470*   0.6470*   0.6470*   0.6470*   0.6470*   0.6902* 
T Q        0.5483*   0.5483*   0.5483*   0.5483*   0.5483*   0.6263* 
T J        0.4601*   0.4601*   0.4601*   0.4601*   0.4601*   0.5672* 
T 10       0.3816    0.3816    0.3816    0.3816    0.3816    0.5127* 
T 9        0.3121    0.3121    0.3121    0.3121    0.3121    0.4624* 
T 8        0.2508    0.2508    0.2508    0.2508    0.2508    0.4162  
T 7        0.1970    0.1970    0.1970    0.1970    0.1970    0.3737  
T 6        0.1502    0.1502    0.1502    0.1502    0.1502    0.3348  
T 5        0.1279    0.1279    0.1279    0.1279    0.1279    0.2992 ~
T 4        0.1165    0.1165    0.1165    0.1165    0.1165    0.2666 ~
T 3        0.1059    0.1059    0.1059    0.1059    0.1059    0.2370 ~
T 2        0.0961    0.0961    0.0961    0.0961    0.0961    0.2101 ~
O A        0.0869    0.0329    0.0278    0.0274    0.0274    0.0586 ~
O K        0.0784    0.0285    0.0236    0.0233    0.0233    0.0486 ~
O Q        0.0706    0.0245    0.0199    0.0195    0.0195    0.0399 ~
O J        0.0633    0.0209    0.0165    0.0162    0.0162    0.0323 ~
O 10       0.0567    0.0177    0.0136    0.0132    0.0132    0.0258 ~
O 9        0.0506    0.0148    0.0109    0.0106    0.0106    0.0202 ~
O 8        0.0449    0.0122    0.0086    0.0083    0.0083    0.0154 ~
O 7        0.0398    0.0100    0.0066    0.0063    0.0062    0.0114 ~
O 6        0.0351    0.0080    0.0048    0.0045    0.0045    0.0081 ~
O 5        0.0295    0.0061    0.0032    0.0029    0.0029    0.0054  
O 4        0.0239    0.0043    0.0019    0.0016    0.0016    0.0031  
O 3        0.0192    0.0030    0.0009    0.0007    0.0007    0.0014  
O 2        0.0153    0.0020    0.0002    0.0000    0.0000    0.0000  
```

**A.6 Aggregated over the turned-up card** (probability-weighted over all 59 possible turn-ups and, for a Wizard, the dealer's equilibrium choice): what a player can memorise knowing only whether his card is a trump (`T`), a plain card while some suit is trump (`O`), or a suited card with no trump (`N`).

```
n=3         seat 1   seat 2   seat 3
W          1.0000*  0.9492*  0.9001*
J          0.0018   0.0000   0.0000 
T A        0.8679*  0.8679*  0.8739*
T K        0.8345*  0.8345*  0.8437*
T Q        0.8017*  0.8017*  0.8140*
T J        0.7696*  0.7696*  0.7848*
T 10       0.7382*  0.7382*  0.7562*
T 9        0.7074*  0.7074*  0.7281*
T 8        0.6773*  0.6773*  0.7005*
T 7        0.6478*  0.6478*  0.6735*
T 6        0.6190*  0.6190*  0.6470*
T 5        0.5908*  0.5908*  0.6210*
T 4        0.5633*  0.5633*  0.5956*
T 3        0.5364*  0.5364*  0.5707*
T 2        0.5102*  0.5102*  0.5463*
O A        0.4866*  0.1853   0.1670 
O K        0.4635*  0.1695   0.1500 
O Q        0.4410*  0.1543   0.1337 
O J        0.4190   0.1396   0.1180 
O 10       0.3976   0.1255   0.1028 
O 9        0.3768   0.1120   0.0883 
O 8        0.3565   0.0990   0.0744 
O 7        0.3368   0.0865   0.0611 
O 6        0.3176   0.0747   0.0484 
O 5        0.2990   0.0634   0.0363 
O 4        0.2810   0.0526   0.0248 
O 3        0.2635   0.0424   0.0139 
O 2        0.2466   0.0328   0.0036 
N A        0.8657*  0.2405   0.2051 
N K        0.8336*  0.2202   0.1848 
N Q        0.8022*  0.2005   0.1652 
N J        0.7713*  0.1815   0.1461 
N 10       0.7411*  0.1630   0.1276 
N 9        0.7114*  0.1452   0.1098 
N 8        0.6824*  0.1279   0.0926 
N 7        0.6540*  0.1113   0.0759 
N 6        0.6261*  0.0953   0.0599 
N 5        0.5989*  0.0799   0.0445 
N 4        0.5723*  0.0650   0.0296 
N 3        0.5463*  0.0508   0.0154 
N 2        0.5209*  0.0372   0.0018 
```
```
n=4         seat 1   seat 2   seat 3   seat 4
W          1.0000*  0.9492*  0.9001*  0.8527*
J          0.0000   0.0000   0.0000   0.0000 
T A        0.8071*  0.8071*  0.8071*  0.8155*
T K        0.7622*  0.7622*  0.7622*  0.7732*
T Q        0.7191*  0.7191*  0.7191*  0.7323*
T J        0.6776*  0.6776*  0.6776*  0.6930*
T 10       0.6377*  0.6377*  0.6377*  0.6551*
T 9        0.5995*  0.5995*  0.5995*  0.6185*
T 8        0.5628*  0.5628*  0.5628*  0.5834*
T 7        0.5276*  0.5276*  0.5276*  0.5496*
T 6        0.4939*  0.4939*  0.4939*  0.5171*
T 5        0.4617*  0.4617*  0.4617*  0.4859*
T 4        0.4309*  0.4309*  0.4309*  0.4560*
T 3        0.4024   0.4024   0.4024   0.4268 
T 2        0.3773   0.3773   0.3773   0.4000 
O A        0.3526   0.1343   0.1130   0.1176 
O K        0.3276   0.1198   0.0991   0.1028 
O Q        0.3038   0.1063   0.0861   0.0890 
O J        0.2812   0.0937   0.0740   0.0763 
O 10       0.2597   0.0820   0.0628   0.0644 
O 9        0.2394   0.0711   0.0525   0.0535 
O 8        0.2201   0.0611   0.0430   0.0435 
O 7        0.2019   0.0519   0.0342   0.0343 
O 6        0.1847   0.0434   0.0263   0.0260 
O 5        0.1686   0.0357   0.0191   0.0184 
O 4        0.1534   0.0287   0.0126   0.0116 
O 3        0.1389   0.0224   0.0069   0.0055 
O 2        0.1252   0.0167   0.0017   0.0001 
N A        0.8039*  0.2233   0.1904   0.1892 
N K        0.7592*  0.2005   0.1683   0.1671 
N Q        0.7162*  0.1791   0.1475   0.1462 
N J        0.6749*  0.1588   0.1278   0.1266 
N 10       0.6352*  0.1397   0.1094   0.1081 
N 9        0.5971*  0.1219   0.0922   0.0909 
N 8        0.5605*  0.1051   0.0760   0.0748 
N 7        0.5255*  0.0894   0.0610   0.0597 
N 6        0.4920*  0.0749   0.0471   0.0458 
N 5        0.4599*  0.0613   0.0341   0.0329 
N 4        0.4292*  0.0488   0.0222   0.0210 
N 3        0.4000   0.0372   0.0113   0.0100 
N 2        0.3721   0.0266   0.0013   0.0000 
```
```
n=5         seat 1   seat 2   seat 3   seat 4   seat 5
W          1.0000*  0.9492*  0.9001*  0.8527*  0.8070*
J          0.0000   0.0000   0.0000   0.0000   0.0000 
T A        0.7495*  0.7495*  0.7495*  0.7495*  0.7600*
T K        0.6951*  0.6951*  0.6951*  0.6951*  0.7074*
T Q        0.6437*  0.6437*  0.6437*  0.6437*  0.6576*
T J        0.5952*  0.5952*  0.5952*  0.5952*  0.6105*
T 10       0.5494*  0.5494*  0.5494*  0.5494*  0.5659*
T 9        0.5064*  0.5064*  0.5064*  0.5064*  0.5238*
T 8        0.4660*  0.4660*  0.4660*  0.4660*  0.4841*
T 7        0.4280   0.4280   0.4280   0.4280   0.4467*
T 6        0.3924   0.3924   0.3924   0.3924   0.4115 
T 5        0.3590   0.3590   0.3590   0.3590   0.3784 
T 4        0.3285   0.3285   0.3285   0.3285   0.3460 
T 3        0.3017   0.3017   0.3017   0.3017   0.3175 
T 2        0.2765   0.2765   0.2765   0.2765   0.2909 
O A        0.2518   0.0959   0.0807   0.0796   0.0833 
O K        0.2280   0.0834   0.0690   0.0678   0.0710 
O Q        0.2059   0.0720   0.0583   0.0573   0.0598 
O J        0.1855   0.0618   0.0488   0.0477   0.0499 
O 10       0.1666   0.0526   0.0403   0.0392   0.0409 
O 9        0.1492   0.0443   0.0327   0.0317   0.0330 
O 8        0.1332   0.0370   0.0260   0.0250   0.0260 
O 7        0.1185   0.0304   0.0201   0.0192   0.0199 
O 6        0.1050   0.0247   0.0150   0.0140   0.0146 
O 5        0.0928   0.0197   0.0105   0.0096   0.0100 
O 4        0.0815   0.0153   0.0067   0.0059   0.0061 
O 3        0.0712   0.0115   0.0035   0.0027   0.0027 
O 2        0.0619   0.0082   0.0009   0.0001   0.0000 
N A        0.7454*  0.2071   0.1766   0.1754   0.1754 
N K        0.6902*  0.1823   0.1530   0.1519   0.1518 
N Q        0.6381*  0.1595   0.1314   0.1302   0.1302 
N J        0.5890*  0.1386   0.1116   0.1105   0.1104 
N 10       0.5428*  0.1194   0.0935   0.0924   0.0924 
N 9        0.4994*  0.1019   0.0771   0.0760   0.0760 
N 8        0.4586*  0.0860   0.0622   0.0612   0.0611 
N 7        0.4204   0.0716   0.0488   0.0478   0.0478 
N 6        0.3846   0.0585   0.0368   0.0358   0.0358 
N 5        0.3512   0.0468   0.0261   0.0251   0.0251 
N 4        0.3200   0.0364   0.0166   0.0156   0.0156 
N 3        0.2909   0.0271   0.0082   0.0073   0.0073 
N 2        0.2638   0.0188   0.0009   0.0000   0.0000 
```
```
n=6         seat 1   seat 2   seat 3   seat 4   seat 5   seat 6
W          1.0000*  0.9492*  0.9001*  0.8527*  0.8070*  0.7630*
J          0.0000   0.0000   0.0000   0.0000   0.0000   0.0000 
T A        0.6951*  0.6951*  0.6951*  0.6951*  0.6951*  0.7074*
T K        0.6327*  0.6327*  0.6327*  0.6327*  0.6327*  0.6463*
T Q        0.5749*  0.5749*  0.5749*  0.5749*  0.5749*  0.5894*
T J        0.5214*  0.5214*  0.5214*  0.5214*  0.5214*  0.5365*
T 10       0.4720*  0.4720*  0.4720*  0.4720*  0.4720*  0.4875*
T 9        0.4264   0.4264   0.4264   0.4264   0.4264   0.4422*
T 8        0.3844   0.3844   0.3844   0.3844   0.3844   0.4002 
T 7        0.3457   0.3457   0.3457   0.3457   0.3457   0.3615 
T 6        0.3102   0.3102   0.3102   0.3102   0.3102   0.3259 
T 5        0.2783   0.2783   0.2783   0.2783   0.2783   0.2910 
T 4        0.2504   0.2504   0.2504   0.2504   0.2504   0.2617 
T 3        0.2247   0.2247   0.2247   0.2247   0.2247   0.2348 
T 2        0.2012   0.2012   0.2012   0.2012   0.2012   0.2101 
O A        0.1785   0.0680   0.0572   0.0564   0.0564   0.0586 
O K        0.1574   0.0576   0.0476   0.0468   0.0468   0.0486 
O Q        0.1383   0.0484   0.0392   0.0385   0.0384   0.0399 
O J        0.1211   0.0404   0.0319   0.0312   0.0311   0.0323 
O 10       0.1057   0.0334   0.0256   0.0249   0.0249   0.0258 
O 9        0.0919   0.0273   0.0201   0.0195   0.0195   0.0202 
O 8        0.0796   0.0221   0.0155   0.0149   0.0149   0.0154 
O 7        0.0686   0.0176   0.0116   0.0111   0.0111   0.0114 
O 6        0.0589   0.0138   0.0084   0.0079   0.0078   0.0081 
O 5        0.0502   0.0106   0.0057   0.0052   0.0052   0.0054 
O 4        0.0425   0.0080   0.0035   0.0031   0.0030   0.0031 
O 3        0.0358   0.0058   0.0018   0.0014   0.0013   0.0014 
O 2        0.0300   0.0040   0.0004   0.0000   0.0000   0.0000 
N A        0.6902*  0.1917   0.1635   0.1624   0.1624   0.1624 
N K        0.6263*  0.1654   0.1388   0.1378   0.1378   0.1378 
N Q        0.5672*  0.1418   0.1168   0.1158   0.1158   0.1158 
N J        0.5127*  0.1206   0.0971   0.0961   0.0961   0.0961 
N 10       0.4624*  0.1017   0.0796   0.0787   0.0787   0.0787 
N 9        0.4162   0.0849   0.0642   0.0633   0.0633   0.0633 
N 8        0.3737   0.0701   0.0507   0.0498   0.0498   0.0498 
N 7        0.3348   0.0570   0.0389   0.0381   0.0380   0.0380 
N 6        0.2992   0.0455   0.0286   0.0278   0.0278   0.0278 
N 5        0.2666   0.0356   0.0198   0.0191   0.0190   0.0190 
N 4        0.2370   0.0269   0.0123   0.0116   0.0116   0.0116 
N 3        0.2101   0.0195   0.0059   0.0053   0.0053   0.0053 
N 2        0.1856   0.0133   0.0006   0.0000   0.0000   0.0000 
```

### B. Equilibrium bidding strategy

Complete machine-readable version: `equilibrium_n{3,4,5,6}.json` (every turn-up, seat, history, card class with its exact posterior q) and `equilibrium_thresholds.csv`. In every table: `P(hist)` = probability of the history given the turn-up type, `P(1|hist)` = probability that this seat then bids 1, `Wizard` = bid with a Wizard and its exact win probability q. A Jester never bids 1.

**Dealer's trump rule when a Wizard is turned up** (V = dealer's expected score, listening to the bids; `no-listen` = value of bidding on the prior):

```
n=3      choice    V own  V other     gain    q own  q other   nl own   nl oth
A           own  26.1192  14.9909  11.1283   0.8984   0.1670  25.9347  14.9909
K           own  24.9183  15.4991   9.4192   0.8657   0.1500  24.6279  15.4991
Q           own  23.7084  15.9891   7.7193   0.8336   0.1337  23.3454  15.9891
J           own  23.8113  16.4610   7.3503   0.8022   0.1180  22.0871  16.4610
10          own  24.7368  16.9147   7.8221   0.7713   0.1028  20.8530  16.9147
9           own  25.6443  17.3503   8.2940   0.7411   0.0883  19.6431  17.3503
8           own  26.5336  17.7677   8.7659   0.7114   0.0744  18.4574  17.7677
7           own  26.8240  18.1670   8.6570   0.6824   0.0611  17.2958  18.1670
6           own  26.1131  18.5481   7.5650   0.6540   0.0484  16.1585  18.5481
5           own  25.0000  18.9111   6.0889   0.6261   0.0363  15.0454  18.9111
4           own  23.9111  19.2559   4.6552   0.5989   0.0248  13.9564  19.2559
3           own  22.8463  19.5826   3.2638   0.5723   0.0139  12.8917  19.5826
2           own  21.8058  19.8911   1.9147   0.5463   0.0036  11.8512  19.8911
Wizard: V = 27.3019 (any suit);  Jester: V = 20.0000 (any suit).  Rule: the dealer always names his own suit; smallest gain from following it: 1.9147 points.
Rule optimal WITHOUT listening: own suit iff rank in {8,9,10,J,Q,K,A};  best-reply iteration: {8..A} -> {2..A} -> {2..A}
```
```
n=4      choice    V own  V other     gain    q own  q other   nl own   nl oth
A           own  24.5550  16.4726   8.0824   0.8502   0.1176  24.0096  16.4726
K           own  22.8779  16.9160   5.9619   0.8039   0.1028  22.1545  16.9160
Q           own  22.2352  17.3289   4.9063   0.7592   0.0890  20.3682  17.3289
J           own  23.4133  17.7123   5.7010   0.7162   0.0763  18.6492  17.7123
10          own  24.6529  18.0672   6.5858   0.6749   0.0644  16.9964  18.0672
9           own  25.8439  18.3945   7.4494   0.6352   0.0535  15.4083  18.3945
8           own  25.9710  18.6952   7.2757   0.5971   0.0435  13.8838  18.6952
7           own  24.8743  18.9704   5.9039   0.5605   0.0343  12.4216  18.9704
6           own  23.4729  19.2209   4.2520   0.5255   0.0260  11.0202  19.2209
5           own  22.1312  19.4478   2.6834   0.4920   0.0184   9.6785  19.4478
4           own  20.8478  19.6519   1.1959   0.4599   0.0116   8.3951  19.6519
3         other  19.6215  19.8344   0.2129   0.4292   0.0055   7.1688  19.8344
2         other  18.4509  19.9961   1.5452   0.4000   0.0001   8.0014  19.9961
Wizard: V = 26.1814 (any suit);  Jester: V = 20.0000 (any suit).  Rule: the dealer names his own suit iff his card is a 4 or higher; smallest gain from following it: 0.2129 points.
Rule optimal WITHOUT listening: own suit iff rank in {J,Q,K,A};  best-reply iteration: {J..A} -> {2..A} -> {4..A} -> {4..A}
```
```
n=5      choice    V own  V other     gain    q own  q other   nl own   nl oth
A           own  23.0799  17.5006   5.5793   0.8039   0.0833  22.1545  17.5006
K           own  21.1973  17.8711   3.3262   0.7454   0.0710  19.8160  17.8711
Q           own  21.5508  18.2049   3.3459   0.6902   0.0598  17.6074  18.2049
J           own  23.0409  18.5044   4.5365   0.6381   0.0499  15.5238  18.5044
10          own  24.5134  18.7718   5.7416   0.5890   0.0409  13.5605  18.7718
9           own  24.9939  19.0093   5.9846   0.5428   0.0330  11.7126  19.0093
8           own  24.3425  19.2190   5.1235   0.4994   0.0260   9.9756  19.2190
7           own  23.0309  19.4028   3.6281   0.4586   0.0199   8.3449  19.4028
6           own  21.5022  19.5627   1.9394   0.4204   0.0146   7.3879  19.5627
5           own  20.0710  19.7006   0.3704   0.3846   0.0100   8.4612  19.7006
4         other  18.7332  19.8183   1.0851   0.3512   0.0061   9.4646  19.8183
3         other  17.4845  19.9175   2.4330   0.3200   0.0027  10.4011  19.9175
2         other  16.3210  19.9999   3.6789   0.2909   0.0000  11.2737  19.9999
Wizard: V = 25.0816 (any suit);  Jester: V = 20.0000 (any suit).  Rule: the dealer names his own suit iff his card is a 5 or higher; smallest gain from following it: 0.3704 points.
Rule optimal WITHOUT listening: own suit iff rank in {K,A};  best-reply iteration: {K..A} -> {2,3,4,5,6,7,J,Q,K,A} -> {4..A} -> {5..A} -> {5..A}
```
```
n=6      choice    V own  V other     gain    q own  q other   nl own   nl oth
A           own  21.7446  18.2412   3.5034   0.7592   0.0586  20.3682  18.2412
K           own  20.2171  18.5413   1.6758   0.6902   0.0486  17.6074  18.5413
Q           own  20.9705  18.8033   2.1672   0.6263   0.0399  15.0512  18.8033
J           own  22.7030  19.0307   3.6724   0.5672   0.0323  12.6879  19.0307
10          own  23.9284  19.2268   4.7016   0.5127   0.0258  10.5063  19.2268
9           own  23.9585  19.3946   4.5639   0.4624   0.0202   8.4959  19.3946
8           own  23.0398  19.5372   3.5026   0.4162   0.0154   7.5153  19.5372
7           own  21.6188  19.6572   1.9617   0.3737   0.0114   8.7892  19.6572
6           own  20.0618  19.7571   0.3047   0.3348   0.0081   9.9570  19.7571
5         other  18.6373  19.8393   1.2020   0.2992   0.0054  11.0254  19.8393
4         other  17.3366  19.9058   2.5692   0.2666   0.0031  12.0009  19.9058
3         other  16.1515  19.9588   3.8073   0.2370   0.0014  12.8897  19.9588
2         other  15.0742  20.0000   4.9258   0.2101   0.0000  13.6977  20.0000
Wizard: V = 24.1056 (any suit);  Jester: V = 20.0000 (any suit).  Rule: the dealer names his own suit iff his card is a 6 or higher; smallest gain from following it: 0.3047 points.
Rule optimal WITHOUT listening: own suit iff rank in {A};  best-reply iteration: {A} -> {2,3,4,5,6,7,K,A} -> {3,4,5,6,7,8,9,K,A} -> {5,6,7,8,9,10,J,K,A} -> {6..A} -> {6..A}
```
Note that V own is not monotone in the rank. The dealer's most valuable suited card is a middle card, the 7, 8, 9, 9 for n = 3, 4, 5, 6 (V = 26.82, 25.97, 24.99, 23.96), ahead of the Ace (26.12, 24.56, 23.08, 21.74). The bids settle the fate of such a card almost completely: its win probability is 1.000, 1.000, 1.000, 0.979 after n-1 passes and at most 0.000, 0.000, 0.105, 0.101 after any 1-bid, whereas the Ace after a 1-bid still wins with probability between 0.663 and 0.699, 0.616 and 0.665, 0.558 and 0.663, 0.481 and 0.661 (exactly one earlier 1-bid; the bidder may hold a lower trump or a Wizard).

**n = 3: suited turn-up** (identical for all 13 turn-up ranks in terms of H; `rank form` = lowest trump that bids 1 if the turned-up trump is lower than your card, in brackets if it is higher).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump      rank form    off-suit
1    -        1.0000    0.4746  yes (1.000)  any trump  any          >=J     
2    0        0.5254    0.2759  yes (1.000)  any trump  any          never   
2    1        0.4746    0.2161  yes (0.889)  H<=8       >=6 (>=5)    never   
3    00       0.3805    0.2807  yes (1.000)  any trump  any          never   
3    01       0.1449    0.1480  yes (0.800)  H<=4       >=10 (>=9)   never   
3    10       0.3720    0.2529  yes (0.888)  H<=10      >=4 (>=3)    never   
3    11       0.1026    0.0936  yes (0.663)  H<=1       >=K (>=Q)    never   
unreachable (probability 0): none
```
**n = 3: Jester turn-up** (no trump).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   suited card 
1    -        1.0000    0.9492  yes (1.000)  any         
2    0        0.0508    0.9655  yes (1.000)  any         
2    1        0.9492    0.0677  yes (0.945)  never       
3    00       0.0018    0.9825  yes (1.000)  any         
3    01       0.0491    0.0689  yes (0.945)  never       
3    10       0.8849    0.0689  yes (0.945)  never       
3    11       0.0643    0.0000  NO (0.000)   never       
unreachable (probability 0): none
```
**n = 3: Wizard turn-up** (trump = suit named by the dealer, who always names his own suit; the dealer's rows are those of seat 3: `trump` = he named his own suit, `off-suit` = he named another suit; his thresholds are best replies also for ranks with which he would not have named that suit).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump   off-suit
1    -        1.0000    0.1634  yes (1.000)  >=8     never   
2    0        0.8366    0.1822  yes (1.000)  >=7     never   
2    1        0.1634    0.0757  yes (0.768)  >=K     never   
3    00       0.6842    0.9338  yes (1.000)  any     never   
3    01       0.1524    0.2467  yes (0.800)  >=Q     never   
3    10       0.1510    0.2439  yes (0.775)  >=Q     never   
3    11       0.0124    0.0000  NO (0.375)   never   never   
unreachable (probability 0): none
```

**n = 4: suited turn-up** (identical for all 13 turn-up ranks in terms of H; `rank form` = lowest trump that bids 1 if the turned-up trump is lower than your card, in brackets if it is higher).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump      rank form    off-suit
1    -        1.0000    0.2542  yes (1.000)  H<=10      >=4 (>=3)    never   
2    0        0.7458    0.2755  yes (1.000)  any trump  any          never   
2    1        0.2542    0.1126  yes (0.786)  H<=2       >=Q (>=J)    never   
3    00       0.5403    0.2803  yes (1.000)  any trump  any          never   
3    01       0.2054    0.1316  yes (0.800)  H<=3       >=J (>=10)   never   
3    10       0.2256    0.1306  yes (0.783)  H<=3       >=J (>=10)   never   
3    11       0.0286    0.0000  NO (0.385)   never      -            never   
4    000      0.3889    0.2853  yes (1.000)  any trump  any          never   
4    001      0.1515    0.1507  yes (0.800)  H<=4       >=10 (>=9)   never   
4    010      0.1784    0.1502  yes (0.798)  H<=4       >=10 (>=9)   never   
4    011      0.0270    0.0583  yes (0.449)  never      -            never   
4    100      0.1961    0.1328  yes (0.781)  H<=3       >=J (>=10)   never   
4    101      0.0295    0.0580  yes (0.437)  never      -            never   
4    110      0.0286    0.0000  NO (0.364)   never      -            never   
unreachable (probability 0): 111
```
**n = 4: Jester turn-up** (no trump).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   suited card 
1    -        1.0000    0.8136  yes (1.000)  >=4         
2    0        0.1864    0.0690  yes (1.000)  never       
2    1        0.8136    0.0675  yes (0.936)  never       
3    00       0.1736    0.0702  yes (1.000)  never       
3    01       0.0129    0.0000  NO (0.000)   never       
3    10       0.7586    0.0687  yes (0.935)  never       
3    11       0.0549    0.0000  NO (0.000)   never       
4    000      0.1614    0.0714  yes (1.000)  never       
4    001      0.0122    0.0000  NO (0.000)   never       
4    010      0.0129    0.0000  NO (0.000)   never       
4    100      0.7065    0.0699  yes (0.934)  never       
4    101      0.0521    0.0000  NO (0.000)   never       
4    110      0.0549    0.0000  NO (0.000)   never       
unreachable (probability 0): 011, 111
```
**n = 4: Wizard turn-up** (trump = suit named by the dealer, who names his own suit iff his card is a 4 or higher; the dealer's rows are those of seat 4: `trump` = he named his own suit, `off-suit` = he named another suit; his thresholds are best replies also for ranks with which he would not have named that suit).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump   off-suit
1    -        1.0000    0.1473  yes (1.000)  >=9     never   
2    0        0.8527    0.1498  yes (1.000)  >=9     never   
2    1        0.1473    0.0603  yes (0.740)  >=A     never   
3    00       0.7250    0.1684  yes (1.000)  >=8     never   
3    01       0.1277    0.0613  yes (0.740)  >=A     never   
3    10       0.1384    0.0612  yes (0.737)  >=A     never   
3    11       0.0089    0.0000  NO (0.226)   never   never   
4    000      0.6029    0.8027  yes (1.000)  any     never   
4    001      0.1221    0.2470  yes (0.777)  >=Q     never   
4    010      0.1199    0.1783  yes (0.747)  >=K     never   
4    011      0.0078    0.0000  NO (0.238)   never   never   
4    100      0.1299    0.1779  yes (0.744)  >=K     never   
4    101      0.0085    0.0000  NO (0.237)   never   never   
4    110      0.0089    0.0000  NO (0.230)   never   never   
unreachable (probability 0): 111
```

**n = 5: suited turn-up** (identical for all 13 turn-up ranks in terms of H; `rank form` = lowest trump that bids 1 if the turned-up trump is lower than your card, in brackets if it is higher).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump      rank form    off-suit
1    -        1.0000    0.1864  yes (1.000)  H<=6       >=8 (>=7)    never   
2    0        0.8136    0.2403  yes (1.000)  H<=9       >=5 (>=4)    never   
2    1        0.1864    0.0784  yes (0.700)  H<=0       >=A (>=K)    never   
3    00       0.6181    0.2781  yes (1.000)  any trump  any          never   
3    01       0.1955    0.0977  yes (0.768)  H<=1       >=K (>=Q)    never   
3    10       0.1718    0.0797  yes (0.697)  H<=0       >=A (>=K)    never   
3    11       0.0146    0.0000  NO (0.167)   never      -            never   
4    000      0.4462    0.2830  yes (1.000)  any trump  any          never   
4    001      0.1719    0.1338  yes (0.798)  H<=3       >=J (>=10)   never   
4    010      0.1764    0.1156  yes (0.765)  H<=2       >=Q (>=J)    never   
4    011      0.0191    0.0000  NO (0.299)   never      -            never   
4    100      0.1581    0.0967  yes (0.693)  H<=1       >=K (>=Q)    never   
4    101      0.0137    0.0000  NO (0.166)   never      -            never   
4    110      0.0146    0.0000  NO (0.158)   never      -            never   
5    0000     0.3199    0.2881  yes (1.000)  any trump  any          never   
5    0001     0.1263    0.1533  yes (0.798)  H<=4       >=10 (>=9)   never   
5    0010     0.1489    0.1529  yes (0.796)  H<=4       >=10 (>=9)   never   
5    0011     0.0230    0.0594  yes (0.448)  never      -            never   
5    0100     0.1560    0.1339  yes (0.763)  H<=3       >=J (>=10)   never   
5    0101     0.0204    0.0000  NO (0.372)   never      -            never   
5    0110     0.0191    0.0000  NO (0.283)   never      -            never   
5    1000     0.1429    0.0983  yes (0.690)  H<=1       >=K (>=Q)    never   
5    1001     0.0153    0.0000  NO (0.261)   never      -            never   
5    1010     0.0137    0.0000  NO (0.157)   never      -            never   
5    1100     0.0146    0.0000  NO (0.149)   never      -            never   
unreachable (probability 0): 111, 0111, 1011, 1101, 1110, 1111
```
**n = 5: Jester turn-up** (no trump).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   suited card 
1    -        1.0000    0.5424  yes (1.000)  >=8         
2    0        0.4576    0.0690  yes (1.000)  never       
2    1        0.5424    0.0668  yes (0.903)  never       
3    00       0.4261    0.0702  yes (1.000)  never       
3    01       0.0316    0.0000  NO (0.000)   never       
3    10       0.5061    0.0679  yes (0.902)  never       
3    11       0.0362    0.0000  NO (0.000)   never       
4    000      0.3962    0.0714  yes (1.000)  never       
4    001      0.0299    0.0000  NO (0.000)   never       
4    010      0.0316    0.0000  NO (0.000)   never       
4    100      0.4717    0.0691  yes (0.900)  never       
4    101      0.0344    0.0000  NO (0.000)   never       
4    110      0.0362    0.0000  NO (0.000)   never       
5    0000     0.3679    0.0727  yes (1.000)  never       
5    0001     0.0283    0.0000  NO (0.000)   never       
5    0010     0.0299    0.0000  NO (0.000)   never       
5    0100     0.0316    0.0000  NO (0.000)   never       
5    1000     0.4391    0.0703  yes (0.898)  never       
5    1001     0.0326    0.0000  NO (0.000)   never       
5    1010     0.0344    0.0000  NO (0.000)   never       
5    1100     0.0362    0.0000  NO (0.000)   never       
unreachable (probability 0): 011, 111, 0011, 0101, 0110, 0111, 1011, 1101, 1110, 1111
```
**n = 5: Wizard turn-up** (trump = suit named by the dealer, who names his own suit iff his card is a 5 or higher; the dealer's rows are those of seat 5: `trump` = he named his own suit, `off-suit` = he named another suit; his thresholds are best replies also for ranks with which he would not have named that suit).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump   off-suit
1    -        1.0000    0.1312  yes (1.000)  >=10    never   
2    0        0.8688    0.1334  yes (1.000)  >=10    never   
2    1        0.1312    0.0593  yes (0.703)  >=A     never   
3    00       0.7529    0.1517  yes (1.000)  >=9     never   
3    01       0.1159    0.0603  yes (0.703)  >=A     never   
3    10       0.1234    0.0603  yes (0.700)  >=A     never   
3    11       0.0078    0.0000  NO (0.211)   never   never   
4    000      0.6386    0.1703  yes (1.000)  >=8     never   
4    001      0.1142    0.0624  yes (0.738)  >=A     never   
4    010      0.1089    0.0613  yes (0.700)  >=A     never   
4    011      0.0070    0.0000  NO (0.211)   never   never   
4    100      0.1160    0.0612  yes (0.697)  >=A     never   
4    101      0.0074    0.0000  NO (0.210)   never   never   
4    110      0.0078    0.0000  NO (0.203)   never   never   
5    0000     0.5298    0.7387  yes (1.000)  any     never   
5    0001     0.1088    0.2502  yes (0.775)  >=Q     never   
5    0010     0.1071    0.1807  yes (0.746)  >=K     never   
5    0011     0.0071    0.0000  NO (0.238)   never   never   
5    0100     0.1022    0.1140  yes (0.708)  >=A     never   
5    0101     0.0067    0.0000  NO (0.221)   never   never   
5    0110     0.0070    0.0000  NO (0.214)   never   never   
5    1000     0.1089    0.1142  yes (0.705)  >=A     never   
5    1001     0.0071    0.0000  NO (0.219)   never   never   
5    1010     0.0074    0.0000  NO (0.213)   never   never   
5    1100     0.0078    0.0000  NO (0.206)   never   never   
unreachable (probability 0): 111, 0111, 1011, 1101, 1110, 1111
```

**n = 6: suited turn-up** (identical for all 13 turn-up ranks in terms of H; `rank form` = lowest trump that bids 1 if the turned-up trump is lower than your card, in brackets if it is higher).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump      rank form    off-suit
1    -        1.0000    0.1525  yes (1.000)  H<=4       >=10 (>=9)   never   
2    0        0.8475    0.1890  yes (1.000)  H<=6       >=8 (>=7)    never   
2    1        0.1525    0.0613  yes (0.625)  never      -            never   
3    00       0.6873    0.2259  yes (1.000)  H<=8       >=6 (>=5)    never   
3    01       0.1601    0.0797  yes (0.699)  H<=0       >=A (>=K)    never   
3    10       0.1432    0.0623  yes (0.621)  never      -            never   
3    11       0.0094    0.0000  NO (0.000)   never      -            never   
4    000      0.5320    0.2634  yes (1.000)  H<=10      >=4 (>=3)    never   
4    001      0.1553    0.0988  yes (0.747)  H<=1       >=K (>=Q)    never   
4    010      0.1474    0.0811  yes (0.695)  H<=0       >=A (>=K)    never   
4    011      0.0128    0.0000  NO (0.166)   never      -            never   
4    100      0.1343    0.0633  yes (0.616)  never      -            never   
4    101      0.0089    0.0000  NO (0.000)   never      -            never   
4    110      0.0094    0.0000  NO (0.000)   never      -            never   
5    0000     0.3919    0.2847  yes (1.000)  any trump  any          never   
5    0001     0.1401    0.1186  yes (0.782)  H<=2       >=Q (>=J)    never   
5    0010     0.1399    0.1170  yes (0.745)  H<=2       >=Q (>=J)    never   
5    0011     0.0153    0.0000  NO (0.290)   never      -            never   
5    0100     0.1354    0.0984  yes (0.692)  H<=1       >=K (>=Q)    never   
5    0101     0.0119    0.0000  NO (0.165)   never      -            never   
5    0110     0.0128    0.0000  NO (0.157)   never      -            never   
5    1000     0.1258    0.0797  yes (0.612)  H<=0       >=A (>=K)    never   
5    1001     0.0085    0.0000  NO (0.000)   never      -            never   
5    1010     0.0089    0.0000  NO (0.000)   never      -            never   
5    1100     0.0094    0.0000  NO (0.000)   never      -            never   
6    00000    0.2803    0.2899  yes (1.000)  any trump  any          never   
6    00001    0.1116    0.1560  yes (0.795)  H<=4       >=10 (>=9)   never   
6    00010    0.1235    0.1377  yes (0.779)  H<=3       >=J (>=10)   never   
6    00011    0.0166    0.0000  NO (0.382)   never      -            never   
6    00100    0.1236    0.1190  yes (0.742)  H<=2       >=Q (>=J)    never   
6    00101    0.0164    0.0000  NO (0.359)   never      -            never   
6    00110    0.0153    0.0000  NO (0.274)   never      -            never   
6    01000    0.1221    0.1001  yes (0.689)  H<=1       >=K (>=Q)    never   
6    01001    0.0133    0.0000  NO (0.260)   never      -            never   
6    01010    0.0119    0.0000  NO (0.156)   never      -            never   
6    01100    0.0128    0.0000  NO (0.148)   never      -            never   
6    10000    0.1157    0.0811  yes (0.608)  H<=0       >=A (>=K)    never   
6    10001    0.0100    0.0000  NO (0.134)   never      -            never   
6    10010    0.0085    0.0000  NO (0.000)   never      -            never   
6    10100    0.0089    0.0000  NO (0.000)   never      -            never   
6    11000    0.0094    0.0000  NO (0.000)   never      -            never   
unreachable (probability 0): 111, 0111, 1011, 1101, 1110, 1111, 00111, 01011, 01101, 01110, 01111, 10011, 10101, 10110, 10111, 11001, 11010, 11011, 11100, 11101, 11110, 11111
```
**n = 6: Jester turn-up** (no trump).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   suited card 
1    -        1.0000    0.4068  yes (1.000)  >=10        
2    0        0.5932    0.0690  yes (1.000)  never       
2    1        0.4068    0.0661  yes (0.870)  never       
3    00       0.5523    0.0702  yes (1.000)  never       
3    01       0.0409    0.0000  NO (0.000)   never       
3    10       0.3799    0.0672  yes (0.867)  never       
3    11       0.0269    0.0000  NO (0.000)   never       
4    000      0.5136    0.0714  yes (1.000)  never       
4    001      0.0388    0.0000  NO (0.000)   never       
4    010      0.0409    0.0000  NO (0.000)   never       
4    100      0.3544    0.0684  yes (0.865)  never       
4    101      0.0255    0.0000  NO (0.000)   never       
4    110      0.0269    0.0000  NO (0.000)   never       
5    0000     0.4769    0.0727  yes (1.000)  never       
5    0001     0.0367    0.0000  NO (0.000)   never       
5    0010     0.0388    0.0000  NO (0.000)   never       
5    0100     0.0409    0.0000  NO (0.000)   never       
5    1000     0.3301    0.0696  yes (0.863)  never       
5    1001     0.0242    0.0000  NO (0.000)   never       
5    1010     0.0255    0.0000  NO (0.000)   never       
5    1100     0.0269    0.0000  NO (0.000)   never       
6    00000    0.4422    0.0741  yes (1.000)  never       
6    00001    0.0347    0.0000  NO (0.000)   never       
6    00010    0.0367    0.0000  NO (0.000)   never       
6    00100    0.0388    0.0000  NO (0.000)   never       
6    01000    0.0409    0.0000  NO (0.000)   never       
6    10000    0.3072    0.0708  yes (0.861)  never       
6    10001    0.0230    0.0000  NO (0.000)   never       
6    10010    0.0242    0.0000  NO (0.000)   never       
6    10100    0.0255    0.0000  NO (0.000)   never       
6    11000    0.0269    0.0000  NO (0.000)   never       
unreachable (probability 0): 011, 111, 0011, 0101, 0110, 0111, 1011, 1101, 1110, 1111, 00011, 00101, 00110, 00111, 01001, 01010, 01011, 01100, 01101, 01110, 01111, 10011, 10101, 10110, 10111, 11001, 11010, 11011, 11100, 11101, 11110, 11111
```
**n = 6: Wizard turn-up** (trump = suit named by the dealer, who names his own suit iff his card is a 6 or higher; the dealer's rows are those of seat 6: `trump` = he named his own suit, `off-suit` = he named another suit; his thresholds are best replies also for ranks with which he would not have named that suit).

```
seat hist    P(hist) P(1|hist)  Wizard (q)   trump   off-suit
1    -        1.0000    0.1151  yes (1.000)  >=J     never   
2    0        0.8849    0.1331  yes (1.000)  >=10    never   
2    1        0.1151    0.0441  yes (0.655)  never   never   
3    00       0.7671    0.1354  yes (1.000)  >=10    never   
3    01       0.1178    0.0603  yes (0.702)  >=A     never   
3    10       0.1101    0.0448  yes (0.650)  never   never   
3    11       0.0051    0.0000  NO (0.000)   never   never   
4    000      0.6632    0.1537  yes (1.000)  >=9     never   
4    001      0.1039    0.0614  yes (0.702)  >=A     never   
4    010      0.1107    0.0613  yes (0.699)  >=A     never   
4    011      0.0071    0.0000  NO (0.210)   never   never   
4    100      0.1051    0.0455  yes (0.646)  never   never   
4    101      0.0049    0.0000  NO (0.000)   never   never   
4    110      0.0051    0.0000  NO (0.000)   never   never   
5    0000     0.5612    0.1724  yes (1.000)  >=8     never   
5    0001     0.1020    0.0634  yes (0.737)  >=A     never   
5    0010     0.0975    0.0624  yes (0.699)  >=A     never   
5    0011     0.0064    0.0000  NO (0.210)   never   never   
5    0100     0.1039    0.0623  yes (0.696)  >=A     never   
5    0101     0.0068    0.0000  NO (0.209)   never   never   
5    0110     0.0071    0.0000  NO (0.203)   never   never   
5    1000     0.1004    0.0603  yes (0.642)  >=A     never   
5    1001     0.0048    0.0000  NO (0.000)   never   never   
5    1010     0.0049    0.0000  NO (0.000)   never   never   
5    1100     0.0051    0.0000  NO (0.000)   never   never   
6    00000    0.4645    0.6757  yes (1.000)  any     never   
6    00001    0.0968    0.2536  yes (0.774)  >=Q     never   
6    00010    0.0955    0.1831  yes (0.744)  >=K     never   
6    00011    0.0065    0.0000  NO (0.237)   never   never   
6    00100    0.0914    0.1156  yes (0.707)  >=A     never   
6    00101    0.0061    0.0000  NO (0.220)   never   never   
6    00110    0.0064    0.0000  NO (0.214)   never   never   
6    01000    0.0974    0.1159  yes (0.704)  >=A     never   
6    01001    0.0065    0.0000  NO (0.219)   never   never   
6    01010    0.0068    0.0000  NO (0.212)   never   never   
6    01100    0.0071    0.0000  NO (0.206)   never   never   
6    10000    0.0943    0.1105  yes (0.651)  >=A     never   
6    10001    0.0061    0.0000  NO (0.190)   never   never   
6    10010    0.0048    0.0000  NO (0.000)   never   never   
6    10100    0.0049    0.0000  NO (0.000)   never   never   
6    11000    0.0051    0.0000  NO (0.000)   never   never   
unreachable (probability 0): 111, 0111, 1011, 1101, 1110, 1111, 00111, 01011, 01101, 01110, 01111, 10011, 10101, 10110, 10111, 11001, 11010, 11011, 11100, 11101, 11110, 11111
```

### C. Seat values and bid statistics

Exact values for every policy and turn-up type: `seat_values.csv`, `bid_sum_distribution.csv`, `joint_history_winner.csv` (joint law of the full bid history and the winner).

`EV` = expected round-1 score; `listen` = EV(equilibrium) - EV(NI) = value of listening to the earlier bids; `NI*` = nobody listens and the dealer uses the trump rule that is optimal for a non-listener.

**n = 3** (mean over seats: equilibrium 17.2115, NI 16.8428)

| seat | EV equilibrium (exact) | EV eq. | EV NI | listen | EV NI* | P(bid 1) eq. | P(hit) eq. | P(win) | P(bid 1) NI | P(hit) NI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 4127099/292581 | 14.1058 | 14.1058 | 0.0000 | 13.7587 | 0.4855 | 0.6966 | 0.4594 | 0.4855 | 0.6966 |
| 2 | 5315521/292581 | 18.1677 | 17.9747 | 0.1930 | 17.8483 | 0.2331 | 0.8766 | 0.2643 | 0.2504 | 0.8686 |
| 3 | 5664632/292581 | 19.3609 | 18.4478 | 0.9131 | 18.5705 | 0.2530 | 0.9061 | 0.2763 | 0.3017 | 0.8731 |

**n = 4** (mean over seats: equilibrium 18.0600, NI 17.2210)

| seat | EV equilibrium (exact) | EV eq. | EV NI | listen | EV NI* | P(bid 1) eq. | P(hit) eq. | P(win) | P(bid 1) NI | P(hit) NI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10149584/682689 | 14.8671 | 14.8671 | 0.0000 | 14.6111 | 0.2844 | 0.7627 | 0.3499 | 0.2844 | 0.7627 |
| 2 | 151570483/8192268 | 18.5017 | 17.9048 | 0.5969 | 17.7963 | 0.2165 | 0.8948 | 0.2203 | 0.2347 | 0.8751 |
| 3 | 314527697/16384536 | 19.1966 | 18.1612 | 1.0355 | 18.0698 | 0.1937 | 0.9202 | 0.2041 | 0.2347 | 0.8848 |
| 4 | 107453617/5461512 | 19.6747 | 17.9508 | 1.7239 | 18.1526 | 0.2059 | 0.9291 | 0.2256 | 0.2780 | 0.8695 |

**n = 5** (mean over seats: equilibrium 18.5296, NI 17.6308)

| seat | EV equilibrium (exact) | EV eq. | EV NI | listen | EV NI* | P(bid 1) eq. | P(hit) eq. | P(win) | P(bid 1) NI | P(hit) NI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 602962232/37547895 | 16.0585 | 16.0585 | 0.0000 | 15.8721 | 0.2065 | 0.8186 | 0.2747 | 0.2065 | 0.8186 |
| 2 | 92451837/5006386 | 18.4668 | 18.0692 | 0.3976 | 17.9821 | 0.1949 | 0.9016 | 0.1875 | 0.1748 | 0.8931 |
| 3 | 954412663/50063860 | 19.0639 | 18.1862 | 0.8777 | 18.1105 | 0.1902 | 0.9209 | 0.1760 | 0.1748 | 0.8981 |
| 4 | 17440141057/901149480 | 19.3532 | 18.0796 | 1.2736 | 18.0049 | 0.1730 | 0.9322 | 0.1722 | 0.1748 | 0.8956 |
| 5 | 845605889/42911880 | 19.7056 | 17.7603 | 1.9453 | 18.0306 | 0.1825 | 0.9384 | 0.1896 | 0.2056 | 0.8795 |

**n = 6** (mean over seats: equilibrium 18.8034, NI 17.9730)

| seat | EV equilibrium (exact) | EV eq. | EV NI | listen | EV NI* | P(bid 1) eq. | P(hit) eq. | P(win) | P(bid 1) NI | P(hit) NI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6890473043/405517266 | 16.9918 | 16.9918 | 0.0000 | 16.8633 | 0.1670 | 0.8583 | 0.2230 | 0.1670 | 0.8583 |
| 2 | 6280990642/337931055 | 18.5866 | 18.3291 | 0.2575 | 18.2598 | 0.1596 | 0.9135 | 0.1630 | 0.1444 | 0.9084 |
| 3 | 17059352377/901149480 | 18.9307 | 18.3590 | 0.5716 | 18.2965 | 0.1654 | 0.9238 | 0.1543 | 0.1444 | 0.9104 |
| 4 | 25922283229/1351724220 | 19.1772 | 18.2450 | 0.9322 | 18.1831 | 0.1645 | 0.9315 | 0.1508 | 0.1444 | 0.9077 |
| 5 | 15750727127/811034532 | 19.4205 | 18.1239 | 1.2966 | 18.0620 | 0.1575 | 0.9398 | 0.1477 | 0.1444 | 0.9047 |
| 6 | 43604510303/2211912360 | 19.7135 | 17.7892 | 1.9243 | 18.0755 | 0.1612 | 0.9457 | 0.1613 | 0.1672 | 0.8899 |

**Distribution of the sum of bids and probability that all players hit** (all hit <=> exactly one player bid 1 and he wins):

| n | policy | sum = 0 | sum = 1 | sum = 2 | sum = 3 | sum = 4 | sum = 5 | sum = 6 | P(all hit) | exact |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | equilibrium | 0.2402 | 0.5564 | 0.1951 | 0.0083 |  |  |  | 0.5238 | 85143/162545 |
| 3 | NI | 0.2432 | 0.5054 | 0.2219 | 0.0294 |  |  |  | 0.4866 | 8182/16815 |
| 4 | equilibrium | 0.2588 | 0.5848 | 0.1536 | 0.0028 | 0.0000 |  |  | 0.5489 | 89928229/163845360 |
| 4 | NI | 0.2766 | 0.4619 | 0.2174 | 0.0414 | 0.0027 |  |  | 0.4505 | 3075217/6826890 |
| 5 | equilibrium | 0.2294 | 0.5954 | 0.1741 | 0.0012 | 0.0000 | 0.0000 |  | 0.5562 | 357984983/643678200 |
| 5 | NI | 0.3339 | 0.4376 | 0.1897 | 0.0358 | 0.0030 | 0.0001 |  | 0.4322 | 27048584/62579825 |
| 6 | equilibrium | 0.2099 | 0.6050 | 0.1851 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.5608 | 27289502311/48662071920 |
| 6 | NI | 0.3515 | 0.4273 | 0.1825 | 0.0353 | 0.0032 | 0.0001 | 0.0000 | 0.4244 | 61470883/144827595 |

**Seat values by type of turned-up card** (equilibrium / NI):

| n = 3 | policy | seat 1 | seat 2 | seat 3 |
| --- | --- | --- | --- | --- |
| suited (52/60) | eq. | 13.4222 | 18.0587 | 19.0642 |
| suited (52/60) | NI | 13.4222 | 17.9511 | 18.4396 |
| Jester (4/60) | eq. | 18.4430 | 18.3063 | 18.0067 |
| Jester (4/60) | NI | 18.4430 | 17.0427 | 17.8431 |
| Wizard (4/60) | eq. | 18.6555 | 19.4461 | 24.5728 |
| Wizard (4/60) | NI | 18.6555 | 19.2129 | 19.1591 |

| n = 4 | policy | seat 1 | seat 2 | seat 3 | seat 4 |
| --- | --- | --- | --- | --- | --- |
| suited (52/60) | eq. | 14.6461 | 18.5330 | 19.2574 | 19.5191 |
| suited (52/60) | NI | 14.6461 | 17.8589 | 18.1023 | 18.0052 |
| Jester (4/60) | eq. | 14.7786 | 17.5548 | 18.2933 | 18.2977 |
| Jester (4/60) | NI | 14.7786 | 17.5548 | 18.1881 | 18.0910 |
| Wizard (4/60) | eq. | 17.8287 | 19.0409 | 19.3096 | 23.0740 |
| Wizard (4/60) | NI | 17.8287 | 18.8512 | 18.8991 | 17.1028 |

| n = 5 | policy | seat 1 | seat 2 | seat 3 | seat 4 | seat 5 |
| --- | --- | --- | --- | --- | --- | --- |
| suited (52/60) | eq. | 16.0943 | 18.4620 | 19.0883 | 19.4124 | 19.6100 |
| suited (52/60) | NI | 16.0943 | 18.0148 | 18.1095 | 17.9991 | 17.8745 |
| Jester (4/60) | eq. | 13.6010 | 17.9872 | 18.5902 | 18.5886 | 18.5613 |
| Jester (4/60) | NI | 13.6010 | 17.9872 | 18.4850 | 18.3818 | 18.2567 |
| Wizard (4/60) | eq. | 18.0503 | 19.0084 | 19.2207 | 19.3485 | 22.0929 |
| Wizard (4/60) | NI | 18.0503 | 18.8581 | 18.8839 | 18.8242 | 15.7797 |

| n = 6 | policy | seat 1 | seat 2 | seat 3 | seat 4 | seat 5 | seat 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| suited (52/60) | eq. | 17.1550 | 18.5698 | 18.9178 | 19.1951 | 19.4707 | 19.6532 |
| suited (52/60) | NI | 17.1550 | 18.2817 | 18.2862 | 18.1678 | 18.0427 | 17.9216 |
| Jester (4/60) | eq. | 13.5359 | 18.3531 | 18.8460 | 18.8395 | 18.8121 | 18.7853 |
| Jester (4/60) | NI | 13.5359 | 18.3531 | 18.7408 | 18.6327 | 18.5075 | 18.3864 |
| Wizard (4/60) | eq. | 18.3268 | 19.0381 | 19.1826 | 19.2825 | 19.3767 | 21.4255 |
| Wizard (4/60) | NI | 18.3268 | 18.9205 | 18.9233 | 18.8616 | 18.7956 | 15.4706 |

### D. Human-usable summary

Notation: H = number of unseen trumps that beat yours (do not count the turned-up card). "W" = Wizard. All statements are exact consequences of section B.

**(i) First bidder (seat 1).**

| n | suited turn-up | Jester turn-up (no trump) | Wizard turn-up | P(bid 1) |
| --- | --- | --- | --- | --- |
| 3 | W; any trump; off-suit: >=J | W; suited card any (>=2) | W; named suit >=8; other suits: never | 0.4855 |
| 4 | W; trump with H<=10, i.e. >=4 (>=3); off-suit: never | W; suited card >=4 | W; named suit >=9; other suits: never | 0.2844 |
| 5 | W; trump with H<=6, i.e. >=8 (>=7); off-suit: never | W; suited card >=8 | W; named suit >=10; other suits: never | 0.2065 |
| 6 | W; trump with H<=4, i.e. >=10 (>=9); off-suit: never | W; suited card >=10 | W; named suit >=J; other suits: never | 0.1670 |

(Rank form: lowest trump that bids 1 when the turned-up trump is lower than your card; in brackets when it is higher.)

The suited and Jester thresholds are the same number in disguise: seat 1 bids 1 iff C(54 - H, n-1)/C(58, n-1) > 3/7 (4 unseen Wizards plus H higher cards of his suit must all be absent), with H counted in the trump suit or, when there is no trump, in his own suit which he leads. With a Wizard turned up the bar is much higher because the dealer, who chose the suit, very likely holds a trump.

**(ii) Later seats, suited turn-up: threshold as a function of the number of earlier 1-bids.** Entries give the trumps that bid 1 (`H<=m`: at most m unseen trumps beat yours; `W only`: no trump bids). In every cell a Wizard also bids 1 unless stated.

n = 3:

| seat | no earlier 1-bid | exactly one earlier 1-bid, made by ... | two or more earlier 1-bids |
| --- | --- | --- | --- |
| 2 | any trump | seat 1: H<=8 | n/a |
| 3 | any trump | seat 1: H<=10; seat 2: H<=4 | 11: H<=1 |

n = 4:

| seat | no earlier 1-bid | exactly one earlier 1-bid, made by ... | two or more earlier 1-bids |
| --- | --- | --- | --- |
| 2 | any trump | seat 1: H<=2 | n/a |
| 3 | any trump | seat 1: H<=3; seat 2: H<=3 | pass with everything |
| 4 | any trump | seat 1: H<=3; seat 2: H<=4; seat 3: H<=4 | 011: W only; 101: W only; otherwise pass with everything |

n = 5:

| seat | no earlier 1-bid | exactly one earlier 1-bid, made by ... | two or more earlier 1-bids |
| --- | --- | --- | --- |
| 2 | H<=9 | seat 1: H<=0 | n/a |
| 3 | any trump | seat 1: H<=0; seat 2: H<=1 | pass with everything |
| 4 | any trump | seat 1: H<=1; seat 2: H<=2; seat 3: H<=3 | pass with everything |
| 5 | any trump | seat 1: H<=1; seat 2: H<=3; seat 3: H<=4; seat 4: H<=4 | 0011: W only; otherwise pass with everything |

n = 6:

| seat | no earlier 1-bid | exactly one earlier 1-bid, made by ... | two or more earlier 1-bids |
| --- | --- | --- | --- |
| 2 | H<=6 | seat 1: W only | n/a |
| 3 | H<=8 | seat 1: W only; seat 2: H<=0 | pass with everything |
| 4 | H<=10 | seat 1: W only; seat 2: H<=0; seat 3: H<=1 | pass with everything |
| 5 | any trump | seat 1: H<=0; seat 2: H<=1; seat 3: H<=2; seat 4: H<=2 | pass with everything |
| 6 | any trump | seat 1: H<=0; seat 2: H<=1; seat 3: H<=2; seat 4: H<=3; seat 5: H<=4 | pass with everything |

Reading: with no earlier 1-bid a late seat bids on any trump (earlier passes exclude Wizards and good trumps). After one earlier 1-bid you need one of the top m + 1 unseen trumps; a 1-bid from an early seat is a stronger signal than one from a late seat, because early seats bid 1 only with strong cards while a late seat after passes bids 1 with any trump. Off-suit cards never bid 1 after seat 1.

**(iii) Holding a Wizard: when to stop bidding 1.**

| n | suited turn-up: one earlier 1-bid | suited: two or more | Jester turn-up: one earlier 1-bid | Jester: two or more | Wizard turn-up: one earlier 1-bid | Wizard: two or more |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | bid 1 | bid 1 after 11 (q = 0.663) | bid 1 | pass [q = 0.000] | bid 1 | pass [q = 0.375] |
| 4 | bid 1 | bid 1 after 011 (q = 0.449), 101 (q = 0.437); else pass [q between 0.364 and 0.385] | bid 1 if it was seat 1's bid; pass (q = 0) if it was a later seat's | pass [q = 0.000] | bid 1 | pass [q between 0.226 and 0.238] |
| 5 | bid 1 | bid 1 after 0011 (q = 0.448); else pass [q between 0.149 and 0.372] | bid 1 if it was seat 1's bid; pass (q = 0) if it was a later seat's | pass [q = 0.000] | bid 1 | pass [q between 0.203 and 0.238] |
| 6 | bid 1 | pass [q between 0.000 and 0.382] | bid 1 if it was seat 1's bid; pass (q = 0) if it was a later seat's | pass [q = 0.000] | bid 1 | pass [q between 0.000 and 0.237] |

(With no earlier 1-bid a Wizard always bids 1. In square brackets: the Wizard's win probability in the histories where it passes. For n >= 4 no seat ever faces three earlier 1-bids.) Rule of thumb: a Wizard bids 1 after at most one earlier 1-bid and passes after two. Exceptions: with a suited turn-up and few players a Wizard still bids after two 1-bids in the histories listed; with a Jester turn-up and n >= 4 any 1-bid by seat 2 or later shows a Wizard for certain (only Wizards bid 1 there), so a later Wizard passes after it.

**(iv) Dealer's trump choice when a Wizard is turned up.**

| n | equilibrium rule | rule optimal without listening: own suit iff | dealer EV given W turn-up | same if he always names own suit | same with the non-listener rule | gain vs always-own | gain vs non-listener rule |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | always name your own suit | rank >= 8 | 24.5728 | 24.5728 | 21.9663 | 0.0000 | 2.6065 |
| 4 | name your own suit iff your card is a 4 or higher | rank >= J | 23.0740 | 22.9548 | 20.4257 | 0.1192 | 2.6483 |
| 5 | name your own suit iff your card is a 5 or higher | rank >= K | 22.0929 | 21.6049 | 20.0111 | 0.4879 | 2.0817 |
| 6 | name your own suit iff your card is a 6 or higher | rank >= A | 21.4255 | 20.5777 | 19.8803 | 0.8477 | 1.5452 |

(The two comparison columns let the other players know the dealer's rule and bid Bayes-consistently against it. Per round the gains are 1/15 of these numbers, since a Wizard is turned up in 4 of 60 deals.) With a Wizard or a Jester in hand the choice is payoff-irrelevant for the dealer. Intuition: making your own card trump gives even the 2 a prior chance of 0.55 / 0.40 / 0.29 / 0.21 (n = 3..6) and a 9 a chance of 0.74 / 0.64 / 0.54 / 0.46, and the bids of the other players then tell the dealer almost exactly whether it will win; only with the very lowest ranks is the near-certain 20 points of "another suit, bid 0" better.

What the named suit tells the other players about the dealer's card (posterior given the named suit, before looking at one's own card):

| n | a card of the named suit (rank at or above the rule threshold) | a low card of another suit | a Wizard | a Jester |
| --- | --- | --- | --- | --- |
| 3 | 0.8814 | 0.0000 | 0.0508 | 0.0678 |
| 4 | 0.7458 | 0.1356 | 0.0508 | 0.0678 |
| 5 | 0.6780 | 0.2034 | 0.0508 | 0.0678 |
| 6 | 0.6102 | 0.2712 | 0.0508 | 0.0678 |

(Prior probability that a random card belongs to the named suit: 0.2203.)

**(v) Size of the effects, in points of expected round-1 score.**

| n | dealer minus seat 1 | value of listening, seats 1..n | same, suited turn-ups only | trump rule vs always-own (per round) | trump rule vs non-listener rule (per round) | cost of the +/-1 rule to the dealer |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 5.26 | 0.00 / 0.19 / 0.91 | 0.00 / 0.11 / 0.62 | 0.000 | 0.174 | 16.88 |
| 4 | 4.81 | 0.00 / 0.60 / 1.04 / 1.72 | 0.00 / 0.67 / 1.16 / 1.51 | 0.008 | 0.177 | 17.73 |
| 5 | 3.65 | 0.00 / 0.40 / 0.88 / 1.27 / 1.95 | 0.00 / 0.45 / 0.98 / 1.41 / 1.74 | 0.033 | 0.139 | 17.95 |
| 6 | 2.72 | 0.00 / 0.26 / 0.57 / 0.93 / 1.30 / 1.92 | 0.00 / 0.29 / 0.63 / 1.03 / 1.43 / 1.73 | 0.057 | 0.103 | 18.05 |

**Price of an error in typical situations** (taking the wrong one of the two bids costs 70 |q - 3/7| points; suited turn-up with the trump 2 turned up, so that H = 12 - rank index):

| n | seat 1 holds an off-suit Ace | dealer holds the lowest unseen trump, everybody passed | seat 2 holds the lowest unseen trump, seat 1 passed | seat 2 holds the 4th-highest unseen trump (H = 3), seat 1 bid 1 | Wizard after two earlier 1-bids, least favourable history | dealer holds a 9, Wizard turned up: loss from naming another suit |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | q = 0.521, bid 1, 6.46 | q = 1.000, bid 1, 40.00 | q = 0.737, bid 1, 21.58 | q = 0.650, bid 1, 15.48 | q = 0.663, bid 1, 16.44 (after 11) | 8.29 |
| 4 | q = 0.372, pass, 3.96 | q = 1.000, bid 1, 40.00 | q = 0.539, bid 1, 7.76 | q = 0.384, pass, 3.14 | q = 0.364, pass, 4.52 (after 110) | 7.45 |
| 5 | q = 0.264, pass, 11.53 | q = 0.887, bid 1, 32.12 | q = 0.359, pass, 4.87 | q = 0.201, pass, 15.93 | q = 0.149, pass, 19.56 (after 1100) | 5.98 |
| 6 | q = 0.186, pass, 17.00 | q = 0.751, bid 1, 22.59 | q = 0.249, pass, 12.59 | q = 0.073, pass, 24.90 | q = 0.000, pass, 30.00 (after 1001) | 4.56 |

(Cells: exact win probability, the correct bid, and the cost in points of the other bid.)

### E. Variant: plus/minus-one rule on the dealer (the bids may not sum to 1)

* The US rulebook's optional rule restricts the last bidder only if he has the strictly highest score; in round 1 all scores are 0, so it never binds and round 1 is unchanged.
* "Always" version: if the earlier bids sum to 0 the dealer must bid 0, if they sum to 1 he must bid 1, otherwise he is free. Seats 1..n-1 are unaffected (their payoffs do not depend on the dealer's bid), so with a suited or Jester turn-up the equilibrium is the base equilibrium with the dealer's bid forced. The constraint binds whenever the unconstrained bids would sum to 1.

| n | dealer EV, base game | dealer EV, variant (all strategies as in the base equilibrium, bid forced) | expected loss | P(constraint binds) | loss per binding deal | suited turn-up | Jester turn-up | Wizard turn-up (base trump rule) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 19.3609 | 2.4762 = 24982/10089 | 16.8847 | 0.5564 | 30.35 | 19.06 -> 3.43 | 18.01 -> -2.29 | 24.57 -> -5.09 |
| 4 | 19.6747 | 1.9449 = 31866305/16384536 | 17.7298 | 0.5848 | 30.32 | 19.52 -> 2.38 | 18.30 -> 0.83 | 23.07 -> -2.62 |
| 5 | 19.7056 | 1.7544 = 790477607/450574740 | 17.9513 | 0.5954 | 30.15 | 19.61 -> 1.84 | 18.56 -> 3.80 | 22.09 -> -1.46 |
| 6 | 19.7135 | 1.6601 = 3672015173/2211912360 | 18.0534 | 0.6050 | 29.84 | 19.65 -> 1.58 | 18.79 -> 4.94 | 21.43 -> -0.64 |

The suited and Jester columns (56 of 60 deals) are exact equilibrium values of the variant. In the forced scenario nobody else's value changes. The rule is this expensive in round 1 because the bids of an informed table add up to the one trick most of the time; the dealer is then *forced* to be the player who is wrong.

**Wizard turn-up under the variant.** The dealer's trump choice now interacts with the constraint (he wants the other players to misjudge), and the base rule is no longer a best reply. Exhaustive enumeration of the 8192 pure rules:

```
n=3 pm1=True: 0 pure fixed point(s) among 8192 rules; time 6.9s
    best-reply iteration from 4874 starting rules ends at: a best-reply cycle through 'own suit iff rank in {}'
    best-reply iteration from 3318 starting rules ends at: a best-reply cycle through 'own suit iff rank in {2,3,4,5,6,7,8,9,10,J,Q,K,A}'
    rules with the smallest expected dealer regret (points per Wizard turn-up):
      mean 0.0652 max 0.9619 dealer EV|W 4.3296  own suit iff rank in {10,J,Q,K,A}
      mean 0.1768 max 2.6074 dealer EV|W 4.2180  own suit iff rank in {9,J,Q,K,A}
      mean 0.2760 max 2.6165 dealer EV|W 4.2067  own suit iff rank in {9,10,Q,K,A}
      mean 0.2855 max 4.2105 dealer EV|W 4.1093  own suit iff rank in {8,J,Q,K,A}
      mean 0.3747 max 2.6165 dealer EV|W 4.1081  own suit iff rank in {9,10,J,K,A}
n=4 pm1=True: 1 pure fixed point(s) among 8192 rules; time 10.5s
    own suit iff rank in {J,Q,K,A}
    best-reply iteration from 1002 starting rules ends at: a best-reply cycle through 'own suit iff rank in {}'
    best-reply iteration from 1015 starting rules ends at: a best-reply cycle through 'own suit iff rank in {8,9,10,J,Q,K,A}'
    best-reply iteration from 2493 starting rules ends at: a best-reply cycle through 'own suit iff rank in {10,J,Q,K,A}'
    best-reply iteration from 1800 starting rules ends at: own suit iff rank in {J,Q,K,A}
    best-reply iteration from 1882 starting rules ends at: a best-reply cycle through 'own suit iff rank in {Q,K,A}'
    rules with the smallest expected dealer regret (points per Wizard turn-up):
      mean 0.0000 max 0.0000 dealer EV|W 4.0005  own suit iff rank in {J,Q,K,A}
      mean 0.1289 max 1.0395 dealer EV|W 3.8715  own suit iff rank in {10,Q,K,A}
      mean 0.1689 max 2.1989 dealer EV|W 3.9344  own suit iff rank in {Q,K,A}
      mean 0.2551 max 2.7227 dealer EV|W 3.7454  own suit iff rank in {10,J,K,A}
      mean 0.2588 max 2.9549 dealer EV|W 3.7417  own suit iff rank in {9,Q,K,A}
n=5 pm1=True: 0 pure fixed point(s) among 8192 rules; time 12.9s
    best-reply iteration from 464 starting rules ends at: a best-reply cycle through 'own suit iff rank in {}'
    best-reply iteration from 1164 starting rules ends at: a best-reply cycle through 'own suit iff rank in {9,10,J,Q,K,A}'
    best-reply iteration from 5437 starting rules ends at: a best-reply cycle through 'own suit iff rank in {10,J,Q,K,A}'
    best-reply iteration from 1127 starting rules ends at: a best-reply cycle through 'own suit iff rank in {K,A}'
    rules with the smallest expected dealer regret (points per Wizard turn-up):
      mean 0.0564 max 0.8324 dealer EV|W 3.3982  own suit iff rank in {J,Q,K,A}
      mean 0.2012 max 2.5543 dealer EV|W 3.4505  own suit iff rank in {Q,K,A}
      mean 0.2077 max 3.0632 dealer EV|W 3.2470  own suit iff rank in {10,Q,K,A}
      mean 0.3095 max 4.5650 dealer EV|W 3.1297  own suit iff rank in {9,Q,K,A}
      mean 0.3422 max 4.6389 dealer EV|W 3.3651  own suit iff rank in {J,K,A}
n=6 pm1=True: 0 pure fixed point(s) among 8192 rules; time 25.1s
    best-reply iteration from 128 starting rules ends at: a best-reply cycle through 'own suit iff rank in {}'
    best-reply iteration from 8064 starting rules ends at: a best-reply cycle through 'own suit iff rank in {9,10,J,Q,K,A}'
    rules with the smallest expected dealer regret (points per Wizard turn-up):
      mean 0.0017 max 0.0246 dealer EV|W 3.0714  own suit iff rank in {Q,K,A}
      mean 0.1723 max 2.5416 dealer EV|W 2.9008  own suit iff rank in {J,K,A}
      mean 0.3335 max 2.5416 dealer EV|W 2.7396  own suit iff rank in {10,K,A}
      mean 0.3474 max 5.1241 dealer EV|W 2.7257  own suit iff rank in {J,Q,A}
      mean 0.3505 max 3.8801 dealer EV|W 2.9663  own suit iff rank in {J,Q,K,A}
```

| n | dealer names own suit iff rank in | status | dealer regret per W turn-up: mean / max over ranks | dealer EV given W turn-up | dealer EV overall (variant) | loss vs base game | for comparison: dealer EV given W if he best-replies while the others keep base-equilibrium beliefs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | {10,J,Q,K,A} | closest pure rule (not an equilibrium) | 0.0652 / 0.9619 | 4.3296 | 3.1044 | 16.2566 | 7.8135 |
| 4 | {J,Q,K,A} | exact pure equilibrium | 0.0000 / 0.0000 | 4.0005 | 2.3860 | 17.2887 | 6.7003 |
| 5 | {J,Q,K,A} | closest pure rule (not an equilibrium) | 0.0564 / 0.8324 | 3.3982 | 2.0785 | 17.6271 | 5.6719 |
| 6 | {Q,K,A} | closest pure rule (not an equilibrium) | 0.0017 / 0.0246 | 3.0714 | 1.9076 | 17.8059 | 4.6754 |

So for n = 4 the variant has a pure equilibrium (own suit iff J or better); for n = 3, 5, 6 it has none, and the table gives the pure rule with the smallest remaining incentive to deviate (the others bid Bayes-consistently against that rule; the dealer's remaining gain from deviating is the regret shown, at most 0.065 points per Wizard turn-up on average, i.e. 0.0043 points per round). A true equilibrium for n = 3, 5, 6 must be mixed (the dealer randomises at a boundary rank and some other player's marginal card is exactly indifferent and randomises too); it was not computed, so for n = 3, 5, 6 the Wizard-turn-up numbers of this table are approximations whose distance from an exact equilibrium value is not bounded rigorously. In these rows the other seats' values also change slightly, because the trump rule differs from the base game (`variant_pm1.csv`).

**Bottom line:** the dealer's expected loss from the always-on plus/minus-one rule in round 1 is 16.88, 17.73, 17.95, 18.05 points (n = 3..6) if he keeps the base trump rule, and 16.26, 17.29, 17.63, 17.81 points with the re-optimised trump rule of the table (an exact equilibrium value for n = 4; an approximation for n = 3, 5, 6, see above). Either way the rule costs the round-1 dealer between 16.26 and 18.05 of his 19.36 to 19.71 points.

### F. Chart data

`chart_n4.csv` (n = 4) and `chart_all_n.csv` (n = 3..6): for every seat and own rank the prior win probability of a trump and of an off-suit card, aggregated over the suited turn-ups (columns `p_win_trump_suited_turnup`, `p_win_offsuit_suited_turnup`), plus the no-trump (Jester turn-up), Wizard turn-up and all-turn-up aggregates. With a suited turn-up the trump probability does not depend on the seat. n = 4:

| own rank | trump (any seat) | off-suit, seat 1 | off-suit, seat 2 | off-suit, seat 3 | off-suit, seat 4 | no trump, seat 1 | no trump, seat 2 | no trump, seat 3 | no trump, seat 4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 0.4000  | 0.1316  | 0.0175  | 0.0018  | 0.0001  | 0.3721  | 0.0266  | 0.0013  | 0.0000  |
| 3 | 0.4268  | 0.1457  | 0.0235  | 0.0072  | 0.0055  | 0.4000  | 0.0372  | 0.0113  | 0.0100  |
| 4 | 0.4548* | 0.1607  | 0.0301  | 0.0133  | 0.0116  | 0.4292* | 0.0488  | 0.0222  | 0.0210  |
| 5 | 0.4839* | 0.1768  | 0.0375  | 0.0201  | 0.0184  | 0.4599* | 0.0613  | 0.0341  | 0.0329  |
| 6 | 0.5143* | 0.1939  | 0.0456  | 0.0277  | 0.0260  | 0.4920* | 0.0749  | 0.0471  | 0.0458  |
| 7 | 0.5459* | 0.2121  | 0.0545  | 0.0360  | 0.0343  | 0.5255* | 0.0894  | 0.0610  | 0.0597  |
| 8 | 0.5788* | 0.2314  | 0.0643  | 0.0452  | 0.0435  | 0.5605* | 0.1051  | 0.0760  | 0.0748  |
| 9 | 0.6130* | 0.2518  | 0.0749  | 0.0552  | 0.0535  | 0.5971* | 0.1219  | 0.0922  | 0.0909  |
| 10 | 0.6484* | 0.2734  | 0.0863  | 0.0661  | 0.0644  | 0.6352* | 0.1397  | 0.1094  | 0.1081  |
| J | 0.6852* | 0.2962  | 0.0987  | 0.0779  | 0.0763  | 0.6749* | 0.1588  | 0.1278  | 0.1266  |
| Q | 0.7234* | 0.3202  | 0.1121  | 0.0907  | 0.0890  | 0.7162* | 0.1791  | 0.1475  | 0.1462  |
| K | 0.7629* | 0.3455  | 0.1264  | 0.1045  | 0.1028  | 0.7592* | 0.2005  | 0.1683  | 0.1671  |
| A | 0.8039* | 0.3721  | 0.1417  | 0.1193  | 0.1176  | 0.8039* | 0.2233  | 0.1904  | 0.1892  |

The horizontal reference line for the chart is 3/7 = 0.4286 (bid 1 above it). Aggregation over the 12 (trump) or 13 (off-suit) equally likely ranks of the turned-up card.

## 5. Files and reproduction

One-line command (`QUICK=1 bash run_all.sh` skips the exhaustive rule enumeration, the brute force for n >= 4 and the reduced decks, and takes about three minutes; the full run is dominated by the brute-force steps):

    bash r1exact/run_all.sh

Stage timings of the full run (seconds, one core shared with other jobs, from `out/timing.log`): build = 1, primitive_test = 21, enumerate_rules = 110, solve = 3, brute_n3 = 1, brute_n4 = 88, brute_n5 = 337, reduced_decks = 285, monte_carlo = 60, dealer_values_mc = 23, shared_test_engine = 5.

| file | content |
| --- | --- |
| `REPORT.md` | this report (generated by `make_outputs.py`) |
| `prior_winprob.csv`, `prior_winprob_aggregated.csv` | A: exact prior win probabilities, per turn-up and aggregated |
| `equilibrium_n3.json` .. `equilibrium_n6.json`, `equilibrium_thresholds.csv` | B: complete equilibrium (every turn-up, seat, history, card class, exact q), dealer's trump rule and its values |
| `dealer_trump_rule.csv` | dealer's values of naming his own / another suit, with and without listening |
| `seat_values.csv`, `bid_sum_distribution.csv`, `joint_history_winner.csv` | C: seat EVs, P(bid 1), P(hit), P(win) per policy and turn-up type; bid-sum law; joint law of (bid history, winner) |
| `variant_pm1.csv` | E: plus/minus-one variant |
| `chart_n4.csv`, `chart_all_n.csv` | F: chart data |
| `wizcount.c`, `wizcore.py`, `r1lib.py`, `r1solve.py`, `enum_rules.py`, `make_outputs.py` | exact solver and report generator |
| `brute.c`, `validate_brute.py`, `validate_brute5.py`, `validate_reduced.py`, `mc.c`, `validate_mc.py`, `validate_engine.py`, `test_primitive.py` | validation |
| `out/` | raw results (`results_n*.json`), Monte Carlo policy files, logs of every validation step |

## 6. Caveats and open points

1. **Equilibrium selection in the trump-naming stage.** The reported rule is the unique fixed point among pure rules *within the class prescribed by the brief* (other players' strategies symmetric in the suits, uniform randomisation among payoff-equivalent suits). Equilibria in which the dealer's choice among equivalent suits carries a conventional meaning, or mixed equilibria, were not searched for. With a suited or Jester turn-up (56/60 of the deals) the equilibrium is unique outright, because no tie occurs.
2. **Plus/minus-one variant with a Wizard turned up**: no pure equilibrium for n = 3, 5, 6; the mixed equilibrium was not computed (section E gives the closest pure rule and the size of the gap). This affects 1/15 of the deals of that variant only.
3. **Definition of the no-inference benchmark.** NI keeps the equilibrium trump rule, so with a Wizard turned up the NI dealer makes a mid-rank card trump and then bids on the prior, which is poor; NI* (rule optimal for a non-listener) is the fairer benchmark for the dealer's Wizard-turn-up deals. Both are in the tables; with a suited turn-up they coincide.
4. **Objective.** Everything here maximises the expected round score. For the match objective (probability of the highest total) the dealer's indifference among suits and the players' indifference to others' scores would no longer hold.
5. **n = 6 on the full deck** cannot be brute-forced (32,441,381,280 ordered deals per configuration); it is covered by the reduced-deck brute force, the identical code path as n = 3, 4, 5, and Monte Carlo.
6. Probabilities of histories and all values with a Wizard turned up depend on the brief's uniform tie-breaking convention for the dealer holding a Wizard or Jester (1/4 per suit) and for the choice among the three other suits (1/3 each).

