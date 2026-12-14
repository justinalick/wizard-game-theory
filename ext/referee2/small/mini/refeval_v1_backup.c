/* refeval.c -- referee's independent evaluator and exact best response for small three-player Wizard rounds.
 *
 * Written from shared/RULES.md.  Rule code: rw_rules.h (own; compared with shared/wizard.h by rules_test.c).
 * No code from ext/mini/mz.c or ext/mini/naive.c.  The only input is the text dump of a profile
 * (one information set per line, see mk_mz_dump.py).
 *
 * METHOD (deliberately different from the solver's public-tree traversal with hand vectors):
 *   - every physical deal is enumerated by card identity (and every physical turned-up card when the round has one);
 *   - each deal's game tree is walked history by history; strategies are looked up in an exact (collision-free)
 *     hash map keyed by the mover's information: seat, level, turned-up type, trump, own current hand (types),
 *     bids so far, card types played so far;
 *   - values: one walk, terminal utilities weighted by the probability of the history;
 *   - best response of seat i: backward induction over i's decision LEVELS (deepest first: play of trick R-1, ...,
 *     play of trick 1, bid, trump naming).  One walk per level accumulates Q(I,a) = sum over the histories in I of
 *     P(chance) x P(other seats' actions) x E[u_i | a, deeper own decisions already fixed]; then the maximising
 *     action of every information set of that level is fixed.  The best-response value is obtained by a final
 *     evaluation walk with seat i playing the fixed actions.
 *   A move with a single legal action is not an information set here (nothing to decide) and needs no dump line.
 *   A missing dump line where a seat that follows the profile has a choice is a FATAL error (no silent fallback).
 *   At every lookup the set of legal actions found by rw_rules.h is compared with the action set of the dump line.
 *
 * Suited turned-up card of suit s != a: the solver stores only suit a; the profile for suit s is the stored one with
 * suits s and a swapped.  The deal is PLAYED with its true cards and true trump; only the lookup key is relabelled.
 *
 * usage: refeval DUMP [--count] [--reach OUT] [--nobr]
 * compile: gcc -O3 -march=native -DRW_NS=3 -DRW_NR=2 -DRW_NW=2 -DRW_NJ=1 -DR=3 refeval.c -o refeval_m9r3 -lm
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
#include "rw_rules.h"
#ifndef R
#error define R (hand size)
#endif
#define NC RW_NC
#define NT RW_NT
#define TW RW_TW
#define TJ RW_TJ
#define LASTROUND (3*R==NC)
#define MAXA 4
#if RW_NS>MAXA || R+1>MAXA || R>3 || RW_NT>30
#error unsupported size
#endif

static void die(const char *m){ fprintf(stderr,"FATAL: %s\n",m); exit(2); }
static double cpu(void){ return (double)clock()/CLOCKS_PER_SEC; }

/* ---------------- exact key and hash maps ---------------- */
typedef struct { uint64_t a,b; } Key;
static inline uint64_t mix(uint64_t x){ x^=x>>31; x*=0x7fb5d329728ea185ULL; x^=x>>27; x*=0x81dadef4bc2dd44dULL; x^=x>>33; return x; }
static inline uint64_t hkey(Key k){ return mix(k.a*0x9E3779B97F4A7C15ULL ^ mix(k.b+0x632BE59BD9B4E019ULL)); }

/* profile map (from the dump) */
typedef struct { Key k; double p[MAXA]; int8_t act[MAXA]; int8_t nact, used; int32_t line; } SEnt;
static SEnt *SM; static uint64_t SCAP; static long SN; static double *SREACH;
static long sfind(Key k){ uint64_t i=hkey(k)&(SCAP-1); while(SM[i].nact){ if(SM[i].k.a==k.a&&SM[i].k.b==k.b) return (long)i; i=(i+1)&(SCAP-1); } return -1; }
/* best-response map (information sets of the best responder, created on demand) */
typedef struct { Key k; double q[MAXA]; double cfr; long sidx; int8_t act[MAXA]; int8_t nact, br, level; } BEnt;   /* cfr = counterfactual reach; sidx = slot of the same information set in the profile map, or -1 */
static BEnt *BM; static uint64_t BCAP; static long BN;
static void bgrow(void){ uint64_t oc=BCAP; BEnt *o=BM; BCAP=oc?oc*2:(1u<<20); BM=calloc(BCAP,sizeof(BEnt)); if(!BM) die("memory (best-response map)");
    for(uint64_t j=0;j<oc;j++) if(o[j].nact){ uint64_t i=hkey(o[j].k)&(BCAP-1); while(BM[i].nact) i=(i+1)&(BCAP-1); BM[i]=o[j]; } free(o); }
