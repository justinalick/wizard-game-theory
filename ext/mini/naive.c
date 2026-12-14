/* naive.c -- independent brute force for small three-player Wizard (validation of mz.c).
 *
 * Own rule code (trick winner, legal cards, score): wizard.h is used ONLY by the self-test `tricks`, which compares
 * this file's rule code with it on random tricks.
 * No suit symmetry, no hand vectors, no tables: every physical turned-up card, every physical deal, every history.
 *
 *   naive tricks N SEED     compare own trick rule and legality rule with wizard.h on N random tricks
 *   naive eval SEED         expected score of each seat under the hash-defined random behaviour profile SEED
 *                           (plain enumeration of every deal and every history)
 *   naive br SEED           exact best-response value of each seat against that profile, by recursion over the
 *                           best responder's information sets (histories grouped by what he has observed)
 *
 * The random profile is defined on type-level information sets (Wizards indistinguishable; for a suited turn-up of
 * suit s the suits s and 0 are swapped first, which is the canonical form used by mz.c):
 *   key = FNV-1a-64 of [seed (8 bytes LE), turn-up type or 255, trump+1 (0 at the naming decision and without trump),
 *         level (0 name / 1 bid / 2 play), seat, number of bids heard or made, those bids, number of cards played,
 *         their types in order, hand size, hand types ascending]
 *   weight(action a) = 0.05 + U(splitmix64(key ^ 0x9E3779B97F4A7C15*(a+1))),  a = suit, bid, or card type;
 *   probabilities = weights normalised over the legal actions.
 *   Option `sparse`: weights below 0.5 are set to zero first, except the largest one.  About half of the actions then have
 *   probability zero, which exercises the pruning of unreachable hands and branches in mz.c.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
#include "wizard.h"
#ifndef R
#define R 2
#endif
#define NC WIZ_NC
#define NSU (WIZ_NS*WIZ_NR)
#define TW NSU
#define TJ (NSU+1)
#define NT (NSU+2)
#define LAST (3*R==NC)

static int isW(int c){ return c>=NSU && c<NSU+WIZ_NW; }
static int isJ(int c){ return c>=NSU+WIZ_NW; }
static int suitof(int c){ return c/WIZ_NR; }
static int rankof(int c){ return c%WIZ_NR; }
static int ty(int c){ return c<NSU?c:(isW(c)?TW:TJ); }
static int sc(int b,int x){ return b==x?20+10*b:-10*abs(b-x); }
/* position (0 = first card) of the winner of a trick of n cards */
static int my_winner(const int*c,int n,int trump){
    for(int i=0;i<n;i++) if(isW(c[i])) return i;
    int led=-1; for(int i=0;i<n;i++) if(!isJ(c[i])){ led=suitof(c[i]); break; }
    if(led<0) return 0;
    int best=-1,bi=0;
    for(int i=0;i<n;i++){ if(isJ(c[i])) continue; int s=suitof(c[i]), v;
        if(s==trump) v=1000+rankof(c[i]); else if(s==led) v=100+rankof(c[i]); else continue;
        if(v>best){ best=v; bi=i; } }
    return bi;
}
/* may card c be played from `hand` after the cards tc[0..tn) of the current trick? */
static int my_legal(uint32_t hand,int c,const int*tc,int tn){
    if(isW(c)||isJ(c)) return 1;
    for(int i=0;i<tn;i++){ if(isJ(tc[i])) continue; if(isW(tc[i])) return 1;
        int led=suitof(tc[i]); if(suitof(c)==led) return 1;
        for(int x=0;x<NSU;x++) if(((hand>>x)&1)&&suitof(x)==led) return 0;
        return 1; }
    return 1;
}
static int rl(int c,int su){ if(c>=NSU||su<=0) return c; int s=suitof(c); int s2=(s==su)?0:(s==0?su:s); return s2*WIZ_NR+rankof(c); }

