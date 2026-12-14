/* rules_test.c -- compares the referee's rule code (rw_rules.h, written from RULES.md) with shared/wizard.h.
 *
 * EXHAUSTIVE for the deck given at compile time:
 *   (1) trick winner: every ordered triple of distinct physical cards x every trump (none, each suit);
 *   (2) legality: every ordered prefix of 0, 1 or 2 distinct cards x every hand of 1..HMAX cards drawn from the
 *       other cards x every card of the hand (decks above 16 cards: every hand of one or two cards, -DHMAX=2);
 *   (3) score: every bid and trick count 0..HMAX.
 * gcc -O2 -I../../../../shared -DWIZ_NS=3 -DWIZ_NR=2 -DWIZ_NW=2 -DWIZ_NJ=1 -DHMAX=3 rules_test.c -o rules_test_m9
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "wizard.h"
#define RW_NS WIZ_NS
#define RW_NR WIZ_NR
#define RW_NW WIZ_NW
#define RW_NJ WIZ_NJ
#include "rw_rules.h"
#ifndef HMAX
#define HMAX 3
#endif
static int ty(int c){ return c<WIZ_NSUITED ? c : (wiz_is_wizard(c) ? RW_TW : RW_TJ); }
int main(void){
    long ntr=0, nleg=0, bad=0; const int NC=WIZ_NC;
    for(int a=0;a<NC;a++) for(int b=0;b<NC;b++) for(int c=0;c<NC;c++){ if(a==b||a==c||b==c) continue;
        for(int tr=-1;tr<WIZ_NS;tr++){ wiz_trick t; wiz_trick_init(&t); wiz_trick_play(&t,a); wiz_trick_play(&t,b); wiz_trick_play(&t,c);
            int cs[3]={ty(a),ty(b),ty(c)}; ntr++; if(wiz_trick_winner(&t,tr)!=rw_winner(cs,3,tr)) bad++; } }
    /* legality */
    for(int tn=0;tn<3;tn++){
        int pre[2]; long npre=1; for(int i=0;i<tn;i++) npre*=NC;
        for(long code=0;code<npre;code++){ long x=code; int ok=1; uint64_t used=0;
            for(int i=0;i<tn;i++){ pre[i]=(int)(x%NC); x/=NC; if((used>>pre[i])&1) ok=0; used|=1ull<<pre[i]; }
            if(!ok) continue;
            wiz_trick t; wiz_trick_init(&t); int cs[2]; for(int i=0;i<tn;i++){ wiz_trick_play(&t,pre[i]); cs[i]=ty(pre[i]); }
            int led=rw_led(cs,tn);
#if WIZ_NC<=16
            for(uint64_t hm=1;hm<(1ull<<NC);hm++){ if(hm&used) continue; int n=__builtin_popcountll(hm); if(n>HMAX) continue;
#else       /* larger decks: hands of one or two cards (HMAX must be 2) */
            for(int ca=0;ca<NC;ca++) for(int cb=ca;cb<NC;cb++){ uint64_t hm=(1ull<<ca)|(1ull<<cb); if(hm&used) continue;
#endif
                int h[16], k=0; for(int c=0;c<NC;c++) if((hm>>c)&1) h[k++]=ty(c);
                wiz_set L=wiz_legal((wiz_set)hm,t.led);
                for(int c=0;c<NC;c++) if((hm>>c)&1){ nleg++; if((int)((L>>c)&1)!=rw_may_play(ty(c),h,k,led)) bad++; } } } }
    for(int b=0;b<=HMAX;b++) for(int x=0;x<=HMAX;x++) if(wiz_score(b,x)!=rw_score(b,x)) bad++;
    printf("deck %dx%d+%dW+%dJ: tricks checked %ld, legality checks %ld, score checks %d, mismatches %ld\n",WIZ_NS,WIZ_NR,WIZ_NW,WIZ_NJ,ntr,nleg,(HMAX+1)*(HMAX+1),bad);
    return bad!=0;
}