static long bfind(Key k){ if(!BCAP) return -1; uint64_t i=hkey(k)&(BCAP-1); while(BM[i].nact){ if(BM[i].k.a==k.a&&BM[i].k.b==k.b) return (long)i; i=(i+1)&(BCAP-1); } return -1; }
static long binsert(Key k,int level,int nact,const int *act){
    if(2*(BN+1)>(long)BCAP) bgrow();
    uint64_t i=hkey(k)&(BCAP-1); while(BM[i].nact){ if(BM[i].k.a==k.a&&BM[i].k.b==k.b) return (long)i; i=(i+1)&(BCAP-1); }
    BM[i].k=k; BM[i].nact=(int8_t)nact; BM[i].br=-1; BM[i].level=(int8_t)level; BM[i].cfr=0; BM[i].sidx=-2; for(int a=0;a<nact;a++){ BM[i].act[a]=(int8_t)act[a]; BM[i].q[a]=0; } BN++; return (long)i; }

/* ---------------- game state ---------------- */
typedef struct {
    int hand[3][R], nh[3];       /* true card types held */
    int bid[3], tricks[3];
    int leader, tn, tc[3];       /* current trick */
    int nseq; uint64_t seq;      /* relabelled types of all cards played, 5 bits each */
    int trump;                   /* true trump suit or -1 */
    int up;                      /* true turned-up type or -1 */
    int named;                   /* 1 after the dealer has named trump (or no naming needed) */
    int nbid;                    /* bids made */
    const int *rl;               /* relabelling of types for lookup keys */
} St;
enum { L_NAME=0, L_BID=1, L_PLAY=2 };   /* key level; the best-response level of a play in trick t is 2+t */

static Key mkkey(const St *s,int seat,int level){
    int h[R], n=s->nh[seat];
    for(int j=0;j<n;j++){ int x=s->rl[s->hand[seat][j]]; int q=j; while(q>0&&h[q-1]>x){ h[q]=h[q-1]; q--; } h[q]=x; }
    uint64_t a=(uint64_t)seat; a=a<<2|(uint64_t)level; a=a<<5|(uint64_t)(s->up<0?0:s->rl[s->up]+1);
    int tr=(level==L_NAME||s->trump<0)?0:rw_suit(s->rl[s->trump*RW_NR])+1; a=a<<3|(uint64_t)tr;
    a=a<<2|(uint64_t)n; for(int j=0;j<3;j++) a=a<<5|(uint64_t)(j<n?h[j]+1:0);
    int nb=level==L_NAME?0:(level==L_BID?seat:3); a=a<<2|(uint64_t)nb; for(int j=0;j<3;j++) a=a<<3|(uint64_t)(j<nb?s->bid[j]+1:0);
    Key k; k.a=a; k.b=(level==L_PLAY)?(((uint64_t)s->nseq<<45)|s->seq):0; return k;
}
/* legal actions of the mover: returns count; act[] = true action ids (suit, bid or card type), ascending */
static inline int mover(const St *s){ if(!s->named) return 2; if(s->nbid<3) return s->nbid; return (s->leader+s->tn)%3; }
static inline int legal_actions(const St *s,int m,int *act){
    if(!s->named){ for(int a=0;a<RW_NS;a++) act[a]=a; return RW_NS; }
    if(s->nbid<3){ for(int b=0;b<=R;b++) act[b]=b; return R+1; }
    int led=rw_led(s->tc,s->tn), n=0; const int *h=s->hand[m]; int nh=s->nh[m];
    for(int j=0;j<nh;j++){ int t=h[j]; int dup=0; for(int q=0;q<n;q++) if(act[q]==t) dup=1; if(dup) continue;
        if(rw_may_play(t,h,nh,led)) act[n++]=t; }
    return n;
}
static inline int terminal(const St *s){ return s->named && s->nbid==3 && s->nh[0]+s->nh[1]+s->nh[2]==0; }
static inline void apply(St *s,int m,int a){
    if(!s->named){ s->trump=a; s->named=1; return; }
    if(s->nbid<3){ s->bid[m]=a; s->nbid++; return; }
    int *h=s->hand[m]; int j=0; while(h[j]!=a) j++; h[j]=h[--s->nh[m]];
    s->tc[s->tn++]=a; s->seq|=(uint64_t)s->rl[a]<<(5*s->nseq); s->nseq++;
    if(s->tn==3){ int w=(s->leader+rw_winner(s->tc,3,s->trump))%3; s->tricks[w]++; s->leader=w; s->tn=0; }
}
static inline int keylevel(const St *s){ return !s->named?L_NAME:(s->nbid<3?L_BID:L_PLAY); }
/* key of the best responder's information set: the lookup key plus the TRUE turned-up type, so that the turned-up cards
   of different suits are different information sets for him (no symmetry is assumed in the best response) */
