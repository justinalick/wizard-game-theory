/* mround.c -- X9: profile value, whole-match best response and local best response for ONE score state of ONE
 * round of a miniature 3-player Wizard match (M6, M9), read from the solver's strategy dump.
 *
 * Rules: ../rrules.h (the match referee's own rules engine, written from shared/RULES.md, cross-checked against
 * shared/wizard.h). The dump lookup (one stored line per suit-permutation orbit, found by trying every suit
 * permutation) follows ../laststate.c and ../refmatch.py; nothing is taken from ext/matchgame/mg.c except the dump's
 * text format. Unlike laststate.c this program handles rounds with an up-card (trump from a suited up-card; dealer
 * names trump after a Wizard; no trump after a Jester) and earlier rounds, whose terminal payoff is a continuation
 * value read from a file:
 *   VALUE  (profile):           payoff to seat s = V[next state][(s-1) mod 3]
 *   BRVAL  (whole-match BR):    payoff to the deviator d = B[next state][(d-1) mod 3]
 *                               (B = the deviator's own whole-match best-response value at the next state)
 *   LOCVAL (local BR):          payoff to the deviator d = V[next state][(d-1) mod 3]
 * In the last round the payoff is the match result (1/k to each of k tied leaders) and BRVAL = LOCVAL.
 * Seat rotation (RULES.md, "the deal passes to the left"): seat s of this round is seat s-1 of the next; seat 1 deals.
 *
 * Deals are enumerated by card identity. By default deals that differ only by a permutation of the suits are
 * evaluated once with their multiplicity. This is exact because the identity-level strategy is DEFINED from the
 * orbit's stored line, so it is suit-symmetric whenever no information set has two stored lines that disagree
 * (counted and reported: "NOT invariant"). --nosym enumerates every deal (for checking the reduction).
 *
 * Arithmetic: IEEE double for the tree walk, long double accumulators for values and masses; probabilities
 * exactly as dumped.
 *
 * Build: gcc -O3 -march=native -I.. -DRS=3 -DRR=2 -DRW=2 -DRJ=1 -o mround_m9 mround.c -lm   (M9)
 *        gcc -O3 -march=native -I.. -DRS=2 -DRR=2 -DRW=1 -DRJ=1 -o mround_m6 mround.c -lm   (M6)
 * Run:   mround DUMP ROUND s1 s2 s3 [CONTFILE] [--devs MASK] [--nosym] [--noloc]
 *        DUMP: text dump (only lines "R<ROUND> S<s1>,<s2>,<s3> " are read); s = state label (totals x10, relative).
 *        CONTFILE (not for the last round): lines "s1 s2 s3 v1 v2 v3 b1 b2 b3" for the states of round ROUND+1.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
#include "rrules.h"

#define NPL 3
#define NRND (RNC/NPL)
#define NSUITED (RS*RR)
#define MAXHID 128
#define DIE(...) do{ fprintf(stderr,"FATAL: "); fprintf(stderr,__VA_ARGS__); fprintf(stderr,"\n"); exit(2);}while(0)
#if RNC > 9 || RS > 3 || NRND > 3
#error "deck too large for the key packing"
#endif

static int RD, LAST, SL[NPL];               /* round = cards per player; last round?; state label */

/* ---------- suit permutations ---------- */
static int NG, G[24][4], PC[24][RNC];
static int dtype(int c){ int k=r_kind(c); if(k==R_SUITED) return r_suit(c)*RR+r_rank(c); return NSUITED+(k==R_WIZARD?0:1); }
static int mtype(int g,int t){ return t<NSUITED ? G[g][t/RR]*RR+t%RR : t; }
static void init_perms(void){
    int p[RS]; for(int i=0;i<RS;i++) p[i]=i;
    /* all permutations in lexicographic order */
    NG=0;
    for(;;){
        for(int i=0;i<RS;i++) G[NG][i]=p[i];
        for(int c=0;c<RNC;c++) PC[NG][c]= r_kind(c)==R_SUITED ? r_make(p[r_suit(c)],r_rank(c)) : c;
        NG++;
        int i=RS-2; while(i>=0&&p[i]>p[i+1]) i--; if(i<0) break;
        int j=RS-1; while(p[j]<p[i]) j--; int t=p[i]; p[i]=p[j]; p[j]=t;
        for(int a=i+1,b=RS-1;a<b;a++,b--){ t=p[a]; p[a]=p[b]; p[b]=t; }
    }
}
static unsigned pmask(int g,unsigned m){ unsigned o=0; for(int c=0;c<RNC;c++) if(m>>c&1u) o|=1u<<PC[g][c]; return o; }

