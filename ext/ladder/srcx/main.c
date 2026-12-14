/* main.c -- wizsim: full-deck Wizard simulator (see REPORT.md for the command-line reference).
 *   wizsim test                      engine / player self-tests
 *   wizsim calib   ...               calibrate the H1 tables by iterated self-play
 *   wizsim play    ...               games between configurable player types (duplicate designs, CSV output)
 *   wizsim bidcmp  ...               bids of all bidders on the same hands
 *   wizsim dump    ...               export the H1 tables as CSV
 *   wizsim speed   ...               timing
 */
#include <time.h>
#include "players.h"

static const char *g_tabledir="tables";
static double cpu_now(void){ return (double)clock()/CLOCKS_PER_SEC; }
static void ensure_tables(int n){
    if (TB[n].n==n) return;
    char fn[512]; snprintf(fn,sizeof fn,"%s/h1_n%d.tbl",g_tabledir,n);
    if (tables_load(&TB[n],fn)){ fprintf(stderr,"note: %s not found, using uncalibrated prior tables\n",fn); tables_prior(&TB[n],n); }
    tables_finalize(&TB[n]);
}
static const char *arg_s(int argc,char **argv,const char *key,const char *def){
    for (int i=2;i+1<argc;i++) if (!strcmp(argv[i],key)) return argv[i+1];
    return def;
}
/* extension: table sets 2..NSET for n players from the files given by --t2 .. --t4 */
static int load_extra_sets(int argc,char **argv,int n){
    for (int k=2;k<=NSET;k++){ char key[8]; snprintf(key,sizeof key,"--t%d",k); const char *fn=arg_s(argc,argv,key,NULL);
        if (!fn) continue; Tables *T=&TB[(k-1)*(MAXN+1)+n];
        if (tables_load(T,fn) || T->n!=n){ fprintf(stderr,"cannot load table set %d for n=%d from %s\n",k,n,fn); return 1; }
        tables_finalize(T); }
    return 0;
}
static int check_tset(const PCfg *c,int n){
    if (TB[c->tset*(MAXN+1)+n].n==n) return 0;
    fprintf(stderr,"player %s: table set %d not loaded (use --t%d FILE)\n",c->name,c->tset+1,c->tset+1); return 1;
}
static long arg_l(int argc,char **argv,const char *key,long def){ const char *v=arg_s(argc,argv,key,NULL); return v?atol(v):def; }

typedef struct { double s,ss; long n; } Acc;
static inline void acc_add(Acc *a,double x){ a->s+=x; a->ss+=x*x; a->n++; }
static inline double acc_mean(const Acc *a){ return a->n?a->s/a->n:0; }
static inline double acc_ci(const Acc *a){
    if (a->n<2) return 0; double m=a->s/a->n, v=(a->ss/a->n-m*m)*a->n/(a->n-1);
    return 1.96*sqrt((v>0?v:0)/a->n);
}

/* ---------- one round ---------- */
typedef struct { CalAcc *acc; int calib; } RoundOpt;
static void run_round(State *s,const PCfg *const *cfg,Rng **rng,const RoundOpt *opt){
    Pub *p=&s->p; const int n=p->n, r=p->r; const Tables *T=&TB[n];
    CalAcc *acc=opt?opt->acc:NULL; const int calib=opt && opt->calib;
    Recorder rec; double mpred[MAXN]; int dbk[MAXN];
    if (acc) memset(rec.ns,0,sizeof rec.ns);
    for (int seat=0;seat<n;seat++){
        if (acc){
            float pr[MAXR]; int cells[MAXR], i=0;
            mpred[seat]=h1_card_probs(T,p,seat,s->hand[seat],pr,cells); dbk[seat]=dbucket(p,seat);
            for (wiz_set h=s->hand[seat];h;h&=h-1) rec.bcell[lowbit(h)]=cells[i++];
        }
        int f=forbid_of(p,seat);
        int b=do_bid(cfg[seat],p,seat,s->hand[seat],rng[seat]);
        CHECK(b>=0 && b<=r,"bid out of range"); CHECK(b!=f,"forbidden bid");
        p->bid[seat]=(int8_t)b;
    }
    wiz_set seen=p->gone;
    while (p->tricks_done<r){
        int seat=p->turn; wiz_set hand=s->hand[seat];
        int c=do_play(cfg[seat],p,seat,hand,rng[seat],calib?&rec:NULL,acc);
        CHECK(c>=0 && c<NCARD && (wiz_legal(hand,p->tk.led)>>c&1),"illegal card");
        CHECK(!(seen>>c&1),"card played twice"); seen|=BIT(c);
        int last=(p->tk.n==n-1), lead=p->leader, tc[MAXN];
        if (last){ for (int i=0;i<n-1;i++) tc[i]=p->tk.cards[i]; tc[n-1]=c; }
        apply_card(s,c);
        if (last && acc){
            int widx=(p->leader-lead+n)%n;
            for (int i=0;i<n;i++){
                int cc=tc[i], win=(i==widx);
                ((double*)acc->b_tot)[rec.bcell[cc]]+=1; ((double*)acc->b_win)[rec.bcell[cc]]+=win;
                if (calib) for (int k=0;k<rec.ns[cc];k++){ ((double*)acc->s_tot)[rec.scell[cc][k]]+=1; ((double*)acc->s_win)[rec.scell[cc][k]]+=win; }
            }
        }
    }
    int tot=0; for (int seat=0;seat<n;seat++){ tot+=p->won[seat]; CHECK(s->hand[seat]==0 && p->hs[seat]==0,"hand not empty"); }
    CHECK(tot==r,"trick counts do not sum to r");
    if (calib) for (int seat=1;seat<n;seat++){ acc->d_sum[r][seat][dbk[seat]]+=p->won[seat]-mpred[seat]; acc->d_cnt[r][seat][dbk[seat]]+=1; }
}

