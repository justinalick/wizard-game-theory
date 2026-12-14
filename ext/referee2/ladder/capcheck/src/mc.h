/* mc.h -- determinized Monte Carlo player ("MC"): samples worlds consistent with the public
 * information, finishes the round with H1 for every seat, picks the action with the best mean own score. */
#ifndef MC_H
#define MC_H
#include "h1.h"

#ifndef MAXKB
#define MAXKB 4096
#endif
/* REFEREE INSTRUMENTATION (passive: reads only, no random numbers drawn, no decision changed).
 * Statistics of the bid-informed pool, separately for bid decisions (class 0) and card decisions (class 1). */
static long rf_calls[2]; static double rf_ess[2], rf_frac[2], rf_dist[2], rf_P[2], rf_K[2]; static long rf_hist[2][5];
static void rf_report(void){
    static const char *nm[2]={"bid ","card"};
    for (int c=0;c<2;c++) if (rf_calls[c])
        fprintf(stderr,"REFSTAT %s decisions with bid-informed pool: %ld; pool %.0f; kept %.0f; mean effective pool size %.1f (%.3f of the pool); "
                "mean distinct deals among the kept %.1f; share of decisions with effective size < kept/4, < kept/2, < kept, < 2 kept, >= 2 kept: %.3f %.3f %.3f %.3f %.3f\n",
                nm[c],rf_calls[c],rf_P[c]/rf_calls[c],rf_K[c]/rf_calls[c],rf_ess[c]/rf_calls[c],rf_frac[c]/rf_calls[c],rf_dist[c]/rf_calls[c],
                (double)rf_hist[c][0]/rf_calls[c],(double)rf_hist[c][1]/rf_calls[c],(double)rf_hist[c][2]/rf_calls[c],(double)rf_hist[c][3]/rf_calls[c],(double)rf_hist[c][4]/rf_calls[c]);
}
typedef struct { int K, Kbid; double z; int pool; } MCParams;   /* pool>0: bid-informed sampling with pool*K candidate worlds */

static long g_mc_worlds=0, g_mc_constrained=0, g_mc_rejfail=0, g_mc_ignored=0;
/* test instrumentation only (set by `wizsim test`): true state, to verify that sampled worlds are
 * statistically independent of the hidden cards. Never read by any decision. */
static const State *g_leak_true=NULL; static double g_leak_overlap=0, g_leak_expect=0, g_leak_full=0; static long g_leak_n=0;

/* Deal the unseen cards uniformly at random to the other seats (their public hand sizes), respecting
 * known voids.  Exact (rejection sampling) for up to 16 attempts, then a sequential constrained deal mixed by swaps. */
