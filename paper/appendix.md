# Appendix: tables and methods

Supporting tables for "The game theory of Wizard". Section letters follow the order of the paper.

## A. Round 1: the complete rule for later seats

Suited card turned up. "Top k" counts your own card: at most k − 1 trumps that have not been turned up outrank it. A Wizard bids 1 in every cell unless stated.

**Three players**

| Seat | Nobody has bid 1 | One earlier bid of 1 | Two earlier bids of 1 |
| --- | --- | --- | --- |
| 2 | any trump | top 9 | not possible |
| 3 (dealer) | any trump | top 11 after seat 1's bid; top 5 after seat 2's | top 2; a Wizard still bids 1 and wins 66% |

**Five players**

| Seat | Nobody has bid 1 | One earlier bid of 1, by the bidder's seat | Two or more earlier bids of 1 |
| --- | --- | --- | --- |
| 2 | top 10 | seat 1: top 1 | not possible |
| 3 | any trump | seat 1: top 1; seat 2: top 2 | pass with everything |
| 4 | any trump | seat 1: top 2; seat 2: top 3; seat 3: top 4 | pass with everything |
| 5 (dealer) | any trump | seat 1: top 2; seat 2: top 4; seats 3 and 4: top 5 | pass with everything, except a Wizard after bids 0, 0, 1, 1 |

**Six players**

| Seat | Nobody has bid 1 | One earlier bid of 1, by the bidder's seat | Two or more earlier bids of 1 |
| --- | --- | --- | --- |
| 2 | top 7 | seat 1: no trump bids | not possible |
| 3 | top 9 | seat 1: none; seat 2: top 1 | pass with everything |
| 4 | top 11 | seat 1: none; seat 2: top 1; seat 3: top 2 | pass with everything |
| 5 | any trump | seat 1: top 1; seat 2: top 2; seats 3 and 4: top 3 | pass with everything |
| 6 (dealer) | any trump | seat 1: top 1; seat 2: top 2; seat 3: top 3; seat 4: top 4; seat 5: top 5 | pass with everything |

**The dealer's trump choice with four players, Wizard turned up.** Expected score of naming his own card's suit against another suit, in equilibrium. His best suited card is a middle one, because the bids then tell him most.

| Dealer's card | 2 | 5 | 8 | 10 | Jack | Queen | King | Ace |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Names his own suit | 18.45 | 22.13 | 25.97 | 24.65 | 23.41 | 22.24 | 22.88 | 24.56 |
| Names another suit | 20.00 | 19.45 | 18.70 | 18.07 | 17.71 | 17.33 | 16.92 | 16.47 |

**If nobody used the earlier bids.** Expected round-1 score by seat when every player bids on his prior alone: 14.11, 17.97, 18.45 (three players); 14.87, 17.90, 18.16, 17.95 (four); 16.06, 18.07, 18.19, 18.08, 17.76 (five); 16.99, 18.33, 18.36, 18.25, 18.12, 17.79 (six).

**Other equilibria after a Wizard turn-up, three players.** Convention A is the one used in the paper: a dealer who is indifferent among suits randomizes evenly. Under convention B a dealer holding a Jester always names spades and a dealer holding a Wizard names one of the other three suits at random. Under convention C a Jester holder names spades or hearts at random and a Wizard holder names diamonds or clubs. All three are equilibria, checked in exact arithmetic: every bid is a best response at its posterior and no dealer gains by naming a different suit.

| Quantity | Convention A | Convention B | Convention C |
| --- | --- | --- | --- |
| Seat 1 bids 1 on the named suit from | the 8 | the 7 if spades are named, the 9 otherwise | the 8 after spades or hearts, the 9 after diamonds or clubs |
| Expected score by seat, Wizard turned up | 18.656, 19.446, 24.573 | 18.699, 19.500, 24.548 | 18.685, 19.484, 24.568 |
| All three make their bid, Wizard turned up | 82.7% | 83.4% | 83.3% |
| Dealer holding a Wizard, expected score by named suit | 27.30 for every suit | 27.30 for spades, 27.35 for another suit | 27.30 for spades or hearts, 27.35 for diamonds or clubs |

