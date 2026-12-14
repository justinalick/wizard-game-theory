/* mz.c -- small Wizard, 3 players, any hand size R, with or without a turned-up card.
 *
 * Public-tree traversal with private hand vectors: exact evaluation, exact best response, CFR (linear / DCFR),
 * baselines (uniform, static heuristic, open-hand search "pimc", bid-weighted "pimcb"), statistics.
 * All rule logic (legal cards, trick winner, score) comes from wizard.h (copy of ../../shared/wizard.h).
 *
 * Compile: gcc -O3 -march=native -DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1 -DR=3 mz.c -o m9r3 -lm
 * Requires WIZ_NW <= 2, WIZ_NJ <= 1, WIZ_NC <= 16.  LAST round (3*R == WIZ_NC): no turned-up card, no trump.
 *
 * GAME
 *  Chance: the turned-up card, then a uniform deal of R cards to each seat (by physical card id).
 *  Roots: suited turn-up of suit 0, rank q (weight NS/NC each; other suits are the same game with suits relabelled),
 *         Wizard turn-up (weight NW/NC; dealer = seat 2 names a suit), Jester turn-up (weight NJ/NC, no trump);
 *         or the single LAST root.
 *  Seat 0 bids first and leads; seat 2 is the dealer.
 *  Information sets are by card TYPE: the Wizards are indistinguishable.  The traversal is by physical card id and
 *  strategies are tied through a trie keyed by the type sequence of public actions and by the canonical hand.
 *  A player holding both Wizards who plays "a Wizard" plays either physical Wizard with probability 1/2; this keeps the
 *  physical tree symmetric under swapping the Wizards, so that the physical copies of a type-level information set have
 *  identical counterfactual values and a best response computed copy by copy equals the type-level best response.
 *
 * VALUES
 *  For traverser i the recursion returns, for each of i's hands h consistent with the public history,
 *     v(h) = sum over the other players' hands (disjoint) and continuations of
 *            P(deal) * reach_j * reach_k * P(continuation | profile) * utility_i.
 *  Sum over h at the root = expected utility of seat i.  Best response: max over actions at i's own nodes.
 *  The last trick is forced (one card each) and is evaluated in closed form at the node before it.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <time.h>
#ifdef __BMI2__
#include <immintrin.h>
#endif
#include "wizard.h"
#ifndef R
#define R 2
#endif
#define NC WIZ_NC
#define NSU WIZ_NSUITED
#define LAST (3*R==NC)
#define NT (NSU+2)
#define TW NSU
#define TJ (NSU+1)
#define W1 NSU
#define ALLC ((uint32_t)((1u<<NC)-1))
#define WMASK ((uint32_t)(((1u<<WIZ_NW)-1)<<NSU))
#define NA ((R+1)>WIZ_NS?(R+1):WIZ_NS)
#define MAXD (3*R+6)
#define PC(x) __builtin_popcount(x)
#define CTZ(x) __builtin_ctz(x)
#if WIZ_NW>2 || WIZ_NJ>1 || WIZ_NC>16
#error unsupported deck
#endif

static double cpu(void){ return (double)clock()/CLOCKS_PER_SEC; }
static uint64_t rs[2]={0x9E3779B97F4A7C15ULL,0xD1B54A32D192ED03ULL};
static inline uint64_t rnd64(void){ uint64_t a=rs[0],b=rs[1]; rs[0]=b; a^=a<<23; rs[1]=a^b^(a>>17)^(b>>26); return rs[1]+b; }
static inline double rndu(void){ return (rnd64()>>11)*(1.0/9007199254740992.0); }
static void rseed(uint64_t s){ rs[0]=0x9E3779B97F4A7C15ULL^(s*0xBF58476D1CE4E5B9ULL); rs[1]=0xD1B54A32D192ED03ULL+s; for(int i=0;i<20;i++) rnd64(); }

static inline int ctype(int c){ return c<NSU ? c : (wiz_is_wizard(c) ? TW : TJ); }
static inline uint32_t canon(uint32_t h){ uint32_t w=h&WMASK; if(!w) return h; return (h&~WMASK)|(PC(w)>=2?WMASK:(1u<<W1)); }
static inline int slotof(uint32_t h,int c){ int cc=wiz_is_wizard(c)?W1:c; return PC(canon(h)&((1u<<cc)-1)); }
static inline int isdw(uint32_t h){ return WIZ_NW==2 && (h&WMASK)==WMASK; }
static inline uint32_t pextu(uint32_t x,uint32_t m){
#ifdef __BMI2__
    return _pext_u32(x,m);
#else
    uint32_t r=0; int k=0; while(m){ int b=CTZ(m); if((x>>b)&1) r|=1u<<k; k++; m&=m-1; } return r;
#endif
}
static inline uint32_t legalc(uint32_t h,int led){ return (uint32_t)wiz_legal((wiz_set)h,led); }

/* ---------------- tables ---------------- */
static int BINOM[20][20]; static uint32_t *RK; static int MAXH;
static uint8_t WT[5][16][16][16];
typedef struct { int u, trump, wiz; double w; } Branch;
static Branch BRN[16]; static int NBR, WIZB=-1;
typedef struct { int B0, wiz; uint32_t U0; double w, ndeals; } Root;
static Root ROOTS[8]; static int NROOT;
static double PW[16][16];   /* static card values of the heuristic, per branch */

/* trie of public type sequences; strategy rows per node */
static int NN=0, NNCAP=0; static uint32_t *NOFF, *NSIZE; static int32_t *NCH; static uint8_t *NACT_; static int32_t ROOTN[8];
static size_t TOT=0, CAP=0; static double *REG, *TAB, *TABP, *ACC, *WSUM, *TAB0; static uint8_t *TCH;
static int USE_TRIE=1; static double RINIT=0;
static void die(const char*m){ fprintf(stderr,"FATAL: %s\n",m); exit(1); }
static int getnode(int pn,int pi,int size,int nact,int create){
    if(!USE_TRIE) return -1;
    int32_t cur=(pn==-2)?ROOTN[pi]:NCH[(size_t)pn*NT+pi];
    if(cur>=0||!create) return cur;
    if(NN==NNCAP){ int nc=NNCAP?NNCAP*2:1<<16; NOFF=realloc(NOFF,sizeof(uint32_t)*nc); NSIZE=realloc(NSIZE,sizeof(uint32_t)*nc);
        NACT_=realloc(NACT_,nc); NCH=realloc(NCH,sizeof(int32_t)*(size_t)nc*NT); if(!NOFF||!NSIZE||!NACT_||!NCH) die("node memory");
        memset(NCH+(size_t)NNCAP*NT,0xff,sizeof(int32_t)*(size_t)(nc-NNCAP)*NT); NNCAP=nc; }
    int id=NN++; NOFF[id]=(uint32_t)TOT; NSIZE[id]=(uint32_t)size; NACT_[id]=(uint8_t)nact;
    if(TOT+(size_t)size>CAP) die("table capacity exceeded (raise MZ_CAP)");
    if(RINIT>0&&REG) for(int e=0;e<size;e++) REG[TOT+e]=RINIT*rndu();
    TOT+=size;
    if(pn==-2) ROOTN[pi]=id; else NCH[(size_t)pn*NT+pi]=id;
    return id;
}

typedef struct { int B, trump, bid[3], tr[3], leader, tn, led, tc[3], left, nseq; uint8_t seq[3*R+1]; uint32_t U; double cw; } PS;
static inline void advance(PS*s,int c){
    s->U^=1u<<c; s->tc[s->tn++]=c; s->seq[s->nseq++]=(uint8_t)ctype(c);
    if(s->led==WIZ_LED_NONE && !wiz_is_jester(c)) s->led=wiz_is_wizard(c)?WIZ_LED_FREE:wiz_suit(c);
    if(s->tn==3){ int w=(s->leader+WT[s->trump+1][s->tc[0]][s->tc[1]][s->tc[2]])%3; s->tr[w]++; s->leader=w; s->tn=0; s->led=WIZ_LED_NONE; s->left--; }
}

/* ---------------- context ---------------- */
enum { M_EVAL=0, M_CFR=1, M_BR=2 };
enum { SRC_REG=0, SRC_AVG=1, SRC_UNI=2, SRC_HEU=3, SRC_HASH=4 };
static int MODE=M_EVAL, TRAV=0, SRC[3]={SRC_UNI,SRC_UNI,SRC_UNI}, BRPH=7, UFID=0, UFQ=0, UFARG=0, STATMIX=0, FILL=0;
static double WGT=1, AVGW=1, THR=0; static uint64_t HSEED=0; static int HSPARSE=0;
static double MIXTOT[3][2], MIXED[3][2], MIXREL[3][2], INDIFF[3], LW[8][2][2], FW[8][2], DK[8][3][2];
static inline double UFv(const int*bid,const int*tr){
    switch(UFID){
    case 0: return wiz_score(bid[UFQ],tr[UFQ]);
    case 1: return 1;
    case 2: return (bid[0]==tr[0]&&bid[1]==tr[1]&&bid[2]==tr[2]);
    case 3: return bid[0]+bid[1]+bid[2]<R;
    case 4: return bid[0]+bid[1]+bid[2]==R;
    case 5: return bid[0]+bid[1]+bid[2]>R;
    case 6: return bid[UFQ]==tr[UFQ];
    case 7: return bid[UFQ]==UFARG;
    } return 0;
}

