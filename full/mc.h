/* mc.h -- determinized Monte Carlo player ("MC"): samples worlds consistent with the public
 * information, finishes the round with H1 for every seat, picks the action with the best mean own score. */
#ifndef MC_H
#define MC_H
#include "h1.h"

#define MAXKB 4096
typedef struct { int K, Kbid; double z; int pool; int cond; } MCParams;   /* pool>0: bid-informed sampling with pool*K candidate worlds */
/* cond (opt-in, 0 = the published sampler, unchanged): bit 1 (MC_COND_TRUMP) conditions sampled worlds on the
 * trump the dealer named after a Wizard turn-up; bit 2 (MC_COND_EXACT) replaces the approximate fallback deal for
 * known voids by an exact uniform constrained deal.  Player specs MCC, MCIC (both bits), MCIT, MCIV (one bit each). */
#define MC_COND_TRUMP 1
#define MC_COND_EXACT 2

static long g_mc_worlds=0, g_mc_constrained=0, g_mc_rejfail=0, g_mc_ignored=0;
static long g_mc_exact=0, g_mc_tc_calls=0, g_mc_tc_draws=0, g_mc_tc_fail=0;   /* counters of the opt-in sampler (cond) */
/* test instrumentation only (set by `wizsim test`): true state, to verify that sampled worlds are
 * statistically independent of the hidden cards. Never read by any decision. */
static const State *g_leak_true=NULL; static double g_leak_overlap=0, g_leak_expect=0, g_leak_full=0; static long g_leak_n=0;

/* Deal the unseen cards uniformly at random to the other seats (their public hand sizes), respecting
 * known voids.  Exact (rejection sampling) for up to 16 attempts, then a sequential constrained deal mixed by swaps. */
