> Written by the literature agent on December 13, 2026. Edited for publication: its hand-over note and the list of local working files were removed. `shared/RULES.md` was corrected after this report (finding 2 below).

# Literature and rules report for "The game theory of Wizard"

Research date: 13 December 2026 (UTC).

How to read this report

- Every fact carries the source that was actually opened. Section 1 lists source keys with their URLs; Appendix A gives the access route and the routes that failed.
- Copies of the downloaded primary documents (rulebooks, papers) are not redistributed in this repository; Section 1 gives their addresses.
- Confidence: **high** = stated explicitly in a primary source I read; **medium** = one primary source, or a secondary source consistent with primary ones; **low** = single secondary source, or sources disagree.
- Reference tags in Section 5: **VERIFIED** = I opened a page or document showing authors, title, venue and year (publisher page or PDF, arXiv record, Crossref record deposited by the publisher, author-hosted copy). **UNVERIFIED** = not confirmed; the uncertainty is stated.
- At most one short quotation per source; everything else is paraphrase.
- Sentences marked "(my derivation)" or "(my check)" are my own arithmetic or inference, not sourced facts.

## 0. What matters most

1. RULES.md is correct on every base-game rule I could check.
2. One RULES.md statement is incomplete: the optional rule. The current U.S. rulebook, the publisher FAQ and the official rules on wizardcards.com give the Canadian Rule a zero-bid exception. An older sheet (PDF dated 2007) lacks it. RULES.md has the older form.
3. The two tournament families use different bid-sum rules, and neither constrains a one-card deal.
4. Prior work on Wizard: three learning papers, one unpublished course manuscript, student projects and hobby bots. None computes an equilibrium, a best response or an exploitability number.
5. Informal precedent for round 1 exists (forum post reproduced on Wikipedia): break-even probability 3/7 and card thresholds for the first bidder only. Its five-player threshold does not follow from its own formula.
6. Heinrich (2014) is about densities. For integer trick counts zero-one loss does elicit the mode (Section 3.9).

---

## 1. RULES VERIFICATION

### 1.0 Source keys (each key stands for the URL shown; all were opened)

| Key | Document | URL |
|---|---|---|
| USG-Rules | U.S. Games Systems rules leaflet, Original Wizard Card Game, English/French/Spanish, marked "Revised 8/2023", © K. Fisher Enterprises | https://www.usgamesinc.com/files/attachments/850/2025_Wizard%20rules.pdf |
| USG-FAQ | U.S. Games Systems FAQ leaflet, about 35 items, marked "Revised 8/19/25" | https://www.usgamesinc.com/files/attachments/850/2025_FAQ_wizard.pdf |
| USG-FAQ-web | Publisher's HTML FAQ (undated stored copy) | https://www.usgamesinc.com/Wizard-FAQ.html |
| USG-Dev | "The Development of Wizard Card Game" | https://www.usgamesinc.com/The-Development-of-Wizard-Card-Game.html |
| USG-Product | Product page (links the two leaflets above) | https://www.usgamesinc.com/Original-Wizard-R-Card-Game/ |
| WC-Rules | "English Rules", posted 22 Aug 2007 by the account "wizard" on the trademark owner's community site; presented as an expanded version of the boxed rules | https://www.wizardcards.com/viewthread.php?tid=941 |
| WC-FAQ | Community Forums FAQ | https://www.wizardcards.com/faqs.php?ffid=3 |
| WC-Tourn | "Tournament Rules": online rules, Official Wizard Tournament Rules (rev. 1 Oct 2011), in-person rules (rev. Sept 2023) | https://www.wizardcards.com/viewthread.php?tid=191 |
| WC-History | "The History of Wizard Cards" | https://www.wizardcards.com/viewthread.php?tid=10 |
| WC-Champ | "Championships" | https://www.wizardcards.com/viewthread.php?tid=4116 |
| WC-Guide | "Guidebook 2023" (main post 9 Apr 2023 and replies) | https://www.wizardcards.com/viewthread.php?tid=3880 |
| WAIT | Regulations, Wizard Annual Invitational Tournament 2026 (hosted by Ken Fisher) | https://sites.google.com/view/wizardannualinvitational/regulations |
| Amigo-DE | AMIGO German rules, file 02206 (Wizard Deluxe), Version 1.3, © 1996–2022 | https://blog.amigo-spiele.de/content/ap/rule/02206-DE-AmigoRule.pdf |
| Amigo-EN | AMIGO English manual, file 06900, Version 3.0, © 1996–2022 | https://blog.amigo-spiele.de/content/ap/rule/06900-GB-AmigoRule.pdf |
| Amigo-Var | AMIGO "Wizard Varianten" (PDF created May 2023) | https://blog.amigo-spiele.de/content/ap/special/06900-Wizard_Varianten.pdf |
| Amigo-Tourn | AMIGO "Turnierrichtlinien Wizard 2026" (9 pages) | https://blog.amigo-spiele.de/wp-content/uploads/2026/04/Turnierrichtlinien_Wizard_2026.pdf |
| Amigo-30 | AMIGO blog, "30 Jahre 'Wizard'", 6 Aug 2026 | https://blog.amigo-spiele.de/2026/08/06/30_jahre_wizard/ |
| Amigo-WM2025 | AMIGO blog on the 2025 world championships, 21 Nov 2025 | https://blog.amigo-spiele.de/2025/11/21/weltmeister2025/ |
| Amigo-Shop | AMIGO product page | https://www.amigo-spiele.de/spiel/wizard |
| WWC2011 | AMIGO/Piatnik information sheet, World Championship 1 Oct 2011 | https://cccj.es/wizard/Wizard_Infos_EN_2011.pdf |
| WWC2012 | Blog post with the guidelines of the 2012 World Championship | https://wizardcardgame.blogspot.com/2012/09/tournament-guidelines-wizard-world.html |
| Fisher2010 | Ken Fisher's blog, "The Genesis of WIZARD", 9 Apr 2010 | https://wizardcardgame.blogspot.com/2010/04/genesis-of-wizard.html |
| Old-Rules | Retailer-hosted copy of an older English rule sheet (PDF created 31 May 2007) | https://world-of-board-games.com.sg/docs/Wizard.pdf |
| Pagat-OhHell | John McLeod, Oh Hell page | https://www.pagat.com/exact/ohhell.html |
| Pagat-Com | John McLeod, commercial games index, entry "Wizard" (Pagat has no separate Wizard page; `/com/wizard.html` gives 404) | https://www.pagat.com/com/ |
| Wikipedia | English Wikipedia, Wizard (card game) | https://en.wikipedia.org/wiki/Wizard_(card_game) |
| BGA | Board Game Arena help page | https://en.doc.boardgamearena.com/Gamehelpwizard |
| PelhamToday | News article on Ken Fisher | https://www.pelhamtoday.ca/local-news/fonthill-residents-card-game-is-global-phenomenon-6348611 |

### 1.1 Table

