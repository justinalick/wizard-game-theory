/* laststate.c -- referee's evaluator and exact best response for ONE LAST-ROUND score state of a
 * miniature 3-player Wizard match (every card dealt, no up-card, no trump).
 *
 * Rules: rrules.h (referee's own, written from shared/RULES.md, cross-checked against shared/wizard.h).
 * Nothing is taken from ext/matchgame/mg.c or bf_check.py except the text format of the strategy dump.
 *
 * - Deals are enumerated by card identity (M9: 1680), with NO symmetry reduction; the two Wizards are two cards.
 * - The dump stores one line per suit-permutation orbit of information sets, in card TYPES. The stored line of an
 *   actual information set is found by trying every suit permutation of it. When several permutations hit, the
 *   implied identity-level strategies are compared (they must agree, otherwise the stored profile is ambiguous).
 *   The set of action labels of a stored line must equal the referee's legal set (otherwise: fatal).
 * - Profile value: plain enumeration of every deal and every path.
 * - Best response of one seat: depth-first search over HIS information tree (own hand + all bids + all cards
 *   played, identity level), carrying explicit weights (opponents' reach) over the hidden deals; max at his nodes.
 * - Arithmetic: IEEE double. Probabilities are used exactly as dumped (%.17g round-trips the solver's doubles).
 *
 * Build: gcc -O2 -DRS=3 -DRR=2 -DRW=2 -DRJ=1 -o laststate_m9 laststate.c     (M9)
 *        gcc -O2 -DRS=2 -DRR=2 -DRW=1 -DRJ=1 -o laststate_m6 laststate.c     (M6, for cross-checking this program)
 * Run:   laststate DUMP s1 s2 s3 [--devs MASK] [--hands] [--perturb t1,t2,t3 FROM TO AMOUNT]
 *        s1 s2 s3 = state label of the dump (totals by seat, units of 10, relative to seat 1).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
#include "rrules.h"

#define NPL 3
#define RND (RNC/NPL)            /* cards per player in the last round */
#define NSUITED (RS*RR)
#define MAXHID 20                /* C(2*RND, RND) for RND <= 3 */
#define DIE(...) do{ fprintf(stderr,"FATAL: "); fprintf(stderr,__VA_ARGS__); fprintf(stderr,"\n"); exit(2);}while(0)

/* ---------- card types of the dump and suit permutations ---------- */
static int dtype(int c){ int k=r_kind(c); if(k==R_SUITED) return r_suit(c)*RR+r_rank(c); return NSUITED+(k==R_WIZARD?0:1); }
static int NG, G[24][4];
static int mtype(int g,int t){ return t<NSUITED ? G[g][t/RR]*RR+t%RR : t; }
static void init_perms(void){
    int p[4]={0,1,2,3}, c[4]={0,0,0,0}; NG=0;
    memcpy(G[NG++],p,sizeof p);
    for(int i=0;i<RS;){                      /* Heap's algorithm */
        if(c[i]<i){ int j=(i&1)?c[i]:0; int t=p[j]; p[j]=p[i]; p[i]=t; memcpy(G[NG++],p,sizeof p); c[i]++; i=0; }
        else { c[i]=0; i++; }
    }
}
static const char *cardname(int c){ static char b[16][8]; static int k=0; char *o=b[k=(k+1)&15];
    if(r_kind(c)==R_JESTER) sprintf(o,"J"); else if(r_kind(c)==R_WIZARD){ if(RW>1) sprintf(o,"W%d",c-RJ+1); else sprintf(o,"W"); } else sprintf(o,"%c%d",'a'+r_suit(c),r_rank(c));
    return o; }
static const char *typename_(int t){ static char b[16][8]; static int k=0; char *o=b[k=(k+1)&15];
    if(t==NSUITED) sprintf(o,"W"); else if(t==NSUITED+1) sprintf(o,"J"); else sprintf(o,"%c%d",'a'+t/RR,t%RR); return o; }

