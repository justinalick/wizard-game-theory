/* players.h -- RAND, H0, human rule (HUM), hook bidder, player specification and dispatch. */
#ifndef PLAYERS_H
#define PLAYERS_H
#include "mc.h"
#include "hook.h"

enum { BID_RAND, BID_H0, BID_H1, BID_MC, BID_HUM, BID_HOOK };
enum { PLAY_RAND, PLAY_H0, PLAY_H1, PLAY_MC };
typedef struct { int bidder, rule, player; MCParams mc; char name[48]; } PCfg;

/* ---------- H0 "naive counter" ---------- */
static int h0_bid(const Pub *p,int seat,wiz_set hand){
    int b=popc(hand&WIZMASK);
    for (int s=0;s<4;s++){
        if (hand>>(s*13+12)&1) b++;                               /* every Ace (trump or side suit) */
        if (s==p->trump && (hand>>(s*13+11)&1)) b++;              /* trump King */
    }
    if (b>p->r) b=p->r;
    if (b==forbid_of(p,seat)) b=b>0?b-1:b+1;
    return b;
}
static inline int h0_val(int c,int trump){ return c>=56?0:c>=52?40:(CSUIT[c]==trump?20:1)+CRANK[c]; }
static int h0_play(const Pub *p,int seat,wiz_set hand){
    const wiz_set legal=wiz_legal(hand,p->tk.led);
    int lo=-1,hi=-1,lv=99,hv=-1;
    for (wiz_set l=legal;l;l&=l-1){ int c=lowbit(l), v=h0_val(c,p->trump); if (v<lv){ lv=v; lo=c; } if (v>hv){ hv=v; hi=c; } }
    if (p->bid[seat]-p->won[seat]>0 && beats_now(p,hi)) return hi;   /* short of the bid: strongest card if it wins now */
    return lo;                                                         /* otherwise the lowest card */
}

/* ---------- human-usable rule (table read from a text file) ---------- */
#define HUM_NG 19
#define HUM_NF 8
typedef struct { int loaded; double v[4][HUM_NG], f[4][HUM_NF], thr[4]; } HumRule;
static HumRule HUM;
static inline int hum_band(int r){ return r<=3?0:r<=7?1:r<=11?2:3; }
static inline int hum_group(int c,int trump){
    if (c>=56) return 1; if (c>=52) return 0;
    int k=CRANK[c];
    if (trump>=0 && CSUIT[c]==trump) return k==12?2:k==11?3:k==10?4:k==9?5:k==8?6:k>=4?7:8;   /* A K Q J 10 9-6 5-2 */
    if (trump>=0) return k==12?9:k==11?10:k==10?11:k==9?12:13;                                 /* side A K Q J 10-2 */
    return k==12?14:k==11?15:k==10?16:k==9?17:18;                                              /* no trump A K Q J 10-2 */
}
/* group counts g[0..18] and features f[0..7] of a hand at bidding time */
static void hum_features(const Pub *p,int seat,wiz_set hand,int *g,double *f){
    const int trump=p->trump;
    for (int i=0;i<HUM_NG;i++) g[i]=0;
    for (wiz_set h=hand;h;h&=h-1) g[hum_group(lowbit(h),trump)]++;
    int nt=trump>=0?popc(hand&SUITMASK(trump)):0, voids=0, singles=0, longhon=0;
    if (trump>=0) for (int s=0;s<4;s++){ if (s==trump) continue;
        int L=popc(hand&SUITMASK(s));
        if (L==0) voids++; else if (L==1) singles++;
        if (L>=4) longhon+=(int)(hand>>(s*13+12)&1)+(int)(hand>>(s*13+11)&1); }
    int S=0; for (int j=0;j<seat;j++) S+=p->bid[j];
    f[0]=seat==0; f[1]=seat==p->n-1;
    f[2]=nt>0?voids:0; f[3]=nt>0?singles:0; f[4]=longhon;
    f[5]=seat>0?S-(double)p->r*seat/p->n:0.0;
    f[6]=nt>3?nt-3:0; f[7]=(trump>=0 && nt==0);
}
static double hum_mean(const Pub *p,int seat,wiz_set hand){
    int g[HUM_NG]; double f[HUM_NF]; hum_features(p,seat,hand,g,f);
    int b=hum_band(p->r); double m=0;
    for (int i=0;i<HUM_NG;i++) m+=g[i]*HUM.v[b][i];
    for (int i=0;i<HUM_NF;i++) m+=f[i]*HUM.f[b][i];
    return m;
}
static int hum_bid(const Pub *p,int seat,wiz_set hand){
    double m=hum_mean(p,seat,hand);
    int b=(int)floor(m+HUM.thr[hum_band(p->r)]);
    if (b<0) b=0; if (b>p->r) b=p->r;
    if (b==forbid_of(p,seat)) b=(m>=b && b<p->r) || b==0 ? b+1 : b-1;
    return b;
}
static int hum_load(const char *fn){
    FILE *f=fopen(fn,"r"); if (!f) return -1;
    memset(&HUM,0,sizeof HUM); for (int b=0;b<4;b++) HUM.thr[b]=0.5;
    char kind[16]; int a,b; double x;
    while (fscanf(f,"%15s",kind)==1){
        if (kind[0]=='#'){ int ch; while ((ch=fgetc(f))!=EOF && ch!='\n'); continue; }
        if (!strcmp(kind,"thr")){ if (fscanf(f,"%d %lf",&a,&x)!=2) break; if (a>=0&&a<4) HUM.thr[a]=x; }
        else { if (fscanf(f,"%d %d %lf",&a,&b,&x)!=3) break;
            if (!strcmp(kind,"v") && a>=0&&a<4&&b>=0&&b<HUM_NG) HUM.v[a][b]=x;
            if (!strcmp(kind,"f") && a>=0&&a<4&&b>=0&&b<HUM_NF) HUM.f[a][b]=x; }
    }
    fclose(f); HUM.loaded=1; return 0;
}

