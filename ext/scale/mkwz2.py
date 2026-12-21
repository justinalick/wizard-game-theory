#!/usr/bin/env python3
"""mkwz2.py -- builds wz2.c from wz_orig.c (a byte-identical copy of small/wz.c) by exact-string patches.
Changes (the traversal, best-response and baseline logic are untouched):
 1. per-root solving: env WZ_ROOT=q (suited upcard of rank q), =NR (Wizard upcard), =NR+1 (Jester upcard), unset = all roots.
    The upcard classes are independent subgames (every information set contains the upcard), so tables are per root.
 2. memory: no information-set list (iterator instead), 3 tables in `solve` (regret, current, average; the normalised
    average is written into the current-strategy table for evaluation and the current strategy is then recomputed from
    the regrets), 1-byte best-response stamps, no regret checkpoints. Strategy snapshots are written atomically.
 3. LCFR = DCFR(1,1,1) as in the original, with the discount merged into a per-player regret-matching pass over the
    player's own table blocks (same arithmetic, so the same trajectory as the original), cache-friendly average update.
    (--algo lcfr-w: iteration-weighted regret sums, equal in exact arithmetic; rounding at exactly tied decisions makes
    its trajectory differ.)
 4. card masks are 64-bit (decks above 32 cards), timing and peak-memory report, --ctarget (conditional NashConv target).
"""
import sys, re
src = open('wz_orig.c').read()
n_applied = 0
def rep(old, new, count=1):
    global src, n_applied
    c = src.count(old)
    if c != count:
        sys.exit("PATCH FAILED (found %d, expected %d): %r" % (c, count, old[:90]))
    src = src.replace(old, new); n_applied += 1

# ---- 64-bit masks
src = src.replace('uint32_t', 'cmask')
src = src.replace('1u<<', 'MB1<<')
rep('#define CTZ(x) __builtin_ctz(x)', '#define CTZ(x) __builtin_ctzll(x)')
rep('#define ALLC ((cmask)((1ull<<NC)-1))', '#define ALLC ((cmask)((1ull<<NC)-1))')
rep('#include "wizard.h"\n', '#include <errno.h>\n#include <sys/resource.h>\n#include <sys/stat.h>\n#include <unistd.h>\n#include "wizard.h"\ntypedef uint64_t cmask;\n#define MB1 ((cmask)1)\n')
rep('int legal=1;\n        for(int p=0;p<3;p++){ if(!((wiz_legal(HM[h[p]],t.led)>>c[p])&1)){ legal=0; break; } wiz_trick_play(&t,c[p]); if(p==1) *leg1|=1<<(s&3); }',
    'int legal=1;\n        for(int p=0;p<3;p++){ if(!((wiz_legal(HM[h[p]],t.led)>>c[p])&1)){ legal=0; break; } wiz_trick_play(&t,c[p]); if(p==1) *leg1|=1<<(s&3); }')

# ---- root selection
rep('static int NTH, NBR, WIZB=-1;', 'static int NTH, NBR, WIZB=-1, ROOT=-1, HASW=0; static double ROOTW=1.0;')
rep('''    for(int q=0;q<WIZ_NR;q++){ BRN[NBR]=(Branch){q,0,0,(double)WIZ_NS/NC}; NBR++; }
    if(WIZ_NW>0){ WIZB=NBR; for(int s=0;s<WIZ_NS;s++){ BRN[NBR]=(Branch){NSU,s,1,(double)WIZ_NW/NC}; NBR++; } }
    if(WIZ_NJ>0){ BRN[NBR]=(Branch){NSU+WIZ_NW,WIZ_NOTRUMP,0,(double)WIZ_NJ/NC}; NBR++; }''',
'''    ROOTW=0;
    for(int q=0;q<WIZ_NR;q++) if(ROOT<0||ROOT==q){ BRN[NBR]=(Branch){q,0,0,(double)WIZ_NS/NC}; NBR++; ROOTW+=(double)WIZ_NS/NC; }
    if(WIZ_NW>0 && (ROOT<0||ROOT==WIZ_NR)){ HASW=1; WIZB=NBR; ROOTW+=(double)WIZ_NW/NC; for(int s=0;s<WIZ_NS;s++){ BRN[NBR]=(Branch){NSU,s,1,(double)WIZ_NW/NC}; NBR++; } }
    if(WIZ_NJ>0 && (ROOT<0||ROOT==WIZ_NR+1)){ BRN[NBR]=(Branch){NSU+WIZ_NW,WIZ_NOTRUMP,0,(double)WIZ_NJ/NC}; NBR++; ROOTW+=(double)WIZ_NJ/NC; }
    if(NBR==0){ fprintf(stderr,"WZ_ROOT=%d: no such root\\n",ROOT); exit(1); }''')
rep('long o=0; OFF_NAME=o; if(WIZ_NW>0) o+=(long)NTH*WIZ_NS;', 'long o=0; OFF_NAME=o; if(HASW) o+=(long)NTH*WIZ_NS;')
# ---- no infoset list
rep('''    NIS=0; if(WIZ_NW>0) NIS+=NTH; for(int k=0;k<NP;k++) NIS+=(long)NBR*PWB[k]*NTH;''', '''    NIS=0; if(HASW) NIS+=NTH; for(int k=0;k<NP;k++) NIS+=(long)NBR*PWB[k]*NTH;''')
rep('''    ISL=malloc(sizeof(IS)*NIS); long n=0;
    if(WIZ_NW>0) for(int th=0;th<NTH;th++) ISL[n++]=(IS){off_name(th),WIZ_NS,(1<<WIZ_NS)-1,NP-1,0};
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[k];pre++) for(int th=0;th<NTH;th++)
        ISL[n++]=(IS){off_bid(B,k,pre,th),NB1,(1<<NB1)-1,k,1};
#if R==2
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++) for(int prev=0;prev<PWT[k];prev++) for(int th=0;th<NTH;th++)
        ISL[n++]=(IS){off_play(B,bc,k,prev,th),2,LEGP[k][prev*NTH+th],k,2};
#endif
    brstamp=calloc(STOT,sizeof(int)); brchoice=calloc(STOT,1);
}''', '''}
/* information-set iterator: same order as the list of the original solver (name, bid by seat, play by seat) */
typedef struct { int lvl,k,go; long j,nj,m,nm; } ISit;
static inline ISit is_init(void){ ISit t; t.lvl=-1; t.k=0; t.go=1; t.j=0; t.nj=0; t.m=0; t.nm=1; return t; }
static inline int is_next(ISit *t,IS *I){
    while(t->j>=t->nj){
        if(t->lvl<0){ t->lvl=0; t->j=0; t->nj=HASW?NTH:0; continue; }
        if(t->lvl==0){ t->lvl=1; t->k=0; t->j=0; t->nj=(long)NBR*PWB[0]*NTH; continue; }
        if(t->lvl==1){ if(t->k+1<NP){ t->k++; t->j=0; t->nj=(long)NBR*PWB[t->k]*NTH; continue; }
#if R==2
            t->lvl=2; t->k=0; t->j=0; t->nj=(long)NBR*NBC*PWT[0]*NTH; t->m=0; t->nm=(long)PWT[0]*NTH; continue;
#else
            return 0;
#endif
        }
#if R==2
        if(t->k+1<NP){ t->k++; t->j=0; t->nj=(long)NBR*NBC*PWT[t->k]*NTH; t->m=0; t->nm=(long)PWT[t->k]*NTH; continue; }
#endif
        return 0;
    }
    if(t->lvl==0) *I=(IS){OFF_NAME+t->j*WIZ_NS,WIZ_NS,(1<<WIZ_NS)-1,NP-1,0};
    else if(t->lvl==1) *I=(IS){OFF_BID[t->k]+t->j*NB1,NB1,(1<<NB1)-1,(uint8_t)t->k,1};
#if R==2
    else { *I=(IS){OFF_PLAY[t->k]+t->j*2,2,LEGP[t->k][t->m],(uint8_t)t->k,2}; if(++t->m==t->nm) t->m=0; }
#endif
    t->j++; return 1;
}
#define FORIS for(ISit I_t=is_init(); I_t.go; I_t.go=0) for(IS I_s, *I=&I_s; is_next(&I_t,I); )
static void br_alloc(void){ if(!brstamp){ brstamp=calloc(STOT,1); brchoice=calloc(STOT,1); } }''')
rep('static IS *ISL; static long NIS;\nstatic int *brstamp; static signed char *brchoice; static int brcur=0;',
    'static long NIS;\nstatic uint8_t *brstamp; static signed char *brchoice; static const uint8_t brcur=1;')
