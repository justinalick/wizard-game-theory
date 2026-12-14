/* mg.c -- small complete Wizard under the MATCH objective (probability of the highest final total).
 *
 * Backward induction over rounds on the score state (score differences by seat), each round solved by linear CFR
 * with alternating updates on explicit per-deal game trees, certified by an exact best response of one deviating
 * player over the whole match.  All rule logic (legal cards, trick winner, round score) comes from wizard.h.
 *
 * Compile: gcc -O3 -march=native -DWIZ_NS=.. -DWIZ_NR=.. -DWIZ_NW=.. -DWIZ_NJ=.. -DNP=3 -o mg mg.c -lm
 *
 * GAME      NP players, rounds 1..NC/NP, round r deals r cards each.  Seat 0 = left of dealer (bids first, leads),
 *           seat NP-1 = dealer.  The player in seat s of round t sits in seat (s-1) mod NP in round t+1.
 *           One card is turned up unless every card is dealt (last round: no trump).  Wizard turn-up: dealer names.
 * STATE     before a round: scores in units of 10 by seat of that round, minus the score of seat 0.
 * REDUCTION card TYPES (all Wizards are one type, all Jesters one type); deals are enumerated by card id, grouped
 *           into orbits under suit permutations (one representative per orbit, weight = orbit size / #deals);
 *           information sets are canonical under suit permutations; where an information set has a non-trivial
 *           stabilizer, regrets / strategies / action values are averaged over it (exact, see REPORT.md).
 * TREE      forced moves (one legal card type) create no node; the last trick is always forced.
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
#define NC WIZ_NC
#define NSU WIZ_NSUITED
#define NT (NSU+2)
#define TW NSU
#define TJ (NSU+1)
#define NROUNDS (NC/NP)
#define MAXA 4
#define MAXG 24
#define ECH (2*NP+1)          /* eval channels: NP utilities, Q (no kingmaker decision), NP "made his bid" flags */
#define NMASK (1<<NP)
#define K_NAME 0
#define K_BID 1
#define K_PLAY 2
#define MAXLV 6
#define SOFF 32
#define SBASE 64
#define EPSR 1e-12
#define DIE(...) do{ fprintf(stderr,__VA_ARGS__); fprintf(stderr,"\n"); exit(1);}while(0)

static inline int ctype(int c){ return c<NSU ? c : (wiz_is_wizard(c)?TW:TJ); }
static double cpu(void){ return (double)clock()/CLOCKS_PER_SEC; }
static uint64_t smix(uint64_t x){ x+=0x9E3779B97F4A7C15ULL; x=(x^(x>>30))*0xBF58476D1CE4E5B9ULL; x=(x^(x>>27))*0x94D049BB133111EBULL; return x^(x>>31); }

/* ---------------- options ---------------- */
static int OPT_T=200, OPT_T2=-1, OPT_RT=300, OPT_K=25, OPT_CONV=1, OPT_TIELOSS=0, OPT_MASKS=1, OPT_VERB=1, OPT_MINT=0;
static double OPT_TOL=0, OPT_TOL2=-1, OPT_RA=1, OPT_GA=1, OPT_THR=0; static int OPT_PLUS=0, OPT_ONLY=-1, OPT_PRECISE=0, OPT_BRR=0; static uint64_t SEED=0;
static const char *OPT_OUT=NULL, *OPT_DUMP=NULL; static int OPT_DUMPROUND=-1; static int OPT_DUMPSC[NP]; static int OPT_DUMPONE=0;

/* ---------------- symmetry group: all permutations of the suits ---------------- */
static int NG, gperm[MAXG][WIZ_NS+1], tmap[MAXG][NT];
static void init_group(void){
    int p[WIZ_NS]; for(int i=0;i<WIZ_NS;i++) p[i]=i; NG=0;
    for(;;){
        for(int i=0;i<WIZ_NS;i++) gperm[NG][i]=p[i];
        for(int t=0;t<NSU;t++) tmap[NG][t]=p[t/WIZ_NR]*WIZ_NR+t%WIZ_NR;
        tmap[NG][TW]=TW; tmap[NG][TJ]=TJ; NG++;
#ifdef NOSYM
        break;
#endif
        int i=WIZ_NS-2; while(i>=0 && p[i]>p[i+1]) i--; if(i<0) break;
        int j=WIZ_NS-1; while(p[j]<p[i]) j--; int t=p[i]; p[i]=p[j]; p[j]=t;
        for(int a=i+1,b=WIZ_NS-1;a<b;a++,b--){ t=p[a]; p[a]=p[b]; p[b]=t; }
    }
}

/* ---------------- round data ---------------- */
static int Rr, B1, NBC, NTU, HASUP, ROUND;
typedef struct { int up; wiz_set hand[NP]; double w; } Deal;
typedef struct { uint64_t enc; int up; wiz_set hand[NP]; } RawDeal;
static Deal *DL; static int NDEAL; static RawDeal *RAW; static int NRAW, RAWcap;
typedef struct { int32_t is, skip; uint8_t nact, slot[MAXA]; } Node;
static Node *ND; static int NN, NNcap; static int *DROOT;
/* information sets */
static int NIS, IScap; static uint64_t *KA,*KB; static uint8_t *OWN,*KIND,*NSL,*LEG,*LVL,*PSL; static int32_t *PIX,*PAR;
static int32_t *ISL[NP]; static int NISL[NP]; static double *PIR;
typedef struct { uint8_t n; uint8_t pm[MAXG][MAXA]; } PermT;
static PermT *PT; static int NPT, PTcap;
static int32_t *HT; static uint64_t HTmask;
static double *REG,*SACC,*SIG,*AVG,*RST,*QBR,*BIDMASS,*BIDMADE,*QV,*QW; static int32_t *STAMP; static uint8_t *CFLAG,*DFLAG; static int8_t *BRC;
static double *CMN,*CMX;
static int passid=0, RST_ready=0; static double Wcum=0;

typedef struct { wiz_set hand[NP]; int up, trump, named, nb, bid[NP], tricks[NP], leader, nseq, ndec[NP], lastI[NP], lastS[NP]; wiz_trick tr; uint8_t seq[16]; } GS;

static int sorted_types(const GS *s,int p,int g,int *ht){
    int n=0; for(wiz_set h=s->hand[p];h;h&=h-1){ int t=tmap[g][ctype(__builtin_ctzll(h))]; int i=n++; while(i>0 && ht[i-1]>t){ ht[i]=ht[i-1]; i--; } ht[i]=t; }
    return n;
}
static void mkkey(const GS *s,int p,int kind,int g,uint64_t *a,uint64_t *b){
    uint64_t A=0; for(int i=0;i<s->nseq;i++) A|=(uint64_t)(tmap[g][s->seq[i]]+1)<<(4*i);
    int ht[8]; int nh=sorted_types(s,p,g,ht); uint64_t B=0;
    for(int i=0;i<nh;i++) B|=(uint64_t)(ht[i]+1)<<(4*i);
    B|=(uint64_t)(s->up<0?0:tmap[g][ctype(s->up)]+1)<<16;
    B|=(uint64_t)(s->trump<0?0:gperm[g][s->trump]+1)<<20;
    B|=(uint64_t)s->named<<23; B|=(uint64_t)s->nb<<24;
    for(int i=0;i<s->nb;i++) B|=(uint64_t)s->bid[i]<<(26+3*i);
    B|=(uint64_t)p<<36; B|=(uint64_t)kind<<38;
    *a=A; *b=B;
}
static int slot_of(const GS *s,int p,int kind,int g,int x){
    if(kind==K_BID) return x;
    if(kind==K_NAME) return gperm[g][x];
    int ht[8]; int nh=sorted_types(s,p,g,ht); int t=tmap[g][ctype(x)], k=0;
    for(int i=0;i<nh;i++){ if(i>0 && ht[i]==ht[i-1]) continue; if(ht[i]==t) return k; k++; }
    DIE("slot_of: card not in hand"); return -1;
}
static int ndistinct(const GS *s,int p){ int ht[8]; int nh=sorted_types(s,p,0,ht), k=0; for(int i=0;i<nh;i++) if(i==0||ht[i]!=ht[i-1]) k++; return k; }