/* ---------- stored strategy lines ---------- */
typedef struct { uint64_t key; int n; int lab[4]; double p[4]; } Ent;
static Ent *ENT; static int NENT, ENTcap;
static int32_t *HT; static uint64_t HTmask;
static uint64_t mix(uint64_t x){ x+=0x9E3779B97F4A7C15ULL; x=(x^(x>>30))*0xBF58476D1CE4E5B9ULL; x=(x^(x>>27))*0x94D049BB133111EBULL; return x^(x>>31); }
/* key of a stored line: kind (0 bid, 1 play), seat, bids so far, sorted hand types, types of all cards played */
static uint64_t pack(int kind,int seat,int nb,const int *bids,int nh,const int *ht,int nq,const int *qt){
    uint64_t k=(uint64_t)kind|(uint64_t)seat<<1|(uint64_t)nb<<3;
    for(int i=0;i<nb;i++) k|=(uint64_t)bids[i]<<(5+2*i);
    for(int i=0;i<nh;i++) k|=(uint64_t)(ht[i]+1)<<(11+4*i);
    for(int i=0;i<nq;i++) k|=(uint64_t)(qt[i]+1)<<(23+4*i);
    return k;
}
static int ht_find(uint64_t key){ uint64_t h=mix(key)&HTmask; int e; while((e=HT[h])>=0){ if(ENT[e].key==key) return e; h=(h+1)&HTmask; } return -1; }
static int parse_list(const char *s,int *out,int max){ int n=0; while(*s){ char *e; long v=strtol(s,&e,10); if(e==s) break; if(n>=max) DIE("list too long"); out[n++]=(int)v; s=e; if(*s==',') s++; } return n; }
static long D_lines=0, D_zero=0, D_neg=0; static double D_minpos=1, D_maxdev=0;
static void load_dump(const char *path,const int *S){
    FILE *f=fopen(path,"r"); if(!f) DIE("cannot open %s",path);
    char *line=NULL; size_t cap=0; char want[64]; sprintf(want,"R%d S%d,%d,%d ",RND,S[0],S[1],S[2]); size_t wl=strlen(want);
    while(getline(&line,&cap,f)>0){
        if(strncmp(line,want,wl)) continue;
        char *tok[32]; int nt=0; for(char *t=strtok(line+wl," \n");t&&nt<32;t=strtok(NULL," \n")) tok[nt++]=t;
        /* K P U T N B Q H : a=p ... */
        if(nt<10||tok[0][0]!='K'||tok[1][0]!='P'||tok[2][0]!='U'||tok[3][0]!='T'||tok[4][0]!='N'||tok[5][0]!='B'||tok[6][0]!='Q'||tok[7][0]!='H'||strcmp(tok[8],":")) DIE("bad dump line");
        int K=atoi(tok[0]+1), P=atoi(tok[1]+1), U=atoi(tok[2]+1), T=atoi(tok[3]+1), N=atoi(tok[4]+1);
        if(U!=-1||T!=-1||N!=0) DIE("last-round line with an up-card or a trump");
        if(K!=1&&K!=2) DIE("unexpected node kind %d in the last round",K);
        int b[8],q[16],h[8]; int nb=parse_list(tok[5]+1,b,3), nq=parse_list(tok[6]+1,q,3*RND), nh=parse_list(tok[7]+1,h,RND);
        for(int i=1;i<nh;i++) if(h[i]<h[i-1]) DIE("hand types not sorted in dump");
        if(NENT==ENTcap){ ENTcap=ENTcap?ENTcap*2:1<<16; ENT=realloc(ENT,(size_t)ENTcap*sizeof*ENT); }
        Ent *e=&ENT[NENT++]; e->key=pack(K-1,P,nb,b,nh,h,nq,q); e->n=nt-9; if(e->n<1||e->n>4) DIE("bad action count");
        double s=0;
        for(int i=0;i<e->n;i++){ char *eq=strchr(tok[9+i],'='); if(!eq) DIE("bad action token"); e->lab[i]=atoi(tok[9+i]); e->p[i]=strtod(eq+1,NULL);
            if(e->p[i]<0) D_neg++;
            if(e->p[i]==0) D_zero++; else if(e->p[i]<D_minpos) D_minpos=e->p[i];
            s+=e->p[i]; }
        if(fabs(s-1)>D_maxdev) D_maxdev=fabs(s-1);
        D_lines++;
    }
    fclose(f); free(line);
    if(!NENT) DIE("no lines for round %d state %d,%d,%d in %s",RND,S[0],S[1],S[2],path);
    uint64_t c=1024; while(c<(uint64_t)NENT*3) c<<=1; HTmask=c-1; HT=malloc(c*sizeof*HT); for(uint64_t i=0;i<c;i++) HT[i]=-1;
    for(int e=0;e<NENT;e++){ uint64_t h=mix(ENT[e].key)&HTmask; while(HT[h]>=0){ if(ENT[HT[h]].key==ENT[e].key) DIE("duplicate information set in dump"); h=(h+1)&HTmask; } HT[h]=e; }
}

