/* Validation: (1) round-1 win probabilities by seat/card class, comparable with r1.py;
 * (2) emits random tricks + winners for cross-checking against an independent Python rule. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "wizard.h"
static uint64_t s[2]={0x9E3779B97F4A7C15ULL,0xD1B54A32D192ED03ULL};
static inline uint64_t rnd(void){ uint64_t a=s[0],b=s[1]; s[0]=b; a^=a<<23; s[1]=a^b^(a>>17)^(b>>26); return s[1]+b; }
static void shuffle(int *d,int n){ for(int i=n-1;i>0;i--){ int j=rnd()%(i+1); int t=d[i]; d[i]=d[j]; d[j]=t; } }
int main(int argc,char**argv){
    if (argc>1 && !strcmp(argv[1],"tricks")){
        int N=atoi(argv[2]);
        for(int k=0;k<N;k++){
            int d[WIZ_NC]; for(int i=0;i<WIZ_NC;i++) d[i]=i; shuffle(d,WIZ_NC);
            int n=3+rnd()%4; int trump=(int)(rnd()%5)-1; wiz_trick t; wiz_trick_init(&t);
            /* bias towards specials so that edge cases are exercised */
            for(int i=0;i<n;i++){ int c=d[i]; if(rnd()%4==0) c=WIZ_NSUITED+rnd()%(WIZ_NW+WIZ_NJ); wiz_trick_play(&t,c); }
            printf("%d %d",n,trump); for(int i=0;i<n;i++) printf(" %d",t.cards[i]); printf(" %d %d\n",t.led,wiz_trick_winner(&t,trump));
        }
        return 0;
    }
    long N = argc>1 ? atol(argv[1]) : 2000000;
    for(int n=3;n<=6;n++){
        /* stats[seat][cat]: cat 0=Wiz 1=Jes 2..14 trump rank 15..27 offsuit rank 28..40 notrump rank */
        static long cnt[6][41], win[6][41]; memset(cnt,0,sizeof cnt); memset(win,0,sizeof win);
        for(long it=0;it<N;it++){
            int d[WIZ_NC]; for(int i=0;i<WIZ_NC;i++) d[i]=i; 
            for(int i=0;i<=n;i++){ int j=i+rnd()%(WIZ_NC-i); int t=d[i]; d[i]=d[j]; d[j]=t; }
            int up=d[n], trump;
            if (wiz_is_jester(up)) trump=WIZ_NOTRUMP;
            else if (wiz_is_wizard(up)){ int dc=d[n-1]; trump = dc<WIZ_NSUITED ? wiz_suit(dc) : (int)(rnd()%4); }
            else trump=wiz_suit(up);
            wiz_trick t; wiz_trick_init(&t); for(int i=0;i<n;i++) wiz_trick_play(&t,d[i]);
            int w=wiz_trick_winner(&t,trump);
            for(int i=0;i<n;i++){ int c=d[i], cat;
                if (wiz_is_wizard(c)) cat=0; else if (wiz_is_jester(c)) cat=1;
                else if (trump==WIZ_NOTRUMP) cat=28+wiz_rank(c); else if (wiz_suit(c)==trump) cat=2+wiz_rank(c); else cat=15+wiz_rank(c);
                cnt[i][cat]++; win[i][cat]+=(w==i); }
        }
        printf("n=%d\n",n);
        for(int i=0;i<n;i++) printf("  seat %d: Wiz %.4f Jes %.4f | trumpK %.4f trump2 %.4f | offA %.4f offQ %.4f | ntA %.4f nt2 %.4f\n", i+1,
            (double)win[i][0]/cnt[i][0], (double)win[i][1]/cnt[i][1], (double)win[i][2+11]/cnt[i][2+11], (double)win[i][2]/cnt[i][2],
            (double)win[i][15+12]/cnt[i][15+12], (double)win[i][15+10]/cnt[i][15+10], (double)win[i][28+12]/cnt[i][28+12], (double)win[i][28]/cnt[i][28]);
    }
    return 0;
}
