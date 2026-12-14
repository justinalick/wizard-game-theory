/* ladder.h -- extension of wizsim for ext/ladder: calibrating H1-form tables on ANY population of players.
 *
 *   wizsimx poplog --n 4 --players MCI:10 --rounds N --seed S --out pop.bin [--i0 I] [--rlo a --rhi b] [--it 1]
 *       Independent rounds among the given players (one spec per bidding seat, the last one repeated), for every
 *       hand size, exactly as `calib` deals them: N rounds per hand size, times 6, 3, 2 for hand sizes 1, 2, 3.
 *       Every bid and every card played is appended to pop.bin.  --i0 I skips the first I*(multiplier) rounds of
 *       every hand size, so chunks with --i0 0, N, 2N, ... of the same seed concatenate (cat) to one sample.
 *       With --players H1 and one chunk the rounds are exactly those of the first iteration of
 *       `calib --iters 1 --rounds N --seed S`.
 *   wizsimx fit --n 4 --log pop.bin --init tables/h1_n4.tbl --iters 12 --out new.tbl [--damp 1]
 *       Replays the log.  At every decision the H1 recorder (h1_play_x with the logged card forced) books the same
 *       quantities as `calib` books during H1 self-play; then the unmodified cal_update() replaces the tables by the
 *       smoothed frequencies.  Because which cards count as "needed" and the unshifted bid mean depend on the tables,
 *       the update is iterated on the fixed log until the tables stop moving.
 *
 *   wizsimx fit ... --prior tables/h1_n4.tbl
 *       Same replay, but every cell is shrunk towards the corresponding cell of the PRIOR tables instead of towards
 *       the pooled class rate (bid table) or zero (bid shift): cal_update_prior() below, with the same pseudo-counts
 *       as cal_update() (25, 50, 5, 5).  With few rounds a cell stays near the prior; with many it is the frequency.
 *
 * Log format (no header): per round  r (1 byte), deal seed (8 bytes, the value passed to rng_seed for the deck),
 * the n bids (n bytes), the n*r cards in the order played (n*r bytes).
 */
#ifndef LADDER_H
#define LADDER_H

static int parse_seats(const char *pl,int n,PCfg *cfgs){
    char buf[512]; snprintf(buf,sizeof buf,"%s",pl); char *tok=strtok(buf,","); char last[64]="H1";
    for (int i=0;i<n;i++){ if (tok){ snprintf(last,sizeof last,"%s",tok); tok=strtok(NULL,","); }
        if (parse_player(last,&cfgs[i])){ fprintf(stderr,"unknown player spec '%s'\n",last); return 1; }
        if (check_tset(&cfgs[i],n)) return 1; }
    return 0;
}