static void sample_world(const Pub *p,int seat,wiz_set hand,Rng *rng,State *out){
    const int n=p->n;
    out->p=*p; out->hand[seat]=hand;
    const wiz_set U=ALLMASK & ~(p->gone|hand);
    int cards[NCARD], N=0, M=0, anyv=0; wiz_set VM[MAXN];
    for (wiz_set u=U;u;u&=u-1) cards[N++]=lowbit(u);
    for (int j=0;j<n;j++){
        VM[j]=0; if (j==seat) continue;
        M+=p->hs[j];
        for (int s=0;s<4;s++) if (p->voidm[j]>>s&1) VM[j]|=SUITMASK(s);
        if ((VM[j]&U) && p->hs[j]>0) anyv=1;
    }
    g_mc_worlds++; if (anyv) g_mc_constrained++;
    int ok=0;
    for (int att=0;att<(anyv?16:1) && !ok;att++){
        for (int i=0;i<M;i++){ int k=i+(int)rng_below(rng,(uint32_t)(N-i)); int t=cards[i]; cards[i]=cards[k]; cards[k]=t; }
        int idx=0; ok=1;
        for (int j=0;j<n;j++){ if (j==seat) continue;
            wiz_set h=0; for (int t=0;t<p->hs[j];t++) h|=BIT(cards[idx++]);
            out->hand[j]=h; if (h&VM[j]) ok=0; }
    }
    if (!ok){
        g_mc_rejfail++;
        /* sequential constrained deal, most constrained seat first; a few random restarts */
        for (int att=0;att<8 && !ok;att++){
            int order[MAXN], no=0; wiz_set rem=U, hh[MAXN];
            for (int j=0;j<n;j++) if (j!=seat) order[no++]=j;
            for (int a=0;a<no;a++) for (int b=a+1;b<no;b++){
                int sa=popc(U&~VM[order[a]])-p->hs[order[a]], sb=popc(U&~VM[order[b]])-p->hs[order[b]];
                if (sb<sa || (sb==sa && (rng_next(rng)&1))){ int t=order[a]; order[a]=order[b]; order[b]=t; } }
            ok=1;
            for (int a=0;a<no && ok;a++){
                int j=order[a], lst[NCARD], m=0;
                for (wiz_set x=rem&~VM[j];x;x&=x-1) lst[m++]=lowbit(x);
                if (m<p->hs[j]){ ok=0; break; }
                wiz_set h=0;
                for (int i=0;i<p->hs[j];i++){ int k=i+(int)rng_below(rng,(uint32_t)(m-i)); int t=lst[i]; lst[i]=lst[k]; lst[k]=t; h|=BIT(lst[i]); }
                hh[j]=h; rem&=~h;
            }
            if (ok) for (int j=0;j<n;j++) if (j!=seat) out->hand[j]=hh[j];
        }
        if (!ok) g_mc_ignored++;      /* keeps the last unconstrained deal */
        else {
            /* the sequential deal is not exactly uniform: mix with random pair swaps that keep the constraints
             * (symmetric proposal, so the uniform distribution over consistent deals is stationary) */
            int8_t own[NCARD];
            for (int i=0;i<N;i++){ own[i]=-1; for (int j=0;j<n;j++) if (j!=seat && (out->hand[j]>>cards[i]&1)) own[i]=(int8_t)j; }
            for (int it=0;it<6*N;it++){
                int a=(int)rng_below(rng,(uint32_t)N), b=(int)rng_below(rng,(uint32_t)N);
                int oa=own[a], ob=own[b]; if (oa==ob) continue;
                if (ob>=0 && (VM[ob]>>cards[a]&1)) continue;
                if (oa>=0 && (VM[oa]>>cards[b]&1)) continue;
                own[a]=(int8_t)ob; own[b]=(int8_t)oa;
            }
            for (int j=0;j<n;j++) if (j!=seat) out->hand[j]=0;
            for (int i=0;i<N;i++) if (own[i]>=0) out->hand[own[i]]|=BIT(cards[i]);
        }
    }
    if (g_leak_true && !anyv){
        for (int j=0;j<n;j++) if (j!=seat && p->hs[j]>0){
            g_leak_overlap+=popc(out->hand[j]&g_leak_true->hand[j]);
            g_leak_expect+=(double)p->hs[j]*p->hs[j]/N; g_leak_full+=p->hs[j]; g_leak_n++; }
    }
}

/* Bid-informed sampling (player "MCI"): draw pool*K uniform worlds, weight each by how well every other
 * seat's actual bid fits the hand it would have held at the bidding (Gaussian in bid - H1 expected tricks,
 * sd INF_TAU), and resample K worlds in proportion to the weights (systematic resampling). */
