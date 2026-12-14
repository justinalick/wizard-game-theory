/* h1.h -- H1 "calibrated heuristic" player: table-driven bidding and target-seeking play.
 * All tables are estimated from H1 self-play (mode `calib` in main.c) and iterated.
 */
#ifndef H1_H
#define H1_H
#include "engine.h"

#define NCLASS 41            /* 0 Wizard, 1 Jester, 2..14 trump 2..A, 15..27 side suit 2..A, 28..40 no-trump round 2..A */
#define NLENB 5              /* own length of the card's suit: 1, 2, 3, 4-5, 6+ (0 for Wizard/Jester) */
#define NDB 7                /* earlier bids minus par, rounded and clamped to -3..+3 */
#define NRB 6                /* cards in hand: 1, 2, 3, 4-5, 6-8, 9+ */
#define NLB 8                /* expected number of live higher cards of the same suit */
#define NAUX 4
#define NTYPE 4              /* 0 Wizard, 1 trump, 2 side suit (trump exists), 3 suit card in a no-trump round */
#define NWZ 4                /* expected number of live Wizards held by the others: 0, <=0.6, <=1.6, more */
#define NKEY (NTYPE*NLB*NAUX*NWZ)
#ifndef WZMODE
#define WZMODE 1
#endif
enum { RULE_EV=0, RULE_MEAN=1, RULE_MEDIAN=2, RULE_MODE=3 };

typedef struct {
    int n;
    float bidp[MAXR+1][MAXN][NCLASS][NLENB];  /* P(card wins the trick it is played in | r, seat, class, length) */
    float dshift[MAXR+1][MAXN][NDB];          /* shift of expected tricks given the earlier bids */
    float sig[2][NRB][NKEY];                  /* play-time strength: [0] card not among the `need` strongest, [1] among them */
    float omega[2][2][4];                     /* P(a later player who can beat the current winner does so) [needs tricks][plays last][cards in hand 1,2,3-4,5+] */
} Tables;

typedef struct {
    double b_tot[MAXR+1][MAXN][NCLASS][NLENB], b_win[MAXR+1][MAXN][NCLASS][NLENB];
    double d_sum[MAXR+1][MAXN][NDB], d_cnt[MAXR+1][MAXN][NDB];
    double s_tot[2][NRB][NKEY], s_win[2][NRB][NKEY];
    double o_can[2][2][4], o_did[2][2][4];
} CalAcc;

typedef struct {
    int bcell[NCARD];
    int ns[NCARD];
    int scell[NCARD][MAXR+1];
} Recorder;

#define NSET 4                                   /* table sets: set k (1-based) for n players is TB[(k-1)*(MAXN+1)+n] */
static Tables TB[NSET*(MAXN+1)];
#define NLF 72                                   /* fine grid of the threat measure: step 1/8 */
static float SIGF[NSET*(MAXN+1)][2][NRB][NTYPE*NAUX*NWZ][NLF];   /* play tables interpolated between bucket centres */
static float ZT[MAXR+1][NCARD+1][21];   /* ZT[h][N][k] = P(a hand of h cards drawn from N unseen cards holds none of k given cards) */