/* ---------- identity-level lookup ---------- */
static uint64_t *CK; static int32_t *CV; static uint64_t CMASK; static uint8_t *USED;
static long L_calls=0, L_distinct=0, L_forced=0, L_multi=0, L_stabbad=0; static double L_stabmax=0;
/* probabilities pr[c] (c = card id, or bid) of the legal actions L (bitmask) for (entry e, permutation g) */
static void expand(const Ent *e,int g,int kind,unsigned L,double *pr){
    if(kind==0){ if(e->n!=RND+1) DIE("bid line without all bids"); for(int i=0;i<e->n;i++){ if(e->lab[i]!=i) DIE("bid labels"); pr[i]=e->p[i]; } return; }
    int cnt[4]={0,0,0,0}, idx[RNC];
    for(int c=0;c<RNC;c++) if(L>>c&1u){ int t=mtype(g,dtype(c)), j=-1; for(int i=0;i<e->n;i++) if(e->lab[i]==t) j=i;
        if(j<0) DIE("LEGAL-SET MISMATCH: referee allows %s but the stored line has no such action",cardname(c));
        idx[c]=j; cnt[j]++; }
    for(int i=0;i<e->n;i++) if(!cnt[i]) DIE("LEGAL-SET MISMATCH: stored line has action type %s that the referee's rules do not allow",typename_(e->lab[i]));
    for(int c=0;c<RNC;c++) if(L>>c&1u) pr[c]=e->p[idx[c]]/cnt[idx[c]];
}
/* kind 0: bid (L ignored), 1: play. hand = current hand of the mover; seq = all cards played so far (ids). */
static void get_probs(int kind,int seat,int nb,const int *bids,unsigned hand,int nq,const int *seq,unsigned L,double *pr){
    L_calls++;
    if(kind==1){ int t0=-1, multi=0, n=0; for(int c=0;c<RNC;c++) if(L>>c&1u){ n++; int t=dtype(c); if(t0<0) t0=t; else if(t!=t0) multi=1; }
        if(!multi){ for(int c=0;c<RNC;c++) if(L>>c&1u) pr[c]=1.0/n; L_forced++; return; } }   /* one legal card type: forced, no stored line */
    uint64_t ik=(uint64_t)kind|(uint64_t)seat<<1|(uint64_t)nb<<3;
    for(int i=0;i<nb;i++) ik|=(uint64_t)bids[i]<<(5+2*i);
    ik|=(uint64_t)hand<<11; for(int i=0;i<nq;i++) ik|=(uint64_t)(seq[i]+1)<<(20+4*i);
    uint64_t h=mix(ik)&CMASK;
    while(CV[h]>=0){ if(CK[h]==ik){ expand(&ENT[CV[h]>>5],CV[h]&31,kind,L,pr); return; } h=(h+1)&CMASK; }
    /* first visit: try every suit permutation */
    L_distinct++;
    int ht0[8], nh=0, qt0[16]; for(int c=0;c<RNC;c++) if(hand>>c&1u) ht0[nh++]=dtype(c); for(int i=0;i<nq;i++) qt0[i]=dtype(seq[i]);
    int found=-1, fg=-1, hits=0; double ref[RNC], cur[RNC];
    for(int g=0;g<NG;g++){
        int ht[8], qt[16]; for(int i=0;i<nh;i++){ int t=mtype(g,ht0[i]); int j=i; while(j>0&&ht[j-1]>t){ ht[j]=ht[j-1]; j--; } ht[j]=t; }
        for(int i=0;i<nq;i++) qt[i]=mtype(g,qt0[i]);
        int e=ht_find(pack(kind,seat,nb,bids,nh,ht,nq,qt)); if(e<0) continue;
        hits++;
        if(found<0){ found=e; fg=g; expand(&ENT[e],g,kind,L,ref); }
        else { if(e!=found) DIE("two different stored lines for one information set");
            expand(&ENT[e],g,kind,L,cur); double d=0; int na=kind?RNC:RND+1;
            for(int a=0;a<na;a++) if(kind==0||(L>>a&1u)){ double x=fabs(cur[a]-ref[a]); if(x>d) d=x; }
            if(d>0){ L_stabbad++; if(d>L_stabmax) L_stabmax=d; } }
    }
    if(found<0){ fprintf(stderr,"MISSING information set: kind %d seat %d bids",kind,seat+1); for(int i=0;i<nb;i++) fprintf(stderr," %d",bids[i]);
        fprintf(stderr," hand"); for(int c=0;c<RNC;c++) if(hand>>c&1u) fprintf(stderr," %s",cardname(c)); fprintf(stderr," played"); for(int i=0;i<nq;i++) fprintf(stderr," %s",cardname(seq[i])); DIE(" -- not in dump"); }
    if(hits>1) L_multi++;
    USED[found]=1;
    CK[h]=ik; CV[h]=found<<5|fg;
    int na=kind?RNC:RND+1; for(int a=0;a<na;a++) if(kind==0||(L>>a&1u)) pr[a]=ref[a];
}