int mode_poplog(int argc,char **argv){
    int n=(int)arg_l(argc,argv,"--n",4); long rounds=arg_l(argc,argv,"--rounds",1000); uint64_t seed=(uint64_t)arg_l(argc,argv,"--seed",1);
    int it=(int)arg_l(argc,argv,"--it",1); long i0=arg_l(argc,argv,"--i0",0);
    int rlo=(int)arg_l(argc,argv,"--rlo",1), rhi=(int)arg_l(argc,argv,"--rhi",NCARD/n);
    const char *pl=arg_s(argc,argv,"--players","H1"), *out=arg_s(argc,argv,"--out",NULL);
    if (n<3 || n>MAXN || rlo<1 || rhi>NCARD/n || rlo>rhi || !out){ fprintf(stderr,"poplog: bad arguments (need --out)\n"); return 1; }
    ensure_tables(n); if (load_extra_sets(argc,argv,n)) return 1;
    PCfg cfgs[MAXN]; if (parse_seats(pl,n,cfgs)) return 1;
    FILE *f=fopen(out,"wb"); if (!f){ fprintf(stderr,"cannot write %s\n",out); return 1; }
    printf("# poplog n=%d players=%s rounds/handsize=%ld (x6,3,2 for hand sizes 1,2,3) i0=%ld it=%d seed=%llu\n",n,pl,rounds,i0,it,(unsigned long long)seed);
    printf("r,rounds,mean_score_per_round,hit_rate,mean_bidsum_minus_r,cpu_s\n");
    double T0=cpu_now(), tsc=0, thit=0; long tot=0;
    for (int r=rlo;r<=rhi;r++){
        long mult=(6/r>1?6/r:1); double scr=0,hitr=0,bsr=0,t0=cpu_now(); long reps=0;
        for (long i=i0*mult;i<(i0+rounds)*mult;i++,reps++){
            const uint64_t ds=mix64(mix64(seed,(uint64_t)it*100+(uint64_t)r),(uint64_t)i);
            Rng dg; rng_seed(&dg,ds); int deck[NCARD]; shuffle_deck(deck,&dg); State s;
            setup_round(&s,n,r,deck,0,0,(int)rng_below(&dg,4)); Pub *p=&s.p;
            Rng rng[MAXN]; uint8_t recb[16+MAXN+MAXN*MAXR]; int len=0;
            for (int seat=0;seat<n;seat++) rng_seed(&rng[seat],mix64(mix64(seed^0x5DEECE66DULL,(uint64_t)r*1000003ULL+(uint64_t)i),(uint64_t)(it*16+seat)));
            recb[len++]=(uint8_t)r; memcpy(recb+len,&ds,8); len+=8;
            for (int seat=0;seat<n;seat++){
                int b=do_bid(&cfgs[seat],p,seat,s.hand[seat],&rng[seat]);
                CHECK(b>=0 && b<=r,"bid out of range"); p->bid[seat]=(int8_t)b; recb[len++]=(uint8_t)b;
            }
            wiz_set seen=p->gone;
            while (p->tricks_done<r){
                int seat=p->turn; wiz_set hand=s.hand[seat];
                int c=do_play(&cfgs[seat],p,seat,hand,&rng[seat],NULL,NULL);
                CHECK(c>=0 && c<NCARD && (wiz_legal(hand,p->tk.led)>>c&1),"illegal card");
                CHECK(!(seen>>c&1),"card played twice"); seen|=BIT(c);
                apply_card(&s,c); recb[len++]=(uint8_t)c;
            }
            int S=0,tw=0;
            for (int seat=0;seat<n;seat++){ scr+=wiz_score(p->bid[seat],p->won[seat]); hitr+=(p->bid[seat]==p->won[seat]); S+=p->bid[seat]; tw+=p->won[seat]; }
            CHECK(tw==r,"trick counts do not sum to r"); bsr+=S-r;
            if (fwrite(recb,1,(size_t)len,f)!=(size_t)len){ fprintf(stderr,"write error\n"); return 1; }
        }
        printf("%d,%ld,%.3f,%.4f,%.3f,%.1f\n",r,reps,scr/(reps*n),hitr/(reps*n),bsr/reps,cpu_now()-t0); fflush(stdout);
        tsc+=scr/(reps*n); thit+=hitr/(reps*n); tot+=reps;
    }
    fclose(f);
    printf("# total rounds %ld, mean over hand sizes: score %.3f, hit rate %.4f, cpu %.1fs\n",tot,tsc/(rhi-rlo+1),thit/(rhi-rlo+1),cpu_now()-T0);
    return 0;
}

static CalAcc g_facc;
/* replay one logged round and book it exactly as run_round() does when calibrating */
static double g_esum[MAXR+1][MAXN][NDB];
static void replay_round(const Tables *T,const Tables *P,int n,int r,uint64_t ds,const uint8_t *bids,const uint8_t *plays,CalAcc *acc,double *sc,double *hit,double *bs){
    Rng dg; rng_seed(&dg,ds); int deck[NCARD]; shuffle_deck(deck,&dg); State s;
    setup_round(&s,n,r,deck,0,0,(int)rng_below(&dg,4)); Pub *p=&s.p;
    Recorder rec; double mpred[MAXN]; int dbk[MAXN]; memset(rec.ns,0,sizeof rec.ns);
    for (int seat=0;seat<n;seat++){
        float pr[MAXR]; int cells[MAXR], i=0;
        mpred[seat]=h1_card_probs(T,p,seat,s.hand[seat],pr,cells); dbk[seat]=dbucket(p,seat);
        for (wiz_set h=s.hand[seat];h;h&=h-1) rec.bcell[lowbit(h)]=cells[i++];
        if (P && seat>0){ float pq[MAXR]; g_esum[r][seat][dbk[seat]]+=h1_card_probs(P,p,seat,s.hand[seat],pq,NULL)-mpred[seat]; }
        CHECK(bids[seat]<=r,"logged bid out of range"); p->bid[seat]=(int8_t)bids[seat];
    }
    int k=0;
    while (p->tricks_done<r){
        int seat=p->turn; wiz_set hand=s.hand[seat]; int c=plays[k++];
        CHECK(c>=0 && c<NCARD && (wiz_legal(hand,p->tk.led)>>c&1),"logged card is not legal (wrong --n or damaged log?)");
        h1_play_x(T,p,seat,hand,&rec,acc,c);
        int last=(p->tk.n==n-1), lead=p->leader, tc[MAXN];
        if (last){ for (int i=0;i<n-1;i++) tc[i]=p->tk.cards[i]; tc[n-1]=c; }
        apply_card(&s,c);
        if (last){
            int widx=(p->leader-lead+n)%n;
            for (int i=0;i<n;i++){
                int cc=tc[i], win=(i==widx);
                ((double*)acc->b_tot)[rec.bcell[cc]]+=1; ((double*)acc->b_win)[rec.bcell[cc]]+=win;
                for (int q=0;q<rec.ns[cc];q++){ ((double*)acc->s_tot)[rec.scell[cc][q]]+=1; ((double*)acc->s_win)[rec.scell[cc][q]]+=win; }
            }
        }
    }
    int S=0;
    for (int seat=0;seat<n;seat++){ CHECK(s.hand[seat]==0,"hand not empty"); *sc+=wiz_score(p->bid[seat],p->won[seat]); *hit+=(p->bid[seat]==p->won[seat]); S+=p->bid[seat]; }
    *bs+=S-r;
    for (int seat=1;seat<n;seat++){ acc->d_sum[r][seat][dbk[seat]]+=p->won[seat]-mpred[seat]; acc->d_cnt[r][seat][dbk[seat]]+=1; }
}