#define INF_TAU 0.6
static State g_pool[MAXKB];
static void sample_worlds(const MCParams *mp,const Tables *T,const Pub *p,int seat,wiz_set hand,Rng *rng,int K,State *out){
    int nb=0; for (int j=0;j<p->n;j++) if (j!=seat && p->bid[j]>=0) nb++;
    int P=mp->pool*K; if (P>MAXKB) P=MAXKB;
    if (mp->pool<=0 || nb==0 || P<=K){ for (int k=0;k<K;k++) sample_world(p,seat,hand,rng,&out[k]); return; }
    static double wgt[MAXKB]; double tot=0; const int r=p->r;
    for (int k=0;k<P;k++){
        sample_world(p,seat,hand,rng,&g_pool[k]);
        double lw=0;
        for (int j=0;j<p->n;j++){
            if (j==seat || p->bid[j]<0) continue;
            float pr[MAXR]; double m=h1_card_probs(T,p,j,g_pool[k].hand[j]|p->pl[j],pr,NULL);
            if (j>0){ double m2=m+T->dshift[r][j][dbucket(p,j)]; if (m2<0.25*m) m2=0.25*m; if (m2>r) m2=r; m=m2; }
            double d=p->bid[j]-m; lw-=d*d;
        }
        wgt[k]=exp(lw/(2.0*INF_TAU*INF_TAU)); tot+=wgt[k];
    }
    if (!(tot>1e-300)){ for (int k=0;k<K;k++) out[k]=g_pool[k]; return; }
    double step=tot/K, u=step*((rng_next(rng)>>11)*(1.0/9007199254740992.0)), cum=wgt[0]; int i=0;
    int rf_last=-1, rf_d=0;                                                        /* referee: distinct deals kept */
    for (int k=0;k<K;k++){ double t=u+k*step; while (cum<t && i<P-1) cum+=wgt[++i]; out[k]=g_pool[i]; if (i!=rf_last){ rf_d++; rf_last=i; } }
    { double s2=0; for (int k=0;k<P;k++) s2+=wgt[k]*wgt[k];                          /* referee: effective pool size */
      const double ess=tot*tot/s2; const int c=(K==mp->Kbid && K!=mp->K)?0:1;
      rf_calls[c]++; rf_ess[c]+=ess; rf_frac[c]+=ess/P; rf_dist[c]+=rf_d; rf_P[c]+=P; rf_K[c]+=K;
      rf_hist[c][ess<K/4.0?0:ess<K/2.0?1:ess<K?2:ess<2.0*K?3:4]++; }
}

static inline int rollout(const Tables *T,State *s,int me){
    Pub *p=&s->p; const int r=p->r;
    while (p->tricks_done<r){ int seat=p->turn; apply_card(s,h1_play(T,p,seat,s->hand[seat],NULL,NULL)); }
    return wiz_score(p->bid[me],p->won[me]);
}

/* card play: one representative per class of equivalent cards, common random worlds for all candidates */
static int mc_play(const MCParams *mp,const Tables *T,const Pub *p,int seat,wiz_set hand,Rng *rng){
    const wiz_set legal=wiz_legal(hand,p->tk.led);
    if (!(legal&(legal-1))) return lowbit(legal);
    int cand[MAXR], cls[NCARD], nc=0, prev=-1, iw=-1, ij=-1;
    const wiz_set inert=hand|(p->gone&~p->tmask);   /* own cards and cards that are out of play */
    for (wiz_set l=legal;l;l&=l-1){
        int c=lowbit(l);
        if (c>=56){ if (ij<0){ ij=nc; cand[nc++]=c; } cls[c]=ij; continue; }
        if (c>=52){ if (iw<0){ iw=nc; cand[nc++]=c; } cls[c]=iw; continue; }
        if (prev>=0 && CSUIT[prev]==CSUIT[c]){
            wiz_set between=(BIT(c)-1) & ~(BIT(prev+1)-1);
            if (!(between&~inert)){ cls[c]=cls[prev]; prev=c; continue; }   /* same class as the card below */
        }
        cls[c]=nc; cand[nc++]=c; prev=c;
    }
    if (nc==1) return cand[0];
    const int h1c=cls[h1_play(T,p,seat,hand,NULL,NULL)];
    double sum[MAXR], sq[MAXR];   /* sq: sum of squared differences to the H1 candidate (for the z rule) */
    for (int i=0;i<nc;i++) sum[i]=sq[i]=0;
    static State wl[MAXKB]; State s; int K=mp->K; if (K>MAXKB) K=MAXKB;
    sample_worlds(mp,T,p,seat,hand,rng,K,wl);
    for (int k=0;k<K;k++){
        int sc[MAXR];
        for (int i=0;i<nc;i++){ s=wl[k]; apply_card(&s,cand[i]); sc[i]=rollout(T,&s,seat); sum[i]+=sc[i]; }
        for (int i=0;i<nc;i++){ double d=sc[i]-sc[h1c]; sq[i]+=d*d; }
    }
    int best=h1c;
    for (int i=0;i<nc;i++){
        if (i==h1c || sum[i]<=sum[best]+1e-9) continue;
        if (mp->z>0 && K>1){
            double Kd=K, d=(sum[i]-sum[h1c])/Kd, var=(sq[i]/Kd-d*d)/(Kd-1);
            if (d<=mp->z*sqrt(var>0?var:0)) continue;      /* not clearly better than the H1 card */
        }
        best=i;
    }
    return cand[best];
}