/* ---------- state, utilities ---------- */
static int SC[NPL];                     /* totals by seat, units of 10 */
static int BIDS[NPL], SEQ[16], NSEQ, TRICKS[NPL];
static void utilities(double *u){
    int tot[NPL], m=-1000000, k=0;
    for(int s=0;s<NPL;s++){ tot[s]=SC[s]*10+r_score(BIDS[s],TRICKS[s]); if(tot[s]>m) m=tot[s]; }
    for(int s=0;s<NPL;s++) if(tot[s]==m) k++;
    for(int s=0;s<NPL;s++) u[s]= tot[s]==m ? 1.0/k : 0.0;
}

/* ---------- profile evaluation: every deal, every path; seat 1's own bid is enumerated with weight 1 ---------- */
#define MAXH 128
static int NH0; static unsigned H0[MAXH];                   /* seat-1 hands (masks) */
static double SIG0[MAXH][4], ACC[MAXH][4][NPL], TRK[MAXH][4][4], MASS[MAXH][4];
static unsigned HAND[NPL]; static int CURH0, CURB0;
static long EV_leaves=0, EV_nodes=0;
static void ev_play(int leader,int tn,int led,double p){
    if(NSEQ==NPL*RND){ double u[NPL]; utilities(u); for(int s=0;s<NPL;s++) ACC[CURH0][CURB0][s]+=p*u[s]; TRK[CURH0][CURB0][TRICKS[0]]+=p; MASS[CURH0][CURB0]+=p; EV_leaves++; return; }
    int seat=(leader+tn)%NPL; unsigned L=r_legal(HAND[seat],led); double pr[RNC];
    get_probs(1,seat,NPL,BIDS,HAND[seat],NSEQ,SEQ,L,pr); EV_nodes++;
    for(int c=0;c<RNC;c++) if(L>>c&1u){ if(pr[c]==0) continue;
        HAND[seat]^=1u<<c; SEQ[NSEQ++]=c;
        if(tn==NPL-1){ int w=(leader+r_winner(&SEQ[NSEQ-NPL],NPL,R_NOTRUMP))%NPL; TRICKS[w]++; ev_play(w,0,R_LED_OPEN,p*pr[c]); TRICKS[w]--; }
        else ev_play(leader,tn+1,r_led_after(led,c),p*pr[c]);
        NSEQ--; HAND[seat]^=1u<<c; }
}
static void ev_bid(int seat,double p){
    if(seat==NPL){ ev_play(0,0,R_LED_OPEN,p); return; }
    double pr[RNC]; get_probs(0,seat,seat,BIDS,HAND[seat],0,SEQ,0,pr); EV_nodes++;
    for(int b=0;b<=RND;b++){
        if(seat==0){ SIG0[CURH0][b]=pr[b]; CURB0=b; BIDS[0]=b; ev_bid(1,p); }
        else { if(pr[b]==0) continue; BIDS[seat]=b; ev_bid(seat+1,p*pr[b]); } }
}
static int popc(unsigned x){ return __builtin_popcount(x); }
static long evaluate(double *v){
    long nd=0; NH0=0; memset(ACC,0,sizeof ACC); memset(TRK,0,sizeof TRK); memset(MASS,0,sizeof MASS);
    unsigned all=(1u<<RNC)-1;
    for(unsigned h0=0;h0<=all;h0++){ if(popc(h0)!=RND) continue; CURH0=NH0; H0[NH0++]=h0;
        for(unsigned h1=0;h1<=all;h1++){ if(popc(h1)!=RND||(h1&h0)) continue; unsigned h2=all&~h0&~h1;
            HAND[0]=h0; HAND[1]=h1; HAND[2]=h2; NSEQ=0; memset(TRICKS,0,sizeof TRICKS); nd++; ev_bid(0,1.0); } }
    for(int s=0;s<NPL;s++){ v[s]=0; for(int h=0;h<NH0;h++) for(int b=0;b<=RND;b++) v[s]+=SIG0[h][b]*ACC[h][b][s]; v[s]/=nd; }
    return nd;
}