/* ---------- stored lines ---------- */
typedef struct { uint64_t k1,k2; int n; int lab[4]; double p[4]; } Ent;
static Ent *ENT; static long NENT, ENTcap; static int64_t *HT; static uint64_t HTmask;
static uint64_t mix(uint64_t x){ x+=0x9E3779B97F4A7C15ULL; x=(x^(x>>30))*0xBF58476D1CE4E5B9ULL; x=(x^(x>>27))*0x94D049BB133111EBULL; return x^(x>>31); }
/* k1: K | P<<2 | (U+1)<<4 | (T+1)<<8 | N<<11 | nb<<12 | bids<<14 | sorted hand types (+1, 4 bits each)<<20 ; k2: played types (+1) */
static void skey(int K,int P,int U,int T,int N,int nb,const int *b,int nh,const int *ht,int nq,const int *qt,uint64_t *k1,uint64_t *k2){
    uint64_t a=(uint64_t)K|(uint64_t)P<<2|(uint64_t)(U+1)<<4|(uint64_t)(T+1)<<8|(uint64_t)N<<11|(uint64_t)nb<<12;
    for(int i=0;i<nb;i++) a|=(uint64_t)b[i]<<(14+2*i);
    for(int i=0;i<nh;i++) a|=(uint64_t)(ht[i]+1)<<(20+4*i);
    uint64_t q=0; for(int i=0;i<nq;i++) q|=(uint64_t)(qt[i]+1)<<(4*i);
    *k1=a; *k2=q;
}
static long ht_find(uint64_t k1,uint64_t k2){ uint64_t h=mix(k1^mix(k2))&HTmask; int64_t e; while((e=HT[h])>=0){ if(ENT[e].k1==k1&&ENT[e].k2==k2) return e; h=(h+1)&HTmask; } return -1; }
static int parse_list(const char *s,int *out,int max){ int n=0; while(*s){ char *e; long v=strtol(s,&e,10); if(e==s) break; if(n>=max) DIE("list too long"); out[n++]=(int)v; s=e; if(*s==',') s++; } return n; }
static long D_zero=0, D_neg=0; static double D_minpos=1, D_maxdev=0;
static void load_dump(const char *path){
    FILE *f=fopen(path,"r"); if(!f) DIE("cannot open %s",path);
    char *line=NULL; size_t cap=0; char want[64]; sprintf(want,"R%d S%d,%d,%d ",RD,SL[0],SL[1],SL[2]); size_t wl=strlen(want);
    while(getline(&line,&cap,f)>0){
        if(strncmp(line,want,wl)) continue;
        char *tok[40]; int nt=0; for(char *t=strtok(line+wl," \n");t&&nt<40;t=strtok(NULL," \n")) tok[nt++]=t;
        if(nt<10||tok[0][0]!='K'||tok[1][0]!='P'||tok[2][0]!='U'||tok[3][0]!='T'||tok[4][0]!='N'||tok[5][0]!='B'||tok[6][0]!='Q'||tok[7][0]!='H'||strcmp(tok[8],":")) DIE("bad dump line");
        int K=atoi(tok[0]+1), P=atoi(tok[1]+1), U=atoi(tok[2]+1), T=atoi(tok[3]+1), N=atoi(tok[4]+1);
        if(K<0||K>2) DIE("node kind %d",K);
        int b[8],q[16],h[8]; int nb=parse_list(tok[5]+1,b,3), nq=parse_list(tok[6]+1,q,3*NRND), nh=parse_list(tok[7]+1,h,NRND);
        for(int i=1;i<nh;i++) if(h[i]<h[i-1]) DIE("hand types not sorted in dump");
        if(NENT==ENTcap){ ENTcap=ENTcap?ENTcap*2:1<<16; ENT=realloc(ENT,(size_t)ENTcap*sizeof*ENT); }
        Ent *e=&ENT[NENT++]; skey(K,P,U,T,N,nb,b,nh,h,nq,q,&e->k1,&e->k2); e->n=nt-9; if(e->n<1||e->n>4) DIE("bad action count");
        double s=0;
        for(int i=0;i<e->n;i++){ char *eq=strchr(tok[9+i],'='); if(!eq) DIE("bad action token"); e->lab[i]=atoi(tok[9+i]); e->p[i]=strtod(eq+1,NULL);
            if(e->p[i]<0) D_neg++; if(e->p[i]==0) D_zero++; else if(e->p[i]<D_minpos) D_minpos=e->p[i]; s+=e->p[i]; }
        if(fabs(s-1)>D_maxdev) D_maxdev=fabs(s-1);
    }
    fclose(f); free(line);
    if(!NENT) DIE("no lines for round %d state %d,%d,%d",RD,SL[0],SL[1],SL[2]);
    uint64_t c=1024; while(c<(uint64_t)NENT*3) c<<=1; HTmask=c-1; HT=malloc(c*sizeof*HT); for(uint64_t i=0;i<c;i++) HT[i]=-1;
    for(long e=0;e<NENT;e++){ uint64_t h=mix(ENT[e].k1^mix(ENT[e].k2))&HTmask; while(HT[h]>=0){ if(ENT[HT[h]].k1==ENT[e].k1&&ENT[HT[h]].k2==ENT[e].k2) DIE("duplicate information set in dump"); h=(h+1)&HTmask; } HT[h]=e; }
}