/* Variant of cal_update(): shrink every cell towards the prior tables P (fixed), same pseudo-counts.
 * e_sum[r][seat][b] = sum over the logged hands of (unshifted mean under P) - (unshifted mean under T), so that the
 * prior for the bid shift is expressed relative to the bid table being fitted. */
static double cal_update_prior(Tables *T,const Tables *P,const CalAcc *A,int n,double damp){   /* damp<1: the play table moves only part of the way */
    double chg=0,wt=0; int Rmax=NCARD/n;
    for (int r=1;r<=Rmax;r++) for (int s=0;s<n;s++) for (int cl=0;cl<NCLASS;cl++) for (int lb=0;lb<NLENB;lb++){
        double old=T->bidp[r][s][cl][lb], tot=A->b_tot[r][s][cl][lb], win=A->b_win[r][s][cl][lb];
        double nv=(win+25.0*P->bidp[r][s][cl][lb])/(tot+25.0);
        chg+=tot*fabs(nv-old); wt+=tot; T->bidp[r][s][cl][lb]=(float)nv;
    }
    for (int r=1;r<=Rmax;r++) for (int s=1;s<n;s++) for (int b=0;b<NDB;b++){
        double c=A->d_cnt[r][s][b], e=c>0?g_esum[r][s][b]/c:0.0;
        T->dshift[r][s][b]=(float)((A->d_sum[r][s][b]+50.0*(P->dshift[r][s][b]+e))/(c+50.0));
    }
    for (int ro=0;ro<2;ro++) for (int rb=0;rb<NRB;rb++) for (int ty=0;ty<NTYPE;ty++) for (int a=0;a<NAUX;a++) for (int z=0;z<NWZ;z++){
        double v[NLB],wgt[NLB]; int blk[NLB+1],nb=0;
        for (int lb=0;lb<NLB;lb++){
            int k=((ty*NLB+lb)*NAUX+a)*NWZ+z;
            v[lb]=(A->s_win[ro][rb][k]+5.0*P->sig[ro][rb][k])/(A->s_tot[ro][rb][k]+5.0); wgt[lb]=A->s_tot[ro][rb][k]+0.5;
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
            const int k=((ty*NLB+lb)*NAUX+a)*NWZ+z;
            double nv=T->sig[ro][rb][k]+damp*(v[lb]-T->sig[ro][rb][k]); if (nv<0.002) nv=0.002; if (nv>0.995) nv=0.995;
            T->sig[ro][rb][k]=(float)nv;
        }
    }
    for (int a=0;a<2;a++) for (int b=0;b<2;b++) for (int h=0;h<4;h++)
        T->omega[a][b][h]=(float)((A->o_did[a][b][h]+5.0*P->omega[a][b][h])/(A->o_can[a][b][h]+5.0));
    return wt>0?chg/wt:0;
}

