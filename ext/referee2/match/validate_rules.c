/* validate_rules.c -- cross-check rrules.h (referee) against shared/wizard.h on random tricks.
 * Build one binary per deck:  -DRS=.. -DRR=.. -DRW=.. -DRJ=..  (wizard.h gets the same sizes).
 * For every random trick it compares, for every player in turn, the legal-card set, and at the end the winner
 * and the score function. With argument "emit N" it prints tricks in the referee encoding for the Python engine.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define WIZ_NS RS
#define WIZ_NR RR
#define WIZ_NW RW
#define WIZ_NJ RJ
#include "../../../shared/wizard.h"
#include "rrules.h"
static unsigned long long s[2]={0x243F6A8885A308D3ULL,0x13198A2E03707344ULL};
static inline unsigned long long rnd(void){ unsigned long long a=s[0],b=s[1]; s[0]=b; a^=a<<23; s[1]=a^b^(a>>17)^(b>>26); return s[1]+b; }
/* referee id -> wizard.h id */
static int to_wiz(int c){
    if (r_kind(c)==R_JESTER) return WIZ_NSUITED+WIZ_NW+c;
    if (r_kind(c)==R_WIZARD) return WIZ_NSUITED+(c-RJ);
    return r_suit(c)*WIZ_NR + r_rank(c);
}
int main(int argc,char**argv){
    long N = 1000000; int emit = 0;
    if (argc>2 && !strcmp(argv[1],"emit")){ emit=1; N=atol(argv[2]); }
    else if (argc>1) N=atol(argv[1]);
    long bad_legal=0, bad_win=0, nlegal=0, ntr=0, bad_score=0, restricted=0, wizwin=0, jesterwin=0, trumpwin=0;
    for (long it=0; it<N; it++){
        int d[RNC]; for (int i=0;i<RNC;i++) d[i]=i;
        for (int i=RNC-1;i>0;i--){ int j=rnd()%(i+1); int t=d[i]; d[i]=d[j]; d[j]=t; }
        int maxn = RNC >= 6 ? 6 : RNC; if (maxn > 6) maxn = 6;
        int n = 3 + rnd()%(maxn-3+1); if (RNC < 12) n = 3;
        int maxk = RNC / n; int k = 1 + rnd()%maxk;
        int trump = (int)(rnd()%(RS+1)) - 1;           /* -1 = no trump */
        unsigned hands[6]; int cards[6]; wiz_set whands[6];
        for (int p=0;p<n;p++){ hands[p]=0; whands[p]=0; for (int j=0;j<k;j++){ int c=d[p*k+j]; hands[p]|=1u<<c; whands[p]|=((wiz_set)1)<<to_wiz(c);} }
        /* (hands are at most 32 cards wide in the referee engine: full deck has 60 -> use only when RNC<=32) */
        int led = R_LED_OPEN; wiz_trick t; wiz_trick_init(&t);
        if (emit) printf("%d %d %d", n, k, trump);
        for (int p=0;p<n;p++){
            unsigned L = r_legal(hands[p], led);
            wiz_set WL = wiz_legal(whands[p], t.led);
            wiz_set conv=0; for (int c=0;c<RNC;c++) if (L>>c&1u) conv |= ((wiz_set)1)<<to_wiz(c);
            nlegal++; if (conv != WL) bad_legal++;
            if (L != hands[p]) restricted++;
            int nl=0, opts[32]; for (int c=0;c<RNC;c++) if (L>>c&1u) opts[nl++]=c;
            int c = opts[rnd()%nl];
            cards[p]=c; led = r_led_after(led,c); wiz_trick_play(&t,to_wiz(c));
            if (emit) printf(" %u %u %d", hands[p], L, c);
        }
        int w = r_winner(cards,n,trump), ww = wiz_trick_winner(&t,trump);
        ntr++; if (w!=ww) bad_win++;
        if (r_kind(cards[w])==R_WIZARD) wizwin++; else if (r_kind(cards[w])==R_JESTER) jesterwin++; else if (r_suit(cards[w])==trump) trumpwin++;
        if (emit) printf(" %d\n", w);
    }
    for (int b=0;b<=20;b++) for (int tk=0;tk<=20;tk++) if (r_score(b,tk)!=wiz_score(b,tk)) bad_score++;
    fprintf(stderr,"deck %dx%d+%dW+%dJ: tricks %ld, legal-set comparisons %ld (restricted by follow-suit %ld), wizard-won %ld, jester-won %ld, trump-won %ld | legal mismatches %ld, winner mismatches %ld, score mismatches %ld\n",
        RS,RR,RW,RJ,ntr,nlegal,restricted,wizwin,jesterwin,trumpwin,bad_legal,bad_win,bad_score);
    return (bad_legal||bad_win||bad_score) ? 1 : 0;
}
