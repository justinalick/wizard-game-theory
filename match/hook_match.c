/* hook_match.c -- match-aware bidder for wizsim (4 players, 15 rounds).
 * In the last L rounds it chooses the bid that maximizes the estimated probability of finishing first:
 *   - K sampled worlds per candidate bid give round-score vectors for all seats (common random numbers);
 *   - the value of a score vector with rounds remaining is P(own final total is the highest) when every
 *     player's remaining total is an independent normal with the mean and variance of heuristic self-play;
 *   - with no round remaining it is the indicator of finishing first (ties split).
 * Earlier rounds, and whenever no candidate beats the expected-score bid by more than EPS, it bids like H1.
 * Parameters (environment): HOOK_L (default 1), HOOK_K (200), HOOK_LO (2), HOOK_HI (3), HOOK_EPS (0.004), HOOK_LOG (file). */
#include "../full/hook.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
static const double MU[15]={17.8,15.8,15.9,16.5,17.4,18.6,19.9,21.1,21.8,23.3,24.8,26.2,28.0,30.3,29.3};
static const double SD[15]={11.6,15.3,17.5,19.3,20.9,22.4,23.9,25.5,27.0,28.4,29.8,31.3,32.6,33.7,36.5};
static int inited=0, L=1, K=200, LO=2, HI=3; static double EPS=0.004; static FILE *lg=NULL;
static void init(void){ const char*s; inited=1;
    if((s=getenv("HOOK_L"))) L=atoi(s); if((s=getenv("HOOK_K"))) K=atoi(s); if((s=getenv("HOOK_LO"))) LO=atoi(s);
    if((s=getenv("HOOK_HI"))) HI=atoi(s); if((s=getenv("HOOK_EPS"))) EPS=atof(s); if((s=getenv("HOOK_LOG"))) lg=fopen(s,"a");
    if(K>4096) K=4096; }
static inline double Phi(double x){ return 0.5*erfc(-x*0.7071067811865476); }
/* P(seat me finishes first | totals tot[], remaining sd S) ; S==0: indicator with ties split */
static double winprob(const int *tot,int n,int me,double S){
    if (S<=0){ int better=0,equal=1; for(int j=0;j<n;j++){ if(j==me) continue; if(tot[j]>tot[me]) better=1; else if(tot[j]==tot[me]) equal++; }
        return better?0.0:1.0/equal; }
    double acc=0, wsum=0;
    for(int i=-20;i<=20;i++){ double z=i*0.25, w=exp(-0.5*z*z), p=1.0;
        for(int j=0;j<n;j++){ if(j==me) continue; p*=Phi((tot[me]-tot[j])/S+z); }
        acc+=w*p; wsum+=w; }
    return acc/wsum; }
int wiz_hook_bid(const WizHookCtx *c){
    if(!inited) init();
    int left=c->nrounds-1-c->round_idx;                 /* rounds after this one */
    if (left>=L || c->n!=4 || c->nrounds!=15) return c->h1_bid;
    double var=0; for(int t=c->round_idx+1;t<c->nrounds;t++) var+=SD[t]*SD[t];
    double S=sqrt(var);
    static int16_t sc[4096*6]; int tot[6];
    int best=c->h1_bid; double bestp=-1, h1p=-1, ev_h1=0, ev_best=0;
    for(int pass=0;pass<2;pass++){                      /* pass 0: the H1 bid, pass 1: the alternatives */
        for(int b=c->h1_bid-LO;b<=c->h1_bid+HI;b++){
            if (b<0||b>c->r||b==c->forbidden) continue;
            if ((pass==0)!=(b==c->h1_bid)) continue;
            c->mc_round_scores(c,b,K,sc);
            double p=0, ev=0;
            for(int k=0;k<K;k++){ for(int j=0;j<c->n;j++) tot[j]=c->scores[j]+sc[k*c->n+j]; p+=winprob(tot,c->n,c->seat,S); ev+=sc[k*c->n+c->seat]; }
            p/=K; ev/=K;
            if (b==c->h1_bid){ h1p=p; bestp=p; ev_h1=ev; ev_best=ev; best=b; }
            else if (p>bestp+ (best==c->h1_bid?EPS:1e-12)){ bestp=p; best=b; ev_best=ev; }
        }
    }
    if (lg){ int mx=-100000; for(int j=0;j<c->n;j++) if(j!=c->seat && c->scores[j]>mx) mx=c->scores[j];
        fprintf(lg,"%d,%d,%d,%d,%d,%d,%.4f,%.4f,%.2f,%.2f\n",c->round_idx+1,c->r,c->seat+1,c->scores[c->seat]-mx,c->h1_bid,best,h1p,bestp,ev_h1,ev_best); }
    return best;
}
