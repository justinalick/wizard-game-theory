/* test_sampler.c -- unit tests of the opt-in world sampler of full/mc.h (MCParams.cond).
 * Build and run from this directory:
 *   gcc -O3 -march=native -std=gnu11 -o test_sampler test_sampler.c -lm && ./test_sampler ../../full/tables/h1_n4.tbl
 * (about 9 CPU-minutes; add the argument t4 to run T4 alone)
 * T1  round 1, four players, Wizard turned up, suit 0 named, searcher seat 2 (index 1) holds a card of suit 1.
 *     The dealer's one card is one of 58 unseen cards: 13 of suit 0, 38 plain cards of other suits, 7 Wizards and
 *     Jesters.  Exact conditional law: P(suit 0) = 13/(13+7/4) = 52/59, P(special) = (7/4)/(13+7/4) = 7/59,
 *     P(other suit) = 0.  The published sampler (cond 0) is the negative control: 38/58 impossible hands.
 * T2  the same with the bid-informed pool (sample_worlds, pool 8) after all bids: no impossible dealer hand.
 * T3  later rounds with Wizard turn-ups at random decision points: card-in-hand frequencies of the conditioned
 *     sampler against an independent reference (uniform shuffles, rejected unless consistent with the voids, then
 *     accepted with the likelihood of the named trump).
 * T4  exact void deal: constraints never violated, voids never ignored, and frequencies against the same kind of
 *     reference in states where rejection sampling fails.  Negative control: the published fallback's count of
 *     ignored voids on the same states. */
#include "../../full/mc.h"

static int fails=0;
static void legal_random_play(State *s,Rng *g){
    wiz_set l=wiz_legal(s->hand[s->p.turn],s->p.tk.led); int k=(int)rng_below(g,(uint32_t)popc(l)); while (k--) l&=l-1;
    apply_card(s,lowbit(l));
}
/* reference: shuffle U, deal by public hand sizes, reject on voids, then accept with the named-trump likelihood */
static long ref_budget;   /* shuffles left for the current state */
static int ref_world(const Pub *p,int me,wiz_set hand,int trumpcond,Rng *g,wiz_set *hh){
    wiz_set U=ALLMASK&~(p->gone|hand); int cards[NCARD],N=0; for (wiz_set u=U;u;u&=u-1) cards[N++]=lowbit(u);
    const int d=p->n-1;
    while (ref_budget-->0){
        for (int i=N-1;i>0;i--){ int k=(int)rng_below(g,(uint32_t)(i+1)); int t=cards[i]; cards[i]=cards[k]; cards[k]=t; }
        int idx=0,ok=1;
        for (int j=0;j<p->n && ok;j++){ if (j==me){ hh[j]=hand; continue; } wiz_set h=0; for (int t=0;t<p->hs[j];t++) h|=BIT(cards[idx++]); hh[j]=h;
            for (int su=0;su<4;su++) if ((p->voidm[j]>>su&1) && (h&SUITMASK(su))) ok=0; }
        if (!ok) continue;
        if (trumpcond && me!=d){ int t=choose_trump(hh[d]|p->pl[d],-1);
            if (t>=0 && t!=p->trump) continue;
            if (t<0 && (rng_next(g)&3)) continue; }
        return 1;
    }
    return 0;
}
static int violates(const Pub *p,int me,wiz_set hand,const State *w){
    wiz_set all=hand|p->gone;
    for (int j=0;j<p->n;j++){ if (j==me) continue;
        if (popc(w->hand[j])!=p->hs[j] || (w->hand[j]&all)) return 1; all|=w->hand[j];
        for (int su=0;su<4;su++) if ((p->voidm[j]>>su&1) && (w->hand[j]&SUITMASK(su))) return 1; }
    return 0;
}

