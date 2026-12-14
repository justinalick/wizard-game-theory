/* wz.c -- reduced-deck Wizard (r <= 2, n in {2,3}): vectorised public-tree CFR, exact best response,
 *         baselines (RANDOM / MYOPIC-H / PIMC), statistics.  All rule logic comes from ../shared/wizard.h.
 *
 * Compile-time parameters: -DWIZ_NS -DWIZ_NR -DWIZ_NW -DWIZ_NJ (deck), -DNP (players 2|3), -DR (round 1|2),
 *                          -DZS=1 (2-player zero-sum payoff: own score minus opponent's score).
 *
 * GAME REPRESENTATION
 *  Chance: the upcard u, then a uniformly random deal of R cards to each seat from the other NC-1 cards (by card id).
 *  Upcard classes ("roots"): suited upcard of suit 0 and rank q (weight NS/NC each; other suits are isomorphic by
 *  relabelling suits), Wizard upcard (weight NW/NC; dealer = seat NP-1 names a suit), Jester upcard (weight NJ/NC, no trump).
 *  A "branch" B is a root plus a trump suit (the Wizard root has NS branches).
 *  Information sets are TYPE based: the NW Wizards are indistinguishable, the NJ Jesters are indistinguishable.
 *  type(card) = card id for suited cards, TW for any Wizard, TJ for any Jester.
 *    name infoset : (dealer hand types)                                   actions: suit 0..NS-1
 *    bid  infoset : (branch, seat k, earlier bids, hand types)            actions: 0..R
 *    play infoset : (branch, all bids, seat k, types of cards already played to trick 1, hand types)   (R==2 only)
 *                   actions: "slot" 0 = lower type of the hand, slot 1 = higher type.  A hand with two cards of
 *                   the same type (W,W or J,J) has the single action slot 0.
 *  At R==2 the second trick is forced (one card each), so trick 1 holds the only play decisions.
 *  Traversal is by card id (uniform chance), strategies are tied through the type index.  A player holding two
 *  identical cards plays either physical card with probability 1/2 (this keeps the id-level tree symmetric under
 *  permutations of identical cards, so that all id-level copies of a type-level infoset have identical values).
 *
 * VECTORISED TRAVERSAL (one traverser i per pass)
 *  Public tree: [name] -> bids -> cards of trick 1 -> leaf (forced last trick).  At every public node the
 *  other players' reach probabilities are vectors over their private hands; the recursion returns the vector of
 *  counterfactual values of the traverser over his private hands.  Leaf: for the traverser's last card x,
 *     cfv(x) = cw * [ U_lose * T(x) + (U_win-U_lose) * A(x) ],
 *  T(x) = total reach of opponent card pairs compatible with x, A(x) = reach of those pairs for which x wins the
 *  last trick (bitmask tables built with wiz_trick_winner), cw = root weight / number of deals.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#include "wizard.h"

#ifndef NP
#define NP 3
#endif
#ifndef R
#define R 2
#endif
#ifndef ZS
#define ZS 0
#endif
#if ZS && NP!=2
#error ZS requires NP==2
#endif
#define NC WIZ_NC
#define NSU WIZ_NSUITED
#define NT (NSU+2)
#define TW NSU
#define TJ (NSU+1)
#define NB1 (R+1)
#if R==1
#define NH NC
#define NSEQ 1
#else
#define NH (NC*(NC-1)/2)
#define NSEQ (1<<NP)
#endif
#define NTHMAX (NT*(NT+1)/2+NT)
#define NBRMAX (WIZ_NR+WIZ_NS+1)
#define ALLC ((uint32_t)((1ull<<NC)-1))
#define VMAX (NH>NC?NH:NC)
#define NNIB ((NC+3)/4)
#define CTZ(x) __builtin_ctz(x)

static inline int ctype(int c){ return c<NSU ? c : (wiz_is_wizard(c) ? TW : TJ); }
static double now(void){ struct timespec ts; clock_gettime(CLOCK_MONOTONIC,&ts); return ts.tv_sec+1e-9*ts.tv_nsec; }
static double cpu(void){ return (double)clock()/CLOCKS_PER_SEC; }
static uint64_t rs[2]={0x9E3779B97F4A7C15ULL,0xD1B54A32D192ED03ULL};
static inline uint64_t rnd64(void){ uint64_t a=rs[0],b=rs[1]; rs[0]=b; a^=a<<23; rs[1]=a^b^(a>>17)^(b>>26); return rs[1]+b; }
static inline double rndu(void){ return (rnd64()>>11)*(1.0/9007199254740992.0); }
static void rseed(uint64_t s){ rs[0]=0x9E3779B97F4A7C15ULL^(s*0xBF58476D1CE4E5B9ULL); rs[1]=0xD1B54A32D192ED03ULL+s; for(int i=0;i<20;i++) rnd64(); }

/* ---------------- static tables ---------------- */
static int NTH, NBR, WIZB=-1;
static int PWB[NP+2], PWT[NP+2], NBC;
static int HA[NH], HB[NH], TH[NH], DUPH[NH]; static uint32_t HM[NH];
static int HID[NC][NC];
static int THA[NTHMAX], THB[NTHMAX], REPH[NTHMAX];
typedef struct { int u, trump, wiz; double w; } Branch;
static Branch BRN[NBRMAX];
static double NDEALS;
static long OFF_NAME, OFF_BID[NP], OFF_PLAY[NP], STOT;
static uint8_t *LEGP[NP];
static inline long off_name(int th){ return OFF_NAME+(long)th*WIZ_NS; }
static inline long off_bid(int B,int k,int pre,int th){ return OFF_BID[k]+(((long)B*PWB[k]+pre)*NTH+th)*NB1; }
static inline long off_play(int B,int bc,int k,int prev,int th){ return OFF_PLAY[k]+((((long)B*NBC+bc)*PWT[k]+prev)*NTH+th)*2; }
static inline int repcard(int ty){ return ty<NSU ? ty : (ty==TW ? NSU : NSU+WIZ_NW); }
static inline int tmult(int ty){ return ty<NSU ? 1 : (ty==TW ? WIZ_NW : WIZ_NJ); }
#if NP==3
static uint32_t WM3[WIZ_NS+1][3][NC][NC];
#else
static uint32_t WM2[WIZ_NS+1][2][NC];
#endif
static uint8_t *RELP;     /* RELP[off]=1: in some deal reaching the play infoset with positive probability under the profile, the owner's
                             own trick count depends on his card or on the later cards of trick 1 (filled by stats_pass) */
static uint8_t *REL[3];   /* same, over all deals consistent with the infoset (structural) */
typedef struct { long off; uint8_t nact, legal, owner, level; } IS;
static IS *ISL; static long NIS;
static int *brstamp; static signed char *brchoice; static int brcur=0;

static double choose(int n,int k){ double r=1; for(int i=0;i<k;i++) r=r*(n-i)/(i+1); return r; }

static void init_all(void){
    PWB[0]=1; PWT[0]=1; for(int k=1;k<=NP+1;k++){ PWB[k]=PWB[k-1]*NB1; PWT[k]=PWT[k-1]*NT; }
    NBC=PWB[NP];
    static int tt[NT][NT+1]; memset(tt,-1,sizeof tt); NTH=0;
#if R==1
    for(int c=0;c<NC;c++){ HA[c]=c; HB[c]=-1; HM[c]=1u<<c; int ta=ctype(c);
        if(tt[ta][NT]<0){ tt[ta][NT]=NTH; THA[NTH]=ta; THB[NTH]=-1; REPH[NTH]=c; NTH++; }
        TH[c]=tt[ta][NT]; DUPH[c]=0; HID[c][c]=c; }
#else
    int h=0;
    for(int a=0;a<NC;a++) for(int b=a+1;b<NC;b++){
        HA[h]=a; HB[h]=b; HM[h]=(1u<<a)|(1u<<b); HID[a][b]=HID[b][a]=h; int ta=ctype(a), tb=ctype(b);
        if(tt[ta][tb]<0){ tt[ta][tb]=NTH; THA[NTH]=ta; THB[NTH]=tb; REPH[NTH]=h; NTH++; }
        TH[h]=tt[ta][tb]; DUPH[h]=(ta==tb); h++; }
#endif
    NBR=0;
    for(int q=0;q<WIZ_NR;q++){ BRN[NBR]=(Branch){q,0,0,(double)WIZ_NS/NC}; NBR++; }
    if(WIZ_NW>0){ WIZB=NBR; for(int s=0;s<WIZ_NS;s++){ BRN[NBR]=(Branch){NSU,s,1,(double)WIZ_NW/NC}; NBR++; } }
    if(WIZ_NJ>0){ BRN[NBR]=(Branch){NSU+WIZ_NW,WIZ_NOTRUMP,0,(double)WIZ_NJ/NC}; NBR++; }
    NDEALS=1; for(int p=0;p<NP;p++) NDEALS*=choose(NC-1-p*R,R);
    long o=0; OFF_NAME=o; if(WIZ_NW>0) o+=(long)NTH*WIZ_NS;
    for(int k=0;k<NP;k++){ OFF_BID[k]=o; o+=(long)NBR*PWB[k]*NTH*NB1; }
#if R==2
    for(int k=0;k<NP;k++){ OFF_PLAY[k]=o; o+=(long)NBR*NBC*PWT[k]*NTH*2; }
    for(int k=0;k<NP;k++){
        LEGP[k]=malloc((size_t)PWT[k]*NTH);
        for(int prev=0;prev<PWT[k];prev++) for(int th=0;th<NTH;th++){
            int hh=REPH[th]; uint8_t m;
            if(DUPH[hh]) m=1;
            else { wiz_trick t; wiz_trick_init(&t); int pv=prev; for(int j=0;j<k;j++){ wiz_trick_play(&t,repcard(pv%NT)); pv/=NT; }
                   wiz_set L=wiz_legal(HM[hh],t.led); m=(uint8_t)(((L>>HA[hh])&1)|(((L>>HB[hh])&1)<<1)); }
            LEGP[k][prev*NTH+th]=m; }
    }
#endif
    STOT=o;
    /* last-trick win masks */
    for(int tr=-1;tr<WIZ_NS;tr++) for(int pos=0;pos<NP;pos++) for(int x=0;x<NC;x++){
#if NP==3
        for(int y=0;y<NC;y++){ uint32_t m=0; if(y!=x) for(int z=0;z<NC;z++){ if(z==x||z==y) continue;
            int cs[3]; cs[pos]=x; cs[(pos+1)%3]=y; cs[(pos+2)%3]=z; wiz_trick t; wiz_trick_init(&t);
            for(int i=0;i<3;i++) wiz_trick_play(&t,cs[i]);
            if(wiz_trick_winner(&t,tr)==pos) m|=1u<<z; }
            WM3[tr+1][pos][x][y]=m; }
#else
        uint32_t m=0; for(int y=0;y<NC;y++){ if(y==x) continue; int cs[2]; cs[pos]=x; cs[1-pos]=y; wiz_trick t; wiz_trick_init(&t);
            wiz_trick_play(&t,cs[0]); wiz_trick_play(&t,cs[1]); if(wiz_trick_winner(&t,tr)==pos) m|=1u<<y; }
        WM2[tr+1][pos][x]=m;
#endif
    }
    /* infoset list */
    NIS=0; if(WIZ_NW>0) NIS+=NTH; for(int k=0;k<NP;k++) NIS+=(long)NBR*PWB[k]*NTH;
#if R==2
    for(int k=0;k<NP;k++) NIS+=(long)NBR*NBC*PWT[k]*NTH;
#endif
    ISL=malloc(sizeof(IS)*NIS); long n=0;
    if(WIZ_NW>0) for(int th=0;th<NTH;th++) ISL[n++]=(IS){off_name(th),WIZ_NS,(1<<WIZ_NS)-1,NP-1,0};
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[k];pre++) for(int th=0;th<NTH;th++)
        ISL[n++]=(IS){off_bid(B,k,pre,th),NB1,(1<<NB1)-1,k,1};
#if R==2
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++) for(int prev=0;prev<PWT[k];prev++) for(int th=0;th<NTH;th++)
        ISL[n++]=(IS){off_play(B,bc,k,prev,th),2,LEGP[k][prev*NTH+th],k,2};
