# The game theory of Wizard: full-deck simulation report

All numbers are produced by the code in this directory (`run_all.sh`, `analyze.py`, `make_report.py`); "ppr" = points per round, "±" = 95% confidence half-width, n = 4 players unless stated.

## Summary (12 lines)

1. **Engine and players.** `wizsim` (C, rules from `shared/wizard.h`) plays a 4-player H1 game in 0.23 ms; players RAND, H0, H1 (calibrated heuristic), MC (uniform determinization, as specified) and MCI (the same search with bid-informed world sampling). All self-tests pass; round-1 win probabilities match `shared/test_engine`.
2. **Strength ordering, demonstrated** (ppr relative to the field's own player in the same seats on the same deals): RAND vs 3 H0 -28.34 ± 0.15; H0 vs 3 H1 -19.17 ± 0.12; H1 vs 3 H0 +18.60 ± 0.13 (wins 93.0% of games); MCI vs 3 H1: K=5 +0.18 ± 0.43, K=10 +2.09 ± 0.31, K=20 +3.59 ± 0.50, K=40 +4.70 ± 0.94 (wins 29.4% / 35.4% / 43.0% / 49.8%; chance 25%).
3. **MC as specified does not beat H1 in own score**: uniform-world MC with K=10 is +0.15 ± 0.44 ppr against H1 in the same seat (it still out-scores its table opponents by +0.93 ± 0.41 and wins 29.1%). Main cause: worlds dealt uniformly ignore what the bids reveal about the hands. Weighting worlds by the bids (MCI) adds +1.82 ± 0.43 ppr on the same deals.
4. **Search helps the card play, not the bidding; and it is model-bound.** MC play with H1's bid gains +1.93 ± 0.35, MC bidding with H1's play +0.12 ± 0.27. Against three naive H0 players MCI:10 scores 16.4 ppr, *less* than H1's 22.6, because its worlds assume H1-like opponents: the ordering H1 < MCI holds in an H1-like field only.
5. **Card values (E1, H1 self-play; P(card wins its trick) for hand sizes 1-3 / 4-7 / 8-11 / 12-15):** Wizard 0.94/0.97/0.97/0.96; trump A 0.86/0.85/0.85/0.86; trump K 0.81/0.80/0.78/0.77; trump 7 0.54/0.45/0.30/0.26; trump 2 0.27/0.16/0.15/0.11; side A 0.21/0.40/0.58/0.64; side K 0.17/0.28/0.38/0.45; side Q 0.15/0.19/0.22/0.28. Suit length matters: a side Ace is worth more in a short suit, a small trump more in a long trump suit (section E1).
6. **Bid rule (E3).** Inside H1, replacing the expected-score-maximizing bid by the rounded mean costs 0.142 ± 0.025 ppr; the median (-0.029 ± 0.028) and the mode (-0.020 ± 0.036) are statistically indistinguishable from it for a single deviator; the rules disagree on 6.2% / 7.2% / 14.9% of hands, and the expected-score bid is never below the median or the mode.
7. **Skill components.** In a field of three H1, H0's bidding with H1's play costs 5.5 ppr and H1's bidding with H0's play costs 9.1 ppr (both together 19.2): steering the play is worth more than the bid itself.
8. **Position (E4).** Bidding last (dealer) is an advantage, leading is not: H1 self-play scores by seat 1..4 are 20.74 / 21.19 / 21.89 / 23.37 ppr (±0.04); MCI:10 self-play 20.2 / 20.9 / 21.7 / 23.2 (±0.5). In rounds 1-3 the leader scores 14.0 against 17.6 for the dealer.
9. **Bid sums (E5, H1 self-play).** The table is underbid in 33.2%, even in 41.3% and overbid in 25.5% of rounds; hit rates 64.5% / 72.7% / 61.0%; all four hit in 20.2% of rounds (48.9% of even rounds).
10. **Skill versus luck (E6).** Among four equal H1 players the final score has SD 100 points (mean 327); the winner's margin averages 73 (SD 59, median 60). MCI:10 out-scores an H1 opponent by 36 points per game (SD of the difference 144): it wins 35.4% of single games and has the highest total after 10 / 20 / 50 / 100 games with probability 59% / 71% / 90% / 98%. A "master" beats beginners almost always (H1 vs 3 H0: 93.0%) but not competent players in a single game.
11. **Human rule (E7).** Expected tricks = sum of card values from a 4-band table plus three adjustments (lead, earlier bids, long trumps), bid = rounded sum. It agrees with the MC bid on 65.5% of hands (within one trick on 97.9%; H1's table: 64.6%); with identical (H1) card play it loses 0.11 ± 0.06 ppr to H1's bid and 0.20 ± 0.28 ppr to the MC bid.
12. **Variant (E8) and data (E9).** If the dealer may never make the bids sum to r, the dealer loses 4.2 ppr and the others 0.8 to 1.0 ppr (H1 self-play). The joint (bid, tricks) distribution and all per-round scores of MCI:10 self-play are in `bid_tricks_joint.csv` and `mc_selfplay_rounds.csv`; `wizsim play` runs any mix of players with a seed and a pluggable score-aware bidder (`hook.h`).

## 1. Setting and conventions

* Deck, seats, trump, bidding, play and scoring exactly as in `shared/RULES.md`; legal moves, trick winners and scores are computed by `shared/wizard.h` (`wiz_legal`, `wiz_trick_play`, `wiz_trick_winner`, `wiz_score`). A game is 60/n rounds with hand sizes 1..60/n; the deal passes to the left; seat 1 bids and leads first, seat n is the dealer. Standard rules (no restriction on the bid sum) unless stated.
* **Turned-up Wizard (convention):** the dealer names his longest suit (ties: larger rank sum, then lower suit index; a random suit if he holds no suited card). The same rule is used for every player type, so naming trump is not a strategic choice in these experiments.
* **Objective:** every player here maximizes the expected *round* score; the score state of the game is ignored (the bidder hook of section 5 exists so that match-level bidders can be tested).
* **Duplicate designs and the two contrasts.** A tournament "X vs 3 Y" plays, for every deal set (15 rounds, fixed decks and dealer rotation), one table with X in a fixed physical seat and a second table with Y in every seat. "Δ same seat" = X's score minus the score Y obtained in the same seat, with the same cards and the same opponents (paired); "X − table" = X minus the mean of its three opponents at the same table (this is what decides who wins). The first dealer rotates with the deal index, so X bids in every position equally often. Confidence intervals use the deal set (one game) as the independent unit.
* "Hit rate" = share of rounds in which a player makes exactly his bid; "win share" = share of games won, ties split.

## 2. Players

**RAND.** Bid uniform on {0,...,r}; a uniformly random legal card.

**H0, "naive counter".** Bid = number of Wizards + number of Aces (trump or side suit) + 1 for the trump King, capped at r. Card order: Jester < non-trump cards by rank < trumps by rank < Wizard. While tricks won < bid: take the strongest legal card and play it if it would be winning the trick at that moment (always when leading), otherwise play the lowest legal card. Once the bid is reached: always the lowest legal card. No card counting.

**H1, "calibrated heuristic".** Four tables, all estimated from H1 self-play (`wizsim calib`), separately for each n.

*Bidding.* Each card gets p = B[r][seat][class][L]: class is one of 41 (Wizard, Jester, trump 2..A, side suit 2..A, 2..A in a round without trump), L is the number of cards held in that card's suit (1, 2, 3, 4-5, 6+; for a trump this is the trump length). B is the self-play frequency with which such a card wins the trick it is played in (25 pseudo-observations towards the (r, class) average). The mean m = sum of p is shifted, for seats 2..n, by D[r][seat][d], the average self-play residual (tricks − m) given d = (sum of earlier bids) − r·(seats before)/n, rounded and clamped to −3..+3; the card probabilities are rescaled proportionally to the shifted mean (kept between m/4 and r; single probabilities capped at 0.995). The trick distribution p_k is the Poisson-binomial of these probabilities and the bid maximizes EV(b) = (20+10b)p_b − 10·Σ_k|k−b|p_k (ties: the lower bid). Variants `H1mean`, `H1median`, `H1mode` replace only this last step.

*Play* is a one-step lookahead on an independent-card model, target seeking by construction. Let need = bid − tricks won.
1. For every card in hand: threat λ = (number of unseen higher cards of its suit, plus unseen Wizards for trump and side-suit cards) × f, where f = (cards held by the other players)/(unseen cards) is the chance that an unseen card is in a hand rather than in the undealt stock. Context: type (Wizard / trump / side suit / suit card in a no-trump round), cards in hand (1, 2, 3, 4-5, 6-8, 9+) and one auxiliary feature (trump: void in a side suit that still has unseen cards; side suit: ruff risk from the expected number of unseen cards of the suit per opponent, ≥2 / 0.75-2 / <0.75, or no unseen trump; no trump: number of own higher cards of the suit, and the expected number of live Wizards 0 / ≤0.6 / ≤1.6 / more). Unseen = not in the own hand, not played, not the turned-up card: this is the card counting.
2. Two calibrated tables give, for that context, σ⁺ = the frequency with which such a card eventually wins a trick when it is among the player's `need` strongest cards, and σ⁻ = the same when it is not (rows are made monotone in λ by isotonic regression and interpolated linearly in λ).
3. For a legal card c, q(c) = probability that it wins the current trick: 0 if it does not beat the current winner, 1 for the first Wizard or when playing last, otherwise the product over the players still to act of (1 − ω·b), with b = hypergeometric probability that the player holds a card that beats c and is allowed to play it (a Wizard; a higher card of c's suit; a trump when void in the led suit; voids already revealed are used), and ω = calibrated probability that a player who can beat the current winner does so, by (needs tricks or not, plays last or not, cards in hand). For n = 4, ω ranges from 0.12 (bid already reached, last to play, 5+ cards) to 0.85 (needs tricks, 2 cards) and is 1 with a single card.
4. Value(c) = q·G(need−1) + (1−q)·G(need), where G(k) is the expected round score when k more tricks are needed with the remaining cards: the k strongest remaining cards win independently with probability σ⁺, the others with σ⁻, so the number of further tricks Y is Poisson-binomial and G(k) = (20+10·bid)·P(Y=k) − 10·E|Y−k| (for k<0: −10(|k|+E[Y]); for k larger than the number of remaining cards: −10(k − Σσ⁺)). H1 plays the card with the highest value (ties: the weaker card).

This yields the usual rules of thumb without coding them: with the bid reached it sheds the most dangerous card that stays under the current winner and, if forced to win, wins with its highest card; when short it wins with the cheapest card that is likely to hold if it will need its high cards later, and with the highest winning card when exactly one more trick is needed (test T7).

*Calibration (n = 4).* Start from hand-set priors, play H1 against itself, replace all tables by the smoothed frequencies, repeat. Scores are averages over the 15 hand sizes of the pass that used the tables of the previous iteration:

| iteration | self_play_rounds | mean_score_per_round | hit_rate | mean_bid_sum_minus_r | mean_abs_change_of_bid_table |
|---|---|---|---|---|---|
| 1 | 460000 | 17.82 | 0.610 | -0.401 | 0.0674 |
| 2 | 460000 | 20.08 | 0.631 | +0.248 | 0.0329 |
| 3 | 460000 | 20.98 | 0.651 | +0.086 | 0.0123 |
| 4 | 460000 | 21.56 | 0.664 | +0.006 | 0.0092 |
| 5 | 460000 | 21.70 | 0.667 | -0.024 | 0.0085 |
| 6 | 1840000 | 21.81 | 0.670 | -0.050 | 0.0070 |

Four further iterations from the final table moved the score only between 21.72 and 21.79 (`logs/calib_n3_stability_transcript.txt`); the final table gives 21.80 ± 0.02 ppr and a hit rate of 67.0% in 100000 independent self-play games. n = 5 and n = 6 converged in the same way (`logs/calib_n5.log`, `logs/calib_n6.log`). **n = 3 did not:** undamped iterations cycled between about 22.9 and 25.4 ppr; a damped update (each table moves 40% of the way) settled at 24.5 ppr and that table is used (see limitations).

**MC:K, determinized Monte Carlo as specified.** *Play:* legal cards are grouped into classes of equivalent cards (all Wizards; all Jesters; cards of one suit with no live card between them); with one class the card is played at once. K worlds are sampled: the unseen cards are dealt uniformly at random to the other hands, respecting the public hand sizes and every void revealed by a failure to follow suit (rejection sampling, up to 16 tries; then a sequential constrained deal mixed by 6N random constraint-preserving swaps). Each candidate is played in each of the same K worlds and the round is finished with H1 for all seats (the real bids are used); the card with the best mean own round score is chosen (ties: H1's card). *Bidding:* K_b = 4K worlds; candidates are H1's bid ± 1, the window is widened while the best bid lies on its edge (at most ± 3); in each world the later seats bid with H1 and everybody plays H1.

**MCI:K, bid-informed Monte Carlo** (the strongest player here). Identical to MC except for the sampling: 8K uniform worlds (at most 4096) are drawn as above, each is weighted by Π_j exp(−(bid_j − m_j)²/(2·0.6²)) over the other seats j that have bid, where m_j is H1's (shifted) expected number of tricks for the hand j would have held at the bidding (the sampled cards plus the cards j has played), and K worlds are resampled in proportion to the weights (systematic resampling). Only public information enters: the bids and the played cards.

**Hybrids** for decompositions: `H0bid` (H0 bid, H1 play), `H0play` (H1 bid, H0 play), `MCIbid:Kb` (MCI bid, H1 play), `MCIplay:K` (H1 bid, MCI play), `HUM` (human rule of E7 for the bid, H1 play), `HOOK` (section 5).

**Opt-in sampler fixes** (added December 21, 2026; no result in this report uses them). The world sampler of MC and MCI does not condition on the suit the dealer named after a Wizard turn-up, and when its fallback finds no consistent deal it ignores known voids (section 3). `MCIC:K` (both fixes), `MCIT:K` (named trump only), `MCIV:K` (exact constrained deal for known voids only) and `MCC:K` (MC with both fixes) take the arguments of `MCI` and `MC`. The default players are unchanged: their games are byte-identical to the committed files. Tests and a paired ablation are in `ext/sampler/`.

Not implemented: MC+ (exact max^n search of the last tricks), for lack of budget.

## 3. Validation

`wizsim test` (log: `logs/test_full.log`) and `run_all.sh tests`:

* **Rules.** `wiz_score` equals the rule text for all 441 (bid, tricks) pairs. The fast test "does this card beat the current winner" agrees with `wiz_trick_winner` in 4501536 comparisons on random partial tricks (0 mismatches).
* **Engine invariants** on 17100 random rounds (n = 3..6, every hand size): deal sizes and disjointness, the turned-up card is not dealt, every played card is legal (`wiz_legal`), no card is played twice, hand sizes and the played-card mask are consistent, a seat flagged void never holds that suit, trick counts sum to r. The driver re-checks legality, the bid range, the variant rule, "trick counts sum to r" and empty hands in every round of every experiment and aborts on failure; no experiment aborted.
* **Round 1 against the shared engine.** round-1 win probabilities, wizsim vs shared/test_engine (2,000,000 deals each, independent RNGs): 144 cells, max abs difference 0.0154, max |z| = 2.64 at ((6, 2), 'ntA', 0.1829, 0.1983) (the maximum of 144 standard normal deviates is typically about 2.7).
* **World sampler.** Without void information each unseen card is in each opponent hand with the right frequency (max |z| over 162 cells = 3.89). In 1278800 worlds sampled at random decision points there were 0 violations of hand sizes, disjointness or known voids. Against exact conditional sampling the card-in-hand frequencies differ by at most 0.0158 (noise level about 0.012).
  Six further seeds (`logs/sampler_uniformity_seeds.log`): max |z| between 2.34 and 3.39; maximum deviation from exact sampling between 0.0135 and 0.0164 in five of them and 0.167 in the sixth, caused by a single state out of 60 (n=5 r=12, 11 unseen cards for 11 hand slots, 4 known voids, fallback used in 55.6% of its worlds, voids ignored in 4435). Without undealt cards and with several voids the sequential fallback often finds no consistent deal and then ignores the voids; this is the weak spot of the sampler (see limitations).
* **No hidden-information leak.** Player functions receive only (public state, seat, own hand, private RNG); the struct with all hands is visible to the driver alone, and a Monte Carlo player builds its worlds from the public state. As an empirical check, the overlap between the opponent hands in sampled worlds and the true hands equals the chance level: ratio 0.999 over 279888 hand samples (a leak would give about 4). MCI uses the public bids and the cards each seat has played, nothing else.
* **Determinism.** Identical seeds give identical logs (`logs/determinism.log`). The 3000-game tournament MCI:10 vs 3 H1 was (unintentionally) executed twice and reproduced all 26 summary numbers exactly.
* **Mixed tables** (H0, H1, H1mean, MC, MCbid, MCI, RAND, HOOK; n = 3..6; with and without the variant rule): 696 rounds with all assertions on.
* **Sampler in the experiments.** In MCI:10 vs 3 H1, 37.0% of the 33220400 sampled worlds had void constraints; rejection sampling gave up in 12.3% of those (sequential deal + swaps instead) and in 1876 worlds no consistent deal was found and the voids were ignored.

## 4. Experiments

### E1. Card values (n = 4)

Probability that a card wins the trick it is played in, by card class and hand-size band (each hand size in a band counts equally). H1 self-play: 100000 games (= 100000 rounds per hand size); MCI:10 self-play: 800 games. Confidence half-widths (binomial, cards treated as independent): H1 at most 0.006 for trump-round classes; MCI:10 as shown. "side" = a suit card that is not trump in a round with a trump suit; rounds without trump are listed separately (r = 15 always, other rounds when a Jester is turned up).

| card | H1 1-3 | H1 4-7 | H1 8-11 | H1 12-15 | MCI:10 1-3 | MCI:10 4-7 | MCI:10 8-11 | MCI:10 12-15 |
|---|---|---|---|---|---|---|---|---|
| Wizard | 0.942 | 0.975 | 0.969 | 0.960 | 0.950 ± 0.016 | 0.978 ± 0.004 | 0.956 ± 0.004 | 0.938 ± 0.004 |
| Jester | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 |
| trump A | 0.856 | 0.850 | 0.853 | 0.861 | 0.888 ± 0.039 | 0.868 ± 0.021 | 0.825 ± 0.017 | 0.838 ± 0.017 |
| trump K | 0.809 | 0.795 | 0.778 | 0.771 | 0.790 ± 0.051 | 0.783 ± 0.025 | 0.739 ± 0.021 | 0.726 ± 0.020 |
| trump Q | 0.754 | 0.748 | 0.710 | 0.680 | 0.746 ± 0.060 | 0.738 ± 0.027 | 0.652 ± 0.022 | 0.607 ± 0.022 |
| trump J | 0.710 | 0.698 | 0.637 | 0.581 | 0.738 ± 0.063 | 0.660 ± 0.029 | 0.588 ± 0.023 | 0.538 ± 0.023 |
| trump 10 | 0.667 | 0.654 | 0.554 | 0.478 | 0.676 ± 0.057 | 0.620 ± 0.029 | 0.487 ± 0.023 | 0.479 ± 0.023 |
| trump 9 | 0.626 | 0.596 | 0.466 | 0.384 | 0.666 ± 0.061 | 0.562 ± 0.030 | 0.452 ± 0.023 | 0.399 ± 0.022 |
| trump 8 | 0.593 | 0.526 | 0.379 | 0.310 | 0.579 ± 0.062 | 0.488 ± 0.031 | 0.410 ± 0.023 | 0.334 ± 0.022 |
| trump 7 | 0.542 | 0.447 | 0.305 | 0.256 | 0.568 ± 0.061 | 0.405 ± 0.030 | 0.326 ± 0.022 | 0.315 ± 0.021 |
| trump 6 | 0.469 | 0.348 | 0.252 | 0.215 | 0.512 ± 0.066 | 0.374 ± 0.029 | 0.306 ± 0.021 | 0.272 ± 0.020 |
| trump 5 | 0.416 | 0.266 | 0.215 | 0.186 | 0.419 ± 0.064 | 0.336 ± 0.029 | 0.261 ± 0.021 | 0.250 ± 0.020 |
| trump 4 | 0.341 | 0.209 | 0.190 | 0.161 | 0.443 ± 0.064 | 0.290 ± 0.029 | 0.261 ± 0.021 | 0.198 ± 0.018 |
| trump 3 | 0.306 | 0.178 | 0.171 | 0.137 | 0.391 ± 0.058 | 0.267 ± 0.028 | 0.222 ± 0.019 | 0.196 ± 0.018 |
| trump 2 | 0.273 | 0.157 | 0.151 | 0.114 | 0.297 ± 0.057 | 0.217 ± 0.025 | 0.190 ± 0.018 | 0.127 ± 0.015 |
| side A | 0.207 | 0.401 | 0.583 | 0.636 | 0.191 ± 0.028 | 0.346 ± 0.016 | 0.489 ± 0.013 | 0.550 ± 0.013 |
| side K | 0.173 | 0.275 | 0.379 | 0.450 | 0.158 ± 0.025 | 0.257 ± 0.015 | 0.360 ± 0.012 | 0.422 ± 0.013 |
| side Q | 0.153 | 0.195 | 0.224 | 0.276 | 0.138 ± 0.024 | 0.193 ± 0.014 | 0.262 ± 0.011 | 0.290 ± 0.012 |
| side J | 0.137 | 0.152 | 0.152 | 0.181 | 0.136 ± 0.025 | 0.156 ± 0.012 | 0.193 ± 0.010 | 0.225 ± 0.011 |
| side 10 | 0.122 | 0.124 | 0.119 | 0.132 | 0.120 ± 0.022 | 0.132 ± 0.012 | 0.149 ± 0.009 | 0.160 ± 0.009 |
| side 9 | 0.108 | 0.104 | 0.099 | 0.101 | 0.093 ± 0.020 | 0.108 ± 0.011 | 0.119 ± 0.008 | 0.119 ± 0.008 |
| side 8 | 0.097 | 0.088 | 0.083 | 0.080 | 0.110 ± 0.024 | 0.091 ± 0.010 | 0.093 ± 0.008 | 0.092 ± 0.007 |
| side 7 | 0.083 | 0.075 | 0.069 | 0.065 | 0.086 ± 0.021 | 0.071 ± 0.009 | 0.066 ± 0.006 | 0.062 ± 0.006 |
| side 6 | 0.071 | 0.062 | 0.058 | 0.051 | 0.079 ± 0.019 | 0.063 ± 0.009 | 0.056 ± 0.006 | 0.044 ± 0.005 |
| side 5 | 0.060 | 0.050 | 0.046 | 0.040 | 0.085 ± 0.021 | 0.051 ± 0.008 | 0.041 ± 0.005 | 0.037 ± 0.005 |
| side 4 | 0.049 | 0.040 | 0.035 | 0.031 | 0.044 ± 0.015 | 0.040 ± 0.007 | 0.032 ± 0.005 | 0.024 ± 0.004 |
| side 3 | 0.040 | 0.030 | 0.025 | 0.021 | 0.036 ± 0.013 | 0.029 ± 0.006 | 0.025 ± 0.004 | 0.018 ± 0.003 |
| side 2 | 0.032 | 0.021 | 0.016 | 0.013 | 0.037 ± 0.014 | 0.020 ± 0.005 | 0.014 ± 0.003 | 0.010 ± 0.003 |

Rounds without trump (H1 self-play; ± as shown for the Ace, other ranks similar):

| card | 1-3 | 4-7 | 8-11 | 12-15 |
|---|---|---|---|---|
| no-trump A | 0.435 ± 0.010 | 0.678 ± 0.005 | 0.724 ± 0.003 | 0.786 ± 0.002 |
| no-trump K | 0.350 | 0.502 | 0.567 | 0.594 |
| no-trump Q | 0.316 | 0.332 | 0.383 | 0.388 |
| no-trump J | 0.295 | 0.246 | 0.254 | 0.246 |
| no-trump 10 | 0.266 | 0.191 | 0.183 | 0.174 |
| no-trump 9 | 0.226 | 0.159 | 0.141 | 0.135 |
| no-trump 8 | 0.178 | 0.135 | 0.114 | 0.108 |
| no-trump 7 | 0.161 | 0.117 | 0.091 | 0.086 |
| no-trump 6 | 0.134 | 0.099 | 0.076 | 0.070 |
| no-trump 5 | 0.124 | 0.081 | 0.061 | 0.055 |
| no-trump 4 | 0.104 | 0.068 | 0.049 | 0.041 |
| no-trump 3 | 0.095 | 0.054 | 0.038 | 0.029 |
| no-trump 2 | 0.085 | 0.042 | 0.026 | 0.018 |

By hand size (H1 self-play, selected cards; the full table for every class and both players is `card_values_n4.csv`):

| r | Wizard | trump A | trump K | trump Q | trump J | trump 10 | trump 7 | trump 4 | trump 2 | side A | side K | side Q | side J | side 10 | side 7 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.93 | 0.80 | 0.77 | 0.72 | 0.67 | 0.64 | 0.53 | 0.45 | 0.39 | 0.18 | 0.16 | 0.14 | 0.13 | 0.11 | 0.08 |
| 2 | 0.94 | 0.89 | 0.83 | 0.77 | 0.71 | 0.67 | 0.52 | 0.31 | 0.25 | 0.21 | 0.17 | 0.15 | 0.14 | 0.13 | 0.09 |
| 3 | 0.96 | 0.88 | 0.82 | 0.78 | 0.74 | 0.69 | 0.57 | 0.27 | 0.19 | 0.23 | 0.18 | 0.16 | 0.14 | 0.13 | 0.08 |
| 4 | 0.97 | 0.86 | 0.81 | 0.77 | 0.72 | 0.69 | 0.54 | 0.23 | 0.16 | 0.28 | 0.23 | 0.19 | 0.15 | 0.13 | 0.08 |
| 5 | 0.97 | 0.84 | 0.80 | 0.75 | 0.70 | 0.67 | 0.47 | 0.20 | 0.15 | 0.38 | 0.27 | 0.20 | 0.16 | 0.13 | 0.08 |
| 6 | 0.98 | 0.85 | 0.79 | 0.74 | 0.69 | 0.65 | 0.43 | 0.21 | 0.17 | 0.44 | 0.28 | 0.19 | 0.15 | 0.12 | 0.07 |
| 7 | 0.98 | 0.85 | 0.79 | 0.74 | 0.68 | 0.61 | 0.36 | 0.19 | 0.15 | 0.50 | 0.32 | 0.21 | 0.15 | 0.12 | 0.07 |
| 8 | 0.98 | 0.85 | 0.78 | 0.72 | 0.66 | 0.59 | 0.33 | 0.19 | 0.15 | 0.55 | 0.35 | 0.21 | 0.14 | 0.12 | 0.07 |
| 9 | 0.98 | 0.85 | 0.78 | 0.72 | 0.65 | 0.57 | 0.31 | 0.20 | 0.16 | 0.58 | 0.36 | 0.21 | 0.15 | 0.12 | 0.07 |
| 10 | 0.97 | 0.86 | 0.78 | 0.71 | 0.63 | 0.54 | 0.30 | 0.19 | 0.15 | 0.59 | 0.39 | 0.23 | 0.16 | 0.12 | 0.07 |
| 11 | 0.95 | 0.85 | 0.77 | 0.69 | 0.61 | 0.52 | 0.28 | 0.18 | 0.14 | 0.61 | 0.42 | 0.25 | 0.16 | 0.12 | 0.07 |
| 12 | 0.95 | 0.86 | 0.77 | 0.69 | 0.59 | 0.50 | 0.27 | 0.17 | 0.13 | 0.63 | 0.44 | 0.26 | 0.17 | 0.13 | 0.07 |
| 13 | 0.96 | 0.86 | 0.77 | 0.68 | 0.58 | 0.48 | 0.25 | 0.16 | 0.12 | 0.64 | 0.45 | 0.28 | 0.18 | 0.13 | 0.06 |
| 14 | 0.95 | 0.87 | 0.77 | 0.67 | 0.57 | 0.46 | 0.24 | 0.15 | 0.10 | 0.64 | 0.46 | 0.29 | 0.19 | 0.14 | 0.06 |

Does shortness matter? Yes, strongly. Value by the number of cards held in the card's own suit (H1 self-play, `card_values_n4_by_length.csv`):

| card | hand size | 1 in suit | 2 in suit | 3 in suit | 4-5 in suit | 6+ in suit |
|---|---|---|---|---|---|---|
| side A | 4-7 | 0.51 | 0.41 | 0.32 | 0.24 | 0.23 |
| side A | 8-11 | 0.73 | 0.65 | 0.57 | 0.46 | 0.33 |
| side A | 12-15 | 0.80 | 0.76 | 0.68 | 0.57 | 0.40 |
| side K | 4-7 | 0.34 | 0.28 | 0.22 | 0.15 | 0.19 |
| side K | 8-11 | 0.42 | 0.43 | 0.38 | 0.31 | 0.20 |
| side K | 12-15 | 0.44 | 0.49 | 0.48 | 0.43 | 0.30 |
| side Q | 4-7 | 0.24 | 0.20 | 0.15 | 0.10 | 0.08 |
| side Q | 8-11 | 0.23 | 0.25 | 0.23 | 0.19 | 0.14 |
| side Q | 12-15 | 0.22 | 0.28 | 0.30 | 0.28 | 0.20 |
| trump 10 | 4-7 | 0.58 | 0.67 | 0.71 | 0.75 | 0.71 |
| trump 10 | 8-11 | 0.37 | 0.48 | 0.60 | 0.70 | 0.76 |
| trump 10 | 12-15 | 0.23 | 0.32 | 0.44 | 0.61 | 0.72 |
| trump 7 | 4-7 | 0.34 | 0.46 | 0.53 | 0.57 | 0.62 |
| trump 7 | 8-11 | 0.12 | 0.22 | 0.34 | 0.49 | 0.59 |
| trump 7 | 12-15 | 0.06 | 0.11 | 0.20 | 0.38 | 0.57 |
| trump 2 | 4-7 | 0.10 | 0.14 | 0.24 | 0.37 | 0.41 |
| trump 2 | 8-11 | 0.05 | 0.10 | 0.16 | 0.28 | 0.41 |
| trump 2 | 12-15 | 0.02 | 0.04 | 0.08 | 0.16 | 0.36 |
| no-trump A | 4-7 | 0.76 | 0.68 | 0.58 | 0.49 | 0.38 |
| no-trump A | 8-11 | 0.81 | 0.78 | 0.72 | 0.62 | 0.43 |
| no-trump A | 12-15 | 0.87 | 0.88 | 0.86 | 0.78 | 0.62 |

A singleton side Ace wins 0.73 of the time in rounds 8-11 but only 0.33 as part of a 6+ card suit (the others are void and ruff); the trump 2 goes from 0.05 as the only trump to 0.41 in a 6+ card trump suit. Position matters mainly in the shortest rounds, where a side-suit card can win only if its own suit is led: in rounds 1-3 a side Ace wins 0.33 in seat 1 and 0.17 in seat 3, a Wizard 0.99 in seat 1 and 0.90 in seat 4 (`card_values_n4_by_seat.csv`).

The values depend on the players: under MCI:10 self-play high side cards win less often and small trumps more often than under H1 (for example side A in rounds 12-15: 0.55 against 0.64). They are frequencies under target-seeking play, not the probability of winning if one tries.

### E2. Tournaments (n = 4, full games of 15 rounds)

| focal vs field | games | focal ppr | field ppr | Δ same seat | focal − table | hit focal / field | win share | points per game |
|---|---|---|---|---|---|---|---|---|
| RAND vs 3 H0 | 20000 | -24.31 | 2.68 | -28.34 ± 0.15 | -26.98 ± 0.12 | 0.158 / 0.421 | 0.000 ± 0.000 | -365 |
| RAND vs 3 H1 | 20000 | -20.98 | 20.17 | -42.80 ± 0.14 | -41.15 ± 0.12 | 0.170 / 0.659 | 0.000 ± 0.000 | -315 |
| H0 vs 3 H1 | 20000 | 2.65 | 22.30 | -19.17 ± 0.12 | -19.66 ± 0.10 | 0.410 / 0.667 | 0.001 ± 0.000 | 40 |
| H1 vs 3 H0 | 20000 | 22.63 | 3.89 | +18.60 ± 0.13 | +18.74 ± 0.11 | 0.654 / 0.439 | 0.930 ± 0.004 | 339 |
| MC:10 vs 3 H1 | 1500 | 22.48 | 21.56 | +0.15 ± 0.44 | +0.93 ± 0.41 | 0.679 / 0.667 | 0.291 ± 0.023 | 337 |
| MCI:5 vs 3 H1 | 1500 | 22.51 | 21.67 | +0.18 ± 0.43 | +0.84 ± 0.41 | 0.685 / 0.669 | 0.294 ± 0.023 | 338 |
| MCI:10 vs 3 H1 | 3000 | 24.23 | 21.87 | +2.09 ± 0.31 | +2.37 ± 0.28 | 0.714 / 0.672 | 0.354 ± 0.017 | 363 |
| MCI:20 vs 3 H1 | 1000 | 25.99 | 21.62 | +3.59 ± 0.50 | +4.36 ± 0.48 | 0.745 / 0.667 | 0.430 ± 0.030 | 390 |
| MCI:40 vs 3 H1 | 300 | 27.44 | 21.97 | +4.70 ± 0.94 | +5.47 ± 0.85 | 0.762 / 0.674 | 0.498 ± 0.056 | 412 |
| H1 vs 3 MCI:10 | 800 | 21.00 | 22.29 | -0.94 ± 0.61 | -1.29 ± 0.53 | 0.661 / 0.683 | 0.211 ± 0.028 | 315 |
| MCI:20 vs 3 MCI:5 | 400 | 23.27 | 20.21 | n/a | +3.06 ± 0.78 | 0.694 / 0.649 | 0.395 ± 0.047 | 349 |
| MCI:10 vs 3 H0 | 800 | 16.37 | 3.14 | +12.03 ± 0.69 | +13.23 ± 0.54 | 0.586 / 0.430 | 0.794 ± 0.028 | 246 |
| MC:10 vs 3 H0 | 500 | 18.79 | 3.50 | +14.40 ± 0.84 | +15.29 ± 0.64 | 0.627 / 0.434 | 0.870 ± 0.029 | 282 |

"Δ same seat" for H1 vs 3 MCI:10 pairs each game with the MCI:10 self-play game on the same deals (seed 1003). When one MCI:10 is replaced by H1, each remaining MCI:10 gains +0.95 ± 0.37 ppr. Four MCI:10 players score 21.50 ± 0.25 ppr each, four H1 players 21.80 ± 0.02: better play raises one's share, not the table total.

Where the skill is earned: Δ same seat by hand-size band (`tournaments_by_band.csv`; by single hand size in `tournaments_by_handsize.csv`):

| tournament | r = 1-3 | r = 4-7 | r = 8-11 | r = 12-15 |
|---|---|---|---|---|
| H1 vs 3 H0 | +4.26 ± 0.15 | +12.54 ± 0.21 | +20.53 ± 0.28 | +33.47 ± 0.33 |
| H0 vs 3 H1 | -4.85 ± 0.15 | -12.92 ± 0.20 | -22.17 ± 0.25 | -33.15 ± 0.30 |
| MC:10 vs 3 H1 | -0.51 ± 0.36 | -0.79 ± 0.64 | -0.66 ± 0.93 | +2.41 ± 1.13 |
| MCI:5 vs 3 H1 | +0.35 ± 0.38 | -0.46 ± 0.65 | -0.43 ± 0.92 | +1.32 ± 1.13 |
| MCI:10 vs 3 H1 | +0.66 ± 0.26 | +1.08 ± 0.46 | +1.79 ± 0.63 | +4.48 ± 0.79 |
| MCI:20 vs 3 H1 | +1.02 ± 0.44 | +2.33 ± 0.77 | +3.78 ± 1.10 | +6.60 ± 1.31 |
| MCI:40 vs 3 H1 | +0.81 ± 0.71 | +1.76 ± 1.38 | +7.43 ± 1.99 | +7.82 ± 2.33 |
| MCIplay:10 vs 3 H1 | +0.58 ± 0.30 | +1.19 ± 0.47 | +1.35 ± 0.74 | +4.42 ± 0.94 |
| MCIbid:40 vs 3 H1 | +0.23 ± 0.26 | +0.00 ± 0.42 | +0.38 ± 0.57 | -0.10 ± 0.73 |
| MCI:10 vs 3 H0 | +3.74 ± 0.78 | +9.73 ± 1.15 | +12.49 ± 1.46 | +20.07 ± 1.70 |

**Returns to search** (one Monte Carlo player against three H1, the same deals for every K; K_bid = 4K):

| player | games | Δ same seat | focal − table | effect on each opponent | hit rate | win share | CPU ms per game |
|---|---|---|---|---|---|---|---|
| MC:10 (uniform worlds) | 1500 | +0.15 ± 0.44 | +0.93 ± 0.41 | -0.22 ± 0.24 | 0.679 | 0.291 ± 0.023 | 55 |
| MCI:5 | 1500 | +0.18 ± 0.43 | +0.84 ± 0.41 | -0.10 ± 0.24 | 0.685 | 0.294 ± 0.023 | 30 |
| MCI:10 | 3000 | +2.09 ± 0.31 | +2.37 ± 0.28 | +0.04 ± 0.17 | 0.714 | 0.354 ± 0.017 | 58 |
| MCI:20 | 1000 | +3.59 ± 0.50 | +4.36 ± 0.48 | -0.17 ± 0.29 | 0.745 | 0.430 ± 0.030 | 114 |
| MCI:40 | 300 | +4.70 ± 0.94 | +5.47 ± 0.85 | +0.15 ± 0.54 | 0.762 | 0.498 ± 0.056 | 236 |
| MCIplay:10 (H1 bid, MC play) | 2000 | +1.93 ± 0.35 | +2.31 ± 0.34 | -0.04 ± 0.20 | 0.712 | 0.350 ± 0.021 | 36 |
| MCIbid:40 (MC bid, H1 play) | 2000 | +0.12 ± 0.27 | +0.74 ± 0.34 | -0.29 ± 0.15 | 0.686 | 0.286 ± 0.019 | 28 |

Paired differences on common deals (same seat, same opponents):

| comparison | games | difference (ppr) |
|---|---|---|
| MCI:10 minus MCI:5 | 1500 | +1.79 ± 0.43 |
| MCI:20 minus MCI:10 | 1000 | +1.58 ± 0.49 |
| MCI:40 minus MCI:20 | 300 | +1.11 ± 0.91 |
| MCI:40 minus MCI:10 | 300 | +2.92 ± 0.91 |
| MCI:20 minus MCI:5 | 1000 | +3.24 ± 0.52 |
| MCI:10 minus MC:10 | 1500 | +1.82 ± 0.43 |
| MCI:10 minus MCIplay:10 | 2000 | +0.13 ± 0.36 |
| MCIplay:10 minus MCIbid:40 | 2000 | +1.81 ± 0.37 |

Strength rises with K over the whole range tested and had not levelled off at K = 40 (300 games only). Head to head, one MCI:20 among three MCI:5 scores 23.27 against 20.21 ppr (+3.06 ± 0.78) and wins 39.5% ± 4.7% of 400 games.

**Findings.**
* RAND < H0 < H1 hold by large margins in every band. H1 < MCI holds from K = 10 on; MCI:5 is not distinguishable from H1 in own score.
* **Why MC as specified does not beat H1.** With uniform worlds, MC:10 gains +2.41 ± 1.13 ppr in rounds 12-15 but is slightly negative, not significantly, in each of the three shorter bands. A world dealt uniformly is inconsistent with the bids: an opponent who bid 3 holds a strong hand, yet in most sampled worlds he holds an average hand and fails. H1's tables, by contrast, are calibrated on real play and so already contain this dependence. Sampling worlds in proportion to the likelihood of the observed bids removes the bias (+1.82 ± 0.43 ppr). A second cause is noise: at K = 5 even the informed search only matches H1.
* **Bidding by search adds nothing measurable** (MCIbid:40 with H1 play: +0.12 ± 0.27; MCI:10 minus MCIplay:10: +0.13 ± 0.36); the gain of MCI is in the card play (+1.93 ± 0.35), mostly in long rounds.
* **The search is only as good as its opponent model.** Against three H0, MCI:10 earns +12.03 ± 0.69 over an H0 in its seat and wins 79.4%; H1 earns +18.60 ± 0.13 and wins 93.0%. Uniform worlds do better there (+14.40 ± 0.84, 87.0%): reading H0's bids as if H1 had made them is wrong, and rollouts in which the H0 opponents play like H1 are wrong as well. Strength is therefore not a single ordered scale: H1 < MCI among H1-like players, MCI < H1 among H0 players.
* A stronger player lowers the scores of the others only slightly ("effect on each opponent"), except when the weaker player is very weak: three H1 with one H0 at the table gain +0.52 ± 0.07 ppr each, with one RAND they lose 1.62 ± 0.07.

**Bidding skill against playing skill** (one hybrid against three H1, 20000 games each):

| focal player | Δ same seat | hit rate | mean bid | win share |
|---|---|---|---|---|
| H0 bid + H1 play | -5.54 ± 0.11 | 0.660 | 1.17 | 0.084 |
| H1 bid + H0 play | -9.09 ± 0.12 | 0.513 | 1.98 | 0.041 |
| H0 bid + H0 play | -19.17 ± 0.12 | 0.410 | 1.17 | 0.001 |

H0 bids 1.17 tricks on average where H1 bids 2.07. With H1's card play the low bid is still made 66.0% of the time (it only earns less); H1's bid with H0's play is made only 51.3% of the time.

### E3. Bid-rule ablation inside H1

All four rules are applied to the same trick distribution p_k (H1's Poisson-binomial); only the last step of the bid differs; the card play is H1's. "Single deviator": one player uses the rule against three expected-score bidders, compared with an expected-score bidder in the same seat on the same deals (40000 games per rule). "All four": every player uses the rule (20000 games).

| rule | single deviator, Δ ppr | effect on each opponent | hands where the bid differs | mean bid − EV bid | all four: ppr | all four: hit rate | all four: mean bid |
|---|---|---|---|---|---|---|---|
| (i) expected-score maximizing | 0 (reference) |  | 0.0% | +0.000 | 21.78 ± 0.05 | 0.670 | 1.984 |
| (ii) rounded mean | -0.142 ± 0.025 | +0.043 ± 0.013 | 6.2% | -0.019 | 21.76 ± 0.05 | 0.669 | 1.968 |
| (iii) median | -0.029 ± 0.028 | +0.007 ± 0.015 | 7.2% | -0.072 | 21.72 ± 0.05 | 0.675 | 1.933 |
| (iv) mode | -0.020 ± 0.036 | -0.052 ± 0.021 | 14.9% | -0.149 | 21.39 ± 0.04 | 0.677 | 1.886 |

The disagreement frequencies come from 2400 hands (`bid_comparison_hands.csv`). The mean bid differences equal minus the disagreement shares for the median and the mode: on these hands the expected-score bid was never below the median or the mode, and exactly one higher when they differ, as the +10b bonus term predicts. In the real game the gain from the theorem is small: 0.142 ± 0.025 ppr against the rounded mean (about 2.3 points per hand on which the two differ), and nothing detectable against the median or the mode for a single deviator, although the bids differ on 7% and 15% of hands. The reason is that p_k is the distribution of tricks before steering: a player who bids one lower also plays for one trick fewer, so that a lower bid is made more often (hit rate 0.689 for the mode against 0.667) while each hit is worth less. If all four players use the mode the table is underbid more often and everybody loses (-0.39 ppr). By hand size (`bidrule_ablation_by_handsize.csv`) the loss of the rounded mean is largest for r = 6-7 (-0.32 and -0.32 ppr).

### E4. Position

Mean round score (± 95%) and hit rate by bidding position, self-play. Seat 1 bids first and leads the first trick; seat 4 is the dealer and bids last. H1: 100000 games; MCI:10: 800 games. Per hand size: `position.csv`.

| player | hand size | score seat 1 | score seat 2 | score seat 3 | score seat 4 | hit rate seats 1-4 |
|---|---|---|---|---|---|---|
| H1 | 1-3 | 14.02 ± 0.06 | 16.90 ± 0.05 | 17.49 ± 0.05 | 17.63 ± 0.05 | 0.706 / 0.809 / 0.823 / 0.807 |
| H1 | 4-7 | 16.86 ± 0.07 | 17.59 ± 0.07 | 18.24 ± 0.07 | 19.52 ± 0.07 | 0.627 / 0.676 / 0.694 / 0.694 |
| H1 | 8-11 | 22.35 ± 0.09 | 21.83 ± 0.09 | 22.65 ± 0.08 | 24.32 ± 0.09 | 0.624 / 0.604 / 0.643 / 0.657 |
| H1 | 12-15 | 28.05 ± 0.10 | 27.37 ± 0.11 | 28.07 ± 0.10 | 30.60 ± 0.10 | 0.612 / 0.587 / 0.626 / 0.645 |
| H1 | all | 20.74 ± 0.04 | 21.19 ± 0.04 | 21.89 ± 0.04 | 23.37 ± 0.04 | 0.638 / 0.659 / 0.688 / 0.694 |
| MCI:10 | 1-3 | 13.72 ± 0.67 | 17.08 ± 0.58 | 17.64 ± 0.57 | 17.92 ± 0.59 | 0.705 / 0.810 / 0.820 / 0.816 |
| MCI:10 | 4-7 | 16.37 ± 0.82 | 17.67 ± 0.77 | 18.24 ± 0.77 | 19.44 ± 0.76 | 0.625 / 0.673 / 0.685 / 0.696 |
| MCI:10 | 8-11 | 20.79 ± 1.00 | 20.38 ± 0.98 | 21.98 ± 0.98 | 24.57 ± 1.01 | 0.609 / 0.608 / 0.632 / 0.652 |
| MCI:10 | 12-15 | 28.20 ± 1.18 | 27.55 ± 1.22 | 27.88 ± 1.18 | 29.62 ± 1.22 | 0.632 / 0.606 / 0.627 / 0.627 |
| MCI:10 | all | 20.17 ± 0.48 | 20.91 ± 0.48 | 21.69 ± 0.47 | 23.22 ± 0.48 | 0.638 / 0.665 / 0.682 / 0.690 |

* **Bidding last is an advantage.** The dealer has the highest mean score in every band for both players. Dealer minus seat 1 by band (1-3, 4-7, 8-11, 12-15): H1 +3.61 ± 0.08, +2.66 ± 0.10, +1.96 ± 0.12, +2.54 ± 0.15; MCI:10 +4.20 ± 0.89, +3.07 ± 1.12, +3.77 ± 1.42, +1.42 ± 1.69. Over all rounds the dealer scores +2.63 ppr more than seat 1 in H1 self-play and +3.04 ± 0.68 in MCI:10 self-play, and over all rounds the score rises with every later bidding position. (H1 uses the earlier bids only through the shift D; MCI through its rollouts and the bid-informed sampling.)
* **Leading is not an advantage.** Seat 1 is the worst seat overall and clearly so in rounds 1-3 (14.02 against 17.63 ppr, hit rate 0.706 against 0.807): the leader's card value is the most uncertain (a led side card wins unless somebody follows higher, trumps or plays a Wizard) and he bids without information. In rounds 8-15 seats 1-3 are close and only the dealer stands out.
* Mean bids by seat (H1, all rounds): 2.00 / 2.02 / 1.87 / 2.05.

### E5. Bid sums

d = (sum of the four bids) − r. "under": d < 0 (more tricks than bids, somebody must take a trick he did not bid), "over": d > 0. Hit rates and mean round scores are per player.

| player | hand size | rounds | mean d | P(under / even / over) | hit rate under / even / over | mean score under / even / over | P(all four hit) | P(all hit given even) |
|---|---|---|---|---|---|---|---|---|
| H1 | 1-3 | 300000 | -0.13 | 0.370 / 0.420 / 0.209 | 0.706 / 0.902 / 0.696 | 12.4 / 20.9 / 15.1 | 0.339 | 0.806 |
| H1 | 4-7 | 400000 | -0.18 | 0.398 / 0.381 / 0.221 | 0.645 / 0.727 / 0.629 | 14.8 / 21.1 / 18.6 | 0.182 | 0.478 |
| H1 | 8-11 | 400000 | -0.05 | 0.335 / 0.386 / 0.279 | 0.621 / 0.674 / 0.587 | 19.7 / 25.5 / 22.7 | 0.152 | 0.394 |
| H1 | 12-15 | 400000 | +0.09 | 0.234 / 0.468 / 0.299 | 0.609 / 0.651 / 0.572 | 25.2 / 30.9 / 27.4 | 0.170 | 0.363 |
| H1 | all | 1500000 | -0.06 | 0.332 / 0.413 / 0.255 | 0.645 / 0.727 / 0.610 | 17.5 / 25.1 / 22.0 | 0.202 | 0.489 |
| MCI:10 | 1-3 | 2400 | -0.08 | 0.316 / 0.430 / 0.254 | 0.717 / 0.897 / 0.689 | 12.4 / 20.8 / 14.6 | 0.343 | 0.796 |
| MCI:10 | 4-7 | 3200 | +0.08 | 0.279 / 0.359 / 0.362 | 0.639 / 0.744 / 0.620 | 14.3 / 21.6 / 17.1 | 0.185 | 0.517 |
| MCI:10 | 8-11 | 3200 | +0.15 | 0.266 / 0.357 / 0.376 | 0.593 / 0.689 / 0.588 | 18.0 / 25.9 / 21.0 | 0.153 | 0.427 |
| MCI:10 | 12-15 | 3200 | +0.33 | 0.213 / 0.360 / 0.427 | 0.594 / 0.704 / 0.570 | 23.9 / 34.0 / 25.7 | 0.163 | 0.452 |
| MCI:10 | all | 12000 | +0.14 | 0.266 / 0.373 / 0.361 | 0.636 / 0.755 / 0.605 | 16.9 / 25.7 / 20.5 | 0.202 | 0.542 |

Score confidence half-widths: at most 0.09 (H1) and 1.12 (MCI:10). Distribution of d over all rounds, H1: ≤ −3 0.001, −2 0.035, −1 0.296, 0 0.413, +1 0.208, +2 0.042, ≥ +3 0.004; MCI:10: ≤ −3 0.019, −2 0.062, −1 0.185, 0 0.373, +1 0.249, +2 0.089, ≥ +3 0.023. By hand size (H1):

| r | mean d | P(under) | P(even) | P(over) | hit under | hit even | hit over | P(all hit) | P(all hit, even) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | -0.03 | 0.268 | 0.520 | 0.212 | 0.750 | 0.986 | 0.724 | 0.506 | 0.973 |
| 2 | -0.15 | 0.398 | 0.390 | 0.211 | 0.710 | 0.867 | 0.692 | 0.286 | 0.734 |
| 3 | -0.21 | 0.445 | 0.350 | 0.205 | 0.675 | 0.817 | 0.671 | 0.223 | 0.637 |
| 4 | -0.22 | 0.431 | 0.364 | 0.205 | 0.658 | 0.759 | 0.649 | 0.193 | 0.531 |
| 5 | -0.20 | 0.406 | 0.385 | 0.209 | 0.648 | 0.738 | 0.636 | 0.192 | 0.498 |
| 6 | -0.17 | 0.387 | 0.390 | 0.223 | 0.640 | 0.715 | 0.624 | 0.178 | 0.457 |
| 7 | -0.13 | 0.368 | 0.387 | 0.245 | 0.633 | 0.699 | 0.609 | 0.167 | 0.431 |
| 8 | -0.10 | 0.354 | 0.389 | 0.257 | 0.627 | 0.687 | 0.599 | 0.161 | 0.414 |
| 9 | -0.07 | 0.343 | 0.382 | 0.275 | 0.621 | 0.679 | 0.591 | 0.153 | 0.401 |
| 10 | -0.04 | 0.334 | 0.379 | 0.286 | 0.620 | 0.669 | 0.583 | 0.146 | 0.384 |
| 11 | +0.01 | 0.309 | 0.393 | 0.298 | 0.616 | 0.662 | 0.577 | 0.147 | 0.376 |
| 12 | +0.07 | 0.277 | 0.404 | 0.319 | 0.613 | 0.660 | 0.578 | 0.151 | 0.373 |
| 13 | +0.12 | 0.247 | 0.423 | 0.330 | 0.614 | 0.654 | 0.576 | 0.154 | 0.364 |
| 14 | +0.17 | 0.204 | 0.465 | 0.332 | 0.618 | 0.668 | 0.582 | 0.179 | 0.386 |
| 15 | +0.01 | 0.207 | 0.579 | 0.214 | 0.589 | 0.629 | 0.544 | 0.196 | 0.338 |

An even table is the best state for everybody (hit rate 72.7%, 25.1 ppr); an overbid table is better than an underbid one in score (22.0 against 17.5 ppr) although its hit rate is lower, because the bids are higher. H1 tables are underbid in short rounds and slightly overbid in long ones; MCI:10 tables are overbid more often (36.1%). All four players hit in 20.2% of rounds; this requires an even table, where it happens 48.9% of the time (80.6% in rounds 1-3, 36.3% in rounds 12-15).

### E6. Skill versus luck

Four equal players (self-play; H1: the first 20000 of the 100000 games, MCI:10: 800 games; ± from a bootstrap over games):

| metric | H1 | MCI:10 | H1, n = 3 | H1, n = 6 |
|---|---|---|---|---|
| mean final score | 327.0 ± 0.7 | 322.5 ± 3.6 | 488.7 ± 1.4 | 188.0 ± 0.3 |
| SD of the final score | 100.4 ± 0.5 | 103.8 ± 2.4 | 164.5 ± 0.9 | 55.6 ± 0.2 |
| SD of (score − table mean) | 87.3 ± 0.5 | 89.2 ± 2.4 | 132.9 ± 0.8 | 51.7 ± 0.2 |
| winner's margin over the second: mean | 72.6 ± 0.9 | 75.0 ± 4.2 | 139.7 ± 1.6 | 31.6 ± 0.4 |
| winner's margin: SD | 59.4 ± 0.8 | 59.6 ± 3.6 | 111.2 ± 1.3 | 26.0 ± 0.3 |
| winner's margin: median | 60.0 ± 0.0 | 60.0 ± 8.0 | 110.0 ± 7.2 | 30.0 ± 1.4 |
| P(margin ≤ 20 points) | 0.240 ± 0.006 | 0.219 ± 0.028 | 0.126 ± 0.005 | 0.490 ± 0.007 |
| P(tie for first) | 0.049 ± 0.003 | 0.046 ± 0.013 | 0.024 ± 0.002 | 0.113 ± 0.005 |
| first minus last: mean | 207.5 ± 1.3 | 213.1 ± 6.1 | 276.2 ± 1.8 | 143.3 ± 0.6 |
| mean score of the winner | 430.3 ± 1.0 | 428.7 ± 5.1 | 627.4 ± 1.7 | 257.0 ± 0.4 |
| mean score of the last | 222.8 ± 1.0 | 215.6 ± 4.9 | 351.2 ± 1.7 | 113.7 ± 0.5 |
| correlation of two players' scores | -0.021 ± 0.013 | -0.011 ± 0.069 | 0.020 ± 0.013 | -0.049 ± 0.014 |

One stronger player among three weaker ones. Single-game win shares (ties split; chance 0.25) from E2, and the probability of having the highest *cumulative* score after m games (resampling the simulated games; ± from a 10-block jackknife):

| table | games | P(focal wins a game) | focal − table, points per game |
|---|---|---|---|
| H1 vs 3 H0 | 20000 | 0.930 ± 0.004 | +281 ± 2 |
| MC:10 vs 3 H1 | 1500 | 0.291 ± 0.023 | +14 ± 6 |
| MCI:5 vs 3 H1 | 1500 | 0.294 ± 0.023 | +13 ± 6 |
| MCI:10 vs 3 H1 | 3000 | 0.354 ± 0.017 | +36 ± 4 |
| MCI:20 vs 3 H1 | 1000 | 0.430 ± 0.030 | +65 ± 7 |
| MCI:40 vs 3 H1 | 300 | 0.498 ± 0.056 | +82 ± 13 |
| MCI:20 vs 3 MCI:5 | 400 | 0.395 ± 0.047 | +46 ± 12 |
| MCI:10 vs 3 H0 | 800 | 0.794 ± 0.028 | +199 ± 8 |
| H1 vs 3 MCI:10 | 800 | 0.211 ± 0.028 | -19 ± 8 |
| H0 vs 3 H1 | 20000 | 0.001 ± 0.000 | -295 ± 1 |

| games in the match | MCI:10 among 3 H1 has the highest total | H1 among 3 MCI:10 has the highest total |
|---|---|---|
| 1 | 0.348 ± 0.036 | 0.213 ± 0.036 |
| 3 | 0.428 ± 0.050 | 0.172 ± 0.039 |
| 5 | 0.487 ± 0.051 | 0.152 ± 0.050 |
| 10 | 0.589 ± 0.060 | 0.124 ± 0.035 |
| 20 | 0.713 ± 0.068 | 0.087 ± 0.045 |
| 50 | 0.897 ± 0.052 | 0.036 ± 0.030 |
| 100 | 0.979 ± 0.016 | 0.011 ± 0.017 |

How far is "a master can consistently win regardless of the cards" true? Against beginners, almost entirely: H1 wins 93.0% of single games against three H0 and H0 wins 0.06% against three H1. Among competent players, no: the edge of MCI:10 over an H1 opponent is 35.5 ± 4.2 points per game while the difference of two final scores has an SD of 144 points, so a single game is won 35.4% of the time (MCI:40: 49.8% ± 5.6%) and it takes about 45 games for the stronger player to be ahead of a given opponent with 95% probability (normal approximation, (1.645·SD/edge)²). Among equal players a quarter of the games (24.0%) are decided by 20 points or less, the value of one bid made or missed by a trick.

### E7. A bidding rule a human can use (n = 4)

**Rule.** Add the values of your cards from the table for the hand-size band, apply the three adjustments, and bid the sum rounded to the nearest integer (round up from the threshold given in the last row; never below 0 or above r).

| card or adjustment | r = 1-3 | r = 4-7 | r = 8-11 | r = 12-15 |
|---|---|---|---|---|
| Wizard | 0.90 | 0.95 | 0.90 | 0.95 |
| Jester | -0.05 | -0.05 | -0.05 | -0.05 |
| trump A | 0.95 | 1.00 | 1.05 | 1.05 |
| trump K | 0.85 | 0.95 | 0.95 | 0.90 |
| trump Q | 0.80 | 0.90 | 0.85 | 0.80 |
| trump J | 0.75 | 0.80 | 0.80 | 0.70 |
| trump 10 | 0.75 | 0.80 | 0.65 | 0.60 |
| trump 9-6 | 0.60 | 0.60 | 0.50 | 0.35 |
| trump 5-2 | 0.35 | 0.30 | 0.30 | 0.25 |
| side A | 0.20 | 0.45 | 0.60 | 0.70 |
| side K | 0.15 | 0.25 | 0.35 | 0.45 |
| side Q | 0.15 | 0.20 | 0.20 | 0.25 |
| side J | 0.10 | 0.15 | 0.15 | 0.15 |
| side 10-2 | 0.05 | 0 | 0 | 0 |
| no-trump A | 0.60 | 0.80 | 0.90 | 1.00 |
| no-trump K | 0.45 | 0.65 | 0.65 | 0.75 |
| no-trump Q | 0.40 | 0.40 | 0.45 | 0.45 |
| no-trump J | 0.30 | 0.30 | 0.30 | 0.30 |
| no-trump 10-2 | 0.15 | 0.05 | 0.05 | 0.05 |
| adjustment: you lead the first trick (seat 1) | +0.15 | +0.15 | 0 | 0 |
| adjustment: bids made before you minus par (par = r × seats before you / 4) | -0.25 | -0.35 | -0.35 | -0.20 |
| adjustment: each trump beyond the third | 0 | +0.15 | +0.30 | +0.35 |
| round up when the fractional part is at least | 0.50 | 0.55 | 0.50 | 0.55 |

"side" = a suit card that is not trump; "no-trump" = a suit card in a round without trump (last round, or a Jester turned up). "Bids made before you minus par": add up the bids already made and subtract r × (number of players who have bid) / 4; multiply by the coefficient (a table that is already overbid makes tricks harder to get). The values are least-squares coefficients of the tricks actually taken on the card counts and the three adjustments, fitted per band on 300000 hands of H1 self-play and rounded to 0.05 (`analyze.py humanfit`, `human_rule.txt`); they are marginal trick values, so the top trumps come out slightly above the win frequencies of E1 and the small side cards at zero.

| hand size | hands | RMSE of tricks, human rule | RMSE, unrounded fit | RMSE, H1 table | SD of tricks | same bid as H1 | within one of H1 | mean bid, rule | mean bid, H1 |
|---|---|---|---|---|---|---|---|---|---|
| 1-3 | 60000 | 0.472 | 0.471 | 0.459 | 0.685 | 0.912 | 1.000 | 0.480 | 0.464 |
| 4-7 | 80000 | 0.687 | 0.686 | 0.669 | 1.103 | 0.828 | 1.000 | 1.348 | 1.332 |
| 8-11 | 80000 | 0.782 | 0.780 | 0.755 | 1.370 | 0.793 | 1.000 | 2.354 | 2.361 |
| 12-15 | 80000 | 0.873 | 0.872 | 0.830 | 1.558 | 0.735 | 0.997 | 3.374 | 3.400 |

**Agreement with the Monte Carlo bid** (2400 hands, `human_rule_vs_mc_bids.csv`; MC bid = MCI bidding with K_b = 160 worlds; the hands rotate over hand sizes and seats, earlier seats bid H1):

| hand size | hands | human rule = MC bid | within one | H1 table = MC bid | H0 = MC bid | model score: human − MC bid | model score: H1 − MC bid | model score: H0 − MC bid |
|---|---|---|---|---|---|---|---|---|
| 1-3 | 480 | 0.904 ± 0.026 | 1.000 | 0.904 ± 0.026 | 0.673 | -0.35 ± 0.17 | -0.33 ± 0.20 | -4.03 ± 0.70 |
| 4-7 | 640 | 0.700 ± 0.035 | 0.995 | 0.683 ± 0.036 | 0.427 | -0.89 ± 0.25 | -0.93 ± 0.24 | -5.55 ± 0.66 |
| 8-11 | 640 | 0.552 ± 0.038 | 0.970 | 0.548 ± 0.039 | 0.339 | -1.19 ± 0.31 | -0.99 ± 0.30 | -7.26 ± 0.86 |
| 12-15 | 640 | 0.527 ± 0.039 | 0.955 | 0.512 ± 0.039 | 0.198 | -0.81 ± 0.31 | -1.00 ± 0.29 | -9.16 ± 0.82 |
| all | 2400 | 0.655 ± 0.019 | 0.979 | 0.646 ± 0.019 | 0.392 | -0.84 ± 0.14 | -0.85 ± 0.13 | -6.66 ± 0.40 |

"Model score" is the mean round score of the bid in 160 fresh informed worlds with H1 play for everybody, i.e. the loss as seen by MC's own model. **Points lost in actual play** (one focal bidder with H1 card play against three H1, compared on the same deals in the same seat):

| comparison | games | points per round |
|---|---|---|
| human rule minus H1 bid | 20000 | -0.11 ± 0.06 |
| MC bid (MCIbid:40) minus H1 bid | 2000 | +0.12 ± 0.27 |
| H0 bid minus H1 bid | 20000 | -5.45 ± 0.10 |
| human rule minus MC bid (paired, same deals) | 2000 | -0.20 ± 0.28 |

The human rule is practically as good as H1's full table (-0.11 ± 0.06 ppr) and far better than counting Aces and Wizards (-5.45 ± 0.10). Against the MC bid its loss in play is 0.20 ± 0.28 ppr, not distinguishable from zero with 2000 games, although MC's own model values its bids 0.84 ± 0.14 ppr higher: the model's advantage did not materialize in play with K_b = 40 (MC bid minus H1 bid: +0.12 ± 0.27). Agreement with the MC bid falls from 90.4% in rounds 1-3 to 52.7% in rounds 12-15, where bids are larger and adjacent bids are nearly equivalent; the rule is within one trick of the MC bid on 97.9% of hands.

### E8. Variant: the dealer may never make the bids sum to r

H1 self-play on the same 100000 deal sets with and without the rule (the dealer takes the best allowed bid by expected score; the tables are not recalibrated for the variant). Differences are variant minus standard, ppr, with unpaired (conservative) intervals. Per hand size: `variant_dealer.csv`.

| hand size | seat 1 | seat 2 | seat 3 | seat 4 (dealer) | dealer hit rate: standard → variant |
|---|---|---|---|---|---|
| 1-3 | -0.40 ± 0.09 | -0.28 ± 0.07 | -0.22 ± 0.07 | -10.29 ± 0.08 | 0.807 → 0.500 |
| 4-7 | -1.03 ± 0.10 | -0.77 ± 0.09 | -0.61 ± 0.09 | -3.44 ± 0.10 | 0.694 → 0.612 |
| 8-11 | -0.89 ± 0.12 | -1.11 ± 0.12 | -0.80 ± 0.12 | -2.19 ± 0.12 | 0.657 → 0.620 |
| 12-15 | -1.63 ± 0.15 | -1.84 ± 0.15 | -1.38 ± 0.14 | -2.31 ± 0.15 | 0.645 → 0.612 |
| all | -1.03 ± 0.06 | -1.05 ± 0.06 | -0.79 ± 0.06 | -4.17 ± 0.06 | 0.694 → 0.592 |

Overall the table scores 20.04 instead of 21.80 ppr per player and the hit rate falls from 67.0% to 63.2%. The rule binds whenever the dealer's preferred bid would make the table even, which is the case in 41.3% of standard rounds (42.0% in rounds 1-3). The dealer loses most (-4.17 ppr; -10.3 in rounds 1-3, where a forced deviation by one trick is a large part of the bid), which turns the best seat of the standard game (23.37 ppr) into the worst (19.20); the other seats lose about one point per round because at least one player must now miss in every round.

### E9. Data for the match-level analysis

MCI:10 self-play, 800 games (seed 1003), all players maximizing expected round score:

* `bid_tricks_joint.csv`: player, n, hand_size, bid, tricks, count, p = empirical joint distribution of (bid, tricks) per hand size (3200 player-rounds each); `bid_tricks_joint_by_seat.csv`: the same counts by bidding position. `bid_tricks_joint_H1.csv` and `bid_tricks_joint_by_seat_H1.csv`: the same for H1 self-play (400000 player-rounds per hand size).
* `mc_selfplay_rounds.csv`: one line per player and round: deal (game index), table, r, trump (−1 = none, 0..3), upcard (card id, −1 = none), seat (1 = first bidder ... 4 = dealer), phys (physical player 0..3, constant within a game), player, bid, tricks, score. `mc_selfplay_games.csv`: final scores per game. Card ids as in `wizard.h`.
* `bid_comparison_hands.csv`: per-hand bids of H1 (four rules), H0, the human rule and MC, with model scores.

| r | mean bid | hit rate | P(tricks > bid) | P(tricks < bid) | mean absolute miss | P(bid = 0) |
|---|---|---|---|---|---|---|
| 1 | 0.244 | 0.855 | 0.075 | 0.069 | 0.145 | 0.756 |
| 2 | 0.475 | 0.779 | 0.119 | 0.102 | 0.237 | 0.592 |
| 3 | 0.720 | 0.728 | 0.142 | 0.130 | 0.304 | 0.441 |
| 4 | 1.005 | 0.702 | 0.140 | 0.158 | 0.346 | 0.334 |
| 5 | 1.283 | 0.669 | 0.148 | 0.183 | 0.377 | 0.234 |
| 6 | 1.517 | 0.665 | 0.159 | 0.176 | 0.395 | 0.184 |
| 7 | 1.779 | 0.644 | 0.163 | 0.193 | 0.428 | 0.138 |
| 8 | 2.033 | 0.625 | 0.172 | 0.204 | 0.447 | 0.109 |
| 9 | 2.246 | 0.632 | 0.182 | 0.186 | 0.446 | 0.075 |
| 10 | 2.557 | 0.622 | 0.165 | 0.213 | 0.463 | 0.066 |
| 11 | 2.818 | 0.622 | 0.162 | 0.216 | 0.462 | 0.050 |
| 12 | 3.087 | 0.609 | 0.157 | 0.234 | 0.492 | 0.035 |
| 13 | 3.327 | 0.611 | 0.168 | 0.220 | 0.490 | 0.031 |
| 14 | 3.611 | 0.635 | 0.142 | 0.224 | 0.456 | 0.020 |
| 15 | 3.802 | 0.637 | 0.167 | 0.195 | 0.515 | 0.028 |

To generate more data of this kind: `./wizsim play --n 4 --games G --seed S --players MCI:10 --agg out/x --rounds-csv out/x_rounds.csv --games-csv out/x_games.csv`.

### Other table sizes (headline tables, H1 calibrated separately for each n)

| tournament | games | rounds per game | focal ppr | field ppr | Δ same seat | hit focal / field | win share (chance) |
|---|---|---|---|---|---|---|---|
| n = 3: H1 vs 2 H0 | 10000 | 20 | 25.60 | -10.56 | +37.32 ± 0.21 | 0.566 / 0.269 | 0.999 ± 0.001 (0.333) |
| n = 3: H0 vs 2 H1 | 10000 | 20 | -10.35 | 22.88 | -34.93 ± 0.19 | 0.265 / 0.533 | 0.000 ± 0.000 (0.333) |
| n = 3: MCI:10 vs 2 H1 | 400 | 20 | 32.49 | 23.26 | +7.94 ± 1.03 | 0.661 / 0.555 | 0.693 ± 0.045 (0.333) |
| n = 6: H1 vs 5 H0 | 10000 | 10 | 21.71 | 12.03 | +9.62 ± 0.14 | 0.850 / 0.625 | 0.654 ± 0.009 (0.167) |
| n = 6: H0 vs 5 H1 | 10000 | 10 | 9.80 | 19.76 | -9.05 ± 0.15 | 0.570 / 0.803 | 0.014 ± 0.002 (0.167) |
| n = 6: MCI:10 vs 5 H1 | 600 | 10 | 20.95 | 18.69 | +2.21 ± 0.58 | 0.801 / 0.780 | 0.264 ± 0.034 (0.167) |

Card values under H1 self-play (30000 games each; `card_values_other_n.csv` has every class):

| card (n = 3) | r = 1-5 | r = 6-10 | r = 11-15 | r = 16-20 |
|---|---|---|---|---|
| Wizard | 0.97 | 0.98 | 0.90 | 0.85 |
| trump A | 0.89 | 0.87 | 0.87 | 0.87 |
| trump K | 0.83 | 0.82 | 0.80 | 0.80 |
| trump Q | 0.80 | 0.77 | 0.75 | 0.73 |
| trump J | 0.75 | 0.73 | 0.69 | 0.67 |
| trump 10 | 0.72 | 0.68 | 0.63 | 0.60 |
| trump 7 | 0.62 | 0.53 | 0.44 | 0.41 |
| trump 2 | 0.39 | 0.27 | 0.19 | 0.14 |
| side A | 0.43 | 0.64 | 0.69 | 0.69 |
| side K | 0.37 | 0.54 | 0.59 | 0.59 |
| side Q | 0.32 | 0.42 | 0.48 | 0.50 |
| side J | 0.26 | 0.31 | 0.37 | 0.40 |
| side 10 | 0.22 | 0.23 | 0.28 | 0.32 |
| no-trump A | 0.60 | 0.73 | 0.75 | 0.76 |
| no-trump K | 0.52 | 0.68 | 0.69 | 0.67 |

| card (n = 6) | r = 1-3 | r = 4-6 | r = 7-10 |
|---|---|---|---|
| Wizard | 0.94 | 0.95 | 0.94 |
| trump A | 0.73 | 0.78 | 0.80 |
| trump K | 0.67 | 0.71 | 0.70 |
| trump Q | 0.59 | 0.63 | 0.57 |
| trump J | 0.51 | 0.49 | 0.40 |
| trump 10 | 0.43 | 0.35 | 0.26 |
| trump 7 | 0.25 | 0.15 | 0.14 |
| trump 2 | 0.14 | 0.08 | 0.07 |
| side A | 0.09 | 0.15 | 0.25 |
| side K | 0.08 | 0.12 | 0.14 |
| side Q | 0.07 | 0.10 | 0.10 |
| side J | 0.06 | 0.09 | 0.08 |
| side 10 | 0.05 | 0.07 | 0.07 |
| no-trump A | 0.31 | 0.51 | 0.64 |
| no-trump K | 0.23 | 0.22 | 0.23 |

| n | self-play ppr by seat (first bidder ... dealer) | ± at most | hit rate by seat | mean d | P(under / even / over) | hit under / even / over | P(all hit) |
|---|---|---|---|---|---|---|---|
| 3 | 24.19 / 22.85 / 26.35 | 0.10 | 0.534 / 0.561 / 0.595 | +0.18 | 0.232 / 0.422 / 0.346 | 0.539 / 0.632 / 0.496 | 0.199 |
| 4 | 20.74 / 21.19 / 21.89 / 23.37 | 0.04 | 0.638 / 0.659 / 0.688 / 0.694 | -0.06 | 0.332 / 0.413 / 0.255 | 0.645 / 0.727 / 0.610 | 0.202 |
| 6 | 17.81 / 18.27 / 18.61 / 19.05 / 19.39 / 19.78 | 0.07 | 0.747 / 0.780 / 0.790 / 0.799 / 0.801 / 0.772 | -0.58 | 0.550 / 0.319 / 0.130 | 0.745 / 0.851 / 0.765 | 0.186 |

With more players each card is worth less (side A in the longest band: 0.69 for n = 3, 0.64 for n = 4, 0.25 for n = 6), bids are lower and are hit more often, and tables are underbid more often. The dealer's advantage is present for every n. For n = 3 the search gains much more over H1 than for n = 4; part of this is the weaker n = 3 calibration of H1 (limitations).

## 5. The `wizsim` binary

Build: `make` (gcc -O3 -march=native; `make HOOK=my_hook.c` links another bidder hook; `make wizsim_hookdemo` builds the example hook). Calibrated tables are read from `tables/h1_n<n>.tbl` (`--tables DIR` to change).

```
./wizsim play --n 4 --games 1000 --seed 7 --players MCI:10,H1,H1,H1 [options]
    --players a,b,c,d    one specification per physical seat (the last one is repeated if fewer are given):
                         RAND | H0 | H1 | H1mean | H1median | H1mode | H0bid | H0play | HUM |
                         MC:K[:Kbid[:z]] | MCI:K[:Kbid[:z]] | MCbid:Kb | MCplay:K | MCIbid:Kb | MCIplay:K | HOOK | HOOK:K
                         (Kbid defaults to 4K; z>0 keeps H1's card unless another card is better by z standard errors;
                          HOOK = hook bid with H1 play, HOOK:K = hook bid with MCI play)
    --baseline SPEC      also play every deal set with SPEC in all seats (paired "same seat" contrasts)
    --rotate 1           play every deal set n times with the seats rotated among the player types
    --variant 1          the dealer may not make the bids sum to r
    --rmin a --rmax b    restrict the hand sizes (default 1..60/n);  --seed S  (deals depend on S, game index and r only)
    --hum FILE           table of the human rule (needed for HUM)
    --out FILE           append summary rows (tag, n, deals, ..., player, metric, value, ci95);  --tag NAME
    --byr FILE           append per-hand-size rows;  --gcsv FILE  per-deal-set values;  --games-csv FILE  final scores
    --rounds-csv FILE    one line per player and round;  --hands-csv FILE  hand features, bid, tricks
    --agg PREFIX         PREFIX_cards.csv, _pos.csv, _bidsum.csv, _joint.csv (aggregates over all tables played)
./wizsim calib --n 4 --iters 6 --rounds 20000 [--final-mult 4] [--damp 0.4] [--resume 1] [--seed S] [--out FILE]
./wizsim bidcmp --n 4 --hands 2400 --K 160 --pool 8 --hum human_rule.txt --out out/bidcmp.csv
./wizsim dump --n 4 --out out/h1_tables      (H1 tables as CSV)      ./wizsim test      ./wizsim speed
```

**Score-state-aware bidder hook** (`hook.h`). A `HOOK` player calls `int wiz_hook_bid(const WizHookCtx *ctx)` for every bid. The context holds only public information and the own hand: n, r, seat, round index and number of rounds, hand (bit mask of `wizard.h` card ids), trump, turned-up card, the bids already made, **the cumulative game scores of all seats before this round**, a forbidden bid (variant), H1's bid, H1's expected tricks and trick distribution p_k, and two Monte Carlo helpers: `mc_trick_dist(ctx, bid, K, hist)` (distribution of the own tricks given the own bid) and `mc_round_scores(ctx, bid, K, out)` (K sampled round-score vectors for all seats, the same worlds for every bid). `hook_default.c` returns H1's bid; `hook_example.c` bids, in the last round only, to maximize the estimated probability of finishing first. Card play after a hook bid is H1 (`HOOK`) or MCI (`HOOK:K`). Example: `./wizsim_hookdemo play --n 4 --games 2000 --seed 9 --players HOOK,H1,H1,H1 --baseline H1`. The example hook was only smoke-tested (300 games); its strength was not measured.

## 6. Files and reproduction

* Code: `engine.h` (state, dealing, bookkeeping), `h1.h` (H1 and calibration), `mc.h` (MC, MCI, sampler), `players.h` (RAND, H0, human rule, hook, dispatch), `main.c` (modes), `tests.h`, `hook.h`, `hook_default.c`, `hook_example.c`, `Makefile`; `run_all.sh` (every command, by stage), `analyze.py` (tables), `make_report.py` (this file).
* Reproduce: `./run_all.sh build; ./run_all.sh calib; ./run_all.sh tests; ./run_all.sh h1; ./run_all.sh mc1; ./run_all.sh mc2; ./run_all.sh mc3; ./run_all.sh mc4; ./run_all.sh diag; ./run_all.sh human; ./run_all.sh other; ./run_all.sh analyze`. Everything is seeded; a rerun reproduces the numbers exactly given the same `tables/`. (Run the stages one at a time and do not edit `run_all.sh` while a stage is running.)
* Tables (this directory; raw simulator output and further detail in `out/`, logs in `logs/`): `card_values_n4.csv`, `card_values_n4_by_length.csv`, `card_values_n4_by_seat.csv`, `card_values_other_n.csv`; `tournaments.csv`, `tournaments_by_band.csv`, `tournaments_by_handsize.csv`, `strength_vs_K.csv`, `strength_vs_K_paired.csv`, `h1_among_mc.csv`; `bidrule_ablation.csv`, `bidrule_ablation_by_handsize.csv`; `position.csv`, `position_other_n.csv`; `bidsum.csv`, `bidsum_other_n.csv`; `skill_luck.csv`, `skill_luck_other_n.csv`; `human_rule.csv`, `human_rule.txt`, `human_rule_fit.csv`, `human_rule_vs_mc_bids.csv`, `human_rule_tournament.csv`, `bid_comparison_hands.csv`; `variant_dealer.csv`; `bid_tricks_joint.csv`, `bid_tricks_joint_by_seat.csv`, `bid_tricks_joint_H1.csv`, `bid_tricks_joint_by_seat_H1.csv`, `mc_selfplay_rounds.csv`, `mc_selfplay_games.csv`; H1 tables as CSV: `out/h1_tables_n*_{bid,shift,play,omega}.csv`.

## 7. Limitations and things that look wrong or unfinished

* **None of the players is an equilibrium strategy.** H1 is a heuristic calibrated against itself; MC/MCI improve on it by one-step rollouts. All "values" (card values, positional effects, the worth of skill) are relative to these populations.
* **MC as specified is not stronger than H1 at K = 10** in own score; larger K with uniform worlds was not run. The player called MCI differs from the brief (bid-informed sampling); its likelihood model (Gaussian, SD 0.6, pool 8K) was not tuned.
* **MCI is tuned to H1-like opponents** and is worse than H1 against H0 (E2). A search player needs an opponent model that fits the table.
* **Returns to K were not exhausted** (K ≤ 40, 300 games at K = 40, CI ± 0.9 ppr); self-play data (E1, E4, E5, E9) use K = 10, the largest affordable setting, which is only moderately stronger than H1.
* **MC bidding** showed no gain in play at K_b = 40; with K_b = 160 its bids are better in its own model (E7) but that was not tested in play.
* **n = 3 calibration of H1 did not converge without damping** (scores cycled between about 22.9 and 25.4 ppr); the damped table is stable but may be a weaker H1 than n = 4's, which inflates "MCI:10 vs 2 H1". The stdout of those extra calibration runs was not redirected to a log at the time; `logs/calib_n3_stability_transcript.txt` is a transcript of the terminal output.
* **H1 is weakest in the last round** (no trump, every card in play): MCI:10 gains +8.68 ± 1.67 ppr over it at r = 15 against +3.62 ± 1.60 at r = 14. An earlier version of H1's no-trump features was much worse and was replaced before the final calibration. In round 1, where H1's table is essentially exact and there is no play decision, bidding by search is slightly worse than the table (-0.27 ± 0.19 ppr).
* **E3** tests the bid rules on H1's Poisson-binomial distribution, which describes tricks before steering; the real conditional distribution given a bid is narrower. The ablation was not run inside MC.
* **E1 confidence intervals** treat card observations as independent (cards of one round are not); with 100000 rounds per hand size this does not matter for H1, for MCI:10 the intervals are somewhat too narrow.
* **E6 match probabilities** resample 3000 (800) simulated games; their intervals reflect that sample. Players ignore the score, so real match play (objective (b)) may differ.
* **E7**: the rule was fitted on H1 self-play, n = 4 only; some trump values exceed 1 because they are regression coefficients. The 2400-hand agreement sample assumes H1 bids by the earlier seats.
* **E8**: H1 only, tables not recalibrated for the variant, non-dealers do not adapt; MC was not run under the variant.
* **Sampler**: when rejection sampling gives up (about one constrained world in eight in the experiments) the fallback deal is only approximately uniform, and when the fallback finds no consistent deal the voids are ignored. In the n = 4 experiments this happened in 1876 of 33220400 worlds (0.006%), but in a stress test with random play one last-round state of a 5-player game had 22% of its worlds dealt against known voids (Validation). An exact constrained sampler (matching or backtracking) would remove this.
* **Trump naming** by the dealer after a turned-up Wizard is a fixed convention, not optimized; MC+ (exact endgame search) was not implemented; the example hook is a demonstration only.
* An editing mistake made one tournament run twice (see Validation); the duplicate rows in `out/tournaments_raw.csv` are identical and are dropped by `analyze.py`.

## 8. Compute

Single thread on the shared 2-core machine. The tournament and self-play runs recorded in `out/tournaments_raw.csv` used 25.2 CPU-minutes (including the accidental duplicate); calibration about 3.6, tests, bid comparison, profiling and development trials about 10 more: roughly 39 CPU-minutes in total (the budget was about 45). Speeds: H1 0.23 ms per 4-player game; one MCI:K seat costs about 30 / 58 / 114 / 236 ms per game for K = 5 / 10 / 20 / 40.