/* ---------------- strategy sources ---------------- */
static inline int hkey(int c,int trump){ if(wiz_is_jester(c)) return 0; if(wiz_is_wizard(c)) return 1000; return wiz_suit(c)==trump?100+wiz_rank(c):1+wiz_rank(c); }
static double heu_bid_ev(int B,uint32_t h,double*ev){   /* independent card values -> Poisson-binomial -> EV of each bid */
    double Pd[R+2]; memset(Pd,0,sizeof Pd); Pd[0]=1; int n=0;
    for(uint32_t x=h;x;x&=x-1){ double p=PW[B][CTZ(x)]; for(int j=n+1;j>=0;j--) Pd[j]=Pd[j]*(1-p)+(j?Pd[j-1]*p:0); n++; }
    double best=-1e300; for(int b=0;b<=R;b++){ ev[b]=0; for(int j=0;j<=R;j++) ev[b]+=Pd[j]*wiz_score(b,j); if(ev[b]>best) best=ev[b]; }
    return best;
}
/* random behaviour profile defined by a hash of the type-level information set (same definition in naive.c) */
static inline uint64_t smix(uint64_t z){ z+=0x9E3779B97F4A7C15ULL; z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return z^(z>>31); }
static inline double hwgt(uint64_t key,int a){ return 0.05+(double)(smix(key^(0x9E3779B97F4A7C15ULL*(uint64_t)(a+1)))>>11)*(1.0/9007199254740992.0); }
static uint64_t hkey64(int level,const PS*ps,int seat,uint32_t h){
    uint8_t b[64]; int n=0; for(int i=0;i<8;i++) b[n++]=(uint8_t)(HSEED>>(8*i));
    b[n++]=(uint8_t)(BRN[ps->B].u<0?255:ctype(BRN[ps->B].u)); b[n++]=(uint8_t)(level==0?0:ps->trump+1); b[n++]=(uint8_t)level; b[n++]=(uint8_t)seat;
    int nb=level==0?0:(level==1?seat:3); b[n++]=(uint8_t)nb; for(int i=0;i<nb;i++) b[n++]=(uint8_t)ps->bid[i];
    b[n++]=(uint8_t)ps->nseq; for(int i=0;i<ps->nseq;i++) b[n++]=ps->seq[i];
    b[n++]=(uint8_t)PC(h); for(uint32_t x=h;x;x&=x-1) b[n++]=(uint8_t)ctype(CTZ(x));
    uint64_t k=1469598103934665603ULL; for(int i=0;i<n;i++){ k^=b[i]; k*=1099511628211ULL; } return k;
}
/* probabilities p[0..nact) of mover m with hand h.  level 0 name (actions = suits), 1 bid, 2 play (actions = slots of the
   canonical hand).  lg = legal action mask, lgc = legal physical cards (play). */
static void get_strat(int src,int node,int level,const PS*ps,int m,uint32_t h,uint32_t rowU,int nact,unsigned lg,uint32_t lgc,double*p){
    for(int a=0;a<nact;a++) p[a]=0;
    if((src==SRC_REG||src==SRC_AVG)&&node>=0){
        const double*q=(src==SRC_REG?REG:TABP)+NOFF[node]+(size_t)RK[pextu(canon(h),rowU)]*nact; double s=0;
        for(int a=0;a<nact;a++) if(((lg>>a)&1)&&q[a]>0) s+=q[a];
        if(s>0){ for(int a=0;a<nact;a++) if(((lg>>a)&1)&&q[a]>0) p[a]=q[a]/s;
            if(src==SRC_AVG&&THR>0){ double s2=0; for(int a=0;a<nact;a++){ if(p[a]<THR) p[a]=0; s2+=p[a]; } for(int a=0;a<nact;a++) p[a]/=s2; }
            return; }
        src=SRC_UNI;
    }
    if(src==SRC_HEU){
        if(level==1){ double ev[R+1]; double best=heu_bid_ev(ps->B,h,ev); int cnt=0; for(int b=0;b<=R;b++) if(ev[b]>=best-1e-9) cnt++;
            for(int b=0;b<=R;b++) p[b]=(ev[b]>=best-1e-9)?1.0/cnt:0; return; }
        if(level==0){ double bs[WIZ_NS],best=-1e300; for(int s=0;s<WIZ_NS;s++){ double ev[R+1]; bs[s]=heu_bid_ev(WIZB+s,h,ev); if(bs[s]>best) best=bs[s]; }
            int cnt=0; for(int s=0;s<WIZ_NS;s++) if(bs[s]>=best-1e-9) cnt++; for(int s=0;s<WIZ_NS;s++) p[s]=(bs[s]>=best-1e-9)?1.0/cnt:0; return; }
        /* play: target-seeking with static keys */
        int need=ps->bid[m]-ps->tr[m], pos=ps->tn, bestk=0, havewin=0, havelose=0, first=1; uint32_t winm=0;
        if(pos>0) for(uint32_t x=lgc;x;x&=x-1){ int c=CTZ(x); int cs[3]={ps->tc[0],ps->tc[1],0}; cs[pos]=c;
            wiz_trick t; wiz_trick_init(&t); for(int j=0;j<=pos;j++) wiz_trick_play(&t,cs[j]);
            if(wiz_trick_winner(&t,ps->trump)==pos){ winm|=1u<<c; havewin=1; } else havelose=1; }
        uint32_t cand; int wanthigh;
        if(pos==0){ cand=lgc; wanthigh=(need>0); }
        else if(need>0){ if(havewin){ cand=lgc&winm; wanthigh=0; } else { cand=lgc; wanthigh=0; } }
        else { if(havelose){ cand=lgc&~winm; wanthigh=1; } else { cand=lgc; wanthigh=0; } }
        for(uint32_t x=cand;x;x&=x-1){ int k=hkey(CTZ(x),ps->trump); if(first||(wanthigh?k>bestk:k<bestk)){ bestk=k; first=0; } }
        int cnt=0; for(uint32_t x=cand;x;x&=x-1) if(hkey(CTZ(x),ps->trump)==bestk) cnt++;
        for(uint32_t x=cand;x;x&=x-1){ int c=CTZ(x); if(hkey(c,ps->trump)==bestk) p[slotof(h,c)]+=1.0/cnt; }
        return;
    }
    if(src==SRC_HASH){
        uint64_t key=hkey64(level,ps,m,canon(h)); double s=0;
        if(level<2){ for(int a=0;a<nact;a++){ p[a]=hwgt(key,a); s+=p[a]; } }
        else for(uint32_t x=lgc;x;x&=x-1){ int c=CTZ(x); int sl=slotof(h,c); if(p[sl]==0){ p[sl]=hwgt(key,ctype(c)); s+=p[sl]; } }
        if(HSPARSE){ double mx=0; for(int a=0;a<nact;a++) if(p[a]>mx) mx=p[a];   /* sparse variant: drop weights below 0.5 except the largest */
            s=0; for(int a=0;a<nact;a++){ if(p[a]<0.5&&p[a]<mx) p[a]=0; s+=p[a]; } }
        for(int a=0;a<nact;a++) p[a]/=s;
        if(FILL&&node>=0){ double*q=TABP+NOFF[node]+(size_t)RK[pextu(canon(h),rowU)]*nact; for(int a=0;a<nact;a++) q[a]=p[a]; }
        return;
    }
    int cnt=PC(lg); for(int a=0;a<nact;a++) if((lg>>a)&1) p[a]=1.0/cnt;
}

/* ---------------- scratch ---------------- */
typedef struct { int n; uint16_t *h; double *r; int *src; } HL;
typedef struct { HL L[3]; double *cout, *P, *va, *cf; uint8_t *LG; int *cs; } SC;
static SC S[MAXD+2]; static HL RL[3]; static double *OUT0;
static uint16_t *AH[MAXD+2]; static double *AR[MAXD+2];
static void alloc_scratch(void){
    for(int d=0;d<MAXD+2;d++){ SC*s=&S[d]; for(int p=0;p<3;p++){ s->L[p].h=malloc(sizeof(uint16_t)*MAXH); s->L[p].r=malloc(sizeof(double)*MAXH); s->L[p].src=malloc(sizeof(int)*MAXH); }
        s->cout=malloc(sizeof(double)*MAXH); s->P=malloc(sizeof(double)*MAXH*NA); s->va=malloc(sizeof(double)*MAXH*NA); s->cf=malloc(sizeof(double)*MAXH);
        s->LG=malloc(MAXH); s->cs=malloc(sizeof(int)*MAXH); AH[d]=malloc(sizeof(uint16_t)*MAXH); AR[d]=malloc(sizeof(double)*MAXH); }
    for(int p=0;p<3;p++){ RL[p].h=malloc(sizeof(uint16_t)*MAXH); RL[p].r=malloc(sizeof(double)*MAXH); RL[p].src=malloc(sizeof(int)*MAXH); }
    OUT0=malloc(sizeof(double)*MAXH);
}