static inline Key brkey(const St *s,int m){ Key k=mkkey(s,m,keylevel(s)); k.b|=(uint64_t)(s->up+2)<<56; return k; }
static inline int brlevel(const St *s,int m){ return !s->named?0:(s->nbid<3?1:2+(R-s->nh[m])); }
/* relabelled action id as used in the dump */
static inline int rl_action(const St *s,int a){ if(!s->named||s->nbid<3) return a; return s->rl[a]; }

static long NLOOK=0, NLEGALCHK=0;
static inline const SEnt *slook(const St *s,int m,int nact,const int *act,int *perm){
    Key k=mkkey(s,m,keylevel(s)); long i=sfind(k);
    if(i<0){ fprintf(stderr,"missing information set: seat %d level %d nseq %d key %016llx %016llx\n",m+1,keylevel(s),s->nseq,(unsigned long long)k.a,(unsigned long long)k.b); die("the dump has no line for a decision of a seat that follows the profile"); }
    const SEnt *e=&SM[i]; NLOOK++;
    if(e->nact!=nact) die("legal action COUNT differs between rw_rules.h and the dump line");
    for(int a=0;a<nact;a++){ int x=rl_action(s,act[a]), f=-1; for(int q=0;q<nact;q++) if(e->act[q]==x) f=q; if(f<0) die("legal action SET differs between rw_rules.h and the dump line"); perm[a]=f; }
    NLEGALCHK++; SM[i].used=1; return e;
}

