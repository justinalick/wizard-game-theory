> Written by the theory agent of the second round on December 14, 2026 and handed back as text; the coordinator saved it here unchanged apart from this note.

# ext/theory2: exact results on the non-uniqueness of equilibrium in Wizard

Agent: theory2. December 14, 2026. Produced by an AI model; not checked by a human. Every number is in a file in this directory and is reproduced by a command in Section 7.

Labels:

- **[proved]**: follows from an argument given here.
- **[verified exactly]**: integer or rational arithmetic end to end, checked by a verifier that shares no code with the program that found the object.
- **[observed]**: seen in a computation that does not prove it.

Conventions. Seats are numbered 1 to n in bidding order; seat n is the dealer. Suits 0, 1, 2, 3 stand for spades, hearts, diamonds, clubs. "Wizard turned up" means the 60-card deck with 59 unseen cards. Scores are points per round. "Over all deals" multiplies a difference by 4/60, because only the four Wizard turn-ups are affected.

## 1. Headline results

1. **Round 1, Wizard turned up, 4, 5 and 6 players: several equilibria with different seat values. [verified exactly]** Three equilibria per table size were verified by brute force over ordered deals (Section 2). The differences reach 0.32 points given a Wizard turn-up, against 0.05 at a table of three.
2. **A scan of 25 tie-breaking conventions per table size found 16, 12 and 15 different equilibrium value vectors** for 4, 5 and 6 players. Brute-force verified for 4 and 5 players; for 6 players only three of them (Section 2.4).
3. **Three players: a map of one family of equilibria. [verified exactly, on grids]** In the family where every suited dealer names his own suit, 113 of the 225 "subset" conventions are equilibria (14 of 26 up to renaming suits), and 20,769 of 207,025 profiles with weights in twelfths. Seat values range over 18.6555 to 18.7073, 19.4461 to 19.5135 and 24.5182 to 24.5784. The paper's symmetric convention is the worst of these for seats 1 and 2. **The range is over the family searched, not over all equilibria** (Section 3). *Erratum (December 21, 2026): the dealer's maximum 24.5784 is the maximum on the grids searched. The exact maximum over the family is 799220/32509 = 24.5846, reached at a Jester-holder rule off the grids of twelfths and 24ths (`ext/referee2/r1/REPORT.md` Section 2.1, `probe_argmax.log`, `exact_regions.log`).*
4. **A theorem [proved]:** two equilibria with the same bids span a segment of equilibria on which every seat's value is affine. A Jester-holding dealer always scores exactly 20, so every equilibrium with strict bids lies in a continuum. End points and interior points verified for n = 3, 4, 5, 6 (Section 5).
5. **Rounds with card play: exact pure Nash equilibria with different seat values. [verified exactly]** Three-player Wizard at hand size two (Section 4):
   - 7-card deck, whole round: (1594/63, 1616/63, 1730/63) and (1594/63, 1604/63, 1730/63).
   - 8-card deck, whole round: (10393/504, 11395/504, 6535/252) and (10417/504, 3791/168, 13067/504).
   - W11, the paper's deck: two equilibria with different values in the subgame after each of the nine suited turn-ups. After the Jester and the Wizard turn-up no pure equilibrium was found. The whole-round statement follows from the turn-up decomposition and Nash's existence theorem (Corollary D).
   - This answers the paper's open problem (iv) for reduced decks at hand size two. It does not answer it for the 60-card deck.
   - The equilibria differ at kingmaker decisions on the path of play (Section 4.5).

## 2. Round 1, Wizard turned up, n = 3, 4, 5, 6

### 2.1 What is checked

A profile is a dealer rule (for each of his 59 possible cards, a probability for each suit) plus a bid for every seat at every information set (own card, named suit, earlier bids). The verifier checks:

- (i) at every information set of positive probability the bid is the better one at the exact posterior: bid 1 exactly when 7 x wins > 3 x count, in integer deal counts weighted by the dealer rule;
- (ii) for every dealer card, every suit he names with positive probability gives the highest expected score among the four suits, when he bids optimally after hearing the bids the others make for the suit actually named.

This is a Nash equilibrium. It is also sequentially rational wherever a dealer deviation can lead: every suit is named with positive probability, and the verifier confirms that no information set of seats 1 to n-1 is reached only after a dealer deviation ("reachability mismatches: 0"). Bid histories of probability zero get bid 0. They cannot matter, because in round 1 no score depends on another player's bid (paper, Proposition 4).

No exact tie at 3/7 occurs in any of the twelve profiles of this section.

### 2.2 The conventions in words

"Low" means a suited card with which the dealer prefers another suit to his own. In every verified profile such a dealer is **exactly indifferent among the three other suits [verified exactly]**. With another suit as trump he almost never wins, he bids 0, and his chance does not depend on which other suit is trump. This second source of multiplicity does not exist at a table of three, where every suited dealer names his own suit.