static int sample_exact(const Pub *p,int seat,const wiz_set *VM,wiz_set U,Rng *rng,State *out);
static void sample_world_x(const Pub *p,int seat,wiz_set hand,Rng *rng,State *out,int exact){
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
    if (!ok && exact){          /* opt-in: exact uniform deal among the deals consistent with the known voids */
        g_mc_rejfail++; g_mc_exact++;
        if (sample_exact(p,seat,VM,U,rng,out)) ok=1;
        else { g_mc_ignored++; ok=1; }   /* cannot happen when the public information comes from a real deal */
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
/* the published sampler */
static void sample_world(const Pub *p,int seat,wiz_set hand,Rng *rng,State *out){ sample_world_x(p,seat,hand,rng,out,0); }

/* ---------- opt-in exact constrained deal (cond & MC_COND_EXACT) ----------
 * The unseen cards go to the other seats (public hand sizes) and to the undealt rest of the deck (the "stock",
 * which takes any card).  Cards whose suit no recipient is barred from are interchangeable, so the cards are
 * grouped into classes by the set of recipients allowed to hold them (Wizards and Jesters: everybody).  A uniform
 * consistent deal is then drawn in two steps: the matrix x[k][i] of how many cards of class k recipient i gets,
 * with probability proportional to the number of deals that have it, prod_k m_k!/prod_i x[k][i]! (summed over the
 * completions by a memoized count); then the cards of each class are dealt uniformly with those counts.
 * Returns 0 if no consistent deal exists. */
#define EX_HBITS 16
#define EX_MAXR (MAXN+1)
static uint64_t ex_key[1<<EX_HBITS]; static uint32_t ex_gen[1<<EX_HBITS], ex_g=0; static double ex_val[1<<EX_HBITS];
static int ex_nr, ex_nc, ex_m[5]; static uint8_t ex_allow[5]; static double ex_fact[NCARD+1];
static uint64_t ex_pack(int k,const int *rem){ uint64_t x=(uint64_t)k; for (int i=0;i<ex_nr;i++) x=x<<6|(uint64_t)rem[i]; return x; }
static double ex_count(int k,int *rem);
/* sum over allocations of class k (recipients i.., `left` cards still to place) of weight * count(k+1, rem - x) */
static double ex_alloc(int k,int i,int left,int *rem,double w){
    if (i==ex_nr) return left? 0.0 : w*ex_count(k+1,rem);
    if (!(ex_allow[k]>>i&1)) return ex_alloc(k,i+1,left,rem,w);
    double s=0; const int mx=left<rem[i]?left:rem[i];
    for (int x=0;x<=mx;x++){ rem[i]-=x; s+=ex_alloc(k,i+1,left-x,rem,w/ex_fact[x]); rem[i]+=x; }
    return s;
}
static double ex_count(int k,int *rem){
    if (k==ex_nc-1){   /* last class: the allocation is forced */
        double w=ex_fact[ex_m[k]]; int t=0;
        for (int i=0;i<ex_nr;i++){ if (rem[i] && !(ex_allow[k]>>i&1)) return 0.0; t+=rem[i]; w/=ex_fact[rem[i]]; }
        return t==ex_m[k]?w:0.0; }
    const uint64_t key=ex_pack(k,rem); const uint32_t h0=(uint32_t)((key*0x9E3779B97F4A7C15ULL)>>(64-EX_HBITS)), msk=(1u<<EX_HBITS)-1;
    for (uint32_t h=h0,probe=0;ex_gen[h]==ex_g;h=(h+1)&msk){ if (ex_key[h]==key) return ex_val[h]; CHECK(++probe<msk,"exact sampler: memo table full"); }
    double v=ex_alloc(k,0,ex_m[k],rem,ex_fact[ex_m[k]]);
    for (uint32_t h=h0,probe=0;;h=(h+1)&msk){   /* the recursion may have filled slots meanwhile */
        if (ex_gen[h]!=ex_g){ ex_gen[h]=ex_g; ex_key[h]=key; ex_val[h]=v; break; } CHECK(++probe<msk,"exact sampler: memo table full"); }
    return v;
}
/* draw the allocation of class k with probability weight/total; *target uniform in [0, total).  ex_last keeps the
 * last allocation of positive weight, used if rounding leaves the target just above the sum. */
static int ex_last[EX_MAXR];
static int ex_pick(int k,int i,int left,int *rem,double w,double *target,int *x){
    if (i==ex_nr){ if (left) return 0; double v=w*ex_count(k+1,rem); if (v>0) memcpy(ex_last,x,sizeof ex_last);
        if (*target<v) return 1; *target-=v; return 0; }
    if (!(ex_allow[k]>>i&1)){ x[i]=0; return ex_pick(k,i+1,left,rem,w,target,x); }
    const int mx=left<rem[i]?left:rem[i];
    for (int v=0;v<=mx;v++){ x[i]=v; rem[i]-=v; int got=ex_pick(k,i+1,left-v,rem,w/ex_fact[v],target,x); rem[i]+=v; if (got) return 1; }
    return 0;
}
static int sample_exact(const Pub *p,int seat,const wiz_set *VM,wiz_set U,Rng *rng,State *out){
    if (ex_fact[0]==0){ ex_fact[0]=1; for (int i=1;i<=NCARD;i++) ex_fact[i]=ex_fact[i-1]*i; }
    int sj[EX_MAXR], rem[EX_MAXR], M=0; ex_nr=0;
    for (int j=0;j<p->n;j++) if (j!=seat){ sj[ex_nr]=j; rem[ex_nr]=p->hs[j]; M+=p->hs[j]; ex_nr++; }
    sj[ex_nr]=-1; rem[ex_nr]=popc(U)-M; ex_nr++;          /* the stock */
    if (rem[ex_nr-1]<0) return 0;
    /* classes: one per distinct allowed-recipient set; the set allowing everybody last */
    wiz_set cm[5]; const uint8_t all=(uint8_t)((1u<<ex_nr)-1); ex_nc=0;
    uint8_t al[5]; wiz_set gm[5];
    for (int k=0;k<5;k++){ gm[k]= k<4 ? U&SUITMASK(k) : U&(WIZMASK|JESMASK); al[k]=all;
        if (k<4) for (int i=0;i<ex_nr-1;i++) if (VM[sj[i]]&SUITMASK(k)) al[k]&=(uint8_t)~(1u<<i); }
    for (int pass=0;pass<2;pass++) for (int k=0;k<5;k++){
        if (!gm[k] || ((al[k]==all)!=(pass==1))) continue;
        int c=-1; for (int q=0;q<ex_nc;q++) if (ex_allow[q]==al[k]) c=q;
        if (c<0){ c=ex_nc++; ex_allow[c]=al[k]; cm[c]=0; }
        cm[c]|=gm[k]; }
    if (ex_nc==0) return M==0;
    for (int c=0;c<ex_nc;c++) ex_m[c]=popc(cm[c]);
    if (++ex_g==0){ memset(ex_gen,0,sizeof ex_gen); ex_g=1; }
    if (!(ex_count(0,rem)>0)) return 0;
    wiz_set hh[EX_MAXR]={0};
    for (int k=0;k<ex_nc;k++){
        int x[EX_MAXR]={0};
        if (k==ex_nc-1) for (int i=0;i<ex_nr;i++) x[i]=rem[i];
        else {
            double target=ex_count(k,rem)*((rng_next(rng)>>11)*(1.0/9007199254740992.0));
            if (!ex_pick(k,0,ex_m[k],rem,ex_fact[ex_m[k]],&target,x)) memcpy(x,ex_last,sizeof ex_last);
        }
        int lst[NCARD], m=0; for (wiz_set c=cm[k];c;c&=c-1) lst[m++]=lowbit(c);
        for (int a=m-1;a>0;a--){ int b=(int)rng_below(rng,(uint32_t)(a+1)); int t=lst[a]; lst[a]=lst[b]; lst[b]=t; }
        int idx=0; for (int i=0;i<ex_nr;i++){ for (int q=0;q<x[i];q++) hh[i]|=BIT(lst[idx++]); rem[i]-=x[i]; }
    }
    for (int i=0;i<ex_nr-1;i++) out->hand[sj[i]]=hh[i];
    return 1;
}

/* ---------- opt-in conditioning on the named trump (cond & MC_COND_TRUMP) ----------
 * After a Wizard turn-up the dealer (seat n-1) named p->trump with choose_trump on his original hand (cards
 * held now plus cards he has played).  P(named suit t | hand H) is 1 if choose_trump(H) = t, 0 if it is another
 * suit, and 1/4 if H holds no suited card (random fallback).  Rejection with that acceptance probability draws
 * from the exact conditional distribution.  After TC_MAXATT draws the last world is kept and counted. */
#define TC_MAXATT 20000
static void sample_world_c(const Pub *p,int seat,wiz_set hand,Rng *rng,State *out,int cond){
    if (!cond){ sample_world(p,seat,hand,rng,out); return; }
    const int ex=(cond&MC_COND_EXACT)!=0, d=p->n-1;
    if (!(cond&MC_COND_TRUMP) || p->upcard<0 || !wiz_is_wizard(p->upcard) || seat==d){ sample_world_x(p,seat,hand,rng,out,ex); return; }
    g_mc_tc_calls++;
    for (int att=0;att<TC_MAXATT;att++){
        sample_world_x(p,seat,hand,rng,out,ex); g_mc_tc_draws++;
        int t=choose_trump(out->hand[d]|p->pl[d],-1);
        if (t==p->trump) return;
        if (t<0 && rng_below(rng,4)==0) return;
    }
    g_mc_tc_fail++;
}

/* Bid-informed sampling (player "MCI"): draw pool*K uniform worlds, weight each by how well every other
 * seat's actual bid fits the hand it would have held at the bidding (Gaussian in bid - H1 expected tricks,
 * sd INF_TAU), and resample K worlds in proportion to the weights (systematic resampling). */
#define INF_TAU 0.6
static State g_pool[MAXKB];
static void sample_worlds(const MCParams *mp,const Tables *T,const Pub *p,int seat,wiz_set hand,Rng *rng,int K,State *out){
    int nb=0; for (int j=0;j<p->n;j++) if (j!=seat && p->bid[j]>=0) nb++;
    int P=mp->pool*K; if (P>MAXKB) P=MAXKB;
    if (mp->pool<=0 || nb==0 || P<=K){ for (int k=0;k<K;k++) sample_world_c(p,seat,hand,rng,&out[k],mp->cond); return; }
    static double wgt[MAXKB]; double tot=0; const int r=p->r;
    for (int k=0;k<P;k++){
        sample_world_c(p,seat,hand,rng,&g_pool[k],mp->cond);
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
    for (int k=0;k<K;k++){ double t=u+k*step; while (cum<t && i<P-1) cum+=wgt[++i]; out[k]=g_pool[i]; }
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
