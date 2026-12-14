/* hook_default.c -- default score-state-aware bidder hook: ignores the score, returns H1's bid. */
#include "hook.h"
int wiz_hook_bid(const WizHookCtx *ctx){ return ctx->h1_bid; }