| Convention | Jester holder | Wizard holder | Low cards |
| --- | --- | --- | --- |
| A (the paper's) | each suit 1/4 | each suit 1/4 | each other suit 1/3 |
| B | always spades | hearts, diamonds, clubs 1/3 each | each other suit 1/3 |
| B' | always spades | hearts, diamonds, clubs 1/3 each | a low heart, diamond or club always names spades |
| C (n = 3 only) | spades or hearts 1/2 each | diamonds or clubs 1/2 each | none |

The Wizard holder's rule is forced: in B and B' naming spades is strictly worse for him. The own-suit thresholds were found by iterating the dealer's best reply.

| n | Conv. | Dealer names his own suit with | Seat 1 bids 1 on the named suit from | Wizard holder's value: spades / another suit |
| --- | --- | --- | --- | --- |
| 3 | A | any rank | 8 | 27.3019 / 27.3019 |
| 3 | B | any rank | 7 if spades, 9 otherwise | 27.2958 / 27.3503 |
| 3 | C | any rank | 8 after spades or hearts, 9 after diamonds or clubs | 27.3019 / 27.3503 (diamonds, clubs) |
| 4 | A | 4 or higher | 9 | 26.1814 / 26.1814 |
| 4 | B | spades: any rank; others: 4 or higher | 8 if spades, 10 otherwise | 26.0156 / 26.1702 |
| 4 | B' | spades: any rank; others: 5 or higher | 6 if spades, Jack otherwise | 25.9463 / 26.1878 |
| 5 | A | 5 or higher | 10 | 25.0816 / 25.0816 |
| 5 | B | spades: 4 or higher; others: 6 or higher | 9 if spades, Jack otherwise | 24.9220 / 25.0933 |
| 5 | B' | spades: every rank except 9 and 10; others: 7 or higher | 7 if spades, Queen otherwise | 24.7305 / 25.0599 |
| 6 | A | 6 or higher | Jack | 24.1056 / 24.1056 |
| 6 | B | spades: 5 or higher; others: 7 or higher | 10 if spades, Queen otherwise | 23.9568 / 24.0688 |
| 6 | B' | spades: 2 to 7, King, Ace; others: 8 or higher | 8 if spades, Queen otherwise | 23.6046 / 24.0381 |

In B' the own-suit rule for spades is not monotone. With five players a dealer holding the 9 or 10 of spades, and with six players the 8 to Queen of spades, names another suit (1/3 each). The full rules are in `task1_finder.log`; the profiles are `prof_n*.txt`.

### 2.3 Seat values [verified exactly]

Given a Wizard turn-up. Differences are from convention A. Source: `task1_summary.txt`.

**Three players** (reproduces the paper's A, B, C exactly)

| Conv. | Seat 1 | Seat 2 | Seat 3 (dealer) |
| --- | --- | --- | --- |
| A | 1819415/97527 = 18.655501 | 1896515/97527 = 19.446051 | 2396510/97527 = 24.572785 |
| B | 1823645/97527 = 18.698873 | 1901815/97527 = 19.500395 | 2394110/97527 = 24.548176 |
| C | 1822340/97527 = 18.685492 | 633400/32509 = 19.483835 | 2396080/97527 = 24.568376 |
| B - A | +0.043373 | +0.054344 | -0.024609 |
| C - A | +0.029992 | +0.037784 | -0.004409 |
| B - A, all deals | +0.002892 | +0.003623 | -0.001641 |

**Four players**

| Conv. | Seat 1 | Seat 2 | Seat 3 | Seat 4 (dealer) |
| --- | --- | --- | --- | --- |
| A | 4057155/227563 = 17.828711 | 12999005/682689 = 19.040888 | 1883210/97527 = 19.309627 | 5250795/227563 = 23.074028 |
| B | 8259575/455126 = 18.147887 | 8735295/455126 = 19.193136 | 53088745/2730756 = 19.441043 | 354905/15428 = 23.003954 |
| B' | 1162905/65018 = 17.885893 | 26269735/1365378 = 19.239899 | 106963405/5461512 = 19.584944 | 17786285/780216 = 22.796617 |
| B - A | +0.319175 | +0.152247 | +0.131416 | -0.070074 |
| B' - A | +0.057182 | +0.199011 | +0.275317 | -0.277411 |
| B - A, all deals | +0.021278 | +0.010150 | +0.008761 | -0.004672 |
| B' - A, all deals | +0.003812 | +0.013267 | +0.018354 | -0.018494 |

**Five players**

| Conv. | Seat 1 | Seat 2 | Seat 3 | Seat 4 | Seat 5 (dealer) |
| --- | --- | --- | --- | --- | --- |
| A | 45183316/2503193 = 18.050273 | 6797381/357599 = 19.008389 | 96226373/5006386 = 19.220726 | 193732053/10012772 = 19.348493 | 1634563/73986 = 22.092869 |
| B | 44809960/2503193 = 17.901121 | 284969557/15019158 = 18.973737 | 576332971/30038316 = 19.186594 | 387095871/20025544 = 19.330105 | 63165759/2860792 = 22.079815 |
| B' | 44540486/2503193 = 17.793469 | 40940413/2145594 = 19.081156 | 583281337/30038316 = 19.417911 | 49133894/2503193 = 19.628488 | 8649071/395241 = 21.883031 |
| B - A | -0.149152 | -0.034652 | -0.034132 | -0.018388 | -0.013054 |
| B' - A | -0.256804 | +0.072766 | +0.197185 | +0.279995 | -0.209838 |
| B - A, all deals | -0.009943 | -0.002310 | -0.002275 | -0.001226 | -0.000870 |
| B' - A, all deals | -0.017120 | +0.004851 | +0.013146 | +0.018666 | -0.013989 |

**Six players**

| Conv. | Seat 1 | Seat 2 | Seat 3 | Seat 4 | Seat 5 | Seat 6 (dealer) |
| --- | --- | --- | --- | --- | --- | --- |
| A | 1238640500/67586211 = 18.326823 | 428904950/22528737 = 19.038127 | 1481692615/77241384 = 19.182626 | 2606467645/135172422 = 19.282540 | 476217605/24576804 = 19.376710 | 2482398631/115862076 = 21.425463 |
| B | 2461949621/135172422 = 18.213402 | 270492239/14228676 = 19.010359 | 817862797/42686028 = 19.159965 | 264709897/13746348 = 19.256743 | 62807347301/3244138128 = 19.360257 | 7720524397/360459792 = 21.418545 |
| B' | 42702313/2371446 = 18.006867 | 2570164351/135172422 = 19.013970 | 5209947065/270344844 = 19.271487 | 178374443/9164232 = 19.464200 | 2651231635/135172422 = 19.613702 | 5772321301/270344844 = 21.351697 |
| B - A | -0.113421 | -0.027768 | -0.022662 | -0.025797 | -0.016453 | -0.006918 |
| B' - A | -0.319955 | -0.024157 | +0.088860 | +0.181660 | +0.236992 | -0.073766 |
| B - A, all deals | -0.007561 | -0.001851 | -0.001511 | -0.001720 | -0.001097 | -0.000461 |
| B' - A, all deals | -0.021330 | -0.001610 | +0.005924 | +0.012111 | +0.015799 | -0.004918 |

Margins of the verification:

| n | Conv. | Smallest distance of a posterior from 3/7 | Exact ties | Dealer's largest gain | Information sets checked (others + dealer) |
| --- | --- | --- | --- | --- | --- |
| 3 | A / B / C | 1/7315 = 0.000137 / 4/1071 = 0.003735 / 33/3059 = 0.010788 | 0 | 0 | 708 + 320 / 708 + 260 / 708 + 264 |
| 4 | A / B / B' | 1/7315 = 0.000137 / 57/11942 = 0.004773 / 1/623 = 0.001605 | 0 | 0 | 1652 + 672 / 1652 + 539 / 1652 + 481 |
| 5 | A / B / B' | 1049/174405 = 0.006015 / 1181/2806594 = 0.000421 / 281/68684 = 0.004091 | 0 | 0 | 3304 + 1144 / 3304 + 1023 / 3304 + 789 |
| 6 | A / B / B' | 743/213213 = 0.003485 / 541/487179 = 0.001110 / 1/1386 = 0.000722 | 0 | 0 | 5900 + 1792 / 5900 + 1616 / 5900 + 1260 |

The dealer's gain is exactly zero: every suit in every support attains the maximum, compared as integers. In B the four Jester types are exactly indifferent to suits outside their rule; in B' so are the low cards (13, 19 and 22 indifferent types for n = 4, 5, 6).

**[observed]** For 4 players B helps every non-dealer; for 5 and 6 players it hurts them. The sign is not general.

### 2.4 A wider scan [verified exactly for n = 4, 5; finder only for n = 6]

`scan_conventions.sh` tries 5 Jester rules (even; spades only; spades and hearts; three suits; the other three) times 5 low-card rules (even; to spades; lowest-numbered best suit; next suit; highest-numbered), with the Wizard holder on his best suits.

| n | Tried | Reached an equilibrium | Different value vectors | Brute-force verified |
| --- | --- | --- | --- | --- |
| 4 | 25 | 24 | 16 | all 24 |
| 5 | 25 | 18 | 12 | all 18 |
| 6 | 25 | 21 | 15 | A, B, B' only |

The other 12 runs (1, 7 and 4) did not reach a fixed point of the best-reply iteration in 60 steps. Nothing is claimed for them. Width of each seat's range over the equilibria of the scan, Wizard turned up (`scan_ranges.txt`):

| n | Seat 1 | Seat 2 | Seat 3 | Seat 4 | Seat 5 | Seat 6 |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 0.4218 | 0.2182 | 0.2766 | 0.2824 (dealer) | | |
| 5 | 0.2580 | 0.1425 | 0.2381 | 0.3162 | 0.2098 (dealer) | |
| 6 | 0.3634 | 0.0922 | 0.1161 | 0.2078 | 0.2697 | 0.1109 (dealer) |

Over all deals these are 0.006 to 0.028 points. They are ranges over 25 conventions, not over all equilibria.

## 3. Three players: a map of the equilibria after a Wizard turn-up

### 3.1 The family and its characterization

Family F: every suited dealer names his own suit; a Jester holder names suit t with probability j_t; a Wizard holder names suit t with probability w_t.

**Lemma A [proved].** In F, the bids made after suit t is named depend on the dealer rule only through (w_t, j_t). *Proof.* Given that t is named, the dealer holds one of the 13 cards of suit t with weight 1 each, one of 3 Wizards with weight w_t each, or one of 4 Jesters with weight j_t each. Every posterior of seats 1 and 2 is a ratio of deal counts with these weights. The dealer's own posterior does not involve the rule. ∎

**Proposition B [proved].** A member of F, with the bids of forward induction, is an equilibrium if and only if (W) every suit with w_t > 0 has the highest Wizard-holder value among the four suits, and (S) every suited dealer weakly prefers his own suit. *Proof.* A dealer holding a Jester plays last and cannot win, so he scores exactly 20 whatever he names. The other two conditions are the definition. ∎

`r1grid.c` computes one "cell" per pair (w, j) on a grid and applies Proposition B with exact integer comparisons.

### 3.2 The bidding rules that occur [verified exactly on the grids]

The grid of twelfths (13 x 13 cells) and the grid of twenty-fourths (25 x 25) show the same ten bidding rules. By Lemma 2 of Section 5 the set of (w, j) giving one rule is convex.

| Seat 1 bids 1 on the named suit from | Seat 2: lowest trump that bids 1 after a pass / after a bid of 1 | Wizard-holding dealer's value of naming this suit | Example (w, j) |
| --- | --- | --- | --- |
| 9 | 8 / King | 45140/1653 = 27.307925 | (0, 0) |
| 8 | 8 / King | 45130/1653 = 27.301875 | (0, 1/12) |
| 8 | 7 / King | 27.301875 | (1/4, 1/4): convention A |
| 8 | 6 / King | 27.301875 | (1/12, 2/3) |
| 7 | 6 / King | 15040/551 = 27.295826 | (0, 1): spades in B |
| 9 | 8 / Ace | 15070/551 = 27.350272 | (1/3, 0): the other suits in B |
| 9 | 7 / Ace | 27.350272 | (7/12, 1/2) |
| 9 | 9 / Ace | 27.350272 | (2/3, 0) |
| 10 | 9 / Ace | 45200/1653 = 27.344223 | (1, 0) |
| 8 | 7 / Ace | 2380/87 = 27.356322 | (1, 5/6) |

The full maps are in `grid_n3_D12.txt` and `grid_n3_D24.txt`.

Condition (S) never binds. Over all pairs of cells the own suit is better by at least 5/29 = 0.172414 points. The worst case is the 2 of a suit with (w, j) = (3/4, 0). **So for three players a low suited card cannot be made indifferent within F [verified exactly on the grids].** Outside F: the dealer's best-reply iteration, started from rules in which the lowest 1, 2, 4, 6, 9 or all 13 ranks name other suits, returned to the own-suit rule in one or two steps, under A and under B **[observed]**. For four or more players low cards are indifferent (Section 2.2).

### 3.3 How many, and the range of the seat values [verified exactly]

| Conventions searched | Profiles | Exact equilibria | Up to renaming suits |
| --- | --- | --- | --- |
| Jester rule and Wizard rule each "mix evenly on a subset of suits" | 225 | 113 | 14 of 26 |
| all weights multiples of 1/12 | 207,025 | 20,769 | 972 |
| all weights multiples of 1/24 | 8,555,625 | 364,235 | 15,777 |

The 20,769 equilibria in twelfths have 163 different seat-value vectors, and none has an exact tie at 3/7. Of those in twenty-fourths, 40 have one (a suit with w = 1, j = 7/8); there either bid is optimal. One of the 40 was brute-forced (`task2_extremes.log`). By Section 5 the true number of equilibria is infinite.

The 14 classes of subset conventions that are equilibria (exact fractions in `grid_n3_D12.txt`):

| Jester holder names | Wizard holder names | Seat 1 | Seat 2 | Dealer | Seat 1's threshold after spades, hearts, diamonds, clubs |
| --- | --- | --- | --- | --- | --- |
| all four | all four (A) | 18.655501 | 19.446051 | 24.572785 | 8, 8, 8, 8 |
| all four | hearts, diamonds, clubs | 18.661960 | 19.463892 | 24.564941 | 8, 9, 9, 9 |
| all four | diamonds, clubs | 18.668574 | 19.465789 | 24.568376 | 8, 8, 9, 9 |
| all four | clubs | 18.675187 | 19.467686 | 24.571811 | 8, 8, 8, 9 |
| hearts, diamonds, clubs | spades | 18.692055 | 19.489065 | 24.542588 | 10, 8, 8, 8 |
| hearts, diamonds, clubs | spades, clubs | 18.674213 | 19.471804 | 24.568376 | 9, 8, 8, 9 |
| hearts, diamonds, clubs | diamonds, clubs | 18.664780 | 19.467259 | 24.564582 | 9, 8, 9, 9 |
| hearts, diamonds, clubs | clubs | 18.674213 | 19.472163 | 24.568017 | 9, 8, 8, 9 |
| diamonds, clubs | spades, hearts (C) | 18.685492 | 19.483835 | 24.568376 | 9, 9, 8, 8 |
| diamonds, clubs | hearts | 18.693900 | 19.496550 | 24.538794 | 9, 10, 8, 8 |
| diamonds, clubs | clubs | 18.670419 | 19.473633 | 24.564223 | 9, 9, 8, 9 |
| clubs | spades, hearts, diamonds (B) | 18.698873 | 19.500395 | 24.548176 | 9, 9, 9, 7 |
| clubs | hearts, diamonds | 18.698873 | 19.500754 | 24.547818 | 9, 9, 9, 7 |
| clubs | diamonds | 18.707281 | 19.513468 | 24.518236 | 9, 9, 10, 7 |

Range of each seat's expected score over the equilibria found (`task2_ranges.txt`). Both grids give the same minima and maxima.

| Seat | Wizard turned up: minimum | maximum | width | All deals: minimum | maximum | width |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1819415/97527 = 18.655501 | 608155/32509 = 18.707281 | 0.051781 | 4127099/292581 = 14.105834 | 4128109/292581 = 14.109286 | 0.003452 |
| 2 | 1896515/97527 = 19.446051 | 1903090/97527 = 19.513468 | 0.067417 | 5315521/292581 = 18.167690 | 5316836/292581 = 18.172185 | 0.004494 |
| 3 (dealer) | 2391190/97527 = 24.518236 | 799020/32509 = 24.578424 | 0.060188 | 1887856/97527 = 19.357265 | 5664742/292581 = 19.361278 | 0.004013 |

- The minimum of seats 1 and 2 is convention A, and A is the only grid point attaining it.
- The maximum of seats 1 and 2 and the dealer's minimum: the Jester holder always names one suit and the Wizard holder always names one other suit.
- The dealer's maximum: the Wizard holder always names clubs; the Jester holder names clubs with probability 3/4 and each other suit with 1/12. It exceeds A by 0.005639. *Erratum (December 21, 2026): this is the maximum on the grids only. The exact dealer maximum is 799220/32509 = 24.5846, with the Jester holder naming clubs with probability 5/6 and each other suit with 1/18; the table row above and the width 0.060188 are the grid values, the exact width is 6470/97527 = 0.066341 (`ext/referee2/r1/REPORT.md` Section 2.1, `probe_argmax.log`, `exact_regions.log`).*
- The all-deal figures add 4/60 of the difference to convention A's all-deal values, taken from `r1exact/seat_values.csv` and not recomputed here.

**These ranges are over the family F on two grids. It is not proved that they cover every equilibrium.** Not covered: weights off the grid (a maximum could sit at a cell corner off the grid), equilibria in which a suited dealer leaves his own suit, and equilibria that mix bids at an exact tie.

## 4. A game with card play

### 4.1 Games and method

Three-player Wizard at hand size two, round objective, full rules: one card turned up, the dealer names a suit after a Wizard turn-up, sequential bids 0 to 2, two tricks.

| Deck | Cards | Deals per turn-up | Turn-ups |
| --- | --- | --- | --- |
| 2 suits x 2 ranks, 2 Wizards, 1 Jester | 7 | 90 | 7 |
| 3 suits x 2 ranks, 1 Wizard, 1 Jester | 8 | 630 | 8 |
| W11: 3 suits x 3 ranks, 1 Wizard, 1 Jester | 11 | 18,900 | 11 |

**Proposition C (turn-up decomposition) [proved].** The turned-up card is public before any decision. So the round is a chance move followed by one subgame per turned-up card, each of positive probability. A profile is a Nash equilibrium of the round if and only if it is one in every subgame, and a seat's value is the plain average of its subgame values. ∎

Finder (`wz2.c`): exact best-response dynamics in pure strategies, one subgame at a time, from uniformly random pure start profiles. A best response is computed bottom-up over the player's decision levels (suit, bid, card in trick 1; trick 2 is forced). Where a player is indifferent he keeps his current action, so each random start is also a random tie-breaking convention. Payoffs are integers, so every comparison is exact. The finder uses `shared/wizard.h`.

Verifier (`verify_ne.py`): its own rules in Python, written from `shared/RULES.md`. For each player it computes the exact best-response value top-down by partition refinement and checks that it equals the profile value. All 48 profile files pass (`ne7/verify.log`, `ne8/verify.log`, `ne11/verify.log`).

These are Nash equilibria in pure strategies. Sequential rationality off the path of play was not checked.

### 4.2 The 7-card deck, whole round [verified exactly]

Two verified equilibria per turn-up (`task3_summary.txt`). After each suited turn-up: (80/3, 80/3, 80/3), where everybody always makes his bid, and (80/3, 76/3, 80/3).

| Profile | Seat 1 | Seat 2 | Seat 3 (dealer) |
| --- | --- | --- | --- |
| E1: file `_0` after every turn-up | 1594/63 = 25.30159 | 1616/63 = 25.65079 | 1730/63 = 27.46032 |
| E2: as E1, but file `_1` after turn-up a1 | 1594/63 | 1604/63 = 25.46032 | 1730/63 |
| E3: file `_1` after every turn-up | 229/9 = 25.44444 | 1577/63 = 25.03175 | 1751/63 = 27.79365 |

E1 and E2 differ only after a suited turn-up, where nobody chooses trump: E2 - E1 = (0, -4/21, 0). In this deck every card except the turn-up is dealt.

### 4.3 The 8-card deck, whole round [verified exactly]

One card stays hidden. Two verified equilibria for each of the eight turn-ups.

| Profile | Seat 1 | Seat 2 | Seat 3 (dealer) |
| --- | --- | --- | --- |
| E1: file `_0` after every turn-up | 10393/504 = 20.62103 | 11395/504 = 22.60913 | 6535/252 = 25.93254 |
| E2: as E1, but file `_1` after turn-up a1 | 10417/504 = 20.66865 | 3791/168 = 22.56548 | 13067/504 = 25.92659 |
| E3: file `_1` after every turn-up | 3449/168 = 20.52976 | 5659/252 = 22.45635 | 13061/504 = 25.91468 |

E2 - E1 = (1/21, -11/252, -1/168). **[observed]** After turn-up a1, 38 of 40 random starts reached an equilibrium and all 38 value vectors are different (`ne8/search.log`).

### 4.4 W11, the paper's 11-card deck

**After each of the nine suited turn-ups, two exact pure Nash equilibria of the subgame with different seat values [verified exactly].**

| Turn-up | Equilibrium `_0`: seats 1, 2, 3 | Equilibrium `_1`: seats 1, 2, 3 |
| --- | --- | --- |
| a1 | 34771/1890 = 18.39735, 7885/378 = 20.85979, 14993/630 = 23.79841 | 17068/945 = 18.06138, 2621/126 = 20.80159, 44941/1890 = 23.77831 |
| a2 | 18.12328, 20.87937, 23.77354 | 18.27037, 21.00212, 23.78095 |
| a3 | 18.53228, 20.97725, 24.02698 | 18.15714, 20.86984, 23.69630 |
| b1 | 18.02487, 20.80476, 23.66667 | 18.36455, 20.92804, 23.59048 |
| b2 | 18.18730, 20.92063, 23.79101 | 18.17672, 20.90899, 23.75185 |
| b3 | 18.26243, 20.84444, 23.76085 | 18.26032, 20.80317, 23.56561 |
| c1 | 18.43333, 20.92857, 23.72857 | 18.20159, 20.66878, 23.61164 |
| c2 | 18.42646, 20.90582, 23.73915 | 18.19577, 21.12487, 23.70741 |
| c3 | 18.27725, 21.03069, 23.74339 | 18.38095, 20.88571, 23.72169 |

Exact fractions for every row are in `task3_summary.txt`. Averaged over the nine suited turn-ups, the `_0` files give (155608/8505, 177803/8505, 2497/105) = (18.29606, 20.90570, 23.78095) and the `_1` files give (31009/1701, 355307/17010, 201478/8505) = (18.22986, 20.88812, 23.68936). **[observed]** The paper's W11 near-equilibrium has 18.4555, 20.9416, 23.6287 on what I read as the suited turn-ups (the `roots` entries of weight 3/11 in `small/out/w11r2_eq_eval.json`), so these are equilibria of ordinary quality.

**Jester and Wizard turn-up: no pure equilibrium found.** About 17 random starts for the Jester turn-up and about 12 for the Wizard turn-up, 10 of them with randomized update order and partial adoption, never reached a fixed point within 100 to 300 rounds. Whether these two subgames have a pure equilibrium is open. On the 8-card deck the same turn-ups converge less often than suited ones (26 and 18 of 40 starts against 29 to 38).

**Corollary D [proved from verified facts].** The W11 round at hand size two has Nash equilibria with different seat-value vectors. *Proof.* The Jester and Wizard subgames are finite games and have Nash equilibria, possibly mixed (Nash, 1951). Combine any such pair with file `_0` after every suited turn-up; then replace the profile after turn-up a1 by file `_1`. Both are Nash equilibria of the round by Proposition C. Their value vectors differ by one eleventh of the difference in the a1 subgame: (-127/4158, -1/189, -19/10395) = (-0.030544, -0.005291, -0.001828). ∎ The levels of these two equilibria are not known, because the Jester and Wizard subgames were not solved. Their difference is exact.

### 4.5 Where the equilibria differ: kingmaker decisions [verified exactly as counts]

For a pair of verified equilibria A and B of one subgame, `kingmaker_sets.py` counts the trick-1 information sets that are on the path of play in both, where the mover's two cards give him exactly the same payoff sum in A and in B, where A and B play different cards, and where the choice changes an opponent's payoff sum (`task3_kingmaker.txt`).

| Subgame | On path in both | A and B differ | Mover indifferent in both | ... and an opponent's payoff changes |
| --- | --- | --- | --- | --- |
| 7 cards, turn-up a1 | 109 | 51 | 40 | 4 |
| 8 cards, turn-up a1 | 404 | 151 | 122 | 11 |
| W11, turn-up a1 | 4295 | 1372 | 1197 | 174 |
| W11, turn-up b2 | 4324 | 1406 | 1258 | 173 |

Examples; payoff sums over the deals of the information set for seats 1, 2, 3.

- 7 cards, trump a, bids (0, 1, 1), seat 1 on lead with b1 and the Jester: b1 gives (80, 120, 120), the Jester gives (80, 40, 40). One equilibrium leads b1, the other the Jester.
- 8 cards, trump a, bids (1, 0, 1), seat 1 on lead with the Wizard and the Jester: Wizard first gives (390, 260, 390), Jester first gives (390, 20, 70).
- W11, turn-up b2, bids (1, 0, 1), seat 1 on lead with the Wizard and the Jester (139 deals): Wizard first gives (4170, 2510, 3810), Jester first gives (4170, 2120, 3290).

This is the kingmaker position of the paper's Proposition 5 inside whole-round equilibria. The two equilibria of a pair also differ in bids (in 3, 36, 1849 and 650 of the deals of the four subgames above, `task3_differences.txt`), so they are not one equilibrium with a single tie broken differently.

## 5. General statements

Setting: round 1, n players, Wizard turned up. For a suit t write x_t for the vector of the dealer rule's probabilities of naming t, over the 59 cards.

**Lemma 1 (linearity) [proved].** Fix the bids of seats 1 to i-1 after suit t. For seat i < n holding card c after bid history h, the weighted number N of ordered deals consistent with (c, h), and the weighted number W of those that seat i wins, are linear forms in x_t with non-negative integer coefficients that depend only on the bids of the earlier seats. Bid 1 is strictly better exactly when 7W - 3N > 0. *Proof.* Each ordered deal consistent with (c, h) contributes the weight of its dealer card to N and, if seat i wins it, to W. ∎

**Lemma 2 (the weights giving one bidding rule form a convex set) [proved].** Let R be a bid rule for seats 1 to n-1 after suit t. Suppose forward induction gives R, with no posterior equal to 3/7, at two weight vectors, each with at least n positive entries. Then it gives R, again without a tie, at every convex combination. *Proof.* Induction on the seat. Seat 1's forms do not depend on R. A linear form with the same strict sign at two points has it on the segment between them. If the seats before i bid by R on the whole segment, seat i's forms are the same on the whole segment. With at least n positive weights, an information set has positive probability exactly when some assignment of distinct cards to the other non-dealer seats is consistent with it, whatever the weights. ∎

**Theorem 3 (segments of equilibria) [proved].** Let two equilibrium dealer rules induce, after every suit, the same bid rule R without ties, with at least n cards naming each suit with positive probability. Then every mixture of the two rules, with the bids R, is an equilibrium, and each seat's expected score is an affine function of the mixing weight. *Proof.* By Lemma 2 the bids are R along the segment. Given his card the other cards are uniform, so a dealer's expected score from naming t depends only on R. Each suit in the support of either rule is optimal for that card, hence so is each suit in the support of the mixture. A seat's value is the sum over dealer cards c and suits t of the probability that c names t times an expectation that depends only on R, divided by 59. ∎

**Corollary 4 (no equilibrium with strict bids is locally unique) [proved].** The dealer plays last, and a Jester wins only as the first card of an all-Jester trick. So a Jester-holding dealer scores exactly 20 for every suit under every profile. Take an equilibrium whose bids have no tie and change the Jester holder's mixing slightly. The strict inequalities of Lemma 1 survive, the bids stay R, no other dealer type's comparison changes, and the Jester holder is still indifferent. So the equilibria contain a set with non-empty relative interior in the simplex of Jester rules. Along it the dealer's value is constant and the others' values are affine. They change whenever a non-dealer's expected score against a Jester-holding dealer differs between the suits involved. ∎

All twelve equilibria of Section 2 have bids without ties, so each lies in such a continuum.

**Verified instances [verified exactly]** (`task4_segments.log`). The Jester holder names spades with probability 1 - e and hearts with probability e; the Wizard holder names hearts, diamonds, clubs evenly; low cards mix evenly. All three points per table size are verified by brute force and have bid tables identical byte for byte. The interior values equal the affine interpolation of the end values exactly, as Theorem 3 predicts.

| n | e: end, interior, end | Seat 1 at the two ends | Dealer | Seats whose value changes |
| --- | --- | --- | --- | --- |
| 3 | 0, 1/12, 1/4 | 1823645/97527 = 18.698873 and 1822030/97527 = 18.682314 | 2394110/97527 throughout | 1, 2 |
| 4 | 0, 1/48, 1/24 | 8259575/455126 = 18.147887 and 8258665/455126 = 18.145887 | 354905/15428 throughout | 1, 2, 3 |
| 5 | 0, 1/240, 1/120 | 44809960/2503193 = 17.901121 and 672138074/37547895 = 17.900819 | 63165759/2860792 throughout | 1 to 4 |
| 6 | 0, 1/240, 1/120 | 2461949621/135172422 = 18.213402 and 7385749729/405517266 = 18.213157 | 7720524397/360459792 throughout | 1 to 5 |

For n = 3, seat 1 falls by exactly 1615/292581 and seat 2 by 1700/292581 per twelfth, and e = 1/3 is not an equilibrium (`task2_extremes.log`).

Consequences.

- The paper's "at least three" equilibria for three players, and "not examined" for larger tables, become a continuum for every table size from 3 to 6, with seat values that fill intervals.
- The paper's symmetric convention is one point of that set. For three players it is the point of the searched family that is worst for both non-dealers **[verified exactly on the grids]**.

## 6. Verification

| Claim | Finder | Independent verifier | Agreement |
| --- | --- | --- | --- |
| Round 1, 12 profiles, n = 3 to 6 | `r1eq.c`: forward induction; deal counts by inclusion-exclusion over set partitions (own code; the method of `r1exact/wizcount.c`) | `r1verify.c`: brute force over the ordered cards of seats 1 to n-1, dealer in aggregate | verdict and exact seat values identical for all 12 |
| The aggregated brute force itself | | `r1verify ... naive`: all n cards enumerated, stand-alone trick rule | count tables identical for n = 3 and 4, six profiles |
| Convention A, n = 3 to 6 | | `r1exact/seat_values.csv` (repository's solver, read only) | all 18 exact fractions identical |
| n = 3: A, B, C | | paper Appendix A; `referees/final_check` output | identical fractions |
| n = 3 grid | `r1grid.c` (cell by cell) | `check_grid_sample.py`: every 97th of the 20,769 equilibria rebuilt as a full profile and brute-forced | 216 of 216 agree on verdict and exact values |
| Segment points, n = 3 to 6 | `r1eq.c` | `r1verify.c` | 12 of 12 are equilibria; bid tables identical by `cmp` |
| Hand size two, 48 subgame profiles | `wz2.c` on `shared/wizard.h`, bottom-up | `verify_ne.py`: own rules, top-down, exact | 48 of 48 |
| Negative controls | | both verifiers | all three non-equilibria rejected (`negative_controls.log`) |

Brute force for six players: 600,766,320 ordered five-card prefixes per named suit, four suits, standing for 1.3 x 10^11 weighted ordered deals per profile; 15 CPU-seconds each.

Negative controls: the paper's B0 is rejected with a dealer gain of 30/551 points; convention A for four players with one bid flipped is rejected; an 8-card equilibrium with one bid changed is rejected with a gain of 10/7 for seat 1.

`run_task3.sh` was run twice. The second run reproduced all 48 profile files byte for byte (`task3_rerun_check.txt`). The final `r1eq.c` regenerates the 12 round-1 profile files identically.

## 7. Reproduction

Run from `ext/theory2/`. Needs gcc and Python 3 (standard library). Times are user CPU seconds on the shared two-core machine.

| Command | Produces | CPU |
| --- | --- | --- |
| `./run_task1.sh` | Sections 2.2, 2.3: `prof_n*.txt`, `task1_finder.log`, `task1_verify.log`, `task1_summary.txt` | 47 s (45 s for n = 6) |
| `./scan_conventions.sh` | Section 2.4: `scan_conventions.log`, `scan_ranges.txt` | 9 s |
| `./run_task2.sh` | Section 3: `grid_n3_D12.txt`, `grid_n3_D24.txt`, `grid_n3_sample_check.txt`, `task2_extremes.log`, `task2_ranges.txt` | 4 s |
| `./run_task3.sh` | Section 4 search: `ne7/`, `ne8/`, `ne11/` | 74 s (7 cards 2 s, 8 cards 32 s, W11 40 s) |
| `./verify_task3.sh` | Section 4 verification: three `verify.log`, `task3_summary.txt`, `task3_differences.txt`, `task3_kingmaker.txt` | 65 s (51 s for W11) |
| `./run_task4.sh` | Section 5: `task4_segments.log` | 44 s |
| `./negative_controls.sh` | Section 6: `negative_controls.log` | 2 s |

Single profiles: `gcc -O3 -o r1eq r1eq.c; gcc -O3 -o r1verify r1verify.c; ./r1eq 5 J=12,0,0,0 W=auto low=to0 out=p.txt; ./r1verify p.txt`, and `python3 verify_ne.py ne11/p_ub2_m0_0.txt.gz`.

CPU used by this agent in total: about 14 minutes of the 30-minute budget. Of that, 4.3 minutes went into the unsuccessful searches after the Jester and Wizard turn-ups of W11 (commands in the comments of `run_task3.sh`; logs `ne11/search_WJ_attempt2.log` and `ne11/search_WJ_attempt3.log`; the first attempt was stopped by hand and has no log).

## 8. Not done or not verified

1. **Round 1, n = 4, 5, 6: no systematic map.** Only 25 conventions per table size were tried. For six players only A, B, B' and three segment points were brute-forced; the other 18 equilibria of the scan rest on the finder alone. One, seven and four of the 25 runs did not reach a fixed point.
2. **Three players: the ranges are over the family F on two grids.** Not proved to cover all equilibria. Not searched: equilibria where a suited dealer leaves his own suit (seven starting rules tried), and equilibria with mixed bids at an exact tie. It is not proved that the ten bidding rules of Section 3.2 are all that occur in F; a rule living in a region thinner than 1/24 would have been missed.
3. **Exact ties.** Of the 40 grid equilibria with a tie at 3/7, one was brute-forced. Mixing the bid at such a tie was not studied.
4. **W11, Jester and Wizard turn-up: no equilibrium found.** No explicit whole-round W11 profile is delivered. Corollary D uses Nash's existence theorem and gives the difference of two value vectors, not their levels. No mixed equilibrium was computed for any game.
5. **Hand size two: Nash only.** Sequential rationality at information sets off the path was not checked and no refinement was applied. Some of these equilibria may rest on choices a refinement would exclude.
6. **The searches are not exhaustive.** Counts of different value vectors are lower bounds. Nothing is known about the full equilibrium set, or about ranges of seat values, in any hand-size-two game.
7. **Larger games.** W16, W20, the 60-card deck at hand size two, hand size three, and four or more players with card play were not attempted.
8. **Independence of the verifiers.** Finder and verifier were written by the same agent from the same rule text. They share no code and use different algorithms, and convention A agrees with the repository's solver, but a shared misreading of a rule would not be caught. The hand-size-two finder uses `shared/wizard.h`; its verifier does not.
9. **All-deal values** use the repository's exact values for suited and Jester turn-ups; these were not recomputed.
10. **Observations, not theorems:** that A is the worst equilibrium for the non-dealers (three players, grids only); the signs of B - A; that equilibria on the 8-card deck are very numerous.
11. **This report file** was returned as text by the agent, whose tools do not write report files; the coordinator saved it.

## 9. Files

Read first: `task1_summary.txt`, `grid_n3_D12.txt`, `task3_summary.txt`, `task4_segments.log`, `task3_kingmaker.txt`.

| File | Content |
| --- | --- |
| `r1core.h`, `r1eq.c` | round-1 finder: exact forward induction and best-reply iteration for a stated convention |
| `r1verify.c` | round-1 brute-force verifier (aggregated and naive modes) |
| `r1grid.c`, `check_grid_sample.py`, `task2_ranges.py` | three-player family map, its sample check, ranges |
| `prof_n*.txt` | the 12 verified round-1 profiles (dealer rule and every bid) |
| `run_task1.sh`, `task1_table.py`, `task1_finder.log`, `task1_verify.log`, `task1_summary.txt`, `verify_n6.log` | Section 2 (`verify_n6.log`: an earlier run of the three n = 6 verifications, with timings) |
| `scan_conventions.sh`, `scan_conventions.log`, `scan_ranges.py`, `scan_ranges.txt` | Section 2.4 |
| `run_task2.sh`, `grid_n3_D12.txt`, `grid_n3_D24.txt`, `grid_n3_D12_equilibria.txt.gz`, `grid_n3_sample_check.txt`, `task2_extremes.log`, `task2_ranges.txt` | Section 3 |
| `wz2.c`, `run_task3.sh`, `run_task3.time`, `task3_rerun_check.txt` | hand-size-two finder and its runs |
| `verify_ne.py`, `verify_task3.sh` | hand-size-two exact Nash verifier |
| `ne7/`, `ne8/`, `ne11/` | profile files `p_u<turn-up>_m0_<k>.txt` (gzip for W11), `search.log`, `verify.log`, and for W11 the logs of the failed Jester and Wizard attempts |
| `task3_summary.py`, `task3_summary.txt`, `diff_profiles.py`, `task3_differences.txt`, `kingmaker_sets.py`, `task3_kingmaker.txt` | Section 4 |
| `run_task4.sh`, `run_task4.time`, `task4_segments.log` | Section 5 |
| `negative_controls.sh`, `negative_controls.log` | Section 6 |