/* ---------- calibration ---------- */
static CalAcc g_acc;
static int mode_calib(int argc,char **argv){
    int n=(int)arg_l(argc,argv,"--n",4), iters=(int)arg_l(argc,argv,"--iters",5);
    long rounds=arg_l(argc,argv,"--rounds",60000); uint64_t seed=(uint64_t)arg_l(argc,argv,"--seed",1);
    int resume=(int)arg_l(argc,argv,"--resume",0), fmult=(int)arg_l(argc,argv,"--final-mult",1);
    double damp=atof(arg_s(argc,argv,"--damp","1"));
    char def[512]; snprintf(def,sizeof def,"%s/h1_n%d.tbl",g_tabledir,n);
    const char *out=arg_s(argc,argv,"--out",def);
    Tables *T=&TB[n]; if (resume) ensure_tables(n); else tables_prior(T,n);
    tables_finalize(T);
    PCfg h1; parse_player("H1",&h1);
    const PCfg *cfg[MAXN]; Rng rng[MAXN]; Rng *rp[MAXN];
    for (int i=0;i<MAXN;i++){ cfg[i]=&h1; rng_seed(&rng[i],seed+i); rp[i]=&rng[i]; }
    int Rmax=NCARD/n; RoundOpt opt={&g_acc,1};
    printf("# calibration n=%d iters=%d rounds/handsize=%ld (x up to 6 for small hands, x%d in the last iteration) seed=%llu\n",n,iters,rounds,fmult,(unsigned long long)seed);
    printf("iter,rounds,mean_score_per_round,hit_rate,mean_bidsum_minus_r,mean_abs_table_change,omega_need_mid,omega_need_last,omega_noneed_mid,omega_noneed_last,cpu_s\n");
    for (int it=1;it<=iters;it++){
        double t0=cpu_now(); memset(&g_acc,0,sizeof g_acc);
        double sc=0,hit=0,bs=0; long nr=0;
        for (int r=1;r<=Rmax;r++){
            long reps=rounds*(6/r>1?6/r:1)*(it==iters?fmult:1); double scr=0,hitr=0,bsr=0;
            for (long i=0;i<reps;i++){
                Rng dg; rng_seed(&dg,mix64(mix64(seed,(uint64_t)it*100+r),(uint64_t)i));
                int deck[NCARD]; shuffle_deck(deck,&dg); State s;
                setup_round(&s,n,r,deck,0,0,(int)rng_below(&dg,4));
                run_round(&s,cfg,rp,&opt);
                int S=0; for (int seat=0;seat<n;seat++){ scr+=wiz_score(s.p.bid[seat],s.p.won[seat]); hitr+=(s.p.bid[seat]==s.p.won[seat]); S+=s.p.bid[seat]; }
                bsr+=S-r;
            }
            sc+=scr/(reps*n); hit+=hitr/(reps*n); bs+=bsr/reps; nr+=reps;
        }
        double chg=cal_update(T,&g_acc,n,damp); tables_finalize(T);
        printf("%d,%ld,%.3f,%.4f,%.3f,%.5f,%.3f,%.3f,%.3f,%.3f,%.1f\n",it,nr,sc/Rmax,hit/Rmax,bs/Rmax,chg,
               T->omega[1][0][3],T->omega[1][1][3],T->omega[0][0][3],T->omega[0][1][3],cpu_now()-t0);
        fflush(stdout);
        if (tables_save(T,out)) { fprintf(stderr,"cannot write %s\n",out); return 1; }
    }
    return 0;
}

/* ---------- play mode ---------- */
#define BSOFF 12
typedef struct { double cnt,sc,ss,hit,bid,tr,zero; } PosCell;
typedef struct { double rounds,hits,sc,ss,allhit; } BsCell;
static PosCell g_pos[MAXR+1][MAXN];
static BsCell g_bs[MAXR+1][2*BSOFF+1];
static double g_joint[MAXR+1][MAXN][MAXR+1][MAXR+1];
static const char *CLASSNAME(int cl,char *buf){
    static const char *RK[13]={"2","3","4","5","6","7","8","9","10","J","Q","K","A"};
    if (cl==0) sprintf(buf,"Wizard"); else if (cl==1) sprintf(buf,"Jester");
    else if (cl<15) sprintf(buf,"trump_%s",RK[cl-2]); else if (cl<28) sprintf(buf,"side_%s",RK[cl-15]); else sprintf(buf,"notrump_%s",RK[cl-28]);
    return buf;
}