/* ---------------- traversal ---------------- */
static void leaf(const PS*ps,const HL*L,double*out){
    const int i=TRAV, j=(i+1)%3, k=(i+2)%3; double F[3];
    for(int w=0;w<3;w++){ int tr2[3]={ps->tr[0],ps->tr[1],ps->tr[2]}; tr2[w]++; F[w]=UFv(ps->bid,tr2); }
    const int pi=(i-ps->leader+3)%3, pj=(j-ps->leader+3)%3, pk=(k-ps->leader+3)%3; const uint8_t (*W)[16][16]=WT[ps->trump+1];
    const HL*Li=&L[i],*Lj=&L[j],*Lk=&L[k]; int cj[16],ck[16]; for(int b=0;b<Lj->n;b++) cj[b]=CTZ(Lj->h[b]); for(int c=0;c<Lk->n;c++) ck[c]=CTZ(Lk->h[c]);
    for(int a=0;a<Li->n;a++){ int cs[3]; int x=CTZ(Li->h[a]); cs[pi]=x; double s=0;
        for(int b=0;b<Lj->n;b++){ int y=cj[b]; if(y==x) continue; cs[pj]=y; double rj=Lj->r[b], t=0;
            for(int c=0;c<Lk->n;c++){ int z=ck[c]; if(z==x||z==y) continue; cs[pk]=z; t+=Lk->r[c]*F[(ps->leader+W[cs[0]][cs[1]][cs[2]])%3]; }
            s+=rj*t; }
        out[a]=s*ps->cw; }
}
/* total reach of the other two players' hands compatible with hand h (for statistics) */
static double oppmass(const HL*L,int i,uint32_t h,double cw){
    const HL*Lj=&L[(i+1)%3],*Lk=&L[(i+2)%3]; double s=0;
    for(int b=0;b<Lj->n;b++){ uint32_t hb=Lj->h[b]; if(hb&h) continue; double t=0; for(int c=0;c<Lk->n;c++){ uint32_t hc=Lk->h[c]; if(hc&(h|hb)) continue; t+=Lk->r[c]; } s+=Lj->r[b]*t; }
    return s*cw;
}
static const PS*CURPS;
static void finalize(int node,int level,int nact,uint32_t rowU,const HL*Li,const uint8_t*LG,const double*P,const double*va,double*out,const HL*L,double cw){
    const int i=TRAV; const int maxim=(MODE==M_BR)&&((BRPH>>level)&1);
    for(int a=0;a<Li->n;a++){ unsigned lg=LG[a]; double v;
        if(maxim){ v=-1e300; for(int s=0;s<nact;s++) if((lg>>s)&1){ double x=va[s*MAXH+a]; if(x>v) v=x; } }
        else { v=0; for(int s=0;s<nact;s++) if((lg>>s)&1) v+=P[a*NA+s]*va[s*MAXH+a]; }
        out[a]=v;
        if(MODE==M_CFR){ double*q=REG+NOFF[node]+(size_t)RK[pextu(canon(Li->h[a]),rowU)]*nact; for(int s=0;s<nact;s++) if((lg>>s)&1) q[s]+=WGT*(va[s*MAXH+a]-v); }
        if(STATMIX&&PC(lg)>=2&&Li->r[a]>0){ double w=Li->r[a]*oppmass(L,i,Li->h[a],cw); double mx=0; for(int s=0;s<nact;s++) if(((lg>>s)&1)&&P[a*NA+s]>mx) mx=P[a*NA+s];
            double lo=1e300,hi=-1e300; for(int s=0;s<nact;s++) if((lg>>s)&1){ double x=va[s*MAXH+a]; if(x<lo) lo=x; if(x>hi) hi=x; }
            MIXTOT[i][level==2]+=w; if(mx<0.999){ MIXED[i][level==2]+=w; if(w>0&&(hi-lo)*Li->r[a]/w>1e-9) MIXREL[i][level==2]+=w; }
            if(level==2&&w>0){ const PS*ps=CURPS; uint32_t h=Li->h[a]; uint32_t lgc=legalc(h,ps->led); int t=R-ps->left; int need=ps->bid[i]-ps->tr[i];
                if((hi-lo)*Li->r[a]/w<=1e-9) INDIFF[i]+=w;
                if((h&WMASK)&&(h&~WMASK)){ double pw=P[a*NA+slotof(h,W1)]; if(ps->tn==0){ LW[t][need>0][0]+=w; LW[t][need>0][1]+=w*pw; } else if(need>0){ FW[t][0]+=w; FW[t][1]+=w*pw; } }
                if(ps->tn==2){ double pwin=0; int nw=0,nl=0; unsigned seen=0;
                    for(uint32_t x=lgc;x;x&=x-1){ int c=CTZ(x); int sl=slotof(h,c); if((seen>>sl)&1) continue; seen|=1u<<sl;
                        if(WT[ps->trump+1][ps->tc[0]][ps->tc[1]][c]==2){ nw++; pwin+=P[a*NA+sl]; } else nl++; }
                    if(nw&&nl){ int cat=need<=0?0:(need>=ps->left?1:2); DK[t][cat][0]+=w; DK[t][cat][1]+=w*pwin; } } } }
    }
}
static void play(int d,int pn,int pi,const PS*ps,HL*L,double*out){
    const int i=TRAV;
    if(ps->tn==0&&ps->left==1){ leaf(ps,L,out); return; }
    const int m=(ps->leader+ps->tn)%3, k=ps->left; const uint32_t cU=canon(ps->U);
    const int node=getnode(pn,pi,BINOM[PC(ps->U)][k]*k,k,1);
    SC*sc=&S[d]; HL*Lm=&L[m]; const int nm=Lm->n, ni=L[i].n;
    const int src=(m==i&&MODE==M_CFR)?SRC_REG:SRC[m];
    const int needP=!(m==i&&MODE==M_BR&&(BRPH&4));
    double*P=sc->P,*va=sc->va; uint8_t*LG=sc->LG;
    for(int a=0;a<nm;a++){ uint32_t h=Lm->h[a]; uint32_t lgc=legalc(h,ps->led); unsigned lg=0; for(uint32_t x=lgc;x;x&=x-1) lg|=1u<<slotof(h,CTZ(x)); LG[a]=(uint8_t)lg;
        if(needP) get_strat(src,node,2,ps,m,h,cU,k,lg,lgc,P+a*NA); }
    if(m==i){ for(int s=0;s<k;s++) memset(va+s*MAXH,0,sizeof(double)*ni); } else memset(out,0,sizeof(double)*ni);
    for(uint32_t u=ps->U;u;u&=u-1){ const int c=CTZ(u); const uint32_t cb=1u<<c; HL*CL=sc->L; const int iw=wiz_is_wizard(c);
        HL*cm=&CL[m]; int n=0;
        for(int a=0;a<nm;a++){ uint32_t h=Lm->h[a]; if(!(h&cb)) continue; if(!(legalc(h,ps->led)&cb)) continue; int sl=slotof(h,c); double fac=(iw&&isdw(h))?0.5:1.0;
            if(m==i){ cm->h[n]=(uint16_t)(h^cb); cm->r[n]=Lm->r[a]*(needP?P[a*NA+sl]:1.0)*fac; cm->src[n]=a; sc->cs[n]=sl; sc->cf[n]=fac; n++; }
            else { double rr=Lm->r[a]*P[a*NA+sl]*fac; if(rr<=0) continue; cm->h[n]=(uint16_t)(h^cb); cm->r[n]=rr; n++; } }
        cm->n=n; if(!n) continue;
        int ok=1;
        for(int p=0;p<3;p++){ if(p==m) continue; const HL*lp=&L[p]; HL*cp=&CL[p]; int q=0;
            for(int a=0;a<lp->n;a++){ if(lp->h[a]&cb) continue; cp->h[q]=lp->h[a]; cp->r[q]=lp->r[a]; cp->src[q]=a; q++; }
            cp->n=q; if(!q){ ok=0; break; } }
        if(!ok) continue;
        PS cs=*ps; advance(&cs,c);
        play(d+1,node,ctype(c),&cs,CL,sc->cout);
        if(m==i){ for(int j=0;j<n;j++) va[sc->cs[j]*MAXH+cm->src[j]]+=sc->cf[j]*sc->cout[j]; }
        else { const HL*ci=&CL[i]; for(int j=0;j<ci->n;j++) out[ci->src[j]]+=sc->cout[j]; }
    }
    if(m==i){ CURPS=ps; finalize(node,2,k,cU,&L[i],LG,P,va,out,L,ps->cw); }
}
static void bidn(int d,int pn,int pi,const PS*ps,int ks,HL*L,double*out){
    if(ks==3){ play(d,pn,pi,ps,L,out); return; }
    const int i=TRAV, m=ks, nact=R+1; const uint32_t cU=canon(ps->U);
    const int node=getnode(pn,pi,BINOM[PC(ps->U)][R]*nact,nact,1);
    SC*sc=&S[d]; HL*Lm=&L[m]; const int nm=Lm->n, ni=L[i].n;
    const int src=(m==i&&MODE==M_CFR)?SRC_REG:SRC[m];
    const int needP=!(m==i&&MODE==M_BR&&(BRPH&2));
    double*P=sc->P,*va=sc->va; uint8_t*LG=sc->LG; const unsigned all=(1u<<nact)-1;
    for(int a=0;a<nm;a++){ LG[a]=(uint8_t)all; if(needP) get_strat(src,node,1,ps,m,Lm->h[a],cU,nact,all,0,P+a*NA); }
    if(m==i){ for(int s=0;s<nact;s++) memset(va+s*MAXH,0,sizeof(double)*ni); } else memset(out,0,sizeof(double)*ni);
    for(int b=0;b<nact;b++){ HL*CL=sc->L; HL*cm=&CL[m]; int n=0;
        for(int a=0;a<nm;a++){
            if(m==i){ cm->h[n]=Lm->h[a]; cm->r[n]=Lm->r[a]*(needP?P[a*NA+b]:1.0); cm->src[n]=a; n++; }
            else { double rr=Lm->r[a]*P[a*NA+b]; if(rr<=0) continue; cm->h[n]=Lm->h[a]; cm->r[n]=rr; n++; } }
        cm->n=n; if(!n) continue;
        for(int p=0;p<3;p++){ if(p==m) continue; const HL*lp=&L[p]; HL*cp=&CL[p]; cp->n=lp->n; memcpy(cp->h,lp->h,sizeof(uint16_t)*lp->n); memcpy(cp->r,lp->r,sizeof(double)*lp->n); for(int a=0;a<lp->n;a++) cp->src[a]=a; }
        PS cs=*ps; cs.bid[m]=b;
        bidn(d+1,node,b,&cs,ks+1,CL,sc->cout);
        if(m==i){ for(int j=0;j<n;j++) va[b*MAXH+cm->src[j]]+=sc->cout[j]; }
        else { const HL*ci=&CL[i]; for(int j=0;j<ci->n;j++) out[ci->src[j]]+=sc->cout[j]; }
    }
    if(m==i) finalize(node,1,nact,cU,&L[i],LG,P,va,out,L,ps->cw);
}
static void init_ps(PS*ps,const Root*rt,int B){ memset(ps,0,sizeof *ps); ps->B=B; ps->trump=BRN[B].trump; ps->bid[0]=ps->bid[1]=ps->bid[2]=-1; ps->led=WIZ_LED_NONE; ps->left=R; ps->U=rt->U0; ps->cw=rt->w/rt->ndeals; }
static void namen(int d,int ridx,const Root*rt,HL*L,double*out){
    const int i=TRAV, m=2, nact=WIZ_NS; const uint32_t cU=canon(rt->U0);
    const int node=getnode(-2,ridx,BINOM[PC(rt->U0)][R]*nact,nact,1);
    SC*sc=&S[d]; HL*Lm=&L[m]; const int nm=Lm->n, ni=L[i].n;
    const int src=(m==i&&MODE==M_CFR)?SRC_REG:SRC[m];
    const int needP=!(m==i&&MODE==M_BR&&(BRPH&1));
    double*P=sc->P,*va=sc->va; uint8_t*LG=sc->LG; const unsigned all=(1u<<nact)-1; PS ps0; init_ps(&ps0,rt,WIZB); ps0.trump=-1;
    for(int a=0;a<nm;a++){ LG[a]=(uint8_t)all; if(needP) get_strat(src,node,0,&ps0,m,Lm->h[a],cU,nact,all,0,P+a*NA); }
    if(m==i){ for(int s=0;s<nact;s++) memset(va+s*MAXH,0,sizeof(double)*ni); } else memset(out,0,sizeof(double)*ni);
    for(int s=0;s<nact;s++){ HL*CL=sc->L; HL*cm=&CL[m]; int n=0;
        for(int a=0;a<nm;a++){
            if(m==i){ cm->h[n]=Lm->h[a]; cm->r[n]=Lm->r[a]*(needP?P[a*NA+s]:1.0); cm->src[n]=a; n++; }
            else { double rr=Lm->r[a]*P[a*NA+s]; if(rr<=0) continue; cm->h[n]=Lm->h[a]; cm->r[n]=rr; n++; } }
        cm->n=n; if(!n) continue;
        for(int p=0;p<3;p++){ if(p==m) continue; const HL*lp=&L[p]; HL*cp=&CL[p]; cp->n=lp->n; memcpy(cp->h,lp->h,sizeof(uint16_t)*lp->n); memcpy(cp->r,lp->r,sizeof(double)*lp->n); for(int a=0;a<lp->n;a++) cp->src[a]=a; }
        PS cs; init_ps(&cs,rt,WIZB+s);
        bidn(d+1,node,s,&cs,0,CL,sc->cout);
        if(m==i){ for(int j=0;j<n;j++) va[s*MAXH+cm->src[j]]+=sc->cout[j]; }
        else { const HL*ci=&CL[i]; for(int j=0;j<ci->n;j++) out[ci->src[j]]+=sc->cout[j]; }
    }
    if(m==i) finalize(node,0,nact,cU,&L[i],LG,P,va,out,L,ps0.cw);
}
static double ROOTVAL[8];
static double run_pass(void){
    double tot=0;
    for(int r=0;r<NROOT;r++){ const Root*rt=&ROOTS[r]; int n=0;
        for(uint32_t h=0;h<=ALLC;h++) if(PC(h)==R&&!(h&~rt->U0)){ for(int p=0;p<3;p++){ RL[p].h[n]=(uint16_t)h; RL[p].r[n]=1.0; RL[p].src[n]=n; } n++; }
        for(int p=0;p<3;p++) RL[p].n=n;
        if(rt->wiz) namen(0,r,rt,RL,OUT0); else { PS ps; init_ps(&ps,rt,rt->B0); bidn(0,-2,r,&ps,0,RL,OUT0); }
        double s=0; for(int a=0;a<n;a++) s+=OUT0[a]; ROOTVAL[r]=s/rt->w; tot+=s; }
    return tot;
}