#endif
    brstamp=calloc(STOT,sizeof(int)); brchoice=calloc(STOT,1);
}
#if NP==3 && R==2
static void deal_rel_flags(void);
/* Optional convention (env WZ_TIEBREAK=1|2) at play infosets where the owner's own trick count cannot depend on his card
   (REL==0, "kingmaker" choices): 1 = play the weaker card first, 2 = play the stronger card first.  The convention only
   restricts the strategy tables (via the infoset's legal mask used by regret matching / normalisation); best responses are
   still computed over all legal cards. */
static void apply_tiebreak(int rule){
    deal_rel_flags(); long nfix=0;
    for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; if(I->level!=2||I->legal!=3) continue; int k=I->owner; long idx=(I->off-OFF_PLAY[k])/2; int th=(int)(idx%NTH); idx/=NTH; int prev=(int)(idx%PWT[k]); idx/=PWT[k]; int B=(int)(idx/NBC);
        if(REL[k][((long)B*PWT[k]+prev)*NTH+th]) continue;
        int tr=BRN[B].trump, ta=THA[th], tb=THB[th];
        int ka=(ta==TJ)?0:(ta==TW?1000:((wiz_suit(ta)==tr)?100+wiz_rank(ta):1+wiz_rank(ta))), kb=(tb==TJ)?0:(tb==TW?1000:((wiz_suit(tb)==tr)?100+wiz_rank(tb):1+wiz_rank(tb)));
        if(ka==kb) continue;
        int weak=(ka<kb)?0:1; I->legal=(uint8_t)(1<<((rule==1)?weak:1-weak)); nfix++; }
    fprintf(stderr,"tie-break rule %d applied at %ld structurally payoff-irrelevant play infosets\n",rule,nfix);
}
#endif

/* ---------------- traversal ---------------- */
enum { M_EVAL=0, M_CFR=1, M_BR=2, M_QACC=3 };
typedef struct {
    int mode, trav;
    const double *S[NP];
    double *reg;                 /* M_CFR: regrets of the traverser are incremented */
    double *brout; int brphase;  /* M_BR : bit0 name, bit1 bid, bit2 play are maximised; other levels follow S[trav] */
    double *qacc; int qlevel, ign_bid, ign_play;  /* M_QACC */
} Ctx;

static inline int br_choose(const Ctx *cx,long off,int nact,int legal,const double *qv){
    if(brstamp[off]==brcur) return brchoice[off];
    int best=-1; double bv=-1e300;
    for(int a=0;a<nact;a++) if((legal>>a)&1){ if(qv[a]>bv){ bv=qv[a]; best=a; } }
    brstamp[off]=brcur; brchoice[off]=(signed char)best;
    if(cx->brout) for(int a=0;a<nact;a++) cx->brout[off+a]=(a==best);
    return best;
}
static inline double trav_decide(const Ctx *cx,int level,long off,long aoff,int nact,int legal,const double *qv){
    if((legal&(legal-1))==0){ int a=CTZ(legal); if(cx->mode==M_QACC && level<=cx->qlevel) return 0; return qv[a]; }
    const double *s=cx->S[cx->trav]+off; double v=0;
    switch(cx->mode){
    case M_EVAL: for(int a=0;a<nact;a++) if((legal>>a)&1) v+=s[a]*qv[a]; return v;
    case M_CFR: { for(int a=0;a<nact;a++) if((legal>>a)&1) v+=s[a]*qv[a];
                  double *r=cx->reg+off; for(int a=0;a<nact;a++) if((legal>>a)&1) r[a]+=qv[a]-v; return v; }
    case M_BR: if((cx->brphase>>level)&1){ int a=br_choose(cx,off,nact,legal,qv); return qv[a]; }
               for(int a=0;a<nact;a++) if((legal>>a)&1) v+=s[a]*qv[a]; return v;
    case M_QACC: if(level==cx->qlevel){ double *qa=cx->qacc+aoff; for(int a=0;a<nact;a++) if((legal>>a)&1) qa[a]+=qv[a]; return 0; }
                 if(level>cx->qlevel){ for(int a=0;a<nact;a++) if((legal>>a)&1) v+=s[a]*qv[a]; return v; }
                 return 0;
    }
    return 0;
}

static void leaf_eval(const Ctx *cx,int B,int bc,int leader,const int *tr,uint32_t pub,const double **q,double *out){
    int i=cx->trav, trump=BRN[B].trump; double cw=BRN[B].w/NDEALS;
    int bid[NP]; for(int p=0;p<NP;p++) bid[p]=(bc/PWB[p])%NB1;
    double Uw,Ul;
#if ZS
    { int j=1-i; Uw=wiz_score(bid[i],tr[i]+1)-wiz_score(bid[j],tr[j]); Ul=wiz_score(bid[i],tr[i])-wiz_score(bid[j],tr[j]+1); }
#else
    Uw=wiz_score(bid[i],tr[i]+1); Ul=wiz_score(bid[i],tr[i]);
#endif
    int pos=(i-leader+NP)%NP; uint32_t live=ALLC&~pub;
    memset(out,0,sizeof(double)*NC);
#if NP==3
    int j=(i+1)%3, k=(i+2)%3; double qj[NC], qk[NNIB*4]; double Sj=0,Sk=0,P=0; uint32_t nzj=0,nzk=0;
    for(int c=0;c<NNIB*4;c++) qk[c]=0;
    for(int c=0;c<NC;c++){ if((live>>c)&1){ qj[c]=q[j][c]; qk[c]=q[k][c]; } else { qj[c]=0; qk[c]=0; }
        Sj+=qj[c]; Sk+=qk[c]; P+=qj[c]*qk[c]; if(qj[c]!=0) nzj|=1u<<c; if(qk[c]!=0) nzk|=1u<<c; }
    if(Sj==0||Sk==0) return;
    double tab[NNIB][16];
    for(int n=0;n<NNIB;n++){ tab[n][0]=0; for(int m=1;m<16;m++) tab[n][m]=tab[n][m&(m-1)]+qk[4*n+CTZ(m)]; }
    const uint32_t (*wm)[NC]=WM3[trump+1][pos]; double dU=Uw-Ul;
    for(uint32_t mx=live;mx;mx&=mx-1){ int x=CTZ(mx);
        double T=(Sj-qj[x])*(Sk-qk[x])-(P-qj[x]*qk[x]); double A=0;
        for(uint32_t my=nzj&~(1u<<x);my;my&=my-1){ int y=CTZ(my); uint32_t m=wm[x][y]&nzk;
            if(m){ double s=0; for(int n=0;n<NNIB;n++) s+=tab[n][(m>>(4*n))&15]; A+=qj[y]*s; } }
        out[x]=cw*(Ul*T+dU*A); }
#else
    int j=1-i; double Sj=0; double qj[NC];
    for(int c=0;c<NC;c++){ qj[c]=((live>>c)&1)?q[j][c]:0; Sj+=qj[c]; }
    if(Sj==0) return;
    for(uint32_t mx=live;mx;mx&=mx-1){ int x=CTZ(mx); double T=Sj-qj[x], A=0;
        for(uint32_t m=WM2[trump+1][pos][x]&live;m;m&=m-1) A+=qj[CTZ(m)];
        out[x]=cw*(Ul*T+(Uw-Ul)*A); }
#endif
}

#if R==2
static void play_rec(const Ctx *cx,int B,int bc,int k,int prev,wiz_trick t,uint32_t pub,const double **reach,double (*q)[NC],double *out){
    if(k==NP){ int w=wiz_trick_winner(&t,BRN[B].trump); int tr[NP]; for(int p=0;p<NP;p++) tr[p]=(p==w);
        const double *qq[NP]; for(int p=0;p<NP;p++) qq[p]=q[p];
        leaf_eval(cx,B,bc,w,tr,pub,qq,out); return; }
    int trav=cx->trav; uint32_t live=ALLC&~pub; double tmp[VMAX];
    if(k!=trav){
        int osz=trav<k?NC:NH; memset(out,0,sizeof(double)*osz);
        const double *rk=reach[k], *Sk=cx->S[k]; long base=off_play(B,bc,k,prev,0);
        for(uint32_t m=live;m;m&=m-1){ int c=CTZ(m); double *qk=q[k]; memset(qk,0,sizeof(double)*NC); int any=0;
            for(uint32_t m2=live&~(1u<<c);m2;m2&=m2-1){ int o=CTZ(m2); int h=HID[c][o]; double r=rk[h]; if(r==0) continue;
                if(!((wiz_legal(HM[h],t.led)>>c)&1)) continue;
                double p; if(DUPH[h]) p=0.5*Sk[base+(long)TH[h]*2]; else p=Sk[base+(long)TH[h]*2+(c==HB[h])];
                double v=r*p; if(v!=0){ qk[o]=v; any=1; } }
            if(!any) continue;
            wiz_trick t2=t; wiz_trick_play(&t2,c);
            play_rec(cx,B,bc,k+1,prev+ctype(c)*PWT[k],t2,pub|(1u<<c),reach,q,tmp);
            for(int i=0;i<osz;i++) out[i]+=tmp[i]; }
    } else {
        double Q[NH][2]; memset(Q,0,sizeof Q);
        for(uint32_t m=live;m;m&=m-1){ int c=CTZ(m); wiz_trick t2=t; wiz_trick_play(&t2,c);
            play_rec(cx,B,bc,k+1,prev+ctype(c)*PWT[k],t2,pub|(1u<<c),reach,q,tmp);
            for(uint32_t m2=live&~(1u<<c);m2;m2&=m2-1){ int o=CTZ(m2); int h=HID[c][o];
                if(!((wiz_legal(HM[h],t.led)>>c)&1)) continue;
                if(DUPH[h]) Q[h][0]+=0.5*tmp[o]; else Q[h][c==HB[h]]+=tmp[o]; } }
        int ownbc=((bc/PWB[trav])%NB1)*PWB[trav];
        for(int h=0;h<NH;h++){ if(HM[h]&pub){ out[h]=0; continue; }
            int legal; if(DUPH[h]) legal=1; else { wiz_set L=wiz_legal(HM[h],t.led); legal=(int)(((L>>HA[h])&1)|(((L>>HB[h])&1)<<1)); }
            long off=off_play(B,bc,k,prev,TH[h]); long aoff=cx->ign_play?off_play(B,ownbc,k,prev,TH[h]):off;
            out[h]=trav_decide(cx,2,off,aoff,2,legal,Q[h]); }
    }
}
#endif

static void after_bids(const Ctx *cx,int B,int bc,const double **reach,double *out){
#if R==1
    int tr[NP]; for(int p=0;p<NP;p++) tr[p]=0;
    leaf_eval(cx,B,bc,0,tr,1u<<BRN[B].u,reach,out);
#else
    double q[NP][NC]; wiz_trick t; wiz_trick_init(&t);
    play_rec(cx,B,bc,0,0,t,1u<<BRN[B].u,reach,q,out);
#endif
}

static void bid_rec(const Ctx *cx,int B,int k,int pre,const double **reach,double *out){
    if(k==NP){ after_bids(cx,B,pre,reach,out); return; }
    uint32_t ub=1u<<BRN[B].u;
    if(k==cx->trav){
        double Q[NB1][NH];
        for(int b=0;b<NB1;b++) bid_rec(cx,B,k+1,pre+b*PWB[k],reach,Q[b]);
        for(int h=0;h<NH;h++){ if(HM[h]&ub){ out[h]=0; continue; }
            double qv[NB1]; for(int b=0;b<NB1;b++) qv[b]=Q[b][h];
            long off=off_bid(B,k,pre,TH[h]); long aoff=cx->ign_bid?off_bid(B,k,0,TH[h]):off;
            out[h]=trav_decide(cx,1,off,aoff,NB1,(1<<NB1)-1,qv); }
    } else {
        double nr[NH], tmp[NH]; const double *save=reach[k]; const double *Sk=cx->S[k];
        memset(out,0,sizeof(double)*NH);
        for(int b=0;b<NB1;b++){ int any=0;
            for(int h=0;h<NH;h++){ double v=save[h]; if(v!=0) v*=Sk[off_bid(B,k,pre,TH[h])+b]; nr[h]=v; any|=(v!=0); }
            if(!any) continue;
            reach[k]=nr; bid_rec(cx,B,k+1,pre+b*PWB[k],reach,tmp);
            for(int h=0;h<NH;h++) out[h]+=tmp[h]; }
        reach[k]=save;
    }
}

