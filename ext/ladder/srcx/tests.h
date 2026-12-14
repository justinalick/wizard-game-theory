/* tests.h -- `wizsim test`: engine and player self-tests (included at the end of main.c) */
static int CID(int suit,int rank){ return suit*13+rank; }   /* rank 0 = Two ... 12 = Ace */
static void mk_state(State *s,int n,int r,int trump,int upcard){
    memset(s,0,sizeof *s); Pub *p=&s->p; p->n=(int8_t)n; p->r=(int8_t)r; p->trump=(int8_t)trump; p->upcard=(int8_t)upcard;
    for (int i=0;i<MAXN;i++){ p->bid[i]=-1; }
    wiz_trick_init(&p->tk); p->twcard=-1; if (upcard>=0) p->gone=BIT(upcard);
}
static void give(State *s,int seat,int c){ s->hand[seat]|=BIT(c); s->p.hs[seat]++; }
static const char *cname(int c,char *b){
    static const char *RK[13]={"2","3","4","5","6","7","8","9","10","J","Q","K","A"}; static const char SU[4]={'S','H','D','C'};
    if (c>=56) sprintf(b,"Jester"); else if (c>=52) sprintf(b,"Wizard"); else sprintf(b,"%s%c",RK[c%13],SU[c/13]); return b;
}