static void init_ztable(void){
    for (int h=0;h<=MAXR;h++) for (int N=0;N<=NCARD;N++){
        double v=1.0;
        for (int k=0;k<=20;k++){
            ZT[h][N][k]=(float)v;
            double num=(double)(N-h-k), den=(double)(N-k);
            v = (num>0 && den>0) ? v*num/den : 0.0;
        }
    }
}
static inline int lenb_of(int L){ return L<=1?0:L==2?1:L==3?2:L<=5?3:4; }
static inline int hsb_of(int h){ return h<=1?0:h==2?1:h<=4?2:3; }
static inline int wz_b(float e){ return e<=0.f?0:e<=0.6f?1:e<=1.6f?2:3; }
static inline int rb_of(int R){ return R<=1?0:R==2?1:R==3?2:R<=5?3:R<=8?4:5; }
static inline int lam_b(float lam){ return lam<=0.f?0:lam<=0.5f?1:lam<=1.f?2:lam<=1.75f?3:lam<=2.75f?4:lam<=4.f?5:lam<=6.5f?6:7; }
/* piecewise-linear interpolation of the strength tables between the centres of the threat buckets */
static const float LAMC[NLB]={0.f,0.25f,0.75f,1.375f,2.25f,3.375f,5.25f,8.5f};
static inline void lam_interp(float lam,int *i0,float *t){
    if (lam>=LAMC[NLB-1]){ *i0=NLB-2; *t=1.f; return; }
    int i=0; while (lam>LAMC[i+1]) i++;
    *i0=i; *t=(lam-LAMC[i])/(LAMC[i+1]-LAMC[i]);
}
static void tables_finalize(const Tables *T){
    for (int ro=0;ro<2;ro++) for (int rb=0;rb<NRB;rb++) for (int ty=0;ty<NTYPE;ty++) for (int a=0;a<NAUX;a++) for (int z=0;z<NWZ;z++) for (int g=0;g<NLF;g++){
        int i0; float t; lam_interp(ty==0?0.f:(float)g/8.f,&i0,&t);
        const float *S=T->sig[ro][rb]; int k0=((ty*NLB+i0)*NAUX+a)*NWZ+z, k1=k0+NAUX*NWZ;
        SIGF[T-TB][ro][rb][(ty*NAUX+a)*NWZ+z][g]=S[k0]+t*(S[k1]-S[k0]);
    }
}
static inline int card_class(int c,int trump){
    if (c>=56) return 1; if (c>=52) return 0;
    if (trump<0) return 28+CRANK[c];
    return CSUIT[c]==trump ? 2+CRANK[c] : 15+CRANK[c];
}

/* ---------- priors used only to start the calibration ---------- */
static void tables_prior(Tables *T,int n){
    static const float LC[NLB]={0.f,0.3f,0.75f,1.4f,2.2f,3.3f,5.f,9.f};
    memset(T,0,sizeof *T); T->n=n;
    for (int r=0;r<=MAXR;r++) for (int s=0;s<MAXN;s++) for (int cl=0;cl<NCLASS;cl++) for (int lb=0;lb<NLENB;lb++){
        float v;
        if (cl==0) v=0.92f; else if (cl==1) v=0.01f;
        else if (cl<15) v=0.30f+0.05f*(cl-2);
        else if (cl<28){ int k=cl-15; v=k==12?0.45f:k==11?0.25f:k==10?0.12f:k==9?0.06f:0.02f; }
        else { int k=cl-28; v=k==12?0.60f:k==11?0.40f:k==10?0.25f:k==9?0.15f:k==8?0.10f:0.04f; }
        T->bidp[r][s][cl][lb]=v;
    }
    for (int rb=0;rb<NRB;rb++) for (int ty=0;ty<NTYPE;ty++) for (int lb=0;lb<NLB;lb++) for (int a=0;a<NAUX;a++) for (int z=0;z<NWZ;z++){
        float w,l,wzf=1.f-0.08f*z;
        if (ty==0){ w=0.99f-0.02f*z; l=0.88f; }
        else if (ty==1){ w=0.95f*expf(-0.30f*LC[lb])*wzf+(a?0.05f:0.f); if (w>0.97f) w=0.97f; l=0.6f*w; }
        else if (ty==2){ w=0.85f*expf(-0.70f*LC[lb])*(1.f-0.15f*a)*wzf; l=0.4f*w; }
        else { w=0.90f*expf(-0.60f*LC[lb])*wzf*(1.f+0.05f*a); if (w>0.95f) w=0.95f; l=0.5f*w; }
        int k=((ty*NLB+lb)*NAUX+a)*NWZ+z; T->sig[1][rb][k]=w; T->sig[0][rb][k]=l;
    }
    for (int b=0;b<2;b++) for (int h=0;h<4;h++){ T->omega[1][b][h]=h==0?1.f:0.85f; T->omega[0][b][h]=h==0?1.f:h==1?0.5f:0.2f; }
}
static int tables_save(const Tables *T,const char *fn){
    FILE *f=fopen(fn,"wb"); if (!f) return -1;
    fwrite("WIZTBL04",1,8,f); fwrite(T,sizeof *T,1,f); fclose(f); return 0;
}
static int tables_load(Tables *T,const char *fn){
    FILE *f=fopen(fn,"rb"); if (!f) return -1; char m[8];
    int ok = fread(m,1,8,f)==8 && !memcmp(m,"WIZTBL04",8) && fread(T,sizeof *T,1,f)==1;
    fclose(f); return ok?0:-1;
}

