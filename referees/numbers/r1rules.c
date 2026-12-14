/* Referee 1: independent brute-force round-1 solver (own code, own trick rule from RULES.md).
 * usage: r1brute n [verbose]
 * Enumerates every ordered deal for every turn-up (52 suited, 4 Jesters, 4 Wizards x 4 named suits).
 * Forward induction: seat k bids 1 iff 7*W > 3*N on exact integer counts.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
typedef long long i64;
static int n, trump, U;
static int wt[60];
static unsigned char bid[6][60][32], nibid[6][60];
static u64 N[6][60][32], W[6][60][32], Np[6][60], Wp[6][60];
static const char *RN[13]={"2","3","4","5","6","7","8","9","10","J","Q","K","A"};
static inline int isW(int c){return c>=52&&c<56;}
static inline int isJ(int c){return c>=56;}
static inline int winner(const int *c){
  int best=-1,bestkey=-1,led=-1;
  for(int i=0;i<n;i++){
    int x=c[i];
    if(x>=52){ if(x<56) return i; else continue; }
    int s=x/13,r=x%13;
    if(led<0) led=s;
    int key=(s==trump?32:(s==led?16:0))+r;
    if(key>bestkey){bestkey=key;best=i;}
  }
  return best<0?0:best;
}
/* generic enumeration via callback macro: 3 or 4 players */
#define ENUM(...) do{ int c[6]; \
 for(c[0]=0;c[0]<60;c[0]++){ if(c[0]==U) continue; \
 for(c[1]=0;c[1]<60;c[1]++){ if(c[1]==U||c[1]==c[0]) continue; \
 for(c[2]=0;c[2]<60;c[2]++){ if(c[2]==U||c[2]==c[0]||c[2]==c[1]) continue; \
  if(n==3){ __VA_ARGS__ } else { \
 for(c[3]=0;c[3]<60;c[3]++){ if(c[3]==U||c[3]==c[0]||c[3]==c[1]||c[3]==c[2]) continue; \
  if(n==4){ __VA_ARGS__ } else { \
 for(c[4]=0;c[4]<60;c[4]++){ if(c[4]==U||c[4]==c[0]||c[4]==c[1]||c[4]==c[2]||c[4]==c[3]) continue; \
  __VA_ARGS__ } } } } }}} }while(0)

/* accumulators over all configs */
static long double evsum[2][6], tot_allhit[2], tot_sum1[2], tot_p1seat1, totw;
static long double grp_ev[3][2][6], grp_allhit[3][2], grp_sum1[3][2], grp_w[3], grp_bid1[3][6];
static long double hist_w[3][64];