static uint64_t SEED;
static uint64_t smix(uint64_t z){ z+=0x9E3779B97F4A7C15ULL; z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return z^(z>>31); }
static double hwgt(uint64_t key,int a){ return 0.05+(double)(smix(key^(0x9E3779B97F4A7C15ULL*(uint64_t)(a+1)))>>11)*(1.0/9007199254740992.0); }
typedef struct { int su, utype, trump; } Pub;   /* su: suit swapped with 0 in keys (-1 none); trump: physical trump suit or -1 */
static uint64_t keyof(const Pub*pb,int level,int seat,const int*bids,int nb,const uint8_t*seq,int nseq,uint32_t hand){
    uint8_t b[64]; int n=0; for(int i=0;i<8;i++) b[n++]=(uint8_t)(SEED>>(8*i));
    int tb=0; if(level>0&&pb->trump>=0) tb=(pb->su>=0?0:pb->trump)+1;      /* suited turn-up: trump is suit 0 after the swap */
    b[n++]=(uint8_t)pb->utype; b[n++]=(uint8_t)tb; b[n++]=(uint8_t)level; b[n++]=(uint8_t)seat;
    b[n++]=(uint8_t)nb; for(int i=0;i<nb;i++) b[n++]=(uint8_t)bids[i];
    b[n++]=(uint8_t)nseq; for(int i=0;i<nseq;i++) b[n++]=seq[i];
    uint8_t t[16]; int k=0; for(int c=0;c<NC;c++) if((hand>>c)&1) t[k++]=(uint8_t)ty(rl(c,pb->su));
    for(int i=1;i<k;i++){ uint8_t x=t[i]; int j=i-1; while(j>=0&&t[j]>x){ t[j+1]=t[j]; j--; } t[j+1]=x; }
    b[n++]=(uint8_t)k; for(int i=0;i<k;i++) b[n++]=t[i];
    uint64_t h=1469598103934665603ULL; for(int i=0;i<n;i++){ h^=b[i]; h*=1099511628211ULL; } return h;
}
static int SPARSE=0;
/* normalise; in the sparse variant first drop weights below 0.5 except the largest (same rule as mz.c) */
static void sparsify(double*pr,int n){ double mx=0,s=0; for(int i=0;i<n;i++) if(pr[i]>mx) mx=pr[i];
    for(int i=0;i<n;i++){ if(SPARSE&&pr[i]<0.5&&pr[i]<mx) pr[i]=0; s+=pr[i]; } for(int i=0;i<n;i++) pr[i]/=s; }
/* play probabilities by relabelled type; card[t] = physical card of that type (lowest id); returns number of legal types */
static int play_probs(const Pub*pb,int seat,const int*bids,const uint8_t*seq,int nseq,uint32_t hand,const int*tc,int tn,int*types,int*cards,double*pr){
    int n=0; uint64_t key=keyof(pb,2,seat,bids,3,seq,nseq,hand); double s=0;
    for(int c=0;c<NC;c++){ if(!((hand>>c)&1)||!my_legal(hand,c,tc,tn)) continue; int t=ty(rl(c,pb->su)); int dup=0; for(int i=0;i<n;i++) if(types[i]==t) dup=1; if(dup) continue;
        types[n]=t; cards[n]=c; pr[n]=hwgt(key,t); s+=pr[n]; n++; }
    sparsify(pr,n); return n;
}
static void bid_probs(const Pub*pb,int seat,const int*bids,uint32_t hand,double*pr){ uint64_t key=keyof(pb,1,seat,bids,seat,NULL,0,hand); double s=0; for(int b=0;b<=R;b++){ pr[b]=hwgt(key,b); s+=pr[b]; } sparsify(pr,R+1); }
static void name_probs(const Pub*pb,uint32_t hand,double*pr){ uint64_t key=keyof(pb,0,2,NULL,0,NULL,0,hand); double s=0; for(int a=0;a<WIZ_NS;a++){ pr[a]=hwgt(key,a); s+=pr[a]; } sparsify(pr,WIZ_NS); }

