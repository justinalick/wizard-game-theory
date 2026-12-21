/* wtu_rounds.c -- paired single-round comparison of search players on deals with a Wizard turned up.
 * Each item is one round of the four-player game (hand size r = 1..14, the rounds that have a turned-up card),
 * dealt uniformly at random subject to a Wizard being the turned-up card; the searcher sits at one seat and H1
 * at the others.  Every arm plays the same deal with the same player random streams, and an all-H1 table plays it
 * as the baseline.  Build (from this directory):
 *   gcc -O3 -march=native -std=gnu11 -o wtu_rounds wtu_rounds.c ../../full/hook_default.c -lm
 * Run:
 *   ./wtu_rounds --seed 8101 --first 0 --items 20000 --arms MCI:10,MCIC:10 --tables ../../full/tables --out wtu_a.csv
 * The item number fixes the hand size (1 + item mod 14) and the searcher's seat ((item / 14) mod 4).
 * With --uniform 1 the rounds are dealt without forcing a Wizard (hand sizes 1..15, 1 + item mod 15; seat (item / 15) mod 4). */
#define main wizsim_main
#include "../../full/main.c"
#undef main

/* options are read from argv[1] on (arg_s of main.c starts at argv[2], after the mode word of wizsim) */
static const char *opt_s(int argc,char **argv,const char *key,const char *def){
    for (int i=1;i+1<argc;i++) if (!strcmp(argv[i],key)) return argv[i+1];
    return def;
}
static long opt_l(int argc,char **argv,const char *key,long def){ const char *v=opt_s(argc,argv,key,NULL); return v?atol(v):def; }

int main(int argc,char **argv){
    init_cards(); init_ztable();
    g_tabledir=opt_s(argc,argv,"--tables","../../full/tables");
    /* --uniform 1: ordinary deals (no Wizard forced; hand sizes 1..15), for checks of the exact void deal alone */
    const int uni=(int)opt_l(argc,argv,"--uniform",0);
    const int n=4, R=uni?NCARD/n:NCARD/n-1;          /* r = 1..14: the last round has no turned-up card */
    uint64_t seed=(uint64_t)opt_l(argc,argv,"--seed",8101);
    long first=opt_l(argc,argv,"--first",0), items=opt_l(argc,argv,"--items",1000);
    const char *arms=opt_s(argc,argv,"--arms","MCI:10,MCIC:10"), *fout=opt_s(argc,argv,"--out","wtu.csv");
    ensure_tables(n);
    PCfg cfg[8], h1; int na=0; parse_player("H1",&h1);
    { char buf[256]; snprintf(buf,sizeof buf,"%s",arms); for (char *t=strtok(buf,","); t && na<8; t=strtok(NULL,","))
        if (parse_player(t,&cfg[na++])){ fprintf(stderr,"unknown player %s\n",t); return 1; } }
    FILE *f=fopen(fout,"w"); if (!f){ fprintf(stderr,"cannot write %s\n",fout); return 1; }
    fprintf(f,"item,r,seat,trump,dealer_no_suited,base_score");
    for (int a=0;a<na;a++) fprintf(f,",score_%s,bid_%s,tricks_%s",cfg[a].name,cfg[a].name,cfg[a].name);
    fprintf(f,"\n");
    long ign[8]={0}, rejf[8]={0}, wor[8]={0}, exa[8]={0}, tcc[8]={0}, tcd[8]={0}, tcf[8]={0}; double cpu[8]={0};
    for (long i=first;i<first+items;i++){
        const int r=1+(int)(i%R), me=(int)((i/R)%n);
        Rng dg; rng_seed(&dg,mix64(mix64(seed,(uint64_t)i),0x57A7ULL));
        int wz=52+(int)rng_below(&dg,4), rest[NCARD-1], m=0, deck[NCARD];
        for (int c=0;c<NCARD;c++) if (c!=wz) rest[m++]=c;
        for (int a=m-1;a>0;a--){ int b=(int)rng_below(&dg,(uint32_t)(a+1)); int t=rest[a]; rest[a]=rest[b]; rest[b]=t; }
        if (uni) shuffle_deck(deck,&dg);
        else for (int k=0,j=0;k<NCARD;k++) deck[k]= k==n*r ? wz : rest[j++];
        const int fb=(int)rng_below(&dg,4);
        State s0; setup_round(&s0,n,r,deck,0,0,fb);
        const int nosuit=choose_trump(s0.hand[n-1],-1)<0;
        int sc[9];
        for (int a=-1;a<na;a++){
            const PCfg *pc[MAXN]; Rng pr[MAXN]; Rng *rp[MAXN];
            for (int j=0;j<n;j++){ pc[j]=(a>=0 && j==me)?&cfg[a]:&h1; rng_seed(&pr[j],mix64(mix64(seed^0x5DEECE66DULL,(uint64_t)i),(uint64_t)j)); rp[j]=&pr[j]; }
            State s=s0;
            if (a>=0){ g_mc_worlds=g_mc_constrained=g_mc_rejfail=g_mc_ignored=0; g_mc_exact=g_mc_tc_calls=g_mc_tc_draws=g_mc_tc_fail=0; }
            double t0=cpu_now();
            run_round(&s,pc,rp,NULL);
            if (a>=0){ cpu[a]+=cpu_now()-t0; ign[a]+=g_mc_ignored; rejf[a]+=g_mc_rejfail; wor[a]+=g_mc_worlds; exa[a]+=g_mc_exact;
                tcc[a]+=g_mc_tc_calls; tcd[a]+=g_mc_tc_draws; tcf[a]+=g_mc_tc_fail; }
            sc[a+1]=wiz_score(s.p.bid[me],s.p.won[me]);
            if (a<0) fprintf(f,"%ld,%d,%d,%d,%d,%d",i,r,me+1,s0.p.trump,nosuit,sc[0]);
            else fprintf(f,",%d,%d,%d",sc[a+1],s.p.bid[me],s.p.won[me]);
        }
        fprintf(f,"\n");
    }
    fclose(f);
    for (int a=0;a<na;a++)
        printf("%s: items=%ld cpu=%.1fs mc_worlds=%ld rejection_failed=%ld voids_ignored=%ld exact_void_deals=%ld trumpcond_worlds=%ld trumpcond_draws=%ld trumpcond_gave_up=%ld\n",
               cfg[a].name,items,cpu[a],wor[a],rejf[a],ign[a],exa[a],tcc[a],tcd[a],tcf[a]);
    return 0;
}