# remove the tie-break convention (not used here)
i0 = src.index('#if NP==3 && R==2\nstatic void deal_rel_flags(void);'); i1 = src.index('/* ---------------- traversal ---------------- */')
src = src[:i0] + src[i1:]; n_applied += 1
rep('''#if NP==3 && R==2
    if(getenv("WZ_TIEBREAK")) apply_tiebreak(atoi(getenv("WZ_TIEBREAK")));
#endif
''', '')
src = src.replace('for(long i=0;i<NIS;i++){ IS *I=&ISL[i];', 'FORIS {')
assert 'ISL' not in src, "ISL still referenced"
# best-response stamps: cleared per call
rep('    brcur++; return traverse(&c,vroot); }', '    br_alloc(); memset(brstamp,0,STOT); return traverse(&c,vroot); }')
# ---- HASW instead of WIZ_NW>0 where name information sets are meant
rep('    if(WIZ_NW>0) for(int th=0;th<NTH;th++) for(int s=0;s<WIZ_NS;s++) avg[off_name(th)+s]+=w*cur[off_name(th)+s];',
    '    if(HASW) for(int th=0;th<NTH;th++) for(int s=0;s<WIZ_NS;s++) avg[off_name(th)+s]+=w*cur[off_name(th)+s];')
rep('        if(L==0 && !(WIZ_NW>0 && p==NP-1)) continue;', '        if(L==0 && !(HASW && p==NP-1)) continue;')
rep('    if(WIZ_NW>0) for(int th=0;th<NTH;th++){ double bs[WIZ_NS], best=-1e300; int ok=1;', '    if(HASW) for(int th=0;th<NTH;th++){ double bs[WIZ_NS], best=-1e300; int ok=1;')
rep('    if(WIZ_NW>0) for(int th=0;th<NTH;th++){ if(!consistent(TW,th,NULL,0)) continue; long o=off_name(th); double rr=reachI?reachI[o]:0;',
    '    if(HASW) for(int th=0;th<NTH;th++){ if(!consistent(TW,th,NULL,0)) continue; long o=off_name(th); double rr=reachI?reachI[o]:0;')
rep('    if(WIZ_NW>0) for(int th=0;th<NTH;th++) if(consistent(TW,th,NULL,0)){ nis[0][NP-1]++; nis_full[0][NP-1]++; }',
    '    if(HASW) for(int th=0;th<NTH;th++) if(consistent(TW,th,NULL,0)){ nis[0][NP-1]++; nis_full[0][NP-1]++; }')
# ---- table files carry the root
rep('int hdr[8]={0x57495A31,WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NP,R,ZS};', 'int hdr[8]={0x57495A32,WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NP,R,ROOT};')
rep('''static void save_table(const char *fn,const double *S){ FILE *f=fopen(fn,"wb"); if(!f){ perror(fn); exit(1); }
    int hdr[8]={0x57495A32,WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NP,R,ROOT}; fwrite(hdr,sizeof hdr,1,f); fwrite(&STOT,sizeof STOT,1,f);
    fwrite(S,sizeof(double),STOT,f); fclose(f); }''', r'''static void save_table(const char *fn,const double *S){
    struct stat st;
    if(lstat(fn,&st)==0){
        if(!S_ISREG(st.st_mode)){ fprintf(stderr,"%s: strategy destination must be a regular file\n",fn); exit(1); }
    } else if(errno!=ENOENT){ perror(fn); exit(1); }

    const char *slash=strrchr(fn,'/');
    size_t dirlen=slash?(size_t)(slash-fn+1):0;
    char tmp[dirlen+sizeof ".wz2-strategy.XXXXXX"];
    memcpy(tmp,fn,dirlen);
    strcpy(tmp+dirlen,".wz2-strategy.XXXXXX");
    int fd=mkstemp(tmp);
    if(fd<0){ perror(tmp); exit(1); }
    mode_t um=umask(0); umask(um);              /* mkstemp creates mode 0600; give the file the mode fopen gave it */
    if(fchmod(fd,0666&~um)!=0){ perror(tmp); close(fd); unlink(tmp); exit(1); }
    FILE *f=fdopen(fd,"wb");
    if(!f){ perror(tmp); close(fd); unlink(tmp); exit(1); }

    int hdr[8]={0x57495A32,WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NP,R,ROOT};
    int ok=fwrite(hdr,sizeof hdr,1,f)==1 && fwrite(&STOT,sizeof STOT,1,f)==1
        && fwrite(S,sizeof(double),STOT,f)==(size_t)STOT;
    if(!ok) perror(tmp);
    if(fclose(f)!=0){ if(ok) perror(tmp); ok=0; }
    if(ok){
        if(rename(tmp,fn)==0) return;
        perror(fn);
    }
    unlink(tmp);
    exit(1);
}''')
rep('if(hdr[0]!=0x57495A31||hdr[1]!=WIZ_NS||hdr[2]!=WIZ_NR||hdr[3]!=WIZ_NW||hdr[4]!=WIZ_NJ||hdr[5]!=NP||hdr[6]!=R||st!=STOT)',
    'if(hdr[0]!=0x57495A32||hdr[1]!=WIZ_NS||hdr[2]!=WIZ_NR||hdr[3]!=WIZ_NW||hdr[4]!=WIZ_NJ||hdr[5]!=NP||hdr[6]!=R||hdr[7]!=ROOT||st!=STOT)')
# ---- CFR: weighted regret increments
rep('    double *reg;                 /* M_CFR: regrets of the traverser are incremented */',
    '    double *reg; double rw;      /* M_CFR: regrets of the traverser are incremented by rw x instantaneous regret */')
rep('                  double *r=cx->reg+off; for(int a=0;a<nact;a++) if((legal>>a)&1) r[a]+=qv[a]-v; return v; }',
    '                  double *r=cx->reg+off; double rw=cx->rw; for(int a=0;a<nact;a++) if((legal>>a)&1) r[a]+=rw*(qv[a]-v); return v; }')
