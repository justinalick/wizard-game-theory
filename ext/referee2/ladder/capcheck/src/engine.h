/* engine.h -- fast full-deck (60 card) round engine for Wizard.
 * Rules come from ../shared/wizard.h (wiz_legal, wiz_trick_play, wiz_trick_winner, wiz_score);
 * this file only adds bookkeeping (hands as bitmasks, public state, void inference, dealing).
 *
 * INFORMATION DISCIPLINE: `Pub` holds public information only (turned-up card, trump, bids, tricks won,
 * hand sizes, every card played, voids revealed by failing to follow suit, the trick in progress and the
 * public game score).  Player functions receive (const Pub*, seat, own hand, private RNG) and nothing else;
 * the full `State` (all hands) is only seen by the game driver and by worlds that a Monte Carlo player
 * samples for itself.
 */
#ifndef ENGINE_H
#define ENGINE_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include "../shared/wizard.h"

#if WIZ_NS!=4 || WIZ_NR!=13 || WIZ_NW!=4 || WIZ_NJ!=4
#error "the full-deck engine requires the standard 60-card deck"
#endif

#define MAXN 6
#define MAXR 20
#define NCARD 60
#define BIT(c) (((wiz_set)1)<<(c))
#define ALLMASK ((((wiz_set)1)<<NCARD)-1)
#define WIZMASK (((wiz_set)0xF)<<52)
#define JESMASK (((wiz_set)0xF)<<56)
#define SUITMASK(s) (((wiz_set)0x1FFF)<<((s)*13))
#define CHECK(cond,msg) do{ if(!(cond)){ fprintf(stderr,"CHECK FAILED %s:%d: %s\n",__FILE__,__LINE__,msg); abort(); } }while(0)

static inline int popc(wiz_set x){ return __builtin_popcountll(x); }
static inline int lowbit(wiz_set x){ return __builtin_ctzll(x); }

static int8_t CSUIT[NCARD];      /* 0..3 suit, 4 = Wizard, 5 = Jester */
static int8_t CRANK[NCARD];      /* 0..12 (2..Ace), -1 for specials */
static wiz_set HIMASK[NCARD];    /* cards of the same suit that are strictly higher */

static void init_cards(void){
    for (int c=0;c<NCARD;c++){
        if (c<52){ CSUIT[c]=(int8_t)(c/13); CRANK[c]=(int8_t)(c%13); HIMASK[c]=SUITMASK(c/13) & ~(BIT(c+1)-1); }
        else { CSUIT[c]=(int8_t)(c<56?4:5); CRANK[c]=-1; HIMASK[c]=0; }
    }
}

/* ---------- RNG: xoshiro256++ seeded by splitmix64 (algorithms by D. Blackman and S. Vigna, public domain) ---------- */
typedef struct { uint64_t s[4]; } Rng;
static inline uint64_t splitmix(uint64_t *x){ uint64_t z=(*x+=0x9E3779B97F4A7C15ULL); z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return z^(z>>31); }
static inline uint64_t mix64(uint64_t a,uint64_t b){ uint64_t x=a*0x9E3779B97F4A7C15ULL ^ (b+0x632BE59BD9B4E019ULL); x=splitmix(&x); x^=b*0xD1B54A32D192ED03ULL; return splitmix(&x); }
static inline void rng_seed(Rng *g,uint64_t seed){ uint64_t x=seed; for(int i=0;i<4;i++) g->s[i]=splitmix(&x); }
static inline uint64_t rotl64(uint64_t x,int k){ return (x<<k)|(x>>(64-k)); }
static inline uint64_t rng_next(Rng *g){
    uint64_t *s=g->s; uint64_t r=rotl64(s[0]+s[3],23)+s[0]; uint64_t t=s[1]<<17;
    s[2]^=s[0]; s[3]^=s[1]; s[1]^=s[2]; s[0]^=s[3]; s[2]^=t; s[3]=rotl64(s[3],45); return r;
}
static inline uint32_t rng_below(Rng *g,uint32_t n){ return (uint32_t)(((rng_next(g)>>32)*(uint64_t)n)>>32); }

/* ---------- state ---------- */
typedef struct {
    int8_t n, r, trump, upcard;        /* trump = -1: none; upcard = -1: none (last round) */
    int8_t bid[MAXN];                  /* -1 = not bid yet */
    int8_t won[MAXN];
    int8_t hs[MAXN];                   /* cards left in each hand (public) */
    uint8_t voidm[MAXN];               /* bit s set: seat failed to follow suit s (public) */
    int8_t leader, turn, tricks_done;
    int8_t twcard;                     /* card currently winning the trick in progress, -1 if empty */
    int8_t thaswiz;                    /* a Wizard has been played to the trick in progress */
    int8_t variant;                    /* 1: last bidder may not make the bids sum to r */
    int8_t round_idx, nrounds;         /* game context (public) */
    int16_t gscore[MAXN];              /* cumulative game score before this round, by seat (public) */
    wiz_trick tk;                      /* trick in progress */
    wiz_set gone;                      /* every card played so far (incl. trick in progress) + turned-up card */
    wiz_set tmask;                     /* cards of the trick in progress */
    wiz_set pl[MAXN];                  /* cards each seat has played so far (public) */
} Pub;
typedef struct { Pub p; wiz_set hand[MAXN]; } State;