/* ---------------- average-strategy pass (own reach only, no pruning by the other players' reach) ---------------- */
static void rm_row(int node,uint32_t h,uint32_t rowU,int nact,unsigned lg,double*p,size_t*off){
    *off=NOFF[node]+(size_t)RK[pextu(canon(h),rowU)]*nact; const double*q=REG+*off; double s=0;
    for(int a=0;a<nact;a++){ p[a]=0; if(((lg>>a)&1)&&q[a]>0) s+=q[a]; }
    if(s>0){ for(int a=0;a<nact;a++) if(((lg>>a)&1)&&q[a]>0) p[a]=q[a]/s; }
    else { int cnt=PC(lg); for(int a=0;a<nact;a++) if((lg>>a)&1) p[a]=1.0/cnt; }
}
static void avg_play(int d,int pn,int pi,const PS*ps,int i,int n,const uint16_t*H,const double*Rr){
    if(ps->tn==0&&ps->left==1) return;
    const int node=getnode(pn,pi,0,0,0); if(node<0) return;
    const int m=(ps->leader+ps->tn)%3, k=ps->left; const uint32_t cU=canon(ps->U);
    uint16_t*ch=AH[d]; double*cr=AR[d];
    if(m==i){ double*P=S[d].P;
        for(int a=0;a<n;a++){ uint32_t h=H[a]; uint32_t lgc=legalc(h,ps->led); unsigned lg=0; for(uint32_t x=lgc;x;x&=x-1) lg|=1u<<slotof(h,CTZ(x));
            size_t off; rm_row(node,h,cU,k,lg,P+a*NA,&off); for(int s=0;s<k;s++) TAB[off+s]+=AVGW*Rr[a]*P[a*NA+s]; }
        for(uint32_t u=ps->U;u;u&=u-1){ int c=CTZ(u); uint32_t cb=1u<<c; int q=0, iw=wiz_is_wizard(c);
            for(int a=0;a<n;a++){ uint32_t h=H[a]; if(!(h&cb)||!(legalc(h,ps->led)&cb)) continue; double rr=Rr[a]*P[a*NA+slotof(h,c)]*((iw&&isdw(h))?0.5:1.0); if(rr<=0) continue; ch[q]=(uint16_t)(h^cb); cr[q]=rr; q++; }
            if(!q) continue; PS cs=*ps; advance(&cs,c); avg_play(d+1,node,ctype(c),&cs,i,q,ch,cr); }
    } else {
        for(uint32_t u=ps->U;u;u&=u-1){ int c=CTZ(u); uint32_t cb=1u<<c; int q=0;
            for(int a=0;a<n;a++){ if(H[a]&cb) continue; ch[q]=H[a]; cr[q]=Rr[a]; q++; }
            if(!q) continue; PS cs=*ps; advance(&cs,c); avg_play(d+1,node,ctype(c),&cs,i,q,ch,cr); }
    }
}
static void avg_bid(int d,int pn,int pi,const PS*ps,int ks,int i,int n,const uint16_t*H,const double*Rr){
    if(ks==3){ avg_play(d,pn,pi,ps,i,n,H,Rr); return; }
    const int node=getnode(pn,pi,0,0,0); if(node<0) return;
    const int nact=R+1; const uint32_t cU=canon(ps->U); uint16_t*ch=AH[d]; double*cr=AR[d];
    if(ks==i){ double*P=S[d].P;
        for(int a=0;a<n;a++){ size_t off; rm_row(node,H[a],cU,nact,(1u<<nact)-1,P+a*NA,&off); for(int s=0;s<nact;s++) TAB[off+s]+=AVGW*Rr[a]*P[a*NA+s]; }
        for(int b=0;b<nact;b++){ int q=0; for(int a=0;a<n;a++){ double rr=Rr[a]*P[a*NA+b]; if(rr<=0) continue; ch[q]=H[a]; cr[q]=rr; q++; }
            if(!q) continue; PS cs=*ps; cs.bid[ks]=b; avg_bid(d+1,node,b,&cs,ks+1,i,q,ch,cr); }
    } else for(int b=0;b<nact;b++){ PS cs=*ps; cs.bid[ks]=b; avg_bid(d+1,node,b,&cs,ks+1,i,n,H,Rr); }
}
static void avg_pass(int i){
    for(int r=0;r<NROOT;r++){ const Root*rt=&ROOTS[r]; int n=0; uint16_t*H=RL[0].h; double*Rr=RL[0].r;
        for(uint32_t h=0;h<=ALLC;h++) if(PC(h)==R&&!(h&~rt->U0)){ H[n]=(uint16_t)h; Rr[n]=1.0; n++; }
        if(!rt->wiz){ PS ps; init_ps(&ps,rt,rt->B0); avg_bid(1,-2,r,&ps,0,i,n,H,Rr); continue; }
        const int node=getnode(-2,r,0,0,0); if(node<0) continue; const uint32_t cU=canon(rt->U0); uint16_t*ch=AH[0]; double*cr=AR[0]; double*P=S[0].P;
        if(i==2) for(int a=0;a<n;a++){ size_t off; rm_row(node,H[a],cU,WIZ_NS,(1u<<WIZ_NS)-1,P+a*NA,&off); for(int s=0;s<WIZ_NS;s++) TAB[off+s]+=AVGW*Rr[a]*P[a*NA+s]; }
        for(int s=0;s<WIZ_NS;s++){ int q=0; for(int a=0;a<n;a++){ double rr=Rr[a]*(i==2?P[a*NA+s]:1.0); if(rr<=0) continue; ch[q]=H[a]; cr[q]=rr; q++; }
            if(!q) continue; PS cs; init_ps(&cs,rt,WIZB+s); avg_bid(1,node,s,&cs,0,i,q,ch,cr); }
    }
}