# ---- per-player regret matching and cache-friendly average update
rep('static void avg_update(const double *cur,double *avg,double w){   /* avg += w * (own reach) * cur, for every player */',
'''static inline void rm_row(const double *r,double *c,int nact){ double s=0; for(int a=0;a<nact;a++) if(r[a]>0) s+=r[a];
    for(int a=0;a<nact;a++) c[a]=(s>0)?(r[a]>0?r[a]/s:0):1.0/nact; }
/* regret matching for player p over his own table blocks: same arithmetic as post_regrets (all of the player's regrets
   times `scale`, the DCFR(1,1,1) discount t/(t+1); scale 1 = no discount) followed by rm_strategy(reg,cur,p) */
static void rm_player(double *reg,double *cur,int p,double scale){
    if(HASW && p==NP-1) for(int th=0;th<NTH;th++){ double *r=reg+off_name(th); if(scale!=1.0) for(int a=0;a<WIZ_NS;a++) r[a]*=scale; rm_row(r,cur+off_name(th),WIZ_NS); }
    { long nb=(long)NBR*PWB[p]*NTH; double *r=reg+OFF_BID[p]; double *c=cur+OFF_BID[p];
      for(long j=0;j<nb;j++,r+=NB1,c+=NB1){ if(scale!=1.0) for(int a=0;a<NB1;a++) r[a]*=scale; rm_row(r,c,NB1); } }
#if R==2
    { long np=(long)NBR*NBC*PWT[p]*NTH, nm=(long)PWT[p]*NTH, m=0; double *r=reg+OFF_PLAY[p]; double *c=cur+OFF_PLAY[p]; const uint8_t *lg=LEGP[p];
      for(long j=0;j<np;j++,r+=2,c+=2){ int legal=lg[m]; if(++m==nm) m=0;
        if(scale!=1.0){ r[0]*=scale; r[1]*=scale; }
        if(legal==3){ double r0=r[0]>0?r[0]:0, r1=r[1]>0?r[1]:0, s=r0+r1; if(s>0){ c[0]=r0/s; c[1]=r1/s; } else { c[0]=0.5; c[1]=0.5; } }
        else { c[0]=(legal==1); c[1]=(legal==2); } } }
#endif
}
static void avg_update(const double *cur,double *avg,double w){   /* avg += w * (own reach) * cur, for every player */''')
rep('''        for(int th=0;th<NTH;th++){ double orr=(BRN[B].wiz && p==NP-1)?cur[off_name(th)+BRN[B].trump]:1.0;
            orr*=cur[off_bid(B,p,pre,th)+bp]; if(orr==0) continue; double ww=w*orr;
            for(int prev=0;prev<PWT[p];prev++){ long o=off_play(B,bc,p,prev,th); avg[o]+=ww*cur[o]; avg[o+1]+=ww*cur[o+1]; } } }''',
'''        double ww[NTHMAX]; int any=0;
        for(int th=0;th<NTH;th++){ double orr=(BRN[B].wiz && p==NP-1)?cur[off_name(th)+BRN[B].trump]:1.0;
            orr*=cur[off_bid(B,p,pre,th)+bp]; ww[th]=w*orr; any|=(orr!=0); }
        if(!any) continue;
        for(int prev=0;prev<PWT[p];prev++){ long o=off_play(B,bc,p,prev,0); const double *c=cur+o; double *a=avg+o;
            for(int th=0;th<NTH;th++) if(ww[th]!=0){ a[2*th]+=ww[th]*c[2*th]; a[2*th+1]+=ww[th]*c[2*th+1]; } } }''')
open('wz2_stage1.c','w').write(src)
print("stage 1 patches applied:", n_applied)

# ======================= stage 2: solve command, reports =======================
i0 = src.index('static int cmd_solve(int argc,char **argv){'); i1 = src.index('static int cmd_eval(int argc,char **argv){')
new_solve = r'''static double maxrss_mb(void){ struct rusage ru; getrusage(RUSAGE_SELF,&ru); return ru.ru_maxrss/1024.0; }
/* solve: CFR with alternating updates on the selected root(s).  Three tables (regret, current, average).
   --algo lcfr       iteration-weighted regret sums and iteration-weighted average (linear CFR; default)
   --algo lcfr-orig  DCFR(1,1,1) exactly as in the original solver (discount pass); cfr, cfr+, dcfr as in the original
   --ctarget x       stop at the first evaluation with NashConv <= x * (probability of the selected roots)
   --evalevery n --evalfrom n0   exact evaluation (values + best responses, 6 traversals) every n iterations from n0 on
   --save            write the final average strategy to OUT.avg.strat */
static int cmd_solve(int argc,char **argv){
    int iters=atoi(arg(argc,argv,"--iters","1000")), evalevery=atoi(arg(argc,argv,"--evalevery","50")), evalfrom=atoi(arg(argc,argv,"--evalfrom","0"));
    const char *an=arg(argc,argv,"--algo","lcfr"); Algo al={1,1.5,0,1}; int lin=0;
    if(!strcmp(an,"cfr")){ al.algo=0; al.gamma=0; } else if(!strcmp(an,"cfr+")){ al.algo=1; al.gamma=1; }
    else if(!strcmp(an,"dcfr")){ al.algo=2; al.alpha=1.5; al.beta=0; al.gamma=2; }
    else if(!strcmp(an,"lcfr")){ lin=2; al.algo=0; al.gamma=1; }        /* DCFR(1,1,1): discount t/(t+1) merged into the regret-matching pass */
    else if(!strcmp(an,"lcfr-w")){ lin=1; al.algo=0; al.gamma=1; }      /* iteration-weighted regret sums (same in exact arithmetic) */
    else if(!strcmp(an,"lcfr-orig")){ al.algo=2; al.alpha=1; al.beta=1; al.gamma=1; }   /* the original's separate discount pass */
    else { fprintf(stderr,"unknown algo\n"); return 1; }
    double target=atof(arg(argc,argv,"--target","0")), ctarget=atof(arg(argc,argv,"--ctarget","0")); if(ctarget>0) target=ctarget*ROOTW;
    const char *out=arg(argc,argv,"--out","run"); int save=flag(argc,argv,"--save");
    double *reg=calloc(STOT,sizeof(double)), *cur=malloc(sizeof(double)*STOT), *avg=calloc(STOT,sizeof(double));
    if(!reg||!cur||!avg){ fprintf(stderr,"out of memory\n"); return 1; }
    char fn[512]; rm_strategy(reg,cur,-1);
    snprintf(fn,sizeof fn,"%s.log.csv",out); FILE *lg=fopen(fn,"w"); if(!lg){ perror(fn); return 1; }
    fprintf(lg,"iter,cpu_sec,cpu_cfr,cpu_maint,cpu_eval,nc_avg,nc_avg_conditional"); for(int p=0;p<NP;p++) fprintf(lg,",v%d",p); for(int p=0;p<NP;p++) fprintf(lg,",gain%d",p); fprintf(lg,"\n");
    double t_cfr=0,t_maint=0,t_eval=0,c0=cpu(); NCres ra; memset(&ra,0,sizeof ra); ra.nc=-1; int done=0,last=0,nev=0;
    for(int it=1;it<=iters && !done;it++){
        for(int p=0;p<NP;p++){ double a=cpu(); Ctx c; memset(&c,0,sizeof c); c.mode=M_CFR; c.trav=p; c.reg=reg; c.rw=(lin==1)?(double)it:1.0; for(int i=0;i<NP;i++) c.S[i]=cur;
            traverse(&c,NULL); double b=cpu(); t_cfr+=b-a;
            if(!lin) post_regrets(reg,p,it,&al);
            rm_player(reg,cur,p,(lin==2)?(double)it/((double)it+1.0):1.0); t_maint+=cpu()-b; }
        { double a=cpu(); avg_update(cur,avg,pow((double)it,al.gamma)); t_maint+=cpu()-a; }
        if((it>=evalfrom && it%evalevery==0) || it==iters){
            double a=cpu(); normalize_table(avg,cur); ra=nashconv1(cur); last=it; nev++;
            if(ra.nc<=target || it==iters){ done=1; if(save){ snprintf(fn,sizeof fn,"%s.avg.strat",out); save_table(fn,cur); } }
            for(int p=0;p<NP;p++) rm_player(reg,cur,p,1.0);      /* restore the current strategy from the regrets */
            t_eval+=cpu()-a; double cs=cpu()-c0;
            fprintf(lg,"%d,%.2f,%.2f,%.2f,%.2f,%.8f,%.8f",it,cs,t_cfr,t_maint,t_eval,ra.nc,ra.nc/ROOTW); for(int p=0;p<NP;p++) fprintf(lg,",%.6f",ra.v[p]); for(int p=0;p<NP;p++) fprintf(lg,",%.8f",ra.br[p]-ra.v[p]); fprintf(lg,"\n"); fflush(lg);
            printf("root %d it %5d cpu %7.1fs (cfr %.1f maint %.1f eval %.1f)  nc %.6f  conditional %.6f  v=",ROOT,it,cs,t_cfr,t_maint,t_eval,ra.nc,ra.nc/ROOTW); for(int p=0;p<NP;p++) printf("%.4f ",ra.v[p]/ROOTW); printf("\n"); fflush(stdout);
        }
    }
    fclose(lg); snprintf(fn,sizeof fn,"%s.result.json",out); FILE *f=fopen(fn,"w");
    fprintf(f,"{\"deck\":[%d,%d,%d,%d],\"cards\":%d,\"root\":%d,\"root_weight\":%.12f,\"algo\":\"%s\",\"iters\":%d,\"evaluations\":%d,\"target\":%.8f,\"reached\":%d,\"nashconv\":%.10f,\"nashconv_conditional\":%.10f,\"value\":[",
        WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NC,ROOT,ROOTW,an,last,nev,target,(int)(ra.nc<=target),ra.nc,ra.nc/ROOTW);
    for(int p=0;p<NP;p++) fprintf(f,"%s%.10f",p?",":"",ra.v[p]); fprintf(f,"],\"br_gain\":["); for(int p=0;p<NP;p++) fprintf(f,"%s%.10f",p?",":"",ra.br[p]-ra.v[p]);
    fprintf(f,"],\"cpu_cfr\":%.2f,\"cpu_maint\":%.2f,\"cpu_eval\":%.2f,\"cpu_total\":%.2f,\"maxrss_MB\":%.0f,\"table_entries\":%ld,\"table_infosets\":%ld}\n",t_cfr,t_maint,t_eval,cpu()-c0,maxrss_mb(),STOT,NIS); fclose(f);
    printf("final: root %d iterations %d NashConv contribution %.8f (conditional %.8f) target %s\n",ROOT,last,ra.nc,ra.nc/ROOTW,(ra.nc<=target)?"reached":"NOT reached"); return 0;
}

'''
src = src[:i0] + new_solve + src[i1:]; n_applied += 1
rep('NCres r=nashconv(Sp); printf("{\\"nashconv\\":%.8f,\\"value\\":[",r.nc);',
    'NCres r=nashconv(Sp); printf("{\\"root\\":%d,\\"root_weight\\":%.12f,\\"nashconv\\":%.8f,\\"value\\":[",ROOT,ROOTW,r.nc);')