/* ---------- identity-level lookup, cached ---------- */
static uint64_t *CK; static int64_t *CV; static uint64_t CMASK, CCOUNT; static uint8_t *USED;
static long L_calls=0, L_distinct=0, L_forced=0, L_multi=0, L_stabbad=0; static double L_stabmax=0;
static void cache_init(uint64_t c){ CMASK=c-1; CK=malloc(c*sizeof*CK); CV=malloc(c*sizeof*CV); for(uint64_t i=0;i<c;i++) CV[i]=-1; CCOUNT=0; }
static void cache_grow(void){
    uint64_t oc=CMASK+1; uint64_t *ok=CK; int64_t *ov=CV; cache_init(oc*2);
    for(uint64_t i=0;i<oc;i++) if(ov[i]>=0){ uint64_t h=mix(ok[i])&CMASK; while(CV[h]>=0) h=(h+1)&CMASK; CK[h]=ok[i]; CV[h]=ov[i]; CCOUNT++; }
    free(ok); free(ov);
}
/* probabilities of the actions: kind 0 name (pr[suit]), 1 bid (pr[bid]), 2 play (pr[card id], L = legal mask) */
static void expand(const Ent *e,int g,int kind,unsigned L,double *pr){
    if(kind==1){ if(e->n!=RD+1) DIE("bid line without all bids"); for(int i=0;i<e->n;i++){ if(e->lab[i]!=i) DIE("bid labels"); pr[i]=e->p[i]; } return; }
    if(kind==0){ if(e->n!=RS) DIE("naming line without all suits");
        for(int a=0;a<RS;a++){ int j=-1; for(int i=0;i<e->n;i++) if(e->lab[i]==G[g][a]) j=i; if(j<0) DIE("naming labels"); pr[a]=e->p[j]; } return; }
    int cnt[4]={0,0,0,0}, idx[RNC];
    for(int c=0;c<RNC;c++) if(L>>c&1u){ int t=mtype(g,dtype(c)), j=-1; for(int i=0;i<e->n;i++) if(e->lab[i]==t) j=i;
        if(j<0) DIE("LEGAL-SET MISMATCH: the rules allow a card type the stored line does not have"); idx[c]=j; cnt[j]++; }
    for(int i=0;i<e->n;i++) if(!cnt[i]) DIE("LEGAL-SET MISMATCH: stored line has an action type the rules do not allow");
    for(int c=0;c<RNC;c++) if(L>>c&1u) pr[c]=e->p[idx[c]]/cnt[idx[c]];
}
/* identity key: kind 2 | seat 2 | nb 2 | bids 6 | hand 9 | trump+1 2 | named 1 | up+1 4 | played ids+1 (4 bits each) */
static void get_probs(int kind,int seat,int nb,const int *bids,unsigned hand,int nq,const int *seq,int up,int trump,int named,unsigned L,double *pr){
    L_calls++;
    if(kind==2){ int t0=-1, multi=0, n=0; for(int c=0;c<RNC;c++) if(L>>c&1u){ n++; int t=dtype(c); if(t0<0) t0=t; else if(t!=t0) multi=1; }
        if(!multi){ for(int c=0;c<RNC;c++) if(L>>c&1u) pr[c]=1.0/n; L_forced++; return; } }
    uint64_t ik=(uint64_t)kind|(uint64_t)seat<<2|(uint64_t)nb<<4;
    for(int i=0;i<nb;i++) ik|=(uint64_t)bids[i]<<(6+2*i);
    ik|=(uint64_t)hand<<12|(uint64_t)(trump+1)<<21|(uint64_t)named<<23|(uint64_t)(up+1)<<24;
    for(int i=0;i<nq;i++) ik|=(uint64_t)(seq[i]+1)<<(28+4*i);
    uint64_t h=mix(ik)&CMASK;
    while(CV[h]>=0){ if(CK[h]==ik){ expand(&ENT[CV[h]>>5],(int)(CV[h]&31),kind,L,pr); return; } h=(h+1)&CMASK; }
    L_distinct++;
    int ht0[8], nh=0, qt0[16]; for(int c=0;c<RNC;c++) if(hand>>c&1u) ht0[nh++]=dtype(c); for(int i=0;i<nq;i++) qt0[i]=dtype(seq[i]);
    int ut0 = up>=0 ? dtype(up) : -1;
    long found=-1; int fg=-1, hits=0; double ref[RNC]={0}, cur[RNC]={0};
    for(int g=0;g<NG;g++){
        int ht[8], qt[16]; for(int i=0;i<nh;i++){ int t=mtype(g,ht0[i]); int j=i; while(j>0&&ht[j-1]>t){ ht[j]=ht[j-1]; j--; } ht[j]=t; }
        for(int i=0;i<nq;i++) qt[i]=mtype(g,qt0[i]);
        uint64_t k1,k2; skey(kind,seat,up>=0?mtype(g,ut0):-1,trump>=0?G[g][trump]:-1,named,nb,bids,nh,ht,nq,qt,&k1,&k2);
        long e=ht_find(k1,k2); if(e<0) continue;
        hits++;
        if(found<0){ found=e; fg=g; expand(&ENT[e],g,kind,L,ref); }
        else { if(e!=found) DIE("two different stored lines for one information set");
            expand(&ENT[e],g,kind,L,cur); double d=0; int na=kind==2?RNC:(kind==1?RD+1:RS);
            for(int a=0;a<na;a++) if(kind!=2||(L>>a&1u)){ double x=fabs(cur[a]-ref[a]); if(x>d) d=x; }
            if(d>0){ L_stabbad++; if(d>L_stabmax) L_stabmax=d; } }
    }
    if(found<0) DIE("MISSING information set: kind %d seat %d hand 0x%x up %d trump %d named %d nb %d nq %d",kind,seat+1,hand,up,trump,named,nb,nq);
    if(hits>1) L_multi++;
    USED[found]=1;
    CK[h]=ik; CV[h]=found<<5|fg; CCOUNT++;
    if(CCOUNT*2>CMASK) cache_grow();
    int na=kind==2?RNC:(kind==1?RD+1:RS); for(int a=0;a<na;a++) if(kind!=2||(L>>a&1u)) pr[a]=ref[a];
}

