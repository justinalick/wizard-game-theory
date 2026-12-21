# The game theory of Wizard: an exact opening-round equilibrium, small-game equilibria and computational play

Dec 14, 2026 · Justin Alick

**Abstract.** Wizard is a trick-taking card game for three to six players in which each player bids the exact number of tricks he will take. We ask what optimal play is and how much of it can be computed. Some results are exact. The score-maximizing bid for a given trick distribution satisfies an explicit marginal condition; its simplest case, that a single doubtful trick should be bid when it is more than 3/7 likely, has long been known to players. For round 1 we compute an exact equilibrium at every table size, including what later bidders infer from earlier bids and which suit the dealer should name; the same construction for the one-card round of Oh Hell is earlier work. Its outcome is unique except after a Wizard turn-up, where the equilibria form a continuum with different seat values. Optimal play is not unique in rounds with card play either, as is known for games with three or more players: we give a position in which an indifferent player decides which opponent makes his bid, and exact Nash equilibria with different seat values on decks of 7 to 11 cards. Other results are computed and certified by an exact best response. For three players at hand size two we find profiles whose total best-response gain is at most 0.0061 points per round on eight decks of 11 to 36 cards, and 0.0028 after a suited turn-up and 0.0039 after a Jester on the real 60-card deck (0.0029 averaged over the 56 of 60 turn-ups that are not a Wizard); runs from different starting points reach profiles with different seat values. Open-hand search is exploitable there: on the 16-card deck a best-responding seat gains 1.5 to 4.0 points per round against it, mostly because the search ignores what the bids reveal. A nine-card game has such profiles in every round, hand size three included, and for the objective of winning the match, where a player who plays for points loses win probability, 3 to 12 points with the strategies computed, and bids that are not meant to be made occur in equilibrium. The rest is measured. In the full game with four players, a search player that samples deals in proportion to the likelihood of the bids outscores a calibrated heuristic by 2.4 to 7.2 points per round with 10 to 160 sampled deals per decision, a margin specific to that opponent, whose play the search also uses as its model. Bidding for the win in the final round alone raises a player's share of games won from 24.6% to 27.5%. The full game remains unsolved. We state what is proved, what is certified and what is only measured.

## 1. Introduction

Wizard rewards predicting your own trick count, not taking tricks. In each round a player bids a number, scores 20 points plus 10 per trick if he takes exactly that many, and loses 10 points per trick of error otherwise. Hands are hidden, there are three to six players, and the hand size grows from one card in the first round to the whole deck in the last. This paper asks what optimal play is in such a game, and how much of it can be computed.

The answer has five parts.

1. **Optimal play is not one thing.** With three or more players equilibria exist but need not agree, as is known for such games in general (Section 3). In Wizard we exhibit a position in which an indifferent player decides which opponent makes his bid (Section 4.5). Round 1 after a Wizard turn-up has a continuum of equilibria with different seat values at every table size (Section 5.3). And rounds with card play on decks of 7 to 11 cards have exact Nash equilibria with different seat values (Section 6.6). The useful questions are which strategies are equilibria and how far other strategies are from one.
2. **Round 1 has an exact equilibrium.** For three to six players we give an equilibrium in full: what every seat bids with every card after every sequence of earlier bids that can occur, and which suit the dealer names when a Wizard is turned up. With a suited card or a Jester turned up, 56 deals in 60, the equilibrium outcome is unique. After a Wizard turn-up it depends on how an indifferent dealer breaks ties; we report the even-handed convention, and the other conventions examined move the seat values by at most 0.03 points over all deals (Section 5). The same seat-by-seat construction was carried out earlier for the one-card round of Oh Hell (Taylor, 2021; Section 3); what Wizard adds is its special cards and the dealer's trump choice. The first bidder's rule is one inequality. Later seats read the bids, which raises the chance that the whole table makes its bid from 42–49% to 52–56%.
3. **Rounds with card play have certified near-equilibria on small decks, and on the real deck for most of round 2.** For three players with two-card hands we compute profiles whose total exact best-response gain is at most 0.0061 points per round on eight decks of 11 to 36 cards. On the real 60-card deck the same holds, at 0.0028 after a suited turn-up and 0.0039 after a Jester (0.0029 averaged over the 56 of 60 turn-ups that are not a Wizard), which gives the first bidder's equilibrium bids in round 2 at a table of three (Section 9.7). We measure exactly how exploitable simpler strategies are: open-hand search, the standard method for trick-taking games, can be exploited for 1.5 to 4.0 points per round by a single seat on the 16-card deck, 7.3 summed over the three seats, and two thirds of that is failure to read the bids (Section 6).
4. **The full game is measured, not solved.** With four players, a search player that reads the bids outscores a calibrated heuristic by 2.4 to 7.2 points per round as its sample grows from 10 to 160 deals per decision. Each doubling added 1.6 to 1.7 points up to 20 deals and about 1 point beyond 40, so returns had bent but not vanished. The heuristic can therefore be exploited by at least 7 points per round, and no upper bound is known for any full-game player (Section 7).
5. **Playing for the win changes the end of the game.** In the full game, bidding for the win in the last round alone raises a player's share of games won from 24.6% to 27.5%. In two miniature games computed to a certified near-equilibrium of the match itself, early rounds are played almost as for points, a third or more of last-round bids differ, and bids that are not meant to be made occur in equilibrium (Section 8).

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

Round 1 has no play decisions and can be computed exactly. From round 2 on, the tree outgrows tabular methods quickly, which is why Sections 6 and 7 use a reduced deck and sampling.

## 3. Related work

We found no earlier computation of an equilibrium for Wizard. For its ancestor Oh Hell there is one: Taylor (2021) analyses the one-card round of Oh Hell for three to seven players with a 52-card deck: for every sequence of earlier bids he gives the cards on which each seat should bid one, given what the earlier bids reveal, with the dealer restricted by the rule that the bids may not sum to the number of tricks. In a one-card round no bid affects another player's score, so this amounts to an equilibrium of that round, computed by the same seat-by-seat recursion as Section 5. Section 5 is therefore the Wizard version of a known construction. What Wizard adds is its Wizards and Jesters and, after a Wizard turn-up, the dealer's choice of trump, the one decision in round 1 that affects other players' scores and the source of the continuum of equilibria in Section 5.3. Two earlier computations treat two-player relatives of its ancestor Oh Hell. Littman et al. (2006) compute subgame-perfect equilibria of an open-handed two-player Oh Hell with four and five cards a hand, and report more than one equilibrium in 30% and 52% of random deals. Waitman (2025) computes optimal strategies for a two-player zero-sum variant of Contract Whist, the British name of Oh Hell, by linear programming; we read its abstract only. The nearest work on whole rounds with more players is a learning paper: Lalwani et al. (2026) train four neural fictitious self-play agents for one 13-card round of Judgement, an Indian name of Oh Hell, and describe the result as approaching an equilibrium, but report bid accuracy and no best-response gain. The searches covered the academic indexes including DBLP, theses in six languages, code repositories and player forums. They did not include Google Scholar, and the first two passes missed several of the items cited here, Taylor (2021) among them, so the claim is "none found", not "none exists".