**Other equilibria after a Wizard turn-up, four to six players.** Three conventions per table size. Each was found by one program, verified by brute force over the ordered deals by a second, and recomputed by a referee's own programs. Under A every indifferent dealer mixes evenly. Under B a Jester holder always names spades, a Wizard holder names one of the other three suits at random, and a dealer whose own card is too low to name picks one of the other three suits at random. B' is B, except that a dealer with a low heart, diamond or club always names spades. Expected score by seat given a Wizard turn-up; the last value in each row is the dealer's.

| Players | Convention | Seat 1 | Seat 2 | Seat 3 | Seat 4 | Seat 5 | Seat 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | A | 17.829 | 19.041 | 19.310 | 23.074 |  |  |
| 4 | B | 18.148 | 19.193 | 19.441 | 23.004 |  |  |
| 4 | B' | 17.886 | 19.240 | 19.585 | 22.797 |  |  |
| 5 | A | 18.050 | 19.008 | 19.221 | 19.348 | 22.093 |  |
| 5 | B | 17.901 | 18.974 | 19.187 | 19.330 | 22.080 |  |
| 5 | B' | 17.793 | 19.081 | 19.418 | 19.628 | 21.883 |  |
| 6 | A | 18.327 | 19.038 | 19.183 | 19.283 | 19.377 | 21.425 |
| 6 | B | 18.213 | 19.010 | 19.160 | 19.257 | 19.360 | 21.419 |
| 6 | B' | 18.007 | 19.014 | 19.271 | 19.464 | 19.614 | 21.352 |

The largest differences from convention A are 0.32 points: seat 1 at a table of four under B, and seat 1 at a table of six under B'. Over all deals multiply by 4/60. Under B the seats before the dealer gain at a table of four and lose at tables of five and six, so the direction is not general. No posterior in these profiles is exactly 3/7; the closest is 1/7315 away. A scan of 25 conventions per table size reached 24, 18 and 21 equilibria with 16, 12 and 15 different vectors of seat values.

**Three players: a family of equilibria.** Every suited dealer names his own suit, and Jester and Wizard holders choose among suits with fixed probabilities. The bids after a suit is named depend on the rule only through the two probabilities with which a Jester holder and a Wizard holder name that suit. Such a rule is an equilibrium without ties exactly when every suit a Wizard holder uses gives him his highest value; a suited dealer always prefers his own suit, by at least 5/29 of a point.

| Rules searched | Number | Equilibria | Up to renaming suits |
| --- | --- | --- | --- |
| Jester and Wizard holders each mix evenly over a subset of suits | 225 | 113 | 14 of 26 |
| All probabilities multiples of 1/12 | 207,025 | 20,769 | 972 |

| Seat | Lowest value, Wizard turned up | Highest | Width | Width over all deals |
| --- | --- | --- | --- | --- |
| 1 | 18.6555 | 18.7073 | 0.052 | 0.0035 |
| 2 | 19.4461 | 19.5135 | 0.067 | 0.0045 |
| 3 (dealer) | 24.5182 | 24.5846 | 0.066 | 0.0044 |

The dealer's highest value is exact. It is attained, for example, when a Wizard holder always names one suit and a Jester holder names that suit with probability 5/6 and each other suit with 1/18, which is off the grid of twelfths; a referee found it. The other five ends are the same on grids of twelfths, 24ths, 36ths, 48ths and 60ths, and all six are exact over the family where no posterior is exactly 3/7: seat 1 from 1819415/97527 to 608155/32509, seat 2 from 1896515/97527 to 1903090/97527, the dealer from 2391190/97527 to 799220/32509. An exact linear program over the ten regions of rules, each an exact polygon, finds them, and each is attained by a profile with no ties that the referee's three engines and `r1verify` accept as an equilibrium (`ext/referee2/r1/x1/`). Mixed bids exactly at 3/7 lie outside the family. The lowest values of seats 1 and 2 are those of convention A. Their highest values, and the dealer's lowest, occur when a Jester holder always names one suit and a Wizard holder always names one other suit.

