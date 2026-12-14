/* Exact prior win counts in round 1 given a SUITED turn-up (trump = suit 0 w.l.o.g.), by brute-force enumeration
 * of all ordered deals. Output: seat, class, wins, total. Classes: 0=W 1=J 2..14 trump rank 2..A, 15..27 offsuit rank 2..A */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../shared/wizard.h"
static int n; static unsigned long long win[6][28], tot[6][28];
static int used[WIZ_NC]; static int cards[6];
static inline int cls(int c){ if (wiz_is_wizard(c)) return 0; if (wiz_is_jester(c)) return 1; return (wiz_suit(c)==0?2:15)+wiz_rank(c); }
static void rec(int d){
    if (d==n){ wiz_trick t; wiz_trick_init(&t); for(int i=0;i<n;i++) wiz_trick_play(&t,cards[i]);
        int w=wiz_trick_winner(&t,0); for(int i=0;i<n;i++){ int k=cls(cards[i]); tot[i][k]++; if(i==w) win[i][k]++; } return; }
    for(int c=0;c<WIZ_NC;c++) if(!used[c]){ used[c]=1; cards[d]=c; rec(d+1); used[c]=0; }
}
int main(int argc,char**argv){ n=atoi(argv[1]);
    for(int ur=0;ur<13;ur++){ memset(used,0,sizeof used); used[ur]=1; rec(0); }   /* turn-up = trump card of rank ur */
    for(int i=0;i<n;i++) for(int k=0;k<28;k++) printf("%d,%d,%d,%llu,%llu,%.6f\n",n,i+1,k,win[i][k],tot[i][k],(double)win[i][k]/tot[i][k]);
    return 0; }