static void is_grow(void){
    IScap = IScap? IScap*2 : 4096;
    KA=realloc(KA,IScap*sizeof*KA); KB=realloc(KB,IScap*sizeof*KB); OWN=realloc(OWN,IScap); KIND=realloc(KIND,IScap);
    NSL=realloc(NSL,IScap); LEG=realloc(LEG,IScap); LVL=realloc(LVL,IScap); PIX=realloc(PIX,IScap*sizeof*PIX); PSL=realloc(PSL,IScap); PAR=realloc(PAR,IScap*sizeof*PAR);
}
static void ht_rebuild(void){
    uint64_t cap=1024; while(cap < (uint64_t)IScap*3) cap<<=1; HTmask=cap-1; free(HT); HT=malloc(cap*sizeof*HT);
    for(uint64_t i=0;i<cap;i++) HT[i]=-1;
    for(int I=0;I<NIS;I++){ uint64_t h=smix(KA[I]^smix(KB[I]))&HTmask; while(HT[h]>=0) h=(h+1)&HTmask; HT[h]=I; }
}
static int get_is(const GS *s,int p,int kind,const int *act,int nact,uint8_t *slot){
    uint64_t ka[MAXG],kb[MAXG]; int g0=0;
    for(int g=0;g<NG;g++){ mkkey(s,p,kind,g,&ka[g],&kb[g]); if(ka[g]<ka[g0]||(ka[g]==ka[g0]&&kb[g]<kb[g0])) g0=g; }
    int leg=0; for(int j=0;j<nact;j++){ slot[j]=(uint8_t)slot_of(s,p,kind,g0,act[j]); leg|=1<<slot[j]; }
    uint64_t h=smix(ka[g0]^smix(kb[g0]))&HTmask; int I;
    while((I=HT[h])>=0){ if(KA[I]==ka[g0]&&KB[I]==kb[g0]) break; h=(h+1)&HTmask; }
    if(I>=0){ if(OWN[I]!=p||KIND[I]!=kind||LEG[I]!=leg||LVL[I]!=s->ndec[p]) DIE("infoset mismatch"); return I; }
    if(NIS==IScap){ is_grow(); ht_rebuild(); h=smix(ka[g0]^smix(kb[g0]))&HTmask; while(HT[h]>=0) h=(h+1)&HTmask; }
    I=NIS++; HT[h]=I; KA[I]=ka[g0]; KB[I]=kb[g0]; OWN[I]=p; KIND[I]=kind; LEG[I]=leg; LVL[I]=s->ndec[p]; PIX[I]=-1; PAR[I]=s->lastI[p]; PSL[I]=(uint8_t)(s->lastS[p]<0?0:s->lastS[p]);
    NSL[I]= kind==K_BID ? B1 : (kind==K_NAME ? WIZ_NS : ndistinct(s,p));
    if(kind!=K_BID){                                  /* stabilizer: all g whose key equals the canonical key */
        PermT pt; pt.n=1; for(int k=0;k<MAXA;k++) pt.pm[0][k]=k;
        for(int g=0;g<NG;g++){ if(g==g0||ka[g]!=ka[g0]||kb[g]!=kb[g0]) continue;
            uint8_t pm[MAXA]; for(int k=0;k<MAXA;k++) pm[k]=k;
            if(kind==K_NAME){ for(int x=0;x<WIZ_NS;x++) pm[gperm[g0][x]]=gperm[g][x]; }
            else for(wiz_set hh=s->hand[p];hh;hh&=hh-1){ int c=__builtin_ctzll(hh); pm[slot_of(s,p,kind,g0,c)]=slot_of(s,p,kind,g,c); }
            int dup=0; for(int j=0;j<pt.n;j++) if(!memcmp(pt.pm[j],pm,MAXA)) dup=1;
            if(!dup){ memcpy(pt.pm[pt.n],pm,MAXA); pt.n++; } }
        if(pt.n>1){ if(NPT==PTcap){ PTcap=PTcap?PTcap*2:256; PT=realloc(PT,PTcap*sizeof*PT); } PT[NPT]=pt; PIX[I]=NPT++; }
    }
    return I;
}
static inline void symm(int I,double *x){
    int ix=PIX[I]; if(ix<0) return; const PermT *pt=&PT[ix]; double y[MAXA]; int n=NSL[I];
    for(int k=0;k<n;k++){ double a=0; for(int j=0;j<pt->n;j++) a+=x[pt->pm[j][k]]; y[k]=a/pt->n; }
    for(int k=0;k<n;k++) x[k]=y[k];
}
static void play_card(GS *s,int p,int c){
    s->hand[p]&=~((wiz_set)1<<c); s->seq[s->nseq++]=(uint8_t)ctype(c); wiz_trick_play(&s->tr,c);
    if(s->tr.n==NP){ int w=wiz_trick_winner(&s->tr,s->trump); int ws=(s->leader+w)%NP; s->tricks[ws]++; s->leader=ws; wiz_trick_init(&s->tr); }
}
static int new_node(void){ if(NN==NNcap){ NNcap=NNcap?NNcap*2:(1<<16); ND=realloc(ND,(size_t)NNcap*sizeof*ND); } return NN++; }
static int build(GS s){
    int act[8], nact, kind, p;
    for(;;){
        if(s.up>=0 && wiz_is_wizard(s.up) && !s.named){ kind=K_NAME; p=NP-1; nact=WIZ_NS; for(int i=0;i<nact;i++) act[i]=i; break; }
        if(s.nb<NP){ kind=K_BID; p=s.nb; nact=B1; for(int i=0;i<nact;i++) act[i]=i; break; }
        int empty=1; for(int q=0;q<NP;q++) if(s.hand[q]) empty=0;
        if(empty){ int bc=0,tc=0,m=1; for(int q=0;q<NP;q++){ bc+=s.bid[q]*m; tc+=s.tricks[q]*m; m*=B1; }
            int nd=new_node(); ND[nd].is=-1-(bc*NBC+tc); ND[nd].nact=0; ND[nd].skip=NN; return nd; }
        p=(s.leader+s.tr.n)%NP; wiz_set L=wiz_legal(s.hand[p],s.tr.led);
        wiz_set wm=(((wiz_set)1<<WIZ_NW)-1)<<NSU, jm=(((wiz_set)1<<WIZ_NJ)-1)<<(NSU+WIZ_NW);
        if(L&wm) L=(L&~wm)|((L&wm)&(~(L&wm)+1)); if(L&jm) L=(L&~jm)|((L&jm)&(~(L&jm)+1));
        if(__builtin_popcountll(L)==1){ play_card(&s,p,__builtin_ctzll(L)); continue; }
        kind=K_PLAY; nact=0; for(wiz_set x=L;x;x&=x-1) act[nact++]=__builtin_ctzll(x); break;
    }
    if(nact>MAXA) DIE("too many actions");
    uint8_t slot[MAXA]; int I=get_is(&s,p,kind,act,nact,slot);
    int nd=new_node(); ND[nd].is=I; ND[nd].nact=(uint8_t)nact; memcpy(ND[nd].slot,slot,nact);
    for(int j=0;j<nact;j++){ GS t=s; t.ndec[p]++; t.lastI[p]=I; t.lastS[p]=slot[j];
        if(kind==K_NAME){ t.trump=act[j]; t.named=1; } else if(kind==K_BID){ t.bid[p]=act[j]; t.nb++; } else play_card(&t,p,act[j]);
        build(t); }
    ND[nd].skip=NN; return nd;
}
static uint64_t enc_deal(int g,int up,const wiz_set *hand){
    uint64_t e= up<0?0:(uint64_t)(tmap[g][ctype(up)]+1); int sh=4; GS s; 
    for(int p=0;p<NP;p++){ int ht[8]; s.hand[p]=hand[p]; int nh=sorted_types(&s,p,g,ht); for(int i=0;i<nh;i++){ e|=(uint64_t)(ht[i]+1)<<sh; sh+=4; } }
    return e;
}
static void rec_deal(int p,wiz_set avail,int up,wiz_set *hand,int start,int cnt){
    if(p==NP){ if(NRAW==RAWcap){ RAWcap=RAWcap?RAWcap*2:4096; RAW=realloc(RAW,RAWcap*sizeof*RAW); }
        uint64_t best=~0ull; for(int g=0;g<NG;g++){ uint64_t e=enc_deal(g,up,hand); if(e<best) best=e; }
        RAW[NRAW].enc=best; RAW[NRAW].up=up; memcpy(RAW[NRAW].hand,hand,NP*sizeof(wiz_set)); NRAW++; return; }
    if(cnt==Rr){ rec_deal(p+1,avail,up,hand,0,0); return; }
    for(int c=start;c<NC;c++) if(avail>>c&1){ hand[p]|=(wiz_set)1<<c; rec_deal(p,avail&~((wiz_set)1<<c),up,hand,c+1,cnt+1); hand[p]&=~((wiz_set)1<<c); }
}
static int cmp_raw(const void *a,const void *b){ uint64_t x=((const RawDeal*)a)->enc,y=((const RawDeal*)b)->enc; return x<y?-1:x>y; }
static void *xc(size_t n,size_t sz){ void *p=calloc(n?n:1,sz); if(!p) DIE("out of memory"); return p; }
static void setup_round(int r){
    ROUND=r; Rr=r; B1=r+1; NBC=1; for(int i=0;i<NP;i++) NBC*=B1; NTU=NBC*NBC; HASUP=(NP*r<NC);
    NRAW=0; wiz_set all=(((wiz_set)1)<<NC)-1, hand[NP]; memset(hand,0,sizeof hand);
    if(HASUP) for(int u=0;u<NC;u++) rec_deal(0,all&~((wiz_set)1<<u),u,hand,0,0); else rec_deal(0,all,-1,hand,0,0);
    qsort(RAW,NRAW,sizeof*RAW,cmp_raw);
    free(DL); DL=xc(NRAW,sizeof*DL); NDEAL=0;
    for(int i=0;i<NRAW;){ int j=i; while(j<NRAW&&RAW[j].enc==RAW[i].enc) j++;
        DL[NDEAL].up=RAW[i].up; memcpy(DL[NDEAL].hand,RAW[i].hand,sizeof hand); DL[NDEAL].w=(double)(j-i)/NRAW; NDEAL++; i=j; }
    NN=0; NIS=0; NPT=0; if(!IScap) is_grow(); ht_rebuild();
    free(DROOT); DROOT=xc(NDEAL,sizeof*DROOT);
    for(int d=0;d<NDEAL;d++){ GS s; memset(&s,0,sizeof s); memcpy(s.hand,DL[d].hand,sizeof hand); s.up=DL[d].up;
        s.trump= (s.up>=0 && s.up<NSU) ? wiz_suit(s.up) : WIZ_NOTRUMP; wiz_trick_init(&s.tr); for(int p=0;p<NP;p++){ s.lastI[p]=-1; s.lastS[p]=-1; } DROOT[d]=build(s); }
    size_t n=(size_t)NIS*MAXA;
    free(REG);free(SACC);free(SIG);free(AVG);free(RST);free(QBR);free(BIDMASS);free(BIDMADE);free(QV);free(QW);free(STAMP);free(CFLAG);free(DFLAG);free(BRC);free(CMN);free(CMX);
    REG=xc(n,8);SACC=xc(n,8);SIG=xc(n,8);AVG=xc(n,8);RST=xc(n,8);QBR=xc(n,8);BIDMASS=xc(n,8);BIDMADE=xc(n,8);QV=xc(n,8);QW=xc(NIS,8);
    STAMP=xc(NIS,4);CFLAG=xc(NIS,1);DFLAG=xc(NIS,1);BRC=xc(NIS,1);CMN=xc(NIS,8);CMX=xc(NIS,8); passid=0; RST_ready=0;
    free(PIR); PIR=xc(NIS,8); for(int p=0;p<NP;p++){ free(ISL[p]); ISL[p]=xc(NIS,4); NISL[p]=0; } for(int I=0;I<NIS;I++) ISL[OWN[I]][NISL[OWN[I]]++]=I;
}

