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

## D. Reproducibility

All code and raw outputs are in the bundle delivered with this paper. One rule implementation (a C header) is shared by every component and was checked against an independent implementation on 300,000 random tricks.

| Component | What it contains | Compute used |
| --- | --- | --- |
| Rules | shared C header, rule text, engine test | seconds |
| Round 1 | exact solver in integers and fractions, brute-force and Monte Carlo validation, a second independent replication for three and four players | about 16 minutes, mostly brute force |
| Small games | public-tree regret minimization, exact best response, independent brute-force evaluator, baselines | about 36 CPU-minutes |
| Full game | engine, players, calibration, tournaments on two or three independent sets of deals, pooling and pairing scripts, analysis | about 62 CPU-minutes |
| Match level | match-aware bidder, lead statistics | about 60 CPU-minutes |
| Theory | numerical checks of each proposition and of the kingmaker position; exact check of three round-1 equilibria after a Wizard turn-up | seconds |
| Referee checks | each referee's own recomputation code and its outputs | not timed |

Everything ran on two CPU cores on December 13, 2026. Every experiment is seeded.