/* ---------------- walks ---------------- */
static int BRSEAT=-1; static double EV[3]; static long NTERM=0, NTERMPOS=0; static double PTOT=0;
static double ST_ALLHIT=0, ST_SUM[3], ST_HIT[3], ST_BID[3][R+1];   /* statistics of the profile: all three exact, sum of bids below/equal/above R, exact by seat, bid distribution */
/* expected utilities of all seats from s under the profile (seat BRSEAT plays its fixed best-response actions) */
static void ev_node(const St *s,double *out){
    if(terminal(s)){ for(int q=0;q<3;q++) out[q]=rw_score(s->bid[q],s->tricks[q]); return; }
    int m=mover(s), act[MAXA], perm[MAXA]; int n=legal_actions(s,m,act);
    if(n==1){ St c=*s; apply(&c,m,act[0]); ev_node(&c,out); return; }
    if(m==BRSEAT){ long i=bfind(brkey(s,m)); if(i<0||BM[i].br<0) die("internal: unresolved best-response information set");
        St c=*s; apply(&c,m,BM[i].act[BM[i].br]); ev_node(&c,out); return; }
    const SEnt *e=slook(s,m,n,act,perm); out[0]=out[1]=out[2]=0;
    for(int a=0;a<n;a++){ double p=e->p[perm[a]]; if(p<=0) continue; St c=*s; apply(&c,m,act[a]); double v[3]; ev_node(&c,v); for(int q=0;q<3;q++) out[q]+=p*v[q]; }
}
/* values and reach: walk with the probability w of the history */
static void val_walk(const St *s,double w){
    if(terminal(s)){ for(int q=0;q<3;q++) EV[q]+=w*rw_score(s->bid[q],s->tricks[q]); PTOT+=w; NTERMPOS++;
        int nh=0, sb=s->bid[0]+s->bid[1]+s->bid[2]; for(int q=0;q<3;q++){ int h=(s->bid[q]==s->tricks[q]); nh+=h; ST_HIT[q]+=w*h; ST_BID[q][s->bid[q]]+=w; }
        if(nh==3) ST_ALLHIT+=w; ST_SUM[sb<R?0:(sb==R?1:2)]+=w; return; }
    int m=mover(s), act[MAXA], perm[MAXA]; int n=legal_actions(s,m,act);
    if(n==1){ St c=*s; apply(&c,m,act[0]); val_walk(&c,w); return; }
    const SEnt *e=slook(s,m,n,act,perm); if(SREACH) SREACH[e-SM]+=w;
    for(int a=0;a<n;a++){ double p=e->p[perm[a]]; if(p<=0) continue; St c=*s; apply(&c,m,act[a]); val_walk(&c,w*p); }
}
/* Q accumulation for the best responder i at level L; w = P(chance) x P(other seats' actions) */
static void q_walk(const St *s,double w,int i,int L){
    if(terminal(s)) return;
    int m=mover(s), act[MAXA], perm[MAXA]; int n=legal_actions(s,m,act);
    if(m==i){ int lv=brlevel(s,m);
        if(lv>L) return;                                   /* deeper levels were resolved in earlier passes */
        if(n==1){ if(lv==L) return; St c=*s; apply(&c,m,act[0]); q_walk(&c,w,i,L); return; }
        if(lv<L){ for(int a=0;a<n;a++){ St c=*s; apply(&c,m,act[a]); q_walk(&c,w,i,L); } return; }
        long idx=binsert(brkey(s,m),L,n,act);              /* actions are stored by their TRUE ids */
        if(BM[idx].nact!=n) die("internal: action count differs inside a best-response information set");
        if(BM[idx].sidx==-2) BM[idx].sidx=sfind(mkkey(s,m,keylevel(s)));
        BM[idx].cfr+=w;
        for(int a=0;a<n;a++){ St c=*s; apply(&c,m,act[a]); double v[3]; ev_node(&c,v);
            int f=-1; for(int q=0;q<n;q++) if(BM[idx].act[q]==act[a]) f=q;
            if(f<0) die("internal: action set differs inside a best-response information set");
            BM[idx].q[f]+=w*v[i]; }
        return; }
    if(n==1){ St c=*s; apply(&c,m,act[0]); q_walk(&c,w,i,L); return; }
    const SEnt *e=slook(s,m,n,act,perm);
    for(int a=0;a<n;a++){ double p=e->p[perm[a]]; if(p<=0) continue; St c=*s; apply(&c,m,act[a]); q_walk(&c,w*p,i,L); }
}
/* full tree, every legal type-level action: number of terminal histories (independent of any profile) */
static void count_walk(const St *s){
    if(terminal(s)){ NTERM++; return; }
    int m=mover(s), act[MAXA]; int n=legal_actions(s,m,act);
    for(int a=0;a<n;a++){ St c=*s; apply(&c,m,act[a]); count_walk(&c); }
}