# PIMC: optionally keep the plain-PIMC table of the Bayesian run; cheaper tie averaging (x/1 and x/2 are exact, so results are bit-identical)
rep('pimc_pass(acc,NULL,NULL); argmax_table(acc,S0); pimc_pass(acc,S0,ws); argmax_table(acc,S); long nfb=0;',
    'pimc_pass(acc,NULL,NULL); argmax_table(acc,S0); { const char *p0=arg(argc,argv,"--pimc",NULL); if(p0) save_table(p0,S0); } pimc_pass(acc,S0,ws); argmax_table(acc,S); long nfb=0;')
rep('    for(int p=0;p<3;p++) r.v[p]/=cnt; return r; }', '    if(cnt==2){ for(int p=0;p<3;p++) r.v[p]*=0.5; } else if(cnt>2){ for(int p=0;p<3;p++) r.v[p]/=cnt; } return r; }')
rep('    init_all();\n', '    if(getenv("WZ_ROOT")) ROOT=atoi(getenv("WZ_ROOT"));\n    init_all();\n')
rep('printf("{\\"NS\\":%d,\\"NR\\":%d,\\"NW\\":%d,\\"NJ\\":%d,\\"cards\\":%d,', 'printf("{\\"root\\":%d,\\"root_weight\\":%.12f,\\"NS\\":%d,\\"NR\\":%d,\\"NW\\":%d,\\"NJ\\":%d,\\"cards\\":%d,')
rep('        WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NC,NP,R,ZS,nd,NDEALS,NTH,NH,NBR,STOT,NIS); return 0; }', '        ROOT,ROOTW,WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NC,NP,R,ZS,nd,NDEALS,NTH,NH,NBR,STOT,NIS); return 0; }')

# ======================= stage 3: optional fast terminal evaluation (env WZ_FAST=1) =======================
rep('static double choose(int n,int k){', r"""/* Fast terminal evaluation (WZ_FAST=1).  For the traverser's last card x in position pos, the opponents' cards (y,z) for
   which x wins the last trick are grouped: all y with the same set Z(y) of winning z form one term (Y,Z), and
   A(x) = sum over terms of [ sum_{y in Y} qj[y] * sum_{z in Z} qk[z] - sum_{c in Y and Z} qj[c]*qk[c] ].
   Cards are ordered Jesters, non-trump suits, trump suit, Wizards, in which every such set is a few intervals, so the
   sums are differences of prefix sums.  The terms are derived at start-up from wiz_trick_winner (no hand-written case
   analysis) and `leaftest` compares the two evaluations on random inputs. */
static int FASTLEAF=0;
#if NP==3
#define FMAXRUN 8
typedef struct { uint8_t n[3]; uint8_t lo[3][FMAXRUN], hi[3][FMAXRUN]; } FTerm;
static FTerm *FT[WIZ_NS+1][3][NC]; static int NFT[WIZ_NS+1][3][NC]; static int FPERM[WIZ_NS+1][NC], FPOS[WIZ_NS+1][NC];
static int f_runs(cmask pm,uint8_t *lo,uint8_t *hi){ int n=0,i=0; while(i<NC){ if((pm>>i)&1){ int j=i; while(j<NC && ((pm>>j)&1)) j++;
        if(n>=FMAXRUN){ fprintf(stderr,"FMAXRUN too small\n"); exit(1); } lo[n]=(uint8_t)i; hi[n]=(uint8_t)j; n++; i=j; } else i++; } return n; }
static void fast_init(void){
    for(int ti=0;ti<=WIZ_NS;ti++){ int tr=ti-1, n=0;
        for(int c=NSU+WIZ_NW;c<NC;c++) FPERM[ti][n++]=c;
        for(int su=0;su<WIZ_NS;su++) if(su!=tr) for(int r=0;r<WIZ_NR;r++) FPERM[ti][n++]=su*WIZ_NR+r;
        if(tr>=0) for(int r=0;r<WIZ_NR;r++) FPERM[ti][n++]=tr*WIZ_NR+r;
        for(int c=NSU;c<NSU+WIZ_NW;c++) FPERM[ti][n++]=c;
        for(int i=0;i<NC;i++) FPOS[ti][FPERM[ti][i]]=i;
        for(int pos=0;pos<3;pos++) for(int x=0;x<NC;x++){
            static cmask Mz[NC]; static FTerm tmp[NC]; char done[NC]; int nt=0; memset(done,0,sizeof done);
            for(int y=0;y<NC;y++){ Mz[y]=0; if(y==x) continue;
                for(int z=0;z<NC;z++){ if(z==x) continue; int cs[3]; cs[pos]=x; cs[(pos+1)%3]=y; cs[(pos+2)%3]=z; wiz_trick t; wiz_trick_init(&t);
                    for(int i=0;i<3;i++) wiz_trick_play(&t,cs[i]);
                    if(wiz_trick_winner(&t,tr)==pos) Mz[y]|=MB1<<FPOS[ti][z]; } }
            for(int y=0;y<NC;y++){ if(y==x||done[y]||Mz[y]==0) continue; cmask Y=0;
                for(int y2=y;y2<NC;y2++) if(y2!=x && !done[y2] && Mz[y2]==Mz[y]){ Y|=MB1<<FPOS[ti][y2]; done[y2]=1; }
                FTerm *f=&tmp[nt++]; f->n[0]=(uint8_t)f_runs(Y,f->lo[0],f->hi[0]); f->n[1]=(uint8_t)f_runs(Mz[y],f->lo[1],f->hi[1]); f->n[2]=(uint8_t)f_runs(Y&Mz[y],f->lo[2],f->hi[2]); }
            NFT[ti][pos][x]=nt; FT[ti][pos][x]=malloc(sizeof(FTerm)*(nt?nt:1)); memcpy(FT[ti][pos][x],tmp,sizeof(FTerm)*nt); } }
}
static inline double f_sum(const double *P,const FTerm *f,int s){ double v=0; for(int r=0;r<f->n[s];r++) v+=P[f->hi[s][r]]-P[f->lo[s][r]]; return v; }
#endif
static double choose(int n,int k){""")
rep("""    double tab[NNIB][16];
    for(int n=0;n<NNIB;n++){ tab[n][0]=0;""", """    if(FASTLEAF){ const int *pm=FPERM[trump+1]; double PJ[NC+1],PK[NC+1],PP[NC+1]; PJ[0]=0; PK[0]=0; PP[0]=0;
        for(int a=0;a<NC;a++){ int c=pm[a]; PJ[a+1]=PJ[a]+qj[c]; PK[a+1]=PK[a]+qk[c]; PP[a+1]=PP[a]+qj[c]*qk[c]; }
        double dU=Uw-Ul;
        for(cmask mx=live;mx;mx&=mx-1){ int x=CTZ(mx);
            double T=(Sj-qj[x])*(Sk-qk[x])-(P-qj[x]*qk[x]); double A=0; const FTerm *f=FT[trump+1][pos][x];
            for(int a=NFT[trump+1][pos][x];a>0;a--,f++){ double sy=f_sum(PJ,f,0); if(sy==0) continue; double sz=f_sum(PK,f,1); if(sz==0) continue; A+=sy*sz-f_sum(PP,f,2); }
            out[x]=cw*(Ul*T+dU*A); }
        return; }
    double tab[NNIB][16];
    for(int n=0;n<NNIB;n++){ tab[n][0]=0;""")