int mode_fit(int argc,char **argv){
    int n=(int)arg_l(argc,argv,"--n",4), iters=(int)arg_l(argc,argv,"--iters",12);
    double damp=atof(arg_s(argc,argv,"--damp","1"));
    const char *logf=arg_s(argc,argv,"--log",NULL), *init=arg_s(argc,argv,"--init",NULL), *out=arg_s(argc,argv,"--out",NULL);
    const char *prior=arg_s(argc,argv,"--prior",NULL);
    if (!logf || !init || !out){ fprintf(stderr,"fit: need --log, --init and --out\n"); return 1; }
    Tables *T=&TB[n]; Tables *P=NULL;
    if (prior){ P=&TB[(NSET-1)*(MAXN+1)+n]; if (tables_load(P,prior) || P->n!=n){ fprintf(stderr,"cannot load prior %s\n",prior); return 1; } }
    if (tables_load(T,init) || T->n!=n){ fprintf(stderr,"cannot load %s for n=%d\n",init,n); return 1; }
    tables_finalize(T);
    FILE *f=fopen(logf,"rb"); if (!f){ fprintf(stderr,"cannot read %s\n",logf); return 1; }
    fseek(f,0,SEEK_END); long sz=ftell(f); fseek(f,0,SEEK_SET);
    uint8_t *buf=malloc((size_t)sz+1); if (!buf || fread(buf,1,(size_t)sz,f)!=(size_t)sz){ fprintf(stderr,"read error\n"); return 1; }
    fclose(f);
    const int Rmax=NCARD/n;
    printf("# fit n=%d log=%s (%ld bytes) init=%s iters=%d damp=%g rule=%s%s\n",n,logf,sz,init,iters,damp,prior?"shrink towards prior ":"cal_update (engine)",prior?prior:"");
    printf("iter,rounds,pop_mean_score_per_round_avg_over_handsizes,pop_hit_rate,pop_mean_bidsum_minus_r,bid_table_weighted_abs_change,max_abs_change_bid,max_abs_change_shift,max_abs_change_play,max_abs_change_omega,play_table_weighted_abs_change,play_weight_share_changed_by_more_than_0.02\n");
    for (int it=1;it<=iters;it++){
        memset(&g_facc,0,sizeof g_facc); memset(g_esum,0,sizeof g_esum); static Tables old; old=*T;
        double sc[MAXR+1]={0},hit[MAXR+1]={0},bs[MAXR+1]={0}; long cnt[MAXR+1]={0}, tot=0; long pos=0;
        while (pos<sz){
            int r=buf[pos]; if (r<1 || r>Rmax || pos+9+n+(long)n*r>sz){ fprintf(stderr,"damaged log at byte %ld\n",pos); return 1; }
            uint64_t ds; memcpy(&ds,buf+pos+1,8);
            replay_round(T,P,n,r,ds,buf+pos+9,buf+pos+9+n,&g_facc,&sc[r],&hit[r],&bs[r]); cnt[r]++; tot++;
            pos+=9+n+(long)n*r;
        }
        double chg=P?cal_update_prior(T,P,&g_facc,n,damp):cal_update(T,&g_facc,n,damp); tables_finalize(T);
        double msc=0,mh=0,mb=0; int nr=0;
        for (int r=1;r<=Rmax;r++) if (cnt[r]){ msc+=sc[r]/(cnt[r]*n); mh+=hit[r]/(cnt[r]*n); mb+=bs[r]/cnt[r]; nr++; }
        double db=0,dd=0,dsg=0,dom=0;
        for (int r=1;r<=Rmax;r++) for (int s=0;s<n;s++){
            for (int cl=0;cl<NCLASS;cl++) for (int lb=0;lb<NLENB;lb++){ double d=fabs(T->bidp[r][s][cl][lb]-old.bidp[r][s][cl][lb]); if (d>db) db=d; }
            for (int b=0;b<NDB;b++){ double d=fabs(T->dshift[r][s][b]-old.dshift[r][s][b]); if (d>dd) dd=d; } }
        double wsum=0,wchg=0,wbig=0;     /* play table: change weighted by the number of recorded card states in the cell */
        for (int ro=0;ro<2;ro++) for (int rb=0;rb<NRB;rb++) for (int k=0;k<NKEY;k++){ double d=fabs(T->sig[ro][rb][k]-old.sig[ro][rb][k]); if (d>dsg) dsg=d;
            double w=g_facc.s_tot[ro][rb][k]; wsum+=w; wchg+=w*d; if (d>0.02) wbig+=w; }
        for (int a=0;a<2;a++) for (int b=0;b<2;b++) for (int h=0;h<4;h++){ double d=fabs(T->omega[a][b][h]-old.omega[a][b][h]); if (d>dom) dom=d; }
        printf("%d,%ld,%.3f,%.4f,%.3f,%.6f,%.5f,%.5f,%.5f,%.5f,%.6f,%.5f\n",it,tot,nr?msc/nr:0,nr?mh/nr:0,nr?mb/nr:0,chg,db,dd,dsg,dom,
               wsum>0?wchg/wsum:0,wsum>0?wbig/wsum:0); fflush(stdout);
    }
    free(buf);
    if (tables_save(T,out)){ fprintf(stderr,"cannot write %s\n",out); return 1; }
    return 0;
}
#endif