/* ---------------- open-hand search (PIMC): deal-level max^n with accumulation per information set ---------------- */
typedef struct { double v[3]; } V3;
#define TIE_EPS 1e-9
static inline V3 maxn_pick(const V3*cand,int n,int who){ double best=-1e300; for(int i=0;i<n;i++) if(cand[i].v[who]>best) best=cand[i].v[who];
    V3 r={{0,0,0}}; int cnt=0; for(int i=0;i<n;i++) if(cand[i].v[who]>=best-TIE_EPS){ for(int p=0;p<3;p++) r.v[p]+=cand[i].v[p]; cnt++; }
    for(int p=0;p<3;p++) r.v[p]/=cnt; return r; }
static V3 pi_play(int pn,int pi,const PS*ps,const uint32_t*hd,const double*wt){
    if(ps->tn==0&&ps->left==1){ int cs[3]; for(int j=0;j<3;j++) cs[j]=CTZ(hd[(ps->leader+j)%3]); int w=(ps->leader+WT[ps->trump+1][cs[0]][cs[1]][cs[2]])%3;
        V3 r; for(int p=0;p<3;p++) r.v[p]=wiz_score(ps->bid[p],ps->tr[p]+(p==w)); return r; }
    const int node=getnode(pn,pi,0,0,0); if(node<0) die("pimc: missing node");
    const int m=(ps->leader+ps->tn)%3, k=ps->left; uint32_t h=hd[m]; uint32_t lgc=legalc(h,ps->led); if(isdw(h)) lgc&=~(1u<<(W1+1));
    size_t off=NOFF[node]+(size_t)RK[pextu(canon(h),canon(ps->U))]*k; V3 cand[R+1]; int n=0;
    for(uint32_t x=lgc;x;x&=x-1){ int c=CTZ(x); PS cs=*ps; advance(&cs,c); uint32_t h2[3]={hd[0],hd[1],hd[2]}; h2[m]^=1u<<c;
        cand[n]=pi_play(node,ctype(c),&cs,h2,wt); int sl=slotof(h,c); ACC[off+sl]+=wt[m]*cand[n].v[m]; WSUM[off+sl]+=wt[m]; n++; }
    return maxn_pick(cand,n,m);
}
static V3 pi_bid(int pn,int pi,const PS*ps,int ks,const uint32_t*hd,double*mp,const double*model){
    if(ks==3){ double wt[3]={mp[1]*mp[2],mp[0]*mp[2],mp[0]*mp[1]}; return pi_play(pn,pi,ps,hd,wt); }
    const int node=getnode(pn,pi,0,0,0); if(node<0) die("pimc: missing bid node");
    size_t off=NOFF[node]+(size_t)RK[pextu(canon(hd[ks]),canon(ps->U))]*(R+1); double w=1; for(int j=0;j<ks;j++) w*=mp[j];
    V3 cand[R+1];
    for(int b=0;b<=R;b++){ PS cs=*ps; cs.bid[ks]=b; mp[ks]=model?model[off+b]:1.0; cand[b]=pi_bid(node,b,&cs,ks+1,hd,mp,model); ACC[off+b]+=w*cand[b].v[ks]; WSUM[off+b]+=w; }
    return maxn_pick(cand,R+1,ks);
}
static void pimc_pass(const double*model){
    memset(ACC,0,sizeof(double)*TOT); memset(WSUM,0,sizeof(double)*TOT);
    for(int r=0;r<NROOT;r++){ const Root*rt=&ROOTS[r]; uint32_t U0=rt->U0;
        for(uint32_t h0=0;h0<=ALLC;h0++){ if(PC(h0)!=R||(h0&~U0)) continue;
          for(uint32_t h1=0;h1<=ALLC;h1++){ if(PC(h1)!=R||(h1&~U0)||(h1&h0)) continue;
            for(uint32_t h2=0;h2<=ALLC;h2++){ if(PC(h2)!=R||(h2&~U0)||(h2&(h0|h1))) continue;
                uint32_t hd[3]={h0,h1,h2}; double mp[3]={1,1,1};
                if(!rt->wiz){ PS ps; init_ps(&ps,rt,rt->B0); pi_bid(-2,r,&ps,0,hd,mp,model); }
                else { int node=getnode(-2,r,0,0,0); size_t off=NOFF[node]+(size_t)RK[pextu(canon(h2),canon(U0))]*WIZ_NS;
                    for(int s=0;s<WIZ_NS;s++){ PS ps; init_ps(&ps,rt,WIZB+s); V3 x=pi_bid(node,s,&ps,0,hd,mp,model); ACC[off+s]+=x.v[2]; WSUM[off+s]+=1; } }
            } } } }
}
static long argmax_tab(const double*fallback,double*out){   /* highest accumulated value, ties uniform; returns rows kept from fallback */
    long nfb=0;
    for(int nd=0;nd<NN;nd++){ int nact=NACT_[nd]; int rows=NSIZE[nd]/nact;
        for(int r=0;r<rows;r++){ size_t o=NOFF[nd]+(size_t)r*nact; int any=0; double tw=0; for(int a=0;a<nact;a++){ if(TCH[o+a]) any=1; tw+=WSUM[o+a]; }
            if(!any){ for(int a=0;a<nact;a++) out[o+a]=0; continue; }
            if(tw<=0&&fallback){ for(int a=0;a<nact;a++) out[o+a]=fallback[o+a]; nfb++; continue; }
            double best=-1e300, buf[NA+R]; for(int a=0;a<nact;a++) if(TCH[o+a]&&ACC[o+a]>best) best=ACC[o+a];
            double tol=1e-9*(1+fabs(best)); int cnt=0; for(int a=0;a<nact;a++) if(TCH[o+a]&&ACC[o+a]>=best-tol) cnt++;
            for(int a=0;a<nact;a++) buf[a]=(TCH[o+a]&&ACC[o+a]>=best-tol)?1.0/cnt:0;
            for(int a=0;a<nact;a++) out[o+a]=buf[a]; } }   /* out may be ACC itself */
    return nfb;
}

/* ---------------- setup ---------------- */
static void init_all(void){
    for(int n=0;n<20;n++){ BINOM[n][0]=1; for(int k=1;k<20;k++) BINOM[n][k]=n?BINOM[n-1][k-1]+(k<=n-1?BINOM[n-1][k]:0):0; }
    MAXH=BINOM[NC][R];
    RK=malloc(sizeof(uint32_t)<<NC);
    for(uint32_t m=0;m<=ALLC;m++){ uint32_t r=0; int idx=0; for(uint32_t x=m;x;x&=x-1){ idx++; r+=BINOM[CTZ(x)][idx]; } RK[m]=r; }
    for(int tr=-1;tr<WIZ_NS;tr++) for(int a=0;a<NC;a++) for(int b=0;b<NC;b++) for(int c=0;c<NC;c++){ if(a==b||a==c||b==c) continue;
        wiz_trick t; wiz_trick_init(&t); wiz_trick_play(&t,a); wiz_trick_play(&t,b); wiz_trick_play(&t,c); WT[tr+1][a][b][c]=(uint8_t)wiz_trick_winner(&t,tr); }
    NBR=0; NROOT=0;
    if(LAST){ BRN[NBR]=(Branch){-1,WIZ_NOTRUMP,0,1.0}; ROOTS[NROOT++]=(Root){NBR,0,ALLC,1.0,0}; NBR++; }
    else {
        for(int q=0;q<WIZ_NR;q++){ BRN[NBR]=(Branch){q,0,0,(double)WIZ_NS/NC}; ROOTS[NROOT++]=(Root){NBR,0,ALLC^(1u<<q),(double)WIZ_NS/NC,0}; NBR++; }
        if(WIZ_NW>0){ int u=NSU+WIZ_NW-1; WIZB=NBR; ROOTS[NROOT++]=(Root){NBR,1,ALLC^(1u<<u),(double)WIZ_NW/NC,0};
            for(int s=0;s<WIZ_NS;s++){ BRN[NBR]=(Branch){u,s,1,(double)WIZ_NW/NC}; NBR++; } }
        if(WIZ_NJ>0){ int u=NSU+WIZ_NW; BRN[NBR]=(Branch){u,WIZ_NOTRUMP,0,(double)WIZ_NJ/NC}; ROOTS[NROOT++]=(Root){NBR,0,ALLC^(1u<<u),(double)WIZ_NJ/NC,0}; NBR++; }
    }
    for(int r=0;r<NROOT;r++){ int n=PC(ROOTS[r].U0); ROOTS[r].ndeals=(double)BINOM[n][R]*BINOM[n-R][R]*BINOM[n-2*R][R]; ROOTN[r]=-1; }
    /* heuristic card values: probability that the card wins a trick of itself and two other random cards, position uniform */
    for(int B=0;B<NBR;B++){ int u=BRN[B].u, tr=BRN[B].trump;
        for(int c=0;c<NC;c++){ PW[B][c]=0; if(c==u) continue; double win=0,cnt=0;
            for(int pos=0;pos<3;pos++) for(int x=0;x<NC;x++){ if(x==u||x==c) continue; for(int y=0;y<NC;y++){ if(y==u||y==c||y==x) continue;
                int cs[3]; cs[pos]=c; cs[(pos+1)%3]=x; cs[(pos+2)%3]=y; win+=(WT[tr+1][cs[0]][cs[1]][cs[2]]==pos); cnt++; } }
            PW[B][c]=win/cnt; } }
    alloc_scratch();
}
static double *tab_alloc(void){ double*p=calloc(CAP,sizeof(double)); if(!p) die("table memory"); return p; }