/* ---------------- strategies ---------------- */
static void fallback(int I,double *sg){
    int leg=LEG[I],n=NSL[I]; double tot=0;
    for(int k=0;k<n;k++){ if(!(leg>>k&1)){ sg[k]=0; continue; }
        if(!SEED) sg[k]=1; else { double u=((smix(smix((uint64_t)I*8+k)^(SEED*0x2545F4914F6CDD1DULL)^((uint64_t)ROUND<<40))>>11)+1)*(1.0/9007199254740994.0); sg[k]=-log(u); }
        tot+=sg[k]; }
    for(int k=0;k<n;k++) sg[k]/=tot;
    if(SEED) symm(I,sg);
}
static void uniform(int I,double *sg){ int leg=LEG[I],n=NSL[I],c=__builtin_popcount(leg); for(int k=0;k<n;k++) sg[k]=(leg>>k&1)?1.0/c:0; }
static void conv_strategy(int I,double *sg){ if(OPT_CONV==1&&RST_ready) memcpy(sg,RST+(size_t)I*MAXA,MAXA*sizeof(double)); else uniform(I,sg); }
static void rm_from(int I,double *R,double *sg){
    double x[MAXA]; int n=NSL[I],leg=LEG[I]; for(int k=0;k<n;k++) x[k]=R[k]; symm(I,x);
    if(OPT_PLUS){ for(int k=0;k<n;k++){ if(x[k]<0) x[k]=0; R[k]=x[k]; } }      /* regret matching+: floor the (symmetrized) cumulative regret */
    double tot=0; for(int k=0;k<n;k++) if((leg>>k&1)&&x[k]>0) tot+=x[k];
    if(tot>EPSR*Wcum && tot>0){ for(int k=0;k<n;k++) sg[k]=((leg>>k&1)&&x[k]>0)?x[k]/tot:0;
        if(OPT_THR>0){ double t2=0; for(int k=0;k<n;k++){ if(sg[k]<OPT_THR) sg[k]=0; t2+=sg[k]; } if(t2>0) for(int k=0;k<n;k++) sg[k]/=t2; else fallback(I,sg); } }
    else fallback(I,sg);
}
static inline void compute_sigma(int I){ if(CFLAG[I]) conv_strategy(I,SIG+(size_t)I*MAXA); else rm_from(I,REG+(size_t)I*MAXA,SIG+(size_t)I*MAXA); }
static void finalize_avg(void){
    for(int I=0;I<NIS;I++){ double *a=AVG+(size_t)I*MAXA; int n=NSL[I],leg=LEG[I];
        if(CFLAG[I]){ conv_strategy(I,a); continue; }
        double x[MAXA]; for(int k=0;k<n;k++) x[k]=SACC[(size_t)I*MAXA+k]; symm(I,x);
        double tot=0; for(int k=0;k<n;k++) if(leg>>k&1) tot+=x[k];
        if(tot>0){ for(int k=0;k<n;k++) a[k]=(leg>>k&1)?x[k]/tot:0; } else rm_from(I,REG+(size_t)I*MAXA,a); }
}

/* ---------------- CFR (linear weights, alternating updates, pruning on zero opponent reach) ---------------- */
static double *UCUR; static int trav; static double wt, wta;
static double cfr(int nd,double po,double pi){
    const Node *n=&ND[nd];
    if(!n->nact) return UCUR[(size_t)(-1-n->is)*NP+trav];
    int I=n->is; double *sg=SIG+(size_t)I*MAXA;
    if(STAMP[I]!=passid){ compute_sigma(I); STAMP[I]=passid; }
    int na=n->nact; uint8_t sl[MAXA]; memcpy(sl,n->slot,MAXA);
    if(OWN[I]!=trav){ double v=0; int c=nd+1;
        for(int j=0;j<na;j++){ double s=sg[sl[j]]; if(s>0) v+=s*cfr(c,po*s,pi); c=ND[c].skip; }
        return v; }
    double va[MAXA], v=0; int c=nd+1;
    for(int j=0;j<na;j++){ double s=sg[sl[j]]; va[j]=cfr(c,po,pi*s); v+=s*va[j]; c=ND[c].skip; }
    if(!CFLAG[I]){ double *R=REG+(size_t)I*MAXA; double f=wt*po; for(int j=0;j<na;j++) R[sl[j]]+=f*(va[j]-v); }
    return v;
}
static void cfr_iter(int t){
    wt= OPT_PLUS ? 1.0 : pow((double)t,OPT_RA); wta=pow((double)t,OPT_GA);
    for(int i=0;i<NP;i++){ trav=i; passid++; for(int d=0;d<NDEAL;d++) cfr(DROOT[d],DL[d].w,1.0);
        /* exact average-strategy update of player i: own reach of every one of his information sets (parents come first) */
        const int32_t *L=ISL[i]; int nl=NISL[i];
        for(int x=0;x<nl;x++){ int I=L[x]; int P=PAR[I]; double pr= P<0 ? 1.0 : PIR[P]*SIG[(size_t)P*MAXA+PSL[I]]; PIR[I]=pr; if(pr<=0) continue;
            double *sg=SIG+(size_t)I*MAXA; if(STAMP[I]!=passid){ compute_sigma(I); STAMP[I]=passid; }
            double *S=SACC+(size_t)I*MAXA; double f=wta*pr; int n=NSL[I]; for(int k=0;k<n;k++) S[k]+=f*sg[k]; } }
    Wcum+=wt;
}