/* ---------------- deals ---------------- */
static int ptype(int c){ return c<RW_NSU?c:(c<RW_NSU+RW_NW?TW:TJ); }
typedef struct { int up; int hand[3][R]; } Deal;
static Deal *DL; static long ND=0;
static void enum_deals(void){
    long cap=1<<16; DL=malloc(sizeof(Deal)*cap);
    for(int u=(LASTROUND?-1:0);u<(LASTROUND?0:NC);u++){
        uint32_t avail=((1u<<NC)-1)&~(u>=0?1u<<u:0u);
        for(uint32_t h0=0;h0<(1u<<NC);h0++){ if(__builtin_popcount(h0)!=R||(h0&~avail)) continue;
          for(uint32_t h1=0;h1<(1u<<NC);h1++){ if(__builtin_popcount(h1)!=R||(h1&~avail)||(h1&h0)) continue;
            for(uint32_t h2=0;h2<(1u<<NC);h2++){ if(__builtin_popcount(h2)!=R||(h2&~avail)||(h2&(h0|h1))) continue;
                if(ND==cap){ cap*=2; DL=realloc(DL,sizeof(Deal)*cap); if(!DL) die("memory (deals)"); }
                Deal *d=&DL[ND++]; d->up=u; uint32_t hm[3]={h0,h1,h2};
                for(int p=0;p<3;p++){ int k=0; for(int c=0;c<NC;c++) if((hm[p]>>c)&1) d->hand[p][k++]=ptype(c); } } } } }
}
static int RLID[NT], RLSW[RW_NS][NT];
static void init_state(const Deal *d,St *s){
    memset(s,0,sizeof *s); for(int p=0;p<3;p++){ s->nh[p]=R; for(int j=0;j<R;j++) s->hand[p][j]=d->hand[p][j]; s->bid[p]=-1; }
    s->rl=RLID; s->trump=-1; s->up=-1; s->named=1;
    if(d->up>=0){ int ut=ptype(d->up); s->up=ut;
        if(ut==TW) s->named=0;                             /* the dealer names trump */
        else if(ut<RW_NSU){ s->trump=rw_suit(ut); s->rl=RLSW[rw_suit(ut)]; } }   /* key: suits s and a swapped */
}

/* ---------------- dump parser ---------------- */
static int ctok(const char *t){ if(t[0]=='W'&&t[1]=='z') return TW; if(t[0]=='J'&&t[1]=='e') return TJ;
    int su=t[0]-'a', rk=t[1]-'1'; if(su<0||su>=RW_NS||rk<0||rk>=RW_NR) die("bad card token in dump"); return su*RW_NR+rk; }
