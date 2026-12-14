> Written by the literature agent of the second pass on December 14, 2026 and handed back as text; the coordinator saved it here unchanged apart from this note. Its search logs are `search_log.tsv` and `api_queries.tsv`.

> Note added after an audit on December 14, 2026: this pass missed Taylor (2021), an analysis of one-card Oh Hell for three to seven players, and it summarizes Snelleman (2020) as reporting results against non-human players only, although that thesis also reports matches against human players. See the third pass at the end of `lit/REPORT.md`.

# Second literature review for "The game theory of Wizard"

Written by a literature agent on December 14, 2026 (UTC), between 03:29 and about 04:15. Scope: tasks A to E of the coordinator's brief (prior computations, bots, claims of "solved", prior art for the paper's own results, expert strategy). Nothing outside `ext/lit2/` was changed.

How to read this report

- Every source carries how it was read. "Fetch summary" means a fetch service returned an answer to my questions about the page instead of the raw text; such a reading can miss or garble detail, and I say so where it matters. "Read directly" means I saw the text itself.
- Tags: **VERIFIED** = I opened a page or document that shows authors, title, venue and year, or a Crossref, arXiv, DBLP or Zenodo record. **UNVERIFIED** = not confirmed; the gap is stated.
- At most one short quotation per source. Everything else is paraphrase.
- "(my check)" and "(my derivation)" mark my own arithmetic or inference, not sourced facts.
- No copies of papers or web pages are stored in the repository. Only URLs.
- A statement that nothing was found is only as strong as Section 6 (the search log) and Section 7 (what I could not open). Google Scholar was again not searched.

## 0. What changes

1. **The 3/7 rule is eleven years older than the paper says, and the direction of copying is reversed.** The English Wikipedia article on Wizard has carried a section "First Hand Probabilities" since March 1, 2012, with the 42.86% break-even and first-bidder thresholds, and since March 9, 2012 with the present formula and thresholds. The 2023 forum reply that the paper credits repeats the 2012 text. Section 3 says the opposite ("a 2023 reply ... reproduced on Wikipedia"). This must be corrected.
2. **A 2024 blog post simulates round 1 for every seat and three to six players** (Ledoux). It has no inference from bids and no dealer choice, and its bidding advice is not score-maximizing, so the paper's exact solution is not anticipated. But "that analysis covers seat 1 only" is no longer a full account of the informal precedents.
3. **Non-uniqueness of optimal play through an indifferent player is a known result**, not a contribution: Luckhardt and Irani (1986) for the existence of several equilibrium points, Sturtevant (2003) with a Hearts position of exactly this kind, Szafron et al. (2013) for three-player Kuhn poker. The paper's position is a Wizard instance of it. The abstract lists it as one of three exact results without attribution.
4. **Choosing the bid that maximizes expected score is older than the two sources the paper credits.** GIB did it for Bridge by 2001 (Ginsberg), and the 2012 Wikipedia text does it for the one-card deal. "The idea is theirs" should go.
5. **The central negative claim survives.** I found no computation of an equilibrium, a best response or an exploitability number for Wizard, or for any exact-bid game with hidden hands and three or more players. The nearest items: PANES (four-player Judgement, neural fictitious self-play; it asserts approach to equilibrium and reports no certificate), Solinas et al. (three-player Oh Hell on tiny decks, value estimation only), and a 2026 preprint that runs general-sum regret minimization on an abstraction of three-player Auction Bridge, which is not an exact-bid game and reports no exploitability.
6. **Nobody claims that Wizard or Oh Hell is solved.** The paper's own wording goes too far in two places: "Small versions of Wizard are solved numerically" (Section 1) and "can be solved numerically" (Section 6). Under the accepted definitions these are certified approximate equilibria, not solutions.
7. **PANES is now citable**: five named authors, a Zenodo preprint with a DOI, read in full.
8. **Expert advice disagrees with the paper on close calls.** The publisher's own strategy thread (2005) and a 2026 player thread say: when unsure, bid lower. The paper says ties go up. The two are reconciled by a one-line extension of Proposition 1 (Section 4, note 1), and the paper should say so, because as printed Section 9.1 contradicts the most common piece of expert advice.

## 1. New items

### 1.1 Prior analysis of the one-card deal

**[Wikipedia2012]** English Wikipedia, "Wizard (card game)", section "First Hand Probabilities". VERIFIED. Read directly: the revision list of the article (228 revisions, July 22, 2004 to December 10, 2026) and the wikitext of three revisions, through the MediaWiki API.