/* ---------------- evaluation of a profile (seat mask: bit p set = seat p plays the round-objective strategy) ---------------- */
static int EV_collect; static unsigned EV_mask; static const double *EV_U; static double *TERMP;
typedef struct { double reach,tv,diff,up,dn; } BStat;
static BStat BST[NP], PST[NP]; static double KMCNT,KMSW,KMDEC;
static void ev(int nd,double pr,double *out){
    const Node *n=&ND[nd];
    if(!n->nact){ int tu=-1-n->is; memcpy(out,EV_U+(size_t)tu*ECH,ECH*sizeof(double)); if(EV_collect) TERMP[tu]+=pr; return; }
    int I=n->is,p=OWN[I],na=n->nact; const double *sg=((EV_mask>>p)&1)?RST+(size_t)I*MAXA:AVG+(size_t)I*MAXA;
    double ch[MAXA][ECH]; int have[MAXA]; int km=EV_collect&&DFLAG[I]&&na>=2;
    for(int k=0;k<ECH;k++) out[k]=0;
    int c=nd+1;
    for(int j=0;j<na;j++){ double s=sg[n->slot[j]]; have[j]=0;
        if(s>0){ ev(c,pr*s,ch[j]); for(int k=0;k<ECH;k++) out[k]+=s*ch[j][k]; have[j]=1; }
        else if(km){ int sv=EV_collect; EV_collect=0; ev(c,0,ch[j]); EV_collect=sv; have[j]=1; }
        c=ND[c].skip; }
    if(!EV_collect) return;
    if(km){ double spread=0; for(int q=0;q<NP;q++){ if(q==p) continue; double lo=1e9,hi=-1e9; for(int j=0;j<na;j++){ if(ch[j][q]<lo) lo=ch[j][q]; if(ch[j][q]>hi) hi=ch[j][q]; } if(hi-lo>spread) spread=hi-lo; }
        KMDEC+=pr; if(spread>1e-9){ KMCNT+=pr; KMSW+=pr*spread; out[NP]=0; } }
    const double *M=AVG+(size_t)I*MAXA,*Rs=RST+(size_t)I*MAXA; int ns=NSL[I];
    if(KIND[I]==K_BID){ double tv=0,em=0,er=0,up=0,dn=0,cr=0;
        for(int b=0;b<ns;b++){ tv+=fabs(M[b]-Rs[b]); em+=b*M[b]; er+=b*Rs[b]; up+=M[b]*cr; cr+=Rs[b]; dn+=M[b]*(1-cr); }
        BST[p].reach+=pr; BST[p].tv+=pr*tv/2; BST[p].diff+=pr*(em-er); BST[p].up+=pr*up; BST[p].dn+=pr*dn;
        for(int j=0;j<na;j++){ int b=n->slot[j]; if(M[b]>0&&have[j]){ BIDMASS[(size_t)I*MAXA+b]+=pr*M[b]; BIDMADE[(size_t)I*MAXA+b]+=pr*M[b]*ch[j][NP+1+p]; } } }
    else if(KIND[I]==K_PLAY){ double tv=0; for(int b=0;b<ns;b++) tv+=fabs(M[b]-Rs[b]); PST[p].reach+=pr; PST[p].tv+=pr*tv/2; }
}
static void eval_profile(unsigned mask,const double *U,int collect,double *out){
    EV_mask=mask; EV_U=U; double acc[ECH]; for(int k=0;k<ECH;k++) acc[k]=0;
    for(int d=0;d<NDEAL;d++){ double o[ECH]; EV_collect=collect; ev(DROOT[d],DL[d].w,o); for(int k=0;k<ECH;k++) acc[k]+=DL[d].w*o[k]; }
    EV_collect=0; memcpy(out,acc,sizeof acc);
}

/* ---------------- exact best response of one seat against AVG (level by level over his own decisions) ---------------- */
static int brI, brL; static const double *UBRp;
static double brpass(int nd,double po){
    const Node *n=&ND[nd];
    if(!n->nact) return UBRp[-1-n->is];
    int I=n->is,na=n->nact;
    if(OWN[I]!=brI){ const double *sg=AVG+(size_t)I*MAXA; double v=0; int c=nd+1;
        for(int j=0;j<na;j++){ double s=sg[n->slot[j]]; if(s>0) v+=s*brpass(c,po*s); c=ND[c].skip; } return v; }
    int lv=LVL[I];
    if(lv>brL){ int k=BRC[I];
        if(PIX[I]<0){ int c=nd+1; for(int j=0;j<na;j++){ if(n->slot[j]==k) return brpass(c,po); c=ND[c].skip; } DIE("br: chosen slot not at node"); }
        const PermT *pt=&PT[PIX[I]]; double va[MAXA]; int need=0; for(int j=0;j<pt->n;j++) need|=1<<pt->pm[j][k];
        int c=nd+1; for(int j=0;j<na;j++){ if(need>>n->slot[j]&1) va[n->slot[j]]=brpass(c,po); c=ND[c].skip; }
        double v=0; for(int j=0;j<pt->n;j++) v+=va[pt->pm[j][k]]; return v/pt->n; }
    int c=nd+1;
    if(lv==brL){ double *Q=QBR+(size_t)I*MAXA; for(int j=0;j<na;j++){ Q[n->slot[j]]+=po*brpass(c,po); c=ND[c].skip; } return 0; }
    for(int j=0;j<na;j++){ brpass(c,po); c=ND[c].skip; }
    return 0;
}
static double best_response(int seat,const double *Useat){
    brI=seat; UBRp=Useat; int maxlv=0; for(int I=0;I<NIS;I++) if(OWN[I]==seat&&LVL[I]>maxlv) maxlv=LVL[I];
    for(int L=maxlv;L>=0;L--){ brL=L;
        for(int I=0;I<NIS;I++) if(OWN[I]==seat&&LVL[I]==L) for(int k=0;k<MAXA;k++) QBR[(size_t)I*MAXA+k]=0;
        for(int d=0;d<NDEAL;d++) brpass(DROOT[d],DL[d].w);
        for(int I=0;I<NIS;I++) if(OWN[I]==seat&&LVL[I]==L){ double q[MAXA]; int n=NSL[I],leg=LEG[I],bk=-1; for(int k=0;k<n;k++) q[k]=QBR[(size_t)I*MAXA+k]; symm(I,q);
            for(int k=0;k<n;k++) if((leg>>k&1)&&(bk<0||q[k]>q[bk])) bk=k; BRC[I]=(int8_t)bk; } }
    brL=-1; double v=0; for(int d=0;d<NDEAL;d++) v+=DL[d].w*brpass(DROOT[d],DL[d].w);
    return v;
}
/* counterfactual values of every bid under the profile's own continuation (for the misleading-bid analysis) */
static int qI;
static double qpass(int nd,double po){
    const Node *n=&ND[nd];
    if(!n->nact) return UCUR[(size_t)(-1-n->is)*NP+qI];
    int I=n->is,na=n->nact; const double *sg=AVG+(size_t)I*MAXA; double v=0; int c=nd+1;
    if(OWN[I]!=qI){ for(int j=0;j<na;j++){ double s=sg[n->slot[j]]; if(s>0) v+=s*qpass(c,po*s); c=ND[c].skip; } return v; }
    for(int j=0;j<na;j++){ double x=qpass(c,po); v+=sg[n->slot[j]]*x; if(KIND[I]==K_BID) QV[(size_t)I*MAXA+n->slot[j]]+=po*x; c=ND[c].skip; }
    if(KIND[I]==K_BID) QW[I]+=po;
    return v;
}
/* structural pass: is the owner's utility the same at every terminal below every node of an information set? */
static void mmpass(int nd,double *mn,double *mx){
    const Node *n=&ND[nd];
    if(!n->nact){ const double *u=UCUR+(size_t)(-1-n->is)*NP; for(int p=0;p<NP;p++) mn[p]=mx[p]=u[p]; return; }
    for(int p=0;p<NP;p++){ mn[p]=1e300; mx[p]=-1e300; }
    int c=nd+1; for(int j=0;j<n->nact;j++){ double a[NP],b[NP]; mmpass(c,a,b); for(int p=0;p<NP;p++){ if(a[p]<mn[p]) mn[p]=a[p]; if(b[p]>mx[p]) mx[p]=b[p]; } c=ND[c].skip; }
    int I=n->is,p=OWN[I]; if(mn[p]<CMN[I]) CMN[I]=mn[p]; if(mx[p]>CMX[I]) CMX[I]=mx[p];
}
static int structural(int use){
    for(int I=0;I<NIS;I++){ CMN[I]=1e300; CMX[I]=-1e300; }
    for(int d=0;d<NDEAL;d++){ double a[NP],b[NP]; mmpass(DROOT[d],a,b); }
    int nfree=0; for(int I=0;I<NIS;I++){ int c=(CMX[I]-CMN[I]<1e-12); CFLAG[I]=(uint8_t)(use&&c); DFLAG[I]=(uint8_t)(c&&CMX[I]<1e-12); if(!c) nfree++; }
    return nfree;
}