static int mode_play(int argc,char **argv){
    int n=(int)arg_l(argc,argv,"--n",4); long G=arg_l(argc,argv,"--games",1000);
    uint64_t seed=(uint64_t)arg_l(argc,argv,"--seed",1);
    int rotate=(int)arg_l(argc,argv,"--rotate",0), variant=(int)arg_l(argc,argv,"--variant",0);
    int rmin=(int)arg_l(argc,argv,"--rmin",1), rmax=(int)arg_l(argc,argv,"--rmax",NCARD/n);
    const char *tag=arg_s(argc,argv,"--tag","run"), *pl=arg_s(argc,argv,"--players","H1");
    const char *basespec=arg_s(argc,argv,"--baseline",NULL);
    const char *fout=arg_s(argc,argv,"--out",NULL), *fg=arg_s(argc,argv,"--gcsv",NULL);
    const char *frounds=arg_s(argc,argv,"--rounds-csv",NULL), *fgames=arg_s(argc,argv,"--games-csv",NULL);
    const char *fagg=arg_s(argc,argv,"--agg",NULL), *fhands=arg_s(argc,argv,"--hands-csv",NULL), *fbyr=arg_s(argc,argv,"--byr",NULL);
    const char *fhum=arg_s(argc,argv,"--hum",NULL);
    if (n<3 || n>MAXN || rmin<1 || rmax>NCARD/n || rmin>rmax){ fprintf(stderr,"bad --n/--rmin/--rmax\n"); return 1; }
    ensure_tables(n);
    if (load_extra_sets(argc,argv,n)) return 1;
    const long g0=arg_l(argc,argv,"--g0",0);
    if (fhum && hum_load(fhum)){ fprintf(stderr,"cannot read %s\n",fhum); return 1; }
    PCfg cfgs[MAXN], basecfg; int grp[MAXN], ngrp=0, gsize[MAXN]={0}, grep[MAXN];
    { char buf[512]; snprintf(buf,sizeof buf,"%s",pl); char *tok=strtok(buf,","); char last[64]="H1";
      for (int i=0;i<n;i++){ if (tok){ snprintf(last,sizeof last,"%s",tok); tok=strtok(NULL,","); }
          if (parse_player(last,&cfgs[i])){ fprintf(stderr,"unknown player spec '%s'\n",last); return 1; } } }
    for (int i=0;i<n;i++){ int k=-1; for (int j=0;j<ngrp;j++) if (!strcmp(cfgs[grep[j]].name,cfgs[i].name)) k=j;
        if (k<0){ k=ngrp++; grep[k]=i; } grp[i]=k; gsize[k]++; }
    int hasbase=0; if (basespec){ if (parse_player(basespec,&basecfg)){ fprintf(stderr,"unknown baseline spec\n"); return 1; } hasbase=1; }
    for (int i=0;i<n;i++) if ((cfgs[i].bidder==BID_HUM) && !HUM.loaded){ fprintf(stderr,"HUM player needs --hum file\n"); return 1; }
    for (int i=0;i<n;i++) if (check_tset(&cfgs[i],n)) return 1;
    if (hasbase && check_tset(&basecfg,n)) return 1;
    const int nrot=rotate?n:1, ntab=nrot+hasbase, T=rmax-rmin+1;
    static CalAcc cards; memset(&cards,0,sizeof cards);
    RoundOpt opt={fagg?&cards:NULL,0};
    FILE *FR=frounds?fopen(frounds,"w"):NULL, *FGm=fgames?fopen(fgames,"w"):NULL, *FG=fg?fopen(fg,"w"):NULL, *FH=fhands?fopen(fhands,"w"):NULL;
    if (FR) fprintf(FR,"deal,table,r,trump,upcard,seat,phys,player,bid,tricks,score\n");
    if (FGm){ fprintf(FGm,"deal,table"); for (int i=0;i<n;i++) fprintf(FGm,",score_phys%d",i); for (int i=0;i<n;i++) fprintf(FGm,",player_phys%d",i); fprintf(FGm,"\n"); }
    if (FG){ fprintf(FG,"deal"); for (int k=0;k<ngrp;k++) fprintf(FG,",ppr_%s,hit_%s,win_%s",cfgs[grep[k]].name,cfgs[grep[k]].name,cfgs[grep[k]].name); if (hasbase){ for (int k=0;k<ngrp;k++) fprintf(FG,",base_ppr_seats_of_%s",cfgs[grep[k]].name); fprintf(FG,",ppr_base,hit_base"); } fprintf(FG,"\n"); }
    if (FH){ fprintf(FH,"r,seat,player"); for (int i=0;i<HUM_NG;i++) fprintf(FH,",g%d",i); for (int i=0;i<HUM_NF;i++) fprintf(FH,",f%d",i); fprintf(FH,",m0,m1,bid,tricks,score\n"); }
    Acc aP[MAXN]={{0}},aH[MAXN]={{0}},aW[MAXN]={{0}},aB[MAXN]={{0}},aT[MAXN]={{0}},aD={0},aDh={0},aDel[MAXN]={{0}},aDelH[MAXN]={{0}},aBase={0},aBaseH={0};
    static Acc rP[MAXN][MAXR+1], rH[MAXN][MAXR+1], rDel[MAXN][MAXR+1], rBase[MAXR+1], rD[MAXR+1];
    memset(rP,0,sizeof rP); memset(rH,0,sizeof rH); memset(rDel,0,sizeof rDel); memset(rBase,0,sizeof rBase); memset(rD,0,sizeof rD);
    if (fagg){ memset(g_pos,0,sizeof g_pos); memset(g_bs,0,sizeof g_bs); memset(g_joint,0,sizeof g_joint); }
    double t0=cpu_now(); g_mc_worlds=g_mc_constrained=g_mc_rejfail=g_mc_ignored=0;
    for (long g=g0;g<g0+G;g++){
        double dP[MAXN]={0},dH[MAXN]={0},dW[MAXN]={0},dB[MAXN]={0},dT[MAXN]={0},bP=0,bH=0,bPk[MAXN]={0},bHk[MAXN]={0},bRPk[MAXN][MAXR+1];
        memset(bRPk,0,sizeof bRPk);
        double dRP[MAXN][MAXR+1],dRH[MAXN][MAXR+1],bRP[MAXR+1];
        memset(dRP,0,sizeof dRP); memset(dRH,0,sizeof dRH); memset(bRP,0,sizeof bRP);
        const int d0=(int)(g%n);
        for (int tab=0;tab<ntab;tab++){
            const PCfg *pc[MAXN]; int pg[MAXN]; Rng prng[MAXN]; int total[MAXN]={0};
            for (int ph=0;ph<n;ph++){
                if (tab<nrot){ int slot=(ph+tab)%n; pc[ph]=&cfgs[slot]; pg[ph]=grp[slot]; } else { pc[ph]=&basecfg; pg[ph]=-1; }
                rng_seed(&prng[ph],mix64(mix64(seed^0x5DEECE66DULL,(uint64_t)g),(uint64_t)(tab*16+ph)));
            }
            for (int t=0;t<T;t++){
                const int r=rmin+t, dealer=(d0+t)%n;
                Rng dg; rng_seed(&dg,mix64(mix64(seed,(uint64_t)g),(uint64_t)r));
                int deck[NCARD]; shuffle_deck(deck,&dg); int fb=(int)rng_below(&dg,4);
                State s; setup_round(&s,n,r,deck,dealer,variant,fb);
                const PCfg *sc_[MAXN]; Rng *sr[MAXN]; int sph[MAXN]; wiz_set h0[MAXN];
                s.p.round_idx=(int8_t)t; s.p.nrounds=(int8_t)T;
                for (int seat=0;seat<n;seat++){ int ph=(dealer+1+seat)%n; sph[seat]=ph; sc_[seat]=pc[ph]; sr[seat]=&prng[ph]; s.p.gscore[seat]=(int16_t)total[ph]; h0[seat]=s.hand[seat]; }
                State s0=s;
                run_round(&s,sc_,sr,&opt);
                int S=0,nh=0; double msc=0;
                for (int seat=0;seat<n;seat++){
                    const int ph=sph[seat], b=s.p.bid[seat], w=s.p.won[seat], sc=wiz_score(b,w), k=pg[ph];
                    total[ph]+=sc; S+=b; nh+=(b==w); msc+=sc;
                    if (k>=0){ dP[k]+=sc; dH[k]+=(b==w); dB[k]+=b; dT[k]+=w; dRP[k][r]+=sc; dRH[k][r]+=(b==w); }
                    else { bP+=sc; bH+=(b==w); bRP[r]+=sc;
                        for (int tb=0;tb<nrot;tb++){ int kk=grp[(ph+tb)%n]; bPk[kk]+=sc; bHk[kk]+=(b==w); bRPk[kk][r]+=sc; } }
                    if (fagg){ PosCell *c=&g_pos[r][seat]; c->cnt+=1; c->sc+=sc; c->ss+=(double)sc*sc; c->hit+=(b==w); c->bid+=b; c->tr+=w; c->zero+=(b==0);
                               g_joint[r][seat][b][w]+=1; }
                    if (FR) fprintf(FR,"%ld,%d,%d,%d,%d,%d,%d,%s,%d,%d,%d\n",g,tab,r,s.p.trump,s.p.upcard,seat+1,ph,pc[ph]->name,b,w,sc);
                    if (FH){ int gg[HUM_NG]; double ff[HUM_NF], pk[MAXR+2], m0, m1; Pub pb=s0.p; for (int j=0;j<seat;j++) pb.bid[j]=s.p.bid[j];
                        hum_features(&pb,seat,h0[seat],gg,ff); h1_trick_dist(&TB[n],&pb,seat,h0[seat],pk,&m0,&m1);
                        fprintf(FH,"%d,%d,%s",r,seat+1,pc[ph]->name); for (int i=0;i<HUM_NG;i++) fprintf(FH,",%d",gg[i]); for (int i=0;i<HUM_NF;i++) fprintf(FH,",%g",ff[i]);
                        fprintf(FH,",%.4f,%.4f,%d,%d,%d\n",m0,m1,b,w,sc); }
                }
                if (fagg){ int d=S-r; if (d<-BSOFF) d=-BSOFF; if (d>BSOFF) d=BSOFF; BsCell *c=&g_bs[r][d+BSOFF];
                    c->rounds+=1; c->hits+=nh; c->sc+=msc/n; c->ss+=(msc/n)*(msc/n); c->allhit+=(nh==n); }
            }
            int mx=total[0], cnt=0; for (int ph=1;ph<n;ph++) if (total[ph]>mx) mx=total[ph];
            for (int ph=0;ph<n;ph++) cnt+=(total[ph]==mx);
            if (tab<nrot) for (int ph=0;ph<n;ph++) if (total[ph]==mx) dW[pg[ph]]+=1.0/cnt;
            if (FGm){ fprintf(FGm,"%ld,%d",g,tab); for (int ph=0;ph<n;ph++) fprintf(FGm,",%d",total[ph]); for (int ph=0;ph<n;ph++) fprintf(FGm,",%s",pc[ph]->name); fprintf(FGm,"\n"); }
        }
        double x[MAXN],xh[MAXN],xw[MAXN],base=hasbase?bP/((double)n*T):0, baseh=hasbase?bH/((double)n*T):0;
        for (int k=0;k<ngrp;k++){
            double den=(double)nrot*T*gsize[k];
            x[k]=dP[k]/den; xh[k]=dH[k]/den; xw[k]=dW[k]/((double)nrot*gsize[k]);
            acc_add(&aP[k],x[k]); acc_add(&aH[k],xh[k]); acc_add(&aW[k],xw[k]); acc_add(&aB[k],dB[k]/den); acc_add(&aT[k],dT[k]/den);
            if (hasbase){ acc_add(&aDel[k],x[k]-bPk[k]/den); acc_add(&aDelH[k],xh[k]-bHk[k]/den); }
            for (int r=rmin;r<=rmax;r++){ double den2=(double)nrot*gsize[k]; acc_add(&rP[k][r],dRP[k][r]/den2); acc_add(&rH[k][r],dRH[k][r]/den2);
                if (hasbase) acc_add(&rDel[k][r],(dRP[k][r]-bRPk[k][r])/den2); }
        }
        if (hasbase){ acc_add(&aBase,base); acc_add(&aBaseH,baseh); for (int r=rmin;r<=rmax;r++) acc_add(&rBase[r],bRP[r]/n); }
        if (ngrp==2){ acc_add(&aD,x[0]-x[1]); acc_add(&aDh,xh[0]-xh[1]);
            for (int r=rmin;r<=rmax;r++) acc_add(&rD[r],dRP[0][r]/((double)nrot*gsize[0])-dRP[1][r]/((double)nrot*gsize[1])); }
        if (FG){ fprintf(FG,"%ld",g); for (int k=0;k<ngrp;k++) fprintf(FG,",%.5f,%.5f,%.5f",x[k],xh[k],xw[k]); if (hasbase){ for (int k=0;k<ngrp;k++) fprintf(FG,",%.5f",bPk[k]/((double)nrot*T*gsize[k])); fprintf(FG,",%.5f,%.5f",base,baseh); } fprintf(FG,"\n"); }
    }
    double cpu=cpu_now()-t0;
    /* ----- summary: long format  tag,n,deals,tables_per_deal,rounds_per_game,variant,player,metric,value,ci95 ----- */
    FILE *FO=fout?fopen(fout,"a"):NULL;
    if (FO && ftell(FO)==0) fprintf(FO,"tag,n,deals,tables_per_deal,rounds_per_game,variant,player,metric,value,ci95\n");
#define EMIT(name,metric,val,ci) do{ printf("  %-22s %-26s %10.4f +- %.4f\n",name,metric,(double)(val),(double)(ci)); \
        if (FO) fprintf(FO,"%s,%d,%ld,%d,%d,%d,%s,%s,%.6f,%.6f\n",tag,n,G,ntab,T,variant,name,metric,(double)(val),(double)(ci)); }while(0)
    printf("== %s: n=%d deals=%ld tables/deal=%d rounds/game=%d (r=%d..%d) variant=%d players=%s%s%s cpu=%.1fs\n",
           tag,n,G,ntab,T,rmin,rmax,variant,pl,hasbase?" baseline=":"",hasbase?basespec:"",cpu);
    for (int k=0;k<ngrp;k++){
        const char *nm=cfgs[grep[k]].name;
        EMIT(nm,"points_per_round",acc_mean(&aP[k]),acc_ci(&aP[k]));
        EMIT(nm,"points_per_game",acc_mean(&aP[k])*T,acc_ci(&aP[k])*T);
        EMIT(nm,"hit_rate",acc_mean(&aH[k]),acc_ci(&aH[k]));
        EMIT(nm,"win_share_per_player",acc_mean(&aW[k]),acc_ci(&aW[k]));
        EMIT(nm,"mean_bid",acc_mean(&aB[k]),acc_ci(&aB[k]));
        EMIT(nm,"mean_tricks",acc_mean(&aT[k]),acc_ci(&aT[k]));
        EMIT(nm,"seats",gsize[k],0);
        if (hasbase){ EMIT(nm,"ppr_minus_baseline",acc_mean(&aDel[k]),acc_ci(&aDel[k])); EMIT(nm,"hit_minus_baseline",acc_mean(&aDelH[k]),acc_ci(&aDelH[k])); }
    }
    if (ngrp==2){ EMIT("first_minus_second","points_per_round",acc_mean(&aD),acc_ci(&aD)); EMIT("first_minus_second","hit_rate",acc_mean(&aDh),acc_ci(&aDh)); }
    if (hasbase){ EMIT("baseline","points_per_round",acc_mean(&aBase),acc_ci(&aBase)); EMIT("baseline","hit_rate",acc_mean(&aBaseH),acc_ci(&aBaseH)); }
    EMIT("run","cpu_seconds",cpu,0);
    if (g_mc_worlds){ EMIT("run","mc_worlds",g_mc_worlds,0); EMIT("run","mc_worlds_with_void_info",g_mc_constrained,0);
        EMIT("run","mc_rejection_failed",g_mc_rejfail,0); EMIT("run","mc_voids_ignored",g_mc_ignored,0); }
    if (FO) fclose(FO);
    if (fbyr){ FILE *f=fopen(fbyr,"a"); if (f){ if (ftell(f)==0) fprintf(f,"tag,n,deals,variant,r,player,ppr,ppr_ci95,hit,hit_ci95,ppr_minus_baseline,pmb_ci95,first_minus_second,fms_ci95\n");
        for (int k=0;k<ngrp;k++) for (int r=rmin;r<=rmax;r++)
            fprintf(f,"%s,%d,%ld,%d,%d,%s,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f,%.5f\n",tag,n,G,variant,r,cfgs[grep[k]].name,acc_mean(&rP[k][r]),acc_ci(&rP[k][r]),
                    acc_mean(&rH[k][r]),acc_ci(&rH[k][r]),hasbase?acc_mean(&rDel[k][r]):0.0,hasbase?acc_ci(&rDel[k][r]):0.0,(ngrp==2&&k==0)?acc_mean(&rD[r]):0.0,(ngrp==2&&k==0)?acc_ci(&rD[r]):0.0);
        if (hasbase) for (int r=rmin;r<=rmax;r++) fprintf(f,"%s,%d,%ld,%d,%d,baseline:%s,%.5f,%.5f,0,0,0,0,0,0\n",tag,n,G,variant,r,basespec,acc_mean(&rBase[r]),acc_ci(&rBase[r]));
        fclose(f); } }
    if (fagg){
        char fn[600], nb[32]; FILE *f;
        snprintf(fn,sizeof fn,"%s_cards.csv",fagg); f=fopen(fn,"w");
        fprintf(f,"tag,n,r,seat,class,lenbucket,count,wins\n");
        for (int r=rmin;r<=rmax;r++) for (int s=0;s<n;s++) for (int cl=0;cl<NCLASS;cl++) for (int lb=0;lb<NLENB;lb++)
            if (cards.b_tot[r][s][cl][lb]>0) fprintf(f,"%s,%d,%d,%d,%s,%d,%.0f,%.0f\n",tag,n,r,s+1,CLASSNAME(cl,nb),lb,cards.b_tot[r][s][cl][lb],cards.b_win[r][s][cl][lb]);
        fclose(f);
        snprintf(fn,sizeof fn,"%s_pos.csv",fagg); f=fopen(fn,"w");
        fprintf(f,"tag,n,r,seat,count,score_sum,score_sumsq,hits,bid_sum,tricks_sum,zero_bids\n");
        for (int r=rmin;r<=rmax;r++) for (int s=0;s<n;s++){ PosCell *c=&g_pos[r][s];
            fprintf(f,"%s,%d,%d,%d,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f,%.0f\n",tag,n,r,s+1,c->cnt,c->sc,c->ss,c->hit,c->bid,c->tr,c->zero); }
        fclose(f);
        snprintf(fn,sizeof fn,"%s_bidsum.csv",fagg); f=fopen(fn,"w");
        fprintf(f,"tag,n,r,bidsum_minus_r,rounds,player_hits,roundmean_score_sum,roundmean_score_sumsq,all_hit\n");
        for (int r=rmin;r<=rmax;r++) for (int d=0;d<=2*BSOFF;d++){ BsCell *c=&g_bs[r][d]; if (c->rounds>0)
            fprintf(f,"%s,%d,%d,%d,%.0f,%.0f,%.4f,%.4f,%.0f\n",tag,n,r,d-BSOFF,c->rounds,c->hits,c->sc,c->ss,c->allhit); }
        fclose(f);
        snprintf(fn,sizeof fn,"%s_joint.csv",fagg); f=fopen(fn,"w");
        fprintf(f,"tag,n,r,seat,bid,tricks,count\n");
        for (int r=rmin;r<=rmax;r++) for (int s=0;s<n;s++) for (int b=0;b<=r;b++) for (int w=0;w<=r;w++)
            if (g_joint[r][s][b][w]>0) fprintf(f,"%s,%d,%d,%d,%d,%d,%.0f\n",tag,n,r,s+1,b,w,g_joint[r][s][b][w]);
        fclose(f);
    }
    if (FR) fclose(FR); if (FGm) fclose(FGm); if (FG) fclose(FG); if (FH) fclose(FH);
    return 0;
}