/* ---------- payoffs ---------- */
#define OFF 64
typedef struct { int have; double v[NPL], b[NPL]; } Cont;
static Cont CT[2*OFF][2*OFF];
static int BIDS[NPL], SEQ[3*NRND], NSEQ, TRICKS[NPL];
static void next_state(int *ns){
    int tot[NPL]; for(int s=0;s<NPL;s++) tot[s]=SL[s]+r_score(BIDS[s],TRICKS[s])/10;
    int n[NPL]; for(int j=0;j<NPL;j++) n[j]=tot[(j+1)%NPL];
    for(int j=0;j<NPL;j++) ns[j]=n[j]-n[0];
}
static const Cont *cont_now(void){
    int ns[NPL]; next_state(ns);
    if(ns[1]+OFF<0||ns[1]+OFF>=2*OFF||ns[2]+OFF<0||ns[2]+OFF>=2*OFF) DIE("next state out of range");
    const Cont *c=&CT[ns[1]+OFF][ns[2]+OFF]; if(!c->have) DIE("no continuation value for next state %d,%d,%d",ns[0],ns[1],ns[2]);
    return c;
}
static void match_util(double *u){
    int tot[NPL], m=-1000000, k=0;
    for(int s=0;s<NPL;s++){ tot[s]=SL[s]*10+r_score(BIDS[s],TRICKS[s]); if(tot[s]>m) m=tot[s]; }
    for(int s=0;s<NPL;s++) if(tot[s]==m) k++;
    for(int s=0;s<NPL;s++) u[s]= tot[s]==m ? 1.0/k : 0.0;
}
static long double NEXTP[2*OFF][2*OFF];   /* long double accumulators: summation error well below 1e-15 */