static void name_node(const Ctx *cx,int B0,const double **reach,double *out){
    int d=NP-1; uint32_t ub=1u<<BRN[B0].u;
    if(cx->trav==d){
        double Q[WIZ_NS][NH];
        for(int s=0;s<WIZ_NS;s++) bid_rec(cx,B0+s,0,0,reach,Q[s]);
        for(int h=0;h<NH;h++){ if(HM[h]&ub){ out[h]=0; continue; }
            double qv[WIZ_NS]; for(int s=0;s<WIZ_NS;s++) qv[s]=Q[s][h];
            long off=off_name(TH[h]); out[h]=trav_decide(cx,0,off,off,WIZ_NS,(1<<WIZ_NS)-1,qv); }
    } else {
        double nr[NH], tmp[NH]; const double *save=reach[d]; memset(out,0,sizeof(double)*NH);
        for(int s=0;s<WIZ_NS;s++){ int any=0;
            for(int h=0;h<NH;h++){ double v=save[h]; if(v!=0) v*=cx->S[d][off_name(TH[h])+s]; nr[h]=v; any|=(v!=0); }
            if(!any) continue;
            reach[d]=nr; bid_rec(cx,B0+s,0,0,reach,tmp);
            for(int h=0;h<NH;h++) out[h]+=tmp[h]; }
        reach[d]=save;
    }
}

/* returns the traverser's value (expected round score) summed over all roots; per-branch-root values in vroot if non-NULL */
static double traverse(const Ctx *cx,double *vroot){
    double total=0; static double rbuf[NP][NH];
    for(int B=0;B<NBR;B++){
        if(BRN[B].wiz && BRN[B].trump!=0) continue;
        uint32_t ub=1u<<BRN[B].u; const double *reach[NP]; double out[NH];
        for(int p=0;p<NP;p++){ for(int h=0;h<NH;h++) rbuf[p][h]=(HM[h]&ub)?0.0:1.0; reach[p]=rbuf[p]; }
        if(!BRN[B].wiz) bid_rec(cx,B,0,0,reach,out); else name_node(cx,B,reach,out);
        double s=0; for(int h=0;h<NH;h++) s+=out[h];
        if(vroot) vroot[B]=s/BRN[B].w;
        total+=s;
    }
    return total;
}

/* ---------------- strategies ---------------- */
static void normalize_table(const double *acc,double *out){   /* accumulated weights -> behaviour strategy (uniform if empty) */
    for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; double s=0; int nl=0;
        for(int a=0;a<I->nact;a++) if((I->legal>>a)&1){ s+=acc[I->off+a]; nl++; }
        for(int a=0;a<I->nact;a++){ if(!((I->legal>>a)&1)) out[I->off+a]=0; else out[I->off+a]=(s>0)?acc[I->off+a]/s:1.0/nl; } }
}
static void rm_strategy(const double *reg,double *cur,int p){ /* regret matching for player p (p<0: all) */
    for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; if(p>=0 && I->owner!=p) continue; double s=0; int nl=0;
        for(int a=0;a<I->nact;a++) if((I->legal>>a)&1){ nl++; if(reg[I->off+a]>0) s+=reg[I->off+a]; }
        for(int a=0;a<I->nact;a++){ if(!((I->legal>>a)&1)) cur[I->off+a]=0;
            else cur[I->off+a]=(s>0)?(reg[I->off+a]>0?reg[I->off+a]/s:0):1.0/nl; } }
}
static void avg_update(const double *cur,double *avg,double w){   /* avg += w * (own reach) * cur, for every player */
    if(WIZ_NW>0) for(int th=0;th<NTH;th++) for(int s=0;s<WIZ_NS;s++) avg[off_name(th)+s]+=w*cur[off_name(th)+s];
    for(int p=0;p<NP;p++) for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[p];pre++) for(int th=0;th<NTH;th++){
        double orr=(BRN[B].wiz && p==NP-1)?cur[off_name(th)+BRN[B].trump]:1.0; long o=off_bid(B,p,pre,th);
        for(int b=0;b<NB1;b++) avg[o+b]+=w*orr*cur[o+b]; }
#if R==2
    for(int p=0;p<NP;p++) for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++){ int pre=bc%PWB[p], bp=(bc/PWB[p])%NB1;
        for(int th=0;th<NTH;th++){ double orr=(BRN[B].wiz && p==NP-1)?cur[off_name(th)+BRN[B].trump]:1.0;
            orr*=cur[off_bid(B,p,pre,th)+bp]; if(orr==0) continue; double ww=w*orr;
            for(int prev=0;prev<PWT[p];prev++){ long o=off_play(B,bc,p,prev,th); avg[o]+=ww*cur[o]; avg[o+1]+=ww*cur[o+1]; } } }
#endif
}
static void random_table(double *S){ for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; double s=0;
        for(int a=0;a<I->nact;a++){ if((I->legal>>a)&1){ double x=-log(1e-12+rndu()); if(rndu()<0.3) x=0; S[I->off+a]=x; s+=x; } else S[I->off+a]=0; }
        if(s<=0){ int nl=__builtin_popcount(I->legal); for(int a=0;a<I->nact;a++) S[I->off+a]=((I->legal>>a)&1)?1.0/nl:0; }
        else for(int a=0;a<I->nact;a++) S[I->off+a]/=s; } }
static void uniform_table(double *S){ for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; int nl=__builtin_popcount(I->legal);
        for(int a=0;a<I->nact;a++) S[I->off+a]=((I->legal>>a)&1)?1.0/nl:0; } }

static void save_table(const char *fn,const double *S){ FILE *f=fopen(fn,"wb"); if(!f){ perror(fn); exit(1); }
    int hdr[8]={0x57495A31,WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NP,R,ZS}; fwrite(hdr,sizeof hdr,1,f); fwrite(&STOT,sizeof STOT,1,f);
    fwrite(S,sizeof(double),STOT,f); fclose(f); }
static double *load_table(const char *fn){ FILE *f=fopen(fn,"rb"); if(!f){ perror(fn); exit(1); }
    int hdr[8]; long st; if(fread(hdr,sizeof hdr,1,f)!=1||fread(&st,sizeof st,1,f)!=1){ fprintf(stderr,"bad file %s\n",fn); exit(1); }
    if(hdr[0]!=0x57495A31||hdr[1]!=WIZ_NS||hdr[2]!=WIZ_NR||hdr[3]!=WIZ_NW||hdr[4]!=WIZ_NJ||hdr[5]!=NP||hdr[6]!=R||st!=STOT){ fprintf(stderr,"table %s is for another game\n",fn); exit(1); }
    double *S=malloc(sizeof(double)*STOT); if(fread(S,sizeof(double),STOT,f)!=(size_t)STOT){ fprintf(stderr,"short file %s\n",fn); exit(1); }
    fclose(f); return S; }

/* ---------------- values, best responses ---------------- */
static double value_of(const double **Sp,int p,double *vroot){ Ctx c; memset(&c,0,sizeof c); c.mode=M_EVAL; c.trav=p; for(int i=0;i<NP;i++) c.S[i]=Sp[i]; return traverse(&c,vroot); }
/* single-pass exact best response of seat p against Sp[-p]; phase mask 7 = full BR; brout (optional) receives the BR strategy table */
static double br_value(const double **Sp,int p,int phase,double *brout,double *vroot){
    Ctx c; memset(&c,0,sizeof c); c.mode=M_BR; c.trav=p; c.brphase=phase; c.brout=brout; for(int i=0;i<NP;i++) c.S[i]=Sp[i];
    if(brout) memcpy(brout,Sp[p],sizeof(double)*STOT);
    brcur++; return traverse(&c,vroot); }
/* multi-pass best response (one pass per decision level, deepest first), optionally restricted to strategies that
   ignore the other players' bids when bidding (ign_bid) and/or when playing (ign_play). Sbr receives the strategy. */
static double br_multipass(const double **Sp,int p,int ign_bid,int ign_play,double *Sbr){
    memcpy(Sbr,Sp[p],sizeof(double)*STOT); double *qacc=malloc(sizeof(double)*STOT);
    for(int L=(R==2?2:1);L>=0;L--){
        if(L==0 && !(WIZ_NW>0 && p==NP-1)) continue;
        memset(qacc,0,sizeof(double)*STOT);
        Ctx c; memset(&c,0,sizeof c); c.mode=M_QACC; c.trav=p; c.qlevel=L; c.qacc=qacc; c.ign_bid=ign_bid; c.ign_play=ign_play;
        for(int i=0;i<NP;i++) c.S[i]=Sp[i]; c.S[p]=Sbr; traverse(&c,NULL);
        if(L==0) for(int th=0;th<NTH;th++){ long o=off_name(th); int best=0; for(int s=1;s<WIZ_NS;s++) if(qacc[o+s]>qacc[o+best]) best=s;
            for(int s=0;s<WIZ_NS;s++) Sbr[o+s]=(s==best); }
        if(L==1) for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[p];pre++) for(int th=0;th<NTH;th++){
            long o=off_bid(B,p,pre,th), a=off_bid(B,p,ign_bid?0:pre,th); int best=0; for(int b=1;b<NB1;b++) if(qacc[a+b]>qacc[a+best]) best=b;
            for(int b=0;b<NB1;b++) Sbr[o+b]=(b==best); }
#if R==2
        if(L==2) for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++){ int ownbc=((bc/PWB[p])%NB1)*PWB[p];
            for(int prev=0;prev<PWT[p];prev++) for(int th=0;th<NTH;th++){ int legal=LEGP[p][prev*NTH+th];
                long o=off_play(B,bc,p,prev,th), a=off_play(B,ign_play?ownbc:bc,p,prev,th); int best;
                if(legal==1) best=0; else if(legal==2) best=1; else best=(qacc[a+1]>qacc[a])?1:0;
                Sbr[o]=(best==0); Sbr[o+1]=(best==1); } }
#endif
    }
    free(qacc);
    const double *Sq[NP]; for(int i=0;i<NP;i++) Sq[i]=Sp[i]; Sq[p]=Sbr; return value_of(Sq,p,NULL);
}
typedef struct { double v[NP], br[NP], nc; } NCres;
static NCres nashconv(const double **Sp){ NCres r; r.nc=0; for(int p=0;p<NP;p++){ r.v[p]=value_of(Sp,p,NULL); r.br[p]=br_value(Sp,p,7,NULL,NULL); r.nc+=r.br[p]-r.v[p]; } return r; }
static NCres nashconv1(const double *S){ const double *Sp[NP]; for(int p=0;p<NP;p++) Sp[p]=S; return nashconv(Sp); }

/* ---------------- CFR ---------------- */
typedef struct { int algo; double alpha,beta,gamma; } Algo;   /* algo: 0 vanilla, 1 CFR+ (floor), 2 DCFR(alpha,beta) */
static void post_regrets(double *reg,int p,int t,const Algo *al){
    if(al->algo==0) return;
    double pa=1,nb=1; if(al->algo==2){ double ta=pow((double)t,al->alpha), tb=pow((double)t,al->beta); pa=ta/(ta+1); nb=tb/(tb+1); }
    for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; if(I->owner!=p) continue;
        for(int a=0;a<I->nact;a++){ double *r=&reg[I->off+a]; if(al->algo==1){ if(*r<0) *r=0; } else { *r*=(*r>0)?pa:nb; } } }
}

/* ---------------- per-deal enumeration (NP==3): statistics, PIMC ---------------- */
#if NP==3
typedef struct { uint8_t legal; uint8_t k[3]; } Outc;
static void deal_outcomes(int trump,const int *h,Outc *oc,int *leg1){
#if R==1
    wiz_trick t; wiz_trick_init(&t); for(int p=0;p<3;p++) wiz_trick_play(&t,HA[h[p]]);
    int w=wiz_trick_winner(&t,trump); oc[0].legal=1; for(int p=0;p<3;p++) oc[0].k[p]=(p==w); *leg1=1;
#else
    *leg1=0;
    for(int s=0;s<8;s++){ int c[3],o[3]; for(int p=0;p<3;p++){ int sp=(s>>p)&1; c[p]=sp?HB[h[p]]:HA[h[p]]; o[p]=sp?HA[h[p]]:HB[h[p]]; }
        wiz_trick t; wiz_trick_init(&t); int legal=1;
        for(int p=0;p<3;p++){ if(!((wiz_legal(HM[h[p]],t.led)>>c[p])&1)){ legal=0; break; } wiz_trick_play(&t,c[p]); if(p==1) *leg1|=1<<(s&3); }
        oc[s].legal=(uint8_t)legal; if(!legal) continue;
        int w1=wiz_trick_winner(&t,trump); wiz_trick t2; wiz_trick_init(&t2); for(int j=0;j<3;j++) wiz_trick_play(&t2,o[(w1+j)%3]);
        int w2=(w1+wiz_trick_winner(&t2,trump))%3; for(int p=0;p<3;p++) oc[s].k[p]=(uint8_t)((p==w1)+(p==w2)); }
#endif
}
#define FOR_DEALS(ub) for(int h0=0;h0<NH;h0++) if(!(HM[h0]&(ub))) for(int h1=0;h1<NH;h1++) if(!(HM[h1]&((ub)|HM[h0]))) \
                      for(int h2=0;h2<NH;h2++) if(!(HM[h2]&((ub)|HM[h0]|HM[h1])))