int mode_test(int argc,char **argv){
    long N=arg_l(argc,argv,"--rounds",1000000); int fails=0; Rng g; rng_seed(&g,(uint64_t)arg_l(argc,argv,"--seed",20261213));
    for (int n=3;n<=6;n++) ensure_tables(n);
    printf("== T1 scoring: wiz_score against the rule text\n");
    for (int b=0;b<=20;b++) for (int t=0;t<=20;t++){ int e=(b==t)?20+10*t:-10*abs(b-t); if (wiz_score(b,t)!=e) fails++; }
    printf("   %s\n",fails?"FAIL":"ok (441 bid/trick pairs)");

    printf("== T2 beats_now() and incremental trick state against wiz_trick_winner\n");
    { long checks=0,bad=0;
      for (long it=0;it<300000;it++){
        int n=3+(int)rng_below(&g,4), trump=(int)rng_below(&g,5)-1; State s; mk_state(&s,n,10,trump,-1);
        wiz_set used=0;
        for (int k=0;k<n-1;k++){
            int c; do { c=rng_below(&g,3)==0?52+(int)rng_below(&g,8):(int)rng_below(&g,52); } while (used>>c&1);
            used|=BIT(c);
            if (k>0) for (int q=0;q<6;q++){
                int x; do { x=rng_below(&g,3)==0?52+(int)rng_below(&g,8):(int)rng_below(&g,52); } while ((used>>x&1));
                wiz_trick t=s.p.tk; wiz_trick_play(&t,x); int ref=(wiz_trick_winner(&t,trump)==k);
                checks++; if (beats_now(&s.p,x)!=ref) bad++;
            }
            int seat=s.p.turn; s.hand[seat]|=BIT(c); s.p.hs[seat]=5; apply_card(&s,c);
            if (s.p.twcard!=s.p.tk.cards[wiz_trick_winner(&s.p.tk,trump)]) bad++;
        }
      }
      printf("   %ld comparisons, %ld mismatches %s\n",checks,bad,bad?"FAIL":"ok"); fails+=bad!=0; }

    printf("== T3 random play (RAND), n=3..6, every hand size: legality, card conservation, trick totals, void inference, score\n");
    { long rounds=0; PCfg rnd; parse_player("RAND",&rnd); Rng pr; rng_seed(&pr,9);
      for (int n=3;n<=6;n++) for (int r=1;r<=NCARD/n;r++) for (int it=0;it<300;it++){
        int deck[NCARD]; shuffle_deck(deck,&g); State s; setup_round(&s,n,r,deck,(int)rng_below(&g,n),0,(int)rng_below(&g,4));
        wiz_set all=0; for (int j=0;j<n;j++){ CHECK(popc(s.hand[j])==r,"deal size"); CHECK(!(all&s.hand[j]),"deal overlap"); all|=s.hand[j]; }
        if (s.p.upcard>=0) CHECK(!(all>>s.p.upcard&1),"upcard dealt"); else CHECK(n*r==NCARD && s.p.trump==WIZ_NOTRUMP,"last round");
        for (int j=0;j<n;j++) s.p.bid[j]=(int8_t)do_bid(&rnd,&s.p,j,s.hand[j],&pr);
        while (s.p.tricks_done<r){
            int seat=s.p.turn; wiz_set legal=wiz_legal(s.hand[seat],s.p.tk.led);
            int c=do_play(&rnd,&s.p,seat,s.hand[seat],&pr,NULL,NULL); CHECK(legal>>c&1,"illegal");
            apply_card(&s,c);
            for (int j=0;j<n;j++) for (int su=0;su<4;su++) if (s.p.voidm[j]>>su&1) CHECK(!(s.hand[j]&SUITMASK(su)),"void inference wrong");
            int hsum=0; for (int j=0;j<n;j++){ hsum+=s.p.hs[j]; CHECK(popc(s.hand[j])==s.p.hs[j],"hand size"); }
            CHECK(popc(s.p.gone)==(s.p.upcard>=0)+n*r-hsum,"gone mask");
        }
        int tot=0; for (int j=0;j<n;j++) tot+=s.p.won[j]; CHECK(tot==r,"tricks"); rounds++;
      }
      printf("   %ld rounds ok\n",rounds); }

    printf("== T4 round-1 win probabilities by seat and card class (compare with ../shared/test_engine), %ld deals per n\n",N);
    for (int n=3;n<=6;n++){
        static long cnt[6][41],win[6][41]; memset(cnt,0,sizeof cnt); memset(win,0,sizeof win);
        for (long it=0;it<N;it++){
            int deck[NCARD]; shuffle_deck(deck,&g); State s; setup_round(&s,n,1,deck,n-1,0,(int)rng_below(&g,4));
            int cls[MAXN]; for (int j=0;j<n;j++){ cls[j]=card_class(lowbit(s.hand[j]),s.p.trump); s.p.bid[j]=0; }
            for (int j=0;j<n;j++) apply_card(&s,lowbit(s.hand[s.p.turn]));
            for (int j=0;j<n;j++){ cnt[j][cls[j]]++; win[j][cls[j]]+=s.p.won[j]; }
        }
        printf("n=%d\n",n);
        for (int i=0;i<n;i++) printf("  seat %d: Wiz %.4f Jes %.4f | trumpK %.4f trump2 %.4f | offA %.4f offQ %.4f | ntA %.4f nt2 %.4f\n",i+1,
            (double)win[i][0]/cnt[i][0],(double)win[i][1]/cnt[i][1],(double)win[i][13]/cnt[i][13],(double)win[i][2]/cnt[i][2],
            (double)win[i][27]/cnt[i][27],(double)win[i][25]/cnt[i][25],(double)win[i][40]/cnt[i][40],(double)win[i][28]/cnt[i][28]);
    }

    printf("== T5 world sampler\n");
    { /* (a) uniformity without void information */
      int deck[NCARD]; shuffle_deck(deck,&g); State s; setup_round(&s,4,5,deck,3,0,0);
      static double fr[MAXN][NCARD]; memset(fr,0,sizeof fr); long S=400000; State w; int Nn=NCARD-5-1;
      for (long k=0;k<S;k++){ sample_world(&s.p,0,s.hand[0],&g,&w); for (int j=1;j<4;j++) for (wiz_set h=w.hand[j];h;h&=h-1) fr[j][lowbit(h)]+=1; }
      double mz=0,p0=5.0/Nn; for (int j=1;j<4;j++) for (int c=0;c<NCARD;c++){ if ((s.hand[0]>>c&1)||c==s.p.upcard){ if (fr[j][c]>0) fails++; continue; }
          double z=fabs(fr[j][c]/S-p0)/sqrt(p0*(1-p0)/S); if (z>mz) mz=z; }
      printf("   (a) no voids: max |z| over %d card-seat cells = %.2f %s\n",3*Nn,mz,mz<4.5?"ok":"FAIL"); fails+=mz>=4.5;
      /* (b) constraints respected at random decision points of random rounds; (c) accuracy against exact rejection sampling */
      long pts=0,viol=0; PCfg rnd; parse_player("RAND",&rnd); Rng pr; rng_seed(&pr,11); double maxdev=0; long cmp=0; int bigdev=0;
      g_mc_worlds=g_mc_constrained=g_mc_rejfail=g_mc_ignored=0;
      for (int it=0;it<4000;it++){
        int n=3+(int)rng_below(&g,4), r=2+(int)rng_below(&g,(uint32_t)(NCARD/n-1));
        shuffle_deck(deck,&g); setup_round(&s,n,r,deck,0,0,0);
        for (int j=0;j<n;j++) s.p.bid[j]=1;
        int stop=(int)rng_below(&g,(uint32_t)(n*r-1));
        for (int k=0;k<stop;k++) apply_card(&s,do_play(&rnd,&s.p,s.p.turn,s.hand[s.p.turn],&pr,NULL,NULL));
        int me=s.p.turn; long ig0=g_mc_ignored, rf0=g_mc_rejfail;
        static double f1[MAXN][NCARD],f2[MAXN][NCARD]; int doacc=(it<60); if (doacc){ memset(f1,0,sizeof f1); memset(f2,0,sizeof f2); }
        int reps=doacc?20000:20;
        for (int k=0;k<reps;k++){
            sample_world(&s.p,me,s.hand[me],&g,&w); pts++;
            wiz_set all=s.hand[me]|s.p.gone; int bad=0;
            for (int j=0;j<n;j++){ if (j==me) continue;
                if (popc(w.hand[j])!=s.p.hs[j] || (w.hand[j]&all)) bad=1; all|=w.hand[j];
                for (int su=0;su<4;su++) if ((s.p.voidm[j]>>su&1) && (w.hand[j]&SUITMASK(su)) && g_mc_ignored==ig0) bad=1;
                if (doacc) for (wiz_set h=w.hand[j];h;h&=h-1) f1[j][lowbit(h)]+=1; }
            viol+=bad;
        }
        if (doacc){ /* exact sampler: unconstrained deals, keep the consistent ones */
            wiz_set U=ALLMASK&~(s.p.gone|s.hand[me]); int cards[NCARD],Nn2=0,acc2=0; for (wiz_set u=U;u;u&=u-1) cards[Nn2++]=lowbit(u);
            for (long tr=0;tr<4000000 && acc2<reps;tr++){
                for (int i=Nn2-1;i>0;i--){ int k=(int)rng_below(&g,(uint32_t)(i+1)); int t=cards[i]; cards[i]=cards[k]; cards[k]=t; }
                int idx=0,ok=1; wiz_set hh[MAXN];
                for (int j=0;j<n && ok;j++){ if (j==me) continue; wiz_set h=0; for (int t=0;t<s.p.hs[j];t++) h|=BIT(cards[idx++]); hh[j]=h;
                    for (int su=0;su<4;su++) if ((s.p.voidm[j]>>su&1) && (h&SUITMASK(su))) ok=0; }
                if (!ok) continue; acc2++;
                for (int j=0;j<n;j++) if (j!=me) for (wiz_set h=hh[j];h;h&=h-1) f2[j][lowbit(h)]+=1;
            }
            if (acc2==reps){ cmp++; double dst=0; for (int j=0;j<n;j++) for (int c=0;c<NCARD;c++){ double d=fabs(f1[j][c]-f2[j][c])/reps; if (d>dst) dst=d; }
                if (dst>maxdev) maxdev=dst;
                if (dst>0.03){ int hsum=0, nv=0; for (int j=0;j<n;j++) if (j!=me){ hsum+=s.p.hs[j]; nv+=popc(s.p.voidm[j]); }
                    printf("   (c!) state with deviation %.3f: n=%d r=%d, %d unseen cards for %d hand slots, %d known voids, fallback used in %.1f%% of its worlds, voids ignored in %ld\n",
                           dst,n,r,Nn2,hsum,nv,100.0*(g_mc_rejfail-rf0)/reps,g_mc_ignored-ig0); bigdev++; } }
        }
      }
      printf("   (b) %ld sampled worlds at random decision points: %ld constraint violations %s; void info present in %.1f%%, rejection gave up in %.2f%% of those, voids ignored %ld times\n",
             pts,viol,viol?"FAIL":"ok",100.0*g_mc_constrained/g_mc_worlds,g_mc_constrained?100.0*g_mc_rejfail/g_mc_constrained:0.0,g_mc_ignored);
      printf("   (c) card-in-hand frequencies vs exact conditional sampling in %ld states (20000 worlds each): max abs deviation %.4f (noise level ~0.012), %d states above 0.03 %s\n",cmp,maxdev,bigdev,maxdev<0.03?"ok":"CHECK");
      fails+=viol!=0; }

    printf("== T6 mixed tables (H0, H1, H1mean, MC:4, MCbid:16, MCI:4, RAND, HOOK), all asserts on; leak statistic for MC sampling\n");
    { const char *specs[8]={"H0","H1","MC:4","H1mean","MCbid:16","RAND","MCI:4","HOOK"}; PCfg pc[8]; for (int i=0;i<8;i++) parse_player(specs[i],&pc[i]);
      long rounds=0; Rng prng[MAXN]; Rng *rp[MAXN]; for (int i=0;i<MAXN;i++){ rng_seed(&prng[i],100+i); rp[i]=&prng[i]; }
      g_leak_overlap=g_leak_expect=g_leak_full=0; g_leak_n=0;
      for (int n=3;n<=6;n++) for (int it=0;it<(n==4?12:4);it++) for (int r=1;r<=NCARD/n;r++) for (int var=0;var<2;var++){
        int deck[NCARD]; shuffle_deck(deck,&g); State s; setup_round(&s,n,r,deck,(int)rng_below(&g,n),var,(int)rng_below(&g,4));
        const PCfg *cf[MAXN]; for (int j=0;j<n;j++) cf[j]=&pc[(it+j+r)%8];
        g_leak_true=&s; run_round(&s,cf,rp,NULL); g_leak_true=NULL; rounds++;
        if (var){ int S=0; for (int j=0;j<n;j++) S+=s.p.bid[j]; CHECK(S!=r,"variant rule violated"); }
      }
      double ratio=g_leak_expect>0?g_leak_overlap/g_leak_expect:0;
      printf("   %ld rounds ok. Overlap of sampled opponent hands with the true hands / chance level = %.3f over %ld hand samples (1.00 = no leak; a leak would give ~%.0f) %s\n",
             rounds,ratio,g_leak_n,g_leak_expect>0?g_leak_full/g_leak_expect:0.0,fabs(ratio-1)<0.05?"ok":"FAIL"); fails+=fabs(ratio-1)>=0.05; }

    printf("== T7 H1 play scenarios (spades are trump; hearts led)\n");
    { const Tables *T=&TB[4]; char b1[16]; State s; int c;
      /* A: bid met, both legal cards lose -> shed the higher one */
      mk_state(&s,4,3,0,CID(0,7)); give(&s,0,CID(1,11)); give(&s,0,CID(2,0)); give(&s,0,CID(2,1)); give(&s,1,CID(1,1)); give(&s,1,CID(2,2)); give(&s,1,CID(2,3));
      give(&s,2,CID(1,3)); give(&s,2,CID(2,4)); give(&s,2,CID(2,5)); give(&s,3,CID(1,10)); give(&s,3,CID(1,2)); give(&s,3,CID(3,0));
      s.p.bid[0]=1; s.p.bid[1]=0; s.p.bid[2]=0; s.p.bid[3]=0;
      apply_card(&s,CID(1,11)); apply_card(&s,CID(1,1)); apply_card(&s,CID(1,3));
      c=h1_play(T,&s.p,3,s.hand[3],NULL,NULL); printf("   A  bid 0, KH led, holds QH 4H 2C, cannot win: plays %s (expect QH) %s\n",cname(c,b1),c==CID(1,10)?"ok":"FAIL"); fails+=c!=CID(1,10);
      /* B: bid met, last to play, every legal card wins -> the highest */
      for (int bid=0;bid<=2;bid++){
        mk_state(&s,4,3,0,CID(0,7)); give(&s,0,CID(1,3)); give(&s,0,CID(2,0)); give(&s,0,CID(2,1)); give(&s,1,CID(1,1)); give(&s,1,CID(2,2)); give(&s,1,CID(2,3));
        give(&s,2,CID(1,2)); give(&s,2,CID(2,4)); give(&s,2,CID(2,5)); give(&s,3,CID(1,10)); give(&s,3,CID(1,7)); give(&s,3,CID(3,0));
        s.p.bid[0]=1; s.p.bid[1]=0; s.p.bid[2]=0; s.p.bid[3]=(int8_t)bid;
        apply_card(&s,CID(1,3)); apply_card(&s,CID(1,1)); apply_card(&s,CID(1,2));
        c=h1_play(T,&s.p,3,s.hand[3],NULL,NULL);
        printf("   B%d bid %d, 5H 3H 4H played, last to play with QH 9H 2C (both hearts win): plays %s%s\n",bid,bid,cname(c,b1),bid==0?(c==CID(1,10)?" (expect QH) ok":" (expect QH) FAIL"):"");
        if (bid==0) fails+=c!=CID(1,10);
      }
      /* C: needs one trick, leads with Wizard + low card */
      mk_state(&s,4,2,0,CID(0,7)); give(&s,0,52); give(&s,0,CID(3,1)); give(&s,1,CID(1,1)); give(&s,1,CID(2,3)); give(&s,2,CID(1,2)); give(&s,2,CID(2,5)); give(&s,3,CID(1,10)); give(&s,3,CID(3,0));
      s.p.bid[0]=1; s.p.bid[1]=0; s.p.bid[2]=1; s.p.bid[3]=0;
      c=h1_play(T,&s.p,0,s.hand[0],NULL,NULL); printf("   C  bid 1, on lead with Wizard + 3C: leads %s\n",cname(c,b1));
      /* D: bid 0 on lead with Jester + AH */
      mk_state(&s,4,2,0,CID(0,7)); give(&s,0,56); give(&s,0,CID(1,12)); give(&s,1,CID(1,1)); give(&s,1,CID(2,3)); give(&s,2,CID(1,2)); give(&s,2,CID(2,5)); give(&s,3,CID(1,10)); give(&s,3,CID(3,0));
      s.p.bid[0]=0; s.p.bid[1]=0; s.p.bid[2]=1; s.p.bid[3]=0;
      c=h1_play(T,&s.p,0,s.hand[0],NULL,NULL); printf("   D  bid 0, on lead with Jester + AH: leads %s\n",cname(c,b1));
    }
    printf("== %s (%d failures)\n",fails?"TESTS FAILED":"ALL TESTS PASSED",fails);
    return fails!=0;
}
