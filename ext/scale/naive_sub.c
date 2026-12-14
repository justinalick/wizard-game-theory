/* naive.c -- independent brute-force validator for 3-player reduced-deck Wizard, r <= 2.
 *
 * Deliberately simple: enumerates EVERY deal by card id over ALL upcards (no suit-symmetry reduction, no
 * vectorisation), walks the complete game tree of each deal with the reference engine ../shared/wizard.h, and looks
 * behaviour strategies up in the CSV files written by `wz dump` (hash map keyed by the information set).
 *   (1) expected round score of every seat for the profile (file0, file1, file2);
 *   (2) exact best-response value of every seat, by backward induction over that seat's information-set levels
 *       (play -> bid -> trump naming): one pass over all deals per level accumulates the counterfactual action
 *       values Q(I,a) of every information set, then the maximising action is fixed.
 * For a suited upcard of suit s != 0 the lookup relabels suits by the transposition (0 s): the solver stores only
 * suit-0 upcards. Wizards are indistinguishable, Jesters are indistinguishable; a player holding two identical cards
 * has a single action.
 * usage: naive strat.csv [strat1.csv strat2.csv] [--noBR] [--upcard ID]
 * (ext/scale: --upcard ID restricts the enumeration to deals with that upcard id, so that the values printed are
 *  conditional on the upcard; the strategy file then only needs the information sets of that upcard class.
 *  This is the only change from small/naive.c.)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include "wizard.h"
#ifndef R
#define R 2
#endif
#define NP 3
#define NC WIZ_NC
#define NSU WIZ_NSUITED
#define TW NSU
#define TJ (NSU+1)
#define NB1 (R+1)

typedef struct { uint64_t cap; uint64_t *key; double *p; long n; } Map;
static uint64_t mkkey(int phase,int seat,int ut,int t,int h0,int h1,int b0,int b1,int b2,int c0,int c1){
    uint64_t k=(uint64_t)phase; k=k*4+seat; k=k*32+ut; k=k*8+(t+1); k=k*32+h0; k=k*32+(h1+1);
    k=k*4+(b0+1); k=k*4+(b1+1); k=k*4+(b2+1); k=k*32+(c0+1); k=k*32+(c1+1); return k; }
static inline uint64_t hsh(uint64_t x){ x^=x>>33; x*=0xff51afd7ed558ccdULL; x^=x>>33; x*=0xc4ceb9fe1a85ec53ULL; x^=x>>33; return x; }
static long mfind(const Map *m,uint64_t key){ uint64_t i=hsh(key)&(m->cap-1); while(m->key[i]){ if(m->key[i]==key) return (long)i; i=(i+1)&(m->cap-1); } return -1; }
static Map *load_map(const char *fn){
    FILE *f=fopen(fn,"r"); if(!f){ perror(fn); exit(1); } long lines=0; int ch; while((ch=fgetc(f))!=EOF) if(ch=='\n') lines++; rewind(f);
    Map *m=malloc(sizeof(Map)); m->cap=1024; while(m->cap<(uint64_t)(2*lines+16)) m->cap*=2; m->key=calloc(m->cap,sizeof(uint64_t)); m->p=calloc(m->cap*4,sizeof(double)); m->n=0;
    char line[512]; if(!fgets(line,sizeof line,f)) exit(1);
    while(fgets(line,sizeof line,f)){ char ph; int seat,u,t,h0,h1,b0,b1,b2,c0,c1,legal; double p[4],rr;
        if(sscanf(line,"%c,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lf,%lf,%lf,%lf,%lf",&ph,&seat,&u,&t,&h0,&h1,&b0,&b1,&b2,&c0,&c1,&legal,&p[0],&p[1],&p[2],&p[3],&rr)!=17){ fprintf(stderr,"bad line: %s",line); exit(1); }
        uint64_t key=mkkey(ph=='N'?1:(ph=='B'?2:3),seat,u,t,h0,h1,b0,b1,b2,c0,c1); uint64_t i=hsh(key)&(m->cap-1);
        while(m->key[i]){ if(m->key[i]==key){ fprintf(stderr,"duplicate key in %s\n",fn); exit(1); } i=(i+1)&(m->cap-1); }
        m->key[i]=key; for(int a=0;a<4;a++) m->p[i*4+a]=p[a]; m->n++; }
    fclose(f); return m; }

static Map *maps[NP];
static int g_br=-1; static double *g_Q; static int *g_BRa; static unsigned char *g_Qset; static int g_only_u=-1;
typedef struct { int u, ut, sw, trump, ktrump; int hand[NP][2]; int ht[NP][2]; uint32_t hm[NP]; } Deal;
static inline int rls(const Deal *d,int s){ return s==0 ? d->sw : (s==d->sw ? 0 : s); }
static inline int rlt(const Deal *d,int c){ return c<NSU ? rls(d,wiz_suit(c))*WIZ_NR+wiz_rank(c) : (wiz_is_wizard(c) ? TW : TJ); }
static long lookup(int seat,uint64_t key){ long i=mfind(maps[seat],key); if(i<0){ fprintf(stderr,"missing infoset for seat %d key %llu\n",seat,(unsigned long long)key); exit(1); } return i; }
static void get_probs(int seat,uint64_t key,double *pr){ long i=lookup(seat,key);
    if(seat==g_br && g_BRa[i]>=0){ for(int a=0;a<4;a++) pr[a]=(a==g_BRa[i]); } else for(int a=0;a<4;a++) pr[a]=maps[seat]->p[i*4+a]; }

static void outcome(const Deal *d,const int *c,int *k){
#if R==1
    (void)c; wiz_trick t; wiz_trick_init(&t); for(int p=0;p<NP;p++) wiz_trick_play(&t,d->hand[p][0]);
    int w=wiz_trick_winner(&t,d->trump); for(int p=0;p<NP;p++) k[p]=(p==w);
#else
    wiz_trick t; wiz_trick_init(&t); for(int p=0;p<NP;p++) wiz_trick_play(&t,c[p]);
    int w1=wiz_trick_winner(&t,d->trump);            /* seat 0 led trick 1, so play index == seat */
    wiz_trick t2; wiz_trick_init(&t2);
    for(int j=0;j<NP;j++){ int p=(w1+j)%NP; int o=(d->hand[p][0]==c[p])?d->hand[p][1]:d->hand[p][0]; wiz_trick_play(&t2,o); }
    int w2=(w1+wiz_trick_winner(&t2,d->trump))%NP;   /* trick 2 is led by the winner of trick 1 */
    for(int p=0;p<NP;p++) k[p]=(p==w1)+(p==w2);