typedef struct { double ev[3], bidhist[3][NB1], sumhist[3*R+1], allhit, hit[3], nhit[4], trick[3][R+1], bt[3][NB1][R+1];
                 double evb[NBRMAX][3], wb[NBRMAX], sumhit[3*R+1]; } Stats;
static inline void st_finish(Stats *st,int Bb,double pr,const int *bid,const uint8_t *k){
    int nh=0; for(int p=0;p<3;p++){ int sc=wiz_score(bid[p],k[p]); st->ev[p]+=pr*sc; st->evb[Bb][p]+=pr*sc; int hh=(bid[p]==k[p]); nh+=hh;
        st->hit[p]+=pr*hh; st->trick[p][k[p]]+=pr; st->bt[p][bid[p]][k[p]]+=pr; }
    st->nhit[nh]+=pr; if(nh==3){ st->allhit+=pr; } st->wb[Bb]+=pr; }
/* exact statistics of a profile by enumeration of all deals; reachI[off] = total reach probability of each infoset */
/* REL / RELP are declared near the top of the file */   /* REL[k][(B*PWT[k]+prev)*NTH+th]=1 if, in some deal consistent with the play infoset, the owner's own
                             trick count depends on his card or on the later cards of trick 1 (structural payoff relevance) */
#if R==2
static void deal_rel_flags(void){   /* fills REL[] only (no strategies needed) */
    for(int k=0;k<3;k++){ if(!REL[k]) REL[k]=malloc((size_t)NBR*PWT[k]*NTH); memset(REL[k],0,(size_t)NBR*PWT[k]*NTH); }
    for(int B=0;B<NBR;B++){ uint32_t ub=1u<<BRN[B].u;
      FOR_DEALS(ub){ int h[3]={h0,h1,h2}; Outc oc[NSEQ]; int leg1; deal_outcomes(BRN[B].trump,h,oc,&leg1);
        int lo=9,hi=-1; for(int q=0;q<8;q++) if(oc[q].legal){ int v=oc[q].k[0]; if(v<lo) lo=v; if(v>hi) hi=v; }
        if(hi>lo) REL[0][((long)B*PWT[0])*NTH+TH[h0]]=1;
        for(int s0=0;s0<2;s0++){ int c0=s0?HB[h0]:HA[h0]; lo=9; hi=-1;
            for(int q=0;q<8;q++) if(oc[q].legal && (q&1)==s0){ int v=oc[q].k[1]; if(v<lo) lo=v; if(v>hi) hi=v; }
            if(hi>lo) REL[1][((long)B*PWT[1]+ctype(c0))*NTH+TH[h1]]=1;
            for(int s1=0;s1<2;s1++){ int c1=s1?HB[h1]:HA[h1]; lo=9; hi=-1;
                for(int q=0;q<8;q++) if(oc[q].legal && (q&3)==(s0|(s1<<1))){ int v=oc[q].k[2]; if(v<lo) lo=v; if(v>hi) hi=v; }
                if(hi>lo) REL[2][((long)B*PWT[2]+ctype(c0)+NT*ctype(c1))*NTH+TH[h2]]=1; } } } }
}
#endif
static void stats_pass(const double **S,Stats *st,double *reachI){
    memset(st,0,sizeof *st);
#if R==2
    for(int k=0;k<3;k++){ if(!REL[k]) REL[k]=malloc((size_t)NBR*PWT[k]*NTH); memset(REL[k],0,(size_t)NBR*PWT[k]*NTH); }
    if(!RELP) RELP=malloc(STOT); memset(RELP,0,STOT);
#endif
    for(int B=0;B<NBR;B++){ if(BRN[B].wiz && BRN[B].trump!=0) continue; uint32_t ub=1u<<BRN[B].u; int nb=BRN[B].wiz?WIZ_NS:1;
      FOR_DEALS(ub){ int h[3]={h0,h1,h2};
        for(int s=0;s<nb;s++){ int Bb=B+s; double wd=BRN[Bb].w/NDEALS;
            if(BRN[B].wiz){ long on=off_name(TH[h2]); if(reachI && s==0) reachI[on]+=wd; wd*=S[2][on+s]; if(wd==0) continue; }
            Outc oc[NSEQ]; int leg1; deal_outcomes(BRN[Bb].trump,h,oc,&leg1);
#if R==2
            int rl0=0, rl1[2]={0,0}, rl2[4]={0,0,0,0};
            { int lo=9,hi=-1; for(int q=0;q<8;q++) if(oc[q].legal){ int v=oc[q].k[0]; if(v<lo) lo=v; if(v>hi) hi=v; }
              if(hi>lo){ REL[0][((long)Bb*PWT[0])*NTH+TH[h0]]=1; rl0=1; }
              for(int s0=0;s0<2;s0++){ int c0=s0?HB[h0]:HA[h0]; lo=9; hi=-1;
                for(int q=0;q<8;q++) if(oc[q].legal && (q&1)==s0){ int v=oc[q].k[1]; if(v<lo) lo=v; if(v>hi) hi=v; }
                if(hi>lo){ REL[1][((long)Bb*PWT[1]+ctype(c0))*NTH+TH[h1]]=1; rl1[s0]=1; }
                for(int s1=0;s1<2;s1++){ int c1=s1?HB[h1]:HA[h1]; lo=9; hi=-1;
                  for(int q=0;q<8;q++) if(oc[q].legal && (q&3)==(s0|(s1<<1))){ int v=oc[q].k[2]; if(v<lo) lo=v; if(v>hi) hi=v; }
                  if(hi>lo){ REL[2][((long)Bb*PWT[2]+ctype(c0)+NT*ctype(c1))*NTH+TH[h2]]=1; rl2[s0|(s1<<1)]=1; } } } }
#endif
            long ob0=off_bid(Bb,0,0,TH[h0]); if(reachI) reachI[ob0]+=wd;
            for(int b0=0;b0<NB1;b0++){ double p0=wd*S[0][ob0+b0]; if(p0==0) continue;
              long ob1=off_bid(Bb,1,b0,TH[h1]); if(reachI) reachI[ob1]+=p0;
              for(int b1=0;b1<NB1;b1++){ double p1=p0*S[1][ob1+b1]; if(p1==0) continue;
                long ob2=off_bid(Bb,2,b0+NB1*b1,TH[h2]); if(reachI) reachI[ob2]+=p1;
                for(int b2=0;b2<NB1;b2++){ double pb=p1*S[2][ob2+b2]; if(pb==0) continue;
                  int bid[3]={b0,b1,b2}; st->bidhist[0][b0]+=pb; st->bidhist[1][b1]+=pb; st->bidhist[2][b2]+=pb; st->sumhist[b0+b1+b2]+=pb;
#if R==1
                  st_finish(st,Bb,pb,bid,oc[0].k); if(oc[0].k[0]==b0&&oc[0].k[1]==b1&&oc[0].k[2]==b2) st->sumhit[b0+b1+b2]+=pb;
#else
                  int bc=b0+NB1*b1+NB1*NB1*b2; long op0=off_play(Bb,bc,0,0,TH[h0]); if(reachI) reachI[op0]+=pb; if(rl0) RELP[op0]=1;
                  for(int s0=0;s0<2;s0++){ int c0=s0?HB[h0]:HA[h0]; double q0=pb*(DUPH[h0]?0.5*S[0][op0]:S[0][op0+s0]); if(q0==0) continue;
                    long op1=off_play(Bb,bc,1,ctype(c0),TH[h1]); if(reachI) reachI[op1]+=q0; if(rl1[s0]) RELP[op1]=1;
                    for(int s1=0;s1<2;s1++){ if(!((leg1>>(s0|(s1<<1)))&1)) continue; int c1=s1?HB[h1]:HA[h1];
                      double q1=q0*(DUPH[h1]?0.5*S[1][op1]:S[1][op1+s1]); if(q1==0) continue;
                      long op2=off_play(Bb,bc,2,ctype(c0)+NT*ctype(c1),TH[h2]); if(reachI) reachI[op2]+=q1; if(rl2[s0|(s1<<1)]) RELP[op2]=1;
                      for(int s2=0;s2<2;s2++){ int sq=s0|(s1<<1)|(s2<<2); if(!oc[sq].legal) continue;
                        double q2=q1*(DUPH[h2]?0.5*S[2][op2]:S[2][op2+s2]); if(q2==0) continue;
                        st_finish(st,Bb,q2,bid,oc[sq].k);
                        if(oc[sq].k[0]==b0&&oc[sq].k[1]==b1&&oc[sq].k[2]==b2) st->sumhit[b0+b1+b2]+=q2; } } }
#endif
                } } }
        } } }
}

/* PIMC: exhaustive perfect-information Monte Carlo. acc[off+a] = sum over all worlds (deals consistent with the infoset's
   own hand and with the legality of the public plays; uniform weights, no inference from bids or trump naming) of the
   acting player's max^n value after action a.  max^n: every player maximises his own round score, ties among a
   player's own-optimal moves are averaged uniformly; at bidding nodes the perfect-information game includes the
   remaining bids. */
#define TIE_EPS 1e-9
typedef struct { double v[3]; } V3;
static inline V3 maxn_pick(const V3 *cand,const int *ok,int n,int who){ double best=-1e300; for(int i=0;i<n;i++) if(ok[i]&&cand[i].v[who]>best) best=cand[i].v[who];
    V3 r={{0,0,0}}; int cnt=0; for(int i=0;i<n;i++) if(ok[i]&&cand[i].v[who]>=best-TIE_EPS){ for(int p=0;p<3;p++) r.v[p]+=cand[i].v[p]; cnt++; }
    for(int p=0;p<3;p++) r.v[p]/=cnt; return r; }
/* model==NULL: plain PIMC (uniform world weights).  model = a strategy table: "Bayesian" PIMC, every world is weighted by
   the probability that the OTHER players made their observed bids under `model` (the trump naming is not used for
   inference).  wsum[off] accumulates the total world weight of each infoset. */