**Proof of Proposition 7.** Fix the named suit and write x for the dealer's naming rule for that suit: one probability for each card he may hold. (1) Fix the bids of the seats before seat i. For seat i holding a given card after given earlier bids, let N be the number of ordered deals consistent with what he knows, each weighted by the entry of x for the dealer's card, and W the weighted number of those in which he wins the trick. Both are linear in x, and bidding one is strictly better exactly when 7W − 3N > 0. (2) Suppose the same bids, with no ties, are best responses at two rules x and y, each with at least n positive entries. Seat 1's inequalities do not involve other seats' bids. They hold strictly at x and at y, so they hold on the segment between them. If the seats before i bid the same way along the whole segment, seat i's linear forms are the same along it, and the same argument applies. With at least n positive entries, an information set is reached exactly when some assignment of distinct cards to the other seats before the dealer fits it, whatever the weights, so the set of reachable information sets does not change either. (3) Given his card, the dealer's expected score from naming a suit depends only on how the others bid after it, because the other cards are uniformly distributed given his own, and he bids optimally after hearing them. The bids are the same in both equilibria and along the segment, so every suit used by either rule remains optimal for that card. Hence every mixture of the two rules is an equilibrium with the same bids. (4) A seat's expected score is a sum, over the dealer's card and the suit named, of the naming probability times a term that depends only on the bids. So it is linear in the mixing weight. (5) A dealer holding a Jester plays last and cannot win the trick, since a Jester wins only as the first card of a trick of Jesters. He scores 20 whatever he names and whatever the others do. Starting from an equilibrium that meets the conditions, a small enough change in his naming probabilities keeps every strict inequality of step 1 and changes no other dealer's comparison, so the changed profile is again an equilibrium. ∎

The conditions matter. A referee built the profile halfway between conventions A and B for each table size, and none is an equilibrium: for three players a Wizard-holding dealer gains 0.05 points by deviating. All twelve verified profiles meet the conditions, with 13 to 30 cards naming each suit.

The proof gives the continuum and the linearity of seat values in the mixing weight. It does not by itself show that the values differ along a segment. Exact segments do. At each table size from three to six, two equilibria with identical bids and different dealer rules were verified in exact arithmetic, together with a point between them, by one to three of a referee's engines, and the seat values change between the ends. For three players seat 1 moves from 1823645/97527 = 18.6989 to 1822030/97527 = 18.6823 and seat 2 changes as well, while the dealer's value stays 2394110/97527. For four players seat 1 moves from 18.1479 to 18.1459, for five from 17.9011 to 17.9008 and for six from 18.2134 to 18.2132, and every seat before the dealer changes. The differences are small, as Section 5.3 says.

## B. Small games

**Convergence on W16 at hand size two.** NashConv of the average strategy by iteration: 2.89 (1), 0.0144 (50), 0.0094 (100), 0.0051 (200), 0.0025 (400), 0.0014 (600), 0.00089 (800), 0.00061 (1,000), 0.00048 (1,283). The whole run took 409 CPU-seconds.

**Different near-equilibria of W16, each with its own certificate.**

| Run | NashConv | Seat 1 | Seat 2 | Seat 3 |
| --- | --- | --- | --- | --- |
| Linear CFR, uniform start | 0.00048 | 17.206 | 19.974 | 23.390 |
| Linear CFR, random start 1 | 0.00102 | 17.018 | 19.911 | 23.335 |
| Linear CFR, random start 2 | 0.00267 | 16.977 | 19.880 | 23.335 |
| Discounted CFR, uniform start | 0.00066 | 17.199 | 19.937 | 23.385 |

Reach-weighted distance between the profiles, on a scale from 0 to 2: 0.008 to 0.035 in the bidding and 0.13 to 0.26 in the card play.

**Cross-play on W16.** One player of the row's type sits with two players of the other type.

| Player and company | Seat 1 | Seat 2 | Seat 3 |
| --- | --- | --- | --- |
| Equilibrium player among equilibrium players | 17.21 | 19.97 | 23.39 |
| Open-hand search among equilibrium players | 16.45 | 18.09 | 19.45 |
| Open-hand search among open-hand search | 15.27 | 17.33 | 19.19 |
| Equilibrium player among open-hand search | 16.25 | 18.78 | 22.57 |
| Bid-weighted search among equilibrium players | 16.35 | 19.12 | 22.60 |