/* ---------------- reporting ---------------- */
typedef struct { double v[3], br[3], nc; } Cert;
static double ROOTV[3][8];
static Cert certify(const int*src,int brph){
    Cert c; memcpy(SRC,src,sizeof SRC); UFID=0; BRPH=brph; c.nc=0;
    for(int i=0;i<3;i++){ TRAV=i; UFQ=i; MODE=M_EVAL; c.v[i]=run_pass(); memcpy(ROOTV[i],ROOTVAL,sizeof ROOTVAL); MODE=M_BR; c.br[i]=run_pass(); c.nc+=c.br[i]-c.v[i]; }
    MODE=M_EVAL; BRPH=7; return c;
}
static double evalf(int ufid,int q,int arg){ MODE=M_EVAL; TRAV=0; UFID=ufid; UFQ=q; UFARG=arg; double x=run_pass(); UFID=0; return x; }
static void stats_json(FILE*f,const int*src){
    memcpy(SRC,src,sizeof SRC);
    fprintf(f,"\"all_hit\":%.6f,\"sum_lt\":%.6f,\"sum_eq\":%.6f,\"sum_gt\":%.6f,",evalf(2,0,0),evalf(3,0,0),evalf(4,0,0),evalf(5,0,0));
    fprintf(f,"\"hit\":[%.6f,%.6f,%.6f],",evalf(6,0,0),evalf(6,1,0),evalf(6,2,0));
    fprintf(f,"\"bid_dist\":["); for(int q=0;q<3;q++){ fprintf(f,"%s[",q?",":""); for(int b=0;b<=R;b++) fprintf(f,"%s%.6f",b?",":"",evalf(7,q,b)); fprintf(f,"]"); } fprintf(f,"],");
    memset(MIXTOT,0,sizeof MIXTOT); memset(MIXED,0,sizeof MIXED); memset(MIXREL,0,sizeof MIXREL); memset(INDIFF,0,sizeof INDIFF); memset(LW,0,sizeof LW); memset(FW,0,sizeof FW); memset(DK,0,sizeof DK); STATMIX=1; MODE=M_EVAL; UFID=0;
    for(int i=0;i<3;i++){ TRAV=i; UFQ=i; run_pass(); } STATMIX=0;
    fprintf(f,"\"mixed_bid\":[%.6f,%.6f,%.6f],",MIXED[0][0]/MIXTOT[0][0],MIXED[1][0]/MIXTOT[1][0],MIXED[2][0]/MIXTOT[2][0]);
    fprintf(f,"\"mixed_bid_gap\":[%.6f,%.6f,%.6f],",MIXREL[0][0]/MIXTOT[0][0],MIXREL[1][0]/MIXTOT[1][0],MIXREL[2][0]/MIXTOT[2][0]);
    if(R>1) fprintf(f,"\"mixed_play\":[%.6f,%.6f,%.6f],\"mixed_play_gap\":[%.6f,%.6f,%.6f],\"play_choice_per_round\":[%.6f,%.6f,%.6f],",MIXED[0][1]/MIXTOT[0][1],MIXED[1][1]/MIXTOT[1][1],MIXED[2][1]/MIXTOT[2][1],
        MIXREL[0][1]/MIXTOT[0][1],MIXREL[1][1]/MIXTOT[1][1],MIXREL[2][1]/MIXTOT[2][1],MIXTOT[0][1],MIXTOT[1][1],MIXTOT[2][1]);
    double mt=0,mx=0; for(int i=0;i<3;i++) for(int l=0;l<2;l++){ mt+=MIXTOT[i][l]; mx+=MIXED[i][l]; }
    if(R>1){ fprintf(f,"\"indiff_play\":[%.6f,%.6f,%.6f],",INDIFF[0]/MIXTOT[0][1],INDIFF[1]/MIXTOT[1][1],INDIFF[2]/MIXTOT[2][1]);
        /* per trick t (0-based): [probability per round that the decision arises, conditional frequency] */
        fprintf(f,"\"lead_wizard_need0\":["); for(int t=0;t<R-1;t++) fprintf(f,"%s[%.6f,%.6f]",t?",":"",LW[t][0][0],LW[t][0][0]>0?LW[t][0][1]/LW[t][0][0]:-1); fprintf(f,"],");
        fprintf(f,"\"lead_wizard_need_pos\":["); for(int t=0;t<R-1;t++) fprintf(f,"%s[%.6f,%.6f]",t?",":"",LW[t][1][0],LW[t][1][0]>0?LW[t][1][1]/LW[t][1][0]:-1); fprintf(f,"],");
        fprintf(f,"\"follow_wizard_need_pos\":["); for(int t=0;t<R-1;t++) fprintf(f,"%s[%.6f,%.6f]",t?",":"",FW[t][0],FW[t][0]>0?FW[t][1]/FW[t][0]:-1); fprintf(f,"],");
        const char*nm[3]={"last_take_need0","last_take_need_all","last_take_need_some"};
        for(int c=0;c<3;c++){ fprintf(f,"\"%s\":[",nm[c]); for(int t=0;t<R-1;t++) fprintf(f,"%s[%.6f,%.6f]",t?",":"",DK[t][c][0],DK[t][c][0]>0?DK[t][c][1]/DK[t][c][0]:-1); fprintf(f,"],"); } }
    double mr=0; for(int i=0;i<3;i++) for(int l=0;l<2;l++) mr+=MIXREL[i][l];
    fprintf(f,"\"mixed_all\":%.6f,\"mixed_all_gap\":%.6f",mx/mt,mr/mt);
}
#define GAMESTR "\"deck\":\"%dx%d+%dW+%dJ\",\"R\":%d,\"last\":%d"
#define GAMEARG WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,R,LAST


/* ======================= REFEREE ADDITION (ext/referee2/small): dump of the certified profile =======================
   Own-reach traversal modelled on avg_pass (seat i follows the final purified average strategy, the other two seats do
   anything).  Every information set of seat i met with positive own reach and at least two legal actions is printed
   once.  Probabilities come from get_strat(SRC_AVG,...) with THR = the chosen threshold: the same call, the same table
   and the same threshold as in certify().  Nodes that the solver's traversals never created are not printed (no
   evaluation or best-response traversal of the solver reached them). */