/* ---------------- plain enumeration ---------------- */
static double EV[3]; static double PTOT; static long NTERM;
static void ev_play(const Pub*pb,uint32_t*hd,const int*bids,int*tr,int leader,int*tc,int tn,uint8_t*seq,int nseq,int left,double p){
    if(left==0){ for(int q=0;q<3;q++) EV[q]+=p*sc(bids[q],tr[q]); PTOT+=p; NTERM++; return; }
    int m=(leader+tn)%3; int types[16],cards[16]; double pr[16]; int n=play_probs(pb,m,bids,seq,nseq,hd[m],tc,tn,types,cards,pr);
    for(int i=0;i<n;i++){ int c=cards[i]; hd[m]^=1u<<c; tc[tn]=c; seq[nseq]=(uint8_t)types[i];
        if(tn==2){ int w=(leader+my_winner(tc,3,pb->trump))%3; tr[w]++; int tc2[3]; ev_play(pb,hd,bids,tr,w,tc2,0,seq,nseq+1,left-1,p*pr[i]); tr[w]--; }
        else ev_play(pb,hd,bids,tr,leader,tc,tn+1,seq,nseq+1,left,p*pr[i]);
        hd[m]^=1u<<c; }
}
static void ev_bids(const Pub*pb,uint32_t*hd,double p){
    int bids[3]; double p0[R+1],p1[R+1],p2[R+1]; bid_probs(pb,0,bids,hd[0],p0);
    for(bids[0]=0;bids[0]<=R;bids[0]++){ bid_probs(pb,1,bids,hd[1],p1);
        for(bids[1]=0;bids[1]<=R;bids[1]++){ bid_probs(pb,2,bids,hd[2],p2);
            for(bids[2]=0;bids[2]<=R;bids[2]++){ int tr[3]={0,0,0}, tc[3]; uint8_t seq[3*R+1];
                ev_play(pb,hd,bids,tr,0,tc,0,seq,0,R,p*p0[bids[0]]*p1[bids[1]]*p2[bids[2]]); } } }
}
static double choose(int n,int k){ double r=1; for(int i=0;i<k;i++) r=r*(n-i)/(i+1); return r; }
static void set_pub(Pub*pb,int u){ pb->su=-1; pb->trump=-1; pb->utype=255; if(u<0) return; pb->utype=ty(u); if(u<NSU){ pb->su=suitof(u); pb->trump=suitof(u); pb->utype=ty(rl(u,pb->su)); } }
static void run_eval(void){
    memset(EV,0,sizeof EV); PTOT=0; NTERM=0;
    for(int u=(LAST?-1:0);u<(LAST?0:NC);u++){ uint32_t U0=((1u<<NC)-1)&~(u>=0?1u<<u:0); int n=__builtin_popcount(U0);
        double pd=(LAST?1.0:1.0/NC)/(choose(n,R)*choose(n-R,R)*choose(n-2*R,R)); Pub pb; set_pub(&pb,u);
        for(uint32_t h0=0;h0<(1u<<NC);h0++){ if(__builtin_popcount(h0)!=R||(h0&~U0)) continue;
          for(uint32_t h1=0;h1<(1u<<NC);h1++){ if(__builtin_popcount(h1)!=R||(h1&~U0)||(h1&h0)) continue;
            for(uint32_t h2=0;h2<(1u<<NC);h2++){ if(__builtin_popcount(h2)!=R||(h2&~U0)||(h2&(h0|h1))) continue;
                uint32_t hd[3]={h0,h1,h2};
                if(u>=0&&isW(u)){ double pn[WIZ_NS]; name_probs(&pb,h2,pn); for(int s=0;s<WIZ_NS;s++){ Pub q=pb; q.trump=s; ev_bids(&q,hd,pd*pn[s]); } }
                else ev_bids(&pb,hd,pd);
            } } } }
}

