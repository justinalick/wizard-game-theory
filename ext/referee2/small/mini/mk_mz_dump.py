#!/usr/bin/env python3
"""mk_mz_dump.py : writes mz_dump.c = ext/mini/mz.c + a dump of the final purified average strategy.

The solver code is NOT changed: two insertions only.
 (1) before main(): the dump functions (a traversal of every seat's own-reach-positive information sets that calls the
     solver's own get_strat(SRC_AVG,...) with the chosen purification threshold, i.e. exactly the lookup that the
     certificate used);
 (2) in `solve`, after the final certificate has been computed: a call of the dump when MZ_DUMP is set, and a
     17-significant-digit print of the certificate to MZ_DUMP.cert.

Line format of the dump (one information set with at least two legal actions per line, space separated):
   seat(1..3)  level(N name trump | B bid | P play)  upcard-type or -  trump suit or -  own hand (types, ascending)
   bids so far (seat 1 first) or -   card types played so far, in order, or -   action=probability for every legal action
 card types: suit letter a,b,c + rank digit (1 = lowest); Wz = a Wizard; Je = the Jester.
"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'orig', 'mz.c')).read()

DUMP = r'''
/* ======================= REFEREE ADDITION (ext/referee2/small): dump of the certified profile =======================
   Own-reach traversal modelled on avg_pass (seat i follows the final purified average strategy, the other two seats do
   anything).  Every information set of seat i met with positive own reach and at least two legal actions is printed
   once.  Probabilities come from get_strat(SRC_AVG,...) with THR = the chosen threshold: the same call, the same table
   and the same threshold as in certify().  Nodes that the solver's traversals never created are not printed (no
   evaluation or best-response traversal of the solver reached them). */
static FILE *DF=NULL; static uint8_t *DSEEN=NULL; static long DLINES=0, DFORCED=0, DDUP=0, DMISSNODE=0;
static const char *d_tn(int t,char *b){ if(t<NSU){ b[0]=(char)('a'+t/WIZ_NR); b[1]=(char)('1'+t%WIZ_NR); } else if(t==TW){ b[0]='W'; b[1]='z'; } else { b[0]='J'; b[1]='e'; } b[2]=0; return b; }
__attribute__((noinline)) static void d_line(int level,int m,const PS *ps,int upc,uint32_t h,int nact,uint32_t lgc,const double *p){
    char b[4]; int first=1;
    fprintf(DF,"%d %c %s ",m+1,"NBP"[level],upc<0?"-":d_tn(ctype(upc),b));
    if(level==0||ps->trump<0) fputs("- ",DF); else fprintf(DF,"%c ",'a'+ps->trump);
    for(uint32_t x=h;x;x&=x-1){ fprintf(DF,"%s%s",first?"":",",d_tn(ctype(CTZ(x)),b)); first=0; }
    fputc(' ',DF);
    int nb=level==0?0:(level==1?m:3); if(!nb) fputc('-',DF); for(int i=0;i<nb;i++) fprintf(DF,"%s%d",i?",":"",ps->bid[i]);
    fputc(' ',DF);
    if(level<2||!ps->nseq) fputc('-',DF); else for(int i=0;i<ps->nseq;i++) fprintf(DF,"%s%s",i?",":"",d_tn(ps->seq[i],b));
    if(level<2){ for(int a=0;a<nact;a++) fprintf(DF," %c=%.17g",level==0?'a'+a:'0'+a,p[a]); }
    else { unsigned seen=0; for(uint32_t x=lgc;x;x&=x-1){ int c=CTZ(x); int sl=slotof(h,c); if((seen>>sl)&1) continue; seen|=1u<<sl; fprintf(DF," %s=%.17g",d_tn(ctype(c),b),p[sl]); } }
    fputc('\n',DF); DLINES++;
}
__attribute__((noinline)) static void dmp_play(int d,int pn,int pi,const PS *ps,int upc,int i,int n,const uint16_t *H,const double *Rr){
    if(ps->tn==0&&ps->left==1) return;
    const int node=getnode(pn,pi,0,0,0); if(node<0){ DMISSNODE++; return; }
    const int m=(ps->leader+ps->tn)%3, k=ps->left; const uint32_t cU=canon(ps->U);
    uint16_t *ch=AH[d]; double *cr=AR[d];
    if(m==i){ double *P=S[d].P;
        for(int a=0;a<n;a++){ uint32_t h=H[a]; uint32_t lgc=legalc(h,ps->led); unsigned lg=0; for(uint32_t x=lgc;x;x&=x-1) lg|=1u<<slotof(h,CTZ(x));
            get_strat(SRC_AVG,node,2,ps,m,h,cU,k,lg,lgc,P+a*NA);
            size_t off=NOFF[node]+(size_t)RK[pextu(canon(h),cU)]*k;
            if(PC(lg)<2){ DFORCED++; continue; }
            if(DSEEN[off]){ DDUP++; continue; }
            DSEEN[off]=1; d_line(2,m,ps,upc,h,k,lgc,P+a*NA); }
        for(uint32_t u=ps->U;u;u&=u-1){ int c=CTZ(u); uint32_t cb=1u<<c; int q=0, iw=wiz_is_wizard(c);
            for(int a=0;a<n;a++){ uint32_t h=H[a]; if(!(h&cb)||!(legalc(h,ps->led)&cb)) continue; double rr=Rr[a]*P[a*NA+slotof(h,c)]*((iw&&isdw(h))?0.5:1.0); if(rr<=0) continue; ch[q]=(uint16_t)(h^cb); cr[q]=rr; q++; }
            if(!q) continue; PS cs=*ps; advance(&cs,c); dmp_play(d+1,node,ctype(c),&cs,upc,i,q,ch,cr); }
    } else {
        for(uint32_t u=ps->U;u;u&=u-1){ int c=CTZ(u); uint32_t cb=1u<<c; int q=0;
            for(int a=0;a<n;a++){ if(H[a]&cb) continue; ch[q]=H[a]; cr[q]=Rr[a]; q++; }
            if(!q) continue; PS cs=*ps; advance(&cs,c); dmp_play(d+1,node,ctype(c),&cs,upc,i,q,ch,cr); }
    }
}
__attribute__((noinline)) static void dmp_bid(int d,int pn,int pi,const PS *ps,int upc,int ks,int i,int n,const uint16_t *H,const double *Rr){
    if(ks==3){ dmp_play(d,pn,pi,ps,upc,i,n,H,Rr); return; }
    const int node=getnode(pn,pi,0,0,0); if(node<0){ DMISSNODE++; return; }
    const int nact=R+1; const uint32_t cU=canon(ps->U); uint16_t *ch=AH[d]; double *cr=AR[d];
    if(ks==i){ double *P=S[d].P;
        for(int a=0;a<n;a++){ get_strat(SRC_AVG,node,1,ps,ks,H[a],cU,nact,(1u<<nact)-1,0,P+a*NA);
            size_t off=NOFF[node]+(size_t)RK[pextu(canon(H[a]),cU)]*nact;
            if(DSEEN[off]){ DDUP++; continue; }
            DSEEN[off]=1; d_line(1,ks,ps,upc,H[a],nact,0,P+a*NA); }
        for(int b=0;b<nact;b++){ int q=0; for(int a=0;a<n;a++){ double rr=Rr[a]*P[a*NA+b]; if(rr<=0) continue; ch[q]=H[a]; cr[q]=rr; q++; }
            if(!q) continue; PS cs=*ps; cs.bid[ks]=b; dmp_bid(d+1,node,b,&cs,upc,ks+1,i,q,ch,cr); }
    } else for(int b=0;b<nact;b++){ PS cs=*ps; cs.bid[ks]=b; dmp_bid(d+1,node,b,&cs,upc,ks+1,i,n,H,Rr); }
}
__attribute__((noinline)) static void dump_profile(const char *fn){
    DF=fopen(fn,"w"); if(!DF) die("open dump"); DSEEN=calloc(TOT?TOT:1,1); if(!DSEEN) die("dump memory");
    for(int i=0;i<3;i++) for(int r=0;r<NROOT;r++){ const Root *rt=&ROOTS[r]; int n=0; uint16_t *H=RL[0].h; double *Rr=RL[0].r;
        for(uint32_t h=0;h<=ALLC;h++) if(PC(h)==R&&!(h&~rt->U0)){ H[n]=(uint16_t)h; Rr[n]=1.0; n++; }
        int upc=LAST?-1:BRN[rt->B0].u;
        if(!rt->wiz){ PS ps; init_ps(&ps,rt,rt->B0); dmp_bid(1,-2,r,&ps,upc,0,i,n,H,Rr); continue; }
        const int node=getnode(-2,r,0,0,0); if(node<0){ DMISSNODE++; continue; }
        const uint32_t cU=canon(rt->U0); uint16_t *ch=AH[0]; double *cr=AR[0]; double *P=S[0].P;
        PS ps0; init_ps(&ps0,rt,WIZB); ps0.trump=-1;
        if(i==2) for(int a=0;a<n;a++){ get_strat(SRC_AVG,node,0,&ps0,2,H[a],cU,WIZ_NS,(1u<<WIZ_NS)-1,0,P+a*NA);
            size_t off=NOFF[node]+(size_t)RK[pextu(canon(H[a]),cU)]*WIZ_NS;
            if(DSEEN[off]){ DDUP++; continue; }
            DSEEN[off]=1; d_line(0,2,&ps0,upc,H[a],WIZ_NS,0,P+a*NA); }
        for(int s=0;s<WIZ_NS;s++){ int q=0; for(int a=0;a<n;a++){ double rr=Rr[a]*(i==2?P[a*NA+s]:1.0); if(rr<=0) continue; ch[q]=H[a]; cr[q]=rr; q++; }
            if(!q) continue; PS cs; init_ps(&cs,rt,WIZB+s); dmp_bid(1,node,s,&cs,upc,0,i,q,ch,cr); } }
    fclose(DF);
}
/* ======================= END OF REFEREE ADDITION ======================= */

'''

CALL = r'''
        if(getenv("MZ_DUMP")){   /* REFEREE ADDITION: dump the profile that was just certified (TAB, THR=bthr) */
            char cf[600]; snprintf(cf,sizeof cf,"%s.cert",getenv("MZ_DUMP")); FILE *g=fopen(cf,"w"); if(!g) die("open cert");
            fprintf(g,"threshold %g iters %d\nvalue %.17g %.17g %.17g\nbr %.17g %.17g %.17g\nnashconv %.17g\n",bthr,tdone,c.v[0],c.v[1],c.v[2],c.br[0],c.br[1],c.br[2],c.nc);
            double t1=cpu(); dump_profile(getenv("MZ_DUMP"));
            fprintf(g,"dump_lines %ld forced_rows_skipped %ld duplicate_visits %ld missing_nodes %ld dump_cpu_s %.2f\n",DLINES,DFORCED,DDUP,DMISSNODE,cpu()-t1); fclose(g);
            THR=bthr; Cert c2=certify(savg,7);   /* the dump must not have changed anything */
            if(c2.nc!=c.nc||c2.v[0]!=c.v[0]||c2.v[1]!=c.v[1]||c2.v[2]!=c.v[2]||c2.br[0]!=c.br[0]||c2.br[1]!=c.br[1]||c2.br[2]!=c.br[2]) die("certificate changed after the dump"); }
'''

a = 'int main(int argc,char**argv){'
assert src.count(a) == 1
src = src.replace(a, DUMP + a)
b = '        FILE*f=fopen(outf,"w"); if(!f) die("open out");\n        fprintf(f,"{" GAMESTR ",\\"variant\\"'
assert src.count(b) == 1, src.count(b)
src = src.replace(b, CALL + b)
open(os.path.join(here, 'mz_dump.c'), 'w').write(src)
print("mz_dump.c written")