static void load_dump(const char *fn){
    FILE *f=fopen(fn,"r"); if(!f){ perror(fn); exit(2); } long lines=0; int ch; while((ch=fgetc(f))!=EOF) if(ch=='\n') lines++; rewind(f);
    SCAP=1024; while(SCAP<(uint64_t)(3*lines+16)) SCAP*=2; SM=calloc(SCAP,sizeof(SEnt)); if(!SM) die("memory (profile map)");
    char line[1024]; long ln=0; double worst=0;
    while(fgets(line,sizeof line,f)){ ln++; char *tok[16]; int nt=0; for(char *p=strtok(line," \n");p&&nt<16;p=strtok(NULL," \n")) tok[nt++]=p;
        if(nt<9) die("short dump line");
        int seat=atoi(tok[0])-1; int level=tok[1][0]=='N'?L_NAME:(tok[1][0]=='B'?L_BID:L_PLAY);
        int up=tok[2][0]=='-'?-1:ctok(tok[2]); int trump=tok[3][0]=='-'?-1:tok[3][0]-'a';
        int h[4], n=0; if(tok[4][0]!='-') for(char *p=tok[4];;p+=3){ if(n>=3) die("hand too long"); h[n++]=ctok(p); if(p[2]!=',') break; }
        for(int j=1;j<n;j++) if(h[j]<h[j-1]) die("hand not ascending in dump");
        int b[3], nb=0; if(tok[5][0]!='-') for(char *p=tok[5];;p+=2){ if(nb>=3) die("too many bids"); b[nb++]=p[0]-'0'; if(p[1]!=',') break; }
        uint64_t seq=0; int nseq=0; if(tok[6][0]!='-') for(char *p=tok[6];;p+=3){ seq|=(uint64_t)ctok(p)<<(5*nseq); nseq++; if(p[2]!=',') break; }
        uint64_t a=(uint64_t)seat; a=a<<2|(uint64_t)level; a=a<<5|(uint64_t)(up+1); a=a<<3|(uint64_t)(trump+1);
        a=a<<2|(uint64_t)n; for(int j=0;j<3;j++) a=a<<5|(uint64_t)(j<n?h[j]+1:0);
        if(nb!=(level==L_NAME?0:(level==L_BID?seat:3))) die("unexpected number of bids on a dump line");
        a=a<<2|(uint64_t)nb; for(int j=0;j<3;j++) a=a<<3|(uint64_t)(j<nb?b[j]+1:0);
        Key k; k.a=a; k.b=(level==L_PLAY)?(((uint64_t)nseq<<45)|seq):0; if(level!=L_PLAY&&nseq) die("cards played on a bid line");
        uint64_t i=hkey(k)&(SCAP-1); while(SM[i].nact){ if(SM[i].k.a==k.a&&SM[i].k.b==k.b) die("duplicate information set in dump"); i=(i+1)&(SCAP-1); }
        SEnt *e=&SM[i]; e->k=k; e->line=(int32_t)ln; int na=nt-7; if(na<2||na>MAXA) die("bad number of actions on a dump line"); double sum=0;
        for(int q=0;q<na;q++){ char *eq=strchr(tok[7+q],'='); if(!eq) die("bad action token"); *eq=0; const char *nm=tok[7+q];
            e->act[q]=(int8_t)(level==L_NAME?nm[0]-'a':(level==L_BID?nm[0]-'0':ctok(nm))); e->p[q]=strtod(eq+1,NULL); if(e->p[q]<0) die("negative probability"); sum+=e->p[q]; }
        if(fabs(sum-1)>worst) worst=fabs(sum-1); if(fabs(sum-1)>1e-9) die("probabilities do not sum to 1");
        e->nact=(int8_t)na; SN++; }
    fclose(f); fprintf(stderr,"dump %s: %ld information sets, largest |sum of probabilities - 1| = %.2e\n",fn,SN,worst);
}