static void pimc_pass(double *acc,const double *model,double *wsum){
    memset(acc,0,sizeof(double)*STOT); if(wsum) memset(wsum,0,sizeof(double)*STOT);
    for(int B=0;B<NBR;B++){ if(BRN[B].wiz && BRN[B].trump!=0) continue; uint32_t ub=1u<<BRN[B].u; int nb=BRN[B].wiz?WIZ_NS:1;
      FOR_DEALS(ub){ int h[3]={h0,h1,h2};
        for(int s=0;s<nb;s++){ int Bb=B+s; Outc oc[NSEQ]; int leg1; deal_outcomes(BRN[Bb].trump,h,oc,&leg1);
            V3 Vp[NBC]; double w0[NB1], w1[NB1][NB1], w2[NB1][NB1][NB1]; (void)w2;
            for(int b0=0;b0<NB1;b0++){ w0[b0]=model?model[off_bid(Bb,0,0,TH[h0])+b0]:1.0;
                for(int b1=0;b1<NB1;b1++){ w1[b0][b1]=model?model[off_bid(Bb,1,b0,TH[h1])+b1]:1.0;
                    for(int b2=0;b2<NB1;b2++) w2[b0][b1][b2]=model?model[off_bid(Bb,2,b0+NB1*b1,TH[h2])+b2]:1.0; } }
            for(int bc=0;bc<NBC;bc++){ int bid[3]={bc%NB1,(bc/NB1)%NB1,bc/(NB1*NB1)};
#if R==1
                for(int p=0;p<3;p++) Vp[bc].v[p]=wiz_score(bid[p],oc[0].k[p]);
#else
                double a0=w0[bid[0]], a1=w1[bid[0]][bid[1]], a2=w2[bid[0]][bid[1]][bid[2]];
                double ws0=a1*a2, ws1=a0*a2, ws2=a0*a1;     /* weight of this world for seat 0 / 1 / 2 */
                V3 v0[2]; int ok0[2]={1,1}; long op0=off_play(Bb,bc,0,0,TH[h0]); if(wsum) wsum[op0]+=ws0;
                for(int s0=0;s0<2;s0++){ int c0=s0?HB[h0]:HA[h0]; V3 v1[2]; int ok1[2]; memset(v1,0,sizeof v1);
                    long op1=off_play(Bb,bc,1,ctype(c0),TH[h1]); if(wsum) wsum[op1]+=ws1;
                    for(int s1=0;s1<2;s1++){ ok1[s1]=(leg1>>(s0|(s1<<1)))&1; if(!ok1[s1]) continue; int c1=s1?HB[h1]:HA[h1]; V3 v2[2]; int ok2[2]; memset(v2,0,sizeof v2);
                        long op2=off_play(Bb,bc,2,ctype(c0)+NT*ctype(c1),TH[h2]); if(wsum) wsum[op2]+=ws2;
                        for(int s2=0;s2<2;s2++){ int sq=s0|(s1<<1)|(s2<<2); ok2[s2]=oc[sq].legal; if(!ok2[s2]) continue;
                            for(int p=0;p<3;p++) v2[s2].v[p]=wiz_score(bid[p],oc[sq].k[p]);
                            acc[op2+(DUPH[h2]?0:s2)]+=ws2*v2[s2].v[2]; }
                        v1[s1]=maxn_pick(v2,ok2,2,2);
                        acc[op1+(DUPH[h1]?0:s1)]+=ws1*v1[s1].v[1]; }
                    v0[s0]=maxn_pick(v1,ok1,2,1);
                    acc[op0+(DUPH[h0]?0:s0)]+=ws0*v0[s0].v[0]; }
                Vp[bc]=maxn_pick(v0,ok0,2,0);
#endif
            }
            V3 X[NB1]; int okb[NB1]; for(int b=0;b<NB1;b++) okb[b]=1;
            long ob0=off_bid(Bb,0,0,TH[h0]); if(wsum) wsum[ob0]+=1;
            for(int b0=0;b0<NB1;b0++){ V3 W[NB1]; long ob1=off_bid(Bb,1,b0,TH[h1]); if(wsum) wsum[ob1]+=w0[b0];
                for(int b1=0;b1<NB1;b1++){ V3 c2[NB1]; long ob2=off_bid(Bb,2,b0+NB1*b1,TH[h2]); double ww=w0[b0]*w1[b0][b1]; if(wsum) wsum[ob2]+=ww;
                    for(int b2=0;b2<NB1;b2++){ c2[b2]=Vp[b0+NB1*b1+NB1*NB1*b2]; acc[ob2+b2]+=ww*c2[b2].v[2]; }
                    W[b1]=maxn_pick(c2,okb,NB1,2); acc[ob1+b1]+=w0[b0]*W[b1].v[1]; }
                X[b0]=maxn_pick(W,okb,NB1,1); acc[ob0+b0]+=X[b0].v[0]; }
            if(BRN[B].wiz){ V3 Y=maxn_pick(X,okb,NB1,0); acc[off_name(TH[h2])+s]+=Y.v[2]; if(wsum) wsum[off_name(TH[h2])]+=1; }
        } } }
}
static void argmax_table(const double *acc,double *S){   /* highest accumulated value, ties uniform */
    for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; double best=-1e300; int cnt=0;
        for(int a=0;a<I->nact;a++) if((I->legal>>a)&1){ if(acc[I->off+a]>best) best=acc[I->off+a]; }
        double tol=1e-9*(1+fabs(best));
        for(int a=0;a<I->nact;a++) if(((I->legal>>a)&1)&&acc[I->off+a]>=best-tol) cnt++;
        for(int a=0;a<I->nact;a++) S[I->off+a]=(((I->legal>>a)&1)&&acc[I->off+a]>=best-tol)?1.0/cnt:0; } }
#endif

/* ---------------- MYOPIC-H ---------------- */
/* pwt[ty] = probability that a card of type ty wins a trick made of itself and NP-1 other cards drawn uniformly without
   replacement from the cards other than itself and the upcard, with its position in the trick uniform (no follow-suit
   filtering: this is exactly the round-1 win probability averaged over seats). -1 if no card of that type is available. */
static void myopic_winprob(int B,double *pwt){
    int u=BRN[B].u, tr=BRN[B].trump;
    for(int ty=0;ty<NT;ty++){ pwt[ty]=-1; int c=-1; for(int x=0;x<NC;x++) if(x!=u && ctype(x)==ty){ c=x; break; } if(c<0) continue;
        double win=0,cnt=0;
        for(int pos=0;pos<NP;pos++){
#if NP==3
            for(int x=0;x<NC;x++){ if(x==u||x==c) continue; for(int y=0;y<NC;y++){ if(y==u||y==c||y==x) continue;
                int cs[3]; cs[pos]=c; cs[(pos+1)%3]=x; cs[(pos+2)%3]=y; wiz_trick t; wiz_trick_init(&t); for(int i=0;i<3;i++) wiz_trick_play(&t,cs[i]);
                win+=(wiz_trick_winner(&t,tr)==pos); cnt++; } }
#else
            for(int x=0;x<NC;x++){ if(x==u||x==c) continue; int cs[2]; cs[pos]=c; cs[1-pos]=x; wiz_trick t; wiz_trick_init(&t);
                wiz_trick_play(&t,cs[0]); wiz_trick_play(&t,cs[1]); win+=(wiz_trick_winner(&t,tr)==pos); cnt++; }
#endif
        }
        pwt[ty]=win/cnt; }
}
static inline int mkey(int ty,int trump){ if(ty==TJ) return 0; if(ty==TW) return 1000; return (wiz_suit(ty)==trump)?100+wiz_rank(ty):1+wiz_rank(ty); }
static double myopic_bidev(const double *pwt,int th,double *ev){   /* fills ev[0..R], returns max */
    double pa=pwt[THA[th]], P[R+1];
#if R==1
    P[0]=1-pa; P[1]=pa;
#else
    double pb=pwt[THB[th]]; P[0]=(1-pa)*(1-pb); P[1]=pa*(1-pb)+pb*(1-pa); P[2]=pa*pb;
#endif
    double best=-1e300; for(int b=0;b<NB1;b++){ ev[b]=0; for(int j=0;j<=R;j++) ev[b]+=P[j]*wiz_score(b,j); if(ev[b]>best) best=ev[b]; }
    return best;
}
static void myopic_table(double *S){
    uniform_table(S); static double pw[NBRMAX][NT];
    for(int B=0;B<NBR;B++) myopic_winprob(B,pw[B]);
    for(int B=0;B<NBR;B++) for(int th=0;th<NTH;th++){ if(pw[B][THA[th]]<0) continue;
#if R==2
        if(pw[B][THB[th]]<0) continue;
#endif
        double ev[NB1]; double best=myopic_bidev(pw[B],th,ev); int cnt=0; for(int b=0;b<NB1;b++) if(ev[b]>=best-1e-9) cnt++;
        for(int k=0;k<NP;k++) for(int pre=0;pre<PWB[k];pre++){ long o=off_bid(B,k,pre,th); for(int b=0;b<NB1;b++) S[o+b]=(ev[b]>=best-1e-9)?1.0/cnt:0; } }
    if(WIZ_NW>0) for(int th=0;th<NTH;th++){ double bs[WIZ_NS], best=-1e300; int ok=1;
        for(int s=0;s<WIZ_NS;s++){ int B=WIZB+s; if(pw[B][THA[th]]<0) ok=0;
#if R==2
            if(pw[B][THB[th]]<0) ok=0;
#endif
            if(!ok) break; double ev[NB1]; bs[s]=myopic_bidev(pw[B],th,ev); if(bs[s]>best) best=bs[s]; }
        if(!ok) continue; int cnt=0; for(int s=0;s<WIZ_NS;s++) if(bs[s]>=best-1e-9) cnt++;
        for(int s=0;s<WIZ_NS;s++) S[off_name(th)+s]=(bs[s]>=best-1e-9)?1.0/cnt:0; }
#if R==2
    for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++) for(int k=0;k<NP;k++) for(int prev=0;prev<PWT[k];prev++) for(int th=0;th<NTH;th++){
        int legal=LEGP[k][prev*NTH+th]; long o=off_play(B,bc,k,prev,th);
        if(legal!=3){ S[o]=(legal==1); S[o+1]=(legal==2); continue; }
        int need=(bc/PWB[k])%NB1, trump=BRN[B].trump; int ty[2]={THA[th],THB[th]}; int key[2]={mkey(ty[0],trump),mkey(ty[1],trump)}; int win[2]={1,1};
        if(k>0){ wiz_trick t; wiz_trick_init(&t); int pv=prev; for(int j=0;j<k;j++){ wiz_trick_play(&t,repcard(pv%NT)); pv/=NT; }
            for(int a=0;a<2;a++){ wiz_trick t2=t; wiz_trick_play(&t2,repcard(ty[a])); win[a]=(wiz_trick_winner(&t2,trump)==k); } }
        int pick; /* 0,1 or 2 = tie */
        if(k==0){ if(key[0]==key[1]) pick=2; else if(need>0) pick=(key[1]>key[0]); else pick=(key[1]<key[0]); }
        else if(need>0){ if(win[0]&&win[1]) pick=(key[0]==key[1])?2:(key[1]<key[0]); else if(win[0]) pick=0; else if(win[1]) pick=1;
                         else pick=(key[0]==key[1])?2:(key[1]<key[0]); }
        else { if(!win[0]&&!win[1]) pick=(key[0]==key[1])?2:(key[1]>key[0]); else if(!win[0]) pick=0; else if(!win[1]) pick=1;
               else pick=(key[0]==key[1])?2:(key[1]<key[0]); }
        if(pick==2){ S[o]=S[o+1]=0.5; } else { S[o]=(pick==0); S[o+1]=(pick==1); } }
#endif
}


/* documentation: the fixed card win probabilities used by MYOPIC-H, per upcard/trump branch */
static int cmd_mywin(void){
    printf("{\"branches\":[");
    for(int B=0;B<NBR;B++){ double pw[NT]; myopic_winprob(B,pw); printf("%s{\"upcard_type\":%d,\"trump\":%d,\"winprob_by_type\":[",B?",\n ":"",ctype(BRN[B].u),BRN[B].trump);
        for(int t=0;t<NT;t++) printf("%s%.4f",t?",":"",pw[t]); printf("]}"); }
    printf("]}\n"); return 0;
}

/* ---------------- dumps ---------------- */
static int consistent(int ut,int th,const int *pt,int np){ int cnt[NT]; memset(cnt,0,sizeof cnt); cnt[ut]++; cnt[THA[th]]++; if(THB[th]>=0) cnt[THB[th]]++;
    for(int i=0;i<np;i++) cnt[pt[i]]++; for(int t=0;t<NT;t++) if(cnt[t]>tmult(t)) return 0; return 1; }
/* CSV of all type-consistent infosets: phase,seat,u,t,h0,h1,b0,b1,b2,c0,c1,legal,p0,p1,p2,p3,reach */
static void dump_csv(const double *S,const double *reachI,double minreach,const char *fn){
    FILE *f=fopen(fn,"w"); if(!f){ perror(fn); exit(1); }
    fprintf(f,"phase,seat,u,t,h0,h1,b0,b1,b2,c0,c1,legal,p0,p1,p2,p3,reach,rel,relp\n");
    if(WIZ_NW>0) for(int th=0;th<NTH;th++){ if(!consistent(TW,th,NULL,0)) continue; long o=off_name(th); double rr=reachI?reachI[o]:0; if(reachI&&rr<minreach) continue;
        fprintf(f,"N,%d,%d,-1,%d,%d,-1,-1,-1,-1,-1,%d",NP-1,TW,THA[th],THB[th],(1<<WIZ_NS)-1);
        for(int a=0;a<4;a++) fprintf(f,",%.9g",a<WIZ_NS?S[o+a]:0.0); fprintf(f,",%.9g,1,1\n",rr); }
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[k];pre++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
        if(!consistent(ut,th,NULL,0)) continue; long o=off_bid(B,k,pre,th); double rr=reachI?reachI[o]:0; if(reachI&&rr<minreach) continue;
        int b[3]={-1,-1,-1}; int pv=pre; for(int j=0;j<k;j++){ b[j]=pv%NB1; pv/=NB1; }
        fprintf(f,"B,%d,%d,%d,%d,%d,%d,%d,%d,-1,-1,%d",k,ut,BRN[B].trump,THA[th],THB[th],b[0],b[1],b[2],(1<<NB1)-1);
        for(int a=0;a<4;a++) fprintf(f,",%.9g",a<NB1?S[o+a]:0.0); fprintf(f,",%.9g,1,1\n",rr); }