/* ---------- bidcmp: every bidder on the same hands ---------- */
static int mode_bidcmp(int argc,char **argv){
    int n=(int)arg_l(argc,argv,"--n",4); long H=arg_l(argc,argv,"--hands",2000); int K=(int)arg_l(argc,argv,"--K",200);
    uint64_t seed=(uint64_t)arg_l(argc,argv,"--seed",1);
    int rmin=(int)arg_l(argc,argv,"--rmin",1), rmax=(int)arg_l(argc,argv,"--rmax",NCARD/n);
    const char *fout=arg_s(argc,argv,"--out","out/bidcmp.csv"), *fhum=arg_s(argc,argv,"--hum",NULL);
    ensure_tables(n); if (fhum && hum_load(fhum)){ fprintf(stderr,"cannot read %s\n",fhum); return 1; }
    const Tables *T=&TB[n]; FILE *f=fopen(fout,"w"); if (!f) return 1;
    fprintf(f,"hand,r,seat,trump,m0,m1,hum_mean,h1_ev,h1_mean,h1_median,h1_mode,h0,hum,mc,ev_mc_bid,ev_h1_bid,ev_hum_bid,ev_h0_bid\n");
    MCParams mp={0,K,0,(int)arg_l(argc,argv,"--pool",0)}; Rng rng; rng_seed(&rng,seed^0xC0FFEEULL); double t0=cpu_now();
    for (long i=0;i<H;i++){
        int r=rmin+(int)(i%(rmax-rmin+1)), seat=(int)((i/(rmax-rmin+1))%n);
        Rng dg; rng_seed(&dg,mix64(seed,(uint64_t)i)); int deck[NCARD]; shuffle_deck(deck,&dg);
        State s; setup_round(&s,n,r,deck,0,0,(int)rng_below(&dg,4));
        for (int j=0;j<seat;j++) s.p.bid[j]=(int8_t)h1_bid(T,&s.p,j,s.hand[j],RULE_EV);
        double pk[MAXR+2],m0,m1; h1_trick_dist(T,&s.p,seat,s.hand[seat],pk,&m0,&m1);
        int bev=bid_from_dist(pk,r,RULE_EV,-1), bmean=bid_from_dist(pk,r,RULE_MEAN,-1), bmed=bid_from_dist(pk,r,RULE_MEDIAN,-1), bmode=bid_from_dist(pk,r,RULE_MODE,-1);
        int b0=h0_bid(&s.p,seat,s.hand[seat]), bh=HUM.loaded?hum_bid(&s.p,seat,s.hand[seat]):-1;
        double hm=HUM.loaded?hum_mean(&s.p,seat,s.hand[seat]):0;
        int bmc=mc_bid(&mp,T,&s.p,seat,s.hand[seat],&rng,NULL);
        /* unbiased comparison on fresh worlds (the selection above used other worlds) */
        int Kk=K<MAXKB?K:MAXKB; double e[4]; int bb[4]={bmc,bev,bh,b0};
        sample_worlds(&mp,T,&s.p,seat,s.hand[seat],&rng,Kk,g_worlds);
        for (int q=0;q<4;q++){ e[q]=0; if (bb[q]<0) continue; int dup=-1; for (int u=0;u<q;u++) if (bb[u]==bb[q]) dup=u;
            e[q]=dup>=0?e[dup]:mc_eval_bid(T,g_worlds,Kk,seat,bb[q],NULL,NULL)/Kk; }
        fprintf(f,"%ld,%d,%d,%d,%.4f,%.4f,%.4f,%d,%d,%d,%d,%d,%d,%d,%.3f,%.3f,%.3f,%.3f\n",i,r,seat+1,s.p.trump,m0,m1,hm,bev,bmean,bmed,bmode,b0,bh,bmc,e[0],e[1],e[2],e[3]);
    }
    fclose(f); printf("bidcmp: %ld hands, K=%d, cpu=%.1fs -> %s\n",H,K,cpu_now()-t0,fout);
    return 0;
}