rep('    if(getenv("WZ_ROOT")) ROOT=atoi(getenv("WZ_ROOT"));\n    init_all();\n', """    if(getenv("WZ_ROOT")) ROOT=atoi(getenv("WZ_ROOT"));
    init_all();
#if NP==3
    fast_init(); if(getenv("WZ_FAST")) FASTLEAF=atoi(getenv("WZ_FAST"));
    if(argc>1 && !strcmp(argv[1],"leaftest")){   /* fast against mask-based terminal evaluation on random inputs */
        int ntr=argc>2?atoi(argv[2]):200000; double worst=0; long nterm=0,nrun=0,nx=0; rseed(12345);
        for(int ti=0;ti<=WIZ_NS;ti++) for(int pos=0;pos<3;pos++) for(int x=0;x<NC;x++){ nx++; nterm+=NFT[ti][pos][x]; for(int a=0;a<NFT[ti][pos][x];a++) for(int s=0;s<3;s++) nrun+=FT[ti][pos][x][a].n[s]; }
        for(int trial=0;trial<ntr;trial++){ Ctx c; memset(&c,0,sizeof c); c.mode=M_EVAL; c.trav=(int)(rnd64()%3); int B=(int)(rnd64()%NBR), bc=(int)(rnd64()%NBC), leader=(int)(rnd64()%3);
            int tr[3]={0,0,0}; tr[leader]=1; cmask pub=0; while(__builtin_popcountll(pub)<4) pub|=MB1<<(rnd64()%NC);
            double qa[3][NC]; const double *qq[3]; double dens=rndu(); for(int p=0;p<3;p++){ for(int k=0;k<NC;k++) qa[p][k]=(rndu()<dens)?rndu():0.0; qq[p]=qa[p]; }
            double o0[NC],o1[NC]; FASTLEAF=0; leaf_eval(&c,B,bc,leader,tr,pub,qq,o0); FASTLEAF=1; leaf_eval(&c,B,bc,leader,tr,pub,qq,o1);
            double mx=0,df=0; for(int k=0;k<NC;k++){ if(fabs(o0[k])>mx) mx=fabs(o0[k]); if(fabs(o0[k]-o1[k])>df) df=fabs(o0[k]-o1[k]); }
            if(mx>0 && df/mx>worst) worst=df/mx; }
        printf("{\\"leaftest_trials\\":%d,\\"max_relative_difference\\":%.3e,\\"terms_per_card\\":%.3f,\\"intervals_per_card\\":%.3f,\\"result\\":\\"%s\\"}\\n",ntr,worst,(double)nterm/nx,(double)nrun/nx,worst<1e-11?"OK":"FAILED");
        return worst<1e-11?0:1; }
#endif
""")

# ======================= stage 4: current-strategy evaluation, symmetric trump naming (WZ_SYMNAME=1) =======================
rep('static inline void rm_row(const double *r,double *c,int nact){', r"""/* WZ_SYMNAME=1: the dealer's naming probabilities are averaged over suits that are interchangeable given his hand (two suits
   in which he holds the same set of ranks, in particular two suits he does not hold).  Swapping two such suits is an
   automorphism of the game that fixes his information set, so this only selects profiles that respect that symmetry. */
static int SYMNAME=0;
static void sym_name_row(int th,double *c){
    int sig[WIZ_NS]; for(int s=0;s<WIZ_NS;s++) sig[s]=0;
    if(THA[th]<NSU) sig[wiz_suit(THA[th])]|=1<<wiz_rank(THA[th]);
    if(THB[th]>=0 && THB[th]<NSU) sig[wiz_suit(THB[th])]|=1<<wiz_rank(THB[th]);
    double o[WIZ_NS];
    for(int s=0;s<WIZ_NS;s++){ double a=0; int n=0; for(int s2=0;s2<WIZ_NS;s2++) if(sig[s2]==sig[s]){ a+=c[s2]; n++; } o[s]=a/n; }
    for(int s=0;s<WIZ_NS;s++) c[s]=o[s];
}
static inline void rm_row(const double *r,double *c,int nact){""")
rep('if(scale!=1.0) for(int a=0;a<WIZ_NS;a++) r[a]*=scale; rm_row(r,cur+off_name(th),WIZ_NS); }',
    'if(scale!=1.0) for(int a=0;a<WIZ_NS;a++) r[a]*=scale; rm_row(r,cur+off_name(th),WIZ_NS); if(SYMNAME) sym_name_row(th,cur+off_name(th)); }')
rep(r"""    const char *out=arg(argc,argv,"--out","run"); int save=flag(argc,argv,"--save");""",
    r"""    const char *out=arg(argc,argv,"--out","run"); int save=flag(argc,argv,"--save"), evalcur=flag(argc,argv,"--evalcur"); const char *prof="avg";""")
rep(r"""for(int p=0;p<NP;p++) fprintf(lg,",gain%d",p); fprintf(lg,"\n");
    double t_cfr=0""", r"""for(int p=0;p<NP;p++) fprintf(lg,",gain%d",p); fprintf(lg,",nc_cur\n");
    NCres rc; memset(&rc,0,sizeof rc); rc.nc=-1;
    double t_cfr=0""")
rep(r"""            double a=cpu(); normalize_table(avg,cur); ra=nashconv1(cur); last=it; nev++;
            if(ra.nc<=target || it==iters){ done=1; if(save){ snprintf(fn,sizeof fn,"%s.avg.strat",out); save_table(fn,cur); } }
            for(int p=0;p<NP;p++) rm_player(reg,cur,p,1.0);      /* restore the current strategy from the regrets */""",
    r"""            double a=cpu(); last=it; nev++; snprintf(fn,sizeof fn,"%s.avg.strat",out);
            if(evalcur){ rc=nashconv1(cur); if(rc.nc<=target){ done=1; prof="cur"; ra=rc; if(save) save_table(fn,cur); } }   /* the current strategy as the profile */
            if(!done){ normalize_table(avg,cur); ra=nashconv1(cur);
                if(ra.nc<=target || it==iters){ done=1; if(evalcur && rc.nc<ra.nc){ prof="cur"; } else if(save) save_table(fn,cur); }
                for(int p=0;p<NP;p++) rm_player(reg,cur,p,1.0);      /* restore the current strategy from the regrets */
                if(done && !strcmp(prof,"cur")){ ra=rc; if(save) save_table(fn,cur); } }""")