/* ---------------- best response by information sets of the best responder ---------------- */
typedef struct { uint32_t h[3]; double p; } Hist;
static int BRS; static Hist *HB[3*R+8]; static double *PRB[3*R+8];
static double br_play(int d,const Pub*pb,const Hist*L,int n,const int*bids,int*tr,int leader,int*tc,int tn,uint8_t*seq,int nseq,int left){
    if(left==0){ double s=0; for(int i=0;i<n;i++) s+=L[i].p; return s*sc(bids[BRS],tr[BRS]); }
    int m=(leader+tn)%3; Hist*C=HB[d]; double tot=0, best=-1e300;
    if(m==BRS){ int types[16],cards[16]; double pr[16]; int na=play_probs(pb,m,bids,seq,nseq,L[0].h[m],tc,tn,types,cards,pr);
        for(int a=0;a<na;a++){ int t=types[a], rep=-1;
            for(int i=0;i<n;i++){ uint32_t hand=L[i].h[m]; int c=-1; for(int x=0;x<NC;x++) if(((hand>>x)&1)&&ty(rl(x,pb->su))==t){ c=x; break; }
                if(c<0||!my_legal(hand,c,tc,tn)){ fprintf(stderr,"inconsistent information set\n"); exit(1); }
                C[i]=L[i]; C[i].h[m]^=1u<<c; rep=c; }
            double v; tc[tn]=rep; seq[nseq]=(uint8_t)t;
            if(tn==2){ int w=(leader+my_winner(tc,3,pb->trump))%3; tr[w]++; int tc2[3]; v=br_play(d+1,pb,C,n,bids,tr,w,tc2,0,seq,nseq+1,left-1); tr[w]--; }
            else v=br_play(d+1,pb,C,n,bids,tr,leader,tc,tn+1,seq,nseq+1,left);
            if(v>best) best=v; }
        return best; }
    /* another player moves: probabilities of every history's mover, then branch on the public card type */
    double*PR=PRB[d]; int types[16],cards[16]; double pr[16];
    for(int i=0;i<n;i++){ for(int t=0;t<NT;t++) PR[i*NT+t]=0; int na=play_probs(pb,m,bids,seq,nseq,L[i].h[m],tc,tn,types,cards,pr); for(int a=0;a<na;a++) PR[i*NT+types[a]]=pr[a]; }
    for(int t=0;t<NT;t++){ int q=0, rep=-1;
        for(int i=0;i<n;i++){ if(PR[i*NT+t]<=0) continue; uint32_t hand=L[i].h[m]; int c=-1; for(int x=0;x<NC;x++) if(((hand>>x)&1)&&ty(rl(x,pb->su))==t){ c=x; break; }
            C[q]=L[i]; C[q].h[m]^=1u<<c; C[q].p*=PR[i*NT+t]; q++; rep=c; }
        if(!q) continue; tc[tn]=rep; seq[nseq]=(uint8_t)t;
        if(tn==2){ int w=(leader+my_winner(tc,3,pb->trump))%3; tr[w]++; int tc2[3]; tot+=br_play(d+1,pb,C,q,bids,tr,w,tc2,0,seq,nseq+1,left-1); tr[w]--; }
        else tot+=br_play(d+1,pb,C,q,bids,tr,leader,tc,tn+1,seq,nseq+1,left); }
    return tot;
}
static double br_bid(int d,const Pub*pb,const Hist*L,int n,int*bids,int ks){
    if(ks==3){ int tr[3]={0,0,0}, tc[3]; uint8_t seq[3*R+1]; return br_play(d,pb,L,n,bids,tr,0,tc,0,seq,0,R); }
    Hist*C=HB[d]; double tot=0,best=-1e300;
    for(int b=0;b<=R;b++){ int q=0;
        for(int i=0;i<n;i++){ double pr[R+1]; double w=1; if(ks!=BRS){ bid_probs(pb,ks,bids,L[i].h[ks],pr); w=pr[b]; } if(w<=0) continue; C[q]=L[i]; C[q].p*=w; q++; }
        if(!q) continue; bids[ks]=b; double v=br_bid(d+1,pb,C,q,bids,ks+1); if(ks==BRS){ if(v>best) best=v; } else tot+=v; }
    return ks==BRS?best:tot;
}
static uint32_t canon_rl(uint32_t hand,int su){ uint32_t m=0; int w=0; for(int c=0;c<NC;c++) if((hand>>c)&1){ if(isW(c)) w++; else m|=1u<<rl(c,su); } for(int i=0;i<w;i++) m|=1u<<(NSU+i); return m; }
static int cmp_hist_key; static int BRSEATCMP; static int SUCMP;
static int cmph(const void*a,const void*b){ uint32_t x=canon_rl(((const Hist*)a)->h[BRSEATCMP],SUCMP), y=canon_rl(((const Hist*)b)->h[BRSEATCMP],SUCMP); return x<y?-1:x>y; }
static double run_br(int seat){
    BRS=seat; double total=0; (void)cmp_hist_key;
    for(int u=(LAST?-1:0);u<(LAST?0:NC);u++){ uint32_t U0=((1u<<NC)-1)&~(u>=0?1u<<u:0); int n=__builtin_popcount(U0);
        double nd=choose(n,R)*choose(n-R,R)*choose(n-2*R,R), pd=(LAST?1.0:1.0/NC)/nd; Pub pb; set_pub(&pb,u);
        Hist*A=malloc(sizeof(Hist)*(size_t)nd); long na=0;
        for(uint32_t h0=0;h0<(1u<<NC);h0++){ if(__builtin_popcount(h0)!=R||(h0&~U0)) continue;
          for(uint32_t h1=0;h1<(1u<<NC);h1++){ if(__builtin_popcount(h1)!=R||(h1&~U0)||(h1&h0)) continue;
            for(uint32_t h2=0;h2<(1u<<NC);h2++){ if(__builtin_popcount(h2)!=R||(h2&~U0)||(h2&(h0|h1))) continue;
                A[na].h[0]=h0; A[na].h[1]=h1; A[na].h[2]=h2; A[na].p=pd; na++; } } }
        BRSEATCMP=seat; SUCMP=pb.su; qsort(A,na,sizeof(Hist),cmph);
        for(int d=0;d<3*R+8;d++){ HB[d]=realloc(HB[d],sizeof(Hist)*(size_t)na); PRB[d]=realloc(PRB[d],sizeof(double)*(size_t)na*NT); }
        for(long s=0;s<na;){ long e=s; uint32_t key=canon_rl(A[s].h[seat],pb.su); while(e<na&&canon_rl(A[e].h[seat],pb.su)==key) e++;
            int bids[3]; int cnt=(int)(e-s);
            if(u>=0&&isW(u)){ double best=-1e300, tot=0; Hist*C=HB[0];
                for(int t=0;t<WIZ_NS;t++){ int q=0; for(long i=s;i<e;i++){ double w=1; if(seat!=2){ double pn[WIZ_NS]; name_probs(&pb,A[i].h[2],pn); w=pn[t]; } C[q]=A[i]; C[q].p*=w; q++; }
                    Pub qb=pb; qb.trump=t; double v=br_bid(1,&qb,C,q,bids,0); if(seat==2){ if(v>best) best=v; } else tot+=v; }
                total+=(seat==2)?best:tot; }
            else total+=br_bid(1,&pb,A+s,cnt,bids,0);
            s=e; }
        free(A); }
    return total;
}

