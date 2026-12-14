/* hook_example.c -- example of a score-state-aware bidder for wizsim (build: make wizsim_hookdemo).
 *
 * In every round but the last it returns H1's expected-score bid.  In the LAST round it asks the engine
 * for Monte Carlo samples of everybody's round score for each candidate bid (H1-1, H1, H1+1) and picks
 * the bid that maximizes the estimated probability of finishing with the highest total (ties split).
 * It shows how to use WizHookCtx; it is a demonstration, not a tuned player.
 */
#include "hook.h"
#define HK 200
int wiz_hook_bid(const WizHookCtx *c){
    if (c->round_idx != c->nrounds-1) return c->h1_bid;
    static int16_t sc[HK*6];
    int best=c->h1_bid; double bestp=-1.0;
    for (int b=c->h1_bid-1; b<=c->h1_bid+1; b++){
        if (b<0 || b>c->r || b==c->forbidden) continue;
        c->mc_round_scores(c,b,HK,sc);                 /* same worlds for every bid (common random numbers) */
        double pwin=0;
        for (int k=0;k<HK;k++){
            int mine=c->scores[c->seat]+sc[k*c->n+c->seat], better=0, equal=1;
            for (int j=0;j<c->n;j++){ if (j==c->seat) continue;
                int t=c->scores[j]+sc[k*c->n+j]; if (t>mine) better=1; else if (t==mine) equal++; }
            if (!better) pwin+=1.0/equal;
        }
        pwin/=HK;
        if (pwin>bestp+1e-12 || (pwin>bestp-1e-12 && b==c->h1_bid)){ bestp=pwin; best=b; }
    }
    return best;
}