/* ---------- profile evaluation ---------- */
static unsigned HAND[NPL]; static int UP, TRUMP, NAMED; static long double ACC[NPL], MASS;
static long EV_leaves=0, EV_nodes=0;
static void ev_play(int leader,int tn,int led,double p){
    if(NSEQ==NPL*RD){
        if(LAST){ double u[NPL]; match_util(u); for(int s=0;s<NPL;s++) ACC[s]+=p*u[s]; }
        else { const Cont *c=cont_now(); for(int s=0;s<NPL;s++) ACC[s]+=p*c->v[(s+NPL-1)%NPL];
               int ns[NPL]; next_state(ns); NEXTP[ns[1]+OFF][ns[2]+OFF]+=p; }
        MASS+=p; EV_leaves++; return; }
    int seat=(leader+tn)%NPL; unsigned L=r_legal(HAND[seat],led); double pr[RNC];
    get_probs(2,seat,NPL,BIDS,HAND[seat],NSEQ,SEQ,UP,TRUMP,NAMED,L,pr); EV_nodes++;
    for(int c=0;c<RNC;c++) if(L>>c&1u){ if(pr[c]==0) continue;
        HAND[seat]^=1u<<c; SEQ[NSEQ++]=c;
        if(tn==NPL-1){ int w=(leader+r_winner(&SEQ[NSEQ-NPL],NPL,TRUMP))%NPL; TRICKS[w]++; ev_play(w,0,R_LED_OPEN,p*pr[c]); TRICKS[w]--; }
        else ev_play(leader,tn+1,r_led_after(led,c),p*pr[c]);
        NSEQ--; HAND[seat]^=1u<<c; }
}
static void ev_bid(int seat,double p){
    if(seat==NPL){ ev_play(0,0,R_LED_OPEN,p); return; }
    double pr[RNC]; get_probs(1,seat,seat,BIDS,HAND[seat],0,SEQ,UP,TRUMP,NAMED,0,pr); EV_nodes++;
    for(int b=0;b<=RD;b++){ if(pr[b]==0) continue; BIDS[seat]=b; ev_bid(seat+1,p*pr[b]); }
}
static void ev_deal(double p){
    if(UP>=0&&r_kind(UP)==R_WIZARD){
        double pr[RNC]; get_probs(0,NPL-1,0,BIDS,HAND[NPL-1],0,SEQ,UP,-1,0,0,pr); EV_nodes++;
        for(int s=0;s<RS;s++){ if(pr[s]==0) continue; TRUMP=s; NAMED=1; ev_bid(0,p*pr[s]); }
        TRUMP=-1; NAMED=0;
    } else { TRUMP=(UP>=0&&r_kind(UP)==R_SUITED)?r_suit(UP):R_NOTRUMP; NAMED=0; ev_bid(0,p); }
}
static int popc(unsigned x){ return __builtin_popcount(x); }

/* canonical form of a deal under suit permutations */
static uint64_t dcode(unsigned h0,unsigned h1,unsigned h2,int up){ return (uint64_t)h0|(uint64_t)h1<<9|(uint64_t)h2<<18|(uint64_t)(up+1)<<27; }
typedef struct { unsigned h[NPL]; int up; long mult; } Deal;
static Deal *DL; static long NDL, NDEALS;
static int NOSYM=0;
static void make_deals(void){
    unsigned all=(1u<<RNC)-1; long cap=1<<16; DL=malloc(cap*sizeof*DL); NDL=0; NDEALS=0;
    /* map canonical code -> index (simple open addressing) */
    uint64_t hm=1<<20; uint64_t *hk=malloc(hm*sizeof*hk); long *hv=malloc(hm*sizeof*hv); for(uint64_t i=0;i<hm;i++) hv[i]=-1;
    for(unsigned h0=0;h0<=all;h0++){ if(popc(h0)!=RD) continue;
     for(unsigned h1=0;h1<=all;h1++){ if(popc(h1)!=RD||(h1&h0)) continue;
      for(unsigned h2=0;h2<=all;h2++){ if(popc(h2)!=RD||(h2&(h0|h1))) continue;
        unsigned rest=all&~(h0|h1|h2);
        for(int up=(rest?0:-1); up<(rest?RNC:0); up++){ if(up>=0&&!(rest>>up&1u)) continue;
          NDEALS++;
          uint64_t best=dcode(h0,h1,h2,up); unsigned bh[3]={h0,h1,h2}; int bu=up;
          if(!NOSYM) for(int g=1;g<NG;g++){ unsigned a=pmask(g,h0),b=pmask(g,h1),c=pmask(g,h2); int u=up>=0?PC[g][up]:-1; uint64_t k=dcode(a,b,c,u);
              if(k<best){ best=k; bh[0]=a; bh[1]=b; bh[2]=c; bu=u; } }
          uint64_t x=mix(best)&(hm-1); while(hv[x]>=0&&hk[x]!=best) x=(x+1)&(hm-1);
          if(hv[x]<0){ if(NDL==cap){ cap*=2; DL=realloc(DL,cap*sizeof*DL); } hk[x]=best; hv[x]=NDL; DL[NDL].h[0]=bh[0]; DL[NDL].h[1]=bh[1]; DL[NDL].h[2]=bh[2]; DL[NDL].up=bu; DL[NDL].mult=0; NDL++; }
          DL[hv[x]].mult++;
        } } } }
    free(hk); free(hv);
}
static void evaluate(double *v){
    memset(ACC,0,sizeof ACC); MASS=0; memset(NEXTP,0,sizeof NEXTP);
    for(long i=0;i<NDL;i++){ for(int s=0;s<NPL;s++) HAND[s]=DL[i].h[s]; UP=DL[i].up; NSEQ=0; memset(TRICKS,0,sizeof TRICKS); ev_deal((double)DL[i].mult); }
    for(int s=0;s<NPL;s++) v[s]=(double)(ACC[s]/NDEALS);
}

