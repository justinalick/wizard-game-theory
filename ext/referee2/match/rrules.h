/* rrules.h -- referee's own Wizard rules engine, written from shared/RULES.md only
 * (before reading ext/matchgame/mg.c or bf_check.py).
 *
 * Deck (compile time): RS suits x RR ranks, RW Wizards, RJ Jesters.
 * Card ids are deliberately laid out differently from shared/wizard.h:
 *     0 .. RJ-1                      Jesters
 *     RJ .. RJ+RW-1                  Wizards
 *     RJ+RW + rank*RS + suit         suited card, rank 0 = lowest
 *
 * RULES.md lines implemented here:
 *   Led suit = suit of the first card of the trick that is not a Jester, provided that card is
 *     a suited card. If the first non-Jester card is a Wizard there is no led suit for that trick.
 *   If a led suit exists and you hold a card of it you must play a card of that suit, or a Wizard,
 *     or a Jester. If you hold no card of the led suit you may play anything.
 *   The FIRST Wizard played wins the trick. Otherwise the highest trump. Otherwise the highest card
 *     of the led suit. If only Jesters were played, the FIRST Jester wins.
 *   Round score: exact bid -> 20 + 10*tricks; otherwise -10*|tricks - bid|.
 */
#ifndef RRULES_H
#define RRULES_H
#ifndef RS
#error "define RS RR RW RJ"
#endif
#define RNC (RS*RR+RW+RJ)
enum { R_JESTER = 0, R_WIZARD = 1, R_SUITED = 2 };
#define R_NOTRUMP (-1)
/* led-suit status of a trick in progress */
#define R_LED_OPEN  (-1)   /* nothing but Jesters so far (or nothing at all) */
#define R_LED_VOID  (-2)   /* first non-Jester card was a Wizard: no led suit in this trick */

static inline int r_kind(int c){ if (c < RJ) return R_JESTER; if (c < RJ+RW) return R_WIZARD; return R_SUITED; }
static inline int r_suit(int c){ return (c - RJ - RW) % RS; }   /* only for suited cards */
static inline int r_rank(int c){ return (c - RJ - RW) / RS; }   /* only for suited cards */
static inline int r_make(int suit, int rank){ return RJ + RW + rank*RS + suit; }

/* led status after card c is added to a trick whose status was `led` */
static inline int r_led_after(int led, int c){
    if (led != R_LED_OPEN) return led;            /* already decided by an earlier card */
    switch (r_kind(c)){
        case R_JESTER: return R_LED_OPEN;
        case R_WIZARD: return R_LED_VOID;
        default:       return r_suit(c);
    }
}
/* bitmask of the cards of `hand` (bit c = card c) that may be played */
static inline unsigned r_legal(unsigned hand, int led){
    if (led < 0) return hand;                     /* no led suit (yet, or at all) */
    unsigned follow = 0, special = 0;
    for (int c = 0; c < RNC; c++) if (hand >> c & 1u){
        if (r_kind(c) != R_SUITED) special |= 1u << c;
        else if (r_suit(c) == led) follow |= 1u << c;
    }
    if (!follow) return hand;                     /* holds no card of the led suit: anything */
    return follow | special;
}
/* position (0 = leader) of the winner of a complete trick of n cards */
static inline int r_winner(const int *cards, int n, int trump){
    int i, best;
    for (i = 0; i < n; i++) if (r_kind(cards[i]) == R_WIZARD) return i;      /* first Wizard */
    if (trump != R_NOTRUMP){                                                  /* highest trump */
        best = -1;
        for (i = 0; i < n; i++) if (r_kind(cards[i]) == R_SUITED && r_suit(cards[i]) == trump)
            if (best < 0 || r_rank(cards[i]) > r_rank(cards[best])) best = i;
        if (best >= 0) return best;
    }
    int led = R_LED_OPEN;
    for (i = 0; i < n; i++) led = r_led_after(led, cards[i]);
    if (led >= 0){                                                            /* highest of led suit */
        best = -1;
        for (i = 0; i < n; i++) if (r_kind(cards[i]) == R_SUITED && r_suit(cards[i]) == led)
            if (best < 0 || r_rank(cards[i]) > r_rank(cards[best])) best = i;
        return best;
    }
    return 0;                                                                 /* only Jesters: the first */
}
static inline int r_score(int bid, int tricks){
    if (bid == tricks) return 20 + 10*tricks;
    return -10 * (bid > tricks ? bid - tricks : tricks - bid);
}
#endif