/* ---------- bidding ---------- */
static inline int dbucket(const Pub *p,int seat){
    int S=0; for (int j=0;j<seat;j++) S+=p->bid[j];
    double x=S-(double)p->r*seat/p->n; int b=(int)floor(x+0.5);
    if (b<-3) b=-3; if (b>3) b=3; return b+3;
}
/* per-card win probabilities from the bid table; returns their sum; cells (optional) receives table indices */
static double h1_card_probs(const Tables *T,const Pub *p,int seat,wiz_set hand,float *pr,int *cells){
    int r=p->r, trump=p->trump, len[4], i=0; double m=0;
    for (int s=0;s<4;s++) len[s]=popc(hand&SUITMASK(s));
    for (wiz_set h=hand;h;h&=h-1){
        int c=lowbit(h), cl=card_class(c,trump), lb=c>=52?0:lenb_of(len[CSUIT[c]]);
        pr[i]=T->bidp[r][seat][cl][lb]; m+=pr[i];
        if (cells) cells[i]=((r*MAXN+seat)*NCLASS+cl)*NLENB+lb;
        i++;
    }
    return m;
}
/* trick distribution pk[0..r] used for bidding: Poisson-binomial of the card probabilities, the mean
 * shifted for the bids already made (seat>0).  *m0 = unshifted mean, *m1 = shifted mean. */
static void h1_trick_dist(const Tables *T,const Pub *p,int seat,wiz_set hand,double *pk,double *m0,double *m1){
    float pr[MAXR]; int r=p->r;
    double m=h1_card_probs(T,p,seat,hand,pr,NULL), m2=m;
    if (seat>0) m2+=T->dshift[r][seat][dbucket(p,seat)];
    if (m2<0.25*m) m2=0.25*m;
    if (m2>r) m2=r;
    double sc=m>1e-9?m2/m:1.0;
    pk[0]=1.0;
    for (int i=0;i<r;i++){
        double q=pr[i]*sc; if (q>0.995) q=0.995;
        pk[i+1]=pk[i]*q;
        for (int k=i;k>=1;k--) pk[k]=pk[k]*(1.0-q)+pk[k-1]*q;
        pk[0]*=1.0-q;
    }
    if (m0) *m0=m;
    if (m1) *m1=m2;
}
/* expected score of bid b under an exogenous trick distribution pk */
static inline double ev_of_bid(const double *pk,int r,int b){
    double ad=0; for (int k=0;k<=r;k++){ double d=k-b; ad+=(d<0?-d:d)*pk[k]; }
    return (20.0+10.0*b)*pk[b]-10.0*ad;
}
static int bid_from_dist(const double *pk,int r,int rule,int forbid){
    double mean=0,cdf=0; int med=-1;
    for (int k=0;k<=r;k++){ mean+=k*pk[k]; cdf+=pk[k]; if (med<0 && cdf>=0.5) med=k; }
    if (med<0) med=r;
    int best=-1; double bv=-1e300;
    for (int b=0;b<=r;b++){
        if (b==forbid) continue;
        double v;
        if (rule==RULE_EV) v=ev_of_bid(pk,r,b);
        else if (rule==RULE_MEAN) v=-fabs(b-mean);          /* integer nearest to the mean */
        else if (rule==RULE_MEDIAN) v=-fabs((double)(b-med));
        else v=pk[b];                                         /* mode */
        if (v>bv+1e-12){ bv=v; best=b; }
    }
    return best;
}
static inline int h1_bid(const Tables *T,const Pub *p,int seat,wiz_set hand,int rule){
    double pk[MAXR+2]; h1_trick_dist(T,p,seat,hand,pk,NULL,NULL);
    return bid_from_dist(pk,p->r,rule,forbid_of(p,seat));
}