/* ---------- hook bidder ---------- */
typedef struct { const Tables *T; const Pub *p; int seat; wiz_set hand; Rng *rng; int K; } HookEng;
static void hook_worlds(HookEng *e,int K){
    if (K>MAXKB) K=MAXKB; if (K<1) K=1;
    if (e->K!=K){ for (int k=0;k<K;k++) sample_world(e->p,e->seat,e->hand,e->rng,&g_worlds[k]); e->K=K; }
}
static double hook_mc_trick_dist(const WizHookCtx *ctx,int bid,int K,double *hist){
    HookEng *e=(HookEng*)ctx->opaque; hook_worlds(e,K);
    for (int k=0;k<=ctx->r;k++) hist[k]=0;
    double s=mc_eval_bid(e->T,g_worlds,e->K,e->seat,bid,hist,NULL);
    for (int k=0;k<=ctx->r;k++) hist[k]/=e->K;
    return s/e->K;
}
static void hook_mc_round_scores(const WizHookCtx *ctx,int bid,int K,int16_t *out){
    HookEng *e=(HookEng*)ctx->opaque; hook_worlds(e,K);
    mc_eval_bid(e->T,g_worlds,e->K,e->seat,bid,NULL,out);
}
static int hook_bid(const Tables *T,const Pub *p,int seat,wiz_set hand,Rng *rng){
    WizHookCtx c; HookEng e={T,p,seat,hand,rng,0};
    memset(&c,0,sizeof c);
    c.n=p->n; c.r=p->r; c.seat=seat; c.round_idx=p->round_idx; c.nrounds=p->nrounds;
    c.hand=hand; c.trump=p->trump; c.upcard=p->upcard;
    for (int j=0;j<6;j++){ c.bids[j]=(j<seat)?p->bid[j]:-1; c.scores[j]=j<p->n?p->gscore[j]:0; }
    c.forbidden=forbid_of(p,seat);
    h1_trick_dist(T,p,seat,hand,c.pk,NULL,&c.h1_mean);
    c.h1_bid=bid_from_dist(c.pk,p->r,RULE_EV,c.forbidden);
    c.mc_trick_dist=hook_mc_trick_dist; c.mc_round_scores=hook_mc_round_scores; c.opaque=&e;
    int b=wiz_hook_bid(&c);
    if (b<0 || b>p->r || b==c.forbidden) b=c.h1_bid;      /* an invalid answer falls back to H1 */
    return b;
}