#if R==2
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++) for(int prev=0;prev<PWT[k];prev++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
        int pt[2]={-1,-1}; int pv=prev; for(int j=0;j<k;j++){ pt[j]=pv%NT; pv/=NT; }
        if(!consistent(ut,th,pt,k)) continue; long o=off_play(B,bc,k,prev,th); double rr=reachI?reachI[o]:0; if(reachI&&rr<minreach) continue;
        int b[3]={-1,-1,-1}; int bv=bc; for(int j=0;j<NP;j++){ b[j]=bv%NB1; bv/=NB1; }
        int rl=(NP==3&&REL[k])?REL[k][((long)B*PWT[k]+prev)*NTH+th]:1, rlp=RELP?RELP[o]:1;
        fprintf(f,"P,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.9g,%.9g,0,0,%.9g,%d,%d\n",k,ut,BRN[B].trump,THA[th],THB[th],b[0],b[1],b[2],pt[0],pt[1],LEGP[k][prev*NTH+th],S[o],S[o+1],rr,rl,rlp); }
#endif
    fclose(f);
}

/* ---------------- commands ---------------- */
static const char *arg(int argc,char **argv,const char *key,const char *def){ for(int i=2;i<argc-1;i++) if(!strcmp(argv[i],key)) return argv[i+1]; return def; }
static int flag(int argc,char **argv,const char *key){ for(int i=2;i<argc;i++) if(!strcmp(argv[i],key)) return 1; return 0; }
__attribute__((unused)) static void print_nc(FILE *f,const char *tag,NCres r){ fprintf(f,"%s NashConv=%.6f  values=",tag,r.nc); for(int p=0;p<NP;p++) fprintf(f,"%.5f ",r.v[p]);
    fprintf(f," BRgain="); for(int p=0;p<NP;p++) fprintf(f,"%.6f ",r.br[p]-r.v[p]); fprintf(f,"\n"); }

static int cmd_solve(int argc,char **argv){
    int iters=atoi(arg(argc,argv,"--iters","1000")), evalevery=atoi(arg(argc,argv,"--evalevery","50")); const char *an=arg(argc,argv,"--algo","cfr+");
    Algo al={1,1.5,0,1}; if(!strcmp(an,"cfr")){ al.algo=0; al.gamma=0; } else if(!strcmp(an,"cfr+")){ al.algo=1; al.gamma=1; }
    else if(!strcmp(an,"dcfr")){ al.algo=2; al.alpha=1.5; al.beta=0; al.gamma=2; } else if(!strcmp(an,"lcfr")){ al.algo=2; al.alpha=1; al.beta=1; al.gamma=1; }
    else { fprintf(stderr,"unknown algo\n"); return 1; }
    al.alpha=atof(arg(argc,argv,"--alpha","-1"))>=0?atof(arg(argc,argv,"--alpha","-1")):al.alpha;
    if(strcmp(arg(argc,argv,"--beta","x"),"x")) al.beta=atof(arg(argc,argv,"--beta","0"));
    if(strcmp(arg(argc,argv,"--gamma","x"),"x")) al.gamma=atof(arg(argc,argv,"--gamma","1"));
    uint64_t seed=strtoull(arg(argc,argv,"--seed","0"),NULL,10); double initk=atof(arg(argc,argv,"--initk","0"));
    double tlimit=atof(arg(argc,argv,"--timelimit","1e9")); const char *out=arg(argc,argv,"--out","run"); const char *ord=arg(argc,argv,"--order","012");
    int evalcur=!flag(argc,argv,"--nocur"); int resume=flag(argc,argv,"--resume"); double target=atof(arg(argc,argv,"--target","0"));
    int order[NP]; for(int p=0;p<NP;p++) order[p]=ord[p]-'0';
    double *reg=calloc(STOT,sizeof(double)), *cur=malloc(sizeof(double)*STOT), *avg=calloc(STOT,sizeof(double)), *tmp=malloc(sizeof(double)*STOT);
    char fn[512]; int it0=0; double cpu0=0, bestnc=1e300;
    snprintf(fn,sizeof fn,"%s.ckpt",out);
    if(resume){ FILE *f=fopen(fn,"rb"); if(f){ long st; if(fread(&st,sizeof st,1,f)==1&&st==STOT&&fread(&it0,sizeof it0,1,f)==1&&fread(&cpu0,sizeof cpu0,1,f)==1&&fread(&bestnc,sizeof bestnc,1,f)==1
            &&fread(reg,sizeof(double),STOT,f)==(size_t)STOT&&fread(avg,sizeof(double),STOT,f)==(size_t)STOT) fprintf(stderr,"resumed at iteration %d\n",it0); else { fprintf(stderr,"bad checkpoint\n"); return 1; } fclose(f); } }
    if(it0==0 && seed!=0){   /* random initial regrets: initk x (largest |instantaneous regret| at the infoset under uniform play) x U(0,1) */
        rseed(seed); uniform_table(cur);
        if(initk>0){ for(int p=0;p<NP;p++){ Ctx c; memset(&c,0,sizeof c); c.mode=M_CFR; c.trav=p; c.reg=reg; for(int i=0;i<NP;i++) c.S[i]=cur; traverse(&c,NULL); } }
        for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; double mx=0; for(int a=0;a<I->nact;a++) if(fabs(reg[I->off+a])>mx) mx=fabs(reg[I->off+a]);
            double sc=(initk>0)?initk*mx:1e-12; if(sc<=0) sc=1e-12;
            for(int a=0;a<I->nact;a++) reg[I->off+a]=((I->legal>>a)&1)?sc*rndu():0; } }
    rm_strategy(reg,cur,-1);
    snprintf(fn,sizeof fn,"%s.log.csv",out); FILE *lg=fopen(fn,(resume&&it0>0)?"a":"w");
    if(!(resume&&it0>0)){ fprintf(lg,"iter,cpu_sec,nc_avg"); for(int p=0;p<NP;p++) fprintf(lg,",v%d",p); for(int p=0;p<NP;p++) fprintf(lg,",gain%d",p);
        fprintf(lg,",nc_cur"); for(int p=0;p<NP;p++) fprintf(lg,",vcur%d",p); fprintf(lg,"\n"); }
    double c0=cpu(), w0=now(); int it;
    for(it=it0+1;it<=iters;it++){
        for(int pp=0;pp<NP;pp++){ int p=order[pp]; Ctx c; memset(&c,0,sizeof c); c.mode=M_CFR; c.trav=p; c.reg=reg; for(int i=0;i<NP;i++) c.S[i]=cur;
            traverse(&c,NULL); post_regrets(reg,p,it,&al); rm_strategy(reg,cur,p); }
        avg_update(cur,avg,pow((double)it,al.gamma));
        int stop=(now()-w0>tlimit);
        if(it%evalevery==0||it==iters||stop||it==1){
            normalize_table(avg,tmp); NCres ra=nashconv1(tmp); NCres rc; rc.nc=-1; for(int p=0;p<NP;p++) rc.v[p]=0;
            if(evalcur) rc=nashconv1(cur);
            double cs=cpu0+cpu()-c0;
            fprintf(lg,"%d,%.2f,%.6f",it,cs,ra.nc); for(int p=0;p<NP;p++) fprintf(lg,",%.5f",ra.v[p]); for(int p=0;p<NP;p++) fprintf(lg,",%.6f",ra.br[p]-ra.v[p]);
            fprintf(lg,",%.6f",rc.nc); for(int p=0;p<NP;p++) fprintf(lg,",%.5f",rc.v[p]); fprintf(lg,"\n"); fflush(lg);
            printf("it %5d cpu %7.1fs  nc_avg %.5f  nc_cur %.5f  v=",it,cs,ra.nc,rc.nc); for(int p=0;p<NP;p++) printf("%.4f ",ra.v[p]); printf("\n"); fflush(stdout);
            if(ra.nc<bestnc){ bestnc=ra.nc; snprintf(fn,sizeof fn,"%s.best.strat",out); save_table(fn,tmp); }
            if(evalcur && rc.nc<bestnc){ bestnc=rc.nc; snprintf(fn,sizeof fn,"%s.best.strat",out); save_table(fn,cur); }
            snprintf(fn,sizeof fn,"%s.avg.strat",out); save_table(fn,tmp);
            snprintf(fn,sizeof fn,"%s.ckpt.tmp",out); FILE *f=fopen(fn,"wb"); fwrite(&STOT,sizeof STOT,1,f); fwrite(&it,sizeof it,1,f); fwrite(&cs,sizeof cs,1,f); fwrite(&bestnc,sizeof bestnc,1,f);
            fwrite(reg,sizeof(double),STOT,f); fwrite(avg,sizeof(double),STOT,f); fclose(f); char fn2[512]; snprintf(fn2,sizeof fn2,"%s.ckpt",out); rename(fn,fn2);
            if(ra.nc<=target || (evalcur&&rc.nc>=0&&rc.nc<=target)) { printf("target reached\n"); break; }
        }
        if(stop){ printf("time limit reached at iteration %d\n",it); break; }
    }
    fclose(lg); printf("best NashConv found: %.6f\n",bestnc); return 0;
}

static int cmd_eval(int argc,char **argv){
    const double *Sp[NP]; if(argc<3){ fprintf(stderr,"eval strat [strat1 strat2] [--decomp]\n"); return 1; }
    int nf=0; for(int i=2;i<argc && nf<NP;i++){ if(argv[i][0]=='-') break; Sp[nf++]=load_table(argv[i]); }
    for(int p=nf;p<NP;p++) Sp[p]=Sp[0];
    NCres r=nashconv(Sp); printf("{\"nashconv\":%.8f,\"value\":[",r.nc); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",r.v[p]);
    printf("],\"br_value\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",r.br[p]); printf("],\"br_gain\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",r.br[p]-r.v[p]); printf("]");
    if(flag(argc,argv,"--decomp")){ printf(",\"br_gain_bidonly\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",br_value(Sp,p,3,NULL,NULL)-r.v[p]);
        printf("],\"br_gain_playonly\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",br_value(Sp,p,4,NULL,NULL)-r.v[p]); printf("]"); }
    if(flag(argc,argv,"--roots")){ printf(",\"roots\":["); int first=1; for(int p=0;p<NP;p++){ double vr[NBRMAX], br[NBRMAX]; value_of(Sp,p,vr); br_value(Sp,p,7,NULL,br);
        for(int B=0;B<NBR;B++){ if(BRN[B].wiz&&BRN[B].trump!=0) continue; printf("%s{\"seat\":%d,\"u\":%d,\"w\":%.6f,\"v\":%.6f,\"br\":%.6f}",first?"":",",p,BRN[B].u,BRN[B].w,vr[B],br[B]); first=0; } } printf("]"); }
    printf("}\n"); return 0;
}