static void solve_config(int verbose, int group, double cfgprob, const char *name){
  memset(bid,0,sizeof bid); memset(nibid,0,sizeof nibid);
  /* prior (NI) tables */
  memset(Np,0,sizeof Np); memset(Wp,0,sizeof Wp);
  ENUM({ int w=wt[c[n-1]]; int win=winner(c);
         for(int k=0;k<n-1;k++){ if(w){ Np[k][c[k]]+=w; if(win==k) Wp[k][c[k]]+=w; } }
         Np[n-1][c[n-1]]+=1; if(win==n-1) Wp[n-1][c[n-1]]+=1; });
  for(int k=0;k<n;k++) for(int x=0;x<60;x++) nibid[k][x]= (7*Wp[k][x] > 3*Np[k][x]);
  for(int k=0;k<n;k++){
    memset(N[k],0,sizeof N[k]); memset(W[k],0,sizeof W[k]);
    ENUM({ int w = (k==n-1)?1:wt[c[n-1]]; if(w){ int h=0; for(int j=0;j<k;j++) h|= bid[j][c[j]][h & ((1<<j)-1)]<<j;
           N[k][c[k]][h]+=w; if(winner(c)==k) W[k][c[k]][h]+=w; } });
    for(int x=0;x<60;x++) for(int h=0;h<(1<<k);h++) bid[k][x][h] = (7*W[k][x][h] > 3*N[k][x][h]);
    /* exact tie check */
    for(int x=0;x<60;x++) for(int h=0;h<(1<<k);h++) if(N[k][x][h] && 7*W[k][x][h]==3*N[k][x][h]) printf("  EXACT TIE seat %d card %d hist %d\n",k+1,x,h);
  }
  /* evaluation */
  i64 S[2][6]; memset(S,0,sizeof S); u64 T=0, allhit[2]={0,0}, sum1[2]={0,0}, b1[6]={0}; u64 hw[64]; memset(hw,0,sizeof hw);
  ENUM({ int w=wt[c[n-1]]; if(w){ int win=winner(c); T+=w;
          int h=0, ok=1, sum=0;
          for(int j=0;j<n;j++){ int b=bid[j][c[j]][h & ((1<<j)-1)]; h|=b<<j; sum+=b; int x=(win==j);
              if(b==x) S[0][j]+= (i64)w*(20+10*x); else { S[0][j]-= (i64)w*10; ok=0; } if(b) b1[j]+=w; }
          allhit[0]+= ok?w:0; sum1[0]+= (sum==1)?w:0; hw[h]+=w;
          ok=1; sum=0;
          for(int j=0;j<n;j++){ int b=nibid[j][c[j]]; sum+=b; int x=(win==j);
              if(b==x) S[1][j]+= (i64)w*(20+10*x); else { S[1][j]-= (i64)w*10; ok=0; } }
          allhit[1]+= ok?w:0; sum1[1]+= (sum==1)?w:0; } });
  for(int p=0;p<2;p++){ for(int j=0;j<n;j++){ long double e=(long double)S[p][j]/T; evsum[p][j]+=cfgprob*e; grp_ev[group][p][j]+=cfgprob*e; }
    tot_allhit[p]+=cfgprob*(long double)allhit[p]/T; tot_sum1[p]+=cfgprob*(long double)sum1[p]/T;
    grp_allhit[group][p]+=cfgprob*(long double)allhit[p]/T; grp_sum1[group][p]+=cfgprob*(long double)sum1[p]/T; }
  for(int j=0;j<n;j++) grp_bid1[group][j]+=cfgprob*(long double)b1[j]/T;
  for(int h=0;h<(1<<n);h++) hist_w[group][h]+=cfgprob*(long double)hw[h]/T;
  tot_p1seat1 += cfgprob*(long double)b1[0]/T; totw+=cfgprob; grp_w[group]+=cfgprob;
  if(verbose){
    printf("== config %s (U=%d trump=%d)  EV eq:",name,U,trump); for(int j=0;j<n;j++) printf(" %.6Lf",(long double)S[0][j]/T);
    printf("  NI:"); for(int j=0;j<n;j++) printf(" %.6Lf",(long double)S[1][j]/T);
    printf("  allhit %.4Lf/%.4Lf sum1 %.4Lf/%.4Lf\n",(long double)allhit[0]/T,(long double)allhit[1]/T,(long double)sum1[0]/T,(long double)sum1[1]/T);
  }
  if(verbose>=2){
    for(int k=0;k<n;k++) for(int h=0;h<(1<<k);h++){
      u64 tn=0; for(int x=0;x<60;x++) tn+=N[k][x][h]; if(!tn) { printf("  seat %d hist ",k+1); for(int j=0;j<k;j++) printf("%d",(h>>j)&1); printf(": unreachable\n"); continue; }
      printf("  seat %d hist ",k+1); for(int j=0;j<k;j++) printf("%d",(h>>j)&1); if(!k) printf("-");
      /* wizard */
      int wz=-1; for(int x=52;x<56;x++) if(x!=U && N[k][x][h]){wz=x;break;}
      if(wz>=0) printf("  Wiz:%s q=%.4f",bid[k][wz][h]?"bid1":"PASS",(double)W[k][wz][h]/N[k][wz][h]); else printf("  Wiz: n/a");
      /* trump: number of trumps that bid, lowest rank bidding, H of it, monotone? */
      if(trump>=0){ int cnt=0,lo=-1,mono=1,avail=0; for(int r=12;r>=0;r--){ int x=trump*13+r; if(x==U) continue; if(!N[k][x][h]) continue; avail++; if(bid[k][x][h]){ if(lo>=0 && lo!=-1){} cnt++; lo=r; } }
        /* monotone check */ { int seen0=0; for(int r=12;r>=0;r--){ int x=trump*13+r; if(x==U||!N[k][x][h]) continue; if(!bid[k][x][h]) seen0=1; else if(seen0) mono=0; } }
        printf("  trumps bidding: top %d of %d%s (lowest %s)",cnt,avail,mono?"":" NONMONO",lo>=0?RN[lo]:"-");
        if(lo>=0){ int x=trump*13+lo; printf(" q_lo=%.4f",(double)W[k][x][h]/N[k][x][h]); }
        { int lowest=-1; for(int r=0;r<13;r++){ int x=trump*13+r; if(x!=U && N[k][x][h]){lowest=x;break;} } if(lowest>=0) printf(" q(lowest trump %s)=%.4f",RN[lowest%13],(double)W[k][lowest][h]/N[k][lowest][h]); }
      }
      /* off-suit / no-trump suited */
      { int lo=-1,cnt=0; int s0=(trump==0)?1:0; for(int r=12;r>=0;r--){ int x=s0*13+r; if(x==U||!N[k][x][h]) continue; if(bid[k][x][h]){cnt++;lo=r;} }
        printf("  suit%d(non-trump): %d bid (lowest %s)",s0,cnt,lo>=0?RN[lo]:"-"); }
      /* jester */
      { int jz=-1; for(int x=56;x<60;x++) if(x!=U&&N[k][x][h]){jz=x;break;} if(jz>=0 && bid[k][jz][h]) printf("  JESTER BIDS"); }
      printf("\n");
    }
  }
}
static int br_mask_for_rule(int mask,double *mingap){
  U=52; trump=0;
  for(int x=0;x<60;x++){ if(x>=52) wt[x]=3; else if((mask>>(x%13))&1) wt[x]=(x/13==0)?12:0; else wt[x]=(x/13==0)?0:4; }
  solve_config(0,2,0.0,"rule");
  int br=0; double mg=1e9;
  for(int r=0;r<13;r++){ double v[2];
    for(int o=0;o<2;o++){ int x=o*13+r; long double num=0,den=0;
      for(int h=0;h<(1<<(n-1));h++){ u64 a=N[n-1][x][h],b=W[n-1][x][h]; if(!a) continue; long double e0=20.0L*a-30.0L*b,e1=40.0L*b-10.0L*a; num+=e0>e1?e0:e1; den+=a; }
      v[o]=num/den; }
    if(v[0]>v[1]) br|=1<<r; double g=v[0]>v[1]?v[0]-v[1]:v[1]-v[0]; if(g<mg) mg=g; }
  if(mingap) *mingap=mg; return br;
}
int main(int argc,char**argv){
  if(argc>2 && !strcmp(argv[2],"rules")){ n=atoi(argv[1]); int mode=atoi(argv[3]); int nfix=0; 
    if(mode==0){ for(int mask=0;mask<8192;mask++){ double mg; int br=br_mask_for_rule(mask,&mg); if(br==mask){ nfix++; printf("FIXED POINT n=%d: mask=0x%04x (min gap %.4f)\n",n,mask,mg); } }
      printf("n=%d: %d fixed point(s) among 8192 pure rules\n",n,nfix); }
    else { /* threshold rules own iff rank index >= k, plus best-reply iteration from the no-listen rule and from all/none */
      for(int k=0;k<=13;k++){ int mask=(8191>>k)<<k; double mg; int br=br_mask_for_rule(mask,&mg); printf("n=%d threshold rule rank index>=%d (mask 0x%04x): best reply mask 0x%04x %s (min gap %.4f)\n",n,k,mask,br,br==mask?"FIXED POINT":"",mg); fflush(stdout); }
      int starts[3]={0,8191,0x1e00}; for(int i=0;i<3;i++){ int m=starts[i]; printf("best-reply iteration from 0x%04x:",m); for(int it=0;it<8;it++){ int b=br_mask_for_rule(m,NULL); printf(" -> 0x%04x",b); if(b==m) break; m=b; } printf("\n"); fflush(stdout); } }
    return 0; }
  n=atoi(argv[1]); int verbose=argc>2?atoi(argv[2]):0; int minown=argc>3?atoi(argv[3]):(n==3?0:n==4?2:n==5?3:4); /* rank index from which dealer names own suit */
  char nm[64];
  int only=argc>4?atoi(argv[4]):0;
  /* suited turn-ups */
  for(U=0;U<52;U++){ if(only && U!=5) continue; trump=U/13; for(int x=0;x<60;x++) wt[x]=1; sprintf(nm,"suited s%d %s",U/13,RN[U%13]); solve_config((verbose && U<13)?verbose:0,0,1.0/60,nm); }
  for(U=56;U<60;U++){ if(only) continue; trump=-1; for(int x=0;x<60;x++) wt[x]=1; sprintf(nm,"jester"); solve_config(U==56?verbose:0,1,1.0/60,nm); }
  for(U=52;U<56;U++) for(int t=0;t<4;t++){ if(only && !(U==52&&t==0)) continue; trump=t;
     for(int x=0;x<60;x++){ if(x>=52) wt[x]=3; else if(x%13>=minown) wt[x]=(x/13==t)?12:0; else wt[x]=(x/13==t)?0:4; }
     sprintf(nm,"wizard named s%d",t);
     /* config probability: P(U)=1/60 and P(t) = total weight share; handled by weights: weight sum over t = 12 per deal. cfgprob below = (1/60) * P(t | U) */
     /* P(t|U) = sum_d wt[d]/(12*59) over d != U */
     double pt=0; for(int x=0;x<60;x++) if(x!=U) pt+=wt[x]; pt/= (12.0*59);
     solve_config((U==52&&t==0)?verbose:0,2,pt/60,nm);
     if(U==52 && t==0){
       /* dealer values: uses N[n-1],W[n-1] (unweighted) */
       printf("DEALER VALUES n=%d (Wizard turned up, named suit 0; own = dealer card in suit 0, other = dealer card in suit 1)\n",n);
       printf("rank  V_own   V_other  q_own   q_other  nl_own  nl_other  q_own|allpass  maxq_own|any1\n");
       for(int r=0;r<13;r++){ double v[2],q[2],nl[2],qpass=0,qmax1=0;
         for(int o=0;o<2;o++){ int x=o*13+r; long double num=0,den=0,wn=0;
           for(int h=0;h<(1<<(n-1));h++){ u64 a=N[n-1][x][h],b=W[n-1][x][h]; if(!a) continue; long double e0=20.0L*a-30.0L*b, e1=40.0L*b-10.0L*a; num+= e0>e1?e0:e1; den+=a; wn+=b;
              if(o==0){ if(h==0) qpass=(double)b/a; else { double qq=(double)b/a; if(qq>qmax1) qmax1=qq; } } }
           v[o]=num/den; q[o]=wn/den; double a0=20-30*q[o],a1=40*q[o]-10; nl[o]=a0>a1?a0:a1; }
         printf("%-4s %8.4f %8.4f %7.4f %7.4f %8.4f %8.4f   %.4f   %.4f   %s\n",RN[r],v[0],v[1],q[0],q[1],nl[0],nl[1],qpass,qmax1, v[0]>v[1]?"own":"other"); }
       { int x=52+1; long double num=0,den=0; for(int h=0;h<(1<<(n-1));h++){ u64 a=N[n-1][x][h],b=W[n-1][x][h]; if(!a) continue; long double e0=20.0L*a-30.0L*b,e1=40.0L*b-10.0L*a; num+=e0>e1?e0:e1; den+=a; } printf("Wizard: V=%.4Lf\n",num/den); }
       { int x=56; long double num=0,den=0; for(int h=0;h<(1<<(n-1));h++){ u64 a=N[n-1][x][h],b=W[n-1][x][h]; if(!a) continue; long double e0=20.0L*a-30.0L*b,e1=40.0L*b-10.0L*a; num+=e0>e1?e0:e1; den+=a; } printf("Jester: V=%.4Lf\n",num/den); }
     }
  }
  printf("\nRESULT n=%d (dealer names own suit iff rank index >= %d)\n",n,minown);
  const char *gn[3]={"suited","jester","wizard"};
  for(int g=0;g<3;g++){ printf(" %s turn-up: EV eq:",gn[g]); for(int j=0;j<n;j++) printf(" %.4Lf",grp_ev[g][0][j]/grp_w[g]); printf(" | NI:"); for(int j=0;j<n;j++) printf(" %.4Lf",grp_ev[g][1][j]/grp_w[g]);
    printf(" | allhit eq %.4Lf NI %.4Lf | sum=1 eq %.4Lf NI %.4Lf | P(bid1):",grp_allhit[g][0]/grp_w[g],grp_allhit[g][1]/grp_w[g],grp_sum1[g][0]/grp_w[g],grp_sum1[g][1]/grp_w[g]);
    for(int j=0;j<n;j++) printf(" %.4Lf",grp_bid1[g][j]/grp_w[g]); printf(" (w=%.6Lf)\n",grp_w[g]);
    printf("   history probs:"); for(int h=0;h<(1<<n);h++){ printf(" "); for(int j=0;j<n;j++) printf("%d",(h>>j)&1); printf("=%.4Lf",hist_w[g][h]/grp_w[g]); } printf("\n"); }
  printf(" ALL turn-ups: EV eq:"); for(int j=0;j<n;j++) printf(" %.6Lf",evsum[0][j]/totw); printf(" | NI:"); for(int j=0;j<n;j++) printf(" %.6Lf",evsum[1][j]/totw);
  printf("\n   dealer - seat1 = %.4Lf ; dealer eq-NI = %.4Lf ; seat2 eq-NI = %.4Lf\n",(evsum[0][n-1]-evsum[0][0])/totw,(evsum[0][n-1]-evsum[1][n-1])/totw,(evsum[0][1]-evsum[1][1])/totw);
  printf("   allhit eq %.4Lf NI %.4Lf ; sum=1 eq %.4Lf NI %.4Lf ; P(seat1 bids 1)=%.4Lf ; total weight %.6Lf\n",tot_allhit[0]/totw,tot_allhit[1]/totw,tot_sum1[0]/totw,tot_sum1[1]/totw,tot_p1seat1/totw,totw);
  return 0;
}