rep(r"""for(int p=0;p<NP;p++) fprintf(lg,",%.8f",ra.br[p]-ra.v[p]); fprintf(lg,"\n"); fflush(lg);""",
    r"""for(int p=0;p<NP;p++) fprintf(lg,",%.8f",ra.br[p]-ra.v[p]); fprintf(lg,",%.8f\n",rc.nc); fflush(lg);""")
rep(r"""printf("root %d it %5d cpu %7.1fs (cfr %.1f maint %.1f eval %.1f)  nc %.6f  conditional %.6f  v=",ROOT,it,cs,t_cfr,t_maint,t_eval,ra.nc,ra.nc/ROOTW);""",
    r"""printf("root %d it %5d cpu %7.1fs (cfr %.1f maint %.1f eval %.1f)  nc %.6f  conditional %.6f  nc_cur %.6f  v=",ROOT,it,cs,t_cfr,t_maint,t_eval,ra.nc,ra.nc/ROOTW,rc.nc);""")
rep(r"""    fprintf(f,"{\"deck\":[%d,%d,%d,%d],\"cards\":%d,\"root\":%d,""", r"""    fprintf(f,"{\"profile\":\"%s\",\"fast_leaf\":%d,\"symmetric_naming\":%d,",prof,FASTLEAF,SYMNAME);
    fprintf(f,"\"deck\":[%d,%d,%d,%d],\"cards\":%d,\"root\":%d,""")
rep(r"""fprintf(f,"\"deck\":[%d,%d,%d,%d],\"cards\":%d,\"root\":%d,\"root_weight\":%.12f,\"algo\":\"%s\",\"iters\":%d,\"evaluations\":%d,\"target\":%.8f,\"reached\":%d,\"nashconv\":%.10f,\"nashconv_conditional\":%.10f,\"value\":[",""",
    r"""fprintf(f,"\"deck\":[%d,%d,%d,%d],\"cards\":%d,\"root\":%d,\"root_weight\":%.12f,\"algo\":\"%s\",\"iters\":%d,\"evaluations\":%d,\"target\":%.8f,\"reached\":%d,\"nashconv\":%.10f,\"nashconv_conditional\":%.10f,\"value\":[",""".replace('fprintf(f,"\\"deck','fprintf(f,"\\"deck'))
rep(r"""    fast_init(); if(getenv("WZ_FAST")) FASTLEAF=atoi(getenv("WZ_FAST"));""", r"""    fast_init(); if(getenv("WZ_FAST")) FASTLEAF=atoi(getenv("WZ_FAST"));
    if(getenv("WZ_SYMNAME")) SYMNAME=atoi(getenv("WZ_SYMNAME"));""")

# ======================= stage 5: --noeval (timing runs without any evaluation) =======================
rep(r"""evalcur=flag(argc,argv,"--evalcur"); const char *prof="avg";""", r"""evalcur=flag(argc,argv,"--evalcur"), noeval=flag(argc,argv,"--noeval"); const char *prof="avg";""")
rep(r"""        if((it>=evalfrom && it%evalevery==0) || it==iters){""", r"""        if(noeval){ last=it; continue; }
        if((it>=evalfrom && it%evalevery==0) || it==iters){""")

# ======================= stage 6: optional snapping of rounding-noise regrets (env WZ_SNAP=tol, default off) =======================
rep(r"""    case M_CFR: { for(int a=0;a<nact;a++) if((legal>>a)&1) v+=s[a]*qv[a];""", r"""    case M_CFR: { for(int a=0;a<nact;a++) if((legal>>a)&1) v+=s[a]*qv[a];
                  if(SNAPTOL>0){ double mx=0,sc=0; for(int a=0;a<nact;a++) if((legal>>a)&1){ double d=fabs(qv[a]-v), m=fabs(qv[a]); if(d>mx) mx=d; if(m>sc) sc=m; }
                      if(mx<=SNAPTOL*sc) return v; }   /* all instantaneous regrets are rounding noise: an exact tie, regrets untouched */""")
rep('enum { M_EVAL=0, M_CFR=1, M_BR=2, M_QACC=3 };', 'enum { M_EVAL=0, M_CFR=1, M_BR=2, M_QACC=3 };\nstatic double SNAPTOL=0;')
rep(r"""    if(getenv("WZ_SYMNAME")) SYMNAME=atoi(getenv("WZ_SYMNAME"));""", r"""    if(getenv("WZ_SYMNAME")) SYMNAME=atoi(getenv("WZ_SYMNAME"));
    if(getenv("WZ_SNAP")) SNAPTOL=atof(getenv("WZ_SNAP"));""")
rep(r"""fprintf(f,"{\"profile\":\"%s\",\"fast_leaf\":%d,\"symmetric_naming\":%d,",prof,FASTLEAF,SYMNAME);""", r"""fprintf(f,"{\"profile\":\"%s\",\"fast_leaf\":%d,\"symmetric_naming\":%d,\"snap_tolerance\":%.1e,",prof,FASTLEAF,SYMNAME,SNAPTOL);""")

# ======================= stage 7: --noavg (two tables: only the current strategy is evaluated and certified) =======================
rep(r"""evalcur=flag(argc,argv,"--evalcur"), noeval=flag(argc,argv,"--noeval"); const char *prof="avg";""",
    r"""evalcur=flag(argc,argv,"--evalcur"), noeval=flag(argc,argv,"--noeval"), noavg=flag(argc,argv,"--noavg"); const char *prof="avg"; if(noavg) evalcur=1;""")
rep(r"""    double *reg=calloc(STOT,sizeof(double)), *cur=malloc(sizeof(double)*STOT), *avg=calloc(STOT,sizeof(double));
    if(!reg||!cur||!avg){ fprintf(stderr,"out of memory\n"); return 1; }""",
    r"""    double *reg=calloc(STOT,sizeof(double)), *cur=malloc(sizeof(double)*STOT), *avg=noavg?NULL:calloc(STOT,sizeof(double));
    if(!reg||!cur||(!avg&&!noavg)){ fprintf(stderr,"out of memory\n"); return 1; }""")
rep(r"""        { double a=cpu(); avg_update(cur,avg,pow((double)it,al.gamma)); t_maint+=cpu()-a; }""",
    r"""        if(!noavg){ double a=cpu(); avg_update(cur,avg,pow((double)it,al.gamma)); t_maint+=cpu()-a; }""")
rep(r"""            if(!done){ normalize_table(avg,cur); ra=nashconv1(cur);""",
    r"""            if(noavg && !done){ ra=rc; prof="cur"; if(it==iters){ done=1; if(save) save_table(fn,cur); } }
            if(!done && !noavg){ normalize_table(avg,cur); ra=nashconv1(cur);""")