/* ---------- play ---------- */
/* probability that card c, played now, ends up winning the trick in progress */
static inline float q_now(const Tables *T,const Pub *p,int c,wiz_set U,int N,int w,const int *ux){
    if (p->thaswiz) return 0.f;
    if (c>=56) return 0.f;
    if (c>=52) return 1.f;
    const int n=p->n, tn=p->tk.n, trump=p->trump, sc=CSUIT[c], led=p->tk.led;
    if (tn>0 && led>=0){
        int wc=p->twcard, ws=CSUIT[wc];
        if (sc==trump){ if (ws==trump && CRANK[wc]>CRANK[c]) return 0.f; }
        else if (sc!=led || ws==trump || CRANK[wc]>CRANK[c]) return 0.f;
    }
    if (tn==n-1) return 1.f;
    const int ledp=led>=0?led:sc;
    const int b=popc(U&HIMASK[c]);
    const int tau=trump>=0?ux[trump]:0;
    float q=1.f;
    for (int t=tn+1;t<n;t++){
        int j=p->leader+t; if (j>=n) j-=n;
        const float *z=ZT[p->hs[j]][N];
        const int vm=p->voidm[j];
        float pW=1.f-z[w], pB;
        if (sc==trump){
            if (vm>>trump&1) pB=0.f;
            else if (ledp==trump) pB=1.f-z[b];
            else { float v=(vm>>ledp&1)?1.f:z[ux[ledp]]; pB=v*(1.f-z[b]); }
        } else {
            float pH,v;
            if (vm>>sc&1){ pH=0.f; v=1.f; } else { pH=1.f-z[b]; v=z[ux[sc]]; }
            float pT=(trump>=0 && !(vm>>trump&1))?1.f-z[tau]:0.f;
            pB=pH+v*pT; if (pB>1.f) pB=1.f;
        }
        float beat=1.f-(1.f-pW)*(1.f-pB);
        q*=1.f-T->omega[p->bid[j]>p->won[j]][t==n-1][hsb_of(p->hs[j])]*beat;
    }
    return q;
}
/* ---- evaluation of the hand that remains after a play (independent-card model) ----
 * The remaining cards are ordered by strength; if k more tricks are needed the k strongest are "needed"
 * (win with probability sw) and the others "spare" (win with probability sl).  B[t] is the distribution of
 * the number of winners among ALL nc cards when the top (need-1+t) cards are needed; removing the played
 * card by deconvolution gives the distribution for the remaining hand. */