#endif
}
#if R==2
static uint64_t playkey(const Deal *d,const int *bids,int k,const int *c){
    return mkkey(3,k,d->ut,d->ktrump,d->ht[k][0],d->ht[k][1],bids[0],bids[1],bids[2],k>0?rlt(d,c[0]):-1,k>1?rlt(d,c[1]):-1); }
static void ev_play(const Deal *d,const int *bids,int k,int *c,wiz_trick t,double *V){
    if(k==NP){ int kk[NP]; outcome(d,c,kk); for(int p=0;p<NP;p++) V[p]=wiz_score(bids[p],kk[p]); return; }
    for(int p=0;p<NP;p++) V[p]=0;
    double pr[4]; get_probs(k,playkey(d,bids,k,c),pr); wiz_set L=wiz_legal(d->hm[k],t.led); int dup=(d->ht[k][0]==d->ht[k][1]);
    for(int j=0;j<2;j++){ int x=d->hand[k][j]; if(!((L>>x)&1)) continue;
        double p=dup?0.5*pr[0]:pr[rlt(d,x)==d->ht[k][0]?0:1]; if(p==0) continue;
        c[k]=x; wiz_trick t2=t; wiz_trick_play(&t2,x); double V2[NP]; ev_play(d,bids,k+1,c,t2,V2); for(int q=0;q<NP;q++) V[q]+=p*V2[q]; }
}
static void walk_play(const Deal *d,const int *bids,int k,int *c,wiz_trick t,double w,int i){
    wiz_set L=wiz_legal(d->hm[k],t.led); int dup=(d->ht[k][0]==d->ht[k][1]);
    if(k==i){ if(dup) return; int nl=0; for(int j=0;j<2;j++) nl+=(int)((L>>d->hand[k][j])&1); if(nl<2) return;
        long idx=lookup(i,playkey(d,bids,k,c));
        for(int j=0;j<2;j++){ int x=d->hand[k][j]; int slot=(rlt(d,x)==d->ht[k][0])?0:1; c[k]=x; wiz_trick t2=t; wiz_trick_play(&t2,x);
            double V2[NP]; ev_play(d,bids,k+1,c,t2,V2); g_Q[idx*4+slot]+=w*V2[i]; g_Qset[idx]|=(unsigned char)(1<<slot); }
        return; }
    double pr[4]; get_probs(k,playkey(d,bids,k,c),pr);
    for(int j=0;j<2;j++){ int x=d->hand[k][j]; if(!((L>>x)&1)) continue;
        double p=dup?0.5*pr[0]:pr[rlt(d,x)==d->ht[k][0]?0:1]; if(p==0) continue;
        c[k]=x; wiz_trick t2=t; wiz_trick_play(&t2,x); walk_play(d,bids,k+1,c,t2,w*p,i); }
}
#endif
static uint64_t bidkey(const Deal *d,const int *bids,int k){ return mkkey(2,k,d->ut,d->ktrump,d->ht[k][0],d->ht[k][1],k>0?bids[0]:-1,k>1?bids[1]:-1,-1,-1,-1); }
static void ev_bid(const Deal *d,int k,int *bids,double *V){
    if(k==NP){
#if R==1
        int kk[NP]; outcome(d,NULL,kk); for(int p=0;p<NP;p++) V[p]=wiz_score(bids[p],kk[p]);
#else
        int c[NP]; wiz_trick t; wiz_trick_init(&t); ev_play(d,bids,0,c,t,V);
#endif
        return; }
    for(int p=0;p<NP;p++) V[p]=0;
    double pr[4]; get_probs(k,bidkey(d,bids,k),pr);
    for(int b=0;b<NB1;b++){ if(pr[b]==0) continue; bids[k]=b; double V2[NP]; ev_bid(d,k+1,bids,V2); for(int q=0;q<NP;q++) V[q]+=pr[b]*V2[q]; }
    bids[k]=-1;
}
static void walk_bid(const Deal *d,int k,int *bids,double w,int i,int pass){
    if(k==NP){
#if R==2
        if(pass==2){ int c[NP]; wiz_trick t; wiz_trick_init(&t); walk_play(d,bids,0,c,t,w,i); }
#endif
        return; }
    if(k==i){
        if(pass==1){ long idx=lookup(i,bidkey(d,bids,k));
            for(int b=0;b<NB1;b++){ bids[k]=b; double V2[NP]; ev_bid(d,k+1,bids,V2); g_Q[idx*4+b]+=w*V2[i]; g_Qset[idx]|=(unsigned char)(1<<b); }
            bids[k]=-1; return; }
        for(int b=0;b<NB1;b++){ bids[k]=b; walk_bid(d,k+1,bids,w,i,pass); } bids[k]=-1; return; }
    double pr[4]; get_probs(k,bidkey(d,bids,k),pr);
    for(int b=0;b<NB1;b++){ if(pr[b]==0) continue; bids[k]=b; walk_bid(d,k+1,bids,w*pr[b],i,pass); }
    bids[k]=-1;
}
static uint64_t namekey(const Deal *d){ return mkkey(1,NP-1,TW,-1,d->ht[NP-1][0],d->ht[NP-1][1],-1,-1,-1,-1,-1); }
static void ev_root(Deal *d,double *V){
    int bids[NP]={-1,-1,-1};
    if(wiz_is_wizard(d->u)){ for(int p=0;p<NP;p++) V[p]=0; double pr[4]; get_probs(NP-1,namekey(d),pr);
        for(int s=0;s<WIZ_NS;s++){ if(pr[s]==0) continue; d->trump=s; d->ktrump=s; double V2[NP]; ev_bid(d,0,bids,V2); for(int q=0;q<NP;q++) V[q]+=pr[s]*V2[q]; } }
    else ev_bid(d,0,bids,V);
}
static void walk_root(Deal *d,double w,int i,int pass){
    int bids[NP]={-1,-1,-1};
    if(wiz_is_wizard(d->u)){
        if(i==NP-1){
            if(pass==0){ long idx=lookup(i,namekey(d));
                for(int s=0;s<WIZ_NS;s++){ d->trump=s; d->ktrump=s; double V2[NP]; ev_bid(d,0,bids,V2); g_Q[idx*4+s]+=w*V2[i]; g_Qset[idx]|=(unsigned char)(1<<s); } }
            else for(int s=0;s<WIZ_NS;s++){ d->trump=s; d->ktrump=s; walk_bid(d,0,bids,w,i,pass); } }
        else { if(pass==0) return; double pr[4]; get_probs(NP-1,namekey(d),pr);
            for(int s=0;s<WIZ_NS;s++){ if(pr[s]==0) continue; d->trump=s; d->ktrump=s; walk_bid(d,0,bids,w*pr[s],i,pass); } } }
    else if(pass>0) walk_bid(d,0,bids,w,i,pass);
}