**Loss of a best responder who may not condition on the others' bids, W16.**

| Seat | Blind throughout | Blind when bidding only | Blind when playing only |
| --- | --- | --- | --- |
| 1 | 0.21 | 0 | 0.21 |
| 2 | 1.64 | 1.12 | 0.50 |
| 3 | 4.03 | 3.52 | 0.42 |

**Exact pure Nash equilibria at hand size two (Section 6.6).** Pairs with different seat values after the same turn-up, both still equilibria after the dealer's strictly dominated first-trick cards are corrected. In W11 the cards of a suit are low, middle and high.

| Deck | Turned-up card | First equilibrium, seats 1 / 2 / 3 | Second equilibrium |
| --- | --- | --- | --- |
| 7 cards | Jester | 26.222 / 26.333 / 26.667 | 26.667 / 26.667 / 26.667 |
| 8 cards | Jester | 19.222 / 21.444 / 23.921 | 18.365 / 21.048 / 23.460 |
| W11 | middle card of the first suit | 18.123 / 20.879 / 23.774 | 18.270 / 21.002 / 23.781 |
| W11 | high card of the first suit | 18.532 / 20.977 / 24.027 | 18.157 / 20.870 / 23.696 |
| W11 | middle card of the second suit | 18.187 / 20.921 / 23.791 | 18.177 / 20.909 / 23.752 |
| W11 | high card of the second suit | 18.262 / 20.844 / 23.761 | 18.260 / 20.803 / 23.566 |
| W11 | middle card of the third suit | 18.426 / 20.906 / 23.739 | 18.196 / 21.125 / 23.707 |

The three suits of W11 are interchangeable, so the suit of the turned-up card only labels which run found the pair. Of the 48 profiles found, 6 of 14 on the 7-card deck, 5 of 16 on the 8-card deck and 14 of 18 on W11 remain equilibria after the correction. The profile files give an action at every information set that can be reached when at most one seat deviates, which is all a Nash check needs; any completion is an equilibrium with the same values. As plain Nash equilibria the whole-round profiles of the two smallest decks have seat values 25.302 / 25.651 / 27.460 and 25.302 / 25.460 / 27.460 on 7 cards, and 20.621 / 22.609 / 25.933 and 20.669 / 22.565 / 25.927 on 8 cards, but each of these contains a turn-up whose play cannot be supported without a dominated card.

**Larger decks at hand size two, by turned-up card (Section 6.7).** NashConv given the turned-up card, with the number of iterations in brackets. A deck total weights the three by the chance of each turn-up.

| Deck | Suited card | Wizard | Jester |
| --- | --- | --- | --- |
| W20 | 0.0004 (200) | 0.0039 (150) | 0.0013 (250) |
| W24 | 0.0036 (260) | 0.0082 (20) | 0.0065 (40) |
| W28 | 0.0016 (150) | 0.0153 (20) | 0.0058 (40) |
| W32 | 0.0019 (40) | 0.0104 (20) | 0.0109 (20) |
| W36 | 0.0034 (20) | 0.0079 (20) | 0.0163 (20) |
| 24 cards with four Wizards and four Jesters | 0.0032 (80) | 0.0166 (20) | 0.0071 (400) |
| Real deck, 60 cards | 0.0028 (40) | not run | 0.0039 (60) |

One iteration of the suited game cost 0.06 CPU-seconds on 20 cards, 0.65 on 36 and 4.2 on the real deck. A fit to timing runs on 20 to 44 cards gives a cost proportional to the deck size to the power 4.04, and predicted 5.8 seconds for the real deck.

**The real deck at hand size two, three players (Section 6.7).**