/* ---------- exact best response of one seat ---------- */
static int DEV, OTH[2], BRMODE; static unsigned DH, PLAYED, INIT[2][MAXHID];   /* BRMODE 1: whole-match (B), 0: local (V) */
static long BR_nodes=0;
static double payoff_dev(void){
    if(LAST){ double u[NPL]; match_util(u); return u[DEV]; }
    const Cont *c=cont_now(); return BRMODE ? c->b[(DEV+NPL-1)%NPL] : c->v[(DEV+NPL-1)%NPL];
}
static double br_play(int leader,int tn,int led,int na,const int *ix,const double *w){
    if(NSEQ==NPL*RD){ double s=0; for(int i=0;i<na;i++) s+=w[i]; return s*payoff_dev(); }
    int seat=(leader+tn)%NPL; BR_nodes++;
    if(seat==DEV){
        unsigned L=r_legal(DH,led); double best=-1e300;
        for(int c=0;c<RNC;c++) if(L>>c&1u){ double v;
            DH^=1u<<c; SEQ[NSEQ++]=c;
            if(tn==NPL-1){ int wn=(leader+r_winner(&SEQ[NSEQ-NPL],NPL,TRUMP))%NPL; TRICKS[wn]++; v=br_play(wn,0,R_LED_OPEN,na,ix,w); TRICKS[wn]--; }
            else v=br_play(leader,tn+1,r_led_after(led,c),na,ix,w);
            NSEQ--; DH^=1u<<c; if(v>best) best=v; }
        return best;
    }
    int oi=(seat==OTH[0])?0:1; static double prbuf[16][MAXHID][RNC]; double (*pr)[RNC]=prbuf[NSEQ]; unsigned any=0;
    for(int i=0;i<na;i++){ unsigned ho=INIT[oi][ix[i]]&~PLAYED, L=r_legal(ho,led); for(int c=0;c<RNC;c++) pr[i][c]=0;
        get_probs(2,seat,NPL,BIDS,ho,NSEQ,SEQ,UP,TRUMP,NAMED,L,pr[i]); any|=L; }
    double tot=0;
    for(int c=0;c<RNC;c++) if(any>>c&1u){ int ix2[MAXHID], n2=0; double w2[MAXHID];
        for(int i=0;i<na;i++) if(pr[i][c]>0){ ix2[n2]=ix[i]; w2[n2]=w[i]*pr[i][c]; n2++; }
        if(!n2) continue;
        PLAYED|=1u<<c; SEQ[NSEQ++]=c;
        if(tn==NPL-1){ int wn=(leader+r_winner(&SEQ[NSEQ-NPL],NPL,TRUMP))%NPL; TRICKS[wn]++; tot+=br_play(wn,0,R_LED_OPEN,n2,ix2,w2); TRICKS[wn]--; }
        else tot+=br_play(leader,tn+1,r_led_after(led,c),n2,ix2,w2);
        NSEQ--; PLAYED&=~(1u<<c); }
    return tot;
}
static double br_bid(int seat,int na,const int *ix,const double *w){
    if(seat==NPL) return br_play(0,0,R_LED_OPEN,na,ix,w);
    BR_nodes++;
    if(seat==DEV){ double best=-1e300; for(int b=0;b<=RD;b++){ BIDS[seat]=b; double v=br_bid(seat+1,na,ix,w); if(v>best) best=v; } return best; }
    int oi=(seat==OTH[0])?0:1; double pr[MAXHID][RNC];
    for(int i=0;i<na;i++) get_probs(1,seat,seat,BIDS,INIT[oi][ix[i]],0,SEQ,UP,TRUMP,NAMED,0,pr[i]);
    double tot=0;
    for(int b=0;b<=RD;b++){ int ix2[MAXHID], n2=0; double w2[MAXHID];
        for(int i=0;i<na;i++) if(pr[i][b]>0){ ix2[n2]=ix[i]; w2[n2]=w[i]*pr[i][b]; n2++; }
        if(!n2) continue;
        BIDS[seat]=b; tot+=br_bid(seat+1,n2,ix2,w2); }
    return tot;
}
static double br_deal(int na,const int *ix,const double *w){
    if(UP>=0&&r_kind(UP)==R_WIZARD){
        double res;
        if(DEV==NPL-1){ double best=-1e300; for(int s=0;s<RS;s++){ TRUMP=s; NAMED=1; double v=br_bid(0,na,ix,w); if(v>best) best=v; } res=best; }
        else { int oi=(OTH[0]==NPL-1)?0:1; double pr[MAXHID][RNC]; BR_nodes++;
            for(int i=0;i<na;i++) get_probs(0,NPL-1,0,BIDS,INIT[oi][ix[i]],0,SEQ,UP,-1,0,0,pr[i]);
            res=0;
            for(int s=0;s<RS;s++){ int ix2[MAXHID], n2=0; double w2[MAXHID];
                for(int i=0;i<na;i++) if(pr[i][s]>0){ ix2[n2]=ix[i]; w2[n2]=w[i]*pr[i][s]; n2++; }
                if(!n2) continue; TRUMP=s; NAMED=1; res+=br_bid(0,n2,ix2,w2); } }
        TRUMP=-1; NAMED=0; return res;
    }
    TRUMP=(UP>=0&&r_kind(UP)==R_SUITED)?r_suit(UP):R_NOTRUMP; NAMED=0; return br_bid(0,na,ix,w);
}
static double best_response(int dev,int mode){
    DEV=dev; BRMODE=mode; OTH[0]=dev==0?1:0; OTH[1]=dev==2?1:2; unsigned all=(1u<<RNC)-1; long double tot=0; long nd=0;
    /* classes of (own hand, up-card) under suit permutations */
    for(unsigned hd=0;hd<=all;hd++){ if(popc(hd)!=RD) continue; unsigned rest=all&~hd;
        int nups = (rest && popc(rest)>2*RD) ? 1 : 0;   /* an up-card exists iff 3*RD < RNC */
        for(int up=(nups?0:-1); up<(nups?RNC:0); up++){ if(up>=0&&!(rest>>up&1u)) continue;
            if(!NOSYM){ uint64_t me=(uint64_t)hd|(uint64_t)(up+1)<<9; int canon=1;
                for(int g=1;g<NG;g++){ uint64_t k=(uint64_t)pmask(g,hd)|(uint64_t)((up>=0?PC[g][up]:-1)+1)<<9; if(k<me){ canon=0; break; } }
                if(!canon) continue; }
            long mult=1;
            if(!NOSYM){ /* size of the orbit of (hd, up) */
                uint64_t seen[24]; int ns=0; for(int g=0;g<NG;g++){ uint64_t k=(uint64_t)pmask(g,hd)|(uint64_t)((up>=0?PC[g][up]:-1)+1)<<9; int f=0; for(int i=0;i<ns;i++) if(seen[i]==k) f=1; if(!f) seen[ns++]=k; } mult=ns; }
            unsigned rest2=rest&~(up>=0?1u<<up:0u); int nh=0;
            for(unsigned ha=0;ha<=all;ha++){ if(popc(ha)!=RD||(ha&~rest2)) continue;
                for(unsigned hb=0;hb<=all;hb++){ if(popc(hb)!=RD||(hb&~(rest2&~ha))) continue;   /* the other hand; undealt cards stay hidden */
                    if(nh>=MAXHID) DIE("too many hidden deals"); INIT[0][nh]=ha; INIT[1][nh]=hb; nh++; } }
            int ix[MAXHID]; double w[MAXHID]; for(int i=0;i<nh;i++){ ix[i]=i; w[i]=1.0; }
            DH=hd; UP=up; PLAYED=0; NSEQ=0; memset(TRICKS,0,sizeof TRICKS);
            tot+=mult*br_deal(nh,ix,w); nd+=mult*nh; } }
    if(nd!=NDEALS) DIE("deal count mismatch in best response (%ld vs %ld)",nd,NDEALS);
    return (double)(tot/nd);
}