/* ---------- exact best response of one seat ---------- */
static int DEV, OTH[2]; static unsigned DH, PLAYED, INIT[2][MAXHID];
static long BR_nodes=0;
static double BRQ[128][4]; static int BRQ_have=0, CURHD=0;   /* seat 1 only: best-continuation value after each opening bid, by hand */
static double br_play(int leader,int tn,int led,int na,const int *ix,const double *w){
    if(NSEQ==NPL*RND){ double u[NPL], s=0; utilities(u); for(int i=0;i<na;i++) s+=w[i]; return s*u[DEV]; }
    int seat=(leader+tn)%NPL; BR_nodes++;
    if(seat==DEV){
        unsigned L=r_legal(DH,led); double best=-1e300;
        for(int c=0;c<RNC;c++) if(L>>c&1u){ double v;
            DH^=1u<<c; SEQ[NSEQ++]=c;
            if(tn==NPL-1){ int wn=(leader+r_winner(&SEQ[NSEQ-NPL],NPL,R_NOTRUMP))%NPL; TRICKS[wn]++; v=br_play(wn,0,R_LED_OPEN,na,ix,w); TRICKS[wn]--; }
            else v=br_play(leader,tn+1,r_led_after(led,c),na,ix,w);
            NSEQ--; DH^=1u<<c; if(v>best) best=v; }
        return best;
    }
    int oi=(seat==OTH[0])?0:1; double pr[MAXHID][RNC]; unsigned any=0;
    for(int i=0;i<na;i++){ unsigned ho=INIT[oi][ix[i]]&~PLAYED, L=r_legal(ho,led); for(int c=0;c<RNC;c++) pr[i][c]=0;
        get_probs(1,seat,NPL,BIDS,ho,NSEQ,SEQ,L,pr[i]); any|=L; }
    double tot=0;
    for(int c=0;c<RNC;c++) if(any>>c&1u){ int ix2[MAXHID], n2=0; double w2[MAXHID];
        for(int i=0;i<na;i++) if(pr[i][c]>0){ ix2[n2]=ix[i]; w2[n2]=w[i]*pr[i][c]; n2++; }
        if(!n2) continue;
        PLAYED|=1u<<c; SEQ[NSEQ++]=c;
        if(tn==NPL-1){ int wn=(leader+r_winner(&SEQ[NSEQ-NPL],NPL,R_NOTRUMP))%NPL; TRICKS[wn]++; tot+=br_play(wn,0,R_LED_OPEN,n2,ix2,w2); TRICKS[wn]--; }
        else tot+=br_play(leader,tn+1,r_led_after(led,c),n2,ix2,w2);
        NSEQ--; PLAYED&=~(1u<<c); }
    return tot;
}
static double br_bid(int seat,int na,const int *ix,const double *w){
    if(seat==NPL) return br_play(0,0,R_LED_OPEN,na,ix,w);
    BR_nodes++;
    if(seat==DEV){ double best=-1e300; for(int b=0;b<=RND;b++){ BIDS[seat]=b; double v=br_bid(seat+1,na,ix,w); if(seat==0){ BRQ[CURHD][b]=v/na; BRQ_have=1; } if(v>best) best=v; } return best; }
    int oi=(seat==OTH[0])?0:1; double pr[MAXHID][RNC];
    for(int i=0;i<na;i++) get_probs(0,seat,seat,BIDS,INIT[oi][ix[i]],0,SEQ,0,pr[i]);
    double tot=0;
    for(int b=0;b<=RND;b++){ int ix2[MAXHID], n2=0; double w2[MAXHID];
        for(int i=0;i<na;i++) if(pr[i][b]>0){ ix2[n2]=ix[i]; w2[n2]=w[i]*pr[i][b]; n2++; }
        if(!n2) continue;
        BIDS[seat]=b; tot+=br_bid(seat+1,n2,ix2,w2); }
    return tot;
}
static double best_response(int dev,long *ndeals){
    DEV=dev; OTH[0]=dev==0?1:0; OTH[1]=dev==2?1:2; unsigned all=(1u<<RNC)-1; double tot=0; long nd=0; CURHD=0;
    for(unsigned hd=0;hd<=all;hd++){ if(popc(hd)!=RND) continue; unsigned rest=all&~hd; int nh=0;
        for(unsigned ha=0;ha<=all;ha++){ if(popc(ha)!=RND||(ha&~rest)) continue; if(nh>=MAXHID) DIE("too many hidden deals"); INIT[0][nh]=ha; INIT[1][nh]=rest&~ha; nh++; }
        int ix[MAXHID]; double w[MAXHID]; for(int i=0;i<nh;i++){ ix[i]=i; w[i]=1.0; }
        DH=hd; PLAYED=0; NSEQ=0; memset(TRICKS,0,sizeof TRICKS); nd+=nh; tot+=br_bid(0,nh,ix,w); CURHD++; }
    *ndeals=nd; return tot/nd;
}

