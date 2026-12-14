# Wizard: rule set used by every team member (source: US Games Systems rulebook, standard rules)

Reference implementation: `wizard.h` in this directory (C, header-only, deck size set by -DWIZ_NS/-DWIZ_NR/-DWIZ_NW/-DWIZ_NJ;
validated against an independent Python implementation on 300,000 random tricks). Use it, or validate your own code against it.

Deck      60 cards: 4 suits x 13 ranks (2 low ... Ace high), 4 Wizards, 4 Jesters.
Players   n = 3..6. A game has 60/n rounds (20, 15, 12, 10). Round r deals r cards to each player.
Seats     Numbered in bidding order within a round: seat 1 = left of dealer (bids first, leads the first trick),
          seat n = dealer (bids last). The deal passes to the left each round.
Trump     After the deal the next card is turned up. Suited card: its suit is trump. Jester: no trump.
          Wizard: the dealer names any suit as trump after looking at his own hand and before the bidding.
          Last round (all cards dealt): no trump.
Bidding   Public, sequential, seat 1 first. A bid is an integer 0..r. Standard rules put NO constraint on the sum of bids.
Play      Seat 1 leads the first trick; the winner of a trick leads the next.
          Led suit = suit of the first card of the trick that is not a Jester, provided that card is a suited card.
          If the first non-Jester card is a Wizard there is no led suit for that trick (everyone may play anything).
          If a led suit exists and you hold a card of it you must play a card of that suit, or a Wizard, or a Jester
          (Wizards and Jesters are always legal). If you hold no card of the led suit you may play anything.
Winner    The FIRST Wizard played wins the trick. Otherwise the highest trump. Otherwise the highest card of the led suit.
          If only Jesters were played, the FIRST Jester wins.
Scoring   Per round: exact bid -> 20 + 10*tricks taken; otherwise -10 * |tricks - bid|.
Objective (a) round objective: maximize expected round score (risk-neutral, each player for himself);
          (b) match objective: maximize probability of the highest total after all rounds.
Variants  Optional rulebook rule (the "Canadian rule"): if the last bidder has the (strictly) highest score, he may
          not make the bids sum to the number of tricks, except that he may always bid zero. Other editions
          (AMIGO, "plus/minus one") forbid an even bid total in every deal; AMIGO tournaments apply that only
          to deals with at least two tricks.
          Hidden simultaneous bids also exist. These are variants, not the base game.