int main(int argc,char**argv){
    if(argc<3){ fprintf(stderr,"usage: naive tricks N SEED | eval SEED [sparse] | br SEED [sparse]\n"); return 1; }
    double t0=(double)clock()/CLOCKS_PER_SEC;
    if(!strcmp(argv[1],"tricks")){
        long N=atol(argv[2]); uint64_t s=strtoull(argv[3],0,10); long bad=0, nleg=0;
        for(long it=0;it<N;it++){ int c[3]; s=smix(s); c[0]=(int)(s%NC); do{ s=smix(s); c[1]=(int)(s%NC); }while(c[1]==c[0]); do{ s=smix(s); c[2]=(int)(s%NC); }while(c[2]==c[0]||c[2]==c[1]);
            s=smix(s); int trump=(int)(s%(WIZ_NS+1))-1;
            wiz_trick t; wiz_trick_init(&t); for(int i=0;i<3;i++) wiz_trick_play(&t,c[i]);
            if(wiz_trick_winner(&t,trump)!=my_winner(c,3,trump)) bad++;
            /* legality: random hand for the player to move after 0, 1 or 2 cards */
            s=smix(s); int tn=(int)(s%3); s=smix(s); uint32_t hand=(uint32_t)(s>>20)&((1u<<NC)-1); for(int i=0;i<tn;i++) hand&=~(1u<<c[i]); if(!hand) continue;
            wiz_trick p; wiz_trick_init(&p); for(int i=0;i<tn;i++) wiz_trick_play(&p,c[i]); wiz_set L=wiz_legal((wiz_set)hand,p.led);
            for(int x=0;x<NC;x++) if((hand>>x)&1){ nleg++; if((int)((L>>x)&1)!=my_legal(hand,x,c,tn)) bad++; }
            for(int b=0;b<=R;b++) for(int x=0;x<=R;x++) if(wiz_score(b,x)!=sc(b,x)) bad++; }
        printf("tricks %ld legality_checks %ld mismatches %ld\n",N,nleg,bad); return bad!=0;
    }
    SEED=strtoull(argv[2],0,10); SPARSE=(argc>3&&!strcmp(argv[3],"sparse"));
    if(!strcmp(argv[1],"eval")){ run_eval(); printf("seed %llu v %.12f %.12f %.12f ptot %.12f terminals %ld cpu %.1fs\n",(unsigned long long)SEED,EV[0],EV[1],EV[2],PTOT,NTERM,(double)clock()/CLOCKS_PER_SEC-t0); return 0; }
    if(!strcmp(argv[1],"br")){ double b[3]; for(int i=0;i<3;i++) b[i]=run_br(i); printf("seed %llu br %.12f %.12f %.12f cpu %.1fs\n",(unsigned long long)SEED,b[0],b[1],b[2],(double)clock()/CLOCKS_PER_SEC-t0); return 0; }
    return 1;
}