/* ---------------- printable information sets, strategy dump ---------------- */
static void tname(int t,char *b){ if(t==TW) strcpy(b,"W"); else if(t==TJ) strcpy(b,"J"); else sprintf(b,"%c%d",'a'+t/WIZ_NR,t%WIZ_NR); }
static void is_describe(int I,char *out){
    char b[16]; uint64_t A=KA[I],B=KB[I]; char *o=out; o+=sprintf(o,"seat %d hand [",OWN[I]+1);
    for(int i=0;i<4;i++){ int x=(B>>(4*i))&15; if(x){ tname(x-1,b); o+=sprintf(o,"%s%s",i?" ":"",b); } }
    o+=sprintf(o,"]"); int up=(B>>16)&15, tr=(B>>20)&7, nb=(B>>24)&3;
    if(up){ tname(up-1,b); o+=sprintf(o," upcard %s",b); } if(tr) o+=sprintf(o," trump %c",'a'+tr-1); else o+=sprintf(o," no trump");
    o+=sprintf(o," earlier bids ["); for(int i=0;i<nb;i++) o+=sprintf(o,"%s%d",i?",":"",(int)((B>>(26+3*i))&7)); o+=sprintf(o,"]");
    if(A){ o+=sprintf(o," played ["); for(int i=0;i<16;i++){ int x=(A>>(4*i))&15; if(!x) break; tname(x-1,b); o+=sprintf(o,"%s%s",i?" ":"",b); } o+=sprintf(o,"]"); }
}
static void dump_state(FILE *f,int round,const int *sc,const double *strat){
    for(int I=0;I<NIS;I++){ uint64_t A=KA[I],B=KB[I]; int nb=(B>>24)&3;
        fprintf(f,"R%d S",round); for(int p=0;p<NP;p++) fprintf(f,"%s%d",p?",":"",sc[p]);
        fprintf(f," K%d P%d U%d T%d N%d B",KIND[I],OWN[I],(int)((B>>16)&15)-1,(int)((B>>20)&7)-1,(int)((B>>23)&1));
        for(int i=0;i<nb;i++) fprintf(f,"%s%d",i?",":"",(int)((B>>(26+3*i))&7));
        fprintf(f," Q"); for(int i=0;i<16;i++){ int x=(A>>(4*i))&15; if(!x) break; fprintf(f,"%s%d",i?",":"",x-1); }
        fprintf(f," H"); int ht[4],nh=0; for(int i=0;i<4;i++){ int x=(B>>(4*i))&15; if(x){ fprintf(f,"%s%d",nh?",":"",x-1); ht[nh++]=x-1; } }
        fprintf(f," :"); int k=0;
        for(int s=0;s<NSL[I];s++){ int lab; if(KIND[I]==K_PLAY){ while(k>0&&k<nh&&ht[k]==ht[k-1]) k++; lab=ht[k++]; } else lab=s;
            if(LEG[I]>>s&1) fprintf(f," %d=%.17g",lab,strat[(size_t)I*MAXA+s]); }
        fprintf(f,"\n"); }
}

/* ---------------- match driver ---------------- */
typedef struct { int sc[NP]; double v[NP],brv[NP],brr[NP],lgain[NP],vmk[NMASK][NP],q; int cat[NP],iters,copyof; BStat bst[NP],pst[NP];
                 double kmcnt,kmsw,kmdec,nm[NP],nms[NP]; double *trans; char ex[400]; double exmass,exgap; double cpu; } SR;
static int NST[NROUNDS+2]; static int (*STS[NROUNDS+2])[NP]; static int *STIX[NROUNDS+2]; static SR *RES[NROUNDS+2];
static int skey(const int *sc){ int k=0,m=1; for(int p=1;p<NP;p++){ int x=sc[p]+SOFF; if(x<0||x>=SBASE) DIE("score out of range"); k+=x*m; m*=SBASE; } return k; }
static int SKN(void){ int m=1; for(int p=1;p<NP;p++) m*=SBASE; return m; }
static void share(const int *tot,double *u){
    int m=tot[0],k=0; for(int p=1;p<NP;p++) if(tot[p]>m) m=tot[p]; for(int p=0;p<NP;p++) if(tot[p]==m) k++;
    for(int p=0;p<NP;p++) u[p]= tot[p]==m ? (OPT_TIELOSS ? (k==1?1.0:0.0) : 1.0/k) : 0.0;
}
static void next_state(const int *sc,int r,int bc,int tc,int *ns){
    int b1=r+1,tot[NP]; for(int p=0;p<NP;p++){ int b=bc%b1,x=tc%b1; bc/=b1; tc/=b1; tot[p]=sc[p]+wiz_score(b,x)/10; }
    for(int j=0;j<NP;j++) ns[j]=tot[(j+1)%NP]; int z=ns[0]; for(int j=0;j<NP;j++) ns[j]-=z;
}
static int valid_tc(int r,int tc){ int b1=r+1,s=0; for(int p=0;p<NP;p++){ s+=tc%b1; tc/=b1; } return s==r; }
static void enum_states(void){
    int kn=SKN();
    for(int t=1;t<=NROUNDS;t++){ STIX[t]=malloc(kn*sizeof(int)); for(int i=0;i<kn;i++) STIX[t][i]=-1; STS[t]=malloc(kn*sizeof*STS[t]); NST[t]=0; }
    int z[NP]; memset(z,0,sizeof z); STIX[1][skey(z)]=0; memcpy(STS[1][0],z,sizeof z); NST[1]=1;
    for(int t=1;t<NROUNDS;t++){ int b1=t+1,nbc=1; for(int i=0;i<NP;i++) nbc*=b1;
        for(int s=0;s<NST[t];s++) for(int bc=0;bc<nbc;bc++) for(int tc=0;tc<nbc;tc++){ if(!valid_tc(t,tc)) continue;
            int ns[NP]; next_state(STS[t][s],t,bc,tc,ns); int k=skey(ns); if(STIX[t+1][k]<0){ STIX[t+1][k]=NST[t+1]; memcpy(STS[t+1][NST[t+1]],ns,sizeof ns); NST[t+1]++; } } }
    for(int t=1;t<=NROUNDS;t++){   /* sort states lexicographically (neighbours adjacent) */
        int n=NST[t]; for(int i=1;i<n;i++){ int tmp[NP]; memcpy(tmp,STS[t][i],sizeof tmp); int j=i; while(j>0&&memcmp(STS[t][j-1],tmp,sizeof tmp)>0){ memcpy(STS[t][j],STS[t][j-1],sizeof tmp); j--; } memcpy(STS[t][j],tmp,sizeof tmp); }
        for(int i=0;i<n;i++) STIX[t][skey(STS[t][i])]=i; RES[t]=xc(n,sizeof(SR)); }
}
static double *UM,*UBR[NP],*EVU,*UMK; static int *NXT;
static FILE *LOG;
static void lg(const char *fmt,...){ va_list ap; __builtin_va_start(ap,fmt); vfprintf(stdout,fmt,ap); __builtin_va_end(ap); if(LOG){ __builtin_va_start(ap,fmt); vfprintf(LOG,fmt,ap); __builtin_va_end(ap);} fflush(stdout); }