# ======================= stage 8 (follow-up, real deck): best profile seen written to disk, result file after every evaluation,
# =======================        hit probabilities by traversal (hitprob), bid tables (biddump) =======================
rep(r"""/* solve: CFR with alternating updates on the selected root(s).  Three tables (regret, current, average).""",
    r"""static void write_result(const char *out,const char *prof,const char *an,int last,int itrun,int nev,double target,const NCres *ra,double t_cfr,double t_maint,double t_eval,double t_tot){
    char fn[512]; snprintf(fn,sizeof fn,"%s.result.json",out); FILE *f=fopen(fn,"w"); if(!f){ perror(fn); return; }
    fprintf(f,"{\"profile\":\"%s\",\"fast_leaf\":%d,\"symmetric_naming\":%d,\"snap_tolerance\":%.1e,",prof,FASTLEAF,SYMNAME,SNAPTOL);
    fprintf(f,"\"deck\":[%d,%d,%d,%d],\"cards\":%d,\"root\":%d,\"root_weight\":%.12f,\"algo\":\"%s\",\"iters\":%d,\"iterations_run\":%d,\"evaluations\":%d,\"target\":%.8f,\"reached\":%d,\"nashconv\":%.10f,\"nashconv_conditional\":%.10f,\"value\":[",
        WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,NC,ROOT,ROOTW,an,last,itrun,nev,target,(int)(ra->nc<=target),ra->nc,ra->nc/ROOTW);
    for(int p=0;p<NP;p++) fprintf(f,"%s%.10f",p?",":"",ra->v[p]); fprintf(f,"],\"br_gain\":["); for(int p=0;p<NP;p++) fprintf(f,"%s%.10f",p?",":"",ra->br[p]-ra->v[p]);
    fprintf(f,"],\"cpu_cfr\":%.2f,\"cpu_maint\":%.2f,\"cpu_eval\":%.2f,\"cpu_total\":%.2f,\"maxrss_MB\":%.0f,\"table_entries\":%ld,\"table_infosets\":%ld}\n",t_cfr,t_maint,t_eval,t_tot,maxrss_mb(),STOT,NIS); fclose(f);
}
/* solve: CFR with alternating updates on the selected root(s).  Three tables (regret, current, average).
   --savebest        (with --evalcur or --noavg) every evaluated current strategy that beats the best so far is written to
                     OUT.best.strat, and OUT.result.json is rewritten after every evaluation, so a run can be stopped at any time""")
rep(r"""noavg=flag(argc,argv,"--noavg"); const char *prof="avg"; if(noavg) evalcur=1;""",
    r"""noavg=flag(argc,argv,"--noavg"), savebest=flag(argc,argv,"--savebest"); const char *prof="avg"; if(noavg) evalcur=1;
    double bestnc=1e300; int bestit=0, itrun=0; NCres rbest; memset(&rbest,0,sizeof rbest);""")
rep(r"""            if(evalcur){ rc=nashconv1(cur); if(rc.nc<=target){ done=1; prof="cur"; ra=rc; if(save) save_table(fn,cur); } }   /* the current strategy as the profile */""",
    r"""            if(evalcur){ rc=nashconv1(cur);
                if(savebest && rc.nc<bestnc){ bestnc=rc.nc; bestit=it; rbest=rc; char fb[512]; snprintf(fb,sizeof fb,"%s.best.strat",out); save_table(fb,cur); }
                if(rc.nc<=target){ done=1; prof="cur"; ra=rc; if(save) save_table(fn,cur); } }   /* the current strategy as the profile */""")
rep(r"""for(int p=0;p<NP;p++) printf("%.4f ",ra.v[p]/ROOTW); printf("\n"); fflush(stdout);
        }
    }
    fclose(lg); snprintf(fn,sizeof fn,"%s.result.json",out); FILE *f=fopen(fn,"w");""",
    r"""for(int p=0;p<NP;p++) printf("%.4f ",ra.v[p]/ROOTW); printf("\n"); fflush(stdout);
            itrun=it; if(savebest && bestit>0) write_result(out,"cur",an,bestit,itrun,nev,target,&rbest,t_cfr,t_maint,t_eval,cpu()-c0);
        }
        itrun=it;
    }
    fclose(lg);
    if(savebest && bestit>0){ ra=rbest; last=bestit; prof="cur"; }
    write_result(out,prof,an,last,itrun,nev,target,&ra,t_cfr,t_maint,t_eval,cpu()-c0);
    if(0){ FILE *f=NULL;""")
rep(r"""    fprintf(f,"],\"cpu_cfr\":%.2f,\"cpu_maint\":%.2f,\"cpu_eval\":%.2f,\"cpu_total\":%.2f,\"maxrss_MB\":%.0f,\"table_entries\":%ld,\"table_infosets\":%ld}\n",t_cfr,t_maint,t_eval,cpu()-c0,maxrss_mb(),STOT,NIS); fclose(f);
    printf("final: root %d iterations %d""",
    r"""    fprintf(f,"],\"cpu_cfr\":%.2f,\"cpu_maint\":%.2f,\"cpu_eval\":%.2f,\"cpu_total\":%.2f,\"maxrss_MB\":%.0f,\"table_entries\":%ld,\"table_infosets\":%ld}\n",t_cfr,t_maint,t_eval,cpu()-c0,maxrss_mb(),STOT,NIS); fclose(f); }
    printf("final: root %d iterations %d""")
# utility modes for the traverser at the last trick: 0 round score, 1 "makes his bid", 2 "all three make their bid and the traverser wins the last trick"
rep('static double SNAPTOL=0;', 'static double SNAPTOL=0;\nstatic int UMODE=0;')
rep(r"""    Uw=wiz_score(bid[i],tr[i]+1); Ul=wiz_score(bid[i],tr[i]);
#endif""", r"""    Uw=wiz_score(bid[i],tr[i]+1); Ul=wiz_score(bid[i],tr[i]);
#endif
    if(UMODE==1){ Uw=(bid[i]==tr[i]+1); Ul=(bid[i]==tr[i]); }
    else if(UMODE==2){ int ok=1; for(int p=0;p<NP;p++) if(p!=i && bid[p]!=tr[p]) ok=0; Uw=(ok && bid[i]==tr[i]+1); Ul=0; }""")
rep(r"""static int cmd_dump(int argc,char **argv){""", r"""/* hitprob: probability that each seat makes his bid, and that all three do, under a profile, by three + three evaluation
   traversals with indicator payoffs (no deal enumeration).  Contributions carry the probability of the selected roots. */
static int cmd_hitprob(int argc,char **argv){
    if(argc<3){ fprintf(stderr,"hitprob strat\n"); return 1; } const double *S=load_table(argv[2]); const double *Sp[NP]; for(int p=0;p<NP;p++) Sp[p]=S;
    double hit[NP], all=0; UMODE=1; for(int p=0;p<NP;p++) hit[p]=value_of(Sp,p,NULL); UMODE=2; for(int p=0;p<NP;p++) all+=value_of(Sp,p,NULL); UMODE=0;
    printf("{\"root\":%d,\"root_weight\":%.12f,\"hit\":[",ROOT,ROOTW); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",hit[p]);
    printf("],\"hit_conditional\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",hit[p]/ROOTW); printf("],\"all_hit\":%.8f,\"all_hit_conditional\":%.8f}\n",all,all/ROOTW); return 0;
}
/* biddump: the bidding strategy of every seat (rows B: seat, upcard type, trump, hand types, earlier bids, P(bid 0|1|2)) and the
   leader's choice at the first trick (rows L: all three bids, P(lead the lower type), P(lead the higher type), legal mask),
   and the second player's choice after a Wizard lead (rows F, same columns) */
static int cmd_biddump(int argc,char **argv){
    if(argc<4){ fprintf(stderr,"biddump strat out.csv\n"); return 1; } const double *S=load_table(argv[2]); FILE *f=fopen(argv[3],"w"); if(!f){ perror(argv[3]); return 1; }
    fprintf(f,"phase,seat,u,t,h0,h1,b0,b1,b2,p0,p1,p2\n");
    for(int k=0;k<NP;k++) for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[k];pre++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
        if(!consistent(ut,th,NULL,0)) continue; long o=off_bid(B,k,pre,th); int b[3]={-1,-1,-1}; int pv=pre; for(int j=0;j<k;j++){ b[j]=pv%NB1; pv/=NB1; }
        fprintf(f,"B,%d,%d,%d,%d,%d,%d,%d,%d",k,ut,BRN[B].trump,THA[th],THB[th],b[0],b[1],b[2]); for(int a=0;a<3;a++) fprintf(f,",%.9g",a<NB1?S[o+a]:0.0); fprintf(f,"\n"); }
#if R==2
    for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
        if(!consistent(ut,th,NULL,0)) continue; long o=off_play(B,bc,0,0,th); int b[3]; int bv=bc; for(int j=0;j<NP;j++){ b[j]=bv%NB1; bv/=NB1; }
        fprintf(f,"L,0,%d,%d,%d,%d,%d,%d,%d,%.9g,%.9g,%d\n",ut,BRN[B].trump,THA[th],THB[th],b[0],b[1],b[2],S[o],S[o+1],LEGP[0][th]); }
    /* rows F: the second player's choice when a Wizard was led (same columns as L) */
    if(WIZ_NW>0){ int pt[2]={TW,-1};
      for(int B=0;B<NBR;B++) for(int bc=0;bc<NBC;bc++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
        if(!consistent(ut,th,pt,1)) continue; long o=off_play(B,bc,1,TW,th); int b[3]; int bv=bc; for(int j=0;j<NP;j++){ b[j]=bv%NB1; bv/=NB1; }
        fprintf(f,"F,1,%d,%d,%d,%d,%d,%d,%d,%.9g,%.9g,%d\n",ut,BRN[B].trump,THA[th],THB[th],b[0],b[1],b[2],S[o],S[o+1],LEGP[1][TW*NTH+th]); } }
#endif
    fclose(f); return 0;
}
static int cmd_dump(int argc,char **argv){""")
rep(r"""    if(!strcmp(argv[1],"dump")) return cmd_dump(argc,argv);""", r"""    if(!strcmp(argv[1],"dump")) return cmd_dump(argc,argv);
    if(!strcmp(argv[1],"hitprob")) return cmd_hitprob(argc,argv);
    if(!strcmp(argv[1],"biddump")) return cmd_biddump(argc,argv);""")