/* ---------- dump tables ---------- */
static int mode_dump(int argc,char **argv){
    int n=(int)arg_l(argc,argv,"--n",4); const char *pre=arg_s(argc,argv,"--out","out/h1_tables"); ensure_tables(n);
    const Tables *T=&TB[n]; char fn[600], nb[32]; FILE *f;
    snprintf(fn,sizeof fn,"%s_n%d_bid.csv",pre,n); f=fopen(fn,"w"); if (!f) return 1;
    fprintf(f,"n,r,seat,class,lenbucket,p\n");
    for (int r=1;r<=NCARD/n;r++) for (int s=0;s<n;s++) for (int cl=0;cl<NCLASS;cl++) for (int lb=0;lb<NLENB;lb++)
        fprintf(f,"%d,%d,%d,%s,%d,%.4f\n",n,r,s+1,CLASSNAME(cl,nb),lb,T->bidp[r][s][cl][lb]);
    fclose(f);
    snprintf(fn,sizeof fn,"%s_n%d_shift.csv",pre,n); f=fopen(fn,"w");
    fprintf(f,"n,r,seat,earlier_bids_minus_par,shift\n");
    for (int r=1;r<=NCARD/n;r++) for (int s=1;s<n;s++) for (int b=0;b<NDB;b++) fprintf(f,"%d,%d,%d,%d,%.4f\n",n,r,s+1,b-3,T->dshift[r][s][b]);
    fclose(f);
    snprintf(fn,sizeof fn,"%s_n%d_play.csv",pre,n); f=fopen(fn,"w");
    fprintf(f,"n,role,handsize_bucket,type,threat_bucket,aux,wizard_bucket,p\n");
    static const char *TY[4]={"wizard","trump","side","notrump"};
    for (int ro=0;ro<2;ro++) for (int rb=0;rb<NRB;rb++) for (int ty=0;ty<NTYPE;ty++) for (int lb=0;lb<NLB;lb++) for (int a=0;a<NAUX;a++) for (int z=0;z<NWZ;z++)
        fprintf(f,"%d,%s,%d,%s,%d,%d,%d,%.4f\n",n,ro?"needed":"spare",rb,TY[ty],lb,a,z,T->sig[ro][rb][((ty*NLB+lb)*NAUX+a)*NWZ+z]);
    fclose(f);
    snprintf(fn,sizeof fn,"%s_n%d_omega.csv",pre,n); f=fopen(fn,"w");
    fprintf(f,"n,needs_tricks,plays_last,cards_in_hand_bucket,p_beats_given_can\n");
    for (int a=0;a<2;a++) for (int b=0;b<2;b++) for (int h=0;h<4;h++) fprintf(f,"%d,%d,%d,%d,%.4f\n",n,a,b,h,T->omega[a][b][h]);
    fclose(f);
    return 0;
}

