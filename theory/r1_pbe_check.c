/* Independent replication of the round-1 sequential Bayesian equilibrium for n=3,4 (suited or Jester turn-up only;
 * the Wizard turn-up needs the dealer's trump choice and is left to the main solver).
 * ut = 0..12: turn-up is trump (suit 0) card of that rank; ut = 13: turn-up is a Jester (no trump).
 * Seat s bids 1 iff P(win | U, own card, earlier bids) > 3/7, computed by exact enumeration of ordered deals. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../shared/wizard.h"
#define MAXN 4
static int n;
static unsigned long long win[14][MAXN][8][WIZ_NC], tot[14][MAXN][8][WIZ_NC];
static unsigned char pol[14][MAXN][8][WIZ_NC];
static long long scoresum[14][MAXN]; static unsigned long long ndeals[14], hitcnt[14][MAXN], bid1cnt[14][MAXN], allhit[14], sumdist[14][MAXN+1];
static int used[WIZ_NC], cards[MAXN], pass_seat, ut, trump;
static void rec(int d){
    if (d==n){ wiz_trick t; wiz_trick_init(&t); for(int i=0;i<n;i++) wiz_trick_play(&t,cards[i]);
        int w=wiz_trick_winner(&t,trump); int hist=0;
        if (pass_seat<n){ for(int i=0;i<pass_seat;i++) hist|=pol[ut][i][hist][cards[i]]<<i;
            tot[ut][pass_seat][hist][cards[pass_seat]]++; if (w==pass_seat) win[ut][pass_seat][hist][cards[pass_seat]]++; }
        else { int all=1, sb=0; for(int i=0;i<n;i++){ int b=pol[ut][i][hist][cards[i]]; hist|=b<<i; sb+=b; int x=(w==i);
                 scoresum[ut][i]+=wiz_score(b,x); hitcnt[ut][i]+=(b==x); bid1cnt[ut][i]+=b; if(b!=x) all=0; }
               ndeals[ut]++; allhit[ut]+=all; sumdist[ut][sb]++; }
        return; }
    for(int c=0;c<WIZ_NC;c++) if(!used[c]){ used[c]=1; cards[d]=c; rec(d+1); used[c]=0; }
}
static const char* rk(int r){ static const char*s[]={"2","3","4","5","6","7","8","9","10","J","Q","K","A"}; return s[r]; }
int main(int argc,char**argv){ n=atoi(argv[1]);
    for(ut=0;ut<14;ut++){ trump = ut<13 ? 0 : WIZ_NOTRUMP; int up = ut<13 ? ut : WIZ_NC-1;
        for(pass_seat=0;pass_seat<=n;pass_seat++){ memset(used,0,sizeof used); used[up]=1; rec(0);
            if(pass_seat<n) for(int h=0;h<(1<<pass_seat);h++) for(int c=0;c<WIZ_NC;c++){
                unsigned long long W=win[ut][pass_seat][h][c],T=tot[ut][pass_seat][h][c];
                if (T && 7*W==3*T) fprintf(stderr,"EXACT TIE ut=%d seat=%d hist=%d card=%d\n",ut,pass_seat+1,h,c);
                pol[ut][pass_seat][h][c] = (7*W > 3*T); } } }
    /* summary: seat values, aggregated over suited turn-ups, and for Jester turn-up */
    for(int grp=0;grp<2;grp++){ long long ss[MAXN]={0}; unsigned long long nd=0,hc[MAXN]={0},b1[MAXN]={0},ah=0,sd[MAXN+1]={0};
        for(ut=(grp?13:0); ut<(grp?14:13); ut++){ nd+=ndeals[ut]; ah+=allhit[ut]; for(int i=0;i<n;i++){ ss[i]+=scoresum[ut][i]; hc[i]+=hitcnt[ut][i]; b1[i]+=bid1cnt[ut][i]; } for(int k=0;k<=n;k++) sd[k]+=sumdist[ut][k]; }
        printf("n=%d %s turn-up: deals=%llu allhit=%.5f sumbids:",n,grp?"JESTER":"SUITED",nd,(double)ah/nd); for(int k=0;k<=n;k++) printf(" P(%d)=%.4f",k,(double)sd[k]/nd); printf("\n");
        for(int i=0;i<n;i++) printf("  seat %d: EV=%.5f (sum=%lld) P(bid1)=%.4f hit=%.4f\n",i+1,(double)ss[i]/nd,ss[i],(double)b1[i]/nd,(double)hc[i]/nd); }
    /* thresholds by seat/history for a middling turn-up (trump 7 turned, ut=5) and for Jester turn-up */
    for(int which=0;which<2;which++){ ut = which?13:5; printf("-- policy, turn-up %s\n", which?"Jester (no trump)":"trump 7");
        for(int s=0;s<n;s++) for(int h=0;h<(1<<s);h++){
            printf("  seat %d hist ",s+1); for(int i=0;i<s;i++) printf("%d",(h>>i)&1); if(!s) printf("-");
            unsigned long long T0=tot[ut][s][h][WIZ_NSUITED]; if(!T0 && s){ /* history may still be reachable with other cards */ }
            unsigned long long TT=0; for(int c=0;c<WIZ_NC;c++) TT+=tot[ut][s][h][c]; if(!TT){ printf(": unreachable\n"); continue; }
            printf(": W:%d(q=%.3f) J:%d |", pol[ut][s][h][WIZ_NSUITED], T0?(double)win[ut][s][h][WIZ_NSUITED]/T0:-1, pol[ut][s][h][WIZ_NC-2]);
            if(!which){ printf(" trump bid1:"); for(int r=0;r<13;r++) if(r!=5 && pol[ut][s][h][r]) printf(" %s",rk(r)); }
            printf(" | side bid1:"); for(int r=0;r<13;r++) if(pol[ut][s][h][13+r]) printf(" %s",rk(r)); printf("\n"); } }
    return 0; }