static int cmd_base(int argc,char **argv){
    if(argc<4){ fprintf(stderr,"base random|myopic|pimc out.strat\n"); return 1; }
    double *S=malloc(sizeof(double)*STOT);
    if(!strcmp(argv[2],"random")) uniform_table(S);
    else if(!strcmp(argv[2],"myopic")) myopic_table(S);
#if NP==3
    else if(!strcmp(argv[2],"pimc")){ double *acc=malloc(sizeof(double)*STOT); double t=cpu(); pimc_pass(acc,NULL,NULL); argmax_table(acc,S); fprintf(stderr,"pimc pass %.1fs\n",cpu()-t); free(acc); }
    else if(!strcmp(argv[2],"pimcb")){   /* Bayesian PIMC: worlds weighted by the plain-PIMC probability of the other players' bids */
        double *acc=malloc(sizeof(double)*STOT), *S0=malloc(sizeof(double)*STOT), *ws=malloc(sizeof(double)*STOT); double t=cpu();
        pimc_pass(acc,NULL,NULL); argmax_table(acc,S0); pimc_pass(acc,S0,ws); argmax_table(acc,S); long nfb=0;
        for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; if(ws[I->off]<=0){ nfb++; for(int a=0;a<I->nact;a++) S[I->off+a]=S0[I->off+a]; } }
        fprintf(stderr,"bayesian pimc: 2 passes %.1fs; %ld table infosets without a positive-weight world keep the plain PIMC action\n",cpu()-t,nfb); free(acc); free(S0); free(ws); }
#endif
    else if(!strcmp(argv[2],"rand")){ rseed(strtoull(arg(argc,argv,"--seed","1"),NULL,10)); random_table(S); }
    else { fprintf(stderr,"unknown baseline\n"); return 1; }
    save_table(argv[3],S); return 0;
}

#if NP==3
static void print_stats_json(FILE *f,const Stats *st,const double *S,const double *reachI){
    fprintf(f,"{\"ev\":[%.6f,%.6f,%.6f],\n",st->ev[0],st->ev[1],st->ev[2]);
    fprintf(f," \"bid_dist\":["); for(int p=0;p<3;p++){ fprintf(f,"%s[",p?",":""); for(int b=0;b<NB1;b++) fprintf(f,"%s%.6f",b?",":"",st->bidhist[p][b]); fprintf(f,"]"); } fprintf(f,"],\n");
    fprintf(f," \"mean_bid\":["); for(int p=0;p<3;p++){ double m=0; for(int b=0;b<NB1;b++) m+=b*st->bidhist[p][b]; fprintf(f,"%s%.6f",p?",":"",m); } fprintf(f,"],\n");
    fprintf(f," \"sum_bids_dist\":["); for(int s=0;s<=3*R;s++) fprintf(f,"%s%.6f",s?",":"",st->sumhist[s]); fprintf(f,"],\n");
    double under=0,even=0,over=0; for(int s=0;s<=3*R;s++){ if(s<R) under+=st->sumhist[s]; else if(s==R) even+=st->sumhist[s]; else over+=st->sumhist[s]; }
    fprintf(f," \"underbid\":%.6f,\"evenbid\":%.6f,\"overbid\":%.6f,\n",under,even,over);
    fprintf(f," \"all_hit\":%.6f,\"hit\":[%.6f,%.6f,%.6f],\"nhit_dist\":[%.6f,%.6f,%.6f,%.6f],\n",st->allhit,st->hit[0],st->hit[1],st->hit[2],st->nhit[0],st->nhit[1],st->nhit[2],st->nhit[3]);
    fprintf(f," \"tricks_dist\":["); for(int p=0;p<3;p++){ fprintf(f,"%s[",p?",":""); for(int k=0;k<=R;k++) fprintf(f,"%s%.6f",k?",":"",st->trick[p][k]); fprintf(f,"]"); } fprintf(f,"],\n");
    fprintf(f," \"bid_tricks\":["); for(int p=0;p<3;p++){ fprintf(f,"%s[",p?",":""); for(int b=0;b<NB1;b++){ fprintf(f,"%s[",b?",":""); for(int k=0;k<=R;k++) fprintf(f,"%s%.6f",k?",":"",st->bt[p][b][k]); fprintf(f,"]"); } fprintf(f,"]"); } fprintf(f,"],\n");
    fprintf(f," \"by_upcard\":["); int first=1; for(int B=0;B<NBR;B++){ if(BRN[B].wiz&&BRN[B].trump!=0) continue; double w=0,e[3]={0,0,0}; int nb=BRN[B].wiz?WIZ_NS:1;
        for(int s=0;s<nb;s++){ w+=st->wb[B+s]; for(int p=0;p<3;p++) e[p]+=st->evb[B+s][p]; }
        fprintf(f,"%s{\"u\":%d,\"prob\":%.6f,\"ev\":[%.6f,%.6f,%.6f]}",first?"":",",BRN[B].u,w,e[0]/w,e[1]/w,e[2]/w); first=0; } fprintf(f,"]");
    if(reachI){   /* reach-weighted share of properly mixed decisions */
        double thr[3]={0.001,0.01,0.05}; fprintf(f,",\n \"mixed\":[");
        for(int ti=0;ti<3;ti++){ double num[3][3], den[3][3], dall[3][3], ent[3][3], nrel[3][3], drel[3][3], nrp[3][3], drp[3][3]; memset(num,0,sizeof num); memset(den,0,sizeof den); memset(dall,0,sizeof dall); memset(ent,0,sizeof ent); memset(nrel,0,sizeof nrel); memset(drel,0,sizeof drel); memset(nrp,0,sizeof nrp); memset(drp,0,sizeof drp);
            for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; double r=reachI[I->off]; if(r<=0) continue; dall[I->owner][I->level]+=r; if(__builtin_popcount(I->legal)<2) continue;
                double mx=0,e=0; for(int a=0;a<I->nact;a++){ double pr=S[I->off+a]; if(pr>mx) mx=pr; if(pr>0) e-=pr*log(pr); }
                int rel=1, relp=1;
#if R==2
                if(I->level==2) relp=RELP[I->off];
                if(I->level==2){ int k=I->owner; long idx=(I->off-OFF_PLAY[k])/2; int th=(int)(idx%NTH); idx/=NTH; int prev=(int)(idx%PWT[k]); idx/=PWT[k]; int B=(int)(idx/NBC);
                    rel=REL[k][((long)B*PWT[k]+prev)*NTH+th]; }
#endif
                den[I->owner][I->level]+=r; if(mx<1-thr[ti]) num[I->owner][I->level]+=r; ent[I->owner][I->level]+=r*e;
                if(rel){ drel[I->owner][I->level]+=r; if(mx<1-thr[ti]) nrel[I->owner][I->level]+=r; }
                if(relp){ drp[I->owner][I->level]+=r; if(mx<1-thr[ti]) nrp[I->owner][I->level]+=r; } }
            fprintf(f,"%s{\"thr\":%.3f,\"by_seat_level\":[",ti?",":"",thr[ti]);
            for(int p=0;p<3;p++) for(int l=0;l<3;l++) fprintf(f,"%s{\"seat\":%d,\"level\":%d,\"reach_all\":%.6f,\"reach_choice\":%.6f,\"reach_mixed\":%.6f,\"reach_choice_relevant\":%.6f,\"reach_mixed_relevant\":%.6f,\"reach_choice_relevant_onpath\":%.6f,\"reach_mixed_relevant_onpath\":%.6f,\"entropy\":%.6f}",(p||l)?",":"",p,l,dall[p][l],den[p][l],num[p][l],drel[p][l],nrel[p][l],drp[p][l],nrp[p][l],ent[p][l]);
            fprintf(f,"]}"); }
        fprintf(f,"]"); }
    fprintf(f,"}\n");
}
static int cmd_stats(int argc,char **argv){
    if(argc<3){ fprintf(stderr,"stats strat [strat1 strat2] [--json f] [--csv f --minreach x]\n"); return 1; }
    const double *Sp[3]; int nf=0; for(int i=2;i<argc && nf<3;i++){ if(argv[i][0]=='-') break; Sp[nf++]=load_table(argv[i]); } for(int p=nf;p<3;p++) Sp[p]=Sp[0];
    Stats st; double *reachI=calloc(STOT,sizeof(double)); stats_pass(Sp,&st,reachI);
    const char *jf=arg(argc,argv,"--json",NULL); FILE *f=jf?fopen(jf,"w"):stdout; print_stats_json(f,&st,Sp[0],reachI); if(jf) fclose(f);
    const char *cf=arg(argc,argv,"--csv",NULL); if(cf) dump_csv(Sp[0],reachI,atof(arg(argc,argv,"--minreach","1e-9")),cf);
    return 0;
}
/* reach-weighted L1 distance between two profiles, per seat and level; weights = mean of the two reach measures.
   The play level is also split into infosets whose choice is payoff-relevant on the path of A or B, and the rest. */
static int cmd_dist(int argc,char **argv){
    if(argc<4){ fprintf(stderr,"dist A.strat B.strat\n"); return 1; }
    const double *A=load_table(argv[2]), *Bt=load_table(argv[3]); const double *Sa[3]={A,A,A}, *Sb[3]={Bt,Bt,Bt};
    Stats sa,sb; double *ra=calloc(STOT,sizeof(double)), *rb=calloc(STOT,sizeof(double)); uint8_t *rpa=calloc(STOT,1);
    stats_pass(Sa,&sa,ra); if(RELP) memcpy(rpa,RELP,STOT); stats_pass(Sb,&sb,rb);
    double num[3][4], den[3][4]; memset(num,0,sizeof num); memset(den,0,sizeof den);
    for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; double w=0.5*(ra[I->off]+rb[I->off]); if(w<=0) continue; double d=0; for(int a=0;a<I->nact;a++) d+=fabs(A[I->off+a]-Bt[I->off+a]);
        num[I->owner][I->level]+=w*d; den[I->owner][I->level]+=w;
        if(I->level==2 && RELP && (RELP[I->off]||rpa[I->off])){ num[I->owner][3]+=w*d; den[I->owner][3]+=w; } }
    printf("{\"evA\":[%.6f,%.6f,%.6f],\"evB\":[%.6f,%.6f,%.6f],\"l1\":[",sa.ev[0],sa.ev[1],sa.ev[2],sb.ev[0],sb.ev[1],sb.ev[2]);
    double tn=0,td=0; int first=1;
    for(int p=0;p<3;p++) for(int l=0;l<4;l++){ if(den[p][l]<=0) continue; printf("%s{\"seat\":%d,\"level\":%d,\"l1\":%.6f,\"weight\":%.6f}",first?"":",",p,l,num[p][l]/den[p][l],den[p][l]); first=0; if(l<3){ tn+=num[p][l]; td+=den[p][l]; } }
    double bn=0,bd=0,pn=0,pd=0,rn=0,rd=0; for(int p=0;p<3;p++){ bn+=num[p][0]+num[p][1]; bd+=den[p][0]+den[p][1]; pn+=num[p][2]; pd+=den[p][2]; rn+=num[p][3]; rd+=den[p][3]; }
    printf("],\"l1_all\":%.6f,\"l1_bidding\":%.6f,\"l1_play\":%.6f,\"l1_play_relevant_onpath\":%.6f,\"l1_play_other\":%.6f}\n",tn/td,bn/bd,pd>0?pn/pd:0,rd>0?rn/rd:0,(pd-rd)>0?(pn-rn)/(pd-rd):0); return 0;
}

#endif

#if NP==3
/* agreement of profile A with strategy B: sum_I reachA(I) sum_a A(a|I) B(a|I) / sum_I reachA(I), over infosets with >= 2 legal actions */
static int cmd_agree(int argc,char **argv){
    if(argc<4){ fprintf(stderr,"agree A.strat B.strat\n"); return 1; }
    const double *A=load_table(argv[2]), *Bt=load_table(argv[3]); const double *Sa[3]={A,A,A};
    Stats sa; double *ra=calloc(STOT,sizeof(double)); stats_pass(Sa,&sa,ra);
    double num[3][3], den[3][3], numr[3][3], denr[3][3]; memset(num,0,sizeof num); memset(den,0,sizeof den); memset(numr,0,sizeof numr); memset(denr,0,sizeof denr);
    for(long i=0;i<NIS;i++){ IS *I=&ISL[i]; double w=ra[I->off]; if(w<=0||__builtin_popcount(I->legal)<2) continue; double d=0; for(int a=0;a<I->nact;a++) d+=A[I->off+a]*Bt[I->off+a];
        num[I->owner][I->level]+=w*d; den[I->owner][I->level]+=w;
        int relp=1;
#if R==2
        if(I->level==2) relp=RELP[I->off];
#endif
        if(relp){ numr[I->owner][I->level]+=w*d; denr[I->owner][I->level]+=w; } }
    printf("{\"rows\":["); int first=1;
    for(int p=0;p<3;p++) for(int l=0;l<3;l++){ if(den[p][l]<=0) continue;
        printf("%s{\"seat\":%d,\"level\":%d,\"agreement\":%.6f,\"weight\":%.6f,\"agreement_relevant_onpath\":%.6f,\"weight_relevant_onpath\":%.6f}",first?"":",",p,l,num[p][l]/den[p][l],den[p][l],denr[p][l]>0?numr[p][l]/denr[p][l]:0,denr[p][l]); first=0; }
    printf("]}\n"); return 0;
}
#endif