| Quantity | Suited card turned up | Jester turned up |
| --- | --- | --- |
| Expected score, seats 1 / 2 / 3 | 14.35 / 18.55 / 20.55 | 15.23 / 15.60 / 16.44 |
| Makes his bid, seats 1 / 2 / 3 | 66.1% / 81.2% / 86.5% | 60.8% / 79.4% / 83.4% |
| All three make their bid | 45.7% | 50.4% |
| Seat 1 bids 0 / 1 / 2 | 33.9% / 50.7% / 15.4% | 21.1% / 12.1% / 66.8% |
| Seat 2 bids 0 / 1 / 2 | 50.5% / 39.9% / 9.6% | 72.2% / 15.7% / 12.1% |
| Seat 3 bids 0 / 1 / 2 | 52.5% / 36.9% / 10.6% | 81.3% / 9.0% / 9.7% |
| Bids sum to less than / exactly / more than two | 23.4% / 53.5% / 23.2% | 8.3% / 71.4% / 20.3% |

**The real deck: the first bidder's mean bid after a suited turn-up (Section 9.7).** Trumps are ranked from 1, the lowest, to 12 among those still unseen. A mean of 1.00 or 2.00 means that every such hand bids 1 or 2. A Wizard beside any trump bids 2 and a Jester beside any trump bids 1.

| Hand, by rank of the trump | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Trump and a side card below the Ace | 1.00 | 1.00 | 1.00 | 1.00 | 1.17 | 1.25 | 1.25 | 1.33 | 1.42 | 1.42 | 1.47 | 1.50 |
| Trump and a side Ace | 1.00 | 1.00 | 1.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |
| Two trumps, by the higher one |  | 1.00 | 1.00 | 1.00 | 1.50 | 1.74 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 | 2.00 |

| Hand, by rank of the side card | 2 to 10 | Jack | Queen | King | Ace |
| --- | --- | --- | --- | --- | --- |
| Wizard and a side card | 1.00 | 1.00 | 1.00 | 2.00 | 2.00 |
| Jester and a side card | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 |
| Two side cards of one suit, by the higher one | 0.00 | 0.19 | 0.40 | 0.55 | 0.75 |
| Two side cards of different suits, by the higher one | 0.00 | 0.52 | 1.00 | 1.00 | 1.00 |

**A nine-card and a twelve-card game round by round (Section 6.8).** M9 has three suits of two ranks, M12 three suits of three ranks; both have two Wizards and one Jester. Rounds 3 and 4 of M12 were not computed.

| Game and round | Hand size | NashConv | Seat values | All three make their bid |
| --- | --- | --- | --- | --- |
| M9, round 1 | 1 | 0 | 18.01 / 19.74 / 21.03 | 67.7% |
| M9, round 2 | 2 | 0.00020 | 19.58 / 22.42 / 26.78 | 72.9% |
| M9, round 3 (last) | 3 | 0.00101 | 29.89 / 29.14 / 28.38 | 94.5% |
| M12, round 1 | 1 | 0 | 16.85 / 19.33 / 20.60 | 64.9% |
| M12, round 2 | 2 | 0.00001 | 18.65 / 21.25 / 24.77 | 65.7% |

**Exact NashConv of simple strategies by hand size (Section 6.8).** All three seats use the strategy. D10 has two suits of four ranks, one Wizard and one Jester.

| Deck | Strategy | Hand size 1 | Hand size 2 | Hand size 3 |
| --- | --- | --- | --- | --- |
| M9 | Open-hand search | 4.70 | 9.55 | 8.95 |
| M9 | Open-hand search, deals weighted by the bids | 0.70 | 2.69 | 5.21 |
| M9 | Static heuristic | 3.72 | 15.43 | 59.32 |
| D10 | Open-hand search | 5.09 | 6.81 | 5.56 |
| D10 | Open-hand search, deals weighted by the bids | 0.27 | 1.41 | 3.06 |
| D10 | Static heuristic | 5.16 | 13.77 | 35.70 |

## C. Full game

**Card value by suit length, four players.** Share of such cards that win their trick, by the number of cards held in the card's own suit.