static void solve_round_objective(double *nashconv,double *vals,double *gains){
    for(int tu=0;tu<NTU;tu++){ int bc=tu/NBC,tc=tu%NBC; for(int p=0;p<NP;p++){ int b=bc%B1,x=tc%B1; bc/=B1; tc/=B1; UM[(size_t)tu*NP+p]=wiz_score(b,x); } }
    UCUR=UM; RST_ready=0; structural(1);
    memset(REG,0,(size_t)NIS*MAXA*8); memset(SACC,0,(size_t)NIS*MAXA*8); Wcum=0; uint64_t sv=SEED; SEED=0;
    for(int t=1;t<=OPT_RT;t++) cfr_iter(t);
    finalize_avg(); SEED=sv;
    for(int tu=0;tu<NTU;tu++){ for(int p=0;p<NP;p++) EVU[(size_t)tu*ECH+p]=UM[(size_t)tu*NP+p]; for(int k=NP;k<ECH;k++) EVU[(size_t)tu*ECH+k]=0; }
    double o[ECH]; memcpy(RST,AVG,(size_t)NIS*MAXA*8); eval_profile(0,EVU,0,o); *nashconv=0;
    for(int p=0;p<NP;p++){ for(int tu=0;tu<NTU;tu++) UBR[p][tu]=UM[(size_t)tu*NP+p]; double b=best_response(p,UBR[p]); vals[p]=o[p]; gains[p]=b-o[p]; *nashconv+=b-o[p]; }
    RST_ready=1;
}
static void process_state(int t,int s){
    SR *R=&RES[t][s]; const int *sc=STS[t][s]; memcpy(R->sc,sc,sizeof R->sc); double t0=cpu(); int last=(t==NROUNDS);
    int smask[NMASK]; for(int m=0;m<NMASK;m++){ smask[m]=0; for(int p=0;p<NP;p++) if(m>>((p+t-1)%NP)&1) smask[m]|=1<<p; }
    memset(UM,0,(size_t)NTU*NP*8); memset(EVU,0,(size_t)NTU*ECH*8); memset(UMK,0,(size_t)NMASK*NTU*NP*8);
    for(int p=0;p<NP;p++) memset(UBR[p],0,(size_t)NTU*8);
    double umin[NP],umax[NP]; for(int p=0;p<NP;p++){ umin[p]=1e9; umax[p]=-1e9; }
    for(int tu=0;tu<NTU;tu++){ int bc=tu/NBC,tc=tu%NBC; NXT[tu]=-1; if(!valid_tc(Rr,tc)) continue;
        double *eu=EVU+(size_t)tu*ECH; { int b=bc,x=tc; for(int p=0;p<NP;p++){ eu[NP+1+p]=(b%B1==x%B1); b/=B1; x/=B1; } }
        if(last){ int tot[NP],b=bc,x=tc; for(int p=0;p<NP;p++){ tot[p]=sc[p]+wiz_score(b%B1,x%B1)/10; b/=B1; x/=B1; }
            double u[NP]; share(tot,u); for(int p=0;p<NP;p++){ UM[(size_t)tu*NP+p]=u[p]; UBR[p][tu]=u[p]; for(int m=0;m<NMASK;m++) UMK[((size_t)m*NTU+tu)*NP+p]=u[p]; } eu[NP]=1; }
        else { int ns[NP]; next_state(sc,Rr,bc,tc,ns); int ix=STIX[t+1][skey(ns)]; if(ix<0) DIE("next state missing"); NXT[tu]=ix; const SR *N=&RES[t+1][ix];
            for(int p=0;p<NP;p++){ int q=(p-1+NP)%NP; UM[(size_t)tu*NP+p]=N->v[q]; UBR[p][tu]=N->brv[q]; for(int m=0;m<NMASK;m++) UMK[((size_t)m*NTU+tu)*NP+p]=N->vmk[m][q]; } eu[NP]=N->q; }
        for(int p=0;p<NP;p++){ double u=UM[(size_t)tu*NP+p]; eu[p]=u; if(u<umin[p]) umin[p]=u; if(u>umax[p]) umax[p]=u; } }
    int mx=sc[0],nmx=0; for(int p=1;p<NP;p++) if(sc[p]>mx) mx=sc[p]; for(int p=0;p<NP;p++) if(sc[p]==mx) nmx++;
    for(int p=0;p<NP;p++) R->cat[p]= umax[p]<1e-12 ? 3 : (umin[p]>1-1e-12 ? 4 : (sc[p]==mx ? (nmx==1?0:1) : 2));
    UCUR=UM; int nfree=structural(1);
    memset(REG,0,(size_t)NIS*MAXA*8); memset(SACC,0,(size_t)NIS*MAXA*8); Wcum=0;
    int T= last?OPT_T:OPT_T2; double tol= last?OPT_TOL:OPT_TOL2; int it=0; double o[ECH],lg_[NP]; double gsum=0;
    for(int p=0;p<NP;p++) lg_[p]=0;
    if(nfree==0) T=0;
    int nextchk=OPT_K;
    for(;;){
        if(it>=T || it==nextchk){
            finalize_avg(); eval_profile(0,EVU,0,o); gsum=0;
            for(int p=0;p<NP;p++){ if(T==0){ lg_[p]=0; continue; } double b; if(last) b=best_response(p,UBR[p]); else { static double *tmp=NULL; static int tn=0; if(tn<NTU){ tmp=realloc(tmp,(size_t)NTU*8); tn=NTU; } for(int tu=0;tu<NTU;tu++) tmp[tu]=UM[(size_t)tu*NP+p]; b=best_response(p,tmp); }
                lg_[p]=b-o[p]; gsum+=lg_[p]; }
            if(OPT_VERB>=3) lg("     check it=%d gain sum=%.3e cpu=%.2fs\n",it,gsum,cpu()-t0);
            if(it>=T || (gsum<=tol && it>=OPT_MINT)) break;
            nextchk*=2; if(nextchk>T) nextchk=T;
        }
        it++; cfr_iter(it);
    }
    R->iters=it; for(int p=0;p<NP;p++){ R->v[p]=o[p]; R->lgain[p]=lg_[p]; }
    /* full certificate: deviator's value with his own best-response continuation values */
    for(int p=0;p<NP;p++){ if(last) R->brv[p]=o[p]+lg_[p]; else R->brv[p]=best_response(p,UBR[p]); if(T==0&&last) R->brv[p]=o[p]; }
    /* statistics pass */
    memset(BST,0,sizeof BST); memset(PST,0,sizeof PST); KMCNT=KMSW=KMDEC=0; memset(TERMP,0,(size_t)NTU*8);
    memset(BIDMASS,0,(size_t)NIS*MAXA*8); memset(BIDMADE,0,(size_t)NIS*MAXA*8);
    eval_profile(0,EVU,1,o); R->q=o[NP]; memcpy(R->bst,BST,sizeof BST); memcpy(R->pst,PST,sizeof PST); R->kmcnt=KMCNT; R->kmsw=KMSW; R->kmdec=KMDEC;
    if(!last){ R->trans=xc(NST[t+1],8); for(int tu=0;tu<NTU;tu++) if(TERMP[tu]>0) R->trans[NXT[tu]]+=TERMP[tu]; }
    /* mixed profiles: bit k of m set = the player who starts in seat k of round 1 plays the round-objective strategy */
    for(int p=0;p<NP;p++) R->vmk[0][p]=R->v[p];
    if(OPT_MASKS) for(int m=1;m<NMASK;m++){ static double *tmp=NULL; static int tn=0; if(tn<NTU){ tmp=realloc(tmp,(size_t)NTU*ECH*8); tn=NTU; }
        memcpy(tmp,EVU,(size_t)NTU*ECH*8); for(int tu=0;tu<NTU;tu++) for(int p=0;p<NP;p++) tmp[(size_t)tu*ECH+p]=UMK[((size_t)m*NTU+tu)*NP+p];
        double om[ECH]; eval_profile(smask[m],tmp,0,om); for(int p=0;p<NP;p++) R->vmk[m][p]=om[p]; }
    /* exact best response of one seat to opponents who all play the round-objective strategy (whole match, by backward induction) */
    if(OPT_BRR){ static double *tmp=NULL; static int tn=0; if(tn<NTU){ tmp=realloc(tmp,(size_t)NTU*8); tn=NTU; }
        double *sw=AVG; AVG=RST;
        for(int p=0;p<NP;p++){ for(int tu=0;tu<NTU;tu++) tmp[tu]= last ? UBR[p][tu] : (NXT[tu]>=0 ? RES[t+1][NXT[tu]].brr[(p-1+NP)%NP] : 0.0); R->brr[p]=best_response(p,tmp); }
        AVG=sw; }
    /* bids that are never made */
    memset(QV,0,(size_t)NIS*MAXA*8); memset(QW,0,(size_t)NIS*8);
    for(int p=0;p<NP;p++){ qI=p; for(int d=0;d<NDEAL;d++) qpass(DROOT[d],DL[d].w); }
    R->exmass=0; R->ex[0]=0; for(int p=0;p<NP;p++) R->nm[p]=R->nms[p]=0;
    for(int I=0;I<NIS;I++){ if(KIND[I]!=K_BID||CFLAG[I]) continue; const double *bm=BIDMASS+(size_t)I*MAXA,*bd=BIDMADE+(size_t)I*MAXA;
        for(int b=0;b<NSL[I];b++){ if(bm[b]<1e-12||bd[b]>1e-9*bm[b]) continue;
            double qb=QV[(size_t)I*MAXA+b]/QW[I],alt=-1; for(int c=0;c<NSL[I];c++) if(c!=b){ double x=QV[(size_t)I*MAXA+c]/QW[I]; if(x>alt) alt=x; }
            R->nm[OWN[I]]+=bm[b]; if(qb-alt>1e-6){ R->nms[OWN[I]]+=bm[b];
                if(bm[b]*(qb-alt)>R->exmass*R->exgap){ R->exmass=bm[b]; R->exgap=qb-alt; char d[300]; is_describe(I,d); char *o2=R->ex; o2+=sprintf(o2,"%s | bids %d (prob %.3f, never made) | P(win) by bid:",d,b,AVG[(size_t)I*MAXA+b]);
                    for(int c=0;c<NSL[I];c++) o2+=sprintf(o2," %d:%.4f",c,QV[(size_t)I*MAXA+c]/QW[I]);
                    o2+=sprintf(o2," | round-objective bids:"); for(int c=0;c<NSL[I];c++) o2+=sprintf(o2," %d:%.2f",c,RST[(size_t)I*MAXA+c]); } } } }
    if(OPT_DUMP && (!OPT_DUMPONE || (OPT_DUMPROUND==t && !memcmp(OPT_DUMPSC,sc,sizeof OPT_DUMPSC)))){ FILE *f=fopen(OPT_DUMP,"a"); if(!f) DIE("cannot open dump"); dump_state(f,t,sc,AVG); fclose(f); }
    R->cpu=cpu()-t0;
    if(OPT_PRECISE){ lg("STATEX %d",t); for(int p=0;p<NP;p++) lg(" %d",sc[p]*10); for(int p=0;p<NP;p++) lg(" %.12f",R->v[p]); for(int p=0;p<NP;p++) lg(" %.12f",R->brv[p]); lg("\n"); }
    if(OPT_VERB>=2 || (OPT_VERB>=1 && !last)){ lg("  r%d s%-3d sc=",t,s); for(int p=0;p<NP;p++) lg("%s%d",p?",":"",sc[p]*10); lg(" it=%d v=",it); for(int p=0;p<NP;p++) lg("%s%.5f",p?"/":"",R->v[p]);
        lg(" local gain="); for(int p=0;p<NP;p++) lg("%s%.2e",p?"/":"",R->lgain[p]); lg(" cum gain="); for(int p=0;p<NP;p++) lg("%s%.2e",p?"/":"",R->brv[p]-R->v[p]); lg(" cpu=%.2fs\n",R->cpu); }
}
static const char *CATN[5]={"sole leader","tied for the lead","trailer within reach","out of contention","already won"};