rep(r"""        if(noeval){ last=it; continue; }""", r"""        if(noeval){ last=it; itrun=it; continue; }""")

# =======================        stage 9: action values at bid decisions (bidvalues)        =======================
rep(r"""static int UMODE=0;""", r"""static int UMODE=0;
static double *QEXP=NULL; static long QEXP0=0;   /* bidvalues: the action values at the traverser's bid decisions are added here */""")
rep(r"""static inline double trav_decide(const Ctx *cx,int level,long off,long aoff,int nact,int legal,const double *qv){""",
    r"""static inline double trav_decide(const Ctx *cx,int level,long off,long aoff,int nact,int legal,const double *qv){
    if(QEXP && level==1) for(int a=0;a<nact;a++) QEXP[off-QEXP0+a]+=qv[a];""")
rep(r"""static int cmd_dump(int argc,char **argv){""", r"""/* bidvalues: for every bid decision of every seat, the counterfactual value of each bid (chance and the other seats' reach
   included) when the seat (qs) follows the profile afterwards, (qb) plays a best response afterwards, later bids included.
   Over a seat's bid decisions sum_a p(a) qs(a) adds up to its value and max_a qb(a) to its best-response value; both sums are
   printed beside the values of the plain traversals.  --check N (small decks): at N of seat 1's hands the differences of
   qb between bids are compared with the differences of whole-game values when that bid is forced (play maximised). */
static int cmd_bidvalues(int argc,char **argv){
    if(argc<4){ fprintf(stderr,"bidvalues strat out.csv [--check N]\n"); return 1; } const double *S=load_table(argv[2]); const double *Sp[NP]; for(int p=0;p<NP;p++) Sp[p]=S;
    FILE *f=fopen(argv[3],"w"); if(!f){ perror(argv[3]); return 1; }
    fprintf(f,"seat,u,t,h0,h1,b0,b1,p0,p1,p2,qs0,qs1,qs2,qb0,qb1,qb2\n");
    double val[NP], brv[NP], ssum[NP], bsum[NP]; double *qb0=NULL;
    for(int k=0;k<NP;k++){ long n=(long)NBR*PWB[k]*NTH*NB1; double *qs=calloc(n,sizeof(double)), *qb=calloc(n,sizeof(double));
        QEXP0=OFF_BID[k]; QEXP=qs; val[k]=value_of(Sp,k,NULL); QEXP=qb; brv[k]=br_value(Sp,k,7,NULL,NULL); QEXP=NULL; ssum[k]=0; bsum[k]=0;
        for(int B=0;B<NBR;B++) for(int pre=0;pre<PWB[k];pre++) for(int th=0;th<NTH;th++){ int ut=ctype(BRN[B].u);
            if(!consistent(ut,th,NULL,0)) continue; long o=off_bid(B,k,pre,th), i=o-OFF_BID[k]; int bb[3]={-1,-1,-1}; int pv=pre; for(int j=0;j<k;j++){ bb[j]=pv%NB1; pv/=NB1; }
            double mx=-1e300, ev=0; for(int a=0;a<NB1;a++){ ev+=S[o+a]*qs[i+a]; if(qb[i+a]>mx) mx=qb[i+a]; } ssum[k]+=ev; bsum[k]+=mx;
            fprintf(f,"%d,%d,%d,%d,%d,%d,%d",k,ut,BRN[B].trump,THA[th],THB[th],bb[0],bb[1]); for(int a=0;a<3;a++) fprintf(f,",%.9g",a<NB1?S[o+a]:0.0);
            for(int a=0;a<3;a++) fprintf(f,",%.12g",a<NB1?qs[i+a]:0.0); for(int a=0;a<3;a++) fprintf(f,",%.12g",a<NB1?qb[i+a]:0.0); fprintf(f,"\n"); }
        free(qs); if(k==0) qb0=qb; else free(qb); }
    fclose(f);
    printf("{\"root\":%d,\"root_weight\":%.12f,\"value\":[",ROOT,ROOTW); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",val[p]);
    printf("],\"sum_of_bid_values\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",ssum[p]);
    printf("],\"br_value\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",brv[p]);
    printf("],\"sum_of_best_bid_values\":["); for(int p=0;p<NP;p++) printf("%s%.8f",p?",":"",bsum[p]); printf("]");
    int nchk=atoi(arg(argc,argv,"--check","0"));
    if(nchk>0){ double *S2=malloc(sizeof(double)*STOT); memcpy(S2,S,sizeof(double)*STOT); const double *Sq[NP]; for(int p=0;p<NP;p++) Sq[p]=S; Sq[0]=S2;
        double worst=0; uint64_t x=88172645463325252ULL; int done=0;
        for(int t=0;t<1000000 && done<nchk;t++){ x^=x<<13; x^=x>>7; x^=x<<17; int th=(int)(x%NTH); if(!consistent(ctype(BRN[0].u),th,NULL,0)) continue;
            long o=off_bid(0,0,0,th); double tv[NB1];
            for(int b=0;b<NB1;b++){ for(int a=0;a<NB1;a++) S2[o+a]=(a==b); tv[b]=br_value(Sq,0,4,NULL,NULL); }
            for(int a=0;a<NB1;a++) S2[o+a]=S[o+a];
            for(int b=1;b<NB1;b++){ double d=fabs((tv[b]-tv[0])-(qb0[o-OFF_BID[0]+b]-qb0[o-OFF_BID[0]])); if(d>worst) worst=d; }
            done++; }
        printf(",\"check_hands\":%d,\"check_max_difference\":%.3e",done,worst); free(S2); }
    printf("}\n"); free(qb0); return 0;
}
static int cmd_dump(int argc,char **argv){""")
rep(r"""    if(!strcmp(argv[1],"biddump")) return cmd_biddump(argc,argv);""", r"""    if(!strcmp(argv[1],"biddump")) return cmd_biddump(argc,argv);
    if(!strcmp(argv[1],"bidvalues")) return cmd_bidvalues(argc,argv);""")
open('wz2.c','w').write(src)
print("all patches applied:", n_applied)