| Card | Hand size | 1 in suit | 2 | 3 | 4 to 5 | 6 or more |
| --- | --- | --- | --- | --- | --- | --- |
| Side Ace | 4 to 7 | 0.51 | 0.41 | 0.32 | 0.24 | 0.23 |
| Side Ace | 8 to 11 | 0.73 | 0.65 | 0.57 | 0.46 | 0.33 |
| Side Ace | 12 to 15 | 0.80 | 0.76 | 0.68 | 0.57 | 0.40 |
| Side King | 8 to 11 | 0.42 | 0.43 | 0.38 | 0.31 | 0.20 |
| Trump 10 | 8 to 11 | 0.37 | 0.48 | 0.60 | 0.70 | 0.76 |
| Trump 7 | 8 to 11 | 0.12 | 0.22 | 0.34 | 0.49 | 0.59 |
| Trump 2 | 8 to 11 | 0.05 | 0.10 | 0.16 | 0.28 | 0.41 |

**Search against three heuristic players, by set of deals.** Focal player minus the heuristic in the same chair, points per round, with the number of games in parentheses. Each seed is an independent set of deals.

| Focal player | Seed 1001 | Other seeds | Pooled |
| --- | --- | --- | --- |
| Uniform deals, K = 10 | +0.15 ± 0.44 (1,500) | +0.53 ± 0.43 (1,500); +0.72 ± 0.31 (3,000) | +0.53 ± 0.22 (6,000) |
| Bid-informed, K = 5 | +0.18 ± 0.43 (1,500) | +0.69 ± 0.43 (1,500); +1.00 ± 0.31 (3,000) | +0.72 ± 0.22 (6,000) |
| Bid-informed, K = 10 | +2.09 ± 0.31 (3,000) | +2.66 ± 0.31 (3,000) | +2.38 ± 0.22 (6,000) |
| Bid-informed, K = 20 | +3.59 ± 0.50 (1,000) | +4.24 ± 0.36 (2,000) | +4.02 ± 0.29 (3,000) |
| Bid-informed, K = 40 | +4.70 ± 0.94 (300) | +5.52 ± 0.49 (1,000) | +5.33 ± 0.44 (1,300) |
| Search play, heuristic bids, K = 10 | +1.93 ± 0.35 (2,000) | +2.58 ± 0.34 (2,000) | +2.25 ± 0.25 (4,000) |
| Search bids, heuristic play | +0.12 ± 0.27 (2,000) | +0.17 ± 0.27 (2,000) | +0.14 ± 0.19 (4,000) |

Every margin is lower on the seed-1001 deals. Those rows share the same deals and the same baseline games, so this is one sampling fluctuation, not seven: the heuristic scored 22.1 to 22.7 points per round in the focal chair there, against 21.6 to 22.1 on the other sets, while the search players' own scores are about the same on both. The numerical referee's separate runs on further seeds gave +0.82 ± 0.43 for uniform deals (1,500 games), +0.88 ± 0.43 for K = 5 (1,500 games) and +2.59 ± 0.24 for K = 10 (4,800 games).

**Returns to search, paired on common deals.** Points per round, one search player among three heuristic players.

| Comparison | Games | Difference |
| --- | --- | --- |
| Bid-informed K = 10 minus uniform K = 10 | 4,500 | +1.90 ± 0.25 |
| K = 10 minus K = 5 | 4,500 | +1.70 ± 0.25 |
| K = 20 minus K = 10 | 1,000 | +1.58 ± 0.49 |
| K = 40 minus K = 20 | 300 | +1.11 ± 0.91 |
| Search play with heuristic bid, minus search bid with heuristic play | 2,000 | +1.81 ± 0.37 |

**Other table sizes, heuristic self-play.**

| Players | Points per round by bidding position, first to dealer | Table underbid / even / overbid | All make their bid |
| --- | --- | --- | --- |
| 3 | 24.19, 22.85, 26.35 | 23% / 42% / 35% | 19.9% |
| 4 | 20.74, 21.19, 21.89, 23.37 | 33% / 41% / 26% | 20.2% |
| 6 | 17.81, 18.27, 18.61, 19.05, 19.39, 19.78 | 55% / 32% / 13% | 18.6% |