static FILE *DF=NULL; static uint8_t *DSEEN=NULL; static long DLINES=0, DFORCED=0, DDUP=0, DMISSNODE=0;
static const char *d_tn(int t,char *b){ if(t<NSU){ b[0]=(char)('a'+t/WIZ_NR); b[1]=(char)('1'+t%WIZ_NR); } else if(t==TW){ b[0]='W'; b[1]='z'; } else { b[0]='J'; b[1]='e'; } b[2]=0; return b; }
__attribute__((noinline)) static void d_line(int level,int m,const PS *ps,int upc,uint32_t h,int nact,uint32_t lgc,const double *p){
    char b[4]; int first=1;
    fprintf(DF,"%d %c %s ",m+1,"NBP"[level],upc<0?"-":d_tn(ctype(upc),b));
    if(level==0||ps->trump<0) fputs("- ",DF); else fprintf(DF,"%c ",'a'+ps->trump);
    for(uint32_t x=h;x;x&=x-1){ fprintf(DF,"%s%s",first?"":",",d_tn(ctype(CTZ(x)),b)); first=0; }
    fputc(' ',DF);
    int nb=level==0?0:(level==1?m:3); if(!nb) fputc('-',DF); for(int i=0;i<nb;i++) fprintf(DF,"%s%d",i?",":"",ps->bid[i]);
    fputc(' ',DF);
    if(level<2||!ps->nseq) fputc('-',DF); else for(int i=0;i<ps->nseq;i++) fprintf(DF,"%s%s",i?",":"",d_tn(ps->seq[i],b));
    if(level<2){ for(int a=0;a<nact;a++) fprintf(DF," %c=%.17g",level==0?'a'+a:'0'+a,p[a]); }
    else { unsigned seen=0; for(uint32_t x=lgc;x;x&=x-1){ int c=CTZ(x); int sl=slotof(h,c); if((seen>>sl)&1) continue; seen|=1u<<sl; fprintf(DF," %s=%.17g",d_tn(ctype(c),b),p[sl]); } }
    fputc('\n',DF); DLINES++;
}
__attribute__((noinline)) static void dmp_play(int d,int pn,int pi,const PS *ps,int upc,int i,int n,const uint16_t *H,const double *Rr){
    if(ps->tn==0&&ps->left==1) return;
    const int node=getnode(pn,pi,0,0,0); if(node<0){ DMISSNODE++; return; }
    const int m=(ps->leader+ps->tn)%3, k=ps->left; const uint32_t cU=canon(ps->U);
    uint16_t *ch=AH[d]; double *cr=AR[d];
    if(m==i){ double *P=S[d].P;
        for(int a=0;a<n;a++){ uint32_t h=H[a]; uint32_t lgc=legalc(h,ps->led); unsigned lg=0; for(uint32_t x=lgc;x;x&=x-1) lg|=1u<<slotof(h,CTZ(x));
            get_strat(SRC_AVG,node,2,ps,m,h,cU,k,lg,lgc,P+a*NA);
            size_t off=NOFF[node]+(size_t)RK[pextu(canon(h),cU)]*k;
            if(PC(lg)<2){ DFORCED++; continue; }
            if(DSEEN[off]){ DDUP++; continue; }
            DSEEN[off]=1; d_line(2,m,ps,upc,h,k,lgc,P+a*NA); }
        for(uint32_t u=ps->U;u;u&=u-1){ int c=CTZ(u); uint32_t cb=1u<<c; int q=0, iw=wiz_is_wizard(c);
            for(int a=0;a<n;a++){ uint32_t h=H[a]; if(!(h&cb)||!(legalc(h,ps->led)&cb)) continue; double rr=Rr[a]*P[a*NA+slotof(h,c)]*((iw&&isdw(h))?0.5:1.0); if(rr<=0) continue; ch[q]=(uint16_t)(h^cb); cr[q]=rr; q++; }
            if(!q) continue; PS cs=*ps; advance(&cs,c); dmp_play(d+1,node,ctype(c),&cs,upc,i,q,ch,cr); }
    } else {
        for(uint32_t u=ps->U;u;u&=u-1){ int c=CTZ(u); uint32_t cb=1u<<c; int q=0;
            for(int a=0;a<n;a++){ if(H[a]&cb) continue; ch[q]=H[a]; cr[q]=Rr[a]; q++; }
            if(!q) continue; PS cs=*ps; advance(&cs,c); dmp_play(d+1,node,ctype(c),&cs,upc,i,q,ch,cr); }
    }
}
__attribute__((noinline)) static void dmp_bid(int d,int pn,int pi,const PS *ps,int upc,int ks,int i,int n,const uint16_t *H,const double *Rr){
    if(ks==3){ dmp_play(d,pn,pi,ps,upc,i,n,H,Rr); return; }
    const int node=getnode(pn,pi,0,0,0); if(node<0){ DMISSNODE++; return; }
    const int nact=R+1; const uint32_t cU=canon(ps->U); uint16_t *ch=AH[d]; double *cr=AR[d];
    if(ks==i){ double *P=S[d].P;
        for(int a=0;a<n;a++){ get_strat(SRC_AVG,node,1,ps,ks,H[a],cU,nact,(1u<<nact)-1,0,P+a*NA);
            size_t off=NOFF[node]+(size_t)RK[pextu(canon(H[a]),cU)]*nact;
            if(DSEEN[off]){ DDUP++; continue; }
            DSEEN[off]=1; d_line(1,ks,ps,upc,H[a],nact,0,P+a*NA); }
        for(int b=0;b<nact;b++){ int q=0; for(int a=0;a<n;a++){ double rr=Rr[a]*P[a*NA+b]; if(rr<=0) continue; ch[q]=H[a]; cr[q]=rr; q++; }
            if(!q) continue; PS cs=*ps; cs.bid[ks]=b; dmp_bid(d+1,node,b,&cs,upc,ks+1,i,q,ch,cr); }
    } else for(int b=0;b<nact;b++){ PS cs=*ps; cs.bid[ks]=b; dmp_bid(d+1,node,b,&cs,upc,ks+1,i,n,H,Rr); }
}
__attribute__((noinline)) static void dump_profile(const char *fn){
    DF=fopen(fn,"w"); if(!DF) die("open dump"); DSEEN=calloc(TOT?TOT:1,1); if(!DSEEN) die("dump memory");
    for(int i=0;i<3;i++) for(int r=0;r<NROOT;r++){ const Root *rt=&ROOTS[r]; int n=0; uint16_t *H=RL[0].h; double *Rr=RL[0].r;
        for(uint32_t h=0;h<=ALLC;h++) if(PC(h)==R&&!(h&~rt->U0)){ H[n]=(uint16_t)h; Rr[n]=1.0; n++; }
        int upc=LAST?-1:BRN[rt->B0].u;
        if(!rt->wiz){ PS ps; init_ps(&ps,rt,rt->B0); dmp_bid(1,-2,r,&ps,upc,0,i,n,H,Rr); continue; }
        const int node=getnode(-2,r,0,0,0); if(node<0){ DMISSNODE++; continue; }
        const uint32_t cU=canon(rt->U0); uint16_t *ch=AH[0]; double *cr=AR[0]; double *P=S[0].P;
        PS ps0; init_ps(&ps0,rt,WIZB); ps0.trump=-1;
        if(i==2) for(int a=0;a<n;a++){ get_strat(SRC_AVG,node,0,&ps0,2,H[a],cU,WIZ_NS,(1u<<WIZ_NS)-1,0,P+a*NA);
            size_t off=NOFF[node]+(size_t)RK[pextu(canon(H[a]),cU)]*WIZ_NS;
            if(DSEEN[off]){ DDUP++; continue; }
            DSEEN[off]=1; d_line(0,2,&ps0,upc,H[a],WIZ_NS,0,P+a*NA); }
        for(int s=0;s<WIZ_NS;s++){ int q=0; for(int a=0;a<n;a++){ double rr=Rr[a]*(i==2?P[a*NA+s]:1.0); if(rr<=0) continue; ch[q]=H[a]; cr[q]=rr; q++; }
            if(!q) continue; PS cs; init_ps(&cs,rt,WIZB+s); dmp_bid(1,node,s,&cs,upc,0,i,q,ch,cr); } }
    fclose(DF);
}
/* ======================= END OF REFEREE ADDITION ======================= */