int main(int argc,char **argv){
    int selftest=0, buildonly=0;
    for(int i=1;i<argc;i++){ const char *a=argv[i];
        if(!strcmp(a,"--iters")) OPT_T=atoi(argv[++i]); else if(!strcmp(a,"--iters-early")) OPT_T2=atoi(argv[++i]);
        else if(!strcmp(a,"--riters")) OPT_RT=atoi(argv[++i]); else if(!strcmp(a,"--check")) OPT_K=atoi(argv[++i]);
        else if(!strcmp(a,"--tol")) OPT_TOL=atof(argv[++i]); else if(!strcmp(a,"--tol-early")) OPT_TOL2=atof(argv[++i]);
        else if(!strcmp(a,"--miniters")) OPT_MINT=atoi(argv[++i]);
        else if(!strcmp(a,"--seed")) SEED=strtoull(argv[++i],0,10); else if(!strcmp(a,"--conv")) OPT_CONV=(argv[++i][0]=='R');
        else if(!strcmp(a,"--tieloss")) OPT_TIELOSS=atoi(argv[++i]); else if(!strcmp(a,"--masks")) OPT_MASKS=atoi(argv[++i]);
        else if(!strcmp(a,"--out")) OPT_OUT=argv[++i]; else if(!strcmp(a,"--dump")) OPT_DUMP=argv[++i]; else if(!strcmp(a,"--verb")) OPT_VERB=atoi(argv[++i]);
        else if(!strcmp(a,"--dumpstate")){ OPT_DUMPONE=1; OPT_DUMPROUND=atoi(argv[++i]); for(int p=0;p<NP;p++) OPT_DUMPSC[p]=atoi(argv[++i]); }
        else if(!strcmp(a,"--selftest")) selftest=1; else if(!strcmp(a,"--buildonly")) buildonly=1;
        else if(!strcmp(a,"--ra")) OPT_RA=atof(argv[++i]); else if(!strcmp(a,"--ga")) OPT_GA=atof(argv[++i]); else if(!strcmp(a,"--plus")) OPT_PLUS=atoi(argv[++i]); else if(!strcmp(a,"--thr")) OPT_THR=atof(argv[++i]); else if(!strcmp(a,"--only")) OPT_ONLY=atoi(argv[++i]); else if(!strcmp(a,"--precise")) OPT_PRECISE=1; else if(!strcmp(a,"--brr")) OPT_BRR=atoi(argv[++i]);
        else DIE("unknown option %s",a); }
    if(OPT_T2<0) OPT_T2=OPT_T; if(OPT_TOL2<0) OPT_TOL2=OPT_TOL;
    if(NC%NP) DIE("deck size not divisible by players");
    init_group();
    if(selftest){   /* terminal utilities on hand-checkable score vectors */
        int tests[][3]={{4,3,3},{3,3,1},{2,2,2},{-1,5,5},{0,-2,-3},{7,7,6}};
        for(int tl=0;tl<2;tl++){ OPT_TIELOSS=tl; for(unsigned i=0;i<sizeof tests/sizeof tests[0];i++){ double u[NP]; share(tests[i],u);
            printf("tieloss=%d totals",tl); for(int p=0;p<NP;p++) printf(" %d",tests[i][p]*10); printf(" -> shares"); for(int p=0;p<NP;p++) printf(" %.6f",u[p]); printf("\n"); } }
        return 0; }
    if(OPT_OUT) LOG=fopen(OPT_OUT,"w");
    if(OPT_DUMP){ FILE *f=fopen(OPT_DUMP,"w"); if(f) fclose(f); }
    double T0=cpu();
    lg("# mg: deck %dx%d+%dW+%dJ (%d cards), %d players, %d rounds, objective=match (tie %s), convention at indifferent sets=%s, seed=%llu\n",WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NC,NP,NROUNDS,OPT_TIELOSS?"= loss":"split",OPT_CONV?"round-objective strategy":"uniform",(unsigned long long)SEED);
    lg("# iterations: last round max %d (tol %.1e), earlier rounds max %d (tol %.1e), first check at %d, round objective %d\n",OPT_T,OPT_TOL,OPT_T2,OPT_TOL2,OPT_K,OPT_RT);
    enum_states();
    for(int t=1;t<=NROUNDS;t++) lg("# round %d: %d score states\n",t,NST[t]);
    double rnc[NROUNDS+2],rval[NROUNDS+2][NP],rgain[NROUNDS+2][NP];
    for(int t=NROUNDS;t>=1;t--){
        double tb=cpu(); setup_round(t);
        free(UM);free(EVU);free(UMK);free(NXT);free(TERMP); for(int p=0;p<NP;p++){ free(UBR[p]); UBR[p]=xc(NTU,8); }
        UM=xc((size_t)NTU*NP,8); EVU=xc((size_t)NTU*ECH,8); UMK=xc((size_t)NMASK*NTU*NP,8); NXT=xc(NTU,sizeof(int)); TERMP=xc(NTU,8);
        lg("# round %d: %d id-level deals, %d deal orbits, %d tree nodes, %d information sets (%d with a non-trivial stabilizer), build %.2fs\n",t,NRAW,NDEAL,NN,NIS,NPT,cpu()-tb);
        if(buildonly) continue;
        tb=cpu(); solve_round_objective(&rnc[t],rval[t],rgain[t]);
        lg("# round %d round-objective profile: %d iterations, values by seat",t,OPT_RT); for(int p=0;p<NP;p++) lg(" %.4f",rval[t][p]); lg(" points; best-response gains"); for(int p=0;p<NP;p++) lg(" %.5f",rgain[t][p]); lg(" (sum %.5f points), %.2fs\n",rnc[t],cpu()-tb);
        if(OPT_DUMP && !OPT_DUMPONE){ FILE *f=fopen(OPT_DUMP,"a"); int z[NP]; for(int p=0;p<NP;p++) z[p]=99; dump_state(f,t,z,RST); fclose(f); }
        tb=cpu(); double mxg=0; long totit=0;
        for(int s=0;s<NST[t];s++){ if(OPT_ONLY>=0){ if(s!=OPT_ONLY) continue; process_state(t,s); lg("# --only: stopping after one state\n"); return 0; } process_state(t,s); totit+=RES[t][s].iters; for(int p=0;p<NP;p++) if(RES[t][s].lgain[p]>mxg) mxg=RES[t][s].lgain[p]; }
        lg("# round %d match objective: %d states solved, %ld iterations in total, largest local gain of one seat %.2e, %.2fs\n",t,NST[t],totit,mxg,cpu()-tb);
    }
    if(buildonly) return 0;
    /* ---- results ---- */
    SR *R0=&RES[1][0]; double tg=0;
    lg("\nRESULT win probability by starting position (seat in round 1; seat %d deals first)\n",NP);
    for(int k=0;k<NP;k++){ double g=R0->brv[k]-R0->v[k]; tg+=g; lg("RESULT start seat %d: win %.6f  best-response win %.6f  gain %.4f pp\n",k+1,R0->v[k],R0->brv[k],100*g); }
    lg("RESULT total best-response gain (sum over starting positions) %.4f pp\n",100*tg);
    if(OPT_MASKS){ lg("\nMIXED profiles (R = round-objective strategy in every round, M = match profile); win probability by starting seat\n");
        for(int m=0;m<NMASK;m++){ lg("MIXED "); for(int k=0;k<NP;k++) lg("%c",(m>>k&1)?'R':'M'); for(int k=0;k<NP;k++) lg(" %.6f",R0->vmk[m][k]); lg("\n"); }
        for(int k=0;k<NP;k++) lg("COST of playing R at start seat %d among M players: %.4f pp (%.6f -> %.6f)\n",k+1,100*(R0->vmk[0][k]-R0->vmk[1<<k][k]),R0->vmk[0][k],R0->vmk[1<<k][k]);
        for(int k=0;k<NP;k++) lg("GAIN of playing M at start seat %d among R players: %.4f pp (%.6f -> %.6f)\n",k+1,100*(R0->vmk[(NMASK-1)^(1<<k)][k]-R0->vmk[NMASK-1][k]),R0->vmk[NMASK-1][k],R0->vmk[(NMASK-1)^(1<<k)][k]); }
    if(OPT_BRR&&OPT_MASKS) for(int k=0;k<NP;k++) lg("BRR start seat %d: exact best response to opponents who all play the round-objective strategy wins %.6f (round-objective strategy there %.6f, match-profile strategy there %.6f)\n",k+1,R0->brr[k],R0->vmk[NMASK-1][k],R0->vmk[(NMASK-1)^(1<<k)][k]);
    /* forward pass: reach probability of every score state under the match profile */
    double *reach[NROUNDS+2]; for(int t=1;t<=NROUNDS;t++) reach[t]=xc(NST[t],8); reach[1][0]=1;
    for(int t=1;t<NROUNDS;t++) for(int s=0;s<NST[t];s++) for(int j=0;j<NST[t+1];j++) reach[t+1][j]+=reach[t][s]*RES[t][s].trans[j];
    lg("\nSTATS by round and score category of the bidder (weights = reach under the match profile)\n");
    lg("STATS round category | share of bid decisions | bid differs from round-objective bid (expected total variation) | P(higher) | P(lower) | mean bid change | play differs (TV, per play decision)\n");
    for(int t=1;t<=NROUNDS;t++) for(int c=0;c<5;c++){ BStat b={0,0,0,0,0},pl={0,0,0,0,0}; double tot=0;
        for(int s=0;s<NST[t];s++) for(int p=0;p<NP;p++){ const SR *R=&RES[t][s]; double w=reach[t][s]; tot+=w*R->bst[p].reach; if(R->cat[p]!=c) continue;
            b.reach+=w*R->bst[p].reach; b.tv+=w*R->bst[p].tv; b.diff+=w*R->bst[p].diff; b.up+=w*R->bst[p].up; b.dn+=w*R->bst[p].dn; pl.reach+=w*R->pst[p].reach; pl.tv+=w*R->pst[p].tv; }
        if(b.reach>0) lg("STATS %d %-22s | %.4f | %.4f | %.4f | %.4f | %+.4f | %.4f\n",t,CATN[c],b.reach/tot,b.tv/b.reach,b.up/b.reach,b.dn/b.reach,b.diff/b.reach,pl.reach>0?pl.tv/pl.reach:0.0); }
    lg("\nKINGMAKER decisions (a player with no way left to win has two or more legal actions; 'decides' = his choice changes another player's win probability)\n");
    for(int t=1;t<=NROUNDS;t++){ double a=0,b=0,c=0,out=0; for(int s=0;s<NST[t];s++){ double w=reach[t][s]; a+=w*RES[t][s].kmdec; b+=w*RES[t][s].kmcnt; c+=w*RES[t][s].kmsw; for(int p=0;p<NP;p++) if(RES[t][s].cat[p]==3) out+=w; }
        lg("KINGMAKER round %d: expected players out of contention before the round %.4f; expected decisions by a player who cannot win %.4f per match, of which deciding %.4f; mean swing when deciding %.4f\n",t,out,a,b,b>0?c/b:0.0); }
    lg("KINGMAKER probability that a match contains at least one deciding kingmaker decision: %.4f\n",1-R0->q);
    lg("\nNEVER-MADE bids (bid chosen with positive probability that the bidder never makes under the profile, at a decision where his win probability depends on his play)\n");
    for(int t=1;t<=NROUNDS;t++){ double a=0,b=0; for(int s=0;s<NST[t];s++) for(int p=0;p<NP;p++){ a+=reach[t][s]*RES[t][s].nm[p]; b+=reach[t][s]*RES[t][s].nms[p]; }
        lg("NEVERMADE round %d: %.5f of bid decisions per seat-round (sum over seats %.5f), strictly better than every other bid: %.5f\n",t,a/NP,a,b); }
    for(int t=1;t<=NROUNDS;t++){ int best[5]; int nb=0; double used[5];
        for(int k=0;k<5;k++){ int bi=-1; double bv=0; for(int s=0;s<NST[t];s++){ int skip=0; for(int j=0;j<nb;j++) if(best[j]==s) skip=1; if(skip) continue; double v=reach[t][s]*RES[t][s].exmass; if(v>bv){ bv=v; bi=s; } } if(bi<0) break; best[nb]=bi; used[nb]=bv; nb++; }
        for(int j=0;j<nb;j++){ const SR *R=&RES[t][best[j]]; lg("EXAMPLE round %d scores",t); for(int p=0;p<NP;p++) lg(" %d",R->sc[p]*10); lg(" (state reach %.5f, mass in match %.6f, gain %.4f): %s\n",reach[t][best[j]],used[j],R->exgap,R->ex); } }
    lg("\nSTATE table (round, scores by seat x10 relative to seat 1, reach, iterations, win probability by seat, local best-response gain by seat, cumulative gain by seat, categories)\n");
    for(int t=1;t<=NROUNDS;t++) for(int s=0;s<NST[t];s++){ const SR *R=&RES[t][s]; lg("STATE %d",t); for(int p=0;p<NP;p++) lg(" %d",R->sc[p]*10); lg(" %.6f %d",reach[t][s],R->iters);
        for(int p=0;p<NP;p++) lg(" %.6f",R->v[p]); for(int p=0;p<NP;p++) lg(" %.2e",R->lgain[p]); for(int p=0;p<NP;p++) lg(" %.2e",R->brv[p]-R->v[p]); for(int p=0;p<NP;p++) lg(" %d",R->cat[p]); lg(" %.4f %.4f\n",R->kmcnt,R->q); }
    lg("\n# total CPU %.1f s\n",cpu()-T0);
    return 0;
}