/* evaluate bid b in stored worlds: later seats bid with H1, everybody plays H1; returns the sum of own scores.
 * hist (optional) accumulates the own trick count; allsc (optional, K*n) receives every seat's round score. */
static double mc_eval_bid(const Tables *T,const State *W,int K,int seat,int b,double *hist,int16_t *allsc){
    double sum=0; State s;
    for (int k=0;k<K;k++){
        s=W[k]; Pub *p=&s.p; const int n=p->n;
        p->bid[seat]=(int8_t)b;
        for (int j=seat+1;j<n;j++) p->bid[j]=(int8_t)h1_bid(T,p,j,s.hand[j],RULE_EV);
        sum+=rollout(T,&s,seat);
        if (hist) hist[p->won[seat]]+=1.0;
        if (allsc) for (int j=0;j<n;j++) allsc[k*n+j]=(int16_t)wiz_score(p->bid[j],p->won[j]);
    }
    return sum;
}
static State g_worlds[MAXKB];
/* bidding: window around the H1 bid, widened while the best bid sits on its edge (at most +-3) */
static int mc_bid(const MCParams *mp,const Tables *T,const Pub *p,int seat,wiz_set hand,Rng *rng,double *evout){
    const int r=p->r, forbid=forbid_of(p,seat);
    double pk[MAXR+2]; h1_trick_dist(T,p,seat,hand,pk,NULL,NULL);
    const int b0=bid_from_dist(pk,r,RULE_EV,forbid);
    int Kb=mp->Kbid; if (Kb>MAXKB) Kb=MAXKB;
    sample_worlds(mp,T,p,seat,hand,rng,Kb,g_worlds);
    double ev[MAXR+1]; int done[MAXR+1];
    for (int b=0;b<=r;b++){ ev[b]=-1e300; done[b]=0; }
    int lo=b0>0?b0-1:0, hi=b0<r?b0+1:r, best;
    for (;;){
        for (int b=lo;b<=hi;b++) if (!done[b]){ done[b]=1; if (b!=forbid) ev[b]=mc_eval_bid(T,g_worlds,Kb,seat,b,NULL,NULL)/Kb; }
        best=b0; if (ev[best]<-1e299) best=-1;
        for (int b=lo;b<=hi;b++){
            if (ev[b]<-1e299) continue;
            if (best<0 || ev[b]>ev[best]+1e-9 || (ev[b]>ev[best]-1e-9 && abs(b-b0)<abs(best-b0))) best=b;
        }
        if (best==lo && lo>0 && b0-lo<3){ lo--; continue; }
        if (best==hi && hi<r && hi-b0<3){ hi++; continue; }
        /* a forbidden bid at the edge must not stop the search prematurely */
        if (lo>0 && b0-lo<3 && lo==forbid){ lo--; continue; }
        if (hi<r && hi-b0<3 && hi==forbid){ hi++; continue; }
        break;
    }
    if (evout) for (int b=0;b<=r;b++) evout[b]=ev[b];
    return best;
}
#endif