| # | Question | Answer | Source | Confidence |
|---|---|---|---|---|
| a | Turned-up Wizard: does the dealer name trump after looking at his hand? Before bidding? | Yes to both. The dealer inspects his own cards, then names one of the four suits, before any bid. He may not declare no trump. USG-Rules has the inspection in the deal paragraph; USG-FAQ item 6 gives the timing and the no-trump ban; WC-FAQ and the 2023 in-person tournament rules agree. Amigo-DE/EN place "look at your cards, choose, announce" inside step 1 (dealing), ahead of step 2 (predicting). Old-Rules says only that the dealer chooses a suit. | USG-Rules; USG-FAQ; WC-FAQ; WC-Tourn; Amigo-DE; Amigo-EN; Old-Rules | high |
| a′ | Turned-up Jester; last round | Jester turned up: no trump. Last deal: no trump, since no card remains. Same in both editions. | USG-Rules; Amigo-DE; Amigo-EN | high |
| b | Jester led, next card a Wizard: is there a suit to follow? | No. The trick runs as if the Wizard had been led: it wins and all later players may play anything. WC-Rules gives the general form: after a Jester lead the first non-Jester card fixes the suit, and if that card is a Wizard nobody is bound. Amigo-DE/EN: after a Jester lead any card may be played until a Wizard or a number card appears; a number card fixes the colour, a Wizard leaves the rest of the trick free. The boxed U.S. leaflet says only that the next card after a led Jester sets the suit; USG-FAQ item 17 and WC-FAQ settle the Wizard case. | USG-FAQ; WC-Rules; WC-FAQ; Amigo-DE; Amigo-EN | high |
| b′ | Suit card led, Wizard or Jester played later | The led suit stays in force (USG-FAQ items 14–16). Amigo-DE: "Die zu bedienende Farbe ändert sich in einem Stich nicht." | USG-FAQ; Amigo-DE | high |
| c | Wizard led: may the others play anything? | Yes, including another Wizard or a Jester; the led Wizard wins. Same in both editions. | USG-Rules; USG-FAQ item 12; Amigo-DE; Amigo-EN; Pagat-Com | high |
| c′ | Trick winner; all-Jester trick | First Wizard; otherwise highest trump; otherwise highest card of the suit led. A trick of Jesters only goes to the first Jester. One line of WC-FAQ (in its 2010 summary) says the last Jester; every other official text, including WC-Rules on the same site, says the first. Treat that line as an error. | USG-Rules; USG-FAQ item 20; WC-Rules; Amigo-DE; WC-FAQ | high |
| d1 | Base rule on the sum of bids | No restriction in either edition. USG-Rules: total bids may or may not equal the tricks available. Amigo-DE/EN show an example with two predictions of two in a three-trick deal. | USG-Rules; Amigo-DE; Amigo-EN | high |
| d2 | U.S. optional rule = Canadian Rule (one and the same; USG-Rules lists it as bidding variation 3, "Optional Canadian Rule") | Current meaning (rev. 8/2023): when the last bidder (the dealer) holds the highest recorded score and is not tied for it, he may not choose a bid that makes total bids equal total tricks, **except that zero is always allowed, even when it makes the bids add up**. The rule is off whenever the lead is tied. USG-FAQ item 29 and WC-Rules agree, exception included. Stated purpose: someone must lose points on that hand. | USG-Rules; USG-FAQ; WC-Rules; WC-FAQ | high |
| d3 | Older form of that rule | Old-Rules (2007 file) calls it simply an optional rule and has no zero exception; otherwise identical (sole highest score, not applied on a tied lead). Two versions therefore exist in print. | Old-Rules | medium (retailer-hosted copy) |
| d4 | AMIGO plus/minus one ("Plus/minus Eins") | A variant in the rulebook, not the base game: the total of all predictions may not equal the number of tricks (example: with five tricks the total must be more or less than five). It ignores scores and applies every deal, so in effect it restricts the last bidder only. The rulebook text has no exemption for a one-card deal and no zero exception. | Amigo-DE; Amigo-EN; Amigo-Var | high |
| d5 | Which is used in tournaments? | **Wizard Cards International / wizardcards.com: Canadian Rule.** WC-Rules calls it optional but "used in all official Wizard Tournaments". Online tournament rules: in force for all games. In-person rules: in force unless the director announces otherwise, and the dealer can always bid zero. W.A.I.T. 2026: applied only in the last hand of each game. **AMIGO tournaments: plus/minus one** (Amigo-Tourn 2.2.5), limited by 2.4.2 to deals in which at least two tricks can be made. The 2012 World Championship guidelines also bar the last bidder from making the total equal. The World Championship is an AMIGO event (WWC2011; Amigo-WM2025) and WC-Champ lists it as played with the German deck. | WC-Rules; WC-Tourn; WAIT; Amigo-Tourn; WWC2012; WWC2011; WC-Champ | high for both rule sets; medium for "every World Championship used plus/minus one" (shown for 2012 and for the current guidelines) |
| d6 | One-card deal under tournament rules (my inference from the texts) | The Canadian Rule cannot bind in the first hand of a game: all scores are level and it needs a sole leader. AMIGO's tournament rule excludes one-trick deals. WC-Guide describes the German game as one in which "there must be a break in every hand except the first"; a reply in the same thread narrows this to hands of a single card. Only the casual AMIGO rulebook variant, read literally, would restrict a one-card deal. | Amigo-Tourn; WC-Guide | texts high; consequence is my inference |
| d7 | Other bidding variants | U.S.: Hidden Bid (recorded secretly, revealed together before play); Delayed Reveal Bid (revealed after the hand). AMIGO sheet: Plus/minus Eins; Verdeckter Tipp (secret written bids revealed before play); Geheime Vorhersage (revealed after the deal); Hellsehen (round 1 only: each player holds his card on his forehead, sees all cards but his own, then predicts); Einfarbig (3–4 players, one colour each, no trump). Board Game Arena: hidden prediction, plus/minus 1, secret prediction, Foresight (the Hellsehen idea), AMIGO tournament option. | USG-Rules; Amigo-Var; BGA | high |
| e1 | Scoring, U.S. vs AMIGO | Identical: exact prediction 20 plus 10 per trick taken; otherwise minus 10 per trick of difference. (USG-FAQ item 27 has one sentence giving 20 per trick of error; its own examples and USG-Rules give 10. Misprint.) | USG-Rules; USG-FAQ; Amigo-DE; Amigo-EN | high |
| e2 | Number of rounds | Identical: 20, 15, 12, 10 for three to six players. | USG-Rules; Amigo-DE | high |
| e3 | Trump in the last round | Identical: none. | USG-Rules; Amigo-DE | high |
| e4 | Card ranks | U.S. Original: ordinary 52-card deck plus four Wizards and four Jesters; Jesters lowest, then two up to ace, Wizards highest. AMIGO: number cards 1–13 in four colours (yellow, red, green, blue) plus four Wizards and four Jesters. Isomorphic. U.S. Games also sells a Fantasy Wizard with the German deck; Old-Rules is written for that deck. | USG-Rules; Amigo-DE; Amigo-EN; WC-History; Old-Rules | high |
| e5 | Other edition differences | (i) Tie handling and first dealer differ (f1, f2). (ii) Terminology: the U.S. FAQ calls a deal a hand and uses "round" for one card from each player; AMIGO calls a deal a round. RULES.md follows AMIGO usage. (iii) Only the U.S. FAQ spells out the no-trump ban after a turned-up Wizard. (iv) AMIGO states in one sentence that the colour to follow never changes within a trick. No difference in the mechanics of play was found. | USG-FAQ; Amigo-DE; Amigo-EN | high |
| f1 | Tie-break in final scores | U.S. rulebook: silent. USG-FAQ item 28: tied players draw for dealer and play one ten-card hand with secret written bids. WC-FAQ: most players accept the tie; alternatives are a cut, a coin, most made hands, or the ten-card show-down. AMIGO rulebook: tied players share the win. Official tournament rules (2011): play-off with delayed-reveal bids over hands of 6, 8 and 10 cards, then repeated 10-card hands; a turned-up Wizard or Jester is replaced so that trump is always a suit. Online tournaments: fewest missed bids, then the player who came from behind. In-person rules (2023): fewest wrong bids, then standing points. AMIGO tournaments: most deals with a positive score, highest single-deal score, further criteria, finally a five-card deal. | USG-FAQ; WC-FAQ; Amigo-DE; WC-Tourn; Amigo-Tourn | high |
| f2 | First dealer | U.S.: one card dealt to each, highest card deals; deal passes left. AMIGO: the "wisest" player keeps score and deals first; deal passes clockwise. Tournaments: cut for high card (2011 rules); seat "a" (2023 in-person); seat 1 (W.A.I.T.); position 1 drawn at random (AMIGO). | USG-Rules; Amigo-DE; WC-Tourn; WAIT; Amigo-Tourn | high |
| g1 | Year of creation | Sources differ: 1983-84 (WC-History, posted 2002); 1984-85 (Fisher2010); 1984 (Wikipedia); early 1980s (Amigo-30); begun 1983 at the family cottage (PelhamToday). Safe wording: devised by Ken Fisher of Toronto in the mid-1980s as a modification of Oh Hell, adding eight cards. | WC-History; Fisher2010; Wikipedia; Amigo-30; PelhamToday | medium |
| g2 | First publication | June 1986, self-published first run of 10,000 decks. | WC-History; USG-Dev; Amigo-30; Fisher2010 | high |
| g3 | Publisher history | 1991 graphic redesign. 1993 licence to Canada Games (Canada only). 1994 world rights outside Canada to U.S. Games Systems, Stamford, Connecticut. 1996 licence to AMIGO for Germany with redrawn cards by Franz Vohwinkel (AMIGO's copyright line starts 1996; WWC2011 says in the AMIGO range since 1996). 1999 Canada added to the U.S. Games licence. Trademark: Wizard Cards International, Inc., Toronto; publisher: U.S. Games Systems; © K. Fisher Enterprises. **Unresolved**: Wikipedia lists Waddington as publisher 1986–1994 and PelhamToday says Waddington took the game in 1986, while the fetch-service summary of Fisher2010 says Waddington declined; that summary also dates the AMIGO licence 1998 against 1996 elsewhere. Do not state the Waddington point. | WC-History; USG-Dev; USG-FAQ (imprint); Amigo-DE (imprint); WWC2011; Fisher2010; Wikipedia; PelhamToday | high for 1986/1994/1996; low for Waddington |
| g4 | Sales and popularity | Publisher copy on USG-Product: over 3 million copies sold worldwide; over ten million current players; 15 languages. PelhamToday (undated in the copy fetched): about two million copies in total, about 25,000 a year in Canada. Fisher2010: Canada Games sold about 25,000 in 1994 and 34,000 in 1995. AMIGO gives no sales figure. All are publisher or author claims. | USG-Product; USG-Dev; PelhamToday; Fisher2010; Amigo-Shop; Amigo-30 | medium (claims) |
| g5 | World championship facts | Annual since 2010, run by AMIGO; national champions and vice-champions qualify (WWC2011). Champions per WC-Champ: 2010 Frankfurt, Josef Sigl (Germany); 2011 Budapest, Beate Punz (Austria); 2012 Vienna, Thomas Kessler (Switzerland); 2013 Amsterdam, Christian Adolph (Germany); 2014 Athens, Gergely Suba (Hungary); 2015 Prague, Hans Mostbock (Austria); 2016 Budapest, Robert Laschkolnig (Switzerland); 2017 Riga, Ignaz Punz (Austria); 2018 Warsaw, Vasilis Papadakis (Greece); 2019 Antwerp, Spyros Keramas (Greece); 2020, 2021 cancelled; 2022 Vienna, Sebastian Holzer (Austria); 2023 Prague, Alexander Kube (Germany); 2024 Stuttgart, Spyros Keramas (Greece); 2025 Barcelona, Mario Phénix (Canada), 24 players from 11 countries, final table 340, 330, 220, 70. Amigo-WM2025 confirms the 2025 winner and a ten-point margin. (WWC2011 places the 2010 event at Burg Frankenstein.) German championship: first held 2008 with 126 entrants; record 278 in 2025; over 100 qualifiers with nearly 2,000 players in 2026. | WC-Champ; WWC2011; Amigo-WM2025; Amigo-30 | high |
| g6 | Tournament format | Both families play ten deals per game whatever the table size. wizardcards.com in-person: six players 1 to 10 cards; five players 2, 4, 5, …, 12; four players 2, 4, 6, 8, 10, 11, 12, 13, 14, 15. AMIGO: five players 2-4-5-6-7-8-9-10-11-12; four players 1-3-5-7-9-11-12-13-14-15; three players 2-4-…-20; four per table preferred. A one-card deal therefore occurs at six-player tables (wizardcards.com) and four-player tables (AMIGO). Placement points decide advancement (46/33/21/12/4/0 and 45/30/20/10/5). | WC-Tourn; Amigo-Tourn | high |
| h | Official claim that a master player can consistently win regardless of cards? | Yes: the introduction of USG-Rules calls Wizard the only game in which "a master player can consistently win regardless of the cards dealt". The French and Spanish columns repeat it, and it is in Old-Rules. AMIGO's rulebooks make no such claim. WC-Guide says only that the first hand is not pure luck. | USG-Rules; Old-Rules; Amigo-DE; WC-Guide | high |
| i | Official two-player variant | Rulebooks of both editions: three to six players. USG-FAQ item 21 (2025) points to a separate 36-card Two-Player Wizard (cards 1–8 in four suits, two Wizards, two Jesters). The older HTML FAQ and WC-FAQ say two can play the standard deck, preferably with bids concealed until after play. AMIGO: nothing. Pagat-Com remarks the game can be adapted for 2 to 12. | USG-FAQ; USG-FAQ-web; WC-FAQ; Pagat-Com | high |

Pagat's coverage: the Wizard entry agrees with the U.S. rules on bids, Wizards, Jesters and a led Jester, but does not address Jester-then-Wizard or the dealer looking at his hand. The Oh Hell page describes the hook (the dealer may not make the bids total the tricks) and notes that some groups drop it.

### 1.2 RULES.md line by line

| RULES.md line | Verdict | Note |
|---|---|---|
| Deck: 4 suits × 13 ranks (2 low … Ace high), 4 Wizards, 4 Jesters | Confirmed (U.S. edition) | AMIGO numbers ranks 1–13. Equivalent. |
| Players 3–6; 60/n rounds; round r deals r cards | Confirmed | Tournaments play ten selected deals (g6). |
| Seat 1 left of dealer bids first and leads; dealer bids last; deal passes left | Confirmed | |
| Trump rules including dealer's choice after seeing his hand, before bidding; last round none | Confirmed | Add: he may not name no trump. |
| Bidding public, sequential, 0..r, no constraint on the sum | Confirmed | |
| Led suit = suit of first non-Jester card if a suit card; none if that card is a Wizard | Confirmed | This is WC-Rules and AMIGO wording; the boxed U.S. leaflet alone would not settle Jester, Jester, Wizard. |
| Wizards and Jesters always legal; otherwise follow suit | Confirmed | |
| Winner: first Wizard, highest trump, highest of led suit; first Jester if all Jesters | Confirmed | One stray WC-FAQ line says last Jester. |
| Scoring | Confirmed | |
| Variant: last bidder with the strictly highest score may not make the bids sum to the tricks | **Incomplete** | Current official wording adds that zero is always allowed (d2, d3). Decide which version the paper analyses. |
| Other editions apply the restriction always (plus/minus one) | Confirmed with a nuance | Variant in the AMIGO rulebook; mandatory in AMIGO tournaments only for deals with at least two tricks. |
| Hidden simultaneous bids exist | Confirmed | Also delayed-reveal bids and Hellsehen. |

### 1.3 Errors inside the official sources (do not propagate)

- WC-FAQ, 2010 summary: last Jester wins an all-Jester trick.
- USG-FAQ item 27: one sentence with a 20-point penalty per trick of error.
- WWC2011 calls the 2010 event the "Championship 2011".

### 1.4 Rule-adjacent facts useful for modelling

- WC-Tourn has a fair-play clause: players must bid honestly and play to win, not to sabotage others; a violator may be removed. Amigo-Tourn obliges everyone to finish the round even with no chance of winning. Both are practical answers to the kingmaker problem.
- USG-Rules notes that first-hand bids are zero or one.
- WC-Guide gives unsourced statistics: under standard bidding about half of all hands are bid even, 20% over and 30% under; under the German rule about 75% of hands are underbid. No data or method. Low confidence; usable only as a claim to test.

---

## 2. PRIOR WORK ON WIZARD ITSELF

### 2.1 Peer-reviewed or archival papers

**[Backhus2013]** J. C. Backhus, H. Nonaka, T. Yoshikawa, M. Sugimoto. "Application of reinforcement learning to the card game Wizard." 2013 IEEE 2nd Global Conference on Consumer Electronics (GCCE), pp. 329–333. DOI 10.1109/GCCE.2013.6664846.
Opened: https://api.crossref.org/works/10.1109/GCCE.2013.6664846 and https://api.openalex.org/works/doi:10.1109/GCCE.2013.6664846 (abstract). Full text not read.
- Method (abstract): reinforcement learning for trick play by adapting an existing algorithm, plus a perceptron that evaluates the hand to produce the forecast. Schumacher and Pleines describe the playing component as a model-based method due to Fujita et al.; the 2014 report uses the Fujita–Ishii scheme.
- Objective: share of games won by one learning agent. Players: four.
- Result (abstract): from 0% to about 25.68% of games won over a few training episodes, described as on a par with the opponents and ahead of one of them.
- Limitations: 25.68% is chance level with four players; opponents and bidding rules are not in the abstract; no equilibrium notion; no error bars.

**[Backhus2014]** Same authors. "Testing of several function approximations for a partially observable card game." IPSJ SIG Technical Report, Vol. 2014-EC-32, No. 14, pp. 1–6, 7 June 2014.
Opened in full: https://ipsj.ixsq.nii.ac.jp/record/101471/files/IPSJ-EC14032014.pdf
- Method: bidding by a state evaluator trained online; four approximators compared (logistic regression, multi-layer perceptron, radial-basis-function network, normalised Gaussian network), trained per round or jointly; card play by the Fujita–Ishii partially observable scheme with particle-filter state sampling.
- Bid target: a single output trained on the number of tricks actually won (regression to the outcome, not maximisation of expected score).
- Evaluation: share of whole games won; 10 training episodes of 500 games; each evaluation 100 deals in four seatings (400 games).
- Players: four; one learner against three copies of a hand-written rule-based player.
- Results: with learned bidding alone the learner loses. Best cases are near 20% (logistic regression trained per round; perceptron trained jointly); several configurations are below 10% or at 0%. Substituting rule-based bids in early rounds adds roughly 5 to 7 points. Best configuration (jointly trained perceptron, rule-based bids up to round 8): 26.74% after 5,000 training games, the only case above all three opponents.
- Limitations: hand-coded early bidding needed; weak, undocumented baseline; no uncertainty estimates; bid-sum rule, dealer's trump choice and position effects not analysed.

**[Schumacher2022]** J. Schumacher, M. Pleines. "Improving Bidding and Playing Strategies in the Trick-Taking game Wizard using Deep Q-Networks." 2022 IEEE Conference on Games (CoG), pp. 307–314. DOI 10.1109/CoG51982.2022.9893614. arXiv:2205.13834.
Opened in full: https://arxiv.org/pdf/2205.13834 ; record https://export.arxiv.org/api/query?id_list=2205.13834 ; Crossref. Code README: https://raw.githubusercontent.com/jonas-schumacher/drl-pomdp/master/README.md (environment also covers Spades and Oh Hell).
- Model: each round as two linked partially observable decision processes (one-step bidding, multi-step playing) sharing one reward.
- Method: Deep Q-Networks in self-play, separate bidding and playing networks for each of 15 rounds, invalid-action masking. Extensions tested: LSTM encoding of the play history; decision-time tree search on a sampled full state.
- Objective: points per round (reward = round score scaled to [0,1]); rounds treated as independent. Headline metric: accuracy, the share of rounds in which bid equals tricks.
- Players: four.
- Rule simplification: a turned-up Wizard or Jester means no trump (no dealer choice). No bid-sum rule.
- Results: self-play accuracy 66% to 87% by round, U-shaped: about 87% in round 1, about 65–67% in middle rounds, almost 80% in the last round (40,000 evaluation rounds per point, five seeds). Random play scores 1/(r+1). Later bidding positions are more accurate, most strongly in early rounds. Against three rule-based opponents unseen in training, accuracy stays above 55%. Over 10,000 full games one retrained agent facing three rule-based agents wins 80%; two such agents win 89% between them; against random agents over 99.9%. History input and sampled-state search do not beat the plain network. With the true state revealed, playing accuracy reaches up to 99% in late rounds.
- Observations useful to us: under the points objective the game is not strictly competitive (when bids add up, players can gain by helping each other); rule-based agents score better as more learned agents join.
- Limitations: no equilibrium, best-response or exploitability analysis; strength measured only against random and hand-written baselines and in self-play; the link from round points to match wins is checked only against weak opponents; simplified turn-up rule; one seed for most figures.

### 2.2 Theses, student projects, unpublished manuscripts

**[Waters2019]** C. Waters, J. Dippel, K. Jeggle, T. J. Ullrich. "Applying Reinforcement Learning to the Game of Wizard." Unpublished course-project manuscript, TU Berlin (Neural Information Processing Projects, spring term 2019, supervisor V. Laschos). File `paper/Wizard_Paper.pdf` in https://github.com/tabularaza27/wizard (PDF created 30 July 2019, 5 pages; poster alongside). Read in full from a clone.
- Method: Proximal Policy Optimization for card play with reward equal to round points; a predictor network that takes the hand and a candidate bid and returns a distribution over tricks achieved; the bid chosen maximises expected score under that distribution. Self-play against a pool of earlier versions. Built on the engine of mvelax/wizard-python.
- Players: four, 15 rounds.
- Results: about 190 points per game and predictor accuracy about 0.5 after 60,000 self-play games; a table of score and win-rate pairs against rule-based, Deep-Q and random agents. Abstract and evaluation still contain unfilled placeholders: it is a draft. Human evaluation is qualitative.
- Relevance: identifies the bias of a naive predictor towards low bids and corrects it by expected-score maximisation, the decision-theoretic core of the bidding problem. Not peer-reviewed.

**[WizardPPO]** Repository palehner/WizardPPO: code for a bachelor thesis at Johannes Kepler University Linz training a Proximal Policy Optimization agent for Wizard. README: https://raw.githubusercontent.com/palehner/WizardPPO/master/README.md. Thesis title, author name, year and results not found. UNVERIFIED as a citable thesis.

**[Nussbaum2010]** F. Nußbaum, B. Zerche. "Das Kartenspiel Wizard – künstliche Intelligenz und Netzwerkspiel." Jugend forscht 2010, Mathematik/Informatik, Thüringen. https://www.jugend-forscht.de/projekt/das-kartenspiel-wizard-kuenstliche-intelligenz-und-netzwerkspiel/ . A PC version with network play and a computer opponent based on a probability analysis of the game. No write-up online.

### 2.3 Open-source bots (no formal write-up)

Found with the GitHub repository search API; READMEs read from raw.githubusercontent.com.

| Repository | What it is |
|---|---|
| jonas-schumacher/drl-pomdp | Code of [Schumacher2022]. |
| tabularaza27/wizard | Code and draft of [Waters2019]. |
| mvelax/wizard-python | Wizard simulator for reinforcement learning; described in [Waters2019] as a 2017 Deep-Q agent with rule-based predictions. |
| TogiFerretFerret/wizard-ai | Information-set Monte Carlo tree search bot plus an AlphaZero-style loop for a club variant (52-card deck, aces as Wizards, twos as Jesters, ten rounds, forced non-matching dealer bid, last Jester wins). The only tree-search bot found; not the official rules. |
| SigurdsKalnroze/wizard-card-game | TypeScript engine with rule-based and Monte Carlo strategies and a tournament runner. |
| Wesley-Ormsby/wizard-wizard | Web bid calculator (https://wizard-wizard.vercel.app/) simulating a million rounds per hand; opponent model undocumented. |
| Streaker3/wizard | Browser game on AMIGO rules with rule-based, simulation-based and trained opponents; includes plus/minus one and Hellsehen. |
| ThomSab/Magic_Man, niklasnolte/wizard_ml, PPeltola/archmage, damienfelch/Wizard_AI, DenisNeds/Wizard-Reinforcement-Learning | Hobby or coursework projects; no results in the READMEs. |

### 2.4 Checked and found not to be about Wizard

- S. Krappe, "Applying AlphaZero Algorithm to an Imperfect Information Card Game", master's thesis, University of Turku, 27 July 2026 (https://www.utupub.fi/items/37cfa69a-1739-4f65-a8d9-9f81c089af30; PDF text searched): a two-player, five-trick game; cites [Schumacher2022] as related work only.
- K. Chrustowski, P. Duch, Applied Sciences 15(4):2121, 2025 (https://www.mdpi.com/2076-3417/15/4/2121): Thousand Schnapsen, play phase only.
- T. J. Plaimer, master's thesis, FH Oberösterreich, 2026 (https://pure.fh-ooe.at/de/studentTheses/reinforcement-learning-for-card-games/): tabular counterfactual regret minimisation on simplified two-player Watten.
- T. Salzer, TU Wien 2023 (Schnapsen); N. Wyss, University of Bern (Tichu); D. H. Miao, Dartmouth 2014 (one-card poker).
- OpenSpiel implements Oh Hell (3–7 players, marked lightly tested) but not Wizard (https://github.com/google-deepmind/open_spiel/blob/master/docs/games.md).

### 2.5 Informal analyses of bidding odds and strategy

| Source | What it computes or claims | URL |
|---|---|---|
| WC-Guide, reply by member "verona", 10 Apr 2023, on first-hand bidding for the first bidder; reproduced almost word for word as the Wikipedia section "First hand probabilities", which carries two original-research tags and no citation | (1) A correct one scores 30 and a correct zero 20, so bidding one pays when the chance of winning the trick is at least 3/7 ≈ 42.86% (forum: 43%). (2) For the player on lead with n−1 opponents the win probability is taken as (x/58)·((x−1)/57)···, x = number of unseen cards beaten, 58 = 60 minus own card and turn-up. (3) Minimum x: 39, 44, 49, 50 for three to six players; as cards: off-suit jack or better (three players); 3 of trump or better (four); 9 of trump or better (five); 10 of trump or better (six); with no trump: always bid one (three), a 3 or higher (four), a 9 or higher (five), a 10 or higher (six). Scope: first bidder only; no inference from earlier bids. | https://www.wizardcards.com/viewthread.php?tid=3880 ; https://en.wikipedia.org/wiki/Wizard_(card_game) |
| My check of that formula (not a published result) | The 3/7 break-even is right: 30p − 10(1−p) ≥ 20(1−p) − 10p. The product formula gives minimum x = 39, 44, **48**, 50 for 3, 4, 5, 6 players (values 0.448, 0.429, 0.459, 0.462; with five players x = 47 gives 0.420). The published 49 for five players is one too high by its own formula; the four-player case is marginal (0.4292 against 0.4286). The exact-solution team should confirm and should not copy the published thresholds. | computed in this session |
| WC-Guide, main post (site account "victor1", 9 Apr 2023, marked as work in progress) | Qualitative advice: a leader bidding last should make the bids add up so standings do not move; a trailing player should avoid that and bid aggressively, especially late. First hand said not to be pure luck. Worked example: first hand, four players, last to bid with a Wizard after two bids of one; suggested answer zero, inferring an earlier Wizard. A later reply discusses choosing the final-hand bid to overtake the leader. Also the unsourced statistics of Section 1.4. | https://www.wizardcards.com/viewthread.php?tid=3880 |
| "When high variance strategies win", blog Minimally Sufficient, 17 Jan 2016 (author given only as Taylor) | Prompted by Wizard games in which a low-variance bidder kept finishing second yet led on aggregate. Toy model: independent normal scores, highest wins. Against one opponent variance is irrelevant; against n opponents the win probability is E[Φ(X)^n]; with four opponents and variance 2 a simulation gives about 0.257 against 0.20, rising towards 1/2. Single winner-take-all games favour variance, long aggregates favour the mean. | https://minimallysufficient.github.io/posts/when-high-variance-strategies-win/ |
| Memorial University of Newfoundland, Mathematics 2130, "Project 3B: Cutthroat" (PDF created 11 Mar 2022, no author named) | Poses, without solving, the one-card-hand problem for an Oh Hell variant with a forced non-matching dealer bid and score 5 + bid if exact, 0 otherwise: how should the first, the i-th and the last player bid; should the dealer ever bid one by choice; how do others' habits change the answer. | https://www.math.mun.ca/~shannon/m2130w/project3B.pdf |
| ludocode.com single-card round calculator | Chance that the leader takes the trick in a one-card Oh Hell round (2–8 players, trump or not, card rank). No bidding or opponent reasoning. | https://ludocode.com/blog/tricks-single-card-round-calculator |
| Skull King (related exact-bid game): Tiny Monkey Games article; Board Game Arena forum post by "Mazedriver", 3 Oct 2025 | Head-to-head win probabilities by card type for the one-card opening round, multi-player values approximated by multiplication, bid recommendations; the forum post puts a led card's chance in a three-player first round near 40%. No game theory. | https://tinymonkeygames.com/board-games/best-strategy-for-skull-king-opening-round ; https://forum.boardgamearena.com/viewtopic.php?p=228229 |

BoardGameGeek: searches surfaced only reviews and rules threads. I saw search excerpts, not the pages, so absence there is weak evidence.

### 2.6 Search log

- OpenAlex full-text searches: Wizard with reinforcement learning, Monte Carlo tree search, bidding neural network; trick-taking game Wizard; Oh Hell bidding; German-language query; exact-bid equilibrium; Estimation; Judgement.
- OpenAlex citing-works lists for both IEEE papers (five and two citing works; none a further Wizard study) and the author page of J. C. Backhus (her 2017 Hokkaido dissertation is on normalised Gaussian networks).
- arXiv API: Oh Hell; trick-taking with Wizard; title searches.
- GitHub repository search API: seven queries.
- Two general web search engines, English and German: theses, tree search, counterfactual regret, bidding odds, forum threads.
- Not searchable here: DBLP (bot check), Google Scholar (not attempted), IEEE Xplore full text, ResearchGate.

Result: no Monte Carlo tree search, information-set search or counterfactual-regret treatment of Wizard in the academic literature, and no paper reporting a best response or exploitability for Wizard or Oh Hell.

---

## 3. RELATED GAMES AND METHODS

Keys refer to Section 5. Summaries rest on the abstract or text I opened unless marked otherwise.

### 3.1 Oh Hell and other exact-bid games
- **[McLeodOhHell]** Rules reference. Oh Hell appeared in London and New York in the 1930s; the hook forbids the dealer to make bids total the tricks, some groups drop it, and the page records a newsgroup dispute over which version takes more skill.
- **[Solinas2023]** Studies the cost of enumerating or generating histories consistent with public information (needed for subgame decomposition), proves hardness in general, and gives a Markov-chain Monte Carlo generator for trick-taking games, with scalability shown in Oh Hell. Oh Hell is a test bed, not a game being solved.
- **[Lanctot2019]** OpenSpiel includes an Oh Hell implementation, so small instances can be given to its regret-minimisation and best-response tools. No published results on it found.
- **[AmendZach2021]** Course slides: simple tree search and Monte Carlo tree search agents for Oh Hell against random play, average points per nine-round game. Informal.
- **[MUN3B]** The undergraduate handout of Section 2.5.
- **[Lotfy2025]** Narrative review of analytics for trick-taking games with a case study on an Estimation variant. Record confirmed; article not opened, content unassessed.

### 3.2 Spades
- **[Cohensius2020]** Bidding as choice of the bid with the highest expected utility, with heuristic estimates corrected by learning from human data; beats rule-based bidding bots and, with a rule-based player, average recreational humans. Closest applied relative of exact-bid bidding.
- **[Sturtevant2006]** Opponent models inside max^n search with Bayesian updating during play; shown to help in Spades.
- **[Whitehouse2013]**, **[Baier2019]** Information-set Monte Carlo tree search with knowledge in a commercial Spades application; later biased with a learned model of human play.

### 3.3 Skat
- **[Buro2009]** First expert-level Skat program: state evaluation learned from human games, used for inference on hidden hands, on top of sampled perfect-information search.
- **[Keller2008]** Automatic bidding for Skat (record confirmed; abstract not opened).
- **[Solinas2019]**, **[Rebstock2019]** Better sampling of hidden states from learned policy models improves search in trick-taking games.
- **[Edelkamp2021]** Knowledge-based paranoia search: worst-case search over the belief space for forced wins in Skat. **[Edelkamp2019]** Earlier Skat system (year flagged).

### 3.4 Bridge, Hearts, Jass, The Crew
- **[Ginsberg2001]** GIB: partition search for the double-dummy problem and Monte Carlo sampling of deals for card play, at roughly expert level.
- **[Sturtevant2007]** Temporal-difference learning with constructed features for Hearts (record confirmed; abstract not opened). **[Ishii2005]**, **[Fujita2007]** Reinforcement learning for Hearts as a partially observable multi-agent problem with sampling-based state estimation; the 2007 algorithm is the one adapted for Wizard by Backhus et al.
- **[Niklaus2019]** Survey of methods for card games and their application to Jass.
- **[Rebstock2024]** Monte Carlo tree search over observation sequences generated by a transformer, tested on Hearts, Skat and The Crew.

### 3.5 Search under imperfect information
- **[Frank1998]** Formalises a best-defence model and uses it to state why architectures that solve sampled complete-information deals are suboptimal. The two failure modes are known from this paper as strategy fusion and non-locality (the abstract I opened describes the problems without naming them).
- **[Long2010]** Explains why perfect-information Monte Carlo works well in practice: synthetic trees identify game properties that predict its strength, and these are measured in real games.
- **[Cowling2012]** Information-set Monte Carlo tree search: one tree over information sets rather than one per determinisation, in three variants.

### 3.6 Multi-player search
- **[Luckhardt1986]** Max^n: a vector of utilities is backed up, each player maximising his own component.
- **[Sturtevant2000]** Limits of pruning in max^n trees, exact bounds for shallow pruning, and the reduction to a two-player paranoid game; experiments in the three-player card game Sergeant Major.
- **[Sturtevant2008]** UCT in multi-player games (record confirmed; abstract not opened).
- **[Nijssen2013a]** Max^n, paranoid and best-reply policies inside Monte Carlo tree search on four multi-player games; max^n best overall.

### 3.7 Equilibrium computation
- **[Zinkevich2007]** Counterfactual regret minimisation: minimising counterfactual regret at each information set bounds overall regret, so self-play converges to a Nash equilibrium in two-player zero-sum games.
- **[Lanctot2009]** Monte Carlo variants with outcome sampling and external sampling and probabilistic regret bounds.
- **[Tammelin2014]** CFR+, typically an order of magnitude faster.
- **[Risk2010]** Counterfactual regret minimisation in three-player limit hold'em; the paper states that all theoretical guarantees are lost with three or more players and tests whether the agents are strong anyway.
- **[Gibson2013]**, **[Gibson2014]** Outside the two-player zero-sum case, regret minimisation removes iteratively strictly dominated actions and strategies; a more efficient variant for more than two players; champion three-player agents. **[Gibson2011]** One-page abstract of the same programme.
- **[Brown2019]** Pluribus, stronger than top professionals at six-player no-limit hold'em; the abstract stresses that multi-player games raise issues absent with two players.
- **[Koller1996]** Sequence-form computation of equilibria of two-player extensive games; useful for exact small two-player instances (summary from the title and common knowledge; abstract not opened).
- **[Johanson2011]** Accelerated exact best-response computation in large extensive games, the usual basis of exploitability measurements (summary from the title and common knowledge; abstract not opened).

### 3.8 Complexity
- **[Bonnet2013]** Defines a general class of two-player perfect-information trick-taking games and proves PSPACE-completeness for a fragment with a bounded number of hands, by reduction from Generalized Geography; relates this to Wästlund's tractable fragments.
- **[Wastlund2005a]** Complete solution of two-person single-suit whist with an efficient algorithm for the value of any deal. **[Wastlund2005b]** Companion on two-person symmetric whist.
- **[Kahn1987]** Earlier analysis of single-suit two-person card play: basic properties, dominance criteria between hands, optimal strategies in special cases.
- **[Daskalakis2009]** Finding a Nash equilibrium of a three-player game is PPAD-complete. **[Chen2009]** The two-player case.

### 3.9 Foundations, empirical game theory, elicitation
- **[Nash1950]**, **[Nash1951]** Existence of equilibrium points in finite n-person games.
- **[Kuhn1953]** Extensive games, information sets, behaviour strategies, perfect recall.
- **[Selten1975]** Perfect equilibrium. **[Kreps1982]** Sequential equilibrium.
- **[Wellman2006]** Empirical game-theoretic analysis: a game model is estimated by simulation over a restricted strategy set and then analysed. **[Wellman2025]** Recent survey.
- **[Savage1971]** Elicitation of probabilities and expectations by proper scoring rules. **[Gneiting2007]** Review and characterisation of strictly proper scoring rules.
- **[Lambert2008]** Which properties of a distribution can be elicited truthfully, with a characterisation of the scores that do so; the mean is elicitable, the variance is not.
- **[Gneiting2011]** A point forecast is meaningful only relative to a stated scoring function or functional; means and quantiles are elicitable. Section 3.5 treats the mode: under a zero-one score with tolerance c the optimal forecast is the midpoint of the modal interval of length 2c.
- **[Heinrich2014]** The mode is not elicitable for real-valued variables with a Lebesgue density.

Two remarks (my derivations):
1. For bid b and trick count T the expected round score is (20 + 10b)·P(T = b) − 10·E|T − b|. The first term alone points to a mode with a bid-dependent weight, the second alone to a median.
2. Heinrich's theorem concerns densities. T is integer-valued; with integer forecasts and a tolerance below one half, Gneiting's modal-interval statement reduces to the most probable value, so zero-one loss elicits the mode in the discrete case. The Wizard score elicits neither mode nor median but its own functional. Cite Heinrich for the continuous case only.

### 3.10 Risk-taking when behind; kingmakers
- **[Lazear1981]** Rank-order tournaments, the baseline model.
- **[Hvide2002]** When contestants choose both mean and spread of output in such a tournament, the unique equilibrium has excessive risk-taking and low effort.
- **[Cabral2003]** In an infinite race with a safe and a risky technology, sufficient conditions make the leader play safe and the laggard take risk.
- **[Anderson2007]** Differential game with control of variance only: patient players play safe when far enough ahead and gamble when far enough behind.
- **[Gaba2004]** In contests where a fraction of entrants win, more variance and less correlation with rivals pay when fewer than half win, and the reverse when more than half win; with everyone choosing, this is the dominant best response. A Wizard match has one winner among three to six, so this is the most directly applicable result. **[Tsetlin2004]** Extension to multi-round contests and handicaps (record confirmed; abstract not opened).
- **[Dekel1999]**, **[Seel2013]** Evolution of risk attitudes in winner-take-all games; an n-player contest in which each player decides when to stop a privately observed diffusion (records confirmed; second summary from a machine-generated abstract).
- Empirical: **[Brown1996]** mid-year losing mutual funds raise volatility more than winners; **[Chevalier1997]** fund risk responds to year-to-date performance; **[Taylor2003]** (record confirmed); **[Genakos2012]** in weightlifting, risk-taking is an inverted U in interim rank, highest just behind the leaders.
- **[Bronars1987]** Often cited as the origin; unpublished; not verified.
- Kingmakers: **[Nijssen2013b]** defines the kingmaker phenomenon (a player who can no longer win decides who does) as a specific difficulty of multi-player games; Sturtevant's research page says the same (https://webdocs.cs.ualberta.ca/~nathanst/multiplayergames.html). **[Sturtevant2006b]** With more than two players, opponent modelling is necessary for good play against unknown opponents. The fair-play clause of Section 1.4 is the practitioners' answer.

---

## 4. NOVELTY CHECK

As far as these searches reach, nobody has published an exact solution of any Wizard deal, an equilibrium computation for a reduced Wizard, or an exploitability or best-response measurement for a Wizard or Oh Hell strategy. The three academic treatments of Wizard are learning papers reporting bid accuracy and win rates against hand-written or random opponents and in self-play; Schumacher and Pleines note position-dependent information asymmetry and the non-zero-sum character of the points objective and stop there. Solinas et al. use Oh Hell to test a sampling algorithm, not to solve it. Three things are not new and must be cited or acknowledged. First, the 3/7 break-even and first-bidder card thresholds for the one-card deal are on the official community forum and on Wikipedia, so "first analysis of round 1" would be false; "first complete solution for all seats, with inference from earlier bids, under stated rules" looks defensible, and the published five-player threshold appears wrong by one. Second, the one-card bidding problem with a forced non-matching dealer bid has been set as an undergraduate project at Memorial University, which shows the question is natural even though no solution was located. Third, the leader-safe, trailer-risky logic is stated qualitatively in the community Guidebook, illustrated with a toy model in a 2016 blog post about Wizard, and established in general by the contest literature (Gaba, Tsetlin and Winkler; Cabral; Hvide; Anderson and Cabral); only a quantitative Wizard-specific treatment would add something. Choosing the bid that maximises expected score over a predicted trick distribution is already in the TU Berlin draft and, for Spades, in Cohensius et al. Reasons to distrust the negative findings: DBLP and Google Scholar could not be queried; IEEE full texts were unreadable; unindexed theses exist (one is known only through its code); BoardGameGeek and German-language forums were seen only through search excerpts; and equilibrium results for small Oh Hell instances could sit inside OpenSpiel-based work that does not name the game in its title or abstract.

---

## 5. REFERENCE LIST

Format: authors (year). Title. Venue, volume(issue), pages. Identifier. Tag and what was opened.

### 5.1 Rule and history sources (URLs in Section 1.0)
All VERIFIED as documents I opened: USG-Rules, USG-FAQ, WC-Rules, WC-FAQ, WC-Tourn, WC-History, WC-Champ, WC-Guide, WAIT, Amigo-DE, Amigo-EN, Amigo-Var, Amigo-Tourn, WWC2011, Old-Rules, Pagat-OhHell, Pagat-Com (read directly); USG-FAQ-web, USG-Dev, Amigo-30, Amigo-WM2025, WWC2012, Fisher2010, Wikipedia, BGA, PelhamToday (read through the fetch service, some as stored copies); USG-Product and Amigo-Shop (scraped). Caveats: Old-Rules is a retailer-hosted copy; Fisher2010 conflicts with other sources on two details (row g3); the PelhamToday author surname (Green) comes from Wikipedia's citation and the article date was not shown; Wikipedia is tertiary and its strategy section is tagged as original research.
- **[McLeodOhHell]** McLeod, J. (1996–2018; updated 2 Dec 2026). Oh Hell! pagat.com.
- **[McLeodCom]** McLeod, J. (n.d.). Commercial card games, entry "Wizard". pagat.com.

### 5.2 Work on Wizard
- **[Backhus2013]** Backhus, J. C., Nonaka, H., Yoshikawa, T., Sugimoto, M. (2013). Application of reinforcement learning to the card game Wizard. In 2013 IEEE 2nd Global Conference on Consumer Electronics (GCCE), pp. 329–333. IEEE. DOI 10.1109/GCCE.2013.6664846 — VERIFIED (Crossref; abstract via OpenAlex). Full text not read.
- **[Backhus2014]** Backhus, J. C., Nonaka, H., Yoshikawa, T., Sugimoto, M. (2014). Testing of several function approximations for a partially observable card game. IPSJ SIG Technical Report, Vol. 2014-EC-32, No. 14, pp. 1–6. https://ipsj.ixsq.nii.ac.jp/record/101471/files/IPSJ-EC14032014.pdf — VERIFIED (publisher repository PDF read in full). OpenAlex also lists the title under an IEICE technical report series; not checked.
- **[Schumacher2022]** Schumacher, J., Pleines, M. (2022). Improving Bidding and Playing Strategies in the Trick-Taking game Wizard using Deep Q-Networks. In 2022 IEEE Conference on Games (CoG), pp. 307–314. DOI 10.1109/CoG51982.2022.9893614. arXiv:2205.13834 — VERIFIED (arXiv record and PDF; Crossref).
- **[Waters2019]** Waters, C., Dippel, J., Jeggle, K., Ullrich, T. J. (2019). Applying Reinforcement Learning to the Game of Wizard. Unpublished course-project manuscript, TU Berlin. https://github.com/tabularaza27/wizard (paper/Wizard_Paper.pdf) — VERIFIED as an existing draft; not peer-reviewed; contains placeholders.
- **[Nussbaum2010]** Nußbaum, F., Zerche, B. (2010). Das Kartenspiel Wizard – künstliche Intelligenz und Netzwerkspiel. Jugend forscht, Mathematik/Informatik, Thüringen. https://www.jugend-forscht.de/projekt/das-kartenspiel-wizard-kuenstliche-intelligenz-und-netzwerkspiel/ — VERIFIED (database entry); no paper.
- **[WizardPPO]** "palehner" (n.d.). WizardPPO, implementation for a bachelor thesis at Johannes Kepler University Linz. https://github.com/palehner/WizardPPO — UNVERIFIED: thesis title, author name and year unknown.
- **[MinSuff2016]** "Taylor" (17 Jan 2016). When high variance strategies win. Minimally Sufficient (blog). https://minimallysufficient.github.io/posts/when-high-variance-strategies-win/ — VERIFIED; informal.
- **[MUN3B]** Memorial University of Newfoundland, Department of Mathematics and Statistics (PDF dated 11 Mar 2022). Mathematics 2130, Project 3B: Cutthroat. https://www.math.mun.ca/~shannon/m2130w/project3B.pdf — VERIFIED as a document; no author named.

### 5.3 Related games
- **[Solinas2023]** Solinas, C., Rebstock, D., Sturtevant, N. R., Buro, M. (2023). History Filtering in Imperfect Information Games: Algorithms and Complexity. Advances in Neural Information Processing Systems 36, pp. 43634–43645. DOI 10.52202/075280-1891. arXiv:2311.14651 — VERIFIED (arXiv; Crossref).
- **[Lanctot2019]** Lanctot, M., Lockhart, E., Lespiau, J.-B., Zambaldi, V., Upadhyay, S., Pérolat, J., et al. (2019). OpenSpiel: A Framework for Reinforcement Learning in Games. arXiv:1908.09453 — VERIFIED (arXiv).
- **[AmendZach2021]** Amend, J., Zach, C. (Spring 2021). Oh, Hell! Card Playing AI Bot. CIS 5603 final project slides. https://cis.temple.edu/~wangp/5603-AI/Project/2021S/Amend_Zach/Amend_Zach_FinalPresentation.pdf — VERIFIED as slides; institution inferred from the address.
- **[Lotfy2025]** Lotfy, A. H. R. A. (2025). Artificial Intelligence and Analytics for Evaluating Trick-Taking Games: A Narrative Review with a Case Study on an Estimation Variant. Journal of Information Systems Engineering and Management, 10(4), 2743–2752. DOI 10.52783/jisem.v10i4.13664 — record VERIFIED (Crossref); content UNVERIFIED (article not opened).
- **[Cohensius2020]** Cohensius, G., Meir, R., Oved, N., Stern, R. (2020). Bidding in Spades. In ECAI 2020, Frontiers in Artificial Intelligence and Applications. IOS Press. DOI 10.3233/FAIA200117. arXiv:1912.11323 — VERIFIED (arXiv; Crossref). Pages 387–394 from OpenAlex only.
- **[Sturtevant2006]** Sturtevant, N., Zinkevich, M., Bowling, M. (2006). Prob-Max^n: Playing N-Player Games with Opponent Models. In Proceedings of AAAI-06, pp. 1057–1063 — VERIFIED (https://www.aaai.org/Papers/AAAI/2006/AAAI06-166.pdf).
- **[Whitehouse2013]** Whitehouse, D., Cowling, P., Powley, E., Rollason, J. (2013). Integrating Monte Carlo Tree Search with Knowledge-Based Methods to Create Engaging Play in a Commercial Mobile Game. Proceedings of the AAAI Conference on Artificial Intelligence and Interactive Digital Entertainment, 9(1), 100–105. DOI 10.1609/aiide.v9i1.12679 — VERIFIED (Crossref).
- **[Baier2019]** Baier, H., Sattaur, A., Powley, E. J., Devlin, S., Rollason, J., Cowling, P. I. (2019). Emulating Human Play in a Leading Mobile Card Game. IEEE Transactions on Games, 11(4), 386–395. DOI 10.1109/TG.2018.2835764 — VERIFIED (Crossref).
- **[Buro2009]** Buro, M., Long, J. R., Furtak, T., Sturtevant, N. (2009). Improving State Evaluation, Inference, and Search in Trick-Based Card Games. In Proceedings of IJCAI-09, pp. 1407–1413 — VERIFIED (https://www.ijcai.org/Proceedings/09/Papers/236.pdf; pages from OpenAlex, consistent with the seven-page PDF).
- **[Keller2008]** Keller, T., Kupferschmid, S. (2008). Automatic Bidding for the Game of Skat. In KI 2008: Advances in Artificial Intelligence, LNCS 5243, pp. 95–102. Springer. DOI 10.1007/978-3-540-85845-4_12 — VERIFIED (Crossref; volume number as cited in [Backhus2014]).
- **[Solinas2019]** Solinas, C., Rebstock, D., Buro, M. (2019). Improving Search with Supervised Learning in Trick-Based Card Games. Proceedings of the AAAI Conference on Artificial Intelligence, 33(01), 1158–1165. DOI 10.1609/aaai.v33i01.33011158 — VERIFIED (Crossref; arXiv:1903.09604).
- **[Rebstock2019]** Rebstock, D., Solinas, C., Buro, M., Sturtevant, N. R. (2019). Policy Based Inference in Trick-Taking Card Games. In 2019 IEEE Conference on Games (CoG), pp. 1–8. DOI 10.1109/CIG.2019.8848029 — VERIFIED (Crossref).
- **[Edelkamp2021]** Edelkamp, S. (2021). Knowledge-Based Paranoia Search in Trick-Taking. arXiv:2104.05423 — VERIFIED (arXiv).
- **[Edelkamp2019]** Edelkamp, S. Challenging Human Supremacy in Skat. Proceedings of the International Symposium on Combinatorial Search, 10(1), 52–60. DOI 10.1609/socs.v10i1.18502 — record VERIFIED (Crossref); **year uncertain** (Crossref shows only a 2021 online deposit date; publisher page not readable).
- **[Ginsberg2001]** Ginsberg, M. L. (2001). GIB: Imperfect Information in a Computationally Challenging Game. Journal of Artificial Intelligence Research, 14, 303–358. DOI 10.1613/jair.820 — VERIFIED (Crossref).
- **[Sturtevant2007]** Sturtevant, N. R., White, A. M. (2007). Feature Construction for Reinforcement Learning in Hearts. In Computers and Games (CG 2006), LNCS 4630, pp. 122–134. Springer. DOI 10.1007/978-3-540-75538-8_11 — VERIFIED (Crossref; volume number as cited in [Backhus2014]).
- **[Ishii2005]** Ishii, S., Fujita, H., Mitsutake, M., Yamazaki, T., Matsuda, J., Matsuno, Y. (2005). A Reinforcement Learning Scheme for a Partially-Observable Multi-Agent Game. Machine Learning, 59(1–2), 31–54. DOI 10.1007/s10994-005-0461-8 — VERIFIED (Crossref).
- **[Fujita2007]** Fujita, H., Ishii, S. (2007). Model-Based Reinforcement Learning for Partially Observable Games with Sampling-Based State Estimation. Neural Computation, 19(11), 3051–3087. DOI 10.1162/neco.2007.19.11.3051 — VERIFIED (Crossref).
- **[Niklaus2019]** Niklaus, J., Alberti, M., Pondenkandath, V., Ingold, R., Liwicki, M. (2019). Survey of Artificial Intelligence for Card Games and Its Application to the Swiss Game Jass. 6th Swiss Conference on Data Science (SDS), Bern. arXiv:1906.04439 — VERIFIED (arXiv record with journal reference).
- **[Rebstock2024]** Rebstock, D., Solinas, C., Sturtevant, N. R., Buro, M. (2024). Transformer Based Planning in the Observation Space with Applications to Trick Taking Card Games. arXiv:2404.13150 — VERIFIED (arXiv).

### 5.4 Search and multi-player methods
- **[Frank1998]** Frank, I., Basin, D. (1998). Search in games with incomplete information: a case study using Bridge card play. Artificial Intelligence, 100(1–2), 87–123. DOI 10.1016/S0004-3702(97)00082-9 — VERIFIED (Crossref; abstract via Semantic Scholar).
- **[Long2010]** Long, J., Sturtevant, N., Buro, M., Furtak, T. (2010). Understanding the Success of Perfect Information Monte Carlo Sampling in Game Tree Search. Proceedings of the AAAI Conference on Artificial Intelligence, 24(1), 134–140. DOI 10.1609/aaai.v24i1.7562 — VERIFIED (Crossref).
- **[Cowling2012]** Cowling, P. I., Powley, E. J., Whitehouse, D. (2012). Information Set Monte Carlo Tree Search. IEEE Transactions on Computational Intelligence and AI in Games, 4(2), 120–143. DOI 10.1109/TCIAIG.2012.2200894 — VERIFIED (Crossref).
- **[Luckhardt1986]** Luckhardt, C. A., Irani, K. B. (1986). An Algorithmic Solution of N-Person Games. In Proceedings of AAAI-86, pp. 158–162 — VERIFIED (https://www.aaai.org/Papers/AAAI/1986/AAAI86-025.pdf, page footers).
- **[Sturtevant2000]** Sturtevant, N. R., Korf, R. E. (2000). On Pruning Techniques for Multi-Player Games. In Proceedings of AAAI-00, pp. 201–207 — VERIFIED (https://www.aaai.org/Papers/AAAI/2000/AAAI00-031.pdf; pages from OpenAlex, consistent with the seven-page PDF).
- **[Sturtevant2008]** Sturtevant, N. R. (2008). An Analysis of UCT in Multi-player Games. In Computers and Games (CG 2008), LNCS, pp. 37–49. Springer. DOI 10.1007/978-3-540-87608-3_4 — VERIFIED (Crossref).
- **[Sturtevant2006b]** Sturtevant, N., Bowling, M. (2006). Robust game play against unknown opponents. In Proceedings of AAMAS '06, pp. 713–719. ACM. DOI 10.1145/1160633.1160761 — VERIFIED (Crossref).
- **[Nijssen2013a]** Nijssen, J. A. M., Winands, M. H. M. (2013). Search Policies in Multi-Player Games. ICGA Journal, 36(1), 3–21. DOI 10.3233/ICG-2013-36102 — VERIFIED (Crossref).
- **[Nijssen2013b]** Nijssen, J. A. M. (2013). Monte-Carlo Tree Search for Multi-Player Games. PhD thesis, Maastricht University (defended 2 Dec 2013). SIKS Dissertation Series No. 2013-40. ISBN 978-94-6169-452-2. https://project.dke.maastrichtuniversity.nl/games/files/phd/Nijssen_thesis.pdf — VERIFIED (PDF; kingmaker passage in the introduction, pages 5 and 63 per the thesis index).

### 5.5 Equilibrium computation and complexity
- **[Zinkevich2007]** Zinkevich, M., Johanson, M., Bowling, M., Piccione, C. (2007). Regret Minimization in Games with Incomplete Information. Advances in Neural Information Processing Systems 20 — VERIFIED (https://proceedings.neurips.cc/paper_files/paper/2007/hash/08d98638c6fcd194a4b1e6992063e944-Abstract.html). Pages 1729–1736 from OpenAlex only.
- **[Lanctot2009]** Lanctot, M., Waugh, K., Zinkevich, M., Bowling, M. (2009). Monte Carlo Sampling for Regret Minimization in Extensive Games. Advances in Neural Information Processing Systems 22 — VERIFIED (https://proceedings.neurips.cc/paper_files/paper/2009/hash/00411460f7c92d2124a67ea0f4cb5f85-Abstract.html). Pages 1078–1086 from OpenAlex only.
- **[Tammelin2014]** Tammelin, O. (2014). Solving Large Imperfect Information Games Using CFR+. arXiv:1407.5042 — VERIFIED (arXiv).
- **[Risk2010]** Risk, N. A., Szafron, D. (2010). Using Counterfactual Regret Minimization to Create Competitive Multiplayer Poker Agents. In Proceedings of the 9th International Conference on Autonomous Agents and Multiagent Systems (AAMAS 2010), Toronto — VERIFIED (authors' preprint with venue line, https://poker.cs.ualberta.ca/publications/AAMAS10.pdf). Pages 159–166 from OpenAlex only.
- **[Gibson2011]** Gibson, R. G., Szafron, D. (2011). Regret Minimization in Multiplayer Extensive Games. In Proceedings of IJCAI 2011, p. 2802. DOI 10.5591/978-1-57735-516-8/IJCAI11-473 — VERIFIED (https://www.ijcai.org/proceedings/2011).
- **[Gibson2013]** Gibson, R. (2013). Regret Minimization in Non-Zero-Sum Games with Applications to Building Champion Multiplayer Computer Poker Agents. arXiv:1305.0034 — VERIFIED (arXiv).
- **[Gibson2014]** Gibson, R. G. (2014). Regret Minimization in Games and the Development of Champion Multiplayer Computer Poker-Playing Agents. PhD thesis, University of Alberta. https://era.library.ualberta.ca/items/15d28cbf-49d4-42e5-a9c9-fc55b1d816af — VERIFIED (repository record via fetch service).
- **[Brown2019]** Brown, N., Sandholm, T. (2019). Superhuman AI for multiplayer poker. Science, 365(6456), 885–890. DOI 10.1126/science.aay2400 — VERIFIED (Crossref).
- **[Koller1996]** Koller, D., Megiddo, N., von Stengel, B. (1996). Efficient Computation of Equilibria for Extensive Two-Person Games. Games and Economic Behavior, 14(2), 247–259. DOI 10.1006/game.1996.0051 — VERIFIED (Crossref).
- **[Johanson2011]** Johanson, M., Waugh, K., Bowling, M. H., Zinkevich, M. (2011). Accelerating Best Response Calculation in Large Extensive Games. In Proceedings of IJCAI 2011, pp. 258–264. DOI 10.5591/978-1-57735-516-8/IJCAI11-054 — VERIFIED (IJCAI proceedings index).
- **[Bonnet2013]** Bonnet, É., Jamain, F., Saffidine, A. (2013). On the Complexity of Trick-Taking Card Games. In Proceedings of IJCAI 2013, pp. 482–488 — VERIFIED (https://www.ijcai.org/proceedings/2013/0079.pdf, page footers 482 to 488; the proceedings index prints 482–487).
- **[Wastlund2005a]** Wästlund, J. (2005). A Solution of Two-Person Single-Suit Whist. Electronic Journal of Combinatorics, 12(1), #R43. DOI 10.37236/1940 — VERIFIED (Crossref).
- **[Wastlund2005b]** Wästlund, J. (2005). Two-Person Symmetric Whist. Electronic Journal of Combinatorics, 12(1), #R44. DOI 10.37236/1941 — VERIFIED (Crossref).
- **[Kahn1987]** Kahn, J., Lagarias, J. C., Witsenhausen, H. S. (1987). Single-suit two-person card play. International Journal of Game Theory, 16(4), 291–320. DOI 10.1007/BF01756027 — VERIFIED (Crossref).
- **[Daskalakis2009]** Daskalakis, C., Goldberg, P. W., Papadimitriou, C. H. (2009). The Complexity of Computing a Nash Equilibrium. SIAM Journal on Computing, 39(1), 195–259. DOI 10.1137/070699652 — VERIFIED (Crossref).
- **[Chen2009]** Chen, X., Deng, X., Teng, S.-H. (2009). Settling the complexity of computing two-player Nash equilibria. Journal of the ACM, 56(3), 1–57. DOI 10.1145/1516512.1516516 — VERIFIED (Crossref).

### 5.6 Foundations, empirical game theory, elicitation
- **[Nash1950]** Nash, J. F. (1950). Equilibrium points in n-person games. Proceedings of the National Academy of Sciences, 36(1), 48–49. DOI 10.1073/pnas.36.1.48 — VERIFIED (Crossref).
- **[Nash1951]** Nash, J. (1951). Non-Cooperative Games. Annals of Mathematics, 54(2), 286–295. DOI 10.2307/1969529 — VERIFIED (Crossref except the last page; the range appears in the abstract of [Daskalakis2009] and in Wikipedia's citation).
- **[Kuhn1953]** Kuhn, H. W. (1953). Extensive Games and the Problem of Information. In Contributions to the Theory of Games, Volume II (Annals of Mathematics Studies 28), pp. 193–216. Princeton University Press. DOI 10.1515/9781400881970-012 — VERIFIED (Crossref; editors not shown in the record).
- **[Selten1975]** Selten, R. (1975). Reexamination of the perfectness concept for equilibrium points in extensive games. International Journal of Game Theory, 4(1), 25–55. DOI 10.1007/BF01766400 — VERIFIED (Crossref).
- **[Kreps1982]** Kreps, D. M., Wilson, R. (1982). Sequential Equilibria. Econometrica, 50(4), 863–894. DOI 10.2307/1912767 — VERIFIED (Crossref except the last page, which is from Wikipedia's citation).
- **[Wellman2006]** Wellman, M. P. (2006). Methods for Empirical Game-Theoretic Analysis (Extended Abstract). In Proceedings of AAAI-06, pp. 1552–1555 — VERIFIED (https://www.aaai.org/Papers/AAAI/2006/AAAI06-248.pdf).
- **[Wellman2025]** Wellman, M. P., Tuyls, K., Greenwald, A. (2025). Empirical Game Theoretic Analysis: A Survey. Journal of Artificial Intelligence Research, 82, 1017–1076. DOI 10.1613/jair.1.16146 — VERIFIED (Crossref).
- **[Savage1971]** Savage, L. J. (1971). Elicitation of Personal Probabilities and Expectations. Journal of the American Statistical Association, 66(336), 783–801. DOI 10.1080/01621459.1971.10482346 — VERIFIED (Crossref).
- **[Gneiting2007]** Gneiting, T., Raftery, A. E. (2007). Strictly Proper Scoring Rules, Prediction, and Estimation. Journal of the American Statistical Association, 102(477), 359–378. DOI 10.1198/016214506000001437 — VERIFIED (Crossref).
- **[Lambert2008]** Lambert, N. S., Pennock, D. M., Shoham, Y. (2008). Eliciting properties of probability distributions. In Proceedings of the 9th ACM Conference on Electronic Commerce (EC '08), pp. 129–138. DOI 10.1145/1386790.1386813 — VERIFIED (Crossref).
- **[Gneiting2011]** Gneiting, T. (2011). Making and Evaluating Point Forecasts. Journal of the American Statistical Association, 106(494), 746–762. DOI 10.1198/jasa.2011.r10138. arXiv:0912.0902 — VERIFIED (Crossref; arXiv version read for the section on the mode).
- **[Heinrich2014]** Heinrich, C. (2014). The mode functional is not elicitable. Biometrika, 101(1), 245–251. DOI 10.1093/biomet/ast048 — VERIFIED (Crossref).

### 5.7 Contests and risk-taking
- **[Lazear1981]** Lazear, E. P., Rosen, S. (1981). Rank-Order Tournaments as Optimum Labor Contracts. Journal of Political Economy, 89(5), 841–864. DOI 10.1086/261010 — VERIFIED (Crossref).
- **[Brown1996]** Brown, K. C., Harlow, W. V., Starks, L. T. (1996). Of Tournaments and Temptations: An Analysis of Managerial Incentives in the Mutual Fund Industry. Journal of Finance, 51(1), 85–110. DOI 10.1111/j.1540-6261.1996.tb05203.x — VERIFIED (Crossref).
- **[Chevalier1997]** Chevalier, J., Ellison, G. (1997). Risk Taking by Mutual Funds as a Response to Incentives. Journal of Political Economy, 105(6), 1167–1200. DOI 10.1086/516389 — VERIFIED (Crossref).
- **[Dekel1999]** Dekel, E., Scotchmer, S. (1999). On the Evolution of Attitudes towards Risk in Winner-Take-All Games. Journal of Economic Theory, 87(1), 125–143. DOI 10.1006/jeth.1999.2537 — VERIFIED (Crossref); abstract not opened.
- **[Hvide2002]** Hvide, H. K. (2002). Tournament Rewards and Risk Taking. Journal of Labor Economics, 20(4), 877–898. DOI 10.1086/342041 — VERIFIED (Crossref).
- **[Cabral2003]** Cabral, L. M. B. (2003). R&D Competition When Firms Choose Variance. Journal of Economics & Management Strategy, 12(1), 139–150. DOI 10.1111/j.1430-9134.2003.00139.x — VERIFIED (Crossref).
- **[Taylor2003]** Taylor, J. (2003). Risk-taking behavior in mutual fund tournaments. Journal of Economic Behavior & Organization, 50(3), 373–383. DOI 10.1016/S0167-2681(02)00028-8 — VERIFIED (Crossref); abstract not opened.
- **[Gaba2004]** Gaba, A., Tsetlin, I., Winkler, R. L. (2004). Modifying Variability and Correlations in Winner-Take-All Contests. Operations Research, 52(3), 384–395. DOI 10.1287/opre.1030.0098 — VERIFIED (Crossref).
- **[Tsetlin2004]** Tsetlin, I., Gaba, A., Winkler, R. L. (2004). Strategic Choice of Variability in Multiround Contests and Contests with Handicaps. Journal of Risk and Uncertainty, 29(2), 143–158. DOI 10.1023/B:RISK.0000038941.44379.82 — VERIFIED (Crossref); abstract not opened.
- **[Anderson2007]** Anderson, A., Cabral, L. M. B. (2007). Go for broke or play it safe? Dynamic competition with choice of variance. RAND Journal of Economics, 38(3), 593–609. DOI 10.1111/j.0741-6261.2007.00102.x — VERIFIED (Crossref).
- **[Genakos2012]** Genakos, C., Pagliero, M. (2012). Interim Rank, Risk Taking, and Performance in Dynamic Tournaments. Journal of Political Economy, 120(4), 782–813. DOI 10.1086/668502 — VERIFIED (Crossref).
- **[Seel2013]** Seel, C., Strack, P. (2013). Gambling in contests. Journal of Economic Theory, 148(5), 2033–2048. DOI 10.1016/j.jet.2013.07.005 — VERIFIED (Crossref); summary from a machine-generated abstract only.
- **[Bronars1987]** Bronars, S. (1987). Risk taking behavior in tournaments. Working paper, University of California, Santa Barbara — UNVERIFIED: unpublished; no record in Crossref or OpenAlex; details as commonly cited, not confirmed.

---

## Appendix A. Access routes

- Read by direct download: all AMIGO PDFs; the older rule sheet; wizardcards.com forum pages; W.A.I.T. regulations; Pagat pages; the 2011 championship sheet; the IPSJ 2014 PDF; arXiv PDFs; AAAI, IJCAI and NeurIPS papers; the Nijssen thesis; the Memorial University handout; the 2016 blog post (old address gives 404, new address found); GitHub READMEs via raw.githubusercontent.com; one public repository cloned to read the TU Berlin draft (files read, nothing executed).
- Read through a web-fetch service, some as stored copies: the U.S. Games rulebook and FAQ PDFs and product page (the file names in Wikipedia's reference list now return 404; the current names come from the product page), U.S. Games HTML pages, AMIGO blog posts, Ken Fisher's blog, Wikipedia, Board Game Arena, PelhamToday, repository records of theses.
- Bibliographic records: Crossref REST API, OpenAlex API, arXiv API, Semantic Scholar API.
- Could not be opened, and so not used: DBLP (bot check); IEEE Xplore article pages; JSTOR; ScienceDirect; SpringerLink; ResearchGate; Internet Archive; the notllocal.com article; ifaamas.org; the JISEM article PDF; the IPSJ record page (HTTP 502); GitHub web pages and per-repository API.

---

## Addendum, 14 December 2026: prior work the first pass missed

A plain web search on 14 December 2026 found four items that the searches of Section 2.6 had not. None solves Wizard or Oh Hell, and none treats hidden hands with three or more players. Two of them contradict the wording of Section 4 as far as Oh Hell is concerned, so the paper's Section 3 was corrected. The first pass could not query DBLP or Google Scholar; that these items turned up within minutes says the review was less complete than its search log suggests, and more may be missing.

- **[Littman2006]** Littman, M. L., Ravi, N., Talwar, A., Zinkevich, M. (2006). An Efficient Optimal-Equilibrium Algorithm for Two-player Game Trees. UAI 2006. arXiv:1206.6855 (https://arxiv.org/abs/1206.6855); also DIMACS TR 2006-14. VERIFIED (arXiv PDF read through a fetch service; venue from the DBLP record conf/uai/LittmanRTZ06). The experiments use an open-handed Oh Hell with bidding, the last-bidder restriction and a score of 10 plus the contract for a made contract: two players, four and five cards each, random deals. The paper computes subgame-perfect equilibria of each complete-information tree and reports more than one equilibrium in 30% of the four-card and 52% of the five-card deals. It says closed hands would need information sets and are outside its algorithm. This is an equilibrium computation for a relative of Oh Hell, and it reports the multiplicity that the paper's Section 4.5 is about.
- **[Waitman2025]** Waitman, K. (2025). Whist Whiz: Computing Optimal Strategy Gameplay for Contract Whist Variants. Senior thesis, Computer Science, Princeton University (advisers A. W. Appel and G. Kol), dated 10 April 2025. https://theses-dissertations.princeton.edu/handle/88435/dsp01n296x259m. Record VERIFIED; only the abstract was read, the file is marked restricted. Optimal strategies for a two-player zero-sum variant of Contract Whist (the British name of Oh Hell) called Mercer Whist, by the sequence form and a linear program. The abstract gives no deck or hand sizes and no game values.
- **[Neustifter2016]** Neustifter, R. (2016). Wie man bei Wizard und anderen Kartenspielen gewinnen kann. Wahrscheinlichkeitstheoretische Betrachtungen zu ausgewählten Kartenspielen. Diploma thesis (Mag. rer. nat.), University of Vienna. https://utheses-gateway.univie.ac.at/api/document/get/file/38201. VERIFIED (title page and chapter 4 read through a fetch service; about half of the file was rendered). Section 4.2 tabulates, for three players and a fixed trump suit, the chance that selected cards win the first-round trick in each seat, and the chance that a Wizard is dealt. It gives no bidding rule, no game theory, does not treat the dealer's trump choice, and says no guide to a sure win can be given. Its values for suited cards in the first two seats and for trump cards equal this project's exact values to the printed digit. Its third-seat values for a side-suit 8 and Ace (2.72% and 7.26%) are lower than the exact ones (7.44% and 16.70%): they are reproduced exactly by leaving out the deals in which the second player holds a plain card of a third suit (`theory/neustifter_check.py`). (my check)
- **[PANES2026]** "PANES: Policy-guided Asymmetric Nash Equilibrium Search", a 2026 preprint and code base, https://github.com/Jotunn9025/Trick-Taking-Card-Games. UNVERIFIED as a publication: no author names, arXiv number or venue on the page, and the manuscript was not read. Neural fictitious self-play with information-set tree search for four-player Judgement (Oh Hell with the hook rule and a plus or minus one score). The page reports no equilibrium certificate and no exploitability figure and calls the game largely uncharted. Not cited in the paper.
- Also seen: a 2022 exercise sheet of the algorithmic game theory course at the University of Düsseldorf (J. Rothe) uses two-player "Wizard variants" with three or four cards as toy games. Not cited.

Consequence for Section 4 above. "Nobody has published ... an equilibrium computation for a reduced Wizard" still stands as far as these searches reach. For Oh Hell the statement is now narrower: equilibria have been computed for two-player relatives (open-handed in [Littman2006], zero-sum in [Waitman2025]); no computation, best response or exploitability figure was found for an exact-bid game with hidden hands and three or more players.

## Second pass, 14 December 2026

A wider search by a second literature agent is in `ext/lit2/REPORT.md`, with its search logs. It supersedes this report where they differ. What changed:

- The negative claim above survives as "none found". arXiv, OpenAlex, Semantic Scholar, Crossref and DBLP were queried this time; Google Scholar still was not, and the publisher's forum was read only through the threads a web search returned.
- The rule that a single doubtful trick should be bid above 3/7 has been on the English Wikipedia page of the game since March 2012. The paper no longer presents it as new.
- That equilibria of games with three or more players differ in value is established (Luckhardt and Irani, 1986; Sturtevant, 2003; Szafron et al., 2013). The paper now cites this and claims only its Wizard examples.
- [PANES2026] is no longer unverified: it has a Zenodo record with five authors (Lalwani et al., doi:10.5281/zenodo.23610371) and is cited in the paper.
- Two more theses were found and cited: Snelleman (2020) and Arnaus Comellas (2023).


## Third pass, 14 December 2026: Taylor (2021), and Snelleman (2020) restated

An audit of the public repository found prior work that both earlier passes missed, and a misdescription. This note
supersedes Section 4 and the two notes above where they differ.

- **[Taylor2021]** Taylor, P. (2021). Analysis of one-card Oh Hell! Notes and Python code (`one_card_analysis.py`),
  GitHub repository pjt33/oh_hell_analysis, commits of February 24 and 25, 2021.
  https://github.com/pjt33/oh_hell_analysis. VERIFIED (repository and commit history read on December 14, 2026).
  Rules of the Board Game Arena implementation, a 52-card deck, three to seven players and "positive" scoring, under
  which a bid of one pays when the trick is more than half likely. For every sequence of earlier bids it tabulates the
  lowest trump on which each seat should bid one, conditioning on what the earlier bids reveal; the dealer is bound by
  the rule that the bids may not sum to the number of tricks. It assumes that players do not bluff, which costs
  nothing in a one-card round, where no bid changes another player's score. It is therefore an equilibrium of the
  one-card round of Oh Hell with hidden hands and three or more players, computed by the same seat-by-seat recursion
  as the paper's Section 5.
- Consequences. The statements above that nobody has published "an exploitability or best-response measurement for a
  Wizard or Oh Hell strategy", and that none of the items found "treats hidden hands with three or more players", are
  wrong for Oh Hell. The first-bidder thresholds on Wikipedia (2012) are also a best response for the first seat of
  Wizard's round 1. The claim that survives is narrower: no earlier equilibrium computation for Wizard was found.
  The paper's Section 3 now says only that, credits Taylor (2021), and names what Section 5 adds: Wizards and Jesters
  and the dealer's trump choice after a Wizard turn-up.
- **[Snelleman2020]** was summarized, here and in the paper, as reporting results against rule-based and random
  players only. The thesis also reports four matches of its Monte Carlo player against three human players (its
  Section 5.7). That player samples the unseen cards and plays the deals out, which makes it a precursor of the paper's
  search players of Section 7; its Monte Carlo bidding engine bids the rounded average trick count over sampled deals.
  The paper now says so.