typedef struct {
    int nc, need; double hitval, EW, EL;
    const float *sw, *sl; const int *ord, *pos;
    double B[3][MAXR+2], mu[3]; int have[3];
} H1Eval;
static inline void pb_swap(const double *P,int nc,double po,double pn,double *out){   /* replace one factor po by pn */
    double Q[MAXR+1]; const int m=nc-1;
    if (po<0.5){ double inv=1.0/(1.0-po); Q[0]=P[0]*inv; for (int y=1;y<=m;y++) Q[y]=(P[y]-po*Q[y-1])*inv; }
    else { double inv=1.0/po; Q[m]=P[m+1]*inv; for (int y=m;y>=1;y--) Q[y-1]=(P[y]-(1.0-po)*Q[y])*inv; }
    out[0]=Q[0]*(1.0-pn); for (int y=1;y<=m;y++) out[y]=Q[y]*(1.0-pn)+Q[y-1]*pn; out[nc]=Q[m]*pn;
}
static void h1_base(H1Eval *e,int t){
    if (e->have[t]) return;
    const int nc=e->nc, j=e->need-1+t;
    if (t>0 && e->have[t-1]){ int c=e->ord[j-1]; pb_swap(e->B[t-1],nc,e->sl[c],e->sw[c],e->B[t]); e->mu[t]=e->mu[t-1]-e->sl[c]+e->sw[c]; }
    else if (t<2 && e->have[t+1]){ int c=e->ord[j]; pb_swap(e->B[t+1],nc,e->sw[c],e->sl[c],e->B[t]); e->mu[t]=e->mu[t+1]-e->sw[c]+e->sl[c]; }
    else {
        double X[2][MAXR+3], mu=0; double *restrict cur=X[0], *restrict nxt=X[1]; cur[0]=1.0;
        for (int i=0;i<nc;i++){                 /* two buffers: the inner loop has no dependency and vectorizes */
            const double q=(i<j)?e->sw[e->ord[i]]:e->sl[e->ord[i]], q1=1.0-q; mu+=q;
            nxt[0]=cur[0]*q1; cur[i+1]=0.0;
            for (int y=1;y<=i+1;y++) nxt[y]=cur[y]*q1+cur[y-1]*q;
            double *tmp=cur; cur=nxt; nxt=tmp;
        }
        memcpy(e->B[t],cur,sizeof(double)*(size_t)(nc+1));
        e->mu[t]=mu;
    }
    e->have[t]=1;
}
/* expected round score if `k` more tricks are needed and the cards other than index i remain */
static inline double h1_G(H1Eval *e,int k,int i){
    const int nc=e->nc;
    if (k<0) return -10.0*((double)(-k)+e->EL-e->sl[i]);
    if (k>nc-1) return -10.0*((double)k-(e->EW-e->sw[i]));
    int t; double pr;
    if (e->pos[i]<k){ t=k+2-e->need; pr=e->sw[i]; } else { t=k+1-e->need; pr=e->sl[i]; }
    h1_base(e,t);
    const double *P=e->B[t]; const double mu=e->mu[t]-pr; const int m=nc-1;
    double hit, ad;
    if (pr<0.5){
        double inv=1.0/(1.0-pr), q=P[0]*inv, low=0;        /* q = Q[y], forward recursion up to y = k */
        for (int y=0;y<k;y++){ low+=(double)(k-y)*q; q=(P[y+1]-pr*q)*inv; }
        hit=q; ad=(mu-k)+2.0*low;
    } else {
        double inv=1.0/pr, q=P[m+1]*inv, up=0;              /* q = Q[y], backward recursion down to y = k */
        for (int y=m;y>k;y--){ up+=(double)(y-k)*q; q=(P[y]-(1.0-pr)*q)*inv; }
        hit=q; ad=(k-mu)+2.0*up;
    }
    return e->hitval*hit-10.0*ad;
}