/* ---------- speed ---------- */
static int mode_speed(int argc,char **argv){
    int n=(int)arg_l(argc,argv,"--n",4); ensure_tables(n);
    PCfg h1,mc; parse_player("H1",&h1); parse_player(arg_s(argc,argv,"--mc","MC:20"),&mc);
    const PCfg *cfg[MAXN]; Rng rng[MAXN]; Rng *rp[MAXN];
    for (int i=0;i<MAXN;i++){ cfg[i]=&h1; rng_seed(&rng[i],77+i); rp[i]=&rng[i]; }
    long G=arg_l(argc,argv,"--games",2000); double t0=cpu_now(); long plays=0;
    for (long g=0;g<G;g++) for (int r=1;r<=NCARD/n;r++){ Rng dg; rng_seed(&dg,mix64(5,(uint64_t)(g*64+r))); int deck[NCARD]; shuffle_deck(deck,&dg);
        State s; setup_round(&s,n,r,deck,0,0,0); run_round(&s,cfg,rp,NULL); plays+=n*r; }
    double t1=cpu_now();
    printf("H1 self-play: %ld games, %.3f ms/game, %.0f ns per card played\n",G,1e3*(t1-t0)/G,1e9*(t1-t0)/plays);
    long G2=arg_l(argc,argv,"--mcgames",20); cfg[0]=&mc; t0=cpu_now();
    for (long g=0;g<G2;g++) for (int r=1;r<=NCARD/n;r++){ Rng dg; rng_seed(&dg,mix64(6,(uint64_t)(g*64+r))); int deck[NCARD]; shuffle_deck(deck,&dg);
        State s; setup_round(&s,n,r,deck,(int)(g%n),0,0); run_round(&s,cfg,rp,NULL); }
    t1=cpu_now();
    printf("1 x %s + %d x H1: %ld games, %.1f ms/game\n",mc.name,n-1,G2,1e3*(t1-t0)/G2);
    return 0;
}

int mode_test(int argc,char **argv);
int mode_poplog(int argc,char **argv);
int mode_fit(int argc,char **argv);
int main(int argc,char **argv){
    init_cards(); init_ztable();
    if (argc<2){ fprintf(stderr,"usage: wizsim test|calib|play|bidcmp|dump|speed [options]   (see REPORT.md)\n"); return 1; }
    g_tabledir=arg_s(argc,argv,"--tables","tables");
    if (!strcmp(argv[1],"calib")) return mode_calib(argc,argv);
    if (!strcmp(argv[1],"play")) return mode_play(argc,argv);
    if (!strcmp(argv[1],"bidcmp")) return mode_bidcmp(argc,argv);
    if (!strcmp(argv[1],"dump")) return mode_dump(argc,argv);
    if (!strcmp(argv[1],"speed")) return mode_speed(argc,argv);
    if (!strcmp(argv[1],"test")) return mode_test(argc,argv);
    if (!strcmp(argv[1],"poplog")) return mode_poplog(argc,argv);
    if (!strcmp(argv[1],"fit")) return mode_fit(argc,argv);
    fprintf(stderr,"unknown mode %s\n",argv[1]); return 1;
}
#include "tests.h"
#include "ladder.h"