**Wizard and its relatives.** Ken Fisher of Toronto devised Wizard in the mid-1980s by adding eight cards to Oh Hell, and first published it in 1986 ([publisher history](https://www.usgamesinc.com/The-Development-of-Wizard-Card-Game.html)). The academic treatments are learning papers. Backhus et al. (2013, 2014) trained a reinforcement learner and report 25.7% and then 26.7% of games won at a table of four, which is chance level; in the 2014 report the opponents are three copies of a rule-based player. Schumacher and Pleines (2022) trained deep Q-networks in self-play. They report that bid and result agree in 66% to 87% of rounds depending on the round, and that one trained agent wins 80% of games against three rule-based agents. Their environment treats a turned-up Wizard or Jester as no trump, so the dealer's choice studied in Section 5 does not arise. They also observe that the points objective is not strictly competitive. Choosing the bid with the highest expected score under an estimated distribution is an old idea. Ginsberg's Bridge program (2001) picks the bid with the best total result over deals sampled to fit the auction; an unpublished course project (Waters et al., 2019) does the same for Wizard with a learned trick distribution, and Cohensius et al. (2020) for Spades. Proposition 1 writes the rule out as a marginal condition for the Wizard score. Solinas et al. (2023) use three-player Oh Hell on very small decks as a test bed for sampling histories, not as a game to solve. Student theses build players for Oh Hell under other names. Snelleman (2020), for the Dutch game Boerenbridge, builds a Monte Carlo player that samples the unseen cards and plays the deals out, the kind of search player studied in Section 7, and a Monte Carlo bidding engine that bids the rounded average trick count over sampled deals; he tests them against random and rule-based agents and in four matches against three human players. Arnaus Comellas (2023), for the Spanish game, reports results against rule-based and random players.

**Earlier analysis of the first deal.** The break-even is not new. Since March 2012 the English [Wikipedia article](<https://en.wikipedia.org/wiki/Wizard_(card_game)>) on Wizard has carried a section, without a source, which observes that a bid of one beats a bid of zero when the trick is won more than 42.86% of the time, and lists the cards on which the first bidder should bid one at tables of three to six; a 2023 reply on the publisher's [community forum](https://www.wizardcards.com/viewthread.php?tid=3880) repeats it. That analysis covers the player on lead only, as it says itself, ignores what bids reveal and the dealer's trump choice, and its five-player threshold does not follow from its own formula. Neustifter (2016), in a diploma thesis, tabulates the chance that selected cards win the first trick, by seat, for three players and a fixed trump suit, and gives no bidding rule. Her values for suited cards in the first two seats equal ours to the printed digit. Her third-seat values for a side-suit card are lower than ours, by exactly the deals in which the second player holds a plain card of another suit. Ledoux (2024) estimates the same chances by simulation for every seat at tables of three to six, without conditioning on earlier bids; he tabulates the expected score of a bid of one but not of a bid of zero, and his suggested bids are not the score-maximizing ones. For Oh Hell, Taylor (2021) already conditions on earlier bids (above). Section 5 does the same for Wizard: every seat, every bid history that can occur, the trump choice, in exact arithmetic.

**Search under hidden information.** Strong programs for Bridge and Skat sample deals consistent with what is known and solve each as an open-hand game (Ginsberg, 2001; Buro et al., 2009). Frank and Basin (1998) showed why that is not optimal in principle, and Long et al. (2010) why it works in practice. Information-set tree search (Cowling et al., 2012) and max^n (Luckhardt and Irani, 1986; Sturtevant and Korf, 2000) extend search to hidden information and to several self-interested players. Section 6 measures how exploitable sampled open-hand search is in a Wizard small enough to check.

**Equilibrium computation.** Counterfactual regret minimization converges to equilibrium in two-player zero-sum games (Zinkevich et al., 2007; Lanctot et al., 2009; Tammelin, 2014). With three or more players the guarantee is lost (Risk and Szafron, 2010; Gibson, 2014), although the method underlies superhuman six-player poker (Brown and Sandholm, 2019). Exact equilibria of games with three players are known only for very small games: Szafron et al. (2013) derive a family of equilibria of three-player Kuhn poker by hand and leave open whether there are others. We therefore certify every computed profile by its exact best-response gain. Open-hand trick-taking is PSPACE-complete in general (Bonnet et al., 2013), with tractable single-suit cases (Kahn et al., 1987; Wästlund, 2005).

**Foundations.** Equilibria exist in finite games (Nash, 1951), in behavior strategies under perfect recall (Kuhn, 1953). The Wizard score is a scoring function for a point forecast of one's own trick count in the sense of Gneiting (2011). Convexity of the value of a decision problem in beliefs, and hence the value of information, goes back to Blackwell (1953).

**Contests and kingmakers.** In models of contests with a choice of risk, a leader plays safe and a trailer gambles (Cabral, 2003; Anderson and Cabral, 2007), and rank-order prizes can push every contestant toward too much risk (Hvide, 2002). When fewer than half of the contestants win, more variance pays (Gaba et al., 2004), which fits a Wizard match. That a game with three or more players can have equilibria with different values, selected by a player who is indifferent, is well known. Luckhardt and Irani (1986) note that a game tree may have more than one equilibrium point; Sturtevant (2003) gives a tree with two backed-up values that differ only in how a tie is broken, and a Hearts position in which a player who takes no points either way decides whether an opponent takes thirteen; in the family of Szafron et al. (2013) one player can move value between the other two at no cost to himself. Proposition 5 is an instance in Wizard. Nijssen (2013) names the kingmaker problem of multi-player games. The tournament regulations of Wizard Cards International and of AMIGO answer it by decree: players must bid honestly and keep playing for their own result ([Wizard Cards International](https://www.wizardcards.com/viewthread.php?tid=191); [AMIGO](https://blog.amigo-spiele.de/wp-content/uploads/2026/04/Turnierrichtlinien_Wizard_2026.pdf)). Players' own advice goes the other way: a strategy thread on the publisher's forum recommends, once one's bid is lost, giving up further points when that makes a rival miss ([Strategies](https://www.wizardcards.com/viewthread.php?tid=507), 2005).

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

1. **The 3/7 rule and its extension.** With k certain tricks and one doubtful card that wins with probability q, count the doubtful card exactly when q > (3 + k) / (7 + 2k). The threshold is 3/7 = 42.9% for k = 0, then 44.4%, 45.5%, 46.2%, and tends to 1/2. It is always below one half. The case k = 0 is the break-even printed on Wikipedia since 2012 (Section 3).
2. **Ties go up, below the median.** If the next count is at least as likely (p\_{b+1} ≥ p\_b) and at most half of the distribution lies at or below b (F(b) ≤ 1/2), then Δ(b) ≥ 10 p\_b + 10(1 − 2F(b)) ≥ 0 and the higher bid is at least as good. At the median or above it this can fail: for p = (0.2, 0.2, 0.3, 0.3) the counts 2 and 3 are equally likely and the better bid is 2.
3. **Hit rates trade against bid size.** If misses are by one trick, EV(b) = (30 + 10b) h\_b − 10, where h\_b is the probability of making bid b. A bid of b + 1 beats b when h\_{b+1} / h\_b > (3 + b) / (4 + b): 0.75 from 0 to 1, 0.80 from 1 to 2, 0.83 from 2 to 3. The break-even hit rate of a bid is 1 / (3 + b).
4. **Neither mode, median nor mean.** A flat bonus for an exact hit would be maximized by the mode, and the distance penalty alone by the median (Gneiting, 2011). The Wizard rule combines the two with a bonus that grows with the bid. In 2,400 simulated hands the expected-score bid was never below the median or the mode, and exactly one above when they differed (Section 7.3); that was not a rule, since for (0.46, 0.04, 0.05, 0.45) over the counts 0 to 3 the mode is 0, the median is 1 and the best bid is 3.

The distribution of X depends on the bid, because a player steers toward his target. Since playing for b + 1 is at least as good for that target as any other line, Δ(b) computed under the b-targeted distribution understates the gain from raising, holding the opponents' behavior fixed. The same algebra gives the rule for a single doubtful card that its holder can influence: if it wins with probability q when he plays to win it and d when he plays to lose it, a bid of one beats a bid of zero exactly when q > (3/4)(1 − d). The 3/7 rule is the case d = q, where he has no control, as in round 1.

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

Equilibria exist (Nash, 1951), but with three or more players they need not share a value and their strategies are not interchangeable (Sturtevant, 2003; Szafron et al., 2013). "Optimal play" therefore means one of two things: a best response to how the table actually plays, or an equilibrium selected by a stated convention. This paper reports equilibria and measures how far other strategies are from one.

The example is a position, not a whole round. Two further results bear on whole rounds. Round 1 after a Wizard turn-up has a continuum of equilibria with different seat values at every table size (Section 5.3). And three-player rounds with card play on small decks have exact Nash equilibria with different seat values (Section 6.6).

### 4.6 The match objective turns the last round into a threshold problem

**Proposition 6 (last round).** Suppose the gain g that a player needs in the final round to finish first is known and does not depend on his own bid or play, and count a tie as a loss. A bid of b then wins with probability P(X = b, 20 + 10b > g) + P(X ≠ b, −10 |X − b| > g). If g ≥ 0 the second term vanishes: he wins only by making his bid exactly with 20 + 10b > g, so his best bid is the one with the highest hit probability among bids b > (g − 20) / 10. If g < 0 he also wins after missing by fewer than |g| / 10 tricks.

*Proof.* A missed bid scores below zero and a made bid scores 20 + 10b. ∎

A trailing player faces a *minimum bid* and expected score is irrelevant to him. A leading player holds an *error budget* and should choose the bid least likely to exhaust it. In a real final round g is not known in advance and moves with the play, because a trick one player takes is a trick his rivals do not. The proposition gives the shape of the problem. The bidder of Section 8 estimates each bid's chance of winning by simulation, and that section measures how early in a game this matters.

## 5. Exact equilibrium of round 1

Round 1 has a perfect Bayesian equilibrium for every table size from three to six in which every bid is a pure function of what the bidder knows, computed here in exact rational arithmetic. With a suited card or a Jester turned up, which covers 56 of every 60 deals, its outcome is the only equilibrium outcome. With a Wizard turned up there can be others, which differ in how an indifferent dealer chooses among suits; Section 5.3 shows that they form a continuum at every table size.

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

**Figure 1.** Exact enumeration of all deals · 4 players, suited card turned up, averaged over the rank of the turned-up card. (The chart is in the PDF edition; its data are in `paper/pdf/data/`.)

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

The same construction works at every table size. With four, five and six players three equilibria each were verified by brute force over the deals, by two programs written separately: the symmetric one of the table, the one just described, and a third in which a dealer holding a low card of another suit also names spades (Appendix A). The values differ more than at a table of three: by up to 0.32 points for the first seat after a Wizard turn-up, which is 0.02 points over all deals. These tables have a second source of freedom. A dealer whose own card is too low to name is exactly indifferent among the three other suits: with any of them as trump he bids zero, and his chance of winning the trick does not depend on which one it is.

**Proposition 7 (a continuum of equilibria).** Take two equilibria of round 1 after a Wizard turn-up in which the seats before the dealer bid alike, no bid is an exact tie, and every suit is named by at least n of the dealer's possible cards. Then every mixture of the two dealer rules is an equilibrium with the same bids, and each seat's expected score is linear in the mixing weight. A dealer holding a Jester scores 20 whatever he names, so every such equilibrium lies in a continuum of equilibria that differ in how he chooses.

*Proof sketch.* Given the bids of the earlier seats, the number of deals consistent with what a bidder knows and the number of those he wins are linear in the dealer's naming probabilities. A strict inequality that holds at both ends of a segment holds along it, so by induction on the seat the bids do not change. The dealer's expected score from naming a suit depends only on how the others bid after it, so every suit used by either rule stays optimal. Appendix A has the details. ∎

So the seat values after a Wizard turn-up fill intervals. For three players one family was mapped: every suited dealer names his own suit, and Jester and Wizard holders choose among suits with fixed probabilities. With probabilities in twelfths, 20,769 of the 207,025 such rules are equilibria. Across the family seat 1's expected score after a Wizard turn-up ranges from 18.656 to 18.707, seat 2's from 19.446 to 19.513 and the dealer's from 24.518 to 24.585. All six ends are exact over the rules at which no posterior is exactly 3/7: an exact linear program over the ten regions of rules computes them, and each is attained by a profile that two exact verifiers accept as an equilibrium (Appendix A). The widths are 0.05 to 0.07 points, or 0.003 to 0.004 over all deals. No such rule gives the two seats before the dealer less than the symmetric convention used in this paper. The ranges describe this family, not every equilibrium. A mixture of two equilibria with different bids is in general not an equilibrium: halfway between the symmetric convention and the one described above is not one at any table size.

The Wizard turn-up results in this section are therefore the equilibrium selected by the symmetric convention, one point of a continuum. The differences are small, but they show that even the simplest round of Wizard has no unique value.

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

Three-player Wizard on reduced decks has near-equilibria that can be certified at hand size two. The profiles reported here have a total exact best-response gain of 0.0004 to 0.0005 points per round on 11 and 16 cards and 0.006 on 20, which Section 6.7 lowers to 0.0009. They show what near-equilibrium play looks like once cards must be chosen, and how far simpler strategies are from it. Sections 6.6 to 6.8 add exact equilibria on smaller decks, larger decks including the real one, and hand size three.

### 6.1 Games, method and certificate

The quality measure is NashConv: the sum over the three seats of what each could gain by switching to an exact best response, in points per round. An exact equilibrium has NashConv zero.

| Game | Deck | Deals at hand size 2 | Information sets | NashConv, hand size 1 | NashConv, hand size 2 |
| --- | --- | --- | --- | --- | --- |
| W11 | 3 suits × 3 ranks, 1 Wizard, 1 Jester | 207,900 | 1.03 million | 0 (exact) | 0.00037 |
| W16 | 3 suits × 4 ranks, 2 Wizards, 2 Jesters | 7,207,200 | 4.90 million | 0 (exact) | 0.00048 |
| W20 | 4 suits × 4 ranks, 2 Wizards, 2 Jesters | 48,837,600 | 19.5 million | not run | 0.0059 |

The solver is linear counterfactual regret minimization on the public tree, with reach probabilities held as vectors over private hands. Regret minimization has no convergence guarantee with three players, so nothing is claimed from the algorithm. Each profile is certified afterward by an exact best-response computation over the full tree. Hand size three is taken up in Section 6.8.

Four checks passed. A two-player zero-sum version of W11 converges to NashConv below 0.0001. At hand size one the solver reproduces the posterior rule of Section 5 at every reachable information set, 410 in W11 and 657 in W16. A separate brute-force evaluator over all 7,207,200 deals of W16 reproduces values and best-response values to eight decimals; the W20 profile has no such independent check, and Section 6.7 replaces it with one that has. The open-hand search baseline was re-derived from its definition in a second language and matched at every information set sampled.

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

This is what Proposition 5 would look like at the scale of a whole round. It is numerical evidence, not a proof: an approximate equilibrium need not lie near an exact one, so two approximate equilibria with different values do not establish two exact ones. Section 6.6 finds exact ones on smaller decks.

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

### 6.6 Exact equilibria with card play

Section 6.3 compared approximate equilibria. At hand size two exact ones can be found by another route. Fix the turned-up card. Start from a random pure strategy for each seat and let the seats take turns switching to an exact best response, keeping the current action wherever a seat is indifferent. If the process stops, the profile is a pure Nash equilibrium of the round after that turn-up. The turned-up card is public before anyone acts, so an equilibrium of the whole round is one equilibrium per turn-up.

This produced 48 equilibria: two after every turn-up of a 7-card deck (2 suits of 2 ranks, 2 Wizards, 1 Jester) and of an 8-card deck (3 suits of 2 ranks, 1 Wizard, 1 Jester), and two after each of the nine suited turn-ups of W11. After the Jester and the Wizard turn-up of W11 the process never stopped. A referee confirmed all 48 in exact arithmetic with three programs of its own, and every seat value matched.

They are Nash equilibria and no more than that. As found, each one has the dealer play a strictly dominated card at some information sets that are reached only when another player deviates: he threatens to throw away a trick he needs. For 15 of the 48 the play on the path cannot be supported without such a card, and every whole-round profile assembled for the two smallest decks contains one of those 15. Correcting the dominated cards leaves 25 equilibria with unchanged values. Among them are seven pairs with different values after the same turn-up:

| Deck | Turned-up card | First equilibrium, seats 1 / 2 / 3 | Second equilibrium |
| --- | --- | --- | --- |
| 7 cards | Jester | 26.222 / 26.333 / 26.667 | 26.667 / 26.667 / 26.667 |
| 8 cards | Jester | 19.222 / 21.444 / 23.921 | 18.365 / 21.048 / 23.460 |
| W11 | middle card of a suit | 18.123 / 20.879 / 23.774 | 18.270 / 21.002 / 23.781 |

The other four W11 pairs are in Appendix B. So in rounds with card play on these decks the value is not unique. That is exact, not an artifact of approximation, and it does not rest on that one kind of threat. Two equilibria after one turn-up give two equilibria of the whole round, because Nash's theorem supplies an equilibrium after every other turn-up. The same holds with the dealer barred from strictly dominated first-trick cards: an equilibrium of the game without those cards is an equilibrium of the game with them.

Three limits remain. No search was made for equilibria that are sequentially rational everywhere, and the corrected profiles still fail a stricter test off the path. The searches were not exhaustive. And the two equilibria of a pair differ in bids as well as in cards, so the differences cannot be traced to kingmaker decisions alone. Such decisions do occur on the path of play. On the 8-card deck, after bids of 1, 0 and 1, the first seat holds the Wizard and the Jester and takes exactly one trick however he leads. In one of the equilibria his choice of lead is worth 240 and 320 points to the other two seats, summed over the 13 deals consistent with what he knows.

### 6.7 Larger decks, and round 2 on the real deck

A second round of work pushed the method of Section 6.1 to larger decks. Four changes made that possible. The round splits into separate games by turned-up card, and all suited turn-ups are the same game once ranks are relabelled, so a deck has three games to compute: a suited card, a Jester or a Wizard turned up. Each is computed alone, which cuts memory. The last trick is evaluated with prefix sums, which lowers the cost of an iteration from about the fifth to the fourth power of the deck size. And regrets are left untouched at decisions where every action has the same value up to rounding error. Without that step, rounding noise at exactly tied decisions turns into pure choices that flip from one iteration to the next, and the W20 solver stalled near NashConv 0.004.

| Deck | Cards | Deals | NashConv | Seat values | Checked by separate code |
| --- | --- | --- | --- | --- | --- |
| W20 | 20 | 4.9 × 10^7 | 0.00086 | 15.74 / 19.34 / 22.11 | brute force, all three games |
| W24 | 24 | 2.2 × 10^8 | 0.0042 | 15.55 / 19.00 / 21.62 | all three games by a referee's evaluator, the suited game also by brute force |
| W28 | 28 | 7.5 × 10^8 | 0.0029 | 15.23 / 18.75 / 21.26 | the suited and Jester games, by a referee's evaluator |
| W32 | 32 | 2.1 × 10^9 | 0.0030 | 14.99 / 18.65 / 21.04 | no |
| W36 | 36 | 5.3 × 10^9 | 0.0043 | 14.85 / 18.59 / 20.83 | no |

W24 to W36 have four suits of five to eight ranks, two Wizards and two Jesters. The W20 profile replaces the one of Section 6.1, which stood at 0.0059 without a check. The larger decks were run only until each game met a loose target, so several of their profiles are the nearly pure strategies of an early iteration. A 24-card deck with four Wizards and four Jesters, the kinds of special card the real deck has, was computed to 0.0061 and agrees with brute force on all three games.

**Round 2 of the real game.** The cost of an iteration grew as the fourth power of the deck size from 20 to 44 cards, which put two of the three games of the real deck within reach of an 8 GB machine. For three players at hand size two on the 60-card deck:

| Turned-up card | Share of deals | Iterations | NashConv given that turn-up | Largest gain of one seat | Seat values | CPU and memory |
| --- | --- | --- | --- | --- | --- | --- |
| Suited card | 52 of 60 | 40 | 0.0028 | 0.0012 | 14.35 / 18.55 / 20.55 | 4 minutes, 4.0 GB |
| Jester | 4 of 60 | 60 | 0.0039 | 0.0016 | 15.23 / 15.60 / 16.44 | 5 minutes, 4.0 GB |
| Wizard | 4 of 60 | not run |  |  |  | needs 17 GB |

The suited game has 115 million information sets. This is a certified near-equilibrium of round 2 of three-player Wizard for 56 of the 60 possible turn-ups: given a suited card or a Jester turned up, no seat can gain more than 0.0016 points per round by any deviation. It is the only result in this paper about rounds with card play on the real deck, and it has limits. No separate program can check it at this size, because brute force would have to walk 4 × 10^9 deals per turn-up. What stands in for that is the agreement of two evaluation routines to eight decimals on both profiles, and the agreement of the same solver with brute force on decks of 16, 20 and 24 cards. The Wizard turn-up was not run, so the round as a whole has no certificate. Both profiles are the best strategy of an early iteration, not the average of a long run. And each is one near-equilibrium: Section 6.3 applies.

After a suited turn-up all three players make their bid in 45.7% of deals, and the bids sum to the two tricks in 53.5%. The first bidder bids zero on 34% of hands, one on 51% and two on 15%. After a Jester turn-up there is no trump and the lead is worth more: the first bidder bids two on 67% of hands. Section 9.7 turns the first bidder's part of the suited profile into a table.

**What changes with deck size.** The dealer's edge over the first bidder after a suited turn-up stays near 6 points from 20 cards to the real deck, where it is 6.2. Seat values fall as the deck grows, and so does the chance that all three players make their bid. Some bidding rules of Section 6.2 hold on every deck tried, the real one included: nobody bids zero with a Wizard, a Wizard beside a trump bids two, and a Jester beside a trump bids one. Others were rules of the three-suit deck: on four-suit decks two trumps usually bid two even when they are not the top two, and the dealer follows his own hand more than the bids before him.

Open-hand search neither improves nor worsens with deck size: its NashConv is 7.3 and 7.6 on 16 and 20 cards, and 7.1, 7.5 and 7.1 on the suited-turn-up games of 16, 20 and 24 cards.

A four-player version is out of reach of this method. Its largest table would hold 1.5 × 10^11 entries, about 3.9 TB.

### 6.8 Hand size three, and one complete small game

Hand size three was computed on one deck. M9 has three suits of two ranks, two Wizards and a Jester. Three players can play rounds of one, two and three cards with it, and the last round deals the whole deck, with no trump. A certified profile exists for each round: NashConv 0 in round 1, 0.0002 in round 2 and 0.0010 in round 3. A referee recomputed the last two with an evaluator of its own that read only a listing of the strategies, and they agree to eleven decimals. Under the round objective the rounds are separate games, so this is a certified near-equilibrium of the whole nine-card game, with total NashConv 0.0012 points. Expected totals by starting position are 73.3 for the first dealer, 73.9 for the player on his left and 67.7 for the player on his right, who bids first in round 2 and deals the last round.

Three things differ at hand size three. They come from one last round on nine cards, where no card stays hidden from the three hands together, and should not be read as facts about larger decks.

- **The round is close to a coordination game.** The bids sum to the three tricks in 95.9% of deals and all three players make their bid in 94.5%, against 72.9% in round 2.
- **The seat order reverses.** The first bidder has the highest value, 29.9, and the dealer the lowest, 28.4. This held in all six runs.
- **A Wizard is held back.** A leader who needs tricks leads his Wizard 49% of the time at the first trick, against 73% at hand size two.

Regret minimization did not converge there. In one run NashConv fell to 0.0046 and then rose to 0.035, as the iterates left one near-equilibrium for another. The certified profile is a checkpoint with small probabilities removed, and two other runs stopped at 0.0055 and 0.0062 with seat values up to 0.7 points away. On a 12-card deck with three ranks per suit, rounds 1 and 2 were certified, at NashConv 0 and 0.00001, and rounds 3 and 4 did not fit in memory.

Open-hand search is no more exploitable at hand size three than at two on the two decks where both could be computed exactly: NashConv 9.0 against 9.6 on M9, and 5.6 against 6.8 on a 10-card deck with two suits. The bid-weighted version does get worse, 5.2 against 2.7 on M9, because card play matters more.

## 7. Computational play in the full game

In the full four-player game a search player that reads the bids outscores a calibrated heuristic by 2.4 to 5.3 points per round with 10 to 40 sampled deals per decision and by 7.2 with 160 (Section 7.8), and its edge was still growing at the largest search size we could afford. None of the players in this section is an equilibrium strategy, and the search's rollouts assume the very heuristic it is tested against. Every number is relative to the population it was measured in.

### 7.1 Players and engine

| Player | Bidding | Card play |
| --- | --- | --- |
| Random | uniform on 0 to r | uniform over legal cards |
| Naive | number of Wizards and Aces, plus one for the trump King | wins tricks while short of the bid, then plays low |
| Heuristic | a trick probability per card from self-play tables (hand size, seat, card class, suit length), shifted by the earlier bids; the bid then follows Proposition 1 | one-step lookahead on an independent-card model that targets the bid, with card counting |
| Search, uniform deals | each candidate bid tried in 4K sampled deals | each legal card tried in K sampled deals that respect hand sizes and, except in a rare fallback, known voids; the deals do not condition on the trump the dealer named after a Wizard turn-up; finished by heuristic rollouts for all seats |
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
4. **Strength is not one scale.** Against three naive players the bid-informed search wins 79.4% of games and the heuristic 93.0%, because the search's sampled deals and rollouts assume heuristic-like opponents. Against heuristic players the assumption fits better, which probably flatters the margins above. The sampler is also not exact even for heuristic opponents: it conditions on hand sizes, on known voids and, for the bid-informed player, on a Gaussian likelihood of the observed bids, but not on the trump the dealer named after a Wizard turn-up (4 of 60 turn-ups), and when it cannot satisfy the known voids it keeps a deal that ignores them (1,876 of 33.2 million sampled worlds in one logged run, `full/logs/stage_mc1.log`). The margins are results for the player as it ran. An opt-in corrected sampler measures both gaps (`ext/sampler/`). On 42,000 rounds after a Wizard turn-up, played on the same deals, conditioning on the named trump raises the 10-deal player's gain over the heuristic from 0.53 ± 0.34 to 2.66 ± 0.32 points per round when it is not the dealer, and changes nothing when it is. Since a Wizard is turned up in about 1 round in 16, this projects to about 0.1 points per round over a whole game (0.100 ± 0.015) for the 10-deal player, so its margin above understates the search by about that much; larger samples were not tested, and a direct full-game comparison (+0.01 ± 0.28 over 3,000 games) is too noisy to see it. Sampling the known voids exactly changed nothing measurable on its own (−0.05 ± 0.26 points per round on 24,000 ordinary rounds), but added to the trump conditioning it cost 0.37 ± 0.19 in the rounds after a Wizard turn-up, for a reason not established. The best strategy depends on the table, as Section 4.5 says it must.

Steering the play is worth more than the number bid. Among three heuristic players, naive bidding with heuristic play costs 5.5 points per round, heuristic bidding with naive play costs 9.1, and both together cost 19.2.

### 7.3 The bidding theorem in the real game

Four ways of turning the same trick distribution into a bid were compared inside the heuristic player, 40,000 games each.

| Bid rule | Points per round against the expected-score bid | Hands where the bid differs |
| --- | --- | --- |
| Rounded mean | −0.142 ± 0.025 | 6.2% |
| Median | −0.029 ± 0.028 | 7.2% |
| Mode | −0.020 ± 0.036 | 14.9% |

In these hands, where they differ, the expected-score bid is exactly one higher than the median or the mode. That is an observation about these hands, not a theorem: for the count probabilities (0.46, 0.04, 0.05, 0.45) the mode is 0, the median is 1 (the median interval is 1 to 2) and the best bid is 3. The gain is small because a player who bids one lower also plays for one trick fewer and makes his bid more often. If all four players bid the mode, tables are underbid more often and every player loses 0.39 points per round. For a single player, Proposition 1 is worth 0.14 points per round over rounding the mean and nothing measurable over the median or the mode. Estimating the trick distribution is where the points are.

### 7.4 What a card is worth

**Figure 2.** Heuristic self-play, 100,000 games · 4 players · hand sizes 1 to 14 (the last round has no trump). (The chart is in the PDF edition; its data are in `paper/pdf/data/`.)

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

### 7.8 A lower bound on what the heuristic gives up

How far is H1 from unexploitable in the full game? A tournament can only answer from below: if one seat gains a given amount against three copies of a player, that player can be exploited by at least that much. With more sampled deals the search player of Section 7.2 keeps gaining.

| Sampled deals per decision | 40 | 80 | 160 |
| --- | --- | --- | --- |
| Gain over H1 in the same chair, points per round | 5.44 ± 0.57 | 6.21 ± 0.55 | 7.22 ± 0.69 |
| Games | 800 | 800 | 500 |
| Share of games won | 50% | 56% | 62% |

These runs use two new sets of deals. A referee recomputed them from the per-game files and regenerated samples of them from their seeds. One seat can therefore take at least 7.2 ± 0.7 points per round from a table of H1 players; the lower end of the interval, 6.5, is the figure to rely on. Returns to search have bent but not flattened. A doubling of the sample added 1.6 to 1.7 points up to 20 deals. From 40 to 160 two doublings together added 1.8 ± 0.6, and the last one alone 1.2 ± 0.6. The gain grows with the hand: 1.0 point in rounds of one to three cards, 8.4 in rounds of eight to eleven and 16.9 in the last round. No effect of bidding position was detected.

A second generation did not close the gap. H2 is H1 with its tables refitted to the play of search players. It is 0.1 points weaker than H1 against either population. A search player built on H2 gains over three H2 players 2.5 ± 0.3 points with 10 deals against 2.2 ± 0.3 for the original over three H1 players, and 4.3 ± 0.4 against 4.1 ± 0.4 with 20. Paired on the same deals, the difference is +0.28 ± 0.40 with 10 deals and +0.20 ± 0.48 with 20: the edge did not shrink, and no reduction in exploitability was detected. One round of refitting a heuristic of this form does not move it toward a fixed point.

Against three search players the available exploiters do little. Of four tried on the same deals only one gained, a search player with twice their sample, by 0.9 ± 0.6. That shows the exploiters are weak against search, not that search is close to equilibrium: each of them models its opponents as heuristics.

No upper bound exists for any full-game player. That would take a bound on the best response and not another opponent: an exact best response as in Section 6, or a relaxation in which the deviator sees all hands.

## 8. Match-level strategy

A player who bids for the win in the final round alone, with everyone else unchanged, raises his share of games won from 24.6% to 27.5%. He gives up 4 points of final score to do it. All experiments in this section use four heuristic players and full games of 15 rounds, except Section 8.6, which computes equilibria of the match game on decks of six and nine cards. Ties for first place are handled in two ways. Proposition 6 counts a tie as a loss. The simulations in Sections 8.1 to 8.4 count a game won as the player's share of first place, so a tie for first splits the win evenly among the tied players, and so does the match solver of Section 8.6 (utility 1/k for each of k players tied). The solver can also count a tie as a loss; for M6 that variant gives a total gain of 0.0427 percentage points (Appendix D).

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

This is the pattern Proposition 6 describes. A trailer within reach bids more than a trick above his hand, giving up expected score for a chance at the minimum bid he needs. A leader shades down toward the bid he is most likely to make. In these simulations the tested bidder changes its bid in 0.1% of final rounds when more than 150 behind and in none when more than 150 ahead. That describes this bidder; it is not a bound, because a 15-trick final round can swing a player's score by 320 points (+170 for making a bid of 15, −150 for taking all 15 tricks after bidding 0).

### 8.3 Earlier rounds add little

Extending the same bidder to rounds 13 to 15, with the remaining rounds valued by a normal approximation, gives +3.7 ± 0.9 points of win share at a cost of 6.8 ± 1.3 points of score over 8,000 games. On the same deals it wins 0.6 ± 0.9 points more often than the last-round-only bidder, which is not distinguishable from zero. Against expected-score opponents nearly all of the match-level gain is in the final round.

### 8.4 When everyone bids for the win

If all four players use the last-round bidder, the final round changes character. Over 3,000 games the table is overbid in 61.5% of final rounds against 21.1% under expected-score play, and the mean bid surplus is +1.39 tricks against zero. Players make their final bid 51% of the time instead of 60%, and the mean final-round score falls from 29.1 to 21.4 points. The leader before the round still wins 78.5% of the time against 80.7%, a difference of 2.2 ± 1.8 points. Each bidder here assumes the others maximize expected score, so this profile is not an equilibrium of the match game; it shows the direction of the effect.

### 8.5 What the experiment leaves out

Before the final round 29% of players are more than 150 points behind. Under expected-score play a player more than 90 points behind wins 3 games in 10,000 (Section 8.1), but he is not strictly out of the game, since the final round can swing a score by 320 points. A player with no chance at all is indifferent among all his plays under the match objective, and Proposition 5 applies with full force: his choices decide which contender makes his bid. Tournament regulations handle this by requiring everyone to keep playing for his own score. An equilibrium analysis of the match game has to model it; Section 8.6 does so in miniature.

### 8.6 Equilibrium under the match objective, in miniature

Sections 8.2 to 8.4 let players bid for the win while everyone followed one fixed rule. In two miniature games we computed profiles in which all three players maximize their probability of winning the match and respond to each other. M6 has six cards, two suits of two ranks, a Wizard and a Jester, and rounds of one and two cards. M9 is the nine-card deck of Section 6.8, with rounds of one, two and three. A match is computed backward: the last round once for every score position that can arise, and each earlier round with the values of the next as payoffs. The certificate is the exact gain in win probability that a deviating player could get over the whole match, computed for each of the three starting positions. The three gains sum to 0.0001 percentage points in M6 (at most 0.00005 for any one) and to 0.08 in M9 (0.0277, 0.0240 and 0.0243, at most 0.03 for any one). A referee recomputed all of M6 in exact arithmetic and, for M9, the last round at level scores. A second evaluator, built on the referee's own rules engine and sharing only the strategy format with the solver, then recomputed all of M9 by backward induction over its 315 score states without using any of the solver's values: it reproduces every state's win probabilities and best-response values to 5 × 10^-13 and the three gains above (`ext/referee2/match/x9/`). Its arithmetic is double precision, not exact.

| Quantity | M6 | M9 |
| --- | --- | --- |
| Win probability by starting seat: first bidder, second, first dealer | 31.6% / 30.7% / 37.7% | 37.4% / 31.9% / 30.8% |
| Loss in win probability from playing for points among players who play for the win | 3.0 to 3.6 points | 6.4 to 12.3 points |
| Last-round bid distributions that differ from the expected-score bid (total-variation distance) | 21% to 29% | 34% to 45% |
| Matches in which a player who can no longer win decides who does | 6.1% | 24.1% |

Four things follow.

1. **Playing for points is costly once the others play for the win.** The losses in the table belong to one particular points strategy. What it does in situations that points players never reach among themselves is arbitrary, and in M6 the loss ranges from 1.7 to 10.9 points over all ways of filling those in. Whatever it does there, it loses at least 1.7 to 2.6 points, depending on the seat.
2. **The objective bites in the last round.** In M9 the match profile's bid distribution differs from the expected-score one by 1% in round 1, 5% to 8% in round 2 and 34% to 45% in round 3, measured as the total-variation distance between the two distributions at each decision, averaged with the weights of the match profile's own play. For a pure strategy this is the share of decisions at which the bid differs. This agrees with Section 8.3.
3. **Leaders shade down and trailers reach up in M9.** In the last round a sole leader's bid is more often below an independent draw from the expected-score bids than above it, and a trailer's the reverse, as Proposition 6 suggests. M6 does not show it; there leaders also bid higher more often.
4. **Bids that are not meant to be made occur in equilibrium play.** In the last round of M9 at level scores, the first bidder with two low cards and the Jester cannot win a trick. Expected-score play bids zero. The match profile bids one: he wins the match 15.7% of the time after it, against 9.7% after the honest zero even with his best card play. He bids one with 8 of his 19 kinds of hand there, so the others cannot tell the empty hand from a real one.

These are small games, and the sizes should not be carried over to the real deck. M9 has one full run. The eight runs of M6 reach profiles whose win probabilities differ by up to 0.9 points, far more than their certificates, so the match game has several near-equilibria too. And an equilibrium strategy of the match game is not a best response to expected-score players: in one seat of M6 it does 5 points worse against them than expected-score play does.

## 9. Practical strategy

Six habits carry most of what this analysis offers a human player at a table of four. Each is tied to the section that supports it. Section 9.7 adds the opening bids of round 2 at a table of three, read off a computed equilibrium.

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

For close calls use Proposition 1. If your misses are by a single trick, a higher bid is right when you would make it at least 75% as often as the lower one going from 0 to 1, 80% from 1 to 2 and 83% from 2 to 3. When two neighboring counts look equally likely, bid the higher, unless you expect to finish at or below the lower one more than half the time. That rule is for a count that does not depend on the bid, as in round 1. Where you could usually get rid of a doubtful card after passing on it, the bar is higher: count it only when q > (3/4)(1 − d), with q its chance of winning when you play to win it and d its chance of winning when you try to lose it. With d = 0.2 the bar is 60%. Players' usual advice, to bid the lower number when unsure, amounts to the judgment that d is small.

### 9.2 Play round 1 by the exact equilibrium

These are the four-player rules after a suited turn-up. First to bid, bid 1 with a Wizard or a trump from the 4 up, and with the trump 3 unless the 2 was turned up; never with a side-suit card. Later, bid 1 on any trump if everyone before you passed. After one earlier bid of 1, bid only on one of the top three trumps in seat 2 and the top four in seat 3 or as dealer, or the top five as dealer when seat 1 passed. After two, bid on no trump. "Top" counts your own card among the trumps not turned up. With a Wizard, bid 1 unless two players before you have bid 1; the one exception is the dealer, who still bids 1 if seat 3 was one of the two. As dealer with a Wizard turned up, make your own suit trump unless you hold a 2 or a 3 (Section 5).

### 9.3 Treat every bid as evidence

Bids tell you where the strong cards are. Ignoring them costs the last bidder 4 points per round in the small game, and it is the main reason open-hand search is exploitable there (Sections 6.4 and 6.5). In the full game the dealer's seat is worth 2.6 points per round more than the first seat (Section 7.5).

### 9.4 Play to your number

Steering the play is worth more than the bid itself: 9.1 points per round against 5.5 (Section 7.2). The players that earn those points do two things. Once they have their tricks they get rid of the cards most likely to win another, as zero-bidders do in the small game (Section 6.2). While short, they count cards to judge which of theirs will still win. Under the players tested, a side Ace wins more often in a short suit than in a long one, and a small trump the reverse (Section 7.4); that is a frequency, not a statement about control of the suit. When to play a Wizard depends on the bids behind you in the small game, but no timing rule was tested in the full game.

### 9.5 Watch the bid total

When the bids add up to the tricks, 73% of players make their bid; when the table is underbid, 65%; when overbid, 61% (Section 7.5). On an underbid table someone must take a trick he does not want, and on an overbid table someone must fall short (Lemma 3). The bid total tells you which kind of round it is before the first card is played. How to adjust the play was not tested here. The fitted bidding rule makes one adjustment: it values a hand a fifth to a third of a trick lower for each trick by which the earlier bids exceed par (Section 9.1).

### 9.6 In the last round, bid for the win

Expected score is the wrong target at the end (Section 8). Trailing the leader by 50 to 150 points before the last round, bid about one trick more than your hand is worth. Leading by 20 to 90, bid the number you are most likely to make, which is usually lower. Beyond 150 points either way the simulated bidder almost never changed its bid, and a player more than 90 points behind wins 3 games in 10,000 under expected-score play (Section 8.1); this is an observation about those simulations, not a bound, since a 15-trick final round can swing a score by 320 points. These adjustments were measured against opponents who keep maximizing expected score. When all four players bid for the win the final round is overbid six times in ten (Section 8.4), and the right adjustment at such a table was not computed.

### 9.7 Round 2 at a table of three

For three players the first bidder's bids in round 2 can be read off the real-deck profile of Section 6.7. After a suited card is turned up, with trumps ranked among the twelve still unseen:

| Hand | Bid |
| --- | --- |
| Two Wizards; Wizard and any trump; Wizard and a side King or Ace | 2 |
| Wizard and a side card up to the Queen; Wizard and Jester | 1 |
| Two trumps | 2, except nine pairs of low trumps, which bid 1, and the second-lowest trump with the sixth-lowest, which bids 1 with probability 0.31 and 2 with 0.69 |
| Trump and side Ace | 2, but 1 with one of the three lowest trumps |
| Trump and a lower side card | 1, but 2 when both are high: from the fifth-lowest trump with a King or Queen up to the top trump with an 8 or better |
| Trump and Jester; Jester and a side King or Ace | 1 |
| Side Ace and another side card | 1, but 0 with the 2, 3 or 4 of the Ace's own suit |
| Two side cards below the Ace, different suits | 1 with a King or Queen, or a Jack beside a 7 or better; otherwise 0. A Jack with a 6 depends on the suits (below) |
| Two side cards below the Ace, one suit | 1 with King and 7 or better, Queen and 8 or better, or Jack and 10; otherwise 0. A Jack with a 9 depends on the suit (below) |
| Jester and a side card up to the Queen; two Jesters | 0 |

In this profile the first bidder never bids zero with a Wizard or a trump, and all but 2 of his 1,380 kinds of hand have a single bid. The seats behind him bid lower with the same cards: holding a trump and a low side card, the dealer bids zero 23% of the time. The full tables are in Appendix B.

The three side suits are interchangeable, yet the computed profile is not symmetric across them at three kinds of hand, all near-ties. With the eleventh-lowest of the twelve unseen trumps and a side 8 it bids 1 in one suit and 2 in the other two (at most 0.38 points apart). With a Jack and a 6 of two different side suits it bids 1 in two of the six suit arrangements, 0 in three and a mixture of 0.29 and 0.71 in one (at most 0.15 points apart). With a Jack and a 9 of one suit it bids 1 in two suits and 0 in the third (at most 0.18 points apart, and 0.0005 in the suit where it bids 0). The table gives the bid that holds in every suit.

Two cautions. Like every result of Section 6 this is one near-equilibrium, for three players, and its bids are best against opponents who play their part of it. And its certificate allows a gain of about 0.001 points per round, which leaves room for either bid at hands where two bids are almost equally good, so the thresholds should not be read as sharp.

## 10. Limitations and open problems

Wizard is not solved, and this paper does not solve it.

**What "solved" would mean.** For two-player zero-sum games the word has settled meanings. A game is ultra-weakly solved when its value is known, weakly solved when a strategy that secures the value from the start is known, and strongly solved when one is known from every position (Allis, 1994). Heads-up limit hold'em was called essentially weakly solved once a strategy was computed whose losses could not be told from zero in a lifetime of play (Bowling et al., 2015). None of these carries over to Wizard. With three or more players there is no value to know: equilibria differ in value, and a player's part of one equilibrium is no protection when the others play their parts of another (Sections 4.5, 5.3 and 6.6). What can be offered is narrower: exact equilibria where they can be computed, profiles with a computed bound on what any one player could gain where they cannot, and an account of how many different ones were found. The table states what kind of evidence stands behind each result.

| Result | Game | Status |
| --- | --- | --- |
| Optimal-bid rule, convexity, conflict lemma | any | proved |
| Last-round threshold | any | proved for a known target that the player's own tricks do not move |
| Non-uniqueness of optimal play | any, three or more players | known in general; here proved by example for a position, proved for round 1 after a Wizard turn-up at every table size, and shown by exact Nash equilibria for rounds with card play on 7, 8 and 11 cards |
| Round 1 equilibrium | 60 cards, 3 to 6 players | exact; outcome unique for 56 of 60 turn-ups; for a Wizard turn-up one point of a continuum, selected by even tie-breaking |
| Near-equilibrium at hand size two, reduced decks | 11 to 36 cards, 3 players | total best-response gain 0.0004 to 0.0061 points per round; confirmed by separate code on the 11-, 16- and 20-card decks, on a 24-card deck with four Wizards and four Jesters (D24) and on W24, each in all three turn-up classes, and on the suited and Jester turn-ups of W28, not on the Wizard turn-up of W28 or on 32 and 36 cards; one near-equilibrium of several |
| Near-equilibrium at hand size two, real deck | 60 cards, 3 players, 56 of 60 turn-ups | best-response gain 0.0028 after a suited turn-up and 0.0039 after a Jester; no separate check at this size; Wizard turn-up not run |
| Near-equilibrium at hand size three | 9 cards, 3 players, last round | best-response gain 0.0010, confirmed by a referee's evaluator; the solver did not converge |
| Exploitability of heuristics and open-hand search | 9 to 24 cards, 3 players | exact |
| Near-equilibrium of the match game | 6 and 9 cards, 3 players | total gain over the three starting positions 0.0001 and 0.08 percentage points of win probability (at most 0.00005 and 0.03 for any one position); the 6-card match confirmed in exact arithmetic, the 9-card match by an independent evaluator in double precision |
| Strength of players, card values, position, skill and luck | 60 cards, mainly 4 players | simulation with confidence intervals; relative to the players simulated |
| Exploitability of the heuristic | 60 cards, 4 players | at least 7.2 ± 0.7 points per round for one seat; no upper bound |
| Match-level bidding | 60 cards, 4 players | simulation of one deviating player, and of all four using the same bidder, which is not an equilibrium |

**What is missing.**

1. **Most of the real game.** Rounds with card play on the real deck are certified only at hand size two, for three players, and not after a Wizard turn-up, which needs 17 GB with this solver. Four players would need a table of about 4 TB. Hand size three was reached only in the last round of a nine-card deck, where regret minimization did not converge. A real game has 10 to 20 rounds.
2. **Checks by separate code stop at 28 cards.** The certificates for the Wizard turn-up of W28, for 32 and 36 cards and for the real deck come from the solver's own evaluation code. That code agrees with brute force on the 11-, 16- and 20-card decks, on a 24-card deck with four Wizards and four Jesters (each in all three turn-up classes) and on the suited game of W24, and with a referee's evaluator on all three turn-up classes of W24 and on the suited and Jester turn-ups of W28, to within 7 × 10^-8 points in each game (`ext/referee2/small/x2/`); its two evaluation routines agree on the real deck, but no second program has walked the larger games. The certificate of the nine-card match game was confirmed by separate code in double precision, not in exact arithmetic.
3. **Exploitability in the full game.** The full-game players are heuristics and search built on them. One seat can take at least 7 points per round from the heuristic, and nothing bounds the figure from above. Search players resisted the exploiters tried, which model their opponents as heuristics; how exploitable they are is unknown.
4. **Equilibrium selection.** With three or more players there are many equilibria. Round 1 after a Wizard turn-up has a continuum of them, and the set was mapped only within one family for three players. The structure reported in Sections 6.2 and 9.7 describes one near-equilibrium each. The exact equilibria of Section 6.6 are plain Nash equilibria: none was shown to be sequentially rational, and as found each contained a threat that a rational dealer would not carry out.
5. **The match objective.** An equilibrium of the match game was computed only for six and nine cards, with one full run for nine. Section 8 otherwise studies one player who departs from expected-score play near the end, and four players who all use that same bidder. How large the effects of Section 8.6 are on the real deck is unknown.
6. **Conventions in the full-game experiments.** The dealer's trump choice after a Wizard turn-up is fixed by rule rather than optimized. The three-player heuristic did not calibrate stably without damping. The variant experiment did not re-tune the players.
7. **Tournament formats.** Official tournaments play ten deals per game with a bid-sum restriction. Apart from round 1 and Section 7.7 these formats were not analyzed.

**Open problems.** (i) Hand size two on the real deck after a Wizard turn-up, and for four players. (ii) An upper bound on the exploitability of any full-game player. (iii) Hand size three with a turned-up card, and a method that converges there. (iv) Equilibria with different seat values in rounds with card play that are sequentially rational everywhere, and exact ones on the real deck. (v) An equilibrium of the final round under the match objective on the real deck. (vi) The complexity of deciding the outcome of open-hand Wizard under the exact-bid objective, which existing trick-taking results do not cover.

## 11. References

Bibliographic details were checked against publisher, arXiv or Crossref records on December 13, 2026. Two page ranges (Zinkevich et al.; Lanctot et al.) come from an index only. Entries added on December 14, 2026 (Allis, Arnaus Comellas, Bowling et al., Lalwani et al., Ledoux, Littman et al., Neustifter, Snelleman, Sturtevant, Szafron et al., Taylor, Waitman, and the dates of the Wikipedia revisions) were checked against DBLP, arXiv, Crossref, Zenodo, the MediaWiki revision history, university repositories or the documents themselves.

**Rules and history**

- U.S. Games Systems. [Original Wizard card game rules](https://www.usgamesinc.com/files/attachments/850/2025_Wizard%20rules.pdf), revised 8/2023; [FAQ](https://www.usgamesinc.com/files/attachments/850/2025_FAQ_wizard.pdf), revised 8/19/25; [The development of Wizard card game](https://www.usgamesinc.com/The-Development-of-Wizard-Card-Game.html).
- AMIGO Spiel + Freizeit. [Wizard, English manual](https://blog.amigo-spiele.de/content/ap/rule/06900-GB-AmigoRule.pdf), version 3.0; [Turnierrichtlinien Wizard 2026](https://blog.amigo-spiele.de/wp-content/uploads/2026/04/Turnierrichtlinien_Wizard_2026.pdf).
- Wizard Cards International. [Tournament rules](https://www.wizardcards.com/viewthread.php?tid=191); [Guidebook 2023](https://www.wizardcards.com/viewthread.php?tid=3880) and [Strategies](https://www.wizardcards.com/viewthread.php?tid=507) (first post February 27, 2005), community forum threads.
- Wikipedia. [Wizard (card game)](<https://en.wikipedia.org/wiki/Wizard_(card_game)>), section "First hand probabilities", added in the revisions of [March 1, 2012](<https://en.wikipedia.org/w/index.php?title=Wizard_(card_game)&oldid=479566938>) and [March 9, 2012](<https://en.wikipedia.org/w/index.php?title=Wizard_(card_game)&oldid=480951499>).

**Wizard and related games**

- Arnaus Comellas, M. (2023). Jugador d'un joc de cartes interactiu. Bachelor thesis, Universitat Autònoma de Barcelona. [PDF](https://ddd.uab.cat/pub/tfg/2022/tfg_1335028/Informe_Final.pdf)
- Backhus, J. C., Nonaka, H., Yoshikawa, T., Sugimoto, M. (2013). Application of reinforcement learning to the card game Wizard. IEEE 2nd Global Conference on Consumer Electronics, 329–333. [doi:10.1109/GCCE.2013.6664846](https://doi.org/10.1109/GCCE.2013.6664846)
- Backhus, J. C., Nonaka, H., Yoshikawa, T., Sugimoto, M. (2014). Testing of several function approximations for a partially observable card game. IPSJ SIG Technical Report 2014-EC-32(14), 1–6. [PDF](https://ipsj.ixsq.nii.ac.jp/record/101471/files/IPSJ-EC14032014.pdf)
- Buro, M., Long, J. R., Furtak, T., Sturtevant, N. (2009). Improving state evaluation, inference, and search in trick-based card games. IJCAI-09, 1407–1413.
- Cohensius, G., Meir, R., Oved, N., Stern, R. (2020). Bidding in Spades. ECAI 2020. [arXiv:1912.11323](https://arxiv.org/abs/1912.11323)
- Ginsberg, M. L. (2001). GIB: imperfect information in a computationally challenging game. Journal of Artificial Intelligence Research 14, 303–358. [doi:10.1613/jair.820](https://doi.org/10.1613/jair.820)
- Lalwani, Y., Patel, M., Gaikwad, P., Mishra, A., Shaikh, S. (2026). PANES: policy-guided asymmetric Nash equilibrium search. Preprint, Zenodo. [doi:10.5281/zenodo.23610371](https://doi.org/10.5281/zenodo.23610371)
- Ledoux, A. (2024). Wizard (card game). Blog post, August 17, 2024. [Page](https://www.antoineledoux.com/posts/wizard/)
- Littman, M. L., Ravi, N., Talwar, A., Zinkevich, M. (2006). An efficient optimal-equilibrium algorithm for two-player game trees. UAI 2006. [arXiv:1206.6855](https://arxiv.org/abs/1206.6855)
- Neustifter, R. (2016). Wie man bei Wizard und anderen Kartenspielen gewinnen kann. Diploma thesis, University of Vienna. [PDF](https://utheses-gateway.univie.ac.at/api/document/get/file/38201)
- Schumacher, J., Pleines, M. (2022). Improving bidding and playing strategies in the trick-taking game Wizard using deep Q-networks. IEEE Conference on Games, 307–314. [arXiv:2205.13834](https://arxiv.org/abs/2205.13834)
- Snelleman, T. (2020). Strategic gambling in DiminishingBridge. Bachelor thesis, Leiden University. [PDF](https://theses.liacs.nl/pdf/2019-2020-SnellemanT.pdf)
- Solinas, C., Rebstock, D., Sturtevant, N. R., Buro, M. (2023). History filtering in imperfect information games: algorithms and complexity. NeurIPS 36. [arXiv:2311.14651](https://arxiv.org/abs/2311.14651)
- Taylor, P. (2021). Analysis of one-card Oh Hell! Notes and Python code, GitHub repository pjt33/oh_hell_analysis, February 24–25, 2021. [Repository](https://github.com/pjt33/oh_hell_analysis)
- Waitman, K. (2025). Whist Whiz: computing optimal strategy gameplay for Contract Whist variants. Senior thesis, Princeton University. [Record](https://theses-dissertations.princeton.edu/handle/88435/dsp01n296x259m)
- Waters, C., Dippel, J., Jeggle, K., Ullrich, T. J. (2019). Applying reinforcement learning to the game of Wizard. Unpublished course-project manuscript, TU Berlin. [Repository](https://github.com/tabularaza27/wizard)

**Search and equilibrium computation**

- Allis, L. V. (1994). Searching for solutions in games and artificial intelligence. PhD thesis, University of Limburg, Maastricht. [PDF](https://project.dke.maastrichtuniversity.nl/games/files/phd/SearchingForSolutions.pdf)
- Bonnet, É., Jamain, F., Saffidine, A. (2013). On the complexity of trick-taking card games. IJCAI 2013, 482–488.
- Bowling, M., Burch, N., Johanson, M., Tammelin, O. (2015). Heads-up limit hold'em poker is solved. Science 347(6218), 145–149. [doi:10.1126/science.1259433](https://doi.org/10.1126/science.1259433)
- Brown, N., Sandholm, T. (2019). Superhuman AI for multiplayer poker. Science 365(6456), 885–890. [doi:10.1126/science.aay2400](https://doi.org/10.1126/science.aay2400)
- Cowling, P. I., Powley, E. J., Whitehouse, D. (2012). Information set Monte Carlo tree search. IEEE Transactions on Computational Intelligence and AI in Games 4(2), 120–143. [doi:10.1109/TCIAIG.2012.2200894](https://doi.org/10.1109/TCIAIG.2012.2200894)
- Frank, I., Basin, D. (1998). Search in games with incomplete information: a case study using Bridge card play. Artificial Intelligence 100(1–2), 87–123. [doi:10.1016/S0004-3702(97)00082-9](<https://doi.org/10.1016/S0004-3702(97)00082-9>)
- Gibson, R. G. (2014). Regret minimization in games and the development of champion multiplayer computer poker-playing agents. PhD thesis, University of Alberta.
- Kahn, J., Lagarias, J. C., Witsenhausen, H. S. (1987). Single-suit two-person card play. International Journal of Game Theory 16(4), 291–320. [doi:10.1007/BF01756027](https://doi.org/10.1007/BF01756027)
- Lanctot, M., Waugh, K., Zinkevich, M., Bowling, M. (2009). Monte Carlo sampling for regret minimization in extensive games. NeurIPS 22, 1078–1086.
- Long, J., Sturtevant, N., Buro, M., Furtak, T. (2010). Understanding the success of perfect information Monte Carlo sampling in game tree search. AAAI-10, 134–140. [doi:10.1609/aaai.v24i1.7562](https://doi.org/10.1609/aaai.v24i1.7562)
- Luckhardt, C. A., Irani, K. B. (1986). An algorithmic solution of N-person games. AAAI-86, 158–162.
- Risk, N. A., Szafron, D. (2010). Using counterfactual regret minimization to create competitive multiplayer poker agents. AAMAS 2010.
- Sturtevant, N. R. (2003). Multi-player games: algorithms and approaches. PhD thesis, University of California, Los Angeles. [PDF](https://webdocs.cs.ualberta.ca/~nathanst/papers/multiplayergamesthesis.pdf)
- Sturtevant, N. R., Korf, R. E. (2000). On pruning techniques for multi-player games. AAAI-00, 201–207.
- Szafron, D., Gibson, R., Sturtevant, N. (2013). A parameterized family of equilibrium profiles for three-player Kuhn poker. AAMAS 2013, 247–254. [PDF](https://www.cs.ualberta.ca/~games/poker/publications/AAMAS13-3pkuhn.pdf)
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

Supporting tables are in Appendix: the complete round-1 rule for three, five and six players, the convergence, multiplicity and cross-play tables of the small games, the full-game tables by suit length, hand size and table size, and the tables of the second round of work: other round-1 equilibria, larger decks, the real-deck bids, the tournaments with larger samples and the match game.

All code and raw outputs are in the repository that accompanies this paper: the shared rule engine, the exact round-1 solver and its validators, the small-game solvers, the full-game simulator, the match-level experiments, and the work packages and referee checks of the second round. Every experiment is seeded, and the README gives the command behind each table.

The work was carried out on December 13, 2026 by an AI model coordinating four parallel AI agents (rules and literature, exact round-1 equilibrium, small-game equilibria, full-game simulation). Two independent referee agents then rechecked the paper, one recomputing the numbers with its own code and one checking the theory, and a third checked the corrected text against the source files. No human has checked the proofs or the code.

A second round on December 14, 2026 used six more agents: a wider literature search, exact theory, complete small games, the match objective, larger decks and full-game tournaments. Five referee agents then recomputed the headline numbers with code of their own before any of it entered this paper. They confirmed every number they recomputed and changed how four results are described: the range of round-1 equilibria, where one end was wrong; the exact equilibria with card play, which rest on threats that are not credible and whose first reported pair did not survive the removal of those threats; the cost of playing for points in the match game; and a position effect in the tournaments, which was an artifact. The literature pass corrected the attribution of the 3/7 rule and of non-uniqueness. Three things had no separate check: the real-deck computation of Section 6.7, the decks of 28 to 36 cards, and the nine-card match game beyond one score position. A fourth pass on December 21, 2026 checked the Wizard and Jester turn-ups of W24, the suited and Jester turn-ups of W28 and the whole nine-card match game with separate code; the real deck, the Wizard turn-up of W28 and the decks of 32 and 36 cards remain unchecked. The last step of Section 6.6, on whole-round equilibria without dominated cards, was added after the referee reports and was not refereed. As before, no human has checked any of it.