/* forced>=0: do not choose; record as if card `forced` had been chosen (replay of logged play) */
static int h1_play_x(const Tables *T,const Pub *p,int seat,wiz_set hand,Recorder *rec,CalAcc *acc,int forced){
    const wiz_set legal=wiz_legal(hand,p->tk.led);
    const int single=!(legal&(legal-1));
    if (single && !rec) return lowbit(legal);
    const int n=p->n, trump=p->trump, R=p->hs[seat];
    const wiz_set U=ALLMASK & ~(p->gone|hand);
    const int N=popc(U);
    int M=-R; for (int j=0;j<n;j++) M+=p->hs[j];
    const float frac=N>0?(float)M/(float)N:0.f;
    const int w=popc(U&WIZMASK);
    int ux[4]; for (int s=0;s<4;s++) ux[s]=popc(U&SUITMASK(s));
    const int tau=trump>=0?ux[trump]:0;
    const int need=p->bid[seat]-p->won[seat];
    int ruffvoid=0;
    if (trump>=0) for (int s=0;s<4;s++) if (s!=trump && !(hand&SUITMASK(s)) && ux[s]>0) ruffvoid=1;
    const int rbu=rb_of(R>1?R-1:1), wzb=wz_b((float)w*frac);
    const float (*SW)[NLF]=SIGF[T-TB][1][rbu], (*SL)[NLF]=SIGF[T-TB][0][rbu];
    int cd[MAXR],key[MAXR],ord[MAXR],pos[MAXR],nc=0; float sw[MAXR],sl[MAXR];
    for (wiz_set h=hand;h;h&=h-1){
        int c=lowbit(h); cd[nc]=c;
        if (c>=56){ key[nc]=-1; sw[nc]=sl[nc]=0.002f; }
        else {
            int type,aux=0,wzc=wzb; float lam=0.f;
            if (c>=52) type=0;
            else {
                const int s=CSUIT[c]; const int hi=popc(U&HIMASK[c]);
                if (trump<0){ int g=popc(hand&HIMASK[c]); type=3; aux=g>3?3:g; }       /* own higher cards of the suit */
                else if (s==trump){ type=1; aux=ruffvoid; }
                else { type=2; if (tau==0) aux=0; else { float e=(float)ux[s]*frac/(float)(n-1); aux=e>=2.f?1:e>=0.75f?2:3; } }
                if (WZMODE==2 || (WZMODE==1 && type!=3)){ lam=(float)(hi+w)*frac; wzc=0; } else lam=(float)hi*frac;
            }
            int gi=(int)(lam*8.f+0.5f); if (gi>NLF-1) gi=NLF-1;
            const int row=(type*NAUX+aux)*NWZ+wzc;
            key[nc]=rec?((type*NLB+lam_b(lam))*NAUX+aux)*NWZ+wzc:0;    /* bucket used when recording for calibration */
            sw[nc]=SW[row][gi]; sl[nc]=SL[row][gi];
        }
        nc++;
    }
    for (int i=0;i<nc;i++){ int j=i; while (j>0 && sw[ord[j-1]]<sw[i]){ ord[j]=ord[j-1]; j--; } ord[j]=i; }
    for (int i=0;i<nc;i++) pos[ord[i]]=i;
    if (rec){
        int rbr=rb_of(R);
        for (int i=0;i<nc;i++) if (key[i]>=0){ int c=cd[i]; rec->scell[c][rec->ns[c]++]=((pos[i]<need)*NRB+rbr)*NKEY+key[i]; }
    }
    int choice;
    if (single) choice=lowbit(legal);
    else if (forced>=0) choice=forced;
    else {
        H1Eval e; e.nc=nc; e.need=need; e.hitval=20.0+10.0*p->bid[seat]; e.sw=sw; e.sl=sl; e.ord=ord; e.pos=pos;
        e.have[0]=e.have[1]=e.have[2]=0; e.EW=0; e.EL=0;
        for (int i=0;i<nc;i++){ e.EW+=sw[i]; e.EL+=sl[i]; }
        const wiz_set inert=hand|(p->gone&~p->tmask);
        double best=-1e300; int bi=-1, prev=-1;
        for (int i=0;i<nc;i++){
            const int c=cd[i];
            if (!(legal>>c&1)) continue;
            if (c<52){      /* skip a card that is equivalent to the legal card just below it */
                if (prev>=0 && CSUIT[prev]==CSUIT[c] && !(((BIT(c)-1)&~(BIT(prev+1)-1))&~inert)){ prev=c; continue; }
                prev=c;
            } else if (i>0 && cd[i-1]>=52 && (cd[i-1]>=56)==(c>=56) && (legal>>cd[i-1]&1)) continue;   /* second Wizard / Jester */
            float q=q_now(T,p,c,U,N,w,ux);
            double v=0;
            if (q<1.f) v+=(1.0-q)*h1_G(&e,need,i);
            if (q>0.f) v+=q*h1_G(&e,need-1,i);
            if (bi<0 || v>best+1e-9){ best=v; bi=i; }
            else if (v>best-1e-9 && sw[i]<sw[bi]) bi=i;     /* tie: the cheaper card */
        }
        choice=cd[bi];
    }
    if (rec && p->tk.n>0 && !p->thaswiz){
        int can=0; for (wiz_set l=legal;l;l&=l-1) if (beats_now(p,lowbit(l))){ can=1; break; }
        if (can){ int a=need>0, b=(p->tk.n==n-1), h=hsb_of(R); acc->o_can[a][b][h]+=1; acc->o_did[a][b][h]+=beats_now(p,choice); }
    }
    return choice;
}

