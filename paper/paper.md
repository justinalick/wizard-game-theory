# The game theory of Wizard: an exact opening-round solution, small-game equilibria and computational play

Dec 13, 2026 · @Justin Alick

**Abstract.** Wizard is a trick-taking card game for three to six players in which each player bids the exact number of tricks he will take. We ask what optimal play is and how much of it can be computed. Three results are exact. First, the score-maximizing bid for a given trick distribution satisfies an explicit marginal condition; in its simplest case a single doubtful trick should be bid when it is more than 3/7 likely. Second, optimal play is not unique with three or more players: we exhibit a position in which an indifferent player decides which opponent makes his bid. Third, round 1 is solved for every table size, including what later bidders infer from earlier bids and which suit the dealer should name; the solution is unique except after a Wizard turn-up, where it depends on how an indifferent dealer breaks ties. Two results are computational. On decks of 11 to 20 cards we compute three-player near-equilibria at hand size two whose total exact best-response gain is at most 0.0005 points per round on 11 and 16 cards and 0.006 on 20; runs from different starting points reach profiles with different seat values. Open-hand search is exploitable there: on the 16-card deck a best-responding seat gains 1.5 to 4.0 points per round against it, mostly because the search ignores what the bids reveal. In the full 60-card game with four players, a search player that samples deals in proportion to the likelihood of the bids outscores a calibrated heuristic by 2.4 to 5.3 points per round with 10 to 40 sampled deals per decision, a margin specific to that opponent, whose play the search also uses as its model. Bidding for the win in the final round alone raises a player's share of games won from 24.6% to 27.5%. The full game remains unsolved. We state what is proved, what is certified and what is only measured.

## 1. Introduction

Wizard rewards predicting your own trick count, not taking tricks. In each round a player bids a number, scores 20 points plus 10 per trick if he takes exactly that many, and loses 10 points per trick of error otherwise. Hands are hidden, there are three to six players, and the hand size grows from one card in the first round to the whole deck in the last. This paper asks what optimal play is in such a game, and how much of it can be computed.

The answer has four parts.

1. **Optimal play is not one thing.** With three or more players equilibria exist but need not agree. We exhibit a position in which an indifferent player decides which opponent makes his bid (Section 4.5). In small games, solver runs from different starting points reach near-equilibria whose seat values differ by far more than their certified error (Section 6.3). That is evidence of the same thing for rounds with card play, not a proof. For round 1 it is exact: at a table of three there are several equilibria with different seat values (Section 5.3). The useful questions are which strategies are equilibria and how far other strategies are from one.
2. **Round 1 is solved exactly.** For three to six players we give an equilibrium in full: what every seat bids with every card after every sequence of earlier bids that can occur, and which suit the dealer names when a Wizard is turned up. With a suited card or a Jester turned up, 56 deals in 60, the equilibrium outcome is unique. After a Wizard turn-up it depends on how an indifferent dealer breaks ties; we report the even-handed convention, and an alternative checked for three players moves the seat values by less than 0.004 points (Section 5). The first bidder's rule is one inequality. Later seats read the bids, which raises the chance that the whole table makes its bid from 42–49% to 52–56%.
3. **Small versions of Wizard are solved numerically.** On decks of 11 to 20 cards, with three players and two-card hands, we compute profiles whose total exact best-response gain is at most 0.0005 points per round on 11 and 16 cards and 0.006 on 20, and we measure exactly how exploitable simpler strategies are. Open-hand search, the standard method for trick-taking games, can be exploited for 1.5 to 4.0 points per round by a single seat on the 16-card deck, 7.3 summed over the three seats, and two thirds of that is failure to read the bids (Section 6).
4. **The full game is measured, not solved.** With four players, a search player that reads the bids outscores a calibrated heuristic by 2.4 to 5.3 points per round as its sample grows from 10 to 40 deals per decision. Each doubling added 1.1 to 1.7 points; the increments fall in the point estimates but not beyond their intervals, and the last doubling still added about a point. Bidding for the win in the last round alone raises a player's share of games won from 24.6% to 27.5% (Sections 7 and 8).

Two general results underlie these. The optimal bid for a known trick distribution is fixed by an explicit marginal condition (Proposition 1). And the value of a hand is convex in its trick distribution (Proposition 2), which is why information and position are worth points: the dealer's seat is worth 2.7 to 5.3 points more than the first bidder's in round 1, and 2.6 points per round over a whole four-player game of heuristic self-play.

Section 2 states the rules and the formal game. Section 3 reviews earlier work. Section 4 gives the theory. Sections 5 to 8 report the exact, certified and simulated results in that order. Section 9 turns them into advice for a human player, and Section 10 lists what remains open.

## 2. Rules and formal model

We analyze the standard rules of the US Games Systems rulebook. Variants are treated separately and flagged.

| Element | Rule used in this paper |
| --- | --- |
| Deck | 60 cards: four suits of 13 ranks (2 low, Ace high), 4 Wizards, 4 Jesters |
| Players and rounds | n = 3 to 6 players; 60/n rounds (20, 15, 12, 10); round r deals r cards to each player |
| Seats | Seat 1 sits left of the dealer, bids first and leads the first trick; seat n is the dealer and bids last. The deal rotates each round, so a seat is a bidding position and each player's chair takes every seat in turn |
| Trump | One card is turned up after the deal. A suited card fixes trump. A Jester means no trump. A Wizard lets the dealer name a trump suit after seeing his hand and before the bidding; he may not choose no trump. The last round has no trump |
| Bidding | Public and sequential. A bid is an integer from 0 to r. The sum of bids is unconstrained |
| Following suit | The led suit is the suit of the first non-Jester card, if that card is suited. A player holding the led suit must play it, or a Wizard, or a Jester. A void player may play anything. If the first non-Jester card is a Wizard, nobody has to follow |
| Trick winner | The first Wizard played; otherwise the highest trump; otherwise the highest card of the led suit; if only Jesters are played, the first Jester. The winner leads the next trick |
| Scoring | An exact bid scores 20 plus 10 per trick taken. A missed bid loses 10 per trick of error |

**Variants.** Two published variants restrict the last bidder. Under the optional Canadian rule of the US rulebook, a dealer who is the sole leader may not make the bids sum to the number of tricks, except that he may always bid zero. Under AMIGO's plus/minus one, the bids may never sum to the number of tricks; AMIGO tournaments apply it only to deals with at least two tricks. Official tournaments of Wizard Cards International, which use the Canadian rule, and of AMIGO play ten deals per game at every table size; below six players that is a selection of the 60/n deals. Unless stated, results below are for the base game.

The round score of a player who bids b and takes x tricks is

```latex
s(b,x)=\begin{cases}20+10\,b & \text{if } x=b\\[2pt] -10\,|x-b| & \text{if } x\neq b\end{cases}
```

**The round game.** Fix n and r. Chance deals the hands and the turned-up card. The round is then an extensive-form game with imperfect information and perfect recall: an optional trump choice by the dealer, n public bids, and r tricks of n plays. A player's information set is his hand, the turned-up card, the trump suit, and every bid and card played so far.

**Two objectives.** Under the *round objective* each player maximizes his expected round score. This is a general-sum game: total points are not conserved. Under the *match objective* each player maximizes the probability of holding the highest total after the last round. The two objectives prescribe different play, most visibly near the end of a game (Section 8).

**Notation.** Bids are b\_1, ..., b\_n in seat order and x\_i is the number of tricks seat i takes, so the x\_i sum to r. The *bid surplus* is D = b\_1 + ... + b\_n − r. A table is overbid when D > 0, underbid when D < 0 and even when D = 0.

**Size of the game.** The number of distinct deals in round r is 60! / ((r!)^n (60 − nr − 1)!) while a card is turned up, and 60! / (r!)^n in the last round, when every card is dealt. Each deal is followed by up to (r+1)^n bid sequences and up to (r!)^n lines of play.

| Players | Deals, round 1 | Deals, round 2 | Deals, round 3 | Deals, last round |
| --- | --- | --- | --- | --- |
| 3 | 1.2 × 10^7 | 2.4 × 10^11 | 1.3 × 10^15 | 5.8 × 10^26 (r = 20) |
| 4 | 6.6 × 10^8 | 3.4 × 10^14 | 2.5 × 10^19 | 2.8 × 10^33 (r = 15) |
| 5 | 3.6 × 10^10 | 4.3 × 10^17 | 4.0 × 10^23 | 3.3 × 10^38 (r = 12) |
| 6 | 1.9 × 10^12 | 5.0 × 10^20 | 5.3 × 10^27 | 3.6 × 10^42 (r = 10) |