int main(int argc,char**argv){
    if(argc<2){ fprintf(stderr,"usage: %s solve ITERS lin|dcfr SEED RINIT OUT.json [CHECK_EVERY] | base uni|heu|pimc|pimcb OUT.json | hash SEED [sparse] | size\n",argv[0]); return 1; }
    /* environment: MZ_CAP table capacity in entries; MZ_MAXCPU stop after that many CPU-seconds of solving; MZ_TARGET stop below that
       NashConv; MZ_LAST=1 report the average strategy of the last iteration instead of the best checkpoint; MZ_DUMPNAME file for the
       dealer's naming strategy; MZ_NOSTATS, MZ_NOBIDONLY skip parts of `base`. */
    CAP=getenv("MZ_CAP")?(size_t)atof(getenv("MZ_CAP")):(size_t)30e6;
    init_all(); double t0=cpu();
    if(!strcmp(argv[1],"size")){
        long ndl=0; for(int r=0;r<NROOT;r++) ndl+=(long)ROOTS[r].ndeals*(ROOTS[r].wiz?WIZ_NS:1);
        TABP=tab_alloc(); int src[3]={SRC_UNI,SRC_UNI,SRC_UNI}; memcpy(SRC,src,sizeof SRC); double one=evalf(1,0,0);
        long rows=0; for(int nd=0;nd<NN;nd++) rows+=NSIZE[nd]/NACT_[nd];
        printf("{" GAMESTR ",\"roots\":%d,\"branches\":%d,\"deals_all_branches\":%ld,\"public_nodes\":%d,\"table_rows\":%ld,\"table_entries\":%zu,\"prob_check\":%.12f,\"cpu_s\":%.2f}\n",GAMEARG,NROOT,NBR,ndl,NN,rows,TOT,one,cpu()-t0);
        return 0;
    }
    if(!strcmp(argv[1],"hash")){   /* validation: random behaviour profile -> values, best-response values; functional and table lookups */
        HSEED=strtoull(argv[2],0,10); HSPARSE=(argc>3&&!strcmp(argv[3],"sparse")); TABP=tab_alloc(); int src[3]={SRC_HASH,SRC_HASH,SRC_HASH};
        FILL=1; Cert c=certify(src,7); FILL=0;
        int src2[3]={SRC_AVG,SRC_AVG,SRC_AVG}; Cert c2=certify(src2,7);
        double d=0; for(int i=0;i<3;i++){ d=fmax(d,fabs(c.v[i]-c2.v[i])); d=fmax(d,fabs(c.br[i]-c2.br[i])); }
        printf("seed %llu v %.12f %.12f %.12f br %.12f %.12f %.12f tabdiff %.3e\n",(unsigned long long)HSEED,c.v[0],c.v[1],c.v[2],c.br[0],c.br[1],c.br[2],d);
        return 0;
    }
    if(!strcmp(argv[1],"base")){
        const char*what=argv[2]; FILE*f=fopen(argv[3],"w"); if(!f) die("open out"); int src[3]; long nfb=0;
        if(!strcmp(what,"uni")||!strcmp(what,"heu")){ USE_TRIE=0; for(int i=0;i<3;i++) src[i]=!strcmp(what,"uni")?SRC_UNI:SRC_HEU; }
        else { TABP=tab_alloc(); int su[3]={SRC_UNI,SRC_UNI,SRC_UNI}; memcpy(SRC,su,sizeof SRC); evalf(1,0,0);   /* builds the whole trie */
            ACC=tab_alloc(); WSUM=tab_alloc(); TAB0=tab_alloc(); TCH=malloc(TOT);
            pimc_pass(NULL); for(size_t e=0;e<TOT;e++) TCH[e]=WSUM[e]>0; argmax_tab(NULL,TAB0); TABP=TAB0;
            if(!strcmp(what,"pimcb")){ pimc_pass(TAB0); nfb=argmax_tab(TAB0,ACC); TABP=ACC; }
            fprintf(stderr,"%s tables built %.1fs (fallback rows %ld)\n",what,cpu()-t0,nfb);
            for(int i=0;i<3;i++) src[i]=SRC_AVG; }
        Cert c=certify(src,7); double tc=cpu()-t0; Cert cb=c; if(!getenv("MZ_NOBIDONLY")) cb=certify(src,3);
        fprintf(f,"{" GAMESTR ",\"strategy\":\"%s\",\"nashconv\":%.8f,\"gain\":[%.8f,%.8f,%.8f],\"value\":[%.8f,%.8f,%.8f],\"br\":[%.8f,%.8f,%.8f],\"gain_bid_only\":[%.8f,%.8f,%.8f],",
            GAMEARG,what,c.nc,c.br[0]-c.v[0],c.br[1]-c.v[1],c.br[2]-c.v[2],c.v[0],c.v[1],c.v[2],c.br[0],c.br[1],c.br[2],cb.br[0]-cb.v[0],cb.br[1]-cb.v[1],cb.br[2]-cb.v[2]);
        if(!getenv("MZ_NOSTATS")){ stats_json(f,src); fprintf(f,","); }
        fprintf(f,"\"cpu_cert_s\":%.2f,\"cpu_s\":%.2f}\n",tc,cpu()-t0); fclose(f);
        printf("%s R=%d nashconv %.6f gain %.4f %.4f %.4f value %.4f %.4f %.4f bidonly %.4f %.4f %.4f cpu %.1fs\n",what,R,c.nc,c.br[0]-c.v[0],c.br[1]-c.v[1],c.br[2]-c.v[2],c.v[0],c.v[1],c.v[2],cb.br[0]-cb.v[0],cb.br[1]-cb.v[1],cb.br[2]-cb.v[2],cpu()-t0);
        return 0;
    }
    if(!strcmp(argv[1],"solve")){
        int T=atoi(argv[2]); int dcfr=!strcmp(argv[3],"dcfr"), quad=(!strncmp(argv[3],"lin",3)&&argv[3][3])?atoi(argv[3]+3):0;   /* linK: average weight t^K */ uint64_t seed=strtoull(argv[4],0,10); RINIT=atof(argv[5]); const char*outf=argv[6];
        double maxcpu=getenv("MZ_MAXCPU")?atof(getenv("MZ_MAXCPU")):1e30;
        int every=argc>7?atoi(argv[7]):0; double target=getenv("MZ_TARGET")?atof(getenv("MZ_TARGET")):0;
        rseed(seed); REG=tab_alloc(); TAB=tab_alloc(); TABP=TAB;
        int sreg[3]={SRC_REG,SRC_REG,SRC_REG}, savg[3]={SRC_AVG,SRC_AVG,SRC_AVG}; Cert c; memset(&c,0,sizeof c); int tdone=0; double tsolve=0;
        double *TBEST=NULL, bestnc=1e300; int bestit=0; size_t besttot=0;   /* snapshot of the average strategy at the best checkpoint */
        for(int t=1;t<=T;t++){ double ts=cpu();
            WGT=dcfr?1.0:(double)t; AVGW=dcfr?(double)t*t:(quad?pow((double)t,quad):(double)t); memcpy(SRC,sreg,sizeof SRC); UFID=0; THR=0;
            for(int i=0;i<3;i++){ if(t>1) avg_pass(i); TRAV=i; UFQ=i; MODE=M_CFR; run_pass(); if(t==1) avg_pass(i); }
            if(dcfr){ double a=pow(t,1.5); a=a/(a+1); for(size_t e=0;e<TOT;e++){ double x=REG[e]; REG[e]=x>0?x*a:x*0.5; } }
            tsolve+=cpu()-ts; tdone=t;
            int stop=(tsolve>maxcpu);
            if((every&&t%every==0)||t==T||t==10||t==30||stop){ c=certify(savg,7);
                printf("iter %d nashconv %.6f gain %.6f %.6f %.6f value %.4f %.4f %.4f solve_cpu %.1fs total_cpu %.1fs\n",t,c.nc,c.br[0]-c.v[0],c.br[1]-c.v[1],c.br[2]-c.v[2],c.v[0],c.v[1],c.v[2],tsolve,cpu()-t0); fflush(stdout);
                if(c.nc<bestnc&&!getenv("MZ_LAST")){ bestnc=c.nc; bestit=t; besttot=TOT; if(!TBEST){ TBEST=malloc(sizeof(double)*CAP); if(!TBEST) die("snapshot memory"); } memcpy(TBEST,TAB,sizeof(double)*TOT); }
                if(target>0&&c.nc<target) break; }
            if(stop) break;
        }
        if(bestit&&bestit!=tdone){ memcpy(TAB,TBEST,sizeof(double)*besttot); if(TOT>besttot) memset(TAB+besttot,0,sizeof(double)*(TOT-besttot)); THR=0; c=certify(savg,7);
            printf("using the average strategy of checkpoint %d (best of the run), nashconv %.6f\n",bestit,c.nc); }
        int titer=tdone; if(bestit) tdone=bestit;
        /* purification: drop average-strategy probabilities below a threshold and renormalise; keep the best certified profile */
        double thrs[4]={0,1e-3,1e-2,5e-2}, ncs[4]; Cert best=c; double bthr=0; ncs[0]=c.nc; Cert craw=c;
        for(int j=1;j<4;j++){ THR=thrs[j]; Cert cj=certify(savg,7); ncs[j]=cj.nc; if(cj.nc<best.nc){ best=cj; bthr=thrs[j]; } }
        THR=bthr; c=certify(savg,7);
        printf("final iters %d raw nashconv %.6f ; thresholds 1e-3 %.6f 1e-2 %.6f 5e-2 %.6f ; chosen thr %g nashconv %.6f value %.4f %.4f %.4f\n",tdone,ncs[0],ncs[1],ncs[2],ncs[3],bthr,c.nc,c.v[0],c.v[1],c.v[2]); fflush(stdout);

        if(getenv("MZ_DUMP")){   /* REFEREE ADDITION: dump the profile that was just certified (TAB, THR=bthr) */
            char cf[600]; snprintf(cf,sizeof cf,"%s.cert",getenv("MZ_DUMP")); FILE *g=fopen(cf,"w"); if(!g) die("open cert");
            fprintf(g,"threshold %g iters %d\nvalue %.17g %.17g %.17g\nbr %.17g %.17g %.17g\nnashconv %.17g\n",bthr,tdone,c.v[0],c.v[1],c.v[2],c.br[0],c.br[1],c.br[2],c.nc);
            double t1=cpu(); dump_profile(getenv("MZ_DUMP"));
            fprintf(g,"dump_lines %ld forced_rows_skipped %ld duplicate_visits %ld missing_nodes %ld dump_cpu_s %.2f\n",DLINES,DFORCED,DDUP,DMISSNODE,cpu()-t1); fclose(g);
            THR=bthr; Cert c2=certify(savg,7);   /* the dump must not have changed anything */
            if(c2.nc!=c.nc||c2.v[0]!=c.v[0]||c2.v[1]!=c.v[1]||c2.v[2]!=c.v[2]||c2.br[0]!=c.br[0]||c2.br[1]!=c.br[1]||c2.br[2]!=c.br[2]) die("certificate changed after the dump"); }
        FILE*f=fopen(outf,"w"); if(!f) die("open out");
        fprintf(f,"{" GAMESTR ",\"variant\":\"%s\",\"seed\":%llu,\"rinit\":%g,\"iters\":%d,\"iters_run\":%d,\"threshold\":%g,\"nashconv\":%.8f,\"gain\":[%.8f,%.8f,%.8f],\"value\":[%.8f,%.8f,%.8f],\"br\":[%.8f,%.8f,%.8f],",
            GAMEARG,argv[3],(unsigned long long)seed,RINIT,tdone,titer,bthr,c.nc,c.br[0]-c.v[0],c.br[1]-c.v[1],c.br[2]-c.v[2],c.v[0],c.v[1],c.v[2],c.br[0],c.br[1],c.br[2]);
        fprintf(f,"\"raw_average\":{\"nashconv\":%.8f,\"value\":[%.8f,%.8f,%.8f]},\"nashconv_by_threshold\":{\"0\":%.8f,\"0.001\":%.8f,\"0.01\":%.8f,\"0.05\":%.8f},",craw.nc,craw.v[0],craw.v[1],craw.v[2],ncs[0],ncs[1],ncs[2],ncs[3]);
        fprintf(f,"\"root_weight\":["); for(int r=0;r<NROOT;r++) fprintf(f,"%s%.8f",r?",":"",ROOTS[r].w); fprintf(f,"],");
        fprintf(f,"\"root_value\":["); for(int i=0;i<3;i++){ fprintf(f,"%s[",i?",":""); for(int r=0;r<NROOT;r++) fprintf(f,"%s%.10f",r?",":"",ROOTV[i][r]); fprintf(f,"]"); } fprintf(f,"],");
        stats_json(f,savg);
        fprintf(f,",\"public_nodes\":%d,\"table_entries\":%zu,\"solve_cpu_s\":%.2f,\"cpu_s\":%.2f}\n",NN,TOT,tsolve,cpu()-t0); fclose(f);
        if(getenv("MZ_DUMPNAME")&&WIZB>=0){   /* naming strategy of the dealer after a Wizard turn-up, by hand */
            FILE*g=fopen(getenv("MZ_DUMPNAME"),"w"); for(int r=0;r<NROOT;r++) if(ROOTS[r].wiz){ int node=ROOTN[r]; uint32_t cU=canon(ROOTS[r].U0);
                for(uint32_t h=0;h<=ALLC;h++) if(PC(h)==R&&!(h&~ROOTS[r].U0)&&canon(h)==h){ const double*q=TAB+NOFF[node]+(size_t)RK[pextu(h,cU)]*WIZ_NS; double s=0; for(int a=0;a<WIZ_NS;a++) s+=q[a];
                    double p[WIZ_NS],s2=0; for(int a=0;a<WIZ_NS;a++){ p[a]=s>0?q[a]/s:1.0/WIZ_NS; if(p[a]<bthr) p[a]=0; s2+=p[a]; }
                    fprintf(g,"%u",h); for(int a=0;a<WIZ_NS;a++) fprintf(g," %.12f",p[a]/s2); fprintf(g,"\n"); } } fclose(g); }
        return 0;
    }
    return 1;
}