int main(int argc,char **argv){
    setvbuf(stdout,NULL,_IOLBF,0); init_cards(); init_ztable();
    const char *tf=argc>1?argv[1]:"../../full/tables/h1_n4.tbl";
    if (tables_load(&TB[4],tf)){ fprintf(stderr,"cannot read %s\n",tf); return 1; }
    tables_finalize(&TB[4]);
    Rng g; rng_seed(&g,20261221);

    const int only4=argc>2 && !strcmp(argv[2],"t4");
    if (!only4){
    printf("== T1 round 1, n=4, Wizard turned, suit 0 named, searcher (index 1) holds the 7 of suit 1\n");
    State s; memset(&s,0,sizeof s); Pub *p=&s.p;
    p->n=4; p->r=1; p->upcard=52; p->trump=0; p->gone=BIT(52); wiz_trick_init(&p->tk); p->twcard=-1;
    for (int j=0;j<MAXN;j++) p->bid[j]=-1;
    for (int j=0;j<4;j++) p->hs[j]=1;
    const int me=1; const wiz_set hand=BIT(13+5);
    s.hand[0]=BIT(30); s.hand[me]=hand; s.hand[2]=BIT(45); s.hand[3]=BIT(2);   /* true hands (not used by the sampler) */
    const long S=1000000; const double pS=7.0/59, pImp0=38.0/58;
    for (int cond=0;cond<=3;cond++){
        long imp=0, spec=0, s0=0; State w; g_mc_tc_fail=0;
        for (long k=0;k<S;k++){ sample_world_c(p,me,hand,&g,&w,cond); int c=lowbit(w.hand[3]);
            if (violates(p,me,hand,&w)){ printf("   FAIL: inconsistent world\n"); fails++; break; }
            if (c>=52) spec++; else if (CSUIT[c]==0) s0++; else imp++; }
        double fi=(double)imp/S, fs=(double)spec/S;
        if (cond==0){ double z=(fi-pImp0)/sqrt(pImp0*(1-pImp0)/S);
            printf("   cond 0 (published): impossible dealer hands %.5f (exact 38/58 = %.5f, z = %.2f), special-only %.5f (uniform 7/58 = %.5f)\n",fi,pImp0,z,fs,7.0/58);
            if (fabs(z)>4.5) fails++; }
        else if (cond&MC_COND_TRUMP){ double z=(fs-pS)/sqrt(pS*(1-pS)/S);
            printf("   cond %d: impossible dealer hands %ld of %ld; special-only %.5f (exact 7/59 = %.5f, z = %.2f); suit 0 %.5f (exact 52/59 = %.5f); gave up %ld %s\n",
                   cond,imp,S,fs,pS,z,(double)s0/S,52.0/59,g_mc_tc_fail,(imp==0&&fabs(z)<4.5&&!g_mc_tc_fail)?"ok":"FAIL");
            if (imp||fabs(z)>=4.5||g_mc_tc_fail) fails++; }
        else printf("   cond %d (exact voids only, no trump conditioning): impossible %.5f, as uniform\n",cond,fi);
    }

    printf("== T2 the same table after all bids (0,0,1 by the others), bid-informed pool of 8K worlds, K = 10\n");
    { p->bid[0]=0; p->bid[1]=1; p->bid[2]=0; p->bid[3]=1;
      static State out[MAXKB];
      for (int cond=0;cond<=3;cond+=3){ MCParams mp={10,40,0,8,cond}; long imp=0, tot=0, spec=0;
        for (int it=0;it<20000;it++){ sample_worlds(&mp,&TB[4],p,me,hand,&g,10,out);
            for (int k=0;k<10;k++){ int c=lowbit(out[k].hand[3]); tot++; if (c>=52) spec++; else if (CSUIT[c]!=0) imp++; } }
        printf("   cond %d: impossible dealer hands %.5f of %ld worlds; special-only %.5f %s\n",cond,(double)imp/tot,tot,(double)spec/tot,
               cond? (imp==0?"ok":"FAIL") : (imp>0?"(negative control: impossible hands present)":"FAIL"));
        if ((cond && imp) || (!cond && !imp)) fails++; }
      for (int j=0;j<4;j++) p->bid[j]=-1; }

    printf("== T3 conditioned sampler against the reference at random decision points after Wizard turn-ups\n");
    { double maxdev=0; int cmp=0, big=0; long viol=0, pts=0; g_mc_tc_fail=0;
      for (int it=0;it<300 && cmp<60;it++){
        int n=3+(int)rng_below(&g,4), r=1+(int)rng_below(&g,(uint32_t)(it%3==0?3:NCARD/n-1));
        int deck[NCARD]; shuffle_deck(deck,&g);
        int wz=52+(int)rng_below(&g,4), pos=0; for (int i=0;i<NCARD;i++) if (deck[i]==wz) pos=i;
        int t=deck[n*r]; deck[n*r]=wz; deck[pos]=t;                       /* Wizard turned up */
        State st; setup_round(&st,n,r,deck,0,0,(int)rng_below(&g,4));
        for (int j=0;j<n;j++) st.p.bid[j]=(int8_t)rng_below(&g,(uint32_t)(r+1));
        int stop=(int)rng_below(&g,(uint32_t)(n*r-1)); for (int k=0;k<stop;k++) legal_random_play(&st,&g);
        int mm=st.p.turn; if (mm==n-1) continue;
        const int reps=20000; static double f1[MAXN][NCARD],f2[MAXN][NCARD]; memset(f1,0,sizeof f1); memset(f2,0,sizeof f2);
        wiz_set hh[MAXN]; int got=0; ref_budget=4000000;
        for (int k=0;k<reps;k++){ if (!ref_world(&st.p,mm,st.hand[mm],1,&g,hh)) break; got++;
            for (int j=0;j<n;j++) if (j!=mm) for (wiz_set h=hh[j];h;h&=h-1) f2[j][lowbit(h)]+=1; }
        if (got<reps) continue;
        for (int k=0;k<reps;k++){ State w; sample_world_c(&st.p,mm,st.hand[mm],&g,&w,3); pts++; viol+=violates(&st.p,mm,st.hand[mm],&w);
            int tt=choose_trump(w.hand[n-1]|st.p.pl[n-1],-1); if (tt>=0 && tt!=st.p.trump) viol++;
            for (int j=0;j<n;j++) if (j!=mm) for (wiz_set h=w.hand[j];h;h&=h-1) f1[j][lowbit(h)]+=1; }
        double dst=0; for (int j=0;j<n;j++) for (int c=0;c<NCARD;c++){ double d=fabs(f1[j][c]-f2[j][c])/reps; if (d>dst) dst=d; }
        cmp++; if (dst>maxdev) maxdev=dst; if (dst>0.03) big++;
      }
      printf("   %d states (n=3..6, 20000 worlds each): max abs deviation of card-in-hand frequencies %.4f (noise ~0.012), %d above 0.03; "
             "%ld worlds, %ld inconsistent with voids or named trump, gave up %ld %s\n",cmp,maxdev,big,pts,viol,g_mc_tc_fail,(big==0&&viol==0&&!g_mc_tc_fail)?"ok":"FAIL");
      if (big||viol||g_mc_tc_fail) fails++; }

    }
    printf("== T4 exact void deal\n");
    { long pts=0, viol=0, ig_old=0, ig_new=0, nstates=0; double maxdev=0, maxdev_pub=0; int cmp=0, big=0, big_pub=0;
      for (int it=0;it<20000;it++){
        int n=3+(int)rng_below(&g,4), r=2+(int)rng_below(&g,(uint32_t)(NCARD/n-1));
        int deck[NCARD]; shuffle_deck(deck,&g); State st; setup_round(&st,n,r,deck,0,0,(int)rng_below(&g,4));
        for (int j=0;j<n;j++) st.p.bid[j]=1;
        int stop=(int)rng_below(&g,(uint32_t)(n*r-1)); for (int k=0;k<stop;k++) legal_random_play(&st,&g);
        int mm=st.p.turn; Pub *q=&st.p;
        /* only states where rejection sampling is likely to fail are of interest: count those where it did */
        long rf0=g_mc_rejfail; State w; sample_world_x(q,mm,st.hand[mm],&g,&w,0); if (g_mc_rejfail==rf0) continue;
        nstates++;
        long i0=g_mc_ignored; for (int k=0;k<200;k++) sample_world_x(q,mm,st.hand[mm],&g,&w,0); ig_old+=g_mc_ignored-i0;
        i0=g_mc_ignored; for (int k=0;k<200;k++){ sample_world_x(q,mm,st.hand[mm],&g,&w,1); pts++; viol+=violates(q,mm,st.hand[mm],&w); } ig_new+=g_mc_ignored-i0;
        if (cmp<40){   /* frequencies of the exact deal itself against the reference */
            wiz_set U=ALLMASK&~(q->gone|st.hand[mm]), VM[MAXN];
            for (int j=0;j<n;j++){ VM[j]=0; if (j!=mm) for (int su=0;su<4;su++) if (q->voidm[j]>>su&1) VM[j]|=SUITMASK(su); }
            const int reps=20000; static double f1[MAXN][NCARD],f2[MAXN][NCARD]; memset(f1,0,sizeof f1); memset(f2,0,sizeof f2);
            wiz_set hh[MAXN]; int got=0; ref_budget=4000000;
            for (int k=0;k<reps;k++){ if (!ref_world(q,mm,st.hand[mm],0,&g,hh)) break; got++;
                for (int j=0;j<n;j++) if (j!=mm) for (wiz_set h=hh[j];h;h&=h-1) f2[j][lowbit(h)]+=1; }
            if (got==reps){
                for (int k=0;k<reps;k++){ if (!sample_exact(q,mm,VM,U,&g,&w)){ viol++; break; }
                    for (int j=0;j<n;j++) if (j!=mm) for (wiz_set h=w.hand[j];h;h&=h-1) f1[j][lowbit(h)]+=1; }
                double dst=0; for (int j=0;j<n;j++) for (int c=0;c<NCARD;c++){ double d=fabs(f1[j][c]-f2[j][c])/reps; if (d>dst) dst=d; }
                cmp++; if (dst>maxdev) maxdev=dst; if (dst>0.03) big++;
                /* the published sampler (rejection, then sequential deal + swaps) in the same state, for comparison */
                memset(f1,0,sizeof f1);
                for (int k=0;k<reps;k++){ sample_world_x(q,mm,st.hand[mm],&g,&w,0);
                    for (int j=0;j<n;j++) if (j!=mm) for (wiz_set h=w.hand[j];h;h&=h-1) f1[j][lowbit(h)]+=1; }
                dst=0; for (int j=0;j<n;j++) for (int c=0;c<NCARD;c++){ double d=fabs(f1[j][c]-f2[j][c])/reps; if (d>dst) dst=d; }
                if (dst>maxdev_pub) maxdev_pub=dst; if (dst>0.03) big_pub++; }
        }
      }
      printf("   %ld states where rejection sampling failed: published fallback ignored voids in %ld of %ld worlds (negative control); "
             "exact deal: %ld worlds, %ld violations, voids ignored %ld %s\n",nstates,ig_old,200*nstates,pts,viol,ig_new,(viol==0&&ig_new==0)?"ok":"FAIL");
      printf("   exact deal against the reference in %d of those states (20000 worlds each): max abs deviation %.4f (noise ~0.012), %d above 0.03 %s\n",
             cmp,maxdev,big,big?"FAIL":"ok");
      printf("   published sampler in the same %d states (information only): max abs deviation %.4f, %d above 0.03\n",cmp,maxdev_pub,big_pub);
      if (viol||ig_new||big) fails++; }

    printf("%s (%d failures)\n",fails?"SOME TESTS FAILED":"all sampler tests passed",fails);
    return fails!=0;
}
