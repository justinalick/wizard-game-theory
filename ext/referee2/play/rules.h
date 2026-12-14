/* rules.h -- referee2's own rules engine for Wizard, written from shared/RULES.md.
 * Deck parameters are set at run time. Card ids: suited card = suit*nr + rank (rank 0 lowest),
 * then the Wizards, then the Jesters.
 *
 * RULES.md, the three statements implemented here:
 *   Led suit: suit of the first card of the trick that is not a Jester, provided that card is suited.
 *             If the first non-Jester card is a Wizard there is no led suit for that trick.
 *   Follow:   if a led suit exists and you hold a card of it you must play a card of that suit, or a
 *             Wizard, or a Jester. If you hold no card of the led suit you may play anything.
 *   Winner:   the FIRST Wizard played wins. Otherwise the highest trump. Otherwise the highest card
 *             of the led suit. If only Jesters were played, the FIRST Jester wins.
 */
#ifndef REF2_RULES_H
#define REF2_RULES_H
#include <stdlib.h>

typedef struct { int ns, nr, nw, nj, nsuited, nc; } Deck;
static Deck DK;

static void deck_init(int ns, int nr, int nw, int nj)
{
    DK.ns = ns; DK.nr = nr; DK.nw = nw; DK.nj = nj;
    DK.nsuited = ns * nr; DK.nc = ns * nr + nw + nj;
}
static int c_iswiz(int c) { return c >= DK.nsuited && c < DK.nsuited + DK.nw; }
static int c_isjes(int c) { return c >= DK.nsuited + DK.nw; }
static int c_suit(int c)  { return c < DK.nsuited ? c / DK.nr : -1; }   /* -1: Wizard or Jester */
static int c_rank(int c)  { return c < DK.nsuited ? c % DK.nr : -1; }

/* Led suit given the cards pl[0..n-1] played so far to the trick, or -1 if there is none
 * (nothing played, only Jesters so far, or a Wizard was the first non-Jester card). */
static int led_suit(const int *pl, int n)
{
    for (int k = 0; k < n; k++) {
        if (c_isjes(pl[k])) continue;
        if (c_iswiz(pl[k])) return -1;
        return c_suit(pl[k]);
    }
    return -1;
}

/* May card c be played from the hand h[0..m-1] after pl[0..n-1]? */
static int is_legal(const int *h, int m, int c, const int *pl, int n)
{
    int ls = led_suit(pl, n);
    if (ls < 0) return 1;                       /* nothing to follow */
    if (c_iswiz(c) || c_isjes(c)) return 1;     /* always legal */
    if (c_suit(c) == ls) return 1;              /* follows suit */
    for (int k = 0; k < m; k++)
        if (c_suit(h[k]) == ls) return 0;       /* holds the led suit, must follow */
    return 1;                                   /* void in the led suit */
}

/* Position in play order (0 = leader) of the winner of the trick pl[0..n-1]. trump = suit or -1. */
static int trick_winner(const int *pl, int n, int trump)
{
    int best = -1;
    for (int k = 0; k < n; k++)
        if (c_iswiz(pl[k])) return k;                                   /* first Wizard */
    if (trump >= 0)
        for (int k = 0; k < n; k++)
            if (c_suit(pl[k]) == trump && (best < 0 || c_rank(pl[k]) > c_rank(pl[best]))) best = k;
    if (best >= 0) return best;                                         /* highest trump */
    int ls = led_suit(pl, n);
    if (ls < 0) return 0;                                               /* only Jesters: the first */
    for (int k = 0; k < n; k++)
        if (c_suit(pl[k]) == ls && (best < 0 || c_rank(pl[k]) > c_rank(pl[best]))) best = k;
    return best;                                                        /* highest of the led suit */
}

static int round_score(int bid, int tricks)
{
    return bid == tricks ? 20 + 10 * tricks : -10 * abs(tricks - bid);
}
#endif