static double cpu(void){ return (double)clock()/CLOCKS_PER_SEC; }
int main(int argc,char **argv){
    if(argc<6) DIE("usage: mround DUMP ROUND s1 s2 s3 [CONTFILE] [--devs MASK] [--nosym] [--noloc]");
    RD=atoi(argv[2]); for(int s=0;s<NPL;s++) SL[s]=atoi(argv[3+s]); LAST=(RD==NRND);
    int devs=7, noloc=0; const char *cont=NULL;
    for(int i=6;i<argc;i++){ if(!strcmp(argv[i],"--devs")) devs=atoi(argv[++i]); else if(!strcmp(argv[i],"--nosym")) NOSYM=1; else if(!strcmp(argv[i],"--noloc")) noloc=1; else if(argv[i][0]!='-'&&!cont) cont=argv[i]; else DIE("unknown option %s",argv[i]); }
    if(SL[0]==99) DIE("round-objective table not supported");
    if(!LAST){
        if(!cont) DIE("a continuation file is needed before the last round");
        FILE *f=fopen(cont,"r"); if(!f) DIE("cannot open %s",cont); int a,b,c; double v[3],bb[3]; long n=0;
        while(fscanf(f,"%d %d %d %lf %lf %lf %lf %lf %lf",&a,&b,&c,&v[0],&v[1],&v[2],&bb[0],&bb[1],&bb[2])==9){
            if(a!=0||b+OFF<0||b+OFF>=2*OFF||c+OFF<0||c+OFF>=2*OFF) DIE("bad continuation state");
            Cont *x=&CT[b+OFF][c+OFF]; x->have=1; for(int s=0;s<3;s++){ x->v[s]=v[s]; x->b[s]=bb[s]; } n++; }
        fclose(f); fprintf(stderr,"continuation values for %ld states\n",n);
    }
    init_perms(); double t0=cpu();
    load_dump(argv[1]);
    cache_init(1u<<20); USED=calloc(NENT,1);
    make_deals();
    printf("# mround: deck %dx%d+%dW+%dJ, round %d of %d (%d cards each%s), state label %d,%d,%d, %s\n",RS,RR,RW,RJ,RD,NRND,RD,
           3*RD<RNC?", up-card":", no up-card",SL[0],SL[1],SL[2],NOSYM?"every deal enumerated":"deals up to suit permutation");
    printf("# dump: %ld stored information sets for this state; exact-zero probabilities %ld; negative %ld; smallest positive %.3e; max |sum-1| %.2e\n",NENT,D_zero,D_neg,D_minpos,D_maxdev);
    printf("deals %ld (evaluated: %ld classes)\n",NDEALS,NDL);
    double v[NPL]; evaluate(v); double t1=cpu();
    printf("total probability mass / deals = %.15f (should be 1)\n",(double)(MASS/NDEALS));
    printf("VALUE  %.15f %.15f %.15f   (sum %.15f)\n",v[0],v[1],v[2],v[0]+v[1]+v[2]);
    double br[NPL], lo[NPL]; for(int d=0;d<NPL;d++) br[d]=lo[d]=NAN;
    for(int d=0;d<NPL;d++) if(devs>>d&1){ br[d]=best_response(d,1); if(LAST) lo[d]=br[d]; else if(!noloc) lo[d]=best_response(d,0); }
    double t2=cpu();
    printf("BRVAL  %.15f %.15f %.15f\n",br[0],br[1],br[2]);
    printf("LOCVAL %.15f %.15f %.15f\n",lo[0],lo[1],lo[2]);
    printf("GAIN   %.6e %.6e %.6e (whole-match from this state; pp: %.5f %.5f %.5f)\n",br[0]-v[0],br[1]-v[1],br[2]-v[2],100*(br[0]-v[0]),100*(br[1]-v[1]),100*(br[2]-v[2]));
    printf("LGAIN  %.6e %.6e %.6e (local)\n",lo[0]-v[0],lo[1]-v[1],lo[2]-v[2]);
    if(!LAST) for(int a=0;a<2*OFF;a++) for(int b=0;b<2*OFF;b++) if(NEXTP[a][b]>0) printf("NEXT 0 %d %d %.17g\n",a-OFF,b-OFF,(double)(NEXTP[a][b]/NDEALS));
    long nused=0; for(long e=0;e<NENT;e++) nused+=USED[e];
    printf("lookups: %ld calls, %ld forced, %ld distinct identity-level information sets; stored lines used %ld of %ld\n",L_calls,L_forced,L_distinct,nused,NENT);
    printf("information sets hit by two or more suit permutations: %ld; of these NOT invariant: %ld (largest difference %.3e)\n",L_multi,L_stabbad,L_stabmax);
    printf("nodes: evaluation %ld, best responses %ld\n",EV_nodes,BR_nodes);
    printf("# CPU seconds: load+evaluate %.1f, best responses %.1f, total %.1f\n",t1-t0,t2-t1,cpu()-t0);
    return 0;
}