The three-player heuristic needed a damped calibration and is probably weaker than the four-player one. One bid-informed search player (K = 10) gains 7.9 ± 1.0 points per round over it and 2.2 ± 0.6 over the six-player heuristic, each on a single set of deals.

**Bid surplus by hand size, four heuristic players.**

| Hand size | Underbid | Even | Overbid | All four make their bid |
| --- | --- | --- | --- | --- |
| 1 | 26.8% | 52.0% | 21.2% | 50.6% |
| 2 | 39.8% | 39.0% | 21.1% | 28.6% |
| 5 | 40.6% | 38.5% | 20.9% | 19.2% |
| 10 | 33.4% | 37.9% | 28.6% | 14.6% |
| 14 | 20.4% | 46.5% | 33.2% | 17.9% |
| 15 (no trump) | 20.7% | 57.9% | 21.4% | 19.6% |

**Returns to search at 40 to 160 sampled deals (Section 7.8).** One search seat among three H1 players, minus H1 in the same chair on the same deals, in points per round. Two new sets of deals.

| Sampled deals per decision | First set of deals | Second set | Pooled | Games |
| --- | --- | --- | --- | --- |
| 40 | 5.65 ± 0.81 | 5.23 ± 0.81 | 5.44 ± 0.57 | 800 |
| 80 | 5.96 ± 0.77 | 6.46 ± 0.80 | 6.21 ± 0.55 | 800 |
| 160 | 7.34 ± 1.02 | 7.10 ± 0.95 | 7.22 ± 0.69 | 500 |

Paired on common deals, the step from 40 to 80 is 0.77 ± 0.48, from 80 to 160 1.23 ± 0.57 and from 40 to 160 1.84 ± 0.58. The two single steps share the 80-deal runs and are not independent readings. With 160 deals the engine caps the pool of deals sampled for a bid at 4,096. A referee rebuilt the engine without the cap and found no effect on 140 games (difference 0.05 ± 1.00).

**A second-generation heuristic (Section 7.8).** H2 is H1 with tables refitted to 46,000 rounds of search self-play. Each row is the focal player minus the field's own player in the same chair on the same deals.

| Focal player and field | Points per round | Games |
| --- | --- | --- |
| H2 among three H1 | −0.11 ± 0.09 | 20,000 |
| H1 among three H2 | 0.13 ± 0.09 | 20,000 |
| Search with 10 deals built on H1, among three H1 | 2.24 ± 0.30 | 3,000 |
| Search with 10 deals built on H2, among three H2 | 2.52 ± 0.29 | 3,000 |
| Search with 20 deals built on H1, among three H1 | 4.06 ± 0.36 | 2,000 |
| Search with 20 deals built on H2, among three H2 | 4.26 ± 0.36 | 2,000 |
| Search with 20 deals built on H2, among three search players with 10 deals | 0.86 ± 0.60 | 800 |

The last row is the best of four exploiters tried against the search players on the same deals. The other three, H1, H2 and a 10-deal search built on H2, lost 0.6 to 0.8 points, each ± 0.6.

## D. The match game in miniature

**Ties.** The match solver gives each of k players tied for the highest final score a utility of 1/k. Proposition 6 counts a tie as a loss, and so does the solver's tie-as-loss option. Solved with that option, M6 reaches a different profile, with gains of 0.0426, 0.0001 and 0.0001 percentage points by starting seat, 0.0427 in total (the brute force agrees to 5 × 10^-13); in 21.9% of matches a player who can no longer win decides who does, against 6.1% with split ties.

**M6: eight runs (Section 8.6).** Win probability by starting seat, and the total gain of a best response in percentage points of win probability, summed over the three starting seats. Under convention R a player who can no longer win plays his expected-score strategy; under convention U he plays at random.

| Run | Convention | First bidder | Second seat | First dealer | Total gain |
| --- | --- | --- | --- | --- | --- |
| Main run | R | 31.57% | 30.69% | 37.75% | 0.0001 |
| Random start 1 | R | 31.33% | 31.01% | 37.67% | 0.0952 |
| Random start 2 | R | 31.54% | 30.08% | 38.39% | 0.0094 |
| Random start 3 | R | 31.21% | 30.94% | 37.85% | 0.0003 |
| Linear weighting | R | 31.46% | 30.49% | 38.05% | 0.0043 |
| Uniform start | U | 31.42% | 30.76% | 37.82% | 0.0001 |
| Random start 1 | U | 31.21% | 30.89% | 37.90% | 0.0000 |
| Random start 2 | U | 31.24% | 30.42% | 38.34% | 0.0001 |