/* ---------- main ---------- */
static double cpu(void){ return (double)clock()/CLOCKS_PER_SEC; }
int main(int argc,char **argv){
    if(argc<5) DIE("usage: laststate DUMP s1 s2 s3 [--devs MASK] [--hands] [--perturb t1,t2,.. FROM TO AMOUNT]");
    int S[3]={atoi(argv[2]),atoi(argv[3]),atoi(argv[4])}; int devs=7, showhands=0, pert=0, ph[8], pnh=0, pfrom=0, pto=0; double pamt=0;
    for(int i=5;i<argc;i++){
        if(!strcmp(argv[i],"--devs")) devs=atoi(argv[++i]); else if(!strcmp(argv[i],"--hands")) showhands=1;
        else if(!strcmp(argv[i],"--perturb")){ pert=1; pnh=parse_list(argv[++i],ph,RND); pfrom=atoi(argv[++i]); pto=atoi(argv[++i]); pamt=atof(argv[++i]); }
        else DIE("unknown option %s",argv[i]); }
    if(RND>3||RNC>9||NSUITED+2>15) DIE("deck too large for the key packing");
    init_perms(); double t0=cpu();
    load_dump(argv[1],S);
    for(int s=0;s<NPL;s++) SC[s]= S[0]==99 ? 0 : S[s];
    printf("# laststate: deck %dx%d+%dW+%dJ, last round = %d cards each, state label %d,%d,%d (x10 points), %d suit permutations tried per lookup\n",RS,RR,RW,RJ,RND,S[0],S[1],S[2],NG);
    printf("# dump %s: %ld stored information sets for this state; exact-zero probabilities %ld; negative %ld; smallest positive %.3e; max |sum-1| %.2e\n",argv[1],D_lines,D_zero,D_neg,D_minpos,D_maxdev);
    if(pert){ int b[1]={0}, q[1]={0}; int e=ht_find(pack(0,0,0,b,pnh,ph,0,q)); if(e<0) DIE("--perturb: no stored opening-bid line for that hand (give the hand types as stored)");
        printf("# PERTURBED: seat 1 opening bid, stored hand types"); for(int i=0;i<pnh;i++) printf(" %s",typename_(ph[i]));
        printf(": stored"); for(int i=0;i<ENT[e].n;i++) printf(" %d=%.6f",ENT[e].lab[i],ENT[e].p[i]);
        if(ENT[e].p[pfrom]<pamt) DIE("--perturb: not enough mass");
        ENT[e].p[pfrom]-=pamt; ENT[e].p[pto]+=pamt;
        printf(" -> changed"); for(int i=0;i<ENT[e].n;i++) printf(" %d=%.6f",ENT[e].lab[i],ENT[e].p[i]); printf("\n"); }
    uint64_t c=1u<<16; while(c<(uint64_t)NENT*NG*2+1024) c<<=1; CMASK=c-1; CK=malloc(c*sizeof*CK); CV=malloc(c*sizeof*CV); for(uint64_t i=0;i<c;i++) CV[i]=-1;
    USED=calloc(NENT,1);
    double v[NPL]; long nd=evaluate(v); double t1=cpu();
    printf("deals enumerated by card identity: %ld; terminal paths %ld; decision nodes visited %ld\n",nd,EV_leaves,EV_nodes);
    double tm=0; for(int h=0;h<NH0;h++) for(int b=0;b<=RND;b++) tm+=SIG0[h][b]*MASS[h][b];
    printf("total probability mass of all paths / deals = %.15f (should be 1)\n",tm/nd);
    printf("VALUE  seat 1 / 2 / 3: %.12f %.12f %.12f   (sum %.12f)\n",v[0],v[1],v[2],v[0]+v[1]+v[2]);
    double br[NPL]; for(int d=0;d<NPL;d++) br[d]=NAN;
    for(int d=0;d<NPL;d++) if(devs>>d&1){ long n2; br[d]=best_response(d,&n2); if(n2!=nd) DIE("deal count mismatch"); }
    double t2=cpu();
    printf("BRVAL  seat 1 / 2 / 3: %.12f %.12f %.12f\n",br[0],br[1],br[2]);
    printf("GAIN   seat 1 / 2 / 3: %.6e %.6e %.6e  = %.4f %.4f %.4f pp (sum %.4f pp)\n",br[0]-v[0],br[1]-v[1],br[2]-v[2],100*(br[0]-v[0]),100*(br[1]-v[1]),100*(br[2]-v[2]),100*(br[0]+br[1]+br[2]-v[0]-v[1]-v[2]));
    int nused=0; for(int e=0;e<NENT;e++) nused+=USED[e];
    printf("lookups: %ld calls, %ld forced (one legal card type, no stored line), %ld distinct identity-level information sets with a stored line; stored lines used %d of %d\n",L_calls,L_forced,L_distinct,nused,NENT);
    printf("information sets reached by two or more suit permutations (non-trivial stabilizer): %ld; of these NOT invariant: %ld (largest probability difference %.3e)\n",L_multi,L_stabbad,L_stabmax);
    printf("best-response nodes visited %ld\n",BR_nodes);

    /* ---- seat 1's opening bid by hand class: probability, win probability after each bid (profile continuation), P(exactly k tricks) ---- */
    printf("\nSEAT 1 OPENING BID by hand class (classes = hands up to suit permutation and Wizard identity). For each bid b:\n");
    printf("  prob = stored probability of b; win = seat 1's win probability if he bids b and everybody then follows the stored profile;\n");
    printf("  made = probability that he takes exactly b tricks then; spread = largest difference of these numbers inside the class.\n");
    int cls[MAXH], ncls=0; uint64_t ckey[MAXH]; int rep[MAXH], cnt[MAXH];
    for(int h=0;h<NH0;h++){ uint64_t best=~0ULL; for(int g=0;g<NG;g++){ int ht[8], n=0; for(int cc=0;cc<RNC;cc++) if(H0[h]>>cc&1u){ int t=mtype(g,dtype(cc)); int j=n++; while(j>0&&ht[j-1]>t){ ht[j]=ht[j-1]; j--; } ht[j]=t; }
            uint64_t k=0; for(int i=0;i<n;i++) k=k*16+ht[i]+1; if(k<best) best=k; }
        int f=-1; for(int j=0;j<ncls;j++) if(ckey[j]==best) f=j; if(f<0){ f=ncls++; ckey[f]=best; rep[f]=h; cnt[f]=0; } cls[h]=f; cnt[f]++; }
    double nper=(double)nd/NH0;
    for(int j=0;j<ncls;j++){ int h=rep[j]; double spread=0;
        for(int h2=0;h2<NH0;h2++) if(cls[h2]==j) for(int b=0;b<=RND;b++){ double x=fabs(SIG0[h2][b]-SIG0[h][b]); if(x>spread) spread=x; x=fabs(ACC[h2][b][0]-ACC[h][b][0])/nper; if(x>spread) spread=x; x=fabs(TRK[h2][b][b]-TRK[h][b][b])/nper; if(x>spread) spread=x; }
        printf("CLASS [");
        for(int cc=0;cc<RNC;cc++) if(H0[h]>>cc&1u) printf(" %s",typename_(dtype(cc)));
        printf(" ] hands %d |",cnt[j]);
        for(int b=0;b<=RND;b++) printf(" bid %d: prob %.6f win %.6f made %.3e |",b,SIG0[h][b],ACC[h][b][0]/nper,TRK[h][b][b]/MASS[h][b]);
        printf(" spread %.1e\n",spread);
        if(BRQ_have){ printf("      seat 1's win probability after bid b if he then plays his own cards as well as possible (others keep the profile):");
            for(int b=0;b<=RND;b++) printf(" %d: %.6f",b,BRQ[h][b]); printf("\n"); }
        if(showhands){ for(int b=0;b<=RND;b++){ printf("      after bid %d: P(tricks = 0..%d) =",b,RND); for(int k=0;k<=RND;k++) printf(" %.6e",TRK[h][b][k]/MASS[h][b]); printf("\n"); } }
    }
    printf("\n# CPU seconds: load+evaluate %.1f, best responses %.1f, total %.1f\n",t1-t0,t2-t1,cpu()-t0);
    return 0;
}
