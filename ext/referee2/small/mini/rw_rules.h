/* rw_rules.h -- referee's own rule code for Wizard, written from shared/RULES.md only.
 * It does NOT include shared/wizard.h; rules_test.c compares the two.
 *
 * Cards are handled by TYPE: suited type = suit*RW_NR + rank (rank 0 lowest), RW_TW = any Wizard, RW_TJ = any Jester.
 * (Identical cards are interchangeable in every rule, so types are enough for play.)
 *
 * RULES.md, quoted:
 *   Led suit = suit of the first card of the trick that is not a Jester, provided that card is a suited card.
 *   If the first non-Jester card is a Wizard there is no led suit for that trick (everyone may play anything).
 *   If a led suit exists and you hold a card of it you must play a card of that suit, or a Wizard, or a Jester
 *   (Wizards and Jesters are always legal). If you hold no card of the led suit you may play anything.
 *   Winner: The FIRST Wizard played wins the trick. Otherwise the highest trump. Otherwise the highest card of the
 *   led suit. If only Jesters were played, the FIRST Jester wins.
 *   Scoring: exact bid -> 20 + 10*tricks taken; otherwise -10 * |tricks - bid|.
 */
#ifndef RW_RULES_H
#define RW_RULES_H
#ifndef RW_NS
#error define RW_NS RW_NR RW_NW RW_NJ
#endif
#define RW_NSU (RW_NS*RW_NR)
#define RW_NC (RW_NSU+RW_NW+RW_NJ)
#define RW_TW RW_NSU
#define RW_TJ (RW_NSU+1)
#define RW_NT (RW_NSU+2)
#define RW_NOLED (-1)   /* nothing played yet that fixes a suit (empty trick or Jesters only) */
#define RW_FREE (-2)    /* the first non-Jester card was a Wizard: nobody has to follow */

static inline int rw_is_suited(int t){ return t<RW_NSU; }
static inline int rw_suit(int t){ return t/RW_NR; }
static inline int rw_rank(int t){ return t%RW_NR; }

/* suit that must be followed after the cards c[0..n) of the current trick */
static inline int rw_led(const int *c,int n){
    for(int i=0;i<n;i++){
        if(c[i]==RW_TJ) continue;          /* Jesters do not fix the suit */
        if(c[i]==RW_TW) return RW_FREE;    /* first non-Jester is a Wizard */
        return rw_suit(c[i]);
    }
    return RW_NOLED;
}
/* may a card of type t be played from the hand h[0..nh) when the led state is `led`? */
static inline int rw_may_play(int t,const int *h,int nh,int led){
    if(led<0) return 1;                                   /* no suit to follow */
    if(t==RW_TW||t==RW_TJ) return 1;                      /* always legal */
    if(rw_suit(t)==led) return 1;                         /* follows suit */
    for(int i=0;i<nh;i++) if(rw_is_suited(h[i])&&rw_suit(h[i])==led) return 0;   /* holds the led suit: must follow */
    return 1;                                             /* void in the led suit */
}
/* position (0 = first card) of the winner of the complete trick c[0..n); trump = suit or -1 */
static inline int rw_winner(const int *c,int n,int trump){
    for(int i=0;i<n;i++) if(c[i]==RW_TW) return i;        /* the FIRST Wizard */
    int best=-1,br=-1;
    if(trump>=0) for(int i=0;i<n;i++) if(rw_is_suited(c[i])&&rw_suit(c[i])==trump&&rw_rank(c[i])>br){ br=rw_rank(c[i]); best=i; }
    if(best>=0) return best;                              /* the highest trump */
    int led=rw_led(c,n);
    if(led<0) return 0;                                   /* only Jesters: the FIRST Jester */
    for(int i=0;i<n;i++) if(rw_is_suited(c[i])&&rw_suit(c[i])==led&&rw_rank(c[i])>br){ br=rw_rank(c[i]); best=i; }
    return best;                                          /* the highest card of the led suit */
}
static inline int rw_score(int bid,int tricks){ if(bid==tricks) return 20+10*tricks; int d=bid-tricks; return -10*(d<0?-d:d); }
#endif
