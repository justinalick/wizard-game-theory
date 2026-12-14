/* trickdump.c -- every ordered trick of n distinct cards of the compiled deck, for every trump (none and each suit),
 * with the led state and the winner computed by shared/wizard.h.  Input for the independent Python rule in bf_check.py. */
#include <stdio.h>
#include <stdlib.h>
#include "wizard.h"
int main(int argc,char **argv){
    int n = argc>1 ? atoi(argv[1]) : 3; long cnt=0;
    int idx[8]; for(int i=0;i<n;i++) idx[i]=0;
    for(;;){
        int ok=1; for(int i=0;i<n&&ok;i++) for(int j=0;j<i;j++) if(idx[i]==idx[j]) ok=0;
        if(ok) for(int trump=-1;trump<WIZ_NS;trump++){
            wiz_trick t; wiz_trick_init(&t); for(int i=0;i<n;i++) wiz_trick_play(&t,idx[i]);
            printf("%d %d",n,trump); for(int i=0;i<n;i++) printf(" %d",idx[i]); printf(" %d %d\n",t.led,wiz_trick_winner(&t,trump)); cnt++; }
        int k=n-1; while(k>=0 && ++idx[k]==WIZ_NC){ idx[k]=0; k--; } if(k<0) break;
    }
    /* legality: every hand of up to 3 cards against every led state */
    for(unsigned h=1;h<(1u<<WIZ_NC);h++){ if(__builtin_popcount(h)>3) continue;
        for(int led=-2;led<WIZ_NS;led++) printf("L %u %d %llu\n",h,led,(unsigned long long)wiz_legal(h,led)); }
    for(int b=0;b<=4;b++) for(int x=0;x<=4;x++) printf("S %d %d %d\n",b,x,wiz_score(b,x));
    fprintf(stderr,"tricks written: %ld\n",cnt);
    return 0;
}