/* mode 0: accumulate EV of all seats; mode 1: walk for BR pass */
static long for_all_deals(int mode,int i,int pass,double *EV){
    long nd=0; Deal d; int cards[NP*R];
    for(int u=0;u<NC;u++){
        if(g_only_u>=0 && u!=g_only_u) continue;
        d.u=u; d.sw=0; d.trump=WIZ_NOTRUMP; d.ktrump=WIZ_NOTRUMP;
        if(u<NSU){ d.sw=wiz_suit(u); d.trump=wiz_suit(u); d.ktrump=0; }
        d.ut=rlt(&d,u);
        /* enumerate hands: seat p gets cards[p*R .. p*R+R-1], increasing within a hand */
        int idx[NP*R]; int pos=0; idx[0]=-1; uint32_t used=1u<<u;
        while(pos>=0){
            int start=idx[pos]+1; if(pos%R==0 && idx[pos]<0) start=0; int found=-1;
            for(int c=start;c<NC;c++) if(!((used>>c)&1)){ found=c; break; }
            if(found<0){ pos--; if(pos>=0) used&=~(1u<<idx[pos]); continue; }
            idx[pos]=found; used|=1u<<found; cards[pos]=found;
            if(pos==NP*R-1){
                for(int p=0;p<NP;p++){ d.hm[p]=0; for(int j=0;j<R;j++){ d.hand[p][j]=cards[p*R+j]; d.hm[p]|=1u<<cards[p*R+j]; }
#if R==1
                    d.hand[p][1]=-1; d.ht[p][0]=rlt(&d,d.hand[p][0]); d.ht[p][1]=-1;
#else
                    int ta=rlt(&d,d.hand[p][0]), tb=rlt(&d,d.hand[p][1]); d.ht[p][0]=ta<tb?ta:tb; d.ht[p][1]=ta<tb?tb:ta;
#endif
                }
                if(mode==0){ double V[NP]; ev_root(&d,V); for(int p=0;p<NP;p++) EV[p]+=V[p]; }
                else walk_root(&d,1.0,i,pass);
                nd++; used&=~(1u<<found);
            } else { pos++; idx[pos]=(pos%R==0)?-1:idx[pos-1]; }
        }
    }
    return nd;
}

