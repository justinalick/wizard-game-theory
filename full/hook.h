/* hook.h -- pluggable "score-state-aware" bidder for wizsim.
 *
 * A player declared as  HOOK  (H1 card play)  or  HOOK:K  (Monte Carlo card play with K worlds)
 * asks wiz_hook_bid() for every bid.  The default implementation (hook_default.c) returns the
 * H1 expected-score bid, i.e. it reproduces H1.  To test a bidder that maximizes the probability
 * of winning the GAME instead of the expected ROUND score, write your own wiz_hook_bid() and link
 * it instead:      make HOOK=my_hook.c
 *
 * Everything in WizHookCtx is public information plus the player's own hand.
 */
#ifndef WIZ_HOOK_H
#define WIZ_HOOK_H
#include <stdint.h>
typedef struct WizHookCtx {
    int n, r, seat;            /* players, cards per hand, own seat: 0 = left of dealer (bids/leads first) ... n-1 = dealer */
    int round_idx, nrounds;    /* 0-based index of this round within the game, number of rounds in the game */
    uint64_t hand;             /* own hand: bitmask of wizard.h card ids (suit*13+rank, Wizards 52..55, Jesters 56..59) */
    int trump, upcard;         /* trump suit 0..3 or -1 (none); turned-up card id or -1 */
    int bids[6];               /* bids of seats 0..seat-1 (already made); -1 for the others */
    int scores[6];             /* cumulative game scores BEFORE this round, indexed by seat; scores[seat] is your own */
    int forbidden;             /* bid that the active variant rule forbids, or -1 */
    int h1_bid;                /* H1's expected-score-maximizing bid for this hand */
    double h1_mean;            /* H1's expected number of tricks */
    double pk[24];             /* H1's trick distribution P(tricks = k), k = 0..r */
    /* Monte Carlo helpers (K sampled worlds, later bidders bid H1, everybody plays H1):
     *   mc_trick_dist : hist[0..r] <- estimated P(own tricks = k | own bid = bid); returns mean own round score
     *   mc_round_scores: out[k*n + seat] <- round score of every seat in world k (k < K <= 4096), same worlds
     *                    for every bid if called with the same K during one wiz_hook_bid() call            */
    double (*mc_trick_dist)(const struct WizHookCtx *ctx, int bid, int K, double *hist);
    void (*mc_round_scores)(const struct WizHookCtx *ctx, int bid, int K, int16_t *out);
    void *opaque;              /* engine internals; do not touch */
} WizHookCtx;

int wiz_hook_bid(const WizHookCtx *ctx);   /* must return an allowed bid in 0..r */
#endif