/* ---------- player specification ---------- */
static int parse_player(const char *spec,PCfg *c){
    memset(c,0,sizeof *c); snprintf(c->name,sizeof c->name,"%s",spec);
    c->rule=RULE_EV; c->mc.K=20; c->mc.Kbid=80; c->mc.z=0;
    char head[48]; double a[3]={-1,-1,-1}; int na=0;
    snprintf(head,sizeof head,"%s",spec);
    char *q=strchr(head,':');
    if (q){ *q=0; q++; while (q && na<3){ a[na++]=atof(q); q=strchr(q,':'); if (q) q++; } }
    if (!strcmp(head,"RAND")){ c->bidder=BID_RAND; c->player=PLAY_RAND; }
    else if (!strcmp(head,"H0")){ c->bidder=BID_H0; c->player=PLAY_H0; }
    else if (!strcmp(head,"H1")){ c->bidder=BID_H1; c->player=PLAY_H1; }
    else if (!strcmp(head,"H1mean")){ c->bidder=BID_H1; c->rule=RULE_MEAN; c->player=PLAY_H1; }
    else if (!strcmp(head,"H1median")){ c->bidder=BID_H1; c->rule=RULE_MEDIAN; c->player=PLAY_H1; }
    else if (!strcmp(head,"H1mode")){ c->bidder=BID_H1; c->rule=RULE_MODE; c->player=PLAY_H1; }
    else if (!strcmp(head,"H0bid")){ c->bidder=BID_H0; c->player=PLAY_H1; }       /* H0 bidding, H1 card play */
    else if (!strcmp(head,"H0play")){ c->bidder=BID_H1; c->player=PLAY_H0; }      /* H1 bidding, H0 card play */
    else if (!strcmp(head,"HUM")){ c->bidder=BID_HUM; c->player=PLAY_H1; }
    else if (!strcmp(head,"MC")){ c->bidder=BID_MC; c->player=PLAY_MC;
        if (a[0]>0) c->mc.K=(int)a[0]; c->mc.Kbid=a[1]>0?(int)a[1]:4*c->mc.K; if (a[2]>0) c->mc.z=a[2]; }
    else if (!strcmp(head,"MCbid")){ c->bidder=BID_MC; c->player=PLAY_H1; if (a[0]>0) c->mc.Kbid=(int)a[0]; }
    else if (!strcmp(head,"MCplay")){ c->bidder=BID_H1; c->player=PLAY_MC; if (a[0]>0) c->mc.K=(int)a[0]; if (a[1]>0) c->mc.z=a[1]; }
    else if (!strcmp(head,"MCI")){ c->bidder=BID_MC; c->player=PLAY_MC; c->mc.pool=8;
        if (a[0]>0) c->mc.K=(int)a[0]; c->mc.Kbid=a[1]>0?(int)a[1]:4*c->mc.K; if (a[2]>0) c->mc.z=a[2]; }
    else if (!strcmp(head,"MCIbid")){ c->bidder=BID_MC; c->player=PLAY_H1; c->mc.pool=8; if (a[0]>0) c->mc.Kbid=(int)a[0]; }
    else if (!strcmp(head,"MCIplay")){ c->bidder=BID_H1; c->player=PLAY_MC; c->mc.pool=8; if (a[0]>0) c->mc.K=(int)a[0]; if (a[1]>0) c->mc.z=a[1]; }
    /* opt-in sampler fixes (see MCParams.cond in mc.h): C = both, T = named trump only, V = exact void deal only */
    else if (!strcmp(head,"MCC")){ c->bidder=BID_MC; c->player=PLAY_MC; c->mc.cond=MC_COND_TRUMP|MC_COND_EXACT;
        if (a[0]>0) c->mc.K=(int)a[0]; c->mc.Kbid=a[1]>0?(int)a[1]:4*c->mc.K; if (a[2]>0) c->mc.z=a[2]; }
    else if (!strcmp(head,"MCIC") || !strcmp(head,"MCIT") || !strcmp(head,"MCIV")){ c->bidder=BID_MC; c->player=PLAY_MC; c->mc.pool=8;
        c->mc.cond=head[3]=='C'?MC_COND_TRUMP|MC_COND_EXACT:head[3]=='T'?MC_COND_TRUMP:MC_COND_EXACT;
        if (a[0]>0) c->mc.K=(int)a[0]; c->mc.Kbid=a[1]>0?(int)a[1]:4*c->mc.K; if (a[2]>0) c->mc.z=a[2]; }
    else if (!strcmp(head,"HOOK")){ c->bidder=BID_HOOK; c->player=a[0]>0?PLAY_MC:PLAY_H1; if (a[0]>0) c->mc.K=(int)a[0]; }
    else return -1;
    return 0;
}
static int do_bid(const PCfg *c,const Pub *p,int seat,wiz_set hand,Rng *rng){
    const Tables *T=&TB[p->n];
    switch (c->bidder){
      case BID_RAND: { int f=forbid_of(p,seat), b; do b=(int)rng_below(rng,(uint32_t)(p->r+1)); while (b==f); return b; }
      case BID_H0:   return h0_bid(p,seat,hand);
      case BID_H1:   return h1_bid(T,p,seat,hand,c->rule);
      case BID_MC:   return mc_bid(&c->mc,T,p,seat,hand,rng,NULL);
      case BID_HUM:  return hum_bid(p,seat,hand);
      default:       return hook_bid(T,p,seat,hand,rng);
    }
}
static int do_play(const PCfg *c,const Pub *p,int seat,wiz_set hand,Rng *rng,Recorder *rec,CalAcc *acc){
    const Tables *T=&TB[p->n];
    switch (c->player){
      case PLAY_RAND: { wiz_set l=wiz_legal(hand,p->tk.led); int k=(int)rng_below(rng,(uint32_t)popc(l)); while (k--) l&=l-1; return lowbit(l); }
      case PLAY_H0:   return h0_play(p,seat,hand);
      case PLAY_H1:   return h1_play(T,p,seat,hand,rec,acc);
      default:        return mc_play(&c->mc,T,p,seat,hand,rng);
    }
}
#endif