#if NP==3
/* sizes: deals, terminal histories (id level, all upcards), type-level information sets */
static int cmd_count(int skipdeals){
    double deals=0, term=0, term_canon=0;
    for(int B=0;B<NBR && !skipdeals;B++){ if(BRN[B].wiz && BRN[B].trump!=0) continue; uint32_t ub=1u<<BRN[B].u; int nb=BRN[B].wiz?WIZ_NS:1;
        double mult=BRN[B].w*NC;   /* number of upcard ids represented by this root */
        double nd=0, nt=0;
        FOR_DEALS(ub){ int h[3]={h0,h1,h2}; nd++;
            for(int s=0;s<nb;s++){ Outc oc[NSEQ]; int leg1; deal_outcomes(BRN[B+s].trump,h,oc,&leg1); int ns=0; for(int q=0;q<NSEQ;q++) ns+=oc[q].legal; nt+=(double)ns*NBC; } }
        deals+=nd*mult; term+=nt*mult; term_canon+=nt; }
    long nis[3][NP], nis_full[3][NP]; memset(nis,0,sizeof nis); memset(nis_full,0,sizeof nis_full);
    if(WIZ_NW>0) for(int th=0;th<NTH;th++) if(consistent(TW,th,NULL,0)){ nis[0][NP-1]++; nis_full[0][NP-1]++; }
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[k];pre++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
        if(!consistent(ut,th,NULL,0)) continue; nis[1][k]++; nis_full[1][k]+=(BRN[B].u<NSU)?WIZ_NS:1; }
#if R==2
    long nchoice[NP]; memset(nchoice,0,sizeof nchoice);
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++) for(int prev=0;prev<PWT[k];prev++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
        int pt[2]={-1,-1}; int pv=prev; for(int j=0;j<k;j++){ pt[j]=pv%NT; pv/=NT; }
        if(!consistent(ut,th,pt,k)) continue; nis[2][k]++; nis_full[2][k]+=(BRN[B].u<NSU)?WIZ_NS:1; if(LEGP[k][prev*NTH+th]==3) nchoice[k]++; }
#endif
    printf("{\"deals\":%.0f,\"terminal_histories\":%.0f,\"terminal_histories_canonical_roots\":%.0f,\n \"infosets_canonical\":{\"name\":[%ld,%ld,%ld],\"bid\":[%ld,%ld,%ld],\"play\":[%ld,%ld,%ld]},\n",
        deals,term,term_canon,nis[0][0],nis[0][1],nis[0][2],nis[1][0],nis[1][1],nis[1][2],nis[2][0],nis[2][1],nis[2][2]);
    long tc=0,tf=0; for(int l=0;l<3;l++) for(int p=0;p<NP;p++){ tc+=nis[l][p]; tf+=nis_full[l][p]; }
    printf(" \"infosets_full_game\":{\"name\":[%ld,%ld,%ld],\"bid\":[%ld,%ld,%ld],\"play\":[%ld,%ld,%ld]},\n \"infosets_canonical_total\":%ld,\"infosets_full_game_total\":%ld",
        nis_full[0][0],nis_full[0][1],nis_full[0][2],nis_full[1][0],nis_full[1][1],nis_full[1][2],nis_full[2][0],nis_full[2][1],nis_full[2][2],tc,tf);
#if R==2
    printf(",\n \"play_infosets_with_two_legal_cards_canonical\":[%ld,%ld,%ld]",nchoice[0],nchoice[1],nchoice[2]);
#endif
    printf("}\n"); return 0;
}
#endif

/* cross-play: one B-player among A-players (each seat) and one A-player among B-players */
static int cmd_cross(int argc,char **argv){
    if(argc<4){ fprintf(stderr,"cross A.strat B.strat\n"); return 1; }
    const double *A=load_table(argv[2]), *Bt=load_table(argv[3]); const double *Sp[NP];
    printf("{\"allA\":["); for(int p=0;p<NP;p++) Sp[p]=A; for(int p=0;p<NP;p++) printf("%s%.6f",p?",":"",value_of(Sp,p,NULL));
    printf("],\"allB\":["); for(int p=0;p<NP;p++) Sp[p]=Bt; for(int p=0;p<NP;p++) printf("%s%.6f",p?",":"",value_of(Sp,p,NULL));
    printf("],\n \"oneB_amongA\":["); for(int s=0;s<NP;s++){ for(int p=0;p<NP;p++) Sp[p]=A; Sp[s]=Bt; printf("%s{\"seat\":%d,\"values\":[",s?",":"",s); for(int p=0;p<NP;p++) printf("%s%.6f",p?",":"",value_of(Sp,p,NULL)); printf("]}"); }
    printf("],\n \"oneA_amongB\":["); for(int s=0;s<NP;s++){ for(int p=0;p<NP;p++) Sp[p]=Bt; Sp[s]=A; printf("%s{\"seat\":%d,\"values\":[",s?",":"",s); for(int p=0;p<NP;p++) printf("%s%.6f",p?",":"",value_of(Sp,p,NULL)); printf("]}"); }
    printf("]}\n"); return 0;
}
/* inference: best response of a player who cannot condition on the other players' bids */
static int cmd_infer(int argc,char **argv){
    if(argc<3){ fprintf(stderr,"infer strat\n"); return 1; }
    const double *S=load_table(argv[2]); const double *Sp[NP]; for(int p=0;p<NP;p++) Sp[p]=S; double *Sbr=malloc(sizeof(double)*STOT);
    printf("{\"rows\":[");
    for(int p=0;p<NP;p++){ double v=value_of(Sp,p,NULL), br=br_value(Sp,p,7,NULL,NULL);
        double b00=br_multipass(Sp,p,0,0,Sbr), b11=br_multipass(Sp,p,1,1,Sbr), b10=br_multipass(Sp,p,1,0,Sbr), b01=br_multipass(Sp,p,0,1,Sbr);
        printf("%s{\"seat\":%d,\"value\":%.6f,\"br\":%.6f,\"br_multipass\":%.6f,\"br_ignore_bids_all\":%.6f,\"br_ignore_bids_when_bidding\":%.6f,\"br_ignore_bids_when_playing\":%.6f}",p?",\n ":"",p,v,br,b00,b11,b10,b01); }
    printf("]}\n"); return 0;
}
static int cmd_dump(int argc,char **argv){ if(argc<4){ fprintf(stderr,"dump strat out.csv\n"); return 1; } dump_csv(load_table(argv[2]),NULL,0,argv[3]); return 0; }
static int cmd_brdump(int argc,char **argv){   /* write the best-response strategy of seat p against a profile */
    if(argc<5){ fprintf(stderr,"brdump strat seat out.strat\n"); return 1; } const double *S=load_table(argv[2]); int p=atoi(argv[3]);
    const double *Sp[NP]; for(int i=0;i<NP;i++) Sp[i]=S; double *bo=malloc(sizeof(double)*STOT); double v=br_value(Sp,p,7,bo,NULL); save_table(argv[4],bo); printf("br value %.8f\n",v); return 0; }

static int cmd_selftest(int argc,char **argv){
    (void)argc; (void)argv; int bad=0; double *A=malloc(sizeof(double)*STOT), *Bt=malloc(sizeof(double)*STOT), *Cc=malloc(sizeof(double)*STOT), *bo=malloc(sizeof(double)*STOT);
    for(int trial=0;trial<3;trial++){ rseed(100+trial); random_table(A); random_table(Bt); random_table(Cc);
        const double *Sp[NP]; Sp[0]=A; Sp[1]=Bt; if(NP==3) Sp[NP-1]=Cc;
        double v[NP], sum=0; for(int p=0;p<NP;p++){ v[p]=value_of(Sp,p,NULL); sum+=v[p]; }
        printf("trial %d values:",trial); for(int p=0;p<NP;p++) printf(" %.10f",v[p]); printf("\n");
#if ZS
        if(fabs(sum)>1e-9){ printf("  FAIL zero-sum check %.3e\n",sum); bad++; }
#endif
#if NP==3
        Stats st; stats_pass(Sp,&st,NULL);
        for(int p=0;p<3;p++) if(fabs(st.ev[p]-v[p])>1e-9){ printf("  FAIL seat %d: vectorised %.12f vs per-deal %.12f\n",p,v[p],st.ev[p]); bad++; }
        double tot=0; for(int s=0;s<=3*R;s++) tot+=st.sumhist[s]; if(fabs(tot-1)>1e-9){ printf("  FAIL total probability %.12f\n",tot); bad++; }
#endif
        for(int p=0;p<NP;p++){ double b1=br_value(Sp,p,7,bo,NULL); const double *Sq[NP]; for(int i=0;i<NP;i++) Sq[i]=Sp[i]; Sq[p]=bo; double b2=value_of(Sq,p,NULL);
            double b3=br_multipass(Sp,p,0,0,bo); double bb=br_value(Sp,p,3,NULL,NULL), bp=br_value(Sp,p,4,NULL,NULL);
            double r11=br_multipass(Sp,p,1,1,bo);
            printf("  seat %d: value %.8f  BR %.8f  (BR strategy re-evaluated %.8f, multipass %.8f)  bid-only BR %.8f  play-only BR %.8f  bid-blind BR %.8f\n",p,v[p],b1,b2,b3,bb,bp,r11);
            if(fabs(b1-b2)>1e-9||fabs(b1-b3)>1e-9){ printf("  FAIL BR consistency\n"); bad++; }
            if(b1<v[p]-1e-12||bb<v[p]-1e-12||bp<v[p]-1e-12||bb>b1+1e-12||bp>b1+1e-12||r11>b1+1e-12){ printf("  FAIL BR ordering\n"); bad++; } }
    }
    printf(bad?"SELFTEST FAILED (%d)\n":"SELFTEST OK (%d failures)\n",bad); return bad!=0;
}

int main(int argc,char **argv){
    init_all();
#if NP==3 && R==2
    if(getenv("WZ_TIEBREAK")) apply_tiebreak(atoi(getenv("WZ_TIEBREAK")));
#endif
    if(argc<2){ fprintf(stderr,"usage: %s info|count|solve|eval|base|stats|dist|agree|cross|infer|dump|brdump|selftest ...\n",argv[0]); return 1; }
    if(!strcmp(argv[1],"info")){ double nd=0; nd=NDEALS*NC; printf("{\"NS\":%d,\"NR\":%d,\"NW\":%d,\"NJ\":%d,\"cards\":%d,\"players\":%d,\"round\":%d,\"zero_sum\":%d,\"deals\":%.0f,\"deals_per_upcard\":%.0f,\"type_hands\":%d,\"id_hands\":%d,\"branches\":%d,\"table_entries\":%ld,\"table_infosets\":%ld}\n",
        WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NC,NP,R,ZS,nd,NDEALS,NTH,NH,NBR,STOT,NIS); return 0; }
    if(!strcmp(argv[1],"solve")) return cmd_solve(argc,argv);
    if(!strcmp(argv[1],"eval")) return cmd_eval(argc,argv);
    if(!strcmp(argv[1],"base")) return cmd_base(argc,argv);
    if(!strcmp(argv[1],"cross")) return cmd_cross(argc,argv);
    if(!strcmp(argv[1],"infer")) return cmd_infer(argc,argv);
    if(!strcmp(argv[1],"dump")) return cmd_dump(argc,argv);
    if(!strcmp(argv[1],"brdump")) return cmd_brdump(argc,argv);
    if(!strcmp(argv[1],"selftest")) return cmd_selftest(argc,argv);
    if(!strcmp(argv[1],"mywin")) return cmd_mywin();
#if NP==3
    if(!strcmp(argv[1],"stats")) return cmd_stats(argc,argv);
    if(!strcmp(argv[1],"count")) return cmd_count(argc>2);   /* any extra argument: infoset counts only */
    if(!strcmp(argv[1],"agree")) return cmd_agree(argc,argv);
    if(!strcmp(argv[1],"dist")) return cmd_dist(argc,argv);
#endif
    fprintf(stderr,"unknown command %s\n",argv[1]); return 1;
}