int main(int argc,char **argv){
    if(argc<2){ fprintf(stderr,"usage: %s strat.csv [s1.csv s2.csv] [--noBR]\n",argv[0]); return 1; }
    int nf=0, nobr=0; const char *fn[NP];
    for(int a=1;a<argc;a++){ if(!strcmp(argv[a],"--noBR")) nobr=1; else if(!strcmp(argv[a],"--upcard") && a+1<argc) g_only_u=atoi(argv[++a]); else if(nf<NP) fn[nf++]=argv[a]; }
    for(int p=0;p<NP;p++){ if(p<nf){ int dupf=-1; for(int q=0;q<p;q++) if(!strcmp(fn[q],fn[p])) dupf=q; maps[p]=dupf>=0?maps[dupf]:load_map(fn[p]); } else maps[p]=maps[0]; }
    clock_t t0=clock(); double EV[NP]={0,0,0}; long nd=for_all_deals(0,-1,-1,EV);
    printf("{\"upcard\":%d,\"deals\":%ld,\"infosets_in_file\":%ld,\"value\":[%.8f,%.8f,%.8f]",g_only_u,nd,maps[0]->n,EV[0]/nd,EV[1]/nd,EV[2]/nd);
    if(!nobr){ double br[NP], nc=0;
        for(int i=0;i<NP;i++){ Map *m=maps[i]; g_Q=calloc(m->cap*4,sizeof(double)); g_BRa=malloc(m->cap*sizeof(int)); g_Qset=calloc(m->cap,1);
            for(uint64_t j=0;j<m->cap;j++) g_BRa[j]=-1;
            g_br=i;
            for(int pass=(R==2?2:1);pass>=0;pass--){ if(pass==0 && (i!=NP-1 || WIZ_NW==0)) continue;
                for_all_deals(1,i,pass,NULL);
                for(uint64_t j=0;j<m->cap;j++) if(m->key[j] && g_Qset[j] && g_BRa[j]<0){ int best=-1; for(int a=0;a<4;a++) if((g_Qset[j]>>a)&1){ if(best<0||g_Q[j*4+a]>g_Q[j*4+best]) best=a; } g_BRa[j]=best; } }
            double V[NP]={0,0,0}; for_all_deals(0,-1,-1,V); br[i]=V[i]/nd; nc+=br[i]-EV[i]/nd;
            g_br=-1; free(g_Q); free(g_BRa); free(g_Qset); }
        printf(",\"br_value\":[%.8f,%.8f,%.8f],\"nashconv\":%.8f",br[0],br[1],br[2],nc); }
    printf(",\"cpu_sec\":%.1f}\n",(double)(clock()-t0)/CLOCKS_PER_SEC);
    return 0;
}