| Revision | Date (UTC) | Editor | Content of the section |
| --- | --- | --- | --- |
| 476346695 | February 11, 2012 | anonymous | No such section. |
| [479566938](https://en.wikipedia.org/w/index.php?title=Wizard_(card_game)&oldid=479566938) | March 1, 2012 | anonymous (an IP address) | Section added. It reasons that a correct bid of one scores 30 and a correct zero 20, so the two bids have equal expected value at a winning chance of about 42.86%, where each is worth about 7.14 points. It says this holds only for the player on lead, who has no information from other bids. Thresholds for the leader: three players, any trump or a side-suit Jack; four players, the 4 of trump; five players, the 7 of trump; no trump: always with three players, a 4 or higher with four, a 7 or higher with five. |
| [480951499](https://en.wikipedia.org/w/index.php?title=Wizard_(card_game)&oldid=480951499) | March 9, 2012 | the same IP address | Rewritten to the text that stands today: 58 unknown cards, win probability (x/58)((x−1)/57) for three players and "similar" for more, minimum x of 39, 44, 49, 50 for three to six players, thresholds as cards (four players the 3 of trump, or the 4 if the 2 or 3 is turned up; five players the 9 of trump; six players the 10), and the Jester turn-up cases. |

The current article carries two original-research tags on the section and no citation (fetch summary of the live page). One quotation from the March 1 text: "there is a statistically correct bid for any given card".

Bearing on the paper.
- The 3/7 break-even, the value 50/7 at the break-even (the paper's minimum of V in Section 4.2), and first-bidder thresholds were public in March 2012. The paper's Section 3 dates them to 2023.
- The forum reply of April 10, 2023 (see [WC-Guide] in 1.7) gives the same thresholds as the March 9, 2012 revision, item for item, including the 58 unknown cards. The reply is the copy. Whether the two authors are the same person is unknown and does not matter for priority.
- The March 1 thresholds for four and five players (4 of trump; 7 of trump) differ from the March 9 ones (3 of trump with an exception; 9 of trump). The paper's exact first-bidder rule is the 4 for four players and the 8 for five, each one rank lower when the turn-up outranks the card. So the March 9 four-player rule equals the exact one, the March 9 five-player threshold is one rank too high, as the first review found, and the March 1 five-player value is one rank too low unless the turn-up outranks the card. (my check against the inequality of Section 5.1: with five players a trump with H higher unseen trumps wins with probability 0.459 at H = 6 and 0.420 at H = 7; with four players 0.429 at H = 10 and 0.400 at H = 11.)
- The March 1 text states the limitation itself: it applies to the player on lead only.

**[Ledoux2024]** Ledoux, A. (August 17, 2024). "Wizard (card game)". Blog post, https://www.antoineledoux.com/posts/wizard/. VERIFIED as a page (author from the site name). Read: two fetch summaries of the text; the four result tables are images and were not read.
- A Python Monte Carlo of round 1: one million deals for each table size from three to six, giving the chance that each card wins the trick in each seat, and the expected score of a bid of one, 30p − 10(1 − p).
- No conditioning on earlier bids. A dealer who turns up a Wizard names a suit at random.
- It never computes the expected score of a bid of zero. Its recommendations for the first seat (four players: any trump or a side-suit 9 or higher; five players: any trump or a side-suit Ace) coincide with a winning chance above 1/4, the point at which a bid of one has positive expected score, not with the 3/7 comparison. (my check: with four players a side-suit 9 on lead wins 25.2% of the time and an 8 wins 23.1%; with five players a side Ace wins 26.4% and a King 23.9%.) By the paper's Section 5.1 a side-suit Ace on lead is a pass with four or more players.
- It cites Wikipedia for the rules only, and does not mention the 3/7 section.
- Bearing: a second informal precedent, and the only one found that tabulates all seats for all table sizes. It does not give an equilibrium, and its bidding advice is not score-maximizing. Section 3 should cite it and say what it lacks.

**[Neustifter2016]** already cited. Re-read through a fetch summary (the first 100,000 of 199,417 characters). Confirmed: diploma thesis, Vienna, 2016, supervisor P. Raith; three players and a fixed trump for the trick-winning tables; no bidding rule, no use of the scoring to decide a bid, no inference from bids. The paper's description stands.

**[Rothe2026]** Exercise sheet 5, "Algorithmic Game Theory", J. Rothe, University of Düsseldorf, https://ccc.cs.uni-duesseldorf.de/~rothe/SPIELTHEORIE/blatt05.pdf. Read: fetch summary. The copy I read is dated May 20, 2026; the first review called it a 2022 sheet, so the file at that address has probably been replaced. Problems 2 and 3 are two-player toy games named "Wizard I" and "Wizard II" (three cards 1 to 3, each player sees the other's card and not his own, predicts whether he wins, one point for a correct prediction; then a four-card version with two colors). Students draw the game tree and discuss advantage and bluffing. No equilibrium is asked for in these two problems and no solution is given. Bearing: none on the claims.

**Not found**: any analysis of the one-card deal older than March 2012, for Wizard or for Oh Hell. The Oh Hell article on Wikipedia has no strategy or probability section (fetch summary). The one-card calculator on ludocode.com shows no date and gives no bidding advice (fetch summary). No German-language analysis turned up besides Neustifter.

### 1.2 Equilibrium computations and their nearest neighbors

**[PANES2026]** Lalwani, Y., Patel, M., Gaikwad, P., Mishra, A., Shaikh, S. (2026). "PANES: Policy-guided Asymmetric Nash Equilibrium Search". Preprint, Zenodo, version 2, published October 24, 2026, doi:10.5281/zenodo.23610371 (the older DOI 10.5281/zenodo.23167962 resolves to the same record). All authors: Thadomal Shahani Engineering College, Mumbai. Code: https://github.com/Jotunn9025/Trick-Taking-Card-Games. VERIFIED. Read directly and in full: the eight-page manuscript at `paper/paper.pdf` of the repository (text extracted by a scraping service), the repository README, and the Zenodo record. Not checked: that the Zenodo file (`PANES_RAIT.pdf`) is identical to the repository copy. The manuscript orders the authors Lalwani, Patel, Mishra, Gaikwad, Shaikh; the Zenodo record orders them as above. No venue is named; the file name suggests a conference submission, which I could not confirm. The work was previously titled "Combining Neural Fictitious Self Play with Monte Carlo Tree Search for Trick-Taking Card Games" (README).
- Game: Judgement (Oh Hell), four players, 52 cards, hand size fixed at 13, trump rotating, the hook rule on the dealer. Scoring is changed to +1 for an exact bid and −1 otherwise.
- Method: four independent neural fictitious self-play agents trained for 600,000 single rounds with dense reward shaping; at decision time an information-set Monte Carlo tree search over determinized deals in which only the agent's own moves branch and opponents are sampled from their learned average policies.
- Results: in 2,000 paired deals the search agent makes its bid 22.7% of the time against 13.5% for the network alone (McNemar test; bootstrap interval of +7.3 to +11.2 points). Self-play accuracy converges near 12%, against 7.7% for random play. About two thirds of failures are overtricks.
- Equilibrium content: none that can be checked. The training objective is described as approaching a Nash equilibrium, and the convergence plateau is called "consistent with approximate Nash equilibrium". There is no exploitability figure, no best-response computation and no NashConv.
- The manuscript says OpenSpiel does not support the game; OpenSpiel does list Oh Hell (first review, Section 2.4).
- Bearing: a 2026 learning paper for a four-player exact-bid game with hidden hands. It does not compute or certify an equilibrium, so it does not contradict Section 3. It should be cited as the closest learning work on the Oh Hell family, with the remark that it reports bid accuracy only.

**[Solinas2023]** already cited. Re-read through a fetch summary of arXiv:2311.14651 to see what is done with Oh Hell. Three players, four ranks, two or three suits, public states with 192 to 544,320 consistent histories; the experiment measures the error of estimating the value of a public state under a fixed joint policy learned by independent Q-learning (random biased policies in the supplement). No equilibrium, regret minimization, subgame solving, best response or exploitability is computed on Oh Hell. The paper's sentence about it stands.

**[Littman2006]** already cited. Re-read through a fetch summary of arXiv:1206.6855. Confirmed: two players, open hands, four and five cards, bidding with the last-bidder restriction, a score of 10 plus the contract made or lost; subgame-perfect equilibria; about 30% and 52% of deals with more than one equilibrium. The authors call optimal equilibria with three or more players "currently an open problem". Section 3's figures stand.

**[Waitman2025]** already cited. Record re-read (fetch summary): abstract only; the file `written_final_report.pdf` is listed with rights "restricted". The abstract does not state deck or hand sizes, results, or whether hands are hidden. The sequence form is a method for imperfect information, which suggests hidden hands, but that is my inference. Still unread.

**[Majumdar2026]** Majumdar, A., Sarkar, S. (2026). "A Statistical Analysis of Three Player Auction Bridge". arXiv:2609.26265 (submitted September 2, 2026; version 2, December 4, 2026). VERIFIED (arXiv record; fetch summary of the full text).
- Three bidders and an exposed dummy, 52 cards, hidden hands, not constant-sum. A contract is made with at least the tricks bid, so this is not an exact-bid game.
- The "Nash equilibrium analysis" is of a 2×2 strategic-form game with payoffs specified by hand. The general-sum regret minimization runs for 20,000 iterations on an abstraction with three hand-strength types for the bidder and one modeled defender.
- No exploitability, NashConv or best-response value is reported. The paper defines exploitability and says a check would be needed to call the result an equilibrium, and concedes that no finite algorithm is known for three or more players.
- Bearing: the nearest thing found to an equilibrium-style computation in a three-player trick-taking game with bids and hidden hands. It is outside the paper's claim on two counts (not exact-bid; no certificate) and shows what the paper's certificates add.

**DBLP**, which the first review could not query, was reached through its search API by way of a scraping service. Title search for "oh hell": 19 hits, all false matches on author names. "trick-taking": 20 hits, of which one concerns an exact-bid game (Schumacher and Pleines). "wizard card": 3 hits, one relevant (Backhus et al. 2013). DBLP indexes titles, so papers that use Oh Hell only in their experiments, as Littman et al. and Solinas et al. do, cannot be found this way.

### 1.3 Multiplicity of equilibria and kingmaking

**[Sturtevant2003]** Sturtevant, N. R. (2003). "Multi-Player Games: Algorithms and Approaches". PhD dissertation, Computer Science, University of California, Los Angeles. https://webdocs.cs.ualberta.ca/~nathanst/papers/multiplayergamesthesis.pdf. VERIFIED from the document (fetch summary of the first 100,000 of 233,734 characters, which includes Chapter 4). No Crossref record exists for the thesis.
- Section 4.3.1 states that a multi-player game can have several equilibrium points with different values, so that max^n can return different results; a figure shows one tree with two valid max^n values, (6, 4, 0) and (3, 5, 2), depending on how a tie is broken. A theorem states that if a player models an opponent's tie-breaking wrongly, the error in the computed value cannot be bounded.
- A Hearts example shows a player who takes no points either way and whose choice decides whether an opponent takes 13 points.
- Test domains include Hearts and three-player Spades. The thesis notes that some Spades variants forbid bids that sum to the number of tricks. Oh Hell is not mentioned in the part read.
- Bearing: this is the paper's Proposition 5 in another trick-taking game, twenty-three years earlier. The paper cites Sturtevant and Korf (2000) and Luckhardt and Irani (1986) for search only.

**[Luckhardt1986]** already cited. Re-read through a fetch summary of the AAAI PDF. It proves that max^n finds an equilibrium point of a finite perfect-information n-person game and states: "There may be more than one equilibrium point." On a tie, each tied choice leads to an equilibrium point. The summary does not say whether the paper remarks that the values differ; Sturtevant (2003) does.

**[Szafron2013]** Szafron, D., Gibson, R., Sturtevant, N. (2013). "A Parameterized Family of Equilibrium Profiles for Three-Player Kuhn Poker". Proceedings of AAMAS 2013, pp. 247–254. Author copy: https://www.cs.ualberta.ca/~games/poker/publications/AAMAS13-3pkuhn.pdf. VERIFIED (fetch summary of the PDF; pages from the Crossref record 10.65109/nhmp5816, whose container title is garbled).
- The authors derive analytically a family of Nash equilibrium profiles of three-player Kuhn poker and prove each member is an equilibrium. They describe the game as possibly the largest multi-player game solved analytically, and leave open whether equilibria exist outside the family.
- In the family one player can move value from one opponent to the other by changing a single parameter, while staying in equilibrium and without changing his own payoff.
- They note that equilibrium strategies are not interchangeable with three players and that regret minimization has no guarantee there.
- Bearing: (i) the standard reference for "several equilibria with different values for the others, selected by an indifferent player" in a hidden-information game; (ii) a model for wording: a named family of exact equilibria, and an explicit statement that the full set is unknown.

**[Ganzfried2018]** Ganzfried, S., Nowak, A., Pinales, J. (2018). "Successful Nash Equilibrium Agent for a 3-Player Imperfect-Information Game". arXiv:1804.04789. VERIFIED as a record; abstract only. An agent that plays an exact equilibrium strategy of a three-player game and does well against varied opponents, offered as evidence that equilibrium strategies can be useful without guarantees. Optional context for Section 4.5. Two later preprints by Ganzfried on computing equilibria of multi-player imperfect-information games (arXiv:2509.25618, arXiv:2606.29169) were seen as abstracts in a paper index; they use three-player Kuhn poker as the benchmark, which shows how small the exactly solved multi-player games still are.

### 1.4 The expected-score bid

**[Ginsberg2001]** already cited (for card play). Section 4 re-read through a fetch summary of arXiv:1106.0669. GIB's "Borel simulation" deals a set of hands consistent with the bidding so far, projects the auction after each candidate bid, scores the resulting contract by the double-dummy result on every deal, and returns the bid with the highest total. That is the choice of the bid with the highest expected score under a sampled distribution, for Bridge, in 2001.
- Bearing: Section 3 says of Waters et al. (2019) and Cohensius et al. (2020) that "the idea is theirs". It is older, and the March 2012 Wikipedia text applies it to Wizard's one-card deal. What the paper adds is the closed form of the difference Δ(b), the extension (3 + k)/(7 + 2k), and the hit-rate form. I found none of these three anywhere.

**Not found**: a treatment of this score (a bonus for the exact count that grows with the count, plus a linear penalty in the distance) in the forecasting or scoring-rule literature, or an analysis of exact-result bonuses in football prediction games. Two web searches only; this is weak evidence.

### 1.5 Bots and learning work on the Oh Hell family

**[Snelleman2020]** Snelleman, T. (2020). "Strategic Gambling in DiminishingBridge". Bachelor thesis, LIACS, Leiden University, dated March 3, 2020; supervisors W. A. Kosters and J. N. van Rijn. https://theses.liacs.nl/pdf/2019-2020-SnellemanT.pdf. VERIFIED (fetch summary of the full text).
- Boerenbridge, the Dutch Oh Hell: 52 cards, four players, hand sizes from 13 down to 1, 10 points plus tricks for an exact bid, the last-bidder restriction.
- Five agents (random, trumping, rule-based, flat Monte Carlo, Monte Carlo tree search); bids from a point count or from simulated trick counts.
- Results by simulation: the tree-search agent wins 58% to 83% of games against three rule-based agents as its budget grows from 10 to 10,000; the flat Monte Carlo agent wins 32% to 38% against three tree-search agents. Four games against humans.
- No game theory, no equilibrium, no analysis of the one-card round.

**[Arnaus2023]** Arnaus Comellas, M. (2023). "Jugador d'un joc de cartes interactiu". Bachelor thesis (TFG), Escola d'Enginyeria, Universitat Autònoma de Barcelona, dated February 2023; supervisor M. I. Vanrell i Martorell. https://ddd.uab.cat/pub/tfg/2022/tfg_1335028/Informe_Final.pdf. VERIFIED (fetch summary).
- La Podrida (La Pocha), the Spanish Oh Hell, with the rule that from the third round the bids may not sum to the number of cards. Built on RLCard.
- A rule-based agent and a Monte Carlo tree search agent with three ways of sampling deals. The tuned search agent wins about 74% of games against three rule-based agents, on ten games per setting.
- No equilibrium, best response or exploitability.

**[AmendZach2021]** The first review saw the slides. The final report is at https://cis.temple.edu/~pwang/5603-AI/Project/2021S/Amend_Zach/Amend_Zach_FinalReport.pdf (J. Amend, C. Zach, "Final Report: Oh, Hell! Card Playing AI Bot", course CIS5603, May 4, 2021; fetch summary). Tree search and Monte Carlo tree search against random play over 500 games; the simple tree-search agents score below random play. No equilibrium.

**[Lotfy2025]** The first review could not open it. The journal page (https://jisem-journal.com/index.php/journal/article/view/13664) gives the abstract (fetch summary): a narrative review of how search agents, evolutionary methods and clustering support the design and testing of trick-taking games, with the author's own patented Estimation variant as the case. No equilibrium, best response or exploitability is mentioned. Record VERIFIED (Journal of Information Systems Engineering and Management 10(4), 2743–2752, doi:10.52783/jisem.v10i4.13664); full text not read.

**[Edelkamp2024]** Edelkamp, S. (2024). "A Framework for General Trick-Taking Card Games". KI 2024, Lecture Notes in Computer Science, pp. 73–85, doi:10.1007/978-3-031-70893-0_6. Record VERIFIED (DBLP key conf/ki/Edelkamp24a; OpenAlex). Content UNVERIFIED: the publisher page could not be fetched and no abstract is indexed. It cites Cohensius et al. I do not know whether it covers exact-bid games.

Citation lists. OpenAlex "cited by" lists for Backhus et al. 2013 (5), Schumacher and Pleines (2), Cohensius et al. (12), Solinas et al. (5), Littman et al. (2, arXiv record) and Backhus et al. 2014 (0); Semantic Scholar lists for the same except Littman et al., where the request failed. No further study of Wizard or Oh Hell is among them. The list for Littman et al. is certainly incomplete: a 2006 conference paper with two recorded citations.

### 1.6 "Solved": definitions and claims

**[Allis1994]** Allis, L. V. (1994). "Searching for Solutions in Games and Artificial Intelligence". PhD thesis, Rijksuniversiteit Limburg, Maastricht (defended September 23, 1994). ISBN 90-9007488-0. https://project.dke.maastrichtuniversity.nl/games/files/phd/SearchingForSolutions.pdf. VERIFIED (fetch summary of the first 100,000 characters, which include Section 1.5).
- Ultra-weakly solved: the game-theoretic value of the initial position is determined. Weakly solved: for the initial position a strategy is known that obtains at least that value against any opposition, with reasonable resources. Strongly solved: such a strategy is known for every legal position.
- The games considered are two-player and zero-sum. All three levels rest on the existence of a game-theoretic value.

**[Bowling2015]** Bowling, M., Burch, N., Johanson, M., Tammelin, O. (2015). "Heads-up limit hold'em poker is solved". Science 347(6218), 145–149. doi:10.1126/science.1259433. VERIFIED (Crossref; fetch summary of the authors' copy).
- They call a game essentially weakly solved when an approximate equilibrium is computed whose exploitability is, in their words, "statistically indistinguishable from zero in a human lifetime of played games".
- The threshold is 1 milli-big-blind per game, argued from a player of 200 hands an hour, 12 hours a day, for 70 years; the computed strategy is exploitable for 0.986.
- They say Allis's strong level is not well defined for games with hidden information. Their definitions assume two players and zero sum.

**[vandenHerik2002]** van den Herik, H. J., Uiterwijk, J. W. H. M., van Rijswijck, J. (2002). "Games solved: Now and in the future". Artificial Intelligence 134(1–2), 277–311. doi:10.1016/S0004-3702(01)00152-7. Record VERIFIED (Crossref; the third author's initial not checked). Content not read. Wikipedia's "Solved game" article cites it with Allis for the three levels.

**Wikipedia, "Solved game"** (fetch summary of the live article): the three levels are stated for two-player games; the list of solved games contains no trick-taking game, no Oh Hell and no Wizard.

**Claims that Wizard or Oh Hell is solved**: none found, in papers, theses, the publisher's forum threads I could open, Reddit, or general web search in English and German. The strongest statements found are the 2012 Wikipedia sentence that the one-card deal has a statistically correct bid for the leader, and the unverified equilibrium language of PANES and of Majumdar and Sarkar.

For games with more than two players no definition of "solved" is in common use, because there is no game value: equilibria can differ in value and are not interchangeable (Szafron et al. 2013; Sturtevant 2003). Published work in that setting reports one of three things: an exact equilibrium or a family of them, with the statement that others may exist (Szafron et al.); an approximate equilibrium with a computed bound on what any one player can gain by deviating; or measured strength against stated opponents. Section 5 turns this into wording for the paper.

### 1.7 Expert and player strategy sources

**[WC-Strategies2005]** "Strategies", thread 507 of the Wizard Card Game Community Forums, https://www.wizardcards.com/viewthread.php?tid=507. All posts are by the site account "wizard"; the first is dated February 27, 2005. Read: fetch summary. This is the fullest expert text found, and the first review did not list it. Content in Section 4.

**[WC-Guide]** "Guidebook 2023", thread 3880, https://www.wizardcards.com/viewthread.php?tid=3880. Read: fetch summary (a stored copy of December 13, 2026). Main post by "victor1", April 9, 2023; replies by "verona", April 10, 2023, and by "wizard", March 7, 2024. The first review read it too; my reading adds the play advice and the dissent of "verona" on reading bids.

**[BGA-Tips]** Board Game Arena, "Tips wizard", https://en.doc.boardgamearena.com/Tips_wizard, last edited September 29, 2021, no author. Fetch summary. Three card-play tips.

**[Reddit2024]** r/TrickTaking, post by "antreas89", January 21, 2024, one reply, https://www.reddit.com/r/TrickTaking/comments/19c8f01/interested_to_know_about_your_strategic_tactics/. **[Reddit2026]** r/boardgames, thread opened November 20, 2026, with long replies by "me_so_pro" and "PrecociousPete", https://www.reddit.com/r/boardgames/comments/1y0va2n/just_got_into_wizard_whatre_your_best_keep/. Both read directly and in full through a data provider. Anonymous hobby players; low authority, useful as a record of common practice.

**[USG-FAQ-web]** already in the first review. Item 29 gives the purpose of the Canadian rule: a dealer who leads on score would otherwise tend to make the bids even (fetch summary).

**[WC-Rules]** already in the first review. One play hint: leading a Wizard is a way to be rid of it (fetch summary of the printable thread).

Looked for and not found: a strategy book on Wizard (the Wikipedia article names none); articles by German or world champions; strategy pages on the AMIGO blog (the 2025 world championship report has none; read directly); strategy posts on Ken Fisher's blog (its 2024 page has one post that reproduces a third-party guide with wrong rules; fetch summary).

### 1.8 Checked and found not relevant

- Vorsteveld, V. (2007), MSc thesis, Maastricht: Rikken, not exact-bid.
- Goadrich, Morenville, Piette (2026), arXiv:2603.03252: a test bed of 21 traditional card games, none with exact bids.
- Wang et al. (2025), arXiv:2509.01328: language models on eight card games, none trick-taking with bids.
- Kiele (2024, Leiden): Hearts. Kapusheva (Groningen): Skull, not Skull King. Knorr (2018, Passau): Skat. Schiermeier (Passau): Blackjack and poker. Lintner (2018, Vienna): Préférence. Pérez Martínez (2024, Zaragoza), Barranco Aguilar (2024, UAB), Shiozawa (2024, Kochi), Loós (2026, Aalborg), Gastegger (2024, TU Wien), Pannebakker (2006, Amsterdam): other games.
- Tan, Z. (2016), Journal of Combinatorial Optimization 31, 196–217: complexity of a four-player trick-taking optimization problem; not exact-bid.
- Liwack, Pikhurko, Pongnumkul (2008), arXiv:0803.0156: a one-player naming game; unrelated.
- Nothing at all was found for Skull King, Rage, Ninety-Nine, Israeli Whist, Romanian Whist, Rikiki, Plump, Kachuful beyond PANES, or Up and Down the River, in the indexes or by web search.

## 2. Verdicts on the novelty statements

"Supported" means: no contrary evidence in my searches or the first review's. It never means proved absent.

| # | Statement (where) | Verdict | Evidence and required change |
| --- | --- | --- | --- |
| 1 | No earlier work computes an equilibrium, a best response or an exploitability number for Wizard, or for any exact-bid game with hidden hands and three or more players (Section 3; README) | **Supported**, as "none found" | PANES asserts approach to equilibrium for four-player Judgement but computes no certificate. Solinas et al. compute values under fixed policies. Littman et al. and Waitman are two-player. Majumdar and Sarkar are not exact-bid and report no certificate. Keep the hedge. Add PANES. |
| 2 | Two earlier computations treat two-player relatives of Oh Hell (Section 3) | **Supported** | Littman et al. re-read; Waitman still abstract only. No third found. |
| 3 | The 3/7 break-even and first-bidder thresholds "appear in a 2023 reply on the publisher's community forum, reproduced on Wikipedia" (Section 3; Section 11 lists the Guidebook thread) | **Contradicted** | Wikipedia revisions of March 1 and 9, 2012 contain them. The 2023 reply repeats the 2012 text. Rewrite as in 3.3 below. |
| 4 | That analysis "covers seat 1 only, ignores what bids reveal and the dealer's trump choice, and its five-player threshold does not follow from its own formula" (Section 3) | **Supported** for the Wikipedia text; **incomplete** as a survey | The 2012 text itself says it applies to the leader only. Ledoux (2024) simulates every seat for three to six players, without inference from bids. Add it. |
| 5 | Round 1 is solved exactly for three to six players: every seat, every bid history, the dealer's trump choice (abstract; Sections 1, 5, 10; README) | **Supported**, as "no earlier equilibrium found" | Precedents: Wikipedia 2012, Neustifter 2016, Ledoux 2024, the Düsseldorf exercises. None has inference from bids, the trump choice, or an equilibrium. On the word "solved" see Section 5. |
| 6 | A single doubtful trick should be bid above 3/7; the general marginal condition (abstract; Section 4.1; README table, "proved") | 3/7: **known since 2012**. General condition, the (3 + k)/(7 + 2k) extension and the hit-rate form: **supported** as not found elsewhere | The paper proves the proposition and does not call the 3/7 case new, but the abstract presents it without attribution. One clause fixes it. |
| 7 | Waters et al. and Cohensius et al. choose the expected-score bid; "the idea is theirs" (Section 3) | **Contradicted** as a statement of priority | Ginsberg (2001), Section 4; Wikipedia 2012 for the one-card case. Reword. |
| 8 | "Optimal play is not unique with three or more players: we exhibit a position in which an indifferent player decides which opponent makes his bid", one of three exact results (abstract; Section 1 item 1; Section 4.5; Section 10) | True; **not new in kind** | Luckhardt and Irani (1986); Sturtevant (2003), Section 4.3.1 with a Hearts position; Szafron et al. (2013); for two-player Oh Hell, Littman et al. (2006). The Wizard position, the exact round-1 multiplicity and the small-game evidence are the paper's. Attribute the phenomenon in Sections 3 and 4.5. |
| 9 | Round 1 with three players has several exact equilibria with different seat values after a Wizard turn-up (Sections 4.5, 5.3, 10) | **Supported** | Nothing found on the dealer's trump choice in round 1. The 2005 expert thread discusses the trump choice only qualitatively and not for one card. |
| 10 | Three-player near-equilibria on 11 to 20 cards, certified by exact best response (abstract; Section 6; README) | **Supported** as not found elsewhere | See row 1. The wording "solved numerically" should change (Section 5). |
| 11 | Open-hand search is exploitable in small Wizard, mostly because it ignores the bids (abstract; Section 6.4) | **Supported** for Wizard; general phenomenon known | Frank and Basin (1998) and Long et al. (2010) are cited. Exploitability of determinized search has probably been measured in other small games (for example by Lisý, Lanctot and Bowling at AAMAS 2015), but I could not read that paper, so I do not offer it as a reference. |
| 12 | "The academic treatments are learning papers" (Section 3) | **Supported** for Wizard | For the Oh Hell family add PANES (2026) and, as theses, Snelleman (2020) and Arnaus Comellas (2023). All report play strength or bid accuracy only. |
| 13 | Last-round bidding for the win; leader safe, trailer bold (abstract; Section 8; README) | Quantities **supported** as new; idea **known** | Contest literature (cited). Expert sources say it in words: the 2005 strategy thread (trailing late, bid more aggressively; deliberately failing can pay), the 2023 guidebook (bid the number that wins if the leader misses). Cite the 2005 thread next to the regulations. |
| 14 | "Wizard is not solved, and this paper does not solve it" (Section 10; README) | **Supported** | No claim of a solution found anywhere. |
| 15 | Open problem (v): the complexity of open-hand Wizard under the exact-bid objective is not covered by existing results (Section 10) | **Uncertain**, none found | Bonnet et al. (cited) and Tan (2016) concern trick-maximizing objectives; Reiber (2021), arXiv:2110.11758, proves a cooperative trick-taking game NP-complete (title seen only). I did not search complexity venues systematically. |
| 16 | The search "could not query DBLP or Google Scholar" (Section 3) | **Out of date** for DBLP | DBLP title search now done (Section 1.2). Google Scholar still not searched. |

## 3. Replacement text for Section 3, and new references

Written in the paper's style. Paragraphs not listed need no change.

### 3.1 First paragraph (replace)

> We found no earlier work that computes an equilibrium, a best response or an exploitability number for Wizard, or for any exact-bid game with hidden hands and three or more players. Two earlier computations treat two-player relatives of its ancestor Oh Hell. Littman et al. (2006) compute subgame-perfect equilibria of an open-handed two-player Oh Hell with four and five cards a hand, and report more than one equilibrium in 30% and 52% of random deals. Waitman (2025) computes optimal strategies for a two-player zero-sum variant of Contract Whist, the British name of Oh Hell, by linear programming; we read its abstract only. The nearest work with more players is a learning paper: Lalwani et al. (2026) train four neural fictitious self-play agents for one 13-card round of Judgement, an Indian name of Oh Hell, and describe the result as approaching an equilibrium, but report bid accuracy and no best-response gain. The searches covered the academic indexes including DBLP, theses in six languages, code repositories and player forums. They did not include Google Scholar, and the first pass missed several of the items cited here, so the claim is "none found", not "none exists".

### 3.2 "Wizard and its relatives" (replace from "An unpublished course project" to the end of the paragraph)

> Choosing the bid with the highest expected score under an estimated distribution is an old idea. Ginsberg's Bridge program (2001) picks the bid with the best total result over deals sampled to fit the auction; an unpublished course project (Waters et al., 2019) does the same for Wizard with a learned trick distribution, and Cohensius et al. (2020) for Spades. Proposition 1 writes the rule out as a marginal condition for the Wizard score. Solinas et al. (2023) use three-player Oh Hell on very small decks as a test bed for sampling histories, not as a game to solve. Search and learning players for Oh Hell under other names appear in student theses (Snelleman, 2020, for the Dutch game; Arnaus Comellas, 2023, for the Spanish one); they report results against rule-based and random players only.

### 3.3 "Earlier analysis of the first deal" (replace the whole paragraph)

> **Earlier analysis of the first deal.** The break-even is not new. Since March 2012 the English [Wikipedia article](<https://en.wikipedia.org/wiki/Wizard_(card_game)>) on Wizard has carried an unsigned section, tagged as original research, which observes that a bid of one beats a bid of zero when the trick is won more than 42.86% of the time, and lists the cards on which the first bidder should bid one at tables of three to six; a 2023 reply on the publisher's [community forum](https://www.wizardcards.com/viewthread.php?tid=3880) repeats it. That analysis covers the player on lead only, as its first version says, ignores what bids reveal and the dealer's trump choice, and its five-player threshold does not follow from its own formula. Neustifter (2016), in a diploma thesis, tabulates the chance that selected cards win the first trick, by seat, for three players and a fixed trump suit, and gives no bidding rule. Her values for suited cards in the first two seats equal ours to the printed digit. Her third-seat values for a side-suit card are lower than ours, by exactly the deals in which the second player holds a plain card of another suit. Ledoux (2024) estimates the same chances by simulation for every seat at tables of three to six, without conditioning on earlier bids; he tabulates the expected score of a bid of one but not of a bid of zero, and his suggested bids are not the score-maximizing ones. Section 5 gives an equilibrium in full: every seat, every bid history that can occur, the trump choice, in exact arithmetic.

### 3.4 "Equilibrium computation" (insert after "(Brown and Sandholm, 2019).")

> Exact equilibria of games with three players are known only for very small games: Szafron et al. (2013) derive a family of equilibria of three-player Kuhn poker by hand and leave open whether there are others.

### 3.5 "Contests and kingmakers" (insert before "Nijssen (2013) names")

> That a game with three or more players can have equilibria with different values, selected by a player who is indifferent, is well known. Luckhardt and Irani (1986) note that a game tree may have more than one equilibrium point; Sturtevant (2003) gives a tree with two backed-up values that differ only in how a tie is broken, and a Hearts position in which a player who takes no points either way decides whether an opponent takes thirteen; in the family of Szafron et al. (2013) one player can move value between the other two at no cost to himself. Proposition 5 is an instance in Wizard.

And append to the last sentence of that paragraph:

> Players' own advice goes the other way: a strategy thread on the publisher's forum recommends, once one's bid is lost, giving up further points when that makes a rival miss ([Strategies](https://www.wizardcards.com/viewthread.php?tid=507), 2005).

### 3.6 Edits outside Section 3 that follow from the above

1. Abstract, "First, ...": move an attribution into Section 4.1, consequence 1: "The case k = 0 is the break-even given on Wikipedia since 2012 (Section 3)."
2. Abstract and Section 1 item 1: "Second, optimal play is not unique with three or more players, as is known for such games in general: we exhibit ..."
3. Section 1 item 3, heading: "Small versions of Wizard are solved numerically" to "Small versions of Wizard have certified near-equilibria". Section 6, first sentence: "can be solved numerically" to "has near-equilibria that can be certified". Sections 9.3 and 9.4: "the solved small game" to "the small game".
4. Section 4.5: cite Sturtevant (2003) and Szafron et al. (2013) after "their strategies are not interchangeable".
5. Section 9.1, last paragraph: add the caveat of Section 4, note 1 below (the rounding-up advice assumes the trick count does not depend on the bid).
6. Section 9.4: say that "a side Ace is good in a short suit and poor in a long one" is about how often it wins under the tested players, not about control (Section 4, note 2).
7. Section 11, first lines: the Wikipedia entry should name the 2012 revisions; the Guidebook entry stays as a rules-and-strategy source, no longer as the origin of the 3/7 rule.
8. README, "Added on December 14" list: one more line recording this correction.

### 3.7 New entries for Section 11

**Rules and history** (replace the Wikipedia entry; add the strategy thread)

- Wikipedia. [Wizard (card game)](<https://en.wikipedia.org/wiki/Wizard_(card_game)>), section "First hand probabilities"; added in the revisions of [March 1, 2012](<https://en.wikipedia.org/w/index.php?title=Wizard_(card_game)&oldid=479566938>) and [March 9, 2012](<https://en.wikipedia.org/w/index.php?title=Wizard_(card_game)&oldid=480951499>).
- Wizard Cards International. [Strategies](https://www.wizardcards.com/viewthread.php?tid=507), community forum thread, first post February 27, 2005.

**Wizard and related games**

- Arnaus Comellas, M. (2023). Jugador d'un joc de cartes interactiu. Bachelor thesis, Universitat Autònoma de Barcelona. [PDF](https://ddd.uab.cat/pub/tfg/2022/tfg_1335028/Informe_Final.pdf)
- Lalwani, Y., Patel, M., Gaikwad, P., Mishra, A., Shaikh, S. (2026). PANES: policy-guided asymmetric Nash equilibrium search. Preprint, Zenodo, version 2. [doi:10.5281/zenodo.23610371](https://doi.org/10.5281/zenodo.23610371)
- Ledoux, A. (2024). Wizard (card game). Blog post, August 17, 2024. [Page](https://www.antoineledoux.com/posts/wizard/)
- Snelleman, T. (2020). Strategic gambling in DiminishingBridge. Bachelor thesis, Leiden University. [PDF](https://theses.liacs.nl/pdf/2019-2020-SnellemanT.pdf)

**Search and equilibrium computation**

- Allis, L. V. (1994). Searching for solutions in games and artificial intelligence. PhD thesis, University of Limburg, Maastricht. [PDF](https://project.dke.maastrichtuniversity.nl/games/files/phd/SearchingForSolutions.pdf)
- Bowling, M., Burch, N., Johanson, M., Tammelin, O. (2015). Heads-up limit hold'em poker is solved. Science 347(6218), 145–149. [doi:10.1126/science.1259433](https://doi.org/10.1126/science.1259433)
- Sturtevant, N. R. (2003). Multi-player games: algorithms and approaches. PhD thesis, University of California, Los Angeles. [PDF](https://webdocs.cs.ualberta.ca/~nathanst/papers/multiplayergamesthesis.pdf)
- Szafron, D., Gibson, R., Sturtevant, N. (2013). A parameterized family of equilibrium profiles for three-player Kuhn poker. AAMAS 2013, 247–254. [PDF](https://www.cs.ualberta.ca/~games/poker/publications/AAMAS13-3pkuhn.pdf)

Allis and Bowling et al. are needed only if Section 10 adopts the wording of Section 5 below. Optional, read in summary: Majumdar, A., Sarkar, S. (2026). A statistical analysis of three player Auction Bridge. [arXiv:2609.26265](https://arxiv.org/abs/2609.26265). Not offered as entries because I did not read enough of them: van den Herik et al. (2002), record only; Ganzfried et al. (2018), abstract only; Edelkamp (2024), record only.

Suggested addition to the note at the head of Section 11: "The entries for Allis, Arnaus Comellas, Bowling et al., Lalwani et al., Ledoux, Snelleman, Sturtevant and Szafron et al., and the dates of the Wikipedia revisions, were added on December 14, 2026 from Crossref, Zenodo, the MediaWiki revision history and the documents themselves."

## 4. Expert strategy against Section 9

Sources: [WC-Strategies2005] (S05), [WC-Guide] (G23: v = victor1, r = verona, w = wizard), [BGA-Tips] (BGA), [Reddit2024] (R24), [Reddit2026] (R26), [USG-FAQ-web] (FAQ). All paraphrased. The first two are the publisher's community; the Reddit posts are anonymous players. No text by a named champion was found, in English or German.

| Topic | What the experts say | What the paper says | Relation |
| --- | --- | --- | --- |
| Close calls | When unsure, bid lower: giving up a winner is easier than finding an extra trick; overbidding is the usual beginner's error (S05). Always go lower when undecided (R26). | A doubtful trick is worth bidding above 3/7; when two neighboring counts look equally likely, bid the higher unless you expect to be at or below the lower more than half the time (Sections 4.1, 9.1). | **Disagreement**, see note 1. |
| Wizards and Jesters in the count | A Wizard is a trick; a Jester is none (R26). | 0.90 to 0.95 and −0.05 (Section 9.1). | Agreement. |
| Side-suit high cards | Count an Ace as near certain, a King three times in four, a Queen half the time (R26, one player's rule, trump and side suit not separated). Middle cards in short suits are a liability; long suits protect high cards (S05, G23v). | Side Ace 0.20 to 0.70 by hand size, King 0.15 to 0.45, Queen 0.15 to 0.25; an Ace is good in a short suit and poor in a long one (Sections 7.4, 9.1, 9.4). | **Disagreement** on the size of side-suit values, from a weak source. On suit length the two speak of different things, see note 2. |
| Trump | Low trumps are worth most in short hands and lose value as hands grow (R26). | Trump 5 to 2 is worth 0.35 with one to three cards and 0.25 with twelve to fifteen; extra trump length adds value in long hands (Section 9.1). | Agreement on small trumps. |
| Number of players, cards | More players, lower bids; more cards, higher bids (S05, G23v). | Built into the tables; par adjustment. | Agreement. |
| Bids as evidence | High bids before you show Wizards and trumps, so lower yours; low bids mean your hand is better than it looks (G23v). Bid fewer if others bid high; bid more if the total is short (R24). Dissent: bid your own cards and do not shade for strong bids ahead, above all against newer players who overbid (G23r). | Treat every bid as evidence; each trick by which earlier bids exceed par lowers a hand's value by 0.20 to 0.35; ignoring bids costs the last bidder 4 points a round in the small game (Sections 6.5, 9.1, 9.3). | Agreement with the main advice. The dissent is a point about the population: bids of unreliable bidders carry less information. The paper's numbers assume calibrated or equilibrium bidders, as Section 7.2 item 4 admits in general. |
| Bidding last; even tables | With an awkward hand, make the table even; a leader should make it even so that everyone can succeed; a trailer should not (S05, G23v). The Canadian rule exists because a leading dealer would do this (FAQ). | An even table is best for everyone: 73% of players make their bid, against 65% and 61% (Lemma 3, Sections 7.5, 9.5); in the small game the dealer bids the residual (Section 6.2). | Agreement. The paper does not treat the leader's motive, which belongs to the match objective, and does not analyze the Canadian rule beyond round 1. |
| Share of even, over and under tables | About 50% even, 20% over, 30% under in the standard game; about 75% under in the German game (G23v, no data given). | Heuristic self-play, four players: 41% even, 26% over, 33% under (Section 7.5). | Same order. Not a test of the claim, since the paper's players are not human. The German figure was not measured. |
| First deal | Mostly luck, but table size and earlier bids matter (G23v). Leader's thresholds as on Wikipedia (G23r). Last to bid with a Wizard after two bids of one: pass (first review's reading of G23; my summary did not show this example). | Exact rule for every seat (Sections 5, 9.2). The dealer passes with a Wizard behind two bids of one only if seats 1 and 2 made them. | Agreement in spirit; the paper is exact where the experts give one example and one rule for the leader. |
| Dealer names trump | Either the longest and strongest suit, to score, or the shortest and weakest, which is easier to make and may draw overbids (S05; the summary I read files this remark under a Jester turn-up, which cannot be right under the rules, so the context is uncertain). | Round 1: name your own suit unless the card is very low (Section 5.3). Later rounds: fixed convention, longest suit, not optimized (Section 7.1). | The paper is exact for one card and silent after that. The experts' second option is not examined. |
| When to play a Wizard | Hold Wizards and Jesters for the last tricks when possible (G23v). Do not lead a Wizard as a rule; on an overbid table use it on a trump lead; on an underbid table do not lead it; do not spend it on one trick (S05, G23v). Forced to take an unwanted trick, take it with the Wizard and keep the small card (R24). | In the small game a leader with a Wizard and a low card leads the low card when the dealer bid zero and the Wizard when the dealer bid one; beside a side Ace he leads the Wizard. No timing rule tested in the full game (Sections 6.2, 9.4). | Partial agreement: both make the timing depend on the bids. The paper has two-card hands only. |
| Jesters | Often more useful than Wizards, because they keep a needed card safe and let you duck (S05, R26). | A Jester is −0.05 of a trick in the bid (Section 9.1). | The paper prices the Jester's trick count, not its flexibility. **Experts say more.** |
| Shedding and "polarizing" | Once you have your tricks, lose the rest; keep sure winners and sure losers and get rid of the doubtful cards; lead a doubtful card early to find out (S05, R26). | Play to your number; zero-bidders throw their stronger card under a Wizard 92% to 99% of the time; a polarized trick distribution is worth more (Proposition 2, Sections 6.2, 9.4). | Agreement. The players' "polarize your hand" is Proposition 2 stated as a habit. |
| Lead and position in the trick | Lead low as a rule; a small trump draws trumps; playing last is the best position (S05, BGA). Get rid of a suit early (BGA). | The lead has some value of its own with three players; +0.15 trick for the leader in short hands (Sections 7.5, 9.1). | Compatible. The paper tests no leading rule. |
| Setting other players | Take a trick a rival counts on if it does not cost your bid (R26). Once your own bid is lost, lose more or dodge tricks if that sets others, even at 10 to 40 points; setting the leader comes first (S05). Avoid going down alone (G23v). | The round objective rules this out. Players with no chance are indifferent and decide who wins; tournament rules forbid playing against others (Sections 3, 8.5). | **Experts recommend exactly what the model excludes.** See note 3. |
| End of the game | Trailing with few hands left, bid more aggressively (S05, G23v). In the last hand bid the number that wins if the leader misses; an underbid to zero can win it (G23r, G23w). | Trailing by 50 to 150 before the last round, bid about one trick more; leading by 20 to 90, bid the number most likely to be made (Section 9.6); a trailer has a minimum bid (Proposition 6). | Agreement. The paper adds the sizes. The experts add bidding to make the leader fail, which the paper's bidder does not model. |
| Reading people | Watch reactions, habits and why a Jester was played; bluff now and then (S05, G23v, R24). | Nothing. | Outside the model. |
| Plus/minus one | In the German game the last bidder is often forced into a bad bid and play is mostly defensive; with four players the burden falls unevenly (G23v, G23r). | The dealer loses 4.2 points a round and falls from the best seat to the worst (Section 7.7). | Agreement in direction; the paper measures it. |

**Note 1: the close-call disagreement and how to state it.** The experts' reason is that the trick count depends on the bid: a player who does not count a doubtful card can usually get rid of it. Let q be the chance the card wins when its holder plays to win it, and q′ the chance it wins when he plays to lose it. Then a bid of one is worth 30q − 10(1 − q) and a bid of zero 20(1 − q′) − 10q′, and the card should be counted exactly when

q > (3/4)(1 − q′). (my derivation)

With q′ = q this is the 3/7 rule. That is the one-card deal, where no play decision exists. With q′ = 0.3 the threshold is 0.525, and with q′ = 0.2 it is 0.60. So the experts' advice follows from the paper's own score once ducking is allowed for, and the 3/7 rule is the special case without control. The paper already contains the general form, as consequence 3 of Proposition 1 (raise when the hit rate of the higher bid is more than 75%, 80%, 83% of the lower one's), and its own measurement finds the expected-score bid worth nothing measurable over the median or the mode (Section 7.3). But Section 9.1 prints "when two neighboring counts look equally likely, bid the higher", and the remark at the end of Section 4.1 says the calculation understates the gain from raising. Both are correct as stated, and both point the reader the opposite way from the experts. Recommended: in Section 9.1, say that the rule holds for a count that does not depend on the bid, as in round 1; that with control over a doubtful card the threshold rises to (3/4)(1 − q′); and that the experts' rule of bidding low when unsure amounts to a judgment that q′ is small. Whether it is small in the paper's own simulations could be read off the logs (hit rates of marginal hands by bid) and was not reported.

**Note 2: suit length.** The experts mean control: with a long suit you can choose when to take or duck. The paper measures frequency under its heuristic players: a side Ace wins 73% as a singleton and 33% in a suit of six or more. Both can be true. The paper's sentence in Section 9.4 reads as a contradiction of standard advice and should say which quantity it is.

**Note 3: setting others.** The 2005 thread recommends sacrificing one's own points to make rivals fail; the tournament rules of the same organization (first review, Section 1.4) forbid sabotage. The paper cites only the regulations. Citing the strategy thread beside them shows that kingmaking is practiced and not only theorized, which strengthens Section 8.5.

**Where the paper says something the experts do not.** The complete round-1 rule for later seats and the dealer's trump choice with one card; that a side-suit Ace on lead is a pass in round 1 with four or more players; seat values (the dealer's seat is worth 2.7 to 5.3 points more than the first bidder's in round 1 and 2.6 points a round over a game); the price of ignoring bids; the size of the last-round adjustment and the score at which it stops mattering; the cost of plus/minus one to the dealer; and card values by hand size fitted to data. None of these appears in any expert source I could open.

## 5. Recommended wording for what the project has done

Definitions used: Allis (1994) for ultra-weak, weak and strong solutions of two-player zero-sum games; Bowling et al. (2015) for "essentially weakly solved" (an approximate equilibrium whose exploitability cannot be told from zero in a lifetime of play); Szafron et al. (2013) for the practice with three players (exhibit equilibria, and say the set is not known to be complete).

**Can be said.**

1. Round 1. "We give an exact perfect Bayesian equilibrium of Wizard's one-card round under the round objective, for three to six players, checked by exhaustive enumeration. When a suited card or a Jester is turned up (56 of 60 turn-ups) the equilibrium outcome is unique, so each seat has a value and the optimal bid at every bid history that can occur is known. When a Wizard is turned up we give one equilibrium, selected by even tie-breaking, and show for three players that others exist with different seat values." For the 56 turn-ups the word "solved" can be defended, because uniqueness removes the usual objection to the word with more than two players: once trump is fixed no player's payoff depends on another's action (Proposition 4), so the round is a chain of single-agent decisions. Say "solved under the round objective and the base rules". It is not solved under the match objective, nor under a bid-sum restriction that binds in round 1. The uniqueness claim is the paper's; I did not check it.
2. Small games. "We compute strategy profiles of three-player Wizard with two-card hands on decks of 11, 16 and 20 cards, and certify by exact best response that the players together can gain at most 0.0005 points per round by deviating one at a time on 11 and 16 cards (0.006 on 20 cards, without an independent check). These are ε-equilibria with ε computed, not solutions: with three players a near-equilibrium need not be near an exact one, and different runs reach profiles with different seat values." This is the form used for multi-player poker results, and it is what Section 6.3 already says.
3. "First", each with "to our knowledge" and the scope of the search: the first exact equilibrium of Wizard's one-card round that includes inference from earlier bids and the dealer's trump choice; the first equilibrium computation with a best-response certificate for an exact-bid trick-taking game with hidden hands and three players; the first exploitability measurement of open-hand search in such a game; the first quantified study of last-round bidding for the win in Wizard.
4. "Wizard is not solved", and "we found no claim that Wizard or Oh Hell is solved".

**Cannot be said.**

1. "Wizard is solved", "weakly solved" or "essentially solved", for any size of the full game. There is no game value with three or more players, and the full game is measured only.
2. "Small versions of Wizard are solved numerically" (Section 1, item 3) and "can be solved numerically" (Section 6). Replace as in 3.6. "Essentially solved" in the sense of Bowling et al. does not transfer either: their argument needs two players and zero sum.
3. "Round 1 is solved" without the two qualifiers (round objective; one of several equilibria after a Wizard turn-up). The abstract has the second qualifier; the headings of Section 1 item 2 and of Section 5 do not. The README table says "exact", which is fine.
4. First analysis of the one-card deal, or first statement of the 3/7 break-even (Wikipedia, March 2012).
5. First equilibrium computation for a game of the Oh Hell family (Littman et al., 2006; Waitman, 2025).
6. First demonstration that optimal play is not unique with three or more players, or of kingmaking in a trick-taking game (Luckhardt and Irani, 1986; Sturtevant, 2003; Szafron et al., 2013).
7. First use of the expected-score bid (Ginsberg, 2001; Wikipedia, 2012; Waters et al., 2019; Cohensius et al., 2020).
8. Any unhedged "first" or "no earlier work". Google Scholar was not searched in either review, one relevant thesis is restricted, and the first review's negative findings were overturned twice within a day.

## 6. Search log

All entries are from December 14, 2026, between 03:29 and 04:10 UTC. The row-level log, one row per query or page with the engine, the exact query text or address and what it returned, is in two files beside this report: `search_log.tsv` (96 rows: web searches, page fetches, DBLP, MediaWiki, Crossref, Semantic Scholar) and `api_queries.tsv` (35 rows: arXiv and OpenAlex API queries with clock times and hit counts). The table below groups them.

| Route | Queries (number, subjects) | Of use |
| --- | --- | --- |
| arXiv API, metadata search | 16: "oh hell", "contract whist", "nomination whist", kachuful, boerenbridge, "skull king", "israeli whist", "romanian whist", "la podrida", "up and down the river", "judgement" + card game, "wizard" + card game, trick-taking with bid, Nash, CFR, language models, exact bid, PANES | Only Solinas et al. and Schumacher and Pleines on exact-bid games. Metadata search cannot see games named only in experiments. |
| OpenAlex API | 12 full-text searches on the same game names; 7 "cited by" lists (Backhus 2013, 2014 twice, Schumacher 2022, Cohensius 2020, Solinas 2023, Littman 2006) | PANES Zenodo record; Lotfy 2025; Edelkamp 2024. No further Wizard or Oh Hell study. |
| Semantic Scholar API | 5 citation lists | Four returned (0, 7, 4, 3 citing papers); Littman et al. failed (rate limit). |
| Crossref API | 6 DOI lookups, 7 title queries | Bowling et al., van den Herik et al., Szafron et al. verified. Several requests refused for rate (retried slowly). |
| DBLP search API (through a scraping service) | 4: a combined query (0 hits, bad syntax), "oh hell" (19, all false), "trick-taking" (20), "wizard card" (3) | No unknown paper. |
| Paper index (abstract search, 40 results) | 1: exact-bid trick-taking games, equilibrium, optimal bidding, exploitability | Majumdar and Sarkar 2026; Ganzfried 2025 and 2026. |
| General web search, standard mode | 37, in English (22), German (5), Dutch (2), Spanish (1), Swedish (1), French (1), Japanese (1), and name lists in transliteration (4): Oh Hell and equilibrium; OpenSpiel oh_hell; Contract and Nomination Whist; Estimation; Judgement; Skull King; Boerenbridge; Plump; La Pocha; Israeli and Romanian Whist, Rikiki, Kachuful; Wizard theses; Wizard bots 2024 to 2026; language-model benchmarks; "solved" definitions; three-player solved games; max^n ties; expected-score bids; football tipping; GIB bidding; Wizard strategy (English and German); champions' interviews; first-round probability in German; Solinas thesis; Lotfy; Allis; Szafron; Lisý; WizardPPO thesis | Snelleman 2020; Arnaus Comellas 2023; Amend and Zach report; Sturtevant 2003; Szafron 2013; Allis 1994; Bowling 2015; the Düsseldorf sheet; Board Game Arena tips. |
| General web search, extended mode | 4: Oh Hell and equilibrium; Wizard "solved" or optimal strategy; Wizard first-round strategy on forums; the publisher's forum guidebook | Ledoux 2024; the forum threads 3880 and 507. |
| Second web search engine | 3: PANES by title (0 results); Wizard strategy on Reddit and BoardGameGeek (15 results); Skull King, Rage, Ninety-Nine theses (12 results) | Two Reddit threads. |
| MediaWiki API | Revision list of "Wizard (card game)" (228 revisions) and the wikitext of three revisions | The 2012 dating. |
| Page fetches | About 60 pages and PDFs, each listed in `search_log.tsv` with what it was | The readings reported in Section 1. |

Languages covered by at least one query: English, German, Dutch, Spanish, Swedish, French, Japanese. Hebrew, Romanian and Hungarian game names were searched in English transliteration only.

## 7. What I could not open or check

- **Google Scholar**: not searched; no route. Forward citations therefore rest on OpenAlex and Semantic Scholar, which list two citing works for Littman et al. (2006). That list is incomplete, and a paper that cites Littman et al. for Oh Hell experiments would be the most likely place for a missed equilibrium computation.
- **Semantic Scholar** citation list for Littman et al.: request failed (rate limit).
- **Waitman (2025)**: full text restricted. Hand sizes, whether hands are hidden, and results unknown.
- **Majumdar and Sarkar's two related preprints** (arXiv:2508.05582, arXiv:2609.29615): index entries only.
- **Edelkamp (2024)**: record only; the publisher page did not load.
- **Lisý, Lanctot and Bowling (AAMAS 2015)**: record page only, abstract unavailable. Probably the standard reference for measured exploitability of determinized tree search in small games. Not offered as a reference.
- **van den Herik et al. (2002)**: Crossref record only.
- **Sturtevant (2003), Allis (1994), Neustifter (2016)**: read through fetch summaries of the first 100,000 characters. The cited passages are inside that part; the rest was not seen.
- **Ledoux (2024)**: the result tables are images and were not read. My statement that his thresholds match a winning chance above 1/4 rests on three thresholds given in the text.
- **PANES**: the Zenodo PDF was not compared with the repository copy that I read. Commit dates not checked (the GitHub API returned 403 in this session).
- **GitHub**: no repository search this time, so hobby bots published since the first review are unchecked. The bachelor thesis behind the `WizardPPO` repository is still unidentified.
- **wizardcards.com**: thread 3760 ("The German Game") returned an empty page. Threads 3378 and 861 on the last-bidder rule were not opened. The forum was not searched from inside. The Guidebook thread was first refused by the fetch tool because the address came from the repository and not from a search result; I did not retry until a later web search returned the address, and then read it. One Ualberta address typed from memory was refused the same way; the paper was read from a mirror that a search returned.
- **BoardGameGeek**: excerpts only. Reddit: two threads read; others seen as excerpts.
- **A Google Doc** that a search returned for Oh Hell bidding: the export redirect was refused. Content unknown.
- **DiVA record 1987428** (Swedish theses): blocked by a bot check. Whether it concerns Plump is unknown.
- **stol.it** interview with a 2023 world championship participant: body not retrievable.
- **German championship players' writing**: none found. I cannot tell whether none exists or whether it sits in club newsletters and social media that the search engines do not reach.
- **Books**: no library catalog was searched. The Wikipedia article names no strategy book.
- **The Düsseldorf exercise sheet**: the first review dates it 2022 and my copy is dated May 20, 2026. Not resolved.
- **A manuscript on the game Four Hundred** (prediction in a trick-taking game; seen as a search excerpt): not opened.
- **Scoring-rule and forecasting literature** for a score of this shape: two web searches only.
- **Complexity literature** for exact-bid objectives: not searched systematically.
- **The paper's own uniqueness and equilibrium claims**: outside this task; not checked.
