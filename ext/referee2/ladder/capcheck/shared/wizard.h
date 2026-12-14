/* wizard.h -- reference rules engine for the card game Wizard (Ken Fisher).
 *
 * Deck is parametrized at compile time (defaults = the real 60-card deck):
 *   WIZ_NS suits x WIZ_NR ranks, WIZ_NW Wizards, WIZ_NJ Jesters.   WIZ_NC <= 64.
 * Card ids: suited card = suit*WIZ_NR + rank  (rank 0 = lowest ... WIZ_NR-1 = Ace)
 *           Wizards     = WIZ_NS*WIZ_NR ... +WIZ_NW-1
 *           Jesters     = the last WIZ_NJ ids
 *
 * RULES IMPLEMENTED (US Games Systems rulebook, standard rules):
 *  R1. A trick is won by the FIRST Wizard played. If no Wizard: the highest trump.
 *      If no trump: the highest card of the led suit. If only Jesters were played,
 *      the FIRST Jester wins.
 *  R2. Led suit = suit of the first card of the trick that is not a Jester, provided
 *      that card is a suited card. If the first non-Jester card is a Wizard there is
 *      NO led suit for the rest of the trick (everybody may play anything).
 *  R3. If a led suit exists and the player holds a card of it, the player must play
 *      a card of that suit OR a Wizard OR a Jester (Wizards/Jesters are always legal).
 *      A player with no card of the led suit may play any card (including trump).
 *  R4. Round score: bid == tricks ? 20 + 10*tricks : -10*|bid - tricks|.
 *  R5. Round r deals r cards to each of n players; one more card is turned up:
 *      suited card -> its suit is trump; Jester -> no trump; Wizard -> dealer names
 *      trump after looking at his hand, before bidding. If no card is left
 *      (last round, n*r == WIZ_NC) there is no trump.
 *  R6. Seats are numbered in bidding/playing order: seat 0 = left of dealer (bids
 *      first, leads trick 1), seat n-1 = dealer (bids last). Trick winner leads next.
 */
#ifndef WIZARD_H
#define WIZARD_H
#include <stdint.h>
#ifndef WIZ_NS
#define WIZ_NS 4
#endif
#ifndef WIZ_NR
#define WIZ_NR 13
#endif
#ifndef WIZ_NW
#define WIZ_NW 4
#endif
#ifndef WIZ_NJ
#define WIZ_NJ 4
#endif
#define WIZ_NSUITED (WIZ_NS*WIZ_NR)
#define WIZ_NC (WIZ_NSUITED+WIZ_NW+WIZ_NJ)
#define WIZ_SUIT_W (-2)   /* pseudo-suit of a Wizard */
#define WIZ_SUIT_J (-3)   /* pseudo-suit of a Jester */
#define WIZ_NOTRUMP (-1)
#define WIZ_LED_NONE (-1) /* no non-Jester card played yet */
#define WIZ_LED_FREE (-2) /* first non-Jester card was a Wizard: no suit to follow */
typedef uint64_t wiz_set;  /* bitmask of card ids */

static inline int wiz_is_wizard(int c){ return c >= WIZ_NSUITED && c < WIZ_NSUITED+WIZ_NW; }
static inline int wiz_is_jester(int c){ return c >= WIZ_NSUITED+WIZ_NW; }
static inline int wiz_suit(int c){ return c < WIZ_NSUITED ? c / WIZ_NR : (wiz_is_wizard(c) ? WIZ_SUIT_W : WIZ_SUIT_J); }
static inline int wiz_rank(int c){ return c < WIZ_NSUITED ? c % WIZ_NR : -1; }
static inline wiz_set wiz_suit_mask(int s){ return ((((wiz_set)1) << WIZ_NR) - 1) << (s*WIZ_NR); }
static inline wiz_set wiz_special_mask(void){ return ((((wiz_set)1) << (WIZ_NW+WIZ_NJ)) - 1) << WIZ_NSUITED; }

typedef struct { int n; int led; int cards[8]; } wiz_trick;
static inline void wiz_trick_init(wiz_trick *t){ t->n = 0; t->led = WIZ_LED_NONE; }

/* cards of `hand` that may legally be played given the current led state (R3) */
static inline wiz_set wiz_legal(wiz_set hand, int led){
    if (led >= 0){ wiz_set f = hand & wiz_suit_mask(led); if (f) return f | (hand & wiz_special_mask()); }
    return hand;
}
static inline void wiz_trick_play(wiz_trick *t, int c){
    t->cards[t->n++] = c;
    if (t->led == WIZ_LED_NONE && !wiz_is_jester(c)) t->led = wiz_is_wizard(c) ? WIZ_LED_FREE : wiz_suit(c);
}
/* index (in play order, 0 = leader) of the winner of a complete or partial trick (R1) */
static inline int wiz_trick_winner(const wiz_trick *t, int trump){
    int best = -1, bestkey = -1;
    for (int i = 0; i < t->n; i++){
        int c = t->cards[i];
        if (wiz_is_wizard(c)) return i;
        if (wiz_is_jester(c)) continue;
        int s = wiz_suit(c);
        int cls = (s == trump) ? 2 : (s == t->led ? 1 : 0);
        int key = cls*64 + wiz_rank(c);
        if (key > bestkey){ bestkey = key; best = i; }
    }
    return best < 0 ? 0 : best;
}
static inline int wiz_score(int bid, int tricks){
    return bid == tricks ? 20 + 10*tricks : -10*(bid > tricks ? bid - tricks : tricks - bid);
}
#endif