int main(int argc,char **argv){
    if(argc<2){ fprintf(stderr,"usage: %s DUMP [--count] [--reach OUT] [--nobr]\n",argv[0]); return 1; }
    int docount=0, nobr=0, qseat=-1; const char *reachf=NULL, *qf=NULL;
    for(int a=2;a<argc;a++){ if(!strcmp(argv[a],"--count")) docount=1; else if(!strcmp(argv[a],"--nobr")) nobr=1; else if(!strcmp(argv[a],"--reach")&&a+1<argc) reachf=argv[++a];
        else if(!strcmp(argv[a],"--qout")&&a+2<argc){ qf=argv[++a]; qseat=atoi(argv[++a])-1; } }   /* --qout FILE SEAT: Q-values of SEAT's information sets that are in the dump (last round only) */
    if(qf&&!LASTROUND) die("--qout is implemented for the last round only (no relabelling of actions)");
    if(qf&&!reachf) die("--qout needs --reach");
    for(int t=0;t<NT;t++){ RLID[t]=t; for(int s=0;s<RW_NS;s++){ int x=t; if(t<RW_NSU){ int su=rw_suit(t); int s2=(su==s)?0:(su==0?s:su); x=s2*RW_NR+rw_rank(t); } RLSW[s][t]=x; } }
    double t0=cpu(); load_dump(argv[1]); enum_deals(); double w0=1.0/(double)ND;
    printf("{\"deck\":\"%dx%d+%dW+%dJ\",\"R\":%d,\"last\":%d,\"deals\":%ld,\"dump_information_sets\":%ld",RW_NS,RW_NR,RW_NW,RW_NJ,R,LASTROUND,ND,SN);
    if(docount){ for(long d=0;d<ND;d++){ St s; init_state(&DL[d],&s); count_walk(&s); } printf(",\"terminal_histories_full_tree\":%ld",NTERM); }
    if(reachf) SREACH=calloc(SCAP,sizeof(double));
    for(long d=0;d<ND;d++){ St s; init_state(&DL[d],&s); val_walk(&s,w0); }
    double v[3]={EV[0],EV[1],EV[2]};
    printf(",\"total_probability\":%.15f,\"terminal_histories_positive_probability\":%ld,\"value\":[%.12f,%.12f,%.12f]",PTOT,NTERMPOS,v[0],v[1],v[2]);
    printf(",\"all_hit\":%.6f,\"sum_lt\":%.6f,\"sum_eq\":%.6f,\"sum_gt\":%.6f,\"hit\":[%.6f,%.6f,%.6f],\"bid_dist\":[",ST_ALLHIT,ST_SUM[0],ST_SUM[1],ST_SUM[2],ST_HIT[0],ST_HIT[1],ST_HIT[2]);
    for(int q=0;q<3;q++){ printf("%s[",q?",":""); for(int b=0;b<=R;b++) printf("%s%.6f",b?",":"",ST_BID[q][b]); printf("]"); } printf("]");
    if(reachf){ FILE *g=fopen(reachf,"w"); if(!g) die("open reach file"); for(uint64_t j=0;j<SCAP;j++) if(SM[j].nact) fprintf(g,"%d %.17g\n",SM[j].line,SREACH[j]); fclose(g); }
    if(!nobr){ double br[3], nc=0; long bn[3];
        for(int i=0;i<3;i++){
            if(BM){ memset(BM,0,sizeof(BEnt)*BCAP); BN=0; }
            for(int L=R;L>=0;L--){                           /* levels: R = play of trick R-1 (0-based R-2), ..., 2 = trick 1, 1 = bid, 0 = name */
                BRSEAT=i; for(long d=0;d<ND;d++){ St s; init_state(&DL[d],&s); q_walk(&s,w0,i,L); }
                for(uint64_t j=0;j<BCAP;j++) if(BM[j].nact&&BM[j].level==L&&BM[j].br<0){ int best=0; for(int a=1;a<BM[j].nact;a++) if(BM[j].q[a]>BM[j].q[best]) best=a; BM[j].br=(int8_t)best; } }
            BRSEAT=i; double s=0; for(long d=0;d<ND;d++){ St st; init_state(&DL[d],&st); double o[3]; ev_node(&st,o); s+=w0*o[i]; }
            BRSEAT=-1; br[i]=s; nc+=br[i]-v[i]; bn[i]=BN;
            if(qf&&i==qseat){ FILE *g=fopen(qf,"w"); if(!g) die("open qout");   /* line level reach cf_reach action=Q ... */
                for(uint64_t j=0;j<BCAP;j++) if(BM[j].nact&&BM[j].sidx>=0){ fprintf(g,"%d %d %.17g %.17g",SM[BM[j].sidx].line,BM[j].level,SREACH[BM[j].sidx],BM[j].cfr);
                    for(int a=0;a<BM[j].nact;a++){ int t=BM[j].act[a]; if(BM[j].level<2) fprintf(g," %d=%.17g",t,BM[j].q[a]); else if(t==TW) fprintf(g," Wz=%.17g",BM[j].q[a]); else if(t==TJ) fprintf(g," Je=%.17g",BM[j].q[a]); else fprintf(g," %c%c=%.17g",'a'+rw_suit(t),'1'+rw_rank(t),BM[j].q[a]); }
                    fputc('\n',g); } fclose(g); } }
        printf(",\"br_value\":[%.12f,%.12f,%.12f],\"gain\":[%.12f,%.12f,%.12f],\"nashconv\":%.12f,\"br_information_sets\":[%ld,%ld,%ld]",br[0],br[1],br[2],br[0]-v[0],br[1]-v[1],br[2]-v[2],nc,bn[0],bn[1],bn[2]); }
    long nused=0; for(uint64_t j=0;j<SCAP;j++) if(SM[j].nact&&SM[j].used) nused++;
    printf(",\"lookups\":%ld,\"legal_set_checks\":%ld,\"dump_lines_used\":%ld,\"cpu_s\":%.2f}\n",NLOOK,NLEGALCHK,nused,cpu()-t0);
    return 0;
}