static inline int h1_play(const Tables *T,const Pub *p,int seat,wiz_set hand,Recorder *rec,CalAcc *acc){
    return h1_play_x(T,p,seat,hand,rec,acc,-1);
}

/* ---------- calibration update: tables <- smoothed self-play frequencies ---------- */
static double cal_update(Tables *T,const CalAcc *A,int n,double damp){   /* damp<1: move only part of the way */
    double chg=0,wt=0; int Rmax=NCARD/n;
    for (int r=1;r<=Rmax;r++) for (int cl=0;cl<NCLASS;cl++){
        double pt=0,pw=0;
        for (int s=0;s<n;s++) for (int lb=0;lb<NLENB;lb++){ pt+=A->b_tot[r][s][cl][lb]; pw+=A->b_win[r][s][cl][lb]; }
        for (int s=0;s<n;s++) for (int lb=0;lb<NLENB;lb++){
            double old=T->bidp[r][s][cl][lb], par=pt>=50?pw/pt:old;
            double tot=A->b_tot[r][s][cl][lb], win=A->b_win[r][s][cl][lb];
            double nv=(win+25.0*par)/(tot+25.0); nv=old+damp*(nv-old);
            chg+=tot*fabs(nv-old); wt+=tot; T->bidp[r][s][cl][lb]=(float)nv;
        }
    }
    for (int r=1;r<=Rmax;r++) for (int s=1;s<n;s++) for (int b=0;b<NDB;b++)
        T->dshift[r][s][b]=(float)(T->dshift[r][s][b]+damp*(A->d_sum[r][s][b]/(A->d_cnt[r][s][b]+50.0)-T->dshift[r][s][b]));
    /* play tables: shrink each cell slightly towards its previous value, then make every row non-increasing
     * in the threat bucket by weighted pool-adjacent-violators (also fills empty cells from their neighbours) */
    for (int ro=0;ro<2;ro++) for (int rb=0;rb<NRB;rb++) for (int ty=0;ty<NTYPE;ty++) for (int a=0;a<NAUX;a++) for (int z=0;z<NWZ;z++){
        double v[NLB],wgt[NLB],oldv[NLB]; int blk[NLB+1],nb=0;
        for (int lb=0;lb<NLB;lb++){
            int k=((ty*NLB+lb)*NAUX+a)*NWZ+z; double old=T->sig[ro][rb][k]; oldv[lb]=old;
            v[lb]=(A->s_win[ro][rb][k]+5.0*old)/(A->s_tot[ro][rb][k]+5.0); wgt[lb]=A->s_tot[ro][rb][k]+0.5;
        }
        if (ty!=0){
            double bv[NLB],bw[NLB];
            for (int lb=0;lb<NLB;lb++){
                bv[nb]=v[lb]; bw[nb]=wgt[lb]; blk[nb]=lb; nb++;
                while (nb>1 && bv[nb-1]>bv[nb-2]){ bv[nb-2]=(bv[nb-2]*bw[nb-2]+bv[nb-1]*bw[nb-1])/(bw[nb-2]+bw[nb-1]); bw[nb-2]+=bw[nb-1]; nb--; }
            }
            blk[nb]=NLB;
            for (int i=0;i<nb;i++) for (int lb=blk[i];lb<blk[i+1];lb++) v[lb]=bv[i];
        }
        for (int lb=0;lb<NLB;lb++){
            double nv=oldv[lb]+damp*(v[lb]-oldv[lb]); if (nv<0.002) nv=0.002; if (nv>0.995) nv=0.995;
            T->sig[ro][rb][((ty*NLB+lb)*NAUX+a)*NWZ+z]=(float)nv;
        }
    }
    for (int a=0;a<2;a++) for (int b=0;b<2;b++) for (int h=0;h<4;h++)
        T->omega[a][b][h]=(float)(T->omega[a][b][h]+damp*((A->o_did[a][b][h]+5.0*T->omega[a][b][h])/(A->o_can[a][b][h]+5.0)-T->omega[a][b][h]));
    return wt>0?chg/wt:0;
}
#endif