Round 1 has no play decisions and can be solved exactly. From round 2 on, the tree outgrows tabular methods quickly, which is why Sections 6 and 7 use a reduced deck and sampling.

## 3. Related work

We found no earlier work that computes an equilibrium, a best response or an exploitability number for Wizard, or for any exact-bid game with hidden hands and three or more players. Two earlier computations treat two-player relatives of its ancestor Oh Hell. Littman et al. (2006) compute subgame-perfect equilibria of an open-handed two-player Oh Hell with four and five cards a hand, and report more than one equilibrium in 30% and 52% of random deals. Waitman (2025) computes optimal strategies for a two-player zero-sum variant of Contract Whist, the British name of Oh Hell, by linear programming; we read its abstract only. The search covered the academic indexes, theses, code repositories and player forums; it could not query DBLP or Google Scholar, and its first pass missed both of those, so the claim is "none found", not "none exists".

**Wizard and its relatives.** Ken Fisher of Toronto devised Wizard in the mid-1980s by adding eight cards to Oh Hell, and first published it in 1986 ([publisher history](https://www.usgamesinc.com/The-Development-of-Wizard-Card-Game.html)). The academic treatments are learning papers. Backhus et al. (2013, 2014) trained a reinforcement learner and report 25.7% and then 26.7% of games won at a table of four, which is chance level; in the 2014 report the opponents are three copies of a rule-based player. Schumacher and Pleines (2022) trained deep Q-networks in self-play. They report that bid and result agree in 66% to 87% of rounds depending on the round, and that one trained agent wins 80% of games against three rule-based agents. Their environment treats a turned-up Wizard or Jester as no trump, so the dealer's choice studied in Section 5 does not arise. They also observe that the points objective is not strictly competitive. An unpublished course project (Waters et al., 2019) chooses the bid that maximizes expected score under a predicted trick distribution, and Cohensius et al. (2020) do the same for Spades. Proposition 1 writes that rule out as a marginal condition; the idea is theirs. Solinas et al. (2023) use Oh Hell as a test bed for sampling histories, not as a game to solve.

**Earlier analysis of the first deal.** Neustifter (2016), in a diploma thesis, tabulates the chance that selected cards win the first trick, by seat, for three players and a fixed trump suit, and gives no bidding rule. Her values for suited cards in the first two seats equal ours to the printed digit. Her third-seat values for a side-suit card are lower than ours, by exactly the deals in which the second player holds a plain card of another suit. The 3/7 break-even and card thresholds for the first bidder appear in a 2023 reply on the publisher's [community forum](https://www.wizardcards.com/viewthread.php?tid=3880), reproduced on [Wikipedia](<https://en.wikipedia.org/wiki/Wizard_(card_game)>). That analysis covers seat 1 only, ignores what bids reveal and the dealer's trump choice, and its five-player threshold does not follow from its own formula. Section 5 gives an equilibrium in full: every seat, every bid history that can occur, the trump choice, in exact arithmetic.

**Search under hidden information.** Strong programs for Bridge and Skat sample deals consistent with what is known and solve each as an open-hand game (Ginsberg, 2001; Buro et al., 2009). Frank and Basin (1998) showed why that is not optimal in principle, and Long et al. (2010) why it works in practice. Information-set tree search (Cowling et al., 2012) and max^n (Luckhardt and Irani, 1986; Sturtevant and Korf, 2000) extend search to hidden information and to several self-interested players. Section 6 measures how exploitable sampled open-hand search is in a Wizard small enough to check.

**Equilibrium computation.** Counterfactual regret minimization converges to equilibrium in two-player zero-sum games (Zinkevich et al., 2007; Lanctot et al., 2009; Tammelin, 2014). With three or more players the guarantee is lost (Risk and Szafron, 2010; Gibson, 2014), although the method underlies superhuman six-player poker (Brown and Sandholm, 2019). We therefore certify every computed profile by its exact best-response gain. Open-hand trick-taking is PSPACE-complete in general (Bonnet et al., 2013), with tractable single-suit cases (Kahn et al., 1987; Wästlund, 2005).

**Foundations.** Equilibria exist in finite games (Nash, 1951), in behavior strategies under perfect recall (Kuhn, 1953). The Wizard score is a scoring function for a point forecast of one's own trick count in the sense of Gneiting (2011). Convexity of the value of a decision problem in beliefs, and hence the value of information, goes back to Blackwell (1953).

**Contests and kingmakers.** In models of contests with a choice of risk, a leader plays safe and a trailer gambles (Cabral, 2003; Anderson and Cabral, 2007), and rank-order prizes can push every contestant toward too much risk (Hvide, 2002). When fewer than half of the contestants win, more variance pays (Gaba et al., 2004), which fits a Wizard match. Nijssen (2013) names the kingmaker problem of multi-player games. The tournament regulations of Wizard Cards International and of AMIGO answer it by decree: players must bid honestly and keep playing for their own result ([Wizard Cards International](https://www.wizardcards.com/viewthread.php?tid=191); [AMIGO](https://blog.amigo-spiele.de/wp-content/uploads/2026/04/Turnierrichtlinien_Wizard_2026.pdf)).

## 4. Theory

Six results organize the rest of the paper. Each was checked numerically; the scripts are listed in the appendix.

### 4.1 The optimal bid

The score splits into a bonus for the exact count and a penalty for distance: s(b, x) = (20 + 10b) · 1{x = b} − 10 |x − b|.

**Proposition 1 (optimal bid).** Let X be a player's trick count, with p\_k = P(X = k) and F(k) = P(X ≤ k). Then

```latex
\mathrm{EV}(b)=(20+10b)\,p_b-10\,\mathbb{E}|X-b|,
\qquad
\Delta(b)=\mathrm{EV}(b+1)-\mathrm{EV}(b)=(30+10b)\,p_{b+1}-(20+10b)\,p_b+10\,\bigl(1-2F(b)\bigr).
```

Raising the bid from b to b + 1 pays exactly when Δ(b) > 0. EV(b) need not be single-peaked, so the best bid is the one with the highest EV over all b, not the first b at which Δ(b) turns negative. For p = (0.45, 0.05, 0.50), EV is −1.5, −8.0 and 10.5 at bids 0, 1 and 2.

*Proof.* E|X − (b+1)| − E|X − b| = P(X ≤ b) − P(X > b) = 2F(b) − 1. Substitute. ∎

Four consequences follow.

1. **The 3/7 rule and its extension.** With k certain tricks and one doubtful card that wins with probability q, count the doubtful card exactly when q > (3 + k) / (7 + 2k). The threshold is 3/7 = 42.9% for k = 0, then 44.4%, 45.5%, 46.2%, and tends to 1/2. It is always below one half.
2. **Ties go up, below the median.** If the next count is at least as likely (p\_{b+1} ≥ p\_b) and at most half of the distribution lies at or below b (F(b) ≤ 1/2), then Δ(b) ≥ 10 p\_b + 10(1 − 2F(b)) ≥ 0 and the higher bid is at least as good. At the median or above it this can fail: for p = (0.2, 0.2, 0.3, 0.3) the counts 2 and 3 are equally likely and the better bid is 2.
3. **Hit rates trade against bid size.** If misses are by one trick, EV(b) = (30 + 10b) h\_b − 10, where h\_b is the probability of making bid b. A bid of b + 1 beats b when h\_{b+1} / h\_b > (3 + b) / (4 + b): 0.75 from 0 to 1, 0.80 from 1 to 2, 0.83 from 2 to 3. The break-even hit rate of a bid is 1 / (3 + b).
4. **Neither mode, median nor mean.** A flat bonus for an exact hit would be maximized by the mode, and the distance penalty alone by the median (Gneiting, 2011). The Wizard rule combines the two with a bonus that grows with the bid. In 2,400 simulated hands the expected-score bid was never below the median or the mode, and exactly one above when they differed (Section 7.3).

The distribution of X depends on the bid, because a player steers toward his target. Since playing for b + 1 is at least as good for that target as any other line, Δ(b) computed under the b-targeted distribution understates the gain from raising, holding the opponents' behavior fixed.

### 4.2 The value of a hand is convex

**Proposition 2 (convexity).** The value V(p) = max\_b Σ\_k p\_k s(b, k) is convex and piecewise linear in the trick distribution p.

*Proof.* V is a maximum of functions linear in p. ∎

Two consequences. First, by Jensen's inequality, more information never lowers the expected score of a bidder whose opponents' strategies are held fixed: conditioning on earlier bids, or on cards already played, weakly raises it (Blackwell, 1953). When the others react to what a player is known to know, that guarantee is lost. Second, a player who can choose among trick distributions prefers polarized ones. With one trick at stake,

```latex
V(q)=\max\{\,20-30q,\;40q-10\,\},\qquad V(0)=20,\quad V(1)=30,\quad \min_q V(q)=V(3/7)=50/7\approx 7.1 .
```

A card that wins 3 times in 7 is the worst card to hold. This drives the dealer's trump choice in Section 5.

### 4.3 Bid surplus decides whether everyone can succeed

**Lemma 3 (conflict).** Let D be the bid surplus. Then Σ\_i |x\_i − b\_i| ≥ |D|. If D ≠ 0 at least one player misses his bid. The total score of the table is at most 20n + 10r, with equality exactly when every player makes his bid, which requires D = 0.

*Proof.* The x\_i sum to r, so Σ (x\_i − b\_i) = −D, and the triangle inequality gives the first claim. Each player who makes his bid scores 20 + 10 x\_i and each who misses scores below zero, which bounds the total. ∎

The bidding therefore selects the kind of game the play will be. An even table can end with all players satisfied. An uneven table has a guaranteed victim, and the play is a contest over who it is.

### 4.4 Round 1 is strategically trivial and informationally rich

**Proposition 4 (round 1).** Under the round objective in round 1:

1. once trump is fixed, a player's payoff depends only on his own bid and the deal, never on another player's bid;
2. in every perfect Bayesian equilibrium each seat bids 1 when his posterior probability of winning the trick exceeds 3/7 and bids 0 when it is lower, where the posterior conditions on the turned-up card, the trump suit, his card and all earlier bids;
3. when a suited card or a Jester is turned up, the equilibrium outcome is unique up to exact ties at 3/7; when a Wizard is turned up it need not be, because a dealer who is indifferent among suits can break the tie in more than one way, and his rule changes what the others infer from the suit he names;
4. a dealer who turns up a Wizard names the suit that maximizes E\[V(q)\], where q is his posterior after hearing the other bids.

*Proof.* Each player holds one card and must play it, so the trick is decided by the deal and the trump suit. Statement 1 follows, and with it each seat's bid is a single-agent decision under his beliefs. Proposition 1 gives the 3/7 threshold. When the turned-up card fixes trump, beliefs follow from Bayes' rule and are computed seat by seat, because each earlier bid is a known function of that seat's card and history. Nothing else is free, which gives the first half of statement 3. When a Wizard is turned up, the first bidder's belief depends on the dealer's trump rule. The dealer's value is the expectation of V at his posterior, so he ranks suits by E\[V(q)\]. But a dealer holding a Jester cannot win the trick and scores the same whatever he names, and different ways of resolving that indifference can induce different beliefs and bids, to which the other dealers must again best-respond. Section 5.3 exhibits such equilibria for three players. ∎

No player can gain by a misleading bid in round 1, since no other player's bid affects his score. The dealer's trump choice is the only action that enters another player's payoff directly. Under the match objective statement 1 fails, because other players' scores matter.

### 4.5 With three or more players, optimal play is not unique

**Proposition 5 (kingmaker).** There are positions in which a player is indifferent between two plays under the round objective and his choice decides which opponent makes his bid.

*Example.* No trump, two tricks left, C on lead. A holds ♠A and ♦3 and needs one more trick. B holds ♥A and ♦4 and needs two. C holds ♠2 and ♥2 and needs none.

| C leads | Play | A | B | C |
| --- | --- | --- | --- | --- |
| ♠2 | A must win with ♠A; B discards ♥A, then wins the last trick with ♦4 over ♦3 | makes bid | one short | makes bid |
| ♥2 | B must win with ♥A, then wins the last trick with ♦4 | one short | makes bid | makes bid |

C scores the same either way, so both leads, and every mixture of them, are equilibrium play. An exhaustive search of the position confirms the table. ∎

Equilibria exist (Nash, 1951), but with three or more players they need not share a value and their strategies are not interchangeable. "Optimal play" therefore means one of two things: a best response to how the table actually plays, or an equilibrium selected by a stated convention. This paper reports equilibria and measures how far other strategies are from one.

The example is a position, not a whole round. Two further results bear on whole rounds. Round 1 with three players has several equilibria with different seat values, verified in exact arithmetic (Section 5.3). For rounds with card play the evidence is numerical (Section 6.3).

### 4.6 The match objective turns the last round into a threshold problem

**Proposition 6 (last round).** Suppose the gain g that a player needs in the final round to finish first is known and does not depend on his own bid or play, and count a tie as a loss. A bid of b then wins with probability P(X = b, 20 + 10b > g) + P(X ≠ b, −10 |X − b| > g). If g ≥ 0 the second term vanishes: he wins only by making his bid exactly with 20 + 10b > g, so his best bid is the one with the highest hit probability among bids b > (g − 20) / 10. If g < 0 he also wins after missing by fewer than |g| / 10 tricks.

*Proof.* A missed bid scores below zero and a made bid scores 20 + 10b. ∎

A trailing player faces a *minimum bid* and expected score is irrelevant to him. A leading player holds an *error budget* and should choose the bid least likely to exhaust it. In a real final round g is not known in advance and moves with the play, because a trick one player takes is a trick his rivals do not. The proposition gives the shape of the problem. The bidder of Section 8 estimates each bid's chance of winning by simulation, and that section measures how early in a game this matters.

## 5. Exact solution of round 1

Round 1 has a perfect Bayesian equilibrium for every table size from three to six in which every bid is a pure function of what the bidder knows, computed here in exact rational arithmetic. With a suited card or a Jester turned up, which covers 56 of every 60 deals, its outcome is the only equilibrium outcome. With a Wizard turned up there can be others, which differ in how an indifferent dealer chooses among suits; Section 5.3 exhibits them for three players.

**Method.** Bids follow from forward recursion on exact posteriors (Proposition 4). Each posterior is a ratio of two integer counts of card assignments consistent with the earlier bids. When a Wizard is turned up, the dealer's trump rule and the other players' beliefs must agree with each other. We enumerated all 8,192 pure rules of the form "name my own suit when my card has one of these ranks" and found exactly one fixed point for each n, under the convention that the dealer randomizes evenly among suits he is indifferent between. No information set has an exact tie at 3/7.

**Validation.** The solver equals brute-force enumeration of every ordered deal for n = 3 and 4, of four turn-up configurations with 600 million deals each for n = 5, and of reduced decks for n = 5 and 6. A Monte Carlo simulation of the equilibrium reproduces every statistic for all n within sampling error. A second implementation, written independently for this paper, reproduces the n = 3 and 4 seat values for suited and Jester turn-ups to every printed digit.

### 5.1 The first bidder

Let H be the number of unseen cards of your suit that outrank your card: in the trump suit, or in the suit you lead when there is no trump. Those H cards and the four Wizards beat you, and the other players hold n − 1 of the 58 unseen cards. Seat 1 bids 1 with a Wizard, and with a trump (or, without trump, any suited card) exactly when

```latex
\binom{54-H}{n-1}\bigg/\binom{58}{n-1}>\frac{3}{7},
\qquad\text{that is}\qquad H\le 10,\ 6,\ 4\quad\text{for}\quad n=4,\ 5,\ 6 ,
```

and always when n = 3.

| Players | Trump, suited turn-up | Side suit, suited turn-up | No trump (Jester turn-up) | Named suit, Wizard turn-up (even tie-breaking) | Hands that bid 1 |
| --- | --- | --- | --- | --- | --- |
| 3 | any trump | Jack or higher | any suited card | 8 or higher | 48.5% |
| 4 | 4 or higher | never | 4 or higher | 9 or higher | 28.4% |
| 5 | 8 or higher | never | 8 or higher | 10 or higher | 20.6% |
| 6 | 10 or higher | never | 10 or higher | Jack or higher | 16.7% |

The trump thresholds drop by one rank when the turned-up trump outranks your card, because that card is out of play. A Jester never bids 1. After a Wizard turn-up the bar is higher: the dealer chose the suit and probably holds it.

&#91;embedded content: Exact enumeration of all deals · 4 players, suited card turned up, averaged over the rank of the turned-up card\]

A side-suit Ace on lead is a pass with four or more players. Counting it as a trick with four players costs 4.0 points in expectation.

### 5.2 Later seats read the bids

The table gives the complete rule for four players after a suited turn-up. "Top k" counts your own card: at most k − 1 trumps that have not been turned up outrank it. A Wizard bids 1 in every cell unless stated.

| Seat | Nobody has bid 1 | One earlier bid of 1 | Two earlier bids of 1 |
| --- | --- | --- | --- |
| 2 | any trump | one of the top 3 trumps | not possible |
| 3 | any trump | one of the top 4 trumps | pass with everything, Wizard included |
| 4 (dealer) | any trump | one of the top 4 trumps, top 5 if seat 1 passed | pass with every trump; pass with a Wizard too if seats 1 and 2 were the bidders |

Three patterns recur. The appendix lists the thresholds for three, five and six players.

1. **Passes are evidence.** After a round of passes the last seats bid on any trump: every later seat at tables of three and four, seats 3 to 5 at a table of five, seats 5 and 6 at a table of six. With three or four players the dealer's lowest trump is then a certain winner; with five and six players it wins 89% and 75% of the time.
2. **One earlier bid of 1 silences most trumps.** With four or more players only the top one to five trumps still bid, depending on the table size and on who bid; at a table of six, no trump bids behind a bid of 1 from seat 1 until seat 5. With three players the effect is weaker: the top nine trumps still bid in seat 2, and the dealer bids on the top eleven behind seat 1's bid and on the top five behind seat 2's.
3. **Two earlier bids of 1 silence nearly everything.** With four players a Wizard behind two bids of 1 wins between 36% and 45% of the time, on either side of the 3/7 line.

Who bid matters. With four or more players an early bid of 1 is the stronger signal, since seat 1 bids only on strength while a late seat behind passes bids on any trump. With three players it is the reverse, because seat 1 bids 1 on nearly half of his hands. With a Jester turned up and four or more players, only Wizards bid 1 after seat 1, so such a bid shows a Wizard for certain and a later Wizard passes.

### 5.3 The dealer's trump choice

When a Wizard is turned up the dealer names his own card's suit unless the card is very low.

| Players | Equilibrium rule: name your own suit with | Rule if the dealer could not hear the bids | Dealer's expected score, Wizard turned up |
| --- | --- | --- | --- |
| 3 | any rank | 8 or higher | 24.57 |
| 4 | 4 or higher | Jack or higher | 23.07 |
| 5 | 5 or higher | King or higher | 22.09 |
| 6 | 6 or higher | Ace only | 21.43 |

The gap between the two rules is the value of bidding last. Take four players and a dealer holding a 7. As trump it wins 56% of the time, worth 12.4 points to a dealer who bids on that prior, against 19.0 points for naming another suit and bidding zero. But the dealer hears three bids first. After three passes his 7 wins with probability 0.958, and after any bid of 1 it cannot win. He is almost perfectly informed, and naming his own suit is worth 24.9 points. This is Proposition 2 at work: a polarized posterior is worth more than a middling prior.

**Other equilibria after a Wizard turn-up.** A dealer holding a Jester cannot win the trick and scores 20 whatever he names. The table assumes that he, like a dealer holding a Wizard, picks a suit at random. Suppose instead that with three players a Jester-holding dealer always names spades and a Wizard-holding dealer names one of the other three suits at random. Every bid is still a best response at its posterior and no dealer can gain by naming a different suit, so this is also an equilibrium, verified in exact arithmetic. Seat 1 now bids on the 7 or higher when spades are named and on the 9 or higher otherwise, instead of the 8 in every suit. The seat values after a Wizard turn-up become 18.70, 19.50 and 24.55 instead of 18.66, 19.45 and 24.57, and over all deals they move by 0.003, 0.004 and −0.002 points.

The Wizard turn-up results in this section are therefore the equilibrium selected by the symmetric convention, and at a table of three it is one of at least three (Appendix A). Larger tables were not examined for others. The differences are small, but they show that even the simplest round of Wizard has no unique value.

### 5.4 Seat values and the value of listening

The dealer's seat is worth 2.7 to 5.3 points more than the first bidder's in round 1.

| Players | Expected score by seat, first bidder to dealer | Dealer minus seat 1 | Dealer's gain from using the bids | Bids sum to 1 | All players make their bid |
| --- | --- | --- | --- | --- | --- |
| 3 | 14.11, 18.17, 19.36 | 5.26 | 0.91 | 55.6% | 52.4% |
| 4 | 14.87, 18.50, 19.20, 19.67 | 4.81 | 1.72 | 58.5% | 54.9% |
| 5 | 16.06, 18.47, 19.06, 19.35, 19.71 | 3.65 | 1.95 | 59.5% | 55.6% |
| 6 | 16.99, 18.59, 18.93, 19.18, 19.42, 19.71 | 2.72 | 1.92 | 60.5% | 56.1% |

If every player ignored the earlier bids and bid on his prior alone, all players would make their bid in 42% to 49% of deals instead of 52% to 56%. Listening is what lets the table coordinate on an even bid total.

### 5.5 Forcing the dealer to break an even table

Some rule sets forbid the dealer from making the bids sum to the number of tricks. Applied to round 1 with all other strategies unchanged, that restriction would bind in 56% to 61% of deals and cut the dealer's expected score from 19.4–19.7 points to 1.7–2.5 points, a loss of 16.9 to 18.1 points. The published versions avoid this. The Canadian rule of the US rulebook applies only to a dealer who is the sole leader, so it cannot bind in the first deal. The AMIGO tournament guidelines apply plus/minus one only to deals with at least two tricks.

## 6. Small-game equilibria

Three-player Wizard on reduced decks can be solved numerically at hand size two. The profiles reported here have a total exact best-response gain of 0.0004 to 0.0005 points per round on 11 and 16 cards and 0.006 on 20. They show what near-equilibrium play looks like once cards must be chosen, and how far simpler strategies are from it.

### 6.1 Games, method and certificate

The quality measure is NashConv: the sum over the three seats of what each could gain by switching to an exact best response, in points per round. An exact equilibrium has NashConv zero.

| Game | Deck | Deals at hand size 2 | Information sets | NashConv, hand size 1 | NashConv, hand size 2 |
| --- | --- | --- | --- | --- | --- |
| W11 | 3 suits × 3 ranks, 1 Wizard, 1 Jester | 207,900 | 1.03 million | 0 (exact) | 0.00037 |
| W16 | 3 suits × 4 ranks, 2 Wizards, 2 Jesters | 7,207,200 | 4.90 million | 0 (exact) | 0.00048 |
| W20 | 4 suits × 4 ranks, 2 Wizards, 2 Jesters | 48,837,600 | 19.5 million | not run | 0.0059 |

The solver is linear counterfactual regret minimization on the public tree, with reach probabilities held as vectors over private hands. Regret minimization has no convergence guarantee with three players, so nothing is claimed from the algorithm. Each profile is certified afterward by an exact best-response computation over the full tree. Hand size three was not attempted.

Four checks passed. A two-player zero-sum version of W11 converges to NashConv below 0.0001. At hand size one the solver reproduces the posterior rule of Section 5 at every reachable information set, 410 in W11 and 657 in W16. A separate brute-force evaluator over all 7,207,200 deals of W16 reproduces values and best-response values to eight decimals; the W20 profile has no such independent check. The open-hand search baseline was re-derived from its definition in a second language and matched at every information set sampled.

### 6.2 Equilibrium play at hand size two

The figures are for W16.

| Quantity | Seat 1 | Seat 2 | Seat 3 (dealer) |
| --- | --- | --- | --- |
| Expected score | 17.21 | 19.97 | 23.39 |
| Makes his bid | 75% | 84% | 91% |
| Bids 0 / 1 / 2 | 41.7% / 48.3% / 9.9% | 45.4% / 45.1% / 9.5% | 43.0% / 45.1% / 11.9% |

The bids sum to the two tricks in 65.8% of deals, to less in 15.9% and to more in 18.2%. All three players make their bid in 58.9% of deals.

- **Bidding is pure.** Fewer than 0.2% of bid decisions are mixed. Proper mixing occurs in about 2% of opening leads and about 1% of the second player's plays.
- **First bidder.** Wizard plus trump bids 2, always with the top trump and 94% of the time with another. Wizard plus a side card or a Jester bids 1. Jester plus trump bids 1, always with the top trump and 89% of the time with another. Two trumps bid 2 only when they are the top two. Nobody bids zero with a Wizard.
- **The dealer bids the residual.** Holding two trumps below the top one, he bids 2 after two zero bids and 1 when one trick has been claimed. When two tricks have been claimed his mean bid is 0.32, and when three have, zero.
- **Wizard timing depends on the bids.** A leader with a Wizard and a low side card who has bid 1 leads the low card when the dealer has bid zero, and the Wizard when the dealer has bid 1. Beside a side Ace he leads the Wizard. Beside a trump, a rare holding at a bid of 1, he keeps it back.
- **Zero-bidders unload.** A player who bid zero throws his stronger card under a Wizard 92% to 99% of the time when the choice matters.

### 6.3 Different runs reach different near-equilibria

Runs from different starting points and with different regret-minimization variants converge to different profiles, each certified separately. The total best-response gain is 0.0007 to 0.0027 points per round for the three alternative W16 profiles and 0.0013 to 0.0089 for the seven alternative W11 profiles. Seat values differ across profiles by up to 0.23 points in W16 and 0.26 in W11, about 85 and 45 times the larger certificate error of the two profiles compared. Bidding is nearly identical across profiles; card play is not. Fixing the convention at kingmaker decisions, where the card cannot change the mover's own trick count, moves the seat values by about 0.1 point.

This is what Proposition 5 would look like at the scale of a whole round. It is numerical evidence, not a proof: an approximate equilibrium need not lie near an exact one, so two approximate equilibria with different values do not establish two exact ones.

### 6.4 How exploitable simpler strategies are

Each row is a strategy used by all three players in W16, with exact best responses against it.

| Strategy | NashConv | Best-response gain, seats 1 / 2 / 3 | Own score, seats 1 / 2 / 3 |
| --- | --- | --- | --- |
| Uniformly random | 51.7 | 14.9 / 17.5 / 19.3 | 0.5 / 0.1 / −0.1 |
| Static heuristic: independent card values, target-seeking play | 15.8 | 4.8 / 4.3 / 6.6 | 11.6 / 14.2 / 15.9 |
| Open-hand search over all consistent deals, weighted equally | 7.27 | 1.55 / 1.76 / 3.96 | 15.3 / 17.3 / 19.2 |
| Open-hand search, deals weighted by the likelihood of the bids | 2.50 | 1.35 / 0.71 / 0.44 | 16.2 / 19.1 / 22.5 |
| Computed equilibrium | 0.0005 | below 0.0003 each | 17.2 / 20.0 / 23.4 |

Open-hand search is the method behind strong Bridge and Skat programs, here run exhaustively rather than by sampling. Its NashConv is similar on the other decks: 5.35 on W11 and 7.57 on W20. NashConv sums the gains of all three seats; one seat alone can gain 1.55, 1.76 or 3.96 points per round on W16. Most of the weakness is in the bidding: deviations in bids alone recover 0.8, 1.2 and 3.3 of those points. In self-play the equal-weight version underbids in 32.5% of deals and all three players make their bid in only 39.2%, against 58.9% in equilibrium.

### 6.5 The value of reading bids

A best responder who is forbidden to condition on the other players' bids loses 0.21, 1.64 and 4.03 points in seats 1, 2 and 3 of W16. About 62% of the dealer's 6.2-point edge over the first bidder is information carried by the bids. Weighting the search's deals by the bids removes 66% of its exploitability on W16 and 74% on W11. The lesson for the full game is direct: a player who treats the bids only as targets, and not as evidence about the hands, gives up most of what separates search from equilibrium.

## 7. Computational play in the full game

In the full four-player game a search player that reads the bids outscores a calibrated heuristic by 2.4 to 5.3 points per round with 10 to 40 sampled deals per decision, and its edge was still growing at the largest search size we could afford. None of the players in this section is an equilibrium strategy, and the search's rollouts assume the very heuristic it is tested against. Every number is relative to the population it was measured in.

### 7.1 Players and engine

| Player | Bidding | Card play |
| --- | --- | --- |
| Random | uniform on 0 to r | uniform over legal cards |
| Naive | number of Wizards and Aces, plus one for the trump King | wins tricks while short of the bid, then plays low |
| Heuristic | a trick probability per card from self-play tables (hand size, seat, card class, suit length), shifted by the earlier bids; the bid then follows Proposition 1 | one-step lookahead on an independent-card model that targets the bid, with card counting |
| Search, uniform deals | each candidate bid tried in 4K sampled deals | each legal card tried in K sampled deals that respect hand sizes and known voids, finished by heuristic rollouts for all seats |
| Search, bid-informed | as above | as above, with deals sampled in proportion to the likelihood of the observed bids |

The engine shares its rule code with the exact solver of Section 5 and plays a four-player heuristic game in 0.23 ms. Players receive only public information and their own hand, and sampled deals overlap the true hidden hands at chance level. A Wizard turn-up is handled by a fixed convention: the dealer names his longest suit.

### 7.2 Strength

One focal player sits with three others for full games of 15 rounds. Each set of deals is replayed with the field's own player in the focal chair, so the comparison is paired: same cards, same chair, same opponents. Intervals are 95%. Each row with a search player among heuristic players pools two or three independent sets of deals, because two sets can differ by half a point for every player tested on them (Appendix C). The last row is a single set.

| Focal player, against three of | Games | Focal minus field player in the same chair, points per round | Games won (chance 25%) |
| --- | --- | --- | --- |
| Random, against naive | 20,000 | −28.3 ± 0.15 | 0.0% |
| Naive, against heuristic | 20,000 | −19.2 ± 0.12 | 0.1% |
| Heuristic, against naive | 20,000 | +18.6 ± 0.13 | 93.0% |
| Search with uniform deals, K = 10, against heuristic | 6,000 | +0.53 ± 0.22 | 28.6% |
| Bid-informed search, K = 5, against heuristic | 6,000 | +0.72 ± 0.22 | 29.3% |
| Bid-informed search, K = 10, against heuristic | 6,000 | +2.38 ± 0.22 | 35.2% |
| Bid-informed search, K = 20, against heuristic | 3,000 | +4.02 ± 0.29 | 43.3% |
| Bid-informed search, K = 40, against heuristic | 1,300 | +5.33 ± 0.44 | 50.1% |
| Heuristic, against bid-informed search, K = 10 | 800 | −0.94 ± 0.61 | 21.1% |

1. **Reading the bids is most of the gain.** With deals sampled uniformly, ten deals per decision gain 0.53 ± 0.22 points per round over the heuristic. Sampling them in proportion to the likelihood of the bids adds 1.90 ± 0.25 over the 4,500 games both played on the same deals. Section 6.5 found the same effect exactly in the small game.
2. **Search earns its edge in the card play.** Search play with heuristic bids gains 2.25 ± 0.25 points per round. Search bids with heuristic play gain 0.14 ± 0.19.
3. **Returns to search were not exhausted.** Doubling K from 5 to 10 added 1.70 ± 0.25 points per round on common deals. The next two doublings added about 1.6 and 1.3 in the pooled table; on the smaller sets of common deals the paired figures are 1.58 ± 0.49 and 1.11 ± 0.91 (Appendix C).
4. **Strength is not one scale.** Against three naive players the bid-informed search wins 79.4% of games and the heuristic 93.0%, because the search's sampled deals and rollouts assume heuristic-like opponents. Against heuristic players that assumption is exactly right, which flatters the margins above. The best strategy depends on the table, as Section 4.5 says it must.

Steering the play is worth more than the number bid. Among three heuristic players, naive bidding with heuristic play costs 5.5 points per round, heuristic bidding with naive play costs 9.1, and both together cost 19.2.

### 7.3 The bidding theorem in the real game

Four ways of turning the same trick distribution into a bid were compared inside the heuristic player, 40,000 games each.

| Bid rule | Points per round against the expected-score bid | Hands where the bid differs |
| --- | --- | --- |
| Rounded mean | −0.142 ± 0.025 | 6.2% |
| Median | −0.029 ± 0.028 | 7.2% |
| Mode | −0.020 ± 0.036 | 14.9% |

Where they differ, the expected-score bid is exactly one higher than the median or the mode, as the bid-dependent bonus predicts. The gain is small because a player who bids one lower also plays for one trick fewer and makes his bid more often. If all four players bid the mode, tables are underbid more often and every player loses 0.39 points per round. For a single player, Proposition 1 is worth 0.14 points per round over rounding the mean and nothing measurable over the median or the mode. Estimating the trick distribution is where the points are.

### 7.4 What a card is worth

&#91;embedded content: Heuristic self-play, 100,000 games · 4 players · hand sizes 1 to 14 (the last round has no trump)\]

A Wizard wins 93% to 98% of the tricks it is played in at every hand size. Suit length matters as much as rank. In rounds of 8 to 11 cards a singleton side Ace wins 73% of the time, but only 33% as part of a suit of six or more, because the other players are void and ruff. A trump 2 wins 5% as the only trump and 41% in a trump suit of six or more. These are frequencies under target-seeking play: a card whose holder is trying to lose it is counted too.

### 7.5 Position and bid surplus

Expected score rises with bidding position over the whole game. Seat 1 both bids first and leads the first trick, so this table cannot separate the two effects. With three players seat 1 outscores seat 2 (Appendix C), which suggests the lead has some value of its own.

| Self-play, points per round by bidding position | Seat 1 | Seat 2 | Seat 3 | Dealer |
| --- | --- | --- | --- | --- |
| Heuristic (± 0.04) | 20.74 | 21.19 | 21.89 | 23.37 |
| Bid-informed search, K = 10 (± 0.5) | 20.2 | 20.9 | 21.7 | 23.2 |

Lemma 3 shows in the data. An even table is the best state for everyone.

| Table in heuristic self-play | Share of rounds | Players who make their bid | Mean score per player |
| --- | --- | --- | --- |
| Underbid | 33.2% | 64.5% | 17.5 |
| Even | 41.3% | 72.7% | 25.1 |
| Overbid | 25.5% | 61.0% | 22.0 |

All four players make their bid in 20.2% of rounds, which is 48.9% of the even ones.

### 7.6 Skill and luck

Among four equal heuristic players the final score has a mean of 327 points and a standard deviation of 100, and 24% of games are decided by 20 points or less. Over 6,000 games the bid-informed search with K = 10 finishes 36 ± 3 points ahead of the average heuristic player at its table. It wins 35% of single games, and holds the highest cumulative total after 10, 20, 50 and 100 games with probability 59% ± 3, 73% ± 3, 91% ± 3 and 98% ± 1.

The US rulebook says a master player "can consistently win regardless of the cards dealt." Against beginners that is nearly true: the heuristic wins 93% of games against three naive players. Between the players tested here it is far from true for a single game. The strongest search player wins half of its games against three heuristic players, and the K = 10 player wins 35%.

### 7.7 The plus/minus-one variant over a whole game

If the dealer may never make the bids sum to the number of tricks, he loses 4.2 points per round in heuristic self-play, and 10.3 in rounds of one to three cards. The other seats lose 0.8 to 1.0. The dealer's seat falls from the best at the table, at 23.4 points per round, to the worst, at 19.2. The players were not re-tuned for the variant.

## 8. Match-level strategy

A player who bids for the win in the final round alone, with everyone else unchanged, raises his share of games won from 24.6% to 27.5%. He gives up 4 points of final score to do it. All experiments in this section use four heuristic players and full games of 15 rounds.

### 8.1 How safe a lead is

The table comes from 20,000 games in which every player maximizes expected round score.

| After round | Sole leader goes on to win | Lead up to 10 | 10 to 30 | 30 to 50 | 50 to 80 | 80 to 120 | 120 to 200 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 58% | 43% | 48% | 53% | 63% | 76% | 88% |
| 12 | 66% | 46% | 52% | 61% | 71% | 84% | 94% |
| 13 | 73% | 48% | 57% | 66% | 77% | 90% | 98% |
| 14 | 81% | 56% | 66% | 73% | 86% | 99% | 100% |

The standard deviation of a round's score grows from 12 points with one card to 36 with fifteen, so the last rounds carry most of the uncertainty. Under expected-score play a player more than 90 points behind the leader before the final round wins 3 games in 10,000, and 44% of players are in that position.

### 8.2 Bidding for the win in the last round

The match-aware bidder acts only in round 15. For each candidate bid, from two below to three above the expected-score bid, it samples 200 deals in which the others bid and play the heuristic, and it picks the bid with the highest estimated probability of finishing first. It keeps the expected-score bid unless another bid is better by more than 0.4 percentage points. One such bidder played 20,000 games against three heuristic players, paired with a heuristic player in the same chair on the same deals.

| Measure | Match-aware bidder | Heuristic, same chair and deals | Paired difference |
| --- | --- | --- | --- |
| Games won | 27.5% | 24.6% | +2.85 ± 0.44 points |
| Final score | 321.7 | 325.8 | −4.1 ± 0.5 |

The bid differs from the expected-score bid in 44.5% of final rounds: higher in 28.9% and lower in 15.6%.

| Own total minus best opponent, before round 15 | Share of games | Bids differently | Mean change in bid, tricks |
| --- | --- | --- | --- |
| below −150 | 29.4% | 0.1% | 0.00 |
| −150 to −90 | 18.8% | 48.8% | +1.34 |
| −90 to −50 | 13.5% | 82.3% | +1.14 |
| −50 to −20 | 9.4% | 84.5% | +0.29 |
| −20 to 0 | 5.8% | 77.5% | +0.36 |
| 0 to 20 | 5.1% | 66.0% | −0.09 |
| 20 to 50 | 6.1% | 73.0% | −0.66 |
| 50 to 90 | 5.6% | 64.2% | −0.60 |
| 90 to 150 | 4.4% | 8.8% | −0.11 |
| above 150 | 2.0% | 0.0% | 0.00 |

This is the pattern Proposition 6 describes. A trailer within reach bids more than a trick above his hand, giving up expected score for a chance at the minimum bid he needs. A leader shades down toward the bid he is most likely to make. Beyond 150 points either way nothing is left to decide.

### 8.3 Earlier rounds add little

Extending the same bidder to rounds 13 to 15, with the remaining rounds valued by a normal approximation, gives +3.7 ± 0.9 points of win share at a cost of 6.8 ± 1.3 points of score over 8,000 games. On the same deals it wins 0.6 ± 0.9 points more often than the last-round-only bidder, which is not distinguishable from zero. Against expected-score opponents nearly all of the match-level gain is in the final round.

### 8.4 When everyone bids for the win

If all four players use the last-round bidder, the final round changes character. Over 3,000 games the table is overbid in 61.5% of final rounds against 21.1% under expected-score play, and the mean bid surplus is +1.39 tricks against zero. Players make their final bid 51% of the time instead of 60%, and the mean final-round score falls from 29.1 to 21.4 points. The leader before the round still wins 78.5% of the time against 80.7%, a difference of 2.2 ± 1.8 points. Each bidder here assumes the others maximize expected score, so this profile is not an equilibrium of the match game; it shows the direction of the effect.

### 8.5 What the experiment leaves out

Before the final round 29% of players are 150 points or more behind and have no realistic chance of winning. Under the match objective they are indifferent among all their plays, and Proposition 5 applies with full force: their choices decide which contender makes his bid. Tournament regulations handle this by requiring everyone to keep playing for his own score. An equilibrium analysis of the match game would have to model it.

## 9. Practical strategy

Six habits carry most of what this analysis offers a human player at a table of four. Each is tied to the section that supports it.

### 9.1 Bid from card values

Add the values of your cards for the current hand size, apply the three adjustments, and round to a whole number. Round up from one half with 1 to 3 or 8 to 11 cards, and only from 0.55 with 4 to 7 or 12 to 15 cards.

| Card or adjustment | 1 to 3 cards | 4 to 7 | 8 to 11 | 12 to 15 |
| --- | --- | --- | --- | --- |
| Wizard | 0.90 | 0.95 | 0.90 | 0.95 |
| Jester | −0.05 | −0.05 | −0.05 | −0.05 |
| Trump Ace | 0.95 | 1.00 | 1.05 | 1.05 |
| Trump King | 0.85 | 0.95 | 0.95 | 0.90 |
| Trump Queen | 0.80 | 0.90 | 0.85 | 0.80 |
| Trump Jack | 0.75 | 0.80 | 0.80 | 0.70 |
| Trump 10 | 0.75 | 0.80 | 0.65 | 0.60 |
| Trump 9 to 6 | 0.60 | 0.60 | 0.50 | 0.35 |
| Trump 5 to 2 | 0.35 | 0.30 | 0.30 | 0.25 |
| Side-suit Ace | 0.20 | 0.45 | 0.60 | 0.70 |
| Side-suit King | 0.15 | 0.25 | 0.35 | 0.45 |
| Side-suit Queen | 0.15 | 0.20 | 0.20 | 0.25 |
| Side-suit Jack | 0.10 | 0.15 | 0.15 | 0.15 |
| Side-suit 10 to 2 | 0.05 | 0 | 0 | 0 |
| Ace, round without trump | 0.60 | 0.80 | 0.90 | 1.00 |
| King, round without trump | 0.45 | 0.65 | 0.65 | 0.75 |
| Queen, round without trump | 0.40 | 0.40 | 0.45 | 0.45 |
| Jack, round without trump | 0.30 | 0.30 | 0.30 | 0.30 |
| 10 to 2, round without trump | 0.15 | 0.05 | 0.05 | 0.05 |
| You lead the first trick | +0.15 | +0.15 | 0 | 0 |
| Each trick by which earlier bids exceed par | −0.25 | −0.35 | −0.35 | −0.20 |
| Each trump beyond your third | 0 | +0.15 | +0.30 | +0.35 |

Par is the hand size times the number of players who have already bid, divided by four. The values are regression coefficients of tricks taken on cards held, fitted on 300,000 hands of heuristic self-play. With identical card play this rule loses 0.11 ± 0.06 points per round to the full heuristic tables, while counting Wizards and Aces loses 5.5 ± 0.1 (Section 7.2). It matches the search player's bid on 66% of hands and is within one trick on 98%.

For close calls use Proposition 1. If your misses are by a single trick, a higher bid is right when you would make it at least 75% as often as the lower one going from 0 to 1, 80% from 1 to 2 and 83% from 2 to 3. When two neighboring counts look equally likely, bid the higher, unless you expect to finish at or below the lower one more than half the time.

### 9.2 Play round 1 by the exact solution

These are the four-player rules after a suited turn-up. First to bid, bid 1 with a Wizard or a trump from the 4 up, and with the trump 3 unless the 2 was turned up; never with a side-suit card. Later, bid 1 on any trump if everyone before you passed. After one earlier bid of 1, bid only on one of the top three trumps in seat 2 and the top four in seat 3 or as dealer, or the top five as dealer when seat 1 passed. After two, bid on no trump. "Top" counts your own card among the trumps not turned up. With a Wizard, bid 1 unless two players before you have bid 1; the one exception is the dealer, who still bids 1 if seat 3 was one of the two. As dealer with a Wizard turned up, make your own suit trump unless you hold a 2 or a 3 (Section 5).

### 9.3 Treat every bid as evidence

Bids tell you where the strong cards are. Ignoring them costs the last bidder 4 points per round in the solved small game, and it is the main reason open-hand search is exploitable there (Sections 6.4 and 6.5). In the full game the dealer's seat is worth 2.6 points per round more than the first seat (Section 7.5).

### 9.4 Play to your number

Steering the play is worth more than the bid itself: 9.1 points per round against 5.5 (Section 7.2). The players that earn those points do two things. Once they have their tricks they get rid of the cards most likely to win another, as zero-bidders do in the solved small game (Section 6.2). While short, they count cards to judge which of theirs will still win. A side Ace is good in a short suit and poor in a long one; a small trump is the reverse (Section 7.4). When to play a Wizard depends on the bids behind you in the small game, but no timing rule was tested in the full game.

### 9.5 Watch the bid total

When the bids add up to the tricks, 73% of players make their bid; when the table is underbid, 65%; when overbid, 61% (Section 7.5). On an underbid table someone must take a trick he does not want, and on an overbid table someone must fall short (Lemma 3). The bid total tells you which kind of round it is before the first card is played. How to adjust the play was not tested here. The fitted bidding rule makes one adjustment: it values a hand a fifth to a third of a trick lower for each trick by which the earlier bids exceed par (Section 9.1).

### 9.6 In the last round, bid for the win

Expected score is the wrong target at the end (Section 8). Trailing the leader by 50 to 150 points before the last round, bid about one trick more than your hand is worth. Leading by 20 to 90, bid the number you are most likely to make, which is usually lower. Beyond 150 points either way the bid no longer matters. These adjustments were measured against opponents who keep maximizing expected score. When all four players bid for the win the final round is overbid six times in ten (Section 8.4), and the right adjustment at such a table was not computed.

## 10. Limitations and open problems

Wizard is not solved, and this paper does not solve it. The table states what kind of evidence stands behind each result.

| Result | Game | Status |
| --- | --- | --- |
| Optimal-bid rule, convexity, conflict lemma | any | proved |
| Last-round threshold | any | proved for a known target that the player's own tricks do not move |
| Non-uniqueness of optimal play | any, three or more players | proved by example for a position; verified in exact arithmetic for round 1 with three players; numerical evidence for rounds with card play |
| Round 1 equilibrium | 60 cards, 3 to 6 players | exact; outcome unique for 56 of 60 turn-ups; for a Wizard turn-up, the equilibrium selected by even tie-breaking, with two others verified for three players |
| Equilibrium at hand size two | 11, 16 and 20 cards, 3 players | total best-response gain 0.0004 to 0.0005 points per round, and 0.006 on 20 cards without an independent check; one near-equilibrium of several |
| Exploitability of heuristics and search | 11, 16 and 20 cards, 3 players | exact |
| Strength of players, card values, position, skill and luck | 60 cards, mainly 4 players | simulation with confidence intervals; relative to the players simulated |
| Match-level bidding | 60 cards, 4 players | simulation of one deviating player, and of all four using the same bidder, which is not an equilibrium |

**What is missing.**

1. **Rounds with real play on the real deck.** Equilibrium at hand size two was computed only on decks of at most 20 cards, and hand size three not at all. The 60-card game at hand size two has 2.4 × 10^11 deals for three players, beyond the exact best-response computation used here.
2. **Exploitability in the full game.** The full-game players are heuristics and search built on them. Their distance from equilibrium is unknown. In the small game a single seat can gain 1.5 to 4 points per round against open-hand search, which suggests the distance is not small. The search players were measured mainly against the heuristic they use internally as their model of the opponents, and against naive players they did worse than the heuristic.
3. **Equilibrium selection.** With three or more players there are many equilibria. The structure reported in Section 6.2 describes one near-equilibrium. The round-1 solution after a Wizard turn-up assumes the dealer randomizes evenly among suits he is indifferent between. Section 5.3 and Appendix A verify two other conventions for three players; the full set of equilibria after a Wizard turn-up was not mapped.
4. **The match objective.** Section 8 studies one player who departs from expected-score play near the end, and four players who all use that same bidder. An equilibrium of the match game, in which each player responds to the others doing so and bids may be used to mislead, was not computed.
5. **Conventions in the full-game experiments.** The dealer's trump choice after a Wizard turn-up is fixed by rule rather than optimized. The three-player heuristic did not calibrate stably without damping. The variant experiment did not re-tune the players.
6. **Tournament formats.** Official tournaments play ten deals per game with a bid-sum restriction. Apart from round 1 and Section 7.7 these formats were not analyzed.

**Open problems.** (i) A certified equilibrium of hand size two on the full deck. (ii) Exact exploitability of sampled search at hand size three or more. (iii) The equilibrium of the final round under the match objective. (iv) A proof, rather than numerical evidence, that rounds with card play have equilibria with different seat values, as round 1 does after a Wizard turn-up. (v) The complexity of deciding the outcome of open-hand Wizard under the exact-bid objective, which existing trick-taking results do not cover.

## 11. References

Bibliographic details were checked against publisher, arXiv or Crossref records on December 13, 2026. Two page ranges (Zinkevich et al.; Lanctot et al.) come from an index only. The entries for Littman et al., Neustifter and Waitman were added on December 14, 2026 from DBLP, arXiv and the two university repositories.

**Rules and history**

- U.S. Games Systems. [Original Wizard card game rules](https://www.usgamesinc.com/files/attachments/850/2025_Wizard%20rules.pdf), revised 8/2023; [FAQ](https://www.usgamesinc.com/files/attachments/850/2025_FAQ_wizard.pdf), revised 8/19/25; [The development of Wizard card game](https://www.usgamesinc.com/The-Development-of-Wizard-Card-Game.html).
- AMIGO Spiel + Freizeit. [Wizard, English manual](https://blog.amigo-spiele.de/content/ap/rule/06900-GB-AmigoRule.pdf), version 3.0; [Turnierrichtlinien Wizard 2026](https://blog.amigo-spiele.de/wp-content/uploads/2026/04/Turnierrichtlinien_Wizard_2026.pdf).
- Wizard Cards International. [Tournament rules](https://www.wizardcards.com/viewthread.php?tid=191); [Guidebook 2023](https://www.wizardcards.com/viewthread.php?tid=3880), community forum thread.
- Wikipedia. [Wizard (card game)](<https://en.wikipedia.org/wiki/Wizard_(card_game)>), section "First hand probabilities".

**Wizard and related games**

- Backhus, J. C., Nonaka, H., Yoshikawa, T., Sugimoto, M. (2013). Application of reinforcement learning to the card game Wizard. IEEE 2nd Global Conference on Consumer Electronics, 329–333. [doi:10.1109/GCCE.2013.6664846](https://doi.org/10.1109/GCCE.2013.6664846)
- Backhus, J. C., Nonaka, H., Yoshikawa, T., Sugimoto, M. (2014). Testing of several function approximations for a partially observable card game. IPSJ SIG Technical Report 2014-EC-32(14), 1–6. [PDF](https://ipsj.ixsq.nii.ac.jp/record/101471/files/IPSJ-EC14032014.pdf)
- Buro, M., Long, J. R., Furtak, T., Sturtevant, N. (2009). Improving state evaluation, inference, and search in trick-based card games. IJCAI-09, 1407–1413.
- Cohensius, G., Meir, R., Oved, N., Stern, R. (2020). Bidding in Spades. ECAI 2020. [arXiv:1912.11323](https://arxiv.org/abs/1912.11323)
- Ginsberg, M. L. (2001). GIB: imperfect information in a computationally challenging game. Journal of Artificial Intelligence Research 14, 303–358. [doi:10.1613/jair.820](https://doi.org/10.1613/jair.820)
- Littman, M. L., Ravi, N., Talwar, A., Zinkevich, M. (2006). An efficient optimal-equilibrium algorithm for two-player game trees. UAI 2006. [arXiv:1206.6855](https://arxiv.org/abs/1206.6855)
- Neustifter, R. (2016). Wie man bei Wizard und anderen Kartenspielen gewinnen kann. Diploma thesis, University of Vienna. [PDF](https://utheses-gateway.univie.ac.at/api/document/get/file/38201)
- Schumacher, J., Pleines, M. (2022). Improving bidding and playing strategies in the trick-taking game Wizard using deep Q-networks. IEEE Conference on Games, 307–314. [arXiv:2205.13834](https://arxiv.org/abs/2205.13834)
- Solinas, C., Rebstock, D., Sturtevant, N. R., Buro, M. (2023). History filtering in imperfect information games: algorithms and complexity. NeurIPS 36. [arXiv:2311.14651](https://arxiv.org/abs/2311.14651)
- Waitman, K. (2025). Whist Whiz: computing optimal strategy gameplay for Contract Whist variants. Senior thesis, Princeton University. [Record](https://theses-dissertations.princeton.edu/handle/88435/dsp01n296x259m)
- Waters, C., Dippel, J., Jeggle, K., Ullrich, T. J. (2019). Applying reinforcement learning to the game of Wizard. Unpublished course-project manuscript, TU Berlin. [Repository](https://github.com/tabularaza27/wizard)

**Search and equilibrium computation**

- Bonnet, É., Jamain, F., Saffidine, A. (2013). On the complexity of trick-taking card games. IJCAI 2013, 482–488.
- Brown, N., Sandholm, T. (2019). Superhuman AI for multiplayer poker. Science 365(6456), 885–890. [doi:10.1126/science.aay2400](https://doi.org/10.1126/science.aay2400)
- Cowling, P. I., Powley, E. J., Whitehouse, D. (2012). Information set Monte Carlo tree search. IEEE Transactions on Computational Intelligence and AI in Games 4(2), 120–143. [doi:10.1109/TCIAIG.2012.2200894](https://doi.org/10.1109/TCIAIG.2012.2200894)
- Frank, I., Basin, D. (1998). Search in games with incomplete information: a case study using Bridge card play. Artificial Intelligence 100(1–2), 87–123. [doi:10.1016/S0004-3702(97)00082-9](<https://doi.org/10.1016/S0004-3702(97)00082-9>)
- Gibson, R. G. (2014). Regret minimization in games and the development of champion multiplayer computer poker-playing agents. PhD thesis, University of Alberta.
- Kahn, J., Lagarias, J. C., Witsenhausen, H. S. (1987). Single-suit two-person card play. International Journal of Game Theory 16(4), 291–320. [doi:10.1007/BF01756027](https://doi.org/10.1007/BF01756027)
- Lanctot, M., Waugh, K., Zinkevich, M., Bowling, M. (2009). Monte Carlo sampling for regret minimization in extensive games. NeurIPS 22, 1078–1086.
- Long, J., Sturtevant, N., Buro, M., Furtak, T. (2010). Understanding the success of perfect information Monte Carlo sampling in game tree search. AAAI-10, 134–140. [doi:10.1609/aaai.v24i1.7562](https://doi.org/10.1609/aaai.v24i1.7562)
- Luckhardt, C. A., Irani, K. B. (1986). An algorithmic solution of N-person games. AAAI-86, 158–162.
- Risk, N. A., Szafron, D. (2010). Using counterfactual regret minimization to create competitive multiplayer poker agents. AAMAS 2010.
- Sturtevant, N. R., Korf, R. E. (2000). On pruning techniques for multi-player games. AAAI-00, 201–207.
- Tammelin, O. (2014). Solving large imperfect information games using CFR+. [arXiv:1407.5042](https://arxiv.org/abs/1407.5042)
- Wästlund, J. (2005). A solution of two-person single-suit whist. Electronic Journal of Combinatorics 12(1), R43. [doi:10.37236/1940](https://doi.org/10.37236/1940)
- Zinkevich, M., Johanson, M., Bowling, M., Piccione, C. (2007). Regret minimization in games with incomplete information. NeurIPS 20, 1729–1736.

**Foundations, contests and multi-player play**

- Anderson, A., Cabral, L. M. B. (2007). Go for broke or play it safe? Dynamic competition with choice of variance. RAND Journal of Economics 38(3), 593–609. [doi:10.1111/j.0741-6261.2007.00102.x](https://doi.org/10.1111/j.0741-6261.2007.00102.x)
- Blackwell, D. (1953). Equivalent comparisons of experiments. Annals of Mathematical Statistics 24(2), 265–272. [doi:10.1214/aoms/1177729032](https://doi.org/10.1214/aoms/1177729032)
- Cabral, L. M. B. (2003). R&D competition when firms choose variance. Journal of Economics & Management Strategy 12(1), 139–150. [doi:10.1111/j.1430-9134.2003.00139.x](https://doi.org/10.1111/j.1430-9134.2003.00139.x)
- Gaba, A., Tsetlin, I., Winkler, R. L. (2004). Modifying variability and correlations in winner-take-all contests. Operations Research 52(3), 384–395. [doi:10.1287/opre.1030.0098](https://doi.org/10.1287/opre.1030.0098)
- Gneiting, T. (2011). Making and evaluating point forecasts. Journal of the American Statistical Association 106(494), 746–762. [doi:10.1198/jasa.2011.r10138](https://doi.org/10.1198/jasa.2011.r10138)
- Hvide, H. K. (2002). Tournament rewards and risk taking. Journal of Labor Economics 20(4), 877–898. [doi:10.1086/342041](https://doi.org/10.1086/342041)
- Kuhn, H. W. (1953). Extensive games and the problem of information. In Contributions to the Theory of Games, Volume II, 193–216. Princeton University Press.
- Nash, J. (1951). Non-cooperative games. Annals of Mathematics 54(2), 286–295. [doi:10.2307/1969529](https://doi.org/10.2307/1969529)
- Nijssen, J. A. M. (2013). Monte-Carlo tree search for multi-player games. PhD thesis, Maastricht University.

## 12. Appendix and reproducibility

Supporting tables are in Appendix: the complete round-1 rule for three, five and six players, the convergence, multiplicity and cross-play tables of the small games, and the full-game tables by suit length, hand size and table size.

All code and raw outputs are in the bundle delivered with this paper: the shared rule engine, the exact round-1 solver and its validators, the small-game solver, the full-game simulator and the match-level experiments. Every experiment is seeded, and the bundle's README gives the command behind each table.

The work was carried out on December 13, 2026 by an AI model coordinating four parallel AI agents (rules and literature, exact round-1 solution, small-game equilibria, full-game simulation). Two independent referee agents then rechecked the paper, one recomputing the numbers with its own code and one checking the theory, and a third checked the corrected text against the source files. No human has checked the proofs or the code.