/* play card c for the seat to move; rules via wizard.h */
static inline void apply_card(State *s,int c){
    Pub *p=&s->p; int seat=p->turn; int led=p->tk.led;
    if (led>=0 && c<52 && CSUIT[c]!=led) p->voidm[seat] |= (uint8_t)(1u<<led);   /* failed to follow suit */
    s->hand[seat] &= ~BIT(c); p->hs[seat]--; p->gone |= BIT(c); p->tmask |= BIT(c); p->pl[seat] |= BIT(c);
    wiz_trick_play(&p->tk,c);
    int w=wiz_trick_winner(&p->tk,p->trump);
    if (p->tk.n==p->n){
        int ws=p->leader+w; if (ws>=p->n) ws-=p->n;
        p->won[ws]++; p->tricks_done++; p->leader=(int8_t)ws; p->turn=(int8_t)ws;
        wiz_trick_init(&p->tk); p->tmask=0; p->twcard=-1; p->thaswiz=0;
    } else {
        p->twcard=(int8_t)p->tk.cards[w]; if (c>=52 && c<56) p->thaswiz=1;
        p->turn=(int8_t)(seat+1==p->n?0:seat+1);
    }
}

/* would card c, played now, be the winning card of the trick so far?  (validated against wiz_trick_winner) */
static inline int beats_now(const Pub *p,int c){
    if (p->tk.n==0) return c<56;          /* leading: anything but a Jester is "winning so far" */
    if (p->thaswiz) return 0;
    if (c>=56) return 0;
    if (c>=52) return 1;
    int led=p->tk.led;
    if (led<0) return 1;                   /* only Jesters so far */
    int wc=p->twcard, ws=CSUIT[wc], sc=CSUIT[c];
    if (sc==p->trump) return ws!=p->trump || CRANK[c]>CRANK[wc];
    if (sc!=led) return 0;
    return ws!=p->trump && CRANK[c]>CRANK[wc];
}

/* convention for a turned-up Wizard: the dealer names his longest suit (ties: larger rank sum, then lower
 * suit index); with no suited card he names suit `fallback` (random).  Same rule for every player type. */
static int choose_trump(wiz_set hand,int fallback){
    int best=-1,bc=0,bs=-1;
    for (int s=0;s<4;s++){ wiz_set m=hand&SUITMASK(s); int cnt=popc(m), sum=0;
        for (wiz_set x=m;x;x&=x-1) sum+=CRANK[lowbit(x)];
        if (cnt>bc || (cnt==bc && cnt>0 && sum>bs)){ best=s; bc=cnt; bs=sum; } }
    return best>=0?best:fallback;
}

static void shuffle_deck(int *deck,Rng *g){
    for (int i=0;i<NCARD;i++) deck[i]=i;
    for (int i=NCARD-1;i>0;i--){ int j=(int)rng_below(g,(uint32_t)(i+1)); int t=deck[i]; deck[i]=deck[j]; deck[j]=t; }
}

/* deck: permutation of 0..59. Physical player ph gets deck[ph*r .. ph*r+r-1]; seat s is physical player
 * (dealer_phys+1+s)%n, so seat 0 = left of dealer and seat n-1 = dealer. */
static void setup_round(State *s,int n,int r,const int *deck,int dealer_phys,int variant,int fallback_suit){
    memset(s,0,sizeof *s);
    Pub *p=&s->p; p->n=(int8_t)n; p->r=(int8_t)r; p->variant=(int8_t)variant;
    for (int seat=0;seat<n;seat++){
        int ph=(dealer_phys+1+seat)%n; wiz_set h=0;
        for (int i=0;i<r;i++) h|=BIT(deck[ph*r+i]);
        s->hand[seat]=h; p->hs[seat]=(int8_t)r; p->bid[seat]=-1;
    }
    for (int seat=n;seat<MAXN;seat++) p->bid[seat]=-1;
    p->upcard=(int8_t)(n*r<NCARD?deck[n*r]:-1);
    if (p->upcard<0) p->trump=WIZ_NOTRUMP;
    else { int u=p->upcard; p->gone=BIT(u);
        if (wiz_is_jester(u)) p->trump=WIZ_NOTRUMP;
        else if (wiz_is_wizard(u)) p->trump=(int8_t)choose_trump(s->hand[n-1],fallback_suit);
        else p->trump=(int8_t)wiz_suit(u); }
    wiz_trick_init(&p->tk); p->twcard=-1;
}

/* bid that the variant rule forbids for `seat` (or -1) */
static inline int forbid_of(const Pub *p,int seat){
    if (!p->variant || seat!=p->n-1) return -1;
    int S=0; for (int j=0;j<seat;j++) S+=p->bid[j];
    int f=p->r-S; return (f>=0 && f<=p->r)?f:-1;
}
#endif