**M9: the certified run.** Win probability by starting seat is 37.39% / 31.85% / 30.76%, and 37.42% / 31.88% / 30.78% for a best-responding player, so the gains are 0.028 / 0.024 / 0.024 percentage points, 0.076 in total over the three starting seats. The last round was computed for all 295 score positions that can arise, 183 of which are reached.

**M9: how bids differ from expected-score bids.** "Differs" is the total-variation distance between the match profile's bid distribution and the expected-score one at the same decision, averaged with the weights of the match profile's own play; for a pure strategy it is the share of decisions at which the bid differs. "Higher" and "Lower" are the probabilities that a bid drawn from the match profile is above or below an independent draw from the expected-score profile, so with mixed strategies they need not add up to "Differs".

| Round | Bidder's position | Differs | Higher | Lower |
| --- | --- | --- | --- | --- |
| 1 | all level | 0.9% | 0.3% | 0.6% |
| 2 | sole leader | 5.0% | 2.4% | 2.6% |
| 2 | trailer | 8.2% | 4.9% | 3.4% |
| 3 | sole leader | 33.8% | 15.0% | 19.0% |
| 3 | tied for the lead | 45.1% | 25.7% | 19.5% |
| 3 | trailer | 39.7% | 23.9% | 16.2% |

**M6: the cost of playing for points, and its range.** With the points strategy as computed, a points player among match players loses 3.55 / 3.21 / 3.05 percentage points by starting seat. Over all ways of completing that strategy at decisions that points players never reach among themselves, a referee found losses from 1.70 to 10.89, from 2.57 to 4.16 and from 2.29 to 9.75. For M9 the computed losses are 10.7 / 12.3 / 6.4 and the range was not computed.

## E. Reproducibility

All code and raw outputs are in the repository that accompanies this paper. One rule implementation (a C header) is shared by every component and was checked against an independent implementation on 300,000 random tricks.

| Component | What it contains | Compute used |
| --- | --- | --- |
| Rules | shared C header, rule text, engine test | seconds |
| Round 1 | exact solver in integers and fractions, brute-force and Monte Carlo validation, a second independent replication for three and four players | about 16 minutes, mostly brute force |
| Small games | public-tree regret minimization, exact best response, independent brute-force evaluator, baselines | about 36 CPU-minutes |
| Full game | engine, players, calibration, tournaments on two or three independent sets of deals, pooling and pairing scripts, analysis | about 62 CPU-minutes |
| Match level | match-aware bidder, lead statistics | about 60 CPU-minutes |
| Theory | numerical checks of each proposition and of the kingmaker position; exact check of three round-1 equilibria after a Wizard turn-up | seconds |
| Referee checks | each referee's own recomputation code and its outputs | not timed |

The second round, December 14, 2026:

| Component | What it contains | Compute used |
| --- | --- | --- |
| Literature, second pass | search log, sources, corrections to Section 3 | none |
| Round-1 theory and exact equilibria with card play | exact finders and brute-force verifiers, profile files | about 14 CPU-minutes |
| Small games | solver for any hand size, brute force, M9, M12 and D10 results | about 34 CPU-minutes |
| Match game | solver with exact best response over the match, brute force for M6 | about 31 CPU-minutes |
| Larger decks | modified hand-size-two solver, certificates up to 36 cards | about 29 CPU-minutes |
| Real deck | suited and Jester turn-ups, bid tables | about 22 CPU-minutes, 4 GB |
| Tournaments | extended engine, search with 40 to 160 deals, second-generation heuristic | about 48 CPU-minutes |
| Referee checks | five referees' own programs, logs and reports | about 33 CPU-minutes |

Everything ran on two CPU cores on December 13 and 14, 2026. Every experiment is seeded.
